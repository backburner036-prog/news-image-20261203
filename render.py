#!/usr/bin/env python3
"""Render the 3 Dec 2026 broadsheet front page (1024x1024), stdlib only.

Build-time only: the repo's main.py is stdlib-only and just copies entry.png.
No Pillow anywhere in this file: PNG is encoded by hand (zlib + struct)
and text is drawn with a small stroke-vector font defined below.
Layout (template-koran.md v2): 19 stories, 5 regions, hero lead, strip of
6 key numbers, 3-column briefs grid, batik band (Nusantara motif) above
the footer. No date-check box is drawn anywhere in the image; date
verification lives in date-check.json only.
Hero: Kim Jong Un ends his first state visit to China since 1982 and
heads home on Thursday 3 December 2026 (Reuters + Wikipedia + TBS).
NOTE v1: built 00:15 UTC, 15 minutes into the day — only 19 stories are
verifiable for 3 Dec at this hour; v2/v3 add stories as the day develops
(see research file). No 2 Dec story was kept to pad the count."""
import os
import struct
import sys
import zlib

W, H = 1024, 1024
PAPER = (247, 241, 227)
INK = (26, 23, 18)
RED = (163, 51, 39)
GREY = (110, 102, 90)
SKY = (238, 228, 208)
SMOKE = (150, 142, 128)
WALL = (214, 203, 183)
YELLOW = (233, 196, 66)
BLUE = (52, 84, 120)

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "entry.png")

buf = bytearray(PAPER * (W * H))


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def disc(cx, cy, r, c):
    r = int(round(r))
    if r < 1:
        set_px(int(round(cx)), int(round(cy)), c)
        return
    x0, x1 = int(round(cx)) - r, int(round(cx)) + r
    y0, y1 = int(round(cy)) - r, int(round(cy)) + r
    for yy in range(y0, y1 + 1):
        dy = yy - cy
        dx = (r * r - dy * dy) ** 0.5 if r * r - dy * dy > 0 else 0
        for xx in range(int(cx - dx), int(cx + dx) + 1):
            set_px(xx, yy, c)


def line(x0, y0, x1, y1, w, c):
    dx, dy = x1 - x0, y1 - y0
    n = int(max(abs(dx), abs(dy)) * 2) + 1
    r = max(0.5, w / 2.0)
    for i in range(n + 1):
        t = i / n if n else 0
        disc(x0 + dx * t, y0 + dy * t, r, c)


def fill_rect(x0, y0, x1, y1, c):
    for yy in range(int(y0), int(y1)):
        for xx in range(int(x0), int(x1)):
            set_px(xx, yy, c)


def rect_outline(x0, y0, x1, y1, w, c):
    line(x0, y0, x1, y0, w, c)
    line(x1, y0, x1, y1, w, c)
    line(x1, y1, x0, y1, w, c)
    line(x0, y1, x0, y0, w, c)


def fill_poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= yy < y1) or (y1 <= yy < y0):
                t = (yy - y0) / (y1 - y0) if y1 != y0 else 0
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            for xx in range(int(xs[j]), int(xs[j + 1]) + 1):
                set_px(xx, yy, c)


def fill_ellipse(cx, cy, rx, ry, c):
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        dy = (yy - cy) / ry if ry else 0
        dx = rx * (max(0.0, 1 - dy * dy) ** 0.5)
        for xx in range(int(cx - dx), int(cx + dx) + 1):
            set_px(xx, yy, c)


