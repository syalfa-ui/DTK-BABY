"""Spoken narration scripts for the article pages (same rules for every article; ART-B07 keeps its own approved script).
Source: the article JSON that the app shows. Headings are read as their own sentence at the start of the next
paragraph, lists and checklists become full sentences, callouts keep their title, figures and references are not read,
and the module's safety note closes every narration. One paragraph = one synthesis chunk (<= MAXW words, split only
at sentence ends). Usage: python article_scripts.py <articles_json_dir> <out_dir> ART-B01 [ART-B02 ...]"""
import json, os, re, sys

MAXW = 55
SAFETY = ("Informasi ini bertujuan membantu Bunda memahami kesehatan si Kecil dan bukan merupakan diagnosis. "
          "Jika Bunda khawatir dengan kondisi si Kecil atau menemukan tanda bahaya, segera hubungi tenaga kesehatan "
          "atau kunjungi fasilitas kesehatan terdekat. Jika kondisi bayi tampak darurat, segera cari pertolongan di IGD.")


def sentence(s):
    s = re.sub(r'\s+', ' ', s.strip())
    if not s: return s
    s = s[0].upper() + s[1:]
    if s[-1] not in '.!?:': s += '.'
    return s


def sentences(text):
    return [x for x in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9"“(])', text.strip()) if x]


def paragraphs(d):
    out, heading = [], None
    blocks = [b for b in d['content_blocks'] if b['type'] != 'figure']
    for k, b in enumerate(blocks):
        t = b['type']
        if t == 'heading':
            heading = sentence(b['text']); continue
        if t in ('lead', 'paragraph'):
            txt = sentence(b['text'])
        elif t == 'callout':
            txt = ((sentence(b['title']) + ' ') if b.get('title') else '') + sentence(b['text'])
        elif t in ('list', 'checklist'):
            txt = ((sentence(b['title']) + ' ') if b.get('title') else '') + ' '.join(sentence(x) for x in b['items'])
        else:
            continue
        if heading:
            txt = heading + ' ' + txt; heading = None
        # a sentence that introduces a list ("... bila:") is read together with the list
        if out and out[-1].endswith(':') and t in ('list', 'checklist'):
            out[-1] = out[-1] + ' ' + txt
        else:
            out.append(txt)
    out.append(SAFETY)
    chunks = []
    for p in out:
        cur = []
        for s in sentences(p):
            if cur and len(' '.join(cur + [s]).split()) > MAXW:
                chunks.append(' '.join(cur)); cur = [s]
            else:
                cur.append(s)
        if cur: chunks.append(' '.join(cur))
    merged = []
    for c in chunks:   # a lone short sentence would cost a whole synthesis call: read it with the next one
        if merged and len(merged[-1].split()) < 9 and len((merged[-1] + ' ' + c).split()) <= MAXW + 10:
            merged[-1] = merged[-1] + ' ' + c
        else:
            merged.append(c)
    return [m.replace(': ', ': ').strip() for m in merged]


if __name__ == '__main__':
    src, dst, *ids = sys.argv[1:]
    os.makedirs(dst, exist_ok=True)
    for aid in ids:
        d = json.load(open(os.path.join(src, aid, aid + '.json'), encoding='utf-8'))
        ps = paragraphs(d)
        open(os.path.join(dst, aid + '.txt'), 'w', encoding='utf-8').write('\n\n'.join(ps) + '\n')
        print(aid, len(ps), 'paragraphs', sum(len(p.split()) for p in ps), 'words')
