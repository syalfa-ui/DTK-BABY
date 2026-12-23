"""Shot templates for the Bumiliy education videos (DTK-BABY Education Center).
Each template is fn(c, p) -> dict(items, cam, env, post); c carries t (s in shot), u (0..1), dur and the renderer R.
All visuals are procedural 3D made for this module (no photos, no third-party footage).
Skin/sclera yellow tints are illustrative only and are labelled as such where they appear."""
import math, numpy as np
from geo import *
from lib3d import *
from glr import Camera
import overlay as ov
import scenes as S_

W, H = 720, 1280
sm, smoo, lerp = S_.sm, S_.smoo, S_.lerp
TV36 = math.tan(math.radians(36) / 2)


# ------------------------------------------------------------------ helpers
def axis_rot(d, up=(0, 1, 0)):
    z = np.asarray(d, np.float32); z = z / np.linalg.norm(z)
    x = np.cross(np.asarray(up, np.float32), z); x = x / np.linalg.norm(x); y = np.cross(z, x)
    M = np.eye(4, dtype=np.float32); M[:3, 0] = x; M[:3, 1] = y; M[:3, 2] = z; return M


def P(M, p):
    return (np.asarray(M, np.float32) @ np.array([p[0], p[1], p[2], 1.0], np.float32))[:3]


def cam_fit(c, center, w, h, a0=0.0, a1=0.0, el0=0.15, el1=None, push=(1.06, 0.95), vfov=36, ap=0.0016, drift=0.012, dy=0.0):
    """Camera that frames a w x h subject (metres) between the top text card and the subtitle zone."""
    u = c.u; e = smoo(u)
    tv = math.tan(math.radians(vfov) / 2); th = tv * W / H
    d = max(w * 1.1 / (2 * th), h * 1.1 / (0.58 * 2 * tv))
    d *= push[0] + (push[1] - push[0]) * e
    el1 = el0 if el1 is None else el1
    a = a0 + (a1 - a0) * e; el = el0 + (el1 - el0) * e
    tgt = np.asarray(center, np.float32) + np.array([0, 0.12 * tv * d + dy, 0], np.float32)
    dirv = np.array([math.sin(a) * math.cos(el), math.sin(el), math.cos(a) * math.cos(el)], np.float32)
    pos = tgt + dirv * d + drift * np.array([math.sin(c.T * 0.7), 0.6 * math.sin(c.T * 0.53 + 1.0), 0], np.float32)
    return Camera(pos, tgt, fov=vfov, aperture=ap)


class Lab:
    """A leader-line label. anchor: world point; off: pixel offset of the pill from the projected anchor; at: fraction of the shot."""
    def __init__(self, text, anchor, off=(0, -120), at=0.2, color="#542137", size=24, line=True):
        self.text, self.anchor, self.off, self.at, self.color, self.size, self.line = text, np.asarray(anchor, np.float32), off, at, color, size, line


def labels_post(labs, extra=None):
    def post(fr, cam, c):
        for L in labs:
            a = cam.project(L.anchor, W, H)
            if a is None: continue
            k = (c.t - L.at * c.dur) / 0.45
            if k <= 0: continue
            w = ov.font(L.size, 850).getlength(L.text) + 44
            lx = min(max(a[0] + L.off[0], w / 2 + 14), W - w / 2 - 14); ly = min(max(a[1] + L.off[1], 330), H - 210)
            if L.line:
                ov.leader_label(fr, L.text, a, (lx, ly), t=k, size=L.size, color=L.color)
            else:
                ov.pill_at(fr, L.text, lx, ly, a=k, size=L.size, bg=L.color)
        if extra: extra(fr, cam, c)
        return fr
    return post


def note_post(text, y=H - 236):
    def f(fr, cam, c):
        ov.pill_at(fr, text, W / 2, y, a=(c.t - 0.3) / 0.5, size=19, bg="#7A5A6A")
    return f


def pop(u, start, dur=0.14):
    s = sm((u - start) / dur)
    return s * (1 + 0.12 * math.sin(math.pi * s))


def badge(R, name, pos, r=0.2, s=1.0, spin=0.0, col="#F4C6D6", fg="#542137", bg="#FFFFFF", ring="#D94F83"):
    if s <= 0.01: return []
    M = chain(T(*pos), Ry(spin), S(s))
    out = [item(prop("disc_badge"), chain(M, Rx(np.pi / 2), S(r, 0.35, r)), color=col, rough=0.35, spec=0.4)]
    out.append(item(prop("card"), chain(M, T(0, 0, 0.026), S(2 * r)), tex=S_.icon_tex(R, name, fg=fg, bg=bg, ring=ring), color="#FFFFFF", rough=0.5, alpha=0.99, no_shadow=True))
    return out


def stamp(R, kind, pos, r, s):
    if kind == "x":
        return badge(R, "x", pos, r, s, col="#C8384A", fg="#FFFFFF", bg="#E04F5F", ring="#FFFFFF")
    return badge(R, "check", pos, r, s, col="#2F8A57", fg="#FFFFFF", bg="#3FA66B", ring="#FFFFFF")


def bokeh(t, n=14, seed=3, z=(-3.2, -1.6), spread=(2.2, 2.6), y0=0.4, col=(1.0, 0.75, 0.85), amt=0.5):
    rng = np.random.default_rng(seed); out = []
    for k in range(n):
        x = rng.uniform(-spread[0], spread[0]); y = y0 + rng.uniform(0, spread[1]); zz = rng.uniform(*z); r = rng.uniform(0.04, 0.11)
        y += 0.06 * math.sin(t * 0.5 + k)
        e = amt * rng.uniform(0.5, 1.0)
        out.append(item(prop("small_sphere"), chain(T(x, y, zz), S(r)), color="#FFFFFF", unlit=True, emissive=(col[0] * e, col[1] * e, col[2] * e), alpha=0.55, additive=True, no_shadow=True))
    return out


def studio_floor(col="#F3DCE5"):
    return [item(prop("floor"), T(0, 0, 0), color=col, rough=0.8, spec=0.08)]


ENV_SOFT = dict(bg_top="#FBEFF4", bg_bottom="#EED3DE", bg_glow=(0.10, 0.06, 0.08), shadow=True, shadow_center=(0, 0.6, 0), shadow_radius=1.8, bloom=0.14)
ENV_LAV = dict(bg_top="#F1ECFA", bg_bottom="#DCD3EF", bg_glow=(0.07, 0.06, 0.10), shadow=True, shadow_center=(0, 0.6, 0), shadow_radius=1.8, bloom=0.14)


