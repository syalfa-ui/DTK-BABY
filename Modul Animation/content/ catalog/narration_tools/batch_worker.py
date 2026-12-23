"""Batched synthesis worker. Same queue, voice profiles, parameters, chunk files, sidecars and manifests as
queue_synth.py; the only difference is that B chunks of the same voice profile share each forward pass
(vox_batch.generate_batch). Chunks are taken from a window of the next W unfinished texts (queue order), sorted by
length so a batch holds chunks of similar length, and every text in the window is finished before the next window.
Usage: OMP_NUM_THREADS=<n> python batch_worker.py <worker_id> <threads> <B> [W=4] [max_batches]
work/queue/STOP stops at a batch end. Resumable: finished chunks (wav + sidecar with the same display_text) are reused."""
import os, sys, json, re, time, glob, resource, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
wid, threads, B = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
W = int(sys.argv[4]) if len(sys.argv) > 4 else 4
max_batches = int(sys.argv[5]) if len(sys.argv) > 5 else 10 ** 9
import torch
import paths
from vox_lowmem import load
import vox_batch
torch.set_num_threads(threads)
import soundfile as sf
from lexicon import spoken_form
ROOT = paths.ROOT; RAW = os.path.join(ROOT, 'work', 'raw'); Q = os.path.join(ROOT, 'work', 'queue')
PROFILES = {"BUMILIY-VOICE-ARTICLE-C": "voice_profiles/article_C/profile.json", "BUMILIY-VOICE-VIDEO-B": "voice_profiles/video_B/profile.json"}
os.makedirs(os.path.join(Q, 'locks'), exist_ok=True); os.makedirs(RAW, exist_ok=True)
LOG = os.path.join(Q, 'progress.log')


def log(msg):
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(f"{time.strftime('%H:%M:%S')} w{wid}/t{threads}/B{B} {msg}\n")


def stop(): return os.path.exists(os.path.join(Q, 'STOP'))


def rss(): return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024


t0 = time.time(); m = load(paths.VOXCPM2); tts = m.tts_model; sr = tts.sample_rate
prof, ref, cache = {}, {}, {}
for pid, rel in PROFILES.items():
    pp = os.path.join(ROOT, rel); prof[pid] = json.load(open(pp)); ref[pid] = os.path.join(os.path.dirname(pp), prof[pid]['reference_wav'])
    cache[pid] = tts.build_prompt_cache(prompt_text=prof[pid]['reference_transcript'], prompt_wav_path=ref[pid], reference_wav_path=ref[pid])
log(f'model loaded in {time.time() - t0:.0f}s, rss {rss()} MB (batched)')


def startup_selfcheck():
    """Regenerates VTOP-C05 paragraph 1 alone and compares it with the self-test's batched B=1 output from the same code
    path (work/batchtest/B1_VTOP-C05_1.wav, which matched the single path: same length, correlation 0.996). Stops the worker if
    the batched path no longer reproduces it, so a code change can never silently degrade production."""
    import numpy as np
    pid = 'BUMILIY-VOICE-VIDEO-B'; P = prof[pid]
    refw, _ = sf.read(os.path.join(ROOT, 'work', 'batchtest', 'B1_VTOP-C05_1.wav'))
    side = json.load(open(os.path.join(RAW, f'VTOP-C05.{pid}.chunk01.json'), encoding='utf-8'))
    ts = time.time()
    (w, _), = vox_batch.generate_batch(m, [side['spoken_text']], cache[pid], P['cfg_value'], P['inference_timesteps'], P['seed'])
    k = min(len(w), len(refw), sr); c = float(np.corrcoef(w[:k], refw[:k])[0, 1])
    ok = abs(len(w) - len(refw)) <= int(0.25 * sr) and c > 0.95
    log(f'SELFCHECK ({"full-cache mask" if vox_batch.FULL_MASK else "sliced cache"}) vs reference: length {len(w) / sr:.2f}s vs {len(refw) / sr:.2f}s, '
        f'corr first 1 s {c:.4f} -> {"OK" if ok else "FAILED"} ({time.time() - ts:.0f}s)')
    return ok


