"""Build Bumiliy article drafts from authoring sources.

  python tools/build.py [ID ...]      (no IDs: every src/*.src.md)

Authoring format (src/<ID>.src.md):
  ---
  id: ART-B01
  alt_title: ...
  deck: ...
  hero: PHOTO-001
  figures: FIG-BIL-001
  glossary: GLS-BIL-01, GLS-BIL-03
  terms: Istilah = definisi awam || Istilah lain = definisi
  related: VTOP-B01, ART-B02
  ---
  Lead paragraph(s) before the first "## ".
  ## Heading            ### Subheading
  Paragraph text, a claim ends with its sources before the full stop [S08].
  - list item [S04]
  :::callout Judul       ...text...      :::
  :::figure FIG-ID | alt text   ...caption...   :::
  :::review   internal note for reviewers (never shown to readers)   :::
  @@review_questions
  - question for the clinical reviewer

Outputs in out/<ID>/: <ID>.md (review copy, with source markers and reviewer notes), <ID>.json (app content:
clean text, source_ids per block, no reviewer notes in content_blocks), <ID>_source_map.csv,
<ID>_clinical_review_questions.md. The .docx is made by tools/docx_build.js from the JSON.
"""
import os, re, sys, csv, json, math, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, "ref")
TOPICS = {a["topic_id"]: a for a in json.load(open(os.path.join(REF, "topic_source_of_truth.json"), encoding="utf-8"))["articles"]}
SOURCES = {r["Source_ID"]: r for r in csv.DictReader(open(os.path.join(REF, "SOURCE_REGISTER.csv"), encoding="utf-8-sig"))}
GLS = {e["term_id"]: e for e in json.load(open(os.path.join(REF, "GLS-01.json"), encoding="utf-8"))["entries"]}
ASSETS = {r["Asset_ID"]: r for r in csv.DictReader(open(os.path.join(REF, "ASSET_REGISTER.csv"), encoding="utf-8-sig"))}

# Verification labels of File 04 v1.0 (Tabel 15), the authority when the register CSV words it differently.
FILE04_LABEL = {
    "S01": "PARTIALLY VERIFIED", "S02": "PARTIALLY VERIFIED", "S03": "PARTIALLY VERIFIED", "S04": "PARTIALLY VERIFIED",
    "S05": "PARTIALLY VERIFIED", "S06": "REQUIRES PRIMARY SOURCE", "S07": "PARTIALLY VERIFIED (abstrak)",
    "S08": "PARTIALLY VERIFIED (abstrak)", "S09": "PARTIALLY VERIFIED", "S10": "PARTIALLY VERIFIED",
    "S11": "PARTIALLY VERIFIED (bagian bedah belum dibaca)", "S12": "PARTIALLY VERIFIED",
    "S13": "PARTIALLY VERIFIED (versi terbaru 16 Feb 2011)", "S14": "REQUIRES UPDATE (faktor risiko dari halaman lama)",
    "S15": "PARTIALLY VERIFIED (abstrak)", "S16": "PARTIALLY VERIFIED (abstrak)", "S17": "PARTIALLY VERIFIED (abstrak)",
    "S18": "PARTIALLY VERIFIED (abstrak)", "S19": "VERIFIED (sitasi)", "S20": "PARTIALLY VERIFIED (protokol satu rumah sakit)",
    "S21": "PARTIALLY VERIFIED (cuplikan)", "S22": "VERIFIED (sitasi)", "S23": "VERIFIED (sitasi; nomor terbitan belum terlihat)",
    "S24": "VERIFIED (sitasi)", "S25": "VERIFIED (sitasi)", "S26": "PARTIALLY VERIFIED (abstrak)",
    "S27": "VERIFIED (sitasi) — KLAIM PERLU DIKOREKSI", "S28": "PARTIALLY VERIFIED", "S29": "PARTIALLY VERIFIED",
    "S30": "REQUIRES PRIMARY SOURCE", "S31": "PARTIALLY VERIFIED (abstrak)",
}
NOT_FOR_FINAL = {"S06", "S14", "S30"}          # File 04: not used for final medical claims
STATUS = "DRAFT — NEEDS CLINICAL REVIEW"
VERSION = "0.1-draft"
MARK = re.compile(r"\s*\[(S\d{2}(?:\s*,\s*S\d{2})*)\]")


def parse(path):
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n(.*)$", raw, re.S)
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1); meta[k.strip()] = v.strip()
    body = m.group(2)
    questions = []
    if "@@review_questions" in body:
        body, q = body.split("@@review_questions", 1)
        questions = [l[2:].strip() for l in q.splitlines() if l.startswith("- ")]
    return meta, body.strip(), questions


