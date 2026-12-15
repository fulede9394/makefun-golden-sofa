#!/usr/bin/env python3
"""Deny Everything: a golden retriever, an exploded cushion, zero remorse.

Pure-stdlib editorial cartoon renderer. Draws at 2x and box-downsamples
for anti-aliasing, then writes a hand-encoded PNG.
"""
import math
import os
import random
import struct
import zlib

SIZE = 1024
SS = 2  # supersampling factor
W = SIZE * SS
H = SIZE * SS

INK = (58, 40, 30)
WALL_TOP = (248, 233, 199)
WALL_BOT = (238, 210, 160)
FLOOR = (176, 122, 74)
FLOOR_DARK = (150, 100, 58)
SOFA = (46, 111, 115)
SOFA_LIGHT = (63, 133, 136)
SOFA_DARK = (33, 82, 87)
CUSHION = (74, 148, 148)
HOLE = (24, 38, 40)
FLAP = (38, 94, 99)
FLAP_IN = (210, 190, 150)
GOLD = (224, 164, 88)
GOLD_DARK = (192, 127, 58)
GOLD_DEEP = (165, 102, 42)
CREAM = (250, 231, 196)
FLUFF = (255, 255, 252)
FLUFF_SHADE = (214, 221, 232)
NOSE = (52, 36, 34)
RUG = (168, 74, 64)
RUG_RING = (222, 178, 120)


class Canvas:
    def __init__(self):
        self.buf = bytearray(W * H * 3)

    def span(self, y, x0, x1, color):
        if y < 0 or y >= H:
            return
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 < x0:
            return
        base = (y * W + x0) * 3
        self.buf[base:base + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x, y, w, h, color):
        x, y, w, h = int(x * SS), int(y * SS), int(w * SS), int(h * SS)
        for yy in range(y, y + h):
            self.span(yy, x, x + w - 1, color)

    def ellipse(self, cx, cy, rx, ry, color, outline=None, ow=5):
        if outline:
            self.ellipse(cx, cy, rx + ow, ry + ow, outline)
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(yy, int(cx - dx), int(cx + dx), color)

    def circle(self, cx, cy, r, color, outline=None, ow=5):
        self.ellipse(cx, cy, r, r, color, outline, ow)

    def rrect(self, x, y, w, h, r, color, outline=None, ow=5):
        if outline:
            self.rrect(x - ow, y - ow, w + 2 * ow, h + 2 * ow, r + ow, outline)
        self.rect(x + r, y, w - 2 * r, h, color)
        self.rect(x, y + r, w, h - 2 * r, color)
        for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                       (x + r, y + h - r), (x + w - r, y + h - r)):
            self.circle(cx, cy, r, color)

    def poly(self, pts, color, outline=None, ow=5):
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    nodes.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(yy, int(nodes[i]), int(nodes[i + 1]), color)
        if outline:
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                self.line(x0 / SS, y0 / SS, x1 / SS, y1 / SS, ow, outline)

    def line(self, x0, y0, x1, y1, width, color):
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(dist * SS / 2))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color):
        steps = 60
        prev = None
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], width, color)
            prev = p


def fluff_blob(c, cx, cy, r, rng):
    """A puff of cushion stuffing: shaded base, white lobes on top."""
    for _ in range(4):
        ox = rng.uniform(-0.55, 0.55) * r
        oy = rng.uniform(-0.3, 0.35) * r
        rr = r * rng.uniform(0.45, 0.7)
        c.circle(cx + ox, cy + oy + r * 0.18, rr, FLUFF_SHADE)
    for _ in range(5):
        ox = rng.uniform(-0.55, 0.55) * r
        oy = rng.uniform(-0.35, 0.3) * r
        rr = r * rng.uniform(0.42, 0.68)
        c.circle(cx + ox, cy + oy, rr, FLUFF)