def startup_selfcheck_or_fallback():
    if startup_selfcheck(): return
    vox_batch.FULL_MASK = False                            # fall back to the self-tested sliced attention
    if not startup_selfcheck(): sys.exit(3)


if os.environ.get('SELFCHECK') == '1':
    startup_selfcheck_or_fallback()


def item_state(e):
    stem = os.path.splitext(os.path.basename(e['text']))[0]; pid = e['voice_profile']
    paras = [p.strip() for p in re.split(r"\n\s*\n", open(os.path.join(ROOT, e['text']), encoding='utf-8').read()) if p.strip()]
    chunks, todo = [], []
    for i, p in enumerate(paras):
        f = f"{stem}.{pid}.chunk{i + 1:02d}.wav"; side = os.path.join(RAW, f[:-4] + '.json')
        c = None
        if os.path.exists(os.path.join(RAW, f)) and os.path.exists(side):
            c = json.load(open(side, encoding='utf-8'))
            if c.get('display_text') != p: c = None
        chunks.append(c)
        if c is None: todo.append(dict(e=e, stem=stem, pid=pid, i=i, n=len(paras), p=p, f=f, side=side))
    return stem, pid, chunks, todo


def chunk_qa(wav, words):
    """Light per-paragraph check right after synthesis (no ASR): duration against the measured 0.452 s/word of this
    profile's batched article chunks, the longest pause inside the paragraph, and clipping. Flags go to the sidecar and
    the log; the Whisper/alignment QA of finalize still decides."""
    import numpy as np
    y = np.abs(wav); hop = sr // 100; n = len(y) // hop
    if n < 10: return dict(flag=True, why='too short')
    e = 20 * np.log10(np.maximum(y[:n * hop].reshape(n, hop).max(1), 1e-6))
    loud = e > -38; idx = np.where(loud)[0]
    gaps = np.diff(idx) if len(idx) > 1 else np.array([0])
    ratio = len(wav) / sr / max(words * 0.452, 0.1)
    q = dict(dur_ratio=round(float(ratio), 2), max_inner_pause_s=round(float(gaps.max()) / 100, 2), peak=round(float(y.max()), 3))
    why = [k for k, bad in (('duration', not 0.6 <= ratio <= 1.6), ('long pause', q['max_inner_pause_s'] > 1.5), ('clipping', q['peak'] >= 0.999)) if bad]
    q.update(flag=bool(why), why=', '.join(why)); return q


def finish_items(window):
    for e in window:
        stem, pid, chunks, todo = item_state(e)
        mf = os.path.join(RAW, f'{stem}.{pid}.manifest.json')
        if not todo and not os.path.exists(mf):
            man = dict(profile_id=pid, text_file=os.path.basename(e['text']), sample_rate=sr, chunks=chunks)
            json.dump(man, open(mf + '.part', 'w'), ensure_ascii=False, indent=1); os.replace(mf + '.part', mf)
            log(f"{e['id']} DONE {len(chunks)} chunks {sum(c['audio_s'] for c in chunks):.1f}s audio")
            if e['id'] == os.environ.get('STOP_AFTER'):
                open(os.path.join(Q, 'STOP'), 'w').write(f"STOP_AFTER {e['id']}\n"); log(f"STOP_AFTER {e['id']} reached")


