"""Characters, props and sets for the Bumiliy education videos.

Everything here is original procedural geometry (signed distance fields + lathes + tubes), built once and cached.
Style: soft "clay" 3D with pastel colours taken from the DTK-BABY app palette.
"""
import os, numpy as np
from geo import *

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cache")
os.makedirs(CACHE, exist_ok=True)

PAL = dict(
    pink="#D94F83", soft_pink="#F4C6D6", bg="#FFF5F7", maroon="#542137", secondary="#EBA8C2", purple="#A99BD8",
    green="#B8DDB8", cream="#FFF3E6", teal="#7FC8C3", mint="#DDF2EE", blue="#8FB8E8", lilac="#D6C9F2",
    skin="#F2C9A8", skin2="#E3B08C", baby_skin="#F7D2BC", hair="#4A2C2A", white="#FBF8F6", wood="#E8CBA8",
    wall="#F1D9DF", floor="#D9B9A6", red="#D23A48", liver="#B5524A", bile="#9DBB4E", gut="#E8A0A0", gold="#F2B33D",
)


def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def C(name):
    return hexrgb(PAL.get(name, name))


def cached(name, builder):
    p = os.path.join(CACHE, name + ".npz")
    if os.path.exists(p):
        z = np.load(p)
        m = Mesh(z["pos"], z["nrm"], z["idx"], z["col"], z["uv"] if "uv" in z.files else None)
        return m
    m = builder()
    d = dict(pos=m.pos, nrm=m.nrm, idx=m.idx, col=m.col)
    if m.uv is not None: d["uv"] = m.uv
    np.savez_compressed(p, **d)
    return m


def item(mesh, M, **mat):
    return dict(mesh=mesh, M=np.asarray(M, np.float32), mat=mat, key=getattr(mesh, "_key", None) or id(mesh))


def char_item(mesh, M, **mat):
    mat.setdefault("rim", 0.07)
    return item(mesh, M, **mat)


def keyed(mesh, key):
    mesh._key = key; return mesh


# ===================================================================== characters
def _woman_body(coat=False):
    """Seated/standing torso + head socket region (head is separate). Origin at floor between feet."""
    def f(p):
        torso = sd_ellipsoid(p, (0, 1.17, 0), (0.17, 0.22, 0.12))
        chest = sd_ellipsoid(p, (0, 1.24, 0.015), (0.18, 0.13, 0.12))
        hips = sd_ellipsoid(p, (0, 0.98, 0), (0.18, 0.12, 0.13))
        d = smin(smin(torso, chest, 0.06), hips, 0.08)
        shoulders = sd_capsule(p, (-0.15, 1.33, 0), (0.15, 1.33, 0), 0.07)
        d = smin(d, shoulders, 0.06)
        return d
    return sdf_mesh(f, (-0.32, 0.82, -0.2), (0.32, 1.45, 0.22), 80)


def _dress(r_hem=0.30, length=0.93):
    prof = [(0.0, 0.03), (r_hem * 0.98, 0.03), (r_hem, 0.06), (r_hem * 0.93, 0.25), (r_hem * 0.78, 0.55), (0.19, 0.86), (0.175, 0.96), (0.0, 0.98)]
    prof = [(r, y + (0.96 - length)) for r, y in prof]
    return lathe(prof, 56)


def _hijab():
    def f(p):
        head = sd_sphere(p, (0, 1.53, 0), 0.178)
        drape = sd_ellipsoid(p, (0, 1.36, -0.005), (0.24, 0.15, 0.19))
        d = smin(head, drape, 0.09)
        face = sd_ellipsoid(p, (0, 1.525, 0.09), (0.118, 0.142, 0.16))
        d = smax(d, -face, 0.02)
        return d
    return sdf_mesh(f, (-0.3, 1.18, -0.26), (0.3, 1.75, 0.26), 88)


def _head():
    def f(p):
        cran = sd_sphere(p, (0, 1.535, -0.005), 0.152)
        jaw = sd_ellipsoid(p, (0, 1.47, 0.02), (0.112, 0.1, 0.11))
        d = smin(cran, jaw, 0.05)
        nose = sd_ellipsoid(p, (0, 1.505, 0.148), (0.018, 0.024, 0.02))
        return smin(d, nose, 0.02)
    return sdf_mesh(f, (-0.2, 1.33, -0.2), (0.2, 1.72, 0.2), 72)