# ---------- stroke font: glyphs on a 6-wide x 10-tall grid (y down) ----------
# Each glyph: list of strokes; each stroke: list of (x, y) points.
FONT = {
    "A": [[(0, 10), (3, 0), (6, 10)], [(1.5, 5), (4.5, 5)]],
    "B": [[(0, 0), (0, 10)], [(0, 0), (4, 0), (5, 1), (5, 3), (4, 4), (0, 4)],
          [(0, 4), (4, 4), (5, 5), (5, 8), (4, 10), (0, 10)]],
    "C": [[(6, 1), (4, 0), (1, 0), (0, 1), (0, 9), (1, 10), (4, 10), (6, 9)]],
    "D": [[(0, 0), (0, 10)], [(0, 0), (4, 0), (6, 2), (6, 8), (4, 10), (0, 10)]],
    "E": [[(0, 0), (0, 10)], [(0, 0), (5, 0)], [(0, 5), (4, 5)], [(0, 10), (5, 10)]],
    "F": [[(0, 0), (0, 10)], [(0, 0), (5, 0)], [(0, 5), (4, 5)]],
    "G": [[(6, 1), (4, 0), (1, 0), (0, 1), (0, 9), (1, 10), (4, 10), (6, 9),
           (6, 6), (3, 6)]],
    "H": [[(0, 0), (0, 10)], [(6, 0), (6, 10)], [(0, 5), (6, 5)]],
    "I": [[(3, 0), (3, 10)], [(1, 0), (5, 0)], [(1, 10), (5, 10)]],
    "J": [[(6, 0), (6, 9), (5, 10), (2, 10), (1, 9)]],
    "K": [[(0, 0), (0, 10)], [(6, 0), (0, 5)], [(2, 5), (6, 10)]],
    "L": [[(0, 0), (0, 10)], [(0, 10), (5, 10)]],
    "M": [[(0, 10), (0, 0), (3, 6), (6, 0), (6, 10)]],
    "N": [[(0, 10), (0, 0), (6, 10), (6, 0)]],
    "O": [[(1, 0), (5, 0), (6, 1), (6, 9), (5, 10), (1, 10), (0, 9), (0, 1), (1, 0)]],
    "P": [[(0, 0), (0, 10)], [(0, 0), (4, 0), (5, 1), (5, 3), (4, 4), (0, 4)]],
    "Q": [[(1, 0), (5, 0), (6, 1), (6, 9), (5, 10), (1, 10), (0, 9), (0, 1), (1, 0)],
          [(4, 7), (6, 10)]],
    "R": [[(0, 0), (0, 10)], [(0, 0), (4, 0), (5, 1), (5, 3), (4, 4), (0, 4)],
          [(2, 4), (6, 10)]],
    "S": [[(6, 1), (4, 0), (1, 0), (0, 1), (0, 3), (1, 4), (4, 5), (5, 6),
           (6, 7), (6, 9), (5, 10), (2, 10), (0, 9)]],
    "T": [[(3, 0), (3, 10)], [(0, 0), (6, 0)]],
    "U": [[(0, 0), (0, 9), (1, 10), (5, 10), (6, 9), (6, 0)]],
    "V": [[(0, 0), (3, 10), (6, 0)]],
    "W": [[(0, 0), (1.5, 10), (3, 5), (4.5, 10), (6, 0)]],
    "X": [[(0, 0), (6, 10)], [(6, 0), (0, 10)]],
    "Y": [[(0, 0), (3, 5), (6, 0)], [(3, 5), (3, 10)]],
    "Z": [[(0, 0), (6, 0), (0, 10), (6, 10)]],
    "0": [[(1, 0), (5, 0), (6, 1), (6, 9), (5, 10), (1, 10), (0, 9), (0, 1), (1, 0)],
          [(1.5, 8), (4.5, 2)]],
    "1": [[(3, 0), (3, 10)], [(1, 2), (3, 0)], [(1, 10), (5, 10)]],
    "2": [[(0, 1), (1, 0), (4, 0), (5, 1), (5, 3), (4, 4), (0, 10), (6, 10)]],
    "3": [[(0, 1), (1, 0), (4, 0), (5, 1), (5, 3), (4, 4), (5, 5), (5, 9),
           (4, 10), (1, 10), (0, 9)]],
    "4": [[(0, 7), (5, 0), (5, 10)], [(0, 7), (6, 7)]],
    "5": [[(5, 0), (0, 0), (0, 4), (4, 4), (5, 5), (5, 9), (4, 10), (1, 10), (0, 9)]],
    "6": [[(5, 0), (4, 0), (1, 1), (0, 3), (0, 9), (1, 10), (4, 10), (5, 9),
           (5, 6), (4, 5), (1, 5), (0, 6)]],
    "7": [[(0, 0), (6, 0), (3, 10)]],
    "8": [[(1, 0), (5, 0), (6, 1), (6, 4), (5, 5), (1, 5), (0, 4), (0, 1), (1, 0)],
          [(1, 5), (0, 6), (0, 9), (1, 10), (5, 10), (6, 9), (6, 6), (5, 5)]],
    "9": [[(0, 1), (1, 0), (5, 0), (6, 1), (6, 6), (5, 7), (1, 7), (0, 6), (0, 1)],
          [(6, 6), (6, 10), (5, 10)]],
    "-": [[(0.5, 5), (5.5, 5)]],
    "/": [[(1, 10), (5, 0)]],
    "(": [[(4.5, 0.5), (3, 0), (1.5, 2), (1.5, 8), (3, 10), (4.5, 9.5)]],
    ")": [[(1.5, 0.5), (3, 0), (4.5, 2), (4.5, 8), (3, 10), (1.5, 9.5)]],
    "+": [[(3, 1), (3, 9)], [(0.5, 5), (5.5, 5)]],
    "=": [[(0.5, 3.5), (5.5, 3.5)], [(0.5, 6.5), (5.5, 6.5)]],
    "%": [[(1, 10), (5, 0)],
          [(1.5, 1), (2.5, 0.5), (3.5, 1), (3.5, 2.5), (2.5, 3.5), (1.5, 3), (1.5, 1)],
          [(3, 7), (4, 6.5), (5, 7), (5, 8.5), (4, 9.5), (3, 9), (3, 7)]],
    "$": [[(6, 1), (4, 0), (1, 0), (0, 1), (0, 3), (1, 4), (4, 5), (5, 6),
           (6, 7), (6, 9), (5, 10), (2, 10), (0, 9)], [(3, -0.5), (3, 10.5)]],
}


