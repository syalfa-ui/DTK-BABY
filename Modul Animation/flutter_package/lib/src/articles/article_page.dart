import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';

import '../animations/body_map.dart';
import '../animations/jaundice_timeline.dart';
import '../audio/narration_bar.dart';
import '../host/education_host.dart';
import '../models/article.dart';
import '../models/catalog.dart';
import '../videos/video_page.dart';
import '../widgets/safety_note.dart';

/// Clean editorial article page. Review status stays in metadata and is not shown.
class ArticlePage extends StatefulWidget {
  const ArticlePage({super.key, required this.entry});

  final ArticleEntry entry;

  @override
  State<ArticlePage> createState() => _ArticlePageState();
}

class _ArticlePageState extends State<ArticlePage> {
  Future<(Article, EducationCatalog)>? _future;
  final ScrollController _scroll = ScrollController();
  bool _marked = false;

  @override
  void initState() {
    super.initState();
    _scroll.addListener(_onScroll);
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final repo = context.edu.repository;
    _future ??= _load(repo.article(widget.entry), repo.catalog());
  }

  static Future<(Article, EducationCatalog)> _load(Future<Article> a, Future<EducationCatalog> c) async => (await a, await c);

  void _onScroll() {
    if (_marked || !_scroll.hasClients) return;
    final m = _scroll.position;
    if (m.maxScrollExtent > 0 && m.pixels >= m.maxScrollExtent * 0.9) {
      _marked = true;
      context.edu.progress.markArticleRead(widget.entry.id);
    }
  }

  @override
  void dispose() {
    _scroll.removeListener(_onScroll);
    _scroll.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final p = context.eduPalette;
    return Scaffold(
      backgroundColor: p.background,
      body: FutureBuilder<(Article, EducationCatalog)>(
        future: _future,
        builder: (context, snap) {
          if (snap.hasError) {
            return Center(child: Text('Artikel belum dapat dibuka.', style: TextStyle(color: p.text)));
          }
          final data = snap.data;
          if (data == null) return const Center(child: CircularProgressIndicator());
          return _content(data.$1, data.$2);
        },
      ),
    );
  }

  Widget _content(Article a, EducationCatalog cat) {
    final p = context.eduPalette;
    final scope = context.edu;
    final repo = scope.repository;
    final research = scope.host.isResearchParticipant;
    final review = scope.host.isClinicalReviewMode;
    final hero = a.hero;
    final relatedArticles = a.related
        .where((id) => id != a.id && cat.isVisibleArticle(id, researchParticipant: research, reviewMode: review))
        .map(cat.article)
        .whereType<ArticleEntry>()
        .toList();
    final videos = <String>{...widget.entry.pairedVideoIds, ...a.related.where((id) => id.startsWith('VTOP-'))}
        .where((id) => cat.isVisibleVideo(id, researchParticipant: research, reviewMode: review))
        .map(cat.video)
        .whereType<VideoEntry>()
        .toList();
    return CustomScrollView(controller: _scroll, slivers: <Widget>[
      SliverAppBar(
        pinned: true,
        expandedHeight: hero == null ? null : 230,
        backgroundColor: p.background,
        foregroundColor: p.text,
        flexibleSpace: hero == null
            ? null
            : FlexibleSpaceBar(
                background: Stack(fit: StackFit.expand, children: <Widget>[
                  Image.asset(hero.file, package: repo.packageName.isEmpty ? null : repo.packageName, fit: BoxFit.cover),
                  if (hero.credit.isNotEmpty)
                    Align(
                      alignment: Alignment.bottomRight,
                      child: Container(
                        margin: const EdgeInsets.all(8),
                        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                        decoration: BoxDecoration(color: Colors.black.withValues(alpha: 0.45), borderRadius: BorderRadius.circular(8)),
                        child: Text(hero.credit, style: const TextStyle(color: Colors.white, fontSize: 10)),
                      ),
                    ),
                ]),
              ),
      ),
      SliverPadding(
        padding: const EdgeInsets.fromLTRB(20, 16, 20, 32),
        sliver: SliverList(
          delegate: SliverChildListDelegate(<Widget>[
            Text(a.title, style: TextStyle(fontSize: 24, height: 1.2, fontWeight: FontWeight.w900, color: p.text)),
            const SizedBox(height: 8),
            if (a.deck.isNotEmpty) Text(a.deck, style: TextStyle(fontSize: 15.5, height: 1.45, color: p.text.withValues(alpha: 0.8))),
            const SizedBox(height: 10),
            Row(children: <Widget>[
              Icon(Icons.schedule_rounded, size: 16, color: p.text.withValues(alpha: 0.6)),
              const SizedBox(width: 4),
              Text('${a.readMinutes} menit baca', style: TextStyle(fontSize: 12.5, color: p.text.withValues(alpha: 0.7))),
            ]),
            const SizedBox(height: 14),
            if (a.narrationId != null) ...<Widget>[NarrationBar(narrationId: a.narrationId!), const SizedBox(height: 16)],
            ...a.blocks.map((b) => _block(b, a)),
            const SizedBox(height: 8),
            for (final w in interactiveFor(a.id)) Padding(padding: const EdgeInsets.only(bottom: 16), child: w),
            if (a.glossary.isNotEmpty) _glossarySection(a),
            if (videos.isNotEmpty) _videosSection(videos),
            if (relatedArticles.isNotEmpty) _relatedSection(relatedArticles),
            const SizedBox(height: 12),
            const SafetyNote(),
            const SizedBox(height: 16),
            if (a.references.isNotEmpty) _sources(a),
          ]),
        ),
      ),
    ]);
  }

