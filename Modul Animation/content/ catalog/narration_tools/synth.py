"""Synthesize a text with one Bumiliy voice profile (VoxCPM2, ultimate cloning).
Usage: python synth.py <profile.json> <out_dir> <text.txt> [<text.txt> ...]   (model loads once)
Paths inside profile.json are relative to the profile's folder. One VoxCPM2 call per paragraph."""
import sys, os, re, json, time, warnings; warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import soundfile as sf

from lexicon import spoken_form

def main(profile_path, out_dir, *text_paths):
    prof_dir = os.path.dirname(os.path.abspath(profile_path)); prof = json.load(open(profile_path))
    model_dir = os.environ.get(prof['model_dir_env']) or os.path.normpath(os.path.join(prof_dir, prof['model_dir_default']))
    import paths
    assert os.path.realpath(model_dir) == os.path.realpath(paths.VOXCPM2), f"profile model dir {model_dir} != scripts/paths.py {paths.VOXCPM2}"
    from vox_lowmem import load
    m = load(model_dir)
    for text_path in text_paths:
        synth_one(m, prof, prof_dir, text_path, out_dir)

def synth_one(m, prof, prof_dir, text_path, out_dir):
    ref = os.path.join(prof_dir, prof['reference_wav']); sr = m.tts_model.sample_rate
    paras = [p.strip() for p in re.split(r"\n\s*\n", open(text_path, encoding='utf-8').read()) if p.strip()]
    os.makedirs(out_dir, exist_ok=True); stem = os.path.splitext(os.path.basename(text_path))[0]
    manifest = dict(profile_id=prof['profile_id'], text_file=os.path.basename(text_path), sample_rate=sr, chunks=[])
    for i, p in enumerate(paras):
        t = time.time()
        w = m.generate(text=spoken_form(p), prompt_wav_path=ref, prompt_text=prof['reference_transcript'], reference_wav_path=ref,
                       cfg_value=prof['cfg_value'], inference_timesteps=prof['inference_timesteps'], seed=prof['seed'])
        f = f"{stem}.{prof['profile_id']}.chunk{i+1:02d}.wav"; sf.write(os.path.join(out_dir, f), w, sr)
        manifest['chunks'].append(dict(file=f, display_text=p, spoken_text=spoken_form(p), audio_s=round(len(w)/sr, 2), gen_s=round(time.time()-t, 1)))
        print(f, round(len(w)/sr, 2), 's | gen', round(time.time()-t, 1), 's', flush=True)
    json.dump(manifest, open(os.path.join(out_dir, f"{stem}.{prof['profile_id']}.manifest.json"), 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main(*sys.argv[1:])
