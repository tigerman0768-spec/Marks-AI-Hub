from pathlib import Path
lib = Path("app/lib")

def edit(name, fn):
    p = lib / name
    if not p.exists():
        print("Missing", name)
        return
    old = p.read_text()
    new = fn(old)
    if new != old:
        p.write_text(new)
        print("Updated", name)
    else:
        print("No change", name)

# Remove the extra terminator after the ReorderableListView expression.
edit("dialogue_timeline_screen.dart",
     lambda s: s.replace("        }));\n  );\n}", "        }));\n}"))

# Close both ListView and Scaffold after the mapped release-file cards.
edit("final_release_download_center_screen.dart",
     lambda s: s.replace("    }),if(message.isNotEmpty)Padding(padding:const EdgeInsets.only(top:12),child:Text(message))]);",
                        "    }),if(message.isNotEmpty)Padding(padding:const EdgeInsets.only(top:12),child:Text(message))]));"))

# Correct the history screen's final ternary/list/scaffold closure.
edit("release_package_integrity_history_screen.dart",
     lambda s: s.replace("})]:const SizedBox());", "})]));"))

# Rebuild the end of Shot Cards build method with valid Column/ListView closures.
def fix_shot(s):
    old = "      })),]),\n    ));"
    new = "      })),\n      ]));"
    return s.replace(old, new)
edit("shot_cards_screen.dart", fix_shot)

# Final render queue: named style arguments and a clean completed-state button group.
def fix_queue(s):
    s=s.replace("style=Theme.of(context).textTheme.titleLarge", "style:Theme.of(context).textTheme.titleLarge")
    s=s.replace("style=Theme.of(context).textTheme.headlineSmall", "style:Theme.of(context).textTheme.headlineSmall")
    s=s.replace("""      if('${j['status']??''}'=='completed')
        FilledButton.icon(
          onPressed: () async {
            final r=await http.get(Uri.parse('$base/api/final-render/jobs/${widget.jobId}/result'));
            if(!context.mounted)return;
            final d=Map<String,dynamic>.from(jsonDecode(r.body));
            showDialog(context:context,builder:(_)=>AlertDialog(
              title:const Text('Final Film Ready'),
              content:Text('Output: ${d['outputPath'] ?? 'Unavailable'}'),
              actions:[TextButton(onPressed:()=>Navigator.pop(context),child:const Text('OK'))],
            ));
          },
          icon:const Icon(Icons.play_circle),label:const Text('VIEW FINAL FILM'),
        const SizedBox(height:8),
        FilledButton.icon(
          onPressed:()=>Navigator.push(context,MaterialPageRoute(
            builder:(_)=>FinalFilmPlayerScreen(jobId:widget.jobId,title:widget.title))),
          icon:const Icon(Icons.play_circle_fill),label:const Text('PLAY FINAL FILM'),
        ),
        ),""",
"""      if('${j['status']??''}'=='completed') ...[
        FilledButton.icon(
          onPressed: () async {
            final r=await http.get(Uri.parse('$base/api/final-render/jobs/${widget.jobId}/result'));
            if(!context.mounted)return;
            final d=Map<String,dynamic>.from(jsonDecode(r.body));
            showDialog(context:context,builder:(_)=>AlertDialog(
              title:const Text('Final Film Ready'),
              content:Text('Output: ${d['outputPath'] ?? 'Unavailable'}'),
              actions:[TextButton(onPressed:()=>Navigator.pop(context),child:const Text('OK'))],
            ));
          },
          icon:const Icon(Icons.play_circle),label:const Text('VIEW FINAL FILM'),
        ),
        const SizedBox(height:8),
        FilledButton.icon(
          onPressed:()=>Navigator.push(context,MaterialPageRoute(
            builder:(_)=>FinalFilmPlayerScreen(jobId:widget.jobId,title:widget.title))),
          icon:const Icon(Icons.play_circle_fill),label:const Text('PLAY FINAL FILM'),
        ),
      ],""")
    return s
edit("final_render_queue_aware_screen.dart", fix_queue)

# Keep the HTTP response in scope only where it is used; navigate after a successful response.
def fix_plan(s):
    s=s.replace("  Future<void> _startVideoGeneration() async {\n    try {",
                "  Future<void> _startVideoGeneration() async {\n    var started = false;\n    try {")
    s=s.replace("      if (!mounted) return;\n      ScaffoldMessenger.of(context).showSnackBar(",
                "      if (!mounted) return;\n      started = r.statusCode < 300;\n      ScaffoldMessenger.of(context).showSnackBar(")
    s=s.replace("      if (r.statusCode < 300 && mounted) {",
                "    }\n    if (started && mounted) {")
    s=s.replace("      }\n    }\n  }\n\n\n  @override Widget build",
                "    }\n  }\n\n\n  @override Widget build")
    return s
edit("production_plan_review_screen.dart", fix_plan)

# The screen title is a widget property.
edit("project_export_screen.dart",
     lambda s: s.replace("Text('Export “$title”'", "Text('Export “${widget.title}”'"))

# A missing numeric fallback must use ?? rather than boolean ||.
edit("real_clip_generation_screen.dart",
     lambda s: s.replace("double.tryParse(duration.text)||5", "double.tryParse(duration.text) ?? 5"))

# Release Build Center: make nullable map values explicit and parenthesize conditions.
def fix_build(s):
    s=s.replace("Icon(d?['configured']==true?Icons.cloud_done:Icons.cloud_off)",
                "Icon((d?['configured']==true)?Icons.cloud_done:Icons.cloud_off)")
    s=s.replace("Text(d?['configured']==true?'GitHub Actions configured':'GitHub Actions not configured')",
                "Text((d?['configured']==true)?'GitHub Actions configured':'GitHub Actions not configured')")
    s=s.replace("Text(d?['message']??'':'—')", "Text(d?['message']?.toString() ?? '—')")
    s=s.replace("Text(d?['version']??'v2570')", "Text(d?['version']?.toString() ?? 'v2570')")
    s=s.replace("onPressed:d?['configured']==true&&!dispatching?dispatch:null",
                "onPressed:((d?['configured']==true)&&!dispatching)?dispatch:null")
    return s
edit("release_build_center_screen.dart", fix_build)

# Flutter ListTile uses a named contentPadding parameter.
edit("release_package_dashboard_screen.dart",
     lambda s: s.replace("contentPadding=EdgeInsets.zero", "contentPadding:EdgeInsets.zero"))

# Nullable progress values need a fallback before division.
edit("smart_one_click_final_render_screen.dart",
     lambda s: s.replace("(progress!['progress'] as num?)?.toDouble().clamp(0,100)/100",
                        "(((progress!['progress'] as num?)?.toDouble() ?? 0).clamp(0,100))/100"))

# Avoid collision between the launch method and the stored launch response.
def fix_launch(s):
    s=s.replace("Map<String, dynamic>? launch;", "Map<String, dynamic>? launchResult;")
    s=s.replace("        launch = jsonDecode(r.body)", "        launchResult = jsonDecode(r.body)")
    s=s.replace("if (launch != null)", "if (launchResult != null)")
    s=s.replace("launch!['", "launchResult!['")
    return s
edit("video_generation_launch_screen.dart", fix_launch)