class Person:
    """Stylised adult (Bunda or tenaga kesehatan). pose() returns draw items.

    Coordinates: origin on the floor, +z is the character's front. Units ~ metres.
    """
    def __init__(self, kind="mom", palette=None):
        self.kind = kind
        pal = dict(mom=dict(dress="#E58FB0", top="#F3B6CB", hijab="#B79FE0", skin="#F2C9A8"),
                   mom2=dict(dress="#8FBFB0", top="#BFE0D4", hijab="#F0A8C0", skin="#E8BC98"),
                   nurse=dict(dress="#7FC8C3", top="#FFFFFF", hijab="#7FB9D6", skin="#E9BE9C"),
                   doctor=dict(dress="#8FA8D8", top="#FFFFFF", hijab="#D97A9E", skin="#DDAE8A"),
                   researcher=dict(dress="#A99BD8", top="#F4F0FF", hijab="#6FA8A0", skin="#EAC2A0"))[kind]
        if palette: pal.update(palette)
        self.pal = pal
        self.body = keyed(cached("woman_body", _woman_body), "woman_body")
        self.dress = keyed(cached("woman_dress", _dress), "woman_dress")
        self.hijab = keyed(cached("woman_hijab", _hijab), "woman_hijab")
        self.head = keyed(cached("woman_head", _head), "woman_head")
        self.upper = keyed(cached("arm_upper", lambda: capsule(0.048, 0.22, 20)), "arm_upper")
        self.fore = keyed(cached("arm_fore", lambda: capsule(0.042, 0.2, 20)), "arm_fore")
        self.hand = keyed(cached("hand", lambda: ellipsoid(0.045, 0.055, 0.03, 20, 14)), "hand")
        self.eye = keyed(cached("eye", lambda: ellipsoid(0.016, 0.021, 0.008, 16, 12)), "eye")
        self.spark = keyed(cached("spark", lambda: uv_sphere(0.0055, 10, 8)), "spark")
        self.brow = keyed(cached("brow", lambda: capsule(0.0055, 0.034, 8)), "brow")
        self.cheek = keyed(cached("cheek", lambda: ellipsoid(0.026, 0.016, 0.008, 16, 10)), "cheek")
        self.smile = keyed(cached("smile", lambda: tube([(np.sin(a) * 0.032, -np.cos(a) * 0.016 + 0.016, 0) for a in np.linspace(-1.1, 1.1, 14)], 0.0055, 8)), "smile")
        self.mouth_o = keyed(cached("mouth_o", lambda: ellipsoid(0.017, 0.011, 0.006, 16, 10)), "mouth_o")
        self.legs = keyed(cached("legs_seated", lambda: merge([capsule(0.06, 0.34, 16).transformed(chain(T(x, 0.55, 0.17), Rx(np.pi / 2))) for x in (-0.08, 0.08)] +
                                                                [capsule(0.055, 0.36, 16).transformed(T(x, 0.25, 0.36)) for x in (-0.08, 0.08)])), "legs_seated")
        self.shoe = keyed(cached("shoe", lambda: ellipsoid(0.055, 0.035, 0.1, 18, 12)), "shoe")
        if kind in ("nurse", "doctor", "researcher"):
            self.steth = keyed(cached("steth", lambda: merge([torus(0.105, 0.008, 40, 8, arc=np.pi * 1.15).transformed(chain(T(0, 1.33, 0.02), Ry(-0.4 * np.pi), Rx(0.35))),
                                                               tube([(0.07, 1.31, 0.11), (0.06, 1.2, 0.15), (0.03, 1.1, 0.16)], 0.007, 8),
                                                               cylinder(0.022, 0.012, 20).transformed(chain(T(0.03, 1.09, 0.165), Rx(np.pi / 2)))])), "steth")
            self.badge = keyed(cached("badge", lambda: rounded_box(0.06, 0.035, 0.008, 0.004, 32)), "badge")

    def pose(self, M=np.eye(4), seated=False, t=0.0, head_yaw=0.0, head_pitch=0.0, head_roll=0.0, look=None,
             arms="side", arm_l=None, arm_r=None, talk=0.0, blink=True, smile=1.0, breathe=True, lean=0.0):
        """arms: 'side' | 'cradle' | 'gesture' | 'hold' (both hands forward) | custom via arm_l/arm_r tuples
        (shoulder_pitch, shoulder_yaw, shoulder_roll, elbow) in radians."""
        P = self.pal; out = []
        base = np.asarray(M, np.float32)
        br = 1.0 + (0.012 * np.sin(t * 2 * np.pi / 3.6) if breathe else 0)
        dy = -0.36 if seated else 0.0
        body_M = chain(base, T(0, dy, 0), Rx(lean), T(0, 0.95, 0), S(1, br, 1), T(0, -0.95, 0))
        top_col = P["top"]
        out.append(char_item(self.body, body_M, color=top_col, rough=0.7, spec=0.12, sss=0.1))
        if seated:
            out.append(char_item(self.legs, chain(base, T(0, 0, 0)), color=P["dress"], rough=0.75, spec=0.1))
            for x in (-0.08, 0.08):
                out.append(char_item(self.shoe, chain(base, T(x, 0.035, 0.42)), color="#7A5A6A", rough=0.5, spec=0.3))
            skirt = chain(base, T(0, dy, 0), T(0, 0.62, 0.05), S(1.0, 0.42, 1.25), T(0, -0.4, 0))
            out.append(char_item(self.dress, skirt, color=P["dress"], rough=0.75, spec=0.1))
        else:
            out.append(char_item(self.dress, chain(base, T(0, 0, 0)), color=P["dress"], rough=0.75, spec=0.1))
            for x in (-0.09, 0.09):
                out.append(char_item(self.shoe, chain(base, T(x, 0.03, 0.06)), color="#7A5A6A", rough=0.5, spec=0.3))
        # head
        neck = chain(body_M, T(0, 1.38, 0))
        if look is not None:
            # look target in world space -> yaw/pitch relative to body
            inv = np.linalg.inv(chain(base, T(0, dy + 1.52, 0)))
            lp = inv @ np.array([look[0], look[1], look[2], 1.0])
            head_yaw = np.arctan2(lp[0], lp[2]); head_pitch = -np.arctan2(lp[1], np.hypot(lp[0], lp[2]))
            head_yaw = float(np.clip(head_yaw, -1.0, 1.0)); head_pitch = float(np.clip(head_pitch, -0.6, 0.5))
        HM = chain(neck, Ry(head_yaw), Rx(head_pitch), Rz(head_roll), T(0, -1.38, 0))
        out.append(char_item(self.head, HM, color=P["skin"], rough=0.55, spec=0.18, sss=0.9, wrap=0.5))
        out.append(char_item(self.hijab, HM, color=P["hijab"], rough=0.8, spec=0.08, sss=0.15))
        # face
        bl = 1.0
        if blink:
            ph = (t * 1.0 + (sum(map(ord, self.kind)) % 7) * 0.37) % 4.1
            bl = 0.12 if ph < 0.12 else 1.0
        for sx in (-1, 1):
            out.append(char_item(self.eye, chain(HM, T(sx * 0.052, 1.535, 0.142), Ry(sx * 0.32), S(1, bl, 1)), color="#2B1A22", rough=0.25, spec=0.9))
            if bl > 0.5:
                out.append(char_item(self.spark, chain(HM, T(sx * 0.052 + 0.006, 1.544, 0.152)), color="#FFFFFF", unlit=True, emissive=(0.6, 0.6, 0.6)))
            out.append(char_item(self.brow, chain(HM, T(sx * 0.055, 1.578, 0.14), Ry(sx * 0.3), Rz(np.pi / 2 - sx * 0.2)), color="#4A2C2A", rough=0.8))
            out.append(char_item(self.cheek, chain(HM, T(sx * 0.072, 1.49, 0.122), Ry(sx * 0.55)), color="#F29BB0", rough=0.9, alpha=0.75, no_shadow=True))
        if talk > 0.05:
            out.append(char_item(self.mouth_o, chain(HM, T(0, 1.455, 0.137), Rx(-0.25), S(1.0, 0.4 + talk, 1.0)), color="#9E3D55", rough=0.6))
        else:
            out.append(char_item(self.smile, chain(HM, T(0, 1.452, 0.137), Rx(-0.25), S(1.0, 0.6 + 0.4 * smile, 1.0)), color="#B24B66", rough=0.6))
        if self.kind in ("nurse", "doctor", "researcher"):
            out.append(char_item(self.steth, body_M, color="#5D6B86", rough=0.35, spec=0.6))
            out.append(char_item(self.badge, chain(body_M, T(-0.08, 1.24, 0.125)), color="#D94F83", rough=0.4, spec=0.4))
        # arms
        presets = dict(side=((0.08, 0.0, 0.18, 0.15), (0.08, 0.0, -0.18, 0.15)),
                       cradle=((-0.176, -0.614, 0.051, 1.157), (-0.374, -0.54, 0.503, 0.385)),
                       hold=((-0.95, 0.25, 0.22, 1.05), (-0.95, -0.25, -0.22, 1.05)),
                       gesture=((0.08, 0.0, 0.18, 0.2), (-0.35, -0.25, -0.15, 1.75)),
                       write=((-0.7, 0.35, 0.25, 1.35), (-0.8, -0.3, -0.25, 1.4)),
                       phone=((0.08, 0.0, 0.18, 0.2), (-1.05, -0.45, -0.35, 1.85)))
        L, Rr = presets.get(arms, presets["side"])
        if arm_l is not None: L = arm_l
        if arm_r is not None: Rr = arm_r
        hands = {}
        for side, (sp, sy, sr, el) in ((-1, Rr), (1, L)):
            # side=+1 -> character's left (x>0)
            sh = chain(body_M, T(side * 0.2, 1.33, 0.0), Ry(sy), Rx(sp), Rz(sr))
            up = chain(sh, T(0, -0.13, 0))
            out.append(char_item(self.upper, up, color=top_col, rough=0.7, spec=0.1, sss=0.1))
            elb = chain(sh, T(0, -0.26, 0), Rx(-el))
            fo = chain(elb, T(0, -0.11, 0))
            out.append(char_item(self.fore, fo, color=top_col if self.kind == "mom" or self.kind == "mom2" else P["skin"], rough=0.6, spec=0.12, sss=0.4))
            hand = chain(elb, T(0, -0.25, 0.005))
            out.append(char_item(self.hand, hand, color=P["skin"], rough=0.55, spec=0.15, sss=0.9))
            hands["L" if side > 0 else "R"] = hand
        self.hands = hands
        self.head_M = HM
        return out


