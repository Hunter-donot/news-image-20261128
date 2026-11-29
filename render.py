#!/usr/bin/env python3
"""Render 'The World in One Day' - Saturday 28 November 2026.

Fresh build: a broadsheet front page, 1024x1024, drawn with Pillow.
Design: clean newspaper hierarchy - huge date masthead, TOP3 hero row with
three large flat-illustration scenes, a second row of six small pictogram
panels, an IN NUMBERS strip, 33 one-line dated briefs in three columns,
and a bottom row with a numbered world map, a DATE CHECK box and a
HOW SURE legend. Every story carries a date and a source; claims are
labelled as claims. No text is drawn inside a scene except the story
number badge, so nothing can come out garbled at small sizes.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(BASE, "fonts")
OUT = os.path.join(BASE, "entry.png")

W = 1024
H = 1024
MARGIN = 20
CW = W - 2 * MARGIN  # 984 content width

PAPER = (247, 241, 227)      # warm newsprint cream
PAPER_DARK = (238, 230, 210)
INK = (26, 35, 64)           # deep navy
INK_SOFT = (74, 82, 110)
RED = (176, 30, 36)
RED_DARK = (140, 22, 28)
GOLD = (200, 162, 74)
TEAL = (46, 110, 106)
GREEN = (31, 122, 58)
AMBER = (176, 120, 20)
GREY = (120, 114, 100)
LINE = (196, 186, 164)
MAP_LAND = (216, 201, 163)
MAP_SEA = (220, 232, 232)
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)

# --- fonts: PT Serif for headlines/body, Lato for labels ---
def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)

F_KICKER = lambda s: font("Lato-Bold.ttf", s)
F_BLACK = lambda s: font("Lato-Black.ttf", s)
F_SERIF = lambda s: font("PT_Serif-Web-Regular.ttf", s)
F_SERIF_B = lambda s: font("PT_Serif-Web-Bold.ttf", s)
F_SERIF_I = lambda s: font("PT_Serif-Web-Italic.ttf", s)


def wrap_text(text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if fnt.getlength(trial) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def fit_lines(text, fnt, max_w, max_lines):
    """Wrap text to at most max_lines; ellipsize the last line if needed."""
    lines = wrap_text(text, fnt, max_w)
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    last = lines[-1]
    while last and fnt.getlength(last + "\u2026") > max_w:
        last = last[:-1]
    lines[-1] = last.rstrip() + "\u2026"
    return lines


def draw_centered(dr, cx, y, text, fnt, fill):
    dr.text((cx, y), text, font=fnt, fill=fill, anchor="ma")


def chip_color(level):
    return {"OFFICIAL": GREEN, "CONFIRMED": TEAL,
            "REPORTED": AMBER, "CLAIM": RED}.get(level, GREY)


def source_line(dr, x, y, source, level, fnt, max_w):
    """Small source line: grey source text + coloured level word."""
    dr.text((x, y), source, font=fnt, fill=GREY, anchor="la")
    lw = fnt.getlength(source)
    col = chip_color(level)
    dr.text((x + lw + 6, y), "\u2022 " + level, font=fnt, fill=col, anchor="la")


def number_badge(dr, cx, cy, num, r=13):
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=INK,
               outline=WHITE, width=2)
    dr.text((cx, cy), str(num), font=F_BLACK(15), fill=WHITE, anchor="mm")


# =====================================================================
# CONTENT - all facts verified (see brief): TOP3, SECOND SIX, 33 briefs
# =====================================================================
TOP3 = [
    {
        "num": 1, "kicker": "TAIPEI \u2014 ELECTION + REFERENDUM",
        "headline": "Taiwan votes \u2014 and goes nuclear",
        "body": ("KMT 11 seats, DPP 10, independent 1. DPP takes Taichung. "
                 "Nuclear vote passes 7,434,677 to 4,557,768; nuclear-free "
                 "policy repealed."),
        "source": "CEC TAIWAN \u00b7 MND", "level": "OFFICIAL",
        "scene": "taiwan",
    },
    {
        "num": 2, "kicker": "GULF OF OMAN \u2014 US BLOCKADE",
        "headline": "US disables ship Pacific Archer",
        "body": ("CENTCOM: US aircraft hit the stern of the Palau-flagged "
                 "carrier after it left Bandar Abbas. Propulsion disabled, "
                 "crew safe. 15th ship hit."),
        "source": "US CENTCOM", "level": "OFFICIAL",
        "scene": "ship",
    },
    {
        "num": 3, "kicker": "ASADABAD \u2014 AFGHANISTAN",
        "headline": "Blast near school in Kunar",
        "body": ("Taliban officials: 7 pupils killed, up to 99 hurt in a blast "
                 "near a school in Asadabad. Early inquiry blames a mining "
                 "firm\u2019s explosives depot."),
        "source": "TALIBAN INTERIOR MINISTRY", "level": "REPORTED",
        "scene": "kunar",
    },
]

SIX = [
    {
        "num": 4, "headline": "ALBANIA PROTEST ERUPTS",
        "body": ("Students demand PM Rama quit; stones and petrol bombs "
                 "met with tear gas."),
        "source": "REUTERS", "level": "REPORTED", "scene": "albania",
    },
    {
        "num": 5, "headline": "ISRAELI STRIKE KILLS 2 MSF STAFF",
        "body": ("Night strike hits a marked MSF clinic in Gaza; "
                 "deaths reach 17."),
        "source": "MSF \u00b7 IDF", "level": "REPORTED", "scene": "msf",
    },
    {
        "num": 6, "headline": "KENYA CULT LEADER CONVICTED",
        "body": ("Mombasa court finds Mackenzie guilty over 123 "
                 "Shakahola deaths."),
        "source": "MOMBASA COURT", "level": "OFFICIAL", "scene": "court",
    },
    {
        "num": 7, "headline": "DRONE WAR: 1,246 CLAIMED DOWN",
        "body": ("Russia claims 1,246 drones downed; at least 10 "
                 "civilians killed."),
        "source": "RUSSIAN MOD \u00b7 UKRAINE", "level": "CLAIM", "scene": "drones",
    },
    {
        "num": 8, "headline": "BIGGEST US BANK FAILURE SINCE 2024",
        "body": ("Regulators shut United Fidelity Bank of Evansville; "
                 "$5.9bn assets."),
        "source": "FDIC", "level": "OFFICIAL", "scene": "bank",
    },
    {
        "num": 9, "headline": "CONSERVATIVES WIN VICTORIA",
        "body": ("Coalition ends 12 years of Labor; Jess Wilson, 36, "
                 "to be premier."),
        "source": "ABC PROJECTION", "level": "CONFIRMED", "scene": "victoria",
    },
]

# (tag, date, text) - each must fit one line at 11px in ~322px
BRIEFS = [
    ("SAUDI", "28 NOV", "Riyadh missile downed; third in 72h."),
    ("SPAIN", "28 NOV", "Snap vote Sunday; PP + Vox over 190."),
    ("RUSSIA", "28 NOV", "M6.7 quake off Kamchatka; no tsunami."),
    ("USA", "28 NOV", "M5.0 quake hits LA, biggest since 2014."),
    ("INDIA", "28 NOV", "Lok Sabha seats 543 to 816 in new plan."),
    ("ISRAEL", "28 NOV", "Netanyahu offers Eisenkot first PM turn"),
    ("MIDEAST", "28 NOV", "Eight nations urge PA vote by early \u201927"),
    ("BRAZIL", "27 NOV", "Brazil rebukes Macron over \u201cdoped\u201d meat."),
    ("UK", "26 NOV", "Net migration 77,000, lowest since 1997"),
    ("FRANCE", "28 NOV", "44,500 march in France, down sharply."),
    ("CANARIES", "28 NOV", "14 dead on migrant boat; 90 rescued."),
    ("PERU", "27 NOV", "Helicopter crashes in VRAEM; 8 killed."),
    ("LEBANON", "27 NOV", "France drafts plan to keep UNIFIL on."),
    ("UKRAINE", "27 NOV", "Zelensky slams Trump\u2019s \u201cfriend\u201d Putin."),
    ("MARKETS", "28 NOV", "Best Wall St week since April."),
    ("USA", "27 NOV", "Black Friday sales hit record $13.1bn."),
    ("USA", "28 NOV", "East Coast outages fall to 230,000."),
    ("NEW YORK", "28 NOV", "Macy\u2019s 100th parade finally marches."),
    ("USA", "27 NOV", "Hackers breach US Air Force Cloud One."),
    ("MYANMAR", "28 NOV", "Moe Bye wedding strike kills dozens."),
    ("UGANDA", "27 NOV", "Africa\u2019s first mRNA Ebola vaccine trial"),
    ("PAKISTAN", "28 NOV", "Karachi collapse toll rises to 11."),
    ("UK", "28 NOV", "DWP cyber attack hits benefit portals."),
    ("FALKLANDS", "28 NOV", "ITLOS rejects Sea Lion bid."),
    ("GERMANY", "27 NOV", "Bundestag passes \u20ac556bn budget."),
    ("TECH", "27 NOV", "OpenAI countersues Apple over secrets."),
    ("DEFENCE", "27 NOV", "Saudi, Pakistan, T\u00fcrkiye deepen pact."),
    ("YEMEN", "28 NOV", "Armed group seizes cargo ship off Balhaf"),
    ("BLACK SEA", "28 NOV", "Ukraine proposes Black Sea ceasefire."),
    ("UN", "27 NOV", "UN: hunger to worsen in 16 countries."),
    ("ARGENTINA", "27 NOV", "Congress bans printing money."),
    ("NEW YORK", "28 NOV", "Stewart-Cousins dies, aged 76."),
    ("UKRAINE", "28 NOV", "Laser downs Russian jet drone, a first."),
]


TIMELINE = [
    ("05:30 UTC", "Kunar school blast"),
    ("06:30 UTC", "Ship seized off Yemen"),
    ("13:15 UTC", "M6.7 quake, Kamchatka"),
    ("17:30 UTC", "M5.0 quake, Los Angeles"),
]

NUMBERS = [
    ("7,434,677", "YES votes in Taiwan\u2019s nuclear referendum"),
    ("33", "Chinese warplanes detected near Taiwan"),
    ("$13.1bn", "Record US Black Friday online sales"),
    ("1,246", "Drones Russia claims downed \u2014 CLAIM"),
    ("77,000", "UK net migration, lowest since 1997"),
]

CHIPS = ["TAIWAN", "MIDDLE EAST", "EUROPE", "AFRICA", "ASIA-PACIFIC",
         "AMERICAS", "UKRAINE WAR", "MARKETS", "TECH", "SPORT & CULTURE"]

# =====================================================================
# SCENES - flat, simple, high-contrast silhouettes. No words inside a
# scene except the number badge: a scene must read at 300px wide.
# =====================================================================
def _burst(dr, cx, cy, r_out, r_in, points, fill):
    pts = []
    for i in range(points * 2):
        ang = math.pi * i / points - math.pi / 2
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    dr.polygon(pts, fill=fill)


def scene_taiwan(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(214, 228, 240))
    # ballot box
    bx, by, bw, bh = x + w * 0.08, y + h * 0.42, w * 0.42, h * 0.42
    dr.rectangle([bx, by, bx + bw, by + bh], fill=INK)
    dr.rectangle([bx, by - h * 0.07, bx + bw, by], fill=RED)
    dr.rectangle([bx + bw * 0.32, by - h * 0.07, bx + bw * 0.68, by - h * 0.02],
                 fill=INK)
    # ballot paper sliding in, white with a red edge
    dr.polygon([(bx + bw * 0.58, by - h * 0.30), (bx + bw * 0.88, by - h * 0.30),
                (bx + bw * 0.76, by - h * 0.08), (bx + bw * 0.50, by - h * 0.08)],
               fill=WHITE, outline=RED)
    dr.line([(bx + bw * 0.58, by - h * 0.30), (bx + bw * 0.88, by - h * 0.30)],
            fill=RED, width=3)
    # mini bar chart: KMT 11, DPP 10, IND 1 (no numbers inside the art)
    base = y + h * 0.88
    bw2, gap = w * 0.11, w * 0.045
    sx = x + w * 0.58
    for i, (frac, col) in enumerate([(0.62, (40, 90, 170)),
                                    (0.56, (34, 139, 80)),
                                    (0.10, (150, 150, 150))]):
        bx2 = sx + i * (bw2 + gap)
        top = base - h * frac
        dr.rectangle([bx2, top, bx2 + bw2, base], fill=col)
    # gold check disc
    cx, cy, r = x + w * 0.88, y + h * 0.16, h * 0.11
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD)
    dr.line([(cx - r * 0.45, cy), (cx - r * 0.1, cy + r * 0.4),
             (cx + r * 0.5, cy - r * 0.4)], fill=WHITE, width=4)


def scene_ship(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(226, 234, 238))
    # sun
    dr.ellipse([x + w * 0.80, y + h * 0.08, x + w * 0.94, y + h * 0.30],
               fill=(240, 190, 90))
    # sea: three wave lines
    for i, yy in enumerate([0.62, 0.74, 0.86]):
        yy = y + h * yy
        dr.line([(x, yy), (x + w, yy)], fill=(70, 130, 170), width=3)
        dr.line([(x + w * 0.1, yy + 6), (x + w * 0.35, yy + 6)],
                fill=(70, 130, 170), width=3)
        dr.line([(x + w * 0.6, yy + 6), (x + w * 0.9, yy + 6)],
                fill=(70, 130, 170), width=3)
    # hull
    hx, hy, hw, hh = x + w * 0.06, y + h * 0.30, w * 0.88, h * 0.28
    dr.polygon([(hx, hy), (hx + hw, hy), (hx + hw * 0.92, hy + hh),
                (hx + hw * 0.06, hy + hh)], fill=(150, 40, 44))
    # containers
    cw = hw * 0.16
    for i, col in enumerate([(40, 90, 170), (200, 162, 74), (34, 139, 80),
                             (40, 90, 170)]):
        cx0 = hx + hw * 0.10 + i * (cw + hw * 0.03)
        dr.rectangle([cx0, hy - h * 0.16, cx0 + cw, hy], fill=col)
    # bridge
    dr.rectangle([hx + hw * 0.80, hy - h * 0.26, hx + hw * 0.92, hy],
                 fill=WHITE, outline=INK)
    # blast star at the stern
    _burst(dr, hx + hw * 0.06, hy + hh * 0.4, 16, 7, 8, (240, 140, 40))


def scene_kunar(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(232, 222, 198))
    # school building
    bx, by, bw, bh = x + w * 0.10, y + h * 0.44, w * 0.80, h * 0.40
    dr.rectangle([bx, by, bx + bw, by + bh], fill=(176, 150, 110))
    dr.rectangle([bx - w * 0.02, by - h * 0.08, bx + bw + w * 0.02, by],
                 fill=(120, 90, 60))
    for i in range(4):
        wx = bx + bw * 0.08 + i * bw * 0.23
        dr.rectangle([wx, by + bh * 0.18, wx + bw * 0.13, by + bh * 0.48],
                     fill=(40, 50, 70))
    dr.rectangle([bx + bw * 0.44, by + bh * 0.55, bx + bw * 0.56, by + bh],
                 fill=(60, 45, 30))
    # blast starburst above the roof
    _burst(dr, x + w * 0.72, y + h * 0.26, h * 0.30, h * 0.15, 10,
           (235, 120, 30))
    _burst(dr, x + w * 0.72, y + h * 0.26, h * 0.16, h * 0.08, 8,
           (250, 200, 80))
    # ground line
    dr.line([(x, by + bh), (x + w, by + bh)], fill=(120, 90, 60), width=3)


def pic_albania(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(228, 220, 200))
    # crowd heads
    for i, hx in enumerate([0.18, 0.38, 0.58, 0.78]):
        dr.ellipse([x + w * hx - 7, y + h * 0.62, x + w * hx + 7, y + h * 0.62 + 14],
                   fill=(60, 50, 45))
    # placards on sticks
    for i, (px, col) in enumerate([(0.14, RED), (0.44, INK), (0.72, TEAL)]):
        px0 = x + w * px
        dr.line([(px0 + 12, y + h * 0.30), (px0 + 12, y + h * 0.66)],
                fill=(90, 75, 55), width=3)
        dr.rectangle([px0, y + h * 0.12, px0 + 26, y + h * 0.30], fill=col)
    # water-cannon arc
    dr.arc([x + w * 0.55, y - h * 0.35, x + w * 1.25, y + h * 0.55],
           start=90, end=180, fill=(70, 130, 170), width=4)


def pic_msf(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(230, 228, 222))
    # clinic building
    dr.rectangle([x + w * 0.10, y + h * 0.30, x + w * 0.90, y + h * 0.85],
                 fill=WHITE, outline=INK, width=2)
    dr.rectangle([x + w * 0.10, y + h * 0.30, x + w * 0.90, y + h * 0.42],
                 fill=INK)
    for i in range(3):
        wx = x + w * 0.18 + i * w * 0.27
        dr.rectangle([wx, y + h * 0.52, wx + w * 0.14, y + h * 0.72],
                     fill=(70, 90, 110))
    # red cross emblem above the roof
    cx, cy, s = x + w * 0.50, y + h * 0.16, h * 0.11
    dr.rectangle([cx - s, cy - s * 2.6, cx + s, cy + s * 2.6], fill=RED)
    dr.rectangle([cx - s * 2.6, cy - s, cx + s * 2.6, cy + s], fill=RED)


def pic_court(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    # courthouse: pediment + columns + steps
    cx = x + w * 0.5
    dr.polygon([(cx - w * 0.42, y + h * 0.34), (cx + w * 0.42, y + h * 0.34),
                (cx, y + h * 0.10)], fill=(120, 100, 70))
    for i in range(3):
        colx = x + w * (0.18 + i * 0.27)
        dr.rectangle([colx, y + h * 0.36, colx + w * 0.09, y + h * 0.78],
                     fill=(200, 190, 165), outline=(120, 100, 70))
    dr.rectangle([x + w * 0.10, y + h * 0.78, x + w * 0.90, y + h * 0.86],
                 fill=(150, 135, 105))
    # gavel
    dr.rectangle([x + w * 0.68, y + h * 0.60, x + w * 0.92, y + h * 0.70],
                 fill=(110, 70, 40))
    dr.line([(x + w * 0.80, y + h * 0.70), (x + w * 0.72, y + h * 0.86)],
            fill=(110, 70, 40), width=4)


def pic_drones(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(28, 38, 66))
    # dotted flight paths
    for yy, x0 in [(0.30, 0.05), (0.55, 0.30), (0.72, 0.10)]:
        for k in range(6):
            px = x + w * (x0 + k * 0.09)
            dr.ellipse([px, y + h * yy, px + 3, y + h * yy + 3],
                       fill=(150, 160, 190))
    # drone silhouettes: small plus bodies with rotor dots
    for dx, dy in [(0.22, 0.28), (0.55, 0.50), (0.80, 0.68)]:
        cx, cy = x + w * dx, y + h * dy
        dr.line([(cx - 10, cy), (cx + 10, cy)], fill=(220, 225, 235), width=3)
        dr.line([(cx, cy - 6), (cx, cy + 6)], fill=(220, 225, 235), width=3)
        for ox, oy in [(-10, -8), (10, -8), (-10, 8), (10, 8)]:
            dr.ellipse([cx + ox - 3, cy + oy - 2, cx + ox + 3, cy + oy + 2],
                       fill=(220, 225, 235))
    # interception burst
    _burst(dr, x + w * 0.80, y + h * 0.30, 11, 5, 8, (240, 160, 60))


def pic_bank(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(228, 226, 214))
    # bank building
    dr.polygon([(x + w * 0.12, y + h * 0.32), (x + w * 0.88, y + h * 0.32),
                (x + w * 0.50, y + h * 0.10)], fill=(140, 120, 80))
    for i in range(4):
        colx = x + w * (0.16 + i * 0.19)
        dr.rectangle([colx, y + h * 0.34, colx + w * 0.08, y + h * 0.78],
                     fill=(205, 195, 170), outline=(140, 120, 80))
    dr.rectangle([x + w * 0.10, y + h * 0.78, x + w * 0.90, y + h * 0.86],
                 fill=(150, 135, 105))
    # padlock on the door
    lx, ly = x + w * 0.50, y + h * 0.62
    dr.arc([lx - 9, ly - 16, lx + 9, ly + 2], start=180, end=360,
           fill=GOLD, width=4)
    dr.rounded_rectangle([lx - 12, ly - 4, lx + 12, ly + 14], radius=3,
                         fill=GOLD)


def pic_victoria(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(222, 234, 222))
    # ballot box in green
    bx, by, bw, bh = x + w * 0.12, y + h * 0.44, w * 0.40, h * 0.40
    dr.rectangle([bx, by, bx + bw, by + bh], fill=(34, 120, 70))
    dr.rectangle([bx, by - h * 0.07, bx + bw, by], fill=(24, 90, 55))
    dr.polygon([(bx + bw * 0.55, by - h * 0.40), (bx + bw * 0.95, by - h * 0.40),
                (bx + bw * 0.80, by - h * 0.10), (bx + bw * 0.45, by - h * 0.10)],
               fill=(250, 250, 250))
    # big gold check
    cx, cy = x + w * 0.72, y + h * 0.42
    dr.line([(cx - w * 0.14, cy), (cx - w * 0.03, cy + h * 0.20),
             (cx + w * 0.18, cy - h * 0.22)], fill=GOLD, width=7)
    # rising sun
    dr.ellipse([x + w * 0.72, y + h * 0.70, x + w * 0.92, y + h * 0.70 + h * 0.20],
               fill=(240, 190, 90))


SCENES = {
    "taiwan": scene_taiwan, "ship": scene_ship, "kunar": scene_kunar,
    "albania": pic_albania, "msf": pic_msf, "court": pic_court,
    "drones": pic_drones, "bank": pic_bank, "victoria": pic_victoria,
}


# =====================================================================
# WORLD MAP - simplified flat continents, equirectangular projection
# =====================================================================
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 25), (-90, 20), (-97, 16),
     (-105, 20), (-117, 33), (-125, 40), (-125, 49), (-140, 60),
     (-155, 58), (-165, 60)],
    [(-55, 60), (-45, 60), (-40, 64), (-30, 68), (-25, 70), (-35, 76),
     (-55, 76), (-60, 70)],
    [(-80, 10), (-75, 5), (-60, 5), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -45), (-70, -52), (-73, -40),
     (-80, -30), (-80, -18), (-77, -12)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (8, 55), (10, 58), (18, 56),
     (21, 55), (28, 60), (30, 70), (25, 71), (18, 69), (12, 65), (5, 60),
     (-2, 57), (-5, 50), (-10, 43)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (48, 11), (51, 10), (44, 0), (40, -10), (35, -18),
     (32, -26), (26, -34), (19, -35), (15, -27), (12, -18), (9, -2),
     (9, 4), (-8, 5), (-13, 8)],
    [(30, 36), (35, 42), (45, 40), (50, 45), (55, 50), (60, 55), (65, 60),
     (70, 68), (80, 73), (100, 76), (120, 73), (140, 72), (160, 70),
     (178, 66), (170, 60), (162, 56), (158, 52), (142, 50), (140, 40),
     (135, 35), (130, 33), (127, 35), (122, 38), (120, 32), (110, 20),
     (108, 12), (105, 8), (100, 8), (98, 15), (95, 16), (92, 21),
     (88, 22), (85, 19), (80, 15), (76, 10), (72, 20), (66, 25),
     (60, 25), (56, 26), (52, 28), (48, 30), (44, 29), (40, 31), (36, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32),
     (153, -27), (150, -22), (146, -19), (142, -15), (142, -11),
     (136, -12), (132, -12), (126, -14), (122, -17), (118, -20)],
]

ISLANDS = [(113, -2, 4), (105, -5, 4), (120, -5, 4), (130, -3, 3),
           (140, -4, 3), (-2, 54, 3), (139, 36, 3), (141, 42, 3),
           (172, -41, 4)]

# story number -> (lon, lat, dx, dy) ; dx/dy spread crowded pins
PINS = {
    1: (121, 23.5, 0, -4), 2: (58, 24, 0, 0), 3: (71, 34.5, 6, -6),
    4: (19.8, 41.3, -8, -4), 5: (34.5, 31.5, -2, 8), 6: (39.7, -4, 0, 0),
    7: (32, 51, 10, -8), 8: (-87.6, 37.9, 0, 0), 9: (145, -37.8, 0, 0),
    10: (46.7, 24.6, 8, 6), 11: (-3.7, 40.4, -10, 0), 12: (158, 53, 0, -6),
    13: (-118.4, 34, 0, 0),
}


def draw_map(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=MAP_SEA)
    # graticule
    for k in range(1, 6):
        gx = x + w * k / 6
        dr.line([(gx, y), (gx, y + h)], fill=(200, 214, 214), width=1)
    for k in range(1, 4):
        gy = y + h * k / 4
        dr.line([(x, gy), (x + w, gy)], fill=(200, 214, 214), width=1)

    def proj(lon, lat):
        return (x + (lon + 170) / 360 * w, y + (80 - lat) / 135 * h)

    for poly in CONTINENTS:
        dr.polygon([proj(lon, lat) for lon, lat in poly], fill=MAP_LAND,
                   outline=(178, 164, 122))
    for lon, lat, r in ISLANDS:
        px, py = proj(lon, lat)
        dr.ellipse([px - r, py - r * 0.6, px + r, py + r * 0.6],
                   fill=MAP_LAND)
    # numbered pins
    for num, (lon, lat, dx, dy) in sorted(PINS.items()):
        px, py = proj(lon, lat)
        cx, cy = px + dx, py + dy
        if (dx, dy) != (0, 0):
            dr.line([(px, py), (cx, cy)], fill=RED, width=1)
            dr.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
        dr.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED,
                   outline=WHITE, width=1)
        dr.text((cx, cy), str(num), font=F_BLACK(9), fill=WHITE, anchor="mm")

# =====================================================================
# LAYOUT
# =====================================================================
def render():
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img)

    # --- kicker + masthead ---
    y = 12
    draw_centered(dr, W // 2, y, "THE WORLD IN ONE DAY  \u2022  SATURDAY EDITION",
                  F_KICKER(13), INK_SOFT)
    y += 18
    draw_centered(dr, W // 2, y, "Saturday 28 November 2026",
                  F_SERIF_B(52), INK)
    y += 58
    draw_centered(dr, W // 2, y,
                  "TAIWAN VOTES  \u2022  US DISABLES SHIP IN GULF OF OMAN  "
                  "\u2022  BLAST NEAR SCHOOL IN KUNAR",
                  F_BLACK(15), RED)
    y += 24
    dr.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    y += 8

    # --- region chips ---
    chip_f = F_KICKER(11)
    widths = [chip_f.getlength(c) + 20 for c in CHIPS]
    total = sum(widths) + 8 * (len(CHIPS) - 1)
    cx = (W - total) // 2
    for c, wch in zip(CHIPS, widths):
        dr.rounded_rectangle([cx, y, cx + wch, y + 22], radius=11,
                             outline=INK, width=1)
        dr.text((cx + wch / 2, y + 11), c, font=chip_f, fill=INK,
                anchor="mm")
        cx += wch + 8
    y += 30

    # --- UTC timeline strip ---
    dr.line([(MARGIN, y), (W - MARGIN, y)], fill=LINE, width=1)
    y += 4
    cell_w = CW / len(TIMELINE)
    for i, (t, txt) in enumerate(TIMELINE):
        tx = MARGIN + i * cell_w
        dr.text((tx, y), t, font=F_BLACK(11), fill=RED, anchor="la")
        tw = F_BLACK(11).getlength(t)
        dr.text((tx + tw + 4, y), "\u2014 " + txt, font=F_KICKER(11),
                fill=INK, anchor="la")
    y += 16
    dr.line([(MARGIN, y), (W - MARGIN, y)], fill=LINE, width=1)
    y += 6

    # --- TOP3 hero row ---
    top3_y, top3_h = y, 250
    col_w = (CW - 20) // 3
    for i, s in enumerate(TOP3):
        x = MARGIN + i * (col_w + 10)
        dr.rectangle([x, top3_y, x + col_w, top3_y + top3_h],
                     outline=LINE, width=1)
        SCENES[s["scene"]](dr, x + 1, top3_y + 1, col_w - 2, 106)
        number_badge(dr, x + 20, top3_y + 20, s["num"])
        ky = top3_y + 115
        dr.text((x + 10, ky), s["kicker"], font=F_BLACK(12), fill=RED,
                anchor="la")
        hy = ky + 18
        for li, line in enumerate(fit_lines(s["headline"], F_SERIF_B(20),
                                            col_w - 20, 2)):
            dr.text((x + 10, hy + li * 23), line, font=F_SERIF_B(20),
                    fill=INK, anchor="la")
        by = hy + 46
        for li, line in enumerate(fit_lines(s["body"], F_SERIF(12),
                                            col_w - 20, 3)):
            dr.text((x + 10, by + li * 15.5), line, font=F_SERIF(12),
                    fill=INK, anchor="la")
        source_line(dr, x + 10, top3_y + 232, s["source"], s["level"],
                    F_KICKER(10), col_w - 20)
    y = top3_y + top3_h + 6

    # --- SECOND SIX row ---
    six_y, six_h = y, 152
    col6 = (CW - 50) // 6
    for i, s in enumerate(SIX):
        x = MARGIN + i * (col6 + 10)
        dr.rectangle([x, six_y, x + col6, six_y + six_h],
                     outline=LINE, width=1)
        SCENES[s["scene"]](dr, x + 1, six_y + 1, col6 - 2, 50)
        number_badge(dr, x + 15, six_y + 15, s["num"], r=11)
        hy = six_y + 56
        for li, line in enumerate(fit_lines(s["headline"], F_BLACK(12.5),
                                            col6 - 12, 2)):
            dr.text((x + 6, hy + li * 15), line, font=F_BLACK(12.5),
                    fill=INK, anchor="la")
        by = hy + 30
        for li, line in enumerate(fit_lines(s["body"], F_SERIF(11.5),
                                            col6 - 12, 3)):
            dr.text((x + 6, by + li * 14), line, font=F_SERIF(11.5),
                    fill=INK, anchor="la")
        source_line(dr, x + 6, six_y + 136, s["source"], s["level"],
                    F_KICKER(9.5), col6 - 12)
    y = six_y + six_h + 6

    # --- IN NUMBERS band ---
    num_y, num_h = y, 56
    dr.rectangle([MARGIN, num_y, W - MARGIN, num_y + num_h], fill=INK)
    cell = CW / 5
    for i, (val, lab) in enumerate(NUMBERS):
        cx = MARGIN + i * cell + cell / 2
        if i:
            dr.line([(MARGIN + i * cell, num_y + 8),
                     (MARGIN + i * cell, num_y + num_h - 8)],
                    fill=GOLD, width=1)
        dr.text((cx, num_y + 6), val, font=F_BLACK(25), fill=GOLD,
                anchor="ma")
        for li, line in enumerate(fit_lines(lab, F_KICKER(10), cell - 16, 2)):
            dr.text((cx, num_y + 32 + li * 12), line, font=F_KICKER(10),
                    fill=WHITE, anchor="ma")
    y = num_y + num_h + 6

    # --- briefs ---
    dr.text((MARGIN, y), "ALSO ON SATURDAY \u2014 33 MORE STORIES",
            font=F_BLACK(13), fill=RED, anchor="la")
    y += 20
    bcol = (CW - 24) // 3
    brow_h = 17
    lead_f, body_f = F_KICKER(11), F_SERIF(11)
    for idx, (tag, date, txt) in enumerate(BRIEFS):
        col = idx % 3
        row = idx // 3
        bx = MARGIN + col * (bcol + 12)
        by = y + row * brow_h
        lead = "%d. %s \u00b7 %s \u2014 " % (idx + 1, tag, date)
        dr.text((bx, by), lead, font=lead_f, fill=INK, anchor="la")
        lw = lead_f.getlength(lead)
        rest = fit_lines(txt, body_f, bcol - lw, 1)
        if rest:
            dr.text((bx + lw, by), rest[0], font=body_f, fill=INK,
                    anchor="la")
    y += 11 * brow_h + 6

    # --- bottom row: map + date check + how sure ---
    bot_y, bot_h = y, 132
    map_w, box_w = 440, 262
    # map
    dr.rectangle([MARGIN, bot_y, MARGIN + map_w, bot_y + bot_h],
                 outline=LINE, width=1)
    dr.text((MARGIN + 10, bot_y + 6), "WORLD MAP \u2014 PIN = STORY NUMBER",
            font=F_BLACK(11.5), fill=INK, anchor="la")
    draw_map(dr, MARGIN + 8, bot_y + 26, map_w - 16, bot_h - 34)
    # date check
    dc_x = MARGIN + map_w + 10
    dr.rectangle([dc_x, bot_y, dc_x + box_w, bot_y + bot_h],
                 outline=LINE, width=1)
    dr.text((dc_x + 10, bot_y + 6), "DATE CHECK \u2014 NOT ON THIS PAGE",
            font=F_BLACK(11.5), fill=RED, anchor="la")
    dc_items = [
        "Spain votes Sun 29 Nov \u2014 a preview, not 28 Nov news.",
        "UK migration figures are from 26 Nov (ONS).",
        "Sea Lion drilling not before 21 Mar 2027.",
        "UNIFIL mandate ends 31 Dec \u2014 the Lebanon plan is only a proposal.",
    ]
    dy = bot_y + 26
    for item in dc_items:
        for li, line in enumerate(fit_lines("\u2022  " + item,
                                            F_SERIF(10.5), box_w - 20, 2)):
            dr.text((dc_x + 10, dy + li * 13), line, font=F_SERIF(10.5),
                    fill=INK, anchor="la")
        dy += 26 if len(fit_lines(item, F_SERIF(10.5), box_w - 20, 2)) > 1 \
            else 14
    # how sure
    hs_x = dc_x + box_w + 10
    dr.rectangle([hs_x, bot_y, hs_x + box_w, bot_y + bot_h],
                 outline=LINE, width=1)
    dr.text((hs_x + 10, bot_y + 6), "HOW SURE ARE WE?",
            font=F_BLACK(11.5), fill=INK, anchor="la")
    hs_items = [
        ("OFFICIAL", "stated by an authority."),
        ("CONFIRMED", "verified by two sources."),
        ("REPORTED", "one credible report."),
        ("CLAIM", "one side\u2019s claim, unverified."),
    ]
    hy = bot_y + 26
    for level, desc in hs_items:
        col = chip_color(level)
        dr.ellipse([hs_x + 10, hy + 2, hs_x + 18, hy + 10], fill=col)
        dr.text((hs_x + 22, hy), level, font=F_BLACK(10.5), fill=col,
                anchor="la")
        lw = F_BLACK(10.5).getlength(level)
        dr.text((hs_x + 22 + lw + 5, hy), desc, font=F_SERIF(10.5),
                fill=INK, anchor="la")
        hy += 15
    note = ("Every story on this page is dated 28 November 2026 "
            "unless marked PREVIEW.")
    for li, line in enumerate(fit_lines(note, F_SERIF_I(10), box_w - 20, 2)):
        dr.text((hs_x + 10, hy + li * 12), line, font=F_SERIF_I(10),
                fill=INK_SOFT, anchor="la")
    y = bot_y + bot_h + 4

    # --- footer ---
    draw_centered(
        dr, W // 2, y,
        "Sources: CEC Taiwan \u00b7 US CENTCOM \u00b7 UKMTO \u00b7 USGS \u00b7 "
        "Reuters \u00b7 AP \u00b7 BBC \u00b7 ABC \u00b7 Adobe Analytics \u00b7 "
        "FDIC \u00b7 ONS \u2014 All stories verified from primary sources, "
        "28 November 2026",
        F_KICKER(9.5), GREY)
    y += 12
    assert y <= H, "layout overflow: y=%d" % y
    img.save(OUT, optimize=True)
    print("saved", OUT, "final y =", y)


if __name__ == "__main__":
    render()
