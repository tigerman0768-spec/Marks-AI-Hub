#!/usr/bin/env python3
"""Read-only audit of the archived Flutter app before any restoration work."""
from pathlib import Path
from zipfile import ZipFile
import json, re

archive = Path("Mark_s_AI_v2590_BUILD_FIX_2.zip")
out = Path("audit")
out.mkdir(exist_ok=True)
with ZipFile(archive) as z:
    names = z.namelist()
    dart = [n for n in names if n.endswith(".dart") and "/lib/" in f"/{n}"]
    (out / "DART_FILE_INDEX.txt").write_text("\n".join(sorted(dart)) + "\n")
    wanted = []
    terms = ("main.dart", "film_creator", "film_library", "project_dashboard",
             "project_detail", "shot_cards", "dialogue_timeline",
             "ai_film_assembler", "scene_prompt", "screenplay", "local_video_studio")
    for n in dart:
        low = n.lower()
        if any(t in low for t in terms):
            wanted.append(n)
    with (out / "KEY_SOURCE_FILES.txt").open("w") as f:
        for n in sorted(wanted):
            f.write("\n" + "=" * 100 + "\nFILE: " + n + "\n" + "=" * 100 + "\n")
            try:
                f.write(z.read(n).decode("utf-8"))
            except UnicodeDecodeError:
                f.write("[not UTF-8 text]\n")
    pubspecs = [n for n in names if n.endswith("pubspec.yaml")]
    (out / "ARCHIVE_SUMMARY.json").write_text(json.dumps({
        "archive": str(archive),
        "entry_count": len(names),
        "dart_file_count": len(dart),
        "pubspec_paths": pubspecs,
        "key_source_paths": sorted(wanted),
        "read_only": True
    }, indent=2))
print(f"Audited {len(dart)} Dart files; captured {len(wanted)} key source files.")