def env_room(**kw):
    e = S_.env_room(); e.update(kw); return e


# ------------------------------------------------------------------ characters
_BABIES = {}


def baby_of(wrap):
    if wrap not in _BABIES: _BABIES[wrap] = Baby(wrap)
    return _BABIES[wrap]


def mom_baby_items(t, M=np.eye(4), yellow=0.0, awake=False, talk=0.0, sway=True, look_baby=True, wrap="#F8DCE7"):
    mom = S_.cast()[0]; baby = baby_of(wrap)
    sw = 0.022 * math.sin(t * 1.2) if sway else 0.0
    MM = chain(np.asarray(M, np.float32), Ry(sw))
    bM = chain(MM, T(0.05, 0.685, 0.2), axis_rot((0.8, 0.25, 0.45)), S(0.6))
    head = P(bM, (0, 0.03, 0.23))
    look = head if look_baby else None
    out = mom.pose(MM, seated=True, t=t, arms="cradle", look=look, talk=talk)
    out += baby.pose(bM, t=t, awake=awake, skin_yellow=yellow, sclera_yellow=yellow * 0.8, wiggle=0.6)
    return out, head


def bassinet_items(R, pos, t, yel=0.0, awake=False, rot=0.0, wrap="#F8DCE7", scale=0.85, mask=False):
    baby = baby_of(wrap)
    M = chain(T(*pos), Ry(rot))
    it = [item(prop("bassinet"), chain(M, T(0, 0.62, 0)), emissive=(0.06, 0.055, 0.06)),
          item(prop("mattress"), chain(M, T(0, 0.67, 0)), color="#FFFFFF", rough=0.9, emissive=(0.05, 0.05, 0.05))]
    bM = chain(M, T(0, 0.775, -0.04), S(scale))
    it += baby.pose(bM, t=t, awake=awake, skin_yellow=yel, sclera_yellow=yel * 0.85)
    head = P(bM, (0, 0.03, 0.23)); eye = P(bM, (0.035, 0.07, 0.32)); cheek = P(bM, (-0.05, 0.02, 0.31))
    if mask:
        it.append(item(get("eye_mask", lambda: rounded_box(0.13, 0.04, 0.03, 0.012, 24)), chain(bM, T(0, 0.068, 0.305)), color="#3A3F6B", rough=0.7))
    return it, dict(head=head, eye=eye, cheek=cheek)


def person(kind):
    mom, nurse, doc, baby = S_.cast()
    return dict(mom=mom, nurse=nurse, doctor=doc, researcher=S_.RES)[kind]


# ------------------------------------------------------------------ templates
def T_mom_baby(c, p):
    t, u = c.t, c.u; room = p.get("room", "home")
    it = S_.room(room, t) + S_.room_posters(c.R, room) + [item(prop("chair"), T(0, 0, 0), color="#B9A7D6", rough=0.7)]
    if room == "home":
        it.append(item(prop("sofa"), chain(T(1.55, 0, -1.15), Ry(-0.5))))
    mb, head = mom_baby_items(t, yellow=p.get("yellow", 0.0), awake=p.get("awake", False), talk=S_.talk_amt(t) if p.get("talk") else 0.0)
    it += mb
    labs = []
    if p.get("badge"):
        name, text = p["badge"]; bp = np.array((0.36, 1.36, 0.45), np.float32)
        it += badge(c.R, name, bp, r=0.11, s=pop(u, 0.25), spin=0.15 * math.sin(t))
        labs.append(Lab(text, bp - np.array([0, 0.13, 0]), off=(-40, 70), at=0.3, line=False))
    kind = p.get("cam", "push")
    if kind == "close":
        mid = (head + np.array([0, 1.15, 0.05], np.float32)) / 2
        cam = cam_fit(c, mid, 0.6, 0.72, 0.45, 0.25, 0.2, 0.16, push=(1.08, 0.95), ap=0.0024)
    elif kind == "orbit":
        cam = cam_fit(c, (0.0, 0.95, 0.12), 0.9, 1.05, -0.45, 0.35, 0.12, 0.2, push=(1.0, 0.97))
    else:
        cam = cam_fit(c, (0.0, 0.95, 0.12), 0.9, 1.05, 0.35, 0.15, 0.18, 0.12, push=(1.12, 0.92))
    return dict(items=it, cam=cam, env=env_room(), post=labels_post(labs))


def T_bassinet(c, p):
    t, u = c.t, c.u
    y = p.get("yellow", 0.0); y0, y1 = (y, y) if not isinstance(y, (tuple, list)) else y
    yel = y0 + (y1 - y0) * sm(u * 1.3)
    it = S_.room("nursery", t) + S_.room_posters(c.R, "nursery")
    b, an = bassinet_items(c.R, (0, 0, 0), t, yel, awake=p.get("awake", False), wrap=p.get("wrap", "#F8DCE7"), scale=p.get("scale", 0.85))
    it += b
    w, h, cen = 0.75, 0.62, (0, 0.82, 0.05)
    if p.get("person"):
        pk = p["person"]; pM = chain(T(-0.62, 0, -0.12), Ry(0.45))
        it += person(pk).pose(pM, t=t, arms=p.get("arms", "side"), look=an["head"], talk=S_.talk_amt(t) if p.get("talk") else 0.0)
        w, h, cen = 1.35, 1.65, (-0.2, 0.85, 0.0)
    labs = []
    for txt, which, off in p.get("labels", []):
        labs.append(Lab(txt, an[which], off=off, at=0.3 + 0.15 * len(labs)))
    if p.get("particles"):
        sph = prop("small_sphere")
        for j in range(16):
            a = j * 0.39 + t * 0.6; r = 0.32 + 0.05 * math.sin(j * 1.7 + t)
            q = an["head"] + np.array([r * math.cos(a), 0.12 + 0.12 * math.sin(a * 1.3 + j), r * math.sin(a) * 0.6], np.float32)
            k = sm(u * 2 - j / 16)
            it.append(item(sph, chain(T(*q), S(0.018 * k + 0.001)), color="#F6C23A", rough=0.3, emissive=(0.9, 0.6, 0.1)))
    if p.get("tcb"):
        k = sm((u - 0.1) / 0.45); tip = an["head"] + np.array([0.0, 0.09, 0.05], np.float32)
        dpos = tip + np.array([0.18, 0.32, 0.12], np.float32) * (1 - k)
        it.append(item(prop("tcb"), chain(T(*dpos), Rz(0.35 * (1 - k) + 0.1), Rx(-0.5), S(1.4), T(0, 0.02, 0)), color="#F4F7FB", rough=0.35, spec=0.6))
        if u > 0.55:
            ph = ((u - 0.55) * 3) % 1.0
            it.append(item(prop("torus"), chain(T(*tip), Rx(-0.5), S(0.03 + 0.12 * ph)), color="#7FD3E6", unlit=True, emissive=(0.5 * (1 - ph), 1.6 * (1 - ph), 1.9 * (1 - ph)), alpha=0.8, additive=True, no_shadow=True))
    kind = p.get("cam", "push")
    if kind == "close":
        cam = cam_fit(c, an["head"] + np.array([0, 0.0, 0.0]), 0.34, 0.34, 0.25, -0.1, 0.62, 0.55, push=(1.1, 0.95), ap=0.0028)
    elif kind == "orbit":
        cam = cam_fit(c, cen, w, h, -0.55, 0.45, 0.45, 0.4, push=(1.0, 0.95))
    else:
        cam = cam_fit(c, cen, w, h, 0.4, 0.1, 0.5, 0.42, push=(1.12, 0.92))
    extra = note_post(p["note"]) if p.get("note") else None
    return dict(items=it, cam=cam, env=env_room(), post=labels_post(labs, extra))


