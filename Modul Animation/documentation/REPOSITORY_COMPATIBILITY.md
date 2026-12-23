# Kompatibilitas dengan repository DTK-BABY

Diperiksa terhadap `syalfa-ui/DTK-BABY` `origin/main` commit `9e3ff48` (diambil langsung dari GitHub, 23 Des 2026). Snapshot ZIP
yang dikirim user berisi commit `77664cc`; sejak itu ada 4 commit baru dari `syalfa-ui` (01.31–02.15 WIB): `3497a20` menambah
paket ini (versi sebelumnya) di `aplikasi/packages/bumiliy_education/`, `58f11a0` menambah `.dart_tool/` dan `pubspec.lock` di
`Modul Animation/flutter_package/BUMILIY_FLUTTER_PAGE_02/`, `9e3ff48` memecah `main.dart` menjadi `lib/screens/`, `lib/data/`,
`lib/widgets/`, `lib/theme.dart`, menambah Supabase (`supabase_flutter`, `aplikasi/supabase/`), login, dan memperbarui BiliCam.

| Aspek | Repo (9e3ff48) | Modul |
|---|---|---|
| Lokasi aplikasi | `aplikasi/bumiliy/` | paket di `aplikasi/packages/bumiliy_education/` (path dependency `../packages/bumiliy_education`, sudah ada di `pubspec.yaml` host) |
| SDK | Dart `>=3.13.7`, Flutter `>=3.47.0` (pubspec.lock host); CI Flutter 3.47.9 | Dart `^3.13.7`, Flutter `>=3.47.0` |
| Dependency | host: camera, crypto, flutter_tts, image, share_plus, shared_preferences, supabase_flutter, flutter_localizations | paket: video_player ^2.14.1, audioplayers ^6.8.1, shared_preferences ^2.5.6 — sudah teresolusi di `pubspec.lock` host (2.14.1, 6.8.1, 2.5.6); dependency paket tidak berubah dari versi di main |
| CI | `.github/workflows/build-bumiliy.yml`: pub get → `flutter analyze --no-fatal-infos --no-fatal-warnings` → `flutter test` → `flutter build apk --debug` pada push/PR yang menyentuh `aplikasi/bumiliy/**` atau `aplikasi/packages/**` | paket ikut dikompilasi lewat path dependency |
| Navigasi | `lib/screens/shell.dart`: bottom bar, tab 1 = `EducationScreen` ("Edukasi") | `EducationScreen` (`lib/screens/education_screens.dart`, milik tim) membuka `BumiliyEducation.center`, glosarium, dan pelajaran per topik |
| API paket yang dipakai host | `BumiliyEducation`, `BumiliyEducationScope`, `EducationHost`, `EducationPalette`, `EducationRepository`, `EducationCatalog`, `ArticleEntry`, `ArticlePage`, `GlossaryPage` | semua ada dan diekspor di paket final; perubahan paket sejak versi di main hanya tambahan opsional (`isClinicalReviewMode`, `publicationStatus`, parameter `reviewMode` berdefault) |
| Tema | `lib/theme.dart` (pink `#C2386E`, Nunito) + palet lewat `EducationPalette` di adaptor host | warna dari adaptor host |
| BiliCam (tim) | `lib/bilicam/` (diperbarui di 9e3ff48) | tidak disentuh; modul tidak mengimpor BiliCam |
| Supabase / login (tim) | `lib/data/supabase_backend.dart`, `lib/screens/auth_screens.dart`, `aplikasi/supabase/` | tidak disentuh; modul tetap offline (aset lokal), kemajuan belajar di `shared_preferences` berawalan `bumiliy_edu.` |
| Mode penelitian / review | adaptor host tidak mengubah `isResearchParticipant` / `isClinicalReviewMode` | default `false`: panduan riset dan konten terbatas tidak tampil bagi pengguna umum |
| File hasil tooling | `.dart_tool/` dan `pubspec.lock` ikut ter-commit di folder paket dan di `Modul Animation/flutter_package/BUMILIY_FLUTTER_PAGE_02/` | dibiarkan; sebaiknya dihapus dari git dan dimasukkan `.gitignore` (keputusan tim) |

## Ukuran aset

Video MP4 720×1280 (H.264) dan narasi MP3 menambah ukuran APK; angka pastinya ada di `MODULE_MANIFEST.json`
(`asset_bytes`). Bila perlu mengecilkan APK, video dapat dipindah ke unduhan terpisah tanpa mengubah format metadata.

## Belum diverifikasi

Kompilasi dan uji perangkat belum dijalankan di lingkungan pembuatan modul (lihat `integration/INTEGRATION_GUIDE.md`). Status build:
`NOT BUILT` sampai CI atau laptop tim menjalankan analyze, test, dan build.
