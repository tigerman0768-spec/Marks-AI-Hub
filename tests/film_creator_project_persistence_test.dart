import 'dart:io';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:marks_ai/film_creator_project.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  const channel = MethodChannel('plugins.flutter.io/path_provider');
  late Directory directory;

  setUp(() async {
    directory = await Directory.systemTemp.createTemp('marks_ai_projects_');
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(channel, (call) async {
      if (call.method == 'getApplicationDocumentsDirectory') {
        return directory.path;
      }
      return null;
    });
  });

  tearDown(() async {
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(channel, null);
    if (await directory.exists()) await directory.delete(recursive: true);
  });

  test('create, update, reload, resume and delete a film project', () async {
    final created = await FilmCreatorProject.create({
      'title': 'Forest Walk',
      'idea': 'A peaceful walk through a green forest.',
      'genre': 'Drama',
      'length': 5,
      'style': 'Cinematic',
      'aspectRatio': '16:9',
    });

    expect(created.id, isNotEmpty);
    expect((await FilmCreatorProject.all()).map((p) => p.id), contains(created.id));

    final updated = await created.save({
      'title': 'Forest Walk - revised',
      'idea': 'A dog walker enjoys the woodland trail.',
    });
    expect(updated, isNotNull);

    // Read from disk again, not from the in-memory project instance.
    final reopened = await FilmCreatorProject.resume(created.id);
    expect(reopened, isNotNull);
    expect(reopened!.title, 'Forest Walk - revised');
    expect(reopened.idea, 'A dog walker enjoys the woodland trail.');

    final storedFile = File('${directory.path}/mark_ai_film_projects.json');
    expect(await storedFile.exists(), isTrue);

    await FilmCreatorProject.delete(created.id);
    expect(await FilmCreatorProject.resume(created.id), isNull);
    expect((await FilmCreatorProject.all()).any((p) => p.id == created.id), isFalse);
  });
}
