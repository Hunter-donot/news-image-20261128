#!/usr/bin/env python3
"""Draw the front page for Saturday 28 November 2026.

Fresh build: 46 verified stories, 11 regions, 13 drawn scenes, a world map
with 13 numbered markers, a UTC timeline, a date check and a day in numbers.
All drawing is done with Pillow primitives; the output is deterministic:
running this script twice produces byte-identical PNG files.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")

W, H = 1024, 1024
INK = (17, 17, 17)
PAPER = (247, 243, 234)
PAPER_DARK = (238, 231, 214)
RULE = (17, 17, 17)
GREY = (92, 86, 76)
RED = (176, 30, 36)
BLUE = (29, 78, 137)
GREEN = (30, 107, 58)
AMBER = (154, 106, 0)
SKY = (207, 224, 232)
LAND = (216, 210, 190)
LAND_LINE = (138, 130, 114)
GOLD = (184, 148, 44)
SCENE_BG = {
    "ballot": (214, 228, 240),
    "ship": (198, 220, 232),
    "blast": (246, 226, 188),
    "crowd": (228, 226, 220),
    "clinic": (236, 232, 224),
    "court": (226, 220, 206),
    "drones": (52, 62, 78),
    "bank": (222, 226, 218),
    "missile": (250, 214, 190),
    "vote": (220, 232, 210),
    "quake": (232, 214, 196),
    "city": (206, 216, 228),
}


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


F_MAST = lambda s: font("ArchivoBlack-Regular.ttf", s)
F_BOLD = lambda s: font("ZillaSlab-Bold.ttf", s)
F_SEMI = lambda s: font("ZillaSlab-SemiBold.ttf", s)
F_REG = lambda s: font("ZillaSlab-Regular.ttf", s)


def wrap(draw, text, fnt, max_w, max_lines=None):
    """Greedy word wrap; optionally trim to max_lines with an ellipsis."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and draw.textlength(lines[-1] + " ...", font=fnt) > max_w:
            lines[-1] = lines[-1].rsplit(" ", 1)[0] if " " in lines[-1] else ""
        lines[-1] = (lines[-1] + " ...").strip()
    return lines


def para(draw, x, y, text, fnt, max_w, lh, fill=INK, max_lines=None):
    lines = wrap(draw, text, fnt, max_w, max_lines)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def chip(draw, x, y, label, bg):
    """Small confidence chip; returns the width used."""
    fnt = F_BOLD(10)
    tw = draw.textlength(label, font=fnt)
    w = int(tw) + 10
    h = 14
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    draw.text((x + 5, y + 2), label, font=fnt, fill=(255, 255, 255))
    return w


def chip_color(kind):
    return {"CONFIRMED": GREEN, "REPORTED": AMBER, "CLAIM": RED}[kind]


def rule(draw, x, y, w, weight=1, fill=RULE):
    draw.rectangle([x, y, x + w, y + weight - 1], fill=fill)


def hline(draw, x, y, w, fill=GREY):
    draw.line([x, y, x + w, y], fill=fill, width=1)

# ---------------------------------------------------------------- scenes
# Each scene is a small flat illustration drawn with primitives only.
# The number baked into a scene is its story number on the page.

def scene_frame(d, x, y, w, h, bg, num):
    d.rectangle([x, y, x + w, y + h], fill=bg, outline=INK, width=1)
    fnt = F_BOLD(11)
    d.ellipse([x + 3, y + 3, x + 19, y + 19], fill=RED)
    tw = d.textlength(str(num), font=fnt)
    d.text((x + 11 - tw / 2, y + 4), str(num), font=fnt, fill=(255, 255, 255))


def scene_ballot(d, x, y, w, h, num, box_col, lid_col):
    scene_frame(d, x, y, w, h, SCENE_BG["ballot"], num)
    bx, by, bw, bh = x + w // 2 - 36, y + h - 56, 72, 44
    d.rectangle([bx, by, bx + bw, by + bh], fill=box_col, outline=INK, width=2)
    d.rectangle([bx - 5, by - 9, bx + bw + 5, by], fill=lid_col, outline=INK, width=2)
    d.rectangle([bx + 22, by - 6, bx + 50, by - 2], fill=INK)
    d.polygon([(bx + 14, y + 28), (bx + 34, y + 18), (bx + 44, y + 32),
               (bx + 24, y + 44)], fill=(255, 255, 255), outline=INK)
    d.line([bx + 20, y + 32, bx + 28, y + 40, bx + 38, y + 26],
           fill=GREEN, width=3)


