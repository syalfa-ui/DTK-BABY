import 'package:flutter/material.dart';

import '../host/education_host.dart';

enum _Zone { eyes, face, trunk, legs, palms }

const Map<_Zone, String> _zoneTitle = <_Zone, String>{
  _Zone.eyes: 'Bagian putih mata',
  _Zone.face: 'Wajah',
  _Zone.trunk: 'Dada dan perut',
  _Zone.legs: 'Kaki',
  _Zone.palms: 'Telapak tangan dan telapak kaki',
};

// Texts follow ART-B03 and ART-B06.
const Map<_Zone, String> _zoneText = <_Zone, String>{
  _Zone.eyes: 'Kuning dapat terlihat pada bagian putih mata (sklera). Sampaikan kepada tenaga kesehatan bila Bunda melihatnya.',
  _Zone.face: 'Kuning dapat terlihat pada kulit, misalnya kulit wajah. Sampaikan kepada tenaga kesehatan bila Bunda melihatnya.',
  _Zone.trunk: 'Kuning dapat terlihat pada kulit dada dan perut. Sampaikan kepada tenaga kesehatan bila Bunda melihatnya.',
  _Zone.legs: 'Kuning yang menyebar sampai ke kaki dinilai sebagai kuning yang berat dan memerlukan penanganan segera.',
  _Zone.palms: 'Telapak tangan atau telapak kaki yang tampak kuning perlu segera dinilai, pada usia berapa pun.',
};

const Set<_Zone> _urgent = <_Zone>{_Zone.legs, _Zone.palms};

/// Tap a part of the illustrated baby to read where yellow can be seen and
/// which places need a prompt check. Illustration only, not a colour reference.
class JaundiceBodyMap extends StatefulWidget {
  const JaundiceBodyMap({super.key});

  @override
  State<JaundiceBodyMap> createState() => _JaundiceBodyMapState();
}

class _JaundiceBodyMapState extends State<JaundiceBodyMap> {
  _Zone? _sel;

  @override
  Widget build(BuildContext context) {
    final p = context.eduPalette;
    final sel = _sel;
    return Container(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 14),
      decoration: BoxDecoration(color: p.surface, borderRadius: BorderRadius.circular(20), border: Border.all(color: p.soft, width: 1.5)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
        Row(children: <Widget>[
          Icon(Icons.touch_app_rounded, color: p.primary),
          const SizedBox(width: 8),
          Expanded(child: Text('Di mana kuning terlihat?', style: TextStyle(fontWeight: FontWeight.w900, fontSize: 16, color: p.text))),
        ]),
        const SizedBox(height: 4),
        Text('Ketuk bagian tubuh pada ilustrasi.', style: TextStyle(fontSize: 12.5, color: p.text.withValues(alpha: 0.7))),
        const SizedBox(height: 8),
        AspectRatio(
          aspectRatio: 0.82,
          child: LayoutBuilder(builder: (context, box) {
            final size = Size(box.maxWidth, box.maxHeight);
            return GestureDetector(
              onTapDown: (d) {
                final z = _BabyPainter.hit(size, d.localPosition);
                if (z != null) setState(() => _sel = z);
              },
              child: CustomPaint(size: size, painter: _BabyPainter(selected: sel, line: p.text, fill: const Color(0xFFF6D3C2), wrap: p.soft)),
            );
          }),
        ),
        const SizedBox(height: 8),
        Wrap(
          spacing: 6,
          runSpacing: 6,
          children: _Zone.values
              .map((z) => ChoiceChip(
                    selected: sel == z,
                    selectedColor: p.secondary,
                    label: Text(_zoneTitle[z]!, style: TextStyle(color: p.text, fontWeight: FontWeight.w700, fontSize: 12)),
                    onSelected: (_) => setState(() => _sel = z),
                  ))
              .toList(),
        ),
        const SizedBox(height: 10),
        if (sel != null)
          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: (_urgent.contains(sel) ? p.danger : p.purple).withValues(alpha: 0.1),
              borderRadius: BorderRadius.circular(14),
            ),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
              Text(_zoneTitle[sel]!, style: TextStyle(fontWeight: FontWeight.w900, color: p.text)),
              const SizedBox(height: 4),
              Text(_zoneText[sel]!, style: TextStyle(color: p.text, height: 1.4)),
            ]),
          ),
        const SizedBox(height: 10),
        Text(
          'Warna kulit tidak dapat dipakai untuk menebak kadar bilirubin. Bila Bunda tidak melihat warna kuning, '
          'itu juga belum berarti bayi pasti aman. Warna pada ilustrasi bukan acuan penilaian.',
          style: TextStyle(fontSize: 12.5, height: 1.4, color: p.text.withValues(alpha: 0.75)),
        ),
      ]),
    );
  }
}

