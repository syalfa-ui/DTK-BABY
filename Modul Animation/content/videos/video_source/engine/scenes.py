"""Scene library for the Bumiliy education videos: sets, characters in action, organ/micro scenes, 3D diagrams.
Every builder returns (items, info) where info can hold 3D anchor points for labels."""
import math, numpy as np
from geo import *
from lib3d import *
from glr import Camera
import overlay as ov

RNG = np.random.default_rng(11)


def lerp(a, b, u): return np.asarray(a, np.float32) * (1 - u) + np.asarray(b, np.float32) * u
def sm(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def smoo(u): u = min(max(u, 0.0), 1.0); return u * u * u * (u * (u * 6 - 15) + 10)


def cam_move(u, p0, t0, p1, t1, fov=(38, 38), aperture=0.0015, ease=smoo, shake=0.0, t=0.0, focus=None):
    e = ease(u)
    p = lerp(p0, p1, e); tg = lerp(t0, t1, e)
    if shake:
        p = p + shake * np.array([math.sin(t * 1.3) * 0.6, math.sin(t * 1.7 + 1) * 0.4, math.sin(t * 0.9 + 2) * 0.3], np.float32)
    c = Camera(p, tg, fov=fov[0] + (fov[1] - fov[0]) * e, aperture=aperture)
    if focus is not None: c.focus = focus
    return c


def orbit(u, center, radius, h, a0, a1, fov=38, aperture=0.0015, target_dy=0.0):
    a = a0 + (a1 - a0) * smoo(u)
    c = np.asarray(center, np.float32)
    return Camera((c[0] + radius * math.sin(a), c[1] + h, c[2] + radius * math.cos(a)), (c[0], c[1] + target_dy, c[2]), fov=fov, aperture=aperture)


# ===================================================================== textures
_TEX = {}


def tex(R, key, builder):
    if key not in _TEX:
        _TEX[key] = R.texture(builder(), key)
    return _TEX[key]


def icon_tex(R, name, fg="#542137", bg="#FFFFFF", ring="#D94F83"):
    return tex(R, f"icon_{name}_{fg}_{bg}_{ring}", lambda: ov.icon(name, 256, fg=fg, bg=bg, ring=ring))


def kia_book_tex(R):
    def draw(ctx, text):
        ov.rounded(ctx, 0, 0, 320, 440, 18); ctx.set_source_rgba(0.93, 0.45, 0.62, 1); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.95); ov.rounded(ctx, 30, 250, 260, 150, 14); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(160, 140, 70, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0.93, 0.45, 0.62, 1); ctx.arc(160, 120, 22, 0, 2 * math.pi); ctx.fill(); ctx.arc(160, 190, 40, math.pi, 2 * math.pi); ctx.fill()
        text((160, 300), "Buku KIA", size=46, weight=900, color="#B23A68", anchor="mm")
        text((160, 352), "Catatan kesehatan ibu & anak", size=19, weight=700, color="#7A3E58", anchor="mm")
    return tex(R, "kia", lambda: ov.texture_panel(320, 440, draw, bg="#F07FA6"))


def report_tex(R, highlight=None):
    rows = [("Tanggal & jam", "Diisi dari catatan"), ("Usia bayi (jam)", "Dihitung otomatis"), ("Jenis pemeriksaan", "TcB / TSB / sesi foto"),
            ("Sumber data", "Laboratorium / nakes / orang tua"), ("Catatan nakes", "Arahan berikutnya")]
    def draw(ctx, text):
        ctx.set_source_rgba(0.85, 0.31, 0.51, 1); ov.rounded(ctx, 0, 0, 540, 120, 0); ctx.fill()
        text((30, 60), "Rapor Bilirubin Bayi", size=38, weight=900, color="#FFFFFF")
        for i, (a, b) in enumerate(rows):
            y = 150 + i * 120
            if highlight is not None and i == highlight:
                ctx.set_source_rgba(0.99, 0.86, 0.91, 1); ov.rounded(ctx, 16, y - 8, 508, 104, 18); ctx.fill()
            ctx.set_source_rgba(0.95, 0.93, 0.96, 1); ov.rounded(ctx, 28, y + 8, 64, 64, 14); ctx.fill()
            text((116, y + 26), a, size=30, weight=900, color="#542137")
            text((116, y + 64), b, size=24, weight=700, color="#8A5A70")
        text((270, 770), "Contoh tampilan — tanpa nilai klinis", size=20, weight=700, color="#9A7A88", anchor="mm")
    return tex(R, f"report_{highlight}", lambda: ov.texture_panel(540, 800, draw, bg="#FFFFFF"))