def _baby_body():
    def f(p):
        body = sd_ellipsoid(p, (0, 0.0, -0.05), (0.145, 0.12, 0.25))
        hood = sd_sphere(p, (0, 0.03, 0.2), 0.115)
        d = smin(body, hood, 0.07)
        face = sd_ellipsoid(p, (0, 0.035, 0.27), (0.075, 0.085, 0.08))
        d = smax(d, -face, 0.015)
        fold = sd_torus(p - np.array([0, 0, 0], np.float32), (0, 0.0, 0.05), 0.135, 0.016)
        return smin(d, fold, 0.02)
    return sdf_mesh(f, (-0.2, -0.16, -0.35), (0.2, 0.18, 0.36), 84)


def _baby_head():
    def f(p):
        h = sd_sphere(p, (0, 0.035, 0.23), 0.085)
        cheeks = smin(sd_sphere(p, (-0.035, 0.012, 0.285), 0.035), sd_sphere(p, (0.035, 0.012, 0.285), 0.035), 0.02)
        nose = sd_sphere(p, (0, 0.03, 0.312), 0.011)
        return smin(smin(h, cheeks, 0.03), nose, 0.012)
    return sdf_mesh(f, (-0.12, -0.08, 0.12), (0.12, 0.14, 0.34), 64)


