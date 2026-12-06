#!/usr/bin/env python3
"""Today's News in One Image: Monday 7 December 2026.

A pure-stdlib program that draws a newspaper-style front page summing up
the world news of Monday 7 December 2026 and writes it to /output/entry.png.

No network, no external files, no third-party packages: the page is drawn
with a hand-made 5x7 bitmap font and a tiny software rasteriser, and the
PNG is encoded by hand (zlib + struct, both stdlib). Output is fully
deterministic: running the program twice writes byte-identical files.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 pixels, '#' = ink, '.' = empty.
# Hand-drawn for this entry; only the characters the page uses are included.
# ---------------------------------------------------------------------------
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "11110", "10001", "10001", "11110", "10000", "10000"),
    'q': ("00000", "01111", "10001", "10001", "01111", "00001", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "10001", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "00000", "01100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "01100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}

# Colours (R, G, B)
PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (176, 30, 36)
DARKBLUE = (31, 58, 95)
GREY = (110, 108, 100)
SKY = (246, 196, 120)
SKY2 = (232, 150, 90)
MOUNTAIN = (72, 96, 74)
MOUNTAIN2 = (52, 74, 96)
SUN = (224, 122, 48)
JET = (40, 40, 46)
SPACE = (16, 24, 54)
GOLD = (232, 178, 44)
WHITE = (255, 255, 255)


class Canvas:
    """A plain RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, thick=1):
        self.fill_rect(x, y, w, thick, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def disc_ring(self, cx, cy, r0, r1, c):
        for yy in range(cy - r1, cy + r1 + 1):
            for xx in range(cx - r1, cx + r1 + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if r0 * r0 <= d <= r1 * r1:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        """Scanline-fill a polygon given as a list of (x, y) points."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, c)

    # -- text -------------------------------------------------------------
    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def draw_text(self, x, y, s, scale, c, bold=False):
        """Draw text at scale; returns the x just past the last glyph."""
        cx = x
        for ch in s:
            g = FONT.get(ch)
            if g is None:
                cx += 6 * scale
                continue
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == '1':
                        self.fill_rect(cx + col * scale, y + r * scale,
                                       scale, scale, c)
                        if bold:
                            self.fill_rect(cx + col * scale + 1,
                                           y + r * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def wrap(self, s, max_w, scale):
        """Word-wrap a string into lines that fit max_w pixels at scale."""
        words = s.split(' ')
        lines, cur = [], ''
        for wd in words:
            trial = wd if not cur else cur + ' ' + wd
            if self.text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, max_w, scale, c, leading=None, bold=False):
        """Draw a wrapped paragraph; returns y just below the last line."""
        lh = leading if leading is not None else 7 * scale + 4
        for ln in self.wrap(s, max_w, scale):
            self.draw_text(x, y, ln, scale, c, bold=bold)
            y += lh
        return y


def write_png(path, cv):
    """Write the canvas as a deterministic PNG (filter 0, zlib level 9)."""
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        return out

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
           + chunk(b'IDAT', comp) + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------------------
# Small flat illustrations that support each story. Each takes the box
# (x, y, w, h) it may draw in.
# ---------------------------------------------------------------------------

def ill_lead(cv, x, y, w, h):
    """Dawn over the disputed Thai-Cambodian border: temple hill, jet."""
    band = h // 3
    cv.fill_rect(x, y, w, band, SKY)
    cv.fill_rect(x, y + band, w, band, SKY2)
    cv.fill_rect(x, y + 2 * band, w, h - 2 * band, (214, 118, 74))
    cv.circle(x + w - 70, y + 46, 26, SUN)
    cv.poly([(x, y + h), (x + 60, y + h - 95), (x + 150, y + h - 55),
             (x + 230, y + h - 110), (x + 330, y + h - 60),
             (x + w, y + h - 90), (x + w, y + h)], MOUNTAIN2)
    cv.poly([(x, y + h), (x + 90, y + h - 55), (x + 210, y + h - 30),
             (x + 300, y + h - 70), (x + w, y + h - 35), (x + w, y + h)],
            MOUNTAIN)
    # temple on the hill
    tx, ty = x + 150, y + h - 118
    cv.fill_rect(tx, ty, 46, 34, (58, 40, 30))
    cv.poly([(tx - 8, ty), (tx + 23, ty - 26), (tx + 54, ty)], (58, 40, 30))
    cv.fill_rect(tx + 18, ty + 12, 10, 22, (247, 242, 231))
    # jet: nose right, swept wings, tail fin
    jx, jy = x + 60, y + 52
    cv.poly([(jx, jy - 4), (jx + 34, jy - 8), (jx + 108, jy - 2),
             (jx + 118, jy + 2), (jx + 108, jy + 6), (jx + 40, jy + 6),
             (jx + 28, jy + 18), (jx + 16, jy + 6), (jx, jy + 2)], JET)
    cv.poly([(jx + 6, jy - 4), (jx + 14, jy - 20), (jx + 24, jy - 6)], JET)
    cv.line(jx - 2, jy + 2, jx - 70, jy + 14, WHITE)
    cv.line(jx - 2, jy + 6, jx - 70, jy + 18, WHITE)
    # smoke plume over the hills
    cv.circle(x + 300, y + h - 96, 14, (120, 116, 108))
    cv.circle(x + 312, y + h - 112, 18, (140, 136, 128))
    cv.circle(x + 326, y + h - 130, 12, (160, 156, 148))
    # caption bar
    cv.fill_rect(x, y + h - 22, w, 22, INK)
    cv.draw_text(x + 8, y + h - 17, "Thai F-16s over the disputed border. Illustration.", 1, WHITE)


def ill_venezuela(cv, x, y, w, h):
    """Venezuelan flag stripes and a capitol dome."""
    third = h // 3
    cv.fill_rect(x, y, w, third, (252, 203, 0))
    cv.fill_rect(x, y + third, w, third, (0, 47, 108))
    cv.fill_rect(x, y + 2 * third, w, h - 2 * third, (207, 20, 43))
    cv.circle(x + w // 2, y + h - 18, 18, (247, 242, 231))
    cv.fill_rect(x + w // 2 - 18, y + h - 8, 36, 8, (247, 242, 231))
    cv.circle(x + w // 2, y + h - 30, 5, GOLD)
    for i in range(5):
        sx = x + 16 + i * 24
        cv.circle(sx, y + third + third // 2, 4, WHITE)


def ill_europe(cv, x, y, w, h):
    """French and Italian flags beside a ring of EU stars."""
    half = w // 2
    fw = half // 3
    cv.fill_rect(x, y, fw, h, (0, 85, 164))
    cv.fill_rect(x + fw, y, fw, h, WHITE)
    cv.fill_rect(x + 2 * fw, y, half - 2 * fw, h, (239, 65, 53))
    cv.fill_rect(x + half, y, fw, h, (0, 146, 70))
    cv.fill_rect(x + half + fw, y, fw, h, WHITE)
    cv.fill_rect(x + half + 2 * fw, y, w - half - 2 * fw, h, (206, 43, 55))
    cx, cy = x + half, y + h // 2
    cv.circle(cx, cy, 28, DARKBLUE)
    for k in range(12):
        a = math.pi * 2 * k / 12 - math.pi / 2
        cv.circle(int(cx + 20 * math.cos(a)), int(cy + 20 * math.sin(a)),
                  3, GOLD)


def ill_space(cv, x, y, w, h):
    """A satellite above the curve of the Earth."""
    cv.fill_rect(x, y, w, h, SPACE)
    for sx, sy, sr in [(x + 14, y + 12, 2), (x + 60, y + 26, 1),
                       (x + 104, y + 10, 2), (x + 118, y + 40, 1),
                       (x + 30, y + 44, 1), (x + 84, y + 52, 2)]:
        cv.circle(sx, sy, sr, WHITE)
    cv.circle(x + w // 2, y + h + 30, 60, (46, 110, 180))
    cv.circle(x + w // 2 - 34, y + h + 16, 12, (90, 160, 90))
    cv.circle(x + w // 2 + 40, y + h + 20, 9, (90, 160, 90))
    sx, sy = x + w // 2 - 10, y + 22
    cv.fill_rect(sx - 30, sy + 2, 24, 9, GOLD)
    cv.fill_rect(sx + 30, sy + 2, 24, 9, GOLD)
    cv.fill_rect(sx, sy, 20, 13, (200, 200, 210))
    cv.line(sx + 20, sy + 4, sx + 30, sy + 6, INK)
    cv.line(sx, sy + 13, sx - 7, sy + 24, INK)


def ill_chernobyl(cv, x, y, w, h):
    """Cooling towers under a grey sky, with a warning triangle."""
    cv.fill_rect(x, y, w, h, (196, 192, 180))
    cv.circle(x + 20, y + 20, 12, (232, 178, 44))
    for tx in (x + 12, x + 68):
        cv.poly([(tx, y + h), (tx + 10, y + 40), (tx + 40, y + 40),
                 (tx + 50, y + h)], (150, 146, 136))
        cv.fill_rect(tx + 7, y + 36, 36, 7, (120, 116, 108))
    cx, cy = x + w - 26, y + 22
    cv.poly([(cx, cy - 16), (cx - 18, cy + 12), (cx + 18, cy + 12)], GOLD)
    cv.poly([(cx, cy - 11), (cx - 12, cy + 8), (cx + 12, cy + 8)], INK)
    cv.circle(cx, cy + 1, 4, GOLD)
    cv.fill_rect(cx - 1, cy - 7, 3, 6, GOLD)


def ill_hollywood(cv, x, y, w, h):
    """A red N on black, with a film reel."""
    cv.fill_rect(x, y, w, h, INK)
    cv.draw_text(x + 12, y + 10, "N", 8, RED)
    cx, cy = x + w - 38, y + h - 36
    cv.disc_ring(cx, cy, 11, 24, (220, 220, 220))
    cv.circle(cx, cy, 5, (220, 220, 220))
    for dx, dy in [(-16, 0), (16, 0), (0, -16), (0, 16)]:
        cv.circle(cx + dx, cy + dy, 4, INK)
    cv.fill_rect(x + 8, y + h - 12, 56, 8, (220, 220, 220))
    for i in range(3):
        cv.fill_rect(x + 14 + i * 18, y + h - 10, 8, 4, INK)


def ill_eu(cv, x, y, w, h):
    """EU flag and an arrow pointing out: return hubs."""
    cv.fill_rect(x, y, w, h, (0, 51, 153))
    cx, cy = x + 46, y + h // 2
    for k in range(12):
        a = math.pi * 2 * k / 12 - math.pi / 2
        cv.circle(int(cx + 24 * math.cos(a)), int(cy + 24 * math.sin(a)),
                  4, GOLD)
    ax, ay = x + w - 52, y + h // 2
    cv.fill_rect(ax, ay - 6, 34, 12, GOLD)
    cv.poly([(ax + 34, ay - 18), (ax + 52, ay), (ax + 34, ay + 18)], GOLD)


# ---------------------------------------------------------------------------
# Page layout.
# ---------------------------------------------------------------------------
MARGIN = 24
CW = W - 2 * MARGIN  # 976


def rule(cv, y, thick=2, c=INK):
    cv.hline(MARGIN, y, CW, c, thick)


def card(cv, x, y, w, h, kick, headline, body, source, ill):
    cv.fill_rect(x, y, w, h, WHITE)
    cv.fill_rect(x, y, w, 3, INK)
    ill(cv, x + 10, y + 10, 130, 130)
    tx = x + 150
    tw = w - 160
    ty = y + 10
    cv.draw_text(tx, ty, kick, 1, RED, bold=True)
    ty += 16
    ty = cv.para(tx, ty, headline, tw, 3, INK, leading=23, bold=True)
    ty += 4
    ty = cv.para(tx, ty, body, tw, 2, INK, leading=17)
    ty += 4
    cv.draw_text(tx, ty, source, 1, GREY)


def build_page():
    cv = Canvas(W, H, PAPER)

    # ---- masthead ------------------------------------------------------
    cv.draw_text(MARGIN, 18, "THE WORLD TODAY", 7, INK, bold=True)
    cv.draw_text(MARGIN + 700, 26, "No. 341", 2, INK, bold=True)
    cv.draw_text(MARGIN + 700, 48, "PRICE: FREE", 2, INK, bold=True)
    cv.draw_text(MARGIN, 76, "MONDAY 7 DECEMBER 2026", 3, RED, bold=True)
    cv.draw_text(MARGIN + 496, 80, "ONE PAGE - ONE DAY - THE WORLD IN BRIEF",
                 2, INK, bold=True)
    rule(cv, 106, 4)
    rule(cv, 112, 1)

    # ---- lead story ----------------------------------------------------
    ly = 120
    lx = MARGIN
    lw = 620
    cv.draw_text(lx, ly, "SOUTH-EAST ASIA  |  LEAD STORY", 1, RED, bold=True)
    hy = ly + 20
    hy = cv.para(lx, hy, "THAI JETS STRIKE CAMBODIA AS BORDER WAR FLARES AGAIN",
                 lw, 4, INK, leading=32, bold=True)
    hy += 6
    hy = cv.para(lx, hy,
                 "Thailand launched air strikes on Cambodian targets on "
                 "Monday after fresh clashes killed at least one Thai "
                 "soldier. Both sides blamed each other for breaking a "
                 "Trump-brokered ceasefire.",
                 lw, 3, INK, leading=26)
    hy += 8
    cv.draw_text(lx, hy, "REUTERS / BBC  -  MONDAY 7 DECEMBER 2026", 1, GREY)
    ill_lead(cv, lx + lw + 16, ly, W - MARGIN - (lx + lw + 16), 295)

    rule(cv, 428, 2)

    # ---- story cards: 2 columns x 3 rows -------------------------------
    gap = 14
    cw2 = (CW - gap) // 2
    rows = [
        (440, [
            ("THE AMERICAS", "RODRIGUEZ: END THE VIOLENCE",
             "Delcy Rodriguez called for an end to violence, AFP reported "
             "on Monday.", "AFP  -  7 DEC 2026", ill_venezuela),
            ("EUROPE", "LE PEN MEETS MELONI IN ROME",
             "Marine Le Pen met Giorgia Meloni in Rome to talk European "
             "ties, AFP said.", "AFP  -  7 DEC 2026", ill_europe),
        ]),
        (600, [
            ("SPACE", "CHINA'S 'BRAZEN' SPACE TEST",
             "A US admiral said a 'brazen' Chinese test had lifted the "
             "veil on space war.", "REUTERS  -  7 DEC 2026", ill_space),
            ("UKRAINE", "STRIKE PUTS CHERNOBYL AT RISK",
             "A Russian strike left Chernobyl unable to stop a radiation "
             "leak.", "NZ HERALD  -  7 DEC 2026", ill_chernobyl),
        ]),
        (760, [
            ("HOLLYWOOD", "TRUMP DOUBTS NETFLIX DEAL",
             "Trump doubted Netflix's plan to buy Warner Bros: 'it could "
             "be a problem'.", "NZ HERALD  -  7 DEC 2026", ill_hollywood),
            ("EUROPE", "EU BACKS MIGRANT 'RETURN HUBS'",
             "The EU is set to back migrant 'return hubs' outside the "
             "bloc, reports said.", "NZ HERALD  -  7 DEC 2026", ill_eu),
        ]),
    ]
    for y, pair in rows:
        card(cv, MARGIN, y, cw2, 150, *pair[0])
        card(cv, MARGIN + cw2 + gap, y, cw2, 150, *pair[1])

    # ---- in brief strip --------------------------------------------------
    by = 922
    rule(cv, by, 2)
    cv.draw_text(MARGIN, by + 10, "IN BRIEF", 2, RED, bold=True)
    briefs = [
        "GAZA: Netanyahu eyes truce phase two soon. (7 Dec)",
        "GAMBIA: Barrow seeks a third term. (7 Dec)",
        "BRAZIL: Lula back at work Monday. (AFP, 7 Dec)",
        "PAKISTAN: Reko Diq toll 16; attack 4-5 Dec. (AP)",
    ]
    bw = (CW - 3 * gap) // 4
    for i, txt in enumerate(briefs):
        bx = MARGIN + i * (bw + gap)
        cv.para(bx, by + 34, txt, bw, 2, INK, leading=18)
    rule(cv, 1006, 2)

    # ---- footer ----------------------------------------------------------
    cv.draw_text(MARGIN, 1012,
                 "Sources: Reuters, BBC, AFP, AP, NZ Herald, Manila Times. "
                 "All stories dated Monday 7 December 2026 unless marked.",
                 1, GREY)
    return cv


def main():
    out = "/output/entry.png"
    os.makedirs("/output", exist_ok=True)
    cv = build_page()
    n = write_png(out, cv)
    print("wrote %s (%d bytes, %dx%d)" % (out, n, W, H))


if __name__ == "__main__":
    main()
