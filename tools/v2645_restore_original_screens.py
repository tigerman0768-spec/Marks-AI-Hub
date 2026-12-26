from pathlib import Path
import re

lib = Path("app/lib")
if not lib.exists():
    lib = Path("lib")

# Restore the original final-master actions: update the result and busy state
# inside a single setState callback instead of a malformed arrow expression.
for p in lib.glob("final_master_*.dart"):
    source = p.read_text()
    fixed, count = re.subn(
        r"setState\(\(\)=>\s*(\w+)\s*=\s*(.*?)\s+as\s+Map<String,dynamic>\?;\s*busy=false\);",
        r"setState(() { \1 = \2 as Map<String,dynamic>?; busy = false; });",
        source,
        flags=re.S,
    )
    if count:
        p.write_text(fixed)
        print(f"Fixed {p.name}: {count} state update(s)")

# Close the Scaffold constructor in the original assembler screen.
p = lib / "ai_film_assembler_screen.dart"
if p.exists():
    s = p.read_text()
    s2 = s.replace("         ])));\n   }", "         ]))));\n   }")
    if s2 != s:
        p.write_text(s2)
        print("Fixed ai_film_assembler_screen.dart Scaffold closure")

# Close the Card around the film-library InkWell.
p = lib / "film_library_screen.dart"
if p.exists():
    s = p.read_text()
    s2 = s.replace("      ]));\n     }));", "      ])));\n     }));")
    if s2 != s:
        p.write_text(s2)
        print("Fixed film_library_screen.dart Card closure")