def scene_ship(d, x, y, w, h, num):
    scene_frame(d, x, y, w, h, SCENE_BG["ship"], num)
    for i, yy in enumerate((y + h - 22, y + h - 12)):
        for k in range(5):
            xx = x + 6 + k * 26 + (i * 8)
            d.arc([xx, yy, xx + 22, yy + 12], 180, 360, fill=BLUE, width=2)
    d.polygon([(x + 18, y + h - 34), (x + w - 18, y + h - 34),
               (x + w - 30, y + h - 20), (x + 30, y + h - 20)],
              fill=(120, 60, 40), outline=INK)
    d.rectangle([x + w // 2 - 8, y + h - 62, x + w // 2 + 14, y + h - 34],
                fill=(240, 240, 235), outline=INK, width=2)
    d.line([x + w // 2 + 3, y + h - 62, x + w // 2 + 3, y + 26], fill=INK, width=2)
    d.ellipse([x + w - 52, y + 26, x + w - 22, y + 56], outline=RED, width=3)
    d.line([x + w - 52, y + 41, x + w - 22, y + 41], fill=RED, width=2)
    d.line([x + w - 37, y + 26, x + w - 37, y + 56], fill=RED, width=2)


def scene_blast(d, x, y, w, h, num):
    scene_frame(d, x, y, w, h, SCENE_BG["blast"], num)
    d.rectangle([x + 14, y + h - 46, x + w - 44, y + h - 12],
                fill=(250, 246, 232), outline=INK, width=2)
    d.polygon([(x + 14, y + h - 46), (x + w // 2 - 8, y + h - 62),
               (x + w - 44, y + h - 46)], fill=(176, 30, 36), outline=INK)
    for i in range(3):
        wx = x + 26 + i * 20
        d.rectangle([wx, y + h - 38, wx + 10, y + h - 26], outline=INK, width=1)
    d.rectangle([x + w // 2 - 6, y + h - 30, x + w // 2 + 6, y + h - 12],
                fill=(90, 60, 40), outline=INK, width=1)
    cx, cy = x + w - 30, y + 30
    pts = []
    import math
    for i in range(12):
        ang = math.pi * i / 6
        r = 20 if i % 2 == 0 else 9
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=(240, 140, 30), outline=RED)
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED)


def scene_crowd(d, x, y, w, h, num):
    scene_frame(d, x, y, w, h, SCENE_BG["crowd"], num)
    cols = [(176, 30, 36), (29, 78, 137), (30, 107, 58), (90, 60, 40)]
    for i in range(4):
        cx = x + 18 + i * 20
        d.ellipse([cx - 7, y + h - 52, cx + 7, y + h - 38], fill=(222, 190, 160),
                  outline=INK, width=1)
        d.pieslice([cx - 11, y + h - 40, cx + 11, y + h - 12], 180, 360,
                   fill=cols[i], outline=INK, width=1)
    d.rectangle([x + 12, y + 12, x + 62, y + 30], fill=(255, 255, 255),
                outline=INK, width=2)
    d.line([x + 37, y + 30, x + 37, y + h - 52], fill=INK, width=2)
    d.text((x + 15, y + 15), "RESIGN", font=F_BOLD(10), fill=RED)
    for i in range(3):
        d.ellipse([x + w - 30 + i * 6, y + 16 + i * 3, x + w - 18 + i * 6,
                   y + 28 + i * 3], fill=(200, 200, 200), outline=GREY, width=1)


def scene_clinic(d, x, y, w, h, num):
    scene_frame(d, x, y, w, h, SCENE_BG["clinic"], num)
    d.rectangle([x + 16, y + h - 52, x + w - 16, y + h - 12],
                fill=(255, 255, 255), outline=INK, width=2)
    d.rectangle([x + w // 2 - 16, y + 16, x + w // 2 + 16, y + 48],
                fill=(255, 255, 255), outline=INK, width=2)
    d.rectangle([x + w // 2 - 4, y + 21, x + w // 2 + 4, y + 43], fill=RED)
    d.rectangle([x + w // 2 - 11, y + 28, x + w // 2 + 11, y + 36], fill=RED)
    for i in range(3):
        wx = x + 26 + i * 22
        d.rectangle([wx, y + h - 40, wx + 10, y + h - 28], outline=INK, width=1)
    d.rectangle([x + w // 2 - 7, y + h - 30, x + w // 2 + 7, y + h - 12],
                fill=(90, 60, 40), outline=INK, width=1)


def scene_court(d, x, y, w, h, num):
    scene_frame(d, x, y, w, h, SCENE_BG["court"], num)
    d.polygon([(x + 12, y + h - 58), (x + w // 2, y + h - 76),
               (x + w - 12, y + h - 58)], fill=(90, 60, 40), outline=INK)
    for i in range(3):
        cx = x + 24 + i * 24
        d.rectangle([cx - 3, y + h - 56, cx + 3, y + h - 18], fill=(250, 246, 232),
                    outline=INK, width=1)
    d.rectangle([x + 12, y + h - 18, x + w - 12, y + h - 12],
                fill=(90, 60, 40), outline=INK)
    d.rectangle([x + w - 44, y + 18, x + w - 20, y + 30], fill=(120, 70, 40),
                outline=INK, width=2)
    d.line([x + w - 32, y + 30, x + w - 32, y + 52], fill=(120, 70, 40), width=4)
    d.rectangle([x + w - 46, y + 52, x + w - 18, y + 58], fill=(120, 70, 40),
                outline=INK, width=1)


def scene_drones(d, x, y, w, h, num):
    scene_frame(d, x, y, w, h, SCENE_BG["drones"], num)
    for i, (dx, dy, s) in enumerate(((22, 24, 1.0), (52, 14, 0.8),
                                     (78, 30, 1.0), (38, 48, 0.7), (66, 56, 0.8))):
        cx, cy = x + dx, y + dy
        d.ellipse([cx - 6 * s, cy - 3 * s, cx + 6 * s, cy + 3 * s],
                  fill=(230, 230, 230), outline=INK, width=1)
        d.line([cx - 10 * s, cy - 5 * s, cx + 10 * s, cy - 5 * s],
               fill=(200, 200, 200), width=2)
        d.line([cx - 10 * s, cy + 5 * s, cx + 10 * s, cy + 5 * s],
               fill=(200, 200, 200), width=2)
    for i in range(3):
        xx = x + 12 + i * 30
        d.line([xx, y + h - 12, xx + 8, y + h - 20, xx + 16, y + h - 12],
               fill=(240, 140, 30), width=2)


def scene_bank(d, x, y, w, h, num):
    scene_frame(d, x, y, w, h, SCENE_BG["bank"], num)
    d.polygon([(x + 14, y + h - 62), (x + w // 2, y + h - 80),
               (x + w - 14, y + h - 62)], fill=(90, 60, 40), outline=INK)
    for i in range(4):
        cx = x + 22 + i * 20
        d.rectangle([cx - 3, y + h - 60, cx + 3, y + h - 18], fill=(250, 246, 232),
                    outline=INK, width=1)
    d.rectangle([x + 14, y + h - 18, x + w - 14, y + h - 12],
                fill=(90, 60, 40), outline=INK)
    d.rectangle([x + w // 2 - 26, y + h - 34, x + w // 2 + 26, y + h - 18],
                fill=(176, 30, 36), outline=INK, width=1)
    d.text((x + w // 2 - 21, y + h - 33), "CLOSED", font=F_BOLD(10),
           fill=(255, 255, 255))


def scene_missile(d, x, y, w, h, num):
    scene_frame(d, x, y, w, h, SCENE_BG["missile"], num)
    base = y + h - 12
    for i, (bx, bw, bh) in enumerate(((14, 14, 26), (32, 12, 40),
                                      (48, 16, 32), (68, 12, 48))):
        d.rectangle([x + bx, base - bh, x + bx + bw, base],
                    fill=(120, 120, 120), outline=INK, width=1)
    d.arc([x + 8, y + 8, x + w - 8, y + h - 30], 200, 330, fill=RED, width=3)
    mx, my = x + w - 34, y + 30
    d.line([mx - 12, my + 14, mx, my - 6], fill=INK, width=3)
    d.polygon([(mx - 4, my - 8), (mx + 4, my - 8), (mx, my - 16)],
              fill=RED, outline=INK)
    import math
    pts = []
    for i in range(10):
        ang = math.pi * i / 5
        r = 13 if i % 2 == 0 else 6
        pts.append((mx + r * math.cos(ang), my + r * math.sin(ang)))
    d.polygon(pts, fill=(240, 200, 40), outline=RED)


def scene_vote(d, x, y, w, h, num):
    scene_ballot(d, x, y, w, h, num, (30, 107, 58), (22, 84, 46))
    d.rectangle([x + 8, y + h - 16, x + 30, y + h - 4], fill=GREEN)
    d.text((x + 10, y + h - 15), "VIC", font=F_BOLD(9), fill=(255, 255, 255))


def scene_volcano(d, x, y, w, h, num):
    scene_frame(d, x, y, w, h, SCENE_BG["quake"], num)
    d.polygon([(x + 10, y + h - 12), (x + w // 2 - 6, y + 30),
               (x + w // 2 + 14, y + 30), (x + w - 10, y + h - 12)],
              fill=(90, 60, 40), outline=INK)
    d.polygon([(x + w // 2 - 6, y + 30), (x + w // 2 + 14, y + 30),
               (x + w // 2 + 8, y + 42), (x + w // 2, y + 36)],
              fill=(250, 246, 232), outline=INK)
    for i, (sx, sy) in enumerate(((30, 18), (44, 12), (58, 18))):
        d.ellipse([x + sx, y + sy, x + sx + 14, y + sy + 10],
                  fill=(200, 200, 200), outline=GREY, width=1)
    d.line([(x + 8, y + h - 26), (x + 22, y + h - 34), (x + 34, y + h - 20),
            (x + 48, y + h - 36), (x + 62, y + h - 22), (x + 76, y + h - 34),
            (x + 90, y + h - 24)], fill=RED, width=2)


def scene_cityquake(d, x, y, w, h, num):
    scene_frame(d, x, y, w, h, SCENE_BG["city"], num)
    base = y + h - 12
    for i, (bx, bw, bh) in enumerate(((12, 16, 34), (32, 14, 52),
                                      (50, 18, 44), (72, 12, 30))):
        d.rectangle([x + bx, base - bh, x + bx + bw, base],
                    fill=(110, 120, 140), outline=INK, width=1)
    d.line([(x + 30, y + 16), (x + 38, y + 26), (x + 30, y + 36),
            (x + 40, y + 48), (x + 32, y + 58), (x + 42, y + 70)],
           fill=RED, width=3)
    for i, yy in enumerate((y + 20, y + 34, y + 48)):
        d.line([x + w - 34, yy, x + w - 18, yy], fill=AMBER, width=2)
    d.line([x + 8, base, x + w - 8, base], fill=INK, width=2)

# ---------------------------------------------------------------- map

CONTINENTS = {
    "namerica": [(0.03, 0.18), (0.08, 0.08), (0.16, 0.05), (0.24, 0.08),
                 (0.30, 0.16), (0.29, 0.26), (0.24, 0.30), (0.20, 0.42),
                 (0.16, 0.50), (0.12, 0.44), (0.10, 0.32), (0.05, 0.28)],
    "greenland": [(0.31, 0.06), (0.36, 0.04), (0.37, 0.12), (0.32, 0.14)],
    "samerica": [(0.24, 0.52), (0.30, 0.50), (0.34, 0.58), (0.33, 0.72),
                 (0.29, 0.88), (0.26, 0.80), (0.23, 0.64)],
    "europe": [(0.44, 0.14), (0.49, 0.08), (0.55, 0.10), (0.57, 0.18),
               (0.55, 0.26), (0.50, 0.30), (0.45, 0.24)],
    "africa": [(0.46, 0.36), (0.54, 0.30), (0.62, 0.36), (0.63, 0.50),
               (0.59, 0.68), (0.54, 0.76), (0.50, 0.62), (0.47, 0.48)],
    "asia": [(0.57, 0.10), (0.68, 0.05), (0.82, 0.07), (0.95, 0.10),
             (0.98, 0.20), (0.93, 0.28), (0.88, 0.34), (0.84, 0.44),
             (0.79, 0.50), (0.74, 0.42), (0.70, 0.34), (0.64, 0.30),
             (0.59, 0.22)],
    "seasia": [(0.82, 0.56), (0.86, 0.54), (0.87, 0.62), (0.83, 0.64)],
    "oceania": [(0.87, 0.72), (0.94, 0.70), (0.96, 0.78), (0.91, 0.86),
                (0.87, 0.80)],
}
# (fx, fy) inside the map box, one marker per drawn scene, in story order.
MARKERS = [
    (0.88, 0.42), (0.70, 0.44), (0.75, 0.28), (0.53, 0.24), (0.59, 0.42),
    (0.60, 0.68), (0.56, 0.18), (0.20, 0.36), (0.93, 0.82), (0.63, 0.56),
    (0.45, 0.34), (0.97, 0.16), (0.13, 0.42),
]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY, outline=INK, width=1)
    # reserve a title strip at the top; land sits below it
    oy, oh = y + 20, h - 20
    for fx in (0.25, 0.5, 0.75):
        d.line([x + w * fx, oy, x + w * fx, y + h], fill=(255, 255, 255), width=1)
    for fy in (0.33, 0.66):
        d.line([x, oy + oh * fy, x + w, oy + oh * fy], fill=(255, 255, 255),
               width=1)
    for poly in CONTINENTS.values():
        pts = [(x + fx * w, oy + fy * oh) for fx, fy in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    d.text((x + 8, y + 5), "THE WORLD MAP — NUMBERS MATCH THE STORIES IN ORDER",
           font=F_BOLD(11), fill=INK)
    fnt = F_BOLD(10)
    for i, (fx, fy) in enumerate(MARKERS, start=1):
        cx, cy = x + fx * w, oy + fy * oh
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED, outline=(255, 255, 255),
                  width=2)
        tw = d.textlength(str(i), font=fnt)
        d.text((cx - tw / 2, cy - 6), str(i), font=fnt, fill=(255, 255, 255))


# ---------------------------------------------------------------- data
# All facts verified for 28 November 2026 from primary sources (Reuters, AP,
# BBC, CEC Taiwan, USGS, FDIC, CENTCOM, UKMTO, ITLOS, ONS, UN News, ABC).

TOP3 = [
    dict(num=1, scene="ballot_taiwan", region="EAST ASIA", chip="CONFIRMED",
         head="Taiwan votes: DPP doubles its seats as nuclear power returns",
         body=("DPP takes 10 of 22 mayor and county chief seats, up from 5, "
               "winning Taichung; KMT holds 11. Referendum No. 22 passes "
               "7,434,677 to 4,557,768, repealing the nuclear-free policy. "
               "China flew 33 warplanes near the island on polling day."),
         src="CEC Taiwan  •  Reuters"),
    dict(num=2, scene="ship", region="MIDDLE EAST", chip="CONFIRMED",
         head="US disables the Pacific Archer in the Gulf of Oman",
         body=("US aircraft fired precision munitions at the stern of the "
               "Palau-flagged bulk carrier after it left Bandar Abbas, "
               "disabling its propulsion; the crew was unharmed. The 15th "
               "ship disabled since the Iran blockade began; Tehran vows to "
               "keep closing Hormuz."),
         src="CENTCOM  •  AP"),
    dict(num=3, scene="blast", region="CENTRAL ASIA", chip="CONFIRMED",
         head="Blast by a school in Kunar kills 7 pupils, hurts up to 99",
         body=("The morning explosion in Asadabad came from a mining firm's "
               "explosives depot beside a secondary school, investigators "
               "say, in a suspected case of negligence. It was the day's "
               "deadliest single blast for children."),
         src="Reuters  •  Taliban interior ministry"),
]

SMALL10 = [
    dict(num=4, scene="crowd", region="EUROPE", chip="REPORTED",
         head="Protest turns violent in Tirana",
         body=("Stones, petrol bombs on Independence Day; police use tear gas."),
         src="AP"),
    dict(num=5, scene="clinic", region="MIDDLE EAST", chip="REPORTED",
         head="Israeli strike kills 2 MSF staff",
         body=("Night strike hit a marked MSF clinic; Israel claims Hamas link."),
         src="MSF  •  AP"),
    dict(num=6, scene="court", region="AFRICA", chip="CONFIRMED",
         head="Cult leader guilty of 123 deaths",
         body=("Guilty of manslaughter of 123 followers starved on his orders."),
         src="Reuters"),
    dict(num=7, scene="drones", region="EASTERN EUROPE", chip="CLAIM",
         head="Russia claims 1,246 drones downed",
         body=("Claim unverified; Kyiv says 162 drones launched, 141 downed."),
         src="Reuters  •  Kyiv"),
    dict(num=8, scene="bank", region="N. AMERICA", chip="CONFIRMED",
         head="Biggest US bank failure since 2024",
         body=("Regulators shut United Fidelity; FDIC sees $1.83bn loss."),
         src="FDIC  •  CNN"),
    dict(num=9, scene="vote", region="OCEANIA", chip="CONFIRMED",
         head="Labor's 12 years end in Victoria",
         body=("Coalition takes 49 of 88 seats; Jess Wilson, 36, to be premier."),
         src="ABC"),
    dict(num=10, scene="missile", region="MIDDLE EAST", chip="CONFIRMED",
         head="Missile downed over Riyadh",
         body=("Third weapon in 72 hours; Houthis claim airport, energy hits."),
         src="Reuters"),
    dict(num=11, scene="ballot_spain", region="W. EUROPE", chip="CONFIRMED",
         head="Spain votes tomorrow; right leads",
         body=("Snap vote Sunday; final poll puts PP plus Vox above 190 seats."),
         src="El País  •  40dB"),
    dict(num=12, scene="volcano", region="EAST ASIA", chip="CONFIRMED",
         head="M6.7 quake off Kamchatka",
         body=("13:15 UTC quake 62 km from Yelizovo; no casualties reported."),
         src="USGS"),
    dict(num=13, scene="cityquake", region="N. AMERICA", chip="CONFIRMED",
         head="M5.0 quake rattles Los Angeles",
         body=("9:30 a.m. tremor off Manhattan Beach, strongest since 2014."),
         src="USGS  •  AP"),
]

BRIEFS = [
    ("France: 44,500 march against violence against women.", "AP"),
    ("14 dead on migrant boat off Canary Islands; ~90 rescued.", "Reuters"),
    ("Peru helicopter crash in VRAEM valley kills 8.", "AP"),
    ("France readies UN plan to keep UNIFIL working in Lebanon.", "AP"),
    ("Zelensky: 'strange' Trump called Putin 'my friend'.", "BBC"),
    ("Wall Street's best week since April 2025: S&P 500 up 5.6%.", "AP"),
    ("Black Friday online sales hit record $13.1bn, up 11.1%.", "Adobe"),
    ("East Coast outages fall to 230,000 after storm peak.", "poweroutage.us"),
    ("Macy's 100th parade marches a day late, with 100 balloons.", "AP"),
    ("Hackers breach US Air Force Cloud One, reach control plane.", "Reuters"),
    ("Myanmar school strike kills 30+, opposition says.", "Reuters"),
    ("Uganda launches Africa's first mRNA Ebola vaccine trial.", "Reuters"),
    ("Karachi building collapse toll rises to 11; 8 still missing.", "AP"),
    ("UK welfare dept confirms cyber attack; portals offline.", "DWP"),
    ("ITLOS rejects Argentina bid 18–3 to halt Falklands drilling.", "ITLOS"),
    ("Germany passes record €556bn budget for 2027.", "Bundestag"),
    ("OpenAI countersues Apple over stolen trade secrets.", "Reuters"),
    ("Saudi, Pakistan, Türkiye deepen joint defence pact.", "AP"),
    ("Armed group boards cargo ship off Yemen, takes control.", "UKMTO"),
    ("Ukraine offers Black Sea ceasefire; Moscow has not replied.", "Reuters"),
    ("UN: hunger to worsen in 16 countries in six months.", "UN"),
    ("Argentina bans central bank from printing money for bills.", "Congress"),
    ("NY Senate leader Andrea Stewart-Cousins dies at 76.", "AP"),
    ("Ukraine says a laser downed a Russian jet-powered drone.", "Kyiv"),
    ("Canada top court largely upholds Quebec Bill 21 ban.", "Supreme Court"),
    ("Kuwait summons Iran envoy after drone kills two Italians.", "AFP"),
    ("India shares delimitation map: Lok Sabha seats 543 → 816.", "Govt of India"),
    ("Alaska pilot asks Supreme Court for seaplane seized over beer.", "Reuters"),
    ("Brazil rebukes Macron for calling its meat 'doped'.", "Reuters"),
    ("UK net migration falls to 77,000, lowest since 1997.", "ONS"),
    ("Netanyahu offers to go second in unity govt led by Eisenkot.", "Reuters"),
    ("Eight nations urge Palestinian Authority to hold elections.", "Reuters"),
    ("Iran urges Iraq to reject US interference in trade.", "Reuters"),
]

NUMBERS = [
    ("1,246", "drones Russia claims downed in one night"),
    ("$13.1bn", "record Black Friday online sales"),
    ("7,434,677", "YES votes in Taiwan's nuclear referendum"),
    ("33", "Chinese warplanes near Taiwan on polling day"),
    ("49 of 88", "seats for the coalition in Victoria"),
    ("77,000", "UK net migration, lowest since 1997"),
]

TIMELINE = [
    ("05:30 UTC", "Blast beside a school in Kunar, Afghanistan (10:00 local)"),
    ("06:30 UTC", "Armed group boards a cargo ship off Yemen (UKMTO)"),
    ("13:15 UTC", "M6.7 quake off Kamchatka, Russia (USGS)"),
    ("17:30 UTC", "M5.0 quake off Manhattan Beach, Los Angeles (USGS)"),
]

REGIONS = ["EAST ASIA", "SOUTH ASIA", "SOUTHEAST ASIA", "CENTRAL ASIA",
           "MIDDLE EAST", "EASTERN EUROPE", "WESTERN EUROPE", "AFRICA",
           "NORTH AMERICA", "SOUTH AMERICA", "OCEANIA"]

SCENES = {
    "ballot_taiwan": lambda d, x, y, w, h, n: scene_ballot(
        d, x, y, w, h, n, (29, 78, 137), (176, 30, 36)),
    "ballot_spain": lambda d, x, y, w, h, n: scene_ballot(
        d, x, y, w, h, n, (176, 30, 36), (184, 148, 44)),
    "ship": scene_ship,
    "blast": scene_blast,
    "crowd": scene_crowd,
    "clinic": scene_clinic,
    "court": scene_court,
    "drones": scene_drones,
    "bank": scene_bank,
    "missile": scene_missile,
    "vote": scene_vote,
    "volcano": scene_volcano,
    "cityquake": scene_cityquake,
}

# ---------------------------------------------------------------- layout

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.text((24, 4), "THE WORLD", font=F_MAST(80), fill=INK)
    d.text((648, 10), "SATURDAY", font=F_BOLD(26), fill=INK)
    d.text((648, 38), "28 NOVEMBER 2026", font=F_BOLD(26), fill=RED)
    d.text((648, 70), "46 VERIFIED STORIES  •  11 REGIONS",
           font=F_SEMI(14), fill=INK)
    d.text((648, 88), "13 DRAWN SCENES  •  WORLD MAP  •  UTC TIMELINE",
           font=F_SEMI(11), fill=GREY)
    rule(d, 24, 104, 976, weight=4)
    rule(d, 24, 111, 976, weight=1)

    # ---- TOP 3 ----
    col_x = [24, 353, 682]
    col_w = 317
    for i, s in enumerate(TOP3):
        x = col_x[i]
        SCENES[s["scene"]](d, x, 118, col_w, 112, s["num"])
        d.text((x, 234), s["region"], font=F_BOLD(12), fill=RED)
        cw = chip(d, x + col_w - 92, 233, s["chip"], chip_color(s["chip"]))
        para(d, x, 240, s["head"], F_BOLD(21), col_w, 24, max_lines=3)
        para(d, x, 316, s["body"], F_REG(12), col_w, 15, max_lines=5)
        d.text((x, 396), s["src"], font=F_SEMI(10), fill=GREY)
        if i:
            d.line([x - 12, 118, x - 12, 406], fill=(200, 192, 172), width=1)

    # ---- map band ----
    draw_map(d, 24, 420, 640, 192)
    rx, rw = 676, 324
    d.text((rx, 420), "THE DAY IN NUMBERS", font=F_BOLD(13), fill=INK)
    rule(d, rx, 438, rw, weight=2)
    for i, (big, label) in enumerate(NUMBERS):
        cx = rx + (i % 3) * 108
        cy = 444 + (i // 3) * 48
        d.text((cx, cy), big, font=F_BOLD(17), fill=RED)
        para(d, cx, cy + 21, label, F_REG(10), 104, 12, max_lines=2)
    d.text((rx, 546), "UTC TIMELINE — TIMES VERIFIED", font=F_BOLD(12), fill=INK)
    rule(d, rx, 562, rw, weight=2)
    ty = 568
    for t, txt in TIMELINE:
        d.text((rx, ty), t, font=F_BOLD(10), fill=BLUE)
        d.text((rx + 74, ty), txt, font=F_REG(10), fill=INK)
        ty += 13

    # ---- date check strip ----
    d.rectangle([24, 620, 1000, 642], fill=(250, 232, 220), outline=RED, width=1)
    d.rectangle([24, 620, 30, 642], fill=RED)
    d.text((40, 625),
           "DATE CHECK — Every story here is dated SATURDAY 28 NOVEMBER 2026. "
           "Nothing here is from before 13 November 2026.",
           font=F_SEMI(11), fill=INK)

    # ---- SMALL 10 ----
    for i, s in enumerate(SMALL10):
        cx = 24 + (i % 5) * 197
        cy = 650 + (i // 5) * 98
        scene_mini(d, s["scene"], cx, cy, 56, 34, s["num"])
        para(d, cx + 62, cy, s["head"], F_BOLD(12), 125, 13, max_lines=3)
        para(d, cx, cy + 44, s["body"], F_REG(11), 187, 13, max_lines=2)
        d.text((cx, cy + 72), s["src"], font=F_SEMI(9), fill=GREY)
        sw = d.textlength(s["src"], font=F_SEMI(9))
        d.text((cx + sw + 4, cy + 72), "• " + s["chip"],
               font=F_BOLD(9), fill=chip_color(s["chip"]))
        d.text((cx, cy + 84), s["region"], font=F_BOLD(8), fill=GREY)

    # ---- briefs ----
    d.text((24, 848), "THE DAY IN BRIEF — 33 MORE STORIES",
           font=F_BOLD(13), fill=INK)
    key = "HOW SURE: CONFIRMED = official / multiple sources  •  REPORTED = single source  •  CLAIM = unverified"
    kw = d.textlength(key, font=F_SEMI(9))
    d.text((1000 - kw, 851), key, font=F_SEMI(9), fill=GREY)
    rule(d, 24, 866, 976, weight=2)
    f_b = F_REG(9)
    f_n = F_BOLD(10)
    for i, (txt, src) in enumerate(BRIEFS):
        col = i // 11
        row = i % 11
        bx = 24 + col * 325
        by = 872 + row * 12
        # keep the running number in the text; source tag at the end
        line = f"{14 + i}. {txt}"
        maxw = 309
        trimmed = False
        while d.textlength(line + " — " + src, font=f_b) > maxw and len(line) > 20:
            line = line.rsplit(" ", 1)[0]
            trimmed = True
        if trimmed:
            line = line + "…"
        d.text((bx, by), line, font=f_b, fill=INK)
        tw = d.textlength(line, font=f_b)
        d.text((bx + tw + 3, by), src, font=F_SEMI(8), fill=GREY)

    # ---- footer ----
    d.text((24, 1012), "Sources: Reuters • AP • BBC • CEC Taiwan • USGS • FDIC • "
           "CENTCOM • UKMTO • ITLOS • ONS • UN News • ABC • DWP — All figures as "
           "reported on 28 November 2026. Drawn scenes are illustrations, not "
           "photographs.", font=F_REG(9), fill=GREY)
    return img


def main():
    out = os.path.join(HERE, "entry.png")
    img = build()
    img.save(out, format="PNG")
    print("wrote", out, os.path.getsize(out), "bytes")

# ---------------------------------------------------------------- mini scenes
# Simplified pictograms for the 56x34 cells: a few flat shapes each, no text
# except the story number badge.

MINI_BG = {
    "ballot_taiwan": "ballot", "ballot_spain": "ballot", "ship": "ship",
    "blast": "blast", "crowd": "crowd", "clinic": "clinic", "court": "court",
    "drones": "drones", "bank": "bank", "missile": "missile", "vote": "vote",
    "volcano": "quake", "cityquake": "city",
}


def _star(d, cx, cy, r1, r2, n=8, fill=(240, 140, 30), outline=RED):
    import math
    pts = []
    for i in range(n * 2):
        ang = math.pi * i / n
        r = r1 if i % 2 == 0 else r2
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=fill, outline=outline)


def scene_mini(d, kind, x, y, w, h, num):
    d.rectangle([x, y, x + w, y + h], fill=SCENE_BG[MINI_BG[kind]],
                outline=INK, width=1)
    if kind in ("ballot_taiwan", "ballot_spain", "vote"):
        col = {"ballot_taiwan": (29, 78, 137), "ballot_spain": (176, 30, 36),
               "vote": (30, 107, 58)}[kind]
        d.rectangle([x + 16, y + 14, x + 40, y + 30], fill=col,
                    outline=INK, width=1)
        d.rectangle([x + 13, y + 10, x + 43, y + 14], fill=col,
                    outline=INK, width=1)
        d.polygon([(x + 20, y + 4), (x + 30, y + 1), (x + 34, y + 8),
                   (x + 26, y + 12)], fill=(255, 255, 255), outline=INK)
        d.line([x + 23, y + 7, x + 27, y + 10, x + 31, y + 4], fill=GREEN,
               width=2)
    elif kind == "ship":
        d.polygon([(x + 8, y + 20), (x + 48, y + 20), (x + 42, y + 28),
                   (x + 14, y + 28)], fill=(120, 60, 40), outline=INK)
        d.rectangle([x + 24, y + 10, x + 34, y + 20], fill=(240, 240, 235),
                    outline=INK, width=1)
        d.line([x + 29, y + 10, x + 29, y + 4], fill=INK, width=1)
        d.arc([x + 4, y + 28, x + 20, y + 34], 180, 360, fill=BLUE, width=2)
        d.arc([x + 34, y + 28, x + 50, y + 34], 180, 360, fill=BLUE, width=2)
    elif kind == "blast":
        d.rectangle([x + 6, y + 18, x + 30, y + 31], fill=(250, 246, 232),
                    outline=INK, width=1)
        d.polygon([(x + 6, y + 18), (x + 18, y + 8), (x + 30, y + 18)],
                  fill=(176, 30, 36), outline=INK)
        _star(d, x + 44, y + 12, 9, 4)
    elif kind == "crowd":
        for i, c in enumerate(((176, 30, 36), (29, 78, 137), (30, 107, 58))):
            cx = x + 14 + i * 14
            d.ellipse([cx - 5, y + 14, cx + 5, y + 24], fill=(222, 190, 160),
                      outline=INK, width=1)
            d.pieslice([cx - 8, y + 22, cx + 8, y + 32], 180, 360, fill=c,
                       outline=INK, width=1)
        d.rectangle([x + 6, y + 4, x + 24, y + 12], fill=(255, 255, 255),
                    outline=INK, width=1)
    elif kind == "clinic":
        d.rectangle([x + 16, y + 8, x + 40, y + 28], fill=(255, 255, 255),
                    outline=INK, width=1)
        d.rectangle([x + 25, y + 11, x + 31, y + 25], fill=RED)
        d.rectangle([x + 21, y + 15, x + 35, y + 21], fill=RED)
    elif kind == "court":
        d.polygon([(x + 10, y + 16), (x + 28, y + 6), (x + 46, y + 16)],
                  fill=(90, 60, 40), outline=INK)
        for i in range(3):
            cx = x + 16 + i * 12
            d.rectangle([cx - 2, y + 16, cx + 2, y + 28], fill=(250, 246, 232),
                        outline=INK, width=1)
        d.rectangle([x + 10, y + 28, x + 46, y + 31], fill=(90, 60, 40))
    elif kind == "drones":
        for cx, cy in ((16, 12), (30, 8), (42, 14), (24, 20), (38, 22)):
            d.ellipse([x + cx - 3, y + cy - 2, x + cx + 3, y + cy + 2],
                      fill=(230, 230, 230), outline=INK, width=1)
            d.line([x + cx - 5, y + cy - 4, x + cx + 5, y + cy - 4],
                   fill=(200, 200, 200), width=1)
    elif kind == "bank":
        d.polygon([(x + 10, y + 14), (x + 28, y + 5), (x + 46, y + 14)],
                  fill=(90, 60, 40), outline=INK)
        for i in range(3):
            cx = x + 17 + i * 11
            d.rectangle([cx - 2, y + 14, cx + 2, y + 26], fill=(250, 246, 232),
                        outline=INK, width=1)
        d.rectangle([x + 10, y + 26, x + 46, y + 31], fill=(176, 30, 36))
    elif kind == "missile":
        d.rectangle([x + 8, y + 20, x + 18, y + 31], fill=(120, 120, 120),
                    outline=INK, width=1)
        d.rectangle([x + 22, y + 14, x + 32, y + 31], fill=(120, 120, 120),
                    outline=INK, width=1)
        d.arc([x + 6, y + 2, x + 50, y + 28], 200, 330, fill=RED, width=2)
        _star(d, x + 46, y + 10, 7, 3)
    elif kind == "volcano":
        d.polygon([(x + 8, y + 31), (x + 24, y + 8), (x + 32, y + 8),
                   (x + 48, y + 31)], fill=(90, 60, 40), outline=INK)
        d.polygon([(x + 24, y + 8), (x + 32, y + 8), (x + 30, y + 14),
                   (x + 26, y + 12)], fill=(250, 246, 232), outline=INK)
        d.line([(x + 6, y + 28), (x + 16, y + 22), (x + 26, y + 28),
                (x + 36, y + 22), (x + 48, y + 28)], fill=RED, width=2)
    elif kind == "cityquake":
        d.rectangle([x + 8, y + 12, x + 20, y + 31], fill=(110, 120, 140),
                    outline=INK, width=1)
        d.rectangle([x + 24, y + 6, x + 38, y + 31], fill=(110, 120, 140),
                    outline=INK, width=1)
        d.line([(x + 34, y + 4), (x + 40, y + 12), (x + 34, y + 20),
                (x + 42, y + 28)], fill=RED, width=2)
    fnt = F_BOLD(9)
    d.ellipse([x + 2, y + 2, x + 14, y + 14], fill=RED)
    tw = d.textlength(str(num), font=fnt)
    d.text((x + 8 - tw / 2, y + 3), str(num), font=fnt, fill=(255, 255, 255))


if __name__ == "__main__":
    main()
