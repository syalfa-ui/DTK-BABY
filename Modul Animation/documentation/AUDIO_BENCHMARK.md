# Benchmark produksi narasi (VoxCPM2, CPU)

Dibuat 23 Dec 2026 00:49 UTC. Semua angka diukur di mesin produksi ini; tidak ada angka perkiraan di tabel.

## Mesin

- CPU: Intel(R) Xeon(R) Processor @ 2.10GHz, 2 core; flag: avx2 avx512f avx512_bf16 avx512_vnni amx_bf16
- RAM: 7 GB
- GPU: tidak ada (nvidia-smi tidak ada, /dev/nvidia* tidak ada)
- Model: VoxCPM2 bf16 (4,58 GB safetensors), bobot dipetakan dari disk (mmap)

## Metode lama: satu paragraf per panggilan (VoxCPM.generate)

- ART-B01 paragraf 1, 2 thread: 19.52 s audio dalam 172.6 s → RTF 8.84
- 8 paragraf VTOP-C05 #1–5 dan VTOP-C06 #1–3: 57.44 s audio dalam 786.3 s → RTF 13.69 (sebagian run ini berjalan bersamaan dengan pekerjaan packaging di CPU yang sama)
- 1 thread vs 2 thread: ±1,36–1,43 s per langkah dengan 1 thread vs ±0,87 s dengan 2 thread → 2 thread dipakai
- 2 worker paralel × 1 thread: worker kedua dihentikan OOM killer (8 GB RAM tidak cukup untuk dua salinan model saat dimuat) → paralel antar-proses tidak dipakai

## Metode baru: batched synthesis (beberapa paragraf per forward pass)

Model, prompt referensi, cfg 2,0, timesteps 10, dan seed 42 per paragraf sama dengan metode lama; hanya penjadwalannya yang berbeda. Setiap paragraf memakai generator noise sendiri yang di-seed 42, sehingga noise-nya identik dengan saat dibuat sendirian.

| Batch (B) | Audio (s) | Waktu (s) | RTF | Per langkah (s) | Prefill (s) | Loop (s) | Decode VAE (s) |
|---|---|---|---|---|---|---|---|
| 1 | 8.96 | 53.6 | 5.98 | 0.746 | 4.59 | 41.76 | 7.21 |
| 2 | 15.68 | 74.1 | 4.73 | 0.942 | 9.44 | 52.76 | 11.86 |
| 4 | 30.72 | 111.8 | 3.64 | 1.155 | 20.46 | 68.16 | 23.08 |
| 8 | 57.6 | 182.8 | 3.17 | 1.542 | 49.34 | 90.98 | 42.39 |

Uji pada paragraf yang sama dengan metode lama (B=8: 8 paragraf VTOP-C05/C06). B=8 vs run lama di paragraf yang sama: 13.69 → 3.17 (≈4.3× lebih cepat).

### Kesetiaan terhadap metode lama

| B | Paragraf | Durasi baru vs lama (s) | Korelasi 1 s pertama | Korelasi seluruh tumpang-tindih |
|---|---|---|---|---|
| 1 | VTOP-C05#1 | 8.96 vs 8.96 | 0.998 | 0.996 |
| 2 | VTOP-C05#1 | 8.96 vs 8.96 | 0.996 | 0.997 |
| 2 | VTOP-C05#2 | 6.72 vs 6.72 | 0.994 | 0.856 |
| 4 | VTOP-C05#1 | 8.96 vs 8.96 | 0.986 | 0.976 |
| 4 | VTOP-C05#2 | 6.72 vs 6.72 | 0.999 | 0.845 |
| 4 | VTOP-C05#3 | 5.6 vs 5.6 | 0.998 | 0.962 |
| 4 | VTOP-C05#4 | 9.44 vs 9.44 | 1.000 | 0.906 |
| 8 | VTOP-C05#1 | 9.12 vs 8.96 | 0.995 | 0.615 |
| 8 | VTOP-C05#2 | 6.72 vs 6.72 | 0.999 | 0.887 |
| 8 | VTOP-C05#3 | 5.6 vs 5.6 | 0.992 | 0.934 |
| 8 | VTOP-C05#4 | 9.44 vs 9.44 | 1.000 | 0.769 |
| 8 | VTOP-C05#5 | 7.68 vs 7.68 | 0.996 | 0.958 |
| 8 | VTOP-C06#1 | 7.68 vs 7.68 | 0.995 | 0.990 |
| 8 | VTOP-C06#2 | 5.6 vs 5.6 | 1.000 | 0.995 |
| 8 | VTOP-C06#3 | 5.76 vs 5.76 | 0.555 | 0.280 |

