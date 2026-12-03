# Mark's AI Backend Connection and Deployment Audit

Date: 2026-12-03
Branch: `feature/applebys-money-films`

## What is implemented in source

The repository contains `tools/video_generation_routes.js`, which defines:

- `GET /api/video/health`
- `POST /api/video/generate`
- `GET /api/video/status/:taskId`

The generation route validates the prompt, optional HTTPS reference image, aspect ratio and duration. It submits either text-to-video or image-to-video requests to Runway Gen-4.5 and returns a task ID. The status route polls that same provider task and normalizes status/output information. Provider credentials are read from the server environment variable `RUNWAYML_API_SECRET`; they are not intended to be embedded in the Android app.

The backend README specifies a Hostinger Node.js Web App deployment using the `backend` directory, Node.js 20+, `npm start`, and a private `RUNWAYML_API_SECRET` environment variable.

## Android connection design found in source

The scene-generation screen asks the user for an HTTPS endpoint ending in `/api/video/generate`. It saves that endpoint in the project state, checks the corresponding `/api/video/health` endpoint before generation, submits scene prompts, saves task IDs, polls the status route, and downloads returned clips. The route-contract test checks that the app and backend paths agree.

The original legacy screens separately hard-code `http://10.0.2.2:3000`. This is emulator loopback, not a public backend address for a physical Android phone. The build workflow's replacement of the legacy project API prefix with `offline://projects` is not a functioning backend connection and does not prove offline project persistence.

## What is not yet verified

- No evidence in the inspected repository documentation proves a Hostinger backend is currently deployed.
- No deployed HTTPS backend URL was found in the inspected checklist.
- No evidence was found that `RUNWAYML_API_SECRET` is configured on a live server.
- The documented smoke test has not been shown to have completed against a deployed backend.
- No real provider-generated MP4 has been confirmed by this audit.
- No end-to-end test on the user's Samsung phone has been confirmed.

The GitHub workflow's health-only smoke test is deliberately non-billable; a live generation test requires an explicit prompt and may incur provider charges.

## Next engineering steps

1. Inspect the `backend` package and server entrypoint, then validate it locally in CI without secrets.
2. Establish the Hostinger deployment status and HTTPS URL without exposing any private key.
3. Add the provider key only as a private Hostinger environment variable, if the user has an active provider account and wishes to enable billable generation.
4. Run the health-only deployed smoke test.
5. Only after health passes, request one explicitly approved short test clip; verify the downloaded MP4 with FFmpeg/ffprobe.
6. Replace legacy emulator-only API constants with one configurable API client/base URL. Keep project persistence separate from provider video-generation endpoints and implement actual local persistence where offline use is promised.
7. Run phone acceptance: project save/load, screenplay, scene generation, clip download, MP4 assembly, in-app playback and Gallery export.

## Honest status

Backend route source: present.
App/backend route contract tests: present in source.
Hostinger deployment: not verified.
Provider credentials: not verified.
Live AI clip generation: not verified.
Physical-phone end-to-end workflow: not verified.
