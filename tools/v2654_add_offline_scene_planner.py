#!/usr/bin/env python3
"""Install the deterministic, network-free scene planner into Mark's AI."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"
if not (APP / "pubspec.yaml").is_file(): APP = ROOT
if not (APP / "pubspec.yaml").is_file(): raise SystemExit("Flutter app not found")
lib, tests = APP / "lib", APP / "test"
lib.mkdir(parents=True, exist_ok=True); tests.mkdir(parents=True, exist_ok=True)
source = r'''/// Deterministic local scene planning. No network or provider calls.
class OfflineFilmScene {
  final int number, durationSeconds;
  final String title, visualPrompt, cameraDirection, continuityNotes, audioDirection;
  const OfflineFilmScene({required this.number, required this.title,
    required this.durationSeconds, required this.visualPrompt,
    required this.cameraDirection, required this.continuityNotes,
    required this.audioDirection});
  Map<String, dynamic> toJson() => {'number':number,'title':title,
    'durationSeconds':durationSeconds,'prompt':visualPrompt,
    'cameraDirection':cameraDirection,'continuityNotes':continuityNotes,
    'audioDirection':audioDirection};
}
class OfflineFilmPlan {
  final String originalPrompt, visualStyle;
  final int targetDurationSeconds;
  final List<OfflineFilmScene> scenes;
  const OfflineFilmPlan({required this.originalPrompt,
    required this.targetDurationSeconds, required this.visualStyle,
    required this.scenes});
  int get plannedDurationSeconds => scenes.fold(0,(sum,s)=>sum+s.durationSeconds);
  Map<String,dynamic> toJson()=>{'source':'offline_rule_based_planner',
    'networkRequired':false,'originalPrompt':originalPrompt,
    'targetDurationSeconds':targetDurationSeconds,'visualStyle':visualStyle,
    'scenes':scenes.map((s)=>s.toJson()).toList()};
}
class OfflineScenePlanner {
  static OfflineFilmPlan create({required String prompt, required int durationMinutes}) {
    final idea=prompt.trim();
    if(idea.isEmpty) throw ArgumentError.value(prompt,'prompt','Describe the film first.');
    if(durationMinutes<1 || durationMinutes>180) {
      throw RangeError.range(durationMinutes,1,180,'durationMinutes');
    }
    final lower=idea.toLowerCase();
    final animated=_has(lower,const ['cartoon','animation','animated','anime','stop motion']);
    final construction=_has(lower,const ['construction','building site',
      'building being built','house being built','skyscraper','crane','foundations']);
    final style=animated
      ? 'Animated, following the user requested animation style'
      : 'Photorealistic live-action, natural materials and physically plausible motion';
    final beats=construction?_construction:_general;
    final total=durationMinutes*60, base=total~/beats.length, remainder=total%beats.length;
    final scenes=<OfflineFilmScene>[];
    for(var i=0;i<beats.length;i++) {
      final beat=beats[i];
      final visual=idea+'. '+beat.visual+' '+style+'. Scene '+(i+1).toString()+
        ' of '+beats.length.toString()+'. Maintain subject identity, location, design, '+
        'materials, wardrobe, weather progression and time-of-day continuity.';
      scenes.add(OfflineFilmScene(number:i+1,title:beat.title,
        durationSeconds:base+(i<remainder?1:0),visualPrompt:visual,
        cameraDirection:beat.camera,continuityNotes:beat.continuity,
        audioDirection:beat.audio));
    }
    return OfflineFilmPlan(originalPrompt:idea,targetDurationSeconds:total,
      visualStyle:style,scenes:List.unmodifiable(scenes));
  }
  static bool _has(String value,List<String> terms)=>terms.any(value.contains);
}
class _Beat {
  final String title,visual,camera,continuity,audio;
  const _Beat(this.title,this.visual,this.camera,this.continuity,this.audio);
}
const List<_Beat> _construction=[
 _Beat('The empty site','Show the untouched plot and surroundings before work begins.',
 'Wide aerial establishing view, then a slow stable push towards the site.',
 'Lock plot boundaries, neighbouring buildings, horizon and weather.',
 'Open-air ambience, distant birds and restrained musical introduction.'),
 _Beat('Survey and preparation','Surveyors mark the ground; workers prepare the site and machinery arrives.',
 'Ground-level tracking shot followed by a measured crane reveal.',
 'Keep worker clothing, machine colours and site layout consistent.',
 'Survey equipment, footsteps, reversing beeps and low machinery ambience.'),
 _Beat('Excavation','Excavators remove soil and form the building footprint; spoil is carried away.',
 'Wide side-on time-lapse viewpoint with a gradual controlled push-in.',
 'Excavation follows the same footprint and orientation.',
 'Engine and earth-moving sounds under a steady rhythmic music bed.'),
 _Beat('Foundations','Workers install reinforcement, formwork and concrete foundations.',
 'Medium-wide locked camera, then close details of construction work.',
 'Foundation dimensions and position remain fixed in later scenes.',
 'Concrete pour, tools and site ambience; music builds gently.'),
 _Beat('Structure rising','The frame, floors and main structural elements rise progressively.',
 'Low-angle crane-up showing the structure growing in believable stages.',
 'Preserve floor count, structural grid, proportions and crane positions.',
 'Metalwork, machinery and a gradual increase in musical energy.'),
 _Beat('Exterior and interior work','Walls, windows, roof and interior finishes are completed in logical order.',
 'Smooth lateral tracking shot with selected close-up construction details.',
 'Keep window placement, roofline, façade materials and design unchanged.',
 'Tools, fitting sounds and a confident, forward-moving score.'),
 _Beat('Completed building reveal','Reveal the finished building, cleared site and completed surroundings.',
 'Slow cinematic pull-back and gentle rise, ending on a stable hero wide shot.',
 'The final building matches the structure established in earlier scenes.',
 'Site ambience settles; music resolves with a warm cinematic finish.')
];
const List<_Beat> _general=[
 _Beat('Establishing the world','Introduce the setting, atmosphere and main subject clearly.',
 'Wide establishing shot with a slow, stable camera move.',
 'Establish subject identity, clothing, location and lighting.',
 'Natural environmental ambience and a subtle musical opening.'),
 _Beat('The beginning','Show the subject beginning the central action or journey.',
 'Medium-wide tracking shot with motivated movement.',
 'Preserve identity, props, direction of travel and spatial layout.',
 'Footsteps or relevant action sounds with gentle music.'),
 _Beat('Developing action','Show the main action developing through clear visual details.',
 'Alternate a steady medium shot with a deliberate detail shot.',
 'Keep movement physically plausible and avoid sudden changes.',
 'Layer realistic action sounds beneath the score.'),
 _Beat('A change or discovery','Introduce the important change, discovery or emotional turning point.',
 'Slow push-in to the subject, keeping the background coherent.',
 'The subject and environment match the preceding scene.',
 'A restrained musical lift and clear environmental sound.'),
 _Beat('The central moment','Show the strongest, most important moment of the story.',
 'Confident cinematic movement, maintaining readable action.',
 'Preserve geography, screen direction and established visual style.',
 'Fuller musical emphasis with synchronised action sound.'),
 _Beat('Resolution','Show the outcome and allow the action to settle naturally.',
 'Smooth follow-through into a composed medium-wide shot.',
 'Resolve earlier action without changing character or location details.',
 'Music begins to resolve; ambience remains natural.'),
 _Beat('Final image','End on a memorable, clear image that completes the idea.',
 'Gentle pull-back or slow rise, finishing on a steady frame.',
 'Maintain continuity through the final frame; no unexplained additions.',
 'Natural ambience and a clean musical ending.')
];
'''
(lib / "offline_scene_planner.dart").write_text(source, encoding="utf-8")
test_source = r'''import 'package:flutter_test/flutter_test.dart';
import '../lib/offline_scene_planner.dart';
void main() {
 group('OfflineScenePlanner',(){
  test('five-minute construction plan has exact timing',(){
   final p=OfflineScenePlanner.create(prompt:'Photoreal construction site from empty ground to finished building',durationMinutes:5);
   expect(p.scenes,hasLength(7)); expect(p.plannedDurationSeconds,300);
   expect(p.targetDurationSeconds,300); expect(p.scenes.first.title,'The empty site');
   expect(p.scenes.last.title,'Completed building reveal');
   expect(p.toJson()['networkRequired'],isFalse);
  });
  test('respects explicitly requested animation style',(){
   final p=OfflineScenePlanner.create(prompt:'A colourful cartoon adventure',durationMinutes:1);
   expect(p.visualStyle,contains('Animated')); expect(p.plannedDurationSeconds,60);
  });
  test('plans a general forest walk',(){
   final p=OfflineScenePlanner.create(prompt:'A person walking a dog through a peaceful forest',durationMinutes:3);
   expect(p.scenes,hasLength(7)); expect(p.plannedDurationSeconds,180);
   expect(p.originalPrompt,contains('walking a dog'));
  });
  test('rejects empty prompts and invalid durations',(){
   expect(()=>OfflineScenePlanner.create(prompt:' ',durationMinutes:5),throwsArgumentError);
   expect(()=>OfflineScenePlanner.create(prompt:'A film',durationMinutes:0),throwsRangeError);
   expect(()=>OfflineScenePlanner.create(prompt:'A film',durationMinutes:181),throwsRangeError);
  });
 });
}
'''
(tests / "offline_scene_planner_test.dart").write_text(test_source, encoding="utf-8")
print("Installed lib/offline_scene_planner.dart and test/offline_scene_planner_test.dart")
print("This deterministic planner is not neural model inference.")
