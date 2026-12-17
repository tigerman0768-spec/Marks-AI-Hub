#!/usr/bin/env python3
"""Expose a safe inventory of already-installed offline model packs."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
APP=ROOT/"app"; ANDROID=APP/"android"; LIB=APP/"lib"
mains=list(APP.rglob("MainActivity.kt"))
if len(mains)!=1: raise SystemExit("Expected exactly one Kotlin MainActivity")
bridge=mains[0].parent/"OfflineModelPackBridge.kt"
if not bridge.is_file(): raise SystemExit("Offline model bridge missing")
s=bridge.read_text(encoding="utf-8")
if '"listInstalledModelPacks"' not in s:
    needle='"getCapabilities" -> result.success(capabilities(activity.applicationContext))'
    if needle not in s: needle='"getCapabilities" -> result.success(capabilities(appContext))'
    if needle not in s: raise SystemExit("Capability dispatcher insertion point missing")
    s=s.replace(needle,needle+'\n                "listInstalledModelPacks" -> result.success(listInstalledPacks(activity.applicationContext))',1)
    pos=s.rfind("}")
    method="""
    private fun listInstalledPacks(appContext: Context): List<Map<String, Any>> {
        val root = File(appContext.filesDir, "offline-model-packs").canonicalFile
        if (!root.exists()) return emptyList()
        require(root.isDirectory) { "Model-pack storage is not a directory" }
        return root.listFiles()?.filter { it.isDirectory && !it.name.startsWith(".") }?.mapNotNull { folder ->
            try {
                val canonical = folder.canonicalFile
                if (canonical.parentFile != root) return@mapNotNull null
                val manifestFile = File(canonical, "manifest.json")
                if (!manifestFile.isFile) return@mapNotNull null
                val manifest = org.json.JSONObject(manifestFile.readText(Charsets.UTF_8))
                mapOf(
                    "id" to manifest.optString("id", folder.name),
                    "version" to manifest.optString("version", ""),
                    "role" to manifest.optString("role", "unknown"),
                    "offlineOnly" to manifest.optBoolean("offlineOnly", false),
                    "installed" to true,
                    "runtimeReady" to false,
                    "inferenceReady" to false
                )
            } catch (_: Exception) { null }
        } ?: emptyList()
    }
"""
    s=s[:pos]+method+s[pos:]
    bridge.write_text(s,encoding="utf-8")
service=LIB/"offline_model_pack_service.dart"
d=service.read_text(encoding="utf-8")
if "listInstalledModelPacks()" not in d:
    marker="  /// Opens Android's system document picker and imports a ZIP locally."
    method="""  /// Lists validated model-pack manifests in app-private storage.
  Future<List<Map<String, dynamic>>> listInstalledModelPacks() async {
    final result = await _channel.invokeListMethod<dynamic>('listInstalledModelPacks');
    return (result ?? const <dynamic>[])
        .whereType<Map>()
        .map((item) => Map<String, dynamic>.from(item))
        .toList(growable: false);
  }

"""
    if marker not in d: raise SystemExit("Dart service insertion point missing")
    service.write_text(d.replace(marker,method+marker,1),encoding="utf-8")
print("Added local installed-pack inventory. No network or inference is used.")
