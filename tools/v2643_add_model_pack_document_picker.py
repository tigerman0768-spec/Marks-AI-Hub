#!/usr/bin/env python3
"""Add an Android document picker and one-tap local model-pack import."""
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
APP=ROOT/"app"; LIB=APP/"lib"; ANDROID=APP/"android"
mains=list(APP.rglob("MainActivity.kt"))
if len(mains)!=1: raise SystemExit("Expected exactly one Kotlin MainActivity")
main=mains[0]; source=main.read_text(encoding="utf-8")
bridge=main.parent/"OfflineModelPackBridge.kt"
if not bridge.is_file(): raise SystemExit("OfflineModelPackBridge.kt missing")
bs=bridge.read_text(encoding="utf-8")
if "pickAndImportModelPack" not in bs:
    bs=bs.replace("import android.content.Context", "import android.app.Activity\nimport android.content.Context\nimport android.content.Intent",1)
    bs=bs.replace("fun register(messenger: BinaryMessenger, context: Context)", "fun register(messenger: BinaryMessenger, activity: Activity)",1)
    bs=bs.replace("fun register(messenger: BinaryMessenger, appContext: Context)", "fun register(messenger: BinaryMessenger, activity: Activity)",1)
    bs=bs.replace('"getCapabilities" -> result.success(capabilities(appContext))', '"getCapabilities" -> result.success(capabilities(activity.applicationContext))',1)
    bs=bs.replace("verifyFile(appContext, relative, expected)", "verifyFile(activity.applicationContext, relative, expected)",1)
    bs=bs.replace("OfflineModelPackInstaller.install(appContext, android.net.Uri.parse(uri))", "OfflineModelPackInstaller.install(activity.applicationContext, android.net.Uri.parse(uri))",1)
    bs=bs.replace("MethodChannel(messenger, CHANNEL).setMethodCallHandler", "MethodChannel(messenger, CHANNEL).setMethodCallHandler",1)
    bs=bs.replace('"getCapabilities" -> result.success(capabilities(context))','"getCapabilities" -> result.success(capabilities(activity.applicationContext))',1)
    bs=bs.replace("verifyFile(context, relative, expected)", "verifyFile(activity.applicationContext, relative, expected)",1)
    needle='"verifyModelFile" -> {'
    insert='''"pickAndImportModelPack" -> {
                    if (pendingImport != null) result.error("IMPORT_IN_PROGRESS", "A model-pack import is already open", null)
                    else try {
                        pendingImport = result
                        val intent = Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
                            addCategory(Intent.CATEGORY_OPENABLE)
                            type = "application/zip"
                            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION)
                        }
                        activity.startActivityForResult(intent, PICK_MODEL_PACK_REQUEST)
                    } catch (e: Exception) {
                        pendingImport = null
                        result.error("PICKER_FAILED", e.message ?: "Cannot open document picker", null)
                    }
                }
                '''
    if needle not in bs: raise SystemExit("Bridge method insertion point missing")
    bs=bs.replace(needle,insert+needle,1)
    # Add activity-result dispatcher and request code before final object brace.
    pos=bs.rfind("}")
    extra='''
    private const val PICK_MODEL_PACK_REQUEST = 2643
    fun handleActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        if (requestCode != PICK_MODEL_PACK_REQUEST) return
        val callback = pendingImport ?: return
        pendingImport = null
        if (resultCode != Activity.RESULT_OK || data?.data == null) {
            callback.error("IMPORT_CANCELLED", "No model-pack archive was selected", null)
            return
        }
        try {
            val uri = data.data!!
            try { activityResolver?.takePersistableUriPermission(uri, Intent.FLAG_GRANT_READ_URI_PERMISSION) } catch (_: Exception) {}
            callback.success(OfflineModelPackInstaller.install(activityContext!!, uri))
        } catch (e: Exception) {
            callback.error("MODEL_IMPORT_FAILED", e.message ?: "Import failed", null)
        }
    }
'''
    # Keep context/ resolver references set by register.
    bs=bs[:pos]+extra+bs[pos:]
    bs=bs.replace("private const val CHANNEL = \"marks_ai/offline_models\"", "private const val CHANNEL = \"marks_ai/offline_models\"\n    private var pendingImport: MethodChannel.Result? = null\n    private var activityContext: Context? = null\n    private var activityResolver: android.content.ContentResolver? = null",1)
    bs=bs.replace("fun register(messenger: BinaryMessenger, activity: Activity) {", "fun register(messenger: BinaryMessenger, activity: Activity) {\n        activityContext = activity.applicationContext\n        activityResolver = activity.contentResolver",1)
    bridge.write_text(bs,encoding="utf-8")
# Wire MainActivity to pass Activity and deliver picker result.
source=source.replace("OfflineModelPackBridge.register(flutterEngine.dartExecutor.binaryMessenger, applicationContext)", "OfflineModelPackBridge.register(flutterEngine.dartExecutor.binaryMessenger, this)")
if "OfflineModelPackBridge.handleActivityResult(requestCode, resultCode, data)" not in source:
    if "override fun onActivityResult(" in source:
        raise SystemExit("MainActivity already overrides onActivityResult; manual merge required to avoid replacing existing behavior")
    pos=source.rfind("}")
    if pos<0: raise SystemExit("MainActivity closing brace missing")
    source=source[:pos]+'''
    @Deprecated("Deprecated in Android API; retained for Flutter document-picker callback")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: android.content.Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        OfflineModelPackBridge.handleActivityResult(requestCode, resultCode, data)
    }
'''+source[pos:]
main.write_text(source,encoding="utf-8")
service=LIB/"offline_model_pack_service.dart"
dart=service.read_text(encoding="utf-8")
if "pickAndImportModelPack()" not in dart:
    marker="  /// Verifies a model file already inside app-private storage."
    method="""  /// Opens Android's system document picker and imports a ZIP locally.
  Future<Map<String, dynamic>> pickAndImportModelPack() async {
    final result = await _channel.invokeMapMethod<String, dynamic>('pickAndImportModelPack');
    if (result == null) throw StateError('Model-pack import response was empty');
    return Map<String, dynamic>.from(result);
  }

"""
    if marker not in dart: raise SystemExit("Dart service insertion point missing")
    service.write_text(dart.replace(marker,method+marker,1),encoding="utf-8")
print("Installed system document picker and one-tap offline ZIP import. Model inference remains disabled.")
