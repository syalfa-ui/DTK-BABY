# Konsistensi suara narasi batch04

Dibuat 23 Dec 2026 00:49 UTC. Narasi yang dibuat dengan *batched synthesis* dibandingkan dengan narasi jalur tunggal yang sudah disetujui untuk profil yang sama: ART-B07 untuk `BUMILIY-VOICE-ARTICLE-C`, dan 16 video lama untuk `BUMILIY-VOICE-VIDEO-B`. Waveform tidak harus identik; yang diuji identitas speaker, pitch, timbre, kecepatan bicara, dan pelafalan.

## Aturan lulus

- **BUMILIY-VOICE-ARTICLE-C**: ECAPA ke setiap referensi ≥ 0.972 (kemiripan terendah antar-segmen narasi referensi; median 0.98); F0 median 216.0–238.8 Hz; tempo 5.37–6.304 suku kata lisan/detik; spectral centroid 1001–1223 Hz; WER Whisper ≤ 0.08.
- **BUMILIY-VOICE-VIDEO-B**: ECAPA ke setiap referensi ≥ 0.688 (kemiripan terendah antar-segmen narasi referensi; median 0.896); F0 median 211.1–254.5 Hz; tempo 4.923–6.426 suku kata lisan/detik; spectral centroid 1040–1389 Hz; WER Whisper ≤ 0.08.
- Tempo dibandingkan dalam suku kata lisan per detik: kata tampil per menit meremehkan artikel yang penuh singkatan dan angka ("TcB" satu kata tampil, tiga suku kata lisan).
- Per paragraf: transkrip Whisper diselaraskan kata demi kata; paragraf dengan ≥ 2 kesalahan dan WER > 0,12 ditandai dan dibuat ulang.

## Referensi

| ID | Profil | F0 median (Hz) | Suku kata/detik | Kata tampil/menit | Centroid (Hz) | WER |
|---|---|---|---|---|---|---|
| ART-B07 | C | 227.4 | 5.837 | 145.7 | 1112.0 | 0.023 |
| VTOP-B01 | B | 222.2 | 5.78 | 132.4 | 1188.0 | 0.014 |
| VTOP-B02 | B | 232.7 | 5.625 | 134.7 | 1247.0 | 0.0 |
| VTOP-B03 | B | 242.4 | 5.529 | 124.9 | 1258.0 | 0.014 |
| VTOP-B04 | B | 235.5 | 5.698 | 131.7 | 1193.0 | 0.026 |
| VTOP-B05 | B | 235.5 | 5.503 | 132.5 | 1199.0 | 0.012 |
| VTOP-B06 | B | 231.4 | 5.541 | 120.9 | 1236.0 | 0.082 |
| VTOP-B07 | B | 228.7 | 5.813 | 120.1 | 1208.0 | 0.013 |
| VTOP-B08 | B | 241.0 | 5.351 | 122.9 | 1256.0 | 0.0 |
| VTOP-B09 | B | 226.1 | 5.838 | 120.3 | 1156.0 | 0.033 |
| VTOP-B10 | B | 232.7 | 5.402 | 124.6 | 1180.0 | 0.015 |
| VTOP-C01 | B | 232.7 | 5.61 | 125.4 | 1242.0 | 0.0 |
| VTOP-C02 | B | 224.8 | 5.683 | 134.9 | 1201.0 | 0.0 |
| VTOP-C03 | B | 238.2 | 5.683 | 131.4 | 1263.0 | 0.065 |
| VTOP-C04 | B | 239.6 | 5.95 | 133.1 | 1235.0 | 0.0 |
| VTOP-C08 | B | 236.8 | 5.495 | 115.6 | 1208.0 | 0.0 |
| VTOP-C10 | B | 224.8 | 5.791 | 128.9 | 1205.0 | 0.0 |

## Hasil