def T_bassinets3(c, p):
    t, u = c.t, c.u
    it = S_.room("nursery", t, extra=False) + [item(prop("plant"), T(1.9, 0, -1.4))]
    specs = [((-0.75, 0, 0), "#CFE3F7", 0.85), ((0, 0, 0), "#F8DCE7", 0.72), ((0.75, 0, 0), "#FBE7C6", 0.9)]
    for pos, wrap, scl in specs:
        b, _ = bassinet_items(c.R, pos, t + pos[0], 0.0, awake=pos[0] == 0, wrap=wrap, scale=scl); it += b
    cam = cam_fit(c, (0, 0.8, 0), 0.9, 0.6, 0.55, -0.55, 0.42, 0.36, push=(1.6, 1.25))
    return dict(items=it, cam=cam, env=env_room(), post=None)


def T_consult(c, p):
    t, u = c.t, c.u; room = p.get("room", "consult")
    it = S_.room(room, t) + S_.room_posters(c.R, room)
    momM = chain(T(-0.42, 0, 0.12), Ry(0.5))
    it.append(item(prop("chair"), momM, color="#B9A7D6", rough=0.7))
    staff = person(p.get("staff", "doctor"))
    sM = chain(T(0.45, 0, -0.05), Ry(-0.55))
    shead = P(sM, (0, 1.5, 0))
    talker = p.get("talk", "staff")
    if p.get("baby", True):
        mb, bhead = mom_baby_items(t, momM, talk=S_.talk_amt(t) if talker == "mom" else 0.0, look_baby=(talker != "mom"))
        it += mb
    else:
        it += S_.cast()[0].pose(momM, seated=True, t=t, arms="side", look=shead, talk=S_.talk_amt(t) if talker == "mom" else 0.0)
    mhead = P(momM, (0, 1.12, 0))
    it += staff.pose(sM, t=t, arms=p.get("arms", "gesture"), talk=S_.talk_amt(t) if talker == "staff" else 0.0, look=mhead)
    labs = []
    if p.get("card"):
        k = pop(u, 0.15, 0.2); cp = np.array([0.0, 1.22, 0.42], np.float32)
        if k > 0.01:
            tex = S_.report_tex(c.R, None) if p["card"] == "report" else (S_.kia_book_tex(c.R) if p["card"] == "kia" else S_.calendar_tex(c.R, 8))
            it += S_.card3d(c.R, tex, chain(T(*cp), Ry(0.12 * math.sin(t * 0.8)), Rx(-0.12), S(k)), 0.28, 0.4, glow=0.25)
    if p.get("badge"):
        name, text = p["badge"]; bp = np.array([0.0, 1.62, 0.25], np.float32)
        it += badge(c.R, name, bp, r=0.12, s=pop(u, 0.3), spin=0.2 * math.sin(t))
        labs.append(Lab(text, bp - np.array([0, 0.14, 0]), off=(0, 40), at=0.35, line=False))
    kind = p.get("cam", "two")
    if kind == "staff":
        cam = cam_fit(c, shead + np.array([0, -0.25, 0]), 0.5, 0.75, -0.75, -0.55, 0.06, 0.06, push=(1.08, 0.95), ap=0.0025)
    elif kind == "mom":
        cam = cam_fit(c, mhead + np.array([0, -0.3, 0.05]), 0.55, 0.8, 0.75, 0.55, 0.12, 0.1, push=(1.08, 0.95), ap=0.0025)
    else:
        cam = cam_fit(c, (0.0, 0.85, 0.05), 1.35, 1.55, -0.2, 0.2, 0.1, 0.12, push=(1.05, 0.95))
    return dict(items=it, cam=cam, env=env_room(), post=labels_post(labs))


def T_team(c, p):
    t, u = c.t, c.u
    it = S_.room("clinic", t) + S_.room_posters(c.R, "clinic")
    it.append(item(prop("chair"), T(0, 0, 0.1), color="#B9A7D6", rough=0.7))
    mb, bhead = mom_baby_items(t, T(0, 0, 0.1))
    it += mb
    mhead = np.array([0, 1.12, 0.1], np.float32)
    for kind, pos, rot in (("doctor", (-0.62, 0, -0.28), 0.65), ("nurse", (0.62, 0, -0.28), -0.65), ("researcher", (0.0, 0, -0.78), 0.0)):
        it += person(kind).pose(chain(T(*pos), Ry(rot)), t=t + pos[0], arms="side" if kind == "researcher" else "gesture",
                                talk=S_.talk_amt(t + 1.3 * pos[0]) * 0.6, look=mhead)
    labs = []
    if p.get("badge"):
        name, text = p["badge"]; bp = np.array([0.0, 1.9, -0.3], np.float32)
        it += badge(c.R, name, bp, r=0.13, s=pop(u, 0.3), spin=0.2 * math.sin(t))
    cam = cam_fit(c, (0, 0.9, -0.2), 1.6, 1.75, p.get("a0", -0.45), p.get("a1", 0.4), 0.14, 0.2, push=(1.0, 0.94))
    return dict(items=it, cam=cam, env=env_room(), post=labels_post(labs))


