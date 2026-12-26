#!/usr/bin/env python3
"""Install YouTube-ready export profiles and publishing checks into Mark's AI."""
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
APP=ROOT/"app"
if not (APP/"pubspec.yaml").is_file(): APP=ROOT
if not (APP/"pubspec.yaml").is_file(): raise SystemExit("Flutter app not found")
lib=APP/"lib"; test=APP/"test"
lib.mkdir(parents=True,exist_ok=True); test.mkdir(parents=True,exist_ok=True)

dart=r'''/// YouTube export presets and pre-publish checks for Mark's AI.
/// These are export specifications; an encoder must still implement them.
enum YouTubeVideoFormat { landscape, shorts }

class YouTubeExportProfile {
  final YouTubeVideoFormat format;
  final int width, height, framesPerSecond;
  final String videoCodec, audioCodec, container, aspectRatio;
  final int audioSampleRateHz;
  final String audioChannels;
  const YouTubeExportProfile({
    required this.format, required this.width, required this.height,
    required this.framesPerSecond, required this.videoCodec,
    required this.audioCodec, required this.container,
    required this.aspectRatio, required this.audioSampleRateHz,
    required this.audioChannels,
  });

  static const landscape = YouTubeExportProfile(
    format: YouTubeVideoFormat.landscape, width: 1920, height: 1080,
    framesPerSecond: 30, videoCodec: 'H.264', audioCodec: 'AAC',
    container: 'MP4', aspectRatio: '16:9',
    audioSampleRateHz: 48000, audioChannels: 'stereo',
  );

  static const shorts = YouTubeExportProfile(
    format: YouTubeVideoFormat.shorts, width: 1080, height: 1920,
    framesPerSecond: 30, videoCodec: 'H.264', audioCodec: 'AAC',
    container: 'MP4', aspectRatio: '9:16',
    audioSampleRateHz: 48000, audioChannels: 'stereo',
  );

  Map<String,dynamic> toJson()=>{
    'format':format.name,'width':width,'height':height,
    'framesPerSecond':framesPerSecond,'videoCodec':videoCodec,
    'audioCodec':audioCodec,'container':container,
    'aspectRatio':aspectRatio,'audioSampleRateHz':audioSampleRateHz,
    'audioChannels':audioChannels,
  };
}

class YouTubePublishCheck {
  final String id, label, explanation;
  final bool required;
  const YouTubePublishCheck(this.id,this.label,this.explanation,
      {this.required=true});
}

class YouTubePublishingChecklist {
  static const checks=<YouTubePublishCheck>[
    YouTubePublishCheck('original_value','Original value',
      'This video has its own story, useful information, commentary or creative perspective.'),
    YouTubePublishCheck('rights','Media rights',
      'Every clip, image, voice and sound has permission or a suitable licence for this use.'),
    YouTubePublishCheck('music','Music rights',
      'Music and sound effects are original or cleared for YouTube use; retain licence evidence.'),
    YouTubePublishCheck('thumbnail','Custom thumbnail',
      'Thumbnail accurately represents the video and is readable on a phone.'),
    YouTubePublishCheck('title','Accurate title',
      'Title describes the actual video without misleading claims.'),
    YouTubePublishCheck('description','Description',
      'Description explains the video and credits third-party assets where required.'),
    YouTubePublishCheck('captions','Captions',
      'Captions are present and checked for accuracy.'),
    YouTubePublishCheck('disclosure','Synthetic media disclosure',
      'Check whether realistic altered or synthetic content requires YouTube disclosure.'),
    YouTubePublishCheck('final_review','Final playback review',
      'Watch the exported MP4 and check picture, sound, cuts and ending before upload.'),
  ];

  static List<String> missingRequired(Set<String> completed) =>
      checks.where((c)=>c.required && !completed.contains(c.id))
          .map((c)=>c.id).toList(growable:false);
}
'''
(lib/"youtube_export_profile.dart").write_text(dart,encoding="utf-8")

tests=r'''import 'package:flutter_test/flutter_test.dart';
import '../lib/youtube_export_profile.dart';

void main(){
 group('YouTube export profiles',(){
  test('landscape profile is 1080p 16:9 MP4',(){
   final p=YouTubeExportProfile.landscape;
   expect(p.width,1920); expect(p.height,1080);
   expect(p.aspectRatio,'16:9'); expect(p.container,'MP4');
   expect(p.videoCodec,'H.264'); expect(p.audioCodec,'AAC');
   expect(p.audioSampleRateHz,48000);
  });
  test('Shorts profile is vertical 9:16',(){
   final p=YouTubeExportProfile.shorts;
   expect(p.width,1080); expect(p.height,1920);
   expect(p.aspectRatio,'9:16');
  });
  test('publishing checklist flags missing rights and original value',(){
   expect(YouTubePublishingChecklist.missingRequired(<String>{}),
      containsAll(['original_value','rights','music','final_review']));
   expect(YouTubePublishingChecklist.missingRequired(
      YouTubePublishingChecklist.checks.map((c)=>c.id).toSet()),isEmpty);
  });
 });
}
'''
(test/"youtube_export_profile_test.dart").write_text(tests,encoding="utf-8")
print("Installed YouTube landscape/Shorts export profiles and publishing checklist.")
print("These profiles specify output settings; they do not themselves encode an MP4.")