def sources_in(text):
    return [s.strip() for g in MARK.findall(text) for s in g.split(",")]


def clean(text):
    return MARK.sub("", text).strip()


def blocks_of(body):
    """Body -> list of blocks with raw text (markers kept)."""
    blocks, lines, i = [], body.splitlines(), 0
    para = []
    def flush():
        if para:
            blocks.append(dict(type="paragraph", raw=" ".join(para))); para.clear()
    while i < len(lines):
        l = lines[i].rstrip()
        if l.startswith(":::"):
            flush()
            head = l[3:].strip(); kind, _, arg = head.partition(" ")
            inner = []; i += 1
            while not lines[i].startswith(":::"):
                inner.append(lines[i]); i += 1
            txt = " ".join(x.strip() for x in inner if x.strip())
            if kind == "callout": blocks.append(dict(type="callout", title=arg.strip(), raw=txt))
            elif kind == "figure":
                aid, _, alt = arg.partition("|"); blocks.append(dict(type="figure", asset_id=aid.strip(), alt=alt.strip(), raw=txt))
            elif kind == "review": blocks.append(dict(type="review_note", raw=txt))
            elif kind == "checklist":
                items = [x.strip()[2:].strip() for x in inner if x.strip().startswith("- ")]
                blocks.append(dict(type="checklist", title=arg.strip(), items_raw=items, raw=""))
            else: raise ValueError(f"unknown block {kind}")
        elif l.startswith("### "): flush(); blocks.append(dict(type="heading", level=3, raw=l[4:].strip()))
        elif l.startswith("## "): flush(); blocks.append(dict(type="heading", level=2, raw=l[3:].strip()))
        elif l.startswith("- "):
            flush(); items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(lines[i][2:].strip()); i += 1
            blocks.append(dict(type="list", items_raw=items)); continue
        elif not l.strip(): flush()
        else: para.append(l.strip())
        i += 1
    flush()
    # paragraphs before the first heading are the lead
    for b in blocks:
        if b["type"] == "heading": break
        if b["type"] == "paragraph": b["type"] = "lead"
    return blocks


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"“(])", text) if s.strip()]


