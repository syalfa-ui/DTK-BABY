import '../models/video.dart';

enum QuizPhase { asking, correct, wrongCanRetry, revealed, skipped }

/// State of one quiz checkpoint. Rules (from the storyboards): 2 stars when the
/// first answer is correct, 1 star when correct after one retry, 0 stars when the
/// second answer is also wrong or the question is skipped.
class QuizSession {
  QuizSession(this.quiz);

  final QuizCheckpoint quiz;
  int attempts = 0;
  String? selectedId;
  QuizPhase phase = QuizPhase.asking;
  int stars = 0;

  bool get finished => phase == QuizPhase.correct || phase == QuizPhase.revealed || phase == QuizPhase.skipped;

  QuizPhase answer(String optionId) {
    if (phase != QuizPhase.asking) return phase;
    attempts++;
    selectedId = optionId;
    if (optionId == quiz.correctOptionId) {
      stars = attempts == 1 ? quiz.firstTryStars : quiz.afterRetryStars;
      phase = QuizPhase.correct;
    } else if (attempts == 1) {
      stars = 0;
      phase = QuizPhase.wrongCanRetry;
    } else {
      stars = 0;
      phase = QuizPhase.revealed;
    }
    return phase;
  }

  void retry() {
    if (phase == QuizPhase.wrongCanRetry) {
      selectedId = null;
      phase = QuizPhase.asking;
    }
  }

  void skip() {
    if (!finished) {
      stars = 0;
      phase = QuizPhase.skipped;
    }
  }
}

/// Picks the checkpoint that is due at [positionMs]: the earliest one that has
/// been reached and not yet done in this viewing.
QuizCheckpoint? dueCheckpoint(List<QuizCheckpoint> quizzes, int positionMs, Set<String> done) {
  for (final q in quizzes) {
    if (!done.contains(q.quizId) && positionMs >= q.timestampMs) return q;
  }
  return null;
}

/// Removes a leading "Tepat sekali!" / "Belum tepat." from a feedback text,
/// because the overlay shows that verdict as its own heading.
String stripVerdict(String text) {
  final t = text.trimLeft();
  for (final p in const <String>['Tepat sekali!', 'Tepat sekali.', 'Belum tepat.', 'Belum tepat!', 'Belum tepat,']) {
    if (t.startsWith(p)) return t.substring(p.length).trimLeft();
  }
  return t;
}
