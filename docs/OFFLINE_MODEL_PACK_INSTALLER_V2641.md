# Mark's AI v2641 — Offline Model Pack Importer

## Goal

Add an explicit, offline-only model-pack import path. A user chooses a model-pack archive already stored on the phone; the app copies it into app-private storage, validates its manifest and every declared asset, and activates it only after all checks pass. No model download, provider call, analytics call, or background network access is permitted in this path.

## Existing baseline

- v2640 adds Android device capability reporting and SHA-256 verification for a file already in app-private storage.
- The manifest contract is in `assets/model_packs/manifest.schema.json`.
- `assets/model_packs/manifest.example.json` is a schema placeholder, not a usable model.
- No inference runtime or real model weights are currently selected or integrated.

## v2641 implementation requirements

1. Add a Flutter file-picker action for a user-selected local archive. The picker must not request network access.
2. Pass the selected content URI to the Android bridge; read it through Android's `ContentResolver`.
3. Extract into a temporary directory under app-private storage. Reject absolute paths, parent traversal, duplicate paths, symlinks, undeclared files, missing files, oversized entries, and archives whose expanded size exceeds the manifest's declared total.
4. Parse and validate the manifest. Require `offlineOnly: true`, a supported role/runtime, a non-empty licence identity, and explicit redistribution/commercial-use flags. A pack with unverified licence metadata must remain non-installable.
5. Verify every declared file's exact byte size and SHA-256 before moving the temporary directory into the installed-pack directory.
6. Use an atomic rename for activation. On any failure, delete only the temporary import and preserve the previously installed pack.
7. Persist installed pack ID, version, role, licence metadata, asset paths, and verification timestamp locally.
8. Add remove-pack support with confirmation and safe deletion constrained to the app-private model-pack root.
9. Expose truthful UI states: no pack, importing, verifying, installed-but-runtime-missing, runtime-ready, incompatible, and failed.
10. Keep model inference disabled until a compatible runtime and a real, licensed model have been integrated and tested.

## Security and reliability tests

- Valid archive installs from local storage with airplane mode enabled.
- Wrong SHA-256, wrong size, missing asset, extra asset, malformed manifest, unsupported role, and unverified licence all fail closed.
- Zip-slip paths, absolute paths, duplicate entries, and oversized archives are rejected.
- Interrupted import leaves no active partial pack.
- Failed replacement preserves the previous installed pack.
- Removal cannot escape the app-private model-pack directory.
- No HTTP client or provider route is reachable from import or validation.

## Release gate

This milestone is not complete until the Android bridge and Flutter UI are implemented, automated tests pass, a release APK builds, and the import flow is exercised on the target Samsung phone in airplane mode. A model pack must not be advertised as generating content until inference itself has been demonstrated offline.
