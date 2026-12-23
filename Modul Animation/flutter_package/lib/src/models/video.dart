import 'json_utils.dart';

class QuizOption {
  const QuizOption(this.id, this.text);
  final String id;
  final String text;
}

class QuizCheckpoint {
  const QuizCheckpoint({
    required this.quizId,
    required this.videoId,
    required this.timestampMs,
    required this.afterShot,
    required this.question,
    required this.options,
    required this.correctOptionId,
    required this.explanationCorrect,
    required this.feedbackIncorrect,
    required this.firstTryStars,
    required this.afterRetryStars,
    required this.maxStars,
  });

  factory QuizCheckpoint.fromJson(Json j) {
    final rule = jObj(j, 'star_rule');
    return QuizCheckpoint(
      quizId: jStr(j, 'quiz_id'),
      videoId: jStr(j, 'video_topic_id'),
      timestampMs: jInt(j, 'timestamp_ms'),
      afterShot: jInt(j, 'after_shot'),
      question: jStr(j, 'question'),
      options: jObjList(j, 'options').map((o) => QuizOption(jStr(o, 'id'), jStr(o, 'text'))).toList(growable: false),
      correctOptionId: jStr(j, 'correct_option_id'),
      explanationCorrect: jStr(j, 'explanation_correct'),
      feedbackIncorrect: jStr(j, 'feedback_incorrect'),
      firstTryStars: jInt(rule, 'first_try', 2),
      afterRetryStars: jInt(rule, 'after_retry', 1),
      maxStars: jInt(j, 'max_stars', 2),
    );
  }

  final String quizId;
  final String videoId;
  final int timestampMs;
  final int afterShot;
  final String question;
  final List<QuizOption> options;
  final String correctOptionId;
  final String explanationCorrect;
  final String feedbackIncorrect;
  final int firstTryStars;
  final int afterRetryStars;
  final int maxStars;
}

class VideoShot {
  const VideoShot({required this.index, required this.purpose, required this.startMs, required this.endMs, required this.onscreenText});

  factory VideoShot.fromJson(Json j) => VideoShot(
        index: jInt(j, 'index'),
        purpose: jStr(j, 'purpose'),
        startMs: jInt(j, 'start_ms'),
        endMs: jInt(j, 'end_ms'),
        onscreenText: jStr(j, 'onscreen_text'),
      );

  final int index;
  final String purpose;
  final int startMs;
  final int endMs;
  final String onscreenText;
}

class VideoMeta {
  const VideoMeta({
    required this.id,
    required this.title,
    required this.durationMs,
    required this.videoFile,
    required this.posterFile,
    required this.subtitleFile,
    required this.aiVoiceLabel,
    required this.shots,
    required this.quizzes,
  });

  factory VideoMeta.fromJson(Json j) => VideoMeta(
        id: jStr(j, 'video_topic_id'),
        title: jStr(j, 'title'),
        durationMs: jInt(j, 'duration_ms'),
        videoFile: jStr(j, 'video_file'),
        posterFile: jStrOrNull(j, 'poster_file'),
        subtitleFile: jStrOrNull(j, 'subtitle_file'),
        aiVoiceLabel: jStr(j, 'ai_voice_label'),
        shots: jObjList(j, 'shots').map(VideoShot.fromJson).toList(growable: false),
        quizzes: (jObjList(j, 'quiz_checkpoints').map(QuizCheckpoint.fromJson).toList()
              ..sort((a, b) => a.timestampMs.compareTo(b.timestampMs)))
            .toList(growable: false),
      );

  final String id;
  final String title;
  final int durationMs;
  final String videoFile;
  final String? posterFile;
  final String? subtitleFile;
  final String aiVoiceLabel;
  final List<VideoShot> shots;
  final List<QuizCheckpoint> quizzes;

  int get maxStars => quizzes.fold(0, (s, q) => s + q.maxStars);
}