| ID | Profil | ECAPA min ke referensi | F0 median (Hz) | Suku kata/detik | Kata tampil/menit | Centroid (Hz) | WER | Paragraf ditandai | Lulus |
|---|---|---|---|---|---|---|---|---|---|
| ART-B01 | C | 0.992 | 226.1 | 5.72 | 140.5 | 1088.0 | 0.011 | — | YA |
| ART-B02 | C | 0.995 | 224.8 | 5.677 | 138.7 | 1102.0 | 0.011 | — | YA |
| ART-B03 | C | 0.996 | 227.4 | 5.656 | 139.0 | 1096.0 | 0.019 | — | YA |
| ART-B04 | C | 0.995 | 222.2 | 5.667 | 137.7 | 1107.0 | 0.031 | — | YA |
| ART-B05 | C | 0.994 | 222.2 | 5.608 | 138.5 | 1097.0 | 0.006 | — | YA |
| ART-B06 | C | 0.994 | 223.5 | 5.613 | 138.1 | 1111.0 | 0.016 | — | YA |
| ART-B08 | C | 0.995 | 227.4 | 5.711 | 129.0 | 1131.0 | 0.055 | — | YA |
| ART-B09 | C | 0.994 | 227.4 | 5.694 | 135.7 | 1100.0 | 0.017 | — | YA |
| ART-B10 | C | 0.995 | 228.7 | 5.574 | 134.9 | 1116.0 | 0.011 | — | YA |
| ART-B12 | C | 0.993 | 224.8 | 5.55 | 130.3 | 1147.0 | 0.033 | — | YA |
| ART-B13 | C | 0.994 | 227.4 | 5.606 | 134.6 | 1110.0 | 0.01 | — | YA |
| ART-B14 | C | 0.993 | 226.1 | 5.773 | 128.3 | 1098.0 | 0.015 | — | YA |
| ART-B15 | C | 0.996 | 227.4 | 5.6 | 139.7 | 1096.0 | 0.019 | — | YA |
| ART-C01 | C | 0.993 | 227.4 | 5.717 | 138.7 | 1124.0 | 0.002 | — | YA |
| ART-C02 | C | 0.988 | 231.4 | 5.677 | 132.9 | 1135.0 | 0.022 | — | YA |
| ART-C03 | C | 0.993 | 230.1 | 5.693 | 139.3 | 1106.0 | 0.019 | — | YA |
| ART-C04 | C | 0.994 | 227.4 | 5.659 | 137.0 | 1101.0 | 0.026 | — | YA |
| ART-C05 | C | 0.993 | 230.1 | 5.529 | 143.0 | 1103.0 | 0.004 | — | YA |
| ART-C10 | C | 0.994 | 226.1 | 5.83 | 140.2 | 1129.0 | 0.031 | — | YA |
| ART-C11 | C | 0.994 | 226.1 | 5.757 | 134.1 | 1119.0 | 0.034 | — | YA |
| ART-C13 | C | 0.992 | 223.5 | 5.651 | 132.9 | 1125.0 | 0.005 | — | YA |
| ART-C14 | C | 0.993 | 226.1 | 5.594 | 132.8 | 1116.0 | 0.002 | — | YA |
| ART-X03 | C | 0.992 | 227.4 | 5.712 | 136.0 | 1105.0 | 0.0 | — | YA |
| ART-C07 | C | 0.991 | 223.5 | 5.615 | 136.6 | 1134.0 | 0.033 | — | YA |
| ART-C08 | C | 0.992 | 226.8 | 5.74 | 139.5 | 1144.0 | 0.044 | — | YA |
| ART-C09 | C | 0.99 | 227.4 | 5.676 | 142.6 | 1152.0 | 0.026 | — | YA |
| ART-C12 | C | 0.992 | 223.5 | 5.772 | 138.3 | 1105.0 | 0.003 | — | YA |
| VTOP-C05 | B | 0.932 | 232.7 | 5.549 | 130.0 | 1279.0 | 0.012 | — | YA |
| VTOP-C06 | B | 0.935 | 232.7 | 5.544 | 134.8 | 1274.0 | 0.015 | — | YA |
| VTOP-C07 | B | 0.921 | 235.5 | 5.434 | 123.5 | 1290.0 | 0.016 | — | YA |
| VTOP-C09 | B | 0.945 | 234.1 | 5.471 | 136.8 | 1196.0 | 0.0 | — | YA |

31 dari 31 narasi lulus semua pemeriksaan.

Catatan: ECAPA tidak dapat membedakan sampel C dari sampel B (kemiripan 0,982 di antara keduanya); uji ini mendeteksi pergeseran suara, bukan membuktikan identitas. Paragraf yang dibuat ulang tercatat di `chunk_history` pada `meta.json` narasi masing-masing.
