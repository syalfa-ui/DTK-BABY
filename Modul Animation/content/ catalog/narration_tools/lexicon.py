"""Spoken form of on-screen text. The on-screen (display) text is never changed; only what VoxCPM2 reads.
The same rules give the aligner the words that are actually heard for each display token, so the
highlight of a token like "KIA" or "putih/air" covers exactly the audio of "ka-i-a" or "putih atau air"."""
import re

# Acronyms read letter by letter, Indonesian letter names. Case-sensitive. Add entries here, never in the texts.
ACRONYMS = {
    "KIA": "ka-i-a",
    "IGD": "i-ge-de",
    "TcB": "te-ce-be",
    "TSB": "te-es-be",
    "NAM": "en-a-em",
    "G6PD": "ge-enam-pe-de",
    # added 22 Dec 2026 for the article narrations (all 28 articles)
    "UGT1A1": "u-ge-te-satu-a-satu",
    "NICE": "nais",
    "AAP": "a-a-pe",
    "PNPK": "pe-en-pe-ka",
    "ABM": "a-be-em",
    "ACPA": "a-ce-pe-a",
    "DAT": "de-a-te",
    "THT": "te-ha-te",
    "mg/dL": "miligram per desiliter",
    "\u00b5mol/L": "mikromol per liter",
    "\u03bcmol/L": "mikromol per liter",
    # Veau classification (Roman numerals)
    # 23 Dec 2026: Indonesian reading, as in the approved ART-B07 (a batched sample read it English-like, "yurin")
    "urine": "urin", "Urine": "Urin",
    "I": "satu", "II": "dua", "III": "tiga", "IV": "empat",
    "Veau": "Vo",
}
# Read as a word, kept as is: ASI.

# Written in lower case in the spoken text: with a capital C, VoxCPM2 read these with an English "k"
# ("Katatan"); in lower case Whisper hears an affricate ("Jatatan"). Found in batch01 (VTOP-B03, B04, B10).
LOWERCASE = {"Catat", "Catatan"}

_ONES = ["nol", "satu", "dua", "tiga", "empat", "lima", "enam", "tujuh", "delapan", "sembilan"]

def number_words(n: int):
    """Indonesian reading of 0-9999."""
    if n < 10: return [_ONES[n]]
    if n == 10: return ["sepuluh"]
    if n == 11: return ["sebelas"]
    if n < 20: return [_ONES[n - 10], "belas"]
    if n < 100:
        t, o = divmod(n, 10)
        return [_ONES[t], "puluh"] + (number_words(o) if o else [])
    if n < 1000:
        h, r = divmod(n, 100)
        return (["seratus"] if h == 1 else [_ONES[h], "ratus"]) + (number_words(r) if r else [])
    k, r = divmod(n, 1000)
    return (["seribu"] if k == 1 else number_words(k) + ["ribu"]) + (number_words(r) if r else [])

def _token_spoken(core):
    """core: a display token without surrounding punctuation."""
    if core in ACRONYMS: return ACRONYMS[core]
    if core.isdigit(): return " ".join(number_words(int(core)))
    m = re.fullmatch(r"(\d+)[\u2013\u2014-](\d+)", core)                        # 8–12 -> delapan sampai dua belas (added 23 Dec 2026)
    if m: return " ".join(number_words(int(m.group(1))) + ["sampai"] + number_words(int(m.group(2))))
    m = re.fullmatch(r"(\d+),(\d+)", core)                                      # 55,8 -> lima puluh lima koma delapan
    if m: return " ".join(number_words(int(m.group(1))) + ["koma"] + [_ONES[int(d)] for d in m.group(2)])
    if "/" in core: return " atau ".join(_token_spoken(p) for p in core.split("/") if p)
    return core

def spoken_form(text):
    """Text that VoxCPM2 reads."""
    t = re.sub(r",\s+(ya|nih)\b", r" \1", text)            # particles join the previous word
    out, sentence_start = [], True
    for tok in t.split(" "):
        m = re.match(r"^([^\w]*)(.*?)([^\w]*)$", tok)
        lead, core, trail = m.groups()
        sp = core.lower() if core in LOWERCASE else _token_spoken(core)
        # a spelled acronym that opens a paragraph or sentence gets a capital ("Te-ce-be"): in lower case at the
        # start of a paragraph VoxCPM2 produced about a second of non-words before it (batch01, VTOP-B06)
        if sentence_start and core in ACRONYMS: sp = sp[:1].upper() + sp[1:]
        if trail.startswith("%") and core: sp, trail = sp + " persen", trail[1:]   # 55,8% -> ... persen
        out.append(lead + sp + trail)
        if core: sentence_start = trail.endswith((".", "?", "!"))
    t = " ".join(out)
    # 23 Dec 2026: brackets become commas for the voice; with "(breast milk jaundice)" VoxCPM2 skipped the bracketed words
    t = re.sub(r"\s*\(\s*", ", ", t); t = re.sub(r"\s*\)", ",", t)
    t = re.sub(r"^,\s*", "", t); t = re.sub(r",(\s*[,.;:?!])", r"\1", t)
    return re.sub(r"\s+", " ", t).strip()

def heard_words(display_token):
    """Lower-case letter-only words heard for one display token (for the aligner)."""
    m = re.match(r"^([^\w]*)(.*?)([^\w]*)$", display_token)
    spoken = _token_spoken(m.group(2)) + (" persen" if m.group(3).startswith("%") and m.group(2) else "")
    return [w for w in (re.sub(r"[^\w]", "", p.lower()) for p in re.split(r"[\s\-]+", spoken)) if w]