def T_badges(c, p):
    t, u = c.t, c.u; icons = p["icons"]; n = len(icons)
    cols = p.get("cols", 2 if n >= 4 else 1); rows = int(math.ceil(n / cols))
    r = p.get("r", 0.2 if cols == 2 else 0.22); gx, gy = 0.78, 0.66
    it = bokeh(t, seed=n) + studio_floor(p.get("floor", "#F3DCE5"))
    labs = []; top = 1.0 + (rows - 1) * gy / 2 + 0.3
    for k, (name, text) in enumerate(icons):
        rr, cc = divmod(k, cols)
        ncol = min(cols, n - rr * cols)
        x = (cc - (ncol - 1) / 2) * gx; y = top - rr * gy; z = 0.06 * math.sin(k * 1.7)
        s = pop(u, 0.06 + 0.62 * k / max(1, n))
        pos = np.array([x, y + 0.03 * math.sin(t * 1.6 + k), z], np.float32)
        it += badge(c.R, name, pos, r=r, s=s, spin=0.25 * math.sin(t * 0.9 + k), col=p.get("col", "#F4C6D6"))
        labs.append(Lab(text, pos - np.array([0, r + 0.02, 0]), off=(0, 26), at=0.06 + 0.62 * k / max(1, n) + 0.05, line=False, size=22))
    hh = rows * gy; ww = cols * gx
    cam = cam_fit(c, (0, top - (rows - 1) * gy / 2 - 0.08, 0), ww, hh + 0.3, -0.18, 0.18, 0.06, 0.1, push=(1.05, 0.95), ap=0.001)
    env = dict(ENV_LAV if p.get("lav") else ENV_SOFT); env["shadow_center"] = (0, 0.5, 0)
    return dict(items=it, cam=cam, env=env, post=labels_post(labs))


def T_myth(c, p):
    t, u = c.t, c.u
    it = bokeh(t, seed=9) + studio_floor()
    xs = p["xs"]; ok = p["ok"]; n = len(xs) + 1
    labs = []; gy = 0.7; top = 1.0 + (n - 1) * gy / 2 + 0.3
    for k, (name, text) in enumerate(xs):
        pos = np.array([-0.1, top - k * gy, 0], np.float32)
        it += badge(c.R, name, pos, r=0.22, s=pop(u, 0.05 + 0.18 * k), spin=0.15 * math.sin(t + k))
        it += stamp(c.R, "x", pos + np.array([0.2, 0.15, 0.08], np.float32), 0.1, pop(u, 0.2 + 0.18 * k, 0.1))
        labs.append(Lab(text, pos - np.array([0, 0.24, 0]), off=(0, 24), at=0.12 + 0.18 * k, line=False, size=22))
    pos = np.array([0.1, top - len(xs) * gy, 0.05], np.float32); k0 = 0.2 + 0.18 * len(xs)
    it += badge(c.R, ok[0], pos, r=0.24, s=pop(u, k0), spin=0.15 * math.sin(t), col="#BFE6CC", ring="#3FA66B")
    it += stamp(c.R, "check", pos + np.array([0.22, 0.16, 0.08], np.float32), 0.1, pop(u, k0 + 0.12, 0.1))
    labs.append(Lab(ok[1], pos - np.array([0, 0.26, 0]), off=(0, 24), at=k0 + 0.06, line=False, size=22, color="#2F6B47"))
    cam = cam_fit(c, (0, top - (n - 1) * gy / 2 - 0.08, 0), 1.0, n * gy + 0.3, 0.2, -0.15, 0.06, 0.08, push=(1.05, 0.95), ap=0.001)
    return dict(items=it, cam=cam, env=dict(ENV_SOFT), post=labels_post(labs))


def T_timeline(c, p):
    t, u = c.t, c.u
    ys = lambda h: 1.72 - 1.44 * h / 72.0
    bar = get("vt_bar", lambda: rounded_box(0.09, 1.5, 0.09, 0.04, 48))
    zone = get("vt_zone", lambda: rounded_box(0.16, 1.0, 0.13, 0.06, 48))
    tick = get("vt_tick", lambda: rounded_box(0.22, 0.03, 0.05, 0.012, 24))
    it = bokeh(t, seed=5) + studio_floor()
    it.append(item(get("vt_panel", lambda: rounded_box(1.3, 1.95, 0.05, 0.08, 64)), T(0, 1.0, -0.12), color="#FFFFFF", rough=0.6, spec=0.1))
    it.append(item(bar, T(0, 1.0, 0), color="#F2D3DF", rough=0.5))
    a, b = p.get("zone", (0, 24))
    glow = 0.25 + 0.15 * math.sin(t * 3.0)
    it.append(item(zone, chain(T(0, (ys(a) + ys(b)) / 2, 0), S(1, abs(ys(a) - ys(b)), 1)), color="#D94F83", rough=0.4, emissive=(glow, glow * 0.18, glow * 0.4)))
    labs = []
    for hrs, txt in ((0, "Lahir"), (24, "24 jam"), (48, "48 jam"), (72, "72 jam")):
        it.append(item(tick, T(0, ys(hrs), 0), color="#542137", rough=0.5))
        labs.append(Lab(txt, (0.14, ys(hrs), 0), off=(120, 0), at=0.05, line=False, size=22))
    mk = p.get("marker", 20) * sm(u * 1.4)
    it += badge(c.R, "clock", (0.0, ys(mk), 0.12), r=0.1, s=pop(u, 0.02), col="#F6D27A", ring="#E0A100")
    if p.get("zone_label"):
        labs.append(Lab(p["zone_label"], (-0.08, (ys(a) + ys(b)) / 2, 0.05), off=(-170, 10), at=0.45, color="#B23A68", size=21))
    cam = cam_fit(c, (0, 1.0, 0), 1.35, 1.7, -0.25, 0.22, 0.05, 0.1, push=(1.04, 0.96), ap=0.001)
    return dict(items=it, cam=cam, env=dict(ENV_SOFT), post=labels_post(labs))


