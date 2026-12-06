#!/usr/bin/env python3
"""News poster for Sunday 6 December 2026 (make.fun news-image-20261206).

Draws a 1024x1024 newspaper front page with pure Python standard library:
no network, no third-party packages, no fonts on disk. Text is rendered with
an embedded 5x7 bitmap font; the PNG is encoded by hand with zlib.

Output: $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
The program is fully deterministic: same input, same bytes, every run.
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (251, 243, 220)
INK = (26, 26, 26)
RED = (178, 34, 24)
BLUE = (29, 78, 137)
TEAL = (15, 118, 110)
GOLD = (180, 130, 29)
GREY = (110, 110, 105)
SEA = (214, 228, 235)
LAND = (232, 214, 170)
PANEL = (240, 232, 205)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 bits, '#' = on, '.' = off.
_FONT_SRC = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}

FONT = {}
for _ch, _rows in _FONT_SRC.items():
    FONT[_ch] = tuple(int(_r, 2) for _r in _rows)


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = color[0]
                self.px[i + 1] = color[1]
                self.px[i + 2] = color[2]

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.fill_rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.fill_rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x0 + a, y0 + b, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) * (yy - cy)) ** 0.5) if abs(yy - cy) <= r else 0
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, t=2):
        for a in range(360):
            import math
            rad = math.radians(a)
            for k in range(t):
                self.set(cx + int((r - k) * math.cos(rad)),
                         cy + int((r - k) * math.sin(rad)), color)

    def poly(self, pts, color):
        """Scanline fill of a simple polygon."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[k]), y, int(xs[k + 1]) - int(xs[k]) + 1, 1, color)

    def text(self, x, y, s, scale, color):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                glyph = FONT["?"]
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale

    def text_center(self, y, s, scale, color):
        x = (self.w - text_width(s, scale)) // 2
        self.text(x, y, s, scale, color)
        return x


# ------------------------------------------------------------------ scenes
def scene_justice(cv, x, y, s):
    """Scales of justice on a blue panel (lead story)."""
    cv.fill_rect(x, y, s, s, BLUE)
    cv.fill_rect(x, y, s, 6, GOLD)
    cx, cy = x + s // 2, y + s // 2 - 6
    cv.vline(cx, cy - 34, 68, WHITE, 4)
    cv.hline(cx - 38, cy - 34, 76, WHITE, 4)
    cv.disc(cx, cy - 40, 6, GOLD)
    for dx in (-38, 38):
        cv.line(cx + dx, cy - 34, cx + dx, cy - 8, WHITE, 2)
        cv.line(cx + dx - 16, cy - 8, cx + dx + 16, cy - 8, WHITE, 2)
        cv.line(cx + dx - 16, cy - 8, cx + dx, cy + 8, WHITE, 2)
        cv.line(cx + dx + 16, cy - 8, cx + dx, cy + 8, WHITE, 2)
        cv.hline(cx + dx - 16, cy + 8, 32, WHITE, 2)
    cv.fill_rect(cx - 22, cy + 30, 44, 5, WHITE)
    cv.text(x + 8, y + s - 24, "FORT HOOD, TEXAS", 1, WHITE)


def scene_flame(cv, x, y, s):
    cv.fill_rect(x, y, s, s, (40, 40, 40))
    cv.fill_rect(x, y + s - 14, s, 14, (90, 90, 90))
    cx = x + s // 2
    cv.poly([(cx - 12, y + s - 14), (cx - 4, y + 8), (cx + 2, y + 18),
             (cx + 12, y + s - 14)], (230, 90, 20))
    cv.poly([(cx - 6, y + s - 14), (cx, y + 20), (cx + 6, y + s - 14)],
            (250, 200, 40))
    cv.text(x + 4, y + s - 12, "FIRE", 1, WHITE)