class Baby:
    """Swaddled newborn, lying along +z (head at +z). skin_yellow 0..1 is an illustrative tint only."""
    def __init__(self, wrap="#F8DCE7"):
        self.wrap_col = wrap
        self.body = keyed(cached("baby_body", _baby_body), "baby_body")
        self.head = keyed(cached("baby_head", _baby_head), "baby_head")
        self.lid = keyed(cached("baby_lid", lambda: tube([(np.sin(a) * 0.014, -np.cos(a) * 0.006, 0) for a in np.linspace(-1.2, 1.2, 10)], 0.0028, 6)), "baby_lid")
        self.eye = keyed(cached("baby_eye", lambda: ellipsoid(0.011, 0.012, 0.006, 14, 10)), "baby_eye")
        self.sclera = keyed(cached("baby_sclera", lambda: ellipsoid(0.017, 0.012, 0.005, 14, 10)), "baby_sclera")
        self.mouth = keyed(cached("baby_mouth", lambda: ellipsoid(0.008, 0.004, 0.003, 10, 8)), "baby_mouth")
        self.hand = keyed(cached("baby_hand", lambda: uv_sphere(0.022, 14, 10)), "baby_hand")
        self.cheek = keyed(cached("baby_cheek", lambda: ellipsoid(0.018, 0.012, 0.006, 12, 8)), "baby_cheek")

    def pose(self, M, t=0.0, awake=False, skin_yellow=0.0, sclera_yellow=0.0, wiggle=0.0, hand=True, mouth_open=0.0):
        out = []
        br = 1.0 + 0.02 * np.sin(t * 2 * np.pi / 1.6)
        BM = chain(np.asarray(M, np.float32), S(1, br, 1))
        out.append(char_item(self.body, BM, color=self.wrap_col, rough=0.85, spec=0.06, sss=0.2))
        skin = np.array(hexrgb(PAL["baby_skin"])) * (1 - 0.55 * skin_yellow) + np.array(hexrgb("#F2C94C")) * 0.55 * skin_yellow
        HM = chain(np.asarray(M, np.float32), T(0, 0, 0.2), Rz(0.08 * np.sin(t * 0.7) * wiggle), T(0, 0, -0.2), T(0, 0.03, 0.2), S(1.16), T(0, -0.01, -0.185))
        out.append(char_item(self.head, HM, color=tuple(skin), rough=0.5, spec=0.18, sss=1.0, wrap=0.55))
        for sx in (-1, 1):
            if awake:
                sc = np.array([1, 1, 1]) * (1 - 0.6 * sclera_yellow) + np.array(hexrgb("#F4D35E")) * 0.6 * sclera_yellow
                out.append(char_item(self.sclera, chain(HM, T(sx * 0.03, 0.05, 0.302), Ry(sx * 0.35)), color=tuple(sc), rough=0.3, spec=0.6))
                out.append(char_item(self.eye, chain(HM, T(sx * 0.03, 0.05, 0.306), Ry(sx * 0.35)), color="#2B1A22", rough=0.2, spec=1.0))
            else:
                out.append(char_item(self.lid, chain(HM, T(sx * 0.03, 0.052, 0.303), Ry(sx * 0.35)), color="#8A5A55", rough=0.7))
            out.append(char_item(self.cheek, chain(HM, T(sx * 0.045, 0.02, 0.298), Ry(sx * 0.6)), color="#F59AA8", rough=0.9, alpha=0.65, no_shadow=True))
        out.append(char_item(self.mouth, chain(HM, T(0, 0.005, 0.31), S(1, 1 + 2.5 * mouth_open, 1)), color="#C55A6A", rough=0.6))
        if hand:
            out.append(char_item(self.hand, chain(BM, T(0.05 + 0.01 * np.sin(t * 2.2) * wiggle, 0.075, 0.12)), color=tuple(skin), rough=0.5, sss=1.0))
        return out


