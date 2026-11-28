#!/usr/bin/env python3
"""Render 'THE WORLD' -- a dense broadsheet front page summing up the
world news of Saturday 28 November 2026, as a 1024x1024 PNG.

No network. Deterministic: same fonts, same text, same bytes every run.
Writes entry.png next to this script (or to $MAKEFUN_OUTPUT_DIR).
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 231)      # off-white newsprint
INK = (20, 18, 16)           # near-black
RULE = (20, 18, 16)
ACCENT = (122, 31, 26)       # dark red, used only for section kickers
MARGIN = 34
CONTENT_W = W - 2 * MARGIN
BOTTOM_LIMIT = 1010

BASE = os.path.dirname(os.path.abspath(__file__))


def load_font(filename, size, weight=None):
    """Load a bundled font; fall back to the system copy of the same font."""
    paths = [os.path.join(BASE, "fonts", filename)]
    if filename.startswith("DejaVu"):
        paths.append(os.path.join("/usr/share/fonts/truetype/dejavu", filename))
    for path in paths:
        if os.path.exists(path):
            font = ImageFont.truetype(path, size)
            if weight is not None:
                try:
                    font.set_variation_by_axes([weight, 100])
                except Exception:
                    pass
            return font
    return ImageFont.load_default(size)


def wrap(draw, text, font, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_line(draw, text, font, max_width, min_size, make_font):
    """Shrink a single line's font until it fits (never below min_size)."""
    size = font.size
    while size > min_size and draw.textlength(text, font=font) > max_width:
        size -= 1
        font = make_font(size)
    return font


def draw_centered(draw, y, text, font, fill=INK):
    draw.text((W / 2, y), text, font=font, fill=fill, anchor="ma")


def hrule(draw, y, width=1):
    draw.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=width)


