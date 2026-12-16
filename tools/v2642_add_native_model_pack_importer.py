#!/usr/bin/env python3
"""Add native offline ZIP model-pack import to the Android bridge."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
APP=ROOT/"app"; ANDROID=APP/"android"; LIB=APP/"lib"
mains=list((ANDROID/"app"/"src"/"main").rglob("MainActivity.kt"))
if len(mains)!=1: raise SystemExit("Expected exactly one Kotlin MainActivity")
main=mains[0]; bridge=main.parent/"OfflineModelPackBridge.kt"
if not bridge.is_file(): raise SystemExit("Run v2640 bridge installer first")
src=bridge.read_text(encoding="utf-8")
if '"importModelPack"' not in src:
    needle="            when (call.method) {\n"
    if needle not in src: raise SystemExit("Bridge dispatcher not found")
    src=src.replace(needle, needle+'''                "importModelPack" -> {
                    val uri = call.argument<String>("contentUri")
                    if (uri.isNullOrBlank()) result.error("INVALID_ARGUMENT", "contentUri is required", null)
                    else try { result.success(OfflineModelPackInstaller.install(context, android.net.Uri.parse(uri))) }
                    catch (e: Exception) { result.error("MODEL_IMPORT_FAILED", e.message ?: "Import failed", null) }
                }
''',1)
    bridge.write_text(src,encoding="utf-8")
package=re.search(r"^package\s+([\w.]+)",main.read_text(encoding="utf-8"),re.M).group(1)
installer=r'''package __PACKAGE__

import android.content.Context
import android.net.Uri
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream
import java.security.MessageDigest
import java.util.zip.ZipFile

/** Offline-only ZIP importer. It never downloads or executes model weights. */
object OfflineModelPackInstaller {
    private const val MAX_ARCHIVE = 8L * 1024L * 1024L * 1024L
    private const val MAX_EXPANDED = 16L * 1024L * 1024L * 1024L
    private const val MAX_ENTRIES = 10000
    private const val MAX_MANIFEST = 1024L * 1024L

    fun install(context: Context, uri: Uri): Map<String, Any> {
        val root = File(context.filesDir, "offline-model-packs").canonicalFile
        require(root.exists() || root.mkdirs()) { "Cannot create private model-pack directory" }
        val suffix = System.nanoTime().toString()
        val archive = File(root, ".archive-" + suffix + ".zip")
        val temp = File(root, ".import-" + suffix)
        val staging = File(temp, "payload")
        try {
            val input = context.contentResolver.openInputStream(uri) ?: error("Cannot open selected archive")
            input.use { src ->
                FileOutputStream(archive).use { out ->
                    val buffer = ByteArray(1024 * 1024); var total = 0L
                    while (true) {
                        val n = src.read(buffer); if (n < 0) break
                        total += n; require(total <= MAX_ARCHIVE) { "Archive exceeds size limit" }
                        out.write(buffer, 0, n)
                    }
                    out.fd.sync()
                }
            }
            require(archive.length() > 0) { "Selected archive is empty" }
            require(staging.mkdirs()) { "Cannot create staging directory" }
            val manifest = validateAndExtract(archive, staging)
            val id = manifest.getString("id")
            require(id.matches(Regex("^[a-z0-9][a-z0-9._-]{2,63}$"))) { "Invalid pack ID" }
            val destination = File(root, id).canonicalFile
            require(destination.parentFile == root) { "Invalid destination" }
            val backup = File(root, "." + id + ".previous")
            val ready = File(root, "." + id + ".ready")
            if (backup.exists()) backup.deleteRecursively()
            if (ready.exists()) ready.deleteRecursively()
            if (destination.exists()) require(destination.renameTo(backup)) { "Cannot preserve existing pack" }
            if (!staging.renameTo(ready)) {
                if (backup.exists()) backup.renameTo(destination)
                error("Cannot stage verified pack")
            }
            if (!ready.renameTo(destination)) {
                ready.deleteRecursively()
                if (backup.exists()) backup.renameTo(destination)
                error("Cannot activate verified pack")
            }
            if (backup.exists()) backup.deleteRecursively()
            return mapOf("installed" to true, "id" to id,
                "version" to manifest.optString("version",""), "role" to manifest.getString("role"),
                "verifiedAssets" to manifest.getJSONArray("files").length(),
                "runtimeReady" to false, "inferenceReady" to false)
        } finally { archive.delete(); temp.deleteRecursively() }
    }

    private fun validateAndExtract(archive: File, destination: File): JSONObject {
        ZipFile(archive).use { zip ->
            val entries=zip.entries(); val seen=HashSet<String>(); val infos=ArrayList<java.util.zip.ZipEntry>()
            var count=0; var expanded=0L
            while(entries.hasMoreElements()) {
                val e=entries.nextElement(); count++
                require(count<=MAX_ENTRIES) { "Too many archive entries" }
                val name=safeName(e.name); require(seen.add(name)) { "Duplicate archive entry: " + name }
                if(!e.isDirectory) { require(e.size>=0) { "Unknown entry size" }; expanded+=e.size; require(expanded<=MAX_EXPANDED) { "Expanded archive too large" } }
                infos.add(e)
            }
            val me=infos.firstOrNull { it.name=="manifest.json" && !it.isDirectory } ?: error("manifest.json missing")
            require(me.size<=MAX_MANIFEST) { "Manifest too large" }
            val manifest=JSONObject(zip.getInputStream(me).bufferedReader(Charsets.UTF_8).use { it.readText() })
            require(manifest.optBoolean("offlineOnly",false)) { "Pack is not marked offline-only" }
            require(manifest.optString("role") in setOf("text","image","motion","speech","audio")) { "Unsupported model role" }
            val lic=manifest.optJSONObject("licence") ?: error("Licence metadata missing")
            require(lic.optString("licenceId").isNotBlank() && lic.optString("licenceId")!="UNVERIFIED") { "Licence is unverified" }
            require(lic.optBoolean("redistributionAllowed",false)) { "Redistribution is not permitted by licence" }
            val files=manifest.optJSONArray("files") ?: error("Asset declarations missing")
            require(files.length()>0) { "No model assets declared" }
            val declared=HashSet<String>(); declared.add("manifest.json")
            for(i in 0 until files.length()) {
                val item=files.getJSONObject(i); val name=safeName(item.getString("path"))
                require(name!="manifest.json" && declared.add(name)) { "Duplicate/reserved asset path" }
                val entry=infos.firstOrNull { it.name==name && !it.isDirectory } ?: error("Missing asset: " + name)
                val size=item.getLong("sizeBytes"); require(size>0 && entry.size==size) { "Asset size mismatch: " + name }
                val expected=item.getString("sha256"); require(expected.matches(Regex("^[a-fA-F0-9]{64}$"))) { "Invalid asset digest" }
                val target=File(destination,name).canonicalFile
                require(target.path.startsWith(destination.canonicalPath+File.separator)) { "Asset path escapes staging directory" }
                target.parentFile?.let { require(it.exists() || it.mkdirs()) { "Cannot create asset directory" } }
                val digest=MessageDigest.getInstance("SHA-256")
                zip.getInputStream(entry).use { src -> FileOutputStream(target).use { out ->
                    val buffer=ByteArray(1024*1024); var written=0L
                    while(true) { val n=src.read(buffer); if(n<0) break; written+=n
                        require(written<=size) { "Asset exceeds declared size: " + name }
                        digest.update(buffer,0,n); out.write(buffer,0,n) }
                    out.fd.sync(); require(written==size) { "Asset truncated: " + name }
                } }
                val actual=digest.digest().joinToString("") { "%02x".format(it) }
                require(actual.equals(expected,true)) { "Asset SHA-256 mismatch: " + name }
            }
            val actual=infos.filter { !it.isDirectory }.map { it.name }.toSet()
            require(actual==declared) { "Archive contains undeclared files" }
            zip.getInputStream(me).use { src -> FileOutputStream(File(destination,"manifest.json")).use { src.copyTo(it) } }
            return manifest
        }
    }
    private fun safeName(raw:String):String {
        require(raw.isNotBlank() && !raw.startsWith("/") && !raw.contains('\\') &&
            !Regex("^[A-Za-z]:").containsMatchIn(raw)) { "Unsafe archive path" }
        val normalized=raw.removeSuffix("/")
        val parts=normalized.split("/")
        require(normalized.isNotBlank() && parts.all { it.isNotBlank() && it!="." && it!=".." }) { "Unsafe archive path" }
        return parts.joinToString("/")
    }
}
'''.replace("__PACKAGE__",package)
(main.parent/"OfflineModelPackInstaller.kt").write_text(installer,encoding="utf-8")
service=LIB/"offline_model_pack_service.dart"
if not service.exists(): raise SystemExit("v2640 Dart service missing")
dart=service.read_text(encoding="utf-8")
if "importModelPack(" not in dart:
    marker="  /// Verifies a model file already inside app-private storage."
    method="""  /// Imports a user-selected local ZIP through Android's content resolver.
  /// No network access is used and inference is not started.
  Future<Map<String, dynamic>> importModelPack({required String contentUri}) async {
    final result = await _channel.invokeMapMethod<String, dynamic>(
      'importModelPack', {'contentUri': contentUri});
    if (result == null) throw StateError('Model pack import response was empty');
    return Map<String, dynamic>.from(result);
  }

"""
    if marker not in dart: raise SystemExit("Dart insertion point missing")
    service.write_text(dart.replace(marker,method+marker,1),encoding="utf-8")
print("Installed local ZIP importer. Runtime and inference remain disabled.")
