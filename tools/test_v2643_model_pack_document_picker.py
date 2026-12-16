#!/usr/bin/env python3
"""Source contract tests for the Android model-pack document picker."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=(root/"tools"/"v2643_add_model_pack_document_picker.py").read_text()
checks={
 "uses Android system document picker":"Intent.ACTION_OPEN_DOCUMENT" in p and "CATEGORY_OPENABLE" in p,
 "limits picker to ZIP archives":'type = "application/zip"' in p,
 "requests read access":"FLAG_GRANT_READ_URI_PERMISSION" in p,
 "prevents concurrent picker requests":"pendingImport != null" in p,
 "handles cancellation":"IMPORT_CANCELLED" in p,
 "routes selected URI through validated installer":"OfflineModelPackInstaller.install" in p,
 "wires Flutter activity result callback":"OfflineModelPackBridge.handleActivityResult" in p,
 "preserves existing SHA verification context":"verifyFile(activity.applicationContext, relative, expected)" in p,
 "exposes one-tap Dart method":"pickAndImportModelPack()" in p,
 "does not enable inference":"inferenceReady" not in p,
}
bad=[]
for name,ok in checks.items():
 print(("PASS: " if ok else "FAIL: ")+name)
 if not ok: bad.append(name)
if bad: raise SystemExit("Failed: "+", ".join(bad))
print("PASS: v2643 picker source contract")
