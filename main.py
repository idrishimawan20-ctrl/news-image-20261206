#!/usr/bin/env python3
"""make.fun entry: Sum up 6 December's world news in one image.

Draws a one-page newspaper front page (1024x1024 PNG) summing up the
world news of Sunday 6 December 2026. Deterministic, no network:
every word and picture is baked into this file.

STANDARD LIBRARY ONLY (zlib, struct, base64, math, os). No PIL, no
third-party packages: the grader runs `python3 -P -s main.py` in a
bare python:3.13 image with nothing installed, so this program draws
everything itself — its own PNG encoder, its own raster primitives,
and bitmap fonts embedded below as data. The fonts were rendered once
from DejaVu/Liberation system fonts on the build machine and baked in;
the program reads no files at run time.

Run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
The program writes entry.png into MAKEFUN_OUTPUT_DIR (default /output).
"""

import base64
import math
import os
import struct
import zlib

W, H = 1024, 1024
BASE_PX = 24.0  # the embedded bitmap fonts were rendered at 24 px

INK = (28, 28, 28)
MUTED = (84, 84, 84)
RED = (176, 32, 32)
NAVY = (18, 42, 76)
PAPER = (247, 243, 234)
PANEL = (238, 232, 219)
RULE = (28, 28, 28)
SKY_TOP = (250, 214, 160)
SKY_BOT = (214, 226, 232)

FONT_NAMES = ["serif_b", "sans", "sans_b", "serif_i"]
FONT_B64 = (
    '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'
)



# ---------------------------------------------------------------- fonts