def draw():
    c = Canvas()
    rng = random.Random(20261215)

    # --- room -------------------------------------------------------------
    for yy in range(H):
        t = yy / H
        col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                    for i in range(3))
        c.span(yy, 0, W - 1, col)
    c.rect(0, 838, SIZE, SIZE - 838, FLOOR)
    for i in range(6):
        c.line(0, 862 + i * 30, SIZE, 862 + i * 30, 3, FLOOR_DARK)
    c.ellipse(512, 940, 430, 66, RUG, INK, 4)
    c.ellipse(512, 940, 360, 50, RUG_RING)
    c.ellipse(512, 940, 300, 40, RUG)

    # crooked picture frame, knocked askew by the blast
    c.poly([(96, 96), (300, 72), (316, 238), (112, 262)], (120, 84, 50), INK, 4)
    c.poly([(118, 114), (282, 94), (294, 220), (130, 240)], (196, 222, 226))
    c.circle(238, 138, 26, (244, 196, 84))
    c.poly([(130, 238), (196, 168), (246, 214), (272, 186), (292, 218)],
           (110, 160, 120))
    # wall clock, hands at a guilty hour
    c.circle(856, 150, 62, CREAM, INK, 5)
    c.line(856, 150, 856, 108, 7, INK)
    c.line(856, 150, 888, 166, 7, INK)
    c.circle(856, 150, 7, INK)

    # --- sofa -------------------------------------------------------------
    c.rrect(128, 420, 768, 330, 56, SOFA, INK, 6)          # backrest
    c.rrect(156, 448, 712, 120, 40, SOFA_LIGHT)            # back cushion sheen
    for x in (300, 512, 724):                              # tuft buttons
        c.circle(x, 520, 9, SOFA_DARK)
    c.rrect(140, 676, 744, 196, 36, SOFA_DARK, INK, 6)     # base
    # intact side seat cushions
    c.rrect(176, 640, 196, 96, 30, CUSHION, INK, 5)
    c.rrect(652, 640, 196, 96, 30, CUSHION, INK, 5)
    c.line(196, 688, 352, 688, 4, SOFA_DARK)
    c.line(672, 688, 828, 688, 4, SOFA_DARK)

    # exploded centre cushion: dark crater + torn flaps
    c.ellipse(512, 692, 196, 92, HOLE, INK, 5)
    flaps = [
        [(368, 636), (238, 540), (330, 712)],
        [(656, 636), (786, 540), (694, 712)],
        [(404, 606), (330, 470), (492, 592)],
        [(620, 606), (694, 470), (532, 592)],
        [(372, 748), (252, 824), (460, 776)],
        [(652, 748), (772, 824), (564, 776)],
    ]
    for f in flaps:
        c.poly(f, FLAP, INK, 5)
        cx = sum(p[0] for p in f) / 3
        cy = sum(p[1] for p in f) / 3
        inner = [(cx + (p[0] - cx) * 0.55, cy + (p[1] - cy) * 0.55) for p in f]
        c.poly(inner, FLAP_IN)

    # stuffing mound the dog is enthroned on
    for cx, cy, r in ((392, 676, 74), (512, 640, 92), (632, 676, 74),
                      (452, 706, 66), (572, 706, 66)):
        fluff_blob(c, cx, cy, r, rng)

    # sofa arms (in front of the chaos at the edges)
    c.rrect(84, 556, 150, 316, 52, SOFA, INK, 6)
    c.rrect(790, 556, 150, 316, 52, SOFA, INK, 6)
    c.ellipse(159, 596, 62, 34, SOFA_LIGHT)
    c.ellipse(865, 596, 62, 34, SOFA_LIGHT)
    for x in (196, 800):
        c.rrect(x, 866, 28, 52, 8, (96, 64, 40), INK, 4)

    # --- the dog ----------------------------------------------------------
    # tail, curled smugly around the side
    c.arc(676, 790, 92, 56, -30, 150, 44, GOLD_DARK)
    c.arc(676, 790, 92, 56, -30, 150, 30, GOLD)
    fluff_blob(c, 748, 756, 30, rng)
    # haunches + body
    c.ellipse(512, 724, 176, 138, GOLD, INK, 6)
    c.ellipse(392, 780, 84, 66, GOLD_DARK, INK, 5)
    c.ellipse(632, 780, 84, 66, GOLD_DARK, INK, 5)
    c.ellipse(512, 716, 104, 122, CREAM)                   # chest
    # front legs, planted like pillars of innocence
    for x in (438, 540):
        c.rrect(x, 672, 48, 186, 22, GOLD, INK, 5)
        c.ellipse(x + 24, 862, 40, 24, GOLD, INK, 5)       # paw
        c.line(x + 12, 848, x + 12, 866, 4, GOLD_DEEP)
        c.line(x + 36, 848, x + 36, 866, 4, GOLD_DEEP)
    # ears first so the head overlaps their tops
    c.ellipse(382, 452, 58, 118, GOLD_DARK, INK, 6)
    c.ellipse(642, 452, 58, 118, GOLD_DARK, INK, 6)
    c.ellipse(388, 470, 34, 88, GOLD_DEEP)
    c.ellipse(636, 470, 34, 88, GOLD_DEEP)
    # head
    c.circle(512, 436, 152, GOLD, INK, 6)
    c.ellipse(512, 372, 120, 84, (232, 182, 108))          # forehead light
    # muzzle
    c.ellipse(512, 508, 92, 64, CREAM, INK, 5)
    c.rrect(476, 458, 72, 44, 20, NOSE, INK, 4)
    c.ellipse(496, 470, 14, 8, (120, 100, 96))             # nose shine
    c.line(512, 502, 512, 526, 5, INK)
    c.line(468, 534, 556, 534, 6, INK)                     # flat, flat mouth
    # half-lidded eyes, sliding sideways: *what* cushion?
    for ex in (448, 576):
        c.ellipse(ex, 424, 30, 26, (255, 252, 244), INK, 5)
        c.circle(ex - 13, 428, 12, NOSE)                   # pupil, far left
        c.circle(ex - 17, 423, 4, (255, 255, 255))
        c.rrect(ex - 32, 392, 64, 26, 12, GOLD)            # heavy lid
        c.line(ex - 30, 418, ex + 30, 418, 6, INK)         # lid line
    # raised brows of total innocence
    c.arc(448, 392, 40, 26, 200, 335, 8, GOLD_DEEP)
    c.arc(576, 392, 40, 26, 205, 340, 8, GOLD_DEEP)
    # cheek freckle dots
    for dx, dy in ((-64, 512), (-48, 526), (64, 512), (48, 526)):
        c.circle(512 + dx, dy, 4, GOLD_DEEP)

    c.poly([(322, 356), (396, 384), (372, 448), (330, 424)], FLAP, INK, 5)
    c.poly([(340, 380), (378, 396), (364, 428)], FLAP_IN)
    fluff_blob(c, 356, 448, 16, rng)

    # --- fluff, everywhere ------------------------------------------------
    fluff_blob(c, 512, 292, 44, rng)                       # hat of evidence
    fluff_blob(c, 452, 316, 28, rng)
    fluff_blob(c, 584, 640, 34, rng)                       # on the chest
    for cx, cy, r in ((168, 560, 40), (856, 560, 40),      # sofa arms
                      (252, 636, 36), (772, 636, 36),      # side cushions
                      (330, 852, 46), (700, 852, 46),      # floor drifts
                      (512, 902, 52), (196, 908, 40), (828, 908, 40),
                      (120, 806, 34), (904, 806, 34)):
        fluff_blob(c, cx, cy, r, rng)
    # stuffing ring spilling around the haunches and over the sofa edge
    for cx, cy, r in ((322, 776, 44), (702, 776, 44), (372, 838, 40),
                      (652, 838, 40), (512, 856, 42), (286, 700, 38),
                      (738, 700, 38)):
        fluff_blob(c, cx, cy, r, rng)
    # airborne puffs
    for cx, cy, r in ((238, 420, 30), (786, 420, 30), (316, 300, 24),
                      (708, 300, 24), (168, 300, 20), (856, 300, 20),
                      (404, 196, 20), (620, 196, 20)):
        fluff_blob(c, cx, cy, r, rng)
    # one lone tuft still descending, caught mid-air by the clock
    fluff_blob(c, 856, 252, 15, rng)
    c.arc(856, 226, 20, 12, 20, 160, 4, (196, 150, 84))
    # paw-print trail of fluff leading away from the scene of the crime
    for px, py in ((238, 946), (176, 966), (118, 950)):
        c.ellipse(px, py, 17, 12, FLUFF_SHADE)
        c.ellipse(px, py - 3, 15, 10, FLUFF)
    # scattered singles
    for _ in range(46):
        x = rng.uniform(70, 954)
        y = rng.uniform(560, 970)
        if 360 < x < 664 and 560 < y < 880:
            continue
        fluff_blob(c, x, y, rng.uniform(10, 20), rng)
    return c


def downsample(c):
    out = bytearray(SIZE * SIZE * 3)
    src = c.buf
    for y in range(SIZE):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * SIZE * 3
        for x in range(SIZE):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) >> 2
            out[j + 1] = (src[i0 + 1] + src[i0 + 4] + src[i1 + 1] + src[i1 + 4]) >> 2
            out[j + 2] = (src[i0 + 2] + src[i0 + 5] + src[i1 + 2] + src[i1 + 5]) >> 2
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = SIZE * 3
    for y in range(SIZE):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), downsample(draw()))


if __name__ == "__main__":
    main()