def phone_screen_tex(R, mode="camera"):
    def draw(ctx, text):
        ctx.set_source_rgba(0.13, 0.11, 0.16, 1); ctx.paint()
        if mode in ("camera", "flash_off", "flash_on"):
            light = 0.9 if mode == "flash_on" else 0.55
            ctx.set_source_rgba(0.95 * light, 0.78 * light, 0.70 * light, 1); ov.rounded(ctx, 30, 150, 300, 420, 26); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 0.9); ctx.set_line_width(5); ctx.set_dash([18, 12]); ov.rounded(ctx, 70, 230, 220, 250, 20); ctx.stroke(); ctx.set_dash([])
            text((180, 100), "Mode Penelitian", size=28, weight=900, color="#FFFFFF", anchor="mm")
            text((180, 615), "Tanpa flash" if mode == "flash_off" else ("Dengan flash" if mode == "flash_on" else "Ikuti bingkai"), size=26, weight=800, color="#F8DCE7", anchor="mm")
            ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(180, 700, 34, 0, 2 * math.pi); ctx.fill()
        elif mode == "status":
            ctx.set_source_rgba(0.98, 0.96, 0.98, 1); ctx.paint()
            text((180, 120), "Status sesi", size=34, weight=900, color="#542137", anchor="mm")
            ctx.set_source_rgba(0.84, 0.94, 0.86, 1); ov.rounded(ctx, 30, 220, 300, 140, 22); ctx.fill()
            text((180, 270), "Memenuhi syarat", size=27, weight=900, color="#2E6B3E", anchor="mm"); text((180, 312), "penelitian", size=27, weight=900, color="#2E6B3E", anchor="mm")
            text((180, 430), "Bukan angka bilirubin", size=24, weight=800, color="#8A5A70", anchor="mm"); text((180, 470), "dan bukan diagnosis", size=24, weight=800, color="#8A5A70", anchor="mm")
        elif mode == "call":
            ctx.set_source_rgba(0.98, 0.96, 0.98, 1); ctx.paint()
            text((180, 160), "Menghubungi", size=32, weight=900, color="#542137", anchor="mm"); text((180, 210), "fasilitas kesehatan", size=30, weight=800, color="#542137", anchor="mm")
            ctx.set_source_rgba(0.34, 0.72, 0.45, 1); ctx.arc(180, 560, 56, 0, 2 * math.pi); ctx.fill()
        elif mode == "notes":
            ctx.set_source_rgba(0.99, 0.97, 0.98, 1); ctx.paint()
            text((180, 90), "Catatan si Kecil", size=32, weight=900, color="#542137", anchor="mm")
            for i, l in enumerate(["Menyusu", "Popok basah", "Popok kotor", "Warna kuning", "Jadwal kontrol"]):
                ctx.set_source_rgba(0.97, 0.88, 0.92, 1); ov.rounded(ctx, 26, 150 + i * 110, 308, 86, 16); ctx.fill()
                text((50, 193 + i * 110), l, size=27, weight=850, color="#542137")
    return tex(R, f"phone_{mode}", lambda: ov.texture_panel(360, 780, draw, bg="#201C26"))


def calendar_tex(R, filled=0):
    def draw(ctx, text):
        ctx.set_source_rgba(0.85, 0.31, 0.51, 1); ov.rounded(ctx, 0, 0, 600, 110, 0); ctx.fill()
        text((300, 56), "Catatan harian", size=40, weight=900, color="#FFFFFF", anchor="mm")
        for i in range(4):
            for j in range(5):
                x, y = 40 + j * 106, 150 + i * 106
                ctx.set_source_rgba(0.97, 0.92, 0.95, 1); ov.rounded(ctx, x, y, 92, 92, 16); ctx.fill()
                k = i * 5 + j
                if k < filled:
                    ctx.set_source_rgba(0.85, 0.31, 0.51, 0.9); ctx.arc(x + 46, y + 46, 26, 0, 2 * math.pi); ctx.fill()
    return tex(R, f"cal_{filled}", lambda: ov.texture_panel(600, 600, draw, bg="#FFFFFF"))


def poster_tex(R, kind):
    def draw(ctx, text):
        ctx.set_source_rgba(0.98, 0.94, 0.96, 1); ctx.paint()
        if kind == "baby":
            ctx.set_source_rgba(0.85, 0.31, 0.51, 0.9); ctx.arc(150, 140, 70, 0, 2 * math.pi); ctx.fill()
            text((150, 270), "Bayi sehat", size=34, weight=900, color="#542137", anchor="mm")
        elif kind == "hands":
            ctx.set_source_rgba(0.5, 0.78, 0.76, 1); ctx.arc(150, 140, 70, 0, 2 * math.pi); ctx.fill()
            text((150, 270), "Cuci tangan", size=34, weight=900, color="#2F5A58", anchor="mm")
        else:
            ctx.set_source_rgba(0.66, 0.61, 0.85, 1); ov.rounded(ctx, 60, 60, 180, 160, 30); ctx.fill()
            text((150, 270), "Edukasi", size=34, weight=900, color="#3F3566", anchor="mm")
    return tex(R, f"poster_{kind}", lambda: ov.texture_panel(300, 320, draw, bg="#FFF5F7"))