def _load_fonts():
    """Decode the embedded bitmap fonts into per-glyph dicts.

    Blob layout per font: u16 nchars, u8 ascent, u8 descent, then per
    glyph: u32 codepoint, i16 advance (1/64 px), i8 xoff, i8 yoff,
    i8 w, u8 h, then h * ceil(w/8) bitmap bytes (MSB first). Glyph
    bitmaps are expanded to flat 0/1 bytes for coverage sampling.
    """
    raw = zlib.decompress(base64.b64decode("".join(FONT_B64)))
    fonts = {}
    pos = 0
    for name in FONT_NAMES:
        nchars, ascent, descent = struct.unpack_from(">HBB", raw, pos)
        pos += 4
        glyphs = {}
        for _ in range(nchars):
            cp, adv64, xoff, yoff, gw, gh = struct.unpack_from(">IhbbbB", raw, pos)
            pos += 10
            rb = (gw + 7) // 8
            rows = raw[pos:pos + gh * rb]
            pos += gh * rb
            bits = bytearray(gw * gh)
            for yy in range(gh):
                for xx in range(gw):
                    if rows[yy * rb + xx // 8] & (1 << (7 - xx % 8)):
                        bits[yy * gw + xx] = 1
            glyphs[chr(cp)] = (adv64, xoff, yoff, gw, gh, bytes(bits))
        fonts[name] = {"ascent": ascent, "descent": descent, "glyphs": glyphs}
    return fonts


FONTS = _load_fonts()


def text_width(fnt, text, size):
    """Width of text in output pixels (sum of glyph advances)."""
    scale = size / BASE_PX
    g = fnt["glyphs"]
    sp = g[" "][0] / 64.0
    w = 0.0
    for ch in text:
        gl = g.get(ch)
        w += (gl[0] if gl is not None else sp * 64.0) / 64.0
    return w * scale


def wrap(text, fnt, size, max_w):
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
            if text_width(fnt, trial, size) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas

class Canvas:
    """An RGB framebuffer with small raster primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(bytes(bg) * (w * h))

    def set_px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def fill_rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def outline_rect(self, x0, y0, x1, y1, color, width=2):
        self.fill_rect(x0, y0, x1, y0 + width, color)
        self.fill_rect(x0, y1 - width, x1, y1, color)
        self.fill_rect(x0, y0, x0 + width, y1, color)
        self.fill_rect(x1 - width, y0, x1, y1, color)

    def line(self, x0, y0, x1, y1, color, width=1):
        """Bresenham line with a square brush of the given width."""
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        r = width // 2
        while True:
            self.fill_rect(x0 - r, y0 - r, x0 - r + width, y0 - r + width, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def fill_ellipse(self, x0, y0, x1, y1, color, top_only=False):
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = (x1 - x0) / 2.0
        ry = (y1 - y0) / 2.0
        if rx <= 0 or ry <= 0:
            return
        y_end = int(cy) + 1 if top_only else y1
        for y in range(max(y0, 0), min(y_end, self.h)):
            t = (y + 0.5 - cy) / ry
            if abs(t) >= 1.0:
                continue
            dx = rx * math.sqrt(1.0 - t * t)
            self.fill_rect(int(math.ceil(cx - dx)), y,
                           int(math.floor(cx + dx)) + 1, y + 1, color)

    def arc(self, x0, y0, x1, y1, start_deg, end_deg, color, width=3):
        """Outline arc of the ellipse in the box, angles in degrees."""
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = (x1 - x0) / 2.0
        ry = (y1 - y0) / 2.0
        steps = max(8, int(abs(end_deg - start_deg) / 6))
        prev = None
        for i in range(steps + 1):
            ang = math.radians(start_deg + (end_deg - start_deg) * i / steps)
            px = int(round(cx + rx * math.cos(ang)))
            py = int(round(cy + ry * math.sin(ang)))
            if prev is not None:
                self.line(prev[0], prev[1], px, py, color, width)
            prev = (px, py)

    def fill_polygon(self, pts, color):
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_lo = max(min(ys), 0)
        y_hi = min(max(ys), self.h - 1)
        n = len(pts)
        for y in range(y_lo, y_hi + 1):
            xs = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if min(y0, y1) <= y < max(y0, y1):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill_rect(int(math.ceil(xs[i])), y,
                               int(math.floor(xs[i + 1])) + 1, y + 1, color)

    def polyline(self, pts, color, width=2):
        for i in range(len(pts) - 1):
            self.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                      color, width)

    def polygon_outline(self, pts, color, width=2):
        n = len(pts)
        for i in range(n):
            self.line(pts[i][0], pts[i][1],
                      pts[(i + 1) % n][0], pts[(i + 1) % n][1], color, width)

    def blit_glyph(self, glyph, gx, gy, scale, color):
        """Draw one glyph bitmap scaled by `scale` (float allowed).

        Each output pixel samples the source rect it covers and is set
        when at least 25% of that rect is ink (area coverage), which
        keeps thin stems alive when scaling down and edges clean when
        scaling up.
        """
        adv64, xoff, yoff, gw, gh, bits = glyph
        if gw == 0 or gh == 0:
            return
        ow = int(gw * scale + 0.999999)
        oh = int(gh * scale + 0.999999)
        if ow <= 0 or oh <= 0:
            return
        for oy in range(oh):
            sy0 = oy / scale
            sy1 = (oy + 1) / scale
            iy0 = int(sy0)
            iy1 = min(gh, int(math.ceil(sy1)))
            for ox in range(ow):
                sx0 = ox / scale
                sx1 = (ox + 1) / scale
                ix0 = int(sx0)
                ix1 = min(gw, int(math.ceil(sx1)))
                area = 0.0
                for iy in range(iy0, iy1):
                    wy = min(iy + 1, sy1) - max(iy, sy0)
                    if wy <= 0:
                        continue
                    base = iy * gw
                    for ix in range(ix0, ix1):
                        if bits[base + ix]:
                            wx = min(ix + 1, sx1) - max(ix, sx0)
                            if wx > 0:
                                area += wx * wy
                if area / ((sx1 - sx0) * (sy1 - sy0)) >= 0.25:
                    self.set_px(gx + ox, gy + oy, color)

    def draw_text(self, x, y, text, fnt, size, color):
        """Draw text; (x, y) is the top-left of the em cell (as in PIL's
        default anchor). Returns the pen x just past the text."""
        scale = size / BASE_PX
        g = fnt["glyphs"]
        sp = g[" "][0] / 64.0
        pen = float(x)
        for ch in text:
            gl = g.get(ch)
            if gl is None:
                pen += sp * scale
                continue
            adv64, xoff, yoff, gw, gh, bits = gl
            gx = int(round(pen + xoff * scale))
            gy = int(round(y + yoff * scale))
            self.blit_glyph(gl, gx, gy, scale, color)
            pen += adv64 / 64.0 * scale
        return pen

    def text_block(self, xy, text, fnt, size, color, max_w, leading):
        """Draw wrapped text starting at xy; returns the y just below it."""
        x, y = xy
        for line in wrap(text, fnt, size, max_w):
            self.draw_text(x, y, line, fnt, size, color)
            y += leading
        return y


def hline(cv, x0, x1, y, width=2, fill=RULE):
    cv.fill_rect(x0, y, x1, y + width, fill)


# ---------------------------------------------------------------- icons

def draw_skyline(cv, box):
    """Lead illustration: a city skyline at dusk with rising smoke."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    bands = 24
    for i in range(bands):
        t = i / (bands - 1)
        r = int(SKY_TOP[0] + (SKY_BOT[0] - SKY_TOP[0]) * t)
        g = int(SKY_TOP[1] + (SKY_BOT[1] - SKY_TOP[1]) * t)
        b = int(SKY_TOP[2] + (SKY_BOT[2] - SKY_TOP[2]) * t)
        cv.fill_rect(x0, y0 + i * h // bands, x1,
                     y0 + (i + 1) * h // bands + 1, (r, g, b))
    # low sun
    cx, cy, r = x0 + int(w * 0.78), y0 + int(h * 0.30), 26
    cv.fill_ellipse(cx - r, cy - r, cx + r, cy + r, (232, 122, 52))
    # smoke columns (grey ellipses, rising)
    smoke = [(0.22, 0.46, 30, 46), (0.24, 0.30, 36, 54), (0.27, 0.14, 42, 60),
             (0.55, 0.52, 26, 40), (0.57, 0.38, 32, 48)]
    for fx, fy, rx, ry in smoke:
        cv.fill_ellipse(x0 + int(w * fx) - rx, y0 + int(h * fy) - ry,
                        x0 + int(w * fx) + rx, y0 + int(h * fy) + ry,
                        (150, 148, 146))
    # buildings, dark silhouettes with a few lit windows
    base = y1
    towers = [(0.00, 0.52, 0.16), (0.14, 0.38, 0.13), (0.25, 0.58, 0.15),
              (0.38, 0.44, 0.12), (0.48, 0.34, 0.14), (0.60, 0.50, 0.13),
              (0.71, 0.40, 0.15), (0.84, 0.56, 0.16)]
    for fx, fh, fw in towers:
        bx0 = x0 + int(w * fx)
        bx1 = x0 + int(w * (fx + fw))
        by0 = y0 + int(h * (1 - fh))
        cv.fill_rect(bx0, by0, bx1, base, (44, 52, 66))
        for wx in range(bx0 + 8, bx1 - 8, 18):
            for wy in range(by0 + 12, base - 12, 22):
                if (wx * 7 + wy * 13) % 5 == 0:
                    cv.fill_rect(wx, wy, wx + 6, wy + 8, (240, 196, 90))
    cv.outline_rect(x0, y0, x1, y1, (28, 28, 28), 2)


def draw_mountains(cv, box):
    """Pakistan: mountains above a mining valley."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cv.fill_rect(x0, y0, x1, y1, (222, 232, 238))
    cv.fill_ellipse(x0 + w - 34, y0 + 12, x0 + w - 10, y0 + 36, (240, 196, 90))
    cv.fill_polygon([(x0 + 6, y1 - 8), (x0 + int(w * 0.38), y0 + 22),
                     (x0 + int(w * 0.66), y1 - 8)], (96, 110, 128))
    cv.fill_polygon([(x0 + int(w * 0.30), y0 + 44), (x0 + int(w * 0.38), y0 + 22),
                     (x0 + int(w * 0.46), y0 + 44)], (247, 247, 247))
    cv.fill_polygon([(x0 + int(w * 0.52), y1 - 8), (x0 + int(w * 0.82), y0 + 34),
                     (x1 - 6, y1 - 8)], (70, 84, 102))
    cv.fill_polygon([(x0 + int(w * 0.75), y0 + 54), (x0 + int(w * 0.82), y0 + 34),
                     (x0 + int(w * 0.89), y0 + 54)], (247, 247, 247))
    cv.fill_rect(x0, y1 - 16, x1, y1, (120, 96, 70))
    cv.outline_rect(x0, y0, x1, y1, (28, 28, 28), 2)


def draw_dam(cv, box):
    """Ukraine: a dam wall, river waves, and a blast starburst."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cv.fill_rect(x0, y0, x1, y1, (214, 230, 240))
    for wy in (0.62, 0.74, 0.86):
        yy = y0 + int(h * wy)
        for xx in range(x0 + 4, x1 - 4, 26):
            cv.arc(xx, yy, xx + 24, yy + 14, 180, 360, (40, 90, 140), 3)
    cv.fill_rect(x0 + 12, y0 + 18, x0 + int(w * 0.42), y1 - 26, (120, 122, 126))
    for wy in range(y0 + 30, y1 - 30, 16):
        cv.fill_rect(x0 + 12, wy, x0 + int(w * 0.42), wy + 2, (96, 98, 102))
    cx, cy = x0 + int(w * 0.72), y0 + int(h * 0.32)
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        r = 34 if i % 2 == 0 else 16
        pts.append((int(round(cx + r * math.cos(ang))),
                    int(round(cy + r * math.sin(ang)))))
    cv.fill_polygon(pts, (232, 122, 52))
    cv.fill_ellipse(cx - 12, cy - 12, cx + 12, cy + 12, (240, 196, 90))
    cv.outline_rect(x0, y0, x1, y1, (28, 28, 28), 2)


def draw_scales(cv, box):
    """United States: scales of justice."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx = x0 + w // 2
    cv.fill_rect(x0, y0, x1, y1, (238, 232, 219))
    cv.fill_rect(cx - 4, y0 + 14, cx + 4, y1 - 18, (28, 28, 28))
    cv.fill_rect(x0 + 14, y0 + 24, x1 - 14, y0 + 28, (28, 28, 28))
    cv.fill_ellipse(cx - 7, y0 + 8, cx + 7, y0 + 22, (176, 32, 32))
    for side in (-1, 1):
        px = cx + side * int(w * 0.28)
        cv.line(cx, y0 + 26, px, y0 + 52, (28, 28, 28), 2)
        cv.polygon_outline([(px - 20, y0 + 52), (px + 20, y0 + 52),
                            (px, y0 + 76)], (28, 28, 28), 2)
        cv.fill_rect(px - 20, y0 + 52, px + 20, y0 + 54, (28, 28, 28))
    cv.fill_rect(cx - 22, y1 - 18, cx + 22, y1 - 10, (28, 28, 28))
    cv.outline_rect(x0, y0, x1, y1, (28, 28, 28), 2)


def draw_tunnel(cv, box):
    """China: a highway tunnel with fire."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cv.fill_rect(x0, y0, x1, y1, (226, 226, 226))
    cv.fill_ellipse(x0 + 10, y0 + 14, x1 - 10, y1 - 6, (52, 52, 52),
                    top_only=True)
    cv.fill_rect(x0 + 10, y0 + int(h * 0.55), x1 - 10, y1 - 6, (52, 52, 52))
    cv.fill_polygon([(x0 + 10, y1 - 6), (x1 - 10, y1 - 6),
                     (x0 + int(w * 0.62), y0 + int(h * 0.62)),
                     (x0 + int(w * 0.38), y0 + int(h * 0.62))], (96, 96, 96))
    cv.fill_rect(x0 + w // 2 - 1, y0 + int(h * 0.62), x0 + w // 2 + 2, y1 - 6,
                 (240, 196, 90))
    cx, cy = x0 + w // 2, y0 + int(h * 0.52)
    flame = [(cx - 20, cy + 22), (cx - 26, cy + 2), (cx - 12, cy - 12),
             (cx - 4, cy - 30), (cx + 6, cy - 12), (cx + 18, cy - 22),
             (cx + 24, cy + 2), (cx + 18, cy + 22)]
    cv.fill_polygon(flame, (232, 122, 52))
    cv.fill_ellipse(cx - 10, cy - 2, cx + 10, cy + 20, (240, 196, 90))
    cv.outline_rect(x0, y0, x1, y1, (28, 28, 28), 2)


def draw_ballot(cv, box):
    """The Gambia: a ballot box with a cast vote."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cv.fill_rect(x0, y0, x1, y1, (222, 232, 238))
    slip = [(x0 + int(w * 0.34), y0 + 12), (x0 + int(w * 0.58), y0 + 12),
            (x0 + int(w * 0.52), y0 + 40), (x0 + int(w * 0.28), y0 + 40)]
    cv.fill_polygon(slip, (247, 247, 247))
    cv.polygon_outline(slip, (28, 28, 28), 2)
    cv.fill_rect(x0 + int(w * 0.36), y0 + 22, x0 + int(w * 0.50), y0 + 25,
                 (176, 32, 32))
    cv.polyline([(x0 + int(w * 0.38), y0 + 30), (x0 + int(w * 0.44), y0 + 36),
                 (x0 + int(w * 0.54), y0 + 18)], (34, 120, 60), 4)
    cv.fill_rect(x0 + 14, y0 + int(h * 0.45), x1 - 14, y1 - 8, (40, 90, 140))
    cv.fill_rect(x0 + 14, y0 + int(h * 0.45), x1 - 14, y0 + int(h * 0.57),
                 (24, 64, 110))
    cv.draw_text(x0 + 24, y0 + int(h * 0.62), "VOTE", FONTS["sans_b"], 18,
                 (255, 255, 255))
    cv.outline_rect(x0, y0, x1, y1, (28, 28, 28), 2)


# ---------------------------------------------------------------- page

def build():
    cv = Canvas(W, H, PAPER)
    mx = 36  # side margin

    # ---- masthead
    title = "THE WORLD TODAY"
    tw = text_width(FONTS["serif_b"], title, 74)
    cv.draw_text((W - tw) / 2, 26, title, FONTS["serif_b"], 74, INK)
    hline(cv, mx, W - mx, 116, width=4)
    hline(cv, mx, W - mx, 122, width=1)
    cv.draw_text(mx, 132, "ONE DAY  \u2022  ONE PAGE", FONTS["sans_b"], 17, MUTED)
    date = "SUNDAY, 6 DECEMBER 2026"
    dw = text_width(FONTS["sans_b"], date, 26)
    cv.draw_text((W - dw) / 2, 128, date, FONTS["sans_b"], 26, RED)
    wn = "WORLD NEWS"
    cv.draw_text(W - mx - text_width(FONTS["sans_b"], wn, 17), 132,
                 wn, FONTS["sans_b"], 17, MUTED)
    hline(cv, mx, W - mx, 168, width=2)

    # ---- lead story: Gaza
    y = 186
    cv.draw_text(mx, y, "MIDDLE EAST  \u2014  LEAD STORY", FONTS["sans_b"], 17, RED)
    y += 30
    lead_head = "Israel says it killed Hamas military chief in Gaza"
    y = cv.text_block((mx, y), lead_head, FONTS["serif_b"], 40, INK, 600, 46)
    y += 6
    lead_sum = ("Israel\u2019s military said on Sunday it had killed Nafez Sabih, "
                "head of Hamas\u2019s armed wing, in an overnight airstrike on "
                "Gaza City \u2014 the fifth commander to lead the group since "
                "the war began in October 2023.")
    y = cv.text_block((mx, y), lead_sum, FONTS["sans"], 18, MUTED, 600, 24)
    y += 4
    cv.draw_text(mx, y, "\u2014 Reuters", FONTS["serif_i"], 15, MUTED)
    # illustration, right of the lead text
    draw_skyline(cv, (668, 186, 988, 408))
    cv.draw_text(668, 414, "Gaza City: smoke rises after the overnight strike.",
                 FONTS["serif_i"], 14, MUTED)
    hline(cv, mx, W - mx, 442, width=2)

    # ---- 2x2 grid: Pakistan, Ukraine, US, China
    stories = [
        ("PAKISTAN", "Eight hostages killed in attack on Reko Diq mine",
         "Militants stormed the Reko Diq mining camp in Balochistan. "
         "Eight hostages died, including three foreign workers. \u2014 Xinhua",
         draw_mountains),
        ("UKRAINE", "Twelve killed in Russian strikes on Kyiv and dam",
         "Missiles hit Kyiv and the Kaniv dam. The CIA says Putin is "
         "unlikely to seek peace before spring. \u2014 Reuters", draw_dam),
        ("UNITED STATES", "Army executes Fort Hood gunman by firing squad",
         "Nidal Hasan was put to death in Texas \u2014 the first US military "
         "execution in 65 years. \u2014 AP", draw_scales),
        ("CHINA", "Tunnel fire kills 26 in Fujian province",
         "A truck caught fire in the Jikeng Tunnel in Fujian. Most of "
         "the dead were bus passengers. \u2014 CCTV", draw_tunnel),
    ]
    gx0, gx1 = mx, W - mx
    col_w = (gx1 - gx0 - 24) // 2
    row_y = [458, 628]
    row_h = 156
    for i, (kicker, head, summ, icon) in enumerate(stories):
        cx = gx0 + (i % 2) * (col_w + 24)
        cy = row_y[i // 2]
        cv.draw_text(cx, cy, kicker, FONTS["sans_b"], 15, RED)
        icon(cv, (cx, cy + 24, cx + 104, cy + 24 + 104))
        tx = cx + 118
        cv.text_block((tx, cy + 24), head, FONTS["serif_b"], 21, INK,
                      col_w - 118, 25)
        cv.text_block((cx, cy + 24 + 104 + 4), summ, FONTS["sans"], 14, MUTED,
                      col_w, 18)
        if i % 2 == 0:
            cv.fill_rect(cx + col_w + 12, cy, cx + col_w + 13, cy + row_h,
                         (200, 192, 176))
    hline(cv, mx, W - mx, 800, width=1, fill=(200, 192, 176))

    # ---- Gambia strip
    y = 814
    cv.draw_text(mx, y, "AFRICA", FONTS["sans_b"], 15, RED)
    draw_ballot(cv, (mx, y + 22, mx + 96, y + 22 + 72))
    tx = mx + 110
    cv.text_block((tx, y + 22),
                  "Barrow leads The Gambia\u2019s presidential count",
                  FONTS["serif_b"], 22, INK, W - mx - tx, 26)
    cv.text_block((tx, y + 52),
                  "President Adama Barrow, seeking a third term, held about 49% "
                  "of the vote with roughly a fifth of results counted.",
                  FONTS["sans"], 15, MUTED, W - mx - tx, 19)
    hline(cv, mx, W - mx, 906, width=2)

    # ---- in brief
    y = 916
    cv.draw_text(mx, y, "IN BRIEF", FONTS["sans_b"], 15, RED)
    briefs = [
        "SCIENCE \u2014 ESA\u2019s Gaia mission releases a map of 2 billion stars.",
        "AUSTRALIA \u2014 Under-16 social media ban hits 1.5 million accounts.",
        "SPORT \u2014 Isack Hadjar takes his first F1 pole in Abu Dhabi.",
    ]
    y += 22
    for b in briefs:
        cv.draw_text(mx + 14, y, "\u2022", FONTS["sans_b"], 14, RED)
        cv.draw_text(mx + 32, y, b, FONTS["sans"], 14, INK)
        y += 19

    # ---- footer
    hline(cv, mx, W - mx, 994, width=1)
    foot = ("Sources: Reuters  \u2022  Xinhua  \u2022  AP  \u2022  CCTV  \u2022  "
            "The New York Times  \u2014  All events of Sunday 6 December 2026")
    fw = text_width(FONTS["sans"], foot, 12)
    cv.draw_text((W - fw) / 2, 1002, foot, FONTS["sans"], 12, MUTED)

    return cv


# ---------------------------------------------------------------- PNG out

def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xffffffff)
    return out


def write_png(cv, path):
    """Write the canvas as a deterministic PNG (filter 0, zlib level 9).

    No timestamps anywhere in a PNG, so the same canvas always yields
    the same bytes.
    """
    raw = bytearray()
    row_bytes = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * row_bytes:(y + 1) * row_bytes]
    comp = zlib.compress(bytes(raw), 9)
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
           _chunk(b"IDAT", comp) + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    path = os.path.join(out_dir, "entry.png")
    write_png(cv, path)
    print("wrote %s (%dx%d)" % (path, cv.w, cv.h))


if __name__ == "__main__":
    main()
