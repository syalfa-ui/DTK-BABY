"""Assemble one VTOP video: timeline from the approved narration, per-shot 3D rendering, transitions, overlays,
music bed, subtitles (WebVTT + embedded mov_text), poster, and a metadata JSON for the Flutter player."""
import os, json, math, subprocess, time, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
import overlay as ov

FPS = 24
LEAD = 1.4      # s of picture before the narration starts (title card)
TAIL = 3.0      # s after the narration (safety end card)
XF = 0.45       # crossfade length between shots


def load_narration(narr_dir, vid):
    d = os.path.join(narr_dir, vid)
    meta = json.load(open(os.path.join(d, vid + ".meta.json"), encoding="utf-8"))
    words = json.load(open(os.path.join(d, vid + ".words.json"), encoding="utf-8"))["words"]
    return meta, words, os.path.join(d, vid + ".wav")


def timeline(meta, n_shots):
    segs = meta["segments"]; assert len(segs) == n_shots, (meta["id"], len(segs), n_shots)
    dur = LEAD + meta["duration_s"] + TAIL
    starts = [0.0] + [LEAD + segs[i]["start_ms"] / 1000 - 0.30 for i in range(1, n_shots)]
    ends = starts[1:] + [dur]
    shots = []
    for i in range(n_shots):
        shots.append(dict(index=i + 1, start=starts[i], end=ends[i],
                          narr_start=LEAD + segs[i]["start_ms"] / 1000, narr_end=LEAD + segs[i]["end_ms"] / 1000))
    return dur, shots


# ---------------------------------------------------------------- subtitles
def vtt_time(s):
    ms = int(round(s * 1000)); h = ms // 3600000; m = ms // 60000 % 60; sec = ms // 1000 % 60
    return f"{h:02d}:{m:02d}:{sec:02d}.{ms % 1000:03d}"


def make_cues(words, segs, offset, max_chars=38, max_lines=2):
    """Cues never cross a shot (paragraph) boundary; break after punctuation when the line is long enough."""
    cues = []
    for sg in segs:
        ws = [w for w in words[sg["first_word"]:sg["last_word"] + 1] if w["start_ms"] is not None]
        cur, lines, line = [], [], ""
        def flush():
            nonlocal cur, lines, line
            if line: lines.append(line)
            if cur:
                cues.append(dict(start=offset + cur[0]["start_ms"] / 1000, end=offset + cur[-1]["end_ms"] / 1000, text="\n".join(lines)))
            cur, lines, line = [], [], ""
        for w in ws:
            t = (line + " " + w["text"]).strip()
            if len(t) > max_chars and line:
                lines.append(line); line = w["text"]
                if len(lines) >= max_lines:
                    # start a new cue with this word
                    last = lines; lines = []
                    cues.append(dict(start=offset + cur[0]["start_ms"] / 1000, end=offset + cur[-1]["end_ms"] / 1000, text="\n".join(last)))
                    cur = []
            else:
                line = t
            cur.append(w)
            if w["text"][-1] in ".!?;" and len(line) > 18 and len(lines) == max_lines - 1:
                flush()
        flush()
    # extend each cue a little so it does not flicker, without overlapping the next one
    for i, c in enumerate(cues):
        nxt = cues[i + 1]["start"] if i + 1 < len(cues) else c["end"] + 1.0
        c["end"] = min(c["end"] + 0.35, nxt - 0.02)
    return cues


def write_vtt(cues, path):
    L = ["WEBVTT", ""]
    for i, c in enumerate(cues, 1):
        L += [str(i), f"{vtt_time(c['start'])} --> {vtt_time(c['end'])}", c["text"], ""]
    open(path, "w", encoding="utf-8").write("\n".join(L))


def write_srt(cues, path):
    def t(s): return vtt_time(s).replace(".", ",")
    L = []
    for i, c in enumerate(cues, 1):
        L += [str(i), f"{t(c['start'])} --> {t(c['end'])}", c["text"], ""]
    open(path, "w", encoding="utf-8").write("\n".join(L))


