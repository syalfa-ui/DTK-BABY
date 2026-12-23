import 'package:flutter/material.dart';

import '../articles/article_page.dart';
import '../host/education_host.dart';
import '../models/article.dart';
import '../models/catalog.dart';
import '../videos/video_page.dart';
import 'safety_note.dart';

/// Main page of the module: Bilirubin and Celah Bibir & Langit-langit, each with
/// animated videos and editorial articles. Blocked items are never listed.
class EducationCenterPage extends StatefulWidget {
  const EducationCenterPage({super.key, this.initialModule, this.showAppBar = true});

  /// 'bilirubin' or 'cleft'.
  final String? initialModule;
  final bool showAppBar;

  @override
  State<EducationCenterPage> createState() => _EducationCenterPageState();
}

class _EducationCenterPageState extends State<EducationCenterPage> {
  Future<EducationCatalog>? _catalog;
  String? _module;
  String _query = '';
  int _refresh = 0;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _catalog ??= context.edu.repository.catalog();
  }

  @override
  Widget build(BuildContext context) {
    final p = context.eduPalette;
    final body = FutureBuilder<EducationCatalog>(
      future: _catalog,
      builder: (context, snap) {
        if (snap.hasError) {
          return Center(child: Text('Konten edukasi belum dapat dimuat.', style: TextStyle(color: p.text)));
        }
        final cat = snap.data;
        if (cat == null) return const Center(child: CircularProgressIndicator());
        final module = _module ?? widget.initialModule ?? (cat.modules.isEmpty ? 'bilirubin' : cat.modules.first.id);
        return _content(cat, module);
      },
    );
    if (!widget.showAppBar) return ColoredBox(color: p.background, child: SafeArea(child: body));
    return Scaffold(
      backgroundColor: p.background,
      appBar: AppBar(
        backgroundColor: p.background,
        foregroundColor: p.text,
        elevation: 0,
        title: const Text('Pusat Edukasi', style: TextStyle(fontWeight: FontWeight.w900)),
        actions: <Widget>[
          IconButton(
            tooltip: 'Glosarium',
            icon: const Icon(Icons.local_library_rounded),
            onPressed: () => pushEducationPage<void>(context, const GlossaryPage(), name: 'edu/glossary'),
          ),
        ],
      ),
      body: body,
    );
  }

  Widget _content(EducationCatalog cat, String module) {
    final p = context.eduPalette;
    final research = context.edu.host.isResearchParticipant;
    final review = context.edu.host.isClinicalReviewMode;
    bool match(String t) => _query.isEmpty || t.toLowerCase().contains(_query.toLowerCase());
    final videos = cat.visibleVideos(module, researchParticipant: research, reviewMode: review).where((v) => match(v.title)).toList();
    final articles = cat.visibleArticles(module, researchParticipant: research, reviewMode: review).where((a) => match('${a.title} ${a.question}')).toList();
    final mod = cat.modules.where((m) => m.id == module).toList();
    return ListView(
      key: ValueKey<int>(_refresh),
      padding: const EdgeInsets.fromLTRB(16, 8, 16, 28),
      children: <Widget>[
        if (review)
          Container(
            margin: const EdgeInsets.only(bottom: 10),
            padding: const EdgeInsets.all(10),
            decoration: BoxDecoration(color: p.purple.withValues(alpha: 0.18), borderRadius: BorderRadius.circular(14)),
            child: Text('Mode review klinis: konten terbatas (protocol-gated) ikut ditampilkan untuk peninjau.',
                style: TextStyle(color: p.text, fontWeight: FontWeight.w700, fontSize: 12.5)),
          ),
        Wrap(
          spacing: 8,
          children: cat.modules
              .map((m) => ChoiceChip(
                    selected: m.id == module,
                    selectedColor: p.primary,
                    backgroundColor: p.soft,
                    label: Text(m.title, style: TextStyle(color: m.id == module ? Colors.white : p.text, fontWeight: FontWeight.w800)),
                    onSelected: (_) => setState(() => _module = m.id),
                  ))
              .toList(),
        ),
        if (mod.isNotEmpty && mod.first.subtitle.isNotEmpty)
          Padding(
            padding: const EdgeInsets.only(top: 8),
            child: Text(mod.first.subtitle, style: TextStyle(color: p.text.withValues(alpha: 0.75), height: 1.4)),
          ),
        const SizedBox(height: 12),
        TextField(
          onChanged: (v) => setState(() => _query = v.trim()),
          decoration: InputDecoration(
            hintText: 'Cari artikel atau video',
            prefixIcon: const Icon(Icons.search_rounded),
            filled: true,
            fillColor: p.surface,
            border: OutlineInputBorder(borderRadius: BorderRadius.circular(18), borderSide: BorderSide.none),
          ),
        ),
        const SizedBox(height: 16),
        if (videos.isNotEmpty) ...<Widget>[
          _title('Video animasi', '${videos.length} video · dengan kuis'),
          SizedBox(
            height: 250,
            child: ListView.separated(
              scrollDirection: Axis.horizontal,
              itemCount: videos.length,
              separatorBuilder: (_, __) => const SizedBox(width: 12),
              itemBuilder: (context, i) => _VideoCard(entry: videos[i], onClosed: () => setState(() => _refresh++)),
            ),
          ),
          const SizedBox(height: 18),
        ],
        if (articles.isNotEmpty) ...<Widget>[
          _title('Artikel', '${articles.length} artikel'),
          ...articles.map((a) => _ArticleCard(entry: a, onClosed: () => setState(() => _refresh++))),
        ],
        if (videos.isEmpty && articles.isEmpty)
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 30),
            child: Center(child: Text('Tidak ada yang cocok dengan pencarian.', style: TextStyle(color: p.text))),
          ),
        const SizedBox(height: 14),
        const SafetyNote(),
      ],
    );
  }

  Widget _title(String t, String sub) {
    final p = context.eduPalette;
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Row(crossAxisAlignment: CrossAxisAlignment.end, children: <Widget>[
        Text(t, style: TextStyle(fontSize: 19, fontWeight: FontWeight.w900, color: p.text)),
        const SizedBox(width: 8),
        Text(sub, style: TextStyle(fontSize: 12, color: p.text.withValues(alpha: 0.6))),
      ]),
    );
  }
}

