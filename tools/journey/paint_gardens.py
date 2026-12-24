"""The king's gardens: clipped hedges and topiary, a brook and a pond with an
island, the kitchen garden, the walled rose garden, a sheep meadow, and the
first sand of the desert."""
import math

import numpy as np
from PIL import Image, ImageDraw

import art_gardens as art
import zone_gardens
from paint import C, GRASS, SAND, Scenery, blur, dilate, noise, shift, up
from sprites import BLACK, Pic, originals, shade, star_points
from worldlib import FLOOR, GAP, SOLID, spline

GRAVEL = (240, 228, 196)
PAVING = (236, 226, 206)        # the island
TILES = (244, 224, 192)         # the rose garden
EARTH = (222, 188, 142)         # the farm's
MEAD = (212, 222, 146)          # short grass, for the sheep
TRACK = (252, 241, 214)         # the desert's own way
HEDGE = art.HEDGE
STONE = art.STONE
BRICK = (196, 116, 88)
WATER = (82, 164, 218)
WOOD = art.WOOD
WHITE = art.WHITE


# ------------------------------------------------------------ plants, shaped

def tub(p, x, y, w=30, h=20, c=(196, 112, 74)):
    """A planter, seen a little from the front; (x, y) is the middle of its upper edge."""
    p.poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2 - 4, y + h), (x - w / 2 + 4, y + h)], c)
    p.box(x - w / 2 - 2, y - 3, x + w / 2 + 2, y + 3, shade(c, 1.25))
    return p


def topiary(kind, seed=0):
    """Clipped into a figure, standing in a planter."""
    w, h = 84, 116
    p = Pic(w, h)
    p.oval(14, 92, 80, 114, (0, 0, 0, 52), None)
    tub(p, 41, 90)
    top = Pic(w, h)
    if kind == "balls":
        q = art.leafy(80, 94, lambda d: (d.ellipse([12, 38, 68, 92], fill=1), d.ellipse([20, 14, 60, 50], fill=1), d.ellipse([28, 0, 52, 22], fill=1)), seed=seed)
        for y0, r in ((44, 17), (19, 10)):
            q.d.arc([40 - r, y0 - 5, 40 + r, y0 + 5], 10, 170, fill=shade(HEDGE, 0.5), width=2)
    elif kind == "cone":
        q = art.leafy(80, 94, lambda d: d.polygon([(40, 0), (45, 2), (68, 86), (60, 92), (20, 92), (12, 86), (35, 2)], fill=1), seed=seed)
    elif kind == "spiral":
        def draw(d):
            for i, (y0, r) in enumerate(((80, 27), (62, 23), (45, 18), (30, 13), (17, 8))):
                d.polygon([(40 - r, y0 + 5), (40 + r, y0 - 6), (40 + r + 1, y0 + 2), (40 + r * 0.7, y0 + 10), (40 - r * 0.7, y0 + 13), (40 - r - 1, y0 + 10)], fill=1)
            d.ellipse([34, 2, 46, 16], fill=1)
            d.rectangle([37, 8, 43, 92], fill=1)
        q = art.leafy(80, 96, draw, low=4, seed=seed)
    elif kind == "crown":
        def draw(d):
            d.polygon([(8, 82), (2, 34), (20, 52), (28, 20), (40, 46), (52, 20), (60, 52), (78, 34), (72, 82)], fill=1)
            for x, y in ((4, 32), (28, 18), (52, 18), (76, 32)):
                d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=1)
            d.rectangle([8, 76, 72, 92], fill=1)
        q = art.leafy(82, 94, draw, seed=seed)
        for x, c in ((16, art.RED), (28, art.GOLD), (40, (110, 130, 236)), (52, art.GOLD), (64, art.RED)):
            art.blossom(q, x, 78, c, 4)
        for x, y in ((4, 31), (28, 17), (52, 17), (76, 31)):
            art.blossom(q, x + 1, y, art.GOLD, 4)
    else:                                          # a sheep
        def draw(d):
            for x, y, r in ((40, 52, 26), (22, 48, 15), (58, 48, 15), (24, 66, 15), (56, 66, 15), (40, 34, 16)):
                d.ellipse([x - r, y - r, x + r, y + r], fill=1)
            for x in (26, 50):
                d.rectangle([x, 70, x + 7, 92], fill=1)
        q = art.leafy(82, 94, draw, seed=seed)
        f = art.leafy(28, 32, lambda d: d.ellipse([2, 2, 25, 29], fill=1), shade(HEDGE, 0.8), 4)
        q.paste(f, 26, 10)
        art.blossom(q, 35, 22, WHITE, 2); art.blossom(q, 46, 22, WHITE, 2)
    p.paste(q, int(41 - q.im.width / 2), 92 - q.im.height + 4)
    return p


PLANTED = [((255, 240, 60), art.GOLD), ((236, 130, 0), (240, 140, 40)), ((222, 184, 135), (246, 190, 160)), ((166, 202, 240), (206, 226, 250)),
           ((130, 130, 130), (236, 236, 240)), ((32, 128, 128), (70, 120, 214)), ((192, 128, 64), (214, 84, 70)), ((0, 0, 0), None)]


