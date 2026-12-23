# Profil Suara Bumiliy: konfigurasi produksi v6

Status: **APPROVED BY PIC (22 Desember 2026)**. Persetujuan mencakup kualitas suara, tempo, intonasi, dan jeda kedua profil.

Yang dikunci: engine VoxCPM2, `reference.wav` (beserta SHA-256-nya), tempo referensi 0,79× (C) dan 0,80× (B), `cfg_value` 2.0, `inference_timesteps` 10, `seed` 42, serta rentang jeda. Semuanya tidak diubah tanpa alasan teknis dan persetujuan PIC. Tidak ada lagi pemilihan sampel atau tuning suara.

Panduan produksi per batch ada di `PRODUCTION.md`. Lisensi semua alat ada di `LICENSES.md`.

| Pemakaian | Profile ID | Sumber suara | Folder |
|---|---|---|---|
| Semua narasi artikel | `BUMILIY-VOICE-ARTICLE-C` | Sampel C (Calm Natural Health Educator) | `voice_profiles/article_C/` |
| Semua narasi Video Edukasi Interaktif | `BUMILIY-VOICE-VIDEO-B` | Sampel B (Warm Friendly Storyteller) | `voice_profiles/video_B/` |

Sampel A tidak dipakai. Profil artikel dan video tidak boleh dicampur.

## Mesin dan metode

- Engine: VoxCPM2 (`openbmb/VoxCPM2`, lisensi Apache-2.0). Berjalan lokal di CPU, tanpa API berbayar atau kuota.
- Metode: *ultimate cloning*: `generate(text, prompt_wav_path=reference.wav, prompt_text=reference_transcript, reference_wav_path=reference.wav)`. Parameter: `cfg_value` 2.0, `inference_timesteps` 10, `seed` 42.
- Satu paragraf disintesis dalam satu panggilan. Referensi, transkrip dan seed sama untuk setiap paragraf.
- `controllable_cloning` (v1–v3) **DEPRECATED**. Instruksi gaya tidak mengubah tempo. Detailnya di `../experiments/README.md`.

## Referensi suara (disimpan bersama SHA-256)

`reference.wav` adalah sampel aslinya yang diperlambat dengan rubberband. Pitch dan formant tetap. Yang diubah hanya tempo referensi, bukan audio hasil. VoxCPM2 mengikuti ritme referensi, jadi tempo 140–150 kata/menit lahir dari sintesis, bukan dari memperlambat pemutaran.

| Profil | File | Tempo referensi | SHA-256 |
|---|---|---|---|
| Artikel C | `source_sample_C.wav` (asli) | 1,00 | `c4c4a1d4161b210c75d1a6615b40634c36de5d137e8de776d202195d0e09f09e` |
| Artikel C | `reference.wav` | 0,79 | `9274d5695ea0c95a9b00b084e13e5d7031417ffd51f7baf384f8354f75fc8b9d` |
| Video B | `source_sample_B.wav` (asli) | 1,00 | `38b91b876f02f9930cce499d2beb944f35fc0fc5862ec6446e446f44d1f08da2` |
| Video B | `reference.wav` | 0,80 | `7546672765ad39ad3d903af7e184a860dc9fedfff3f7678b3e11fefb6026d019` |

Referensi v4 (0,90 dan 0,93) diarsipkan di `../experiments/references_v4/`. Di v5, tes panjang dengan referensi itu keluar 172–177 kata/menit setelah jeda dirapikan, jadi terlalu cepat.

## Menjalankan

Bobot model tidak ikut paket ini. Semua lokasi model diatur di satu tempat, `scripts/paths.py`, relatif terhadap folder `production/`:

| Model | Lokasi bawaan | Variabel lingkungan untuk memindahkan |
|---|---|---|
| VoxCPM2 | `models/VoxCPM2` | `VOXCPM2_MODEL_DIR` |
| Forced aligner (cache Hugging Face) | `models/hf` | `BUMILIY_ALIGNER_CACHE` |
| Whisper (hanya cek) | `models/whisper` | `BUMILIY_WHISPER_CACHE` |
| ECAPA (hanya cek) | `models/ecapa` | `BUMILIY_ECAPA_DIR` |
| Seluruh folder model | `models/` | `BUMILIY_MODELS_DIR` |

