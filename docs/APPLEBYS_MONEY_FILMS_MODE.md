# Applebys Money Films Mode

## Purpose

Add a guided short-form video workflow to Mark's AI Film Studio so Mark can create branded, useful money-saving videos for Applebys and export them for Facebook Reels, TikTok and YouTube Shorts.

This is an additional mode. It must not replace or remove the existing film-making workflows.

## First release target

Create one complete 30–60 second vertical film from a topic such as "The £5-a-day savings challenge".

The first release should support:
- 9:16 vertical output, with selectable 30- and 60-second target durations.
- A guided topic form with audience, key message, call to action and factual notes.
- AI-assisted script and narration draft, with an editable script before rendering.
- A scene-by-scene storyboard with estimated duration, visual prompt, narration and on-screen caption.
- Consistent visual direction and recurring characters across scenes where the selected generation method supports it.
- British-English narration and readable burned-in captions.
- Background music controls, with royalty-free/licensed or user-supplied audio only.
- Applebys opening/closing branding using the user's approved logo assets.
- MP4 export, in-app playback, and an explicit Save to phone Gallery action.
- A project record so drafts and finished films can be reopened.

## Honest generation modes

The UI must clearly distinguish these modes:

1. **AI video clips** — requires a configured video-generation provider and valid credentials. Show provider readiness, estimated cost/credits where available, job progress, retry state and errors. Never imply this works offline.
2. **Local slideshow / motion film** — uses locally available images or user-provided assets with pan/zoom, transitions, narration, captions and music. Label it as a slideshow/motion film, not realistic AI-generated footage.
3. **Script and storyboard only** — available without a video provider; lets the user save the plan without pretending a video was rendered.

Do not silently fall back from AI video to a slideshow. Ask the user to choose or clearly label the selected mode before generation.

## Suggested user flow

1. Select **Applebys Money Films** from the studio.
2. Enter a topic, e.g. "Five ways to reduce a weekly food shop".
3. Choose 30 or 60 seconds and the intended platform.
4. Generate a draft script and edit/approve it.
5. Generate and review the storyboard.
6. Select AI video clips, local motion film, or script/storyboard only.
7. Generate narration, captions and permitted music.
8. Render and validate the MP4.
9. Preview it in the app.
10. Save it to the phone Gallery and show the exact album/location confirmation.

## First example film

**Title:** The £5-a-Day Savings Challenge  
**Length:** 30 seconds  
**Format:** 9:16 vertical  
**Hook:** "What could saving £5 a day add up to?"  
**Core fact:** £5 × 365 = £1,825, assuming £5 is saved every day for a full year.  
**Scenes:** daily small purchases; choosing to save instead; coins entering a savings jar; calendar/year-end total; Applebys end card.  
**Call to action:** "What small change could you make this week?"

Any financial figures in generated scripts must be checked mathematically and presented with their assumptions. Avoid guarantees, misleading savings claims or personalised financial advice.

## Branding

Use Applebys' approved assets and the existing dark forest-green, cream and restrained gold identity. Branding should be configurable, not hard-coded into the general-purpose film studio. Keep a clean safe area around logos and captions for vertical-platform UI overlays.

## Acceptance tests

- User can enter a topic and receive an editable script.
- Script can be saved and reopened.
- Storyboard contains scene order, duration, visual prompt, narration and caption.
- The selected generation mode is explicit and visible throughout the job.
- Provider-unavailable state blocks AI video submission with a clear explanation; it does not claim success.
- Local motion mode renders only from available local/user assets and labels the result accurately.
- Final MP4 exists, has a valid MP4 container signature, has the expected portrait dimensions, and its measured duration is within a defined tolerance of the target.
- Playback succeeds in-app.
- Gallery save requests permission, writes the actual file, and reports success only after the write completes.
- A failed render or download can be retried without duplicating completed scene jobs.
- Existing film creation, project storage, playback and export regression tests continue to pass.

## Implementation order

1. Inspect and restore the real app screens currently replaced by compile-safe placeholders in the hybrid repair workflow; do not treat a green APK build alone as proof all features work.
2. Verify the existing script/storyboard and project persistence path.
3. Add the Applebys mode UI and data model without changing existing workflows.
4. Connect the script/storyboard stage to the existing film pipeline.
5. Verify local motion rendering and MP4 validation.
6. Verify live AI video generation separately with a configured provider secret; never put credentials in source or logs.
7. Run emulator tests for the complete topic-to-preview-to-gallery flow.
8. Produce a release APK only after the relevant acceptance tests pass.

## Current verification status (2026-12-02)

The saved GitHub Actions run 39365048567 completed successfully: release APK build, staging, emulator install/launch, FFmpeg assembly tests and pipeline regression checks all passed. This is not evidence of a successful live third-party AI video generation request. That must be tested separately.

The workflow file also contains a repair step that replaces a number of broken leaf screens with compile-safe placeholder screens. Those screens must be restored and functionally tested before describing the full application as complete.
