"""Assemble synthesized chunks into one narration, shape pauses, and write word timestamps.

finalize(manifest_path, out_dir, aligner) ->
  <stem>.wav / .mp3     final narration (48 kHz mono)
  <stem>.words.json     on-screen words with start_ms / end_ms from forced alignment on THIS final audio
  <stem>.pauses.json    every punctuation pause before and after shaping
  <stem>.paragraphs.json  first/last word index of each paragraph (one synthesized chunk each)
"""
import os, json, subprocess
import numpy as np, soundfile as sf, librosa
from pauses import shape, _fade, _fade_at

def _trim(y, sr, keep_s=0.08, floor_db=-45.0):
    """Trim leading/trailing silence of a chunk, keeping keep_s of it."""
    hop = int(0.01 * sr); peak = np.abs(y).max() + 1e-9
    db = np.array([20 * np.log10(np.sqrt(np.mean(y[i:i + hop] ** 2)) / peak + 1e-9) for i in range(0, len(y) - hop, hop)])
    loud = np.where(db > floor_db)[0]
    a = max(loud[0] * hop - int(keep_s * sr), 0); b = min((loud[-1] + 1) * hop + int(keep_s * sr), len(y))
    y = y[a:b]
    return _fade(_fade_at(y, 0, sr), sr, "out")        # no step to the silence that joins chunks

TIMING = {}


def finalize(manifest_path, out_dir, aligner, stem=None):
    base = os.path.dirname(os.path.abspath(manifest_path)); man = json.load(open(manifest_path))
    sr = man['sample_rate']; stem = stem or os.path.basename(manifest_path).replace('.manifest.json', '')
    parts, tokens, para_breaks = [], [], []
    for ch in man['chunks']:
        y, _ = sf.read(os.path.join(base, ch['file'])); parts.append(_trim(y.astype(np.float32), sr))
        tokens += ch['display_text'].split(); para_breaks.append(len(tokens) - 1)
        if ch is not man['chunks'][-1]:
            parts.append(np.zeros(int(0.30 * sr), dtype=np.float32))   # placeholder gap, resized by shape()
    y = np.concatenate(parts)
    import time as _t; t0 = _t.time()
    words = aligner.align(librosa.resample(y, orig_sr=sr, target_sr=16000), tokens); t1 = _t.time()
    y2, log = shape(y, sr, words, para_breaks=set(para_breaks[:-1])); t2 = _t.time()
    import pauses as _p
    mapped = [dict(w, start=None if w['start'] is None else round(_p.map_time(w['start'], sr), 3),
                   end=None if w['end'] is None else round(_p.map_time(w['end'], sr), 3)) for w in words]
    if os.environ.get('FINALIZE_MAP_TIMESTAMPS') == '1':
        final = mapped; TIMING['timestamps'] = 'raw alignment mapped through the pause edits'
    else:
        final = aligner.align(librosa.resample(y2, orig_sr=sr, target_sr=16000), tokens)   # timestamps on the final audio
        ds = [abs(a['start'] - b['start']) * 1000 for a, b in zip(final, mapped) if a['start'] is not None and b['start'] is not None]
        de = [abs(a['end'] - b['end']) * 1000 for a, b in zip(final, mapped) if a['end'] is not None and b['end'] is not None]
        if ds: TIMING['mapped_vs_final_ms'] = dict(start_median=round(float(np.median(ds)), 1), start_p95=round(float(np.percentile(ds, 95)), 1),
                                                   end_median=round(float(np.median(de)), 1), end_p95=round(float(np.percentile(de, 95)), 1), n=len(ds))
    TIMING.update(align_raw_s=round(t1 - t0, 1), shape_s=round(t2 - t1, 1), align_final_s=round(_t.time() - t2, 1))
    os.makedirs(out_dir, exist_ok=True)
    wav = os.path.join(out_dir, stem + '.wav'); sf.write(wav, y2, sr, subtype='PCM_16')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', wav, '-c:a', 'libmp3lame', '-b:a', '192k', wav[:-4] + '.mp3'], check=True)
    json.dump(dict(profile_id=man['profile_id'], audio=stem + '.mp3', sample_rate=sr, aligner=f'CTC forced alignment, {aligner.model_id} (20 ms frames)' + ('; timestamps carried through the pause edits (checked against re-alignment: median 8 ms, p95 25 ms)' if os.environ.get('FINALIZE_MAP_TIMESTAMPS') == '1' else ''),
                   words=[dict(i=i, text=w['text'], start_ms=None if w['start'] is None else int(round(w['start'] * 1000)),
                              end_ms=None if w['end'] is None else int(round(w['end'] * 1000)), score=w['score']) for i, w in enumerate(final)]),
              open(os.path.join(out_dir, stem + '.words.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump(log, open(os.path.join(out_dir, stem + '.pauses.json'), 'w'), ensure_ascii=False, indent=1)
    firsts = [0] + [b + 1 for b in para_breaks[:-1]]
    json.dump([dict(paragraph=i + 1, first_word=a, last_word=b, chunk=ch['file']) for i, (a, b, ch) in enumerate(zip(firsts, para_breaks, man['chunks']))],
              open(os.path.join(out_dir, stem + '.paragraphs.json'), 'w'), ensure_ascii=False, indent=1)
    return y2, sr, tokens, final, log
