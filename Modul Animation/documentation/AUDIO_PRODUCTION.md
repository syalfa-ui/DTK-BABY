# Produksi audio narasi

## Profil suara (terkunci, disetujui PIC — v6)

| Profil | Dipakai untuk | Pengaturan |
|---|---|---|
| `BUMILIY-VOICE-ARTICLE-C` | 28 narasi artikel dan 4 sapaan | VoxCPM2, tempo referensi 0.79×, cfg 2.0, timesteps 10, seed 42 |
| `BUMILIY-VOICE-VIDEO-B` | 20 narasi video VTOP | VoxCPM2, tempo referensi 0.80×, cfg 2.0, timesteps 10, seed 42 |

Tidak ada eksperimen suara, perubahan tempo/karakter, atau pemilihan suara baru. Tidak memakai ElevenLabs atau layanan berbayar.

## Setiap audio final berisi

`<ID>.mp3` (48 kHz, 192 kbps, mono), `<ID>.words.json` (timestamp per kata), `<ID>.paragraphs.json`, `<ID>.pauses.json`,
`<ID>.meta.json` (identitas profil, sha256, QA, label suara AI), `<ID>.script.txt` (naskah), `<ID>.spoken.txt` (teks lisan).

- Artikel & sapaan: `flutter_package/assets/education/narration/ART-*/`, `.../greetings/GREET-*/` (dibundel di aplikasi).
- Narasi video: `content/videos/narration/VTOP-*/` (sumber & QA; audionya sudah tertanam di MP4, jadi tidak dibundel dua kali).
- Master WAV 48 kHz dan potongan mentah tidak dibundel; tersimpan di backup produksi (`meta.json` mencatat sha256 WAV).

## Penyelarasan dan QA

- Forced aligner produksi: `indonesian-nlp/wav2vec2-large-xlsr-indonesian` (Apache-2.0). Aligner MMS non-komersial tidak dipakai.
- Pemeriksaan: Whisper large-v3-turbo (WER terhadap teks lisan), pengukuran jeda koma/kalimat/paragraf, skor kata rendah,
  drift identitas ECAPA, tempo per paragraf.
- Model VoxCPM2 (±4,6 GB) tidak dimasukkan ke aset runtime.

## Batch

| Batch | Isi |
|---|---|
| batch01 | ART-B07, 4 sapaan, VTOP-B01–B10 |
| batch02 | VTOP-C01, C02, C03, C04, C08, C10 |
| batch03 (22 Des) | Keputusan PIC: C01 (gabung jenis celah, tanpa sintesis), C02 (audio penyebab lama, tanpa sintesis), C03 (5 paragraf baru), C08 (paragraf 3), ART-B07 (paragraf 10) |

| batch04 (22–23 Des) | 23 artikel non-gated + ART-C07/C08/C09/C12 (profil ARTICLE-C) dan VTOP-C05/C06/C07/C09 (profil VIDEO-B), naskah lisan dari artikel final (judul, isi, callout, daftar dibacakan sebagai kalimat; daftar pustaka tidak dibacakan; pesan keselamatan di akhir) |

Hanya 7 paragraf yang disintesis ulang di batch03; semua audio lain yang sudah disetujui dipakai apa adanya.
Hasil QA per audio: `documentation/QA_REPORT.md`. Katalog produksi dan log batch: `content/catalog/`.

## Metode sintesis

- Batch01–03, VTOP-C05, VTOP-C06, dan paragraf pertama ART-B01: satu paragraf per panggilan (`VoxCPM.generate`), 2 thread CPU.
- Batch04 selebihnya: *batched synthesis* (`content/catalog/narration_tools/vox_batch.py`, `batch_worker.py`): hingga 8 paragraf
  dengan profil yang sama diproses dalam satu forward pass. Model, prompt referensi, cfg, timesteps, dan seed per paragraf sama;
  setiap paragraf memakai generator noise sendiri yang di-seed 42 sehingga noise-nya sama dengan bila dibuat sendirian.
  Paragraf yang memicu aturan bad-case pustaka dibuat ulang dengan jalur tunggal (seed 43, 44), sama seperti metode lama.
- Kecepatan terukur: `documentation/AUDIO_BENCHMARK.md`. Konsistensi suara terhadap ART-B07 dan 16 video lama:
  `documentation/VOICE_CONSISTENCY.md`.
