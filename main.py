#!/usr/bin/env python3
"""Proud Cat, Obvious Crime Scene - wordless picture, stdlib only.

Draws a smug orange cat sitting bolt upright, halo overhead, beside an
overturned flowerpot with soil, flowers and a trail of muddy paw prints
leading straight to its paw. No words anywhere in the picture.
Renders a 1024x1024 PNG with a hand-rolled rasteriser + zlib PNG encoder.
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def span(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    row = y * W * 3
    px = bytes(c)
    buf[row + x0 * 3: row + (x1 + 1) * 3] = px * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], c)


def line(x1, y1, x2, y2, w, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def curve(points, w, c):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], w, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    pts = []
    for i in range(41):
        a = a0 + (a1 - a0) * i / 40
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    curve(pts, w, c)


# palette
WALL = (250, 237, 208)
FLOOR = (188, 128, 84)
FLOOR_D = (164, 108, 68)
INK = (74, 44, 32)
ORANGE = (242, 146, 46)
ORANGE_D = (205, 108, 28)
CREAM = (255, 248, 232)
PINK = (244, 150, 160)
TERRA = (196, 92, 58)
TERRA_D = (158, 66, 40)
SOIL = (84, 56, 36)
SOIL_D = (62, 40, 26)
GREEN = (58, 148, 74)
GREEN_D = (38, 112, 54)
TEAL = (36, 128, 128)
TEAL_L = (66, 158, 152)
GOLD = (246, 190, 60)
RED = (222, 70, 80)

# room
rect(0, 0, W - 1, 739, WALL)
rect(0, 740, W - 1, H - 1, FLOOR)
for x in range(60, W, 170):
    line(x, 745, x - 90, H - 1, 6, FLOOR_D)
rect(0, 722, W - 1, 742, (255, 252, 244))
# crooked picture frame on the wall (also a victim)
poly([(96, 96), (300, 128), (282, 318), (78, 286)], INK)
poly([(116, 120), (278, 146), (264, 294), (100, 268)], (196, 226, 232))
ellipse(188, 208, 52, 26, (110, 168, 196))          # little fish
poly([(232, 208), (262, 184), (262, 232)], (110, 168, 196))
circle(158, 200, 6, INK)
# rug
ellipse(512, 876, 448, 116, TEAL)
ellipse(512, 876, 392, 92, TEAL_L)
ellipse(512, 876, 330, 70, TEAL)

# ---- overturned flowerpot (right) ----
ellipse(782, 842, 190, 34, (150, 100, 64))          # shadow
# sprawled plant first, under the pot rim
for sx, sy, ex, ey in [(700, 700, 560, 640), (700, 730, 540, 760),
                       (710, 760, 580, 850), (720, 680, 640, 560)]:
    line(sx, sy, ex, ey, 13, GREEN_D)
for lx, ly, rx, ry in [(548, 632, 56, 26), (600, 596, 48, 24),
                       (528, 764, 58, 26), (566, 856, 54, 24),
                       (636, 548, 44, 22), (500, 700, 46, 22)]:
    ellipse(lx, ly, rx + 5, ry + 5, GREEN_D)
    ellipse(lx, ly, rx, ry, GREEN)
# pot body lying on its side, mouth facing the cat
poly([(716, 618), (902, 578), (928, 772), (738, 818)], INK)
poly([(726, 630), (892, 592), (916, 760), (746, 804)], TERRA)
poly([(726, 630), (892, 592), (900, 646), (732, 686)], TERRA_D)
poly([(648, 606), (728, 618), (748, 820), (668, 832)], INK)   # rim
poly([(660, 620), (716, 630), (734, 806), (678, 818)], TERRA_D)
ellipse(672, 719, 26, 96, SOIL_D)                              # soil in mouth
# spilled soil + flowers + shards
ellipse(612, 838, 176, 52, SOIL)
ellipse(560, 822, 96, 38, SOIL_D)
for fx, fy in [(500, 800), (586, 866), (668, 800), (452, 862), (716, 872)]:
    for a in range(0, 360, 72):
        circle(fx + 20 * math.cos(math.radians(a)),
               fy + 20 * math.sin(math.radians(a)), 17, RED)
    circle(fx, fy, 13, GOLD)
poly([(452, 742), (512, 728), (486, 782)], TERRA)
poly([(640, 892), (700, 884), (672, 928)], TERRA_D)

# muddy paw-print trail across the rug: pot -> cat (drawn later, on top)
PAW_TRAIL = [(700, 936, 1.0), (612, 962, 1.05), (524, 934, 1.05)]
for px, py, s in []:
    ellipse(px, py, 20 * s, 15 * s, SOIL_D)
    for dx in (-18, 0, 18):
        circle(px + dx * s, py - 24 * s, 8 * s, SOIL_D)

# ---- the proud cat (left-centre) ----
ellipse(372, 858, 218, 36, (150, 100, 64))           # shadow
# tail wrapped neatly round the side, tip resting by the paws
curve([(196, 812), (128, 862), (150, 916), (268, 936), (392, 922)],
      46, ORANGE_D)
curve([(196, 812), (128, 862), (150, 916), (268, 936), (392, 922)],
      34, ORANGE)
for tx, ty in [(152, 892), (214, 924), (300, 930)]:
    line(tx, ty - 15, tx + 4, ty + 15, 11, ORANGE_D)
# body: bolt upright, chest out
ellipse(372, 632, 196, 238, INK)
ellipse(372, 628, 186, 228, ORANGE)
ellipse(212, 768, 84, 104, ORANGE)                   # haunches
ellipse(532, 768, 84, 104, ORANGE)
ellipse(372, 656, 112, 176, CREAM)                   # proud white chest
for sx in (252, 492):                                # flank stripes
    for sy in (560, 622, 684):
        line(sx - 34, sy, sx + 30, sy + 14, 13, ORANGE_D)
# front legs, perfectly parallel, paws together
for lx in (322, 422):
    rect(lx - 34, 700, lx + 34, 852, ORANGE)
    ellipse(lx, 856, 48, 30, ORANGE)
    ellipse(lx, 856, 48, 30, ORANGE)
    for dx in (-16, 16):
        line(lx + dx, 838, lx + dx, 868, 6, ORANGE_D)
ellipse(422, 850, 30, 20, SOIL)                      # soil on one paw. oops.
# ears
poly([(252, 300), (282, 128), (392, 238)], INK)
poly([(492, 300), (462, 128), (352, 238)], INK)
poly([(268, 282), (292, 160), (372, 240)], ORANGE)
poly([(476, 282), (452, 160), (372, 240)], ORANGE)
poly([(288, 258), (300, 188), (344, 238)], PINK)
poly([(456, 258), (444, 188), (400, 238)], PINK)
# head held high
circle(372, 372, 164, INK)
circle(372, 368, 156, ORANGE)
for sx in (322, 372, 422):                           # forehead stripes
    line(sx, 226, sx, 282, 14, ORANGE_D)
ellipse(372, 446, 92, 62, CREAM)                     # muzzle
# serene half-closed eyes: heavy lids, looking at nothing
for ex in (296, 448):
    arc(ex, 368, 44, 30, math.radians(15), math.radians(165), 13, INK)
    line(ex - 46, 352, ex + 46, 352, 10, ORANGE_D)
# nose + tiny smug mouth, tilted
poly([(350, 424), (394, 424), (372, 448)], (214, 92, 104))
arc(356, 448, 26, 18, math.radians(20), math.radians(150), 8, INK)
arc(398, 444, 26, 18, math.radians(30), math.radians(160), 8, INK)
# whiskers, immaculate
for wy, dy in [(428, -16), (452, 0), (476, 18)]:
    line(292, wy, 168, wy + dy, 7, (120, 92, 72))
    line(452, wy, 576, wy + dy, 7, (120, 92, 72))
# cheeks
circle(262, 452, 26, (248, 176, 120))
circle(482, 452, 26, (248, 176, 120))
# one incriminating leaf stuck on the head, unnoticed
poly([(452, 252), (540, 196), (556, 262), (486, 292)], GREEN_D)
poly([(462, 250), (532, 208), (544, 256), (488, 280)], GREEN)
line(466, 252, 540, 216, 6, GREEN_D)
# muddy paw prints on the rug, leading from the pot to the cat
for px, py, s in PAW_TRAIL:
    ellipse(px, py, 22 * s, 16 * s, SOIL_D)
    for dx in (-20, 0, 20):
        circle(px + dx * s, py - 26 * s, 9 * s, SOIL_D)
# halo of innocence
arc(372, 118, 104, 30, 0, math.radians(360), 17, GOLD)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