def T_desk(c, p):
    t, u = c.t, c.u
    it = S_.room("home", t, window=False, extra=False)
    top = get("desk2", lambda: rounded_box(1.05, 0.05, 1.3, 0.03, 64))
    it.append(item(top, T(0, 0.72, 0), color="#E7CFC0", rough=0.6, spec=0.15))
    for x in (-0.45, 0.45):
        for z in (-0.55, 0.55):
            it.append(item(get("desk_leg", lambda: cylinder(0.025, 0.7, 12)), T(x, 0.35, z), color="#C9A891"))
    slots = [(-0.24, -0.28), (0.25, -0.3), (-0.23, 0.27), (0.24, 0.28)]
    labs = []
    for k, (obj, text) in enumerate(p["objs"]):
        x, z = slots[k]; s = sm((u * (len(p["objs"]) + 1.2) - k * 0.85) / 0.7)
        if s < 0.01: continue
        y = 0.75 + (1 - s) * 0.3; rot = 0.15 * (k % 2 * 2 - 1)
        M = chain(T(x, y, z), Ry(rot), Rx(-np.pi / 2))
        if obj == "kia": it += S_.card3d(c.R, S_.kia_book_tex(c.R), M, 0.3, 0.41)
        elif obj == "notes": it += S_.card3d(c.R, S_.calendar_tex(c.R, filled=int(6 + 8 * u)), M, 0.38, 0.38)
        elif obj == "report": it += S_.card3d(c.R, S_.report_tex(c.R, None), M, 0.29, 0.43)
        elif obj == "phone": it += S_.phone(c.R, chain(T(x, y + 0.005, z), Ry(rot), Rx(-np.pi / 2), S(2.4)), "notes")
        elif obj == "calendar": it += S_.card3d(c.R, S_.calendar_tex(c.R, filled=10), M, 0.36, 0.36)
        if text: labs.append(Lab(text, (x, 0.78, z + 0.12), off=(0, 60 if z > 0 else -80), at=k * 0.85 / (len(p["objs"]) + 1.2) + 0.12, line=False, size=21))
    cam = cam_fit(c, (0, 0.76, 0.0), 1.0, 1.15, 0.0, 0.12, 0.9, 1.15, push=(1.05, 0.93), ap=0.0012)
    return dict(items=it, cam=cam, env=env_room(shadow_center=(0, 0.75, 0), shadow_radius=1.2), post=labels_post(labs))


def T_feeding(c, p):
    t, u = c.t, c.u
    tools = p["tools"]; n = len(tools)
    rot = 0.35 * math.sin(t * 0.25) + 0.25 * u
    it = bokeh(t, seed=12) + studio_floor("#EFE0EA")
    tab = get("round_table", lambda: cylinder(0.62, 0.06, 64))
    it.append(item(tab, T(0, 0.55, 0), color="#FFFFFF", rough=0.55, spec=0.2))
    it.append(item(get("round_leg", lambda: cylinder(0.06, 0.55, 16)), T(0, 0.27, 0), color="#E5C9D8"))
    labs = []
    scale = dict(bottle=1.6, bottle_special=1.6, cup=2.6, spoon=2.6, syringe=2.6)
    col = dict(cup="#BFE0D4", spoon="#D6C9F2", syringe="#FFFFFF")
    for k, (name, text) in enumerate(tools):
        a = rot + 2 * np.pi * k / n; r = 0.36 if n > 2 else 0.25
        x, z = r * math.sin(a), r * math.cos(a)
        s = pop(u, 0.05 + 0.6 * k / n)
        if s < 0.01: continue
        base = chain(T(x, 0.58, z), Ry(a))
        if name == "spoon": M = chain(base, T(0, 0.02, 0), S(scale[name] * s))
        elif name == "syringe": M = chain(base, T(0, 0.05, 0), Ry(0.8), S(scale[name] * s))
        else: M = chain(base, S(scale[name] * s))
        it.append(item(prop(name), M, color=col.get(name, "#FFFFFF"), rough=0.35, spec=0.5))
        hgt = dict(bottle=0.42, bottle_special=0.42).get(name, 0.12)
        labs.append(Lab(text, (x, 0.58 + hgt + 0.03, z), off=(0, -60 - 26 * (k % 2)), at=0.08 + 0.6 * k / n, size=21))
    cam = cam_fit(c, (0, 0.72, 0), 1.0, 0.9, -0.1, 0.12, 0.42, 0.34, push=(1.06, 0.95), ap=0.0014)
    return dict(items=it, cam=cam, env=dict(ENV_SOFT, shadow_center=(0, 0.6, 0), shadow_radius=1.0), post=labels_post(labs))


def T_phone(c, p):
    t, u = c.t, c.u
    it = bokeh(t, seed=4, col=(0.8, 0.75, 1.0)) + studio_floor("#ECE4F6")
    mode = p.get("mode", "camera")
    if mode == "flash":
        mode = "flash_off" if u < 0.5 else "flash_on"
    fl = 1.0 if (p.get("mode") == "flash" and u >= 0.5) else 0.0
    ph = chain(T(0, 1.0 + 0.03 * math.sin(t * 1.2), 0), Ry(0.35 * math.sin(t * 0.5) + p.get("yaw", 0.0)), Rx(-0.08), S(3.2))
    it += S_.phone(c.R, ph, mode, flash=fl)
    labs = []
    if p.get("cards"):
        for k, lit in enumerate((False, True)):
            s = pop(u, 0.15 + 0.35 * k)
            if s < 0.01: continue
            x = -0.42 if k == 0 else 0.42
            M = chain(T(x, 1.05, -0.25), Ry(0.35 if k == 0 else -0.35), S(s))
            it += S_.card3d(c.R, S_.photo_card_tex(c.R, lit), M, 0.34, 0.36, glow=0.2)
    for k, (name, text, side) in enumerate(p.get("badges", [])):
        pos = np.array([0.33 * side, 1.42 - 0.42 * k, 0.25], np.float32)
        it += badge(c.R, name, pos, r=0.1, s=pop(u, 0.3 + 0.2 * k))
        labs.append(Lab(text, pos - np.array([0, 0.11, 0]), off=(0, 24), at=0.35 + 0.2 * k, line=False, size=21))
    for kind, side, at in p.get("stamps", []):
        it += stamp(c.R, kind, (0.2 * side, 1.38, 0.3), 0.09, pop(u, at, 0.1))
    w = 1.25 if p.get("cards") else 0.8
    cam = cam_fit(c, (0, 1.0, 0), w, 0.95, -0.12, 0.12, 0.05, 0.08, push=(1.06, 0.94), ap=0.0015)
    extra = note_post(p["note"]) if p.get("note") else None
    return dict(items=it, cam=cam, env=dict(ENV_LAV), post=labels_post(labs, extra))


