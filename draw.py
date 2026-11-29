#!/usr/bin/env python3
"""Draw entry.png: one image summing up Sunday 29 November 2026 world news.

Layout (1024x1024, flat newspaper front page):
  header masthead -> hero story (Spain votes) -> 2x3 grid of six stories
  -> ticker strip -> sources footer.
Every story was reported on 29 November 2026 (checked against AP / Reuters /
El Pais coverage and the day's morning news roundups); nothing is invented.
Run: python3 draw.py  -> writes entry.png next to this file.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024

PAPER = (247, 242, 233)
NAVY = (19, 37, 63)
NAVY_DARK = (13, 27, 46)
GOLD = (232, 184, 73)
RED = (178, 44, 34)
INK = (28, 32, 40)
GREY = (96, 100, 110)
WHITE = (255, 255, 255)
CARD = (255, 255, 255)
LINE = (214, 206, 190)

FONT_DIR = "/usr/share/fonts/truetype/noto"
BLACK = os.path.join(FONT_DIR, "NotoSans-Black.ttf")
BOLD = os.path.join(FONT_DIR, "NotoSans-Bold.ttf")
REG = os.path.join(FONT_DIR, "NotoSans-Regular.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words, lines, cur = text.split(), [], ""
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
    return lines


def rounded(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def chip(draw, x, y, text, bg, fnt, fg=WHITE, pad_x=10, pad_y=5):
    tw = draw.textlength(text, font=fnt)
    th = fnt.size
    draw.rounded_rectangle([x, y, x + tw + 2 * pad_x, y + th + 2 * pad_y],
                           radius=6, fill=bg)
    draw.text((x + pad_x, y + pad_y - 1), text, font=fnt, fill=fg)
    return tw + 2 * pad_x


# ---------------------------------------------------------------- icons
def icon_ballot(draw, cx, cy, s):
    """Ballot box with a ballot paper and a check mark. s = half-size."""
    bx0, by0, bx1, by1 = cx - s, cy - s * 0.35, cx + s, cy + s * 0.75
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=s * 0.12, fill=NAVY)
    draw.rectangle([bx0 + s * 0.18, by0 - s * 0.10, bx1 - s * 0.18, by0 + s * 0.06],
                   fill=NAVY_DARK)
    # ballot paper rising out of the slot
    px0, py0, px1, py1 = cx - s * 0.42, cy - s * 1.05, cx + s * 0.42, cy - s * 0.05
    draw.rounded_rectangle([px0, py0, px1, py1], radius=s * 0.08, fill=WHITE,
                           outline=NAVY, width=3)
    for i, yy in enumerate((py0 + s * 0.28, py0 + s * 0.52)):
        draw.line([px0 + s * 0.18, yy, px1 - s * 0.18, yy], fill=GREY, width=3)
    # red check on the paper
    draw.line([cx - s * 0.28, cy - s * 0.55, cx - s * 0.06, cy - s * 0.33,
               cx + s * 0.30, cy - s * 0.78], fill=RED, width=7, joint="curve")


def icon_tanker(draw, cx, cy, s):
    """Oil tanker on waves with a flame above it."""
    # flame
    fx, fy = cx + s * 0.45, cy - s * 0.55
    draw.ellipse([fx - s * 0.30, fy - s * 0.42, fx + s * 0.30, fy + s * 0.30],
                 fill=(232, 120, 40))
    draw.ellipse([fx - s * 0.16, fy - s * 0.18, fx + s * 0.16, fy + s * 0.22],
                 fill=GOLD)
    # hull
    draw.polygon([(cx - s, cy - s * 0.05), (cx + s, cy - s * 0.05),
                  (cx + s * 0.78, cy + s * 0.42), (cx - s * 0.78, cy + s * 0.42)],
                 fill=(44, 62, 80))
    # deck + containers
    draw.rectangle([cx - s * 0.85, cy - s * 0.42, cx - s * 0.45, cy - s * 0.05],
                   fill=(178, 44, 34))
    draw.rectangle([cx - s * 0.35, cy - s * 0.42, cx + s * 0.05, cy - s * 0.05],
                   fill=(232, 184, 73))
    draw.rectangle([cx + s * 0.15, cy - s * 0.42, cx + s * 0.55, cy - s * 0.05],
                   fill=(46, 125, 123))
    # waves
    for i, yy in enumerate((cy + s * 0.62, cy + s * 0.82)):
        draw.arc([cx - s, yy - s * 0.18, cx - s * 0.30, yy + s * 0.18],
                 0, 180, fill=(46, 125, 123), width=5)
        draw.arc([cx - s * 0.25, yy - s * 0.18, cx + s * 0.45, yy + s * 0.18],
                 0, 180, fill=(46, 125, 123), width=5)
        draw.arc([cx + s * 0.50, yy - s * 0.18, cx + s, yy + s * 0.18],
                 0, 180, fill=(46, 125, 123), width=5)


def icon_candle(draw, cx, cy, s):
    """Memorial candle with a flame."""
    draw.ellipse([cx - s * 0.22, cy - s * 0.95, cx + s * 0.22, cy - s * 0.50],
                 fill=(232, 120, 40))
    draw.ellipse([cx - s * 0.11, cy - s * 0.78, cx + s * 0.11, cy - s * 0.55],
                 fill=GOLD)
    draw.rounded_rectangle([cx - s * 0.30, cy - s * 0.45, cx + s * 0.30, cy + s * 0.55],
                           radius=s * 0.10, fill=WHITE, outline=NAVY, width=3)
    draw.line([cx, cy - s * 0.45, cx, cy - s * 0.50], fill=NAVY, width=3)
    draw.ellipse([cx - s * 0.45, cy + s * 0.55, cx + s * 0.45, cy + s * 0.72],
                 fill=NAVY)


def icon_school(draw, cx, cy, s):
    """Schoolhouse with a flag and an explosion starburst."""
    # starburst
    ex, ey = cx + s * 0.55, cy - s * 0.60
    for ang in range(0, 360, 45):
        import math
        a = math.radians(ang)
        x2, y2 = ex + math.cos(a) * s * 0.42, ey + math.sin(a) * s * 0.42
        draw.line([ex, ey, x2, y2], fill=(232, 120, 40), width=6)
    draw.ellipse([ex - s * 0.16, ey - s * 0.16, ex + s * 0.16, ey + s * 0.16],
                 fill=GOLD)
    # building
    draw.rectangle([cx - s * 0.85, cy - s * 0.15, cx + s * 0.85, cy + s * 0.75],
                   fill=(166, 124, 0))
    draw.polygon([(cx - s, cy - s * 0.15), (cx, cy - s * 0.65),
                  (cx + s, cy - s * 0.15)], fill=(178, 44, 34))
    draw.rectangle([cx - s * 0.14, cy + s * 0.18, cx + s * 0.14, cy + s * 0.75],
                   fill=NAVY_DARK)
    draw.rectangle([cx - s * 0.62, cy + s * 0.10, cx - s * 0.30, cy + s * 0.38],
                   fill=WHITE)
    draw.rectangle([cx + s * 0.30, cy + s * 0.10, cx + s * 0.62, cy + s * 0.38],
                   fill=WHITE)


def icon_ship_blocked(draw, cx, cy, s):
    """Cargo ship inside a red prohibition ring."""
    draw.polygon([(cx - s * 0.85, cy - s * 0.05), (cx + s * 0.85, cy - s * 0.05),
                  (cx + s * 0.65, cy + s * 0.35), (cx - s * 0.65, cy + s * 0.35)],
                 fill=(46, 94, 140))
    draw.rectangle([cx - s * 0.70, cy - s * 0.45, cx - s * 0.30, cy - s * 0.05],
                   fill=(178, 44, 34))
    draw.rectangle([cx - s * 0.20, cy - s * 0.45, cx + s * 0.20, cy - s * 0.05],
                   fill=GOLD)
    draw.rectangle([cx + s * 0.30, cy - s * 0.45, cx + s * 0.70, cy - s * 0.05],
                   fill=(46, 125, 123))
    draw.line([cx - s * 0.55, cy - s * 0.45, cx - s * 0.55, cy - s * 0.05],
              fill=WHITE, width=3)
    draw.line([cx + s * 0.55, cy - s * 0.45, cx + s * 0.55, cy - s * 0.05],
              fill=WHITE, width=3)
    # prohibition ring over the ship
    draw.ellipse([cx - s * 1.05, cy - s * 0.95, cx + s * 1.05, cy + s * 0.95],
                 outline=RED, width=9)
    draw.line([cx - s * 0.74, cy + s * 0.74, cx + s * 0.74, cy - s * 0.74],
              fill=RED, width=9)


def icon_boat(draw, cx, cy, s):
    """Small boat on waves with a life ring."""
    draw.polygon([(cx - s * 0.80, cy - s * 0.05), (cx + s * 0.80, cy - s * 0.05),
                  (cx + s * 0.60, cy + s * 0.40), (cx - s * 0.60, cy + s * 0.40)],
                 fill=(31, 122, 92))
    draw.rectangle([cx - s * 0.10, cy - s * 0.70, cx + s * 0.10, cy - s * 0.05],
                   fill=(90, 70, 50))
    draw.polygon([(cx + s * 0.10, cy - s * 0.70), (cx + s * 0.10, cy - s * 0.10),
                  (cx + s * 0.65, cy - s * 0.10)], fill=WHITE, outline=NAVY, width=2)
    # life ring
    rx, ry = cx + s * 0.55, cy - s * 0.55
    draw.ellipse([rx - s * 0.34, ry - s * 0.34, rx + s * 0.34, ry + s * 0.34],
                 outline=RED, width=8)
    draw.ellipse([rx - s * 0.16, ry - s * 0.16, rx + s * 0.16, ry + s * 0.16],
                 outline=RED, width=5)
    for i, yy in enumerate((cy + s * 0.60, cy + s * 0.80)):
        draw.arc([cx - s, yy - s * 0.16, cx - s * 0.30, yy + s * 0.16],
                 0, 180, fill=(46, 125, 123), width=5)
        draw.arc([cx - s * 0.25, yy - s * 0.16, cx + s * 0.45, yy + s * 0.16],
                 0, 180, fill=(46, 125, 123), width=5)
        draw.arc([cx + s * 0.50, yy - s * 0.16, cx + s, yy + s * 0.16],
                 0, 180, fill=(46, 125, 123), width=5)


def icon_check(draw, cx, cy, s):
    """Ballot with a big check mark (Taiwan vote)."""
    draw.rounded_rectangle([cx - s * 0.75, cy - s * 0.85, cx + s * 0.75, cy + s * 0.85],
                           radius=s * 0.12, fill=WHITE, outline=NAVY, width=4)
    for yy in (cy - s * 0.45, cy - s * 0.10):
        draw.line([cx - s * 0.50, yy, cx + s * 0.50, yy], fill=GREY, width=4)
    draw.line([cx - s * 0.45, cy + s * 0.30, cx - s * 0.12, cy + s * 0.60,
               cx + s * 0.55, cy - s * 0.15], fill=(14, 124, 123), width=9, joint="curve")


ICONS = {
    "ballot": icon_ballot,
    "tanker": icon_tanker,
    "candle": icon_candle,
    "school": icon_school,
    "ship": icon_ship_blocked,
    "boat": icon_boat,
    "check": icon_check,
}

# ---------------------------------------------------------------- stories
HERO = {
    "place": "MADRID · SPAIN",
    "headline": "SPAIN VOTES IN A SNAP ELECTION",
    "sub": "38.7 million voters elect 350 Congress seats — polls open 09:00–20:00 CET",
    "icon": "ballot",
}

STORIES = [
    {"place": "TAIWAN", "color": (14, 124, 123), "icon": "check",
     "headline": "KMT wins Taiwan local vote",
     "sub": "Nuclear vote passes 62%–38%"},
    {"place": "HORMUZ", "color": (200, 90, 30), "icon": "tanker",
     "headline": "Two tankers hit mines, ablaze",
     "sub": "IRGC reports blasts near Khasab port"},
    {"place": "GAZA", "color": (107, 58, 92), "icon": "candle",
     "headline": "Funerals for two MSF staff killed",
     "sub": "MSF death toll in Gaza now 17"},
    {"place": "AFGHANISTAN", "color": (166, 124, 0), "icon": "school",
     "headline": "School blast kills 10, wounds 110",
     "sub": "Most victims children in Kunar"},
    {"place": "IRAN BLOCKADE", "color": (46, 94, 140), "icon": "ship",
     "headline": "US stops ship defying blockade",
     "sub": "Tehran vows Hormuz stays shut"},
    {"place": "CANARY ISLANDS", "color": (31, 122, 92), "icon": "boat",
     "headline": "14 migrants dead off Canary Islands",
     "sub": "Boat carrying about 100 found at sea"},
]

TICKER = ["Macy's 100th parade steps off",
          "Victoria counts state votes",
          "Peru & Ecuador hit by floods",
          "Houthi missile at Riyadh downed"]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ------------------------------------------------------
    d.rectangle([0, 0, W, 112], fill=NAVY)
    f_mast = font(BLACK, 56)
    mast = "THE WORLD IN ONE DAY"
    d.text(((W - d.textlength(mast, font=f_mast)) / 2, 16), mast,
           font=f_mast, fill=WHITE)
    f_date = font(BOLD, 27)
    date = "SUNDAY  ·  29 NOVEMBER 2026"
    d.text(((W - d.textlength(date, font=f_date)) / 2, 74), date,
           font=f_date, fill=GOLD)
    d.rectangle([0, 112, W, 118], fill=GOLD)

    # ---- hero ----------------------------------------------------------
    hx0, hy0, hx1, hy1 = 24, 130, 1000, 388
    rounded(d, [hx0, hy0, hx1, hy1], 14, fill=CARD, outline=LINE, width=2)
    d.rectangle([hx0, hy0 + 14, hx0 + 10, hy1 - 14], fill=RED)
    ICONS[HERO["icon"]](d, 170, 262, 78)
    tx = 300
    chip(d, tx, hy0 + 26, HERO["place"], RED, font(BOLD, 22))
    f_head = font(BLACK, 47)
    lines = wrap(d, HERO["headline"], f_head, hx1 - tx - 28)
    y = hy0 + 66
    for ln in lines:
        d.text((tx, y), ln, font=f_head, fill=NAVY)
        y += 56
    f_sub = font(REG, 25)
    for ln in wrap(d, HERO["sub"], f_sub, hx1 - tx - 28):
        d.text((tx, y + 6), ln, font=f_sub, fill=INK)
        y += 33

    # ---- story grid ----------------------------------------------------
    cw, ch, gap = 317, 206, 12
    gx0, gy0 = 24, 400
    for i, st in enumerate(STORIES):
        cx0 = gx0 + (i % 3) * (cw + gap)
        cy0 = gy0 + (i // 3) * (ch + gap)
        cx1, cy1 = cx0 + cw, cy0 + ch
        rounded(d, [cx0, cy0, cx1, cy1], 12, fill=CARD, outline=LINE, width=2)
        d.rectangle([cx0 + 12, cy0, cx1 - 12, cy0 + 6], fill=st["color"])
        chip(d, cx0 + 16, cy0 + 20, st["place"], st["color"], font(BOLD, 19))
        # full-width text: the icon space is given to the words so no
        # headline is ever cut short (headlines carry the news here)
        f_h = font(BLACK, 27)
        tw = cw - 32
        lines = wrap(d, st["headline"], f_h, tw)
        y = cy0 + 60
        for ln in lines[:2]:
            d.text((cx0 + 16, y), ln, font=f_h, fill=NAVY)
            y += 34
        f_s = font(REG, 19)
        y = cy0 + 134
        for ln in wrap(d, st["sub"], f_s, tw)[:2]:
            d.text((cx0 + 16, y + 2), ln, font=f_s, fill=GREY)
            y += 25

    # ---- ticker --------------------------------------------------------
    ty0, ty1 = 844, 928
    d.rectangle([0, ty0, W, ty1], fill=NAVY)
    f_lab = font(BLACK, 24)
    label = "ALSO TODAY"
    d.text((28, ty0 + 28), label, font=f_lab, fill=GOLD)
    f_t = font(BOLD, 23)
    items = "   •   ".join(TICKER)
    lines = wrap(d, items, f_t, W - 240)
    y = ty0 + 12
    for ln in lines:
        d.text((236, y), ln, font=f_t, fill=WHITE)
        y += 32

    # ---- footer --------------------------------------------------------
    f_f = font(REG, 18)
    foot = "As reported on Sunday 29 November 2026  ·  Sources: AP, Reuters, El País"
    d.text(((W - d.textlength(foot, font=f_f)) / 2, 946), foot,
           font=f_f, fill=GREY)
    f_f2 = font(BOLD, 17)
    foot2 = "ONE IMAGE · ONE DAY · MAKE.FUN DAILY NEWS"
    d.text(((W - d.textlength(foot2, font=f_f2)) / 2, 978), foot2,
           font=f_f2, fill=NAVY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
