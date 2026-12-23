# Produksi video animasi

## Cara video dibuat

Setiap VTOP adalah satu video edukasi utuh (bukan MP3 dengan gambar diam):

- **Timeline dari narasi final.** Batas tiap shot diambil dari segmen paragraf `meta.json` narasi yang disetujui; 1,4 detik
  kartu judul di awal, 3 detik kartu keselamatan di akhir.
- **Animasi 3D sinematik.** Render real-time headless (OpenGL 4.5 via EGL, llvmpipe) dengan MSAA 4×, shadow map 2048² PCF,
  depth of field, bloom, tone mapping ACES, vignette, grain.
- **Isi adegan.**
  - Karakter: ibu berhijab, perawat, dokter, peneliti, bayi bedong. Ekspresi, kedipan, gerak bicara, dan ibu menimang bayi.
  - Set ruangan rumah, klinik, ruang konsultasi, dan ruang bayi.
  - Model anatomi: pembuluh darah dengan sel darah merah, hati dan kantong empedu, sel hati, empedu–usus, molekul bilirubin
    dengan cahaya biru, wajah tanpa celah / celah unilateral / bilateral, langit-langit, potongan mulut, telinga, gigi, DNA.
  - Diagram 3D: timeline 0–72 jam, ikon tanda bahaya, alat bantu minum, rapor, meja dokumen, ponsel Mode Penelitian,
    koreksi pencahayaan, grafik ilustrasi.
- **Gerak kamera.** Orbit, dolly-in, crane ke atas meja, dan tracking di dalam pembuluh darah.
- **Overlay.** Kartu teks layar per shot (dari storyboard), label dengan garis penunjuk ke objek 3D, catatan "ilustrasi warna",
  dan transisi dissolve antar-shot.
- **Audio.** Narasi profil VIDEO-B ditambah musik latar instrumental lembut buatan kode. Musik ditekan (ducking) di bawah suara.
- **Subtitle.** WebVTT (dipakai aplikasi) dan SRT dari timestamp per kata. Cue tidak melewati batas shot, maksimal 2 baris
  × 38 karakter. Juga tertanam sebagai trek `mov_text`.
- **Kuis.** Tidak dibakar ke video. Aplikasi menampilkan overlay pada `quiz_checkpoints[].timestamp_ms` (akhir narasi shot
  checkpoint) lalu menjeda video, audio, dan subtitle bersamaan.
- **Format.** MP4 H.264 High (CRF 21, preset veryfast), AAC 128 kbps 48 kHz, 720×1280 (9:16), 24 fps, `faststart`.

Metadata per video (`assets/education/videos/<ID>/<ID>.video.json`): `video_topic_id`, `title`, `duration_ms`, `video_file`,
`poster_file`, `subtitle_file`, `narration_offset_ms`, `voice_profile`, `shots[]` (tujuan, waktu, teks layar, arahan visual, kamera,
transisi), `quiz_checkpoints[]` (quiz_id, after_shot, timestamp_ms, question, options, correct_option_id, explanation_correct,
feedback_incorrect, retry_policy, star_rule, resume_policy, source_ids).

Kode sumber lengkap ada di `content/videos/video_source/`: mesin render, pustaka adegan, rencana shot (`shots.py`), dan
penyusun film. Rencana shot memetakan setiap shot storyboard ke satu templat adegan. Label hanya mengulang kata dari narasi
atau teks layar.

## Referensi gaya

Tiga tautan YouTube referensi tidak dapat dibuka isinya dari lingkungan produksi (hanya metadata generik / rate limit), jadi
gaya mengikuti definisi "3D cinematic" di MASTER_PROMPT v2.2 §12.2. Batasannya: animasi prosedural bergaya ilustratif
(karakter stylized, bukan fotorealistik) yang dirender di CPU.

## Daftar video

| ID | Durasi | Ukuran | Shot | Cue subtitle | Kuis (ms) | Sinkron narasi |
|---|---|---|---|---|---|---|
| VTOP-B01 | 35.2 s | 5.9 MB | 5 | 10 | 11340, 22990 | +0 ms |
| VTOP-B02 | 40.5 s | 6.4 MB | 5 | 10 | 17330, 29530 | +0 ms |
| VTOP-B03 | 38.5 s | 6.2 MB | 5 | 10 | 15370, 29919 | +0 ms |
| VTOP-B04 | 39.0 s | 6.2 MB | 5 | 10 | 16530, 29110 | +0 ms |
| VTOP-B05 | 41.5 s | 6.7 MB | 5 | 11 | 18810, 32470 | +0 ms |
| VTOP-B06 | 36.7 s | 5.5 MB | 5 | 9 | 15220, 28139 | +0 ms |
| VTOP-B07 | 43.9 s | 5.9 MB | 5 | 11 | 17690, 33050 | +0 ms |
| VTOP-B08 | 39.0 s | 6.4 MB | 5 | 10 | 14720, 28119 | +0 ms |
| VTOP-B09 | 34.8 s | 5.8 MB | 5 | 10 | 14010, 25990 | +0 ms |
| VTOP-B10 | 35.7 s | 5.9 MB | 5 | 9 | 12950, 27759 | +0 ms |
| VTOP-C01 | 61.8 s | 9.6 MB | 10 | 17 | 39840, 53440 | +0 ms |
| VTOP-C02 | 37.3 s | 7.2 MB | 5 | 10 | 24490, 29270 | +0 ms |
| VTOP-C03 | 45.5 s | 6.9 MB | 5 | 11 | 16810, 33900 | +0 ms |
| VTOP-C04 | 33.2 s | 5.3 MB | 5 | 10 | 13660, 24390 | +0 ms |
| VTOP-C05 | 40.4 s | 6.0 MB | 5 | 10 | 16530, 30339 | +0 ms |
| VTOP-C06 | 33.3 s | 5.9 MB | 5 | 10 | 14330, 25610 | +0 ms |
| VTOP-C07 | 35.5 s | 5.6 MB | 5 | 10 | 14460, 26410 | +0 ms |
| VTOP-C08 | 36.6 s | 6.2 MB | 5 | 10 | 15170, 26699 | +0 ms |
| VTOP-C09 | 32.9 s | 5.6 MB | 5 | 9 | 13670, 25270 | +0 ms |
| VTOP-C10 | 34.2 s | 5.6 MB | 5 | 10 | 13560, 23710 | +0 ms |
