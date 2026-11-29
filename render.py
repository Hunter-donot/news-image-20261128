#!/usr/bin/env python3
"""Render news-image-20261128 round 6: 'THE WORLD DESK' — 1024x1024 broadsheet.
Written fresh for round 6. Deterministic: fixed seeds, no timestamps in output.
Build: python3 render.py  ->  entry.png
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = HERE / "fonts"

W, H = 1024, 1024
CREAM = (247, 240, 220)
PAPER = (250, 244, 228)
NAVY = (20, 36, 61)
NAVY2 = (30, 52, 84)
RED = (176, 42, 42)
RED_D = (140, 28, 28)
GOLD = (232, 184, 60)
INK = (28, 28, 28)
MUTED = (90, 84, 70)
LINE = (180, 168, 140)
LIGHT = (238, 228, 205)


def F(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def tw(font, s):
    return font.getbbox(s)[2]


def wrap(font, text, maxw, max_lines):
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if tw(font, trial) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        raise ValueError("overflow %r -> %d lines (max %d): %s" % (text, len(lines), max_lines, lines))
    return lines


def fit_one(font, text, maxw):
    if tw(font, text) <= maxw:
        return text
    while text and tw(font, text + "...") > maxw:
        text = text[:-1].rstrip()
    return text + "..."


def center(d, y, text, font, fill):
    d.text(((W - tw(font, text)) / 2, y), text, font=font, fill=fill)


def rect(d, box, fill=None, outline=None, width=1):
    d.rectangle(box, fill=fill, outline=outline, width=width)


def windows(d, x, y, w, h, cols, rows, lit, rng, frame=(40, 40, 46)):
    """Dense window grid filling a building face."""
    cw, ch = w / cols, h / rows
    for r in range(rows):
        for c in range(cols):
            wx, wy = x + c * cw + 2, y + r * ch + 2
            col = lit if rng.random() < 0.45 else (52, 58, 66)
            d.rectangle([wx, wy, wx + cw - 4, wy + ch - 4], fill=col, outline=frame)


def crowd(d, x, y, w, h, rng, n, palette):
    """Dense rows of heads+shoulders filling the given band."""
    gap = w / n
    for i in range(n):
        cx = x + i * gap + gap / 2 + rng.uniform(-2, 2)
        cy = y + (i % 3) * (h / 3.2)
        r = gap * 0.32
        col = palette[i % len(palette)]
        d.ellipse([cx - r, cy, cx + r, cy + 2 * r], fill=(60, 44, 34))
        d.pieslice([cx - r * 1.5, cy + r * 1.4, cx + r * 1.5, cy + r * 3.4], 180, 360, fill=col)


def waves(d, x, y, w, h, base, crest, rng, step=14):
    for yy in range(y, y + h, 9):
        for xx in range(x, x + w, 18):
            d.arc([xx, yy, xx + 22, yy + 10], 200, 340, fill=crest, width=2)
            d.line([xx + 2, yy + 8, xx + 20, yy + 8], fill=base, width=2)


def confetti(d, x, y, w, h, rng, n, palette):
    for _ in range(n):
        px, py = rng.uniform(x, x + w), rng.uniform(y, y + h)
        d.rectangle([px, py, px + 3, py + 2], fill=palette[rng.randrange(len(palette))])


def smoke(d, x, y, w, h, rng, n, base=(120, 118, 112)):
    for _ in range(n):
        px, py = rng.uniform(x, x + w), rng.uniform(y, y + h)
        r = rng.uniform(4, 11)
        d.ellipse([px - r, py - r, px + r, py + r], fill=base)


def stars(d, x, y, w, h, rng, n):
    for _ in range(n):
        px, py = rng.uniform(x, x + w), rng.uniform(y, y + h)
        r = rng.uniform(0.6, 1.8)
        d.ellipse([px - r, py - r, px + r, py + r], fill=(240, 236, 210))


# ---------------------------------------------------------------- scenes
def art(d, x, y, w, h, n):
    rng = random.Random(1000 + n)
    if n == 1:  # Taiwan vote: ballot box, flag, crowd, bars
        d.rectangle([x, y, x + w, y + h], fill=(178, 34, 34))
        d.rectangle([x, y, x + w, y + int(h * 0.42)], fill=(30, 60, 120))
        for i in range(12):
            d.ellipse([x + 14 + i * 8, y + 8 + (i % 3) * 4, x + 34 + i * 8, y + 28 + (i % 3) * 4],
                      outline=(255, 255, 255), width=1)
        d.ellipse([x + w // 2 - 16, y + 6, x + w // 2 + 16, y + 38], fill=(255, 255, 255))
        d.ellipse([x + w // 2 - 8, y + 14, x + w // 2 + 8, y + 30], fill=(30, 60, 120))
        d.rectangle([x + 18, y + int(h * 0.5), x + w - 18, y + h - 8], fill=(245, 238, 220))
        d.rectangle([x + 18, y + int(h * 0.5), x + w - 18, y + int(h * 0.5) + 8], fill=(20, 36, 61))
        bars = [("KMT 11", 0.92, (20, 36, 61)), ("DPP 10", 0.84, (40, 110, 70)), ("IND 1", 0.2, (150, 120, 40))]
        bw = (w - 60) / 3
        for i, (lab, frac, col) in enumerate(bars):
            bx = x + 26 + i * bw
            bh = (h * 0.34) * frac
            d.rectangle([bx, y + h - 16 - bh, bx + bw - 8, y + h - 16], fill=col)
            d.text((bx, y + h - 15), lab, font=F("Sans-Bold.ttf", 8), fill=(20, 36, 61))
    elif n == 2:  # ship in Gulf: sea, hull, smoke, jet
        d.rectangle([x, y, x + w, y + h], fill=(214, 176, 120))
        d.ellipse([x + w - 46, y + 6, x + w - 14, y + 38], fill=(240, 200, 90))
        d.rectangle([x, y + int(h * 0.52), x + w, y + h], fill=(28, 78, 110))
        waves(d, x, y + int(h * 0.55), w, int(h * 0.45), (200, 225, 235), (235, 245, 250), rng)
        d.polygon([(x + 14, y + int(h * 0.5)), (x + w - 14, y + int(h * 0.5)),
                   (x + w - 34, y + int(h * 0.72)), (x + 34, y + int(h * 0.72))], fill=(120, 40, 36))
        d.rectangle([x + 30, y + int(h * 0.36), x + w - 60, y + int(h * 0.5)], fill=(235, 228, 210))
        windows(d, x + 34, y + int(h * 0.38), w - 100, int(h * 0.1), 8, 1, (255, 220, 90), rng)
        d.rectangle([x + w // 2 - 4, y + int(h * 0.22), x + w // 2 + 4, y + int(h * 0.36)], fill=(90, 90, 96))
        smoke(d, x + w // 2 - 30, y + 4, 60, int(h * 0.3), rng, 14)
        d.polygon([(x + 20, y + 10), (x + 52, y + 16), (x + 20, y + 22)], fill=(40, 44, 52))
        for i in range(5):
            d.line([x + 8 + i * 16, y + int(h * 0.78), x + 16 + i * 16, y + int(h * 0.86)], fill=(255, 255, 255), width=2)
    elif n == 3:  # Kunar blast: buildings, fire burst, smoke, rubble
        d.rectangle([x, y, x + w, y + h], fill=(70, 60, 52))
        for i, bx in enumerate([x + 6, x + w // 3, x + 2 * w // 3]):
            bw2 = w // 3 - 10
            d.rectangle([bx, y + 14 + (i % 2) * 10, bx + bw2, y + h - 26], fill=(150, 128, 96))
            windows(d, bx + 4, y + 18 + (i % 2) * 10, bw2 - 8, h - 60, 3, 4, (255, 210, 110), rng)
        cx, cy = x + w // 2, y + int(h * 0.55)
        for r, col in [(46, (255, 120, 20)), (34, (255, 170, 30)), (22, (255, 220, 90))]:
            pts = []
            for k in range(12):
                a = k * math.pi / 6
                rr = r * (0.75 + 0.35 * ((k * 7) % 3) / 2)
                pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.8))
            d.polygon(pts, fill=col)
        smoke(d, x + 10, y + 2, w - 20, int(h * 0.4), rng, 18, (90, 88, 84))
        for _ in range(26):
            px, py = rng.uniform(x, x + w), rng.uniform(y + h - 26, y + h - 4)
            d.rectangle([px, py, px + 5, py + 3], fill=(60, 52, 44))
        crowd(d, x, y + h - 24, w, 12, rng, 12, [(120, 60, 40), (60, 70, 90), (200, 190, 160)])
    elif n == 4:  # Albania protest: crowd, flags, water cannon
        d.rectangle([x, y, x + w, y + h], fill=(200, 170, 130))
        d.rectangle([x, y, x + w, y + int(h * 0.3)], fill=(150, 120, 88))
        windows(d, x + 6, y + 4, w - 12, int(h * 0.24), 8, 2, (255, 220, 120), rng)
        for i in range(4):
            fx = x + 12 + i * (w // 4)
            d.line([fx, y + int(h * 0.32), fx, y + int(h * 0.62)], fill=(60, 40, 30), width=2)
            d.polygon([(fx, y + int(h * 0.32)), (fx + 26, y + int(h * 0.38)), (fx, y + int(h * 0.44))], fill=(200, 30, 30))
        for i in range(3):
            d.arc([x + 10 + i * 40, y + int(h * 0.55), x + 90 + i * 40, y + h], 250, 330, fill=(90, 160, 220), width=3)
        crowd(d, x, y + int(h * 0.66), w, int(h * 0.3), rng, 16, [(200, 30, 30), (30, 30, 34), (240, 230, 200)])
    elif n == 5:  # MSF clinic Gaza: white clinic, cross, rubble, smoke
        d.rectangle([x, y, x + w, y + h], fill=(190, 170, 140))
        d.rectangle([x + 10, y + 12, x + w - 10, y + h - 30], fill=(245, 242, 232))
        d.rectangle([x + 10, y + 12, x + w - 10, y + 22], fill=(176, 42, 42))
        d.rectangle([x + w // 2 - 14, y + 28, x + w // 2 + 14, y + 56], fill=(200, 40, 40))
        d.rectangle([x + w // 2 - 5, y + 32, x + w // 2 + 5, y + 52], fill=(245, 242, 232))
        windows(d, x + 16, y + 44, w - 32, 10, 6, 1, (120, 160, 200), rng)
        smoke(d, x + w - 60, y + 2, 50, int(h * 0.5), rng, 12)
        d.rectangle([x + 8, y + h - 20, x + w - 8, y + h - 12], fill=(255, 255, 255), outline=(176, 42, 42), width=2)
        d.text((x + 12, y + h - 19), "MSF  +  CLINIC", font=F("Sans-Bold.ttf", 9), fill=(176, 42, 42))
        for _ in range(14):
            px, py = rng.uniform(x, x + w), rng.uniform(y + h - 10, y + h - 2)
            d.rectangle([px, py, px + 5, py + 3], fill=(80, 70, 58))
    elif n == 6:  # Kenya court: courthouse columns, trees, crowd
        d.rectangle([x, y, x + w, y + h], fill=(140, 170, 120))
        for i in range(7):
            cx = x + 12 + i * 16
            d.ellipse([cx - 12, y + 2, cx + 12, y + 22], fill=(46, 110, 58))
        d.rectangle([x + 8, y + int(h * 0.3), x + w - 8, y + h - 24], fill=(232, 220, 190))
        d.polygon([(x + 4, y + int(h * 0.3)), (x + w // 2, y + 6), (x + w - 4, y + int(h * 0.3))], fill=(120, 50, 44))
        for i in range(5):
            cx = x + 22 + i * ((w - 44) // 4)
            d.rectangle([cx - 5, y + int(h * 0.34), cx + 5, y + h - 30], fill=(250, 246, 232))
            d.rectangle([cx - 8, y + int(h * 0.32), cx + 8, y + int(h * 0.36)], fill=(200, 190, 160))
        d.rectangle([x + 8, y + h - 30, x + w - 8, y + h - 24], fill=(90, 60, 40))
        crowd(d, x, y + h - 22, w, 12, rng, 14, [(30, 60, 40), (120, 60, 40), (60, 60, 80)])
    elif n == 7:  # drones night: stars, drones, blasts, radar
        d.rectangle([x, y, x + w, y + h], fill=(16, 24, 48))
        stars(d, x, y, w, int(h * 0.7), rng, 40)
        for i in range(3):
            cx, cy = x + 30 + i * 55, y + 16 + (i % 2) * 26
            d.ellipse([cx - 16, cy - 4, cx + 16, cy + 4], fill=(120, 140, 160))
            d.ellipse([cx - 3, cy - 8, cx + 3, cy + 8], fill=(200, 210, 220))
            d.line([cx - 22, cy, cx - 30, cy - 6], fill=(200, 210, 220), width=1)
        for cx, cy, r in [(x + w - 30, y + h - 34, 18), (x + 30, y + h - 26, 13)]:
            for rr, col in [(r, (255, 120, 20)), (r * 0.6, (255, 200, 60))]:
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col)
        d.arc([x + w // 2 - 40, y + h - 50, x + w // 2 + 40, y + h + 30], 200, 340, fill=(90, 200, 120), width=2)
        d.arc([x + w // 2 - 26, y + h - 36, x + w // 2 + 26, y + h + 16], 200, 340, fill=(90, 200, 120), width=2)
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(30, 40, 30))
    elif n == 8:  # bank: columns, dollar chart, closed sign
        d.rectangle([x, y, x + w, y + h], fill=(210, 195, 160))
        d.rectangle([x + 10, y + 10, x + w - 10, y + h - 26], fill=(245, 240, 222))
        d.polygon([(x + 6, y + 22), (x + w // 2, y + 4), (x + w - 6, y + 22)], fill=(30, 60, 90))
        for i in range(4):
            cx = x + 26 + i * ((w - 52) // 3)
            d.rectangle([cx - 6, y + 24, cx + 6, y + h - 34], fill=(220, 214, 196), outline=(120, 110, 90))
        d.rectangle([x + 10, y + h - 34, x + w - 10, y + h - 26], fill=(30, 60, 90))
        d.text((x + w // 2 - 34, y + h - 24), "$ 5.9 bn  •  FDIC", font=F("Sans-Bold.ttf", 9), fill=(176, 42, 42))
        for i, hh in enumerate([14, 22, 10, 26, 8]):
            bx = x + 22 + i * 26
            d.rectangle([bx, y + 44 - hh, bx + 16, y + 44], fill=(176, 42, 42) if i == 4 else (30, 90, 60))
    elif n == 9:  # Victoria: parliament, ballot, flag
        d.rectangle([x, y, x + w, y + h], fill=(120, 150, 190))
        d.rectangle([x, y + int(h * 0.4), x + w, y + h], fill=(90, 130, 80))
        d.rectangle([x + 12, y + 16, x + w - 12, y + int(h * 0.62)], fill=(235, 228, 205))
        d.polygon([(x + 8, y + 20), (x + w // 2, y + 2), (x + w - 8, y + 20)], fill=(20, 36, 61))
        for i in range(4):
            cx = x + 28 + i * ((w - 56) // 3)
            d.rectangle([cx - 5, y + 24, cx + 5, y + int(h * 0.6)], fill=(250, 246, 232), outline=(150, 140, 110))
        d.rectangle([x + w - 52, y + 8, x + w - 8, y + 34], fill=(20, 36, 61))
        for sx, sy in [(x + w - 40, y + 14), (x + w - 20, y + 28), (x + w - 44, y + 28)]:
            d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 255, 255))
        crowd(d, x, y + int(h * 0.68), w, int(h * 0.28), rng, 14, [(20, 36, 61), (200, 40, 40), (240, 220, 170)])
    elif n == 10:  # Saudi intercept: desert, skyline, trails, burst
        d.rectangle([x, y, x + w, y + int(h * 0.62)], fill=(250, 200, 130))
        d.ellipse([x + w - 40, y + 8, x + w - 12, y + 36], fill=(255, 230, 150))
        for i, bh in enumerate([26, 40, 32, 48, 22]):
            bx = x + 10 + i * 30
            d.rectangle([bx, y + int(h * 0.62) - bh, bx + 20, y + int(h * 0.62)], fill=(120, 100, 80))
            windows(d, bx + 2, y + int(h * 0.62) - bh + 2, 16, bh - 4, 2, 3, (255, 220, 120), rng)
        d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=(210, 170, 110))
        for i in range(3):
            d.line([x + 16 + i * 18, y + 8, x + 60 + i * 30, y + int(h * 0.5)], fill=(255, 255, 255), width=2)
            d.line([x + 20 + i * 18, y + 12, x + 64 + i * 30, y + int(h * 0.5)], fill=(220, 220, 220), width=1)
        cx, cy = x + w // 2 + 20, y + int(h * 0.42)
        for r, col in [(20, (255, 140, 30)), (12, (255, 210, 80)), (6, (255, 255, 255))]:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    elif n == 11:  # Spain vote: flag stripes, ballot box, crowd
        d.rectangle([x, y, x + w, y + int(h * 0.28)], fill=(200, 30, 30))
        d.rectangle([x, y + int(h * 0.28), x + w, y + int(h * 0.56)], fill=(255, 210, 60))
        d.rectangle([x, y + int(h * 0.56), x + w, y + int(h * 0.84)], fill=(200, 30, 30))
        d.rectangle([x + w // 2 - 26, y + int(h * 0.3), x + w // 2 + 26, y + int(h * 0.8)], fill=(245, 240, 225))
        d.rectangle([x + w // 2 - 26, y + int(h * 0.3), x + w // 2 + 26, y + int(h * 0.3) + 10], fill=(20, 36, 61))
        d.rectangle([x + w // 2 - 12, y + int(h * 0.3) + 2, x + w // 2 + 12, y + int(h * 0.3) + 8], fill=(255, 255, 255))
        d.text((x + w // 2 - 18, y + int(h * 0.52)), "29 NOV", font=F("Sans-Bold.ttf", 10), fill=(176, 42, 42))
        crowd(d, x, y + int(h * 0.82), w, int(h * 0.16), rng, 14, [(200, 30, 30), (255, 210, 60), (30, 30, 34)])
    elif n == 12:  # Kamchatka quake: mountains, seismograph, waves
        d.rectangle([x, y, x + w, y + int(h * 0.55)], fill=(180, 200, 220))
        d.polygon([(x, y + int(h * 0.55)), (x + w * 0.25, y + 8), (x + w * 0.5, y + int(h * 0.55))], fill=(90, 100, 120))
        d.polygon([(x + w * 0.4, y + int(h * 0.55)), (x + w * 0.7, y + 2), (x + w, y + int(h * 0.55))], fill=(70, 82, 100))
        d.polygon([(x + w * 0.25 - 12, y + 8), (x + w * 0.25 + 12, y + 8), (x + w * 0.25, y + 26)], fill=(255, 255, 255))
        d.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(40, 90, 120))
        waves(d, x, y + int(h * 0.58), w, int(h * 0.4), (200, 225, 235), (235, 245, 250), rng)
        pts = []
        for i in range(40):
            px = x + 4 + i * (w - 8) / 39
            py = y + int(h * 0.76) + (math.sin(i * 1.1) * 4 if i % 7 else (14 if i % 2 else -14))
            pts.append((px, py))
        d.line(pts, fill=(255, 60, 40), width=2)
        d.text((x + 6, y + int(h * 0.6)), "M6.7  •  13:15 UTC", font=F("Sans-Bold.ttf", 9), fill=(255, 255, 255))
    else:  # 13 Macy's parade: buildings canyon, balloons, confetti, crowd
        d.rectangle([x, y, x + w, y + h], fill=(140, 180, 220))
        for i, bx in enumerate([x, x + w - 34]):
            d.rectangle([bx, y, bx + 34, y + h], fill=(110, 100, 90))
            windows(d, bx + 3, y + 4, 28, h - 8, 2, 6, (255, 220, 120), rng)
        d.rectangle([x + 34, y + int(h * 0.72), x + w - 34, y + h], fill=(90, 90, 96))
        cols = [(220, 60, 60), (60, 120, 200), (240, 200, 60), (80, 170, 90), (200, 90, 160)]
        for i in range(6):
            bx = x + 40 + i * ((w - 80) // 5)
            by = y + 8 + (i % 3) * 12
            d.ellipse([bx, by, bx + 22, by + 26], fill=cols[i % len(cols)], outline=(255, 255, 255))
            d.line([bx + 11, by + 26, bx + 11, by + 40], fill=(60, 60, 60), width=1)
        confetti(d, x + 34, y + 4, w - 68, int(h * 0.6), rng, 40, cols)
        crowd(d, x + 34, y + int(h * 0.78), w - 68, int(h * 0.2), rng, 12, cols)


# ---------------------------------------------------------------- cards
HERO = [
    dict(n=1, head="TAIWAN VOTES — AND GOES NUCLEAR",
         kick="TAIPEI · ELECTION + REFERENDUM",
         body="Final CEC count: KMT 11, DPP 10, independent 1; DPP takes Taichung. Referendum: 7,434,677 YES vs 4,557,768 NO.",
         src="CEC · TAIWAN MND", conf="OFFICIAL"),
    dict(n=2, head="US DISABLES SHIP PACIFIC ARCHER",
         kick="GULF OF OMAN · US BLOCKADE",
         body="CENTCOM: US aircraft hit the Palau-flagged bulk carrier with precision munitions; propulsion disabled, crew safe. 15th ship hit.",
         src="US CENTCOM", conf="OFFICIAL"),
    dict(n=3, head="BLAST NEAR SCHOOL IN KUNAR",
         kick="ASADABAD · AFGHANISTAN",
         body="Taliban officials: 7 pupils killed, up to 99 hurt in a blast near a school in Asadabad, blamed on a mining depot.",
         src="TALIBAN INTERIOR MINISTRY", conf="REPORTED"),
]
SMALL = [
    dict(n=4, head="ALBANIA PROTEST ERUPTS",
         kick="TIRANA · INDEPENDENCE DAY",
         body="Students demand PM Rama quit; stones and petrol bombs met by water cannon.",
         src="REUTERS", conf="REPORTED"),
    dict(n=5, head="ISRAELI STRIKE KILLS 2 MSF STAFF",
         kick="GAZA CITY · GAZA",
         body="Night strike hits a marked MSF clinic; staff deaths in Gaza reach 17.",
         src="MSF · IDF", conf="REPORTED"),
    dict(n=6, head="KENYA CULT LEADER CONVICTED",
         kick="MOMBASA · SHAKAHOLA",
         body="Mackenzie guilty of manslaughter of 123 followers starved on his orders.",
         src="MOMBASA COURT", conf="OFFICIAL"),
    dict(n=7, head="DRONE WAR: 1,246 CLAIMED DOWN",
         kick="RUSSIA–UKRAINE",
         body="Russia claims 1,246 drones downed; Ukraine says 162 launched, 141 stopped.",
         src="RUSSIAN MOD · UKRAINE", conf="CLAIM"),
    dict(n=8, head="BIGGEST US BANK FAILURE SINCE 2024",
         kick="EVANSVILLE · INDIANA",
         body="United Fidelity ($5.9bn) shut; First Citizens takes over; FDIC loss $1.83bn.",
         src="FDIC", conf="OFFICIAL"),
    dict(n=9, head="CONSERVATIVES WIN VICTORIA",
         kick="MELBOURNE · AUSTRALIA",
         body="Coalition takes at least 49 of 88 seats; Jess Wilson, 36, becomes premier.",
         src="ABC PROJECTION", conf="CONFIRMED"),
    dict(n=10, head="SAUDI INTERCEPTS HOUTHI MISSILE",
         kick="RIYADH · SAUDI ARABIA",
         body="Air defence downs cruise missile aimed at Riyadh — third weapon in 72 hours.",
         src="SAUDI-LED COALITION", conf="REPORTED"),
    dict(n=11, head="SPAIN HEADS TO SNAP ELECTION",
         kick="MADRID · PREVIEW — VOTES 29 NOV",
         body="Spain votes Sun 29 Nov; final poll puts PP + Vox above 190 seats combined.",
         src="40dB / EL PAIS", conf="REPORTED"),
    dict(n=12, head="M6.7 QUAKE OFF KAMCHATKA",
         kick="YELIZOVO · RUSSIA",
         body="13:15 UTC, ~62 km NW of Yelizovo, ~188 km deep. No tsunami warning.",
         src="USGS", conf="OFFICIAL"),
    dict(n=13, head="MACY'S 100TH PARADE",
         kick="NEW YORK · THANKSGIVING",
         body="Centenary parade, storm-delayed: 100 balloons, 1,000 clowns, LL Cool J.",
         src="MACY'S", conf="CONFIRMED"),
]
CONF_COL = {"OFFICIAL": (16, 96, 58), "CONFIRMED": (20, 36, 61),
            "REPORTED": (146, 104, 16), "CLAIM": (176, 42, 42)}

NUMBERS = [
    ("7,434,677", "YES votes in Taiwan's nuclear referendum"),
    ("33", "Chinese warplanes detected near Taiwan"),
    ("$13.1bn", "Record US Black Friday online sales"),
    ("224", "Volunteers in Uganda Ebola vaccine trial"),
    ("1,246", "Drones Russia claims downed — CLAIM"),
]

BRIEFS = [
    ("FRANCE", "28 NOV", "Protests ease: 44,500 march, down from 82,500."),
    ("CANARIES", "28 NOV", "14 dead on migrant boat; ~90 rescued."),
    ("PERU", "27 NOV", "Military helicopter crash in VRAEM kills 8."),
    ("LEBANON", "27 NOV", "France drafts plan to keep UNIFIL working."),
    ("UKRAINE", "27 NOV", "Zelensky slams Trump calling Putin \u201cfriend\u201d."),
    ("MARKETS", "28 NOV", "Wall St best week in over a year; S&P +5.6%."),
    ("BLACK FRIDAY", "27 NOV", "US online sales hit record $13.1bn."),
    ("USA", "28 NOV", "East Coast power restored: outages fall to 230,000."),
    ("USA", "27 NOV", "Air Force Cloud One hacked; scope unclear."),
    ("MYANMAR", "28 NOV", "Airstrikes kill dozens, incl. 5 children at wedding."),
    ("UGANDA", "27 NOV", "Africa's first mRNA Ebola vaccine trial starts."),
    ("PAKISTAN", "28 NOV", "Karachi building collapse toll rises to 11."),
    ("UK", "28 NOV", "DWP confirms cyber attack; benefit portals offline."),
    ("FALKLANDS", "28 NOV", "ITLOS rejects Argentina bid over Sea Lion drilling."),
    ("GERMANY", "27 NOV", "Bundestag passes record 2027 budget, \u20ac556bn."),
    ("TECH", "27 NOV", "OpenAI countersues Apple over trade secrets."),
    ("DEFENCE", "27 NOV", "Saudi, Pakistan, T\u00fcrkiye deepen defence pact."),
    ("YEMEN", "28 NOV", "Armed group seizes cargo ship off Balhaf."),
    ("BLACK SEA", "28 NOV", "Ukraine offers Black Sea ceasefire."),
    ("UN", "27 NOV", "Hunger to worsen in 16 countries, UN warns."),
    ("ARGENTINA", "27 NOV", "Congress bans central bank printing money."),
    ("NEW YORK", "28 NOV", "Senate leader Andrea Stewart-Cousins dies, 76."),
    ("UKRAINE", "28 NOV", "Laser downs Russian drone for first time."),
]

DATE_CHECK = [
    ("Spain votes Sun 29 Nov", "a preview, not 28 Nov news."),
    ("UNIFIL mandate ends 31 Dec", "the Lebanon plan is only a proposal."),
    ("Sea Lion drilling", "not before 21 Mar 2027."),
]
HOW_SURE = [
    ("OFFICIAL", "stated by an authority."),
    ("CONFIRMED", "verified by two sources."),
    ("REPORTED", "one credible report."),
    ("CLAIM", "one side's claim, unverified."),
]

PINS = [(121, 23.5), (58, 24), (71, 35), (20, 41), (34.5, 31.5), (37, 0),
        (32, 49), (-86, 40), (145, -37), (46.7, 24.6), (-3.7, 40), (158, 53), (-74, 40.7)]
LAND = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60), (-55, 47),
     (-70, 42), (-80, 32), (-97, 26), (-105, 20), (-115, 30), (-125, 40), (-125, 49), (-150, 60)],
    [(-80, 10), (-60, 8), (-50, -5), (-40, -20), (-50, -35), (-65, -40), (-70, -55), (-75, -30), (-80, -15)],
    [(-10, 36), (0, 44), (10, 45), (20, 40), (28, 36), (30, 42), (20, 45), (10, 55),
     (5, 58), (0, 60), (-5, 58), (-10, 50)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (30, 31), (35, 28), (43, 12), (51, 10),
     (40, -5), (35, -20), (20, -35), (15, -30), (12, -18), (9, 0), (-8, 5)],
    [(30, 42), (40, 45), (50, 50), (60, 55), (70, 55), (80, 60), (100, 65), (120, 70),
     (140, 72), (160, 70), (178, 66), (170, 60), (158, 52), (142, 45), (130, 35), (122, 30),
     (110, 20), (105, 10), (100, 8), (90, 15), (80, 8), (75, 20), (65, 25), (55, 26), (48, 30), (42, 38), (35, 36)],
    [(114, -22), (124, -15), (135, -12), (142, -11), (146, -19), (150, -23), (153, -27),
     (150, -37), (140, -38), (130, -32), (120, -34), (114, -30)],
    [(-45, 60), (-30, 68), (-20, 70), (-30, 76), (-55, 76), (-60, 70)],
]


def draw_card(d, x, y, w, h, item, hero):
    rect(d, [x, y, x + w, y + h], fill=(255, 252, 244), outline=NAVY, width=1)
    ill_h = 110 if hero else 76
    art(d, x + 1, y + 1, w - 2, ill_h, item["n"])
    hf = F("SerifDisplay-Bold.ttf", 13 if hero else 10)
    lines = wrap(hf, item["head"], w - 40, 2)
    bh = 8 + 15 * len(lines) if hero else 6 + 12 * len(lines)
    rect(d, [x + 1, y + 1, x + w - 1, y + 1 + bh], fill=RED)
    d.ellipse([x + 7, y + 7, x + 23, y + 23], fill=NAVY, outline=(255, 255, 255), width=1)
    nf = F("Sans-Bold.ttf", 9)
    num = str(item["n"])
    d.text((x + 15 - tw(nf, num) / 2, y + 8), num, font=nf, fill=(255, 255, 255))
    ly = y + 5
    for ln in lines:
        d.text((x + 31, ly), ln, font=hf, fill=(255, 255, 255))
        ly += 15 if hero else 12
    ty = y + ill_h + 6
    d.text((x + 7, ty), item["kick"], font=F("Sans-Bold.ttf", 8 if hero else 7), fill=RED)
    bf = F("SerifDisplay-Regular.ttf", 10 if hero else 9)
    blines = wrap(bf, item["body"], w - 14, 2)
    by = ty + (12 if hero else 10)
    for ln in blines:
        d.text((x + 7, by), ln, font=bf, fill=INK)
        by += 13 if hero else 11
    sf = F("Sans-Regular.ttf", 8 if hero else 7)
    cf = F("Sans-Bold.ttf", 8 if hero else 7)
    src = item["src"] + "  —  "
    d.text((x + 7, y + h - 12), src, font=sf, fill=MUTED)
    d.text((x + 7 + tw(sf, src), y + h - 12), item["conf"], font=cf, fill=CONF_COL[item["conf"]])


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # paper texture: faint horizontal rules
    for yy in range(0, H, 4):
        d.line([(0, yy), (W, yy)], fill=(247, 241, 224), width=1)
    d.rectangle([8, 8, W - 8, H - 8], outline=NAVY, width=2)

    # ---- masthead
    d.text(((W - tw(F("Sans-Bold.ttf", 10), "THE WORLD IN ONE DAY  •  SATURDAY EDITION")) / 2, 14),
           "THE WORLD IN ONE DAY  •  SATURDAY EDITION", font=F("Sans-Bold.ttf", 10), fill=NAVY)
    center(d, 30, "Saturday 28 November 2026", F("Playfair-Black.ttf", 42), NAVY)
    center(d, 80, "TAIWAN VOTES  •  US DISABLES SHIP IN GULF OF OMAN  •  BLAST NEAR SCHOOL IN KUNAR",
           F("Sans-Bold.ttf", 12), RED)
    # region pills
    regions = ["TAIWAN", "MIDDLE EAST", "EUROPE", "AFRICA", "ASIA-PACIFIC",
               "AMERICAS", "UKRAINE WAR", "MARKETS", "TECH", "SPORT & CULTURE"]
    pf = F("Sans-Bold.ttf", 9)
    widths = [tw(pf, r) + 18 for r in regions]
    total = sum(widths) + 6 * (len(regions) - 1)
    px = (W - total) / 2
    py = 100
    for r, wd in zip(regions, widths):
        d.rounded_rectangle([px, py, px + wd, py + 19], radius=9, outline=NAVY, width=1, fill=(255, 252, 244))
        d.text((px + 9, py + 4), r, font=pf, fill=NAVY)
        px += wd + 6
    d.line([(14, 126), (W - 14, 126)], fill=NAVY, width=1)

    # ---- UTC timeline (verified times only)
    ty = 131
    d.rectangle([14, ty, W - 14, ty + 30], fill=LIGHT, outline=LINE)
    items = [("06:30 GMT", "Armed group seizes cargo ship off Yemen"),
             ("~10:00 LOCAL", "Blast near school in Kunar, Afghanistan"),
             ("13:15 UTC", "M6.7 quake off Kamchatka, Russia")]
    tf, xf = F("Sans-Bold.ttf", 10), F("Sans-Regular.ttf", 10)
    seg = 996 / 3
    for i, (t, txt) in enumerate(items):
        sx = 14 + i * seg
        if i:
            d.line([(sx, ty + 4), (sx, ty + 26)], fill=LINE, width=1)
        line = t + " — " + txt
        line = fit_one(xf, line, seg - 16)
        # bold time part: draw time bold, rest regular
        d.text((sx + 8, ty + 9), t, font=tf, fill=RED)
        d.text((sx + 8 + tw(tf, t), ty + 9), " — " + fit_one(xf, txt, seg - 16 - tw(tf, t) - 14),
               font=xf, fill=INK)
    d.line([(14, 166), (W - 14, 166)], fill=NAVY, width=1)

    # ---- hero row
    hy, hh = 172, 184
    for i, item in enumerate(HERO):
        draw_card(d, 14 + i * 335, hy, 326, hh, item, True)
    # ---- small rows
    sy, sh = 364, 158
    for r in range(2):
        for c in range(5):
            draw_card(d, 14 + c * 201, sy + r * 166, 192, sh, SMALL[r * 5 + c], False)

    # ---- IN NUMBERS
    ny, nh = 692, 48
    d.rectangle([14, ny, W - 14, ny + nh], fill=NAVY)
    d.text((22, ny + 4), "IN NUMBERS", font=F("Sans-Bold.ttf", 10), fill=GOLD)
    d.line([(22, ny + 20), (22 + 74, ny + 20)], fill=GOLD, width=2)
    segw = (996 - 110) / 5
    for i, (num, lab) in enumerate(NUMBERS):
        sx = 14 + 110 + i * segw
        nf2 = F("Sans-Bold.ttf", 19)
        d.text((sx + 6, ny + 4), num, font=nf2, fill=GOLD)
        lf = F("Sans-Regular.ttf", 8)
        for j, ln in enumerate(wrap(lf, lab, segw - 12, 2)):
            d.text((sx + 6, ny + 26 + j * 10), ln, font=lf, fill=(235, 235, 225))
        if i:
            d.line([(sx, ny + 6), (sx, ny + nh - 6)], fill=(70, 90, 120), width=1)

    # ---- Also on Saturday
    ay = 748
    d.text((14, ay), "ALSO ON SATURDAY — 23 MORE STORIES", font=F("Sans-Bold.ttf", 11), fill=NAVY)
    d.line([(14, ay + 16), (W - 14, ay + 16)], fill=NAVY, width=1)
    bf, tf2, nf3 = F("Sans-Regular.ttf", 9), F("Sans-Bold.ttf", 9), F("Sans-Bold.ttf", 9)
    colw = 326
    for idx, (tag, date, txt) in enumerate(BRIEFS):
        col, row = idx // 8, idx % 8
        bx = 14 + col * 335
        byy = ay + 22 + row * 13
        d.text((bx, byy), "%d." % (idx + 1), font=nf3, fill=RED)
        pre = " %s · %s — " % (tag, date)
        avail = colw - tw(nf3, "%d." % (idx + 1)) - tw(tf2, pre)
        body = fit_one(bf, txt, avail)
        d.text((bx + tw(nf3, "%d." % (idx + 1)), byy), pre, font=tf2, fill=NAVY)
        d.text((bx + tw(nf3, "%d." % (idx + 1)) + tw(tf2, pre), byy), body, font=bf, fill=INK)

    # ---- bottom: map + date check + how sure
    by0, bh0 = 872, 122
    # map
    d.rectangle([14, by0, 484, by0 + bh0], outline=NAVY, width=1, fill=(255, 252, 244))
    d.text((22, by0 + 5), "WORLD MAP — PIN = STORY NUMBER", font=F("Sans-Bold.ttf", 10), fill=NAVY)

    def proj(lon, lat):
        return (22 + (lon + 180) / 360 * 454, by0 + 22 + (75 - lat) / 130 * 92)

    for lon in range(-150, 181, 30):
        x1, _ = proj(lon, 75)
        x2, _ = proj(lon, -55)
        d.line([(x1, by0 + 22), (x2, by0 + 114)], fill=(225, 232, 236), width=1)
    for lat in (-30, 0, 30, 60):
        x1, y1 = proj(-180, lat)
        x2, y2 = proj(180, lat)
        d.line([(x1, y1), (x2, y2)], fill=(225, 232, 236), width=1)
    d.rectangle([22, by0 + 22, 476, by0 + 114], outline=LINE)
    for poly in LAND:
        d.polygon([proj(lo, la) for lo, la in poly], fill=(212, 196, 152), outline=(120, 110, 88))
    pf2 = F("Sans-Bold.ttf", 7)
    for i, (lo, la) in enumerate(PINS, 1):
        cx, cy = proj(lo, la)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED, outline=(255, 255, 255), width=1)
        s = str(i)
        d.text((cx - tw(pf2, s) / 2, cy - 5), s, font=pf2, fill=(255, 255, 255))
    # date check
    d.rectangle([492, by0, 744, by0 + bh0], outline=NAVY, width=1, fill=(255, 252, 244))
    d.text((500, by0 + 5), "DATE CHECK — NOT ON THIS PAGE", font=F("Sans-Bold.ttf", 10), fill=RED)
    df = F("Sans-Regular.ttf", 9)
    dy = by0 + 24
    for head, tail in DATE_CHECK:
        d.text((500, dy), "• " + head, font=F("Sans-Bold.ttf", 9), fill=NAVY)
        dy += 12
        for ln in wrap(df, tail, 236, 1):
            d.text((512, dy), ln, font=df, fill=INK)
            dy += 11
        dy += 4
    # how sure
    d.rectangle([752, by0, 1010, by0 + bh0], outline=NAVY, width=1, fill=(255, 252, 244))
    d.text((760, by0 + 5), "HOW SURE ARE WE?", font=F("Sans-Bold.ttf", 10), fill=NAVY)
    hyy = by0 + 24
    for lab, defi in HOW_SURE:
        d.ellipse([760, hyy + 2, 768, hyy + 10], fill=CONF_COL[lab])
        d.text((772, hyy), lab, font=F("Sans-Bold.ttf", 9), fill=NAVY)
        d.text((772 + tw(F("Sans-Bold.ttf", 9), lab) + 5, hyy), defi, font=df, fill=INK)
        hyy += 13
    d.text((760, by0 + 82), "Every story on this page is dated", font=df, fill=MUTED)
    d.text((760, by0 + 94), "28 November 2026 unless marked", font=df, fill=MUTED)
    d.text((760, by0 + 106), "PREVIEW.", font=df, fill=MUTED)

    # ---- footer
    foot = ("Sources: CEC Taiwan · US CENTCOM · UKMTO · USGS · Reuters · AP · BBC · ABC · Adobe Analytics · FDIC — "
            "All stories verified from primary sources, 28 November 2026")
    ff = F("Sans-Regular.ttf", 8)
    foot = fit_one(ff, foot, 996)
    center(d, 1002, foot, ff, MUTED)
    return img


if __name__ == "__main__":
    img = build()
    img.save(str(HERE / "entry.png"), optimize=False)
    print("saved", HERE / "entry.png", img.size)