def photo_card_tex(R, lit):
    def draw(ctx, text):
        g = ctx
        base = (0.95, 0.80, 0.72) if lit else (0.62, 0.50, 0.50)
        g.set_source_rgba(*base, 1); g.paint()
        g.set_source_rgba(1, 1, 1, 0.85 if lit else 0.35); g.set_line_width(6); g.set_dash([16, 10]); ov.rounded(g, 60, 60, 280, 280, 26); g.stroke(); g.set_dash([])
        text((200, 380), "Dengan flash" if lit else "Tanpa flash", size=34, weight=900, color="#542137" if lit else "#FFFFFF", anchor="mm")
    return tex(R, f"photocard_{lit}", lambda: ov.texture_panel(400, 420, draw, bg="#FFFFFF"))


def swatch_tex(R, corrected):
    def draw(ctx, text):
        rng = np.random.default_rng(3)
        for i in range(6):
            for j in range(6):
                base = np.array([0.92, 0.78, 0.66]) * (0.8 + 0.04 * i) + np.array([0.0, 0.03, 0.05]) * j
                if not corrected: base = base * np.array([1.05, 0.9, 0.75]) + rng.uniform(-0.08, 0.08, 3)
                ctx.set_source_rgba(*np.clip(base, 0, 1), 1); ov.rounded(ctx, 20 + j * 62, 20 + i * 62, 54, 54, 10); ctx.fill()
    return tex(R, f"swatch_{corrected}", lambda: ov.texture_panel(400, 400, draw, bg="#FFFFFF"))


def chart_tex(R, progress=1.0):
    def draw(ctx, text):
        ctx.set_source_rgba(0.95, 0.92, 0.95, 1); ctx.set_line_width(2)
        for i in range(6):
            ctx.move_to(60, 60 + i * 70); ctx.line_to(560, 60 + i * 70); ctx.stroke()
        ctx.set_source_rgba(0.85, 0.31, 0.51, 1); ctx.set_line_width(10); ctx.set_line_cap(1)
        pts = [(60 + k * 25, 400 - 260 * (1 - math.exp(-k / 9.0)) - 8 * math.sin(k / 2.5)) for k in range(21)]
        n = max(2, int(len(pts) * progress))
        ctx.move_to(*pts[0])
        for p in pts[1:n]: ctx.line_to(*p)
        ctx.stroke()
        text((310, 460), "Grafik pertumbuhan (ilustrasi)", size=26, weight=800, color="#8A5A70", anchor="mm")
    return tex(R, f"chart_{int(progress * 20)}", lambda: ov.texture_panel(620, 500, draw, bg="#FFFFFF"))


# ===================================================================== sets
def light_shaft(pos, w, h, strength=0.25, tilt=0.55):
    m = prop("card")
    return item(m, chain(T(*pos), Ry(0.35), Rx(-tilt), S(w, h, 1)), color="#FFFFFF", unlit=True, emissive=(strength, strength * 0.9, strength * 0.75), alpha=0.25, additive=True, no_shadow=True)


def room(kind="clinic", t=0.0, window=True, extra=True):
    """Interior set. kind: clinic | home | nursery | consult."""
    floor, wall = prop("floor"), prop("wall")
    wall_col = dict(clinic="#E7EEF0", consult="#EEE3F4", home="#F6DCE3", nursery="#F4E6EC")[kind]
    side_col = dict(clinic="#DCE7EA", consult="#E4D6EE", home="#F1CFD9", nursery="#EEDCE4")[kind]
    floor_col = dict(clinic="#D7C7BE", consult="#D9C4BC", home="#D8B49B", nursery="#E2CBBF")[kind]
    it = [item(floor, T(0, 0, 0), color=floor_col, rough=0.85, spec=0.08),
          item(wall, T(0, 3, -1.8), color=wall_col, rough=0.95, spec=0.02),
          item(wall, chain(T(-2.6, 3, 0), Ry(np.pi / 2)), color=side_col, rough=0.95, spec=0.02),
          item(wall, chain(T(2.6, 3, 0), Ry(-np.pi / 2)), color=side_col, rough=0.95, spec=0.02),
          item(prop("box"), chain(T(0, 0.06, -1.78), S(14, 0.12, 0.04)), color="#FFFFFF", rough=0.5)]
    if window:
        it += [item(prop("window"), T(-1.2, 1.75, -1.76)),
               item(prop("card"), chain(T(-1.2, 1.75, -1.79), S(1.2, 1.4, 1)), color="#FFFFFF", unlit=True, emissive=(2.2, 2.1, 1.9)),
               item(prop("curtain"), T(-2.0, 1.7, -1.7), color="#F4B6C9" if kind == "home" else "#CFE6E6", rough=0.9),
               item(prop("curtain"), T(-0.4, 1.7, -1.7), color="#F4B6C9" if kind == "home" else "#CFE6E6", rough=0.9),
               light_shaft((-0.9, 1.2, -1.0), 1.3, 2.6, 0.16)]
    if extra:
        it += [item(prop("plant"), T(1.9, 0, -1.4))]
        it += [item(prop("card"), chain(T(1.0, 1.8, -1.77), S(0.55, 0.6, 1)), tex=poster_tex(None, "x") if False else None, color="#FFFFFF")] if False else []
    return it


