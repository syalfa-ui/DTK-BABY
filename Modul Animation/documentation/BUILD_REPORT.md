# Build report

Dibuat 2026-12-23T00:49+00:00. Basis: `origin/main` commit `9e3ff48`; branch lokal `feature/bumiliy-education` (tidak di-commit, tidak di-push).

## Status

| Pemeriksaan | Status |
|---|---|
| `flutter pub get` | NOT RUN — Flutter SDK tidak ada; pub.dev dan storage Flutter diblokir jaringan lingkungan ini (HTTP 403) |
| `flutter test` | NOT RUN |
| `flutter analyze` | NOT RUN |
| `flutter build apk --debug` | NOT RUN |
| Status integrasi | **NOT BUILT** (bukan INTEGRATED) |

## Pemeriksaan statis yang dijalankan

| Pemeriksaan | Hasil |
|---|---|
| Patch teks berlaku pada origin/main (`git apply --check`) | LULUS |
| Patch + file biner (BINARY_ASSETS.csv) menghasilkan paket final persis (sha256 per file) | LULUS |
| Aplikasi host bergantung pada `path: ../packages/bumiliy_education` | LULUS |
| Navigasi host: tab Edukasi → EducationScreen → `BumiliyEducation.center` | LULUS |
| Semua nama API paket yang dipakai host ada & diekspor (ArticleEntry, ArticlePage, BumiliyEducation, BumiliyEducationScope, EducationCatalog, EducationHost, EducationPalette, EducationRepository, GlossaryPage) | LULUS |
| File aplikasi tim (aplikasi/bumiliy, bilicam, supabase) tidak berubah | LULUS |
| Semua folder aset di `pubspec.yaml` paket ada dan berisi | LULUS |
| Setiap folder aset yang berisi file tercantum di `pubspec.yaml` paket | LULUS |
| Semua import relatif di `lib/` menunjuk file yang ada | LULUS |
| Semua paket yang diimpor dideklarasikan di pubspec paket (audioplayers, flutter, shared_preferences, video_player) | LULUS |
| Sintaks Dart (parser tree-sitter) lib + test + contoh integrasi | lihat QA_REPORT.md |

## Dependency

Dependency host (tidak diubah): flutter, flutter_localizations, bumiliy_education, camera, crypto, flutter_tts, image, share_plus, shared_preferences, supabase_flutter.
Paket: video_player ^2.14.1, audioplayers ^6.8.1, shared_preferences ^2.5.6 (sama dengan host). Resolusi versi transitif belum dapat
diperiksa tanpa pub.dev; jalankan `flutter pub get` untuk memastikan tidak ada konflik.

## Perintah di laptop/CI

```bash
cd aplikasi/packages/bumiliy_education && flutter pub get && flutter test
cd ../../bumiliy && flutter pub get
flutter analyze --no-fatal-infos --no-fatal-warnings
flutter build apk --debug
```

## Uji manual setelah build

1. Tab Edukasi (layar tim) → Education Center terbuka; tombol glosarium membuka glosarium.
2. Pilih Bilirubin, lalu Celah Bibir & Langit-langit (juga dari tautan topik di Beranda/kondisi).
3. Buka artikel → putar narasi (sapaan sesuai jam, sorotan per kata di transkrip), pause/lanjut.
4. Buka video → subtitle tampil; pada checkpoint video+audio+subtitle berhenti, kuis muncul; bintang 2/1/0; "Lanjutkan Video".
5. ART-B03: timeline 24 jam dan peta tubuh; ART-B06/B07/B15: peta tubuh.
6. Kembali (back) di setiap halaman tanpa error.
7. Item terbatas tidak tampil; set `isClinicalReviewMode = true` di adaptor host untuk melihatnya.
