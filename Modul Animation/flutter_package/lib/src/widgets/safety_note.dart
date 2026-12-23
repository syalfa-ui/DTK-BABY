import 'package:flutter/material.dart';

import '../host/education_host.dart';

/// Friendly safety message shown on every article and video page. It replaces any
/// "draft" label: review status stays in the internal metadata only.
class SafetyNote extends StatelessWidget {
  const SafetyNote({super.key, this.compact = false});

  final bool compact;

  static const String purpose =
      'Informasi ini bertujuan membantu Bunda memahami kesehatan si Kecil dan bukan merupakan diagnosis.';
  static const String help =
      'Jika Bunda khawatir dengan kondisi si Kecil atau menemukan tanda bahaya, segera hubungi tenaga kesehatan '
      'atau kunjungi fasilitas kesehatan terdekat. Jika kondisi bayi tampak darurat, segera cari pertolongan di IGD.';

  @override
  Widget build(BuildContext context) {
    final p = context.eduPalette;
    final style = TextStyle(color: p.text, height: 1.4, fontSize: compact ? 12.5 : 13.5);
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: p.soft.withValues(alpha: 0.55),
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: p.secondary.withValues(alpha: 0.7)),
      ),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
        Icon(Icons.favorite_rounded, color: p.primary, size: 20),
        const SizedBox(width: 10),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: <Widget>[
            Text(purpose, style: style.copyWith(fontWeight: FontWeight.w700)),
            if (!compact) ...<Widget>[
              const SizedBox(height: 6),
              Text(help, style: style),
            ],
          ]),
        ),
      ]),
    );
  }
}
