from pathlib import Path
lib = Path("app/lib")

# These three arrow-build methods already close their classes on the same line.
for name in ["project_favourite_screen.dart", "project_import_screen.dart", "project_lifecycle_screen.dart"]:
    p = lib / name
    if p.exists():
        lines = p.read_text().splitlines()
        if lines and lines[-1].strip() == "}":
            lines.pop()
            p.write_text("\n".join(lines) + "\n")
            print("Removed duplicate trailing brace:", name)

p = lib / "dialogue_timeline_screen.dart"
if p.exists():
    s = p.read_text().replace("/api/projects/$projectId/", "/api/projects/${widget.projectId}/")
    s = s.replace("        });\n}", "        });\n  );\n}")
    p.write_text(s)
    print("Fixed dialogue project references and Scaffold closure")

p = lib / "release_build_center_screen.dart"
if p.exists():
    s = p.read_text().replace("      ]);\n  }\n}", "      ]));\n  }\n}")
    p.write_text(s)

p = lib / "ai_shot_content_analysis_screen.dart"
if p.exists():
    s = p.read_text()
    if s.endswith("])]);}}\n"):
        s = s[:-len("])]);}}\n")] + "])]));}}\n"
    elif s.endswith("])]);}}"):
        s = s[:-len("])]);}}")] + "])]));}}"
    p.write_text(s)

p = lib / "smart_clip_review_screen.dart"
if p.exists():
    s = p.read_text().replace("        }))\n  );", "        }))])\n  );")
    p.write_text(s)

p = lib / "project_dashboard_screen.dart"
if p.exists():
    s = p.read_text()
    target = "child:const Text('CONTINUE'))]))))\n   ]));"
    if target in s:
        s = s.replace(target, "child:const Text('CONTINUE'))]))))])\n   ]));", 1)
        print("Closed dashboard Wrap children")
    p.write_text(s)
