#!/usr/bin/env python3
"""Source contract checks for the native offline model-pack importer patch."""
from pathlib import Path
p=Path(__file__).resolve().parents[1]/"tools"/"v2642_add_native_model_pack_importer.py"
s=p.read_text(encoding="utf-8")
checks={
 "uses Android content resolver for user-selected local URI":"contentResolver.openInputStream(uri)" in s,
 "does not fetch model weights from a network":"openConnection" not in s and "https://" not in s,
 "caps archive bytes and expanded bytes":"MAX_ARCHIVE" in s and "MAX_EXPANDED" in s,
 "rejects traversal and absolute paths":"safeName(raw:String)" in s and 'raw.startsWith("/")' in s and 'it!=".."' in s,
 "requires offline-only manifest":"optBoolean(\"offlineOnly\",false)" in s,
 "requires redistribution permission":"redistributionAllowed" in s,
 "verifies declared byte sizes":"entry.size==size" in s and "written==size" in s,
 "verifies SHA-256":"MessageDigest.getInstance(\"SHA-256\")" in s and "digest.digest()" in s,
 "rejects undeclared archive files":"actual==declared" in s,
 "activates only after validation":"validateAndExtract(archive, staging)" in s and "ready.renameTo(destination)" in s,
 "does not claim inference readiness":"inferenceReady\" to false" in s and "runtimeReady\" to false" in s,
 "exposes local Dart import method":"importModelPack({required String contentUri})" in s,
}
failed=[]
for label,ok in checks.items():
 print(("PASS" if ok else "FAIL")+": "+label)
 if not ok: failed.append(label)
if failed: raise SystemExit("Importer source checks failed: "+", ".join(failed))
print("PASS: v2642 native importer source contract")
