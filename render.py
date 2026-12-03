#!/usr/bin/env python3
"""Paint the 3 Dec 2026 one-page world broadsheet, 1024 by 1024, stdlib only.

This file draws the front page straight into a byte buffer and encodes the
PNG by hand (zlib + struct); it never imports Pillow, never touches the
network and never uses the clock, so re-running it gives the same bytes.
The shipped main.py only copies the finished entry.png after checking its
header. Layout follows template-koran.md v2: 19 stories across 5 regions,
a hero scene on top, a band of 6 key numbers, a 3-by-6 grid of briefs, a
batik parang stripe (Nusantara) over the footer. The date is printed twice
(masthead + footer); there is no date-check box in the picture itself —
date verification is build-time only, in date-check.json.
Hero scene: Kim Jong Un's armoured train in Beijing as he ends his first
state visit to China since 1982 and heads home on Thursday 3 December
2026 (Reuters + Wikipedia + TBS).
NOTE v1: drawn 00:15 UTC, a quarter-hour into the day, so only 19 stories
could be verified for 3 Dec at that hour; later versions add stories as
the day's news lands (see the research file). No 2 Dec story was kept
just to raise the count."""
import os
import struct
import sys
import zlib

PAGE_W, PAGE_H = 1024, 1024
PAPER_RGB = (247, 241, 227)
INK_RGB = (26, 23, 18)
RED_RGB = (163, 51, 39)
GREY_RGB = (110, 102, 90)
SKY_RGB = (238, 228, 208)
SMOKE_RGB = (150, 142, 128)
WALL_RGB = (214, 203, 183)
GOLD_RGB = (233, 196, 66)
NAVY_RGB = (52, 84, 120)

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "entry.png")

buf = bytearray(PAPER_RGB * (PAGE_W * PAGE_H))