def build(aid):
    src = os.path.join(ROOT, "src", f"{aid}.src.md")
    meta, body, questions = parse(src)
    assert meta["id"] == aid, (meta["id"], aid)
    t = TOPICS[aid]
    blocks = blocks_of(body)
    # app blocks + citations order
    cited, app_blocks, review_notes, section = [], [], [], None
    def note(ids):
        for s in ids:
            if s not in cited: cited.append(s)
    for b in blocks:
        if b["type"] == "review_note":
            review_notes.append(dict(section=section, note=clean(b["raw"]), source_ids=sources_in(b["raw"]))); continue
        if b["type"] == "heading":
            section = clean(b["raw"]); app_blocks.append(dict(type="heading", level=b["level"], text=section)); continue
        if b["type"] in ("list", "checklist"):
            ids = [s for it in b["items_raw"] for s in sources_in(it)]; note(ids)
            ab = dict(type=b["type"], items=[clean(x) for x in b["items_raw"]], source_ids=sorted(set(ids), key=ids.index))
            if b["type"] == "checklist": ab["title"] = clean(b["title"])
            app_blocks.append(ab)
            continue
        ids = sources_in(b["raw"]) + sources_in(b.get("title", "")); note(ids)
        out = dict(type=b["type"], text=clean(b["raw"]), source_ids=sorted(set(ids), key=ids.index))
        if b["type"] == "callout": out["title"] = clean(b["title"])
        if b["type"] == "figure":
            a = ASSETS.get(b["asset_id"], {})
            out.update(asset_id=b["asset_id"], file=a.get("File_Path", "").split(";")[0].strip(), alt=b["alt"], caption=out.pop("text"),
                       credit="Ilustrasi skematik orisinal untuk edukasi (paket aset DTK-BABY), bukan figur jurnal atau foto pasien.")
        app_blocks.append(out)
    # glossary
    terms = []
    for gid in [x.strip() for x in meta.get("glossary", "").split(",") if x.strip()]:
        e = GLS[gid]; terms.append(dict(term=e["term"], definition=e["plain_definition"], glossary_id=gid))
    for pair in [x for x in meta.get("terms", "").split("||") if x.strip()]:
        k, _, v = pair.partition("="); terms.append(dict(term=k.strip(), definition=v.strip(), glossary_id=None))
    refs = []
    for s in cited:
        r = SOURCES[s]
        refs.append(dict(id=s, author=r["Author_Institution"], title=r["Title"], year=r["Year"], url=r["URL"],
                         verification_status=FILE04_LABEL[s], use_note=r["Use_Note"],
                         role="primer" if s in ("S01", "S02", "S04", "S10") else ("konteks" if s in ("S25", "S26", "S28", "S29") else "pendukung")))
    words = sum(len(clean(b.get("raw", "")).split()) for b in blocks if b["type"] in ("lead", "paragraph", "callout")) + \
            sum(len(clean(x).split()) for b in blocks if b["type"] in ("list", "checklist") for x in b["items_raw"])
    hero = ASSETS.get(meta.get("hero", ""), {})
    data = dict(
        article_id=aid, legacy_ids={"ART-B10": ["ART-B11"], "ART-C05": ["ART-C06"], "ART-B03": ["ART-X02"], "ART-C13": ["ART-X04", "ART-X05"], "ART-B15": ["ART-X06"]}.get(aid, []),
        module=t["module"], category_id=t["category_id"], priority=t["priority"],
        title=t["title"], alt_title=meta["alt_title"], deck=meta["deck"],
        paired_video_topic_ids=t["paired_video_topic_ids"], related=[x.strip() for x in meta.get("related", "").split(",") if x.strip()],
        review_status=STATUS, version=meta.get("version", VERSION), created=meta.get("created", datetime.date.today().isoformat()), origin=meta.get("origin", "drafted_from_source_pack_v1.0"),
        read_minutes=max(1, math.ceil(words / 200)), word_count=words,
        hero=dict(asset_id=meta.get("hero"), file=hero.get("File_Path", "").split(";")[0].strip(),
                  credit="Foto editorial buatan AI (AI-generated), bukan foto pasien." if meta.get("hero", "").startswith("PHOTO") else ""),
        thumbnail=dict(asset_id=f"TH-{aid}", file=f"ARTICLE_THUMBNAILS/{aid}.png"),
        audio=(dict(mode="narration", voice_profile="BUMILIY-VOICE-ARTICLE-C", status="produced — DRAFT (dibuat sebelum review klinis)", narration_id=aid) if meta.get("audio") == "produced" else dict(mode="planned", voice_profile="BUMILIY-VOICE-ARTICLE-C", status="not produced — menunggu content QA dan review naskah")),
        content_blocks=app_blocks,
        glossary_terms=terms, references=refs, glossary_component="GLS-01",
        internal_review=dict(display=False, notes=review_notes, questions=questions,
                             sources_not_for_final_claims=[s for s in cited if s in NOT_FOR_FINAL],
                             blueprint_sources=t["source_ids"], blueprint_sources_not_cited=[s for s in t["source_ids"] if s not in cited]),
    )
    od = os.path.join(ROOT, "out", aid); os.makedirs(od, exist_ok=True)
    json.dump(data, open(os.path.join(od, f"{aid}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    write_md(od, aid, data, blocks)
    write_source_map(od, aid, data, blocks)
    write_questions(od, aid, data)
    return data


def write_md(od, aid, d, blocks):
    L = [f"<!-- {aid} · {d['review_status']} · versi {d['version']} · dibuat {d['created']} -->", "",
         f"# {d['title']}", "", f"*{d['deck']}*", "",
         f"**Modul:** {d['module']} · **Kategori:** {d['category_id']} · **Prioritas:** {d['priority']} · **Video pasangan:** {', '.join(d['paired_video_topic_ids'])} · **Estimasi baca:** {d['read_minutes']} menit",
         f"**Judul ramah pengguna:** {d['alt_title']}", f"**Status:** {d['review_status']}", ""]
    if d["hero"]["asset_id"]: L += [f"![{d['hero']['asset_id']}]({d['hero']['file']})", f"*{d['hero']['credit']}*", ""]
    for b in blocks:
        if b["type"] in ("lead", "paragraph"): L += [b["raw"], ""]
        elif b["type"] == "heading": L += [("## " if b["level"] == 2 else "### ") + b["raw"], ""]
        elif b["type"] == "list": L += [f"- {x}" for x in b["items_raw"]] + [""]
        elif b["type"] == "checklist": L += [f"**{b['title']}**", ""] + [f"- [ ] {x}" for x in b["items_raw"]] + [""]
        elif b["type"] == "callout": L += [f"> **{b['title']}**", ">", f"> {b['raw']}", ""]
        elif b["type"] == "figure":
            a = ASSETS.get(b["asset_id"], {}); L += [f"![{b['alt']}]({a.get('File_Path', '').split(';')[0].strip()})", f"*{b['asset_id']}: {clean(b['raw'])}*", ""]
        elif b["type"] == "review_note": L += [f"> **[Catatan untuk peninjau — tidak ditampilkan ke pembaca]** {b['raw']}", ""]
    L += ["## Istilah dalam Artikel", ""] + [f"- **{g['term']}**: {g['definition']}" for g in d["glossary_terms"]] + [""]
    L += ["## Sumber Informasi", ""]
    for r in d["references"]:
        L.append(f"- [{r['id']}] {r['author']}. *{r['title']}*. {r['year']}. {r['url']} — status: {r['verification_status']}")
    L += ["", "## Untuk ditinjau klinisi", ""] + [f"- {q}" for q in d["internal_review"]["questions"]]
    open(os.path.join(od, f"{aid}.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


def write_source_map(od, aid, d, blocks):
    rows, section, n = [], "Pembuka", 0
    allowed = set(d["internal_review"]["blueprint_sources"])
    for b in blocks:
        if b["type"] == "heading": section = clean(b["raw"]); continue
        texts = b["items_raw"] if b["type"] in ("list", "checklist") else [b.get("raw", "")]
        for t in texts:
            if b["type"] == "review_note":
                n += 1
                rows.append(dict(no=n, bagian=section, klaim=clean(t), source_ids="; ".join(sources_in(t)), status_verifikasi="—",
                                 dukungan="EVIDENCE GAP / NEEDS SOURCE VERIFICATION — catatan peninjau; tidak ditulis sebagai klaim di naskah", catatan=""))
                continue
            for s in sentences(t):
                ids = sources_in(s)
                if not ids: continue
                n += 1
                flags = []
                if any(x in NOT_FOR_FINAL for x in ids): flags.append("sumber berlabel REQUIRES PRIMARY SOURCE/UPDATE: tidak dipakai untuk klaim final sampai dicek")
                if any(x not in allowed for x in ids): flags.append("sumber di luar daftar blueprint artikel ini: perlu dicek peninjau")
                ok_others = [x for x in ids if x not in NOT_FOR_FINAL]
                support = "Sesuai evidence mapping File 02 (Tabel 39/40) dan blueprint" if ok_others else "Hanya didukung sumber yang belum boleh dipakai untuk klaim final"
                rows.append(dict(no=n, bagian=section, klaim=clean(s), source_ids="; ".join(ids),
                                 status_verifikasi=" | ".join(f"{x}: {FILE04_LABEL[x]}" for x in ids),
                                 dukungan=support + "; bagian sumber yang dikutip wajib dibaca ulang sebelum medical review",
                                 catatan="; ".join(flags)))
    with open(os.path.join(od, f"{aid}_source_map.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["no", "bagian", "klaim", "source_ids", "status_verifikasi", "dukungan", "catatan"]); w.writeheader(); w.writerows(rows)


def write_questions(od, aid, d):
    ir = d["internal_review"]
    L = [f"# {aid} — Pertanyaan untuk peninjau klinis", "", f"Artikel: **{d['title']}** · Status: {d['review_status']} · versi {d['version']}", "",
         "## Pertanyaan", ""] + [f"{i}. {q}" for i, q in enumerate(ir["questions"], 1)] + [""]
    if ir["notes"]:
        L += ["## Catatan peninjau di dalam naskah", ""] + [f"- **{n['section'] or 'Pembuka'}:** {n['note']}" for n in ir["notes"]] + [""]
    if ir["sources_not_for_final_claims"]:
        L += ["## Sumber yang belum boleh dipakai untuk klaim final (File 04)", ""] + \
             [f"- {s} — {FILE04_LABEL[s]}: {SOURCES[s]['Title']}" for s in ir["sources_not_for_final_claims"]] + [""]
    if ir["blueprint_sources_not_cited"]:
        L += ["## Sumber blueprint yang tidak dipakai di naskah", ""] + \
             [f"- {s} — {SOURCES[s]['Title']} ({FILE04_LABEL[s]})" for s in ir["blueprint_sources_not_cited"]] + [""]
    L += ["## Catatan umum", "", "- Semua sumber dalam register berstatus PARTIALLY VERIFIED atau lebih rendah untuk isi teks; bagian yang dikutip wajib dibaca ulang dari dokumen asli sebelum artikel disetujui.",
          "- Naskah ini disusun dari blueprint, content bible, dan evidence mapping paket sumber v1.0; tidak ada klaim baru di luar sumber tersebut. Isi sumber tidak dibaca ulang saat penulisan draf."]
    open(os.path.join(od, f"{aid}_clinical_review_questions.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    ids = sys.argv[1:] or sorted(f.split(".")[0] for f in os.listdir(os.path.join(ROOT, "src")) if f.endswith(".src.md"))
    for aid in ids:
        d = build(aid); print(aid, d["word_count"], "kata,", len(d["references"]), "sumber,", len(d["internal_review"]["questions"]), "pertanyaan")
