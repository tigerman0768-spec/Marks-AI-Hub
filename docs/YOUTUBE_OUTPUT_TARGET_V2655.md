# Mark's AI v2655 — YouTube output target

The app's first publishing target is YouTube, with no paid cloud generation service.

Two export profiles are specified:
- Standard video: 1920 × 1080, 16:9 landscape, 30 fps, H.264 video, AAC stereo audio, 48 kHz, MP4.
- Shorts: 1080 × 1920, 9:16 portrait, 30 fps, H.264 video, AAC stereo audio, 48 kHz, MP4.

The installer adds `lib/youtube_export_profile.dart` and Flutter tests. The module also provides a pre-publish checklist for original viewer value, media and music rights, thumbnail, title, description, captions, synthetic-media disclosure review, and watching the final exported file.

Important: these are output specifications and a checklist, not a completed encoder or upload integration. Existing local video assembly must be connected and tested against these settings before claiming YouTube-ready MP4 export.

## Monetisation guardrail

YouTube reviews channels for original, authentic value. Avoid mass-producing near-identical AI clips, generic slideshows, or repetitive template videos. Each film should have its own story, useful information, or creative point of view. Do not promise revenue; the channel must separately meet YouTube Partner Programme eligibility and policy requirements.