  Widget _block(ArticleBlock b, Article a) {
    final p = context.eduPalette;
    final body = TextStyle(fontSize: 16, height: 1.6, color: p.text);
    switch (b) {
      case LeadBlock(:final text):
        return Padding(
          padding: const EdgeInsets.only(bottom: 14),
          child: GlossaryText(text, a.glossary, style: body.copyWith(fontSize: 17, fontWeight: FontWeight.w600)),
        );
      case HeadingBlock(:final text, :final level):
        return Padding(
          padding: const EdgeInsets.only(top: 10, bottom: 8),
          child: Text(text, style: TextStyle(fontSize: level <= 2 ? 20 : 17, fontWeight: FontWeight.w900, color: p.text)),
        );
      case ParagraphBlock(:final text):
        return Padding(padding: const EdgeInsets.only(bottom: 12), child: GlossaryText(text, a.glossary, style: body));
      case CalloutBlock(:final text, :final title):
        return Container(
          margin: const EdgeInsets.only(bottom: 14),
          padding: const EdgeInsets.all(14),
          decoration: BoxDecoration(
            color: p.soft.withValues(alpha: 0.6),
            borderRadius: BorderRadius.circular(16),
            border: Border(left: BorderSide(color: p.primary, width: 4)),
          ),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
            if (title != null) Text(title, style: TextStyle(fontWeight: FontWeight.w900, color: p.text)),
            GlossaryText(text, a.glossary, style: body.copyWith(fontSize: 15)),
          ]),
        );
      case ListBlock(:final items, :final title):
        return Padding(
          padding: const EdgeInsets.only(bottom: 12),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
            if (title != null) Text(title, style: TextStyle(fontWeight: FontWeight.w800, color: p.text)),
            ...items.map((t) => Padding(
                  padding: const EdgeInsets.only(bottom: 6),
                  child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
                    Padding(padding: const EdgeInsets.only(top: 9, right: 10), child: Icon(Icons.circle, size: 7, color: p.primary)),
                    Expanded(child: GlossaryText(t, a.glossary, style: body)),
                  ]),
                )),
          ]),
        );
      case ChecklistBlock(:final items, :final title):
        return _Checklist(storageKey: '${a.id}.$title', title: title, items: items);
      case final FigureBlock f:
        return _figure(f);
      case InteractiveBlock(widget: final name):
        return interactiveWidget(name) ?? const SizedBox.shrink();
    }
  }

  Widget _figure(FigureBlock f) {
    final p = context.eduPalette;
    final repo = context.edu.repository;
    final pkg = repo.packageName.isEmpty ? null : repo.packageName;
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
        GestureDetector(
          onTap: () => showDialog<void>(
            context: context,
            builder: (_) => Dialog(
              insetPadding: const EdgeInsets.all(12),
              child: InteractiveViewer(maxScale: 5, child: Image.asset(f.file, package: pkg, semanticLabel: f.alt)),
            ),
          ),
          child: ClipRRect(
            borderRadius: BorderRadius.circular(16),
            child: Container(color: Colors.white, child: Image.asset(f.file, package: pkg, semanticLabel: f.alt, fit: BoxFit.contain)),
          ),
        ),
        const SizedBox(height: 6),
        if (f.caption.isNotEmpty) Text(f.caption, style: TextStyle(fontSize: 13, height: 1.4, color: p.text.withValues(alpha: 0.75))),
        if (f.credit.isNotEmpty) Text(f.credit, style: TextStyle(fontSize: 11, color: p.text.withValues(alpha: 0.55))),
      ]),
    );
  }

  Widget _sectionTitle(String t) {
    final p = context.eduPalette;
    return Padding(
      padding: const EdgeInsets.only(top: 8, bottom: 8),
      child: Text(t, style: TextStyle(fontSize: 18, fontWeight: FontWeight.w900, color: p.text)),
    );
  }

  Widget _glossarySection(Article a) {
    final p = context.eduPalette;
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
      _sectionTitle('Istilah penting'),
      Wrap(
        spacing: 8,
        runSpacing: 8,
        children: a.glossary
            .map((g) => ActionChip(
                  backgroundColor: p.soft,
                  label: Text(g.term, style: TextStyle(color: p.text, fontWeight: FontWeight.w700)),
                  onPressed: () => showGlossarySheet(context, g),
                ))
            .toList(),
      ),
      const SizedBox(height: 12),
    ]);
  }

  Widget _videosSection(List<VideoEntry> vids) {
    final p = context.eduPalette;
    final repo = context.edu.repository;
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
      _sectionTitle('Tonton videonya'),
      ...vids.map((v) => Card(
            color: p.surface,
            elevation: 0,
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
            child: ListTile(
              leading: v.poster == null
                  ? Icon(Icons.play_circle_fill_rounded, color: p.primary, size: 36)
                  : ClipRRect(
                      borderRadius: BorderRadius.circular(8),
                      child: Image.asset(v.poster!, package: repo.packageName.isEmpty ? null : repo.packageName, width: 40, height: 64, fit: BoxFit.cover),
                    ),
              title: Text(v.title, style: TextStyle(fontWeight: FontWeight.w800, color: p.text)),
              subtitle: Text('Video animasi · ${(v.durationMs / 1000).round()} detik · dengan kuis'),
              onTap: () => pushEducationPage<void>(context, EducationVideoPage(entry: v), name: 'edu/video/${v.id}'),
            ),
          )),
      const SizedBox(height: 8),
    ]);
  }

  Widget _relatedSection(List<ArticleEntry> list) {
    final p = context.eduPalette;
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
      _sectionTitle('Baca juga'),
      ...list.map((e) => ListTile(
            contentPadding: EdgeInsets.zero,
            leading: Icon(Icons.menu_book_rounded, color: p.primary),
            title: Text(e.title, style: TextStyle(fontWeight: FontWeight.w700, color: p.text)),
            trailing: const Icon(Icons.chevron_right_rounded),
            onTap: () => pushEducationPage<void>(context, ArticlePage(entry: e), name: 'edu/article/${e.id}'),
          )),
    ]);
  }

  Widget _sources(Article a) {
    final p = context.eduPalette;
    return Theme(
      data: Theme.of(context).copyWith(dividerColor: Colors.transparent),
      child: ExpansionTile(
        tilePadding: EdgeInsets.zero,
        title: Text('Sumber', style: TextStyle(fontWeight: FontWeight.w900, color: p.text)),
        children: a.references
            .map((r) => Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: SelectableText(
                    '${r.author}. ${r.title}${r.year.isNotEmpty ? ' (${r.year})' : ''}.${r.url.isNotEmpty ? '\n${r.url}' : ''}',
                    style: TextStyle(fontSize: 12.5, height: 1.4, color: p.text.withValues(alpha: 0.8)),
                  ),
                ))
            .toList(),
      ),
    );
  }
}