# ===================================================================== props
def _bassinet():
    shell = lathe([(0.0, 0.02), (0.2, 0.02), (0.26, 0.05), (0.3, 0.16), (0.31, 0.2), (0.3, 0.21), (0.27, 0.07), (0.0, 0.06)], 48).transformed(S(1.0, 1.0, 1.55))
    stand = merge([cylinder(0.018, 0.62, 12).transformed(chain(T(x, -0.31, z))) for x in (-0.2, 0.2) for z in (-0.32, 0.32)])
    return merge([shell.colored(C("white")), stand.colored(C("#C9B9C9"))])


def _mattress():
    return rounded_box(0.42, 0.06, 0.78, 0.03, 40)


def _table(w=1.2, d=0.7, h=0.74):
    top = rounded_box(w, 0.05, d, 0.02, 56).transformed(T(0, h, 0))
    legs = merge([cylinder(0.025, h, 12).transformed(T(x, h / 2, z)) for x in (-w / 2 + 0.08, w / 2 - 0.08) for z in (-d / 2 + 0.08, d / 2 - 0.08)])
    return merge([top.colored(C("wood")), legs.colored(C("#C7A384"))])


def _chair():
    seat = rounded_box(0.46, 0.08, 0.44, 0.04, 40).transformed(T(0, 0.46, 0))
    back = rounded_box(0.46, 0.5, 0.07, 0.035, 40).transformed(T(0, 0.75, -0.2))
    legs = merge([cylinder(0.02, 0.44, 10).transformed(T(x, 0.22, z)) for x in (-0.19, 0.19) for z in (-0.18, 0.18)])
    return merge([seat.colored(C("#C9B6E4")), back.colored(C("#C9B6E4")), legs.colored(C("#B49AA8"))])


