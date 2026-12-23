import os
"""Content QA for the 23 article drafts (authoring sources + built outputs).

Usage: python3 tools/qa.py            -> writes out/QA_REPORT.csv and out/QA_SUMMARY.md, prints a summary
Checks are mechanical: they catch slips, they do not replace clinical review.
"""
import csv, json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402  (reuses the parser, sources and topic matrix)

IDS = ["ART-B01", "ART-B07", "ART-B02", "ART-B03", "ART-B04", "ART-B05", "ART-B06", "ART-B08", "ART-B09", "ART-B10",
       "ART-B12", "ART-B13", "ART-B14", "ART-B15", "ART-C01", "ART-C02", "ART-C03", "ART-C04", "ART-C05",
       "ART-C10", "ART-C11", "ART-C13", "ART-C14", "ART-X03"]
BLOCKED = {"ART-C07", "ART-C08", "ART-C09", "ART-C12"}
RETIRED = {"ART-B11", "ART-C06", "ART-X01", "ART-X02", "ART-X04", "ART-X05", "ART-X06"}
STATUS = "DRAFT — NEEDS CLINICAL REVIEW"
FORBIDDEN = [r"\bkuis\b", r"\bquiz\b", r"\bTODO\b", r"\bTBD\b", r"placeholder", r"\bpreview\b", r"lorem",
             r"\bxxx\b", r"\bSIMULASI\b", r"\bdummy\b"]
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
NEG = re.compile(r"\b(tidak|bukan|jangan|jangankan|tanpa|hindari|mitos|berbeda)\b", re.I)


TOPIC_MATRIX = os.environ.get("BUMILIY_TOPIC_MATRIX", "TOPIC_MATRIX.csv")  # 03_SOURCE_OF_TRUTH/TOPIC_MATRIX.csv dari source pack


def titles():
    rows = list(csv.DictReader(open(TOPIC_MATRIX, encoding="utf-8-sig")))
    return {r["Article_ID"]: r["Title"] for r in rows}


VIDEO_TITLES = {v["title"] for v in json.load(open(build.os.path.join(build.REF, "topic_source_of_truth.json"),
                                                     encoding="utf-8"))["videos"]}


def public_sentences(blocks):
    """Sentences readers see (lead/paragraph/list/callout/heading), with their raw markers."""
    out = []
    for b in blocks:
        if b["type"] in ("lead", "paragraph", "callout"):
            body_marks = " ".join(re.findall(r"\[S\d\d(?:,\s*S\d\d)*\]", b.get("raw", "")))
            raws = [b.get("raw", "")] + ([b["title"] + " " + body_marks] if b.get("title") else [])
        elif b["type"] == "list":
            inherit = ""
            if out and out[-1][1].rstrip().endswith(":"):
                inherit = " ".join(re.findall(r"\[S\d\d(?:,\s*S\d\d)*\]", out[-1][1]))
            for it in b["items_raw"]:
                out.append(("list", it + (" " + inherit if inherit and "[S" not in it else "")))
            continue
        elif b["type"] == "heading":
            raws = [b.get("raw", b.get("text", ""))]
        else:
            continue
        for r in raws:
            for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\"“(])", r.strip()):
                if s:
                    out.append((b["type"], s))
    return out


