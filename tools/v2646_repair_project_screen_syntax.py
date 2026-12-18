from pathlib import Path

lib = Path("app/lib")

redundant = [
    "project_delete_screen.dart", "project_duplicate_screen.dart",
    "project_export_screen.dart", "project_filter_screen.dart",
    "project_notes_screen.dart", "project_search_screen.dart",
    "project_sort_screen.dart", "project_tags_screen.dart",
    "recent_films_screen.dart", "server_connection_screen.dart",
]
for name in redundant:
    p = lib / name
    if not p.exists():
        continue
    lines = p.read_text().splitlines()
    if lines and lines[-1].strip() == "}":
        lines.pop()
        p.write_text("\n".join(lines) + "\n")
        print("Removed redundant final class brace:", name)

p = lib / "project_export_screen.dart"
if p.exists():
    s = p.read_text().replace("Text('Export \"$title\"'", "Text('Export \"\${widget.title}\"'")
    p.write_text(s)

p = lib / "film_library_screen.dart"
if p.exists():
    s = p.read_text().replace("    }));\n  ]));", "    })),\n  ]));")
    p.write_text(s)

p = lib / "project_dashboard_screen.dart"
if p.exists():
    s = p.read_text()
    old = "child:Text('CONTINUE'))]))))\n   ]));"
    new = "child:Text('CONTINUE'))]))))])\n   ]));"
    if old in s:
        s = s.replace(old, new)
    p.write_text(s)