def T_card(c, p):
    """A floating card (swatch / chart / report) with optional phone beside it."""
    t, u = c.t, c.u; kind = p["kind"]
    it = bokeh(t, seed=6, col=(0.8, 0.75, 1.0)) + studio_floor("#ECE4F6")
    if kind == "swatch":
        tex = S_.swatch_tex(c.R, u > 0.5); wh = (0.55, 0.55)
    elif kind == "chart":
        tex = S_.chart_tex(c.R, 0.25 + 0.75 * sm(u * 1.2)); wh = (0.62, 0.5)
    else:
        rows = p.get("rows", [None]); k = min(len(rows) - 1, int(u * len(rows))); tex = S_.report_tex(c.R, rows[k]); wh = (0.5, 0.74)
    M = chain(T(0, 1.05 + 0.025 * math.sin(t), 0), Ry(0.22 * math.sin(t * 0.4) - 0.1), Rx(-0.05))
    it += S_.card3d(c.R, tex, M, wh[0], wh[1], glow=0.3)
    if kind == "swatch":
        y = 1.05 + wh[1] / 2 - wh[1] * ((u * 1.6) % 1.0)
        it.append(item(prop("card"), chain(M, T(0, y - 1.05, 0.02), S(wh[0] * 1.05, 0.014, 1)), color="#9EC3FF", unlit=True, emissive=(0.8, 1.4, 3.0), alpha=0.9, additive=True))
    if p.get("phone"):
        it += S_.phone(c.R, chain(T(0.38, 0.78, 0.25), Ry(-0.4), S(2.2)), p["phone"])
    labs = [Lab(txt, (0, 1.05 - wh[1] / 2 - 0.04, 0.02), off=(0, 34 + 46 * k), at=0.25 + 0.25 * k, line=False, size=21, color=colr)
            for k, (txt, colr) in enumerate(p.get("labels", []))]
    cam = cam_fit(c, (0, 1.0, 0), max(0.85, wh[0] + 0.3), wh[1] + 0.35, -0.15, 0.15, 0.05, 0.08, push=(1.06, 0.95), ap=0.0012)
    return dict(items=it, cam=cam, env=dict(ENV_LAV), post=labels_post(labs))


def T_report_scene(c, p):
    """Report card in the foreground, consultation softly out of focus behind."""
    t, u = c.t, c.u
    it = S_.room("consult", t) + S_.room_posters(c.R, "consult")
    momM = chain(T(-0.42, 0, -0.6), Ry(0.5))
    it.append(item(prop("chair"), momM, color="#B9A7D6", rough=0.7))
    mb, _ = mom_baby_items(t, momM); it += mb
    it += person(p.get("staff", "doctor")).pose(chain(T(0.45, 0, -0.75), Ry(-0.55)), t=t, arms="gesture", talk=S_.talk_amt(t), look=P(momM, (0, 1.12, 0)))
    rows = p.get("rows", [None]); k = min(len(rows) - 1, int(u * len(rows)))
    s = pop(u, 0.05, 0.2)
    if s > 0.01:
        M = chain(T(0.0, 1.0, 0.75), Ry(0.18 * math.sin(t * 0.5) - 0.12), S(s))
        it += S_.card3d(c.R, S_.report_tex(c.R, rows[k]), M, 0.34, 0.5, glow=0.3)
    cam = cam_fit(c, (0, 1.0, 0.75), 0.6, 0.62, -0.1, 0.12, 0.06, 0.08, push=(1.05, 0.96), ap=0.006)
    return dict(items=it, cam=cam, env=env_room(), post=None)


def T_photolamp(c, p):
    t, u = c.t, c.u
    it = S_.room("nursery", t) + S_.room_posters(c.R, "nursery")
    it.append(item(prop("photolamp"), T(0.0, 0, -0.62)))
    glow = 0.85 + 0.15 * math.sin(t * 2)
    it.append(item(prop("card"), chain(T(0.0, 1.415, 0.0), Rx(np.pi / 2), S(0.44, 0.3, 1)), color="#9EC3FF", unlit=True, emissive=(0.9 * glow, 1.4 * glow, 4.0 * glow)))
    it.append(item(get("lightcone", lambda: lathe([(0.05, 0.0), (0.42, -0.62)], 32)), T(0, 1.4, 0), color="#9EC3FF", unlit=True, emissive=(0.03 * glow, 0.05 * glow, 0.16 * glow), alpha=0.3, additive=True, no_shadow=True))
    b, an = bassinet_items(c.R, (0, 0, 0), t, 0.18, awake=False, wrap="#F3CDB8", mask=True); it += b
    labs = [Lab("Pelindung mata", an["eye"], off=(150, -60), at=0.4, size=21)] if p.get("mask_label") else []
    w, h, cen = 0.8, 1.45, (0, 0.82, 0.0)
    if p.get("person"):
        pk = p["person"]; pM = chain(T(0.66, 0, 0.05), Ry(-0.85))
        it += person(pk).pose(pM, t=t, arms=p.get("arms", "side"), look=an["head"], talk=S_.talk_amt(t) * 0.5 if pk != "mom" else 0.0)
        w, h, cen = 1.4, 1.6, (0.25, 0.82, 0.0)
    env = env_room(bloom=0.22, bloom_thresh=1.2)
    cam = cam_fit(c, cen, w, h, p.get("a0", -0.5), p.get("a1", 0.25), 0.25, 0.32, push=(1.05, 0.94))
    return dict(items=it, cam=cam, env=env, post=labels_post(labs))


def T_molecule(c, p):
    t, u = c.t, c.u
    it, an = S_.molecule(t, u, "absorb")
    it = [dict(x, M=chain(T(0, 1.0, 0), x["M"])) for x in it] + bokeh(t, seed=2, col=(0.6, 0.75, 1.2))
    labs = [Lab("Bilirubin", (0.6, 1.2, 0), off=(40, -150), at=0.15), Lab("Cahaya biru", (-0.3, 2.0, 0.3), off=(-60, 40), at=0.35, color="#3F5DB8")]
    cam = cam_fit(c, (0, 1.15, 0), 1.7, 1.3, -0.35, 0.3, 0.12, 0.18, push=(1.05, 0.94), ap=0.0012)
    env = S_.env_studio(top="#20254A", bottom="#0F1226", glow=(0.08, 0.12, 0.3))
    return dict(items=it, cam=cam, env=env, post=labels_post(labs))