# ---------------------------------------------------------------- music bed (original, generated in code)
def music(dur, sr, module, seed=7):
    n = int(sr * dur); t = np.arange(n) / sr
    midi = lambda m: 440.0 * 2 ** ((m - 69) / 12)
    if module.lower().startswith("cleft"):
        CH = [[50, 57, 62, 66, 69], [47, 54, 59, 62, 66], [43, 50, 55, 59, 64], [45, 52, 57, 61, 64]]   # D - Bm - G - A (soft)
    else:
        CH = [[48, 55, 64, 67, 74], [45, 52, 60, 67, 71], [41, 48, 57, 64, 69], [43, 50, 59, 64, 69]]   # C - Am - F - G
    L = 7.0; out = np.zeros(n); rng = np.random.default_rng(seed)
    for ci in range(int(np.ceil(dur / L)) + 1):
        notes = CH[ci % 4]; s0 = ci * L - 1.5; s1 = s0 + L + 3.0
        a, b = max(0, int(s0 * sr)), min(n, int(s1 * sr))
        if a >= b: continue
        tt = t[a:b] - s0; env = np.sin(np.pi * np.clip(tt / (L + 3.0), 0, 1)) ** 2
        for m in notes:
            f = midi(m) * (1 + rng.uniform(-0.0015, 0.0015))
            out[a:b] += env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt + 0.3)) * (0.55 if m < 50 else 0.32)
    bell = np.zeros(n)
    for k, st in enumerate(np.arange(1.0, dur - 2, 3.5)):
        m = [76, 79, 81, 84, 79, 76, 74, 79][k % 8]; f = midi(m); a = int(st * sr); Ln = min(n - a, int(3.0 * sr)); tt = np.arange(Ln) / sr
        bell[a:a + Ln] += np.exp(-tt * 1.8) * np.sin(2 * np.pi * f * tt)
    mix = out / (np.max(np.abs(out)) + 1e-9) * 0.8 + bell / (np.max(np.abs(bell)) + 1e-9) * 0.15
    mix = sosfilt(butter(4, 2800, "low", fs=sr, output="sos"), mix)
    fade = np.clip(np.minimum(t / 2.0, (dur - t) / 2.5), 0, 1)
    return mix * fade / (np.max(np.abs(mix)) + 1e-9)


def build_audio(narr_wav, dur, words, module, out_wav):
    sr, y = wavfile.read(narr_wav)
    y = y.astype(np.float32) / 32768.0
    if y.ndim > 1: y = y.mean(1)
    n = int(round(dur * sr)); voice = np.zeros(n, np.float32)
    a = int(LEAD * sr); voice[a:a + len(y)] = y[:max(0, n - a)]
    bed = music(dur, sr, module)
    bed = np.pad(bed, (0, max(0, n - len(bed))))[:n].astype(np.float32)
    # duck the music under the voice (-26 dB under speech, -18 dB in pauses), smooth gain
    env = np.full(n, 10 ** (-18 / 20), np.float32)
    for w in words:
        if w["start_ms"] is None: continue
        s = int((LEAD + w["start_ms"] / 1000 - 0.08) * sr); e = int((LEAD + w["end_ms"] / 1000 + 0.12) * sr)
        env[max(0, s):min(n, e)] = 10 ** (-27 / 20)
    k = int(0.25 * sr); ker = np.hanning(k) / np.hanning(k).sum()
    env = np.convolve(env, ker, mode="same")
    mix = voice + bed * env
    peak = np.max(np.abs(mix))
    if peak > 0.98: mix *= 0.98 / peak
    stereo = np.stack([mix, mix], 1)
    wavfile.write(out_wav, sr, (stereo * 32767).astype(np.int16))
    return sr


# ---------------------------------------------------------------- render
class ShotCtx:
    def __init__(self, R, t, dur, shot, video, T):
        self.R = R; self.t = t; self.dur = dur; self.u = t / max(dur, 1e-6); self.shot = shot; self.video = video; self.T = T