def room_posters(R, kind):
    out = []
    if kind in ("clinic", "consult"):
        out.append(item(prop("card"), chain(T(0.9, 1.75, -1.77), S(0.55, 0.6, 1)), tex=poster_tex(R, "baby"), color="#FFFFFF", rough=0.7))
        out.append(item(prop("card"), chain(T(1.6, 1.75, -1.77), S(0.55, 0.6, 1)), tex=poster_tex(R, "hands"), color="#FFFFFF", rough=0.7))
    else:
        out.append(item(prop("card"), chain(T(1.1, 1.8, -1.77), S(0.6, 0.65, 1)), tex=poster_tex(R, "edu"), color="#FFFFFF", rough=0.7))
    return out


def env_room(**kw):
    e = dict(shadow_center=(0, 0.9, -0.3), shadow_radius=2.8, bg_top="#F6E7EC", bg_bottom="#EED9E1")
    e.update(kw); return e


def env_studio(top="#3A2140", bottom="#1E1226", glow=(0.22, 0.10, 0.18), **kw):
    e = dict(bg_top=top, bg_bottom=bottom, bg_glow=glow, bg_glow_pos=(0.5, 0.55), bg_glow_r=0.5, shadow=False,
             key_col=(1.3, 1.15, 1.05), fill_col=(0.35, 0.25, 0.45), sky_col=(0.22, 0.18, 0.28), ground_col=(0.10, 0.07, 0.10),
             rim_col=(0.6, 0.45, 0.75), bloom=0.35, bloom_thresh=1.1, vignette=0.42)
    e.update(kw); return e


def env_soft_studio(**kw):
    e = dict(bg_top="#FBEFF4", bg_bottom="#F0D7E1", bg_glow=(0.08, 0.05, 0.07), shadow=True, shadow_center=(0, 0.2, 0), shadow_radius=1.4,
             key_col=(1.45, 1.3, 1.15), bloom=0.12)
    e.update(kw); return e


# ===================================================================== characters in action
MOM = None; NURSE = None; DOC = None; BABY = None; RES = None


def cast():
    global MOM, NURSE, DOC, BABY, RES
    if MOM is None:
        MOM = Person("mom"); NURSE = Person("nurse"); DOC = Person("doctor"); BABY = Baby(); RES = Person("researcher")
    return MOM, NURSE, DOC, BABY


def mom_with_baby(M, t, seated=True, look=None, yellow=0.0, awake=False, rock=True, head_pitch=0.25):
    mom, _, _, baby = cast()
    sway = 0.03 * math.sin(t * 1.3) if rock else 0.0
    out = mom.pose(chain(M, Ry(sway)), seated=seated, t=t, arms="cradle", look=look, head_pitch=head_pitch if look is None else 0.0)
    dy = -0.36 if seated else 0.0
    bM = chain(M, Ry(sway), T(0.03, 0.99 + dy + 0.02, 0.2), Ry(-np.pi / 2 + 0.25), Rz(-0.55), Rx(0.15), S(0.62))
    out += baby.pose(bM, t=t, awake=awake, skin_yellow=yellow, sclera_yellow=yellow, wiggle=0.6)
    return out, bM


def baby_in_bassinet(pos, t, yellow=0.0, awake=False, rot=0.0):
    _, _, _, baby = cast()
    M = chain(T(*pos), Ry(rot))
    it = [item(prop("bassinet"), chain(M, T(0, 0.62, 0))), item(prop("mattress"), chain(M, T(0, 0.67, 0)), color="#FFFFFF", rough=0.9)]
    it += baby.pose(chain(M, T(0, 0.775, -0.04), S(0.85)), t=t, awake=awake, skin_yellow=yellow, sclera_yellow=yellow)
    return it


def talk_amt(t, speaking=True):
    if not speaking: return 0.0
    return max(0.0, 0.55 * (0.5 + 0.5 * math.sin(t * 11.0)) * (0.6 + 0.4 * math.sin(t * 3.1)))


