# Mark's AI Progress Checkpoint — 2026-12-03

Project: Mark's AI Film Studio / Applebys Money Films
Repository: https://github.com/tigerman0768-spec/Marks-AI-Hub
Branch: feature/applebys-money-films

## Completed in this work session

- Located original source archive `Mark_s_AI_v2590_BUILD_FIX_2.zip` in the repository.
- Corrected the archive audit so it detects root-level `lib/*.dart` files.
- Successful source audit: 720 archive entries and 172 Dart files; original `lib/main.dart` and key Film Creator, screenplay, Film Library, Project Dashboard, Project Details, Shot Cards, Dialogue Timeline and assembler screens were found.
- Identified the build workflow's placeholder replacement block. It overwrites 43 listed Dart screen files with generic Scaffold placeholders when those files exist.
- Identified legacy `10.0.2.2:3000` API references in original screens. This is emulator loopback and is not a usable public server address for a physical Samsung phone.
- Confirmed the build workflow's `offline://projects` string replacement is not, by itself, a real offline persistence implementation.
- Inspected backend route source `tools/video_generation_routes.js`: health, generate and task-status endpoints are defined; provider is Runway Gen-4.5; key is read from private server environment variable `RUNWAYML_API_SECRET`.
- Inspected the Android scene-generation patch: it accepts a configured HTTPS backend endpoint, health-checks before generation, submits jobs, stores task IDs, polls status and downloads clips.
- Inspected Hostinger backend README and deployment checklist. They describe deploying the `backend` directory with Node.js 20+, `npm start`, and a private `RUNWAYML_API_SECRET`.

## GitHub documents saved

- `docs/MARKS_AI_ORIGINAL_SCREEN_RESTORATION_MAP_2026-12-03.md`
- `docs/MARKS_AI_BACKEND_CONNECTION_AUDIT_2026-12-03.md`

## Current verified status

- Original source archive audit: PASS.
- Original screen source found: PASS.
- Placeholder overwrite cause identified: PASS.
- Backend route source exists: PASS.
- Android/backend route contract tests exist in repository: source present.
- Hostinger deployment: NOT VERIFIED.
- Private Runway credential configured: NOT VERIFIED.
- Deployed backend health check: NOT VERIFIED.
- Live provider generation and MP4 download: NOT VERIFIED.
- Physical Samsung phone end-to-end test: NOT VERIFIED.
- Original screens restored in the APK: NOT YET.
- Working APK from current restoration effort: NOT YET VERIFIED.

## Next tasks — resume here

1. Inspect the `backend` package, entrypoint, middleware and deployment files; validate the backend in CI without secrets.
2. Determine Hostinger deployment status and the deployed HTTPS URL, if one exists. Never request or store the private provider key in GitHub source or Android code.
3. If deployment exists, run the non-billable health-only smoke test. If not deployed, prepare the exact Hostinger deployment steps.
4. Only after health passes and the user approves a potentially billable test, generate one short clip and verify the MP4 using FFmpeg/ffprobe.
5. Design one configurable Android backend client. Separate the video-generation API from project persistence; remove emulator-only hard-coded URLs and implement real local persistence where offline mode is promised.
6. Restore original screens in dependency groups, replacing only genuinely invalid source fragments rather than entire screens with placeholders.
7. Build, install and test the APK; verify project save/load, screenplay, scene generation, download, assembly, playback and Gallery export.

## Important constraints

- Preserve the existing Mark's AI project and its features.
- Do not claim live video generation until a real provider-generated MP4 has been downloaded and validated.
- Do not claim physical-phone functionality from an emulator-only build.
- Provider generation may incur charges; no billable test should be launched without explicit approval.
- Continue from this checkpoint when the user says “Next”.
