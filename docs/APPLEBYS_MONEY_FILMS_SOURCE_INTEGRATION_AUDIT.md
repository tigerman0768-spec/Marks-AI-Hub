# Applebys Money Films — source integration audit

Branch: `feature/applebys-money-films`

## Findings from the current build workflow

The workflow `.github/workflows/build-apk-v2591-hybrid-repair.yml` extracts `Mark_s_AI_v2590_BUILD_FIX_2.zip` into `app/`, then replaces a large set of broken leaf screens with compile-safe placeholder widgets. The replacement list includes film library, project dashboard/detail, shot cards, dialogue timeline, assembler, recent films, favourites, and multiple release screens.

The same workflow then applies a series of video-pipeline repair scripts, runs source-level checks, builds a release APK, validates APK structure/signature, and runs an Android emulator smoke test. These checks are useful, but a successful compile cannot establish that the replaced placeholder screens have their original functionality.

## Integration gate before adding the Applebys UI

1. Inspect the extracted Flutter package and identify the actual app navigation, Film Creator, screenplay, scene-planner and project persistence APIs.
2. Identify which placeholder screens are still reachable from navigation and restore their real implementations from the best available source archive before adding a new mode.
3. Add an Applebys project loader for `samples/applebys_five_pound_a_day_film.json` using the existing app models and persistence layer.
4. Add editable scene cards and preserve scene order, timing, narration, visual prompts, camera directions and captions.
5. Route the project through the existing generation/assembly path; do not create a parallel fake renderer.
6. Test script-only, local motion/slideshow and provider-backed AI modes as distinct options. Clearly label the output mode.
7. Verify an actual MP4 with ffprobe, play it in-app, and test Gallery export with permission.

## Current status

The storyboard and feature specification are committed. The app source archive is present in the repository, but this audit has not unpacked or inspected its binary ZIP contents. No claim is made that the Applebys mode is integrated into the Flutter app or that a new APK has been built.