def T_micro(c, p):
    t, u = c.t, c.u; kind = p["kind"]
    if kind == "vessel":
        it, an = vessel_items(t, u, p.get("stage", "break"))
        z = -2.2 + 0.7 * smoo(u)
        cam = Camera((0.08 + 0.05 * math.sin(t * 0.6), 0.12, z), (0.03, 0.0, 0.7), fov=52, aperture=0.0035)
        env = S_.env_studio(top="#4A0E1E", bottom="#1E0610", fog_col="#2A0610", fog_near=0.6, fog_far=7.0, fog_amt=0.85, bloom=0.4)
        labs = [Lab("Bilirubin", an["particle"], off=(110, -120), at=0.45)] if "particle" in an else []
    elif kind == "liver":
        it, an = S_.liver_scene(t, u, p.get("mode", "arrive"))
        it = [dict(x, M=chain(T(0, 1.0, 0), x["M"])) for x in it] + bokeh(t, seed=8, col=(1.0, 0.6, 0.7))
        cam = cam_fit(c, (0, 1.02, 0), 1.45, 0.9, -0.3, 0.25, 0.15, 0.22, push=(1.08, 0.94), ap=0.0012)
        env = S_.env_studio()
        labs = [Lab("Hati", an["liver"] + np.array([0, 1.0, 0]), off=(-90, -150), at=0.2), Lab("Kantong empedu", an["gall"] + np.array([0, 1.0, 0]), off=(120, 150), at=0.45, color="#5C7A2A")]
    elif kind == "cells":
        it, an = S_.cells_scene(t, u)
        it = [dict(x, M=chain(T(0, 0.6, 0), x["M"])) for x in it]
        cam = cam_fit(c, (0, 0.72, 0), 1.6, 1.0, -0.5, 0.35, 0.75, 0.62, push=(1.05, 0.9), ap=0.0016)
        env = S_.env_studio(top="#3A1A2E", bottom="#1A0C16", glow=(0.25, 0.1, 0.15))
        labs = [Lab("Konjugasi", np.array([0.0, 1.05, 0.0]), off=(0, -170), at=0.35, color="#5C7A2A")]
    else:  # gut
        it, an = S_.gut_scene(t, u)
        it = [dict(x, M=chain(T(0, 0.9, 0), x["M"])) for x in it]
        cam = cam_fit(c, (0, 0.95, 0.05), 1.15, 2.3, -0.35, 0.3, 0.08, 0.14, push=(1.05, 0.95), ap=0.0012)
        env = S_.env_studio(top="#3A2140", bottom="#1E1226")
        labs = [Lab("Empedu", an["duct"] + np.array([0, 0.9, 0]), off=(140, -40), at=0.25, color="#5C7A2A"), Lab("Usus", an["gut"] + np.array([0, 0.9, 0]), off=(130, 60), at=0.45)]
    return dict(items=it, cam=cam, env=env, post=labels_post(labs))


def vessel_items(t, u, stage):
    tunnel = get("tunnel", lambda: lathe([(0.62, -6), (0.62, 6)], 64))
    it = [item(tunnel, Rx(np.pi / 2), color="#B83A50", rough=0.45, spec=0.35, sss=0.8, wrap=0.6)]
    rbc = prop("rbc"); sph = prop("small_sphere")
    rng = np.random.default_rng(5)
    for k in range(34):
        z0 = rng.uniform(-6, 6); r = rng.uniform(0.08, 0.45); a = rng.uniform(0, 2 * np.pi); spd = rng.uniform(0.6, 1.0)
        z = ((z0 + t * 0.9 * spd + 6) % 12) - 6
        x, y = r * math.cos(a + t * 0.2), r * math.sin(a + t * 0.2)
        it.append(item(rbc, chain(T(x, y, z), Rx(rng.uniform(0, 3) + t * 0.6 * spd), Rz(rng.uniform(0, 3)), S(0.5)), color="#E0344A", rough=0.35, spec=0.45, sss=1.0, wrap=0.5))
    an = {}
    cc = np.array([0.05, 0.0, 0.7], np.float32)
    k = sm((u - 0.2) / 0.4) if stage == "break" else 1.0
    if k < 0.98:
        it.append(item(rbc, chain(T(*cc), Rx(0.6 + t * 0.3), S(0.62 * (1 - 0.6 * k))), color="#F05A6E", rough=0.3, spec=0.5, sss=1.0, emissive=(0.3 * k, 0.06 * k, 0.06 * k)))
    for j in range(18):
        d = np.array([math.sin(j * 2.4), math.cos(j * 1.7), math.sin(j * 0.9)], np.float32)
        q = cc + d * (0.04 + 0.32 * k) + (np.array([0, 0, 1.2 * u], np.float32) if stage == "travel" else 0)
        colr = lerp(hexrgb("#E8613C"), hexrgb("#F6C23A"), sm(k * 1.3 - 0.2))
        if k > 0.02:
            it.append(item(sph, chain(T(*q), S(0.03 + 0.012 * math.sin(t * 3 + j))), color=tuple(colr), rough=0.3, spec=0.6, emissive=(1.1 * k, 0.75 * k, 0.12 * k)))
    an["particle"] = cc + np.array([0.25, 0.18, 0.0], np.float32)
    return it, an


def T_face(c, p):
    t, u = c.t, c.u; vs = p["variants"]; n = len(vs)
    it = bokeh(t, seed=7)
    labs = []; gap = 0.62
    for k, v in enumerate(vs):
        x = (k - (n - 1) / 2) * gap
        sc = 0.72 if n > 1 else 1.0
        M = chain(T(x, 1.05, 0), Ry(0.25 * math.sin(t * 0.45 + k) + p.get("yaw", 0.0)), S(sc))
        if v.startswith("palate"):
            it += S_.palate_model(v == "palate_cleft", chain(T(x, 1.0, 0), Rx(0.9), Ry(0.2 * math.sin(t * 0.5)), S(sc * 1.25)))
        else:
            it += S_.face_model(v, M)
        for txt, anc, off in p.get("labels", {}).get(k, []):
            labs.append(Lab(txt, np.array([x, 1.05, 0], np.float32) + np.array(anc, np.float32) * sc, off=off, at=0.25 + 0.2 * len(labs), size=21))
    w = 0.85 if n == 1 else gap * n + 0.2
    cam = cam_fit(c, (0, 1.0, 0), w, 1.1 * (0.72 if n > 1 else 1.0), p.get("a0", -0.3), p.get("a1", 0.3), 0.05, 0.1, push=(1.06, 0.94), ap=0.0012)
    env = dict(ENV_SOFT, shadow=False)
    return dict(items=it, cam=cam, env=env, post=labels_post(labs))


def T_mouth(c, p):
    t, u = c.t, c.u
    it, an = S_.mouth_cutaway(t, u, cleft=p.get("cleft", True))
    it = [dict(x, M=chain(T(0, 1.0, 0), Ry(-0.25 + 0.12 * math.sin(t * 0.4)), x["M"])) for x in it] + bokeh(t, seed=10)
    labs = [Lab(txt, np.array(anc, np.float32) + np.array([0, 1.0, 0]), off=off, at=0.25 + 0.25 * k, size=21)
            for k, (txt, anc, off) in enumerate(p.get("labels", []))]
    cam = cam_fit(c, (0, 1.0, 0), 1.25, 1.1, -0.15, 0.12, 0.05, 0.08, push=(1.05, 0.95), ap=0.001)
    return dict(items=it, cam=cam, env=dict(ENV_SOFT, shadow=False), post=labels_post(labs))


