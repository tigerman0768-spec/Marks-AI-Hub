from pathlib import Path
lib = Path("app/lib")

def edit(name, fn):
    p = lib / name
    if p.exists():
        old = p.read_text()
        new = fn(old)
        if new != old:
            p.write_text(new)
            print("Repaired", name)

# Rebuild the malformed collection row as a normal mapped widget list.
def fix_download(s):
    start = s.find("for(final raw in (d['items'] as List? ?? const [])){")
    if start < 0: return s
    end = s.find(",if(message.isNotEmpty)", start)
    if end < 0: return s
    replacement = """...(d['items'] as List? ?? const []).map((raw) {
      final item = Map<String,dynamic>.from(raw as Map);
      final available = item['available'] == true;
      return Card(child: ListTile(
        leading: Icon(available ? Icons.check_circle : Icons.cloud_off),
        title: Text(item['label']?.toString() ?? 'File'),
        subtitle: Text(available ? size(item['info']?['bytes']) : 'Not available'),
        trailing: FilledButton(
          onPressed: available && busyId == null ? () => downloadAndShare(item) : null,
          child: busyId == item['id']
            ? const SizedBox(width:18,height:18,child:CircularProgressIndicator(strokeWidth:2))
            : const Text('Download'),
        ),
      ));
    })"""
    return s[:start] + replacement + s[end:]

edit("final_release_download_center_screen.dart", fix_download)

# The original dashboard's final mapped Card/ListTile/Wrap had unbalanced closers.
def fix_dashboard(s):
    start = s.find("    ...ps.map((p)=>Card(")
    end = s.find("\n   ]));", start)
    if start < 0 or end < 0: return s
    block = """    ...ps.map((p) => Card(
      child: ListTile(
        leading: const Icon(Icons.movie),
        title: Text(p['title'] ?? 'Untitled Film'),
        subtitle: Text('${p['status'] ?? 'draft'} • ${p['genre'] ?? 'Drama'} • ${p['length'] ?? 5} min'),
        trailing: Wrap(spacing: 0, children: [
          IconButton(icon: const Icon(Icons.star_border), onPressed: () => Navigator.push(c, MaterialPageRoute(builder: (_) => ProjectFavouriteScreen(projectId: p['id'], title: p['title'] ?? 'Untitled Film')))),
          IconButton(icon: const Icon(Icons.download), onPressed: () => Navigator.push(c, MaterialPageRoute(builder: (_) => ProjectExportScreen(projectId: p['id'], title: p['title'] ?? 'Untitled Film')))),
          IconButton(icon: const Icon(Icons.copy), onPressed: () => Navigator.push(c, MaterialPageRoute(builder: (_) => ProjectDuplicateScreen(projectId: p['id'], title: p['title'] ?? 'Untitled Film')))),
          IconButton(icon: const Icon(Icons.delete_outline), onPressed: () => showDialog(context: c, builder: (dialogContext) => AlertDialog(
            title: const Text('Delete project?'),
            content: Text(p['title'] ?? 'Untitled Film'),
            actions: [
              TextButton(onPressed: () => Navigator.pop(dialogContext), child: const Text('CANCEL')),
              FilledButton(onPressed: () async {
                Navigator.pop(dialogContext);
                final changed = await Navigator.push<bool>(c, MaterialPageRoute(builder: (_) => ProjectDeleteScreen(projectId: p['id'], title: p['title'] ?? 'Untitled Film')));
                if (changed == true) load();
              }, child: const Text('CONTINUE')),
            ],
          ))),
        ]),
      ),
    )), """
    return s[:start] + block + s[end:]

edit("project_dashboard_screen.dart", fix_dashboard)

# Add missing Scaffold close in two release dashboards.
edit("release_package_dashboard_screen.dart", lambda s: s.replace("\n    ]);\n  }\n}", "\n    ]));\n  }\n}", 1))

# Correct nullable map indexing and close the spread map expression.
def fix_history(s):
    s=s.replace("final d=data;", "final d=data ?? <String,dynamic>{};")
    s=s.replace("d?['error']", "d['error']").replace("d?['title']", "d['title']").replace("d?['count']", "d['count']").replace("d?['history']", "d['history']")
    s=s.replace("})]:const SizedBox());", "})]:const SizedBox());")
    # Close the ListView and Scaffold: ternary branch list requires ]), then Scaffold ).
    if s.endswith("})]:const SizedBox());\n  }\n}\n"):
        pass
    return s
edit("release_package_integrity_history_screen.dart", fix_history)

# Fix setState callback in release verification.
def fix_verification(s):
    s=s.replace("setState(()=>verification=b['verification'] as Map<String,dynamic>?;busy=false);",
                "setState(() { verification = b['verification'] as Map<String,dynamic>?; busy = false; });")
    return s
edit("released_film_verification_screen.dart", fix_verification)

# Close the Expanded/ListView and Scaffold expression in shot cards.
edit("shot_cards_screen.dart", lambda s: s.replace("      })),]) ;", "      })),]),"))
# Ensure the final Scaffold call is closed after the Column children list.
def fix_shot(s):
    if s.rstrip().endswith("})),]),\n  }\n}"):
        s=s.replace("      })),]),\n  }", "      })),]),\n    ));\n  }")
    return s
edit("shot_cards_screen.dart", fix_shot)

# Dialogue timeline: close the ListView.builder/Expanded/Column/Scaffold nesting.
def fix_dialogue(s):
    s=s.replace("        });\n  );\n}", "        }));\n  );\n}")
    return s
edit("dialogue_timeline_screen.dart", fix_dialogue)

# Close the final missing call in AI shot analysis.
def fix_ai(s):
    s=s.replace("confidence']}')));}))]);}}", "confidence']}')));}))]));}}")
    return s
edit("ai_shot_content_analysis_screen.dart", fix_ai)
