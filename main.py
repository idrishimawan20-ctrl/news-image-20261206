#!/usr/bin/env python3
"""make.fun entry: Sum up 6 December's world news in one image.

Draws a one-page newspaper front page (1024x1024 PNG) summing up the
world news of Sunday 6 December 2026. Deterministic, no network:
every word and picture is baked into this file. Standard library + PIL.

Run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
The program writes entry.png into MAKEFUN_OUTPUT_DIR (default /output).
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

INK = (28, 28, 28)
MUTED = (84, 84, 84)
RED = (176, 32, 32)
NAVY = (18, 42, 76)
PAPER = (247, 243, 234)
PANEL = (238, 232, 219)
RULE = (28, 28, 28)
SKY_TOP = (250, 214, 160)
SKY_BOT = (214, 226, 232)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def serif_b(size):
    return font("DejaVuSerif-Bold.ttf", size)


def serif(size):
    return font("DejaVuSerif.ttf", size)


def sans(size):
    return font("DejaVuSans.ttf", size)


def sans_b(size):
    return font("DejaVuSans-Bold.ttf", size)


def serif_i(size):
    path = os.path.join(FONT_DIR, "DejaVuSerif-Italic.ttf")
    if not os.path.exists(path):
        path = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap, returns a list of lines that fit max_w."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, max_w, leading):
    """Draw wrapped text starting at xy; returns the y just below it."""
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def hline(draw, x0, x1, y, width=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- icons

def draw_skyline(draw, box):
    """Lead illustration: a city skyline at dusk with rising smoke."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    # dusk sky: horizontal bands, warm top to pale bottom
    bands = 24
    for i in range(bands):
        t = i / (bands - 1)
        r = int(SKY_TOP[0] + (SKY_BOT[0] - SKY_TOP[0]) * t)
        g = int(SKY_TOP[1] + (SKY_BOT[1] - SKY_TOP[1]) * t)
        b = int(SKY_TOP[2] + (SKY_BOT[2] - SKY_TOP[2]) * t)
        draw.rectangle([x0, y0 + i * h // bands, x1, y0 + (i + 1) * h // bands + 1],
                       fill=(r, g, b))
    # low sun
    cx, cy, r = x0 + int(w * 0.78), y0 + int(h * 0.30), 26
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(232, 122, 52))
    # smoke columns (grey ellipses, rising)
    smoke = [(0.22, 0.46, 30, 46), (0.24, 0.30, 36, 54), (0.27, 0.14, 42, 60),
             (0.55, 0.52, 26, 40), (0.57, 0.38, 32, 48)]
    for fx, fy, rx, ry in smoke:
        draw.ellipse([x0 + int(w * fx) - rx, y0 + int(h * fy) - ry,
                      x0 + int(w * fx) + rx, y0 + int(h * fy) + ry],
                     fill=(150, 148, 146))
    # buildings, dark silhouettes with a few lit windows
    base = y1
    towers = [(0.00, 0.52, 0.16), (0.14, 0.38, 0.13), (0.25, 0.58, 0.15),
              (0.38, 0.44, 0.12), (0.48, 0.34, 0.14), (0.60, 0.50, 0.13),
              (0.71, 0.40, 0.15), (0.84, 0.56, 0.16)]
    for fx, fh, fw in towers:
        bx0 = x0 + int(w * fx)
        bx1 = x0 + int(w * (fx + fw))
        by0 = y0 + int(h * (1 - fh))
        draw.rectangle([bx0, by0, bx1, base], fill=(44, 52, 66))
        # lit windows, fixed positions
        for wx in range(bx0 + 8, bx1 - 8, 18):
            for wy in range(by0 + 12, base - 12, 22):
                if (wx * 7 + wy * 13) % 5 == 0:
                    draw.rectangle([wx, wy, wx + 6, wy + 8], fill=(240, 196, 90))
    draw.rectangle([x0, y0, x1, y1], outline=(28, 28, 28), width=2)