def _dot(x, y, s, w, c):
    fill_rect(x + (2.2 * s), y + (8.2 * s), x + (3.8 * s), y + (10 * s), c)


def draw_char(x, y, s, ch, c):
    """Draw one glyph; x,y = top-left of the 6x10 cell; s = px per unit."""
    w = max(1.0, s * 0.32)
    if ch == " ":
        return
    if ch == ".":
        _dot(x, y, s, w, c)
        return
    if ch == ",":
        _dot(x, y, s, w, c)
        line(x + 3 * s, y + 9.5 * s, x + 1.5 * s, y + 11.5 * s, w, c)
        return
    if ch == ":":
        fill_rect(x + 2.2 * s, y + 2 * s, x + 3.8 * s, y + 3.8 * s, c)
        fill_rect(x + 2.2 * s, y + 7 * s, x + 3.8 * s, y + 8.8 * s, c)
        return
    if ch == ";":
        fill_rect(x + 2.2 * s, y + 2 * s, x + 3.8 * s, y + 3.8 * s, c)
        _dot(x, y - 1 * s, s, w, c)
        line(x + 3 * s, y + 8.5 * s, x + 1.5 * s, y + 11.5 * s, w, c)
        return
    if ch == "!":
        line(x + 3 * s, y, x + 3 * s, y + 6.5 * s, w, c)
        _dot(x, y, s, w, c)
        return
    if ch == "?":
        for (a, b) in [((1, 1.5), (2, 0.5)), ((2, 0.5), (4, 0.5)),
                       ((4, 0.5), (5, 1.5)), ((5, 1.5), (5, 3)),
                       ((5, 3), (4, 4.5)), ((4, 4.5), (3, 5.5)),
                       ((3, 5.5), (3, 6.5))]:
            line(x + a[0] * s, y + a[1] * s, x + b[0] * s, y + b[1] * s, w, c)
        _dot(x, y, s, w, c)
        return
    if ch == "'":
        line(x + 3.5 * s, y, x + 2.5 * s, y + 3 * s, w, c)
        return
    if ch == '"':
        line(x + 1.5 * s, y, x + 1 * s, y + 2.5 * s, w, c)
        line(x + 4.5 * s, y, x + 4 * s, y + 2.5 * s, w, c)
        return
    if ch in ("·", "•"):
        fill_rect(x + 2.2 * s, y + 4.2 * s, x + 3.8 * s, y + 5.8 * s, c)
        return
    strokes = FONT.get(ch)
    if strokes is None:
        return
    for stroke in strokes:
        for (ax, ay), (bx, by) in zip(stroke, stroke[1:]):
            line(x + ax * s, y + ay * s, x + bx * s, y + by * s, w, c)


