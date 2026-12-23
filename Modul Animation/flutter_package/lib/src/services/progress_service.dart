import 'package:shared_preferences/shared_preferences.dart';

/// Local learning progress (read articles, watched videos, quiz stars, checklists).
/// Stored on the device only, under keys that start with 'bumiliy_edu.'.
class EducationProgress {
  EducationProgress({Future<SharedPreferences> Function()? prefs}) : _prefs = prefs ?? SharedPreferences.getInstance;

  static final EducationProgress shared = EducationProgress();
  static const String prefix = 'bumiliy_edu.';

  final Future<SharedPreferences> Function() _prefs;

  Future<bool> isArticleRead(String id) async => (await _prefs()).getBool('${prefix}read.$id') ?? false;

  Future<void> markArticleRead(String id) async {
    await (await _prefs()).setBool('${prefix}read.$id', true);
  }

  Future<bool> isVideoWatched(String id) async => (await _prefs()).getBool('${prefix}watched.$id') ?? false;

  Future<void> markVideoWatched(String id) async {
    await (await _prefs()).setBool('${prefix}watched.$id', true);
  }

  /// Best stars for a quiz checkpoint, or -1 when it was never answered.
  Future<int> quizStars(String quizId) async => (await _prefs()).getInt('${prefix}quiz.$quizId') ?? -1;

  /// Keeps the best result.
  Future<void> recordQuizStars(String quizId, int stars) async {
    final p = await _prefs();
    final old = p.getInt('${prefix}quiz.$quizId') ?? -1;
    if (stars > old) await p.setInt('${prefix}quiz.$quizId', stars);
  }

  Future<int> starsFor(Iterable<String> quizIds) async {
    final p = await _prefs();
    var total = 0;
    for (final id in quizIds) {
      final s = p.getInt('${prefix}quiz.$id') ?? 0;
      if (s > 0) total += s;
    }
    return total;
  }

  Future<Set<int>> checklist(String key) async {
    final list = (await _prefs()).getStringList('${prefix}check.$key') ?? const <String>[];
    return list.map(int.tryParse).whereType<int>().toSet();
  }

  Future<void> setChecklist(String key, Set<int> checked) async {
    await (await _prefs()).setStringList('${prefix}check.$key', checked.map((e) => e.toString()).toList());
  }
}
