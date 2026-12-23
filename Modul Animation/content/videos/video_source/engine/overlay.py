"""2D overlays for the videos: on-screen text cards, labels with leader lines, title and end cards, vector icons.
Text uses Nunito (SIL OFL 1.1), the typeface of the DTK-BABY app. Shapes use cairo (anti-aliased)."""
import os, math, numpy as np, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "Nunito.ttf")
_FONTS = {}


def font(size, weight=800):
    k = (size, weight)
    if k not in _FONTS:
        f = ImageFont.truetype(FONT, size)
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
        _FONTS[k] = f
    return _FONTS[k]


def hexrgba(h, a=1.0):
    h = h.lstrip("#"); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(a * 255))


def wrap(text, f, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def _surface(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); return s, cairo.Context(s)


def _to_rgba(s):
    w, h = s.get_width(), s.get_height()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(h, s.get_stride() // 4, 4)[:, :w].copy()
    # cairo ARGB32 premultiplied BGRA -> straight RGBA
    b, g, r, al = a[..., 0].astype(np.float32), a[..., 1].astype(np.float32), a[..., 2].astype(np.float32), a[..., 3].astype(np.float32)
    k = np.where(al > 0, 255.0 / np.maximum(al, 1), 0)
    return np.stack([np.clip(r * k, 0, 255), np.clip(g * k, 0, 255), np.clip(b * k, 0, 255), al], -1).astype(np.uint8)


def rounded(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); ctx.close_path()


def text_card(text, max_w=600, size=34, weight=850, fg="#542137", bg="#FFFFFF", bg_a=0.9, pad=(28, 20), radius=26,
              tag=None, tag_bg="#D94F83", tag_fg="#FFFFFF", shadow=True, align="center"):
    f = font(size, weight); lines = wrap(text, f, max_w - 2 * pad[0])
    lh = int(size * 1.28)
    tw = int(max(f.getlength(l) for l in lines)) + 2 * pad[0]
    th = lh * len(lines) + 2 * pad[1]
    tag_h = 0
    if tag:
        tf = font(int(size * 0.5), 900); tag_w = int(tf.getlength(tag.upper())) + 26; tag_h = int(size * 0.5 * 1.8)
        tw = max(tw, tag_w + 2)
    W, H = tw + 20, th + tag_h + (10 if tag else 0) + 24
    s, ctx = _surface(W, H)
    y0 = 6 + (tag_h + 10 if tag else 0)
    if shadow:
        for i in range(6):
            ctx.set_source_rgba(0.33, 0.13, 0.22, 0.035)
            rounded(ctx, 10 - i * 0.5, y0 + 6 - i * 0.2, tw + i, th + i, radius + i); ctx.fill()
    r, g, b, _ = hexrgba(bg)
    ctx.set_source_rgba(r / 255, g / 255, b / 255, bg_a); rounded(ctx, 10, y0, tw, th, radius); ctx.fill()
    if tag:
        r, g, b, _ = hexrgba(tag_bg)
        x_tag = 10 + (tw - tag_w) / 2 if align == "center" else 10
        ctx.set_source_rgba(r / 255, g / 255, b / 255, 1.0); rounded(ctx, x_tag, 4, tag_w, tag_h, tag_h / 2); ctx.fill()
    img = Image.fromarray(_to_rgba(s), "RGBA"); d = ImageDraw.Draw(img)
    if tag:
        x_tag = 10 + (tw - tag_w) / 2 if align == "center" else 10
        d.text((x_tag + tag_w / 2, 4 + tag_h / 2), tag.upper(), font=tf, fill=hexrgba(tag_fg), anchor="mm")
    for i, l in enumerate(lines):
        y = y0 + pad[1] + i * lh + lh / 2
        if align == "center":
            d.text((10 + tw / 2, y), l, font=f, fill=hexrgba(fg), anchor="mm")
        else:
            d.text((10 + pad[0], y), l, font=f, fill=hexrgba(fg), anchor="lm")
    return np.array(img)


_PILLS = {}


def pill(text, size=24, fg="#FFFFFF", bg="#542137", bg_a=0.92, weight=850):
    k = (text, size, fg, bg, bg_a, weight)
    if k in _PILLS: return _PILLS[k]
    _PILLS[k] = _pill(text, size, fg, bg, bg_a, weight); return _PILLS[k]


def _pill(text, size, fg, bg, bg_a, weight):
    f = font(size, weight); w = int(f.getlength(text)) + 34; h = int(size * 1.75)
    s, ctx = _surface(w + 8, h + 8)
    r, g, b, _ = hexrgba(bg); ctx.set_source_rgba(r / 255, g / 255, b / 255, bg_a); rounded(ctx, 4, 4, w, h, h / 2); ctx.fill()
    img = Image.fromarray(_to_rgba(s), "RGBA"); ImageDraw.Draw(img).text((4 + w / 2, 4 + h / 2), text, font=f, fill=hexrgba(fg), anchor="mm")
    return np.array(img)


def blit(frame, rgba, x, y, alpha=1.0, scale=1.0):
    """Alpha-composite rgba (uint8) onto frame (uint8 HxWx3) with top-left at (x, y)."""
    if alpha <= 0.003: return frame
    if abs(scale - 1.0) > 1e-3:
        h, w = rgba.shape[:2]
        rgba = np.array(Image.fromarray(rgba).resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS))
    h, w = rgba.shape[:2]; H, W = frame.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return frame
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)
    a = src[..., 3:4] / 255.0 * alpha
    dst = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = (dst * (1 - a) + src[..., :3] * a + 0.5).astype(np.uint8)
    return frame


