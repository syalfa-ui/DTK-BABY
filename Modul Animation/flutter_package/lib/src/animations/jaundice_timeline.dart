import 'package:flutter/material.dart';

import '../host/education_host.dart';

/// Interactive timeline for ART-B03: slide the baby's age (hours) and see when
/// yellow skin needs a prompt check. Texts follow ART-B03.
class JaundiceTimeline extends StatefulWidget {
  const JaundiceTimeline({super.key});

  @override
  State<JaundiceTimeline> createState() => _JaundiceTimelineState();
}

class _JaundiceTimelineState extends State<JaundiceTimeline> with SingleTickerProviderStateMixin {
  double _hours = 12;
  late final AnimationController _pulse = AnimationController(vsync: this, duration: const Duration(milliseconds: 1400))..repeat(reverse: true);

  @override
  void dispose() {
    _pulse.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final p = context.eduPalette;
    final early = _hours < 24;
    return Container(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 12),
      decoration: BoxDecoration(color: p.surface, borderRadius: BorderRadius.circular(20), border: Border.all(color: p.soft, width: 1.5)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
        Row(children: <Widget>[
          Icon(Icons.timelapse_rounded, color: p.primary),
          const SizedBox(width: 8),
          Expanded(child: Text('Kapan kuning muncul?', style: TextStyle(fontWeight: FontWeight.w900, fontSize: 16, color: p.text))),
        ]),
        const SizedBox(height: 4),
        Text('Geser untuk memilih usia bayi saat kuning pertama terlihat.', style: TextStyle(fontSize: 12.5, color: p.text.withValues(alpha: 0.7))),
        const SizedBox(height: 10),
        SizedBox(
          height: 54,
          child: AnimatedBuilder(
            animation: _pulse,
            builder: (context, _) => CustomPaint(
              size: Size.infinite,
              painter: _TimelinePainter(hours: _hours, pulse: _pulse.value, primary: p.primary, soft: p.soft, text: p.text),
            ),
          ),
        ),
        Slider(
          value: _hours,
          min: 0,
          max: 72,
          divisions: 72,
          activeColor: p.primary,
          inactiveColor: p.soft,
          label: '${_hours.round()} jam',
          onChanged: (v) => setState(() => _hours = v),
        ),
        AnimatedSwitcher(
          duration: const Duration(milliseconds: 250),
          child: Container(
            key: ValueKey<bool>(early),
            width: double.infinity,
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: (early ? p.danger : p.purple).withValues(alpha: 0.1),
              borderRadius: BorderRadius.circular(14),
            ),
            child: Text(
              early
                  ? 'Usia ${_hours.round()} jam: bayi yang sudah tampak kuning dalam 24 jam pertama setelah lahir perlu segera diperiksa, tanpa menunggu jadwal kontrol berikutnya.'
                  : 'Usia ${_hours.round()} jam: tetap amati kulit dan mata bayi. Kuning yang menyebar sampai ke kaki, telapak tangan atau telapak kaki yang kuning, atau tanda bahaya lain tetap perlu segera diperiksa.',
              style: TextStyle(color: p.text, height: 1.4, fontWeight: early ? FontWeight.w700 : FontWeight.w500),
            ),
          ),
        ),
      ]),
    );
  }
}

class _TimelinePainter extends CustomPainter {
  _TimelinePainter({required this.hours, required this.pulse, required this.primary, required this.soft, required this.text});

  final double hours;
  final double pulse;
  final Color primary;
  final Color soft;
  final Color text;

  @override
  void paint(Canvas canvas, Size size) {
    final y = size.height * 0.42;
    final x0 = 12.0;
    final x1 = size.width - 12.0;
    double xOf(double h) => x0 + (x1 - x0) * h / 72.0;
    final bar = Paint()
      ..color = soft
      ..strokeWidth = 10
      ..strokeCap = StrokeCap.round;
    canvas.drawLine(Offset(x0, y), Offset(x1, y), bar);
    final zone = Paint()
      ..color = primary.withValues(alpha: 0.55 + 0.35 * pulse)
      ..strokeWidth = 10
      ..strokeCap = StrokeCap.round;
    canvas.drawLine(Offset(x0, y), Offset(xOf(24), y), zone);
    final tick = Paint()
      ..color = text.withValues(alpha: 0.6)
      ..strokeWidth = 2;
    for (final h in const <int>[0, 24, 48, 72]) {
      final x = xOf(h.toDouble());
      canvas.drawLine(Offset(x, y + 8), Offset(x, y + 14), tick);
      final tp = TextPainter(
        text: TextSpan(text: h == 0 ? 'Lahir' : '$h jam', style: TextStyle(color: text, fontSize: 11, fontWeight: FontWeight.w700)),
        textDirection: TextDirection.ltr,
      )..layout();
      final dx = (x - tp.width / 2).clamp(0.0, size.width - tp.width);
      tp.paint(canvas, Offset(dx, y + 16));
    }
    final mx = xOf(hours);
    canvas.drawCircle(Offset(mx, y), 11, Paint()..color = Colors.white);
    canvas.drawCircle(Offset(mx, y), 8, Paint()..color = const Color(0xFFF2B33D));
  }

  @override
  bool shouldRepaint(_TimelinePainter old) => old.hours != hours || old.pulse != pulse || old.primary != primary;
}
