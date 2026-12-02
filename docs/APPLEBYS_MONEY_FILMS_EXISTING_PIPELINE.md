# Applebys Money Films — existing pipeline inspection

Inspection date: 2026-12-02  
Repository: tigerman0768-spec/Marks-AI-Hub  
Working branch: feature/applebys-money-films

## Confirmed existing backend contract

The repository already contains `tools/video_generation_routes.js`, which registers:
- `GET /api/video/health`
- `POST /api/video/generate`
- `GET /api/video/status/:taskId`

The current implementation uses Runway's Gen-4.5 API, selecting text-to-video when no reference image is supplied and image-to-video when an HTTPS reference image is supplied. It clamps individual provider clip duration to 2–10 seconds and maps 9:16 to 720:1280. The backend reads `RUNWAYML_API_SECRET` from its environment and returns a clear 503 when it is absent.

## Existing verification assets

- `tools/test_video_generation_routes.js`: route contract and safety regression checks.
- `.github/workflows/live-video-smoke-test.yml`: manually triggered real-provider smoke test; requires GitHub Actions secret `RUNWAYML_API_SECRET` and may incur provider usage.
- `.github/workflows/deployed-video-backend-smoke-test.yml`: checks a deployed backend; can run health-only, or can request a real clip when `VIDEO_GENERATION_SMOKE_PROMPT` is configured.
- `tools/smoke_video_generation_backend.js`: validates the returned MP4 signature and downloads a clip only when explicitly opted in.

## What this means for Applebys

The provider connection is present in source, but a successful APK build or health-only smoke test does not prove that live clip generation works. A real provider test must be run with the credential configured, and its resulting MP4 must be probed and played.

The existing provider creates short clips (2–10 seconds each). A 30–60 second Applebys short therefore needs a scene plan made of multiple clips, then the existing assembly pipeline must combine them with narration, captions, music and the branded end card.

## Cost-aware development order

1. Build and test the complete script/storyboard and project-saving flow without calling the paid video provider.
2. Build a no-provider local motion-film path using available/user-supplied still images, pan/zoom, transitions, narration, captions and licensed/user-supplied audio. Label this output accurately as a motion film, not generated live-action footage.
3. Add a clear per-scene provider-generation action and estimate/usage warning before any billable request.
4. Run one explicit 2-second real-provider smoke test only after Mark has confirmed the provider credential is configured and understands provider usage may be charged.
5. Assemble, validate, play and save the completed vertical MP4.

## Important limitation

The hybrid repair workflow inspected in this project includes a step that replaces a set of broken leaf-screen Dart files with compile-safe placeholder screens. The passing release build from that workflow must not be treated as proof that those replaced screens are functionally restored. The original app source archive must be inspected and the affected screens restored before claiming the full studio is complete.