def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)


def card_anim(frame, card, t, dur, y=150, fade=0.45, slide=28):
    """Show a card centred horizontally from t=0 to dur with fade/slide in and out."""
    a = ease(t / fade) * ease((dur - t) / fade)
    dy = (1 - ease(t / fade)) * slide
    H, W = frame.shape[:2]
    return blit(frame, card, (W - card.shape[1]) / 2, y + dy, a)


def leader_label(frame, text, anchor, label_pos, t=1.0, size=24, color="#542137", line="#FFFFFF"):
    """Label pill at label_pos (px) with a leader line to anchor (px). Drawn with OpenCV (fast, anti-aliased)."""
    import cv2
    if anchor is None: return frame
    a = ease(t)
    if a <= 0.01: return frame
    p = pill(text, size=size, bg=color)
    ax, ay = int(anchor[0]), int(anchor[1]); lx, ly = int(label_pos[0]), int(label_pos[1])
    if a > 0.98:
        cv2.line(frame, (ax, ay), (lx, ly), (255, 255, 255), 3, cv2.LINE_AA)
        cv2.circle(frame, (ax, ay), 7, (255, 255, 255), -1, cv2.LINE_AA)
        r, g, b, _ = hexrgba(color); cv2.circle(frame, (ax, ay), 4, (r, g, b), -1, cv2.LINE_AA)
    else:
        x0, y0 = max(0, min(ax, lx) - 10), max(0, min(ay, ly) - 10)
        x1, y1 = min(frame.shape[1], max(ax, lx) + 10), min(frame.shape[0], max(ay, ly) + 10)
        if x1 > x0 and y1 > y0:
            roi = frame[y0:y1, x0:x1].copy()
            cv2.line(roi, (ax - x0, ay - y0), (lx - x0, ly - y0), (255, 255, 255), 3, cv2.LINE_AA)
            cv2.circle(roi, (ax - x0, ay - y0), 7, (255, 255, 255), -1, cv2.LINE_AA)
            frame[y0:y1, x0:x1] = cv2.addWeighted(roi, a, frame[y0:y1, x0:x1], 1 - a, 0)
    return blit(frame, p, lx - p.shape[1] / 2, ly - p.shape[0] / 2, a)


def pill_at(frame, text, x, y, a=1.0, size=24, bg="#542137", fg="#FFFFFF"):
    if a <= 0.01: return frame
    p = pill(text, size=size, bg=bg, fg=fg)
    return blit(frame, p, x - p.shape[1] / 2, y - p.shape[0] / 2, ease(a))


