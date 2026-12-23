"""Batch production of Bumiliy narration with the approved v6 voice profiles.

  python scripts/produce.py synth    batches/<batch>.json    # VoxCPM2, one process per voice profile
  then, in Python:  produce.finalize_batch("batches/<batch>.json")   # align, shape pauses, verify, write files

Both steps are resumable: an item whose raw manifest (synth) or meta.json (finalize) already exists is
skipped, so a failure never costs the items that were already done. Every item ends up in its own folder:

  narration/<ID>/<ID>.mp3          final narration, 48 kHz mono, 192 kbps
  narration/<ID>/<ID>.wav          master, 48 kHz mono 16-bit
  narration/<ID>/<ID>.script.txt   on-screen text that was read (one paragraph = one segment)
  narration/<ID>/<ID>.spoken.txt   text given to VoxCPM2 (numbers and acronyms written as spoken)
  narration/<ID>/<ID>.words.json   word-level timestamps (forced alignment on the final audio)
  narration/<ID>/<ID>.meta.json    voice profile, source, review status, duration, segments, checks
"""
import os, sys, json, time, hashlib, subprocess, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)

def _load(p): return json.load(open(p, encoding="utf-8"))
def _sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def _rel(p): return os.path.relpath(p, ROOT)
RAW = os.path.join(ROOT, "work", "raw")
OUT = os.path.join(ROOT, "narration")
PROFILES = {"BUMILIY-VOICE-ARTICLE-C": "voice_profiles/article_C/profile.json",
            "BUMILIY-VOICE-VIDEO-B": "voice_profiles/video_B/profile.json"}
EXPECTED_PROFILE = {"article": "BUMILIY-VOICE-ARTICLE-C", "greeting": "BUMILIY-VOICE-ARTICLE-C", "video": "BUMILIY-VOICE-VIDEO-B"}

def _items(batch):
    for it in batch["items"]:
        assert it["voice_profile"] == EXPECTED_PROFILE[it["type"]], f"{it['id']}: {it['type']} must use {EXPECTED_PROFILE[it['type']]}"
        assert not it["content_status"].startswith("BLOCKED"), f"{it['id']} is BLOCKED and may not be produced"
        yield it

def _manifest(it):
    stem = os.path.splitext(os.path.basename(it["text"]))[0]
    return os.path.join(RAW, f"{stem}.{it['voice_profile']}.manifest.json")

def synth_batch(batch_path):
    batch = _load(batch_path); os.makedirs(RAW, exist_ok=True)
    for pid, prof in PROFILES.items():
        todo = [os.path.join(ROOT, it["text"]) for it in _items(batch) if it["voice_profile"] == pid and not os.path.exists(_manifest(it))]
        if not todo: continue
        print(f"[{datetime.datetime.now():%H:%M:%S}] {pid}: {len(todo)} text(s)", flush=True)
        # one process per profile, model loaded once; a crash keeps every text already written
        subprocess.run([sys.executable, os.path.join(HERE, "synth.py"), os.path.join(ROOT, prof), RAW, *todo], check=True)