class _VideoCard extends StatelessWidget {
  const _VideoCard({required this.entry, required this.onClosed});

  final VideoEntry entry;
  final VoidCallback onClosed;

  @override
  Widget build(BuildContext context) {
    final p = context.eduPalette;
    final repo = context.edu.repository;
    final pkg = repo.packageName.isEmpty ? null : repo.packageName;
    final secs = (entry.durationMs / 1000).round();
    return SizedBox(
      width: 148,
      child: InkWell(
        borderRadius: BorderRadius.circular(18),
        onTap: () async {
          await pushEducationPage<void>(context, EducationVideoPage(entry: entry), name: 'edu/video/${entry.id}');
          onClosed();
        },
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
          ClipRRect(
            borderRadius: BorderRadius.circular(18),
            child: SizedBox(
              height: 178,
              width: 148,
              child: Stack(fit: StackFit.expand, children: <Widget>[
                if (entry.poster != null)
                  Image.asset(entry.poster!, package: pkg, fit: BoxFit.cover)
                else
                  ColoredBox(color: p.soft),
                Align(
                  alignment: Alignment.bottomLeft,
                  child: Container(
                    margin: const EdgeInsets.all(8),
                    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                    decoration: BoxDecoration(color: Colors.black.withValues(alpha: 0.5), borderRadius: BorderRadius.circular(10)),
                    child: Text('▶ ${secs ~/ 60}:${(secs % 60).toString().padLeft(2, '0')}',
                        style: const TextStyle(color: Colors.white, fontSize: 11, fontWeight: FontWeight.w700)),
                  ),
                ),
              ]),
            ),
          ),
          const SizedBox(height: 6),
          Text(entry.title, maxLines: 3, overflow: TextOverflow.ellipsis, style: TextStyle(fontWeight: FontWeight.w800, fontSize: 12.5, color: p.text, height: 1.25)),
        ]),
      ),
    );
  }
}

class _ArticleCard extends StatelessWidget {
  const _ArticleCard({required this.entry, required this.onClosed});