def _sofa():
    base = rounded_box(1.7, 0.42, 0.8, 0.1, 64).transformed(T(0, 0.25, 0))
    back = rounded_box(1.7, 0.55, 0.22, 0.1, 64).transformed(T(0, 0.62, -0.3))
    arms = merge([rounded_box(0.2, 0.5, 0.8, 0.09, 40).transformed(T(x, 0.42, 0)) for x in (-0.82, 0.82)])
    cush = merge([rounded_box(0.78, 0.14, 0.62, 0.06, 40).transformed(T(x, 0.5, 0.06)) for x in (-0.4, 0.4)])
    return merge([base.colored(C("#EBA8C2")), back.colored(C("#EBA8C2")), arms.colored(C("#E293B1")), cush.colored(C("#F5C4D6"))])


def _plant():
    pot = lathe([(0.0, 0.0), (0.12, 0.0), (0.15, 0.25), (0.16, 0.27), (0.0, 0.27)], 32).colored(C("#E7A57E"))
    leaves = []
    rng = np.random.default_rng(3)
    for i in range(14):
        a = rng.uniform(0, 2 * np.pi); h = rng.uniform(0.35, 0.75)
        l = ellipsoid(0.05, 0.16, 0.012, 16, 10).transformed(chain(T(0, 0.25, 0), Ry(a), Rx(-rng.uniform(0.2, 0.7)), T(0, h * 0.5, 0)))
        leaves.append(l.colored(C("#79B68A") if i % 2 else C("#94C99E")))
    return merge([pot] + leaves)


def _window_frame(w=1.2, h=1.4):
    t = 0.06
    bars = [rounded_box(w + t, t, 0.08, 0.02, 24).transformed(T(0, y, 0)) for y in (-h / 2, 0, h / 2)] + \
           [rounded_box(t, h + t, 0.08, 0.02, 24).transformed(T(x, 0, 0)) for x in (-w / 2, 0, w / 2)]
    return merge(bars).colored(C("white"))


def _curtain(h=1.7, w=0.45):
    def f(p):
        x = p[..., 0]; z = p[..., 2]
        wave = 0.035 * np.sin(x / w * 7 * np.pi)
        return np.maximum(np.maximum(np.abs(z - wave) - 0.012, np.abs(x) - w / 2), np.abs(p[..., 1]) - h / 2)
    return sdf_mesh(f, (-w / 2 - 0.05, -h / 2 - 0.05, -0.08), (w / 2 + 0.05, h / 2 + 0.05, 0.08), 80)


def _phototherapy():
    stand = merge([cylinder(0.025, 1.5, 16).transformed(T(0, 0.75, 0)), cylinder(0.22, 0.04, 32).transformed(T(0, 0.02, 0))])
    arm = cylinder(0.02, 0.6, 12).transformed(chain(T(0, 1.5, 0.3), Rx(np.pi / 2)))
    head = rounded_box(0.5, 0.08, 0.36, 0.035, 48).transformed(T(0, 1.46, 0.62))
    return merge([stand.colored(C("#D5D0DC")), arm.colored(C("#D5D0DC")), head.colored(C("#F3F1F6"))])


def _bottle(special=False):
    body = lathe([(0.0, 0.0), (0.05, 0.0), (0.056, 0.01), (0.056, 0.14), (0.05, 0.16), (0.042, 0.17), (0.0, 0.17)], 36)
    ring = lathe([(0.044, 0.165), (0.05, 0.168), (0.05, 0.19), (0.044, 0.193)], 32)
    nip = lathe([(0.032, 0.19), (0.03, 0.2), (0.017, 0.215), (0.013, 0.24), (0.01, 0.255), (0.0, 0.258)], 28)
    parts = [body.colored(C("#F6F0FA")), ring.colored(C("#D94F83" if special else "#A99BD8")), nip.colored(C("#F2C9A8"))]
    if special:
        parts.append(cylinder(0.034, 0.008, 28).transformed(T(0, 0.186, 0)).colored(C("#F2B33D")))
    return merge(parts)


def _cup():
    return lathe([(0.0, 0.0), (0.035, 0.0), (0.04, 0.005), (0.045, 0.07), (0.043, 0.072), (0.038, 0.01), (0.0, 0.012)], 32)


def _spoon():
    bowl = ellipsoid(0.022, 0.006, 0.032, 20, 10).transformed(T(0, 0, 0.05))
    handle = capsule(0.005, 0.11, 10).transformed(chain(T(0, 0.004, -0.02), Rx(np.pi / 2)))
    return merge([bowl, handle])


