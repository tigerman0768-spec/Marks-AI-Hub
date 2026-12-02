# Applebys Money Films — progress checkpoint

Date: 2026-12-02
Repository: tigerman0768-spec/Marks-AI-Hub
Working branch: feature/applebys-money-films

## Completed and committed
- `docs/APPLEBYS_MONEY_FILMS_MODE.md`: feature specification for a dedicated Applebys money-video mode that preserves the existing film workflows.
- `docs/APPLEBYS_MONEY_FILMS_EXISTING_PIPELINE.md`: inspection notes on the existing backend video-generation pipeline and its requirements.
- `samples/applebys_five_pound_a_day_film.json`: five-scene, 30-second vertical Facebook Reels storyboard, British-English narration and captions, Applebys brand end card, and checked calculation (£5 x 365 = £1,825).
- `docs/APPLEBYS_MONEY_FILMS_SOURCE_INTEGRATION_AUDIT.md`: records that the current build workflow replaces many broken original screens with compile-safe placeholders; requires source restoration and verification before integrating the feature.
- `tools/audit_flutter_archive.py`: read-only script to extract an index and key Flutter source files from the archived ZIP.
- `.github/workflows/applebys-flutter-source-audit.yml`: GitHub Actions workflow to run that audit and upload its report.

## Important status / limitations
- All work above is committed to the feature branch.
- The new source-audit workflow has been committed but its run and uploaded report have NOT yet been verified.
- The ZIP archive has not yet been unpacked and its Dart files have not yet been inspected.
- Applebys Money Films is NOT yet integrated into the Flutter app.
- No new APK has been built for this feature.
- A successful compile alone is not sufficient: restore the real original screens, then connect the storyboard to the existing project/generation/assembly pipeline.
- Keep script-only, local motion/slideshow, and provider-backed AI generation clearly distinguished. Provider-backed generation needs valid credentials and may incur charges.
- Final acceptance must include a real MP4 validated with ffprobe, in-app playback, and permission-aware save to Android Gallery.

## Next action
Verify the GitHub Actions run for `.github/workflows/applebys-flutter-source-audit.yml`, download/read the `Applebys-Flutter-Source-Audit` artifact, inspect the original key Dart screens and identify safe restoration candidates before making app changes.

## Relevant links
- [Feature specification](https://github.com/tigerman0768-spec/Marks-AI-Hub/blob/feature/applebys-money-films/docs/APPLEBYS_MONEY_FILMS_MODE.md)
- [Pipeline inspection](https://github.com/tigerman0768-spec/Marks-AI-Hub/blob/feature/applebys-money-films/docs/APPLEBYS_MONEY_FILMS_EXISTING_PIPELINE.md)
- [Five-scene storyboard](https://github.com/tigerman0768-spec/Marks-AI-Hub/blob/feature/applebys-money-films/samples/applebys_five_pound_a_day_film.json)
- [Source integration audit](https://github.com/tigerman0768-spec/Marks-AI-Hub/blob/feature/applebys-money-films/docs/APPLEBYS_MONEY_FILMS_SOURCE_INTEGRATION_AUDIT.md)
- [Source audit workflow](https://github.com/tigerman0768-spec/Marks-AI-Hub/blob/feature/applebys-money-films/.github/workflows/applebys-flutter-source-audit.yml)