def finalize_batch(batch_path, aligner=None, asr=None, ecapa=None, log=print):
    import numpy as np, soundfile as sf
    import paths
    from finalize import finalize
    from verify import verify
    from lexicon import spoken_form
    batch = _load(batch_path)
    if aligner is None:
        from align import Aligner; aligner = Aligner()
    if asr is None:
        from faster_whisper import WhisperModel
        asr = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", download_root=paths.WHISPER_CACHE, device="cpu", compute_type="int8", local_files_only=True)
    if ecapa is None:
        from speechbrain.inference.speaker import EncoderClassifier
        ecapa = EncoderClassifier.from_hparams(source=paths.ECAPA_DIR, savedir=paths.ECAPA_DIR, run_opts={"device": "cpu"})
    refs = {}
    for k, f in [("sampelC", "voice_profiles/article_C/source_sample_C.wav"), ("sampelB", "voice_profiles/video_B/source_sample_B.wav")]:
        y, sr = sf.read(os.path.join(ROOT, f)); refs[k] = ((y if y.ndim == 1 else y.mean(1)).astype(np.float32), sr)
    done = []
    for it in _items(batch):
        d = os.path.join(OUT, it["id"]); meta_p = os.path.join(d, it["id"] + ".meta.json")
        if os.path.exists(meta_p): log(f"{it['id']}: already finalized, skipped"); continue
        man_p = _manifest(it)
        if not os.path.exists(man_p): log(f"{it['id']}: no synthesized audio yet, skipped"); continue
        t0 = time.time(); os.makedirs(d, exist_ok=True)
        import finalize as _fz; tf0 = time.time()
        y2, sr, toks, words, plog = finalize(man_p, d, aligner, stem=it["id"]); tf1 = time.time()
        display = open(os.path.join(ROOT, it["text"]), encoding="utf-8").read().strip()
        open(os.path.join(d, it["id"] + ".script.txt"), "w", encoding="utf-8").write(display + "\n")
        # the text VoxCPM2 actually read, chunk by chunk, as recorded in the manifest
        open(os.path.join(d, it["id"] + ".spoken.txt"), "w", encoding="utf-8").write("\n\n".join(c["spoken_text"] for c in _load(man_p)["chunks"]) + "\n")
        row, paras, yas = verify(it["id"], d, refs, asr, ecapa); tv = time.time()
        log(f"{it['id']}: timing finalize {tf1 - tf0:.0f}s {_fz.TIMING} verify {tv - tf1:.0f}s")
        W = _load(os.path.join(d, it["id"] + ".words.json"))["words"]
        PJ = _load(os.path.join(d, it["id"] + ".paragraphs.json"))
        prof = _load(os.path.join(ROOT, PROFILES[it["voice_profile"]]))
        labels = it.get("segment_labels") or [None] * len(PJ)
        segs = [dict(index=p["paragraph"], label=labels[i] if i < len(labels) else None, first_word=p["first_word"], last_word=p["last_word"],
                     start_ms=W[p["first_word"]]["start_ms"], end_ms=W[p["last_word"]]["end_ms"]) for i, p in enumerate(PJ)]
        mp3 = os.path.join(d, it["id"] + ".mp3"); wav = os.path.join(d, it["id"] + ".wav")
        probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=sample_rate,bit_rate,channels", "-of", "json", mp3], capture_output=True, text=True).stdout)["streams"][0]
        low = [dict(i=w["i"], text=w["text"], start_ms=w["start_ms"], end_ms=w["end_ms"], score=w["score"]) for w in W if w["score"] is not None and w["score"] < 0.5]
        missing = [w["text"] for w in W if w["start_ms"] is None]
        meta = dict(
            id=it["id"], type=it["type"], title=it["title"], module=it.get("module"), batch=batch["batch_id"],
            content_review_status=it["content_status"], audio_status="DRAFT — dibuat sebelum review klinis",
            ai_voice_label="Suara narasi dibuat dengan AI (VoxCPM2). Tampilkan label ini di aplikasi.",
            voice_profile=dict(profile_id=prof["profile_id"], version=prof["version"], status=prof["status"],
                               reference_sha256=prof["reference_sha256"], engine=prof["engine"], model_id=prof["model_id"],
                               cfg_value=prof["cfg_value"], inference_timesteps=prof["inference_timesteps"], seed=prof["seed"]),
            text=dict(script=it["id"] + ".script.txt", spoken=it["id"] + ".spoken.txt", source=it["source"]),
            files=dict(mp3=dict(file=it["id"] + ".mp3", bytes=os.path.getsize(mp3), sample_rate=int(probe["sample_rate"]), bitrate_kbps=round(int(probe["bit_rate"]) / 1000), channels=probe["channels"], sha256=_sha(mp3)),
                       wav=dict(file=it["id"] + ".wav", bytes=os.path.getsize(wav), sample_rate=sr, subtype="PCM_16", sha256=_sha(wav)),
                       words=it["id"] + ".words.json", pauses=it["id"] + ".pauses.json", paragraphs=it["id"] + ".paragraphs.json"),
            duration_s=round(len(y2) / sr, 2), words=len(W), words_per_minute=row["kata_per_menit"],
            segments=segs,
            checks=dict(
                whisper_wer=row["WER"], whisper_transcript=row["asr"], whisper_beam=int(os.environ.get("WHISPER_BEAM", "5")),
                word_timestamps_method="raw alignment carried through the pause edits" if os.environ.get("FINALIZE_MAP_TIMESTAMPS") == "1" else "forced alignment on the final audio",
                pause_comma_s=row["jeda_koma"], pause_sentence_s=row["jeda_titik"], pause_paragraph_s=row["jeda_paragraf"], pause_before_ya_s=row["jeda_sebelum_ya"],
                pauses_left_as_spoken=[e["after"] for e in plog if e.get("note")],
                alignment=dict(aligner=aligner.model_id, words_without_time=missing,
                               onset_err_ms_median=row["fa_onset_err_ms_med"], onset_err_ms_max=row["fa_onset_err_ms_max"],
                               first_word_vs_sound_ms=row["kata1_start_vs_energi_ms"], last_word_vs_sound_ms=row["kataakhir_end_vs_energi_ms"],
                               fa_vs_whisper_start_ms_median=row["fa_vs_whisper_start_ms_med"], low_score_words=low),
                ya=yas, identity_ecapa=dict(sim_sample_C=row["sim_sampelC"], sim_sample_B=row["sim_sampelB"], note="ECAPA cannot separate sample C from sample B (0.982); this checks drift, not identity."),
                per_segment=paras),
            produced_at=datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
            gen_seconds=sum(c["gen_s"] for c in _load(man_p)["chunks"]),
            chunk_history=[dict(chunk=i + 1, **h) for i, c in enumerate(_load(man_p)["chunks"]) for h in c.get("history", [])])
        json.dump(meta, open(meta_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
        done.append(it["id"]); log(f"{it['id']}: {meta['duration_s']} s, {meta['words']} words, WER {row['WER']}, {round(time.time() - t0)} s")
    return done

if __name__ == "__main__":
    cmd, bp = sys.argv[1], sys.argv[2]
    {"synth": synth_batch, "finalize": finalize_batch}[cmd](os.path.join(ROOT, bp) if not os.path.isabs(bp) else bp)


def replace_chunk(item_id, profile_id, chunk_no, new_wav, new_spoken, reason):
    """Swap one synthesized paragraph for a re-synthesized one (same profile and parameters, corrected spoken form).
    The old chunk is kept in work/raw/replaced/, the manifest records the change, and the item's finished files are
    moved to work/replaced/<ID>/ so finalize_batch rebuilds them. Nothing is deleted."""
    import shutil, soundfile as sf
    man_p = os.path.join(RAW, f"{item_id}.{profile_id}.manifest.json"); man = _load(man_p)
    ch = man["chunks"][chunk_no - 1]
    keep = os.path.join(RAW, "replaced"); os.makedirs(keep, exist_ok=True)
    old = os.path.join(RAW, ch["file"]); stamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    shutil.move(old, os.path.join(keep, f"{stamp}_{ch['file']}"))
    shutil.copy(new_wav, old)
    y, sr = sf.read(old)
    ch.setdefault("history", []).append(dict(replaced_at=stamp, old_spoken_text=ch["spoken_text"], old_file=f"replaced/{stamp}_{ch['file']}", reason=reason))
    ch["spoken_text"] = new_spoken; ch["audio_s"] = round(len(y) / sr, 2)
    json.dump(man, open(man_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    d = os.path.join(OUT, item_id)
    if os.path.isdir(d):
        dest = os.path.join(ROOT, "work", "replaced", f"{item_id}_{stamp}"); os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.move(d, dest)
