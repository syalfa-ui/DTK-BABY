import 'package:flutter/material.dart';
import 'package:video_player/video_player.dart';

import '../articles/article_page.dart';
import '../host/education_host.dart';
import '../models/catalog.dart';
import '../models/video.dart';
import '../quiz/quiz_overlay.dart';
import '../quiz/quiz_session.dart';
import '../widgets/safety_note.dart';

/// Plays one complete VTOP video (3D animation + narration + subtitles) and
/// pauses video, audio and subtitle together at each quiz checkpoint.
class EducationVideoPage extends StatefulWidget {
  const EducationVideoPage({super.key, required this.entry});

  final VideoEntry entry;

  @override
  State<EducationVideoPage> createState() => _EducationVideoPageState();
}

class _EducationVideoPageState extends State<EducationVideoPage> {
  VideoPlayerController? _controller;
  VideoMeta? _meta;
  QuizCheckpoint? _active;
  final Set<String> _done = <String>{};
  final Map<String, int> _stars = <String, int>{};
  bool _ended = false;
  bool _started = false;
  Object? _error;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (!_started) {
      _started = true;
      _load();
    }
  }

  Future<void> _load() async {
    final scope = context.edu;
    try {
      final meta = await scope.repository.video(widget.entry);
      final vttPath = meta.subtitleFile;
      final vtt = vttPath == null ? null : await scope.repository.text(vttPath);
      final c = VideoPlayerController.asset(
        meta.videoFile,
        package: scope.repository.packageName.isEmpty ? null : scope.repository.packageName,
        closedCaptionFile: vtt == null ? null : Future<ClosedCaptionFile>.value(WebVTTCaptionFile(vtt)),
      );
      await c.initialize();
      if (!mounted) {
        await c.dispose();
        return;
      }
      c.addListener(_onTick);
      setState(() {
        _meta = meta;
        _controller = c;
      });
      await c.play();
    } catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  void _onTick() {
    final c = _controller;
    final meta = _meta;
    if (c == null || meta == null || !mounted) return;
    final v = c.value;
    if (_active == null && v.isPlaying) {
      final q = dueCheckpoint(meta.quizzes, v.position.inMilliseconds, _done);
      if (q != null) {
        c.pause();
        setState(() => _active = q);
        return;
      }
    }
    final atEnd = v.duration > Duration.zero && v.position >= v.duration - const Duration(milliseconds: 250) && !v.isPlaying;
    if (atEnd && !_ended) {
      setState(() => _ended = true);
      context.edu.progress.markVideoWatched(meta.id);
    }
  }

  Future<void> _quizFinished(int stars) async {
    final q = _active;
    if (q == null) return;
    _done.add(q.quizId);
    _stars[q.quizId] = stars;
    await context.edu.progress.recordQuizStars(q.quizId, stars);
    if (!mounted) return;
    setState(() => _active = null);
    await _controller?.play();
  }

  Future<void> _replay() async {
    final c = _controller;
    if (c == null) return;
    _done.clear();
    _stars.clear();
    setState(() => _ended = false);
    await c.seekTo(Duration.zero);
    await c.play();
  }

  void _togglePlay() {
    final c = _controller;
    if (c == null || _active != null) return;
    if (c.value.isPlaying) {
      c.pause();
    } else {
      if (_ended) {
        _replay();
      } else {
        c.play();
      }
    }
    setState(() {});
  }

  @override
  void dispose() {
    _controller?.removeListener(_onTick);
    _controller?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final p = context.eduPalette;
    final c = _controller;
    final meta = _meta;
    return Scaffold(
      backgroundColor: p.background,
      appBar: AppBar(
        backgroundColor: p.background,
        foregroundColor: p.text,
        elevation: 0,
        title: Text(widget.entry.title, maxLines: 2, overflow: TextOverflow.ellipsis, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w800)),
      ),
      body: _error != null
          ? _ErrorView(message: 'Video belum dapat diputar di perangkat ini.', detail: '$_error')
          : (c == null || meta == null)
              ? const Center(child: CircularProgressIndicator())
              : ListView(
                  padding: const EdgeInsets.fromLTRB(16, 4, 16, 28),
                  children: <Widget>[
                    _player(c, meta),
                    const SizedBox(height: 8),
                    _QuizMarkersBar(controller: c, meta: meta, done: _done),
                    const SizedBox(height: 6),
                    Row(children: <Widget>[
                      Icon(Icons.record_voice_over_rounded, size: 16, color: p.text.withValues(alpha: 0.6)),
                      const SizedBox(width: 6),
                      Expanded(
                        child: Text('Suara narasi dibuat dengan AI. Subtitle tersedia.',
                            style: TextStyle(fontSize: 12, color: p.text.withValues(alpha: 0.7))),
                      ),
                    ]),
                    const SizedBox(height: 14),
                    if (_ended) _summary(meta),
                    const SizedBox(height: 10),
                    const SafetyNote(),
                  ],
                ),
    );
  }

  Widget _player(VideoPlayerController c, VideoMeta meta) {
    final q = _active;
    return ClipRRect(
      borderRadius: BorderRadius.circular(22),
      child: AspectRatio(
        aspectRatio: c.value.aspectRatio > 0 ? c.value.aspectRatio : 9 / 16,
        child: Stack(fit: StackFit.expand, children: <Widget>[
          GestureDetector(onTap: _togglePlay, child: VideoPlayer(c)),
          ValueListenableBuilder<VideoPlayerValue>(
            valueListenable: c,
            builder: (context, v, _) => Align(
              alignment: Alignment.bottomCenter,
              child: Padding(
                padding: const EdgeInsets.fromLTRB(14, 0, 14, 26),
                child: ClosedCaption(text: v.caption.text.isEmpty ? null : v.caption.text, textStyle: const TextStyle(fontSize: 16, color: Colors.white, height: 1.3)),
              ),
            ),
          ),
          ValueListenableBuilder<VideoPlayerValue>(
            valueListenable: c,
            builder: (context, v, _) => (!v.isPlaying && q == null)
                ? Center(
                    child: IconButton.filled(
                      iconSize: 44,
                      onPressed: _togglePlay,
                      icon: Icon(_ended ? Icons.replay_rounded : Icons.play_arrow_rounded),
                    ),
                  )
                : const SizedBox.shrink(),
          ),
          if (q != null) QuizOverlay(quiz: q, onFinished: _quizFinished),
        ]),
      ),
    );
  }

  Widget _summary(VideoMeta meta) {
    final p = context.eduPalette;
    final scope = context.edu;
    final got = _stars.values.fold<int>(0, (a, b) => a + b);
    return FutureBuilder<EducationCatalog>(
      future: scope.repository.catalog(),
      builder: (context, snap) {
        final cat = snap.data;
        final related = cat == null
            ? const <ArticleEntry>[]
            : widget.entry.articleIds
                .where((id) => cat.isVisibleArticle(id, researchParticipant: scope.host.isResearchParticipant, reviewMode: scope.host.isClinicalReviewMode))
                .map((id) => cat.article(id))
                .whereType<ArticleEntry>()
                .toList();
        return Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(color: p.surface, borderRadius: BorderRadius.circular(20)),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
            Row(children: <Widget>[
              Text('Video selesai', style: TextStyle(fontWeight: FontWeight.w900, fontSize: 16, color: p.text)),
              const Spacer(),
              StarScore(stars: got, max: meta.maxStars, size: 22),
            ]),
            const SizedBox(height: 10),
            OutlinedButton.icon(onPressed: _replay, icon: const Icon(Icons.replay_rounded), label: const Text('Tonton lagi')),
            if (related.isNotEmpty) ...<Widget>[
              const SizedBox(height: 12),
              Text('Baca selengkapnya', style: TextStyle(fontWeight: FontWeight.w800, color: p.text)),
              const SizedBox(height: 6),
              ...related.map((a) => ListTile(
                    contentPadding: EdgeInsets.zero,
                    leading: Icon(Icons.menu_book_rounded, color: p.primary),
                    title: Text(a.title, style: TextStyle(fontWeight: FontWeight.w700, color: p.text)),
                    trailing: const Icon(Icons.chevron_right_rounded),
                    onTap: () => pushEducationPage<void>(context, ArticlePage(entry: a), name: 'edu/article/${a.id}'),
                  )),
            ],
          ]),
        );
      },
    );
  }
}

