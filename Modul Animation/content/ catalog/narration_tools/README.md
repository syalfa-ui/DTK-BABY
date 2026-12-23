# narration_tools

Skrip yang benar-benar dipakai untuk membuat narasi (VoxCPM2, profil v6 terkunci). Jalur relatif mengikuti folder
produksi `prod/` (lihat `paths.py`; model di `prod/models/VoxCPM2`, profil di `prod/voice_profiles/`).

| Skrip | Fungsi |
|---|---|
| `article_scripts.py` | Naskah lisan dari JSON artikel final (judul/daftar/callout jadi kalimat, pustaka tidak dibaca, pesan keselamatan di akhir) |
| `lexicon.py` | Bentuk lisan singkatan, angka, satuan (mis. NICE, AAP, mg/dL) |
| `queue_synth.py` | Worker antrian satu-paragraf-per-panggilan (metode lama) |
| `vox_batch.py`, `batch_worker.py` | Batched synthesis: hingga 8 paragraf satu profil per forward pass; seed per paragraf sama |
| `batch_selftest.py` | Uji kesetiaan & kecepatan batch terhadap paragraf yang sudah dibuat |
| `produce.py`, `finalize.py`, `align.py`, `pauses.py`, `verify.py` | Gabung paragraf, forced alignment, pembentukan jeda, MP3, QA (Whisper WER, ECAPA) |
| `voice_compare.py`, `phase_finalize.py` | Uji konsistensi suara (ECAPA, F0, kecepatan bicara, WER) terhadap narasi lama |
| `vox_lowmem.py` | Memuat model 4,6 GB di RAM 8 GB (bf16, bobot di-mmap) |

Lanjut dari checkpoint: `OMP_NUM_THREADS=2 python batch_worker.py W1 2 8 4` (paragraf yang sudah ada dipakai ulang),
lalu `python phase_finalize.py batches/batch04.json voice_check.json <ID...>`. Di GPU NVIDIA, muat model tanpa `vox_lowmem`.