def main():
    T = titles()
    known = set(build.SOURCES)
    rows, problems = [], 0
    for aid in IDS:
        src = (ROOT / "src" / f"{aid}.src.md").read_text(encoding="utf-8")
        meta, body, questions = build.parse(str(ROOT / "src" / f"{aid}.src.md"))
        blocks = build.blocks_of(body)
        reviews = [b for b in blocks if b["type"] == "review_note"]
        out = ROOT / "out" / aid
        js = json.loads((out / f"{aid}.json").read_text(encoding="utf-8"))
        md = (out / f"{aid}.md").read_text(encoding="utf-8")
        allowed = set(build.TOPICS[aid]["source_ids"])
        sents = public_sentences(blocks)
        issues = []

        cited_public = set()
        for kind, s in sents:
            for m in re.findall(r"\[(S\d\d(?:,\s*S\d\d)*)\]", s):
                cited_public |= {x.strip() for x in m.split(",")}
        all_cited = set(re.findall(r"S\d\d", " ".join(re.findall(r"\[(S\d\d(?:,\s*S\d\d)*)\]", body))))
        unknown = sorted(all_cited - known)
        if unknown:
            issues.append("unknown source IDs: " + ", ".join(unknown))
        if "S30" in cited_public:
            issues.append("S30 cited in public text")
        flagged = sorted(cited_public & {"S06", "S14"})
        outside = sorted(cited_public - allowed)

        text_pub = " ".join(s for _, s in sents)
        for pat in FORBIDDEN:
            if re.search(pat, text_pub, re.I):
                issues.append(f"forbidden word /{pat}/ in public text")
        if EMOJI.search(src):
            issues.append("emoji found")
        for b in blocks:
            if b["type"] in ("review_note", "figure"):
                continue
            t = b.get("raw", "") + " " + b.get("title", "") + " " + " ".join(b.get("items_raw", []))
            low = t.lower()
            if any(k in low for k in ("jemur", "sinar matahari", "air gula", "air putih")) and not NEG.search(t):
                issues.append("sun/water block without negation: " + t[:80])

        numbers_unsourced = []
        for kind, s in sents:
            if kind == "heading":
                continue
            if re.search(r"\d", re.sub(r"\[S\d\d(?:,\s*S\d\d)*\]", "", s)) and not re.search(r"\[S\d\d", s):
                numbers_unsourced.append(s[:90])
        if numbers_unsourced:
            issues.append(f"{len(numbers_unsourced)} sentence(s) with numbers but no source: " + " | ".join(numbers_unsourced))

        # quoted article titles must exist, and not be blocked/retired
        bad_refs = []
        for q in re.findall(r"\"([^\"]{8,120})\"", text_pub):
            hit = [k for k, v in T.items() if v == q]
            if not hit and q not in VIDEO_TITLES:
                if q[0].isupper() and len(q.split()) >= 3 and not q.endswith("?"):
                    bad_refs.append(q)
            elif set(hit) & (BLOCKED | RETIRED):
                bad_refs.append(q + " (blocked/retired)")
        for q in re.findall(r"[Vv]ideo \"([^\"]+)\"", text_pub):
            if q not in VIDEO_TITLES:
                bad_refs.append("video: " + q)
        if bad_refs:
            issues.append("cross-reference titles not in catalogue: " + " | ".join(bad_refs))
        for rid in re.findall(r"ART-[BCX]\d\d", meta.get("related", "")):
            if rid in BLOCKED | RETIRED:
                issues.append(f"related points to {rid}")

        # outputs
        for sec in ("Istilah dalam Artikel", "Sumber Informasi", "Untuk ditinjau klinisi"):
            if sec not in md:
                issues.append(f"md missing section: {sec}")
        if STATUS not in md or js.get("review_status") != STATUS:
            issues.append("status string missing in md/json")
        if any("[S" in (b.get("text") or "") for b in js["content_blocks"]):
            issues.append("source marker leaked into json text")
        if not js["glossary_terms"] or not js["references"] or not js["internal_review"]["questions"]:
            issues.append("json missing glossary/references/questions")
        with zipfile.ZipFile(out / f"{aid}.docx") as z:
            dx = z.read("word/document.xml").decode("utf-8")
            if STATUS not in dx:
                issues.append("status missing in docx")
            if any(n.endswith("/") for n in z.namelist()):
                issues.append("docx has folder entries")
        for name in (f"{aid}_source_map.csv", f"{aid}_clinical_review_questions.md"):
            if not (out / name).exists():
                issues.append(f"missing {name}")

        marked = sum(1 for k, s in sents if k != "heading" and re.search(r"\[S\d\d", s))
        body_sents = sum(1 for k, _ in sents if k != "heading")
        problems += len(issues)
        rows.append(dict(article_id=aid, title=T[aid], words=js["word_count"], read_minutes=js["read_minutes"],
                         public_sentences=body_sents, sentences_with_source=marked,
                         sources_cited=";".join(sorted(cited_public)),
                         sources_flagged_S06_S14=";".join(flagged),
                         sources_outside_blueprint_list=";".join(outside),
                         reviewer_notes=len(reviews), review_questions=len(questions),
                         figures=meta.get("figures", "").strip(),
                         issues=" || ".join(issues) if issues else "OK"))

    with open(ROOT / "out" / "QA_REPORT.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    for r in rows:
        print(f'{r["article_id"]}: {r["words"]} kata, {r["sentences_with_source"]}/{r["public_sentences"]} kalimat bersumber, '
              f'luar-daftar={r["sources_outside_blueprint_list"] or "-"}, S06/S14={r["sources_flagged_S06_S14"] or "-"} -> {r["issues"]}')
    print("TOTAL ISSUES:", problems)


if __name__ == "__main__":
    main()
