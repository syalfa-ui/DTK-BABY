import 'package:flutter/material.dart';

import '../host/education_host.dart';
import '../models/catalog.dart';
import '../models/narration.dart';
import 'narration_player.dart';

/// Article narration card: greeting by local time, then the narration, with the
/// spoken transcript highlighted word by word.
class NarrationBar extends StatefulWidget {
  const NarrationBar({super.key, required this.narrationId});

  final String narrationId;

  @override
  State<NarrationBar> createState() => _NarrationBarState();
}

class _NarrationBarState extends State<NarrationBar> {
  late final NarrationPlayer _player;
  NarrationTrack? _track;
  GreetingSet? _greetings;
  bool _expanded = false;
  bool _init = false;
  Object? _error;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_init) return;
    _init = true;
    final scope = context.edu;
    _player = NarrationPlayer(packageName: scope.repository.packageName);
    _player.addListener(_changed);
    () async {
      try {
        final t = await scope.repository.narration(widget.narrationId);
        final cat = await scope.repository.catalog();
        if (mounted) {
          setState(() {
            _track = t;
            _greetings = cat.greetings;
          });
        }
      } catch (e) {
        if (mounted) setState(() => _error = e);
      }
    }();
  }

  void _changed() {
    if (mounted) setState(() {});
  }

  @override
  void dispose() {
    _player.removeListener(_changed);
    _player.dispose();
    super.dispose();
  }

  String? _greetingFile(String period) {
    final id = _greetings?.byPeriod[period];
    return id == null ? null : 'assets/education/greetings/$id/$id.mp3';
  }

  Future<void> _toggle() async {
    final t = _track;
    if (t == null) return;
    if (_player.playing) {
      await _player.pause();
    } else if (_player.stage == NarrationStage.idle || _player.stage == NarrationStage.done) {
      setState(() => _expanded = true);
      await _player.start(t, greeting: _greetingFile(greetingPeriod(DateTime.now())));
    } else {
      await _player.resume();
    }
  }

  String _fmt(Duration d) => '${d.inMinutes}:${(d.inSeconds % 60).toString().padLeft(2, '0')}';

  @override
  Widget build(BuildContext context) {
    final p = context.eduPalette;
    final t = _track;
    if (_error != null) return const SizedBox.shrink();
    final total = _player.duration.inMilliseconds > 0
        ? _player.duration
        : Duration(milliseconds: t == null || t.words.isEmpty ? 0 : t.words.last.endMs);
    final pos = _player.position;
    return Container(
      padding: const EdgeInsets.fromLTRB(12, 10, 12, 10),
      decoration: BoxDecoration(color: p.surface, borderRadius: BorderRadius.circular(20), border: Border.all(color: p.soft)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: <Widget>[
        Row(children: <Widget>[
          IconButton.filled(
            style: IconButton.styleFrom(backgroundColor: p.primary, foregroundColor: Colors.white),
            onPressed: t == null ? null : _toggle,
            icon: Icon(_player.playing ? Icons.pause_rounded : Icons.play_arrow_rounded),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
              Text(_player.stage == NarrationStage.greeting ? greetingText(greetingPeriod(DateTime.now()), context.edu.host.parentName) : 'Dengarkan artikel ini',
                  style: TextStyle(fontWeight: FontWeight.w800, color: p.text)),
              Text('Suara narasi dibuat dengan AI', style: TextStyle(fontSize: 11.5, color: p.text.withValues(alpha: 0.65))),
            ]),
          ),
          if (t != null) Text('${_fmt(pos)} / ${_fmt(total)}', style: TextStyle(fontSize: 12, color: p.text.withValues(alpha: 0.7))),
          IconButton(
            tooltip: _expanded ? 'Sembunyikan transkrip' : 'Tampilkan transkrip',
            onPressed: () => setState(() => _expanded = !_expanded),
            icon: Icon(_expanded ? Icons.expand_less_rounded : Icons.subject_rounded, color: p.text),
          ),
        ]),
        if (t != null && total.inMilliseconds > 0)
          Slider(
            value: pos.inMilliseconds.clamp(0, total.inMilliseconds).toDouble(),
            max: total.inMilliseconds.toDouble(),
            activeColor: p.primary,
            inactiveColor: p.soft,
            onChanged: _player.stage == NarrationStage.main ? (v) => _player.seek(Duration(milliseconds: v.round())) : null,
          ),
        if (_expanded && t != null) _Transcript(track: t, current: _player.stage == NarrationStage.main ? _player.currentWord : -1),
      ]),
    );
  }
}

class _Transcript extends StatelessWidget {
  const _Transcript({required this.track, required this.current});

  final NarrationTrack track;
  final int current;

  @override
  Widget build(BuildContext context) {
    final p = context.eduPalette;
    final para = current < 0 ? -1 : track.paragraphOf(current);
    final base = TextStyle(color: p.text.withValues(alpha: 0.85), fontSize: 15, height: 1.55);
    final children = <Widget>[];
    for (var k = 0; k < track.paragraphs.length; k++) {
      final pr = track.paragraphs[k];
      final spans = <InlineSpan>[];
      for (var i = pr.firstWord; i <= pr.lastWord && i < track.words.length; i++) {
        final on = i == current;
        spans.add(TextSpan(
          text: '${track.words[i].text} ',
          style: on
              ? base.copyWith(backgroundColor: p.secondary.withValues(alpha: 0.6), color: p.text, fontWeight: FontWeight.w800)
              : (k == para ? base.copyWith(color: p.text) : base),
        ));
      }
      children.add(Padding(padding: const EdgeInsets.only(bottom: 8), child: Text.rich(TextSpan(children: spans))));
    }
    return Container(
      margin: const EdgeInsets.only(top: 4),
      padding: const EdgeInsets.all(12),
      constraints: const BoxConstraints(maxHeight: 280),
      decoration: BoxDecoration(color: p.soft.withValues(alpha: 0.35), borderRadius: BorderRadius.circular(14)),
      child: SingleChildScrollView(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: children)),
    );
  }
}
