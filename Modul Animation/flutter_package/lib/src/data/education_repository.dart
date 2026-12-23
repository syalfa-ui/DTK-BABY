import 'dart:convert';

import 'package:flutter/services.dart';

import '../models/article.dart';
import '../models/catalog.dart';
import '../models/json_utils.dart';
import '../models/narration.dart';
import '../models/video.dart';

/// Loads the module's JSON content from the package assets and caches it.
class EducationRepository {
  EducationRepository({AssetBundle? bundle, this.packageName = 'bumiliy_education'}) : _bundle = bundle ?? rootBundle;

  static final EducationRepository shared = EducationRepository();

  static const String catalogPath = 'assets/education/catalog/education_catalog.json';
  static const String glossaryPath = 'assets/education/glossary/GLS-01.json';

  final AssetBundle _bundle;

  /// Package name used for asset keys ('packages/<name>/...'). Set to null-like
  /// empty string only when the content is bundled by the app itself.
  final String packageName;

  EducationCatalog? _catalog;
  List<GlossaryTerm>? _glossary;
  final Map<String, Article> _articles = <String, Article>{};
  final Map<String, VideoMeta> _videos = <String, VideoMeta>{};
  final Map<String, NarrationTrack> _narrations = <String, NarrationTrack>{};

  String assetKey(String relativePath) => packageName.isEmpty ? relativePath : 'packages/$packageName/$relativePath';

  Future<String> text(String relativePath) => _bundle.loadString(assetKey(relativePath));

  Future<dynamic> _decode(String relativePath) async => jsonDecode(await text(relativePath));

  Future<Json> _json(String relativePath) async => Map<String, dynamic>.from(await _decode(relativePath) as Map);

  Future<EducationCatalog> catalog() async => _catalog ??= EducationCatalog.fromJson(await _json(catalogPath));

  Future<Article> article(ArticleEntry entry) async {
    final file = entry.file;
    if (file == null) throw StateError('Article ${entry.id} has no content file');
    return _articles[entry.id] ??= Article.fromJson(await _json(file));
  }

  Future<VideoMeta> video(VideoEntry entry) async {
    final file = entry.metaFile;
    if (file == null) throw StateError('Video ${entry.id} has no metadata file');
    return _videos[entry.id] ??= VideoMeta.fromJson(await _json(file));
  }

  /// Narration package: assets/education/<folder>/<id>/<id>.{mp3,words.json,paragraphs.json,meta.json}
  Future<NarrationTrack> narration(String id, {String folder = 'narration'}) async {
    final cached = _narrations[id];
    if (cached != null) return cached;
    final base = 'assets/education/$folder/$id/$id';
    final words = await _json('$base.words.json');
    final parasRaw = await _decode('$base.paragraphs.json');
    final paras = parasRaw is List
        ? parasRaw.whereType<Map>().map((e) => Map<String, dynamic>.from(e)).toList(growable: false)
        : const <Json>[];
    final meta = await _json('$base.meta.json');
    final track = NarrationTrack.fromJson(id, '$base.mp3', words, paras, jStr(meta, 'ai_voice_label', 'Suara narasi dibuat dengan AI.'));
    _narrations[id] = track;
    return track;
  }

  Future<List<GlossaryTerm>> glossary() async {
    final cached = _glossary;
    if (cached != null) return cached;
    final j = await _json(glossaryPath);
    final list = jObjList(j, 'entries').map(GlossaryTerm.fromJson).where((g) => g.term.isNotEmpty).toList(growable: false);
    _glossary = list;
    return list;
  }
}
