#!/usr/bin/env python3
"""One Image: penguin on the night shift at a tiny lighthouse.

Stdlib-only procedural illustration. Writes a 1024x1024 PNG to
/output/entry.png (or argv[1]) and validates size/format before exit.
"""
import math
import os
import random
import struct
import sys
import zlib

W = H = 1024
MAX_BYTES = 1024 * 1024
px = bytearray(W * H * 3)


def blend(x, y, color, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            px[i], px[i + 1], px[i + 2] = color
        elif a > 0:
            px[i] = int(px[i] * (1 - a) + color[0] * a)
            px[i + 1] = int(px[i + 1] * (1 - a) + color[1] * a)
            px[i + 2] = int(px[i + 2] * (1 - a) + color[2] * a)


def rect(x0, y0, x1, y1, color, a=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, color, a)


def ellipse(cx, cy, rx, ry, color, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            blend(x, y, color, a)


def polygon(points, color, a=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                blend(x, y, color, a)


def line(x1, y1, x2, y2, width, color, a=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * 2))
    r = width / 2
    for s in range(steps + 1):
        t = s / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, color, a)


def ring(cx, cy, r, width, color, a=1.0):
    for y in range(int(cy - r - width), int(cy + r + width) + 1):
        for x in range(int(cx - r - width), int(cx + r + width) + 1):
            d = math.hypot(x - cx, y - cy)
            if abs(d - r) <= width / 2:
                blend(x, y, color, a)


def draw():
    rng = random.Random(20261228)
    # night sky gradient
    for y in range(H):
        t = y / H
        if y < 700:
            c = (int(8 + 26 * t), int(16 + 34 * t), int(48 + 52 * t))
        else:
            c = (10, 42, 74)
        rect(0, y, W, y + 1, c)
    # stars
    for _ in range(340):
        x, y = rng.randrange(W), rng.randrange(640)
        s = rng.choice((1, 1, 2, 2, 3))
        rect(x, y, x + s, y + s, (235, 240, 255), rng.uniform(0.35, 0.95))
    # moon + halo
    for r, a in ((120, 0.05), (92, 0.07), (70, 0.10)):
        ellipse(150, 138, r, r, (220, 228, 255), a)
    ellipse(150, 138, 52, 52, (238, 240, 226))
    ellipse(128, 122, 10, 8, (205, 208, 196))
    ellipse(168, 158, 13, 10, (208, 211, 198))
    ellipse(150, 138, 52, 52, (238, 240, 226), 0.0)
    # sea
    rect(0, 700, W, H, (9, 46, 82))
    for y in range(706, H, 7):
        t = (y - 700) / 324
        rect(0, y, W, y + 2, (int(14 + 10 * t), int(62 + 20 * t), int(104 + 26 * t)), 0.55)
    for _ in range(240):
        x, y = rng.randrange(W), rng.randrange(712, 1010)
        ln = rng.randrange(10, 46)
        line(x, y, x + ln, y, 2, (140, 196, 232), rng.uniform(0.12, 0.4))
    # moon glitter path
    for _ in range(90):
        y = rng.randrange(712, 1000)
        x = 150 + rng.randrange(-70, 70)
        line(x, y, x + rng.randrange(12, 40), y, 3, (230, 236, 210), rng.uniform(0.15, 0.45))

    # light beam (behind lighthouse) to sleepy ships, left-down
    polygon([(648, 300), (30, 560), (30, 760), (648, 392)], (255, 214, 110), 0.24)
    polygon([(648, 318), (60, 610), (60, 716), (648, 378)], (255, 232, 150), 0.34)

    # sleepy ships in the beam
    def ship(cx, cy, s, hull, sail):
        polygon([(cx - 70 * s, cy), (cx + 74 * s, cy), (cx + 48 * s, cy + 30 * s),
                 (cx - 44 * s, cy + 30 * s)], hull)
        rect(int(cx - 3 * s), int(cy - 86 * s), int(cx + 3 * s), int(cy), (52, 38, 30))
        polygon([(cx + 6 * s, cy - 84 * s), (cx + 6 * s, cy - 8 * s),
                 (cx + 52 * s, cy - 10 * s)], sail)
        polygon([(cx - 6 * s, cy - 76 * s), (cx - 6 * s, cy - 10 * s),
                 (cx - 44 * s, cy - 12 * s)], sail)
        ellipse(cx + 26 * s, cy + 14 * s, 6 * s, 6 * s, (255, 214, 120))
        # Zzz as three strokes, growing
        for i, (zx, zy, zs) in enumerate(((58, -104, 13), (82, -132, 18), (112, -166, 24))):
            x0, y0 = cx + zx * s, cy + zy * s
            line(x0, y0, x0 + zs * s, y0, 5 * s, (210, 228, 255), 0.9)
            line(x0 + zs * s, y0, x0, y0 + zs * s, 5 * s, (210, 228, 255), 0.9)
            line(x0, y0 + zs * s, x0 + zs * s, y0 + zs * s, 5 * s, (210, 228, 255), 0.9)
    ship(210, 742, 1.0, (96, 52, 44), (232, 222, 198))
    ship(420, 806, 0.72, (54, 66, 96), (214, 224, 238))

    # rocky islet
    polygon([(470, 1024), (540, 806), (640, 742), (800, 736), (930, 820),
             (990, 1024)], (44, 50, 66))
    polygon([(540, 806), (640, 742), (800, 736), (880, 800), (760, 830),
             (600, 850)], (62, 70, 88))
    for _ in range(160):
        x, y = rng.randrange(520, 970), rng.randrange(760, 1010)
        rect(x, y, x + rng.randrange(4, 18), y + 3, (96, 106, 128), 0.35)
    ellipse(735, 812, 300, 42, (255, 226, 150), 0.10)

    # tiny lighthouse tower (right of centre), tapered stripes
    tx, top, bot, tw_top, tw_bot = 742, 430, 800, 74, 108
    bands = [(214, 64, 56), (240, 236, 224), (214, 64, 56), (240, 236, 224), (214, 64, 56)]
    bh = (bot - top) / len(bands)
    for i, c in enumerate(bands):
        y0, y1 = top + i * bh, top + (i + 1) * bh
        w0 = tw_top + (tw_bot - tw_top) * i / len(bands)
        w1 = tw_top + (tw_bot - tw_top) * (i + 1) / len(bands)
        polygon([(tx - w0, y0), (tx + w0, y0), (tx + w1, y1), (tx - w1, y1)], c)
        polygon([(tx + w0 * 0.45, y0), (tx + w0, y0), (tx + w1, y1),
                 (tx + w1 * 0.45, y1)], (0, 0, 0), 0.16)
    # door + window with warm light
    rect(tx - 26, 716, tx + 26, 800, (58, 40, 34))
    ellipse(tx, 716, 26, 26, (58, 40, 34))
    ellipse(tx, 752, 5, 5, (255, 214, 120))
    rect(tx - 20, 548, tx + 20, 598, (40, 44, 60))
    rect(tx - 14, 554, tx + 14, 592, (255, 204, 110))
    line(tx, 554, tx, 592, 4, (40, 44, 60))
    # gallery + lamp room + roof
    rect(tx - 104, 402, tx + 104, 430, (38, 42, 58))
    for x in range(tx - 100, tx + 101, 20):
        rect(x, 372, x + 5, 404, (38, 42, 58))
    rect(tx - 104, 366, tx + 104, 374, (38, 42, 58))
    rect(tx - 72, 268, tx + 72, 404, (30, 34, 52))
    rect(tx - 62, 278, tx + 62, 396, (255, 214, 120))
    polygon([(tx - 92, 272), (tx + 92, 272), (tx, 186)], (178, 48, 48))
    ellipse(tx, 182, 12, 12, (240, 236, 224))
    # giant lens: concentric glass rings, bright core
    for r, c, a in ((56, (255, 240, 190), 1.0), (46, (255, 226, 140), 1.0),
                    (35, (255, 244, 205), 1.0), (24, (255, 232, 160), 1.0)):
        ellipse(tx, 337, r, r, c, a)
    ring(tx, 337, 56, 5, (120, 84, 40))
    ring(tx, 337, 40, 4, (196, 148, 70), 0.8)
    ellipse(tx - 16, 318, 13, 9, (255, 255, 246), 0.95)
    for r, a in ((96, 0.08), (80, 0.10)):
        ellipse(tx, 337, r, r, (255, 226, 140), a)

    # stack of log-books the penguin tiptoes on (left of lamp room)
    books = [((556, 560, 716, 596), (70, 104, 150)),
             ((566, 524, 706, 560), (150, 70, 76)),
             ((576, 490, 700, 524), (76, 140, 110))]
    for (x0, y0, x1, y1), c in books:
        rect(x0, y0, x1, y1, c)
        rect(x0 + 8, y0 + 6, x1 - 8, y1 - 6, (238, 230, 208))
        rect(x0, y0, x0 + 16, y1, tuple(int(v * 0.72) for v in c))
    # cocoa mug on the books, steam curls
    rect(624, 752, 662, 794, (214, 96, 64))
    ellipse(643, 752, 19, 7, (120, 72, 44))
    ring(668, 773, 13, 6, (214, 96, 64))
    for sx in (634, 650):
        for t in range(26):
            yy = 742 - t * 2.2
            xx = sx + math.sin(t / 4.2) * 6
            ellipse(xx, yy, 3, 3, (226, 236, 250), 0.55)

    # penguin tiptoeing on books, polishing the lens with a cloth
    # body (tilted toward lens), belly, head
    ellipse(612, 392, 74, 102, (26, 30, 44))
    ellipse(630, 416, 48, 76, (244, 244, 238))
    ellipse(612, 392, 74, 102, (255, 226, 150), 0.0)
    ellipse(628, 282, 56, 52, (26, 30, 44))
    ellipse(640, 294, 38, 36, (244, 244, 238))
    # sleepy half-closed eyes looking at lens
    ellipse(626, 284, 7, 9, (20, 20, 26))
    ellipse(654, 284, 7, 9, (20, 20, 26))
    line(618, 278, 634, 278, 5, (244, 244, 238))
    line(646, 278, 662, 278, 5, (244, 244, 238))
    # beak toward lens
    polygon([(648, 300), (684, 310), (648, 320)], (244, 150, 52))
    # blush + nightcap with pompom
    ellipse(612, 308, 11, 7, (244, 160, 150), 0.75)
    polygon([(578, 258), (668, 244), (640, 196), (596, 214)], (70, 104, 170))
    ellipse(640, 196, 15, 15, (244, 244, 238))
    rect(574, 248, 672, 266, (52, 80, 140))
    # scarf
    rect(584, 330, 672, 356, (214, 64, 56))
    polygon([(596, 352), (630, 352), (622, 420), (592, 408)], (190, 52, 48))
    # flipper reaching up to lens with polishing cloth + sparkles
    line(664, 372, 716, 322, 30, (26, 30, 44))
    ellipse(722, 316, 26, 20, (168, 216, 240))
    ellipse(712, 304, 16, 12, (196, 232, 250))
    line(664, 372, 716, 322, 12, (44, 50, 68))
    # other flipper holding a tiny log pencil
    line(556, 386, 516, 446, 28, (26, 30, 44))
    line(512, 450, 492, 486, 9, (244, 190, 70))
    polygon([(492, 486), (484, 502), (500, 494)], (40, 40, 48))
    # tiptoe feet on top book
    ellipse(584, 492, 30, 11, (244, 150, 52))
    ellipse(648, 492, 30, 11, (244, 150, 52))
    # sparkle stars around polished lens
    for cx, cy, s in ((700, 262, 16), (788, 282, 13), (806, 372, 15), (688, 404, 11)):
        polygon([(cx, cy - s), (cx + s * 0.28, cy - s * 0.28), (cx + s, cy),
                 (cx + s * 0.28, cy + s * 0.28), (cx, cy + s),
                 (cx - s * 0.28, cy + s * 0.28), (cx - s, cy),
                 (cx - s * 0.28, cy - s * 0.28)], (255, 246, 205), 0.95)
    # wall clock showing 3 a.m. on tower
    ellipse(682, 656, 32, 32, (244, 240, 228))
    ring(682, 656, 32, 6, (58, 44, 38))
    line(682, 656, 682, 636, 6, (40, 40, 48))
    line(682, 656, 700, 656, 6, (40, 40, 48))
    ellipse(682, 656, 5, 5, (178, 48, 48))
    # foreground vignette
    for y in range(H):
        for x in (0, W - 1):
            pass
    for i in range(90):
        a = 0.10 * (1 - i / 90)
        rect(0, i, W, i + 1, (4, 8, 24), a)
        rect(0, H - 1 - i, W, H - i, (4, 8, 24), a)


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    draw()
    data = png_bytes()
    # format gate: exactly 1024x1024 PNG, at most 1 MiB
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not PNG"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (1024, 1024), f"bad dims {w}x{h}"
    assert len(data) <= MAX_BYTES, f"too big {len(data)}"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    print(f"entry.png {w}x{h} {len(data)} bytes")


if __name__ == "__main__":
    main()