def text_w(s, text):
    return len(text) * 7 * s


def draw_text(x, y, s, text, c):
    text = text.upper().replace("’", "'").replace("–", "-").replace("—", "-")
    cx = x
    for ch in text:
        draw_char(cx, y, s, ch, c)
        cx += 7 * s
    return cx - x


def draw_center(x0, x1, y, s, text, c):
    w = text_w(s, text)
    return draw_text(x0 + (x1 - x0 - w) / 2, y, s, text, c)


def wrap(text, s, max_w):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if text_w(s, t) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def fit_one(text, s, max_w):
    text = text.upper()
    if text_w(s, text) <= max_w:
        return text
    while text and text_w(s, text + "...") > max_w:
        text = text[:-1]
    return text + "..."


def rule(y, wdt=2, c=INK):
    fill_rect(0, 0, 0, 0, c)  # no-op guard
    line(30, y, W - 30, y, wdt, c)
    return y + wdt


# ---------- header ----------
MX = 30
CW = W - 2 * MX
draw_center(MX, W - MX, 14, 1.0, "THURSDAY 3 DECEMBER 2026  ·  19 STORIES  ·  5 REGIONS", INK)
draw_center(MX, W - MX, 28, 4.0, "THE WORLD IN ONE PAGE", INK)
rule(76, 3)
rule(81, 1)
draw_text(MX, 88, 1.0, "VOL. II - NO. 337", INK)
draw_center(MX, W - MX, 88, 1.0, "BEIJING · WASHINGTON · MIAMI · CAPE CANAVERAL · FORT HOOD", INK)
rt = "PRICE: ONE IMAGE"
draw_text(W - MX - text_w(1.0, rt), 88, 1.0, rt, INK)
rule(104, 1)

# ---------- hero visual: armoured train + red carpet + two flags ----------
HX0, HY0, HX1, HY1 = MX, 112, W - MX, 212
fill_rect(HX0, HY0, HX1, HY1, SKY)
# ground
fill_rect(HX0, HY1 - 22, HX1, HY1, WALL)
# Great Hall columns, faint, far right
for cx in (HX0 + 830, HX0 + 870, HX0 + 910):
    fill_rect(cx, HY0 + 18, cx + 12, HY1 - 22, WALL)
fill_rect(HX0 + 820, HY0 + 12, HX0 + 936, HY0 + 20, WALL)
# armoured train, left: green body, windows, wheels, chimney
tx0, ty1 = HX0 + 40, HY1 - 22
tx1, ty0 = tx0 + 300, ty1 - 46
fill_rect(tx0, ty0, tx1, ty1, (46, 92, 58))
rect_outline(tx0, ty0, tx1, ty1, 2, INK)
fill_rect(tx0 + 14, ty0 + 10, tx0 + 60, ty0 + 26, YELLOW)   # window 1
fill_rect(tx0 + 74, ty0 + 10, tx0 + 120, ty0 + 26, YELLOW)  # window 2
fill_rect(tx0 + 134, ty0 + 10, tx0 + 180, ty0 + 26, YELLOW) # window 3
fill_rect(tx0 + 220, ty0 + 10, tx0 + 286, ty0 + 26, PAPER)  # cab window
for wx in (tx0 + 40, tx0 + 110, tx0 + 180, tx0 + 250):
    disc(wx, ty1 + 2, 9, INK)
    disc(wx, ty1 + 2, 4, GREY)
