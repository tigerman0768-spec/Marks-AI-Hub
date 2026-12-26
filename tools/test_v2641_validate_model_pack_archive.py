#!/usr/bin/env python3
"""Adversarial tests for the offline model-pack ZIP validator."""
import hashlib, json, tempfile, zipfile
from pathlib import Path
from v2641_validate_model_pack_archive import validate_archive, PackValidationError

def make(path, entries, licence=None):
    data = b"tiny-test-model"
    manifest = {
      "id":"test.model.pack","version":"1.0.0","role":"text","offlineOnly":True,
      "licence": licence or {"modelName":"Test model","source":"https://example.org/model","licenceId":"Apache-2.0","redistributionAllowed":True,"commercialUseAllowed":True,"attribution":"Test"},
      "files":[{"path":"model/weights.bin","sizeBytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}]
    }
    with zipfile.ZipFile(path,"w") as z:
      z.writestr("manifest.json",json.dumps(manifest))
      for name, payload in entries.items(): z.writestr(name,payload)

with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"pack.zip"
    make(p,{"model/weights.bin":b"tiny-test-model"})
    assert validate_archive(str(p))["verifiedAssets"] == 1
    print("PASS: valid offline pack verifies")
    cases = [
      ("wrong digest", lambda: make(p,{"model/weights.bin":b"tampered"})),
      ("zip slip", lambda: make(p,{"../escape.bin":b"x","model/weights.bin":b"tiny-test-model"})),
      ("extra file", lambda: make(p,{"model/weights.bin":b"tiny-test-model","extra.bin":b"x"})),
      ("licence denied", lambda: make(p,{"model/weights.bin":b"tiny-test-model"},{"modelName":"X","source":"https://x.invalid","licenceId":"X","redistributionAllowed":False,"commercialUseAllowed":False,"attribution":"X"})),
    ]
    for label, build in cases:
      build(p)
      try: validate_archive(str(p))
      except PackValidationError: print("PASS:",label,"rejected")
      else: raise AssertionError(label+" was accepted")
print("PASS: model-pack archive security tests")