# ===================================================================== micro / organ scenes
def vessel(t, u, stage="flow", rbc_n=26, R=None):
    """Inside a blood vessel. stage: flow | break | travel."""
    tunnel = get("tunnel", lambda: lathe([(0.62, -6), (0.62, 6)], 64))
    it = [item(tunnel, chain(Rx(np.pi / 2)), color="#C2455A", rough=0.45, spec=0.35, sss=0.8, wrap=0.6)]
    rbc = prop("rbc"); sph = prop("small_sphere")
    rng = np.random.default_rng(5)
    for k in range(rbc_n):
        z0 = rng.uniform(-6, 6); r = rng.uniform(0.05, 0.42); a = rng.uniform(0, 2 * np.pi); spd = rng.uniform(0.6, 1.0)
        z = ((z0 + t * 1.1 * spd + 6) % 12) - 6
        x, y = r * math.cos(a + t * 0.2), r * math.sin(a + t * 0.2)
        rot = chain(Rx(rng.uniform(0, 3) + t * 0.6 * spd), Rz(rng.uniform(0, 3)))
        it.append(item(rbc, chain(T(x, y, z), rot), color="#E0344A", rough=0.35, spec=0.45, sss=1.0, wrap=0.5))
    anchors = {}
    if stage in ("break", "travel"):
        # one highlighted cell breaks into heme particles that turn yellow-orange (bilirubin)
        c = np.array([0.05, 0.0, 0.6], np.float32)
        k = sm((u - 0.15) / 0.4) if stage == "break" else 1.0
        if k < 0.98:
            it.append(item(rbc, chain(T(*c), Rx(0.5 + t * 0.3), S(1 - 0.6 * k)), color="#F05A6E", rough=0.3, spec=0.5, sss=1.0, emissive=(0.25 * k, 0.05 * k, 0.05 * k)))
        for j in range(16):
            d = np.array([math.sin(j * 2.4), math.cos(j * 1.7), math.sin(j * 0.9)], np.float32)
            p = c + d * (0.05 + 0.45 * k) + (np.array([0, 0, 1.6 * (u - 0.5)], np.float32) if stage == "travel" else 0)
            col = lerp(hexrgb("#E8613C"), hexrgb("#F6C23A"), sm(k * 1.3 - 0.2))
            it.append(item(sph, chain(T(*p), S(0.045)), color=tuple(col), rough=0.3, spec=0.6, emissive=(0.9 * k, 0.6 * k, 0.1 * k)))
        anchors["particle"] = c + np.array([0.3, 0.25, 0.0], np.float32)
    return it, anchors


def liver_scene(t, u, mode="arrive"):
    liver = prop("liver"); gb = prop("gallbladder"); sph = prop("small_sphere")
    rot = 0.15 * math.sin(t * 0.3)
    LM = chain(T(0, 0.0, 0), Ry(-0.35 + rot), Rx(0.12))
    it = [item(liver, LM, color="#B9584E", rough=0.42, spec=0.4, sss=0.7, wrap=0.55),
          item(gb, chain(LM, T(0.05, -0.18, 0.16), Rz(0.5)), color="#8DB04A", rough=0.35, spec=0.5, sss=0.5)]
    # particles arriving / being processed
    for j in range(22):
        ph = (j * 0.137 + t * 0.18) % 1.0
        if mode == "arrive":
            a = j * 0.7
            p = lerp(np.array([1.4 * math.cos(a), 0.9 * math.sin(a * 1.3), 0.8], np.float32), np.array([0.0, 0.05, 0.15], np.float32), sm(ph))
            col = "#F6C23A"; e = (0.9, 0.6, 0.1)
        else:
            a = j * 0.9
            p = np.array([0.25 * math.cos(a + t), 0.1 + 0.1 * math.sin(a * 2 + t), 0.28], np.float32)
            done = (j / 22) < u
            col = "#9BC73C" if done else "#F6C23A"; e = (0.35, 0.8, 0.15) if done else (0.9, 0.6, 0.1)
        it.append(item(sph, chain(T(*p), S(0.035)), color=col, rough=0.3, emissive=e))
    return it, dict(liver=np.array([-0.2, 0.25, 0.2], np.float32), gall=np.array([0.05, -0.18, 0.2], np.float32))


def cells_scene(t, u):
    """Hepatocytes (hexagonal cells) with bilirubin particles being 'processed' (yellow -> green)."""
    hexm = get("hexcell", lambda: cylinder(0.32, 0.5, 6))
    nuc = prop("small_sphere"); sph = prop("small_sphere")
    it = []
    for i in range(-2, 3):
        for j in range(-2, 3):
            x = i * 0.58 + (0.29 if j % 2 else 0); z = j * 0.5
            it.append(item(hexm, chain(T(x, 0, z), Ry(np.pi / 6)), color="#D27A6C", rough=0.5, spec=0.25, sss=0.8))
            it.append(item(nuc, chain(T(x, 0.27, z), S(0.09)), color="#8E3A52", rough=0.4))
    for k in range(18):
        a = k * 0.83 + t * 0.6
        p = np.array([0.9 * math.cos(a), 0.45 + 0.08 * math.sin(a * 3), 0.6 * math.sin(a)], np.float32)
        done = (k / 18) < sm((u - 0.2) / 0.6)
        it.append(item(sph, chain(T(*p), S(0.05)), color="#9BC73C" if done else "#F6C23A", rough=0.3, emissive=(0.35, 0.8, 0.15) if done else (0.9, 0.6, 0.1)))
    return it, dict(cell=np.array([0.0, 0.3, 0.0], np.float32))