line(tx0, ty1 + 2, tx1, ty1 + 2, 2, INK)                    # rail
# red carpet from the train door to the flags
fill_rect(tx1 + 8, HY1 - 34, HX0 + 560, HY1 - 22, RED)
# two flags on poles, centre-right: China (red, stars) + North Korea
# (poles stop just below the flags so they never cross the salute label)
for fx, col, stars in ((HX0 + 600, RED, True), (HX0 + 710, BLUE, False)):
    line(fx, HY0 + 8, fx, HY0 + 44, 3, INK)
    if stars:
        fill_rect(fx, HY0 + 8, fx + 74, HY0 + 40, RED)
        disc(fx + 16, HY0 + 20, 5, YELLOW)
        disc(fx + 34, HY0 + 16, 3, YELLOW)
        disc(fx + 40, HY0 + 26, 3, YELLOW)
        disc(fx + 30, HY0 + 30, 3, YELLOW)
    else:
        fill_rect(fx, HY0 + 8, fx + 74, HY0 + 16, BLUE)
        fill_rect(fx, HY0 + 16, fx + 74, HY0 + 32, PAPER)
        fill_rect(fx, HY0 + 32, fx + 74, HY0 + 40, RED)
        disc(fx + 20, HY0 + 24, 6, RED)
draw_text(HX0 + 590, HY0 + 52, 1.0, "21-GUN SALUTE", GREY)
draw_text(HX0 + 590, HY0 + 66, 1.0, "FIRST STATE VISIT", GREY)
draw_text(HX0 + 590, HY0 + 80, 1.0, "SINCE 1982", GREY)
line(HX0, HY1, HX1, HY1, 2, INK)
cap = "Kim Jong Un's armoured train in Beijing - first North Korean state visit to China since 1982."
draw_text(MX, 216, 1.0, fit_one(cap, 1.0, CW), GREY)

# ---------- lead headline + deck ----------
draw_center(MX, W - MX, 234, 3.0, "KIM ENDS FIRST CHINA VISIT SINCE 1982", INK)
deck_lines = wrap("After three days of talks, a banquet and a 21-gun salute, the North "
                  "Korean leader heads home - as Washington watches.", 1.5, CW)
dy = 272
for ln in deck_lines:
    draw_center(MX, W - MX, dy, 1.5, ln, INK)
    dy += 18
draw_center(MX, W - MX, dy + 4, 1.0, "BEIJING - THURSDAY 3 DECEMBER 2026", GREY)
rule(dy + 22, 1)

# ---------- strip of 6 key numbers ----------
NUMBERS = [
    ("44", "YEARS SINCE LAST", "NK STATE VISIT"),
    ("3,200", "KM FROM EARTH", "CLIPPER FLYBY"),
    ("272", "GALLERIES AT", "ART BASEL MIAMI"),
    ("9", "SCIENCE INSTRUMENTS", "SWITCHED ON"),
    ("192K", "US JOBLESS CLAIMS", "FORECAST TODAY"),
    ("3", "DAYS IN CHINA", "KIM'S VISIT"),
]
box_w = (CW - 5 * 7) // 6
ny = dy + 30
for i, (num, lab1, lab2) in enumerate(NUMBERS):
    x = MX + i * (box_w + 7)
    draw_center(x, x + box_w, ny, 2.0, num, RED)
    draw_center(x, x + box_w, ny + 24, 0.9, lab1, INK)
    draw_center(x, x + box_w, ny + 35, 0.9, lab2, INK)
rule(ny + 52, 1)

