#!/usr/bin/env python3
"""Render 'The World in One Day' - Saturday 28 November 2026.
Draws a 1024x1024 broadsheet-style news summary. All artwork is flat
shapes drawn with PIL - no photos, no external images."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FDIR = os.path.join(HERE, "fonts_r4")

W, H = 1024, 1024
PAPER = (247, 241, 222)
INK = (26, 26, 26)
NAVY = (22, 38, 77)
RED = (177, 30, 36)
GRAY = (110, 108, 100)
LINE = (200, 190, 165)

SERIF = os.path.join(FDIR, "PlayfairDisplay-Black.ttf")
SERIF2 = os.path.join(FDIR, "NotoSerifDisplay-Black.ttf")
SERIF_IT = os.path.join(FDIR, "NotoSerifDisplay-BlackItalic.ttf")
SANS_B = os.path.join(FDIR, "LiberationSans-Bold.ttf")
SANS = os.path.join(FDIR, "LiberationSans-Regular.ttf")
SANS_I = os.path.join(FDIR, "LiberationSans-Italic.ttf")

TAG_COLORS = {
    "CONFIRMED": (46, 125, 50),
    "REPORTED": (217, 123, 0),
    "CLAIM": (177, 30, 36),
    "OFFICIAL": (22, 38, 77),
    "ONGOING": (107, 91, 149),
}


def F(path, size):
    return ImageFont.truetype(path, size)


def fit_font(path, text, max_w, start, minimum=8):
    size = start
    while size > minimum:
        f = F(path, size)
        if f.getlength(text) <= max_w:
            return f
        size -= 1
    return F(path, minimum)


def wrap_text(d, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, text, font, fill, max_w, leading, max_lines=None):
    lines = wrap_text(d, text, font, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        d.text((x, y + i * leading), ln, font=font, fill=fill)
    return y + len(lines) * leading


def draw_rich_wrapped(d, x, y, runs, max_w, leading, max_lines=None):
    """runs: list of (text, font, fill). Wraps words across styles."""
    words = []
    for text, font, fill in runs:
        for w in text.split():
            words.append((w, font, fill))
    lines, cur, cur_w = [], [], 0
    space_w = {}
    for w, font, fill in words:
        sw = d.textlength(" ", font=font)
        ww = d.textlength(w, font=font)
        add = ww if not cur else ww + sw
        if cur and cur_w + add > max_w:
            lines.append(cur)
            cur, cur_w = [(w, font, fill)], ww
        else:
            if cur:
                cur_w += sw
            cur.append((w, font, fill))
            cur_w += ww
    if cur:
        lines.append(cur)
    if max_lines:
        lines = lines[:max_lines]
    for i, line in enumerate(lines):
        cx = x
        for j, (w, font, fill) in enumerate(line):
            if j > 0:
                cx += d.textlength(" ", font=font)
            d.text((cx, y + i * leading), w, font=font, fill=fill)
            cx += d.textlength(w, font=font)
    return y + len(lines) * leading


def tag_pill(d, x, y, tag, h=13):
    f = F(SANS_B, 8)
    tw = d.textlength(tag, font=f)
    w = int(tw) + 10
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=TAG_COLORS[tag])
    d.text((x + 5, y + 2), tag, font=f, fill=(255, 255, 255))
    return w


def kicker_line(d, x, y, kicker, tag, max_w):
    """Kicker left (red bold caps), tag pill right. Returns nothing."""
    f = F(SANS_B, 9)
    tw = tag_pill(d, 0, 0, tag) if False else None
    # measure tag width first
    tf = F(SANS_B, 8)
    tag_w = int(d.textlength(tag, font=tf)) + 10
    kx = x
    avail = max_w - tag_w - 6
    # shrink kicker font if too long
    fs = 9
    while fs > 7 and d.textlength(kicker, font=F(SANS_B, fs)) > avail:
        fs -= 1
    d.text((kx, y), kicker, font=F(SANS_B, fs), fill=RED)
    tag_pill(d, x + max_w - tag_w, y - 1, tag)


# ---------------------------------------------------------------- scenes
def scene_kunar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 222, 196))
    d.rectangle([x, y, x + w, y + int(h * 0.42)], fill=(214, 226, 232))
    d.polygon([(x, y + h * 0.42), (x + w * 0.18, y + h * 0.10),
               (x + w * 0.38, y + h * 0.42)], fill=(139, 150, 128))
    d.polygon([(x + w * 0.30, y + h * 0.42), (x + w * 0.55, y + h * 0.05),
               (x + w * 0.80, y + h * 0.42)], fill=(120, 132, 110))
    d.polygon([(x + w * 0.68, y + h * 0.42), (x + w * 0.88, y + h * 0.14),
               (x + w, y + h * 0.42)], fill=(139, 150, 128))
    d.rectangle([x, y + h * 0.42, x + w, y + h], fill=(196, 178, 140))
    # school: white block, red roof
    sx, sy, sw, sh = x + w * 0.08, y + h * 0.55, w * 0.42, h * 0.32
    d.polygon([(sx - 4, sy), (sx + sw + 4, sy), (sx + sw * 0.75, sy - h * 0.10),
               (sx + sw * 0.25, sy - h * 0.10)], fill=(177, 30, 36))
    d.rectangle([sx, sy, sx + sw, sy + sh], fill=(245, 242, 235))
    for i in range(3):
        d.rectangle([sx + sw * 0.12 + i * sw * 0.30, sy + sh * 0.22,
                     sx + sw * 0.24 + i * sw * 0.30, sy + sh * 0.55],
                    fill=(90, 110, 130))
    d.rectangle([sx + sw * 0.44, sy + sh * 0.55, sx + sw * 0.58, sy + sh],
                fill=(90, 70, 50))
    # explosion: orange-yellow starburst + grey smoke
    ex, ey, er = x + w * 0.72, y + h * 0.42, h * 0.30
    for r, c in [(1.0, (240, 120, 30)), (0.72, (250, 170, 40)), (0.45, (255, 220, 90))]:
        pts = []
        import math
        for k in range(16):
            ang = math.pi * k / 8
            rr = er * r * (1.0 if k % 2 == 0 else 0.55)
            pts.append((ex + rr * math.cos(ang), ey + rr * math.sin(ang)))
        d.polygon(pts, fill=c)
    d.ellipse([ex - er * 0.55, ey - er * 1.35, ex + er * 0.15, ey - er * 0.55],
              fill=(150, 148, 140))
    d.ellipse([ex + er * 0.10, ey - er * 1.15, ex + er * 0.70, ey - er * 0.45],
              fill=(120, 118, 112))
    # two small figures
    for fx, fc in [(x + w * 0.20, (40, 60, 120)), (x + w * 0.30, (120, 40, 40))]:
        d.ellipse([fx - 3, y + h * 0.82, fx + 3, y + h * 0.88], fill=fc)
        d.rectangle([fx - 3, y + h * 0.88, fx + 3, y + h * 0.97], fill=fc)


def scene_taiwan(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 226, 240))
    # jets in pale sky
    for jx, jy, s in [(0.18, 0.14, 1.0), (0.45, 0.08, 0.8), (0.72, 0.16, 0.9)]:
        jx, jy = x + w * jx, y + h * jy
        d.polygon([(jx - 14 * s, jy), (jx + 12 * s, jy - 3 * s),
                   (jx + 16 * s, jy), (jx + 12 * s, jy + 3 * s),
                   (jx - 8 * s, jy + 6 * s), (jx - 12 * s, jy + 2 * s)],
                  fill=(90, 95, 105))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(238, 232, 214))
    # ballot box: blue, white ballot with red tick
    bx, by, bw, bh = x + w * 0.30, y + h * 0.38, w * 0.40, h * 0.42
    d.rectangle([bx, by, bx + bw, by + bh], fill=(28, 80, 160))
    d.rectangle([bx + bw * 0.35, by - h * 0.05, bx + bw * 0.65, by], fill=(22, 38, 77))
    d.polygon([(bx + bw * 0.42, by - h * 0.22), (bx + bw * 0.62, by - h * 0.22),
               (bx + bw * 0.55, by - h * 0.05), (bx + bw * 0.49, by - h * 0.05)],
              fill=(255, 255, 255))
    d.line([(bx + bw * 0.46, by - h * 0.13), (bx + bw * 0.51, by - h * 0.08),
            (bx + bw * 0.60, by - h * 0.19)], fill=(177, 30, 36), width=3)
    d.ellipse([bx + bw * 0.15, by + bh * 0.25, bx + bw * 0.32, by + bh * 0.42],
              fill=(255, 255, 255))
    # voter queue: small colourful figures
    cols = [(200, 60, 60), (60, 120, 80), (60, 80, 180), (220, 160, 40), (140, 80, 160)]
    for i, c in enumerate(cols):
        fx = x + w * (0.06 + i * 0.055)
        d.ellipse([fx - 3, y + h * 0.72, fx + 3, y + h * 0.78], fill=c)
        d.rectangle([fx - 3, y + h * 0.78, fx + 3, y + h * 0.94], fill=c)


def scene_victoria(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 240))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(210, 200, 175))
    # parliament: columns + pediment + flag
    px, py, pw, ph = x + w * 0.14, y + h * 0.30, w * 0.72, h * 0.42
    d.polygon([(px, py), (px + pw / 2, py - h * 0.14), (px + pw, py)], fill=(120, 110, 95))
    d.rectangle([px, py, px + pw, py + ph], fill=(240, 236, 224))
    for i in range(5):
        cx = px + pw * (0.10 + i * 0.20)
        d.rectangle([cx - 4, py + 4, cx + 4, py + ph], fill=(190, 180, 158))
    d.rectangle([px + pw * 0.42, py + ph * 0.55, px + pw * 0.58, py + ph], fill=(90, 70, 50))
    # flag pole + Australian-ish flag (blue with stars)
    fx = x + w * 0.50
    d.line([(fx, py - h * 0.30), (fx, py - h * 0.12)], fill=(60, 60, 60), width=2)
    d.rectangle([fx, py - h * 0.30, fx + w * 0.16, py - h * 0.16], fill=(20, 50, 130))
    d.ellipse([fx + w * 0.05, py - h * 0.28, fx + w * 0.08, py - h * 0.24], fill=(255, 255, 255))
    # ballot box small
    d.rectangle([x + w * 0.06, y + h * 0.66, x + w * 0.16, y + h * 0.82], fill=(28, 80, 160))
    # confetti dots
    import random
    random.seed(7)
    for _ in range(26):
        cx = x + random.random() * w
        cy = y + random.random() * h * 0.55
        c = random.choice([(177, 30, 36), (28, 80, 160), (220, 160, 40), (60, 120, 80)])
        d.ellipse([cx, cy, cx + 4, cy + 4], fill=c)


def scene_ukraine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 28, 60))
    import random
    random.seed(11)
    for _ in range(18):
        sx = x + random.random() * w
        sy = y + random.random() * h * 0.55
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(220, 220, 200))
    # drones: small dark silhouettes with red dots
    for dx, dy, s in [(0.25, 0.30, 1.0), (0.55, 0.20, 0.8), (0.80, 0.38, 1.1)]:
        dx, dy = x + w * dx, y + h * dy
        d.ellipse([dx - 8 * s, dy - 3 * s, dx + 8 * s, dy + 3 * s], fill=(10, 12, 20))
        d.line([(dx - 12 * s, dy - 5 * s), (dx + 12 * s, dy - 5 * s)], fill=(160, 160, 150), width=2)
        d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=(255, 60, 50))
    # ground + explosion
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(40, 44, 40))
    ex, ey = x + w * 0.68, y + h * 0.72
    import math
    for r, c in [(1.0, (240, 110, 25)), (0.65, (255, 180, 60))]:
        pts = []
        for k in range(12):
            ang = math.pi * k / 6
            rr = h * 0.22 * r * (1.0 if k % 2 == 0 else 0.6)
            pts.append((ex + rr * math.cos(ang), ey + rr * math.sin(ang)))
        d.polygon(pts, fill=c)


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(228, 220, 200))
    d.rectangle([x, y + h * 0.60, x + w, y + h], fill=(190, 175, 150))
    # clinic building
    bx, by, bw, bh = x + w * 0.18, y + h * 0.30, w * 0.55, h * 0.42
    d.rectangle([bx, by, bx + bw, by + bh], fill=(245, 243, 238))
    for i in range(3):
        d.rectangle([bx + bw * 0.10 + i * bw * 0.30, by + bh * 0.15,
                     bx + bw * 0.24 + i * bw * 0.30, by + bh * 0.45], fill=(90, 110, 130))
    # red cross sign
    cx, cy = bx + bw * 0.78, by + bh * 0.28
    d.rectangle([cx - 2, cy - 8, cx + 2, cy + 8], fill=(200, 30, 30))
    d.rectangle([cx - 8, cy - 2, cx + 8, cy + 2], fill=(200, 30, 30))
    # smoke column
    d.ellipse([bx + bw * 0.55, by - h * 0.22, bx + bw * 0.95, by + h * 0.05], fill=(140, 138, 132))
    d.ellipse([bx + bw * 0.70, by - h * 0.30, bx + bw * 1.05, by - h * 0.05], fill=(110, 108, 104))
    # ambulance-ish van
    d.rectangle([x + w * 0.05, y + h * 0.72, x + w * 0.28, y + h * 0.86], fill=(255, 255, 255))
    d.ellipse([x + w * 0.08, y + h * 0.84, x + w * 0.13, y + h * 0.89], fill=(30, 30, 30))
    d.ellipse([x + w * 0.21, y + h * 0.84, x + w * 0.26, y + h * 0.89], fill=(30, 30, 30))


def scene_riyadh(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 200, 140))
    d.ellipse([x + w * 0.70, y + h * 0.08, x + w * 0.92, y + h * 0.30], fill=(255, 240, 180))
    # skyline
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(120, 100, 90))
    for i, bh in enumerate([0.22, 0.34, 0.18, 0.30, 0.24]):
        bx = x + w * (0.04 + i * 0.19)
        d.rectangle([bx, y + h * (0.62 - bh), bx + w * 0.15, y + h * 0.62], fill=(70, 60, 55))
    # missile with smoke trail
    mx, my = x + w * 0.30, y + h * 0.30
    d.line([(x + w * 0.05, y + h * 0.05), (mx, my)], fill=(230, 230, 225), width=5)
    d.polygon([(mx, my - 5), (mx + 16, my), (mx, my + 5), (mx - 6, my)], fill=(60, 60, 70))
    # intercept burst
    import math
    bx, by = x + w * 0.55, y + h * 0.22
    for r, c in [(1.0, (255, 140, 30)), (0.6, (255, 210, 90))]:
        pts = []
        for k in range(12):
            ang = math.pi * k / 6
            rr = h * 0.16 * r * (1.0 if k % 2 == 0 else 0.55)
            pts.append((bx + rr * math.cos(ang), by + rr * math.sin(ang)))
        d.polygon(pts, fill=c)


def scene_falklands(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 225, 240))
    d.rectangle([x, y + h * 0.58, x + w, y + h], fill=(40, 90, 140))
    d.polygon([(x, y + h * 0.58), (x + w * 0.5, y + h * 0.66), (x + w, y + h * 0.58),
               (x + w, y + h), (x, y + h)], fill=(30, 70, 120))
    # oil platform
    px, py = x + w * 0.30, y + h * 0.58
    d.line([(px, py), (px + w * 0.08, py - h * 0.34)], fill=(60, 55, 50), width=3)
    d.line([(px + w * 0.30, py), (px + w * 0.22, py - h * 0.34)], fill=(60, 55, 50), width=3)
    d.rectangle([px + w * 0.02, py - h * 0.42, px + w * 0.36, py - h * 0.30], fill=(200, 90, 40))
    d.rectangle([px + w * 0.30, py - h * 0.52, px + w * 0.33, py - h * 0.42], fill=(180, 60, 30))
    # sun + gulls
    d.ellipse([x + w * 0.72, y + h * 0.08, x + w * 0.88, y + h * 0.24], fill=(255, 220, 90))
    d.arc([x + w * 0.10, y + h * 0.12, x + w * 0.18, y + h * 0.20], 200, 340, fill=(60, 60, 60), width=2)
    d.arc([x + w * 0.18, y + h * 0.12, x + w * 0.26, y + h * 0.20], 200, 340, fill=(60, 60, 60), width=2)


def scene_bundestag(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 230, 215))
    # German flag stripes
    d.rectangle([x, y, x + w, y + h * 0.12], fill=(20, 20, 20))
    d.rectangle([x, y + h * 0.12, x + w, y + h * 0.24], fill=(200, 20, 20))
    d.rectangle([x, y + h * 0.24, x + w, y + h * 0.36], fill=(230, 190, 0))
    d.rectangle([x, y + h * 0.60, x + w, y + h], fill=(200, 190, 165))
    # Reichstag: block + glass dome
    bx, by, bw, bh = x + w * 0.18, y + h * 0.52, w * 0.64, h * 0.34
    d.rectangle([bx, by, bx + bw, by + bh], fill=(220, 212, 195))
    for i in range(4):
        cx = bx + bw * (0.12 + i * 0.25)
        d.rectangle([cx - 3, by + 3, cx + 3, by + bh], fill=(170, 160, 140))
    d.pieslice([bx + bw * 0.35, by - h * 0.22, bx + bw * 0.65, by + h * 0.06],
               180, 360, fill=(120, 180, 200))
    d.line([(bx + bw * 0.5, by - h * 0.22), (bx + bw * 0.5, by - h * 0.30)],
           fill=(90, 90, 90), width=2)


def scene_kenya(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 225, 190))
    d.ellipse([x + w * 0.68, y + h * 0.06, x + w * 0.90, y + h * 0.28], fill=(255, 205, 90))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(200, 170, 120))
    # court building
    bx, by, bw, bh = x + w * 0.20, y + h * 0.34, w * 0.60, h * 0.36
    d.rectangle([bx, by, bx + bw, by + bh], fill=(245, 240, 228))
    d.polygon([(bx - 4, by), (bx + bw / 2, by - h * 0.12), (bx + bw + 4, by)], fill=(150, 120, 80))
    for i in range(4):
        cx = bx + bw * (0.14 + i * 0.24)
        d.rectangle([cx - 3, by + 3, cx + 3, by + bh], fill=(190, 175, 145))
    # scales of justice
    sx, sy = x + w * 0.50, y + h * 0.80
    d.line([(sx, sy - 14), (sx, sy + 6)], fill=(120, 90, 40), width=2)
    d.line([(sx - 12, sy - 12), (sx + 12, sy - 12)], fill=(120, 90, 40), width=2)
    d.polygon([(sx - 16, sy - 4), (sx - 8, sy - 4), (sx - 12, sy - 12)], fill=(200, 170, 60))
    d.polygon([(sx + 8, sy - 4), (sx + 16, sy - 4), (sx + 12, sy - 12)], fill=(200, 170, 60))


def scene_myanmar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(245, 230, 210))
    # wedding hall with garlands
    bx, by, bw, bh = x + w * 0.12, y + h * 0.38, w * 0.76, h * 0.40
    d.rectangle([bx, by, bx + bw, by + bh], fill=(255, 245, 230))
    d.polygon([(bx - 4, by), (bx + bw / 2, by - h * 0.14), (bx + bw + 4, by)], fill=(200, 60, 80))
    for i in range(4):
        gx = bx + bw * (0.12 + i * 0.25)
        d.ellipse([gx - 4, by + bh * 0.25, gx + 4, by + bh * 0.25 + 8],
                  fill=(220, 120, 140))
    d.rectangle([bx + bw * 0.42, by + bh * 0.55, bx + bw * 0.58, by + bh], fill=(150, 110, 70))
    # smoke + fire at corner
    d.ellipse([bx + bw * 0.75, by - h * 0.26, bx + bw * 1.02, by - h * 0.02], fill=(130, 128, 122))
    import math
    ex, ey = bx + bw * 0.88, by + h * 0.02
    pts = []
    for k in range(10):
        ang = math.pi * k / 5
        rr = h * 0.10 * (1.0 if k % 2 == 0 else 0.55)
        pts.append((ex + rr * math.cos(ang), ey + rr * math.sin(ang)))
    d.polygon(pts, fill=(250, 140, 40))
    # small figures
    for fx, c in [(0.22, (60, 90, 160)), (0.32, (180, 60, 90))]:
        fx = x + w * fx
        d.ellipse([fx - 3, y + h * 0.82, fx + 3, y + h * 0.88], fill=c)
        d.rectangle([fx - 3, y + h * 0.88, fx + 3, y + h * 0.97], fill=c)


def scene_peru_heli(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(215, 228, 235))
    d.polygon([(x, y + h * 0.55), (x + w * 0.30, y + h * 0.18),
               (x + w * 0.55, y + h * 0.55)], fill=(110, 140, 110))
    d.polygon([(x + w * 0.45, y + h * 0.55), (x + w * 0.75, y + h * 0.10),
               (x + w, y + h * 0.55)], fill=(90, 120, 95))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(150, 180, 130))
    # helicopter
    hx, hy = x + w * 0.45, y + h * 0.28
    d.ellipse([hx - 16, hy - 6, hx + 14, hy + 6], fill=(200, 60, 40))
    d.line([(hx + 14, hy), (hx + 34, hy - 2)], fill=(150, 40, 30), width=3)
    d.line([(hx - 22, hy - 10), (hx + 22, hy - 10)], fill=(80, 80, 80), width=3)
    d.ellipse([hx - 6, hy - 2, hx + 2, hy + 6], fill=(180, 220, 240))
    # smoke below
    d.ellipse([hx - 6, hy + h * 0.30, hx + 22, hy + h * 0.52], fill=(140, 138, 132))
    d.ellipse([hx + 10, hy + h * 0.36, hx + 34, hy + h * 0.56], fill=(115, 113, 108))


def scene_flood(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 215, 225))
    # rain streaks
    for i in range(8):
        rx = x + w * (0.06 + i * 0.12)
        d.line([(rx, y + h * 0.06), (rx - 4, y + h * 0.20)], fill=(150, 170, 190), width=2)
    # houses half-submerged
    for i, (hx, hw) in enumerate([(0.08, 0.30), (0.48, 0.34)]):
        bx, by = x + w * hx, y + h * 0.42
        d.rectangle([bx, by, bx + w * hw, by + h * 0.22], fill=(230, 215, 185))
        d.polygon([(bx - 3, by), (bx + w * hw / 2, by - h * 0.10),
                   (bx + w * hw + 3, by)], fill=(170, 60, 50))
    # flood water with waves
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(50, 110, 160))
    for i in range(4):
        wx = x + w * (0.05 + i * 0.25)
        d.arc([wx, y + h * 0.66, wx + w * 0.18, y + h * 0.80], 0, 180, fill=(200, 230, 250), width=2)
        d.arc([wx + w * 0.06, y + h * 0.82, wx + w * 0.24, y + h * 0.96], 0, 180,
              fill=(180, 215, 240), width=2)


def scene_spain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 235, 215))
    # Spanish flag bands
    d.rectangle([x, y, x + w, y + h * 0.16], fill=(200, 30, 30))
    d.rectangle([x, y + h * 0.16, x + w, y + h * 0.34], fill=(240, 200, 30))
    d.rectangle([x, y + h * 0.34, x + w, y + h * 0.50], fill=(200, 30, 30))
    d.rectangle([x, y + h * 0.50, x + w, y + h], fill=(225, 215, 195))
    # ballot box + ballot
    bx, by, bw, bh = x + w * 0.32, y + h * 0.55, w * 0.36, h * 0.30
    d.rectangle([bx, by, bx + bw, by + bh], fill=(200, 30, 30))
    d.polygon([(bx + bw * 0.40, by - h * 0.16), (bx + bw * 0.60, by - h * 0.16),
               (bx + bw * 0.54, by - h * 0.02), (bx + bw * 0.46, by - h * 0.02)],
              fill=(255, 255, 255))
    # crowd figures
    cols = [(40, 60, 120), (180, 50, 50), (60, 120, 70), (200, 150, 30)]
    for i, c in enumerate(cols):
        fx = x + w * (0.10 + i * 0.07)
        d.ellipse([fx - 3, y + h * 0.72, fx + 3, y + h * 0.78], fill=c)
        d.rectangle([fx - 3, y + h * 0.78, fx + 3, y + h * 0.94], fill=c)
    for i, c in enumerate(cols):
        fx = x + w * (0.70 + i * 0.07)
        d.ellipse([fx - 3, y + h * 0.72, fx + 3, y + h * 0.78], fill=c)
        d.rectangle([fx - 3, y + h * 0.78, fx + 3, y + h * 0.94], fill=c)


def scene_quake(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 220, 160))
    d.ellipse([x + w * 0.70, y + h * 0.06, x + w * 0.92, y + h * 0.28], fill=(255, 240, 190))
    # tilted skyline
    import math
    d.rectangle([x, y + h * 0.60, x + w, y + h], fill=(190, 170, 140))
    for i, (bx, bw, bh, tilt) in enumerate([(0.06, 0.16, 0.30, -3), (0.26, 0.20, 0.42, 3),
                                            (0.50, 0.14, 0.26, -4), (0.68, 0.22, 0.36, 2)]):
        cx, cy = x + w * bx, y + h * 0.60
        top = y + h * (0.60 - bh)
        d.polygon([(cx, cy), (cx + tilt, top), (cx + w * bw + tilt, top),
                   (cx + w * bw, cy)], fill=(90, 85, 95))
        for wy in range(3):
            d.rectangle([cx + 4, top + 6 + wy * 10, cx + w * bw - 4, top + 10 + wy * 10],
                        fill=(250, 220, 130))
    # ground crack
    d.line([(x + w * 0.10, y + h * 0.72), (x + w * 0.35, y + h * 0.80),
            (x + w * 0.55, y + h * 0.74), (x + w * 0.85, y + h * 0.84)],
           fill=(90, 60, 40), width=3)
    # shaking motion lines
    for i in range(3):
        yy = y + h * (0.30 + i * 0.10)
        d.line([(x + w * 0.08, yy), (x + w * 0.20, yy)], fill=(177, 30, 36), width=2)


def scene_parade(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(190, 215, 240))
    # buildings both sides
    d.rectangle([x, y + h * 0.30, x + w * 0.18, y + h], fill=(120, 110, 130))
    d.rectangle([x + w * 0.82, y + h * 0.22, x + w, y + h], fill=(110, 100, 120))
    for i in range(4):
        d.rectangle([x + 4, y + h * (0.36 + i * 0.14), x + w * 0.18 - 4, y + h * (0.42 + i * 0.14)],
                    fill=(255, 230, 140))
        d.rectangle([x + w * 0.82 + 4, y + h * (0.30 + i * 0.14), x + w - 4, y + h * (0.36 + i * 0.14)],
                    fill=(255, 230, 140))
    d.rectangle([x + w * 0.18, y + h * 0.70, x + w * 0.82, y + h], fill=(150, 140, 130))
    # big balloon (round, red with face)
    bx, by = x + w * 0.50, y + h * 0.34
    d.ellipse([bx - w * 0.17, by - h * 0.22, bx + w * 0.17, by + h * 0.22], fill=(220, 50, 60))
    d.ellipse([bx - w * 0.05, by - h * 0.10, bx - w * 0.01, by - h * 0.02], fill=(30, 30, 30))
    d.ellipse([bx + w * 0.01, by - h * 0.10, bx + w * 0.05, by - h * 0.02], fill=(30, 30, 30))
    d.arc([bx - w * 0.06, by + h * 0.02, bx + w * 0.06, by + h * 0.14], 0, 180,
          fill=(30, 30, 30), width=2)
    # balloon strings + crowd dots
    d.line([(bx - w * 0.08, by + h * 0.22), (bx - w * 0.10, y + h * 0.72)], fill=(60, 60, 60), width=1)
    d.line([(bx + w * 0.08, by + h * 0.22), (bx + w * 0.10, y + h * 0.72)], fill=(60, 60, 60), width=1)
    import random
    random.seed(3)
    for _ in range(14):
        cx = x + w * (0.22 + random.random() * 0.56)
        cy = y + h * (0.78 + random.random() * 0.16)
        d.ellipse([cx, cy, cx + 4, cy + 4],
                  fill=random.choice([(200, 60, 60), (60, 90, 180), (60, 140, 80)]))


# ---------------------------------------------------------------- layout
def draw_map(d, x, y, w, h, pins):
    """Simple drawn world map: pale blue sea, tan continents, red pins."""
    d.rectangle([x, y, x + w, y + h], fill=(205, 225, 235))
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=1)
    fx = lambda v: x + v * w
    fy = lambda v: y + v * h
    # North America
    d.polygon([(fx(.02), fy(.42)), (fx(.06), fy(.18)), (fx(.16), fy(.10)),
               (fx(.26), fy(.16)), (fx(.24), fy(.34)), (fx(.18), fy(.44)),
               (fx(.10), fy(.52)), (fx(.04), fy(.52))], fill=(214, 190, 140))
    # South America
    d.polygon([(fx(.24), fy(.58)), (fx(.30), fy(.52)), (fx(.34), fy(.60)),
               (fx(.32), fy(.78)), (fx(.28), fy(.92)), (fx(.25), fy(.76))],
              fill=(214, 190, 140))
    # Europe
    d.polygon([(fx(.46), fy(.16)), (fx(.52), fy(.10)), (fx(.58), fy(.16)),
               (fx(.56), fy(.26)), (fx(.50), fy(.30)), (fx(.46), fy(.24))],
              fill=(214, 190, 140))
    # Africa
    d.polygon([(fx(.47), fy(.36)), (fx(.54), fy(.34)), (fx(.60), fy(.40)),
               (fx(.60), fy(.58)), (fx(.55), fy(.72)), (fx(.50), fy(.60)),
               (fx(.46), fy(.46))], fill=(214, 190, 140))
    # Asia
    d.polygon([(fx(.59), fy(.12)), (fx(.72), fy(.06)), (fx(.86), fy(.10)),
               (fx(.94), fy(.20)), (fx(.88), fy(.34)), (fx(.78), fy(.42)),
               (fx(.68), fy(.38)), (fx(.60), fy(.28))], fill=(214, 190, 140))
    # SE Asia islands + Australia
    d.polygon([(fx(.76), fy(.52)), (fx(.80), fy(.48)), (fx(.84), fy(.54)),
               (fx(.80), fy(.60))], fill=(214, 190, 140))
    d.polygon([(fx(.82), fy(.68)), (fx(.90), fy(.64)), (fx(.95), fy(.72)),
               (fx(.90), fy(.82)), (fx(.84), fy(.78))], fill=(214, 190, 140))
    # pins: (story_no, fx, fy)
    pf = F(SANS_B, 8)
    for num, px, py in pins:
        cx, cy = fx(px), fy(py)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED, outline=(255, 255, 255), width=1)
        tw = d.textlength(str(num), font=pf)
        d.text((cx - tw / 2, cy - 6), str(num), font=pf, fill=(255, 255, 255))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 22
    CW = W - 2 * M
    y = 10

    # 1. kicker row
    d.text((M, y), "THE WORLD IN ONE DAY", font=F(SANS_B, 12), fill=NAVY)
    right = "SATURDAY EDITION  •  ALL STORIES VERIFIED"
    rf = F(SANS_B, 10)
    d.text((W - M - d.textlength(right, font=rf), y + 1), right, font=rf, fill=GRAY)
    d.line([(M, y + 17), (W - M, y + 17)], fill=INK, width=2)
    y += 22

    # 2. masthead
    mast = "Saturday 28 November 2026"
    mf = fit_font(SERIF, mast, CW, 46)
    tw = d.textlength(mast, font=mf)
    d.text(((W - tw) / 2, y), mast, font=mf, fill=INK)
    y += mf.size + 2

    # 3. red italic subhead
    sub = "Kunar blast kills 10  •  Taiwan votes as jets circle  •  Labor loses Victoria after 12 years"
    sf = fit_font(SERIF_IT, sub, CW, 20)
    tw = d.textlength(sub, font=sf)
    d.text(((W - tw) / 2, y), sub, font=sf, fill=RED)
    y += sf.size + 6

    # 4. region chips
    chips = [("EUROPE", 11, (22, 38, 77)), ("MIDDLE EAST", 7, (140, 40, 40)),
             ("NORTH AMERICA", 12, (30, 110, 130)), ("LATIN AMERICA", 4, (200, 110, 30)),
             ("ASIA-PACIFIC", 4, (110, 70, 150)), ("AFRICA", 2, (50, 130, 70)),
             ("OCEANIA", 2, (150, 100, 50)), ("GLOBAL", 1, (100, 100, 100))]
    cf = F(SANS_B, 10)
    cx = M
    for label, n, col in chips:
        txt = f"{label} {n}"
        wch = int(d.textlength(txt, font=cf)) + 14
        d.rounded_rectangle([cx, y, cx + wch, y + 22], radius=11, fill=col)
        d.text((cx + 7, y + 5), txt, font=cf, fill=(255, 255, 255))
        cx += wch + 6
    st = "43 STORIES"
    stf = F(SANS_B, 13)
    d.text((W - M - d.textlength(st, font=stf), y + 3), st, font=stf, fill=RED)
    y += 27

    # 5. timeline strip
    d.rectangle([M, y, W - M, y + 30], fill=NAVY)
    tf = F(SANS_B, 11)
    label = "SATURDAY IN UTC"
    d.text((M + 8, y + 4), label, font=tf, fill=(255, 210, 90))
    items = [("05:30", "Kunar blast"), ("07:00", "Victoria polls close"),
             ("08:00", "Taiwan polls close"), ("10:00", "Falklands ruling"),
             ("12:00", "Berlin budget vote"), ("13:30", "Macy's parade"),
             ("17:30", "LA quake")]
    tfont = F(SANS, 10)
    tbold = F(SANS_B, 10)
    tx = M + 8 + d.textlength(label, font=tf) + 14
    for t, what in items:
        seg = f"{t} {what}"
        d.text((tx, y + 4), t, font=tbold, fill=(255, 255, 255))
        tx += d.textlength(t + " ", font=tbold)
        d.text((tx, y + 4), what, font=tfont, fill=(210, 220, 240))
        tx += d.textlength(what, font=tfont)
        d.text((tx, y + 4), "  •  ", font=tfont, fill=(150, 165, 195))
        tx += d.textlength("  •  ", font=tfont)
    # second line: repeat compactly? no - single line fits; add date note
    y += 34

    # 6. big numbers row
    nums = [("10", "killed at the Kunar school"),
            ("1,246", "drones Russia says it downed"),
            ("19.65M", "voters in Taiwan"),
            ("€556bn", "Germany's 2027 budget"),
            ("123", "deaths in the Kenya cult verdict"),
            ("33", "warplanes around Taiwan")]
    bw = CW // 6
    nf = F(SANS_B, 25)
    lf = F(SANS, 10)
    for i, (n, lab) in enumerate(nums):
        bx = M + i * bw
        if i:
            d.line([(bx - 4, y + 4), (bx - 4, y + 50)], fill=LINE, width=1)
        nw = d.textlength(n, font=nf)
        d.text((bx + (bw - nw) / 2 - 4, y), n, font=nf, fill=RED)
        draw_wrapped(d, bx, y + 34, lab, lf, INK, bw - 12, 12, max_lines=2)
    y += 48
    print("after numbers y:", y)

    # 7. hero row (3 columns)
    heroes = [
        ("AFGHANISTAN • BLAST", "REPORTED", 1,
         "Blast beside Kunar school kills 10, wounds 110",
         "A mining-explosives depot blows up beside a school in Asadabad; most of "
         "the dead are pupils. Officials blame negligence.",
         "Deadliest blow to children today.", "AP / REUTERS", scene_kunar),
        ("TAIWAN • ELECTION", "CONFIRMED", 2,
         "Taiwan votes as China sends 33 warplanes",
         "KMT holds Taipei and New Taipei; DPP nearly doubles council seats and "
         "takes Taichung.",
         "First verdict on Lai before 2028.", "AP / REUTERS / CEC", scene_taiwan),
        ("VICTORIA, AUSTRALIA • ELECTION", "CONFIRMED", 3,
         "Coalition landslide ends 12 years of Labor",
         "Jess Wilson, 36, will be the state's first elected woman premier. Ben "
         "Carroll loses his own seat and concedes.",
         "Twelve years of rule end tonight.", "ABC / AAP", scene_victoria),
    ]
    col_w = (CW - 2 * 12) // 3
    hero_top = y
    hero_bottom = y
    hf = F(SERIF2, 18)
    bf = F(SANS, 10)
    for i, (kick, tag, num, head, body, why, src, scene) in enumerate(heroes):
        hx = M + i * (col_w + 12)
        scene(d, hx, y, col_w, 80)
        d.rectangle([hx, y, hx + col_w, y + 80], outline=INK, width=1)
        # numbered badge
        d.ellipse([hx + 6, y + 6, hx + 30, y + 30], fill=RED, outline=(255, 255, 255), width=2)
        bf2 = F(SANS_B, 14)
        d.text((hx + 14, y + 10), str(num), font=bf2, fill=(255, 255, 255))
        ty = y + 86
        kicker_line(d, hx, ty, kick, tag, col_w)
        ty += 16
        ty = draw_wrapped(d, hx, ty, head, hf, INK, col_w, 20, max_lines=2)
        ty += 2
        ty = draw_wrapped(d, hx, ty, body, bf, (60, 60, 60), col_w, 12, max_lines=3)
        ty += 2
        wif = F(SERIF_IT, 12)
        ty = draw_wrapped(d, hx, ty, "Why it matters: " + why, wif, INK, col_w, 13, max_lines=2)
        ty += 2
        d.text((hx, ty), src, font=F(SANS_B, 9), fill=GRAY)
        hero_bottom = max(hero_bottom, ty + 10)
    y = hero_bottom
    d.line([(M, y + 2), (W - M, y + 2)], fill=LINE, width=1)
    y += 8
    print("after hero y:", y)

    # 8. small cards: 4 x 3
    cards = [
        ("UKRAINE • DRONE WAR", "CLAIM", 4, "Russia claims 1,246 drones downed",
         "Moscow claims a record wave downed overnight, 462 aimed at the capital; "
         "Kyiv says 141 of 162 stopped.", "REUTERS",
         scene_ukraine),
        ("GAZA • AID", "REPORTED", 5, "Strike kills two MSF staff",
         "An Israeli strike on an MSF clinic in Gaza City kills two staff; the charity "
         "counts its 17th staff death.", "MSF", scene_gaza),
        ("SAUDI ARABIA • CONFLICT", "OFFICIAL", 6, "Saudi downs Houthi missile over Riyadh",
         "Riyadh destroys a Houthi missile aimed at the capital — the third missile "
         "type fired in 72 hours.", "REUTERS", scene_riyadh),
        ("FALKLAND ISLANDS • JUSTICE", "CONFIRMED", 7, "Court rejects oil halt bid",
         "ITLOS rules 18-3 it has no jurisdiction; Argentina's bid to halt Sea Lion "
         "drilling fails.", "REUTERS", scene_falklands),
        ("GERMANY • ECONOMY", "OFFICIAL", 8, "Bundestag passes record €556bn budget",
         "Vote 317-260, with €210.4bn in new borrowing — the second-highest since 1945.",
         "REUTERS", scene_bundestag),
        ("KENYA • JUSTICE", "CONFIRMED", 9, "Cult leader guilty over 123 deaths",
         "A Mombasa court convicts Paul Mackenzie of manslaughter over the Shakahola "
         "starvation deaths.", "REUTERS / BBC", scene_kenya),
        ("MYANMAR • CONFLICT", "REPORTED", 10, "Airstrike on wedding kills 21",
         "A military airstrike hits a wedding venue; witnesses say children are among "
         "the dead.", "BBC", scene_myanmar),
        ("PERU • DISASTER", "REPORTED", 11, "Air Force helicopter crash kills eight",
         "A helicopter crashes in the VRAEM valley on a rescue mission; the pilot is "
         "the sole survivor.", "PERU AIR FORCE", scene_peru_heli),
        ("PERU & ECUADOR • CLIMATE", "REPORTED", 12, "El Niño floods kill 34",
         "Floods hit Peru and Ecuador; 34 dead and 47,000 affected in Ecuador.",
         "AP", scene_flood),
        ("SPAIN • POLITICS", "ONGOING", 13, "Election eve: right leads final polls",
         "Spain votes Sunday; final polls say PP and Vox could win a majority "
         "together.", "AP", scene_spain),
        ("CALIFORNIA • DISASTER", "CONFIRMED", 14, "M5.0 quake shakes Los Angeles",
         "A quake strikes off Manhattan Beach at 9:30am; no major damage is reported.",
         "USGS", scene_quake),
        ("NEW YORK • PARADE", "CONFIRMED", 15, "Macy's 100th parade finally held",
         "Balloons fly over New York for the 100th parade, after Thursday's storm "
         "forced a delay.", "NBC", scene_parade),
    ]
    ccw = (CW - 3 * 10) // 4
    chf = F(SERIF2, 13)
    cbf = F(SANS, 9)
    cy = y
    for r in range(3):
        row_bottom = cy
        for c in range(4):
            kick, tag, num, head, body, src, scene = cards[r * 4 + c]
            cx = M + c * (ccw + 10)
            scene(d, cx, cy, ccw, 30)
            d.rectangle([cx, cy, cx + ccw, cy + 30], outline=INK, width=1)
            d.ellipse([cx + 4, cy + 4, cx + 22, cy + 22], fill=RED, outline=(255, 255, 255), width=1)
            d.text((cx + 9, cy + 7), str(num), font=F(SANS_B, 11), fill=(255, 255, 255))
            ty = cy + 34
            kicker_line(d, cx, ty, kick, tag, ccw)
            ty += 13
            ty = draw_wrapped(d, cx, ty, head, chf, INK, ccw, 13, max_lines=2)
            ty = draw_wrapped(d, cx, ty, body, cbf, (60, 60, 60), ccw, 10, max_lines=2)
            d.text((cx, ty), src, font=F(SANS_B, 8), fill=GRAY)
            row_bottom = max(row_bottom, ty + 9)
        cy = row_bottom + 4
    y = cy
    print("after cards y:", y)
    d.line([(M, y + 2), (W - M, y + 2)], fill=LINE, width=1)
    y += 8

    # 9. briefs: ALSO ON SATURDAY - 28 MORE STORIES
    d.text((M, y), "ALSO ON SATURDAY — 28 MORE STORIES", font=F(SANS_B, 12), fill=NAVY)
    y += 17
    briefs = [
        (16, "ISRAEL — Netanyahu offers Eisenkot first term in a rotating premiership", "Reuters"),
        (17, "UKRAINE — Zelenskyy rebukes Trump over calling Putin a 'friend'", "Reuters"),
        (18, "UKRAINE — Army retakes 14 settlements in the Kharkiv region", "Reports"),
        (19, "US — United Fidelity Bank closed: biggest US bank failure in two years; $1.83bn cost", "FDIC"),
        (20, "US — Wall Street: S&P 500 up 1.6% on Friday, its best week in over a year", "Reuters"),
        (21, "US — Black Friday online sales hit a record $13.1bn, up 11.1%", "Adobe"),
        (22, "US — Hackers breach USAF Cloud One platform; scope and data taken unclear", "Reuters"),
        (23, "US — OpenAI countersues Apple, accusing Apple of stealing trade secrets", "Reuters"),
        (24, "US — Trade deficit widens to $149.5bn", "Census, Fri 27 Nov"),
        (25, "UK — DWP confirms cyberattack; Universal Credit and PIP portals offline", "DWP"),
        (26, "ALBANIA — Tirana protests demand Rama quit; police answer with tear gas", "AP"),
        (27, "FRANCE — Protests quieter: 44,500 march, down from 82,500 a week ago", "Reports"),
        (28, "CANADA — Top court largely upholds Quebec religious-symbols ban, Bill 21", "Reuters"),
        (29, "KUWAIT — Kuwait summons Iran's envoy", "Reuters"),
        (30, "LEBANON — France drafts UN resolution to keep UNIFIL working", "AP"),
        (31, "YEMEN — Armed group seizes a cargo ship off Yemen", "UKMTO"),
        (32, "SPAIN — 14 dead, 84 rescued off El Hierro; record 2,100 arrivals", "Reuters"),
        (33, "UGANDA — Africa's first mRNA Ebola vaccine trial begins; 224 volunteers", "Reports, announced Fri 27 Nov"),
        (34, "UN — Hunger to deepen in 16 countries in the next six months", "FAO/WFP"),
        (35, "RUSSIA — M6.7 quake off Kamchatka; no tsunami warning, no casualties", "USGS"),
        (36, "US — Thanksgiving storm: power restored to 230,000 homes", "Reports, Fri 27 Nov"),
        (37, "US — NY Senate leader Andrea Stewart-Cousins dies, 76", "AP, Fri 27 Nov"),
        (38, "ARGENTINA — Congress votes to ban the central bank printing money for the government", "Reports"),
        (39, "SPORT — Wales thrash Japan 40-10", "AP"),
        (40, "SPORT — All Blacks beat England 26-8 at Twickenham", "AP"),
        (41, "SPORT — Texas beats Texas A&M 16-6", "AP"),
        (42, "BETHLEHEM — A 16-metre Christmas tree rises in Manger Square", "AP"),
        (43, "KYIV — Kyiv proposes a Black Sea ceasefire; Moscow has not replied", "Reuters"),
    ]
    bcol_w = (CW - 2 * 14) // 3
    bbold = F(SANS_B, 8)
    breg = F(SANS, 8)
    cols = [briefs[0:10], briefs[10:19], briefs[19:28]]
    brief_top = y
    max_bottom = y
    for ci, col in enumerate(cols):
        bx = M + ci * (bcol_w + 14)
        by = brief_top
        for num, lead, src in col:
            d.rectangle([bx, by, bx + 16, by + 12], fill=RED)
            ntf = F(SANS_B, 8)
            nw = d.textlength(str(num), font=ntf)
            d.text((bx + (16 - nw) / 2, by + 1), str(num), font=ntf, fill=(255, 255, 255))
            end = draw_rich_wrapped(d, bx + 20, by, [(lead, bbold, INK),
                                                      (" (" + src + ")", breg, GRAY)],
                                    bcol_w - 20, 9, max_lines=2)
            by = end + 1
        max_bottom = max(max_bottom, by)
    y = max_bottom + 4
    print("after briefs y:", y)

    # 10. bottom band: map + date check
    band_h = H - y - 15
    print("band_h:", band_h)
    map_w = int(CW * 0.60)
    pins = [(1, .66, .30), (2, .84, .34), (3, .89, .74), (4, .53, .20), (5, .57, .32),
            (6, .62, .36), (7, .29, .86), (8, .50, .18), (9, .55, .52),
            (10, .76, .42), (11, .26, .64), (12, .24, .58), (13, .45, .28),
            (14, .08, .36), (15, .21, .30)]
    draw_map(d, M, y, map_w - 10, band_h - 16, pins)
    d.text((M, y + band_h - 14), "WHERE IT HAPPENED — pins = story numbers",
           font=F(SANS_B, 9), fill=NAVY)
    # date check box
    dx = M + map_w
    dw = CW - map_w
    d.rectangle([dx, y, dx + dw, y + band_h], outline=RED, width=2)
    d.text((dx + 8, y + 4), "DATE CHECK — NOT SATURDAY'S NEWS", font=F(SANS_B, 11), fill=RED)
    dc_items = [
        ("Pacific Archer disabled by the US", "Thu 26 Nov"),
        ("Spain's general election", "Sun 29 Nov"),
        ("Nvidia halts AI server shipments", "Thu 26 Nov"),
        ("Two Italians killed by drone in Kuwait", "Thu 26 Nov"),
        ("Macy's parade first set for", "Thu 26 Nov"),
    ]
    dcf = F(SANS, 9)
    dcb = F(SANS_B, 9)
    iy = y + 19
    for name, when in dc_items:
        d.text((dx + 8, iy), "✕", font=F(SANS_B, 11), fill=RED)
        d.text((dx + 22, iy), name, font=dcf, fill=INK)
        d.text((dx + dw - 8 - d.textlength(when, font=dcb), iy), when, font=dcb, fill=RED)
        iy += 11
    d.line([(dx + 8, iy + 1), (dx + dw - 8, iy + 1)], fill=LINE, width=1)
    iy += 5
    draw_wrapped(d, dx + 8, iy,
                 "HOW SURE: CONFIRMED — primary source • REPORTED — one source • "
                 "CLAIM — one side's word • ONGOING — developing",
                 F(SANS, 8), GRAY, dw - 16, 9, max_lines=2)
    y = y + band_h + 4

    # footer
    d.line([(M, y), (W - M, y)], fill=INK, width=1)
    d.text((M, y + 4),
           "Sources (28 Nov reports): Reuters, AP, AFP, BBC, ABC Australia, Guardian, "
           "Euronews, USGS, MSF, TechCrunch. Drawn scenes, not photos. "
           "All 43 stories: Sat 28 Nov 2026, UTC.",
           font=F(SANS, 8), fill=GRAY)
    print("final y:", y)

    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    print("saved", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
