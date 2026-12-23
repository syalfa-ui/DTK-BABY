import 'package:flutter/material.dart';

import '../host/education_host.dart';
import '../models/video.dart';
import 'quiz_session.dart';

class StarScore extends StatelessWidget {
  const StarScore({super.key, required this.stars, required this.max, this.size = 26});

  final int stars;
  final int max;
  final double size;

  @override
  Widget build(BuildContext context) {
    final p = context.eduPalette;
    return Semantics(
      label: '$stars dari $max bintang',
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: List<Widget>.generate(
          max,
          (i) => Icon(i < stars ? Icons.star_rounded : Icons.star_outline_rounded,
              size: size, color: i < stars ? const Color(0xFFF2B33D) : p.secondary),
        ),
      ),
    );
  }
}

/// Interactive checkpoint shown over the paused video. The video, its audio and
/// its subtitle stay paused until [onFinished] is called.
class QuizOverlay extends StatefulWidget {
  const QuizOverlay({super.key, required this.quiz, required this.onFinished});

  final QuizCheckpoint quiz;
  final void Function(int stars) onFinished;

  @override
  State<QuizOverlay> createState() => _QuizOverlayState();
}

class _QuizOverlayState extends State<QuizOverlay> {
  late QuizSession _s = QuizSession(widget.quiz);

  @override
  void didUpdateWidget(QuizOverlay oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.quiz.quizId != widget.quiz.quizId) _s = QuizSession(widget.quiz);
  }

  @override
  Widget build(BuildContext context) {
    final p = context.eduPalette;
    final q = widget.quiz;
    final theme = Theme.of(context);
    return Material(
      color: Colors.black.withValues(alpha: 0.45),
      child: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(20),
            child: Container(
              constraints: const BoxConstraints(maxWidth: 460),
              padding: const EdgeInsets.fromLTRB(20, 18, 20, 16),
              decoration: BoxDecoration(color: p.surface, borderRadius: BorderRadius.circular(24)),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: <Widget>[
                  Row(children: <Widget>[
                    Icon(Icons.quiz_rounded, color: p.primary),
                    const SizedBox(width: 8),
                    Text('Kuis singkat', style: theme.textTheme.labelLarge?.copyWith(color: p.primary, fontWeight: FontWeight.w800)),
                    const Spacer(),
                    StarScore(stars: _s.stars, max: q.maxStars, size: 22),
                  ]),
                  const SizedBox(height: 10),
                  Text(q.question, style: theme.textTheme.titleMedium?.copyWith(color: p.text, fontWeight: FontWeight.w800)),
                  const SizedBox(height: 14),
                  ...q.options.map(_option),
                  _feedback(theme),
                  const SizedBox(height: 6),
                  _actions(),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _option(QuizOption o) {
    final p = context.eduPalette;
    final isSel = _s.selectedId == o.id;
    final isCorrect = o.id == widget.quiz.correctOptionId;
    final showCorrect = (_s.phase == QuizPhase.correct && isSel) || (_s.phase == QuizPhase.revealed && isCorrect);
    final showWrong = isSel && (_s.phase == QuizPhase.wrongCanRetry || _s.phase == QuizPhase.revealed) && !isCorrect;
    final bg = showCorrect ? p.success.withValues(alpha: 0.14) : showWrong ? p.danger.withValues(alpha: 0.12) : p.soft.withValues(alpha: 0.5);
    final border = showCorrect ? p.success : showWrong ? p.danger : p.secondary;
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: InkWell(
        borderRadius: BorderRadius.circular(16),
        onTap: _s.phase == QuizPhase.asking ? () => setState(() => _s.answer(o.id)) : null,
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
          decoration: BoxDecoration(color: bg, borderRadius: BorderRadius.circular(16), border: Border.all(color: border, width: 1.6)),
          child: Row(children: <Widget>[
            Expanded(child: Text(o.text, style: TextStyle(color: p.text, fontWeight: FontWeight.w700))),
            if (showCorrect) Icon(Icons.check_circle_rounded, color: p.success),
            if (showWrong) Icon(Icons.cancel_rounded, color: p.danger),
          ]),
        ),
      ),
    );
  }

  Widget _feedback(ThemeData theme) {
    final p = context.eduPalette;
    var title = '';
    var body = '';
    Color c = p.text;
    switch (_s.phase) {
      case QuizPhase.correct:
        title = 'Tepat sekali!';
        body = stripVerdict(widget.quiz.explanationCorrect);
        c = p.success;
      case QuizPhase.wrongCanRetry:
        title = 'Belum tepat';
        body = '${stripVerdict(widget.quiz.feedbackIncorrect)} Coba sekali lagi, ya.';
        c = p.danger;
      case QuizPhase.revealed:
        title = 'Belum tepat';
        body = stripVerdict(widget.quiz.feedbackIncorrect);
        c = p.danger;
      case QuizPhase.asking:
      case QuizPhase.skipped:
        return const SizedBox.shrink();
    }
    return Container(
      margin: const EdgeInsets.only(top: 4, bottom: 4),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(color: c.withValues(alpha: 0.08), borderRadius: BorderRadius.circular(14)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
        Text(title, style: theme.textTheme.titleSmall?.copyWith(color: c, fontWeight: FontWeight.w900)),
        const SizedBox(height: 4),
        Text(body, style: TextStyle(color: p.text, height: 1.35)),
      ]),
    );
  }

  Widget _actions() {
    final p = context.eduPalette;
    final finished = _s.phase == QuizPhase.correct || _s.phase == QuizPhase.revealed;
    if (finished) {
      return FilledButton.icon(
        style: FilledButton.styleFrom(backgroundColor: p.primary, foregroundColor: Colors.white, minimumSize: const Size.fromHeight(48)),
        onPressed: () => widget.onFinished(_s.stars),
        icon: const Icon(Icons.play_arrow_rounded),
        label: const Text('Lanjutkan Video'),
      );
    }
    return Row(children: <Widget>[
      TextButton(
        onPressed: () {
          setState(_s.skip);
          widget.onFinished(0);
        },
        child: Text('Lewati', style: TextStyle(color: p.text.withValues(alpha: 0.7))),
      ),
      const Spacer(),
      if (_s.phase == QuizPhase.wrongCanRetry)
        FilledButton(
          style: FilledButton.styleFrom(backgroundColor: p.primary, foregroundColor: Colors.white),
          onPressed: () => setState(_s.retry),
          child: const Text('Coba lagi'),
        ),
    ]);
  }
}