`model_dir_default` di `profile.json` (`../../models/VoxCPM2`, relatif terhadap folder profil) menunjuk ke folder yang sama. `synth.py` menolak jalan kalau keduanya berbeda. Tidak ada API key yang dipakai atau disimpan.

```
python scripts/synth.py voice_profiles/article_C/profile.json work/raw narration_src/<ID>.txt
python scripts/synth.py voice_profiles/video_B/profile.json  work/raw narration_src/<ID>.txt
```

Penyusunan akhir lewat `scripts/finalize.py`, satu kali per naskah:

1. Gabungkan potongan per paragraf.
2. Lakukan *forced alignment*.
3. Rapikan jeda.
4. Lakukan *forced alignment* ulang pada audio akhir.

Hasilnya `.wav` (48 kHz, 16-bit), `.mp3` (192 kbps), `.words.json`, `.pauses.json` dan `.paragraphs.json`. Pengecekan ada di `scripts/verify.py`.

Kebutuhan memori: model dimuat hemat memori (`scripts/vox_lowmem.py`, bf16 + mmap). Proses sintesis tetap memakai sekitar 4,6 GB bobot.

## Aturan teks

Aturannya ada di `scripts/lexicon.py`. Sintesis dan aligner memakai aturan yang sama, jadi sorot kata "KIA" menutupi persis bunyi "ka-i-a". Teks di layar tidak pernah diubah.

- Angka diucapkan sebagai kata ("24" menjadi "dua puluh empat").
- Singkatan dieja dengan nama huruf Indonesia: KIA → ka-i-a, IGD → i-ge-de, TcB → te-ce-be, TSB → te-es-be. ASI dibaca sebagai kata. Entri baru ditambahkan di `lexicon.py`, bukan di naskah.
- Garis miring dibaca "atau" ("putih/air" → "putih atau air").
- Koma sebelum partikel "ya"/"nih" dihapus dari teks yang diucapkan, supaya "ya" menempel pada kata sebelumnya.
- Singkatan yang membuka paragraf atau kalimat ditulis berhuruf kapital di teks ucapan ("Te-ce-be"). Alasannya: di batch01, "te-ce-be"/"te-es-be" kecil di awal paragraf membuat VoxCPM2 mengeluarkan sekitar 1 detik bunyi tanpa arti sebelum kata itu.
- "Catat" dan "Catatan" ditulis kecil di teks ucapan. Dengan huruf C kapital, kata ini terbaca dengan "k" ("Katatan").

Untuk teks uji v6, hasilnya sama persis dengan aturan lama (sudah dicek).

## Jeda

Jeda diukur sebagai **jeda yang terdengar**: celah tanpa suara antara dua kata, yaitu di bawah −35 dB dari puncak file. Napas di dalam celah dihitung sebagai jeda. Ekor kata yang masih berbunyi tidak dihitung.

| Tanda | Rentang |
|---|---|
| Koma | 0,15–0,22 s |
| Akhir kalimat (. ? !) | 0,35–0,45 s |
| Antar-paragraf | 0,60–0,75 s |
| Sebelum "ya" | tidak diberi jeda |

Di dalam rentangnya, jeda sedikit lebih panjang setelah frasa yang lebih panjang, jadi tidak seragam seperti timer.

Yang diubah hanya bagian paling sunyi (di bawah −45 dB), dengan menyisakan minimal 0,03 s di samping bunyi. Sampel ucapan tidak pernah diregangkan atau dipotong. Bila model mengucapkan koma tanpa berhenti sama sekali, jeda itu dibiarkan apa adanya. Menyisipkan hening di tengah bunyi akan terdengar seperti potongan.

