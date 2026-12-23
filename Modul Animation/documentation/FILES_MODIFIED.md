# File aplikasi yang diubah

Basis: `origin/main` commit `9e3ff48` (branch lokal `feature/bumiliy-education`, tidak di-commit/push).

| File | Perubahan | Alasan |
|---|---|---|
| `aplikasi/packages/bumiliy_education/` | diperbarui ke paket final: 211 file teks (integration_patch.diff), 40 file biner baru dan 0 diganti (BINARY_ASSETS.csv) | Folder sudah ada di main (versi paket sebelumnya, commit tim 3497a20); isinya kini sama dengan `Modul Animation/flutter_package/` |
| `aplikasi/bumiliy/` | tidak diubah | Tim sudah menambah dependency `path: ../packages/bumiliy_education` dan tab Edukasi yang membuka paket |

Dibiarkan apa adanya: `.dart_tool/package_config.json`, `.dart_tool/package_graph.json`, `.dart_tool/version`, `pubspec.lock` (dibuat tooling tim di folder paket; sebaiknya tidak di-commit — keputusan tim).
File paket lama yang dihapus: tidak ada. BiliCam, Supabase, auth, Skrining, profil, histori, routing, dan tema tim tidak disentuh.
