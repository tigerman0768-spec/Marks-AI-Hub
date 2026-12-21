from pathlib import Path
import re

root = Path("app/lib")
def locate(name):
    hits = list(root.rglob(name))
    if len(hits) != 1:
        raise SystemExit(f"Expected one {name}, found {len(hits)}")
    return hits[0]

project = locate("film_creator_project.dart")
project.write_text("""import 'dart:convert';
import 'dart:io';
import 'package:path_provider/path_provider.dart';

class FilmCreatorProject {
  static const _fileName = 'mark_ai_film_projects.json';
  final Map<String, dynamic> state;
  FilmCreatorProject(this.state);

  String get id => state['id']?.toString() ?? '';
  String get title => state['title']?.toString() ?? 'Untitled Film';
  String get idea => state['idea']?.toString() ?? '';
  String get genre => state['genre']?.toString() ?? 'Drama';
  int get length => int.tryParse(state['length']?.toString() ?? '5') ?? 5;
  String get style => state['style']?.toString() ?? 'Cinematic';
  String get aspectRatio => state['aspectRatio']?.toString() ?? '16:9';

  static Future<File> _storageFile() async {
    final dir = await getApplicationDocumentsDirectory();
    return File('${dir.path}/$_fileName');
  }

  static Future<List<Map<String, dynamic>>> _readAll() async {
    final file = await _storageFile();
    if (!await file.exists()) return <Map<String, dynamic>>[];
    try {
      final decoded = jsonDecode(await file.readAsString());
      if (decoded is! List) return <Map<String, dynamic>>[];
      return decoded.whereType<Map>().map((e) => Map<String, dynamic>.from(e)).toList();
    } catch (_) {
      return <Map<String, dynamic>>[];
    }
  }

  static Future<void> _writeAll(List<Map<String, dynamic>> projects) async {
    final file = await _storageFile();
    final temp = File('${file.path}.tmp');
    await temp.writeAsString(jsonEncode(projects), flush: true);
    await temp.rename(file.path);
  }

  static Future<List<FilmCreatorProject>> all() async =>
      (await _readAll()).map(FilmCreatorProject.new).toList()
        ..sort((a, b) => (b.state['updatedAt'] ?? '').toString()
            .compareTo((a.state['updatedAt'] ?? '').toString()));

  static Future<FilmCreatorProject> create(Map<String, dynamic> values) async {
    final projects = await _readAll();
    final now = DateTime.now().toUtc().toIso8601String();
    final state = <String, dynamic>{
      ...values,
      'id': DateTime.now().microsecondsSinceEpoch.toString(),
      'createdAt': now,
      'updatedAt': now,
      'status': values['status'] ?? 'draft',
    };
    projects.add(state);
    await _writeAll(projects);
    return FilmCreatorProject(state);
  }

  static Future<FilmCreatorProject?> resume(String id) async {
    for (final item in await _readAll()) {
      if (item['id']?.toString() == id) return FilmCreatorProject(item);
    }
    return null;
  }

  Future<FilmCreatorProject?> save(Map<String, dynamic> changes) async {
    final projects = await _readAll();
    final index = projects.indexWhere((item) => item['id']?.toString() == id);
    if (index < 0) return null;
    final updated = <String, dynamic>{
      ...projects[index],
      ...changes,
      'id': id,
      'updatedAt': DateTime.now().toUtc().toIso8601String(),
    };
    projects[index] = updated;
    await _writeAll(projects);
    return FilmCreatorProject(updated);
  }

  static Future<void> delete(String id) async {
    final projects = await _readAll();
    projects.removeWhere((item) => item['id']?.toString() == id);
    await _writeAll(projects);
  }
}
""")

