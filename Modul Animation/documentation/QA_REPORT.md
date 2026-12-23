# Laporan QA

Dijalankan 2026-12-23T00:49+00:00. Pemeriksaan: 231; lulus: 231; gagal: 0.

Metode: katalog & ID; keberadaan setiap file yang dirujuk; teks tampil tanpa label draf/penanda sumber/"Anda"; semua gambar dibuka
(Pillow verify); audio: sha256 MP3 = meta, profil suara sesuai, timestamp kata di dalam durasi audio, skrip & teks lisan ada;
video: ffprobe (H.264/AAC, 720×1280), decode penuh `ffmpeg -f null` tanpa error, durasi = metadata, subtitle urut & di dalam
durasi, sinkron narasi diukur dengan korelasi silang audio MP4 vs WAV master (toleransi ±40 ms), kuis valid; kebersihan: tanpa
absolute path, file kosong, placeholder, main.dart; sintaks Dart (tree-sitter); `git apply --check` patch pada origin/main (commit di BUILD_REPORT.md).

Tidak dapat dijalankan di sini: `flutter analyze`, `flutter test`, `flutter build apk` (tidak ada Flutter SDK).

## Hasil

| Pemeriksaan | Hasil | Keterangan |
|---|---|---|
| 28 artikel kanonik di katalog | LULUS | 28 |
| 20 topik video di katalog | LULUS | 20 |
| ID artikel unik | LULUS |  |
| ID video unik | LULUS |  |
| Artikel BLOCKED tetap C07/C08/C09/C12 | LULUS | ART-C07,ART-C08,ART-C09,ART-C12 |
| Video BLOCKED tetap C05/C06/C07/C09 | LULUS | VTOP-C05,VTOP-C06,VTOP-C07,VTOP-C09 |
| ART-B10 hanya untuk peserta Mode Penelitian | LULUS |  |
| ART-X03 termasuk 28 kanonik (bukan ke-29) | LULUS |  |
| ART-B01 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-B02 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-B03 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-B04 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-B05 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-B06 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-B07 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-B08 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-B09 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-B10 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-B12 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-B13 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-B14 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-B15 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-C01 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-C02 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-C03 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-C04 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-C05 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-C07 protocol-gated: publikasi dibatasi (RESTRICTED_PROTOCOL_GATED) | LULUS |  |
| ART-C07 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-C08 protocol-gated: publikasi dibatasi (RESTRICTED_PROTOCOL_GATED) | LULUS |  |
| ART-C08 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-C09 protocol-gated: publikasi dibatasi (RESTRICTED_PROTOCOL_GATED) | LULUS |  |
| ART-C09 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-C10 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-C11 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-C12 protocol-gated: publikasi dibatasi (RESTRICTED_PROTOCOL_GATED) | LULUS |  |
| ART-C12 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-C13 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-C14 internal_review tidak ikut di aset aplikasi | LULUS |  |
| ART-X03 internal_review tidak ikut di aset aplikasi | LULUS |  |
| Semua file artikel, gambar, thumbnail ada | LULUS |  |
| Teks yang tampil tanpa label draf / penanda sumber / "Anda" | LULUS |  |
| Semua ilustrasi/thumbnail/poster dapat dibuka | LULUS |  |
| Audio ART-B01: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 225.48s, kata terakhir 225.48s |
| Audio ART-B02: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 240.50s, kata terakhir 240.10s |
| Audio ART-B03: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 285.77s, kata terakhir 285.32s |
| Audio ART-B04: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 288.86s, kata terakhir 288.42s |
| Audio ART-B05: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 271.20s, kata terakhir 271.20s |
| Audio ART-B06: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 236.40s, kata terakhir 235.98s |
| Audio ART-B07: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 158.59s, kata terakhir 158.30s |
| Audio ART-B08: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 272.16s, kata terakhir 271.72s |
| Audio ART-B09: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 307.68s, kata terakhir 307.23s |
| Audio ART-B10: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 316.63s, kata terakhir 316.16s |
| Audio ART-B12: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 225.24s, kata terakhir 224.82s |
| Audio ART-B13: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 206.04s, kata terakhir 205.64s |
| Audio ART-B14: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 236.64s, kata terakhir 236.21s |
| Audio ART-B15: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 268.49s, kata terakhir 268.05s |
| Audio ART-C01: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 251.38s, kata terakhir 250.96s |
| Audio ART-C02: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 196.44s, kata terakhir 196.05s |
| Audio ART-C03: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 181.37s, kata terakhir 181.02s |
| Audio ART-C04: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 224.30s, kata terakhir 223.91s |
| Audio ART-C05: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 214.85s, kata terakhir 214.45s |
| Audio ART-C07: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 166.13s, kata terakhir 165.77s |
| Audio ART-C08: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 121.32s, kata terakhir 121.03s |
| Audio ART-C09: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 111.12s, kata terakhir 110.78s |
| Audio ART-C10: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 204.62s, kata terakhir 204.24s |
| Audio ART-C11: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 199.54s, kata terakhir 199.16s |
| Audio ART-C12: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 133.68s, kata terakhir 133.35s |
| Audio ART-C13: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 190.03s, kata terakhir 189.67s |
| Audio ART-C14: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 236.28s, kata terakhir 235.88s |
| Audio ART-X03: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 216.19s, kata terakhir 215.82s |
| ART-B01 status audio sesuai file | LULUS |  |
| ART-B02 status audio sesuai file | LULUS |  |
| ART-B03 status audio sesuai file | LULUS |  |
| ART-B04 status audio sesuai file | LULUS |  |
| ART-B05 status audio sesuai file | LULUS |  |
| ART-B06 status audio sesuai file | LULUS |  |
| ART-B07 status audio sesuai file | LULUS |  |
| ART-B08 status audio sesuai file | LULUS |  |
| ART-B09 status audio sesuai file | LULUS |  |
| ART-B10 status audio sesuai file | LULUS |  |
| ART-B12 status audio sesuai file | LULUS |  |
| ART-B13 status audio sesuai file | LULUS |  |
| ART-B14 status audio sesuai file | LULUS |  |
| ART-B15 status audio sesuai file | LULUS |  |
| ART-C01 status audio sesuai file | LULUS |  |
| ART-C02 status audio sesuai file | LULUS |  |
| ART-C03 status audio sesuai file | LULUS |  |
| ART-C04 status audio sesuai file | LULUS |  |
| ART-C05 status audio sesuai file | LULUS |  |
| ART-C07 status audio sesuai file | LULUS |  |
| ART-C08 status audio sesuai file | LULUS |  |
| ART-C09 status audio sesuai file | LULUS |  |
| ART-C10 status audio sesuai file | LULUS |  |
| ART-C11 status audio sesuai file | LULUS |  |
| ART-C12 status audio sesuai file | LULUS |  |
| ART-C13 status audio sesuai file | LULUS |  |
| ART-C14 status audio sesuai file | LULUS |  |
| ART-X03 status audio sesuai file | LULUS |  |
| Audio GREET-PAGI: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 1.87s, kata terakhir 1.58s |
| Audio GREET-SIANG: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 1.70s, kata terakhir 1.46s |
| Audio GREET-SORE: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 1.78s, kata terakhir 1.50s |
| Audio GREET-MALAM: MP3 cocok meta, profil BUMILIY-VOICE-ARTICLE-C, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-ARTICLE-C, durasi 1.54s, kata terakhir 1.28s |
| Video VTOP-B01: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 35.21s, meta 35.21s |
| Video VTOP-B01: subtitle 10 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-B01: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-B01: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-B01: profil suara VIDEO-B | LULUS |  |
| Video VTOP-B02: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 40.50s, meta 40.49s |
| Video VTOP-B02: subtitle 10 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-B02: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-B02: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-B02: profil suara VIDEO-B | LULUS |  |
| Video VTOP-B03: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 38.50s, meta 38.52s |
| Video VTOP-B03: subtitle 10 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-B03: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-B03: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-B03: profil suara VIDEO-B | LULUS |  |
| Video VTOP-B04: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 39.00s, meta 39.01s |
| Video VTOP-B04: subtitle 10 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-B04: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-B04: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-B04: profil suara VIDEO-B | LULUS |  |
| Video VTOP-B05: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 41.50s, meta 41.52s |
| Video VTOP-B05: subtitle 11 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-B05: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-B05: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-B05: profil suara VIDEO-B | LULUS |  |
| Video VTOP-B06: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 36.67s, meta 36.66s |
| Video VTOP-B06: subtitle 9 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-B06: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-B06: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-B06: profil suara VIDEO-B | LULUS |  |
| Video VTOP-B07: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 43.88s, meta 43.88s |
| Video VTOP-B07: subtitle 11 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-B07: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-B07: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-B07: profil suara VIDEO-B | LULUS |  |
| Video VTOP-B08: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 39.04s, meta 39.05s |
| Video VTOP-B08: subtitle 10 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-B08: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-B08: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-B08: profil suara VIDEO-B | LULUS |  |
| Video VTOP-B09: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 34.83s, meta 34.82s |
| Video VTOP-B09: subtitle 10 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-B09: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-B09: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-B09: profil suara VIDEO-B | LULUS |  |
| Video VTOP-B10: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 35.71s, meta 35.69s |
| Video VTOP-B10: subtitle 9 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-B10: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-B10: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-B10: profil suara VIDEO-B | LULUS |  |
| Video VTOP-C01: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 61.83s, meta 61.82s |
| Video VTOP-C01: subtitle 17 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-C01: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-C01: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-C01: profil suara VIDEO-B | LULUS |  |
| Video VTOP-C02: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 37.29s, meta 37.30s |
| Video VTOP-C02: subtitle 10 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-C02: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-C02: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-C02: profil suara VIDEO-B | LULUS |  |
| Video VTOP-C03: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 45.50s, meta 45.49s |
| Video VTOP-C03: subtitle 11 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-C03: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-C03: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-C03: profil suara VIDEO-B | LULUS |  |
| Video VTOP-C04: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 33.25s, meta 33.25s |
| Video VTOP-C04: subtitle 10 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-C04: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-C04: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-C04: profil suara VIDEO-B | LULUS |  |
| Video VTOP-C05: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 40.42s, meta 40.40s |
| Video VTOP-C05: subtitle 10 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-C05: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-C05: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-C05: profil suara VIDEO-B | LULUS |  |
| Video VTOP-C06: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 33.33s, meta 33.34s |
| Video VTOP-C06: subtitle 10 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-C06: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-C06: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-C06: profil suara VIDEO-B | LULUS |  |
| Video VTOP-C07: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 35.50s, meta 35.49s |
| Video VTOP-C07: subtitle 10 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-C07: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-C07: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-C07: profil suara VIDEO-B | LULUS |  |
| Video VTOP-C08: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 36.58s, meta 36.57s |
| Video VTOP-C08: subtitle 10 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-C08: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-C08: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-C08: profil suara VIDEO-B | LULUS |  |
| Video VTOP-C09: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 32.92s, meta 32.90s |
| Video VTOP-C09: subtitle 9 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-C09: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-C09: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-C09: profil suara VIDEO-B | LULUS |  |
| Video VTOP-C10: H.264+AAC, 720x1280, durasi cocok metadata, decode penuh tanpa error | LULUS | video 34.17s, meta 34.18s |
| Video VTOP-C10: subtitle 10 cue berurutan dan di dalam durasi | LULUS |  |
| Video VTOP-C10: narasi sinkron (lag 0 ms) | LULUS |  |
| Video VTOP-C10: 2 kuis valid, jawaban benar ada di opsi, waktu urut | LULUS |  |
| Video VTOP-C10: profil suara VIDEO-B | LULUS |  |
| Audio VTOP-B01: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 30.84s, kata terakhir 30.60s |
| Audio VTOP-B02: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 36.12s, kata terakhir 36.00s |
| Audio VTOP-B03: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 34.15s, kata terakhir 33.88s |
| Audio VTOP-B04: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 34.66s, kata terakhir 34.38s |
| Audio VTOP-B05: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 37.15s, kata terakhir 37.02s |
| Audio VTOP-B06: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 32.30s, kata terakhir 32.06s |
| Audio VTOP-B07: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 39.50s, kata terakhir 39.30s |
| Audio VTOP-B08: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 34.68s, kata terakhir 34.44s |
| Audio VTOP-B09: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 30.46s, kata terakhir 30.22s |
| Audio VTOP-B10: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 31.32s, kata terakhir 31.12s |
| Audio VTOP-C01: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 57.46s, kata terakhir 57.46s |
| Audio VTOP-C02: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 32.93s, kata terakhir 32.76s |
| Audio VTOP-C03: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 41.14s, kata terakhir 40.94s |
| Audio VTOP-C04: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 28.90s, kata terakhir 28.68s |
| Audio VTOP-C05: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 36.05s, kata terakhir 35.90s |
| Audio VTOP-C06: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 28.97s, kata terakhir 28.72s |
| Audio VTOP-C07: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 31.13s, kata terakhir 30.92s |
| Audio VTOP-C08: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 32.21s, kata terakhir 31.96s |
| Audio VTOP-C09: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 28.54s, kata terakhir 28.40s |
| Audio VTOP-C10: MP3 cocok meta, profil BUMILIY-VOICE-VIDEO-B, timestamp dalam durasi, skrip+teks lisan+label AI ada | LULUS | profil BUMILIY-VOICE-VIDEO-B, durasi 29.81s, kata terakhir 29.60s |
| Tidak ada absolute path di file teks | LULUS |  |
| Tidak ada file kosong | LULUS |  |
| Tidak ada placeholder di aset aplikasi | LULUS |  |
| Tidak ada main.dart / kode anggota tim lain di ZIP | LULUS |  |
| Cek sintaks Dart (tree-sitter) lib + test | LULUS | files 23 syntax errors 0 |
| Cek sintaks Dart contoh integrasi | LULUS | files 2 syntax errors 0 |
| integration_patch.diff dapat diterapkan pada origin/main 9e3ff48 (git apply --check) | LULUS |  |
| Semua folder aset di pubspec.yaml ada dan berisi file | LULUS | 57 folder |

