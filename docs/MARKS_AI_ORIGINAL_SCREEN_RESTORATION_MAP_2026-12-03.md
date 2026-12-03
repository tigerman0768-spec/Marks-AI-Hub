# Mark's AI — Original Screen Restoration Map

Date: 2026-12-03
Branch: `feature/applebys-money-films`
Source archive: `Mark_s_AI_v2590_BUILD_FIX_2.zip`

## Verified source inventory

The source-audit workflow inspected 720 archive entries and found 172 Dart files, including the original `lib/main.dart`, Film Creator, Film Creator project persistence, screenplay, Film Library, Project Dashboard, Project Details, Shot Cards, Dialogue Timeline and AI Film Assembler screens.

This confirms that the original screen source is present in the archive. It does **not** mean the current APK has those screens restored or that video generation has been verified.

## Root cause found in the current APK workflow

The workflow `.github/workflows/build-apk-v2591-hybrid-repair.yml` extracts the original archive, then runs a Python block titled “Repair corrupted Dart screens…”. That block unconditionally overwrites existing files in a 42-item `broken` list with generic placeholder widgets.

The affected paths are:

- `ai_film_assembler_screen.dart`
- `ai_shot_content_analysis_screen.dart`
- `dialogue_timeline_screen.dart`
- `favourite_films_screen.dart`
- `film_library_screen.dart`
- `final_master_archive_verify_screen.dart`
- `final_master_delivery_archive_screen.dart`
- `final_master_delivery_export_screen.dart`
- `final_master_delivery_manifest_screen.dart`
- `final_master_delivery_receipt_screen.dart`
- `final_master_delivery_screen.dart`
- `final_master_gate_screen.dart`
- `final_master_library_release_screen.dart`
- `final_master_lock_screen.dart`
- `final_master_release_catalog_screen.dart`
- `final_master_release_readiness_screen.dart`
- `final_master_release_record_screen.dart`
- `final_master_release_snapshot_screen.dart`
- `final_release_download_center_screen.dart`
- `generated_clip_review_summary_screen.dart`
- `new_project_template_screen.dart`
- `project_dashboard_screen.dart`
- `project_delete_screen.dart`
- `project_detail_screen.dart`
- `project_duplicate_screen.dart`
- `project_export_screen.dart`
- `project_favourite_screen.dart`
- `project_filter_screen.dart`
- `project_import_screen.dart`
- `project_lifecycle_screen.dart`
- `project_notes_screen.dart`
- `project_search_screen.dart`
- `project_sort_screen.dart`
- `project_tags_screen.dart`
- `recent_films_screen.dart`
- `release_build_center_screen.dart`
- `release_package_dashboard_screen.dart`
- `release_package_integrity_history_screen.dart`
- `released_film_verification_screen.dart`
- `server_connection_screen.dart`
- `shot_cards_screen.dart`
- `smart_clip_review_screen.dart`
- `timeline_audio_panel.dart`

The list contains 43 entries as written in the workflow (not 42); this count should be treated as the authoritative count after rechecking the workflow text. The block skips absent files, but for each present file it writes a generic Scaffold instead of preserving the original implementation.

## Connectivity issue confirmed in original source

Several original screens use the Android-emulator-only base URL `http://10.0.2.2:3000`, including:

- `film_creator_screen.dart`
- `project_dashboard_screen.dart`
- `project_detail_screen.dart`
- `ai_film_assembler_screen.dart`
- `approved_film_library_screen.dart` and its player

That address points to the host machine from an Android emulator; it is not a usable server address for a physical Samsung phone. The workflow also globally replaces occurrences of `10.0.2.2:3000/api/projects` with the non-HTTP string `offline://projects`. That is not, by itself, an implementation of offline persistence or a working API client. The project-save and project-load paths need a deliberate local-storage or configurable-backend design.

## Safe restoration plan

1. Preserve the original archive and keep the current branch as the repair workspace.
2. Remove the unconditional placeholder-generation step from the build workflow, but do not yet assume all 172 Dart files compile.
3. Compare each restored screen's imports, constructor parameters and navigation callers. Restore in dependency groups rather than blindly copying all files.
4. Run Dart formatting/analyser and targeted tests after each group; repair actual parser/type errors without replacing full screens with placeholders.
5. Introduce one explicit backend configuration contract: emulator URL for emulator testing, configurable HTTPS backend URL for a deployed service, and a real local persistence path where offline mode is claimed.
6. Build the APK only after source checks pass; then verify install/launch and exercise project creation, screenplay, scene generation, assembly, playback and Gallery export. A successful source audit or APK compile is not proof that AI video generation works.

## Current status

- Original archive audit: passed.
- Original screen source found: passed.
- Placeholder replacement identified: passed.
- Screen restoration: not yet performed.
- Physical-device backend connectivity: not yet fixed.
- APK build and end-to-end video output: not yet verified.
