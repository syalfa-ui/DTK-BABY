"""Voice-consistency check: narrations made on the batched path against the approved single-path narrations of
the same voice profile (ART-B07 for BUMILIY-VOICE-ARTICLE-C; the 16 earlier videos for BUMILIY-VOICE-VIDEO-B).
Per narration: ECAPA speaker embedding, F0 (pYIN) median and spread, spectral centroid, loudness, words per
minute, WER and pauses (the last three from finalize's meta.json). Thresholds are the module's own picks and are
written into the report. Usage: python voice_compare.py <out.json> ID [ID ...]   (IDs to test; references fixed)."""
import os, sys, json, glob, numpy as np, soundfile as sf, librosa, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths
NARR = os.path.join(paths.ROOT, 'narration')
REF = {'BUMILIY-VOICE-ARTICLE-C': ['ART-B07'],
       'BUMILIY-VOICE-VIDEO-B': ['VTOP-B01', 'VTOP-B02', 'VTOP-B03', 'VTOP-B04', 'VTOP-B05', 'VTOP-B06', 'VTOP-B07', 'VTOP-B08', 'VTOP-B09',
                                 'VTOP-B10', 'VTOP-C01', 'VTOP-C02', 'VTOP-C03', 'VTOP-C04', 'VTOP-C08', 'VTOP-C10']}
from speechbrain.inference.speaker import EncoderClassifier
ecapa = EncoderClassifier.from_hparams(source=paths.ECAPA_DIR, savedir=paths.ECAPA_DIR, run_opts={"device": "cpu"})


def load16(p):
    y, sr = sf.read(p); y = y if y.ndim == 1 else y.mean(1)
    return librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=16000)


def emb(y):
    with torch.no_grad():
        e = ecapa.encode_batch(torch.from_numpy(y)[None]).squeeze().numpy()
    return e / np.linalg.norm(e)


def segments(y, n=4):
    k = len(y) // n
    return [y[i * k:(i + 1) * k] for i in range(n)] if k > 16000 * 3 else [y]


CACHE = os.path.join(paths.ROOT, 'work', 'voice_features_cache.json')
_fc = json.load(open(CACHE)) if os.path.exists(CACHE) else {}


def feats(i):
    d = os.path.join(NARR, i); m = json.load(open(os.path.join(d, i + '.meta.json'), encoding='utf-8'))
    key = f"{i}:{m['files']['wav']['sha256']}"
    if key in _fc:
        x = dict(_fc[key]); x['_emb'] = np.array(x['_emb'], dtype=np.float32); x['_segs'] = [np.array(s, dtype=np.float32) for s in x['_segs']]
        return x
    x = _feats(i, d, m)
    _fc[key] = dict(x, _emb=x['_emb'].tolist(), _segs=[s.tolist() for s in x['_segs']])
    json.dump(_fc, open(CACHE + '.part', 'w')); os.replace(CACHE + '.part', CACHE)
    return x


def _excerpt(y, total_s=60, n=3):
    """n evenly spaced windows, total_s seconds in all (whole file if shorter): pitch statistics without running
    pYIN over every second of a 4-minute article."""
    if len(y) <= total_s * 16000: return y
    w = total_s * 16000 // n; starts = np.linspace(0, len(y) - w, n).astype(int)
    return np.concatenate([y[s:s + w] for s in starts])


def _feats(i, d, m):
    y = load16(os.path.join(d, i + '.wav'))
    f0, vf, _ = librosa.pyin(_excerpt(y) if i not in sum(REF.values(), []) else y, fmin=70, fmax=450, sr=16000, frame_length=1024, hop_length=320)
    f0 = f0[vf & ~np.isnan(f0)]
    cen = librosa.feature.spectral_centroid(y=y, sr=16000, hop_length=320)[0]
    rms = librosa.feature.rms(y=y, hop_length=320)[0]; act = rms > np.percentile(rms, 40)
    c = m['checks']
    return dict(id=i, profile=m['voice_profile']['profile_id'], duration_s=m['duration_s'], wpm=m['words_per_minute'], wer=c['whisper_wer'],
                f0_median_hz=round(float(np.median(f0)), 1), f0_p10_hz=round(float(np.percentile(f0, 10)), 1), f0_p90_hz=round(float(np.percentile(f0, 90)), 1),
                centroid_median_hz=round(float(np.median(cen[act])), 0), speech_rms_dbfs=round(float(20 * np.log10(np.median(rms[act]) + 1e-9)), 1),
                pause_sentence_med_s=float(np.median(c['pause_sentence_s'])) if c['pause_sentence_s'] else None,
                pause_paragraph_med_s=float(np.median(c['pause_paragraph_s'])) if c['pause_paragraph_s'] else None,
                ecapa_sim_sample_C=c['identity_ecapa']['sim_sample_C'], ecapa_sim_sample_B=c['identity_ecapa']['sim_sample_B'],
                _emb=emb(y), _segs=[emb(s) for s in segments(y)])


