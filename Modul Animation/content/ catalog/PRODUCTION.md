# Produksi narasi Bumiliy (profil suara v6, APPROVED BY PIC)

## Struktur file

```
production/
  catalog/production_catalog.json   semua item: 28 artikel, 20 video VTOP, 4 sapaan; status konten dan status audio
  batches/batch01.json              isi batch: ID, tipe, profil suara, naskah, sumber, status review
  batches/batch02.json              batch02 (6 video Cleft) + open_issues yang perlu keputusan PIC
  batches/batchNN_report.csv        ringkasan per item: durasi, kata, kpm, ukuran, WER, jeda, kata skor rendah
  narration_src/<ID>.txt            naskah yang dibacakan, satu paragraf = satu segmen (shot untuk video)
  narration/<ID>/                   hasil per item (struktur sama untuk artikel, video, dan sapaan)
    <ID>.mp3            narasi final, 48 kHz mono, 192 kbps
    <ID>.wav            master, 48 kHz mono 16-bit
    <ID>.script.txt     teks di layar yang dibacakan
    <ID>.spoken.txt     teks yang diberikan ke VoxCPM2 (angka dan singkatan sebagai ucapan)
    <ID>.words.json     timestamp per kata (start_ms, end_ms, score) dari forced alignment pada audio final
    <ID>.paragraphs.json  indeks kata pertama/terakhir tiap segmen
    <ID>.pauses.json    jeda tiap tanda baca, sebelum dan sesudah penataan
    <ID>.meta.json      profil suara, sumber naskah, status review, durasi, ukuran, SHA-256, segmen, hasil pemeriksaan
  work/raw/                         potongan per paragraf hasil sintesis + manifest (bahan, bukan untuk aplikasi)
```

Untuk Flutter, yang dipakai cukup `narration/<ID>/<ID>.mp3`, `<ID>.words.json`, dan `<ID>.meta.json`:

- **Artikel:** putar `GREET-<PAGI|SIANG|SORE|MALAM>.mp3` sesuai jam lokal, lalu `ART-xx.mp3`. Timestamp setiap file dimulai dari 0.
- **Video:** `meta.json → segments` memberi `start_ms`/`end_ms` tiap shot (label shot dan timecode storyboard disertakan), supaya editor bisa menempatkan narasi per shot.
- **Label AI:** `meta.json → ai_voice_label`. Kartu model VoxCPM2 meminta konten buatan AI diberi label.
- **Status:** `meta.json → content_review_status` dan `audio_status`. Semua audio yang dibuat sebelum review klinis bertanda DRAFT.

## Menjalankan satu batch

```
python scripts/produce.py synth batches/batchNN.json          # VoxCPM2, satu proses per profil suara
python -c "import sys; sys.path.insert(0,'scripts'); import produce; produce.finalize_batch('batches/batchNN.json')"
```

**Bisa dilanjutkan bila terputus:**

- Teks yang manifest-nya sudah ada di `work/raw` tidak disintesis ulang.
- Item yang sudah punya `meta.json` tidak difinalisasi ulang.
- Jadi kalau satu proses gagal, hasil sebelumnya tidak hilang.

**Pengaman di `produce.py`:**

- Item berstatus BLOCKED ditolak.
- Artikel dan sapaan harus memakai `BUMILIY-VOICE-ARTICLE-C`, dan video harus memakai `BUMILIY-VOICE-VIDEO-B`.

## Aturan konten

- Naskah dibacakan apa adanya dari sumber yang tercatat di `meta.json → text.source`. Tidak ada isi klinis yang diubah atau ditambahkan.
- Item BLOCKED — NEEDS CLINICAL PROTOCOL tidak diproduksi:
  - Artikel: ART-C07, ART-C08, ART-C09, ART-C12.
  - Video: VTOP-C05, VTOP-C06, VTOP-C07, VTOP-C09.
- Artikel tanpa naskah narasi final tidak diproduksi. Paket konten v1.3 hanya memuat blueprint (kerangka dan poin bersumber) untuk 27 artikel. Naskah narasi lengkap baru ada untuk ART-B07 (AUD-B07).


## Status batch

| Batch | Isi | Status | Durasi total |
|---|---|---|---|
| batch01 | ART-B07, GREET-PAGI/SIANG/SORE/MALAM, VTOP-B01–B10 | selesai 22 Des 2026 | 506,2 s |
| batch02 | VTOP-C01, C02, C03, C04, C08, C10 | selesai 22 Des 2026 | 181,05 s |

Isu terbuka batch02 (detail di `batches/batch02.json → open_issues`):
- VTOP-C08: lafal "Cheiloplasty" dan "palatoplasty" perlu didengar PIC (Whisper mendengar "Ciloplasty"). Belum ada aturan lexicon untuk istilah ini.
- VTOP-C02 dan VTOP-C03: di sumber, isi narasi storyboard tertukar dengan judulnya (C02 berisi jenis celah, C03 berisi penyebab). Audio dibuat apa adanya dari storyboard.

Artikel selain ART-B07 belum punya audio. Draf teks 23 artikel ada di `Bumiliy_Article_Drafts_v0.1`; audio artikel baru disintesis setelah teksnya lolos content QA dan review.


## Batch 03 — keputusan PIC 22 Desember 2026 (2026-12-22T17:24:19+07:00)

Hanya bagian yang terdampak keputusan PIC yang diubah. Profil suara, tempo, cfg 2.0, timesteps 10, seed 42 tidak berubah.

| ID | Perubahan | Sintesis ulang |
|---|---|---|
| VTOP-C01 | Bagian jenis celah dari VTOP-C02 lama digabung (10 paragraf) | Tidak — potongan audio lama dipakai ulang |
| VTOP-C02 | Kini penyebab dan faktor risiko (audio VTOP-C03 lama) | Tidak |
| VTOP-C03 | Kini kesulitan menyusu, 5 paragraf baru | Ya, 5 paragraf |
| VTOP-C08 | Paragraf 3: operasi perbaikan bibir / langit-langit | Ya, 1 paragraf |
| ART-B07 | Paragraf 10: "Bunda" | Ya, 1 paragraf |

Hasil QA (Whisper large-v3-turbo, WER pada teks lisan): C01 0.000, C02 0.000, C03 0.065 (selisih hanya "ASI perah" ditulis
"asiprah" dan halusinasi Whisper "terima kasih telah menonton" di akhir hening), C08 0.000, ART-B07 0.023 (selisih penulisan
angka dan "screening"/"skrining"). Aligner produksi: indonesian-nlp/wav2vec2-large-xlsr-indonesian (Apache-2.0).
Arsip versi sebelumnya: work/archive/20261222_pic_decisions/ dan work/replaced/.