def put_pixel(x, y, rgb):
    if 0 <= x < PAGE_W and 0 <= y < PAGE_H:
        i = (y * PAGE_W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = rgb


def spot(cx, cy, r, rgb):
    r = int(round(r))
    if r < 1:
        put_pixel(int(round(cx)), int(round(cy)), rgb)
        return
    x0 = int(round(cx)) - r
    x1 = int(round(cx)) + r
    y0 = int(round(cy)) - r
    y1 = int(round(cy)) + r
    for yy in range(y0, y1 + 1):
        dy = yy - cy
        rem = r * r - dy * dy
        dx = rem ** 0.5 if rem > 0 else 0
        for xx in range(int(cx - dx), int(cx + dx) + 1):
            put_pixel(xx, yy, rgb)


def stroke(x0, y0, x1, y1, wd, rgb):
    dx = x1 - x0
    dy = y1 - y0
    n = int(max(abs(dx), abs(dy)) * 2) + 1
    r = max(0.5, wd / 2.0)
    for i in range(n + 1):
        t = i / n if n else 0
        spot(x0 + dx * t, y0 + dy * t, r, rgb)


def paint(x0, y0, x1, y1, rgb):
    for yy in range(int(y0), int(y1)):
        for xx in range(int(x0), int(x1)):
            put_pixel(xx, yy, rgb)


def frame(x0, y0, x1, y1, wd, rgb):
    stroke(x0, y0, x1, y0, wd, rgb)
    stroke(x1, y0, x1, y1, wd, rgb)
    stroke(x1, y1, x0, y1, wd, rgb)
    stroke(x0, y1, x0, y0, wd, rgb)


def paint_poly(pts, rgb):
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
                put_pixel(xx, yy, rgb)


def paint_oval(cx, cy, rx, ry, rgb):
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        dy = (yy - cy) / ry if ry else 0
        dx = rx * (max(0.0, 1 - dy * dy) ** 0.5)
        for xx in range(int(cx - dx), int(cx + dx) + 1):
            put_pixel(xx, yy, rgb)


# ---------- stroke letterforms: glyphs on a 6-wide x 10-tall grid (y down) ----------
# One glyph: a list of strokes; one stroke: a list of (x, y) points.
GLYPHS = {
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


def dot_mark(x, y, s, wd, rgb):
    paint(x + (2.2 * s), y + (8.2 * s), x + (3.8 * s), y + (10 * s), rgb)


def draw_glyph(x, y, s, ch, rgb):
    """Paint one letterform; x,y = top-left of the 6x10 cell; s = px per unit."""
    wd = max(1.0, s * 0.32)
    if ch == " ":
        return
    if ch == ".":
        dot_mark(x, y, s, wd, rgb)
        return
    if ch == ",":
        dot_mark(x, y, s, wd, rgb)
        stroke(x + 3 * s, y + 9.5 * s, x + 1.5 * s, y + 11.5 * s, wd, rgb)
        return
    if ch == ":":
        paint(x + 2.2 * s, y + 2 * s, x + 3.8 * s, y + 3.8 * s, rgb)
        paint(x + 2.2 * s, y + 7 * s, x + 3.8 * s, y + 8.8 * s, rgb)
        return
    if ch == ";":
        paint(x + 2.2 * s, y + 2 * s, x + 3.8 * s, y + 3.8 * s, rgb)
        dot_mark(x, y - 1 * s, s, wd, rgb)
        stroke(x + 3 * s, y + 8.5 * s, x + 1.5 * s, y + 11.5 * s, wd, rgb)
        return
    if ch == "!":
        stroke(x + 3 * s, y, x + 3 * s, y + 6.5 * s, wd, rgb)
        dot_mark(x, y, s, wd, rgb)
        return
    if ch == "?":
        for (ax, ay), (bx, by) in [((1, 1.5), (2, 0.5)), ((2, 0.5), (4, 0.5)),
                                   ((4, 0.5), (5, 1.5)), ((5, 1.5), (5, 3)),
                                   ((5, 3), (4, 4.5)), ((4, 4.5), (3, 5.5)),
                                   ((3, 5.5), (3, 6.5))]:
            stroke(x + ax * s, y + ay * s, x + bx * s, y + by * s, wd, rgb)
        dot_mark(x, y, s, wd, rgb)
        return
    if ch == "'":
        stroke(x + 3.5 * s, y, x + 2.5 * s, y + 3 * s, wd, rgb)
        return
    if ch == '"':
        stroke(x + 1.5 * s, y, x + 1 * s, y + 2.5 * s, wd, rgb)
        stroke(x + 4.5 * s, y, x + 4 * s, y + 2.5 * s, wd, rgb)
        return
    if ch in ("·", "•"):
        paint(x + 2.2 * s, y + 4.2 * s, x + 3.8 * s, y + 5.8 * s, rgb)
        return
    strokes = GLYPHS.get(ch)
    if strokes is None:
        return
    for stroke_pts in strokes:
        for (ax, ay), (bx, by) in zip(stroke_pts, stroke_pts[1:]):
            stroke(x + ax * s, y + ay * s, x + bx * s, y + by * s, wd, rgb)


def measure(s, text):
    return len(text) * 7 * s


def write_text(x, y, s, text, rgb):
    text = text.upper().replace("’", "'").replace("–", "-").replace("—", "-")
    cx = x
    for ch in text:
        draw_glyph(cx, y, s, ch, rgb)
        cx += 7 * s
    return cx - x


def write_centered(x0, x1, y, s, text, rgb):
    w = measure(s, text)
    return write_text(x0 + (x1 - x0 - w) / 2, y, s, text, rgb)


def fold(text, s, max_w):
    words = text.split()
    lines = []
    cur = ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if measure(s, t) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def shrink(text, s, max_w):
    text = text.upper()
    if measure(s, text) <= max_w:
        return text
    while text and measure(s, text + "...") > max_w:
        text = text[:-1]
    return text + "..."


def rule_line(y, wdt=2, rgb=INK_RGB):
    stroke(30, y, PAGE_W - 30, y, wdt, rgb)
    return y + wdt


# ---------- masthead ----------
MARGIN = 30
CONTENT_W = PAGE_W - 2 * MARGIN
write_centered(MARGIN, PAGE_W - MARGIN, 14, 1.0, "THURSDAY 3 DECEMBER 2026  ·  19 STORIES  ·  5 REGIONS", INK_RGB)
write_centered(MARGIN, PAGE_W - MARGIN, 28, 4.0, "THE WORLD IN ONE PAGE", INK_RGB)
rule_line(76, 3)
rule_line(81, 1)
write_text(MARGIN, 88, 1.0, "VOL. II - NO. 337", INK_RGB)
write_centered(MARGIN, PAGE_W - MARGIN, 88, 1.0, "BEIJING · WASHINGTON · MIAMI · CAPE CANAVERAL · FORT HOOD", INK_RGB)
price_tag = "PRICE: ONE IMAGE"
write_text(PAGE_W - MARGIN - measure(1.0, price_tag), 88, 1.0, price_tag, INK_RGB)
rule_line(104, 1)

# ---------- hero scene: armoured train + red carpet + two flags ----------
hero_x0, hero_y0, hero_x1, hero_y1 = MARGIN, 112, PAGE_W - MARGIN, 212
paint(hero_x0, hero_y0, hero_x1, hero_y1, SKY_RGB)
# ground
paint(hero_x0, hero_y1 - 22, hero_x1, hero_y1, WALL_RGB)
# Great Hall columns, faint, far right
for col_x in (hero_x0 + 830, hero_x0 + 870, hero_x0 + 910):
    paint(col_x, hero_y0 + 18, col_x + 12, hero_y1 - 22, WALL_RGB)
paint(hero_x0 + 820, hero_y0 + 12, hero_x0 + 936, hero_y0 + 20, WALL_RGB)
# armoured train, left: green body, windows, wheels, chimney
train_x0 = hero_x0 + 40
train_y1 = hero_y1 - 22
train_x1 = train_x0 + 300
train_y0 = train_y1 - 46
paint(train_x0, train_y0, train_x1, train_y1, (46, 92, 58))
frame(train_x0, train_y0, train_x1, train_y1, 2, INK_RGB)
paint(train_x0 + 14, train_y0 + 10, train_x0 + 60, train_y0 + 26, GOLD_RGB)   # window 1
paint(train_x0 + 74, train_y0 + 10, train_x0 + 120, train_y0 + 26, GOLD_RGB)  # window 2
paint(train_x0 + 134, train_y0 + 10, train_x0 + 180, train_y0 + 26, GOLD_RGB) # window 3
paint(train_x0 + 220, train_y0 + 10, train_x0 + 286, train_y0 + 26, PAPER_RGB)  # cab window
for wheel_x in (train_x0 + 40, train_x0 + 110, train_x0 + 180, train_x0 + 250):
    spot(wheel_x, train_y1 + 2, 9, INK_RGB)
    spot(wheel_x, train_y1 + 2, 4, GREY_RGB)
stroke(train_x0, train_y1 + 2, train_x1, train_y1 + 2, 2, INK_RGB)                    # rail
# red carpet from the train door to the flags
paint(train_x1 + 8, hero_y1 - 34, hero_x0 + 560, hero_y1 - 22, RED_RGB)
# two flags on poles, centre-right: China (red, stars) + North Korea
# (poles stop just below the flags so they never cross the salute label)
for flag_x, flag_rgb, has_stars in ((hero_x0 + 600, RED_RGB, True), (hero_x0 + 710, NAVY_RGB, False)):
    stroke(flag_x, hero_y0 + 8, flag_x, hero_y0 + 44, 3, INK_RGB)
    if has_stars:
        paint(flag_x, hero_y0 + 8, flag_x + 74, hero_y0 + 40, RED_RGB)
        spot(flag_x + 16, hero_y0 + 20, 5, GOLD_RGB)
        spot(flag_x + 34, hero_y0 + 16, 3, GOLD_RGB)
        spot(flag_x + 40, hero_y0 + 26, 3, GOLD_RGB)
        spot(flag_x + 30, hero_y0 + 30, 3, GOLD_RGB)
    else:
        paint(flag_x, hero_y0 + 8, flag_x + 74, hero_y0 + 16, NAVY_RGB)
        paint(flag_x, hero_y0 + 16, flag_x + 74, hero_y0 + 32, PAPER_RGB)
        paint(flag_x, hero_y0 + 32, flag_x + 74, hero_y0 + 40, RED_RGB)
        spot(flag_x + 20, hero_y0 + 24, 6, RED_RGB)
write_text(hero_x0 + 590, hero_y0 + 52, 1.0, "21-GUN SALUTE", GREY_RGB)
write_text(hero_x0 + 590, hero_y0 + 66, 1.0, "FIRST STATE VISIT", GREY_RGB)
write_text(hero_x0 + 590, hero_y0 + 80, 1.0, "SINCE 1982", GREY_RGB)
stroke(hero_x0, hero_y1, hero_x1, hero_y1, 2, INK_RGB)
caption = "Kim Jong Un's armoured train in Beijing - first North Korean state visit to China since 1982."
write_text(MARGIN, 216, 1.0, shrink(caption, 1.0, CONTENT_W), GREY_RGB)

# ---------- lead headline + deck ----------
write_centered(MARGIN, PAGE_W - MARGIN, 234, 3.0, "KIM ENDS FIRST CHINA VISIT SINCE 1982", INK_RGB)
deck = fold("After three days of talks, a banquet and a 21-gun salute, the North "
            "Korean leader heads home - as Washington watches.", 1.5, CONTENT_W)
deck_y = 272
for deck_line in deck:
    write_centered(MARGIN, PAGE_W - MARGIN, deck_y, 1.5, deck_line, INK_RGB)
    deck_y += 18
write_centered(MARGIN, PAGE_W - MARGIN, deck_y + 4, 1.0, "BEIJING - THURSDAY 3 DECEMBER 2026", GREY_RGB)
rule_line(deck_y + 22, 1)

# ---------- band of 6 key numbers ----------
KEY_NUMBERS = [
    ("44", "YEARS SINCE LAST", "NK STATE VISIT"),
    ("3,200", "KM FROM EARTH", "CLIPPER FLYBY"),
    ("272", "GALLERIES AT", "ART BASEL MIAMI"),
    ("9", "SCIENCE INSTRUMENTS", "SWITCHED ON"),
    ("192K", "US JOBLESS CLAIMS", "FORECAST TODAY"),
    ("3", "DAYS IN CHINA", "KIM'S VISIT"),
]
num_box_w = (CONTENT_W - 5 * 7) // 6
num_y = deck_y + 30
for i, (num, lab1, lab2) in enumerate(KEY_NUMBERS):
    x = MARGIN + i * (num_box_w + 7)
    write_centered(x, x + num_box_w, num_y, 2.0, num, RED_RGB)
    write_centered(x, x + num_box_w, num_y + 24, 0.9, lab1, INK_RGB)
    write_centered(x, x + num_box_w, num_y + 35, 0.9, lab2, INK_RGB)
rule_line(num_y + 52, 1)

# ---------- briefs grid: stories 2-19, 3 columns x 6 rows ----------
BRIEFS = [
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
assert len(BRIEFS) == 18, len(BRIEFS)

GAP = 18
COLS = 3
col_w = (CONTENT_W - (COLS - 1) * GAP) // COLS
ROW_H = 76
grid_y = num_y + 56
for idx, (kicker, headline, body) in enumerate(BRIEFS):
    col, row = idx % COLS, idx // COLS
    x = MARGIN + col * (col_w + GAP)
    y = grid_y + row * ROW_H
    write_text(x, y, 1.0, shrink(kicker, 1.0, col_w), RED_RGB)
    yy = y + 13
    for ln in fold(headline, 1.6, col_w)[:2]:
        write_text(x, yy, 1.6, ln, INK_RGB)
        yy += 19
    write_text(x, y + 52, 1.0, shrink(body, 1.0, col_w), INK_RGB)

# ---------- batik band (Nusantara motif) + footer ----------
foot_y = grid_y + 6 * ROW_H + 20
# batik parang band: diagonal stripes, red + indigo, above the footer rule
band_y0 = foot_y - 16
for x in range(MARGIN, PAGE_W - MARGIN, 16):
    stroke(x, band_y0 + 12, x + 12, band_y0, 2, RED_RGB)
    stroke(x + 8, band_y0 + 12, x + 20, band_y0, 2, NAVY_RGB)
rule_line(foot_y, 3)
rule_line(foot_y + 5, 1)
write_centered(MARGIN, PAGE_W - MARGIN, foot_y + 12, 1.3,
               "THURSDAY 3 DECEMBER 2026  ·  THE WORLD IN ONE PAGE  ·  19 STORIES, 5 REGIONS",
               INK_RGB)
write_centered(MARGIN, PAGE_W - MARGIN, foot_y + 32, 1.0,
               "SOURCES: REUTERS · AP · NASA · AFP · XINHUA · UNSW · FOREX FACTORY",
               GREY_RGB)
print("grid bottom ~", grid_y + 6 * ROW_H, "of", PAGE_H)
print("footer bottom ~", foot_y + 48, "of", PAGE_H)


# ---------- PNG encoder (stdlib: zlib + struct) ----------
def png_chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


raw = bytearray()
for yy in range(PAGE_H):
    raw.append(0)
    raw.extend(buf[yy * PAGE_W * 3:(yy + 1) * PAGE_W * 3])
png = b"\x89PNG\r\n\x1a\n"
png += png_chunk(b"IHDR", struct.pack(">IIBBBBB", PAGE_W, PAGE_H, 8, 2, 0, 0, 0))
png += png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
png += png_chunk(b"IEND", b"")
with open(OUT, "wb") as f:
    f.write(png)
print("saved", OUT, len(png), "bytes")
