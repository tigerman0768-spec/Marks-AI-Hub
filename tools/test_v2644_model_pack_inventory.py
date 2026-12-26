#!/usr/bin/env python3
"""Source contract tests for local model-pack inventory."""
from pathlib import Path
p=(Path(__file__).resolve().parents[1]/"tools"/"v2644_add_model_pack_inventory.py").read_text()
checks={
 "inventory reads app-private storage":'appContext.filesDir, "offline-model-packs"' in p,
 "ignores temporary hidden folders":'!it.name.startsWith(".")' in p,
 "confines each pack to the storage root":"canonical.parentFile != root" in p,
 "reads installed manifest":"manifest.json" in p and "JSONObject(manifestFile.readText" in p,
 "does not claim inference readiness":'"inferenceReady" to false' in p and '"runtimeReady" to false' in p,
 "does not use network":"https://" not in p and "openConnection" not in p,
 "exposes Dart inventory method":"listInstalledModelPacks()" in p,
}
bad=[]
for k,v in checks.items():
 print(("PASS: " if v else "FAIL: ")+k)
 if not v: bad.append(k)
if bad: raise SystemExit("Failed: "+", ".join(bad))
print("PASS: v2644 inventory source contract")