/// Interactive widgets attached to articles whose text they illustrate.
List<Widget> interactiveFor(String articleId) {
  switch (articleId) {
    case 'ART-B03':
      return const <Widget>[JaundiceTimeline(), JaundiceBodyMap()];
    case 'ART-B06':
    case 'ART-B07':
    case 'ART-B15':
      return const <Widget>[JaundiceBodyMap()];
    default:
      return const <Widget>[];
  }
}

Widget? interactiveWidget(String name) {
  switch (name) {
    case 'jaundice_timeline':
      return const JaundiceTimeline();
    case 'jaundice_body_map':
      return const JaundiceBodyMap();
    default:
      return null;
  }
}

void showGlossarySheet(BuildContext context, GlossaryTerm g) {
  final p = context.eduPalette;
  showModalBottomSheet<void>(
    context: context,
    backgroundColor: p.surface,
    shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(24))),
    builder: (_) => Padding(
      padding: const EdgeInsets.fromLTRB(20, 18, 20, 28),
      child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
        Text(g.term, style: TextStyle(fontSize: 19, fontWeight: FontWeight.w900, color: p.text)),
        const SizedBox(height: 8),
        Text(g.definition, style: TextStyle(fontSize: 15, height: 1.5, color: p.text)),
      ]),
    ),
  );
}