B=1 mereproduksi WAV lama (durasi sama, korelasi 0,996). Dalam batch, pembulatan bf16 sedikit berbeda sehingga lintasan autoregresif bisa bercabang menjadi sampel lain yang tetap sah; kualitas dan identitas suara diperiksa terpisah (VOICE_CONSISTENCY.md).

## Produksi dengan B=8

| Batch | Paragraf | Audio (s) | Waktu (s) | RTF |
|---|---|---|---|---|
| 1 | VTOP-C07#1, VTOP-C07#2, VTOP-C07#3, VTOP-C07#4, VTOP-C07#5 | 34.4 | 114 | 3.33 |
| 2 | VTOP-C09#1, VTOP-C09#2, VTOP-C09#3, VTOP-C09#4, VTOP-C09#5 | 29.8 | 102 | 3.41 |
| 3 | ART-B01#11, ART-B01#12, ART-B01#5, ART-B01#6, ART-B01#8, ART-B01#9 | 131.4 | 351 | 2.67 |
| 4 | ART-B01#10, ART-B01#2, ART-B01#3, ART-B01#4, ART-B01#7 | 87.8 | 274 | 3.12 |
| 5 | ART-B02#1, ART-B03#1, ART-B03#14, ART-B03#16, ART-B03#5, ART-B04#6, ART-B05#12, ART-B05#3 | 187.5 | 472 | 2.52 |
| 6 | ART-B02#13, ART-B02#9, ART-B03#13, ART-B03#17, ART-B03#6, ART-B03#8, ART-B04#11, ART-B05#1 | 177.0 | 522 | 2.95 |
| 7 | ART-B02#16, ART-B02#6, ART-B03#12, ART-B04#13, ART-B04#18, ART-B04#9, ART-B05#14, ART-B05#17 | 167.0 | 595 | 3.56 |
| 8 | ART-B02#11, ART-B02#12, ART-B02#14, ART-B04#1, ART-B04#16, ART-B04#3, ART-B05#4, ART-B05#7 | 155.8 | 421 | 2.70 |
| 9 | ART-B02#3, ART-B03#10, ART-B03#3, ART-B03#4, ART-B03#7, ART-B04#4, ART-B05#15, ART-B05#6 | 139.4 | 404 | 2.90 |
| 10 | ART-B04#17, ART-B04#2, ART-B04#5, ART-B04#7, ART-B04#8, ART-B05#16, ART-B05#2, ART-B05#8 | 119.5 | 349 | 2.92 |
| 11 | ART-B02#2, ART-B02#5, ART-B02#8, ART-B03#2, ART-B04#12, ART-B04#15, ART-B05#11, ART-B05#13 | 101.6 | 288 | 2.83 |
| 12 | ART-B02#10, ART-B02#4, ART-B03#11, ART-B04#10, ART-B04#14, ART-B05#10, ART-B05#5, ART-B05#9 | 73.0 | 221 | 3.03 |
| 13 | ART-B02#15, ART-B02#7, ART-B03#15, ART-B03#9 | 24.8 | 103 | 4.15 |
| 14 | ART-B06#12, ART-B06#5, ART-B08#11, ART-B08#14, ART-B08#5, ART-B09#4, ART-B10#1, ART-B10#6 | 191.5 | 481 | 2.51 |
| 15 | ART-B06#13, ART-B08#10, ART-B09#1, ART-B09#13, ART-B10#14, ART-B10#3, ART-B10#7, ART-B10#8 | 182.2 | 400 | 2.20 |
| 16 | ART-B06#10, ART-B06#17, ART-B08#1, ART-B08#16, ART-B08#8, ART-B08#9, ART-B09#20, ART-B10#16 | 166.1 | 395 | 2.38 |
| 17 | ART-B06#7, ART-B09#15, ART-B09#3, ART-B09#9, ART-B10#10, ART-B10#17, ART-B10#18, ART-B10#4 | 155.5 | 367 | 2.36 |
| 18 | ART-B06#1, ART-B06#16, ART-B08#3, ART-B08#4, ART-B09#16, ART-B09#17, ART-B09#18, ART-B09#8 | 137.8 | 356 | 2.58 |
| 19 | ART-B06#8, ART-B08#12, ART-B08#15, ART-B09#11, ART-B09#12, ART-B10#12, ART-B10#15, ART-B10#9 | 131.0 | 356 | 2.72 |
| 20 | ART-B06#11, ART-B06#2, ART-B08#7, ART-B09#2, ART-B09#6, ART-B09#7, ART-B10#11, ART-B10#2 | 111.2 | 322 | 2.90 |
| 21 | ART-B06#3, ART-B08#13, ART-B08#2, ART-B08#6, ART-B09#10, ART-B09#19, ART-B09#5, ART-B10#13 | 81.4 | 292 | 3.58 |
| 22 | ART-B06#14, ART-B06#15, ART-B06#4, ART-B06#6, ART-B06#9, ART-B09#14, ART-B10#5 | 40.2 | 163 | 4.07 |
| 23 | ART-B12#3, ART-B12#8, ART-B13#12, ART-B13#3, ART-B14#12, ART-B15#1, ART-B15#10, ART-B15#11 | 193.8 | 530 | 2.74 |
| 24 | ART-B12#11, ART-B12#6, ART-B13#10, ART-B14#11, ART-B14#14, ART-B14#5, ART-B15#4, ART-B15#6 | 177.0 | 500 | 2.83 |
| 25 | ART-B12#15, ART-B13#15, ART-B13#4, ART-B14#15, ART-B15#12, ART-B15#16, ART-B15#3, ART-B15#8 | 163.2 | 424 | 2.60 |
| 26 | ART-B12#1, ART-B12#14, ART-B13#1, ART-B13#6, ART-B14#13, ART-B14#7, ART-B14#9, ART-B15#7 | 138.9 | 334 | 2.41 |
| 27 | ART-B12#13, ART-B12#5, ART-B12#7, ART-B13#8, ART-B14#1, ART-B14#3, ART-B15#14, ART-B15#15 | 115.5 | 269 | 2.33 |
| 28 | ART-B12#10, ART-B13#13, ART-B13#14, ART-B14#10, ART-B14#6, ART-B14#8, ART-B15#13, ART-B15#5 | 97.9 | 241 | 2.47 |
| 29 | ART-B12#12, ART-B12#2, ART-B13#2, ART-B13#7, ART-B13#9, ART-B14#2, ART-B14#4, ART-B15#2 | 80.0 | 195 | 2.44 |
| 30 | ART-B12#4, ART-B12#9, ART-B13#11, ART-B13#5, ART-B15#9 | 25.9 | 88 | 3.38 |
| 31 | ART-C01#1, ART-C01#15, ART-C01#6, ART-C01#8, ART-C02#5, ART-C02#7, ART-C02#8, ART-C04#10 | 177.3 | 491 | 2.77 |
| 32 | ART-C01#16, ART-C01#4, ART-C01#5, ART-C02#12, ART-C02#9, ART-C03#1, ART-C03#12, ART-C04#16 | 162.2 | 427 | 2.63 |
| 33 | ART-C02#3, ART-C03#10, ART-C03#3, ART-C03#7, ART-C03#9, ART-C04#1, ART-C04#3, ART-C04#8 | 150.7 | 374 | 2.48 |
| 34 | ART-C01#12, ART-C01#3, ART-C02#1, ART-C02#10, ART-C02#2, ART-C03#4, ART-C04#5, ART-C04#7 | 136.5 | 328 | 2.41 |
| 35 | ART-C01#11, ART-C01#14, ART-C03#11, ART-C03#5, ART-C03#6, ART-C04#13, ART-C04#15, ART-C04#6 | 118.9 | 261 | 2.19 |
| 36 | ART-C01#10, ART-C01#7, ART-C02#4, ART-C02#6, ART-C03#8, ART-C04#14, ART-C04#2, ART-C04#4 | 90.4 | 240 | 2.65 |
| 37 | ART-C01#13, ART-C01#2, ART-C01#9, ART-C02#11, ART-C03#2, ART-C04#11, ART-C04#12, ART-C04#9 | 69.9 | 171 | 2.44 |
| 38 | ART-C05#10, ART-C05#3, ART-C10#4, ART-C10#6, ART-C11#1, ART-C11#4, ART-C11#5, ART-C13#1 | 189.1 | 434 | 2.30 |
| 39 | ART-C05#15, ART-C10#13, ART-C10#3, ART-C11#12, ART-C11#3, ART-C11#8, ART-C13#12, ART-C13#13 | 167.8 | 368 | 2.19 |
| 40 | ART-C05#4, ART-C10#1, ART-C10#7, ART-C10#8, ART-C10#9, ART-C13#10, ART-C13#6, ART-C13#8 | 153.8 | 360 | 2.34 |
| 41 | ART-C05#11, ART-C05#13, ART-C05#2, ART-C05#7, ART-C10#12, ART-C11#11, ART-C11#7, ART-C13#5 | 125.4 | 307 | 2.45 |
| 42 | ART-C05#1, ART-C05#6, ART-C05#8, ART-C05#9, ART-C11#10, ART-C13#11, ART-C13#3, ART-C13#4 | 111.0 | 279 | 2.52 |
| 43 | ART-C05#12, ART-C05#5, ART-C10#11, ART-C10#2, ART-C11#2, ART-C11#6, ART-C11#9, ART-C13#7 | 79.0 | 213 | 2.70 |
| 44 | ART-C05#14, ART-C10#10, ART-C10#5, ART-C13#2, ART-C13#9 | 30.7 | 108 | 3.51 |
| 45 | ART-C07#3, ART-C14#1, ART-C14#11, ART-C14#4, ART-C14#8, ART-X03#3, ART-X03#4, ART-X03#9 | 197.9 | 444 | 2.24 |
| 46 | ART-C07#1, ART-C07#10, ART-C07#7, ART-C08#8, ART-C14#14, ART-C14#3, ART-X03#1, ART-X03#13 | 170.2 | 389 | 2.29 |
| 47 | ART-C07#5, ART-C08#3, ART-C08#4, ART-C08#5, ART-C14#5, ART-C14#6, ART-X03#11, ART-X03#8 | 151.8 | 381 | 2.51 |
| 48 | ART-C07#2, ART-C07#6, ART-C07#8, ART-C08#1, ART-C08#6, ART-C14#13, ART-C14#7, ART-X03#2 | 133.3 | 297 | 2.23 |
| 49 | ART-C07#9, ART-C08#2, ART-C14#12, ART-C14#9, ART-X03#12, ART-X03#5, ART-X03#6, ART-X03#7 | 97.9 | 246 | 2.52 |
| 50 | ART-C07#4, ART-C08#7, ART-C14#10, ART-C14#2, ART-X03#10 | 39.5 | 134 | 3.39 |
| 51 | ART-C09#1, ART-C09#2, ART-C09#4, ART-C09#7, ART-C12#1, ART-C12#4, ART-C12#5, ART-C12#9 | 153.1 | 336 | 2.19 |
| 52 | ART-C09#3, ART-C09#5, ART-C09#6, ART-C12#2, ART-C12#3, ART-C12#6, ART-C12#7, ART-C12#8 | 107.7 | 282 | 2.62 |

Total produksi batched: 107.2 menit audio dalam 4.67 jam → RTF 2.61. Dengan metode lama (RTF 8.84, paragraf artikel) audio yang sama akan butuh ±15.8 jam.

## GPU (bila ingin lebih cepat lagi)

Skrip yang sama berjalan di GPU NVIDIA (CUDA) tanpa perubahan profil: muat model tanpa `vox_lowmem` (cukup `VoxCPM.from_pretrained(path, load_denoiser=False)`), lalu `python batch_worker.py G1 4 8`. Antrian, checkpoint per paragraf, dan manifest per artikel sama; hasil WAV + sidecar disalin ke `work/raw/` lalu `produce.finalize_batch(...)` dijalankan. Belum diukur di GPU di lingkungan ini (tidak ada GPU), jadi tidak ada angka GPU di sini.