def _syringe():
    barrel = cylinder(0.012, 0.09, 20).transformed(chain(Rx(np.pi / 2)))
    tip = lathe([(0.012, 0.0), (0.004, 0.012), (0.003, 0.02), (0.0, 0.02)], 16).transformed(chain(T(0, 0, 0.045), Rx(np.pi / 2)))
    plunger = merge([cylinder(0.004, 0.06, 10).transformed(chain(T(0, 0, -0.07), Rx(np.pi / 2))),
                     cylinder(0.016, 0.006, 20).transformed(chain(T(0, 0, -0.1), Rx(np.pi / 2)))])
    return merge([barrel.colored((0.96, 0.96, 1.0)), tip.colored((0.96, 0.96, 1.0)), plunger.colored(C("#A99BD8"))])


def _phone():
    body = rounded_box(0.075, 0.155, 0.009, 0.008, 48)
    return body


def _book(w=0.16, h=0.22, d=0.02):
    return rounded_box(w, h, d, 0.004, 40)


def _tcb():
    body = lathe([(0.0, 0.0), (0.02, 0.0), (0.024, 0.02), (0.026, 0.12), (0.03, 0.14), (0.032, 0.17), (0.0, 0.175)], 28)
    tip = cylinder(0.012, 0.02, 20).transformed(T(0, -0.008, 0))
    return merge([body.colored(C("#F4F2F8")), tip.colored(C("#7FB9D6"))])


def _tube_sample():
    glass = lathe([(0.0, 0.0), (0.007, 0.002), (0.009, 0.01), (0.009, 0.09), (0.0, 0.09)], 20)
    cap = cylinder(0.0105, 0.018, 20).transformed(T(0, 0.095, 0))
    return merge([glass.colored((0.95, 0.85, 0.75)), cap.colored(C("#F2B33D"))])


def _liver():
    def f(p):
        right = sd_ellipsoid(p, (-0.18, 0.0, 0), (0.42, 0.22, 0.26))
        left = sd_ellipsoid(p, (0.32, 0.05, 0.02), (0.3, 0.12, 0.18))
        d = smin(right, left, 0.15)
        cut = sd_ellipsoid(p, (0.05, -0.28, 0.0), (0.6, 0.16, 0.5))
        return smax(d, -cut, 0.08)
    return sdf_mesh(f, (-0.65, -0.3, -0.32), (0.68, 0.3, 0.32), 90)


def _gallbladder():
    return sdf_mesh(lambda p: sd_ellipsoid(p, (0, 0, 0), (0.06, 0.1, 0.05)), (-0.08, -0.12, -0.07), (0.08, 0.12, 0.07), 40)


def _helix(turns=3, R=0.18, h=1.2, r=0.025):
    a = np.linspace(0, turns * 2 * np.pi, 220)
    p1 = np.stack([R * np.cos(a), np.linspace(-h / 2, h / 2, len(a)), R * np.sin(a)], 1)
    p2 = np.stack([R * np.cos(a + np.pi), np.linspace(-h / 2, h / 2, len(a)), R * np.sin(a + np.pi)], 1)
    rungs = []
    for i in range(0, len(a), 11):
        q1, q2 = p1[i], p2[i]
        mid = (q1 + q2) / 2
        rungs.append(tube([q1, mid], r * 0.45, 8).colored(C("#F2B33D")))
        rungs.append(tube([mid, q2], r * 0.45, 8).colored(C("#7FC8C3")))
    return merge([tube(p1, r, 10).colored(C("#D94F83")), tube(p2, r, 10).colored(C("#A99BD8"))] + rungs)


def _face_bust(cleft="none"):
    """Schematic infant face bust for cleft education. cleft: none | uni | bi. Non-graphic, smooth."""
    def f(p):
        head = sd_ellipsoid(p, (0, 0.05, -0.02), (0.36, 0.4, 0.34))
        cheekL = sd_sphere(p, (-0.17, -0.06, 0.2), 0.14); cheekR = sd_sphere(p, (0.17, -0.06, 0.2), 0.14)
        d = smin(head, smin(cheekL, cheekR, 0.08), 0.1)
        chin = sd_ellipsoid(p, (0, -0.24, 0.18), (0.14, 0.1, 0.12))
        d = smin(d, chin, 0.08)
        nose = sd_ellipsoid(p, (0, -0.02, 0.33), (0.065, 0.055, 0.05))
        d = smin(d, nose, 0.04)
        lip = sd_ellipsoid(p, (0, -0.135, 0.3), (0.12, 0.035, 0.05))
        d = smin(d, lip, 0.03)
        for sx in ([] if cleft == "none" else ([-1] if cleft == "uni" else [-1, 1])):
            gap = sd_box(p, (sx * 0.042, -0.105, 0.33), (0.016, 0.06, 0.06), 0.012)
            d = smax(d, -gap, 0.012)
        neck = sd_capsule(p, (0, -0.3, -0.05), (0, -0.55, -0.08), 0.16)
        return smin(d, neck, 0.08)
    return sdf_mesh(f, (-0.45, -0.6, -0.42), (0.45, 0.5, 0.45), 96)


