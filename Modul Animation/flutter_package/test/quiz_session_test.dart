import 'package:bumiliy_education/bumiliy_education.dart';
import 'package:flutter_test/flutter_test.dart';

QuizCheckpoint quiz(String id, int ts) => QuizCheckpoint(
      quizId: id,
      videoId: 'VTOP-X',
      timestampMs: ts,
      afterShot: 2,
      question: 'Q?',
      options: const <QuizOption>[QuizOption('a', 'A'), QuizOption('b', 'B'), QuizOption('c', 'C')],
      correctOptionId: 'b',
      explanationCorrect: 'Tepat sekali! Penjelasan.',
      feedbackIncorrect: 'Belum tepat. Jawaban yang benar adalah B.',
      firstTryStars: 2,
      afterRetryStars: 1,
      maxStars: 2,
    );

void main() {
  test('2 stars when the first answer is correct', () {
    final s = QuizSession(quiz('q1', 1000));
    expect(s.answer('b'), QuizPhase.correct);
    expect(s.stars, 2);
    expect(s.finished, isTrue);
  });

  test('1 star when correct after one retry', () {
    final s = QuizSession(quiz('q1', 1000));
    expect(s.answer('a'), QuizPhase.wrongCanRetry);
    s.retry();
    expect(s.answer('b'), QuizPhase.correct);
    expect(s.stars, 1);
  });

  test('0 stars after two wrong answers or a skip', () {
    final s = QuizSession(quiz('q1', 1000));
    s.answer('a');
    s.retry();
    expect(s.answer('c'), QuizPhase.revealed);
    expect(s.stars, 0);
    final k = QuizSession(quiz('q2', 1000))..skip();
    expect(k.phase, QuizPhase.skipped);
    expect(k.stars, 0);
  });

  test('checkpoint becomes due once its time is reached and only once', () {
    final qs = <QuizCheckpoint>[quiz('q1', 1000), quiz('q2', 5000)];
    expect(dueCheckpoint(qs, 999, <String>{}), isNull);
    expect(dueCheckpoint(qs, 1000, <String>{})!.quizId, 'q1');
    expect(dueCheckpoint(qs, 6000, <String>{'q1'})!.quizId, 'q2');
    expect(dueCheckpoint(qs, 6000, <String>{'q1', 'q2'}), isNull);
  });

  test('verdict prefix is removed from feedback text', () {
    expect(stripVerdict('Tepat sekali! Hati mengolah bilirubin.'), 'Hati mengolah bilirubin.');
    expect(stripVerdict('Belum tepat. Coba lagi.'), 'Coba lagi.');
  });
}