def render_video(R, video, shot_fns, narr_dir, out_dir, log=print, preview=None):
    """video: dict(id, title, module, tag, shots=[storyboard dicts], quiz=[...]); shot_fns: list of callables.
    Each shot fn(ctx) returns dict(items=[...], cam=Camera, env={}, post=callable(frame, cam) or None)."""
    vid = video["id"]; os.makedirs(out_dir, exist_ok=True)
    meta, words, wav = load_narration(narr_dir, vid)
    dur, tl = timeline(meta, len(video["shots"]))
    W, H = R.W, R.H
    # subtitles
    cues = make_cues(words, meta["segments"], LEAD)
    write_vtt(cues, os.path.join(out_dir, vid + ".vtt")); write_srt(cues, os.path.join(out_dir, vid + ".srt"))
    mix = os.path.join(out_dir, vid + ".mix.wav"); build_audio(wav, dur, words, video["module"], mix)
    cards = [ov.text_card(s["onscreen_text"], max_w=620, size=33, tag=video.get("tag")) for s in video["shots"]]
    title = ov.text_card(video["title"], max_w=640, size=44, weight=900, bg="#FFFFFF", bg_a=0.94, tag=video.get("tag"))
    endc = ov.text_card("Informasi ini membantu Bunda memahami kesehatan si Kecil dan bukan merupakan diagnosis. "
                        "Jika Bunda khawatir atau menemukan tanda bahaya, segera hubungi tenaga kesehatan.", max_w=620, size=29, weight=800, bg_a=0.95)
    out = os.path.join(out_dir, vid + ".mp4")
    nframes = int(round(dur * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", mix, "-i", os.path.join(out_dir, vid + ".srt"),
           "-map", "0:v", "-map", "1:a", "-map", "2:s", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
           "-profile:v", "high", "-level", "4.0", "-g", str(FPS * 2), "-c:a", "aac", "-b:a", "128k", "-ar", "48000",
           "-c:s", "mov_text", "-metadata:s:s:0", "language=ind", "-metadata", f"title={video['title']}",
           "-metadata", "comment=DTK-BABY/Bumiliy Education Center. Narasi suara AI (VoxCPM2). Konten DRAFT, belum direview klinis.",
           "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time(); poster = None
    cache_keys = []

    def frame_of(i_shot, T):
        sh = tl[i_shot]; fn = shot_fns[i_shot]
        ctx = ShotCtx(R, T - sh["start"], sh["end"] - sh["start"], video["shots"][i_shot], video, T)
        sc = fn(ctx)
        R.render(sc["items"], sc["cam"], sc.get("env"))
        fr = R.finish().copy()
        if sc.get("post"):
            r = sc["post"](fr, sc["cam"], ctx); fr = fr if r is None else r
        return fr

    for f in range(nframes):
        T = f / FPS
        i = max(k for k in range(len(tl)) if tl[k]["start"] <= T + 1e-9)
        fr = frame_of(i, T)
        # crossfade into the next shot during the last XF seconds of this one
        if i + 1 < len(tl) and T > tl[i + 1]["start"] - XF and video["shots"][i + 1].get("transition_type", "dissolve") == "dissolve":
            a = (T - (tl[i + 1]["start"] - XF)) / XF
            nxt = frame_of(i + 1, T)
            fr = (fr.astype(np.float32) * (1 - a) + nxt.astype(np.float32) * a + 0.5).astype(np.uint8)
        # on-screen text card for the shot (not during the title)
        sh = tl[i]; tl_local = T - sh["start"]
        if not (i == 0 and T < LEAD + 1.4):
            st = (LEAD + 1.4 - sh["start"]) if i == 0 else 0.5
            if tl_local >= st:
                ov.card_anim(fr, cards[i], tl_local - st, (sh["end"] - sh["start"]) - st - 0.1, y=118)
        if T < LEAD + 1.6:
            ov.card_anim(fr, title, T, LEAD + 1.6, y=240, slide=40)
        if T > dur - TAIL + 0.2:
            ov.card_anim(fr, endc, T - (dur - TAIL + 0.2), TAIL - 0.2 + 0.5, y=H * 0.40, slide=30)
        if poster is None and i == 0 and T >= min(LEAD + 0.6, tl[0]["end"] * 0.5):
            poster = fr.copy()
        if preview is not None and f in preview:
            import cv2; cv2.imwrite(preview[f], fr[..., ::-1])
        proc.stdin.write(fr.tobytes())
        if f % 150 == 0:
            el = time.time() - t0; log(f"{vid}: frame {f}/{nframes} ({el:.0f}s, {el / max(f, 1):.2f}s/f)")
    proc.stdin.close(); rc = proc.wait()
    assert rc == 0, f"ffmpeg failed for {vid}"
    import cv2
    cv2.imwrite(os.path.join(out_dir, vid + ".poster.jpg"), poster[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
    os.remove(mix)
    # metadata for the app
    shots_out = []
    for k, (sh, sb) in enumerate(zip(tl, video["shots"])):
        shots_out.append(dict(index=k + 1, purpose=sb["purpose"], start_ms=int(sh["start"] * 1000), end_ms=int(sh["end"] * 1000),
                              narration_start_ms=int(sh["narr_start"] * 1000), narration_end_ms=int(sh["narr_end"] * 1000),
                              narration=sb["voiceover_seed"], onscreen_text=sb["onscreen_text"], visual_direction=sb["visual_direction"],
                              camera=sb.get("camera_and_motion"), transition="dissolve" if k + 1 < len(tl) else "fade_out"))
    quiz_out = []
    for q in video.get("quiz", []):
        after = q["after_shot"]; sh = tl[after - 1]
        ts = int(min(sh["narr_end"] + 0.35, sh["end"] - 0.1) * 1000)
        quiz_out.append(dict(q, timestamp_ms=ts))
    rec = dict(video_topic_id=vid, title=video["title"], module=video["module"], duration_ms=int(round(dur * 1000)),
               fps=FPS, width=W, height=H, video_file=vid + ".mp4", poster_file=vid + ".poster.jpg", subtitle_file=vid + ".vtt",
               subtitle_file_srt=vid + ".srt", narration_offset_ms=int(LEAD * 1000), narration_id=vid,
               voice_profile=meta["voice_profile"]["profile_id"], ai_voice_label=meta["ai_voice_label"],
               shots=shots_out, quiz_checkpoints=quiz_out, cues=len(cues))
    json.dump(rec, open(os.path.join(out_dir, vid + ".video.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log(f"{vid}: done {nframes} frames in {time.time() - t0:.0f}s")
    return rec
