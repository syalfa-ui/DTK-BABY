"""Pause shaping for Bumiliy narration.

A pause is the sound-free gap between two words (below -35 dB of the file's peak). Only its quietest
part is shortened or lengthened; speech samples are never stretched or resampled. Targets come from the punctuation of the on-screen text:
  comma -> 0.15-0.22 s, sentence end (. ? !) -> 0.35-0.45 s, paragraph -> 0.60-0.75 s,
  no punctuation (including before the particle "ya") -> left exactly as synthesized.
Inside each range the value follows the length of the phrase that just ended (longer phrase,
slightly longer pause), so pauses vary with the text instead of repeating one fixed value.
"""
import numpy as np

RANGES = {"comma": (0.15, 0.22), "sentence": (0.35, 0.45), "paragraph": (0.60, 0.75)}
FADE_S = 0.008
MARGIN_S = 0.03     # silence kept next to each word when a pause is shortened


PARTICLES = ("ya", "nih")


def boundary(token, last_in_paragraph, next_token=""):
    if last_in_paragraph: return "paragraph"
    nxt = "".join(c for c in next_token.lower() if c.isalpha())
    if nxt in PARTICLES: return None                     # "sehat, ya": the particle stays joined

    if token.endswith((".", "?", "!", "...", "…")): return "sentence"
    if token.endswith((",", ";", ":")): return "comma"
    return None


def target(kind, phrase_words):
    lo, hi = RANGES[kind]
    frac = min(max((phrase_words - 3) / 12.0, 0.0), 1.0)    # 3 words -> low end, 15+ words -> high end
    return round(lo + frac * (hi - lo), 3)


def quiet_region(y, sr, a, b, floor_db=-45.0):
    """Largest stretch inside [a, b) samples whose 10 ms RMS stays below floor_db (relative to the file's peak)."""
    hop = int(0.010 * sr); peak = np.abs(y).max() + 1e-9
    frames = [(i, 20 * np.log10(np.sqrt(np.mean(y[i:i + hop] ** 2)) / peak + 1e-9)) for i in range(a, max(a, b - hop), hop)]
    best, cur = (a, a), None
    for i, db in frames:
        if db < floor_db:
            cur = (cur[0], i + hop) if cur else (i, i + hop)
            if cur[1] - cur[0] > best[1] - best[0]: best = cur
        else:
            cur = None
    return best


def _fade(seg, sr, kind):
    """Short raised-cosine fade (FADE_S) at the end ("out") of a piece that meets inserted or removed silence,
    so a join never steps from sound to digital zero. It only touches the quiet part next to the join."""
    n = min(int(FADE_S * sr), len(seg))
    if n == 0: return seg
    seg = seg.copy(); w = 0.5 * (1 + np.cos(np.linspace(0, np.pi, n))).astype(seg.dtype)
    seg[-n:] *= w
    return seg


def _fade_at(y, k, sr):
    """Fade in the FADE_S that starts at sample k (returns a copy)."""
    n = min(int(FADE_S * sr), len(y) - k)
    if n <= 0: return y
    y = y.copy(); y[k:k + n] *= (0.5 * (1 - np.cos(np.linspace(0, np.pi, n)))).astype(y.dtype)
    return y


def sound_gap(y, sr, end_s, start_s, floor_db=-35.0, hop_s=0.01):
    """The pause a listener hears between two aligned words: the longest run of 10 ms frames below floor_db
    (relative to the file's peak) in a window around the aligner's gap. The aligner ends words early by about
    0.1 s (it does not count the decaying tail), so the window starts 0.25 s before its word end.
    Returns (start_sample, end_sample) of that run; equal values mean the words run together."""
    hop = int(hop_s * sr); peak = np.abs(y).max() + 1e-9
    a = max(int((end_s - 0.25) * sr), 0); b = min(int((start_s + 0.10) * sr), len(y))
    best, cur = (a, a), None
    for i in range(a, max(a, b - hop), hop):
        q = 20 * np.log10(np.sqrt(np.mean(y[i:i + hop] ** 2)) / peak + 1e-9) < floor_db
        if q:
            cur = (cur[0], i + hop) if cur else (i, i + hop)
            if cur[1] - cur[0] > best[1] - best[0]: best = cur
        else:
            cur = None
    return best


LAST_EDITS = []


def map_time(t_s, sr, edits=None):
    """Where a moment of the unshaped audio lies in the shaped audio: every edit before it moves it by its size.
    Inside a removed stretch (only ever silence between words) it maps to the cut point."""
    k = int(round(t_s * sr)); off = 0
    for pos, d in (LAST_EDITS if edits is None else edits):
        if d >= 0:
            if k >= pos: off += d
        else:
            if k >= pos - d: off += d
            elif k >= pos: off += pos - k
    return (k + off) / sr


def shape(y, sr, words, para_breaks=()):
    """words: aligned display tokens [{text,start,end}]; para_breaks: indices of the last word of each paragraph.
    The pause is measured as the sound-free gap (below -35 dB, see sound_gap) and brought into its range by
    adding or removing digital silence only inside its quietest part (below -45 dB), never closer than
    MARGIN_S to sound. A breath inside the gap counts as pause and is kept."""
    out, cursor, log, phrase = [], 0, [], 0
    global LAST_EDITS
    LAST_EDITS = []                                       # (input sample, +inserted / -removed samples), in order
    for i in range(len(words) - 1):
        phrase += 1
        kind = boundary(words[i]["text"], i in para_breaks, words[i + 1]["text"])
        if kind is None:
            continue
        g0, g1 = sound_gap(y, sr, words[i]["end"], words[i + 1]["start"])
        gap = (g1 - g0) / sr
        if gap < 0.04:                                    # spoken straight through: leave as synthesized
            log.append(dict(after=words[i]["text"], kind=kind, pause_before_s=round(gap, 3), target_s=None, pause_after_s=round(gap, 3), note="no silence, kept"))
            phrase = 0
            continue
        want = target(kind, phrase)
        qa, qb = quiet_region(y, sr, g0, g1)
        if qb - qa < int(0.02 * sr): qa, qb = g0, g1      # no -45 dB core: work in the -35 dB gap itself
        mid = (qa + qb) // 2
        delta = int(round((want - gap) * sr))
        if delta >= 0:
            out.append(_fade(y[cursor:mid], sr, "out")); out.append(np.zeros(delta, dtype=y.dtype))
            y = _fade_at(y, mid, sr); cursor = mid; new_gap = want; LAST_EDITS.append((mid, delta))
        else:
            margin = int(MARGIN_S * sr)
            cut = min(-delta, max((qb - qa) - 2 * margin, 0))
            c0 = mid - cut // 2
            out.append(_fade(y[cursor:c0], sr, "out")); y = _fade_at(y, c0 + cut, sr); cursor = c0 + cut; new_gap = gap - cut / sr
            if cut > 0: LAST_EDITS.append((c0, -cut))
        log.append(dict(after=words[i]["text"], kind=kind, pause_before_s=round(gap, 3), target_s=want, pause_after_s=round(new_gap, 3)))
        phrase = 0
    out.append(y[cursor:])
    return np.concatenate(out), log
