from pathlib import Path
p = Path("app/lib/production_plan_review_screen.dart")
if not p.exists():
    raise SystemExit("ProductionPlanReviewScreen not found")
s = p.read_text()
old = """      }
    }
  }


  @override
  Widget build(BuildContext context) {"""
new = """      }
    }


  @override
  Widget build(BuildContext context) {"""
if old not in s:
    raise SystemExit("Expected extra class-closing brace pattern not found; refusing unsafe edit")
p.write_text(s.replace(old, new, 1))
print("Restored build(), state fields, getters and generation handler to ProductionPlanReviewScreen State class")