def draw_mountains(draw, box):
    """Pakistan: mountains above a mining valley."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle([x0, y0, x1, y1], fill=(222, 232, 238))
    draw.ellipse([x0 + w - 34, y0 + 12, x0 + w - 10, y0 + 36], fill=(240, 196, 90))
    draw.polygon([(x0 + 6, y1 - 8), (x0 + int(w * 0.38), y0 + 22),
                  (x0 + int(w * 0.66), y1 - 8)], fill=(96, 110, 128))
    draw.polygon([(x0 + int(w * 0.30), y0 + 44), (x0 + int(w * 0.38), y0 + 22),
                  (x0 + int(w * 0.46), y0 + 44)], fill=(247, 247, 247))
    draw.polygon([(x0 + int(w * 0.52), y1 - 8), (x0 + int(w * 0.82), y0 + 34),
                  (x1 - 6, y1 - 8)], fill=(70, 84, 102))
    draw.polygon([(x0 + int(w * 0.75), y0 + 54), (x0 + int(w * 0.82), y0 + 34),
                  (x0 + int(w * 0.89), y0 + 54)], fill=(247, 247, 247))
    draw.rectangle([x0, y1 - 16, x1, y1], fill=(120, 96, 70))
    draw.rectangle([x0, y0, x1, y1], outline=(28, 28, 28), width=2)


def draw_dam(draw, box):
    """Ukraine: a dam wall, river waves, and a blast starburst."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle([x0, y0, x1, y1], fill=(214, 230, 240))
    # river waves
    for i, wy in enumerate([0.62, 0.74, 0.86]):
        yy = y0 + int(h * wy)
        for xx in range(x0 + 4, x1 - 4, 26):
            draw.arc([xx, yy, xx + 24, yy + 14], 180, 360,
                     fill=(40, 90, 140), width=3)
    # dam wall
    draw.rectangle([x0 + 12, y0 + 18, x0 + int(w * 0.42), y1 - 26],
                   fill=(120, 122, 126))
    for wy in range(y0 + 30, y1 - 30, 16):
        draw.line([(x0 + 12, wy), (x0 + int(w * 0.42), wy)], fill=(96, 98, 102), width=2)
    # blast starburst
    cx, cy = x0 + int(w * 0.72), y0 + int(h * 0.32)
    pts = []
    import math
    for i in range(16):
        ang = math.pi * i / 8
        r = 34 if i % 2 == 0 else 16
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(pts, fill=(232, 122, 52))
    draw.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(240, 196, 90))
    draw.rectangle([x0, y0, x1, y1], outline=(28, 28, 28), width=2)


