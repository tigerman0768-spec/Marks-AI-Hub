#!/usr/bin/env python3
"""Install the first YouTube/Facebook time-lapse Shorts episode pack."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
APP=ROOT/"app"
if not (APP/"pubspec.yaml").is_file(): APP=ROOT
if not (APP/"pubspec.yaml").is_file(): raise SystemExit("Flutter app not found")
lib=APP/"lib"; test=APP/"test"
lib.mkdir(parents=True,exist_ok=True); test.mkdir(parents=True,exist_ok=True)
(lib/"timelapse_shorts_episode.dart").write_text(SOURCE,encoding="utf-8")
(test/"timelapse_shorts_episode_test.dart").write_text(TESTS,encoding="utf-8")
print("Installed the 75-second construction time-lapse Shorts episode pack.")
print("This creates a production brief and metadata, not rendered video footage.")

SOURCE=r'''/// First original short-form episode pack for Mark's AI.
/// This is a content brief; it does not generate or encode video frames.
class ShortSceneBeat {
  final int startSecond, durationSeconds;
  final String title, visual, camera, sound;
  const ShortSceneBeat({required this.startSecond,required this.durationSeconds,
    required this.title,required this.visual,required this.camera,required this.sound});
  int get endSecond=>startSecond+durationSeconds;
}
class TimeLapseShortEpisode {
  final String seriesTitle, episodeTitle, openingHook, closingQuestion;
  final int durationSeconds;
  final List<ShortSceneBeat> beats;
  final List<String> youtubeTitles, facebookCaptions, hashtags;
  const TimeLapseShortEpisode({required this.seriesTitle,required this.episodeTitle,
    required this.openingHook,required this.closingQuestion,required this.durationSeconds,
    required this.beats,required this.youtubeTitles,required this.facebookCaptions,
    required this.hashtags});
  static const firstBuild=TimeLapseShortEpisode(
    seriesTitle:'Time-Lapse Builds',
    episodeTitle:'From Empty Plot to Dream Home',
    durationSeconds:75,
    openingHook:'This empty plot is about to become a beautiful home. Watch the transformation.',
    closingQuestion:'Would you live in this house? What would you change?',
    beats:[
      ShortSceneBeat(startSecond:0,durationSeconds:3,title:'Show the payoff first',
        visual:'A striking glimpse of the completed modern home, then a quick rewind-style cut to the empty plot.',
        camera:'Fast but smooth reveal; keep the house clearly readable on a phone.',
        sound:'One clean impact followed by a short reverse-sweep transition.'),
      ShortSceneBeat(startSecond:3,durationSeconds:7,title:'The empty plot',
        visual:'Wide view of the untouched plot at dawn, with boundaries and surroundings visible.',
        camera:'Locked vertical establishing shot with a gentle push-in.',
        sound:'Natural morning ambience; music begins quietly.'),
      ShortSceneBeat(startSecond:10,durationSeconds:8,title:'Groundwork',
        visual:'Survey markings appear; workers prepare the site and machinery arrives.',
        camera:'Stable elevated three-quarter view; show clear progress between moments.',
        sound:'Subtle machinery and tool sounds beneath a steady beat.'),
      ShortSceneBeat(startSecond:18,durationSeconds:9,title:'Foundations',
        visual:'Excavation, reinforcement and concrete foundations progress in believable order.',
        camera:'Fixed time-lapse viewpoint; avoid impossible jumps in site layout.',
        sound:'Low construction ambience; music gains pace.'),
      ShortSceneBeat(startSecond:27,durationSeconds:12,title:'Structure rises',
        visual:'Walls, floors and roof structure rise stage by stage; cranes and workers remain consistent.',
        camera:'Vertical crane-up or locked wide time-lapse; keep the full building in frame.',
        sound:'Rhythmic construction sounds synchronised to visible progress.'),
      ShortSceneBeat(startSecond:39,durationSeconds:12,title:'Windows and exterior',
        visual:'Roofing, cladding, windows and doors are installed; the home takes its final shape.',
        camera:'Smooth lateral move with a few close details, maintaining the same architecture.',
        sound:'Fitting sounds and a brighter musical lift.'),
      ShortSceneBeat(startSecond:51,durationSeconds:12,title:'Finishing touches',
        visual:'Landscaping, paths, driveway and exterior lighting are completed.',
        camera:'Match the earlier viewpoint so viewers can compare before and after.',
        sound:'Gentle outdoor ambience; music approaches its resolution.'),
      ShortSceneBeat(startSecond:63,durationSeconds:12,title:'Final reveal and question',
        visual:'Return to the opening angle at golden hour; reveal the finished home and hold long enough to appreciate it.',
        camera:'Slow pull-back, then a steady final frame with clear space for captions.',
        sound:'Music resolves cleanly; no abrupt cut-off.'),
    ],
    youtubeTitles:[
      'Empty Plot to Dream Home in 75 Seconds!',
      'Watch This House Get Built From Scratch',
      'The Transformation Is Incredible!',
    ],
    facebookCaptions:[
      'From an empty plot to a beautiful home! Which stage was your favourite? Would you live here?',
      'Watch this build come together from the ground up. What would you change about the finished house?',
    ],
    hashtags:['#TimeLapseBuild','#Construction','#DreamHome','#BuildingProgress','#HomeTransformation','#Shorts'],
  );
  int get totalPlannedSeconds=>beats.fold(0,(sum,beat)=>sum+beat.durationSeconds);
  bool get hasContinuousTimeline=>beats.isNotEmpty &&
    beats.first.startSecond==0 &&
    beats.every((beat,index)=>index==0 || beat.startSecond==beats[index-1].endSecond) &&
    beats.last.endSecond==durationSeconds;
  Map<String,Object> toPublishingBrief()=>{
    'series':seriesTitle,'episode':episodeTitle,'durationSeconds':durationSeconds,
    'openingHook':openingHook,'closingQuestion':closingQuestion,
    'youtubeTitles':youtubeTitles,'facebookCaptions':facebookCaptions,
    'hashtags':hashtags,'timeline':beats.map((b)=>{'startSecond':b.startSecond,
      'durationSeconds':b.durationSeconds,'title':b.title,'visual':b.visual,
      'camera':b.camera,'sound':b.sound}).toList(),
    'videoGenerated':false,
  };
}
'''
TESTS=r'''import 'package:flutter_test/flutter_test.dart';
import '../lib/timelapse_shorts_episode.dart';
void main(){
 group('First time-lapse Shorts episode',(){
  final episode=TimeLapseShortEpisode.firstBuild;
  test('75-second timeline is continuous and complete',(){
   expect(episode.durationSeconds,75);
   expect(episode.totalPlannedSeconds,75);
   expect(episode.hasContinuousTimeline,isTrue);
   expect(episode.beats,hasLength(8));
  });
  test('opens with a hook and ends with a comment question',(){
   expect(episode.openingHook,contains('empty plot'));
   expect(episode.closingQuestion,contains('?'));
   expect(episode.youtubeTitles,hasLength(3));
   expect(episode.facebookCaptions,hasLength(2));
   expect(episode.hashtags,contains('#Shorts'));
  });
  test('publishing brief does not falsely claim video was generated',(){
   expect(episode.toPublishingBrief()['videoGenerated'],isFalse);
  });
 });
}
'''