# ---------- briefs grid: stories 2-19, 3 columns x 6 rows ----------
STORIES = [
    ("US - WASHINGTON", "Huang faces Senate over Nvidia chips", "Testifies to Banking panel today."),
    ("US - MIAMI", "Witkoff, Kushner meet Ukraine team", "Peace talks move to Miami today."),
    ("SPACE - EARTH", "Europa Clipper slingshots past Earth", "3,200 km pass at 20:14 UTC."),
    ("US - FORT HOOD", "Hasan execution due today stays paused", "DOJ asks 10th Circuit to lift stay."),
    ("US - MIAMI", "Art Basel VIP day two, vernissage", "272 galleries from 40+ nations."),
    ("US - MIAMI", "Pantone Aqua Splash show opens", "Rubell Museum hosts the colour."),
    ("GAMES - WORLDWIDE", "Thief remaster unlocks at 20:00 UTC", "Out on PS5, Xbox, Switch 2, PC."),
    ("AUSTRALIA - SYDNEY", "UNSW signs AI centre deal", "Plug and Play backs Aussie AI."),
    ("AUSTRALIA - COAST", "Bluebottle sting forecast launches", "3-day outlook for NSW beaches."),
    ("AUSTRALIA - CANBERRA", "MPs hold schools hearing today", "Education inquiry takes evidence."),
    ("CHINA - BEIJING", "China services PMI due today", "RatingDog index tests 50.7."),
    ("EUROPE - BRUSSELS", "Eurozone services PMIs due", "Final reads for Spain to Germany."),
    ("US - JOBS", "Jobless claims due, 192K forecast", "Weekly tally lands at 8:30 ET."),
    ("US - NEW YORK", "US services PMI due, 54.7 forecast", "Final November read lands today."),
    ("US - CHICAGO", "Challenger job cuts due today", "November layoffs tally released."),
    ("AUSTRALIA - CANBERRA", "Trade surplus due, A$1.55bn seen", "Goods balance lands at 9:30 AEDT."),
    ("JAPAN - TOKYO", "10-year bond auction today", "Tokyo sells debt at 12:35 JST."),
    ("NEW ZEALAND - WELLINGTON", "ANZ commodity prices due", "Farm prices read lands at 9:00 NZDT."),
]
assert len(STORIES) == 18, len(STORIES)

GAP = 18
COLS = 3
col_w = (CW - (COLS - 1) * GAP) // COLS
ROW_H = 76
gy = ny + 56
for idx, (kicker, headline, body) in enumerate(STORIES):
    col, row = idx % COLS, idx // COLS
    x = MX + col * (col_w + GAP)
    y = gy + row * ROW_H
    draw_text(x, y, 1.0, fit_one(kicker, 1.0, col_w), RED)
    yy = y + 13
    for ln in wrap(headline, 1.6, col_w)[:2]:
        draw_text(x, yy, 1.6, ln, INK)
        yy += 19
    draw_text(x, y + 52, 1.0, fit_one(body, 1.0, col_w), INK)

# ---------- batik band (Nusantara motif) + footer ----------
fy = gy + 6 * ROW_H + 20
# batik parang band: diagonal stripes, red + indigo, above the footer rule
by0 = fy - 16
for x in range(MX, W - MX, 16):
    line(x, by0 + 12, x + 12, by0, 2, RED)
    line(x + 8, by0 + 12, x + 20, by0, 2, BLUE)
rule(fy, 3)
rule(fy + 5, 1)
draw_center(MX, W - MX, fy + 12, 1.3,
            "THURSDAY 3 DECEMBER 2026  ·  THE WORLD IN ONE PAGE  ·  19 STORIES, 5 REGIONS",
            INK)
draw_center(MX, W - MX, fy + 32, 1.0,
            "SOURCES: REUTERS · AP · NASA · AFP · XINHUA · UNSW · FOREX FACTORY",
            GREY)
print("grid bottom ~", gy + 6 * ROW_H, "of", H)
print("footer bottom ~", fy + 48, "of", H)


# ---------- PNG encoder (stdlib: zlib + struct) ----------
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


raw = bytearray()
for yy in range(H):
    raw.append(0)
    raw.extend(buf[yy * W * 3:(yy + 1) * W * 3])
png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
png += chunk(b"IEND", b"")
with open(OUT, "wb") as f:
    f.write(png)
print("saved", OUT, len(png), "bytes")