# ---------------------------------------------------------------- icons (vector, for textures and overlays)
def icon(name, size=256, fg="#542137", bg=None, ring=None):
    s, ctx = _surface(size, size)
    k = size / 256.0; ctx.scale(k, k)
    def col(h, a=1.0):
        r, g, b, _ = hexrgba(h); ctx.set_source_rgba(r / 255, g / 255, b / 255, a)
    if bg:
        col(bg); ctx.arc(128, 128, 124, 0, 2 * math.pi); ctx.fill()
    if ring:
        col(ring); ctx.set_line_width(10); ctx.arc(128, 128, 116, 0, 2 * math.pi); ctx.stroke()
    col(fg); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if name == "thermo":
        rounded(ctx, 112, 48, 32, 120, 16); ctx.stroke(); ctx.arc(128, 180, 28, 0, 2 * math.pi); ctx.fill()
        ctx.move_to(128, 160); ctx.line_to(128, 100); ctx.stroke()
    elif name == "breath":
        for i, r in enumerate((40, 64, 88)):
            ctx.arc(128, 150, r, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
        ctx.arc(128, 150, 12, 0, 2 * math.pi); ctx.fill()
    elif name == "bottle":
        rounded(ctx, 96, 92, 64, 120, 18); ctx.stroke(); rounded(ctx, 104, 70, 48, 22, 6); ctx.stroke()
        ctx.move_to(118, 70); ctx.curve_to(118, 44, 138, 44, 138, 70); ctx.stroke()
        ctx.move_to(108, 140); ctx.line_to(148, 140); ctx.stroke()
    elif name == "sleepy":
        ctx.arc(128, 132, 70, 0, 2 * math.pi); ctx.stroke()
        for x in (100, 156):
            ctx.arc(x, 124, 14, 0.15 * math.pi, 0.85 * math.pi); ctx.stroke()
        ctx.move_to(112, 166); ctx.line_to(144, 166); ctx.stroke()
        ctx.set_line_width(8); ctx.move_to(176, 54); ctx.line_to(200, 54); ctx.line_to(176, 78); ctx.line_to(200, 78); ctx.stroke()
    elif name == "wave":
        ctx.move_to(40, 128)
        for i in range(8):
            x = 40 + i * 22; ctx.line_to(x + 11, 128 + (-44 if i % 2 == 0 else 44)); ctx.line_to(x + 22, 128)
        ctx.stroke()
    elif name == "cry":
        ctx.arc(110, 128, 56, 0, 2 * math.pi); ctx.stroke()
        for r in (30, 52):
            ctx.arc(170, 128, r, -0.6, 0.6); ctx.stroke()
        ctx.arc(110, 146, 16, 0, math.pi); ctx.stroke()
    elif name == "arch":
        ctx.arc(128, 170, 80, math.pi * 1.1, math.pi * 1.9); ctx.stroke(); ctx.arc(64, 150, 18, 0, 2 * math.pi); ctx.fill()
    elif name == "clock":
        ctx.arc(128, 128, 84, 0, 2 * math.pi); ctx.stroke(); ctx.move_to(128, 128); ctx.line_to(128, 78); ctx.stroke(); ctx.move_to(128, 128); ctx.line_to(164, 148); ctx.stroke()
    elif name == "sun":
        ctx.arc(128, 128, 40, 0, 2 * math.pi); ctx.fill()
        for i in range(8):
            a = i * math.pi / 4; ctx.move_to(128 + 62 * math.cos(a), 128 + 62 * math.sin(a)); ctx.line_to(128 + 92 * math.cos(a), 128 + 92 * math.sin(a)); ctx.stroke()
    elif name == "glass":
        ctx.move_to(84, 70); ctx.line_to(96, 196); ctx.line_to(160, 196); ctx.line_to(172, 70); ctx.stroke(); ctx.move_to(92, 120); ctx.line_to(164, 120); ctx.stroke()
    elif name == "x":
        ctx.set_line_width(26); ctx.move_to(70, 70); ctx.line_to(186, 186); ctx.move_to(186, 70); ctx.line_to(70, 186); ctx.stroke()
    elif name == "check":
        ctx.set_line_width(26); ctx.move_to(64, 132); ctx.line_to(110, 180); ctx.line_to(196, 80); ctx.stroke()
    elif name == "phone":
        rounded(ctx, 84, 40, 88, 176, 18); ctx.stroke(); ctx.arc(128, 190, 8, 0, 2 * math.pi); ctx.fill()
    elif name == "book":
        rounded(ctx, 64, 56, 128, 150, 12); ctx.stroke(); ctx.move_to(92, 96); ctx.line_to(164, 96); ctx.stroke(); ctx.move_to(92, 130); ctx.line_to(150, 130); ctx.stroke()
    elif name == "diaper":
        ctx.move_to(52, 92); ctx.line_to(204, 92); ctx.curve_to(204, 170, 168, 196, 128, 196); ctx.curve_to(88, 196, 52, 170, 52, 92); ctx.close_path(); ctx.stroke()
        ctx.move_to(84, 120); ctx.curve_to(110, 150, 146, 150, 172, 120); ctx.stroke()
    elif name == "drop":
        ctx.move_to(128, 44); ctx.curve_to(170, 104, 192, 136, 192, 160); ctx.arc(128, 160, 64, 0, math.pi); ctx.curve_to(64, 136, 86, 104, 128, 44); ctx.close_path(); ctx.fill()
    elif name == "calendar":
        rounded(ctx, 52, 64, 152, 140, 16); ctx.stroke(); ctx.move_to(52, 104); ctx.line_to(204, 104); ctx.stroke()
        for x in (88, 168): ctx.move_to(x, 46); ctx.line_to(x, 78); ctx.stroke()
        for i in range(3):
            for j in range(2): ctx.arc(92 + i * 36, 136 + j * 36, 8, 0, 2 * math.pi); ctx.fill()
    elif name == "dna":
        for ph in (0, math.pi):
            ctx.move_to(96 + 40 * math.sin(ph), 40)
            for i in range(1, 41):
                y = 40 + i * 4.4; ctx.line_to(128 + 40 * math.sin(i * 0.33 + ph) - 0, y)
            ctx.stroke()
        ctx.set_line_width(8)
        for i in range(0, 41, 6):
            y = 40 + i * 4.4; ctx.move_to(128 + 40 * math.sin(i * 0.33), y); ctx.line_to(128 + 40 * math.sin(i * 0.33 + math.pi), y); ctx.stroke()
    elif name == "leaf":
        ctx.move_to(70, 190); ctx.curve_to(60, 100, 120, 56, 196, 60); ctx.curve_to(192, 140, 150, 196, 70, 190); ctx.close_path(); ctx.stroke(); ctx.move_to(78, 182); ctx.line_to(170, 86); ctx.stroke()
    elif name == "ear":
        ctx.move_to(150, 196); ctx.curve_to(96, 196, 80, 150, 84, 112); ctx.curve_to(88, 60, 176, 52, 180, 110); ctx.curve_to(182, 140, 150, 140, 148, 166); ctx.stroke()
        ctx.move_to(120, 112); ctx.curve_to(120, 92, 150, 92, 150, 114); ctx.stroke()
    elif name == "tooth":
        ctx.move_to(80, 70); ctx.curve_to(80, 40, 176, 40, 176, 70); ctx.curve_to(176, 120, 164, 200, 148, 200); ctx.curve_to(136, 200, 136, 150, 128, 150)
        ctx.curve_to(120, 150, 120, 200, 108, 200); ctx.curve_to(92, 200, 80, 120, 80, 70); ctx.close_path(); ctx.stroke()
    elif name == "speech":
        rounded(ctx, 44, 60, 168, 110, 30); ctx.stroke(); ctx.move_to(92, 170); ctx.line_to(80, 206); ctx.line_to(124, 170); ctx.stroke()
        for x in (92, 128, 164): ctx.arc(x, 115, 9, 0, 2 * math.pi); ctx.fill()
    elif name == "team":
        for x, y, r in ((128, 92, 28), (70, 120, 22), (186, 120, 22)): ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
        ctx.arc(128, 196, 52, math.pi, 2 * math.pi); ctx.fill(); ctx.arc(70, 196, 38, math.pi, 2 * math.pi); ctx.fill(); ctx.arc(186, 196, 38, math.pi, 2 * math.pi); ctx.fill()
    elif name == "heart":
        ctx.move_to(128, 196); ctx.curve_to(40, 140, 52, 60, 104, 66); ctx.curve_to(120, 68, 128, 84, 128, 92); ctx.curve_to(128, 84, 136, 68, 152, 66); ctx.curve_to(204, 60, 216, 140, 128, 196); ctx.close_path(); ctx.fill()
    elif name == "stetho":
        ctx.move_to(84, 50); ctx.curve_to(84, 140, 172, 140, 172, 50); ctx.stroke(); ctx.move_to(128, 118); ctx.curve_to(128, 190, 190, 200, 190, 150); ctx.stroke(); ctx.arc(190, 140, 16, 0, 2 * math.pi); ctx.fill()
    elif name == "hospital":
        rounded(ctx, 56, 80, 144, 124, 10); ctx.stroke(); ctx.set_line_width(20); ctx.move_to(128, 104); ctx.line_to(128, 172); ctx.move_to(94, 138); ctx.line_to(162, 138); ctx.stroke()
    elif name == "chart":
        ctx.move_to(56, 56); ctx.line_to(56, 196); ctx.line_to(204, 196); ctx.stroke(); ctx.move_to(76, 170); ctx.curve_to(110, 150, 140, 120, 196, 74); ctx.stroke()
    elif name == "flash":
        ctx.move_to(140, 40); ctx.line_to(80, 140); ctx.line_to(126, 140); ctx.line_to(112, 216); ctx.line_to(178, 108); ctx.line_to(132, 108); ctx.close_path(); ctx.fill()
    elif name == "flash_off":
        ctx.move_to(140, 40); ctx.line_to(80, 140); ctx.line_to(126, 140); ctx.line_to(112, 216); ctx.line_to(178, 108); ctx.line_to(132, 108); ctx.close_path(); ctx.stroke()
        ctx.set_line_width(14); ctx.move_to(60, 60); ctx.line_to(196, 196); ctx.stroke()
    elif name == "cup":
        ctx.move_to(76, 80); ctx.line_to(92, 196); ctx.line_to(164, 196); ctx.line_to(180, 80); ctx.close_path(); ctx.stroke(); ctx.arc(196, 132, 26, -math.pi / 2, math.pi / 2); ctx.stroke()
    elif name == "spoon":
        ctx.save(); ctx.translate(128, 84); ctx.scale(1, 1.35); ctx.arc(0, 0, 34, 0, 2 * math.pi); ctx.restore(); ctx.stroke(); ctx.move_to(128, 130); ctx.line_to(128, 212); ctx.stroke()
    elif name == "syringe":
        rounded(ctx, 70, 104, 110, 48, 10); ctx.stroke(); ctx.move_to(180, 128); ctx.line_to(206, 128); ctx.stroke(); ctx.move_to(70, 128); ctx.line_to(40, 128); ctx.stroke(); ctx.move_to(40, 104); ctx.line_to(40, 152); ctx.stroke()
    elif name == "eye":
        ctx.move_to(40, 128); ctx.curve_to(80, 64, 176, 64, 216, 128); ctx.curve_to(176, 192, 80, 192, 40, 128); ctx.close_path(); ctx.stroke()
        ctx.arc(128, 128, 30, 0, 2 * math.pi); ctx.fill()
    elif name == "info":
        ctx.arc(128, 128, 90, 0, 2 * math.pi); ctx.stroke(); ctx.arc(128, 84, 11, 0, 2 * math.pi); ctx.fill(); ctx.move_to(128, 118); ctx.line_to(128, 182); ctx.stroke()
    return _to_rgba(s)


def texture_panel(w, h, draw, bg="#FFFFFF"):
    """Make an RGBA texture by calling draw(ctx, pil_draw_fn) on a cairo surface. Returns uint8 HxWx4."""
    s, ctx = _surface(w, h)
    r, g, b, _ = hexrgba(bg); ctx.set_source_rgba(r / 255, g / 255, b / 255, 1); ctx.paint()
    texts = []
    draw(ctx, lambda *a, **k: texts.append((a, k)))
    img = Image.fromarray(_to_rgba(s), "RGBA"); d = ImageDraw.Draw(img)
    for a, k in texts:
        xy, txt = a[0], a[1]
        d.text(xy, txt, font=font(k.get("size", 28), k.get("weight", 800)), fill=hexrgba(k.get("color", "#542137")), anchor=k.get("anchor", "lm"))
    return np.array(img)
