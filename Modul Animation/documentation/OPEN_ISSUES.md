# Hal yang masih terbuka

Basis repo: `origin/main` commit `9e3ff48`. Status produksi saat dokumen ini dibuat: 28/28 artikel bernarasi final, 20/20 narasi video, 20/20 MP4.

## 1. Build dan uji aplikasi — NOT BUILT

Flutter SDK tidak tersedia di lingkungan pembuatan modul dan pub.dev diblokir, jadi `flutter pub get`, `flutter analyze`, `flutter test`,
dan `flutter build apk --debug` belum dijalankan. Workflow repo `.github/workflows/build-bumiliy.yml` menjalankan keempatnya pada push atau
pull request yang menyentuh `aplikasi/packages/**`; push branch/PR perlu persetujuan pemilik repo. Uji manual: `documentation/BUILD_REPORT.md`.

## 2. Review klinis

Status konten artikel: CONTENT_READY 28. Semua teks dan narasi berstatus draf sampai direview tenaga kesehatan;
audio siap tidak sama dengan disetujui klinis. Konten terbatas (`RESTRICTED_PROTOCOL_GATED`, 8 item: ART-C07, ART-C08, ART-C09, ART-C12, VTOP-C05, VTOP-C06, VTOP-C07, VTOP-C09)
hanya tampil bila host mengaktifkan `isClinicalReviewMode`; adaptor host tim tidak mengaktifkannya.

## 3. File hasil tooling yang ter-commit di repo (tidak disentuh)

- `Modul Animation/flutter_package/BUMILIY_FLUTTER_PAGE_02/.dart_tool/package_config.json`
- `Modul Animation/flutter_package/BUMILIY_FLUTTER_PAGE_02/.dart_tool/package_graph.json`
- `Modul Animation/flutter_package/BUMILIY_FLUTTER_PAGE_02/.dart_tool/version`
- `Modul Animation/flutter_package/BUMILIY_FLUTTER_PAGE_02/pubspec.lock`
- `aplikasi/packages/bumiliy_education/.dart_tool/package_config.json`
- `aplikasi/packages/bumiliy_education/.dart_tool/package_graph.json`
- `aplikasi/packages/bumiliy_education/.dart_tool/version`
- `aplikasi/packages/bumiliy_education/pubspec.lock`
- `aplikasi/bilicam/`: sisa `.dart_tool/`, `.flutter-plugins-dependencies`, `android/.gradle`, `build/` setelah aplikasi BiliCam lama digabung
  ke `aplikasi/bumiliy` (commit tim `76bf11a`). Bukan bagian modul.

Rekomendasi (keputusan tim): hapus dari git dan tambahkan `.dart_tool/`, `build/`, `.gradle/` ke `.gitignore`. `pubspec.lock` paket tidak dipakai saat
paket menjadi path dependency.

## 4. Folder pembungkus lama di `Modul Animation/` (9 folder)

`BUMILIY_CONTENT_PAGE_01`, `BUMILIY_CONTENT_PAGE_02`, `BUMILIY_CONTENT_PAGE_03`, `BUMILIY_CONTENT_PAGE_04`, `BUMILIY_CONTENT_PAGE_05`, `BUMILIY_FLUTTER_PAGE_01`, `BUMILIY_FLUTTER_PAGE_02`, `BUMILIY_FLUTTER_PAGE_03`, `BUMILIY_SUPPORT_PAGE_01`.
Isinya sudah ada (identik atau versi lebih baru) di struktur final. Hapus hanya setelah file final terverifikasi di lokasi yang benar
(sheet "Audit Folder Lama" di `GITHUB_UPLOAD_GUIDE.xlsx`). File sisa tanpa padanan: `Modul Animation/content/.gitkeep`, `Modul Animation/flutter_package/.gitflutter`, `Modul Animation/ok`.

## 5. Ukuran aset

Aset paket: 284 MB (narasi MP3 149 MB, video MP4 125 MB). Semua masuk APK. Modul tersimpan dua kali di repo (`Modul Animation/flutter_package/` dan `aplikasi/packages/bumiliy_education/`).
Opsi bila perlu (keputusan tim, belum diterapkan): bitrate narasi lebih rendah, video sebagai unduhan terpisah, atau satu salinan saja.

## 6. QA audio

Setiap narasi dicek otomatis: Whisper (transkrip terhadap teks lisan, per paragraf), forced alignment untuk timestamp kata, ECAPA/F0/
spectral centroid/tempo terhadap referensi profil. Disarankan tim mendengar ulang sampel istilah medis sebelum rilis, terutama:
- ART-C07 paragraf 4: lolos setelah varian ejaan Whisper disamakan (`plaster`/`plester`, `tapping`/`taping`, `hots`/`Hotz`);
- istilah bahasa Inggris di artikel/video celah bibir (mis. *nasal stent*, *conformer*) yang di beberapa paragraf ditranskripsi
  dengan ejaan lain oleh Whisper (di bawah ambang penandaan paragraf).