def draw_scales(draw, box):
    """United States: scales of justice."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx = x0 + w // 2
    draw.rectangle([x0, y0, x1, y1], fill=(238, 232, 219))
    draw.rectangle([cx - 4, y0 + 14, cx + 4, y1 - 18], fill=(28, 28, 28))
    draw.line([(x0 + 14, y0 + 26), (x1 - 14, y0 + 26)], fill=(28, 28, 28), width=4)
    draw.ellipse([cx - 7, y0 + 8, cx + 7, y0 + 22], fill=(176, 32, 32))
    for side in (-1, 1):
        px = cx + side * int(w * 0.28)
        draw.line([(cx, y0 + 26), (px, y0 + 52)], fill=(28, 28, 28), width=2)
        draw.polygon([(px - 20, y0 + 52), (px + 20, y0 + 52), (px, y0 + 76)],
                     outline=(28, 28, 28), width=2)
        draw.line([(px - 20, y0 + 52), (px + 20, y0 + 52)], fill=(28, 28, 28), width=2)
    draw.rectangle([cx - 22, y1 - 18, cx + 22, y1 - 10], fill=(28, 28, 28))
    draw.rectangle([x0, y0, x1, y1], outline=(28, 28, 28), width=2)


def draw_tunnel(draw, box):
    """China: a highway tunnel with fire."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle([x0, y0, x1, y1], fill=(226, 226, 226))
    # tunnel mouth
    draw.pieslice([x0 + 10, y0 + 14, x1 - 10, y1 - 6], 180, 360, fill=(52, 52, 52))
    draw.rectangle([x0 + 10, y0 + int(h * 0.55), x1 - 10, y1 - 6], fill=(52, 52, 52))
    # road
    draw.polygon([(x0 + 10, y1 - 6), (x1 - 10, y1 - 6),
                  (x0 + int(w * 0.62), y0 + int(h * 0.62)),
                  (x0 + int(w * 0.38), y0 + int(h * 0.62))], fill=(96, 96, 96))
    draw.line([(x0 + w // 2, y1 - 6), (x0 + w // 2, y0 + int(h * 0.62))],
              fill=(240, 196, 90), width=3)
    # flame
    cx, cy = x0 + w // 2, y0 + int(h * 0.52)
    flame = [(cx - 20, cy + 22), (cx - 26, cy + 2), (cx - 12, cy - 12),
             (cx - 4, cy - 30), (cx + 6, cy - 12), (cx + 18, cy - 22),
             (cx + 24, cy + 2), (cx + 18, cy + 22)]
    draw.polygon(flame, fill=(232, 122, 52))
    draw.ellipse([cx - 10, cy - 2, cx + 10, cy + 20], fill=(240, 196, 90))
    draw.rectangle([x0, y0, x1, y1], outline=(28, 28, 28), width=2)


def draw_ballot(draw, box):
    """The Gambia: a ballot box with a cast vote."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle([x0, y0, x1, y1], fill=(222, 232, 238))
    # paper slip going in
    draw.polygon([(x0 + int(w * 0.34), y0 + 12), (x0 + int(w * 0.58), y0 + 12),
                  (x0 + int(w * 0.52), y0 + 40), (x0 + int(w * 0.28), y0 + 40)],
                 fill=(247, 247, 247), outline=(28, 28, 28))
    draw.line([(x0 + int(w * 0.36), y0 + 22), (x0 + int(w * 0.50), y0 + 22)],
              fill=(176, 32, 32), width=3)
    draw.line([(x0 + int(w * 0.38), y0 + 30), (x0 + int(w * 0.44), y0 + 36),
               (x0 + int(w * 0.54), y0 + 18)], fill=(34, 120, 60), width=4)
    # box
    draw.rectangle([x0 + 14, y0 + int(h * 0.45), x1 - 14, y1 - 8],
                   fill=(40, 90, 140))
    draw.rectangle([x0 + 14, y0 + int(h * 0.45), x1 - 14, y0 + int(h * 0.57)],
                   fill=(24, 64, 110))
    draw.text((x0 + 24, y0 + int(h * 0.62)), "VOTE", font=sans_b(18), fill=(255, 255, 255))
    draw.rectangle([x0, y0, x1, y1], outline=(28, 28, 28), width=2)


# ---------------------------------------------------------------- page

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36  # side margin

    # ---- masthead
    title = "THE WORLD TODAY"
    tf = serif_b(74)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 26), title, font=tf, fill=INK)
    hline(d, mx, W - mx, 116, width=4)
    hline(d, mx, W - mx, 122, width=1)
    d.text((mx, 132), "ONE DAY  •  ONE PAGE", font=sans_b(17), fill=MUTED)
    date = "SUNDAY, 6 DECEMBER 2026"
    df = sans_b(26)
    d.text(((W - d.textlength(date, font=df)) / 2, 128), date, font=df, fill=RED)
    d.text((W - mx - d.textlength("WORLD NEWS", font=sans_b(17)), 132),
           "WORLD NEWS", font=sans_b(17), fill=MUTED)
    hline(d, mx, W - mx, 168, width=2)

    # ---- lead story: Gaza
    y = 186
    d.text((mx, y), "MIDDLE EAST  —  LEAD STORY", font=sans_b(17), fill=RED)
    y += 30
    lead_head = "Israel says it killed Hamas military chief in Gaza"
    y = text_block(d, (mx, y), lead_head, serif_b(40), INK, 600, 46)
    y += 6
    lead_sum = ("Israel's military said on Sunday it had killed Nafez Sabih, "
                "head of Hamas's armed wing, in an overnight airstrike on "
                "Gaza City — the fifth commander to lead the group since "
                "the war began in October 2023.")
    y = text_block(d, (mx, y), lead_sum, sans(18), MUTED, 600, 24)
    y += 4
    d.text((mx, y), "— Reuters", font=serif_i(15), fill=MUTED)
    # illustration, right of the lead text
    draw_skyline(d, (668, 186, 988, 408))
    d.text((668, 414), "Gaza City: smoke rises after the overnight strike.",
           font=serif_i(14), fill=MUTED)
    hline(d, mx, W - mx, 442, width=2)

    # ---- 2x2 grid: Pakistan, Ukraine, US, China
    stories = [
        ("PAKISTAN", "Eight hostages killed in attack on Reko Diq mine",
         "Militants stormed the Reko Diq mining camp in Balochistan. "
         "Eight hostages died, including three foreign workers. — Xinhua",
         draw_mountains),
        ("UKRAINE", "Twelve killed in Russian strikes on Kyiv and dam",
         "Missiles hit Kyiv and the Kaniv dam. The CIA says Putin is "
         "unlikely to seek peace before spring. — Reuters", draw_dam),
        ("UNITED STATES", "Army executes Fort Hood gunman by firing squad",
         "Nidal Hasan was put to death in Texas — the first US military "
         "execution in 65 years. — AP", draw_scales),
        ("CHINA", "Tunnel fire kills 26 in Fujian province",
         "A truck caught fire in the Jikeng Tunnel in Fujian. Most of "
         "the dead were bus passengers. — CCTV", draw_tunnel),
    ]
    gx0, gx1 = mx, W - mx
    col_w = (gx1 - gx0 - 24) // 2
    row_y = [458, 628]
    row_h = 156
    for i, (kicker, head, summ, icon) in enumerate(stories):
        cx = gx0 + (i % 2) * (col_w + 24)
        cy = row_y[i // 2]
        d.text((cx, cy), kicker, font=sans_b(15), fill=RED)
        icon(d, (cx, cy + 24, cx + 104, cy + 24 + 104))
        tx = cx + 118
        text_block(d, (tx, cy + 24), head, serif_b(21), INK, col_w - 118, 25)
        # summary sits under the icon row, full cell width
        text_block(d, (cx, cy + 24 + 104 + 4), summ, sans(14), MUTED, col_w, 18)
        if i % 2 == 0:
            d.line([(cx + col_w + 12, cy), (cx + col_w + 12, cy + row_h)],
                   fill=(200, 192, 176), width=1)
    hline(d, mx, W - mx, 800, width=1, fill=(200, 192, 176))

    # ---- Gambia strip
    y = 814
    d.text((mx, y), "AFRICA", font=sans_b(15), fill=RED)
    draw_ballot(d, (mx, y + 22, mx + 96, y + 22 + 72))
    tx = mx + 110
    text_block(d, (tx, y + 22),
               "Barrow leads The Gambia's presidential count",
               serif_b(22), INK, W - mx - tx, 26)
    text_block(d, (tx, y + 52),
               "President Adama Barrow, seeking a third term, held about 49% "
               "of the vote with roughly a fifth of results counted.",
               sans(15), MUTED, W - mx - tx, 19)
    hline(d, mx, W - mx, 906, width=2)

    # ---- in brief
    y = 916
    d.text((mx, y), "IN BRIEF", font=sans_b(15), fill=RED)
    briefs = [
        "SCIENCE — ESA's Gaia mission releases a map of 2 billion stars.",
        "AUSTRALIA — Under-16 social media ban hits 1.5 million accounts.",
        "SPORT — Isack Hadjar takes his first F1 pole in Abu Dhabi.",
    ]
    y += 22
    for b in briefs:
        d.text((mx + 14, y), "•", font=sans_b(14), fill=RED)
        d.text((mx + 32, y), b, font=sans(14), fill=INK)
        y += 19

    # ---- footer
    hline(d, mx, W - mx, 994, width=1)
    foot = ("Sources: Reuters  •  Xinhua  •  AP  •  CCTV  •  The New York Times  —  "
            "All events of Sunday 6 December 2026")
    ff = sans(12)
    d.text(((W - d.textlength(foot, font=ff)) / 2, 1002), foot, font=ff, fill=MUTED)

    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = build()
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG")
    print("wrote %s (%dx%d)" % (path, img.width, img.height))


if __name__ == "__main__":
    main()