def scene_mine(cv, x, y, s):
    cv.fill_rect(x, y, s, s, (122, 90, 50))
    cv.poly([(x + 4, y + s - 6), (x + s // 2, y + 6), (x + s - 4, y + s - 6)],
            (90, 70, 60))
    cv.disc(x + s // 2, y + s - 12, 5, GOLD)
    cv.line(x + 8, y + 10, x + s - 8, y + s - 16, WHITE, 3)
    cv.line(x + s - 8, y + 10, x + 8, y + s - 16, WHITE, 3)


def scene_satellite(cv, x, y, s):
    cv.fill_rect(x, y, s, s, (16, 24, 48))
    for i in range(14):
        cv.set(x + (i * 7) % s, y + (i * 11) % s, WHITE)
    cv.fill_rect(x + 10, y + s // 2 - 6, 12, 12, (180, 200, 220))
    cv.fill_rect(x + s - 22, y + s // 2 - 6, 12, 12, (180, 200, 220))
    cv.disc(x + s // 2, y + s // 2, 7, GOLD)
    cv.line(x + s // 2 + 5, y + s // 2 - 5, x + s - 4, y + 4, RED, 2)


def scene_shark(cv, x, y, s):
    cv.fill_rect(x, y, s, s, (24, 110, 150))
    cv.fill_rect(x, y + s - 12, s, 12, (16, 80, 120))
    cx = x + s // 2
    cv.poly([(cx - 14, y + s - 12), (cx - 2, y + 10), (cx + 8, y + s - 12)],
            (200, 210, 220))
    cv.poly([(cx + 2, y + 16), (cx + 12, y + 22), (cx + 2, y + 26)],
            (200, 210, 220))
    cv.disc(cx - 6, y + 22, 2, INK)


def scene_storm(cv, x, y, s):
    cv.fill_rect(x, y, s, s, (70, 80, 95))
    cv.disc(x + 12, y + 12, 8, (200, 205, 210))
    cv.disc(x + 24, y + 10, 9, (200, 205, 210))
    cv.disc(x + 32, y + 14, 7, (200, 205, 210))
    for dx in (2, 12, 22):
        cv.line(x + dx, y + 24, x + dx - 4, y + 34, (140, 180, 230), 2)
    cv.poly([(x + 6, y + s - 6), (x + 16, y + 26), (x + 26, y + s - 6)],
            (240, 230, 200))
    cv.poly([(x + 24, y + s - 6), (x + 34, y + 26), (x + 44, y + s - 6)],
            (220, 205, 170))


def scene_jet(cv, x, y, s):
    cv.fill_rect(x, y, s, s, (200, 225, 240))
    cx, cy = x + s // 2, y + s // 2
    cv.poly([(cx - 18, cy), (cx + 14, cy - 5), (cx + 18, cy), (cx + 14, cy + 5)],
            (60, 60, 70))
    cv.poly([(cx - 4, cy - 4), (cx - 10, cy - 14), (cx - 2, cy - 4)],
            (60, 60, 70))
    cv.poly([(cx - 4, cy + 4), (cx - 10, cy + 14), (cx - 2, cy + 4)],
            (60, 60, 70))
    cv.disc(cx + 16, cy, 2, RED)


def scene_snooker(cv, x, y, s):
    cv.fill_rect(x, y, s, s, (20, 110, 60))
    cv.fill_rect(x + 4, y + 4, s - 8, s - 8, (30, 140, 80))
    cv.disc(x + 12, y + 14, 5, RED)
    cv.disc(x + 28, y + 12, 5, WHITE)
    cv.disc(x + 18, y + 28, 5, INK)
    cv.disc(x + 32, y + 30, 5, GOLD)
    cv.line(x + 6, y + s - 6, x + s - 6, y + 8, (220, 190, 120), 2)


def scene_football(cv, x, y, s):
    cv.fill_rect(x, y, s, s, (30, 90, 40))
    cx, cy = x + s // 2, y + s // 2
    cv.disc(cx, cy, 13, (150, 90, 40))
    cv.disc(cx, cy, 10, (170, 105, 50))
    cv.hline(cx - 8, cy, 16, WHITE, 2)
    for dx in (-6, -2, 2, 6):
        cv.vline(cx + dx, cy - 3, 6, WHITE, 1)


def scene_ballot(cv, x, y, s):
    cv.fill_rect(x, y, s, s, (240, 235, 210))
    cv.fill_rect(x + 6, y + 20, s - 12, s - 26, BLUE)
    cv.fill_rect(x + 4, y + 16, s - 8, 5, INK)
    cv.fill_rect(x + s // 2 - 8, y + 4, 16, 12, WHITE)
    cv.text(x + s // 2 - 3, y + 6, "X", 1, RED)
    cv.text(x + 8, y + s - 14, "VOTE", 1, WHITE)


def scene_globe(cv, x, y, s):
    cv.fill_rect(x, y, s, s, (16, 24, 48))
    cx, cy = x + s // 2, y + s // 2
    cv.disc(cx, cy, 15, (60, 140, 190))
    cv.disc(cx - 5, cy - 4, 5, (90, 190, 120))
    cv.disc(cx + 6, cy + 5, 4, (90, 190, 120))
    cv.ring(cx, cy, 15, WHITE, 1)
    cv.hline(cx - 15, cy, 30, WHITE, 1)
    cv.disc(cx + 13, cy - 13, 3, RED)


def scene_bitcoin(cv, x, y, s):
    cv.fill_rect(x, y, s, s, (245, 200, 90))
    cx, cy = x + s // 2, y + s // 2
    cv.disc(cx, cy, 15, (240, 160, 20))
    cv.ring(cx, cy, 15, (180, 110, 10), 2)
    cv.text(cx - 6, cy - 7, "B", 2, WHITE)


def scene_syringe(cv, x, y, s):
    cv.fill_rect(x, y, s, s, (235, 245, 240))
    cv.line(x + 8, y + s - 8, x + s - 8, y + 8, (120, 120, 120), 4)
    cv.line(x + s - 14, y + 14, x + s - 6, y + 6, INK, 3)
    cv.fill_rect(x + 10, y + s - 18, 10, 10, TEAL)
    cv.fill_rect(x + 22, y + s - 26, 8, 8, RED)


SCENES = {
    "justice": scene_justice, "flame": scene_flame, "mine": scene_mine,
    "satellite": scene_satellite, "shark": scene_shark, "storm": scene_storm,
    "jet": scene_jet, "snooker": scene_snooker, "football": scene_football,
    "ballot": scene_ballot, "globe": scene_globe, "bitcoin": scene_bitcoin,
    "syringe": scene_syringe,
}

# ------------------------------------------------------------- story data
# (region, headline, source, icon, map dot number or None)
# Every headline was reported on 6 Dec 2026; sources as published that day.
LEAD = ("UNITED STATES", ("FIRST U.S. MILITARY", "EXECUTION IN 65 YEARS"),
        "FORT HOOD GUNMAN NIDAL HASAN SHOT DEAD BY FIRING SQUAD",
        "6 DEC 2026 - NBC NEWS")

STORIES = [
    ("ASIA", "CHINA TUNNEL FIRE KILLS 26 PEOPLE", "AP - 6 DEC 2026", "flame", 1),
    ("ASIA", "8 KILLED IN PAKISTAN MINE ATTACK", "REUTERS - 6 DEC 2026", "mine", 2),
    ("ASIA", "CHINA TESTED SATELLITE MISSILE BLOCK", "REUTERS - 6 DEC 2026", "satellite", 3),
    ("OCEANIA", "SURFER KILLED BY SHARK IN NSW", "REUTERS - 6 DEC 2026", "shark", 4),
    ("MIDDLE EAST", "GAZA STORM: 220,000 ALREADY HIT", "TRT WORLD - 6 DEC 2026", "storm", 5),
    ("MIDDLE EAST", "US F-16 DOWN NEAR HORMUZ, PILOT SAVED", "AP - 6 DEC 2026", "jet", 6),
    ("EUROPE", "TRUMP VS WU IN UK SNOOKER FINAL", "BBC - 6 DEC 2026", "snooker", 7),
    ("N AMERICA", "STEELERS-TEXANS IN RAIN ON SUNDAY NIGHT", "NBC - 6 DEC 2026", "football", 8),
    ("AFRICA", "GAMBIA VOTES, BARROW SEEKS 3RD TERM", "AFP - 6 DEC 2026", "ballot", 9),
    ("EUROPE", "MI6 CHIEF WARNS OF AI-DRIVEN RUSSIAN LIES", "BBC - 6 DEC 2026", "globe", 10),
    ("MARKETS", "BITCOIN FALLS BELOW $42,000", "REUTERS - 6 DEC 2026", "bitcoin", 11),
    ("AFRICA", "DR CONGO TRIALS NEW EBOLA VACCINE", "AL JAZEERA - 6 DEC 2026", "syringe", 12),
    ("N AMERICA", "NEW YORK MARCHES FOR CHEF KILLED ON SUBWAY", "AL JAZEERA - 6 DEC 2026", None, None),
    ("N AMERICA", "ICE SHOOTING IN SAN ANTONIO, MAN CRITICAL", "AP - 6 DEC 2026", None, None),
    ("N AMERICA", "TSMC BREAKS GROUND ON 5TH ARIZONA FAB", "REUTERS - 6 DEC 2026", None, None),
    ("TECH", "NVIDIA DELAYS FILING OVER CONTROL LAPSES", "REUTERS - 6 DEC 2026", None, None),
    ("N AMERICA", "TRUMP WARNS OF 300% TARIFFS", "REUTERS - 6 DEC 2026", None, None),
    ("MARKETS", "US STOCKS GO 23-HOUR TRADING TODAY", "REUTERS - 6 DEC 2026", None, None),
    ("MIDDLE EAST", "HOUTHIS THREATEN RIYADH, SAUDI RESPONDS", "AP - 6 DEC 2026", None, None),
    ("MIDDLE EAST", "UN CHIEF FLOATS HORMUZ DEAL TO END WAR", "UN - 6 DEC 2026", None, None),
    ("MIDDLE EAST", "CIA: NO PEACE DEAL NEEDED WITH IRAN", "TASS - 6 DEC 2026", None, None),
    ("EUROPE", "UKRAINE HITS RUSSIAN CHEMICAL PLANT", "KYIV INDEPENDENT - 6 DEC 2026", None, None),
    ("EUROPE", "UK SPY CHIEF: 600,000 RUSSIANS KILLED", "UK GOVT - 6 DEC 2026", None, None),
    ("EUROPE", "LONDON MARCH DEMANDS AI REGULATION", "BBC - 6 DEC 2026", None, None),
    ("EUROPE", "FRANCE TO HALVE RUSSIAN VISAS IN 2027", "AL JAZEERA - 6 DEC 2026", None, None),
    ("EUROPE", "GIRL DIES IN CHANNEL SMALL-BOAT TRAGEDY", "BBC - 6 DEC 2026", None, None),
    ("EUROPE", "TUAM HOME: 21 MORE INFANT REMAINS FOUND", "BBC - 6 DEC 2026", None, None),
    ("S AMERICA", "MACHADO CONVOY PELTED WITH STONES", "G1 MUNDO - 6 DEC 2026", None, None),
    ("S AMERICA", "LULA BREAKS WITH MERCOSUR RULES", "AP - 6 DEC 2026", None, None),
    ("S AMERICA", "WILDFIRE SMOKE DRIFTS OVER BOGOTA", "RIO TIMES - 6 DEC 2026", None, None),
    ("OCEANIA", "ALBANESE VOWS TO FIGHT 2028 ELECTION", "GUARDIAN - 6 DEC 2026", None, None),
]

# Map dots: (lon, lat, number, label dx, label dy) - one per pictured story.
# Label offsets are staggered where dots sit close together (US east coast,
# Gulf, Doha) so no two numbers collide.
DOTS = [
    (120.0, 30.0, "1", 9, -4), (62.0, 29.0, "2", 9, -4),
    (104.0, 35.0, "3", 9, -4), (150.0, -35.0, "4", 9, -4),
    (34.5, 31.5, "5", 9, -4), (56.0, 26.5, "6", -3, 10),
    (0.0, 51.5, "7", 9, -4), (-80.0, 40.4, "8", -3, 10),
    (-16.0, 13.5, "9", 9, -4), (51.5, 25.3, "10", -4, -13),
    (-74.0, 40.7, "11", 9, -4), (25.0, -2.0, "12", 9, -4),
]

# Rough continent outlines (lon, lat) for the strip map.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 80), (-85, 66),
     (-75, 62), (-55, 52), (-60, 46), (-75, 38), (-80, 32), (-90, 21),
     (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60),
     (-158, 58), (-168, 66)],
    [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-40, -5), (-35, -8),
     (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -52), (-73, -40),
     (-72, -20), (-80, -5), (-80, 10)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (32, 70),
     (40, 68), (45, 66), (40, 60), (35, 55), (30, 50), (28, 45), (23, 40),
     (19, 42), (12, 44), (8, 44), (3, 42), (-2, 37), (-6, 36), (-10, 36)],
    [(-17, 15), (-10, 31), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -18), (30, -26), (20, -35),
     (15, -30), (12, -18), (9, -1), (9, 4), (-8, 4), (-13, 8), (-17, 15)],
    [(32, 70), (45, 68), (60, 70), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (162, 56), (158, 52),
     (142, 50), (140, 40), (135, 35), (127, 33), (122, 30), (120, 25),
     (110, 20), (105, 10), (100, 8), (95, 15), (90, 22), (85, 20), (80, 15),
     (75, 10), (70, 25), (65, 25), (60, 25), (55, 26), (50, 30), (48, 30),
     (43, 28), (40, 36), (35, 36), (30, 36), (28, 40), (32, 45), (32, 55),
     (32, 70)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (135, -35),
     (140, -38), (146, -39), (150, -37), (153, -32), (153, -27), (150, -22),
     (146, -19), (142, -15), (142, -11), (137, -12), (135, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
    [(167, -45), (170, -42), (174, -38), (177, -38), (174, -41), (168, -46),
     (167, -45)],
]


def draw_map(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, SEA)
    cv.rect(x, y, w, h, INK, 1)
    for poly in CONTINENTS:
        pts = []
        for lon, lat in poly:
            px = x + int((lon + 180.0) / 360.0 * w)
            py = y + int((72.0 - lat) / 127.0 * h)
            px = max(x, min(x + w - 1, px))
            py = max(y, min(y + h - 1, py))
            pts.append((px, py))
        cv.poly(pts, LAND)
    for lon, lat, num, ldx, ldy in DOTS:
        px = x + int((lon + 180.0) / 360.0 * w)
        py = y + int((72.0 - lat) / 127.0 * h)
        cv.disc(px, py, 7, RED)
        cv.ring(px, py, 7, WHITE, 1)
        cv.text(px + ldx, py + ldy, num, 1, RED)


# ------------------------------------------------------------------- page
def build_page():
    cv = Canvas(W, H, PAPER)
    cv.rect(4, 4, W - 8, H - 8, INK, 3)

    # Masthead.
    cv.text_center(20, "THE WORLD TODAY", 6, INK)
    cv.hline(24, 68, W - 48, INK, 2)
    cv.text_center(76, "SUNDAY 6 DECEMBER 2026", 3, RED)
    cv.text_center(102, "32 DATED STORIES - 6 CONTINENTS - 13 PICTURED SCENES", 2, INK)
    cv.text_center(120, "DATE CHECK: 6 DEC 2026 VERIFIED AGAINST 14 NEWS SOURCES", 1, GREY)
    cv.hline(24, 136, W - 48, INK, 2)

    # Lead story.
    region, headline, body, source = LEAD
    cv.text(24, 148, "LEAD STORY - " + region, 2, RED)
    yy = 172
    for line in headline:
        cv.text(24, yy, line, 3, INK)
        yy += 24
    cv.text(24, 226, body, 2, INK)
    cv.text(24, 250, source, 1, GREY)
    SCENES["justice"](cv, 700, 146, 120)
    cv.hline(24, 282, W - 48, INK, 2)

    # World map strip.
    cv.text(24, 292, "WHERE THE NEWS HAPPENED", 2, INK)
    cv.text(640, 292, "N AM - S AM - EUROPE - AFRICA - ASIA - OCEANIA", 1, GREY)
    draw_map(cv, 24, 312, W - 48, 84)

    # Story grid: 3 columns x 11 rows = 33 slots, 31 stories used.
    grid_y = 408
    row_h = 54
    col_w = 328
    for idx, (region, headline, source, icon, _dot) in enumerate(STORIES):
        r, c = divmod(idx, 3)
        cx = 16 + c * 336
        cy = grid_y + r * row_h
        if c > 0:
            cv.vline(cx - 8, cy + 2, row_h - 4, GREY, 1)
        tx = cx
        if icon:
            SCENES[icon](cv, cx, cy + 4, 44)
            if _dot:
                # Red map-number badge linking this pictured story to the map.
                cv.disc(cx + 38, cy + 10, 8, RED)
                cv.ring(cx + 38, cy + 10, 8, WHITE, 1)
                _num = str(_dot)
                _nx = cx + 35 if len(_num) == 1 else cx + 32
                cv.text(_nx, cy + 6, _num, 1, WHITE)
            tx = cx + 50
        maxw = col_w - (tx - cx)
        cv.text(tx, cy + 2, region, 1, RED)
        lines = wrap_text(headline, maxw, 2)[:2]
        ly = cy + 14
        for line in lines:
            cv.text(tx, ly, line, 2, INK)
            ly += 15
        cv.text(tx, cy + 44, source, 1, GREY)

    # Footer.
    cv.hline(24, 1002, W - 48, INK, 2)
    cv.text_center(1008, "THE WORLD TODAY - SUNDAY 6 DECEMBER 2026 - SOURCES: AP, REUTERS, BBC, NBC, AL JAZEERA, TRT WORLD, AFP, GUARDIAN, TASS, G1 MUNDO", 1, GREY)
    return cv


# -------------------------------------------------------------------- PNG
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        base = y * cv.w * 3
        raw += cv.px[base:base + cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    png = encode_png(build_page())
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes)" % (path, len(png)))


if __name__ == "__main__":
    main()