/// Progress bar with a marker at each quiz checkpoint.
class _QuizMarkersBar extends StatelessWidget {
  const _QuizMarkersBar({required this.controller, required this.meta, required this.done});

  final VideoPlayerController controller;
  final VideoMeta meta;
  final Set<String> done;

  @override
  Widget build(BuildContext context) {
    final p = context.eduPalette;
    return SizedBox(
      height: 22,
      child: LayoutBuilder(builder: (context, box) {
        final total = meta.durationMs <= 0 ? 1 : meta.durationMs;
        return Stack(clipBehavior: Clip.none, children: <Widget>[
          Positioned.fill(
            top: 8,
            bottom: 8,
            child: VideoProgressIndicator(
              controller,
              allowScrubbing: true,
              padding: EdgeInsets.zero,
              colors: VideoProgressColors(playedColor: p.primary, bufferedColor: p.secondary, backgroundColor: p.soft),
            ),
          ),
          ...meta.quizzes.map((q) {
            final x = (q.timestampMs / total).clamp(0.0, 1.0) * box.maxWidth;
            return Positioned(
              left: x - 7,
              top: 4,
              child: Icon(done.contains(q.quizId) ? Icons.star_rounded : Icons.help_rounded, size: 14, color: const Color(0xFFF2B33D)),
            );
          }),
        ]);
      }),
    );
  }
}

class _ErrorView extends StatelessWidget {
  const _ErrorView({required this.message, required this.detail});

  final String message;
  final String detail;

  @override
  Widget build(BuildContext context) {
    final p = context.eduPalette;
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(mainAxisSize: MainAxisSize.min, children: <Widget>[
          Icon(Icons.videocam_off_rounded, size: 40, color: p.secondary),
          const SizedBox(height: 10),
          Text(message, textAlign: TextAlign.center, style: TextStyle(color: p.text, fontWeight: FontWeight.w700)),
          const SizedBox(height: 6),
          Text(detail, textAlign: TextAlign.center, style: TextStyle(color: p.text.withValues(alpha: 0.5), fontSize: 11)),
        ]),
      ),
    );
  }
}
