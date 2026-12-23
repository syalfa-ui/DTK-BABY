import 'dart:convert';
import 'dart:io';

import 'package:bumiliy_education/bumiliy_education.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('word lookup follows the final audio timestamps of ART-B07', () {
    const base = 'assets/education/narration/ART-B07/ART-B07';
    final words = Map<String, dynamic>.from(jsonDecode(File('$base.words.json').readAsStringSync()) as Map);
    final paras = (jsonDecode(File('$base.paragraphs.json').readAsStringSync()) as List)
        .map((e) => Map<String, dynamic>.from(e as Map))
        .toList();
    final t = NarrationTrack.fromJson('ART-B07', '$base.mp3', words, paras, 'Suara narasi dibuat dengan AI.');
    expect(t.words, isNotEmpty);
    expect(File(t.audioFile).existsSync(), isTrue);
    expect(t.wordAt(t.words.first.startMs - 1), -1);
    for (var i = 0; i < t.words.length; i += 7) {
      expect(t.wordAt(t.words[i].startMs), i);
    }
    expect(t.wordAt(t.words.last.endMs + 5000), t.words.length - 1);
    for (var i = 1; i < t.words.length; i++) {
      expect(t.words[i].startMs, greaterThanOrEqualTo(t.words[i - 1].startMs));
    }
    expect(t.paragraphOf(0), 0);
  });

  test('every article marked AUDIO_READY has a complete narration whose words stay inside the audio', () {
    final cat = EducationCatalog.fromJson(
        Map<String, dynamic>.from(jsonDecode(File('assets/education/catalog/education_catalog.json').readAsStringSync()) as Map));
    final ready = cat.articles.where((a) => a.audioStatus == 'AUDIO_READY').toList();
    expect(ready, isNotEmpty);
    for (final a in ready) {
      final id = a.narrationId ?? a.id;
      final base = 'assets/education/narration/$id/$id';
      for (final ext in ['mp3', 'words.json', 'paragraphs.json', 'meta.json']) {
        expect(File('$base.$ext').existsSync(), isTrue, reason: '$base.$ext');
      }
      final meta = Map<String, dynamic>.from(jsonDecode(File('$base.meta.json').readAsStringSync()) as Map);
      final durationMs = ((meta['duration_s'] as num) * 1000).round();
      final words = Map<String, dynamic>.from(jsonDecode(File('$base.words.json').readAsStringSync()) as Map);
      final paras = (jsonDecode(File('$base.paragraphs.json').readAsStringSync()) as List)
          .map((e) => Map<String, dynamic>.from(e as Map))
          .toList();
      final t = NarrationTrack.fromJson(id, '$base.mp3', words, paras, 'Suara narasi dibuat dengan AI.');
      expect(t.words, isNotEmpty, reason: id);
      for (var i = 1; i < t.words.length; i++) {
        expect(t.words[i].startMs, greaterThanOrEqualTo(t.words[i - 1].startMs), reason: '$id word $i');
      }
      expect(t.words.last.endMs, lessThanOrEqualTo(durationMs), reason: id);
      expect(meta['ai_voice_label'], isNotNull, reason: id);
    }
  });

  test('articles still in production show no player', () {
    final cat = EducationCatalog.fromJson(
        Map<String, dynamic>.from(jsonDecode(File('assets/education/catalog/education_catalog.json').readAsStringSync()) as Map));
    for (final a in cat.articles.where((a) => a.audioStatus != 'AUDIO_READY')) {
      expect(a.narrationId, isNull, reason: a.id);
    }
  });
}
