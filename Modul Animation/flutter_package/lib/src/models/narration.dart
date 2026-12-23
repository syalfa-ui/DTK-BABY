import 'json_utils.dart';

class WordTiming {
  const WordTiming(this.index, this.text, this.startMs, this.endMs);
  final int index;
  final String text;
  final int startMs;
  final int endMs;
}

class NarrationParagraph {
  const NarrationParagraph(this.index, this.firstWord, this.lastWord);
  final int index;
  final int firstWord;
  final int lastWord;
}

/// Word timestamps of one approved narration (forced alignment on the final audio).
class NarrationTrack {
  const NarrationTrack({required this.id, required this.audioFile, required this.words, required this.paragraphs, required this.aiVoiceLabel});

  factory NarrationTrack.fromJson(String id, String audioFile, Json words, List<Json> paragraphs, String aiVoiceLabel) {
    final list = <WordTiming>[];
    for (final w in jObjList(words, 'words')) {
      final s = w['start_ms'];
      final e = w['end_ms'];
      if (s is num && e is num) list.add(WordTiming(jInt(w, 'i'), jStr(w, 'text'), s.round(), e.round()));
    }
    final paras = paragraphs
        .map((p) => NarrationParagraph(jInt(p, 'paragraph'), jInt(p, 'first_word'), jInt(p, 'last_word')))
        .toList(growable: false);
    return NarrationTrack(id: id, audioFile: audioFile, words: list, paragraphs: paras, aiVoiceLabel: aiVoiceLabel);
  }

  final String id;
  final String audioFile;
  final List<WordTiming> words;
  final List<NarrationParagraph> paragraphs;
  final String aiVoiceLabel;

  /// Index of the word being spoken at [ms], or of the last word already spoken;
  /// -1 before the first word.
  int wordAt(int ms) {
    if (words.isEmpty || ms < words.first.startMs) return -1;
    var lo = 0;
    var hi = words.length - 1;
    while (lo < hi) {
      final mid = (lo + hi + 1) >> 1;
      if (words[mid].startMs <= ms) {
        lo = mid;
      } else {
        hi = mid - 1;
      }
    }
    return lo;
  }

  int paragraphOf(int wordIndex) {
    for (var k = 0; k < paragraphs.length; k++) {
      if (wordIndex >= paragraphs[k].firstWord && wordIndex <= paragraphs[k].lastWord) return k;
    }
    return paragraphs.isEmpty ? -1 : 0;
  }
}