# FIX_CHUNKS="ID:chunk:seed,...": paragraphs that failed the paragraph-level transcript QA are made again on the
# library's single path (same profile and parameters, the given seed) and swapped in with produce.replace_chunk, which
# keeps the old file and records the reason in the manifest.
import produce
fixes = []
for spec in [x for x in os.environ.get('FIX_CHUNKS', '').split(',') if x.strip()]:
    iid, cno, seed = spec.split(':'); cno = int(cno); seed = int(seed)
    qf = [q for q in glob.glob(os.path.join(Q, 'items', '*.json')) if json.load(open(q, encoding='utf-8'))['id'] == iid][0]
    e = json.load(open(qf, encoding='utf-8')); pid = e['voice_profile']; stem = os.path.splitext(os.path.basename(e['text']))[0]
    man = json.load(open(os.path.join(RAW, f'{stem}.{pid}.manifest.json'), encoding='utf-8')); ch = man['chunks'][cno - 1]
    fixes.append(dict(iid=iid, cno=cno, seed=seed, pid=pid, ch=ch, new_spoken=spoken_form(ch['display_text'])))


def apply_fix(f, w, how):
    ch = f['ch']; os.makedirs(os.path.join(RAW, 'fix'), exist_ok=True)
    fw = os.path.join(RAW, 'fix', f"{f['iid']}.chunk{f['cno']:02d}.seed{f['seed']}.wav"); sf.write(fw, w, sr)
    why = (f'QA paragraf: bentuk lisan diperbaiki ({ch["spoken_text"]!r} -> leksikon baru); dibuat ulang {how} seed {f["seed"]}'
           if f['new_spoken'] != ch['spoken_text'] else f'QA paragraf: transkrip Whisper menunjukkan kata terlewat/terdistorsi; dibuat ulang {how} seed {f["seed"]}')
    produce.replace_chunk(f['iid'], f['pid'], f['cno'], fw, f['new_spoken'], why)
    side = os.path.join(RAW, ch['file'][:-4] + '.json')
    if os.path.exists(side):                               # keep the chunk sidecar in step with the manifest
        sc = json.load(open(side, encoding='utf-8')); sc.update(spoken_text=f['new_spoken'], audio_s=round(len(w) / sr, 2), replaced_by_fix=why)
        json.dump(sc, open(side + '.part', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(side + '.part', side)


# Regenerated paragraphs run as batches. A paragraph whose spoken form changed keeps the profile seed (it is new text);
# one with unchanged text gets the next seed, as the library's own bad-case retry does (seed + 1), so the defective sample
# is not drawn again. Groups: (profile, seed).
for f in fixes:
    f['eff_seed'] = f['seed'] + (0 if f['new_spoken'] != f['ch']['spoken_text'] else 1)
for key in sorted({(f['pid'], f['eff_seed']) for f in fixes}):
    pid, sd = key; grp = [f for f in fixes if (f['pid'], f['eff_seed']) == key]; P = prof[pid]
    for k in range(0, len(grp), B):
        g = grp[k:k + B]; ts = time.time()
        res = vox_batch.generate_batch(m, [f['new_spoken'] for f in g], cache[pid], P['cfg_value'], P['inference_timesteps'], sd)
        for f, (w, bad) in zip(g, res):
            if bad:
                vox_batch.restore_single_cache(m)
                w = m.generate(text=f['new_spoken'], prompt_wav_path=ref[pid], prompt_text=P['reference_transcript'], reference_wav_path=ref[pid],
                               cfg_value=P['cfg_value'], inference_timesteps=P['inference_timesteps'], seed=sd + 1, retry_badcase_max_times=2)
            f['seed'] = sd; apply_fix(f, w, 'batch')
            log(f"FIX {f['iid']} chunk {f['cno']} seed {sd} (batch of {len(g)}): {len(w) / sr:.2f}s audio")
        log(f'FIX batch of {len(g)} in {time.time() - ts:.0f}s'); vox_batch.trim_memory()

nb = 0; windows_done = 0; stop_windows = int(os.environ.get('STOP_AFTER_WINDOWS', '0') or 0)
while not stop() and nb < max_batches:
    items = []
    for qf in sorted(glob.glob(os.path.join(Q, 'items', '*.json'))):
        e = json.load(open(qf, encoding='utf-8'))
        stem = os.path.splitext(os.path.basename(e['text']))[0]
        if os.path.exists(os.path.join(RAW, f"{stem}.{e['voice_profile']}.manifest.json")): continue
        items.append(e)
    if not items:
        log('queue empty'); break
    pid0 = items[0]['voice_profile']
    window = [e for e in items if e['voice_profile'] == pid0][:W]
    locks = []
    for e in window:
        lk = os.path.join(Q, 'locks', e['id'] + '.lock')
        fd = os.open(lk, os.O_CREAT | os.O_WRONLY | os.O_TRUNC); os.write(fd, f'{wid} {os.getpid()}'.encode()); os.close(fd); locks.append(lk)
    todo = [t for e in window for t in item_state(e)[3]]
    for t in todo:
        t['spoken'] = spoken_form(t['p']); t['ntok'] = len(tts.text_tokenizer(vox_batch.clean_text(t['spoken'])))
    todo.sort(key=lambda t: -t['ntok'])
    log(f"window {', '.join(e['id'] for e in window)}: {len(todo)} chunks to make")
    P = prof[pid0]
    nbat = -(-len(todo) // B); size = -(-len(todo) // max(nbat, 1))          # near-equal batches, e.g. 10 chunks at B=8 -> 5 + 5
    for k in range(0, len(todo), max(size, 1)):
        if stop() or nb >= max_batches: break
        grp = todo[k:k + size]; st = {}; ts = time.time()
        res = vox_batch.generate_batch(m, [t['spoken'] for t in grp], cache[pid0], P['cfg_value'], P['inference_timesteps'], P['seed'], stats=st)
        tb = time.time()
        for t, (w, bad) in zip(grp, res):
            retried = False
            if bad:   # the library's own retry sequence: seed+1, seed+2 on the single path
                log(f"{t['e']['id']} chunk {t['i'] + 1} bad case in batch; regenerating on the single path from seed {P['seed'] + 1}")
                vox_batch.restore_single_cache(m)
                w = m.generate(text=t['spoken'], prompt_wav_path=ref[pid0], prompt_text=P['reference_transcript'], reference_wav_path=ref[pid0],
                               cfg_value=P['cfg_value'], inference_timesteps=P['inference_timesteps'], seed=P['seed'] + 1, retry_badcase_max_times=2)
                retried = True
            tmp = os.path.join(RAW, t['f'] + '.part.wav'); sf.write(tmp, w, sr); os.replace(tmp, os.path.join(RAW, t['f']))
            q = chunk_qa(w, len(t['p'].split()))
            if q['flag']: log(f"QA-WARN {t['e']['id']} chunk {t['i'] + 1}: {q}")
            c = dict(file=t['f'], display_text=t['p'], spoken_text=t['spoken'], audio_s=round(len(w) / sr, 2), light_qa=q,
                     gen_s=round((tb - ts) / len(grp), 1), t_start=round(ts, 1), t_end=round(time.time(), 1), worker=wid, threads=threads,
                     rss_mb=rss(), mode='batched', batch_size=len(grp), batch_gen_s=round(tb - ts, 1), batch_steps=st.get('steps'),
                     retried_single_path=retried)
            json.dump(c, open(t['side'] + '.part', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(t['side'] + '.part', t['side'])
        nb += 1; vox_batch.trim_memory()
        aud = sum(len(w) / sr for w, _ in res)
        log(f"batch {nb}: {len(grp)} chunks ({', '.join(t['e']['id'] + '#' + str(t['i'] + 1) for t in grp)}) audio {aud:.1f}s "
            f"steps {st.get('steps')} gen {tb - ts:.0f}s rtf {(tb - ts) / max(aud, 0.01):.2f} rss {rss()} MB")
        finish_items(window)
    finish_items(window)
    for lk in locks:
        try: os.remove(lk)
        except FileNotFoundError: pass
    if all(not item_state(e)[3] for e in window):
        windows_done += 1
        if stop_windows and windows_done >= stop_windows:
            open(os.path.join(Q, 'STOP'), 'w').write(f'STOP_AFTER_WINDOWS {windows_done}\n'); log(f'window done; stopping after {windows_done} window(s) for QA')
log('worker exit')
