import 'dart:async';

import 'package:audioplayers/audioplayers.dart';
import 'package:flutter/foundation.dart';

import '../models/narration.dart';

/// Which greeting fits the device's local time.
String greetingPeriod(DateTime now) {
  final h = now.hour;
  if (h >= 4 && h < 11) return 'pagi';
  if (h >= 11 && h < 15) return 'siang';
  if (h >= 15 && h < 18) return 'sore';
  return 'malam';
}

String greetingText(String period, String name) => 'Selamat $period, $name.';

enum NarrationStage { idle, greeting, main, done }

/// Plays an optional greeting, then the article narration, and reports the
/// position of the main narration for word-by-word highlighting.
class NarrationPlayer extends ChangeNotifier {
  NarrationPlayer({String packageName = 'bumiliy_education'}) {
    _player.audioCache = AudioCache(prefix: packageName.isEmpty ? 'assets/' : 'packages/$packageName/');
    _subs.add(_player.onPositionChanged.listen((p) {
      if (stage == NarrationStage.main) {
        position = p;
        notifyListeners();
      }
    }));
    _subs.add(_player.onDurationChanged.listen((d) {
      if (stage == NarrationStage.main) {
        duration = d;
        notifyListeners();
      }
    }));
    _subs.add(_player.onPlayerComplete.listen((_) => _onComplete()));
    _subs.add(_player.onPlayerStateChanged.listen((s) {
      playing = s == PlayerState.playing;
      notifyListeners();
    }));
  }

  final AudioPlayer _player = AudioPlayer();
  final List<StreamSubscription<dynamic>> _subs = <StreamSubscription<dynamic>>[];

  NarrationTrack? track;
  String? greetingFile;
  NarrationStage stage = NarrationStage.idle;
  Duration position = Duration.zero;
  Duration duration = Duration.zero;
  bool playing = false;

  int get currentWord => track?.wordAt(position.inMilliseconds) ?? -1;

  /// Starts from the beginning: greeting (if given) then the narration.
  Future<void> start(NarrationTrack main, {String? greeting}) async {
    track = main;
    greetingFile = greeting;
    position = Duration.zero;
    if (greeting != null) {
      stage = NarrationStage.greeting;
      notifyListeners();
      await _player.play(AssetSource(greeting));
    } else {
      await _playMain();
    }
  }

  Future<void> _playMain() async {
    final t = track;
    if (t == null) return;
    stage = NarrationStage.main;
    notifyListeners();
    await _player.play(AssetSource(t.audioFile));
  }

  void _onComplete() {
    if (stage == NarrationStage.greeting) {
      _playMain();
    } else if (stage == NarrationStage.main) {
      stage = NarrationStage.done;
      position = duration;
      playing = false;
      notifyListeners();
    }
  }

  Future<void> pause() => _player.pause();

  Future<void> resume() async {
    if (stage == NarrationStage.done || stage == NarrationStage.idle) {
      final t = track;
      if (t != null) await start(t);
      return;
    }
    await _player.resume();
  }

  Future<void> seek(Duration to) async {
    if (stage != NarrationStage.main) return;
    position = to;
    notifyListeners();
    await _player.seek(to);
  }

  Future<void> stop() async {
    await _player.stop();
    stage = NarrationStage.idle;
    position = Duration.zero;
    notifyListeners();
  }

  @override
  void dispose() {
    for (final s in _subs) {
      s.cancel();
    }
    _player.dispose();
    super.dispose();
  }
}
