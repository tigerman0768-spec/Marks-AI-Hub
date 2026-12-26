from pathlib import Path

lib = Path("app/lib")

def replace_once(name, old, new):
    p = lib / name
    if not p.exists():
        return
    s = p.read_text()
    if old in s:
        p.write_text(s.replace(old, new, 1))
        print("Repaired", name)
    else:
        print("Pattern not found:", name)

# These screens ended their nested widget trees one parenthesis too early.
replace_once("project_favourite_screen.dart", "label:Text(favourite?'REMOVE FAVOURITE':'ADD TO FAVOURITES'))]));}", "label:Text(favourite?'REMOVE FAVOURITE':'ADD TO FAVOURITES'))])));}")
replace_once("project_import_screen.dart", "label:Text(busy?'IMPORTING...':'IMPORT PROJECT'))]));}", "label:Text(busy?'IMPORTING...':'IMPORT PROJECT'))])));}")
replace_once("project_lifecycle_screen.dart", "child:Text(busy?'SAVING...':'SAVE LIFECYCLE'))]);}", "child:Text(busy?'SAVING...':'SAVE LIFECYCLE'))]));}")
replace_once("project_tags_screen.dart", "child:Text(busy?'SAVING...':'SAVE TAGS'))]));}", "child:Text(busy?'SAVING...':'SAVE TAGS'))])));}")
replace_once("project_detail_screen.dart", "child:const Text('Retry'))]));", "child:const Text('Retry'))])));")
replace_once("generated_clip_review_summary_screen.dart", "      ])))\n    ]);}", "      ])))\n    ]));}")
replace_once("timeline_audio_panel.dart", "      ]));", "      ])));")