def gut_scene(t, u):
    """Liver -> bile duct -> intestine, particles flow along the path and leave."""
    liver = prop("liver"); sph = prop("small_sphere")
    path = [(-0.2, 0.9, 0), (0.1, 0.55, 0.05), (0.15, 0.25, 0.1), (0.0, 0.0, 0.1)]
    duct = get("duct", lambda: tube(path, 0.035, 12))
    coil = []
    for k in range(260):
        a = k / 260 * 5 * np.pi
        coil.append((0.38 * math.sin(a) * (1 - k / 600), -0.1 - k / 260 * 1.0, 0.3 * math.cos(a)))
    gut = get("gut", lambda: tube(coil, 0.07, 14))
    it = [item(liver, chain(T(-0.3, 1.05, 0), S(0.6), Ry(-0.4)), color="#B9584E", rough=0.42, spec=0.4, sss=0.7),
          item(duct, T(0, 0, 0), color="#8DB04A", rough=0.35, spec=0.4, sss=0.4),
          item(gut, T(0, 0, 0), color="#E9A3A0", rough=0.45, spec=0.3, sss=0.9, wrap=0.6)]
    full = path + coil[::8]
    full = np.array(full, np.float32)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(full, axis=0), axis=1))]
    Ltot = seg[-1]
    for j in range(24):
        s = ((j / 24) + t * 0.09) % 1.0 * Ltot
        i = int(np.searchsorted(seg, s)) - 1; i = max(0, min(i, len(full) - 2))
        w = (s - seg[i]) / (seg[i + 1] - seg[i] + 1e-9); p = full[i] * (1 - w) + full[i + 1] * w
        it.append(item(sph, chain(T(*p), S(0.03)), color="#9BC73C", rough=0.3, emissive=(0.35, 0.75, 0.15)))
    return it, dict(duct=np.array([0.12, 0.4, 0.1], np.float32), gut=np.array([0.3, -0.5, 0.25], np.float32))


def molecule(t, u, mode="absorb"):
    """Stylised bilirubin: four rings on a chain. mode absorb: blue light rays; it 'flexes' into a new shape."""
    ring = get("ring5", lambda: torus(0.16, 0.035, 5, 10))
    sph = prop("small_sphere")
    it = []
    flex = sm((u - 0.35) / 0.4) if mode == "absorb" else 0.0
    pts = []
    for k in range(4):
        x = (k - 1.5) * 0.42
        y = 0.12 * math.sin(k * 1.7) + (0.25 * flex if k >= 2 else 0)
        rot = chain(Rx(np.pi / 2), Rz(k * 0.6 + (1.2 * flex if k == 3 else 0)))
        pts.append((x, y, 0))
        col = lerp(hexrgb("#F6C23A"), hexrgb("#F49A3A"), flex) if mode == "absorb" else hexrgb("#F6C23A")
        it.append(item(ring, chain(Ry(t * 0.35), T(x, y, 0), rot), color=tuple(col), rough=0.3, spec=0.7, emissive=(0.3, 0.2, 0.02)))
    for a, b in zip(pts[:-1], pts[1:]):
        it.append(item(get("bond", lambda: cylinder(0.025, 1.0, 10)), chain(Ry(t * 0.35), T(*(np.array(a) + np.array(b)) / 2), look_rot(np.array(b) - np.array(a)), S(1, np.linalg.norm(np.array(b) - np.array(a)), 1)), color="#E8E0F0", rough=0.3))
    if mode == "absorb":
        for r in range(7):
            ph = (r * 0.21 + t * 0.7) % 1.0
            p = np.array([(r - 3) * 0.28, 1.6 - 1.4 * ph, 0.3], np.float32)
            it.append(item(get("ray", lambda: cylinder(0.015, 0.4, 8)), T(*p), color="#7FA8FF", unlit=True, emissive=(0.6, 1.0, 3.0), alpha=0.85 * (1 - ph), additive=True))
    return it, dict(mol=np.array([0.6, 0.2, 0.0], np.float32))


# ===================================================================== diagram scenes
def timeline_bar(t, u, marker_to=24, highlight=(0, 24)):
    bar = get("tl_bar", lambda: rounded_box(3.0, 0.08, 0.16, 0.04, 64))
    tick = get("tl_tick", lambda: rounded_box(0.05, 0.22, 0.05, 0.02, 24))
    zone = get("tl_zone", lambda: rounded_box(1.0, 0.1, 0.2, 0.05, 48))
    it = [item(bar, T(0, 0, 0), color="#F4DDE6", rough=0.5, spec=0.2)]
    x_of = lambda h: -1.5 + 3.0 * h / 72.0
    a, b = highlight
    it.append(item(zone, chain(T((x_of(a) + x_of(b)) / 2, 0.01, 0), S((x_of(b) - x_of(a)), 1.1, 1.1)), color="#D94F83", rough=0.4, spec=0.3, emissive=(0.25, 0.04, 0.1)))
    for h in (0, 24, 48, 72):
        it.append(item(tick, T(x_of(h), 0.12, 0), color="#542137", rough=0.5))
    mk = x_of(marker_to * sm(u * 1.3))
    it.append(item(prop("sphere"), chain(T(mk, 0.2, 0), S(0.09)), color="#F2B33D", rough=0.3, spec=0.6, emissive=(0.8, 0.5, 0.1)))
    anchors = {f"h{h}": np.array([x_of(h), 0.25, 0], np.float32) for h in (0, 24, 48, 72)}
    anchors["marker"] = np.array([mk, 0.3, 0], np.float32)
    return it, anchors


