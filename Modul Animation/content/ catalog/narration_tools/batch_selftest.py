"""Self-test of vox_batch against chunks already made on the single path (production WAVs).
Checks: (1) a per-chunk torch.Generator gives the same noise as the global RNG after manual_seed;
(2) B=1 on the batched path reproduces the single-path WAV; (3) a chunk inside a batch of 2/4/8 matches its
B=1 output; (4) time per loop step for each B. Writes work/batchtest/*.wav and work/batchtest/selftest.json."""
import os, sys, json, time, numpy as np, torch, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths
torch.set_num_threads(2)
torch.manual_seed(42); a1 = torch.randn((1, 64, 4), dtype=torch.bfloat16); a2 = torch.randn((1, 64, 4), dtype=torch.bfloat16)
g = torch.Generator().manual_seed(42); b1 = torch.randn((1, 64, 4), generator=g, dtype=torch.bfloat16); b2 = torch.randn((1, 64, 4), generator=g, dtype=torch.bfloat16)
R = dict(rng_equal=bool(torch.equal(a1, b1) and torch.equal(a2, b2)))
print('rng equal', R['rng_equal'], flush=True)
from vox_lowmem import load
import vox_batch
ROOT = paths.ROOT; RAW = os.path.join(ROOT, 'work', 'raw'); OUT = os.path.join(ROOT, 'work', 'batchtest'); os.makedirs(OUT, exist_ok=True)
t0 = time.time(); m = load(paths.VOXCPM2); tts = m.tts_model; sr = tts.sample_rate; R['load_s'] = round(time.time() - t0, 1)
pid = 'BUMILIY-VOICE-VIDEO-B'; pp = os.path.join(ROOT, 'voice_profiles/video_B/profile.json'); P = json.load(open(pp))
ref = os.path.join(os.path.dirname(pp), P['reference_wav'])
cache = tts.build_prompt_cache(prompt_text=P['reference_transcript'], prompt_wav_path=ref, reference_wav_path=ref)
sel = [('VTOP-C05', i) for i in range(1, 6)] + [('VTOP-C06', i) for i in range(1, 4)]
texts, prod = [], []
for s, i in sel:
    side = json.load(open(os.path.join(RAW, f'{s}.{pid}.chunk{i:02d}.json'), encoding='utf-8'))
    texts.append(side['spoken_text']); prod.append(sf.read(os.path.join(RAW, side['file']))[0].astype(np.float32))


def cmp(x, y):
    n = min(len(x), len(y)); k = min(n, sr)
    c = lambda u, v: float(np.corrcoef(u, v)[0, 1]) if np.std(u) > 0 and np.std(v) > 0 else None
    return dict(len_s=(round(len(x) / sr, 2), round(len(y) / sr, 2)), corr_first_1s=c(x[:k], y[:k]), corr_overlap=c(x[:n], y[:n]),
                max_abs_diff_first_1s=float(np.max(np.abs(x[:k] - y[:k]))))


R['runs'] = []; b1out = {}
for B in (1, 2, 4, 8):
    idx = list(range(B)); st = {}; ts = time.time()
    res = vox_batch.generate_batch(m, [texts[j] for j in idx], cache, P['cfg_value'], P['inference_timesteps'], P['seed'], stats=st)
    wall = time.time() - ts; aud = sum(len(w) for w, _ in res) / sr
    run = dict(B=B, wall_s=round(wall, 1), audio_s=round(aud, 2), rtf=round(wall / aud, 2), per_step_s=round(st['loop_s'] / st['steps'], 3), **{k: v for k, v in st.items() if k != 'B'}, chunks=[])
    for j, (w, bad) in zip(idx, res):
        sf.write(os.path.join(OUT, f'B{B}_{sel[j][0]}_{sel[j][1]}.wav'), w, sr)
        if B == 1 or j == 0: b1out.setdefault(j, w)
        run['chunks'].append(dict(chunk=f'{sel[j][0]}#{sel[j][1]}', bad=bad, vs_single_path=cmp(w, prod[j]), vs_batch1=cmp(w, b1out[0]) if j == 0 else None))
    R['runs'].append(run); print(json.dumps({k: v for k, v in run.items() if k != 'chunks'}), flush=True)
    for c in run['chunks']: print('  ', c, flush=True)
    json.dump(R, open(os.path.join(OUT, 'selftest.json'), 'w'), indent=1)
print('selftest done', flush=True)