  final ArticleEntry entry;
  final VoidCallback onClosed;

  @override
  Widget build(BuildContext context) {
    final p = context.eduPalette;
    final scope = context.edu;
    final pkg = scope.repository.packageName.isEmpty ? null : scope.repository.packageName;
    return Card(
      color: p.surface,
      elevation: 0,
      margin: const EdgeInsets.only(bottom: 10),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)),
      child: InkWell(
        borderRadius: BorderRadius.circular(18),
        onTap: () async {
          await pushEducationPage<void>(context, ArticlePage(entry: entry), name: 'edu/article/${entry.id}');
          onClosed();
        },
        child: Padding(
          padding: const EdgeInsets.all(10),
          child: Row(children: <Widget>[
            ClipRRect(
              borderRadius: BorderRadius.circular(12),
              child: SizedBox(
                width: 72,
                height: 72,
                child: entry.thumbnail == null ? ColoredBox(color: p.soft) : Image.asset(entry.thumbnail!, package: pkg, fit: BoxFit.cover),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
                Text(entry.title, maxLines: 3, overflow: TextOverflow.ellipsis, style: TextStyle(fontWeight: FontWeight.w800, color: p.text, height: 1.25)),
                const SizedBox(height: 4),
                Row(children: <Widget>[
                  Text('${entry.readMinutes} menit baca', style: TextStyle(fontSize: 11.5, color: p.text.withValues(alpha: 0.65))),
                  if (entry.narrationId != null) ...<Widget>[
                    const SizedBox(width: 8),
                    Icon(Icons.headphones_rounded, size: 14, color: p.primary),
                  ],
                  const Spacer(),
                  FutureBuilder<bool>(
                    future: scope.progress.isArticleRead(entry.id),
                    builder: (context, s) => (s.data ?? false) ? Icon(Icons.check_circle_rounded, size: 16, color: p.success) : const SizedBox.shrink(),
                  ),
                ]),
              ]),
            ),
          ]),
        ),
      ),
    );
  }
}

/// Glossary: GLS-01 plus the terms of every visible article, without duplicates.
class GlossaryPage extends StatelessWidget {
  const GlossaryPage({super.key});

  Future<List<GlossaryTerm>> _load(BuildContext context) async {
    final scope = context.edu;
    final repo = scope.repository;
    final research = scope.host.isResearchParticipant;
    final review = scope.host.isClinicalReviewMode;
    final cat = await repo.catalog();
    final out = <String, GlossaryTerm>{};
    for (final g in await repo.glossary()) {
      out[g.term.toLowerCase()] = g;
    }
    for (final m in cat.modules) {
      for (final a in cat.visibleArticles(m.id, researchParticipant: research, reviewMode: review)) {
        final art = await repo.article(a);
        for (final g in art.glossary) {
          out.putIfAbsent(g.term.toLowerCase(), () => g);
        }
      }
    }
    final list = out.values.toList()..sort((a, b) => a.term.toLowerCase().compareTo(b.term.toLowerCase()));
    return list;
  }

  @override
  Widget build(BuildContext context) {
    final p = context.eduPalette;
    return Scaffold(
      backgroundColor: p.background,
      appBar: AppBar(backgroundColor: p.background, foregroundColor: p.text, title: const Text('Glosarium')),
      body: FutureBuilder<List<GlossaryTerm>>(
        future: _load(context),
        builder: (context, snap) {
          final list = snap.data;
          if (list == null) return const Center(child: CircularProgressIndicator());
          return ListView.separated(
            padding: const EdgeInsets.all(16),
            itemCount: list.length,
            separatorBuilder: (_, __) => const SizedBox(height: 8),
            itemBuilder: (context, i) => Container(
              padding: const EdgeInsets.all(14),
              decoration: BoxDecoration(color: p.surface, borderRadius: BorderRadius.circular(16)),
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
                Text(list[i].term, style: TextStyle(fontWeight: FontWeight.w900, color: p.text)),
                const SizedBox(height: 4),
                Text(list[i].definition, style: TextStyle(color: p.text, height: 1.4)),
              ]),
            ),
          );
        },
      ),
    );
  }
}