/// Paragraph text in which glossary terms are tappable.
class GlossaryText extends StatefulWidget {
  const GlossaryText(this.text, this.terms, {super.key, required this.style});

  final String text;
  final List<GlossaryTerm> terms;
  final TextStyle style;

  @override
  State<GlossaryText> createState() => _GlossaryTextState();
}

class _GlossaryTextState extends State<GlossaryText> {
  final List<TapGestureRecognizer> _recognizers = <TapGestureRecognizer>[];

  @override
  void dispose() {
    for (final r in _recognizers) {
      r.dispose();
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    for (final r in _recognizers) {
      r.dispose();
    }
    _recognizers.clear();
    final p = context.eduPalette;
    final text = widget.text;
    final lower = text.toLowerCase();
    final hits = <(int, int, GlossaryTerm)>[];
    for (final g in widget.terms) {
      final t = g.term.toLowerCase();
      if (t.length < 3) continue;
      final i = lower.indexOf(t);
      if (i >= 0 && !hits.any((h) => i < h.$2 && i + t.length > h.$1)) hits.add((i, i + t.length, g));
    }
    if (hits.isEmpty) return Text(text, style: widget.style);
    hits.sort((a, b) => a.$1.compareTo(b.$1));
    final spans = <InlineSpan>[];
    var at = 0;
    for (final h in hits) {
      if (h.$1 > at) spans.add(TextSpan(text: text.substring(at, h.$1)));
      final rec = TapGestureRecognizer()..onTap = () => showGlossarySheet(context, h.$3);
      _recognizers.add(rec);
      spans.add(TextSpan(
        text: text.substring(h.$1, h.$2),
        recognizer: rec,
        style: TextStyle(
          color: p.primary,
          fontWeight: FontWeight.w800,
          decoration: TextDecoration.underline,
          decorationStyle: TextDecorationStyle.dotted,
          decorationColor: p.primary,
        ),
      ));
      at = h.$2;
    }
    if (at < text.length) spans.add(TextSpan(text: text.substring(at)));
    return Text.rich(TextSpan(style: widget.style, children: spans));
  }
}

class _Checklist extends StatefulWidget {
  const _Checklist({required this.storageKey, required this.title, required this.items});

  final String storageKey;
  final String title;
  final List<String> items;

  @override
  State<_Checklist> createState() => _ChecklistState();
}

class _ChecklistState extends State<_Checklist> {
  Set<int> _checked = <int>{};
  bool _loaded = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_loaded) return;
    _loaded = true;
    context.edu.progress.checklist(widget.storageKey).then((s) {
      if (mounted) setState(() => _checked = s);
    });
  }

  @override
  Widget build(BuildContext context) {
    final p = context.eduPalette;
    return Container(
      margin: const EdgeInsets.only(bottom: 14),
      padding: const EdgeInsets.fromLTRB(8, 10, 8, 6),
      decoration: BoxDecoration(color: p.surface, borderRadius: BorderRadius.circular(18), border: Border.all(color: p.soft, width: 1.5)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 8),
          child: Row(children: <Widget>[
            Icon(Icons.checklist_rounded, color: p.primary),
            const SizedBox(width: 8),
            Expanded(child: Text(widget.title, style: TextStyle(fontWeight: FontWeight.w900, color: p.text))),
            Text('${_checked.length}/${widget.items.length}', style: TextStyle(color: p.text.withValues(alpha: 0.6))),
          ]),
        ),
        for (var i = 0; i < widget.items.length; i++)
          CheckboxListTile(
            dense: true,
            controlAffinity: ListTileControlAffinity.leading,
            activeColor: p.primary,
            value: _checked.contains(i),
            title: Text(widget.items[i], style: TextStyle(color: p.text, height: 1.35)),
            onChanged: (v) {
              setState(() {
                if (v ?? false) {
                  _checked.add(i);
                } else {
                  _checked.remove(i);
                }
              });
              context.edu.progress.setChecklist(widget.storageKey, _checked);
            },
          ),
      ]),
    );
  }
}