def bedded(im, k, rng):
    """One of the game's own pictures as a bed of flowers with a low hedge around."""
    im = im.crop(im.getbbox())
    w, h = int(im.width * k), int(im.height * k)
    pad = 9
    big = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    big.paste(im.resize((w, h), Image.LANCZOS), (pad, pad))
    a = np.asarray(big.split()[3]) > 110
    rgb = np.asarray(im.convert("RGBA").resize((w, h), Image.NEAREST), np.int32)
    m = a.copy()
    for _ in range(5):
        m = art.grown(m)
    q = art.bushy(m, shade(HEDGE, 0.92), 5)
    inner = Image.fromarray((a * 255).astype(np.uint8))
    soil = Image.new("RGBA", big.size, (70, 116, 58, 255))
    q.im.paste(soil, (1, 1), inner)
    q.d = ImageDraw.Draw(q.im)
    for j in range(0, h, 6):
        for i in range(0, w, 6):
            x, y = i + (j // 6 % 2) * 3 + int(rng.integers(-1, 2)), j + int(rng.integers(-1, 2))
            if not (2 <= x < w - 2 and 2 <= y < h - 2) or rgb[y, x, 3] < 128 or not a[y + pad, x + pad]:
                continue
            d = [sum((int(rgb[y, x, n]) - c[n]) ** 2 for n in range(3)) for c, _ in PLANTED]
            c = PLANTED[int(np.argmin(d))][1]
            if c is None:
                continue
            c = shade(c, rng.uniform(0.92, 1.14))
            q.d.ellipse([x + pad - 2, y + pad - 2, x + pad + 3, y + pad + 3], fill=c)
            q.d.point([(x + pad, y + pad)], fill=shade(c, 0.72))
    return q


def carpet(w, h, draw, cols, rng):
    """A picture planted in flowers: [draw] fills it with the numbers of the
    colours; every field has a line of low box around it and its own blossoms."""
    pad = 9
    im = Image.new("L", (w + 2 * pad, h + 2 * pad), 0)
    draw(ImageDraw.Draw(im), pad)
    k = np.asarray(im)
    out = k > 0
    for _ in range(5):
        out = art.grown(out)
    a = np.array(art.bushy(out, shade(HEDGE, 0.92), 5).im)
    k = np.pad(k, 1)
    edge = (k > 0) & ((np.roll(k, 1, 0) != k) | (np.roll(k, 1, 1) != k))
    for i, c in cols.items():
        a[k == i, :3] = shade(c, 0.86)
    star = [(dx, dy) for dx in range(-2, 3) for dy in range(-2, 3) if abs(dx) + abs(dy) <= 2]
    for j in range(3, k.shape[0] - 3, 7):
        for i in range(3 + (j // 7 % 2) * 4, k.shape[1] - 3, 8):
            n = int(k[j, i])
            if n == 0 or not (k[j - 2:j + 3, i - 2:i + 3] == n).all():
                continue
            c = shade(cols[n], rng.uniform(1.0, 1.22))
            for dx, dy in star:
                a[j + dy, i + dx, :3] = c
            a[j, i, :3] = shade(cols[n], 0.66)
    a[edge | np.roll(edge, 1, 1), :3] = (52, 96, 46)
    return art.picture(a)


def in_flowers(who, rng):
    """David and the king, a spear and a harp, as the gardener sees them."""
    if who == "spear":
        def draw(d, o):
            d.rectangle([o + 13, o + 34, o + 25, o + 128], fill=1)
            d.polygon([(o + 19, o), (o + 38, o + 30), (o + 25, o + 46), (o + 13, o + 46), (o, o + 30)], fill=2)
        return carpet(38, 128, draw, {1: (222, 84, 66), 2: (244, 244, 250)}, rng)
    if who == "harp":
        def draw(d, o):
            frame = [(o + 10, o + 26), (o + 38, o + 8), (o + 74, o + 26), (o + 118, o + 22), (o + 150, o + 34), (o + 152, o + 54), (o + 60, o + 164), (o + 96, o + 176), (o + 98, o + 192), (o + 8, o + 192), (o + 10, o + 176), (o + 24, o + 164)]
            d.polygon(frame, fill=1)
            inner = [(o + 36, o + 44), (o + 72, o + 46), (o + 126, o + 48), (o + 42, o + 146)]
            d.polygon(inner, fill=2)
            for i in range(3):
                x = 52 + i * 24
                d.polygon([(o + x, o + 44), (o + x + 10, o + 45), (o + x + 10, o + 135 - (x - 40) * 1.18), (o + x, o + 146 - (x - 40) * 1.18)], fill=3)
        return carpet(154, 194, draw, {1: (250, 206, 56), 2: (110, 128, 232), 3: (252, 250, 244)}, rng)
    if who == "david":
        def draw(d, o):
            d.ellipse([o, o, o + 150, o + 132], fill=1)                             # hair
            d.ellipse([o + 24, o + 30, o + 126, o + 146], fill=2)                   # face
            d.polygon([(o + 14, o + 78), (o + 20, o + 34), (o + 75, o + 12), (o + 130, o + 34), (o + 136, o + 78), (o + 108, o + 48), (o + 84, o + 66), (o + 62, o + 48), (o + 40, o + 70)], fill=1)
            for x in (54, 96):
                d.ellipse([o + x - 12, o + 74, o + x + 12, o + 102], fill=3)
                d.ellipse([o + x - 6, o + 80, o + x + 7, o + 98], fill=4)
            d.chord([o + 50, o + 92, o + 100, o + 134], 15, 165, fill=5)
        return carpet(150, 146, draw, {1: (246, 146, 40), 2: (250, 208, 164), 3: (252, 250, 244), 4: (70, 54, 84), 5: (222, 62, 66)}, rng)

    def draw(d, o):
        d.polygon([(o + 6, o + 84), (o + 14, o + 50), (o + 152, o + 50), (o + 160, o + 84), (o + 154, o + 150), (o + 118, o + 186), (o + 83, o + 198), (o + 48, o + 186), (o + 12, o + 150)], fill=1)
        d.ellipse([o + 26, o + 56, o + 140, o + 160], fill=2)                       # face
        d.polygon([(o + 26, o + 120), (o + 58, o + 124), (o + 83, o + 116), (o + 108, o + 124), (o + 140, o + 120), (o + 132, o + 160), (o + 83, o + 180), (o + 34, o + 160)], fill=1)
        for x, k in ((57, 1), (109, -1)):
            d.ellipse([o + x - 14, o + 84, o + x + 14, o + 110], fill=3)
            d.ellipse([o + x - 6 + 3 * k, o + 90, o + x + 6 + 3 * k, o + 106], fill=1)
            d.polygon([(o + x - 22 * k, o + 72), (o + x - 20 * k, o + 60), (o + x + 20 * k, o + 80), (o + x + 18 * k, o + 92)], fill=1)
        d.chord([o + 60, o + 130, o + 106, o + 166], 180, 360, fill=5)              # cross
        d.polygon([(o + 10, o + 62), (o + 2, o + 6), (o + 38, o + 34), (o + 56, o), (o + 83, o + 32), (o + 110, o), (o + 128, o + 34), (o + 164, o + 6), (o + 156, o + 62)], fill=4)
        for x in (36, 83, 130):
            d.ellipse([o + x - 8, o + 40, o + x + 8, o + 56], fill=5)
    return carpet(166, 198, draw, {1: (84, 62, 104), 2: (246, 200, 158), 3: (252, 250, 244), 4: (250, 206, 56), 5: (222, 62, 66)}, rng)


def tree(rng, r=48, c=(84, 150, 70), fruit=None, n=26):
    """A round tree top from above."""
    w = int(2 * r + 26)
    p = Pic(w, w)
    p.oval(12, 16, w - 1, w - 1, (0, 0, 0, 56), None)
    q = Pic(w, w)
    m = r + 5
    blobs = [(m, m, r * 0.72)]
    k = 11
    for i in range(k):
        a = i * 2 * math.pi / k + rng.uniform(-0.12, 0.12)
        blobs.append((m + r * 0.70 * math.cos(a), m + r * 0.70 * math.sin(a), r * rng.uniform(0.29, 0.36)))
    for x, y, b in blobs:
        q.d.ellipse([x - b, y - b, x + b, y + b], fill=shade(c, 0.80))
    q.outline()
    for f, dx, col in ((0.80, -0.06, c), (0.50, -0.16, shade(c, 1.14))):
        for i in range(9):
            a = i * 2 * math.pi / 9 + f * 3
            x, y = m + r * (dx + f * 0.62 * math.cos(a)), m + r * (dx + f * 0.62 * math.sin(a))
            b = r * f * 0.42
            q.d.ellipse([x - b, y - b, x + b, y + b], fill=col)
        b = r * f * 0.7
        q.d.ellipse([m + r * dx - b, m + r * dx - b, m + r * dx + b, m + r * dx + b], fill=col)
    for i in range(int(r * 0.9)):
        a, b = rng.uniform(0, 6.3), r * 0.9 * math.sqrt(rng.random())
        x, y = m + b * math.cos(a), m + b * math.sin(a)
        q.d.arc([x - 5, y - 3, x + 4, y + 5], 185, 320, fill=shade(c, 0.62 if (x - m) + (y - m) > rng.uniform(-r, r) else 1.42))
    if fruit:
        for i in range(n):
            a, b = i * 2.4 + rng.uniform(-0.2, 0.2), r * 0.92 * math.sqrt((i + 0.5) / n)
            x, y = m + b * math.cos(a), m + b * math.sin(a)
            s = 4 if r > 40 else 3
            q.disc(x, y, s, fruit)
            q.dot(x - 1, y - 2, shade(fruit, 1.7))
    p.paste(q, 0, 0)
    return p


def cypress(r=22):
    p = Pic(2 * r + 14, 2 * r + 14)
    p.disc(r + 8, r + 10, r, (0, 0, 0, 56), None)
    c = (52, 122, 70)
    pts = star_points(r + 3, r + 3, r + 1, r - 4, 13)
    p.poly(pts, c)
    p.poly(star_points(r + 1, r, r * 0.68, r * 0.50, 11, 0.2), shade(c, 1.20), None)
    p.poly(star_points(r, r - 2, r * 0.36, r * 0.24, 9), shade(c, 1.48), None)
    return p


def orange_tub(rng, fruit=(246, 146, 36)):
    """A clipped little orange tree in a square box, as in every palace garden."""
    p = Pic(70, 74)
    p.box(18, 24, 62, 68, (0, 0, 0, 56), None)
    p.box(11, 18, 55, 64, shade(WOOD, 0.86))
    p.box(11, 18, 55, 54, shade(WOOD, 1.16)).box(16, 23, 50, 49, (96, 70, 50))
    for x in (13, 53):
        for y in (20, 52):
            p.dot(x, y, BLACK)
    p.paste(tree(rng, 26, (82, 150, 66), fruit, 9), 1, 1)
    return p


def beds(w, h, kind, rng, gap=1):
    """A bed framed with low box, [w] x [h] pixels: rows, rings or a cross of flowers."""
    m = np.zeros((h, w), bool)
    m[2:h - 2, 2:w - 2] = True
    p = art.bushy(m, shade(HEDGE, 0.94), 5)
    f = 10
    p.d.rectangle([f, f - 1, w - f, h - f - 1], fill=(104, 78, 58), outline=(54, 96, 46))
    cols = {"rose": [art.RED, art.PINK, WHITE], "sun": [art.GOLD, (244, 150, 48), WHITE], "sea": [(110, 128, 232), WHITE, (176, 116, 222)],
            "mix": [art.RED, art.GOLD, (124, 116, 228), WHITE, art.PINK]}[kind]
    for j, y in enumerate(range(f + 5, h - f - 4, 8)):
        for i, x in enumerate(range(f + 5 + (j % 2) * 4, w - f - 4, 8)):
            u, v = abs(x - w / 2) / w, abs(y - h / 2) / h
            c = cols[int(max(u, v) * 2 * len(cols) * 0.999) % len(cols)]
            p.d.ellipse([x - 4, y - 3, x + 4, y + 5], fill=(62, 122, 56))
            art.blossom(p, x + int(rng.integers(-1, 2)), y, shade(c, rng.uniform(0.94, 1.1)), 3)
    return p


# ------------------------------------------------------ stone, wood, people

def fountain():
    """The basin; the water that plays in it is a sprite."""
    p = Pic(150, 150)
    p.disc(77, 80, 68, (0, 0, 0, 50), None)
    p.disc(73, 73, 68, shade(STONE, 0.72))
    p.disc(73, 70, 68, STONE)
    for i in range(16):
        a = i * math.pi / 8
        p.line([(73 + 56 * math.cos(a), 70 + 56 * math.sin(a)), (73 + 67 * math.cos(a), 70 + 67 * math.sin(a))], shade(STONE, 0.72))
    p.d.arc([8, 5, 138, 135], 180, 290, fill=shade(STONE, 1.6), width=2)
    p.disc(73, 70, 55, shade(WATER, 0.72)).disc(73, 73, 52, WATER, None)
    for r in (44, 34):
        p.d.arc([73 - r, 73 - r, 73 + r, 73 + r], 20, 90, fill=shade(WATER, 1.5), width=2)
        p.d.arc([73 - r, 73 - r, 73 + r, 73 + r], 200, 260, fill=shade(WATER, 1.5), width=2)
    for x, y in ((40, 58), (104, 92), (92, 42)):                 # coins, for luck
        p.disc(x, y, 3, art.GOLD)
    p.disc(73, 72, 23, shade(STONE, 0.72)).disc(73, 69, 23, STONE).disc(73, 69, 16, shade(WATER, 1.25))
    return p


def bench():
    p = Pic(88, 40)
    p.box(8, 22, 84, 38, (0, 0, 0, 50), None)
    for x in (9, 74):
        p.box(x, 4, x + 6, 33, shade(STONE, 0.8))
    p.box(4, 2, 83, 10, shade(WOOD, 1.0)).box(4, 14, 83, 21, shade(WOOD, 1.25)).box(4, 22, 83, 28, shade(WOOD, 1.1))
    return p


def barrow():
    """The gardener, hard at work."""
    p = Pic(132, 84)
    p.oval(14, 34, 126, 82, (0, 0, 0, 52), None)
    c = (92, 138, 160)
    p.line([(100, 34), (128, 26)], BLACK, 6).line([(100, 34), (127, 26)], shade(WOOD, 0.9), 4)
    p.line([(100, 54), (128, 58)], BLACK, 6).line([(100, 54), (127, 58)], shade(WOOD, 0.9), 4)
    p.oval(3, 34, 21, 56, (70, 66, 70)).oval(8, 39, 16, 51, (170, 166, 160))
    p.poly([(16, 26), (104, 22), (100, 68), (24, 66)], shade(c, 0.72))
    p.poly([(16, 22), (104, 18), (100, 60), (24, 58)], c)
    p.poly([(24, 27), (97, 24), (94, 54), (30, 53)], shade(c, 0.55))
    # he lies in it: hat, tunic, legs over the edge
    p.poly([(46, 24), (82, 26), (84, 52), (46, 54)], (228, 218, 190))
    p.line([(60, 26), (62, 53)], (190, 176, 140)).line([(72, 26), (73, 52)], (190, 176, 140))
    p.box(54, 24, 58, 54, (150, 70, 60))
    for y in (31, 45):
        p.poly([(80, y - 5), (108, y - 7), (109, y + 2), (80, y + 5)], art.SKIN)
        p.oval(104, y - 9, 116, y + 3, shade(WOOD, 0.8))
    p.oval(24, 24, 52, 54, art.SKIN)
    p.oval(17, 19, 55, 58, (236, 204, 116)).oval(26, 28, 46, 48, (246, 220, 140))
    p.d.arc([26, 28, 46, 48], 0, 360, fill=(196, 74, 60), width=3)
    p.oval(56, 32, 70, 44, art.SKIN)                # hands on the belly
    return p


def statue():
    """The king in marble. The pigeons love him."""
    p = Pic(96, 150)
    p.oval(14, 130, 94, 149, (0, 0, 0, 52), None)
    m, d = (238, 236, 230), (196, 194, 190)
    p.box(12, 112, 80, 142, shade(STONE, 0.86)).box(8, 106, 84, 114, STONE).box(8, 138, 84, 144, STONE)
    p.box(30, 120, 62, 134, art.GOLD).line([(36, 125), (56, 125)], (150, 110, 30)).line([(36, 129), (52, 129)], (150, 110, 30))
    p.poly([(28, 106), (32, 58), (60, 58), (66, 106)], m)
    for x0, x1 in ((40, 38), (47, 47), (53, 56)):
        p.line([(x0, 70), (x1, 104)], d, 2)
    p.box(32, 78, 62, 83, d)
    p.line([(60, 62), (74, 72)], BLACK, 11).line([(60, 62), (74, 72)], m, 9)
    p.line([(33, 62), (24, 80), (32, 88)], BLACK, 11).line([(33, 62), (24, 80), (32, 88)], m, 9)
    p.box(74, 24, 77, 106, d).poly([(75.5, 6), (81, 21), (75.5, 27), (70, 21)], m)
    p.disc(46, 44, 14, m)
    p.poly([(34, 48), (58, 48), (54, 64), (46, 68), (38, 64)], d)
    p.dot(41, 43, BLACK).dot(51, 43, BLACK).dot(41, 42, BLACK).dot(51, 42, BLACK).line([(42, 52), (50, 52)], BLACK)
    p.poly([(31, 38), (30, 24), (38, 31), (46, 21), (54, 31), (62, 24), (61, 38)], m)
    for x, y0, y1 in ((36, 34, 44), (57, 58, 74), (40, 62, 68)):
        p.line([(x, y0), (x, y1)], (255, 255, 255), 3)
    p.poly([(50, 14), (66, 18), (58, 22)], (140, 146, 166)).oval(38, 8, 56, 23, (170, 176, 194))
    p.disc(38, 7, 6, (140, 146, 166)).poly([(33, 6), (27, 8), (33, 10)], (246, 180, 60)).dot(37, 6, BLACK)
    p.line([(46, 23), (46, 26)], (220, 90, 80), 2).line([(50, 23), (50, 26)], (220, 90, 80), 2)
    return p


def spade():
    p = Pic(26, 74)
    p.box(11, 4, 14, 48, WOOD).box(6, 2, 19, 6, shade(WOOD, 0.85))
    p.poly([(5, 46), (20, 46), (20, 62), (12, 71), (5, 62)], (168, 174, 184))
    p.line([(8, 49), (8, 61)], (222, 226, 232), 2)
    return p


def molehill(rng):
    p = Pic(50, 40)
    p.oval(6, 12, 48, 38, (0, 0, 0, 46), None)
    p.poly([(4, 32), (9, 19), (17, 10), (27, 7), (36, 13), (43, 24), (45, 33), (34, 37), (14, 37)], (134, 94, 62))
    p.poly([(12, 26), (18, 14), (27, 10), (33, 15), (28, 24), (18, 28)], (166, 120, 80), None)
    for _ in range(9):
        x, y = rng.uniform(9, 40), rng.uniform(16, 35)
        p.disc(x, y, 2, (104, 70, 46), None)
    return p


def keep_off():
    """No feet on the king's grass."""
    p = Pic(56, 78)
    p.oval(18, 68, 48, 77, (0, 0, 0, 52), None)
    p.box(25, 44, 29, 73, WOOD)
    p.disc(27, 26, 24, (216, 44, 44)).disc(27, 26, 18, (252, 250, 244))
    f = (70, 52, 44)
    p.d.ellipse([21, 23, 31, 41], fill=f)
    p.d.ellipse([20, 16, 34, 30], fill=f)
    for i, (x, y) in enumerate(((20, 13), (24, 10), (28, 10), (32, 12), (35, 15))):
        p.d.ellipse([x - 2, y - 2, x + 1, y + 1], fill=f)
    p.line([(13, 13), (41, 39)], BLACK, 8).line([(13, 13), (41, 39)], (216, 44, 44), 6)
    p.d.arc([5, 4, 49, 48], 0, 360, fill=(216, 44, 44), width=4)
    p.d.ellipse([3, 2, 51, 50], outline=BLACK)
    return p


def footprints(n=7):
    """Somebody could not read."""
    p = Pic(40, 26 * n)
    for i in range(n):
        x, y = (11 if i % 2 else 27), 26 * n - 20 - i * 24
        c = (92, 150, 68)
        p.d.ellipse([x - 4, y - 5, x + 4, y + 5], fill=c)
        p.d.ellipse([x - 3, y + 4, x + 3, y + 13], fill=c)
        for k in range(4):
            p.d.ellipse([x - 5 + k * 3, y - 9 + abs(k - 1), x - 3 + k * 3, y - 7 + abs(k - 1)], fill=c)
    return p


def pole():
    """Holds a washing line."""
    p = Pic(20, 104)
    p.oval(4, 94, 19, 103, (0, 0, 0, 52), None)
    p.box(7, 6, 12, 99, WOOD).disc(9, 6, 5, shade(WOOD, 1.2))
    p.line([(8, 12), (8, 96)], shade(WOOD, 1.35))
    return p


def pavilion():
    """An eight-sided roof with stripes, its floor beneath."""
    w, h = 214, 176
    p = Pic(w, h)
    cx, cy, rx, ry = 104, 84, 91, 66
    ring = lambda k, dy=0: [(cx + rx * k * math.cos(math.pi / 8 + i * math.pi / 4), cy + dy + ry * k * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
    p.poly([(x + 6, y + 14) for x, y in ring(1.0)], (0, 0, 0, 56), None)
    p.poly(ring(1.0, 10), (170, 40, 52))
    a, b = ring(1.0), ring(1.0, 10)
    for i in range(8):                               # the valance hangs over the edge
        x0, y0, x1, y1 = *a[i], *a[(i + 1) % 8]
        for k in range(4):
            u, v = k / 4, (k + 1) / 4
            p.poly([(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u), (x0 + (x1 - x0) * v, y0 + (y1 - y0) * v),
                    (x0 + (x1 - x0) * v, y0 + (y1 - y0) * v + 8), (x0 + (x1 - x0) * (u + v) / 2, y0 + (y1 - y0) * (u + v) / 2 + 13),
                    (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + 8)], art.GOLD if k % 2 else (216, 60, 66))
    n = 32
    for i in range(n):
        t0, t1 = i * 2 * math.pi / n + math.pi / 8, (i + 1) * 2 * math.pi / n + math.pi / 8

        def at(t):
            side = math.pi / 4
            k = math.cos(side / 2) / math.cos((t - math.pi / 8) % side - side / 2)
            return cx + rx * k * math.cos(t), cy + ry * k * math.sin(t)
        lit = 1.0 + 0.10 * math.cos((t0 + t1) / 2 + 2.3)
        c = (216, 60, 66) if i % 2 else (250, 240, 220)
        p.d.polygon([(cx, cy - 12), at(t0), at(t1)], fill=shade(c, lit if lit <= 1 else 1 + (lit - 1) * 2))
    for q in a:
        p.line([(cx, cy - 12), q], shade((216, 60, 66), 0.55))
    p.poly(a, None)
    p.poly([(cx + (x - cx) * 0.30, cy - 12 + (y - cy) * 0.30) for x, y in a], art.GOLD)
    p.disc(cx, cy - 14, 9, shade(art.GOLD, 1.4))
    return p


def lily(rng, flower=None, r=15):
    p = Pic(2 * r + 6, 2 * r + 6)
    c = [(74, 156, 92), (92, 170, 96), (62, 142, 88)][int(rng.integers(0, 3))]
    a = int(rng.integers(0, 360))
    p.d.pieslice([2, 2, 2 * r + 2, 2 * r + 2], a, a + 325, fill=c, outline=BLACK)
    p.d.pieslice([5, 5, 2 * r - 1, 2 * r - 1], a + 10, a + 200, fill=shade(c, 1.18))
    for i in range(5):
        t = math.radians(a + 40 + i * 62)
        p.line([(r + 2, r + 2), (r + 2 + r * 0.8 * math.cos(t), r + 2 + r * 0.8 * math.sin(t))], shade(c, 0.76))
    if flower:
        x, y = r + 3, r + 1
        for i in range(8):
            t = i * math.pi / 4
            p.oval(x + 7 * math.cos(t) - 4, y + 7 * math.sin(t) - 4, x + 7 * math.cos(t) + 4, y + 7 * math.sin(t) + 4, flower)
        p.disc(x, y, 5, shade(flower, 1.3), None).disc(x, y, 3, art.GOLD, None)
    return p


def reeds(rng, n=9):
    p = Pic(54, 58)
    c = (88, 146, 66)
    for i in range(n):
        x = 10 + i * 34 / n
        h, lean = rng.uniform(24, 46), (i - n / 2) * 1.7 + rng.uniform(-2, 2)
        p.line(art.curve((x, 55), (x + lean * 0.3, 55 - h * 0.6), (x + lean, 55 - h)), BLACK, 5)
        p.line(art.curve((x, 55), (x + lean * 0.3, 55 - h * 0.6), (x + lean, 55 - h)), shade(c, [0.8, 1.05, 1.25][i % 3]), 3)
    for x, y in ((18, 12), (32, 6), (41, 17)):
        p.line([(x, y + 10), (x, 50)], shade(c, 0.6), 2)
        p.oval(x - 3, y - 4, x + 3, y + 12, (136, 84, 48))
    return p


def rock(rng, w=34, h=28, c=(178, 172, 160)):
    p = Pic(w + 8, h + 9)
    n = 8
    a0 = rng.uniform(0, 6)
    pts = [(w / 2 + 2 + w / 2 * k * math.cos(a0 + i * 2 * math.pi / n), h / 2 + 2 + h / 2 * k * math.sin(a0 + i * 2 * math.pi / n))
           for i, k in enumerate(rng.uniform(0.84, 1.0, n))]
    cx, cy = w / 2 + 2, h / 2 + 2
    p.poly([(x + 4, y + 5) for x, y in pts], (0, 0, 0, 50), None)
    p.poly(pts, shade(c, 0.78))
    p.poly([(cx + (x - cx) * 0.74 - w * 0.06, cy + (y - cy) * 0.68 - h * 0.10) for x, y in pts], c, None)
    p.poly([(cx + (x - cx) * 0.40 - w * 0.12, cy + (y - cy) * 0.36 - h * 0.18) for x, y in pts], shade(c, 1.4), None)
    return p


def rowboat(c=(190, 74, 62)):
    """The king's own, moored."""
    p = Pic(60, 116)
    hull = [(28, 3), (44, 22), (50, 56), (44, 96), (36, 109), (20, 109), (12, 96), (6, 56), (12, 22)]
    p.poly([(x + 5, y + 5) for x, y in hull], (20, 60, 110, 90), None)
    p.poly(hull, c)
    p.poly([(28 + (x - 28) * 0.78, 56 + (y - 56) * 0.86) for x, y in hull], shade(WOOD, 0.8))
    for y in (30, 56, 82):
        p.box(13, y, 43, y + 8, shade(WOOD, 1.25))
    p.line([(22, 14), (52, 78)], BLACK, 5).line([(22, 14), (52, 78)], shade(WOOD, 1.35), 3)
    p.poly([(47, 72), (56, 78), (57, 96), (52, 94)], shade(WOOD, 1.35))
    q = Pic(26, 20)                                  # a crown on the bow, of course
    q.poly([(3, 17), (1, 5), (7, 10), (12, 2), (17, 10), (23, 5), (21, 17)], art.GOLD)
    p.paste(q, 16, 10)
    return p


def lion():
    """Two of them guard the button."""
    p = Pic(48, 54)
    p.box(8, 38, 45, 52, (0, 0, 0, 50), None)
    p.box(4, 34, 41, 49, shade(STONE, 0.84)).box(2, 30, 43, 37, STONE)
    c = (240, 206, 120)
    p.oval(9, 20, 36, 36, c)
    for i in range(12):
        a = i * math.pi / 6
        p.d.ellipse([22.5 + 13 * math.cos(a) - 5, 15 + 12 * math.sin(a) - 5, 22.5 + 13 * math.cos(a) + 5, 15 + 12 * math.sin(a) + 5], fill=(196, 126, 54))
    p.d.ellipse([10, 3, 35, 27], fill=(196, 126, 54))
    p.disc(22.5, 15, 10, c)
    p.dot(18, 13, BLACK).dot(18, 14, BLACK).dot(27, 13, BLACK).dot(27, 14, BLACK)
    p.poly([(20, 17), (25, 17), (22.5, 20)], (120, 60, 50)).line([(18, 22), (22, 21), (27, 22)], BLACK)
    for x in (12, 27):
        p.oval(x, 29, x + 7, 35, shade(c, 1.2))
    return p


def pile(c=None):
    """The head of a post, from above; with a ribbon in the colour of its button."""
    p = Pic(26, 34)
    if c:
        p.oval(4, 20, 25, 33, (0, 0, 0, 56), None)
        p.box(5, 10, 19, 26, shade(WOOD, 0.8)).box(5, 15, 19, 21, c)
        p.oval(5, 4, 19, 16, shade(WOOD, 1.35)).oval(9, 7, 15, 13, None, shade(WOOD, 0.8))
    else:
        p.oval(1, 9, 23, 27, (188, 224, 244, 190), None).oval(3, 11, 21, 25, WATER, None)
        p.box(6, 10, 18, 19, shade(WOOD, 0.66)).oval(6, 5, 18, 14, shade(WOOD, 1.1)).oval(9, 7, 15, 12, None, shade(WOOD, 0.7))
    return p


# ---------------------------------------------------------- the kitchen garden

def cabbage(rng, c=(140, 196, 120)):
    p = Pic(38, 38)
    a0 = rng.uniform(0, 1)
    for r, k in ((12, 0.80), (8, 1.0), (4, 1.22)):
        for i in range(7):
            a = a0 + i * 2 * math.pi / 7 + r * 0.05
            x, y = 18 + r * math.cos(a), 18 + r * math.sin(a)
            p.oval(x - 5, y - 5, x + 5, y + 5, shade(c, k), shade(c, 0.45))
    p.disc(18, 18, 4, shade(c, 1.4), shade(c, 0.6))
    return p


def carrot(rng):
    p = Pic(26, 34)
    for i in range(5):
        a = -math.pi / 2 + (i - 2) * 0.34
        p.line([(12, 20), (12 + 15 * math.cos(a), 20 + 15 * math.sin(a))], (52, 108, 48), 4)
        p.line([(12, 20), (12 + 14 * math.cos(a), 20 + 14 * math.sin(a))], (104, 178, 74), 2)
    p.oval(6, 18, 18, 30, (244, 132, 40))
    p.line([(9, 24), (14, 24)], (200, 96, 24))
    return p


def pumpkin(rng, r=15):
    p = Pic(2 * r + 12, 2 * r + 12)
    c = (240, 142, 38)
    p.oval(6, 10, 2 * r + 10, 2 * r + 9, (0, 0, 0, 50), None)
    p.oval(2, 6, 2 * r + 4, 2 * r + 4, c)
    for k in (0.62, 0.22):
        p.d.ellipse([r + 3 - r * k, 6, r + 3 + r * k, 2 * r + 4], outline=shade(c, 0.70))
    p.line([(r + 2, 10), (r + 5, 2)], BLACK, 6).line([(r + 2, 10), (r + 5, 3)], (104, 140, 60), 4)
    return p


def bean_pole(rng, fruit=(222, 52, 48)):
    """What a spear is good for."""
    p = Pic(40, 92)
    p.oval(12, 82, 38, 91, (0, 0, 0, 50), None)
    p.box(18, 16, 21, 86, (192, 128, 64))
    p.poly([(19.5, 1), (24, 13), (19.5, 18), (15, 13)], (206, 206, 212))
    for i in range(9):
        y = 24 + i * 7
        x = 20 + (9 if i % 2 else -9) * (0.6 + 0.4 * rng.random())
        p.oval(x - 6, y - 4, x + 6, y + 5, (96, 164, 70), (44, 92, 40))
    for i in range(6):
        x, y = 20 + (10 if i % 2 else -9), 30 + i * 9 + int(rng.integers(-2, 3))
        p.disc(x, y, 4, fruit)
        p.dot(x - 1, y - 2, shade(fruit, 1.7))
    return p


def soil(w, h):
    """A plot: furrows in dark earth."""
    p = Pic(w, h)
    p.box(0, 0, w - 1, h - 1, (142, 98, 66))
    for y in range(9, h - 4, 16):
        p.d.rectangle([4, y, w - 5, y + 5], fill=(120, 80, 54))
    p.line([(1, 1), (w - 2, 1)], (170, 124, 86), 2)
    return p


def watering_can():
    p = Pic(58, 46)
    c = (96, 148, 172)
    p.oval(14, 30, 48, 45, (0, 0, 0, 50), None)
    p.line([(14, 28), (4, 14)], BLACK, 7).line([(14, 28), (4, 14)], shade(c, 0.9), 5)
    p.oval(0, 8, 9, 17, shade(c, 1.2))
    p.d.arc([28, 6, 56, 34], 260, 100, fill=BLACK, width=5)
    p.d.arc([29, 7, 55, 33], 260, 100, fill=shade(c, 0.8), width=3)
    p.box(14, 16, 40, 38, c).oval(14, 11, 40, 21, shade(c, 0.6))
    p.line([(18, 22), (18, 34)], shade(c, 1.4), 2)
    return p


def basket(rng, what=(222, 52, 48)):
    p = Pic(44, 40)
    p.oval(6, 16, 42, 38, (0, 0, 0, 50), None)
    c = (204, 160, 98)
    p.oval(3, 10, 38, 35, shade(c, 0.8)).oval(3, 5, 38, 28, c).oval(7, 8, 34, 25, shade(c, 0.5))
    for x, y in ((14, 14), (22, 12), (29, 15), (18, 20), (26, 20)):
        p.disc(x, y, 5, what).dot(x - 1, y - 2, shade(what, 1.7))
    return p


def hive():
    """A straw skep."""
    p = Pic(50, 54)
    c = (228, 184, 96)
    p.oval(8, 34, 49, 53, (0, 0, 0, 50), None)
    p.box(4, 42, 44, 48, WOOD)
    p.poly([(8, 43), (7, 30), (11, 17), (18, 8), (24, 5), (30, 8), (37, 17), (41, 30), (40, 43)], c)
    for i, y in enumerate((13, 20, 27, 34)):
        q = (9, 13, 16, 17)[i]
        p.d.arc([24 - q, y - 3, 24 + q, y + 5], 10, 170, fill=shade(c, 0.66), width=2)
    p.oval(20, 34, 28, 42, (60, 40, 30))
    return p


# ------------------------------------------------------------ the rose garden

def climber(w, h, rng, c=art.RED, n=None):
    """Roses that climb a wall."""
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    for i in range(int(w * h / 330) + 3):
        x, y = rng.uniform(9, w - 9), rng.uniform(8, h - 8)
        r = rng.uniform(6, 10)
        d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=1)
    p = art.bushy(np.asarray(m) > 0, (76, 142, 66), 3, int(rng.integers(0, 9)))
    a = np.asarray(p.im)[..., 3] > 0
    for _ in range(n or int(w * h / 190)):
        x, y = int(rng.integers(6, w - 6)), int(rng.integers(6, h - 6))
        if a[y - 3:y + 4, x - 3:x + 4].all():
            p.disc(x, y, 4, c, shade(c, 0.45)).dot(x, y, shade(c, 0.6)).dot(x - 1, y - 1, shade(c, 1.5))
    return p


def mound(w, h, rng, c=art.RED):
    """A rose bush as wide as a bed."""
    ys, xs = np.mgrid[0:h, 0:w]
    m = ((xs - w / 2) / (w / 2 - 3)) ** 4 + ((ys - h / 2) / (h / 2 - 3)) ** 4 < 1
    p = art.bushy(m, (76, 142, 66), 5, int(rng.integers(0, 9)))
    n = 0
    for y in range(11, h - 8, 13):
        for x in range(12 + n % 2 * 9, w - 8, 18):
            u, v = x + int(rng.integers(-2, 3)), y + int(rng.integers(-2, 3))
            q = c if rng.random() < 0.8 else shade(c, 1.35)
            p.disc(u, v, 5, q, shade(q, 0.5)).dot(u, v, shade(q, 0.6)).dot(u - 2, v - 1, shade(q, 1.4)).dot(u - 1, v - 2, shade(q, 1.4))
        n += 1
    return p


def sundial():
    p = Pic(88, 88)
    p.disc(47, 50, 38, (0, 0, 0, 50), None)
    p.disc(43, 45, 38, shade(STONE, 0.72)).disc(43, 42, 38, STONE).disc(43, 42, 29, shade(STONE, 1.45))
    for i in range(12):
        a = i * math.pi / 6
        k = 21 if i % 3 else 18
        p.line([(43 + k * math.cos(a), 42 + k * math.sin(a)), (43 + 26 * math.cos(a), 42 + 26 * math.sin(a))], (80, 70, 60), 2 if i % 3 else 3)
    p.poly([(43, 42), (66, 58), (52, 62)], (150, 140, 120), None)
    p.poly([(40, 40), (46, 40), (43, 18)], art.GOLD)
    p.disc(43, 42, 4, shade(art.GOLD, 0.8))
    return p


def greenhouse(w=150, h=106):
    """Glass, with something rather large growing in it."""
    p = Pic(w + 10, h + 12)
    p.box(9, 12, w + 8, h + 10, (0, 0, 0, 50), None)
    p.box(2, 4, w, h + 2, (232, 238, 232))
    for i in range(5):
        for j in range(3):
            x, y = 8 + i * (w - 12) / 5, 10 + j * (h - 12) / 3
            p.box(x, y, x + (w - 12) / 5 - 4, y + (h - 12) / 3 - 4, (158, 214, 206), (120, 150, 146))
    g = (74, 148, 78)
    for x, y, r in ((40, 40, 15), (62, 60, 18), (90, 42, 14), (112, 66, 16), (30, 74, 11), (84, 76, 12)):
        p.disc(x, y, r, (*g, 150), None)
    for x, y in ((38, 38), (62, 58), (112, 64), (90, 40), (84, 78)):
        p.disc(x, y, 5, (228, 70, 80, 220), None)
    for i in range(5):
        for j in range(3):
            x, y = 8 + i * (w - 12) / 5, 10 + j * (h - 12) / 3
            p.line([(x + 4, y + (h - 12) / 3 - 10), (x + 15, y + 4)], (236, 250, 248), 2)
    p.box(w // 2 - 3, 4, w // 2 + 3, h + 2, (250, 252, 250))
    return p


def pergola(w, h, rng):
    """Beams with a vine on them, and its grapes."""
    p = Pic(w + 12, h + 14)
    p.box(10, 12, w + 10, h + 12, (0, 0, 0, 44), None)
    for x in (6, w - 14):
        p.box(x, 0, x + 9, h, shade(WOOD, 0.9))
    for y in range(6, h - 6, 24):
        p.box(0, y, w, y + 8, shade(WOOD, 1.15))
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    for i in range(int(w * h / 520)):
        x, y, r = rng.uniform(8, w - 8), rng.uniform(6, h - 8), rng.uniform(6, 11)
        d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=1)
    q = art.bushy(np.asarray(m) > 0, (116, 172, 74), 3, 4)
    p.paste(q, 0, 0)
    for i in range(int(w * h / 2300) + 1):
        x, y = rng.uniform(14, w - 14), rng.uniform(12, h - 22)
        for dx, dy in ((-4, 0), (0, 0), (4, 0), (-2, 4), (2, 4), (0, 8)):
            p.disc(x + dx, y + dy, 3, (124, 74, 170), (62, 34, 92))
        p.dot(x - 4, y - 1, WHITE)
    return p


def ladder(h=92):
    p = Pic(34, h)
    for x in (5, 25):
        p.box(x, 1, x + 4, h - 3, shade(WOOD, 1.2))
    for y in range(9, h - 8, 13):
        p.box(9, y, 25, y + 3, shade(WOOD, 1.35))
    return p


# ----------------------------------------------------------------- the meadow

def hay(rng, w=66, h=52):
    p = Pic(w + 8, h + 8)
    c = (236, 200, 104)
    p.box(8, 10, w + 6, h + 6, (0, 0, 0, 50), None)
    p.box(2, 3, w, h, shade(c, 0.80)).box(2, 3, w, h - 12, c)
    for _ in range(44):
        x, y = rng.uniform(5, w - 10), rng.uniform(5, h - 4)
        p.line([(x, y), (x + rng.uniform(4, 9), y + rng.uniform(-3, 3))], shade(c, [0.74, 1.4][int(rng.integers(0, 2))]))
    for x in (w * 0.28, w * 0.72):
        p.line([(x, 3), (x, h)], (150, 104, 56), 3)
    return p


def trough():
    """Fresh greens: that is what a sheep goes for."""
    p = Pic(56, 44)
    p.box(8, 12, 54, 42, (0, 0, 0, 50), None)
    p.box(2, 6, 50, 38, shade(WOOD, 0.75)).box(2, 6, 50, 30, shade(WOOD, 1.1)).box(7, 10, 45, 27, (84, 60, 42))
    for i in range(12):
        x, y = 11 + (i % 6) * 6, 13 + (i // 6) * 8 + i % 2 * 2
        p.oval(x - 4, y - 3, x + 4, y + 4, (128 + i % 3 * 16, 196, 84), (60, 116, 46))
    p.disc(16, 16, 3, (244, 132, 40)).disc(34, 21, 3, (244, 132, 40)).disc(26, 13, 3, (222, 52, 48))
    return p


def kennel():
    p = Pic(72, 74)
    p.box(12, 18, 68, 72, (0, 0, 0, 50), None)
    c = (178, 82, 62)
    p.box(8, 40, 60, 66, shade(WOOD, 1.1))
    p.poly([(2, 42), (10, 6), (58, 6), (66, 42)], c)
    p.line([(34, 6), (34, 42)], shade(c, 0.6), 2)
    for y in (16, 26, 36):
        p.line([(8 - (y - 16) * 0.2, y), (60 + (y - 16) * 0.2, y)], shade(c, 0.7))
    p.d.pieslice([22, 46, 46, 84], 180, 360, fill=(50, 34, 28), outline=BLACK)
    p.d.rectangle([23, 62, 45, 66], fill=(50, 34, 28))
    return p


def sack():
    """Flour."""
    p = Pic(30, 34)
    c = (236, 222, 186)
    p.oval(6, 20, 29, 33, (0, 0, 0, 50), None)
    p.poly([(4, 29), (3, 16), (8, 9), (19, 9), (24, 16), (23, 29), (14, 31)], c)
    p.poly([(9, 9), (6, 3), (13, 5), (21, 3), (18, 9)], shade(c, 0.9)).line([(8, 10), (19, 10)], (150, 104, 56), 2)
    p.line([(8, 18), (8, 26)], shade(c, 1.6), 2)
    return p


def millhouse(rng):
    """White walls and a blue roof; the wheel at its foot is a sprite."""
    w, h = 158, 136
    p = Pic(w + 10, h + 6)
    p.box(14, 40, w + 6, h + 2, (0, 0, 0, 50), None)
    c, r = (240, 230, 206), (98, 136, 184)
    p.box(10, 62, w - 10, h - 2, c)
    for y in range(74, h - 6, 12):                          # a few stones show
        for x in range(16 + (y // 12 % 2) * 12, w - 24, 34):
            if rng.random() < 0.45:
                p.d.rectangle([x, y, x + 13, y + 6], outline=shade(c, 0.80))
    p.poly([(2, 66), (20, 6), (w - 20, 6), (w - 2, 66)], r)
    for k, y in enumerate((18, 30, 42, 54)):                # shingles
        i = 18 * (66 - y) / 60
        p.line([(3 + i, y), (w - 3 - i, y)], shade(r, 0.72))
        for x in range(int(8 + i + k % 2 * 9), int(w - 8 - i), 18):
            p.line([(x, y), (x, y + 11)], shade(r, 0.72))
    p.line([(21, 8), (w - 21, 8)], shade(r, 1.6), 2)
    p.box(w - 50, 0, w - 36, 22, (196, 176, 150)).box(w - 53, -3, w - 33, 4, (214, 196, 170))
    p.box(w - 54, 88, w - 28, h - 2, (128, 82, 50)).dot(w - 33, 112, art.GOLD).dot(w - 33, 113, art.GOLD).dot(w - 34, 112, art.GOLD)
    p.box(66, 78, 88, 96, (110, 176, 214)).line([(77, 78), (77, 96)], BLACK).line([(66, 87), (88, 87)], BLACK)
    p.box(63, 96, 91, 100, shade(WOOD, 1.2))
    for i, x in enumerate((67, 74, 81, 87)):
        art.blossom(p, x, 95, [art.RED, WHITE, art.PINK, art.GOLD][i], 3)
    return p


def culvert():
    """Where the brook goes under the garden's wall."""
    p = Pic(30, 154)
    p.box(2, 2, 27, 151, shade(STONE, 0.9))
    p.box(7, 9, 27, 144, (38, 66, 98), None)
    for y in range(16, 142, 16):
        p.line([(7, y), (26, y)], BLACK, 5).line([(7, y), (26, y)], (120, 126, 138), 3)
    p.line([(7, 9), (7, 144)], BLACK).line([(7, 9), (27, 9)], BLACK).line([(7, 144), (27, 144)], BLACK)
    for y in (2, 151):
        p.line([(3, y + (1 if y == 2 else -1)), (26, y + (1 if y == 2 else -1))], shade(STONE, 1.5))
    return p


def millstone():
    """Worn out, and leaning at the wall."""
    p = Pic(56, 58)
    c = (190, 186, 176)
    p.oval(8, 40, 55, 57, (0, 0, 0, 50), None)
    p.oval(6, 4, 52, 52, shade(c, 0.66)).oval(2, 2, 48, 50, c)
    for i in range(12):
        a = i * math.pi / 6 + 0.1
        p.line([(25 + 9 * math.cos(a), 26 + 9 * math.sin(a)), (25 + 21 * math.cos(a), 26 + 22 * math.sin(a))], shade(c, 0.76), 2)
    p.d.arc([4, 4, 46, 48], 170, 290, fill=shade(c, 1.6), width=2)
    p.disc(25, 26, 7, (74, 66, 60))
    p.line([(36, 5), (31, 14), (35, 19)], shade(c, 0.5), 1)
    return p


def sheep_sign():
    """Here is a place for a sheep."""
    p = Pic(44, 66)
    p.oval(16, 56, 42, 65, (0, 0, 0, 52), None)
    p.box(19, 36, 23, 61, WOOD)
    c = (52, 104, 206)
    p.box(2, 2, 40, 42, c).d.rectangle([4, 4, 38, 40], outline=WHITE)
    for x, y, r in ((21, 25, 9), (13, 22, 6), (29, 22, 6), (14, 29, 6), (28, 29, 6), (21, 18, 7), (21, 32, 6)):
        p.d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE)
    for k in (-1, 1):
        p.d.ellipse([21 + k * 7 - 3, 9, 21 + k * 7 + 3, 13], fill=(52, 46, 52))
    p.d.ellipse([16, 7, 26, 19], fill=(52, 46, 52))
    p.dot(19, 11, WHITE).dot(23, 11, WHITE)
    return p


def sunflower(rng, r=16):
    p = Pic(2 * r + 12, 2 * r + 44)
    x, y = r + 5, r + 4
    p.oval(x - 8, 2 * r + 34, x + 14, 2 * r + 43, (0, 0, 0, 50), None)
    p.line([(x, y), (x + 1, 2 * r + 38)], BLACK, 6).line([(x, y), (x + 1, 2 * r + 38)], (92, 158, 66), 4)
    for k, v in ((-1, 2 * r + 16), (1, 2 * r + 24)):
        p.poly([(x, v + 5), (x + k * 6, v - 3), (x + k * 14, v - 4), (x + k * 9, v + 5)], (104, 172, 72))
    p.poly(star_points(x, y, r + 1, r * 0.68, 13, rng.uniform(0, 0.4)), (250, 202, 48))
    p.disc(x, y, r * 0.50, (122, 78, 42)).disc(x - 1, y - 1, r * 0.26, (158, 106, 60), None)
    return p


def hut():
    """A shepherd's hut with a green roof."""
    w, h = 150, 128
    p = Pic(w + 10, h + 12)
    p.box(12, 16, w + 6, h + 10, (0, 0, 0, 50), None)
    c = (232, 214, 176)
    p.box(8, 80, w - 8, h + 2, c)
    for x in range(18, w - 12, 22):
        p.line([(x, 82), (x, h)], shade(c, 0.82))
    q = art.leafy(w, 90, lambda d: d.polygon([(2, 86), (14, 4), (w - 14, 4), (w - 2, 86)], fill=1), (120, 178, 84), 8)
    p.paste(q, 0, 2)
    p.line([(16, 14), (w - 15, 14)], shade((120, 178, 84), 0.6), 2)
    p.box(w / 2 - 14, 96, w / 2 + 14, h + 2, (120, 76, 46)).disc(w / 2 + 8, 114, 2, art.GOLD)
    p.box(22, 98, 44, 114, (110, 176, 214)).line([(33, 98), (33, 114)], BLACK).line([(22, 106), (44, 106)], BLACK)
    p.box(w - 34, 12, w - 20, 32, (170, 150, 130)).box(w - 37, 8, w - 17, 14, (190, 170, 150))
    for x, y in ((40, 40), (70, 58), (100, 36), (112, 66), (28, 66)):
        art.blossom(p, x, y, [WHITE, art.GOLD, art.PINK][x % 3], 3)
    return p


def well(rng):
    """With a log to wind the rope on, and a bucket."""
    p = Pic(92, 124)
    x, y = 41, 44
    p.oval(x - 30, y - 24, x + 42, y + 48, (0, 0, 0, 50), None)
    p.oval(x - 34, y - 26, x + 34, y + 42, shade(STONE, 0.70))
    p.disc(x, y, 34, STONE)
    for i in range(12):
        a = i * math.pi / 6 + 0.12
        p.line([(x + 21 * math.cos(a), y + 21 * math.sin(a)), (x + 33 * math.cos(a), y + 33 * math.sin(a))], shade(STONE, 0.6), 2)
        b = a + 0.26
        if i % 3 == 0:
            p.disc(x + 27 * math.cos(b), y + 27 * math.sin(b), 4, (128, 176, 92), None)
    p.disc(x, y, 21, (52, 62, 84))
    p.oval(x - 16, y - 10, x + 16, y + 20, (64, 120, 172), (36, 44, 62))
    p.line([(x - 8, y + 12), (x, y + 15)], (150, 200, 232), 3)
    p.line([(x + 36, y), (x + 42, y), (x + 42, y + 14)], BLACK, 5).line([(x + 36, y), (x + 42, y), (x + 42, y + 13)], (170, 176, 188), 3)
    p.box(x - 37, y - 5, x + 37, y + 5, WOOD).line([(x - 35, y - 3), (x + 35, y - 3)], shade(WOOD, 1.4), 2)
    for i in range(5):
        p.line([(x - 9 + i * 5, y - 6), (x - 11 + i * 5, y + 6)], (236, 214, 160), 3)
        p.line([(x - 7 + i * 5, y - 6), (x - 9 + i * 5, y + 6)], (150, 120, 76), 1)
    p.line([(x + 5, y + 6), (x + 5, y + 15)], (236, 214, 160), 3)
    u, v = x + 12, y + 50
    p.oval(u - 10, v - 2, u + 18, v + 24, (0, 0, 0, 50), None)
    p.oval(u - 13, v, u + 13, v + 22, shade(WOOD, 0.8)).oval(u - 13, v - 9, u + 13, v + 9, shade(WOOD, 1.3)).oval(u - 9, v - 6, u + 9, v + 6, WATER)
    p.line([(u - 11, v + 13), (u + 11, v + 13)], (110, 110, 122), 2)
    for i, (dx, dy) in enumerate(((-22, 56), (-12, 62), (-26, 66))):
        art.blossom(p, x + dx, y + dy, [WHITE, art.PINK, WHITE][i], 3)
    return p


def wagon(rng):
    """Hay for the winter; the ox has gone to lunch."""
    p = Pic(176, 96)
    p.box(52, 26, 168, 90, (0, 0, 0, 50), None)
    for y in (26, 62):                              # shafts
        p.line([(4, y), (52, y)], BLACK, 7).line([(5, y), (52, y)], shade(WOOD, 1.1), 5)
    p.line([(12, 26), (12, 62)], BLACK, 7).line([(12, 27), (12, 61)], shade(WOOD, 0.9), 5)
    for x in (72, 136):                             # wheels, from above
        for y in (8, 74):
            p.box(x - 15, y, x + 15, y + 9, (96, 66, 44)).line([(x - 13, y + 3), (x + 13, y + 3)], (150, 110, 74), 2)
        p.line([(x, 14), (x, 76)], BLACK, 5)
    p.box(48, 16, 164, 74, shade(WOOD, 1.15)).box(48, 74, 164, 82, shade(WOOD, 0.8))
    for y in (30, 45, 60):
        p.line([(49, y), (163, y)], shade(WOOD, 0.85), 2)
    c = (236, 200, 104)
    pts = [(105 + 50 * math.cos(a) * (1 + 0.06 * math.sin(5 * a)), 44 + 24 * math.sin(a) * (1 + 0.10 * math.sin(7 * a + 1))) for a in np.linspace(0, 2 * math.pi, 40)]
    p.poly(pts, c)
    for _ in range(70):
        a, r = rng.uniform(0, 6.28), math.sqrt(rng.uniform(0, 0.9))
        x, y = 105 + 44 * r * math.cos(a), 44 + 20 * r * math.sin(a)
        b = rng.uniform(0, 3.14)
        p.line([(x, y), (x + 7 * math.cos(b), y + 4 * math.sin(b))], shade(c, [0.74, 0.86, 1.35][int(rng.integers(0, 3))]))
    p.line([(118, 58), (142, 14)], BLACK, 5).line([(118, 58), (142, 14)], shade(WOOD, 1.3), 3)      # the fork stands in it
    for k in (-7, 0, 7):
        p.line([(142 + k * 0.6, 14 + k * 0.3), (147 + k * 0.8, 3 + k * 0.4)], (150, 156, 170), 2)
    return p


def wanted():
    """Who has seen this man? The price on his head is the king's gold."""
    p = Pic(112, 128)
    p.oval(16, 112, 108, 126, (0, 0, 0, 50), None)
    for x in (20, 90):
        p.box(x - 4, 8, x + 4, 118, WOOD)
    p.box(4, 16, 106, 92, shade(WOOD, 1.2))
    for y in (35, 54, 73):
        p.line([(5, y), (105, y)], shade(WOOD, 0.8), 2)
    p.poly([(23, 5), (88, 9), (86, 98), (72, 95), (66, 100), (25, 98)], (250, 240, 206))
    x, y, hair = 55, 42, (240, 128, 32)
    p.oval(x - 24, y - 27, x + 24, y + 18, hair)
    p.oval(x - 17, y - 16, x + 17, y + 22, art.SKIN)
    p.poly([(x - 18, y - 6), (x - 15, y - 21), (x + 14, y - 22), (x + 18, y - 6), (x + 9, y - 13), (x + 2, y - 7), (x - 5, y - 13), (x - 11, y - 6)], hair, None)
    for k in (-1, 1):
        p.oval(x + k * 7 - 3, y - 3, x + k * 7 + 3, y + 5, WHITE, None).disc(x + k * 7, y + 1, 2, BLACK, None)
    p.d.arc([x - 8, y + 2, x + 8, y + 15], 20, 160, fill=BLACK, width=2)
    p.disc(x - 12, y + 9, 3, (240, 170, 140), None).disc(x + 12, y + 9, 3, (240, 170, 140), None)
    for i in range(4):
        p.disc(33 + i * 15, 80, 6, art.GOLD, shade(art.GOLD, 0.5)).disc(33 + i * 15, 80, 2, shade(art.GOLD, 0.75), None)
    p.disc(55, 11, 3, (222, 52, 48))
    return p


def stump(rng):
    p = Pic(62, 54)
    p.oval(10, 14, 60, 52, (0, 0, 0, 50), None)
    p.oval(3, 10, 52, 46, shade(WOOD, 0.7)).oval(3, 4, 52, 38, shade(WOOD, 1.45))
    for r in (18, 12, 6):
        p.d.ellipse([28 - r, 21 - r * 0.7, 28 + r, 21 + r * 0.7], outline=shade(WOOD, 1.0))
    for x, y, r in ((48, 38, 6), (55, 43, 4)):
        p.box(x - 1, y, x + 2, y + 7, WHITE).oval(x - r, y - r, x + r + 1, y + 3, art.RED).dot(x - 2, y - 2, WHITE).dot(x + 2, y - 3, WHITE)
    return p


def dry_tuft(rng, c=(168, 158, 78)):
    p = Pic(32, 28)
    for i in range(9):
        a = -math.pi / 2 + (i - 4) * 0.27 + rng.uniform(-0.1, 0.1)
        r = rng.uniform(12, 20)
        p.line([(15, 25), (15 + r * math.cos(a), 25 + r * math.sin(a))], shade(c, [0.7, 1.0, 1.3][i % 3]), 2)
    return p


def grass_tuft(rng):
    return dry_tuft(rng, (98, 160, 66))


# -------------------------------------------------------------------- canvas

class Garden(Scenery):
    def __init__(self, zone, base):
        super().__init__(zone, base)
        xx, yy = self.grid()
        self.x, self.y = xx / C, yy / C             # pixels in cells
        t = art.leaf_tile()
        n = t.shape[0]
        self.leaf = np.tile(t, (self.h // n + 1, self.w // n + 1))[:self.h, :self.w]

    def soft(self, cells, r):
        """A cell mask blurred: 0.5 on its edge."""
        p = np.pad(cells, 2, mode="edge")
        return blur(up(p), r)[2 * C:-2 * C, 2 * C:-2 * C]

    def win(self, x0, y0, x1, y1):
        """The pixels of a rectangle of cells."""
        return np.s_[int(max(0, y0) * C):int(min(self.z.h, y1) * C), int(max(0, x0) * C):int(min(self.z.w, x1) * C)]

    def on(self, w):
        """This picture's part [w], to work on alone."""
        s = object.__new__(Garden)
        s.__dict__.update(self.__dict__)
        s.a = self.a[w]
        s.h, s.w = s.a.shape[:2]
        s.leaf = self.leaf[w]
        s._grid = tuple(g[w] for g in self.grid())
        s.x, s.y = self.x[w], self.y[w]
        return s

    def put(self, im, x, y, take=True):
        """A picture centred on (x, y), in cells from the zone's corner;
        nothing else will be strewn there."""
        im = im.im if isinstance(im, Pic) else im
        self.paste(im, x * C, y * C)
        if take:
            w, h = im.size[0] / C / 2, im.size[1] / C / 2
            self.take(int(x - w), int(y - h), int(x + w), int(y + h))

    def strew(self, make, n, where, jitter=0.7, take=True):
        """[n] small things on free cells of [where]."""
        ys, xs = np.nonzero(where & ~self.taken)
        for i in self.rng.permutation(len(xs))[:n]:
            x, y = xs[i], ys[i]
            self.paste(make(self.rng), (x + 0.5 + self.rng.uniform(-0.5, 0.5) * jitter) * C, (y + 0.5 + self.rng.uniform(-0.5, 0.5) * jitter) * C)
            if take:
                self.taken[y, x] = True

    # ---------------------------------------------------------- green things

    def hedge(self, m, c=HEDGE, front=13, cast=9):
        """A clipped hedge, [front] pixels of its south side showing."""
        self.a[shift(m, 5, cast) & ~m] *= 0.80
        self.ring(m, 2)
        top = m & shift(m, 0, -front)
        f = m & ~top
        self.fill(f, shade(c, 0.62))
        self.a[f & (self.leaf == 1)] = shade(c, 0.80)
        self.a[f & (self.leaf == 2)] = shade(c, 0.48)
        self.fill(top, c)
        self.a[top & (self.leaf == 1)] = shade(c, 1.28)
        self.a[top & (self.leaf == 2)] = shade(c, 0.78)
        self.a[top & ~shift(top, 0, -2)] = shade(c, 0.50)
        self.a[top & ~shift(top, 2, 3)] = shade(c, 1.34)

    def lawn(self, m, c1=(132, 192, 97), c2=(121, 181, 87), size=48, across=False):
        """Mown in stripes."""
        k = (self._grid[1] if across else self._grid[0]) // size % 2 == 0
        self.fill(m & k, c1)
        self.fill(m & ~k, c2)

    def border(self, way, on, cols, rng, at=9, step=11, green=(98, 162, 74)):
        """A flower border along the way's edge."""
        band = dilate(way, 2 * at + 1) & on & ~dilate(way, 2)
        self.ring(band, 1, (66, 116, 52))
        self.fill(band, green)
        self.a[band & (self.leaf == 1)] = shade(green, 1.25)
        self.a[band & (self.leaf == 2)] = shade(green, 0.76)
        line = dilate(way, at + 2) & ~dilate(way, at) & on
        ys, xs = np.nonzero(line)
        stamps = []
        for c in cols:
            p = Pic(11, 11)
            p.disc(5, 5, 4, c, shade(c, 0.5)).dot(5, 5, art.GOLD).dot(4, 5, art.GOLD).dot(3, 3, shade(c, 1.6))
            stamps.append(p)
        near = {}
        for i in rng.permutation(len(xs))[:len(xs) // 2]:
            x, y = int(xs[i]), int(ys[i])
            u, v = x // step, y // step
            if any((x - a) ** 2 + (y - b) ** 2 < step * step for du in (-1, 0, 1) for dv in (-1, 0, 1) for a, b in [near.get((u + du, v + dv), (-99, -99))]):
                continue
            near[u, v] = (x, y)
            self.paste(stamps[(u // 7 + v // 7) % len(stamps)], x, y)

    # ------------------------------------------------------ stone, wood, wire

    def wall(self, m, c=BRICK, cap=(222, 170, 140), front=16, cast=12):
        """A wall: its coping seen from above, [front] pixels of brickwork below."""
        self.a[shift(m, 7, cast) & ~m] *= 0.78
        self.ring(m, 3)
        top = m & shift(m, 0, -front)
        f = m & ~top
        x, y = self._grid
        self.fill(f, c)
        self.a[f & ((y % 8 == 0) | ((x + (y // 8 % 2) * 10) % 20 == 0))] = shade(c, 0.72)
        self.fill(top, cap)
        across = shift(top, 26, 0) & shift(top, -26, 0)         # joints lie across the wall
        self.a[top & np.where(across, x % 24 == 0, y % 24 == 0)] = shade(cap, 0.80)
        self.a[top & ~shift(top, 2, 2)] = shade(cap, 1.55)
        self.a[top & ~shift(top, 0, -2)] = shade(c, 0.5)

    def fence(self, pts, posts=0.8, rails=((-11, 3), (-3, 3)), c=(178, 124, 72)):
        """Posts and rails along a line of cells."""
        w = [int(v) for v in (min(p[0] for p in pts) * C - 30, min(p[1] for p in pts) * C - 40, max(p[0] for p in pts) * C + 30, max(p[1] for p in pts) * C + 30)]
        p = Pic(w[2] - w[0], w[3] - w[1])
        q = [(a * C - w[0], b * C - w[1]) for a, b in pts]
        for a, b in zip(q, q[1:]):
            p.line([(a[0] + 4, a[1] + 5), (b[0] + 4, b[1] + 5)], (0, 0, 0, 44), 6)
        for dy, t in rails:
            r = [(a, b + dy) for a, b in q]
            p.line(r, BLACK, t + 2)
            p.line(r, shade(c, 1.2), t)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = int(math.hypot(bx - ax, by - ay) * 4) + 1
            for i in range(n + 1):
                u, v = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
                self.take(int(u - 0.3), int(v - 0.5), int(u + 0.3), int(v + 0.2))
        for (ax, ay), (bx, by) in zip(q, q[1:]):
            n = max(1, round(math.hypot(bx - ax, by - ay) / C / posts))
            for i in range(n + 1):
                x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
                p.box(x - 3, y - 16, x + 3, y + 5, c)
                p.line([(x - 2, y - 15), (x + 2, y - 15)], shade(c, 1.5), 2)
        self.paste(p, (w[0] + w[2]) / 2, (w[1] + w[3]) / 2)


def cells(z, *rects):
    m = np.zeros((z.h, z.w), bool)
    for x0, y0, x1, y1 in rects:
        m[y0:y1 + 1, x0:x1 + 1] = True
    return m


def boxes(s, *rects):
    """Rectangles in cells, with fractions, as pixels."""
    m = np.zeros((s.h, s.w), bool)
    for x0, y0, x1, y1 in rects:
        m[int(y0 * C):int(y1 * C), int(x0 * C):int(x1 * C)] = True
    return m


# --------------------------------------------------------------------- paint

def paint():
    z = zone_gardens.build()
    s = Garden(z, GRASS)
    g = z.g
    floor, gap, solid = g == FLOOR, g == GAP, g == SOLID
    x, y = s.x, s.y
    rng = np.random.default_rng(21)
    n40, n150 = noise(x.shape, 40, 5) - 0.5, noise(x.shape, 150, 8)

    # ------------------------------------------------------- lie of the land
    # patches of darker grass; the first go on from those before the palace
    w = s.win(0, 0, 6, 36)
    k = np.clip(x[w] / 5, 0, 1)
    patches = n150.copy()
    patches[w] = n150[w] * k + noise(x.shape, 150, 4)[:, ::-1][w] * (1 - k)
    s.fill(patches > 0.58, (117, 177, 85))
    s.lawn((x > 4) & (x < 28.6))
    s.lawn((x > 66) & (x < 89.6) & (y > 8.5) & (y < 33), across=True)
    dry = (x - 107) / 7.5 + 1.1 * (n150 - 0.5) + 0.5 * n40
    s.fill(dry > 0.20, (150, 186, 92))
    s.fill(dry > 0.46, (190, 194, 106))
    s.fill(dry > 0.70, (218, 202, 128))
    s.fill((dry > 0.92) | (x > 117.4), SAND)

    # ------------------------------------------------------------- the water
    under = gap | cells(z, (40, 14, 52, 22), (40, 8, 50, 14), (38, 24, 41, 25), (37, 17, 40, 19), (89, 16, 98, 18), (105, 18, 108, 24))
    wet = (s.soft(under, 20) + 0.12 * n40) > 0.5
    wet &= (x < 80) | (x > 89.6)                                # it goes under the garden's wall
    s.ring(wet, 13, (100, 156, 74))
    s.ring(wet, 9, (214, 198, 150))
    s.ring(wet, 3)
    s.fill(wet, WATER)
    s.fill(wet & (n150 > 0.60), shade(WATER, 0.93))
    bank = wet & (y > 0.3)
    s.fill(bank & ~shift(wet, 0, 13), shade(WATER, 0.80))
    s.fill(bank & ~shift(wet, 0, 7), shade(WATER, 0.66))

    # --------------------------------------------------------------- the way
    square = cells(z, (37, 8, 60, 23), (57, 8, 66, 15), (66, 7, 73, 9), (72, 1, 91, 17), (90, 15, 98, 19), (96, 32, 107, 34), (35, 24, 41, 25), (24, 28, 33, 32), (98, 15, 114, 32),
                   (100, 9, 109, 16), (107, 12, 119, 20))
    way = np.where(up(square), s.soft(floor, 10), s.soft(floor, 23) + 0.03 * n40) > 0.5
    rough = 0.16 * np.clip(np.abs(y - 15.5) / 1.5 - 3, 0, 1)            # not between the fences
    way = np.where((x > 108.6) & ((y < 13) | (x > 114)), s.soft(floor, 17) + rough * n40 > 0.5, way)
    way = np.where(x < 4, up(floor), way)
    rose = (x > 66) & (x < 89) & (y > 8) & (y < 33) | (x > 73.9) & (x < 89) & (y > 1.9) & (y < 9) | (x > 59) & (x < 64) & (y > 10) & (y < 15)
    isle = up(cells(z, (37, 8, 55, 23)))
    planks = up(cells(z, (36, 24, 40, 25)))
    planks |= up(cells(z, (105, 22, 108, 22)))                      # and the footbridge over the mill's pond
    deck = (x > 90) & (x < 98) & (y > 15.7) & (y < 19.2)            # over its brook

    hedge_garden(s, way, floor, rng)
    lake(s, way, wet, isle, planks & (x < 60), rng)
    kitchen(s, way, rng)
    rose_garden(s, way, rose, rng)
    mill(s, way, wet, deck, rng)
    meadow(s, way, rng)
    sands(s, way, rng)
    strewn(s, way, wet, dry, solid, rng)
    surface(s, way, rose, isle, planks, deck, n40, n150, rng)
    marks(s, way, rng)
    return s


def surface(s, way, rose, isle, planks, deck, n40, n150, rng):
    """What he walks on: gravel, flagstones, tiles, planks, trodden earth, grass
    that sheep keep short, and the first sand. Always lighter than what is beside it."""
    x, y = s.x, s.y
    xx, yy = s.grid()
    s.ring(way, 3)
    s.fill(way, GRAVEL)
    s.fill(way & (n150 > 0.57), shade(GRAVEL, 0.965))
    walk = way & (x < 4)
    s.fill(walk, s.bricks((214, 200, 170), 48, 24, 0.80, 0.05))
    # the rose garden and its gatehouse: square tiles
    m = way & rose
    s.fill(m, s.checker(TILES, shade(TILES, 0.955), 48, shade(TILES, 0.90)))
    # the island: flagstones
    m = way & isle
    s.fill(m, s.bricks(PAVING, 72, 36, 0.90, 0.035))
    # the jetty, and the bridge at the mill: planks
    for m, k in ((way & planks, xx), (way & deck, yy)):
        s.fill(m, (206, 156, 98))
        s.a[m & (k // 16 % 2 == 0)] = (196, 146, 90)
        s.a[m & (k % 16 == 0)] = (120, 80, 46)
    # the farm, from the brook on: trodden earth
    farm = way & ((x > 90) & (y > 17) | (x > 98.5)) & ~deck & ~planks
    s.fill(farm, EARTH)
    s.fill(farm & (n150 > 0.57), shade(EARTH, 0.95))
    # the sheep's pen and their meadow, bare where all of them pass
    edge = 2.4 * n40
    pen = np.minimum(np.minimum(x - 102.8 - 0.7 * edge, 114 - x), np.minimum(y - 25, 31.2 + 0.6 * edge - y))
    lea = np.minimum(108.8 + 2 * edge + 0.35 * (9 - y) - x, 15.4 - y)
    green = farm & (np.maximum(pen, lea) > 0)
    s.fill(green, MEAD)
    s.fill(green & (n150 > 0.55), shade(MEAD, 0.955))
    s.a[dilate(green, 2) & farm & ~green] = shade(EARTH, 0.88)
    # the miller's yard: worn flagstones
    yard = way & (x > 98) & (x < 105) & (y > 15) & (y < 25)
    s.fill(yard, s.bricks((232, 216, 184), 64, 32, 0.88, 0.04))
    s.fill(yard & (n150 > 0.62), s.bricks((224, 206, 172), 64, 32, 0.88, 0.04))
    # sand: none yet on the way up from the sheep
    lane = np.clip((y - 11) / 5, 0, 1) * np.clip((115.2 - x) / 2.2 + 0.6 * n40, 0, 1)
    sand = way & (((x - 108) / 7 + 0.8 * n40 - lane > 0.5) | (x > 117))
    s.fill(sand, TRACK)
    s.fill(sand & (n150 - 0.3 * np.clip((x - 117.2) / 2.2, 0, 1) > 0.57), (247, 234, 204))      # plain where the desert begins
    # a kerb where one ends and another begins
    for m, c in ((isle, (196, 180, 152)), (rose, (212, 178, 142)), (yard, (196, 176, 142)), (planks | deck, (120, 80, 46))):
        k = way & m & dilate(way & ~m, 5)
        s.fill(k, c)
        s.a[way & ~m & dilate(k, 2)] *= 0.80
    # its edge, trodden less
    plain = way & ~isle & ~rose & ~planks & ~deck & ~yard & (x > 4)
    s.a[plain & dilate(~way, 5)] *= 0.94
    # pebbles; and blades and daisies where the sheep graze
    ys, xs = np.nonzero(plain[::4, ::4])
    ok = ~dilate(~way, 9)
    for i in rng.integers(0, len(xs), 2900):
        u, v = int(xs[i]) * 4 + int(rng.integers(0, 4)), int(ys[i]) * 4 + int(rng.integers(0, 4))
        if not (v < s.h - 6 and 6 < u < s.w - 6 and ok[v, u]):
            continue
        c = s.a[v, u].copy()
        if green[v, u]:
            if i % 9 == 0:
                s.a[v - 1:v + 2, u - 3:u + 4] = s.a[v - 3:v + 4, u - 1:u + 2] = (252, 250, 236)
                s.a[v - 1:v + 2, u - 1:u + 2] = (240, 196, 70)
            else:
                for dx, h in ((-3, 4), (0, 7), (3, 5)):
                    s.a[v - h:v, u + dx] = shade(MEAD, 0.80)
            continue
        r = int(rng.integers(1, 4))
        if r == 3:
            s.a[v:v + 3, u:u + 4] = c * 0.84
            s.a[v:v + 2, u:u + 3] = np.minimum(255, c * 1.06)
        else:
            s.a[v:v + r, u:u + r + 1] = c * 0.88
    # wheels have gone this way: up from the sheep, and out
    ruts(s, way, spline([(112.4, 24.6), (112.5, 22), (112.5, 15.6), (112.9, 12.9), (114.3, 11.8), (116.2, 13.3), (116.5, 18.4), (117.4, 21.0), (118.9, 21.5)]))
    # walls and hedges throw a little shade on it
    s.drop(~way & ~(isle | planks | deck), way, 0, 8, 0.13)


def ruts(s, way, pts, apart=0.33, t=4):
    """Two wheel tracks."""
    im = Image.new("1", (s.w, s.h))
    d = ImageDraw.Draw(im)
    for k in (-1, 1):
        q = []
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = math.hypot(bx - ax, by - ay) or 1
            q.append(((ax - (by - ay) / n * apart * k) * C, (ay + (bx - ax) / n * apart * k) * C))
        d.line(q, fill=1, width=t)
    m = np.asarray(im) & way & (noise((s.h, s.w), 30, 12) > 0.36)
    s.a[m] *= 0.90
    s.a[shift(m, 0, 2) & ~m & way] *= 1.03


def maze_walls(rng, w, h, pitch, t):
    """The hedges of a maze of [w] x [h] rooms, as pixels."""
    right, down = np.ones((h, w), bool), np.ones((h, w), bool)
    seen, trail = {(0, 0)}, [(0, 0)]
    while trail:
        u, v = trail[-1]
        ways = [(a, b) for a, b in ((u + 1, v), (u - 1, v), (u, v + 1), (u, v - 1)) if 0 <= a < w and 0 <= b < h and (a, b) not in seen]
        if not ways:
            trail.pop()
            continue
        a, b = ways[int(rng.integers(0, len(ways)))]
        if a != u:
            right[v, min(a, u)] = False
        else:
            down[min(b, v), u] = False
        seen.add((a, b))
        trail.append((a, b))
    m = np.zeros((h * pitch + t, w * pitch + t), bool)
    m[:t] = m[:, :t] = True
    for v in range(h):
        for u in range(w):
            if right[v, u]:
                m[v * pitch:(v + 1) * pitch + t, (u + 1) * pitch:(u + 1) * pitch + t] = True
            if down[v, u]:
                m[(v + 1) * pitch:(v + 1) * pitch + t, u * pitch:(u + 1) * pitch + t] = True
    m[-t:, (w - 1) * pitch + t:-t] = False                       # the way out
    return m


def hedge_garden(s, way, floor, rng):
    old = originals()
    # the hedges along the way; the beds in its middle have none
    w = s.win(3, 0, 29, 36)
    o = s.on(w)
    f = floor.copy()
    f[15:18, 21:24] = f[27:29, 12:15] = True
    f[29:32, 26:28] = False                                     # they end where the bridge begins
    band = (s.soft(f, 27)[w] > 0.12) & (o.x > 4.2) & (o.x < 27.2)
    band |= (o.x > 3.5) & (o.x < 4.5)
    band &= ~(dilate(way[w], 3) | (o.x > 20.5) & (o.x < 24.5) & (o.y > 14.5) & (o.y < 18.5) | (o.x > 11.5) & (o.x < 15.5) & (o.y > 26.5) & (o.y < 29.5))
    o.hedge(band)

    # a maze, and somebody who has been in it for a while
    m = maze_walls(np.random.default_rng(5), 4, 12, 48, 15)
    q = s.on(np.s_[46:46 + m.shape[0], 238:238 + m.shape[1]])
    q.hedge(m, front=6, cast=5)
    s.take(4, 0, 9, 14)

    # what the gardener thinks of: the story so far, in flowers
    s.put(in_flowers("david", rng), 17.0, 10.0)
    s.put(bedded(old["note0"], 2.1, rng), 16.6, 13.0)
    s.put(bedded(old["note0"], 2.1, rng), 16.2, 15.2)
    s.put(in_flowers("spear", rng), 15.55, 17.45)
    s.put(in_flowers("saul", rng), 14.9, 21.6)

    s.put(fountain(), 22.5, 16.55)
    s.put(barrow(), 13.5, 28.0)
    s.put(statue(), 10.9, 21.6)

    # behind the walk: water for the roses, washing day
    s.put(beds(206, 70, "rose", rng), 6.95, 21.6)
    s.put(beds(206, 70, "sun", rng), 6.95, 26.6)
    for x in (5.2, 9.0):
        s.put(pole(), x, 29.9)
    p = Pic(4 * C, 20)
    line = art.curve((3, 3), (91, 14), (180, 3), 14)
    p.line(line, BLACK, 3).line(line, (250, 246, 234), 1)
    s.put(p, 7.17, 29.06)
    for i, x in enumerate((5.6, 7.1, 8.6)):
        s.put(topiary(["balls", "crown", "cone"][i], i), x, 33.9)

    # below the lower walk
    for i, x in enumerate((11.2, 14.9, 18.6, 22.3, 26.0)):
        s.put(orange_tub(rng), x, 33.6)
    for i, x in enumerate((13.05, 16.75, 20.45, 24.15)):
        s.put(beds(100, 50, ["sea", "rose", "mix", "sun"][i], rng), x, 33.75)

    # up by the brook
    for x in (10.2, 12.3, 22.0, 24.1):
        s.put(cypress(), x, 1.1)
    s.put(beds(270, 44, "mix", rng), 17.1, 1.05)
    s.put(topiary("spiral", 3), 26.2, 1.8)
    s.put(topiary("sheep", 5), 26.4, 10.4)
    # do not
    s.put(footprints(5), 24.6, 23.2)
    s.put(keep_off(), 26.4, 21.5)
    s.put(molehill(rng), 26.35, 26.8)
    s.put(molehill(rng), 26.3, 23.9)


def lake(s, way, wet, isle, planks, rng):
    x, y = s.x, s.y
    # the island stands in the water on a wall, the jetty on posts
    w = s.win(33, 7, 57, 28)
    o, m = s.on(w), way[w]
    q = m & isle[w]
    side = shift(q, 0, 15) & wet[w] & ~m
    o.fill(shift(side, 4, 12) & wet[w] & ~m, shade(WATER, 0.70))
    o.ring(side, 3)
    o.fill(side, (176, 162, 136))
    xx, yy = o.grid()
    o.a[side & ((xx + (yy // 9 % 2) * 14) % 28 == 0)] = (120, 108, 90)
    o.a[side & (yy % 9 == 0)] = (136, 122, 102)
    q = m & planks[w] & wet[w]
    o.fill(shift(q, 3, 12) & wet[w] & ~m, shade(WATER, 0.70))
    for a, b in ((38.4, 24.05), (38.4, 26.05), (40.8, 24.05), (40.8, 26.05)):
        s.put(pile(), a, b)

    # the pavilion, on its lawn
    w = s.win(43.5, 16.5, 48.5, 20.5)
    o = s.on(w)
    o.fill(~way[w], GRASS)
    s.put(pavilion(), 46.12, 18.42)
    for v in (9.35, 11.45):
        s.put(lion(), 45.5, v)

    # where bridges will be: landings with ribbons, and the old piles
    for x0, x1, y0, y1 in ((28, 31, 29, 32), (52, 56, 17, 20)):
        n = x1 - x0
        for v in (y0 + 0.12, y1 - 0.12):
            for i in range(n):
                s.put(pile(), x0 + 0.5 + i, v)

    pink, white, sun = (250, 170, 200), (252, 250, 250), (250, 224, 110)
    for u, v, f, r in ((43.6, 13.4, None, 13), (46.9, 12.7, pink, 14), (47.3, 13.6, None, 11), (38.6, 10.2, None, 17), (39.4, 11.2, white, 15), (38.2, 11.7, None, 12),
                       (38.7, 21.4, pink, 15), (39.7, 22.6, None, 14), (43.2, 25.0, None, 17), (44.4, 24.6, white, 17), (44.1, 26.0, None, 13), (45.6, 27.2, pink, 15),
                       (53.6, 7.6, None, 16), (52.4, 8.6, sun, 15), (54.6, 9.0, None, 13), (41.2, 6.9, pink, 15), (42.6, 6.4, None, 14), (47.6, 7.4, white, 14),
                       (30.4, 8.6, None, 14), (29.5, 10.0, pink, 14), (30.6, 13.6, None, 13), (29.4, 18.6, white, 14), (30.4, 19.6, None, 12), (28.6, 24.6, None, 14),
                       (29.6, 25.6, pink, 14), (30.0, 34.0, white, 14), (28.9, 34.8, None, 14), (55.0, 14.6, None, 13), (52.4, 21.6, None, 15), (53.6, 1.6, None, 14), (54.4, 2.8, pink, 14)):
        s.put(lily(rng, f, r), u, v)
    s.put(rowboat(), 54.6, 22.4)
    for u, v in ((31.7, 9.4), (31.9, 13.8), (27.9, 9.0), (28.2, 16.0), (27.7, 20.2), (37.9, 14.0), (38.3, 7.6), (39.6, 28.0), (42.9, 30.4), (51.4, 30.0), (56.2, 25.8),
                 (57.0, 9.2), (57.4, 13.4), (56.6, 6.0), (57.0, 2.0), (52.2, 2.4), (31.6, 34.2), (27.7, 33.4), (48.6, 4.4), (34.0, 3.0)):
        s.put(reeds(rng), u, v)
    for u, v, a, b in ((37.2, 15.6, 40, 32), (56.8, 15.6, 34, 28), (41.0, 29.6, 46, 36), (55.0, 27.6, 40, 32), (44.0, 4.2, 38, 30), (31.8, 20.8, 26, 22), (31.6, 6.9, 30, 24)):
        s.put(rock(rng, a, b), u, v)

    # around it: trees, a seat with a view
    s.put(tree(rng, 62, (112, 168, 78)), 34.6, 10.9)
    s.put(bench(), 35.0, 13.9)
    for u, v, r, c in ((32.6, 1.3, 50, (84, 150, 70)), (36.8, 0.9, 44, (100, 160, 72)), (41.0, 1.8, 54, (74, 142, 74)), (45.6, 1.2, 46, (92, 156, 70)), (49.8, 1.6, 48, (84, 150, 70)),
                       (33.4, 33.6, 50, (92, 156, 70)), (37.6, 32.6, 56, (74, 142, 74)), (41.6, 33.9, 46, (100, 160, 72)), (46.0, 33.2, 52, (84, 150, 70)), (50.4, 33.8, 46, (92, 156, 70)),
                       (37.9, 28.9, 40, (112, 168, 78))):
        s.put(tree(rng, r, c), u, v)


def kitchen(s, way, rng):
    """Cabbages in rows, beans on the king's spears, and he himself on a pole."""
    x0, y0 = 58.0, 21.6
    for j in range(5):
        for i in range(2):
            u, v = x0 + i * 3.95, y0 + j * 2.72
            if j == 2:                                       # the scarecrow's place
                continue
            s.put(soil(160, 100), u + 1.67, v + 1.04)
            kind = (j * 2 + i) % 8 if j < 2 else (j * 2 + i - 2) % 8
            for r in range(2):
                for k in range(4):
                    a, b = u + 0.42 + k * 0.83, v + 0.52 + r * 1.02
                    if kind == 0:
                        s.put(cabbage(rng), a, b)
                    elif kind == 1:
                        if r:
                            s.put(bean_pole(rng), a, b - 0.55)
                    elif kind == 2:
                        s.put(carrot(rng), a, b - 0.05)
                    elif kind == 3:
                        s.put(cabbage(rng, (164, 112, 178)), a, b)
                    elif kind == 4:
                        if r:
                            s.put(bean_pole(rng, (128, 190, 70)), a, b - 0.55)
                    elif kind == 5:
                        if (k + r) % 2 == 0:
                            s.put(pumpkin(rng, 17 if k else 21), a + 0.2 - 0.12 * k, b)
                    elif kind == 6:
                        s.put(cabbage(rng, (190, 214, 100)), a, b)
                    else:
                        s.put(carrot(rng), a, b)
    s.put(watering_can(), 58.9, 28.0)
    s.put(basket(rng), 64.4, 28.3)
    s.put(basket(rng, (244, 150, 40)), 63.6, 27.3)
    s.fence([(57.5, 21.0), (57.5, 35.2)])
    s.fence([(57.5, 21.0), (65.4, 21.0)])

    # bees, and a lemon tree or two
    for u, v in ((64.75, 9.6), (64.75, 12.4)):
        s.put(hive(), u, v)
    for v in (16.0, 18.0, 20.0):
        for u in (63.0, 64.75):
            s.put(orange_tub(rng, (250, 220, 70)), u, v)
    for u, v, r, c in ((58.6, 1.5, 50, (92, 156, 70)), (62.6, 1.0, 46, (74, 142, 74)), (66.6, 1.4, 48, (100, 160, 72)), (70.6, 1.0, 46, (84, 150, 70)),
                       (54.4, 33.6, 52, (84, 150, 70)), (54.6, 30.0, 38, (112, 168, 78))):
        s.put(tree(rng, r, c), u, v)


def rose_garden(s, way, rose, rng):
    x, y = s.x, s.y
    # the gatehouse before it, from the pond to the garden's wall
    w = s.win(56, 9, 66, 16)
    o, m = s.on(w), way[w]
    walls = boxes(s, (59.05, 10, 60.5, 14.95), (62.5, 10, 63.95, 14.95), (56.8, 14, 65.75, 14.95))[w] & ~dilate(m, 3)
    o.wall(walls)
    s.taken[10:15, 57:66] = True
    w = s.win(65, 0, 93, 34.4)
    o = s.on(w)
    m = way[w]
    walls = boxes(s, (65.7, 8, 68.4, 8.95), (70.6, 8, 73.9, 8.95), (65.7, 8, 66.6, 33.5), (72.95, 0.95, 74.25, 8.95), (72.95, 0.95, 91.2, 2.25),
                  (73, 5, 90, 6.25), (88.75, 5, 90, 17.3), (89.05, 17, 90, 33.5), (65.7, 32.55, 90, 33.5))[w]
    walls &= ~dilate(m, 3)
    s.taken[0:34, 65:93] |= walls[:34 * C].reshape(34, C, 28, C).mean((1, 3)) > 0.1
    lawn = (o.x > 66.6) & (o.x < 89.1) & ((o.y > 8.9) | (o.y > 6.5) & (o.x > 78)) & (o.y < 32.6) & ~walls & ~m
    o.border(m, lawn, [art.RED, WHITE, art.PINK, art.GOLD], rng)
    o.wall(walls)
    for u, v, a, b, c in ((66.15, 17.0, 46, 150, art.RED), (66.15, 24.4, 46, 130, art.PINK), (66.15, 30.4, 46, 110, WHITE), (69.6, 33.0, 150, 44, art.RED), (75.2, 33.0, 170, 44, art.PINK),
                          (81.4, 33.0, 150, 44, WHITE), (86.8, 33.0, 170, 44, art.RED), (89.5, 8.6, 46, 130, art.PINK), (89.5, 14.4, 46, 150, art.RED), (89.5, 21.4, 46, 140, WHITE),
                          (89.5, 28.0, 46, 150, art.PINK), (73.4, 3.6, 44, 130, art.RED), (79.6, 1.4, 170, 40, art.PINK), (86.4, 1.4, 130, 40, WHITE), (72.6, 8.4, 84, 40, WHITE), (66.6, 8.4, 84, 40, art.RED),
                          (66.15, 11.6, 46, 130, art.PINK)):
        s.put(climber(a, b, rng, c), u, v)

    # inside the loop: David's harp, of all things
    s.put(in_flowers("harp", rng), 77.2, 24.6)
    s.put(topiary("crown", 7), 74.3, 18.9)
    for u, v in ((73.4, 23.5), (80.6, 24.8)):
        s.put(tree(rng, 32, (90, 156, 72), art.RED, 14), u, v)
    # the walk around the sundial
    s.put(sundial(), 81.5, 11.5)
    for u, v, k in ((79.0, 10.4, "rose"), (84.0, 10.4, "sun"), (79.0, 12.62, "sea"), (84.0, 12.62, "mix")):
        s.put(beds(168, 84, k, rng), u, v)
    s.put(mound(108, 64, rng, art.RED), 81.5, 8.22)
    s.put(mound(108, 64, rng, art.PINK), 81.5, 14.78)
    for v in (10.3, 12.5, 14.7, 16.9):
        s.put(orange_tub(rng, art.RED if v in (12.5, 16.9) else (246, 146, 36)), 72.95, v)
    # the orchard, the glass house, the vine
    for u, v, r, f in ((87.4, 19.5, 42, (206, 44, 60)), (88.2, 22.6, 34, (246, 146, 36)), (88.2, 25.8, 34, (206, 44, 60))):
        s.put(tree(rng, r, (100, 160, 70), f, 16), u, v)
    s.put(ladder(), 88.0, 27.4)
    s.put(basket(rng, (206, 44, 60)), 87.0, 28.9)
    s.put(greenhouse(), 86.6, 31.2)
    s.put(pergola(132, 116, rng), 68.4, 30.9)


def mill(s, way, wet, deck, rng):
    """A brook on its way from a pond to the roses, and what it has to do before."""
    w = s.win(89, 15, 99, 21)
    o, m = s.on(w), way[w]
    q = m & deck[w]
    o.fill(shift(q, 3, 14) & wet[w] & ~m, shade(WATER, 0.70))
    for v in (16.1, 18.9):                                   # the bridge's posts
        for u in (91.86, 97.14):
            s.put(pile(), u, v)
    s.put(culvert(), 90.12, 17.5)
    s.put(culvert().im.transpose(Image.Transpose.FLIP_LEFT_RIGHT), 98.76, 17.5)      # here it comes out from under the yard
    s.put(millhouse(rng), 98.72, 14.35)
    for u, v in ((99.95, 15.1), (100.2, 15.42)):
        s.put(sack(), u, v, False)

    # the pond: a wall holds up the way on its north side, posts the footbridge
    w = s.win(104, 16, 111, 26)
    o, m = s.on(w), way[w]
    xx, yy = o.grid()
    side = shift(m & (o.y < 18.5), 0, 14) & ~m & (o.x > 105) & (o.x < 109)
    o.fill(shift(side, 0, 12) & wet[w] & ~m & ~side, shade(WATER, 0.70))
    o.fill(shift(side, 0, 3) & ~m & ~side & (o.y > 18), BLACK[:3])
    o.fill(side, (176, 162, 136))
    o.a[side & ((xx + (yy // 7 % 2) * 12) % 24 == 0)] = (120, 108, 90)
    o.a[side & (yy % 7 == 0)] = (136, 122, 102)
    o.fill(shift(m & (o.y > 21.8) & (o.x < 109), 3, 12) & wet[w] & ~m, shade(WATER, 0.70))
    for u in (105.35, 107.0, 108.65):
        for v in (22.0, 23.06):
            s.put(pile(), u, v)
    pink, white = (250, 170, 200), (252, 250, 250)
    for u, v, f, r in ((105.5, 18.95, None, 14), (106.2, 19.35, pink, 14), (108.5, 20.8, None, 15), (107.9, 21.35, white, 13), (105.55, 23.85, None, 13), (106.35, 24.35, pink, 13), (108.35, 24.3, white, 12)):
        s.put(lily(rng, f, r), u, v)
    for u, v in ((105.3, 20.9), (108.75, 19.1), (107.5, 24.15)):
        s.put(reeds(rng), u, v)

    # beside the yard: an old millstone and flour, and the donkey that has to carry it
    s.put(millstone(), 97.95, 19.95)
    s.put(sack(), 98.15, 20.95, False)
    s.put(sack(), 97.75, 21.2, False)
    s.take(97, 21, 98, 24)
    # sunflowers along the wall
    for i, (u, v) in enumerate(((90.75, 20.3), (91.35, 21.2), (90.7, 22.1), (91.2, 23.1), (90.6, 24.2), (91.0, 25.3), (90.6, 26.4), (90.95, 27.5), (90.55, 28.6), (90.95, 29.7), (90.6, 30.8), (90.95, 31.9), (90.6, 33.0))):
        s.put(sunflower(rng, 15 + i * 7 % 5), u, v)


def meadow(s, way, rng):
    """Sheep, hay, a dog off duty, and a goat where goats like to be."""
    # the lane, the lawn with the way out on its left, the yard, and the way on
    s.fence([(97.3, 34.42), (106.4, 34.42), (106.4, 32.62), (105.2, 32.62)])
    s.fence([(98.7, 32.62), (103.8, 32.62)])
    s.fence([(98.7, 32.62), (98.7, 19.5)])
    s.fence([(102.6, 28.7), (102.6, 25.74), (113.5, 25.74), (113.5, 32.62), (106.4, 32.62)])
    s.fence([(110.6, 21.7), (110.6, 15.62), (100.62, 15.62), (100.62, 9.6)])
    s.fence([(114.6, 25.0), (114.6, 16.5)])
    s.fence([(118.4, 16.5), (118.4, 9.5), (116.3, 7.35), (112.9, 5.5), (112.5, 3.0), (113.6, 0.2)])
    s.put(trough(), 107.3, 33.7)
    s.put(trough(), 113.3, 25.08)                  # (not under the wires)
    s.put(trough(), 109.58, 24.68)
    s.put(sheep_sign(), 110.68, 24.42)
    s.put(kennel(), 109.2, 34.0)
    s.put(hay(rng), 114.75, 26.75)
    s.put(hay(rng), 115.85, 25.5)
    s.put(wagon(rng), 116.3, 27.6)
    s.put(hut(), 115.9, 31.3)
    # apples, with a ladder, and the king's word to whoever leaves his garden
    for u, v, r in ((103.35, 11.45, 41), (105.05, 11.3, 37), (106.72, 11.5, 41)):
        s.put(tree(rng, r, (104, 164, 72), (214, 48, 52), 16), u, v)
    s.put(ladder(76), 104.2, 12.1)
    s.put(basket(rng, (206, 44, 60)), 105.7, 12.45)
    s.put(wanted(), 98.9, 3.3)
    for u, v, r, c in ((102.4, 1.0, 46, (74, 142, 74)), (106.4, 0.9, 48, (100, 160, 72)), (110.3, 1.0, 42, (112, 166, 80)),
                       (92.6, 35.6, 44, (84, 150, 70)), (96.4, 35.7, 40, (100, 160, 72)), (100.6, 35.6, 42, (74, 142, 74)), (104.6, 35.7, 40, (112, 166, 80)), (113.7, 34.7, 40, (100, 160, 72))):
        s.put(tree(rng, r, c), u, v)
    s.put(stump(rng), 98.6, 6.1)
    s.put(well(rng), 99.05, 11.25)
    for u, v in ((90.9, 7.6), (90.9, 10.2), (90.85, 12.8)):
        s.put(topiary(["cone", "balls"][int(v) % 2], int(v)), u, v)


def sands(s, way, rng):
    for u, v, a, b in ((115.6, 5.6, 56, 44), (116.7, 6.4, 30, 24), (117.8, 33.6, 36, 28)):
        s.put(rock(rng, a, b, (206, 176, 130)), u, v)


def marks(s, way, rng):
    """What lies on the way without being in it: landings, staves, prints."""
    for (x0, x1, y0, y1), c in (((28, 31, 29, 32), (224, 60, 49)), ((52, 56, 17, 20), (242, 194, 0))):
        for u in (x0 - 0.16, x1 + 0.16):
            for v in (y0 + 0.05, y1 - 0.12):
                s.put(pile(c), u, v, False)
    # a stave under the feet: as many dull notes as it takes to hold the plate down
    note = np.asarray(originals()["note0"])[..., 3] > 0
    line, dull = (198, 166, 124), (228, 202, 164)
    for i in range(-2, 3):
        s.a[int(10.95 * C):int(14 * C), int(61.5 * C) + i * 9] = line
        s.a[int(3.5 * C) + i * 9, int(74.5 * C) + i * 9:int(86 * C)] = line
        s.a[int(3.5 * C) + i * 9:int(5 * C), int(74.5 * C) + i * 9] = line
    for u, v in [(61, 13), (61, 12), (61, 11), (74, 4)] + [(k, 3) for k in range(74, 86)]:
        p = Pic(50, 50)
        a = np.zeros((50, 50, 4), np.uint8)
        m = np.pad(note, 1)
        a[m] = (*dull, 255)
        a[art.grown(m) & ~m] = (*shade(line, 0.86), 255)
        s.paste(art.picture(a), (u + 0.5) * C, (v + 0.5) * C)
    # hay before the mill's gate: so that is where one likes to stand
    p = Pic(C, C)
    for _ in range(44):
        a, r = rng.uniform(0, 6.28), 19 * math.sqrt(rng.random())
        u, v, b = C / 2 + r * math.cos(a), C / 2 + r * math.sin(a), a + rng.uniform(-0.7, 0.7)
        p.line([(u - 5 * math.cos(b), v - 5 * math.sin(b)), (u + 5 * math.cos(b), v + 5 * math.sin(b))], shade((236, 204, 108), [0.72, 1.0, 1.4][int(rng.integers(0, 3))]), 2)
    for u, v in ((7, 10), (39, 8), (42, 38), (8, 40)):
        art.blossom(p, u, v, WHITE, 3)
    s.paste(p, 109.5 * C, 22.5 * C)
    # hooves
    for u0, v0, u1, v1, n in ((103.5, 26.5, 112.5, 31.5, 60), (99.4, 26.5, 101.6, 31.5, 14), (97.2, 33.2, 105, 33.8, 22), (99.4, 16.5, 104.6, 24.6, 30), (109.2, 18, 109.8, 21.6, 5), (92.6, 20, 97, 33, 24), (101.2, 5.4, 101.8, 14.5, 22), (99.5, 6, 104, 9.6, 16)):
        for _ in range(n):
            u, v = rng.uniform(u0, u1) * C, rng.uniform(v0, v1) * C
            if way[int(v), int(u)] and way[int(v) - 8, int(u)]:
                p = Pic(12, 12)
                c = shade(tuple(s.a[int(v), int(u)]), 0.84)
                p.d.ellipse([1, 2, 4, 8], fill=c); p.d.ellipse([6, 2, 9, 8], fill=c)
                s.paste(art.turned(p, rng.uniform(0, 360)), u, v)


def strewn(s, way, wet, dry, solid, rng):
    """Grass and flowers, where nobody mows."""
    x, y = s.x, s.y
    cell = lambda m: m[C // 2::C, C // 2::C]
    shore = wet.reshape(s.z.h, C, s.z.w, C).mean((1, 3)) > 0.01
    wild = ~shore & cell(x > 1) & cell(~((x > 3) & (x < 28.6)) & ~((x > 65.7) & (x < 90) & (y > 8) & (y < 33.5)) & ~((x > 57.4) & (x < 65.7) & (y > 21)))
    green = solid & wild & cell(dry < 0.3)
    sand = solid & cell((dry > 0.6) & (x < 118.6))

    def bunch(r):
        """A few flowers of a kind."""
        p = Pic(40, 34)
        c = [WHITE, art.GOLD, art.RED, (150, 120, 230), art.PINK][int(r.integers(0, 5))]
        for i in range(int(r.integers(3, 7))):
            u, v = r.uniform(5, 34), r.uniform(5, 26)
            p.line([(u, v), (u + 1, v + 6)], (84, 146, 62), 2)
            art.blossom(p, u, v, c, 3, (246, 180, 40) if c != art.GOLD else (200, 120, 30))
        return p

    s.strew(bunch, 150, green, take=False)
    s.strew(grass_tuft, 120, green, take=False)
    s.strew(lambda r: rock(r, int(r.integers(14, 24)), int(r.integers(12, 19))), 14, green)
    s.strew(dry_tuft, 34, sand, take=False)
    s.strew(lambda r: rock(r, int(r.integers(12, 24)), int(r.integers(10, 18)), (206, 176, 130)), 16, sand)


if __name__ == "__main__":
    paint().save()