creator = locate("film_creator_screen.dart")
s = creator.read_text()
s = s.replace("import 'dart:convert';\n", "")
s = s.replace("import 'package:http/http.dart' as http;\n", "")
s = re.sub(r"  static const base='http://10\\.0\\.2\\.2:3000';\n", "", s)
start = s.index("  Future<void> _generateScreenplay() async {")
end = s.index("\n  Future<void> _save", start)
s = s[:start] + """  Future<void> _generateScreenplay() async {
    await _save(create: projectId == null);
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Your project is saved. Offline screenplay AI is not installed yet.')),
    );
  }
""" + s[end:]
start = s.index("  Future<void> _save({bool create=false}) async{")
end = s.index("\n  @override Widget build", start)
s = s[:start] + """  Future<void> _save({bool create=false}) async {
    if (saving) return;
    setState(() => saving = true);
    try {
      final body = <String, dynamic>{
        'title': title.text.trim().isEmpty ? 'Untitled Film' : title.text.trim(),
        'idea': idea.text.trim(),
        'genre': genre,
        'length': length,
        'style': style,
        'aspectRatio': aspect,
        'status': 'draft',
      };
      if (projectId == null || create) {
        final project = await FilmCreatorProject.create(body);
        projectId = project.id;
      } else {
        final saved = await FilmCreatorProject.resume(projectId!);
        if (saved == null) {
          final project = await FilmCreatorProject.create(body);
          projectId = project.id;
        } else {
          await saved.save(body);
        }
      }
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Project saved on this device')),
        );
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Could not save project: $e')),
        );
      }
    } finally {
      if (mounted) setState(() => saving = false);
    }
  }
""" + s[end:]
creator.write_text(s)

projects = locate("film_projects_screen.dart")
s = projects.read_text()
s = s.replace("import 'dart:convert';\n", "")
s = s.replace("import 'package:http/http.dart' as http;\n", "")
s = re.sub(r"  static const base='http://10\\.0\\.2\\.2:3000';\n", "", s)
start = s.index("  Future<void> load() async{")
end = s.index("\n  Future<void> createProject()", start)
s = s[:start] + """  Future<void> load() async {
    if (mounted) setState(() => loading = true);
    try {
      projects = (await FilmCreatorProject.all()).map((p) => p.state).toList();
    } catch (_) {
      projects = [];
    }
    if (mounted) setState(() => loading = false);
  }
""" + s[end:]
start = s.index("    await http.post(", s.index("  Future<void> createProject()"))
end = s.index("\n    await load();", start)
s = s[:start] + """    await FilmCreatorProject.create({'title': title, 'status': 'draft'});""" + s[end:]
s = s.replace("if(ok==true){await http.delete(Uri.parse('$base/api/projects/${p['id']}'));await load();}",
              "if (ok == true) { await FilmCreatorProject.delete(p['id'].toString()); await load(); }")
projects.write_text(s)

# Strip any residual original server request code if whitespace or prior repairs changed formatting.
for path in (creator, projects):
    data = path.read_text()
    data = data.replace("import 'package:http/http.dart' as http;\\n", "")
    data = data.replace("import 'dart:convert';\\n", "")
    data = data.replace('10.0.2.2:3000', '')
    data = re.sub(r"^\\s*static const base\\s*=\\s*'http://10\\.0\\.2\\.2:3000';\\s*", "", data, flags=re.M)
    data = re.sub(r"^\s*final r\s*=\s*await http\.(?:get|post|put|delete)\([^;]*;\s*", "", data, flags=re.M)
    data = re.sub(r"^\s*await http\.(?:get|post|put|delete)\([^;]*;\s*", "", data, flags=re.M)
    path.write_text(data)

for path in (project, creator, projects):
    data = path.read_text()
    if '10.0.2.2:3000' in data or any(token in data for token in ('http.get(', 'http.post(', 'http.put(', 'http.delete(')):
        raise SystemExit(f"Server dependency remains in {path}: " + ", ".join(x for x in ["10.0.2.2:3000","http.get(","http.post(","http.put(","http.delete("] if x in data))
print("Patched local JSON persistence in the original project model and screens.")
