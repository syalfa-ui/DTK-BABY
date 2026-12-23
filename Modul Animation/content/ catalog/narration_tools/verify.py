"""Checks a finalized narration against the Bumiliy voice requirements.

verify(stem, final_dir, refs, asr, ecapa) -> dict of measurements (one row) + per-paragraph rows + "ya" rows.
All numbers are measured on the final audio and its words.json; nothing is estimated.
"""
import os, re, json, difflib
import numpy as np, soundfile as sf, librosa, torch
from pauses import boundary, quiet_region, sound_gap
from align import spoken_words

def norm_tokens(text):
    out = []
    for t in text.split():
        out += [w.lower() for w in spoken_words(t)]
    return [re.sub(r"[^a-z]", "", w) for w in out if re.sub(r"[^a-z]", "", w)]

def wer(ref, hyp):
    sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False); err = 0
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op != "equal": err += max(a1 - a0, b1 - b0)
    return err / max(len(ref), 1)

def db_frames(y, sr, hop_s=0.01):
    hop = int(hop_s * sr); peak = np.abs(y).max() + 1e-9
    n = len(y) // hop
    return np.array([20 * np.log10(np.sqrt(np.mean(y[i*hop:(i+1)*hop] ** 2)) / peak + 1e-9) for i in range(n)]), hop

def embed(ecapa, y, sr):
    y16 = librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=16000)
    with torch.no_grad():
        e = ecapa.encode_batch(torch.tensor(y16)[None]).squeeze()
    return e / e.norm()