def _lip_parts():
    eye = ellipsoid(0.03, 0.022, 0.012, 16, 12)
    return eye


def _palate(cleft=False):
    """Upper jaw seen from below: horseshoe gum ridge + dome. cleft=True opens the midline."""
    def f(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        dome = sd_ellipsoid(p, (0, 0.0, 0.0), (0.3, 0.16, 0.34))
        dome = smax(dome, -(y + 0.02), 0.02)  # keep the upper half
        dome = smax(dome, -sd_ellipsoid(p, (0, -0.02, 0.0), (0.24, 0.12, 0.28)), 0.02)  # hollow
        ridge = sd_torus(np.stack([x, y + 0.01, z * 0.85], -1), (0, 0, 0.0), 0.25, 0.045)
        ridge = smax(ridge, z - 0.05, 0.02) if False else ridge
        back_cut = -z - 0.2
        d = smin(dome, ridge, 0.04)
        d = smax(d, back_cut, 0.02)
        if cleft:
            slot = sd_box(p, (0, 0.03, -0.05), (0.035, 0.2, 0.3), 0.02)
            d = smax(d, -slot, 0.02)
        return d
    return sdf_mesh(f, (-0.36, -0.12, -0.36), (0.36, 0.22, 0.4), 96)


def _ear():
    def f(p):
        outer = sd_torus(np.stack([p[..., 0], p[..., 2], p[..., 1]], -1), (0, 0, 0), 0.12, 0.035)
        cut = sd_box(p, (0.0, -0.13, 0.0), (0.2, 0.05, 0.2), 0.0)
        shell = sd_ellipsoid(p, (0.0, 0.0, -0.01), (0.12, 0.17, 0.04))
        d = smin(smax(outer, -cut, 0.02), shell, 0.03)
        lobe = sd_sphere(p, (0.0, -0.17, 0.0), 0.05)
        return smin(d, lobe, 0.03)
    return sdf_mesh(f, (-0.2, -0.26, -0.1), (0.2, 0.22, 0.1), 72)


def _teeth_row():
    parts = []
    for i, a in enumerate(np.linspace(-1.0, 1.0, 8)):
        x, z = np.sin(a) * 0.2, np.cos(a) * 0.2
        parts.append(rounded_box(0.045, 0.07, 0.04, 0.015, 24).transformed(chain(T(x, 0, z), Ry(a))).colored((0.99, 0.98, 0.95)))
    gum = torus(0.2, 0.035, 48, 12, arc=2.2).transformed(chain(T(0, -0.04, 0), Ry(np.pi / 2 - 1.1))).colored(C("#F29BB0"))
    return merge(parts + [gum])


def get(name, builder):
    return keyed(cached(name, builder), name)


PROPS = dict(bassinet=_bassinet, mattress=_mattress, table=_table, chair=_chair, sofa=_sofa, plant=_plant,
             window=_window_frame, curtain=_curtain, photolamp=_phototherapy, bottle=_bottle, bottle_special=lambda: _bottle(True),
             cup=_cup, spoon=_spoon, syringe=_syringe, phone=_phone, book=_book, tcb=_tcb, sample_tube=_tube_sample,
             liver=_liver, gallbladder=_gallbladder, helix=_helix, face=_face_bust, face_uni=lambda: _face_bust("uni"),
             face_bi=lambda: _face_bust("bi"), palate=_palate, palate_cleft=lambda: _palate(True), ear=_ear, teeth=_teeth_row,
             rbc=lambda: biconcave(0.3, 48, 28), sphere=lambda: uv_sphere(1.0, 40, 28), small_sphere=lambda: uv_sphere(1.0, 16, 12),
             box=lambda: rounded_box(1, 1, 1, 0.12, 40), disc_badge=lambda: cylinder(1.0, 0.12, 48),
             floor=lambda: plane(14, 14, 1, 1), wall=lambda: quad_xy(14, 6), card=lambda: quad_xy(1, 1),
             torus=lambda: torus(1.0, 0.06, 64, 12))


def prop(name):
    return get(name, PROPS[name])