def T_object(c, p):
    """A single anatomical/educational model on a soft pedestal: ear, teeth, helix, embryo face."""
    t, u = c.t, c.u; kind = p["kind"]
    it = bokeh(t, seed=11) + [item(get("pedestal", lambda: cylinder(0.32, 0.5, 64)), T(0, 0.25, 0), color="#FFFFFF", rough=0.5, spec=0.25)] + studio_floor()
    labs = []
    spin = 0.5 * math.sin(t * 0.4) + 0.6 * u
    if kind == "ear":
        it.append(item(prop("ear"), chain(T(0, 0.95, 0), Ry(spin * 0.6), S(1.5)), color="#F3C1AE", rough=0.5, spec=0.2, sss=0.9, wrap=0.55))
        w, h = 0.7, 0.9
    elif kind == "teeth":
        it.append(item(prop("teeth"), chain(T(0, 0.8, 0), Ry(spin), S(1.7)), color="#FFFFFF", rough=0.3, spec=0.6))
        w, h = 0.85, 0.7
    elif kind == "helix":
        it.append(item(prop("helix"), chain(T(0, 1.15, 0), Ry(t * 0.6), S(0.85)), color="#FFFFFF", rough=0.3, spec=0.6))
        for k, (name, text) in enumerate(p.get("icons", [])):
            pos = np.array([-0.42 + 0.84 * k, 1.35 - 0.1 * k, 0.25], np.float32)
            it += badge(c.R, name, pos, r=0.12, s=pop(u, 0.25 + 0.25 * k))
            labs.append(Lab(text, pos - np.array([0, 0.13, 0]), off=(0, 24), at=0.3 + 0.25 * k, line=False, size=21))
        w, h = 1.15, 1.3
    else:  # embryo: a face forming inside a soft glowing sphere
        k = sm((u - 0.05) / 0.7)
        it.append(item(prop("sphere"), chain(T(0, 1.05, 0), S(0.5)), color="#F8C8D8", unlit=True, emissive=(0.07, 0.035, 0.05), alpha=0.2, additive=True, no_shadow=True))
        it += S_.face_model("none", chain(T(0, 1.05, 0), Ry(spin), S(0.45 + 0.15 * k)))
        for j in range(3):
            a = t * 0.8 + j * 2.1
            it.append(item(prop("small_sphere"), chain(T(0.62 * math.cos(a), 1.05 + 0.2 * math.sin(a * 1.3), 0.62 * math.sin(a)), S(0.03)), color="#FFFFFF", unlit=True, emissive=(1.2, 0.9, 1.0)))
        for kk, (name, text) in enumerate(p.get("icons", [])):
            pos = np.array([0.36, 1.48, 0.3], np.float32)
            it += badge(c.R, name, pos, r=0.11, s=pop(u, 0.3))
            labs.append(Lab(text, pos - np.array([0, 0.12, 0]), off=(-30, 24), at=0.35, line=False, size=21))
        w, h = 1.1, 1.15
    for txt, anc, off in p.get("labels", []):
        labs.append(Lab(txt, anc, off=off, at=0.3, size=21))
    cam = cam_fit(c, (0, 1.0, 0), w, h, -0.25, 0.25, 0.1, 0.14, push=(1.05, 0.95), ap=0.0012)
    return dict(items=it, cam=cam, env=dict(ENV_SOFT), post=labels_post(labs))


def T_tsb(c, p):
    t, u = c.t, c.u
    it = bokeh(t, seed=13, col=(0.8, 0.8, 1.0)) + studio_floor("#ECE4F6")
    it.append(item(get("lab_table", lambda: rounded_box(1.2, 0.06, 0.7, 0.03, 48)), T(0, 0.7, 0), color="#FFFFFF", rough=0.5))
    it.append(item(get("analyzer", lambda: rounded_box(0.5, 0.42, 0.4, 0.06, 48)), T(0.3, 0.95, -0.12), color="#E8E4F0", rough=0.35, spec=0.5))
    it.append(item(get("analyzer_slot", lambda: rounded_box(0.26, 0.05, 0.03, 0.01, 32)), T(0.3, 1.02, 0.085), color="#7FD3E6", unlit=True, emissive=(0.4, 1.2, 1.5)))
    it.append(item(get("rack", lambda: rounded_box(0.3, 0.06, 0.12, 0.02, 24)), T(-0.25, 0.76, 0.1), color="#D6C9F2", rough=0.5))
    k = sm((u - 0.35) / 0.4)
    tube_pos = lerp(np.array([-0.25, 0.79, 0.1]), np.array([0.3, 1.25, 0.1]), k)
    tube_pos[1] += 0.12 * math.sin(math.pi * k)
    tm = chain(T(*tube_pos), Rz(0.15 * math.sin(math.pi * k)), S(3.0))
    it.append(item(prop("sample_tube"), tm, color="#F4F7FB", rough=0.2, spec=0.8, alpha=0.6))
    for j in range(10):
        q = P(tm, (0.003 * math.sin(j * 2.1 + t), 0.015 + j * 0.0055, 0.003 * math.cos(j * 1.3 + t)))
        it.append(item(prop("small_sphere"), chain(T(*q), S(0.011)), color="#C8304A", rough=0.4, sss=0.8))
    labs = [Lab("Sampel darah", P(tm, (0, 0.1, 0)), off=(-110, -120), at=0.15, color="#B23A68"), Lab("Diperiksa di laboratorium", (0.3, 1.18, -0.1), off=(30, -150), at=0.55, size=21)]
    cam = cam_fit(c, (0.02, 0.98, 0), 1.1, 0.8, -0.3, 0.15, 0.2, 0.28, push=(1.06, 0.95), ap=0.0014)
    return dict(items=it, cam=cam, env=dict(ENV_LAV, shadow_center=(0, 0.8, 0), shadow_radius=1.0), post=labels_post(labs))


TEMPLATES = dict(mom_baby=T_mom_baby, bassinet=T_bassinet, bassinets3=T_bassinets3, consult=T_consult, team=T_team, badges=T_badges,
                 myth=T_myth, timeline=T_timeline, desk=T_desk, feeding=T_feeding, phone=T_phone, card=T_card, report=T_report_scene,
                 photolamp=T_photolamp, molecule=T_molecule, micro=T_micro, face=T_face, mouth=T_mouth, object=T_object, tsb=T_tsb)