class _BabyPainter extends CustomPainter {
  _BabyPainter({required this.selected, required this.line, required this.fill, required this.wrap});

  final _Zone? selected;
  final Color line;
  final Color fill;
  final Color wrap;

  static Map<_Zone, List<Rect>> zones(Size s) {
    final w = s.width;
    final h = s.height;
    Rect r(double cx, double cy, double rw, double rh) => Rect.fromCenter(center: Offset(cx * w, cy * h), width: rw * w, height: rh * h);
    return <_Zone, List<Rect>>{
      _Zone.palms: <Rect>[r(0.22, 0.53, 0.1, 0.075), r(0.78, 0.53, 0.1, 0.075), r(0.38, 0.95, 0.1, 0.06), r(0.62, 0.95, 0.1, 0.06)],
      _Zone.eyes: <Rect>[r(0.44, 0.17, 0.07, 0.035), r(0.56, 0.17, 0.07, 0.035)],
      _Zone.face: <Rect>[r(0.5, 0.17, 0.3, 0.25)],
      _Zone.legs: <Rect>[r(0.4, 0.78, 0.13, 0.28), r(0.6, 0.78, 0.13, 0.28)],
      _Zone.trunk: <Rect>[r(0.5, 0.48, 0.36, 0.33), r(0.29, 0.45, 0.12, 0.2), r(0.71, 0.45, 0.12, 0.2)],
    };
  }

  static _Zone? hit(Size s, Offset p) {
    final z = zones(s);
    for (final k in const <_Zone>[_Zone.palms, _Zone.eyes, _Zone.face, _Zone.legs, _Zone.trunk]) {
      for (final r in z[k]!) {
        if (r.inflate(4).contains(p)) return k;
      }
    }
    return null;
  }

  @override
  void paint(Canvas canvas, Size size) {
    final z = zones(size);
    final stroke = Paint()
      ..color = line.withValues(alpha: 0.55)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2;
    final skin = Paint()..color = fill;
    final diaper = Paint()..color = wrap;
    final glow = Paint()..color = const Color(0xFFF2C94C).withValues(alpha: 0.75);
    void part(_Zone zone, Rect rect, {bool oval = true, Paint? paint}) {
      final pp = (selected == zone) ? glow : (paint ?? skin);
      final rr = RRect.fromRectAndRadius(rect, Radius.circular(rect.shortestSide / (oval ? 2 : 4)));
      canvas.drawRRect(rr, pp);
      canvas.drawRRect(rr, stroke);
    }

    final t = z[_Zone.trunk]!;
    part(_Zone.trunk, t[1]);
    part(_Zone.trunk, t[2]);
    final l = z[_Zone.legs]!;
    part(_Zone.legs, l[0]);
    part(_Zone.legs, l[1]);
    part(_Zone.trunk, t[0], oval: false);
    final w = size.width;
    final h = size.height;
    final d = Rect.fromCenter(center: Offset(0.5 * w, 0.62 * h), width: 0.38 * w, height: 0.1 * h);
    canvas.drawRRect(RRect.fromRectAndRadius(d, Radius.circular(d.height / 2)), diaper);
    for (final r in z[_Zone.palms]!) {
      part(_Zone.palms, r);
    }
    part(_Zone.face, z[_Zone.face]!.first);
    for (final r in z[_Zone.eyes]!) {
      final pp = selected == _Zone.eyes ? glow : (Paint()..color = Colors.white);
      canvas.drawOval(r, pp);
      canvas.drawOval(r, stroke);
      canvas.drawCircle(r.center, r.height * 0.28, Paint()..color = line);
    }
    final mouth = Paint()
      ..color = line.withValues(alpha: 0.6)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2
      ..strokeCap = StrokeCap.round;
    canvas.drawArc(Rect.fromCenter(center: Offset(0.5 * w, 0.225 * h), width: 0.07 * w, height: 0.03 * h), 0.2, 2.7, false, mouth);
  }

  @override
  bool shouldRepaint(_BabyPainter old) => old.selected != selected || old.line != line;
}