def syllable_rate(i):
    """Spoken syllables (vowel groups of the text VoxCPM2 read) per second of speech (first word start to last word end).
    Display words per minute undercounts articles full of acronyms and numbers ("TcB" is one display word, three spoken
    syllable groups), so tempo is compared on this measure."""
    import re
    d = os.path.join(NARR, i); sp = open(os.path.join(d, i + '.spoken.txt'), encoding='utf-8').read()
    W = json.load(open(os.path.join(d, i + '.words.json'), encoding='utf-8'))['words']
    st = [w['start_ms'] for w in W if w['start_ms'] is not None]; en = [w['end_ms'] for w in W if w['end_ms'] is not None]
    return round(len(re.findall(r'[aiueo]+', sp.lower())) / ((max(en) - min(st)) / 1000), 3)


def main(out, ids):
    res = dict(method='batched path (vox_batch.generate_batch) vs approved single-path narrations of the same profile', references=REF, items=[], thresholds={})
    cache = {}
    def F(i):
        if i not in cache: cache[i] = feats(i)
        return cache[i]
    for pid, refs in REF.items():
        R = [F(r) for r in refs if os.path.exists(os.path.join(NARR, r, r + '.meta.json'))]
        segs = [s for r in R for s in r['_segs']]
        within = [float(a @ b) for k, a in enumerate(segs) for b in segs[k + 1:]]          # single-path segment pairs: natural spread of this voice
        f0m = [r['f0_median_hz'] for r in R]; wpm = [r['wpm'] for r in R]; cen = [r['centroid_median_hz'] for r in R]
        for r in R: r['syllables_per_s'] = syllable_rate(r['id'])
        syl = [r['syllables_per_s'] for r in R]
        thr = dict(ecapa_min=round(min(within), 3), ecapa_within_median=round(float(np.median(within)), 3),
                   f0_median_range_hz=(round(min(f0m) * 0.95, 1), round(max(f0m) * 1.05, 1)), wpm_range=(round(min(wpm) * 0.92, 1), round(max(wpm) * 1.08, 1)),
                   syllable_rate_range=(round(min(syl) * 0.92, 3), round(max(syl) * 1.08, 3)),
                   centroid_range_hz=(round(min(cen) * 0.9), round(max(cen) * 1.1)), wer_max=0.08,
                   rule='ECAPA to every reference >= the lowest similarity between two single-path segments of the same profile; F0 median within the '
                        'references +-5%; words per minute within +-8%; spectral centroid within +-10%; Whisper WER <= 0.08')
        res['thresholds'][pid] = thr
        res.setdefault('reference_features', {})[pid] = [{k: v for k, v in r.items() if not k.startswith('_')} for r in R]
        for i in ids:
            if not os.path.exists(os.path.join(NARR, i, i + '.meta.json')): continue
            x = F(i)
            if x['profile'] != pid: continue
            x = dict(x, syllables_per_s=syllable_rate(i))
            sims = [float(x['_emb'] @ r['_emb']) for r in R]
            seg_sims = [float(a @ b) for a in x['_segs'] for r in R for b in r['_segs']]
            checks = dict(ecapa=min(sims) >= thr['ecapa_min'], f0=thr['f0_median_range_hz'][0] <= x['f0_median_hz'] <= thr['f0_median_range_hz'][1],
                          tempo=thr['syllable_rate_range'][0] <= x['syllables_per_s'] <= thr['syllable_rate_range'][1], centroid=thr['centroid_range_hz'][0] <= x['centroid_median_hz'] <= thr['centroid_range_hz'][1],
                          wer=x['wer'] is not None and x['wer'] <= thr['wer_max'])
            res['items'].append(dict({k: v for k, v in x.items() if not k.startswith('_')}, ecapa_to_refs_min=round(min(sims), 3), ecapa_to_refs_median=round(float(np.median(sims)), 3),
                                     ecapa_segments_median=round(float(np.median(seg_sims)), 3), checks=checks, passed=all(checks.values())))
    res['all_passed'] = all(it['passed'] for it in res['items'])
    json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=float)
    for pid, t in res['thresholds'].items(): print(pid, t)
    for it in res['items']:
        print(it['id'], 'PASS' if it['passed'] else 'FAIL', {k: it[k] for k in ('f0_median_hz', 'syllables_per_s', 'wpm', 'wer', 'centroid_median_hz', 'ecapa_to_refs_min', 'ecapa_to_refs_median')}, it['checks'])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
