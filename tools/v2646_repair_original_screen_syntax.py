from pathlib import Path
import re

lib = Path("app/lib")
changed = []

# Repair the malformed setState blocks repeated across the Final Master workflow.
for p in lib.glob("final_master_*.dart"):
    s = p.read_text()
    original = s
    s = s.replace("setState(() { busy = true);", "setState(() { busy = true; });")
    s = re.sub(
        r"setState\(\(\)=>\s*(\w+)\s*=\s*(.*?)\s*;\s*busy\s*=\s*false;\s*\}\);",
        r"setState(() { \1 = \2; busy = false; });",
        s,
    )
    if s != original:
        p.write_text(s)
        changed.append(p.name)

# Restore the missing closing delimiters in the original screens.
repairs = {
    "ai_film_assembler_screen.dart": [
        ("        ])));", "        ]))));"),
    ],
    "film_library_screen.dart": [
        ("     ]));\n    }));", "     ])));\n    }));"),
    ],
    "favourite_films_screen.dart": [
        ("\n}\n", "\n"),
    ],
    "new_project_template_screen.dart": [
        ("\n}\n", "\n"),
    ],
    "dialogue_timeline_screen.dart": [
        ("$base/api/projects/$projectId/screenplay/extract-dialogue", "$base/api/projects/$widget.projectId/screenplay/extract-dialogue"),
        ("$base/api/projects/$projectId/dialogue/acting-direction", "$base/api/projects/$widget.projectId/dialogue/acting-direction"),
    ],
}
for name, pairs in repairs.items():
    p = lib / name
    if not p.exists():
        continue
    s = p.read_text()
    original = s
    for old, new in pairs:
        s = s.replace(old, new)
    if name == "dialogue_timeline_screen.dart" and not s.rstrip().endswith("}"):
        s = s.rstrip() + "\n}\n"
    if s != original:
        p.write_text(s)
        changed.append(name)

# Remove the invalid Wrap parameter from the Film Projects list.
p = lib / "film_projects_screen.dart"
if p.exists():
    s = p.read_text().replace("Wrap(mainAxisSize:MainAxisSize.min,children:", "Wrap(children:")
    s = s.replace("Wrap(mainAxisSize: MainAxisSize.min, children:", "Wrap(children:")
    p.write_text(s)

print("Applied source-preserving fixes to:", ", ".join(sorted(set(changed))))
