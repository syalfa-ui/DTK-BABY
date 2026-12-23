"""Resumable synthesis worker (same model, profiles and parameters as synth.py; only the scheduling differs).
Usage: OMP_NUM_THREADS=<n> python queue_synth.py <worker_id> <threads> [max_chunks]
Queue: work/queue/items/*.json  {"id", "text" (relative to production root), "voice_profile"}; processed in name order.
A worker claims one text at a time (work/queue/locks/<id>.lock, O_EXCL). Every chunk is written atomically with a
sidecar .json, so a stopped or crashed run resumes at the next missing chunk. The manifest (work/raw/<stem>.<profile>
.manifest.json, same format as synth.py) is written when all chunks of a text exist. work/queue/STOP stops at a chunk end."""
import os, sys, json, re, time, glob, resource, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
wid, threads = sys.argv[1], int(sys.argv[2]); max_chunks = int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 9
import torch
import paths
from vox_lowmem import load
torch.set_num_threads(threads)
import soundfile as sf
from lexicon import spoken_form
ROOT = paths.ROOT; RAW = os.path.join(ROOT, 'work', 'raw'); Q = os.path.join(ROOT, 'work', 'queue')
PROFILES = {"BUMILIY-VOICE-ARTICLE-C": "voice_profiles/article_C/profile.json", "BUMILIY-VOICE-VIDEO-B": "voice_profiles/video_B/profile.json"}
os.makedirs(os.path.join(Q, 'locks'), exist_ok=True); os.makedirs(RAW, exist_ok=True)
LOG = os.path.join(Q, 'progress.log')


def log(msg):
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(f"{time.strftime('%H:%M:%S')} w{wid}/t{threads} {msg}\n")


def stop(): return os.path.exists(os.path.join(Q, 'STOP'))


t0 = time.time(); m = load(paths.VOXCPM2); sr = m.tts_model.sample_rate
log(f'model loaded in {time.time() - t0:.0f}s, rss {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MB')
done_chunks = 0
while not stop():
    picked = None
    for qf in sorted(glob.glob(os.path.join(Q, 'items', '*.json'))):
        e = json.load(open(qf, encoding='utf-8'))
        stem = os.path.splitext(os.path.basename(e['text']))[0]; pid = e['voice_profile']
        if os.path.exists(os.path.join(RAW, f'{stem}.{pid}.manifest.json')): continue
        lock = os.path.join(Q, 'locks', e['id'] + '.lock')
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, f'{wid} {os.getpid()}'.encode()); os.close(fd)
        except FileExistsError:
            continue
        picked = (e, stem, pid, lock); break
    if picked is None:
        log('queue empty'); break
    e, stem, pid, lock = picked
    prof_path = os.path.join(ROOT, PROFILES[pid]); prof_dir = os.path.dirname(prof_path); prof = json.load(open(prof_path))
    ref = os.path.join(prof_dir, prof['reference_wav'])
    paras = [p.strip() for p in re.split(r"\n\s*\n", open(os.path.join(ROOT, e['text']), encoding='utf-8').read()) if p.strip()]
    chunks, complete = [], True
    for i, p in enumerate(paras):
        f = f"{stem}.{pid}.chunk{i + 1:02d}.wav"; side = os.path.join(RAW, f[:-4] + '.json')
        if os.path.exists(os.path.join(RAW, f)) and os.path.exists(side):
            c = json.load(open(side, encoding='utf-8'))
            if c.get('display_text') == p: chunks.append(c); continue
        if stop() or done_chunks >= max_chunks: complete = False; break
        ts = time.time()
        w = m.generate(text=spoken_form(p), prompt_wav_path=ref, prompt_text=prof['reference_transcript'], reference_wav_path=ref,
                       cfg_value=prof['cfg_value'], inference_timesteps=prof['inference_timesteps'], seed=prof['seed'])
        te = time.time(); tmp = os.path.join(RAW, f + '.part.wav'); sf.write(tmp, w, sr); os.replace(tmp, os.path.join(RAW, f))
        c = dict(file=f, display_text=p, spoken_text=spoken_form(p), audio_s=round(len(w) / sr, 2), gen_s=round(te - ts, 1),
                 t_start=round(ts, 1), t_end=round(te, 1), worker=wid, threads=threads,
                 rss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
        json.dump(c, open(side + '.part', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(side + '.part', side)
        chunks.append(c); done_chunks += 1
        log(f"{e['id']} chunk {i + 1}/{len(paras)} audio {c['audio_s']}s gen {c['gen_s']}s rtf {c['gen_s'] / max(c['audio_s'], 0.01):.1f}")
    if complete:
        man = dict(profile_id=pid, text_file=os.path.basename(e['text']), sample_rate=sr, chunks=chunks)
        json.dump(man, open(os.path.join(RAW, f'{stem}.{pid}.manifest.json'), 'w'), ensure_ascii=False, indent=1)
        log(f"{e['id']} DONE {len(chunks)} chunks {sum(c['audio_s'] for c in chunks):.1f}s audio")
    os.remove(lock)
    if done_chunks >= max_chunks: break
log('worker exit')