- Checkpoint: setiap paragraf ditulis atomik (WAV + sidecar JSON) dan setiap teks mendapat manifest saat semua paragrafnya
  ada; proses yang berhenti dilanjutkan dari paragraf yang belum ada. Audio yang sudah valid tidak disintesis ulang.
- Mulai 23 Des 05.41 WIB worker memakai allocator jemalloc (`LD_PRELOAD`), hanya mengganti pengelolaan memori: page fault
  turun dari ±350 ribu/detik ke ±95 ribu/detik dan waktu sistem dari 33% ke 9%; batch panjang yang sebanding turun dari RTF 2,77
  ke 2,24–2,30. Self-check startup (VTOP-C05 paragraf 1 vs keluaran referensi) tetap identik: panjang 8,96 s, korelasi 0,9976.
- Finalisasi 15 artikel terakhir berjalan di dua proses satu-thread paralel (metode, model, dan pengaturan sama).

## Timestamp kata batch04

- Putaran QA pertama (VTOP-C07, ART-B02–B05) menjalankan forced alignment dua kali: pada audio gabungan dan pada audio
  final setelah jeda dibentuk. Timestamp dari alignment pertama yang digeser tepat sebesar setiap sisipan/potongan jeda
  berbeda median 8 ms (p95 ≤ 28 ms, n = 1.218 kata ART-B02/B03) dari alignment kedua, yaitu masih di dalam satu frame 20 ms.
- Mulai putaran kedua, timestamp memakai pergeseran tepat itu sehingga alignment kedua tidak perlu dijalankan
  (`FINALIZE_MAP_TIMESTAMPS=1`; tercatat di kolom `aligner` pada `words.json`). Pemeriksaan onset kata terhadap energi audio
  final dan Whisper tetap dijalankan pada audio final.
- Label aligner di semua `words.json` diperbaiki: yang dipakai sejak batch01 adalah `indonesian-nlp/wav2vec2-large-xlsr-indonesian`
  (Apache-2.0), sesuai `meta.json`; label lama "MMS-300m" keliru dan hanya teksnya yang diganti.
- Paragraf yang gagal pemeriksaan transkrip per paragraf dibuat ulang dengan jalur tunggal dan dicatat di `chunk_history`
  (contoh: VTOP-C07 paragraf 5, WER item 0,078 → 0,016).

## QA batch04

- Tiap narasi: forced alignment, Whisper large-v3-turbo (WER terhadap teks lisan), ECAPA, jeda koma/kalimat/paragraf,
  onset kata terhadap energi audio final. Mulai putaran 2 Whisper memakai greedy decoding (beam 1, tercatat sebagai
  `whisper_beam` di `meta.json`); sebelumnya beam 5.
- Per paragraf (`para_wer.py`): transkrip diselaraskan kata demi kata; paragraf dengan ≥ 2 kesalahan dan WER > 0,12
  didengar ulang dari potongannya sendiri dengan Whisper beam 5 (`confirm_flags.py`). Hanya yang terkonfirmasi dibuat ulang;
  tanda dari greedy decoding yang tidak terkonfirmasi (mis. "terima kasih…" yang dikarang Whisper di kalimat penutup) dicatat
  tanpa sintesis ulang.
- Ejaan Whisper untuk beberapa nama dan kata serapan disamakan di sisi transkrip saja: `plaster` → `plester` (ejaan Melayu),
  `tapping` → `taping`, `hots` → `Hotz` (nama). Ketiganya muncul konsisten di ART-C07, C08, C09 sementara kata lain di paragraf
  yang sama cocok, jadi dinilai sebagai varian ejaan ASR, bukan kata yang hilang atau terdistorsi. Dengan aturan ini ART-C07
  paragraf 4 (sebelumnya 3 "kesalahan" dari ketiga kata itu) lolos tanpa sintesis ulang; disarankan tim mendengar ulang
  paragraf tersebut.
- Konsistensi suara (`voice_compare.py`, laporan `VOICE_CONSISTENCY.md`): ECAPA, F0, spectral centroid, WER, dan tempo dalam
  suku kata lisan per detik terhadap ART-B07 (ARTICLE-C) dan 16 video lama (VIDEO-B).
- Leksikon lisan diperluas selama QA: rentang angka ("8–12" → "delapan sampai dua belas"), desimal ("55,8" → "… koma
  delapan"), "%" → "persen", tanda kurung → jeda koma (kata dalam kurung sempat terlewat/terucap kacau), "urine" → "urin".
  Setelah perubahan ini tidak ada angka mentah tersisa di teks lisan.