def kicker(draw, y, text, font):
    """Small section label, letterspaced by hand with thin rules."""
    draw.text((MARGIN, y), text, font=font, fill=ACCENT)
    tw = draw.textlength(text, font=font)
    draw.line([(MARGIN + tw + 10, y + font.size // 2),
               (W - MARGIN, y + font.size // 2)], fill=RULE, width=1)
    return y + font.size + 6


# ---------------------------------------------------------------- content

TOP3 = [
    (
        "TAIWAN VOTES: DPP SURGES AS NUCLEAR REFERENDUM PASSES",
        "In Saturday's \u201cnine-in-one\u201d local elections the DPP rose from "
        "5 seats to 10, taking Taichung from the KMT, which held 11 seats to "
        "the DPP's 10, with one independent. Referendum No. 22 passed "
        "7,434,677 to 4,557,768, repealing the \u201cnuclear-free homeland\u201d "
        "policy. Taiwan detected 33 Chinese warplanes and 8 warships nearby "
        "on voting day.",
    ),
    (
        "US DISABLES SHIP PACIFIC ARCHER IN GULF OF OMAN",
        "US aircraft fired precision munitions at the stern of the "
        "Palau-flagged bulk carrier M/V Pacific Archer on Thursday after it "
        "left Bandar Abbas and allegedly tried to run the blockade of "
        "Iranian ports. Propulsion was disabled; the civilian crew was "
        "unharmed. It is the 15th ship openly disabled since the blockade "
        "began, and the 6th since it resumed.",
    ),
    (
        "BLAST NEAR SCHOOL IN KUNAR KILLS 7 PUPILS, UP TO 99 HURT",
        "An explosion on Saturday morning near a secondary school in Andar "
        "Ser, Asadabad, capital of Kunar province, Afghanistan, killed 7 "
        "pupils and injured up to 99 people, the Taliban interior ministry "
        "said. Early findings point to a mining company's explosives depot "
        "near the school, with negligence suspected.",
    ),
]

SMALL9 = [
    ("Student protest turns violent in Tirana",
     "Protesters seeking PM Edi Rama's resignation threw stones and petrol "
     "bombs on Independence Day; police answered with water cannon and tear gas."),
    ("Israeli strike kills 2 MSF staff in Gaza",
     "A night strike hit a clearly marked MSF clinic in Gaza City, taking "
     "the toll of MSF staff killed in Gaza to 17; Israel says the men were Hamas."),
    ("Kenya cult leader convicted again: 123 deaths",
     "A Mombasa court found Paul Mackenzie guilty of manslaughter of 123 "
     "followers starved in Shakahola forest; he already serves 200 years."),
    ("Russia claims 1,246 drones downed; 10 killed in Ukraine",
     "Moscow's overnight claim is unverified; Kyiv says Russia launched 162 "
     "drones, 141 downed. Seven died in a strike on a firm in Nizhyn."),
    ("Biggest US bank failure since 2024",
     "Regulators shut United Fidelity Bank of Evansville, Indiana; First "
     "Citizens takes over its $5.9bn in assets, with a $1.83bn FDIC loss."),
    ("Conservatives end 12 years of Labor in Victoria",
     "The Liberal\u2013National coalition won at least 49 of 88 seats; Jess "
     "Wilson, 36, becomes the state's first popularly elected female premier."),
    ("Saudi intercepts Houthi missile over Riyadh",
     "Air defences destroyed a cruise missile aimed at the capital \u2014 the "
     "third type of weapon fired at the kingdom in 72 hours."),
    ("Spain heads to snap election; right leads",
     "Spaniards vote on Sunday; the final 40dB poll puts the PP and Vox "
     "above 190 seats combined, past the 176 needed for a majority."),
    ("M6.7 quake hits Kamchatka",
     "A magnitude 6.7 quake struck off Russia's Kamchatka coast at 13:15 "
     "UTC, 188 km deep; no tsunami warning and no casualties reported."),
]

BRIEFS = [
    "France: 44,500 marched nationwide, down from 82,500 a week earlier.",
    "14 dead on migrant boat off Canary Islands; about 90 rescued.",
    "Peru: helicopter crash in VRAEM valley kills 8 on rescue mission.",
    "Lebanon: France drafts UN plan for UNIFIL to keep some duties past 31 Dec.",
    "Zelensky: \u2018strange\u2019 Trump called Putin \u2018my friend\u2019; Trump defends remark.",
    "Wall Street: S&P 500 +1.6% to 7,297.49 \u2014 best week since April 2025.",
    "Black Friday: US online sales hit record $13.1bn, up 11.1%.",
    "Thanksgiving storm: East Coast outages down from 900,000 to 230,000.",
    "Macy's 100th parade, postponed by the storm, finally held Saturday.",
    "US Air Force Cloud One hacked; scope and data theft unclear.",
    "Myanmar: airstrikes kill 21 in Moe Bye, 9 in Mrauk-U, 29 at a school.",
    "Uganda starts Africa's first mRNA Ebola vaccine trial (224 volunteers).",
    "Karachi building collapse toll rises to 11; at least 8 still missing.",
    "UK: DWP confirms cyber attack; pension and benefits portals offline.",
    "ITLOS rejects Argentina's bid 18\u20133 to halt Falklands oil drilling.",
    "Germany passes record \u20ac556bn 2027 budget, ~\u20ac210bn new borrowing.",
    "OpenAI countersues Apple over alleged trade-secret theft; Apple denies.",
    "Saudi, Pakistan, T\u00fcrkiye deepen defence pact under Makkah agreement.",
    "Armed group seizes cargo ship off Yemen, 64 nautical miles off Balhaf.",
    "Ukraine offers Black Sea ceasefire for food exports; Moscow silent.",
    "UN: hunger to worsen in 16 countries; Sudan and Yemen at gravest risk.",
    "Argentina bans central bank from printing money for government bills.",
    "New York Senate leader Andrea Stewart-Cousins dies, 76.",
    "Ukraine: laser downs Russian jet-powered drone for first time.",
]


# ---------------------------------------------------------------- render

def render(scale):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    def sc(px):
        return max(8, int(round(px * scale)))

    # font factories (sizes scale together so the page always fits)
    f_kicker = lambda s: load_font("DejaVuSans-Bold.ttf", s)          # noqa: E731
    f_mast = lambda s: load_font("NotoSerifDisplay.ttf", s, 900)      # noqa: E731
    f_date = lambda s: load_font("DejaVuSans-Bold.ttf", s)            # noqa: E731
    f_top_head = lambda s: load_font("NotoSerifDisplay.ttf", s, 900)  # noqa: E731
    f_top_body = lambda s: load_font("NotoSerif.ttf", s, 400)         # noqa: E731
    f_s_head = lambda s: load_font("NotoSerif.ttf", s, 700)           # noqa: E731
    f_s_body = lambda s: load_font("NotoSerif.ttf", s, 400)           # noqa: E731
    f_brief = lambda s: load_font("NotoSerif.ttf", s, 400)            # noqa: E731
    f_foot = lambda s: load_font("DejaVuSans.ttf", s)                 # noqa: E731

    y = 20
    # ---- masthead
    draw_centered(d, y, "SATURDAY EDITION  \u00b7  THE WORLD'S NEWS IN ONE PAGE",
                  f_kicker(sc(12)))
    y += sc(18)
    hrule(d, y, 1)
    y += 6
    mast = f_mast(sc(102))
    draw_centered(d, y, "THE WORLD", mast)
    y += sc(116)
    date_font = f_date(sc(19))
    draw_centered(d, y, "SATURDAY, 28 NOVEMBER 2026", date_font, fill=ACCENT)
    y += sc(34)
    hrule(d, y, 3)
    y += 5
    hrule(d, y, 1)
    y += 12

    # ---- TOP3
    y = kicker(d, y, "THE TOP THREE", f_kicker(sc(14)))
    for headline, body in TOP3:
        hf = f_top_head(sc(29))
        for line in wrap(d, headline, hf, CONTENT_W):
            d.text((MARGIN, y), line, font=hf, fill=INK)
            y += sc(34)
        bf = f_top_body(sc(16))
        for line in wrap(d, body, bf, CONTENT_W):
            d.text((MARGIN, y), line, font=bf, fill=INK)
            y += sc(20)
        y += sc(10)
        hrule(d, y, 1)
        y += sc(10)

    # ---- SMALL9 (3 columns x 3 rows)
    y = kicker(d, y, "NINE MORE STORIES", f_kicker(sc(14)))
    cols, gutter = 3, 18
    col_w = (CONTENT_W - gutter * (cols - 1)) // cols
    row_h = sc(96)
    for idx, (headline, body) in enumerate(SMALL9):
        r, c = divmod(idx, cols)
        x0 = MARGIN + c * (col_w + gutter)
        yy = y + r * row_h
        hf = f_s_head(sc(16))
        lines = wrap(d, headline, hf, col_w)[:2]
        for line in lines:
            d.text((x0, yy), line, font=hf, fill=INK)
            yy += sc(19)
        yy += sc(3)
        bf = f_s_body(sc(12))
        for line in wrap(d, body, bf, col_w)[:3]:
            d.text((x0, yy), line, font=bf, fill=INK)
            yy += sc(15)
    y += 3 * row_h + sc(4)
    hrule(d, y, 1)
    y += sc(10)

    # ---- 24 briefs (2 columns x 12 rows)
    y = kicker(d, y, "IN BRIEF", f_kicker(sc(14)))
    bcols, bgutter = 2, 24
    bcol_w = (CONTENT_W - bgutter) // bcols
    rows = 12
    for idx, text in enumerate(BRIEFS):
        c, r = divmod(idx, rows)
        x0 = MARGIN + c * (bcol_w + bgutter)
        yy = y + r * sc(15)
        font = fit_line(d, "\u2022  " + text, f_brief(sc(12)), bcol_w, 10,
                        lambda s: f_brief(s))
        d.text((x0, yy), "\u2022  " + text, font=font, fill=INK)

    y += rows * sc(15) + sc(8)
    hrule(d, y, 1)
    y += sc(8)
    draw_centered(d, y,
                  "Sources: Reuters, AP, BBC, AFP, ABC, CENTCOM, Taiwan CEC  \u00b7  "
                  "THE WORLD \u2014 28 November 2026",
                  f_foot(sc(10)))
    y += sc(16)
    return img, y


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", BASE)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")

    scale = 1.0
    while scale > 0.70:
        img, end_y = render(scale)
        if end_y <= BOTTOM_LIMIT:
            break
        scale -= 0.02
    img.save(out_path, format="PNG")
    print("wrote", out_path, "scale", round(scale, 2), "end_y", end_y)


if __name__ == "__main__":
    main()
