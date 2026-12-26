# Mark's AI v2654 — Offline Scene Planner

This milestone adds a deterministic scene-planning module with no network, provider, account, or backend dependency. It turns a film idea and target duration into seven ordered scenes with visual descriptions, exact durations, camera directions, continuity notes, and sound/music directions.

Construction prompts receive a construction-specific progression: empty site, preparation, excavation, foundations, rising structure, exterior/interior work, and completed reveal. Other prompts use a general story progression. An explicitly requested animation style is respected rather than being forced into photorealism.

The installer is `tools/v2654_add_offline_scene_planner.py`. It writes `lib/offline_scene_planner.dart` and Flutter tests into the extracted app. Tests cover five-minute construction timing, exact duration totals, animation style, a forest-walk prompt, and invalid inputs.

Important boundary: this is deterministic local planning logic, not a neural AI model. It does not generate images, video frames, speech, or music. The next milestone is a real on-device text model behind a local inference interface, followed by a real image-generation model. Model weights must be separately selected, licence-checked, and tested on target Android hardware.