## Audio

| ID | Profil | Durasi | Kata | WER Whisper |
|---|---|---|---|---|
| ART-B01 | BUMILIY-VOICE-ARTICLE-C | 225.48 s | 528 | 0.011 |
| ART-B02 | BUMILIY-VOICE-ARTICLE-C | 240.50 s | 556 | 0.011 |
| ART-B03 | BUMILIY-VOICE-ARTICLE-C | 285.77 s | 662 | 0.019 |
| ART-B04 | BUMILIY-VOICE-ARTICLE-C | 288.86 s | 663 | 0.031 |
| ART-B05 | BUMILIY-VOICE-ARTICLE-C | 271.20 s | 626 | 0.006 |
| ART-B06 | BUMILIY-VOICE-ARTICLE-C | 236.40 s | 544 | 0.016 |
| ART-B07 | BUMILIY-VOICE-ARTICLE-C | 158.59 s | 385 | 0.023 |
| ART-B08 | BUMILIY-VOICE-ARTICLE-C | 272.16 s | 585 | 0.055 |
| ART-B09 | BUMILIY-VOICE-ARTICLE-C | 307.68 s | 696 | 0.017 |
| ART-B10 | BUMILIY-VOICE-ARTICLE-C | 316.63 s | 712 | 0.011 |
| ART-B12 | BUMILIY-VOICE-ARTICLE-C | 225.24 s | 489 | 0.033 |
| ART-B13 | BUMILIY-VOICE-ARTICLE-C | 206.04 s | 462 | 0.01 |
| ART-B14 | BUMILIY-VOICE-ARTICLE-C | 236.64 s | 506 | 0.015 |
| ART-B15 | BUMILIY-VOICE-ARTICLE-C | 268.49 s | 625 | 0.019 |
| ART-C01 | BUMILIY-VOICE-ARTICLE-C | 251.38 s | 581 | 0.002 |
| ART-C02 | BUMILIY-VOICE-ARTICLE-C | 196.44 s | 435 | 0.022 |
| ART-C03 | BUMILIY-VOICE-ARTICLE-C | 181.37 s | 421 | 0.019 |
| ART-C04 | BUMILIY-VOICE-ARTICLE-C | 224.30 s | 512 | 0.026 |
| ART-C05 | BUMILIY-VOICE-ARTICLE-C | 214.85 s | 512 | 0.004 |
| ART-C07 | BUMILIY-VOICE-ARTICLE-C | 166.13 s | 378 | 0.033 |
| ART-C08 | BUMILIY-VOICE-ARTICLE-C | 121.32 s | 282 | 0.044 |
| ART-C09 | BUMILIY-VOICE-ARTICLE-C | 111.12 s | 264 | 0.026 |
| ART-C10 | BUMILIY-VOICE-ARTICLE-C | 204.62 s | 478 | 0.031 |
| ART-C11 | BUMILIY-VOICE-ARTICLE-C | 199.54 s | 446 | 0.034 |
| ART-C12 | BUMILIY-VOICE-ARTICLE-C | 133.68 s | 308 | 0.003 |
| ART-C13 | BUMILIY-VOICE-ARTICLE-C | 190.03 s | 421 | 0.005 |
| ART-C14 | BUMILIY-VOICE-ARTICLE-C | 236.28 s | 523 | 0.002 |
| ART-X03 | BUMILIY-VOICE-ARTICLE-C | 216.19 s | 490 | 0.0 |
| GREET-PAGI | BUMILIY-VOICE-ARTICLE-C | 1.87 s | 3 | 0.0 |
| GREET-SIANG | BUMILIY-VOICE-ARTICLE-C | 1.70 s | 3 | 0.0 |
| GREET-SORE | BUMILIY-VOICE-ARTICLE-C | 1.78 s | 3 | 0.0 |
| GREET-MALAM | BUMILIY-VOICE-ARTICLE-C | 1.54 s | 3 | 0.0 |
| VTOP-B01 | BUMILIY-VOICE-VIDEO-B | 30.84 s | 68 | 0.014 |
| VTOP-B02 | BUMILIY-VOICE-VIDEO-B | 36.12 s | 81 | 0.0 |
| VTOP-B03 | BUMILIY-VOICE-VIDEO-B | 34.15 s | 71 | 0.014 |
| VTOP-B04 | BUMILIY-VOICE-VIDEO-B | 34.66 s | 76 | 0.026 |
| VTOP-B05 | BUMILIY-VOICE-VIDEO-B | 37.15 s | 82 | 0.012 |
| VTOP-B06 | BUMILIY-VOICE-VIDEO-B | 32.30 s | 65 | 0.082 |
| VTOP-B07 | BUMILIY-VOICE-VIDEO-B | 39.50 s | 79 | 0.013 |
| VTOP-B08 | BUMILIY-VOICE-VIDEO-B | 34.68 s | 71 | 0.0 |
| VTOP-B09 | BUMILIY-VOICE-VIDEO-B | 30.46 s | 61 | 0.033 |
| VTOP-B10 | BUMILIY-VOICE-VIDEO-B | 31.32 s | 65 | 0.015 |
| VTOP-C01 | BUMILIY-VOICE-VIDEO-B | 57.46 s | 120 | 0.0 |
| VTOP-C02 | BUMILIY-VOICE-VIDEO-B | 32.93 s | 74 | 0.0 |
| VTOP-C03 | BUMILIY-VOICE-VIDEO-B | 41.14 s | 90 | 0.065 |
| VTOP-C04 | BUMILIY-VOICE-VIDEO-B | 28.90 s | 64 | 0.0 |
| VTOP-C05 | BUMILIY-VOICE-VIDEO-B | 36.05 s | 78 | 0.012 |
| VTOP-C06 | BUMILIY-VOICE-VIDEO-B | 28.97 s | 65 | 0.015 |
| VTOP-C07 | BUMILIY-VOICE-VIDEO-B | 31.13 s | 64 | 0.016 |
| VTOP-C08 | BUMILIY-VOICE-VIDEO-B | 32.21 s | 62 | 0.0 |
| VTOP-C09 | BUMILIY-VOICE-VIDEO-B | 28.54 s | 65 | 0.0 |
| VTOP-C10 | BUMILIY-VOICE-VIDEO-B | 29.81 s | 64 | 0.0 |
