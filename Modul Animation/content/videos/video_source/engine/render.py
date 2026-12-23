"""Render Bumiliy education videos.  python3 render.py VTOP-B01 [VTOP-B02 ...] | --stills VTOP-B01 ..."""
import sys, os, json, time, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glr import Renderer
import templates as TP, shots as SH, film
HERE = os.path.dirname(os.path.abspath(__file__))
NARR = os.environ.get('BUMILIY_NARRATION_DIR', os.path.join(HERE, '..', '..', 'narration'))
OUT = os.environ.get('BUMILIY_VIDEO_OUT', os.path.join(HERE, '..', 'out'))
V = {v['id']: v for v in json.load(open(os.path.join(HERE, '..', '..', 'storyboards', 'video_spec_rendered.json'), encoding='utf-8'))}

def fns(vid):
    plan = SH.PLAN[vid]; assert len(plan) == len(V[vid]['shots']), vid
    return [(lambda c, f=TP.TEMPLATES[name], p=params: f(c, p)) for name, params in plan]

def stills(R, vids):
    for vid in vids:
        v = V[vid]; meta, words, wav = film.load_narration(NARR, vid); dur, tl = film.timeline(meta, len(v['shots']))
        panels = []
        for i, f in enumerate(fns(vid)):
            sh = tl[i]; T = (sh['start'] + sh['end']) / 2 + 0.6
            c = film.ShotCtx(R, T - sh['start'], sh['end'] - sh['start'], v['shots'][i], v, T)
            sc = f(c); R.render(sc['items'], sc['cam'], sc.get('env')); fr = R.finish().copy()
            if sc.get('post'):
                r = sc['post'](fr, sc['cam'], c); fr = fr if r is None else r
            import overlay as ov
            ov.card_anim(fr, ov.text_card(v['shots'][i]['onscreen_text'], max_w=620, size=33, tag=v['tag']), 1.0, 5.0, y=118)
            panels.append(cv2.resize(fr, (240, 427), interpolation=cv2.INTER_AREA))
        while len(panels) % 5: panels.append(np.zeros_like(panels[0]))
        rows = [np.hstack(panels[k:k + 5]) for k in range(0, len(panels), 5)]
        cv2.imwrite(os.path.join(OUT, f'stills_{vid}.jpg'), np.vstack(rows)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 82])
        print('stills', vid, flush=True)

if __name__ == '__main__':
    R = Renderer(720, 1280)
    a = sys.argv[1:]
    if a and a[0] == '--stills':
        stills(R, a[1:])
    else:
        for vid in a:
            if os.path.exists(os.path.join(OUT, vid, vid + '.video.json')): print('skip', vid); continue
            rec = film.render_video(R, V[vid], fns(vid), NARR, os.path.join(OUT, vid), log=lambda s: print(s, flush=True))