def badges(R, t, u, icons, radius=0.9, y=0.0, arc=1.6, colors=None, pop=True, spin=True, z=0.0, size=0.26):
    disc = prop("disc_badge"); out = []; anchors = {}
    n = len(icons)
    for k, name in enumerate(icons):
        a = -arc / 2 + arc * (k / max(1, n - 1)) if n > 1 else 0
        x = radius * math.sin(a); zz = z + radius * (math.cos(a) - 1) * 0.6
        s = sm((u * (n + 2) - k) / 1.2) if pop else 1.0
        if s <= 0.01: continue
        col = (colors or ["#FFFFFF"])[k % len(colors or ["#FFFFFF"])]
        yb = y + 0.04 * math.sin(t * 2 + k)
        M = chain(T(x, yb, zz), Ry(-a * 0.5 + (0.15 * math.sin(t + k) if spin else 0)), Rx(np.pi / 2), S(size * s, 1, size * s))
        out.append(item(disc, M, color=col, rough=0.35, spec=0.35))
        face = prop("card")
        out.append(item(face, chain(T(x, yb, zz + 0.016 * 1), Ry(-a * 0.5 + (0.15 * math.sin(t + k) if spin else 0)), T(0, 0, 0.02), S(size * 1.75 * s)), tex=icon_tex(R, name), color="#FFFFFF", rough=0.5, alpha=0.999))
        anchors[name] = np.array([x, yb - size - 0.05, zz], np.float32)
    return out, anchors


def card3d(R, texture, M, w, h, glow=0.0, rough=0.6):
    out = [item(get("card_back", lambda: rounded_box(1.0, 1.0, 0.03, 0.02, 40)), chain(M, T(0, 0, -0.02), S(w * 1.02, h * 1.02, 1)), color="#FFFFFF", rough=0.5)]
    out.append(item(prop("card"), chain(M, S(w, h, 1)), tex=texture, color="#FFFFFF", rough=rough, tex_emissive=glow))
    return out


def phone(R, M, mode="camera", flash=0.0):
    body = prop("phone")
    out = [item(body, M, color="#2A2632", rough=0.25, spec=0.8)]
    out.append(item(prop("card"), chain(M, T(0, 0, 0.0052), S(0.068, 0.146, 1)), tex=phone_screen_tex(R, mode), color="#FFFFFF", tex_emissive=1.3, rough=0.2))
    if flash > 0:
        out.append(item(prop("small_sphere"), chain(M, T(0.022, 0.062, -0.006), S(0.006)), color="#FFFFFF", unlit=True, emissive=(4 * flash, 4 * flash, 3.6 * flash)))
    return out


def face_model(variant="none", M=np.eye(4), skin="#F3C7AE"):
    name = {"none": "face", "uni": "face_uni", "bi": "face_bi"}[variant]
    m = prop(name)
    eye = get("face_eye", lambda: ellipsoid(0.028, 0.016, 0.01, 16, 10))
    out = [item(m, M, color=skin, rough=0.5, spec=0.2, sss=0.9, wrap=0.55)]
    for sx in (-1, 1):
        out.append(item(eye, chain(M, T(sx * 0.12, 0.08, 0.3), Ry(sx * 0.35)), color="#7A4A44", rough=0.6))
    return out


def palate_model(cleft=False, M=np.eye(4)):
    m = prop("palate_cleft" if cleft else "palate")
    return [item(m, M, color="#F2A3AE", rough=0.45, spec=0.35, sss=0.9, wrap=0.6)]


def helix_scene(t, u, M=np.eye(4)):
    h = prop("helix")
    return [item(h, chain(M, Ry(t * 0.6)), color="#FFFFFF", rough=0.3, spec=0.6)]


def mouth_cutaway(t, u, cleft=True):
    """Sagittal schematic of an infant mouth: nasal cavity above, palate shelf, tongue, lips. Particles show milk path."""
    def f(p):
        head = sd_ellipsoid(p, (0, 0, 0), (0.55, 0.5, 0.12))
        cav = sd_ellipsoid(p, (0.08, -0.06, 0), (0.36, 0.18, 0.2))
        nasal = sd_ellipsoid(p, (0.05, 0.2, 0), (0.3, 0.1, 0.2))
        d = smax(head, -cav, 0.03); d = smax(d, -nasal, 0.03)
        return d
    key = "mouth_cut_c" if cleft else "mouth_cut"
    shell = get(key + "_shell", lambda: sdf_mesh(f, (-0.6, -0.55, -0.14), (0.6, 0.55, 0.14), 96))
    def g(p):
        shelf = sd_box(p, (0.1, 0.085, 0), (0.3, 0.025, 0.11), 0.02)
        if cleft:
            shelf = smax(shelf, -sd_box(p, (0.02, 0.085, 0), (0.08, 0.06, 0.2), 0.0), 0.01)
        return shelf
    pal = get(key + "_pal", lambda: sdf_mesh(g, (-0.25, 0.0, -0.14), (0.45, 0.17, 0.14), 64))
    tongue = get("tongue", lambda: ellipsoid(0.26, 0.08, 0.09, 32, 16))
    it = [item(shell, T(0, 0, 0), color="#F3C1AE", rough=0.55, spec=0.2, sss=0.8),
          item(pal, T(0, 0, 0), color="#E7808F", rough=0.4, spec=0.35, sss=0.6),
          item(tongue, chain(T(0.12, -0.17, 0), Rz(0.08)), color="#E07A86", rough=0.45, spec=0.3, sss=0.8)]
    sph = prop("small_sphere")
    for j in range(14):
        ph = (j / 14 + t * 0.35) % 1.0
        p = lerp(np.array([-0.55, -0.05, 0.02]), np.array([0.25, -0.05, 0.02]), ph)
        if cleft and ph > 0.45:
            p = p + np.array([0, 0.22 * sm((ph - 0.45) / 0.3), 0])
        it.append(item(sph, chain(T(*p), S(0.022)), color="#FFFFFF", rough=0.2, spec=0.6, emissive=(0.4, 0.4, 0.4)))
    return it, dict(palate=np.array([0.05, 0.1, 0.1], np.float32), lip=np.array([-0.5, -0.05, 0.1], np.float32))