def verify(stem, final_dir, refs, asr, ecapa):
    y, sr = sf.read(os.path.join(final_dir, stem + ".wav")); y = y.astype(np.float32)
    W = json.load(open(os.path.join(final_dir, stem + ".words.json")))["words"]
    man_paras = json.load(open(os.path.join(final_dir, stem + ".paragraphs.json")))
    toks = [w["text"] for w in W]; s = np.array([w["start_ms"] for w in W]) / 1000; e = np.array([w["end_ms"] for w in W]) / 1000
    dur = len(y) / sr
    # transcript
    segs, _ = asr.transcribe(librosa.resample(y, orig_sr=sr, target_sr=16000), language="id", word_timestamps=True, beam_size=int(os.environ.get('WHISPER_BEAM', '5')), vad_filter=True)   # VAD: Whisper otherwise invents words in the final silence
    aw = [w for sg in segs for w in sg.words]
    hyp = norm_tokens(" ".join(w.word for w in aw)); ref = norm_tokens(" ".join(toks))
    # pauses (gap between aligned words) + silence inside each gap (energy)
    paras_last = set(p["last_word"] for p in man_paras[:-1])
    kinds = {"comma": [], "sentence": [], "paragraph": [], "before_particle": []}      # heard pause (sound-free gap, -35 dB)
    fa = {"comma": [], "sentence": [], "paragraph": [], "before_particle": []}         # aligner gap (word end -> next start)
    for i in range(len(W) - 1):
        k = boundary(toks[i], i in paras_last, toks[i + 1])
        nxt = re.sub(r"[^a-z]", "", toks[i + 1].lower())
        kk = "before_particle" if (k is None and nxt in ("ya", "nih")) else k
        if kk:
            g0, g1 = sound_gap(y, sr, e[i], s[i + 1])
            kinds[kk].append(round((g1 - g0) / sr, 3)); fa[kk].append(round(s[i+1] - e[i], 3))
    # alignment vs energy: around every pause >= 0.15 s, where does sound stop / start again?
    db, hop = db_frames(y, sr); loud = db > -35
    on_err, off_err = [], []
    for i in range(len(W) - 1):
        if s[i+1] - e[i] < 0.15: continue
        qa, qb = quiet_region(y, sr, int(e[i] * sr) - int(0.1 * sr), int(s[i+1] * sr) + int(0.1 * sr))
        if qb - qa < int(0.05 * sr): continue
        off_err.append(e[i] - qa / sr); on_err.append(s[i+1] - qb / sr)
    li = np.where(loud)[0]; first_loud, last_loud = li[0] * hop / sr, (li[-1] + 1) * hop / sr
    # FA vs Whisper word starts (matched by text)
    ma = difflib.SequenceMatcher(a=[re.sub(r"[^a-z]", "", t.lower()) for t in toks], b=[re.sub(r"[^a-z]", "", w.word.lower()) for w in aw], autojunk=False)
    dif = [abs(s[a] - aw[b].start) for blk in ma.get_matching_blocks() for a, b in zip(range(blk.a, blk.a + blk.size), range(blk.b, blk.b + blk.size))]
    # identity: whole file and per paragraph
    E = {k: embed(ecapa, *v) for k, v in refs.items()}
    ew = embed(ecapa, y, sr)
    row = dict(audio=stem, durasi_s=round(dur, 2), kata=len(W), kata_per_menit=round(len(W) / dur * 60, 1),
               WER=round(wer(ref, hyp), 3), asr=" ".join(w.word.strip() for w in aw),
               jeda_koma=kinds["comma"], jeda_titik=kinds["sentence"], jeda_paragraf=kinds["paragraph"], jeda_sebelum_ya=kinds["before_particle"],
               fa_gap_koma=fa["comma"], fa_gap_titik=fa["sentence"], fa_gap_paragraf=fa["paragraph"],
               fa_onset_err_ms_med=round(float(np.median(np.abs(on_err))) * 1000) if on_err else None,
               fa_onset_err_ms_max=round(float(np.max(np.abs(on_err))) * 1000) if on_err else None,
               fa_offset_err_ms_med=round(float(np.median(np.abs(off_err))) * 1000) if off_err else None,
               fa_offset_err_ms_max=round(float(np.max(np.abs(off_err))) * 1000) if off_err else None,
               kata1_start_vs_energi_ms=round((s[0] - first_loud) * 1000), kataakhir_end_vs_energi_ms=round((e[-1] - last_loud) * 1000),
               fa_vs_whisper_start_ms_med=round(float(np.median(dif)) * 1000) if dif else None, n_cocok_whisper=len(dif),
               **{f"sim_{k}": round(float(ew @ v), 3) for k, v in E.items()})
    paras = []
    for j, p in enumerate(man_paras):
        a, b = p["first_word"], p["last_word"]
        seg = y[int(s[a] * sr):int(e[b] * sr)]
        f0, vf, _ = librosa.pyin(librosa.resample(seg, orig_sr=sr, target_sr=22050), fmin=65, fmax=600, sr=22050, frame_length=2048, hop_length=256)
        f0 = f0[vf & ~np.isnan(f0)]
        es = embed(ecapa, seg, sr)
        paras.append(dict(audio=stem, paragraf=j + 1, kata=b - a + 1, durasi_bicara_s=round(e[b] - s[a], 2),
                          kata_per_menit_tanpa_jeda_paragraf=round((b - a + 1) / (e[b] - s[a]) * 60, 1),
                          f0_median_hz=round(float(np.median(f0)), 1), f0_sd_semitone=round(float(np.std(12 * np.log2(f0 / np.median(f0)))), 2),
                          **{f"sim_{k}": round(float(es @ v), 3) for k, v in E.items()}))
    yas = []
    for i, t in enumerate(toks):
        if re.sub(r"[^a-z]", "", t.lower()) == "ya":
            m = [w for w in aw if re.sub(r"[^a-z]", "", w.word.lower()) == "ya" and abs(w.start - s[i]) < 0.4]
            yas.append(dict(audio=stem, kata=t, sebelum=toks[i-1], start_ms=W[i]["start_ms"], end_ms=W[i]["end_ms"], dur_ms=W[i]["end_ms"] - W[i]["start_ms"],
                            jeda_sebelum_s=round((lambda g: (g[1] - g[0]) / sr)(sound_gap(y, sr, e[i-1], s[i])), 3), fa_score=W[i]["score"],
                            whisper_dengar=bool(m), whisper_prob=round(float(m[0].probability), 3) if m else None))
    return row, paras, yas