Perbaikan teknis sejak batch01: setiap sambungan antara bunyi dan hening (jeda yang ditambah/dipotong, serta sambungan antar-paragraf) diberi fade 8 ms.

- Alasannya: di audio uji v6 ada 4 sambungan yang langsung turun ke hening digital dari level sekitar −34 dB.
- Hasil setelah fade: semua sambungan di bawah −62 dB, dan durasi tidak berubah (28,14 s dan 62,20 s).
- Fade hanya menyentuh 8 ms bagian sunyi di samping sambungan. Suara, tempo, dan jedanya tidak berubah.

## Timestamp sorot kata

- Dibuat dengan *CTC forced alignment* (`scripts/align.py`, frame 20 ms) langsung pada audio akhir, memakai teks di layar sebagai kata yang disorot.
- **Produksi (mulai batch01):** `indonesian-nlp/wav2vec2-large-xlsr-indonesian`, Apache-2.0, dipatok ke commit `c481c72ac326e0a1ca6ea64dd09add845d0ef42a` (safetensors).
- **Audio uji v6:** `MahmoudAshraf/mms-300m-1130-forced-aligner`, CC BY-NC 4.0, tidak dipakai lagi untuk produksi. Alasan dan hasil ujinya ada di `LICENSES.md`.
- Whisper hanya dipakai untuk memeriksa, bukan sebagai sumber timestamp.

## Hasil verifikasi v6

Semua angka diukur pada audio akhir. Tabel lengkap ada di `output/verification/`.

| Audio | Durasi | Kata | Kata/menit | Koma (median, rentang) | Akhir kalimat | Paragraf | Jeda sebelum "ya" | WER Whisper |
|---|---|---|---|---|---|---|---|---|
| Revisi_Artikel_SampelC_v6 | 28,27 s | 65 | 138,0 | 0,15 (0,15–0,17) | 0,38 (0,35–0,42) | – | 0,08 | 0,000 |
| Revisi_Video_SampelB_v6 | 28,14 s | 65 | 138,6 | 0,15 (0,15–0,17) | 0,38 (0,02–0,42) | – | 0,09 | 0,000 |
| TesPanjang_Artikel_SampelC_v6 | 63,05 s | 156 | 148,5 | 0,17 (0,02–0,19) | 0,40 (0,35–0,43) | 0,66–0,67 | 0,01 | 0,013 |
| TesPanjang_Video_SampelB_v6 | 62,20 s | 149 | 143,7 | 0,15 (0,01–0,18) | 0,37 (0,35–0,39) | 0,62–0,63 | 0,00 / 0,00 / 0,10 | 0,013 |

Jeda di luar rentang hanya ada di tiga tempat. Di ketiganya model mengucapkan dua kata tanpa berhenti, jadi jeda dibiarkan:

- "Bunda." di Revisi Video, 0,02 s
- "pagi," di Tes Panjang Artikel, 0,02 s
- "Halo," di Tes Panjang Video, 0,01 s

Ketepatan timestamp terhadap energi audio:

- Awal kata setelah jeda meleset median 20–55 ms. Maksimum 50–80 ms, kecuali satu kata di Tes Panjang Video yang meleset 260 ms.
- Akhir kata dari aligner sekitar 110–120 ms lebih awal daripada akhir bunyinya, karena ekor kata tidak dihitung. Untuk sorot kata, yang menentukan adalah awal kata berikutnya.
- Kata pertama dimulai 0–20 ms setelah bunyi pertama.
- Kata terakhir berakhir 60–140 ms sebelum bunyi terakhir.

Partikel "ya" terdengar di keenam posisi. Whisper mengenalinya dengan probabilitas 0,85–1,00. Durasi ucapan "ya" 80–120 ms.

## Pemeriksaan kata berskor rendah di audio uji v6 (22 Des)

Dari 435 kata, 16 berskor di bawah 0,5 dengan aligner MMS: 13 kali "bayi", serta "24", "Tenaga", dan "ya.". "Nah" (0,59) ikut diperiksa. Pemeriksaannya dilakukan pada audio aslinya dengan tiga cara:

1. Diselaraskan ulang dengan aligner kedua yang independen (`indonesian-nlp/wav2vec2-large-xlsr-indonesian`). Awal semua kata, termasuk ke-16 kata ini, sama dalam selisih ≤ 40 ms.
2. Tingkat energi audio dicek tiap 20 ms di sekitar kata yang didahului jeda.
3. Posisinya dibandingkan dengan Whisper.

Hasil per kata:

- **"Tenaga"** (tes panjang artikel): hening di bawah −55 dB dari 56,24 s, lalu bunyi mulai sekitar 56,56 s. Aligner memberi 56,54 s, jadi **benar**. Whisper (56,18 s) keliru karena memasukkan jedanya ke dalam kata.
- **"Tenang"** (tes panjang video): bunyi mulai sekitar 18,10 s, aligner 18,08 s. **Benar.**
- **"Nah"** (tes panjang video): bunyi mulai sekitar 40,18–40,20 s, aligner 40,24 s, jadi **terlambat 40–60 ms**. Tidak digeser: selisih ini kecil dan kedua aligner sepakat.
- **"24"** (artikel pendek): 18,12–18,80 s, dan kata berikutnya "jam" mulai 18,88 s. Kedua aligner sepakat, dan skornya di aligner baru 0,986.
- **"bayi"**: kedua aligner sepakat (selisih 0–20 ms). Di aligner baru skornya median 0,895. Jadi skor rendah di MMS menunjukkan model itu kurang yakin pada bunyi "ba-yi", **bukan posisi yang salah**.
- **"ya."** (tes panjang artikel): 20,90–20,98 s. Kedua aligner sepakat, dan bila potongan itu diputar sendiri, Whisper mendengarnya sebagai "Iya".

**Tidak ada timestamp yang digeser.**

Whisper ternyata tidak andal pada potongan pendek: ia mendengar "baik", "Bye", atau "Terima kasih". Karena itu Whisper tidak dipakai untuk mengoreksi apa pun.

Selisih 260 ms pada "Halo, → Bunda!" bukan kesalahan aligner. Di situ tidak ada jeda (level tidak pernah turun di bawah −28 dB), jadi pengukuran berbasis energi tidak berlaku. Tabel lengkapnya ada di `output/verification/lowscore_word_check.csv` dan `aligner_word_comparison.csv`.

## Identitas suara (jujur)

Pengukur identitas yang dipakai adalah ECAPA-TDNN dari SpeechBrain, dengan cosine similarity. Alat ini **tidak bisa memisahkan Sampel C dari Sampel B**: kemiripan keduanya 0,982.

| Audio hasil | Mirip Sampel C | Mirip Sampel B |
|---|---|---|
| Artikel pendek | 0,919 | 0,895 |
| Artikel panjang | 0,903 | 0,882 |
| Video pendek | 0,900 | 0,902 |
| Video panjang | 0,893 | 0,893 |

Hasil artikel sedikit lebih dekat ke C. Hasil video sama dekatnya ke B dan ke C. Karena itu tidak bisa diklaim bahwa C dan B adalah dua identitas pembicara yang berbeda. Keduanya berasal dari deskripsi Voice Design dan terdengar berdekatan. Perbedaannya terutama ada pada gaya dan tinggi nada:

- Artikel C: F0 median per paragraf 224–236 Hz.
- Video B: F0 median per paragraf 230–248 Hz, variasi nada 3,98–4,38 semiton (C: 3,42–3,73).

Konsistensi antar-paragraf di tes panjang:

- Tempo bicara per paragraf (tanpa jeda paragraf): artikel 152,6 / 160,1 / 144,2 kata/menit, video 148,7 / 153,9 / 146,4. Paragraf 2 artikel paling cepat.
- Kemiripan per paragraf ke sampel sumber 0,86–0,90 dan tidak menurun di batas potongan.