def feeding_table(R, t, u, tools=("bottle_special", "bottle", "cup", "spoon", "syringe")):
    tab = get("feed_table", lambda: rounded_box(1.5, 0.06, 0.7, 0.03, 64))
    it = [item(tab, T(0, -0.03, 0), color="#F4E6EE", rough=0.6, spec=0.15)]
    anchors = {}
    n = len(tools)
    for k, name in enumerate(tools):
        x = -0.55 + 1.1 * k / max(1, n - 1)
        s = sm((u * (n + 1.5) - k * 0.9) / 1.0)
        if s < 0.01: continue
        if name.startswith("bottle"):
            M = chain(T(x, 0, 0), S(1.6 * s))
        elif name == "cup":
            M = chain(T(x, 0, 0), S(1.8 * s))
        elif name == "spoon":
            M = chain(T(x, 0.012, 0.05), Ry(0.6), S(1.8 * s))
        else:
            M = chain(T(x, 0.03, 0.05), Ry(0.9), S(1.8 * s))
        col = {"cup": "#BFE0D4", "spoon": "#D6C9F2"}.get(name, "#FFFFFF")
        it.append(item(prop(name), M, color=col, rough=0.35, spec=0.5))
        anchors[name] = np.array([x, 0.35, 0.0], np.float32)
    return it, anchors


def desk_topdown(R, t, u, objs=("kia", "notes", "phone", "calendar")):
    tab = get("desk_top", lambda: rounded_box(1.6, 0.05, 1.0, 0.03, 64))
    it = [item(tab, T(0, -0.025, 0), color="#E9D2C4", rough=0.6, spec=0.15)]
    pos = dict(kia=(-0.42, 0.012, -0.1), notes=(0.1, 0.006, 0.12), phone=(0.5, 0.008, -0.18), calendar=(0.28, 0.004, -0.28))
    anchors = {}
    for k, o in enumerate(objs):
        s = sm((u * (len(objs) + 1.5) - k * 0.9) / 0.8)
        if s < 0.01: continue
        x, y, z = pos[o]
        drop = (1 - s) * 0.25
        if o == "kia":
            M = chain(T(x, y + drop, z), Ry(0.2), Rx(-np.pi / 2))
            it += card3d(R, kia_book_tex(R), M, 0.32, 0.44)
        elif o == "notes":
            M = chain(T(x, y + drop, z), Ry(-0.15), Rx(-np.pi / 2))
            it += card3d(R, calendar_tex(R, filled=int(4 + 10 * u)), M, 0.4, 0.4)
        elif o == "phone":
            M = chain(T(x, y + 0.01 + drop, z), Ry(0.4), Rx(-np.pi / 2), S(2.2))
            it += phone(R, M, "notes")
        elif o == "calendar":
            M = chain(T(x, y + drop, z), Ry(0.5), Rx(-np.pi / 2))
            it += card3d(R, report_tex(R, None), M, 0.3, 0.44)
        anchors[o] = np.array([x, 0.1, z], np.float32)
    return it, anchors


def photolamp_set(t, u, on=1.0):
    it = room("nursery", t)
    lamp = prop("photolamp")
    it.append(item(lamp, T(0.0, 0, -0.62)))
    glow = on * (0.85 + 0.15 * math.sin(t * 2))
    it.append(item(prop("card"), chain(T(0.0, 1.415, 0.0), Rx(np.pi / 2), S(0.44, 0.3, 1)), color="#9EC3FF", unlit=True, emissive=(0.9 * glow, 1.4 * glow, 4.0 * glow)))
    it.append(item(prop("card"), chain(T(0.0, 1.05, 0.0), Rx(np.pi / 2.0), S(0.6, 0.45, 1)), color="#9EC3FF", unlit=True, emissive=(0.05 * glow, 0.08 * glow, 0.25 * glow), alpha=0.35, additive=True))
    it += baby_in_bassinet((0, 0, 0), t, yellow=0.25)
    return it
