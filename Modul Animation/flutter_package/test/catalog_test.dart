import 'dart:convert';
import 'dart:io';

import 'package:bumiliy_education/bumiliy_education.dart';
import 'package:flutter_test/flutter_test.dart';

Map<String, dynamic> readJson(String path) => Map<String, dynamic>.from(jsonDecode(File(path).readAsStringSync()) as Map);

void main() {
  final cat = EducationCatalog.fromJson(readJson('assets/education/catalog/education_catalog.json'));

  test('catalog keeps the 28 canonical articles and 20 video topics', () {
    expect(cat.articles.length, 28);
    expect(cat.videos.length, 20);
    expect(cat.articles.map((a) => a.id).toSet().length, 28);
    expect(cat.videos.map((v) => v.id).toSet().length, 20);
  });

  test('protocol-gated items stay blocked and hidden', () {
    for (final id in <String>['ART-C07', 'ART-C08', 'ART-C09', 'ART-C12']) {
      expect(cat.article(id)!.availability, Availability.blocked, reason: id);
      expect(cat.isVisibleArticle(id, researchParticipant: true), isFalse, reason: id);
    }
    for (final id in <String>['VTOP-C05', 'VTOP-C06', 'VTOP-C07', 'VTOP-C09']) {
      expect(cat.video(id)!.availability, Availability.blocked, reason: id);
      expect(cat.isVisibleVideo(id, researchParticipant: true), isFalse, reason: id);
    }
  });

  test('restricted items are listed only in clinical review mode', () {
    for (final a in cat.articles.where((a) => a.availability == Availability.blocked && a.file != null)) {
      expect(cat.isVisibleArticle(a.id, researchParticipant: false), isFalse, reason: a.id);
      expect(cat.isVisibleArticle(a.id, researchParticipant: false, reviewMode: true), isTrue, reason: a.id);
      expect(a.publicationStatus, 'RESTRICTED_PROTOCOL_GATED', reason: a.id);
    }
  });

  test('restricted videos are listed only in clinical review mode and their files exist', () {
    for (final v in cat.videos.where((v) => v.availability == Availability.blocked && v.metaFile != null)) {
      expect(cat.isVisibleVideo(v.id, researchParticipant: true), isFalse, reason: v.id);
      expect(cat.isVisibleVideo(v.id, researchParticipant: false, reviewMode: true), isTrue, reason: v.id);
      expect(v.publicationStatus, 'RESTRICTED_PROTOCOL_GATED', reason: v.id);
      final meta = VideoMeta.fromJson(readJson(v.metaFile!));
      expect(File(meta.videoFile).existsSync(), isTrue, reason: meta.videoFile);
      expect(File(meta.subtitleFile!).existsSync(), isTrue, reason: meta.subtitleFile);
    }
  });

  test('research-mode guide is shown only to research participants', () {
    expect(cat.article('ART-B10')!.availability, Availability.researchOnly);
    expect(cat.isVisibleArticle('ART-B10', researchParticipant: false), isFalse);
    expect(cat.isVisibleArticle('ART-B10', researchParticipant: true), isTrue);
  });

  test('videos that are not rendered yet are pending, hidden and have no files', () {
    for (final v in cat.videos.where((v) => v.availability == Availability.pending)) {
      expect(v.metaFile, isNull, reason: v.id);
      expect(cat.isVisibleVideo(v.id, researchParticipant: true), isFalse, reason: v.id);
    }
  });

  test('every listed file exists', () {
    for (final a in cat.articles.where((a) => a.file != null)) {
      expect(File(a.file!).existsSync(), isTrue, reason: a.file);
      if (a.thumbnail != null) expect(File(a.thumbnail!).existsSync(), isTrue, reason: a.thumbnail);
      final art = Article.fromJson(readJson(a.file!));
      expect(art.id, a.id);
      expect(art.blocks, isNotEmpty);
      for (final b in art.blocks.whereType<FigureBlock>()) {
        expect(File(b.file).existsSync(), isTrue, reason: b.file);
      }
      if (art.hero != null) expect(File(art.hero!.file).existsSync(), isTrue, reason: art.hero!.file);
    }
    for (final v in cat.videos.where((v) => v.availability == Availability.available)) {
      final meta = VideoMeta.fromJson(readJson(v.metaFile!));
      expect(File(meta.videoFile).existsSync(), isTrue, reason: meta.videoFile);
      expect(File(meta.subtitleFile!).existsSync(), isTrue, reason: meta.subtitleFile);
      expect(File(v.poster!).existsSync(), isTrue, reason: v.poster);
      expect(meta.quizzes.length, 2, reason: v.id);
      var last = 0;
      for (final q in meta.quizzes) {
        expect(q.timestampMs, greaterThan(last));
        expect(q.timestampMs, lessThan(meta.durationMs));
        expect(q.options.map((o) => o.id), contains(q.correctOptionId));
        last = q.timestampMs;
      }
    }
  });

  test('article pages carry no draft label in their displayed text', () {
    for (final a in cat.articles.where((a) => a.file != null)) {
      final art = Article.fromJson(readJson(a.file!));
      final shown = <String>[art.title, art.deck];
      for (final b in art.blocks) {
        if (b is ParagraphBlock) shown.add(b.text);
        if (b is LeadBlock) shown.add(b.text);
        if (b is CalloutBlock) shown.add(b.text);
      }
      for (final t in shown) {
        expect(t.toUpperCase().contains('NEEDS CLINICAL REVIEW'), isFalse, reason: a.id);
        expect(t.contains('[S'), isFalse, reason: '${a.id}: source marker left in text');
      }
    }
  });
}
