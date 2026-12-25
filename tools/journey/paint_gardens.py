"""The king's gardens: the gate with its rules, a pond in a clipped garden, the fold, the brook where a straw giant is
tied to a bridge, the poor man's yard and the rich man's canal, Abram's dry hills and Lot's green plain, the orchard
(there are older ones it reminds one of), a race track among roses, a lion cut out of a hedge, the doorkeeper's yard,
and the first sand of the desert.

First come things to put somewhere (each gives a picture), then the canvas, then the scenes: SCENES paints what stands
around a room or a way (named in zone_gardens.py), FLOORS what he walks on there, MARKS what lies on that. Whatever is
in the way of the path is covered by it."""
import math

import numpy as np
from PIL import Image, ImageDraw

import art_gardens as art
import zone_gardens
from paint import C, GRASS, SAND, Scenery, blur, dilate, noise, shift, up
from sprites import BLACK, Pic, originals, shade, star_points
from worldlib import FLOOR, GAP, SOLID, spline

GRAVEL = (240, 228, 196)
PAVING = (236, 226, 206)        # around the pond
TILES = (244, 224, 192)         # the doorkeeper's yard
EARTH = (222, 188, 142)         # the miller's
MEAD = (212, 222, 146)          # short grass, for the sheep
TRACK = (252, 241, 214)         # the desert's own way
HEDGE = art.HEDGE
STONE = art.STONE
BRICK = (196, 116, 88)
WATER = (82, 164, 218)
JORDAN = (70, 156, 186)         # deeper, and it flows
CANAL = (104, 204, 210)         # the rich man's, over white tiles
MARBLE = (240, 236, 226)
HILL = (212, 184, 128)          # Abram's side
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
            q = lambda *v: [(o + 0.76 * v[i], o + 0.76 * v[i + 1]) for i in range(0, len(v), 2)]
            d.polygon(q(10, 26, 38, 8, 74, 26, 118, 22, 150, 34, 152, 54, 60, 164, 96, 176, 98, 192, 8, 192, 10, 176, 24, 164), fill=1)
            d.polygon(q(36, 44, 72, 46, 126, 48, 42, 146), fill=2)
            for x in (52, 76, 100):
                d.polygon(q(x, 44, x + 10, 45, x + 10, 135 - (x - 40) * 1.18, x, 146 - (x - 40) * 1.18), fill=3)
        return carpet(118, 148, draw, {1: (250, 206, 56), 2: (110, 128, 232), 3: (252, 250, 244)}, rng)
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


def forbidden(draw, r=34, ok=False):
    """A round sign: what [draw](p, middle) shows is not allowed here; or it is, for once."""
    n = 2 * r + 4
    p = Pic(n, n)
    m = r + 1
    c = (52, 104, 206) if ok else (216, 44, 44)
    p.disc(m, m, r, c).disc(m, m, r - 7, (252, 250, 244))
    draw(p, m)
    if not ok:
        k = (r - 5) * 0.707
        p.line([(m - k, m - k), (m + k, m + k)], BLACK, 7).line([(m - k, m - k), (m + k, m + k)], c, 5)
    p.d.ellipse([1, 1, 2 * r + 1, 2 * r + 1], outline=BLACK)
    p.d.ellipse([3, 3, 2 * r - 1, 2 * r - 1], outline=c, width=5)
    return p


def rule_board():
    """What is forbidden in the king's gardens, and what is not."""
    old = originals()
    w, h = 230, 268
    p = Pic(w + 12, h + 34)
    p.oval(24, h + 14, w + 4, h + 33, (0, 0, 0, 52), None)
    for x in (26, w - 34):
        p.box(x, h - 10, x + 9, h + 24, shade(WOOD, 0.85))
    p.box(1, 20, w, h, shade(WOOD, 1.1)).box(9, 28, w - 8, h - 8, (250, 244, 224))
    # a little roof, and ivy on it
    p.poly([(-4, 26), (18, 1), (w - 17, 1), (w + 6, 26)], (178, 82, 62))
    for y in (9, 17):
        p.line([(20 - (y - 1) * 0.9, y), (w - 19 + (y - 1) * 0.9, y)], shade((178, 82, 62), 0.72))
    art.write(p, w / 2 + 1, 33, "GARDEN RULES", (70, 44, 30), 3, True)

    def foot(q, m):
        f = (70, 52, 44)
        q.d.ellipse([m - 7, m - 2, m + 5, m + 20], fill=f)
        q.d.ellipse([m - 8, m - 12, m + 9, m + 6], fill=f)
        for i, (x, y) in enumerate(((-9, -15), (-4, -18), (1, -18), (6, -16), (10, -12))):
            q.d.ellipse([m + x - 3, m + y - 3, m + x + 2, m + y + 2], fill=f)

    def mine(name, k, turn=0):
        def draw(q, m):
            im = old[name].crop(old[name].getbbox())
            im = im.resize((int(im.width * k), int(im.height * k)), Image.NEAREST).rotate(turn, Image.NEAREST, expand=True)
            q.im.alpha_composite(im, (m - im.width // 2, m - im.height // 2))
            q.d = ImageDraw.Draw(q.im)
        return draw

    for (x, y), d in zip(((26, 57), (126, 57), (26, 133), (126, 133)), (foot, mine("note0", 1.15), mine("harp1", 1.1), lambda q, m: david_head(q, m, m))):
        p.paste(forbidden(d, 37), x, y)
    # the king is allowed to throw spears, of course
    p.line([(14, 211), (w - 13, 211)], (206, 190, 150), 2)

    def spear(q, m):
        q.line([(m - 13, m + 11), (m + 7, m - 6)], BLACK, 5).line([(m - 13, m + 11), (m + 7, m - 6)], (192, 128, 64), 3)
        q.poly([(m + 15, m - 13), (m + 10, m - 1), (m + 1, m - 10)], (200, 204, 214))

    p.paste(forbidden(spear, 22, True), 13, 213)
    art.write(p, 139, 225, "SPEARS OK", (52, 104, 206), 3, True)
    return p


def stone_lion():
    """Two of them guard the gate."""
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


def sundial():
    """The dial of Ahaz (2 Kings 20:11); hand and shadow are a sprite, and it runs backwards."""
    p = Pic(120, 120)
    p.disc(63, 67, 51, (0, 0, 0, 50), None)
    p.disc(58, 61, 51, shade(STONE, 0.72)).disc(58, 57, 51, STONE).disc(58, 57, 40, shade(STONE, 1.45))
    for i in range(12):
        a = i * math.pi / 6
        k = 30 if i % 3 else 26
        p.line([(58 + k * math.cos(a), 57 + k * math.sin(a)), (58 + 36 * math.cos(a), 57 + 36 * math.sin(a))], (80, 70, 60), 2 if i % 3 else 4)
    p.poly([(53, 55), (63, 55), (58, 30)], art.GOLD)
    # an arrow the wrong way round
    p.d.arc([12, 11, 104, 103], 200, 340, fill=(206, 48, 52), width=3)
    p.poly([(15, 41), (12, 27), (25, 33)], (206, 48, 52), None)
    return p


def psalm():
    """He leadeth me beside the still waters (Psalm 23:2). The first draft had another word there; it has got wet."""
    p = Pic(300, 92)
    p.poly([(12, 16), (290, 14), (292, 84), (14, 86)], (0, 0, 0, 50), None)
    c, k, red = (252, 242, 208), (74, 52, 40), (212, 44, 48)
    p.poly([(8, 8), (286, 5), (288, 76), (10, 80)], c)
    for x in (6, 280):                                   # rolled up at both ends
        p.oval(x - 5, 2, x + 12, 84, shade(c, 0.88)).oval(x - 1, 6, x + 7, 18, shade(c, 0.66))
    # a drop has fallen on that word
    p.d.polygon([(38, 27), (50, 23), (76, 26), (96, 23), (104, 32), (102, 48), (92, 56), (66, 54), (46, 58), (34, 48), (32, 36)], fill=(206, 226, 226))
    art.write(p, 118, 10, "HE LEADETH ME", k, 2, True)
    art.write(p, 67, 30, "INTO", k, 3, True)
    art.write(p, 156, 30, "BESIDE", red, 3, True)
    art.write(p, 124, 58, "THE STILL WATERS", k, 2, True)
    for y in (36, 43):                                    # ... no, no
        p.line([(26, y + 3), (101, y - 3)], red, 3)
    for x, y in ((46, 52), (62, 53), (88, 52)):           # and its ink has run
        p.line([(x, y), (x, y + 7 + x % 3 * 2)], (120, 104, 100), 2)
    # the pen, a goose's feather, and the ink
    q = Pic(60, 60)
    q.line([(6, 54), (24, 34)], BLACK, 3).line([(6, 54), (9, 51)], red, 3)
    q.poly([(20, 40), (18, 28), (32, 12), (52, 4), (48, 24), (34, 38)], WHITE).line([(22, 38), (50, 6)], (190, 190, 200), 2)
    p.paste(q, 218, 12)
    return p


def inkpot():
    p = Pic(30, 32)
    p.oval(3, 20, 29, 31, (0, 0, 0, 50), None)
    p.poly([(4, 26), (3, 14), (8, 10), (18, 10), (23, 14), (22, 26)], (70, 90, 150)).oval(7, 6, 19, 13, (40, 40, 60))
    p.line([(7, 15), (7, 23)], (150, 170, 220), 2)
    return p


def nest():
    """Two eggs, and a place for a third."""
    p = Pic(74, 54)
    p.oval(3, 10, 70, 52, (60, 130, 190), None)
    c = (190, 146, 84)
    p.oval(5, 8, 66, 46, shade(c, 0.7)).oval(8, 5, 63, 38, c).oval(15, 10, 56, 32, shade(c, 0.5))
    rng = np.random.default_rng(4)
    for _ in range(46):
        a = rng.uniform(0, 6.28)
        x, y = 35.5 + 24 * math.cos(a), 23 + 16 * math.sin(a)
        b = a + 1.57 + rng.uniform(-0.6, 0.6)
        p.line([(x - 7 * math.cos(b), y - 5 * math.sin(b)), (x + 7 * math.cos(b), y + 5 * math.sin(b))], shade(c, [0.68, 1.2, 1.45][int(rng.integers(0, 3))]), 2)
    return p


def flock_sheep(rng, k=1.0, wool=(246, 244, 236), look=True, fat=1.0, coat=None):
    """One that watches, from the front. Its eyes are a sprite, when [look] is off. [coat]: rings, specks or spots."""
    w, h = int(62 * k * fat), int(56 * k)
    p = Pic(w + 4, h + 4)
    x = w / 2
    for u in (-13, 10):
        p.box(x + u * k, h - 12 * k, x + (u + 5) * k, h, (62, 54, 56))
    m = np.zeros((h + 4, w + 4), bool)
    yy, xx = np.mgrid[0:h + 4, 0:w + 4]
    blobs = [(x, h * 0.54, 19 * k * fat, 16 * k)] + [(x + 20 * k * fat * math.cos(a), h * 0.54 + 14 * k * math.sin(a), 8 * k * fat, 8 * k) for a in np.linspace(0, 2 * math.pi, 11)[:-1]]
    for a, b, r, q in blobs:
        m |= ((xx - a) / r) ** 2 + ((yy - b) / q) ** 2 <= 1
    a = np.zeros((h + 4, w + 4, 4), np.uint8)
    a[m] = (*wool, 255)
    mark = (132, 96, 72)
    if coat == "rings":
        a[m & (((xx + 0.35 * yy).astype(int) // 5) % 2 == 0), :3] = mark
    elif coat:
        for u in range(6 if coat == "specks" else 3):
            for v in range(5 if coat == "specks" else 2):
                r = 2.1 * k if coat == "specks" else 6.0 * k
                a[m & ((xx - (6 + u * (10 if coat == "specks" else 21) + v % 2 * 5) * k) ** 2 + (yy - (15 + v * (8 if coat == "specks" else 17)) * k) ** 2 < r * r), :3] = mark
    a[m & ~art.moved(m, 0, -int(6 * k)), :3] = np.asarray(a[m & ~art.moved(m, 0, -int(6 * k)), :3] * 0.86, np.uint8)
    a[art.grown(m) & ~m] = BLACK
    p.im.alpha_composite(Image.fromarray(a))
    p.d = ImageDraw.Draw(p.im)
    for i in range(6):
        u, v = x + rng.uniform(-16, 16) * k * fat, h * 0.6 + rng.uniform(-6, 9) * k
        p.d.arc([u - 4, v - 3, u + 4, v + 4], 200, 340, fill=shade(wool, 0.76))
    y = h * 0.42
    c = (92, 80, 84)
    for q in (-1, 1):
        p.poly([(x + q * 6 * k, y - 8 * k), (x + q * 17 * k, y - 9 * k), (x + q * 15 * k, y - 2 * k), (x + q * 7 * k, y - 3 * k)], c)
    p.d.rounded_rectangle([x - 8 * k, y - 11 * k, x + 8 * k, y + 13 * k], 6 * k, fill=c, outline=BLACK)
    p.d.ellipse([x - 8 * k, y - 15 * k, x + 8 * k, y - 5 * k], fill=wool, outline=None)
    p.d.arc([x - 8 * k, y - 15 * k, x + 8 * k, y - 5 * k], 180, 360, fill=BLACK)
    if look:
        for q in (-1, 1):
            p.disc(x + q * 4 * k, y - 1 * k, 3 * k, WHITE).dot(x + q * 4 * k, y, BLACK).dot(x + q * 4 * k + 1, y, BLACK)
    p.d.arc([x - 4 * k, y + 3 * k, x + 4 * k, y + 10 * k], 20, 160, fill=(230, 200, 200))
    return p


def david_head(p, x, y, k=1.0):
    """His face, as on every poster in these gardens; (x, y) is its middle."""
    hair, f = (240, 128, 32), lambda *v: [(x + k * v[i], y + k * v[i + 1]) for i in range(0, len(v), 2)]
    p.d.ellipse(f(-20, -21, 20, 16), fill=hair, outline=BLACK)
    p.d.ellipse(f(-14, -12, 14, 19), fill=art.SKIN, outline=BLACK)
    p.d.polygon(f(-15, -4, -12, -16, 12, -17, 15, -4, 7, -10, 2, -5, -4, -10, -9, -5), fill=hair)
    for u in (-6, 6):
        (a, b), = f(u, 3)
        p.d.ellipse([a - 2, b - 3, a + 1, b + 2], fill=BLACK)
    p.d.arc(f(-7, 2, 7, 13), 20, 160, fill=BLACK, width=2)
    return p


def pairs_sign():
    """Noah's old one, two by two; the shepherd has painted in who is meant. One sheep and one David make two."""
    p = Pic(148, 96)
    p.oval(24, 82, 136, 95, (0, 0, 0, 50), None)
    for x in (24, 114):
        p.box(x, 66, x + 7, 89, WOOD)
    c = (64, 120, 206)
    p.d.rounded_rectangle([2, 2, 144, 74], 9, fill=WHITE, outline=BLACK)
    p.d.rounded_rectangle([6, 6, 140, 70], 7, fill=c, outline=BLACK)
    p.paste(flock_sheep(np.random.default_rng(2), 0.76), 7, 15)
    david_head(p, 86, 36, 0.98)
    harp = originals()["harp0"]                                  # the little harp, so that nobody can mistake him
    harp = harp.crop(harp.getbbox())
    harp = harp.resize((int(harp.width * 0.6), int(harp.height * 0.6)), Image.LANCZOS)
    p.im.alpha_composite(harp, (56, 42))
    p.d = ImageDraw.Draw(p.im)
    for x, y, bars in ((60, 27, ((-5, -2, 5, 1), (-2, -5, 1, 5))), (114, 37, ((-4, -6, 5, -3), (-4, 2, 5, 5)))):       # + and =
        for w, q in ((1, BLACK), (0, WHITE)):
            for u, v, u1, v1 in bars:
                p.d.rectangle([x + u - w, y + v - w, x + u1 + w, y + v1 + w], fill=q)
    art.write(p, 130, 27, "2", WHITE, 3, True)
    return p


def clover(rng):
    """A tasty spot."""
    p = Pic(46, 40)
    for _ in range(8):
        x, y = rng.uniform(8, 38), rng.uniform(8, 32)
        for a in (90, 210, 330):
            u, v = x + 3.4 * math.cos(math.radians(a)), y - 3.4 * math.sin(math.radians(a))
            p.disc(u, v, 3, (96, 166, 72), (62, 120, 50))
    return p


def watering_trough(w=140, h=44):
    """And Jacob took him rods of green poplar, and pilled white strakes in them, and set them before the flocks in the
    watering troughs (Genesis 30:37). One sees by the flock that it works."""
    p = Pic(w + 8, h + 22)
    p.box(6, 25, w + 6, h + 20, (0, 0, 0, 50), None)
    c = (190, 184, 170)
    p.box(2, 18, w, h + 14, shade(c, 0.76)).box(2, 18, w, h + 4, c).box(9, 23, w - 7, h - 1, WATER)
    p.line([(11, 26), (w - 9, 26)], shade(WATER, 0.7), 3)
    for x in (30, 78, 112):
        p.line([(x, 34), (x + 13, 34)], (196, 228, 244), 2)
    for x in range(26, w, 30):
        p.line([(x, h + 5), (x, h + 13)], shade(c, 0.56))
    for x, dx in ((24, 13), (72, -7), (112, 14)):
        a, b = (x, h - 5), (x + dx, 3)
        p.line([a, b], BLACK, 9).line([a, b], (112, 150, 74), 7)
        for i in range(5):                                                # the white strakes
            u, v = a[0] + (b[0] - a[0]) * (i + 0.6) / 5.4, a[1] + (b[1] - a[1]) * (i + 0.6) / 5.4
            p.line([(u - 4, v + 2), (u + 4, v - 2)], WHITE, 3)
        p.line([(x - 5, h - 4), (x + 5, h - 4)], shade(WATER, 0.7), 2)
    return p


def bales(rng):
    """A stack of hay."""
    p = Pic(150, 112)
    for x, y in ((0, 48), (70, 50), (36, 4)):
        p.paste(hay(rng, 68, 50), x, y)
    return p


def board(lines, w, h, k=3, c=(196, 144, 84), ink=(70, 44, 30), legs=(0.2, 0.8), foot=22):
    """A wooden sign: [lines] of (text, size, colour or None)."""
    p = Pic(w + 8, h + foot + 6)
    p.oval(w * 0.12, h + foot - 6, w * 0.95 + 6, h + foot + 5, (0, 0, 0, 50), None)
    for u in legs:
        p.box(w * u - 3, h - 4, w * u + 4, h + foot, shade(WOOD, 0.85))
    p.box(1, 1, w, h, c)
    for y in range(16, h - 6, 17):
        p.line([(2, y), (w - 1, y)], shade(c, 0.82), 1)
    p.line([(2, 2), (w - 1, 2)], shade(c, 1.4), 2)
    # its nails: between two lines, for beside a letter they are taken for an apostrophe or a full stop
    for x, y in (((5, h // 2), (w - 5, h // 2)) if len(lines) == 2 else ((6, 6), (w - 6, 6), (6, h - 6), (w - 6, h - 6))):
        p.disc(x, y, 2, (90, 80, 76), None)
    total = sum(7 * q + 6 for _, q, _ in lines) - 6
    y = (h - total) // 2 + 1
    for text, q, col in lines:
        art.write(p, w / 2 + 1, y, text, col or ink, q, True)
        y += 7 * q + 6
    return p


def haystack(rng, w=140, h=140, fork=True):
    """What was left of the giant."""
    p = Pic(w + 14, h + 16)
    c = (236, 200, 104)
    cx, cy = w / 2 + 2, h / 2 + 4
    pts = [(cx + (w / 2 - 2) * math.cos(a) * (1 + 0.05 * math.sin(6 * a)), cy + (h / 2 - 3) * math.sin(a) * (1 + 0.05 * math.sin(7 * a + 1))) for a in np.linspace(0, 2 * math.pi, 50)[:-1]]
    p.poly([(x + 7, y + 9) for x, y in pts], (0, 0, 0, 50), None)
    p.poly(pts, shade(c, 0.78))
    for k, dy, q in ((0.86, -5, 0.92), (0.64, -12, 1.0), (0.36, -19, 1.22)):
        p.poly([(cx + (x - cx) * k, cy + (y - cy) * k + dy) for x, y in pts], shade(c, q), shade(c, 0.7))
    for _ in range(170):
        a, r = rng.uniform(0, 6.28), math.sqrt(rng.uniform(0.02, 0.94))
        x, y = cx + (w / 2 - 6) * r * math.cos(a), cy + (h / 2 - 6) * r * math.sin(a) - 8 * (1 - r)
        b = a + rng.uniform(-0.8, 0.8)
        p.line([(x - 4 * math.cos(b), y - 4 * math.sin(b)), (x + 5 * math.cos(b), y + 5 * math.sin(b))], shade(c, [0.66, 0.84, 1.4][int(rng.integers(0, 3))]), 2)
    if fork:
        p.line([(cx + 8, cy - 6), (cx + 58, cy - 62)], BLACK, 7).line([(cx + 8, cy - 6), (cx + 57, cy - 61)], shade(WOOD, 1.3), 5)
        p.line([(cx + 14, cy - 13), (cx + 2, cy + 3)], (120, 126, 140), 3).line([(cx + 10, cy - 16), (cx - 5, cy - 2)], (120, 126, 140), 3).line([(cx + 18, cy - 9), (cx + 9, cy + 9)], (120, 126, 140), 3)
    return p


def gallows():
    """What the bridge with the giant on it leans on, and all that is left there when he is gone: two posts and a beam,
    two torn ropes, and grass that has not seen the sun for a while."""
    p = Pic(172, 312)
    p.d.rounded_rectangle([14, 24, 158, 306], 8, fill=(150, 184, 98))
    for i in range(6):
        p.line([(16, 48 + i * 48), (156, 48 + i * 48)], (134, 170, 86), 3)
    for x in (22, 138):
        p.box(x, 10, x + 13, 304, shade(WOOD, 0.95)).line([(x + 3, 14), (x + 3, 300)], shade(WOOD, 1.4), 3)
    p.box(4, 8, 168, 24, WOOD).line([(6, 11), (166, 11)], shade(WOOD, 1.45), 3)
    for x, n in ((44, 46), (118, 60)):                       # torn ropes
        q = art.curve((x, 14), (x + 9, 14 + n * 0.6), (x - 2, 14 + n))
        p.line(q, BLACK, 8).line(q, (222, 196, 140), 6)
        for k in (-6, 0, 6):
            p.line([q[-1], (q[-1][0] + k, q[-1][1] + 10)], BLACK, 4).line([q[-1], (q[-1][0] + k, q[-1][1] + 9)], (240, 220, 170), 2)
        p.oval(x - 8, 6, x + 8, 26, (222, 196, 140))
    return p


def reserved():
    """The real one comes later, and so do they."""
    p = Pic(300, 76)
    for i in range(5):
        x = 6 + i * 60
        p.oval(x + 4, 58, x + 50, 72, (0, 0, 0, 50), None)
        for u in (6, 34):
            p.line([(x + u, 34), (x + 40 - u, 66)], BLACK, 6).line([(x + u, 34), (x + 40 - u, 65)], shade(WOOD, 1.15), 4)
        p.box(x + 1, 30, x + 41, 38, [(214, 84, 76), (84, 132, 200)][i % 2])
        p.box(x + 3, 4, x + 7, 34, shade(WOOD, 1.15)).box(x + 35, 4, x + 39, 34, shade(WOOD, 1.15))
        p.box(x + 1, 3, x + 41, 17, [(214, 84, 76), (84, 132, 200)][i % 2])
        p.box(x + 10, 19, x + 33, 29, WHITE)                    # somebody has put a card on each
        p.line([(x + 14, 24), (x + 29, 24)], (120, 110, 110), 2)
    return p


def paint_pots():
    """The target is still wet."""
    p = Pic(88, 50)
    for x, c in ((6, art.RED), (40, WHITE)):
        p.oval(x + 4, 32, x + 36, 48, (0, 0, 0, 50), None)
        p.poly([(x, 16), (x + 28, 16), (x + 25, 42), (x + 3, 42)], (150, 156, 172)).oval(x - 1, 9, x + 29, 23, (190, 196, 208)).oval(x + 3, 11, x + 25, 21, c)
        p.poly([(x + 3, 21), (x + 10, 22), (x + 9, 33), (x + 5, 34)], c)
    p.line([(52, 15), (78, 4)], BLACK, 7).line([(53, 15), (77, 5)], shade(WOOD, 1.2), 5)
    p.poly([(42, 14), (54, 9), (58, 17), (46, 22)], WHITE)
    return p


def pebbles_five(rng):
    """Five smooth stones out of the brook (1 Samuel 17:40)."""
    p = Pic(112, 26)
    for i in range(5):
        x, y = 12 + i * 21, 12 + (i % 2) * 3
        c = [(176, 180, 192), (196, 190, 180), (160, 166, 180), (190, 196, 206), (178, 172, 164)][i]
        p.oval(x - 8, y - 4, x + 9, y + 9, (0, 0, 0, 50), None)
        p.oval(x - 8, y - 6, x + 8, y + 6, c).oval(x - 5, y - 4, x, y - 1, shade(c, 1.6), None)
    return p


def poor_hut():
    """One room, one window, one flower."""
    w, h = 100, 146
    p = Pic(w + 8, h + 6)
    p.box(10, 26, w + 5, h + 4, (0, 0, 0, 50), None)
    c, r = (222, 200, 160), (206, 170, 96)
    p.box(8, 70, w - 8, h, c)
    for x, y, a, b in ((14, 100, 20, 10), (70, 126, 18, 10), (62, 78, 16, 8)):                  # where the plaster is gone
        p.d.rectangle([x, y, x + a, y + b], fill=(186, 140, 100), outline=shade(c, 0.6))
    # a thatched roof that sags, with a patch
    p.poly([(1, 82), (10, 26), (26, 10), (50, 15), (76, 8), (92, 24), (100, 80), (76, 86), (50, 80), (24, 87)], r)
    rng = np.random.default_rng(8)
    for _ in range(80):
        x, y = rng.uniform(8, 92), rng.uniform(16, 80)
        p.line([(x, y), (x + rng.uniform(-3, 3), y + 9)], shade(r, [0.72, 0.86, 1.3][int(rng.integers(0, 3))]), 2)
    p.line([(12, 26), (28, 12), (50, 17), (76, 10), (90, 25)], shade(r, 0.6), 2)
    p.poly([(58, 34), (84, 38), (80, 60), (55, 56)], (150, 190, 226)).line([(58, 36), (82, 40)], WHITE, 2)
    for a, b in ((58, 35), (82, 40), (79, 57), (57, 54)):
        p.line([(a - 3, b), (a + 3, b)], BLACK).line([(a, b - 3), (a, b + 3)], BLACK)
    p.box(18, 2, 32, 24, (170, 150, 130)).box(15, 0, 35, 6, (190, 170, 150))
    p.poly([(54, 104), (76, 101), (78, h - 1), (54, h - 1)], (128, 82, 50)).disc(72, 124, 2, art.GOLD)
    p.line([(61, 104), (61, h - 2)], shade((128, 82, 50), 0.7)).line([(69, 103), (69, h - 2)], shade((128, 82, 50), 0.7))
    p.box(20, 112, 42, 130, (110, 176, 214)).line([(31, 112), (31, 130)], BLACK).line([(20, 121), (42, 121)], BLACK)
    p.poly([(24, 130), (38, 130), (36, 138), (26, 138)], (206, 116, 74)).line([(31, 130), (31, 121)], (70, 130, 60), 2)
    art.blossom(p, 31, 119, art.RED, 4)
    return p


def lamb_bed():
    """She ate of his own meat, and drank of his own cup, and lay in his bosom (2 Samuel 12:3)."""
    p = Pic(66, 74)
    p.d.rounded_rectangle([8, 9, 61, 71], 8, fill=(0, 0, 0, 44))
    p.d.rounded_rectangle([4, 4, 57, 67], 8, fill=(176, 122, 72), outline=BLACK)
    p.d.rounded_rectangle([8, 8, 53, 63], 6, fill=(250, 246, 236), outline=shade((176, 122, 72), 0.6))
    p.d.rounded_rectangle([12, 10, 49, 24], 5, fill=(200, 222, 246), outline=BLACK)
    c = (236, 128, 150)
    p.d.rectangle([9, 40, 52, 62], fill=c)
    for x in range(9, 52, 11):
        p.d.rectangle([x, 40, x + 4, 62], fill=shade(c, 1.35))
    for y in range(42, 62, 11):
        p.d.rectangle([9, y, 52, y + 4], fill=shade(c, 0.88))
    p.line([(9, 40), (52, 40)], BLACK)
    return p


def cup():
    """Her own."""
    p = Pic(40, 34)
    p.oval(4, 16, 36, 32, (0, 0, 0, 50), None)
    c = (206, 116, 74)
    p.poly([(4, 10), (34, 10), (29, 28), (9, 28)], c).oval(3, 4, 35, 16, shade(c, 1.3)).oval(7, 6, 31, 14, WATER)
    p.poly([(19, 26), (13, 20), (16, 17), (19, 20), (22, 17), (25, 20)], (250, 246, 236), None)
    return p


def one_sock():
    """The poor man's washing."""
    p = Pic(150, 92)
    for x in (10, 136):
        p.oval(x - 4, 82, x + 12, 91, (0, 0, 0, 50), None)
        p.box(x, 14, x + 4, 88, WOOD)
    line = art.curve((12, 18), (75, 34), (138, 18), 12)
    p.line(line, BLACK, 3).line(line, (250, 246, 234), 1)
    q = Pic(46, 44)
    q.poly([(8, 3), (20, 3), (20, 24), (30, 31), (26, 39), (12, 35), (8, 27)], (96, 156, 210)).line([(9, 10), (19, 10)], WHITE, 3).line([(9, 18), (19, 18)], WHITE, 3)
    q.box(12, 0, 16, 7, shade(WOOD, 1.4)).disc(23, 32, 3, art.SKIN)
    p.paste(q, 60, 24)
    return p


def rich_house(w, h=80):
    """Only its foot is seen, and that is enough."""
    p = Pic(w + 6, h + 6)
    c, r = (244, 232, 210), (206, 112, 84)
    p.box(6, h - 30, w + 4, h + 4, (0, 0, 0, 46), None)
    p.box(4, h - 38, w - 4, h, c)
    for i in range(int(w / 62)):
        x = 26 + i * 62
        p.d.pieslice([x, h - 32, x + 22, h - 10], 180, 360, fill=(110, 80, 130), outline=BLACK)
        p.box(x, h - 21, x + 22, h - 8, (110, 80, 130))
        p.d.rectangle([x + 1, h - 22, x + 21, h - 19], fill=(110, 80, 130))
        p.box(x + 38, h - 38, x + 46, h, WHITE).box(x + 35, h - 6, x + 49, h, WHITE)
    p.box(0, -2, w, h - 36, r)
    for k, y in enumerate(range(4, h - 38, 12)):
        p.line([(1, y), (w - 1, y)], shade(r, 0.86))
        for x in range(8 + k % 2 * 9, w, 18):
            p.line([(x, y), (x, y + 11)], shade(r, 0.86))
    p.box(-2, h - 40, w + 2, h - 34, art.GOLD)
    return p


def abrams_tent(w=226, h=92):
    """Goats' hair, and open to whoever comes by."""
    p = Pic(w + 10, h + 8)
    c = (112, 84, 74)
    p.poly([(10, h - 2), (30, 26), (w - 20, 26), (w + 8, h + 4)], (0, 0, 0, 50), None)
    p.box(18, 34, w - 18, h - 2, (64, 46, 44))
    # inside: a rug, a cushion, a lamp
    p.poly([(66, h - 3), (76, 66), (w - 76, 66), (w - 66, h - 3)], (176, 66, 58)).line([(74, h - 8), (w - 74, h - 8)], art.GOLD, 2).line([(80, 71), (w - 80, 71)], art.GOLD, 2)
    p.oval(w / 2 - 17, 56, w / 2 + 17, 74, (230, 178, 80)).disc(w / 2 + 36, 60, 5, (255, 214, 90))
    # the roof with its poles
    p.poly([(2, 44), (24, 12), (w * 0.33, 20), (w * 0.5, 4), (w * 0.67, 20), (w - 24, 12), (w - 2, 44), (w * 0.67, 50), (w * 0.5, 42), (w * 0.33, 50)], c)
    for k in (0.26, 0.52, 0.76):
        q = [(2 + (24 - 2) * (1 - k), 12 + 32 * k), (w * 0.33, 20 + 30 * k), (w * 0.5, 4 + 38 * k), (w * 0.67, 20 + 30 * k), (w - 2 - 22 * (1 - k), 12 + 32 * k)]
        p.line(q, [(214, 192, 150), shade(c, 0.7), (214, 192, 150)][int(k * 3)], 3)
    p.poly([(40, 24), (60, 26), (58, 38), (38, 37)], (150, 120, 96))
    # the sides, tied back
    p.poly([(18, 44), (56, 48), (44, h - 1), (10, h - 1)], shade(c, 0.86)).poly([(w - 18, 44), (w - 56, 48), (w - 44, h - 1), (w - 10, h - 1)], shade(c, 0.86))
    for x in (54, w - 54):
        p.box(x - 2, 46, x + 2, h - 1, WOOD)
    p.line([(2, 44), (-2, 60)], (222, 196, 140), 2).line([(w - 2, 44), (w + 6, 60)], (222, 196, 140), 2)
    return p


def lots_tent(w=184, h=100):
    """Lot has an eye for what looks well."""
    p = Pic(w + 8, h + 8)
    p.box(12, 30, w + 5, h + 5, (0, 0, 0, 50), None)
    a, b = (72, 160, 172), (250, 244, 232)
    n = 12
    for i in range(n):                                   # walls
        x0, x1 = 8 + i * (w - 16) / n, 8 + (i + 1) * (w - 16) / n
        p.d.rectangle([x0, 52, x1, h - 1], fill=shade(a if i % 2 else b, 0.88))
    p.d.rectangle([8, 52, w - 8, h - 1], outline=BLACK)
    p.poly([(w / 2 - 20, h - 1), (w / 2, 54), (w / 2 + 20, h - 1)], (92, 60, 100))
    p.poly([(w / 2 - 20, h - 1), (w / 2, 54), (w / 2 - 9, h - 1)], a)
    top = lambda u: (w / 2 + (u - 0.5) * w * 0.36, 16 - 10 * (1 - abs(2 * u - 1)))
    low = lambda u: (2 + u * (w - 4), 52)
    for i in range(n):
        u, v = i / n, (i + 1) / n
        p.d.polygon([top(u), top(v), low(v), low(u)], fill=a if i % 2 else b)
    p.poly([top(i / n) for i in range(n + 1)] + [low(1), low(0)], None)
    for i in range(n):
        x0, x1 = low(i / n)[0], low((i + 1) / n)[0]
        p.poly([(x0, 52), (x1, 52), ((x0 + x1) / 2, 63)], art.GOLD if i % 2 else (222, 62, 66))
    for x, y in ((w / 2, 5), (w * 0.33, 14), (w * 0.67, 14)):
        p.box(x - 1, y - 6, x + 1, y, WOOD).disc(x, y - 6, 3, art.GOLD)
    for i in range(5):                                   # and five stars
        p.poly(star_points(w / 2 - 44 + i * 22, 36, 8, 3.4, 5), art.GOLD)
    return p


def arrow_sign(lines, w, h, c=(250, 246, 236), ink=(48, 80, 150)):
    """A finger post, pointing right."""
    p = Pic(w + 30, h + 34)
    p.oval(w * 0.3, h + 22, w * 0.3 + 34, h + 33, (0, 0, 0, 50), None)
    p.box(w * 0.4 - 4, 0, w * 0.4 + 4, h + 28, shade(WOOD, 0.9))
    p.poly([(1, 5), (w, 5), (w + 24, 5 + h / 2), (w, 5 + h), (1, 5 + h)], c)
    p.d.line([(4, 8), (w - 2, 8), (w + 20, 5 + h / 2), (w - 2, 2 + h), (4, 2 + h), (4, 8)], fill=ink, width=2)
    total = sum(7 * q + 5 for _, q, _ in lines) - 5
    y = 6 + (h - total) // 2
    for text, q, col in lines:
        art.write(p, w / 2 + 4, y, text, col or ink, q, True)
        y += 7 * q + 5
    return p


def altar():
    """There Abram called on the name of the Lord (Genesis 13:4)."""
    p = Pic(74, 62)
    p.oval(6, 40, 72, 60, (0, 0, 0, 50), None)
    c = (196, 188, 172)
    for x, y, w, h in ((4, 30, 22, 20), (24, 32, 24, 19), (46, 30, 20, 20), (8, 14, 26, 18), (32, 13, 28, 19)):
        p.d.rounded_rectangle([x, y, x + w, y + h], 6, fill=shade(c, 0.9 + (x % 3) * 0.06), outline=BLACK)
        p.line([(x + 5, y + 4), (x + w - 7, y + 4)], shade(c, 1.5), 2)
    p.line([(16, 14), (50, 6)], BLACK, 7).line([(16, 14), (50, 6)], WOOD, 5).line([(18, 6), (52, 14)], BLACK, 7).line([(18, 6), (52, 14)], shade(WOOD, 1.2), 5)
    return p


def glint():
    """Light that plays on the ground of a basin."""
    p = Pic(26, 14)
    p.line(art.curve((2, 9), (8, 2), (13, 8), 5) + art.curve((13, 8), (18, 13), (24, 6), 5), (178, 236, 236), 2)
    return p


def clear(o, m, u, v, r):
    """Is everything [r] pixels around that place in the mask?"""
    x, y = int(u * C) - o.at0[0], int(v * C) - o.at0[1]
    return r <= x < o.w - r and r <= y < o.h - r and bool(m[y - r:y + r + 1, x - r:x + r + 1].all())


def golden_sheep():
    """What else should a man put up who has everything? It spits, too (the water is a sprite)."""
    p = Pic(120, 134)
    m = MARBLE
    p.oval(14, 100, 108, 130, (150, 226, 230), None).oval(20, 104, 102, 126, (60, 160, 172), None)
    p.box(32, 84, 88, 114, shade(m, 0.86)).box(26, 76, 94, 88, m).box(26, 110, 94, 118, m)
    p.box(48, 94, 72, 106, art.GOLD)
    g, d = (246, 204, 62), (206, 156, 36)
    for x in (42, 50, 68, 76):
        p.box(x - 3, 58, x + 3, 78, d)
    for x, y, r in ((40, 46, 13), (54, 36, 13), (70, 38, 13), (80, 50, 12), (70, 58, 13), (52, 58, 13)):
        p.disc(x, y, r, g)
    p.d.ellipse([36, 32, 84, 66], fill=g)
    for x, y in ((48, 42), (62, 38), (74, 46), (56, 54), (68, 56), (44, 54)):
        p.d.arc([x - 7, y - 6, x + 7, y + 7], 190, 350, fill=d, width=2)
    p.d.arc([44, 28, 70, 44], 195, 290, fill=(255, 244, 180), width=3)
    p.poly([(38, 28), (26, 22), (20, 30), (16, 40), (22, 46), (34, 48), (42, 42)], shade(d, 1.05))     # its head, looking left
    p.poly([(36, 28), (46, 22), (48, 30), (40, 34)], d)
    p.disc(38, 26, 6, g).disc(31, 24, 6, g)
    p.disc(27, 33, 3, WHITE).dot(26, 33, BLACK).dot(27, 34, BLACK)
    p.line([(17, 41), (22, 42)], BLACK, 2)
    return p


def says(text, k=3, c=WHITE, ink=(200, 48, 52), left=True):
    """A small sign on a stick, for those who are asked something."""
    w = art.text_width(text, k) + 16
    p = Pic(w + 4, 7 * k + 34)
    x = 12 if left else w - 12
    p.line([(x, 7 * k + 8), (x, 7 * k + 32)], BLACK, 6).line([(x, 7 * k + 8), (x, 7 * k + 31)], WOOD, 4)
    p.box(1, 1, w, 7 * k + 11, c)
    art.write(p, w / 2 + 1, 6, text, ink, k, True)
    return p


def fig_tree(rng, r=36):
    """With the leaves that everybody knows."""
    p = tree(rng, r, (98, 160, 86))
    m = r + 5
    for i in range(13):
        a, b = i * 2.4, r * 0.80 * math.sqrt((i + 0.5) / 13)
        x, y = m + b * math.cos(a), m + b * math.sin(a)
        q = [(0, -10), (3, -4), (9, -7), (6, 1), (9, 7), (2, 6), (0, 11), (-2, 6), (-9, 7), (-6, 1), (-9, -7), (-3, -4)]
        t = rng.uniform(-0.8, 0.8)
        p.poly([(x + u * math.cos(t) - v * math.sin(t), y + u * math.sin(t) + v * math.cos(t)) for u, v in q], shade((112, 176, 86), rng.uniform(0.9, 1.25)), (52, 100, 48))
        if i % 3 == 0:
            p.oval(x + 7, y + 4, x + 16, y + 14, (120, 72, 132), (66, 40, 76))
    return p


def bramble():
    """If in truth ye anoint me king over you, then come and put your trust in my shadow (Judges 9:15). It has none."""
    p = Pic(112, 104)
    p.oval(12, 78, 106, 102, (0, 0, 0, 50), None)
    # a throne of a stump
    p.oval(26, 72, 88, 98, shade(WOOD, 0.7)).oval(26, 66, 88, 90, shade(WOOD, 1.4))
    c = (128, 112, 78)
    rng = np.random.default_rng(6)
    for i in range(30):
        a = math.radians(180 + 180 * (i % 15) / 14) + rng.uniform(-0.15, 0.15)
        r = rng.uniform(26, 42)
        q = art.curve((57, 78), (57 + r * 0.9 * math.cos(a), 78 + r * 0.4 * math.sin(a)), (57 + r * math.cos(a), 76 + r * 1.15 * math.sin(a)), 6)
        p.line(q, BLACK, 5).line(q, shade(c, rng.uniform(0.8, 1.2)), 3)
        for k in (2, 3, 4, 5):                                            # thorns
            x, y = q[k]
            p.line([(x, y), (x + rng.uniform(-7, 7), y - rng.uniform(2, 7))], (70, 56, 44), 2)
    for i in range(9):
        a = math.radians(195 + 150 * i / 8)
        p.oval(57 + 30 * math.cos(a) - 5, 74 + 36 * math.sin(a) - 4, 57 + 30 * math.cos(a) + 5, 74 + 36 * math.sin(a) + 4, (126, 160, 78), (60, 90, 44))
    # very pleased with itself, under a crown that is a little large
    for k in (-1, 1):
        p.oval(57 + k * 11 - 7, 48, 57 + k * 11 + 7, 62, WHITE).box(57 + k * 11 - 1, 54, 57 + k * 11 + 1, 58, BLACK)
        p.line([(57 + k * 4, 46), (57 + k * 18, 43)], BLACK, 3)
    p.d.chord([45, 56, 69, 74], 10, 170, fill=WHITE, outline=BLACK)
    p.poly([(36, 38), (30, 14), (44, 26), (57, 6), (70, 26), (84, 14), (78, 38)], art.GOLD)
    p.box(36, 32, 78, 39, art.GOLD)
    for x, q in ((44, art.RED), (57, (90, 130, 230)), (70, art.RED)):
        p.disc(x, 35, 3, q)
    return p


def baby_on_board():
    """Whoever drives in a basket (Exodus 2:3)."""
    p = Pic(124, 150)
    w = (188, 224, 244)
    p.d.ellipse([44, 132, 80, 147], outline=w, width=2)
    p.box(59, 100, 65, 141, shade(WOOD, 0.95))
    p.poly([(62, 1), (121, 60), (62, 119), (3, 60)], (252, 216, 54))
    p.d.line([(62, 8), (114, 60), (62, 112), (10, 60), (62, 8)], fill=BLACK, width=3)
    for i, line in enumerate(("BABY", "ON", "BOARD")):
        art.write(p, 63, 28 + i * 20, line, BLACK, 2, True)
    return p


def naboth(rng, w=208, h=112):
    """The LORD forbid it me, that I should give the inheritance of my fathers unto thee (1 Kings 21:3). The king would
    like it for a garden of herbs, as it is near unto his house; he has begun on both sides already."""
    p = Pic(w + 8, h + 8)
    p.box(4, 4, w + 3, h + 3, (134, 176, 92))
    q = vines(rng, w - 14, 62)
    p.paste(q, 10, 2)
    # a crooked little fence, and his answer
    for i, u in enumerate(range(3, w, 14)):
        d = (i * 7) % 5 - 2
        p.poly([(u, h - 40 + d), (u + 4, h - 46 + d), (u + 8, h - 40 + d), (u + 8, h + 2), (u, h + 2)], shade(WOOD, 1.3))
    p.box(2, h - 42, w + 5, h + 4, (250, 246, 236))
    art.write(p, w / 2 + 4, h - 38, "NOT FOR SALE", (206, 48, 52), 3, True)
    art.write(p, w / 2 + 4, h - 13, "NABOTH", (70, 44, 30), 2, True)
    return p


def wicked_tents(w=250, h=112):
    """... than to dwell in the tents of wickedness (Psalm 84:10)."""
    p = Pic(w + 10, h + 12)
    c = [(82, 58, 96), (66, 48, 80), (98, 60, 84)]
    for x, y, a, b, k in ((6, 26, 104, 74, 1), (146, 30, 100, 70, 2), (62, 4, 134, 98, 0)):
        p.poly([(x + 8, y + b + 4), (x + a / 2 + 10, y + 12), (x + a + 12, y + b + 6)], (0, 0, 0, 52), None)
        p.line([(x + a / 2 - 5, y + 1), (x + a / 2 + 7, y + 16)], WOOD, 3).line([(x + a / 2 + 5, y + 1), (x + a / 2 - 7, y + 16)], WOOD, 3)
        p.poly([(x, y + b), (x + a / 2 - 3, y + 8), (x + a / 2 + 3, y + 8), (x + a, y + b), (x + a * 0.8, y + b + 5), (x + a * 0.6, y + b), (x + a * 0.4, y + b + 5), (x + a * 0.2, y + b)], c[k])
        for i in (1, 3):
            p.poly([(x + a * i / 4 - 4, y + b), (x + a / 2, y + 8), (x + a * i / 4 + 12, y + b)], shade(c[k], 1.3), None)
        p.poly([(x + a / 2 - 15, y + b + 1), (x + a / 2, y + b * 0.42), (x + a / 2 + 15, y + b + 1)], (40, 26, 40))
        p.poly([(x + a * 0.18, y + b - 16), (x + a * 0.27, y + b - 20), (x + a * 0.30, y + b - 8), (x + a * 0.21, y + b - 5)], (150, 110, 90))      # a patch
        for u in (-5, 5):                                               # who looks out there?
            p.d.ellipse([x + a / 2 + u - 3, y + b * 0.72 - 3, x + a / 2 + u + 3, y + b * 0.72 + 3], fill=(250, 210, 70))
            p.d.rectangle([x + a / 2 + u - 1, y + b * 0.72 - 2, x + a / 2 + u, y + b * 0.72 + 2], fill=BLACK)
    # a red lantern
    p.line([(128, 6), (128, 22)], BLACK, 2)
    p.oval(120, 20, 136, 40, (236, 70, 60)).line([(124, 22), (136 - 4, 22)], GOLD_, 2).line([(124, 38), (132, 38)], GOLD_, 2)
    return p


GOLD_ = art.GOLD


def swallows_nest():
    """Yea, the sparrow hath found an house, and the swallow a nest for herself, where she may lay her young, even thine
    altars (Psalm 84:3). Here is the ledge that keeps it dry; the nest of mud, and who sits in it, are a sprite."""
    p = Pic(113, 96)
    p.oval(12, 78, 111, 94, (0, 0, 0, 50), None)
    wall, tile = (242, 234, 214), (200, 92, 68)
    p.box(18, 30, 94, 88, wall)
    for x, y in ((20, 78), (81, 78), (20, 66), (81, 52)):                       # a few stones show
        p.d.rectangle([x, y, x + 10, y + 7], outline=shade(wall, 0.80))
    p.d.rectangle([19, 36, 93, 43], fill=shade(wall, 0.72))                    # the shade under the ledge
    p.box(10, 28, 102, 35, shade(WOOD, 1.05)).line([(12, 30), (100, 30)], shade(WOOD, 1.4))
    p.poly([(2, 28), (15, 2), (97, 2), (110, 28)], tile)
    for k, y in enumerate((9, 16, 23)):
        i = 13 * (28 - y) / 26
        p.line([(3 + i, y), (109 - i, y)], shade(tile, 0.72))
        for x in range(int(9 + i + k % 2 * 6), int(106 - i), 12):
            p.line([(x, y), (x, y + 6)], shade(tile, 0.72))
    p.line([(16, 4), (96, 4)], shade(tile, 1.5), 2)
    return p


def dry_wall(o, m, rng, c=(206, 188, 152)):
    """Stones out of the field, laid on each other: nobody walks there."""
    o.mark(m)
    o.a[shift(m, 5, 9) & ~m & ~o.way] *= 0.80
    o.fill(m, shade(c, 0.50))
    ys, xs = np.nonzero(m)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    rows = max(1, round((y1 - y0) / 15))
    for r in range(rows):
        v = y0 + (r + 0.5) * (y1 - y0) / rows
        u = x0 - rng.uniform(0, 20)
        while u < x1:
            w = rng.uniform(17, 38)
            h = (y1 - y0) / rows + rng.uniform(-1, 2)
            k = shade(c, rng.uniform(0.84, 1.16))
            p = Pic(int(w) + 4, int(h) + 4)
            p.d.rounded_rectangle([1, 1, w, h], 6, fill=shade(k, 0.80), outline=(58, 46, 40))
            p.d.rounded_rectangle([2, 2, w - 1, h - 4], 5, fill=k)
            p.line([(6, 4), (w - 8, 4)], shade(k, 1.5), 2)
            a, b = int(u), int(v - h / 2)
            im = np.asarray(p.im)
            ya, yb, xa, xb = max(0, b), min(o.h, b + im.shape[0]), max(0, a), min(o.w, a + im.shape[1])
            if ya < yb and xa < xb:
                q = im[ya - b:yb - b, xa - a:xb - a]
                k2 = (q[..., 3] > 0) & m[ya:yb, xa:xb]
                o.a[ya:yb, xa:xb][k2] = q[..., :3][k2]
            u += w - 1


def lots_wife():
    """She looked back (Genesis 19:26). The goats are delighted."""
    p = Pic(70, 116)
    c, d = (250, 250, 252), (214, 220, 232)
    p.oval(8, 96, 66, 115, (0, 0, 0, 50), None)
    p.poly([(10, 108), (14, 96), (24, 90), (46, 90), (56, 97), (62, 108), (50, 112), (22, 112)], d)
    p.poly([(20, 102), (18, 74), (24, 52), (34, 44), (46, 48), (52, 62), (50, 82), (54, 102)], c)
    p.poly([(38, 46), (46, 48), (52, 62), (50, 82), (54, 102), (44, 102), (43, 70)], d, None)
    for a, b in (((26, 60), (24, 98)), ((34, 64), (33, 100))):
        p.line([a, b], d, 2)
    # her hand above her eyes, her face to the right, where Sodom lies
    p.poly([(23, 54), (12, 66), (20, 80), (28, 74), (22, 67), (30, 58)], c)
    p.oval(22, 16, 50, 46, c)
    p.d.chord([19, 12, 49, 48], 120, 300, fill=d, outline=BLACK)
    p.poly([(20, 28), (16, 48), (26, 54), (28, 40)], d)
    p.d.ellipse([36, 27, 39, 31], fill=(120, 128, 150))
    p.d.ellipse([44, 27, 47, 31], fill=(120, 128, 150))
    p.d.arc([37, 34, 47, 40], 200, 340, fill=(120, 128, 150), width=2)
    p.poly([(50, 56), (62, 40), (60, 34), (46, 25), (41, 19), (37, 22), (43, 29), (53, 38), (44, 50)], c)
    for x, y in ((14, 104), (58, 105), (30, 109), (44, 108), (24, 104)):
        p.d.rectangle([x, y, x + 3, y + 3], fill=WHITE, outline=(170, 178, 196))
    for x, y in ((28, 72), (46, 88), (30, 24)):
        p.poly(star_points(x, y, 5, 1.6, 4), WHITE, None)
    return p


def like_egypt(w=150, h=74):
    """The plain was like the land of Egypt (Genesis 13:10): here is what the gardener made of that."""
    p = Pic(w + 10, h + 10)
    p.poly([(8, h + 6), (w * 0.45, 12), (w + 8, h + 6)], (0, 0, 0, 52), None)
    q = art.leafy(w, h, lambda d: d.polygon([(2, h - 3), (w * 0.42, 1), (w * 0.46, 1), (w - 4, h - 3)], fill=1), HEDGE, 7, 5)
    p.paste(q, 0, 2)
    p.line([(w * 0.44 + 1, 5), (w * 0.60, h - 5)], shade(HEDGE, 0.55), 2)
    for i in range(1, 5):
        y = 2 + i * (h - 6) / 5
        k = i / 5
        p.line([(w * 0.42 * (1 - k) + 6, y), (w * (0.44 + 0.15 * k), y)], shade(HEDGE, 0.70), 2)
    # and a small sphinx beside it, with a flower
    return p


def dust_count():
    """And I will make thy seed as the dust of the earth, so that if a man can number the dust ... (Genesis 13:16)."""
    p = board([], 176, 48, c=(238, 224, 190), foot=8)
    art.write(p, 89, 6, "DUST COUNT", (70, 44, 30), 2, True)
    for i in range(5):
        x = 18 + i * 31
        for k in range(4 if i < 4 else 2):
            p.line([(x + k * 5, 26 + (k * 7 + i) % 3), (x + k * 5 + 1, 41 + (k * 5 + i) % 3)], (190, 60, 52), 2)
        if i < 4:
            p.line([(x - 4, 40), (x + 19, 27)], (190, 60, 52), 2)
    return p


def olive(rng, r=30):
    """Grey and green, on its dry terrace."""
    return tree(rng, r, [(134, 150, 104), (122, 142, 96), (146, 156, 108)][int(rng.integers(0, 3))])


def grate(w=258):
    """Where a brook goes under the ground."""
    p = Pic(w, 50)
    p.box(2, 2, w - 3, 47, shade(STONE, 0.9))
    p.box(12, 6, w - 13, 30, (38, 66, 98), None)
    for x in range(22, w - 14, 17):
        p.line([(x, 6), (x, 30)], BLACK, 5).line([(x, 6), (x, 30)], (120, 126, 138), 3)
    p.line([(12, 30), (w - 13, 30)], BLACK).line([(12, 3), (12, 30)], BLACK).line([(w - 13, 3), (w - 13, 30)], BLACK)
    for x in range(30, w - 20, 34):
        p.line([(x, 31), (x, 46)], shade(STONE, 0.66))
    p.line([(4, 32), (w - 5, 32)], shade(STONE, 1.5), 2)
    return p


def sling_stone(p, x, y, r=25):
    """The winner: smooth and round, as one looks for them in a brook (1 Samuel 17:40), and rather pleased with itself.
    It stands on (x, y); the colours are those of the stones that fly here."""
    c, y = (166, 170, 182), y - r + 2
    p.d.ellipse([x - r - 2, y - r + 3, x + r + 2, y + r - 3], fill=c, outline=BLACK)
    p.d.chord([x - r + 1, y - r + 6, x + r - 1, y + r - 5], 25, 155, fill=shade(c, 0.84))
    p.d.ellipse([x - 17, y - 14, x - 7, y - 7], fill=(228, 232, 238))
    # eyes that smile, and a chin that is held up
    for k in (-1, 1):
        p.d.arc([x + k * 9 - 5, y - 2, x + k * 9 + 5, y + 9], 190, 350, fill=BLACK, width=3)
        p.d.ellipse([x + k * 16 - 4, y + 5, x + k * 16 + 3, y + 10], fill=(240, 150, 150))
    p.d.arc([x - 8, y + 1, x + 8, y + 15], 15, 165, fill=BLACK, width=2)
    # a laurel wreath, worn as emperors do: open over the forehead
    leaf, dark = (92, 178, 84), (30, 84, 40)
    for k in (-1, 1):
        stem = [(x + k * (r + 1) * math.sin(math.radians(t)), y - 1 - (r - 3) * math.cos(math.radians(t))) for t in range(12, 104, 6)]
        p.d.line(stem, fill=dark, width=3)
        for i, (u, v) in enumerate(stem[1::3]):
            t = math.radians(-90 + k * (20 + i * 18)) - k * 1.15                 # they all point to the open end
            for w, m in ((0.62, 1.2), (-0.62, 0.96)):
                g = t + w
                q = [(u + 14 * f * math.cos(g) - e * math.sin(g), v + 14 * f * math.sin(g) + e * math.cos(g)) for f, e in ((0, 0), (0.35, 3), (0.7, 2.4), (1, 0), (0.7, -2.4), (0.35, -3))]
                p.poly(q, shade(leaf, m), dark)
    return p


def laid_sling(p, x, y):
    """The same leather and the same cords as on the round slabs; (x, y) is the pouch's foot."""
    cord, pouch = (134, 80, 38), (176, 108, 56)
    for q in (art.curve((x - 9, y - 7), (x - 25, y - 16), (x - 10, y - 26), 10) + art.curve((x - 10, y - 26), (x + 4, y - 34), (x + 14, y - 24), 10),
              art.curve((x + 9, y - 7), (x + 22, y - 6), (x + 17, y + 10), 9) + art.curve((x + 17, y + 10), (x + 13, y + 22), (x + 20, y + 30), 9)):
        p.d.line(q, fill=BLACK, width=5, joint="curve")
        p.d.line(q, fill=cord, width=3, joint="curve")
    u, v = x + 18, y - 19
    p.d.ellipse([u - 6, v - 6, u + 6, v + 6], outline=BLACK, width=5)                  # the loop for the finger
    p.d.ellipse([u - 5, v - 5, u + 5, v + 5], outline=cord, width=3)
    p.poly([(x - 14, y - 9), (x - 7, y - 14), (x + 7, y - 14), (x + 14, y - 9), (x + 11, y - 2), (x + 4, y + 2), (x - 4, y + 2), (x - 11, y - 2)], pouch)
    p.d.arc([x - 10, y - 13, x + 10, y - 1], 15, 165, fill=shade(pouch, 0.62), width=2)
    p.line([(x - 7, y - 12), (x + 6, y - 12)], shade(pouch, 1.4))
    return p


def podium(w=288, h=106):
    """The race is not to the swift (Ecclesiastes 9:11): the stone, the tortoise, and David. The picture's row 10 is the
    upper edge of the bed that it stands in."""
    p = Pic(w, h)
    c = (244, 240, 232)
    steps = [(78, 206, 61, "1", art.GOLD), (6, 78, 75, "2", (206, 212, 224)), (206, 282, 83, "3", (222, 150, 96))]
    for x0, x1, y, t, q in steps:
        p.box(x0, y, x1, h - 3, shade(c, 0.84)).box(x0 - (2 if t == "1" else 0), y - 5, x1 + (2 if t == "1" else 0), y + 2, c)
    for x0, x1, y, t, q in steps:
        m, k = {"1": 126, "2": 40, "3": 240}[t], 3 if t == "1" else 2
        m0 = (y + 3 + h - 3) // 2                             # the middle of the step's front
        p.box(m - 5 * k - 3, m0 - 4 * k - 1, m + 5 * k + 3, m0 + 4 * k + 1, q)
        art.write(p, m + 1, m0 - 7 * k // 2, t, BLACK, k, True)
    # 1: the stone, and what it owes everything to
    sling_stone(p, 126, 57)
    laid_sling(p, 178, 56)
    # 2: the tortoise with her medal
    x, y = 36, 70
    skin = (178, 200, 96)
    for u in (-24, 12):
        p.oval(x + u, y - 9, x + u + 13, y + 1, skin)
    art.rope(p, [(x + 18, y - 8), (x + 28, y - 22)], skin, 9)
    p.d.pieslice([x - 28, y - 36, x + 24, y + 22], 180, 360, fill=(150, 110, 62), outline=BLACK)
    for u in (-15, -2, 11):
        p.poly([(x + u - 7, y - 10), (x + u - 4, y - 24 + abs(u + 2) // 3), (x + u + 4, y - 24 + abs(u + 2) // 3), (x + u + 7, y - 10)], (190, 146, 84), (100, 70, 40))
    p.box(x - 28, y - 9, x + 24, y - 5, (190, 146, 84))
    p.oval(x + 20, y - 36, x + 40, y - 18, skin)
    p.box(x + 32, y - 30, x + 34, y - 27, BLACK).d.arc([x + 28, y - 28, x + 38, y - 21], 20, 140, fill=BLACK)
    p.line([(x + 25, y - 13), (x + 20, y - 3)], (70, 110, 200), 3).disc(x + 19, y, 5, (216, 222, 232))
    # 3: David, out of breath
    x, y = 260, 77                                      # (beside the button, which would hide him)
    art.body(p, x, y - 28, y - 5, 12, 14, WHITE, belt=(120, 84, 50))
    art.head(p, x, y - 40, 11, (234, 192, 146), "shut", 0, "o", hair=((240, 130, 34), "mop"), blush=True)
    for u, v in ((-19, -50), (18, -52), (-17, -38)):
        p.d.polygon([(x + u, y + v), (x + u + 3, y + v + 7), (x + u - 3, y + v + 7)], fill=(150, 210, 250), outline=BLACK)
    art.arm(p, x - 11, y - 24, [(-7, 8), (2, 15)], WHITE, (234, 192, 146))
    art.arm(p, x + 11, y - 24, [(7, 8), (-2, 15)], WHITE, (234, 192, 146))
    p.line([(x - 6, y - 27), (x, y - 15)], (70, 110, 200), 2).line([(x + 6, y - 27), (x, y - 15)], (70, 110, 200), 2).disc(x, y - 13, 4, (222, 150, 96))
    return p


def asahel():
    """As light of foot as a wild roe (2 Samuel 2:18): in stone he does not get far."""
    p = Pic(104, 158)
    p.oval(12, 138, 100, 157, (0, 0, 0, 52), None)
    m, d = (238, 236, 230), (196, 194, 190)
    p.box(12, 116, 88, 150, shade(STONE, 0.86)).box(8, 110, 92, 118, STONE).box(8, 146, 92, 152, STONE)
    art.write(p, 50, 125, "ASAHEL", (92, 82, 70), 2, True)
    leg = lambda pts: art.rope(p, pts, m, 9)
    leg([(50, 74), (66, 88), (82, 82)])                    # the leg behind
    leg([(48, 74), (34, 92), (38, 109)])
    for x, y in ((84, 80), (38, 108)):                      # feet with wings on them
        p.oval(x - 6, y - 4, x + 7, y + 4, m)
        for k in range(3):
            p.poly([(x + 2, y - 3), (x + 9 + k * 4, y - 14 + k * 3), (x + 8, y - 1 + k)], WHITE)
    p.poly([(40, 44), (62, 40), (64, 74), (56, 82), (40, 80)], m)
    p.line([(46, 50), (52, 78)], d, 2).line([(56, 46), (59, 76)], d, 2)
    art.rope(p, [(60, 46), (76, 54), (84, 42)], m, 7)
    art.rope(p, [(43, 48), (28, 58), (16, 50)], m, 7)
    p.disc(46, 30, 12, m)
    p.poly([(36, 22), (50, 15), (66, 18), (60, 26), (48, 24)], d)
    p.dot(39, 29, BLACK).dot(39, 30, BLACK).dot(45, 29, BLACK).dot(45, 30, BLACK).line([(39, 36), (44, 36)], BLACK)
    p.poly([(78, 34), (70, 30), (72, 27)], (246, 180, 60)).oval(70, 20, 92, 36, (170, 176, 194)).disc(74, 21, 6, (140, 146, 166)).dot(72, 20, BLACK)       # a pigeon on his hand
    return p


def grandstand(rng, w=348, h=138):
    """Everybody has come."""
    p = Pic(w + 8, h + 8)
    p.box(8, 12, w + 6, h + 6, (0, 0, 0, 50), None)
    c = (186, 126, 72)
    for i in range(3):
        y = 46 + i * 30
        p.box(2, y, w, y + 32, shade(c, 0.9 + 0.1 * i))
        p.box(2, y, w, y + 5, shade(c, 1.35))
    wool = [(250, 248, 240), (110, 100, 108), (250, 248, 240), (232, 214, 180)]
    for i in range(3):
        y = 48 + i * 30
        n = 7 - i % 2
        for j in range(n):
            x = (j + 0.5 + (0.0 if i % 2 == 0 else 0.0)) * (w - 10) / n + 6
            k = (i * 7 + j * 5) % 8
            if k in (0, 3, 5, 6):                           # sheep
                q = flock_sheep(rng, 0.66, wool[(i + j) % 4], True)
                p.paste(q, int(x - q.im.width / 2), int(y - 31))
            elif k in (1, 7):                               # frogs
                g = (116, 196, 70) if k == 1 else (84, 176, 110)
                p.oval(x - 13, y - 18, x + 13, y + 1, g)
                for s in (-1, 1):
                    p.disc(x + s * 7, y - 18, 5, g).disc(x + s * 7, y - 18, 3, WHITE, None).box(x + s * 7 - 1, y - 19, x + s * 7, y - 17, BLACK, None)
                p.d.arc([x - 8, y - 16, x + 8, y - 5], 20, 160, fill=BLACK)
            else:                                           # hens
                q = art.hen(k % 2, (240, 190, 96) if k == 2 else (206, 122, 66))
                p.paste(q, int(x - 22), int(y - 36))
        p.box(2, y + 1, w, y + 6, shade(c, 1.1))
    # an awning on two poles
    for x in (6, w - 8):
        p.box(x - 2, 4, x + 3, h, WOOD)
    n = 14
    for i in range(n):
        x0, x1 = 2 + i * (w - 2) / n, 2 + (i + 1) * (w - 2) / n
        a = (222, 62, 66) if i % 2 else WHITE
        p.d.rectangle([x0, 2, x1, 12], fill=a)
        p.d.pieslice([x0, 6, x1, 18], 0, 180, fill=a, outline=BLACK)
    p.d.rectangle([2, 0, w, 12], outline=BLACK)
    return p


def bunting(w, h=30, n=9):
    """Little flags on a line."""
    p = Pic(w, h)
    line = art.curve((1, 3), (w / 2, h - 8), (w - 2, 3), 20)
    p.line(line, BLACK, 2)
    for i in range(n):
        x, y = line[int((i + 0.5) / n * 20)]
        p.poly([(x - 7, y), (x + 7, y), (x, y + 15)], [art.RED, art.GOLD, (110, 128, 232), WHITE][i % 4])
    return p


def fruit_tree(rng, r=42, fruit=(206, 44, 60), ladders=True):
    """Apples, and a ladder that somebody has forgotten."""
    t = tree(rng, r, (100, 160, 70), fruit, 17)
    p = Pic(t.im.width + 30, t.im.height + 14)
    p.paste(t, 0, 0)
    if ladders:
        q = ladder(74).im.rotate(-14, Image.BICUBIC, expand=True)
        p.im.alpha_composite(q, (t.im.width - 34, t.im.height - q.height + 12))
        p.d = ImageDraw.Draw(p.im)
    return p


def knowledge(rng, w=160, h=152):
    """The tree of the knowledge of good and evil (Genesis 2:17), its fence, and who lives in it."""
    p = Pic(w, h)
    t = tree(rng, 62, (74, 142, 68))
    p.paste(t, 12, 0)
    x, y = 12 + 67, 67
    # the serpent has made itself at home
    c, d = art.SERPENT, (222, 96, 60)
    for q in (art.curve((x + 40, y - 34), (x + 6, y - 58), (x - 34, y - 32), 12), art.curve((x - 46, y - 2), (x - 14, y - 22), (x + 30, y + 2), 12), art.curve((x - 22, y + 24), (x + 2, y + 10), (x + 22, y + 26), 9)):
        p.d.line(q, fill=(40, 92, 44), width=23, joint="curve")
        p.d.line(q, fill=BLACK, width=17, joint="curve")
        p.d.line(q, fill=c, width=14, joint="curve")
        for k in range(1, len(q) - 1, 2):
            u, v = q[k]
            p.poly([(u - 6, v), (u, v - 4), (u + 6, v), (u, v + 4)], d, None)
        for u, v in (q[0], q[-1]):                                       # it goes in under the leaves
            for _ in range(7):
                a, b = u + rng.uniform(-11, 11), v + rng.uniform(-9, 9)
                p.oval(a - 7, b - 5, a + 7, b + 6, shade((74, 142, 68), rng.uniform(0.86, 1.2)), (44, 92, 42))
    for i in range(9):                                                   # good to look at
        a = i * 2.4 + 0.5
        u, v = x + 47 * math.sqrt((i + 0.6) / 9) * math.cos(a), y + 47 * math.sqrt((i + 0.6) / 9) * math.sin(a)
        p.disc(u, v, 8, (214, 40, 48)).d.arc([u - 6, v - 6, u + 4, v + 4], 180, 270, fill=(255, 190, 190), width=2)
        p.line([(u, v - 7), (u + 2, v - 11)], BLACK, 2)
    # a fence, for those who cannot leave it alone
    for u in range(8, w - 8, 11):
        p.poly([(u, 112), (u + 4, 106), (u + 8, 112), (u + 8, 146), (u, 146)], WHITE)
    p.box(5, 118, w - 6, 122, WHITE).box(5, 136, w - 6, 140, WHITE)
    p.box(8, 116, w - 9, 139, (250, 246, 236))
    art.write(p, w / 2, 121, "NOT THIS ONE", (206, 48, 52), 2, True)
    return p


def vines(rng, w, h=78):
    """A row of the king's vineyard, with room for a fox between the leaves."""
    p = Pic(w, h)
    p.oval(4, h - 16, w - 2, h - 1, (0, 0, 0, 50), None)
    for x in range(8, w, 62):
        p.box(x, 6, x + 6, h - 8, shade(WOOD, 1.1))
    for y in (18, 36):
        p.line([(4, y), (w - 6, y)], BLACK, 4).line([(4, y), (w - 6, y)], (196, 190, 176), 2)
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    for i in range(int(w / 9)):
        x, y = 10 + i * (w - 22) / (w / 9) + rng.uniform(-4, 4), rng.uniform(13, 47)
        r = rng.uniform(8, 14)
        d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=1)
    for x in range(39, w - 10, 62):
        d.rectangle([x - 4, 40, x + 2, h - 9], fill=1)
    q = art.bushy(np.asarray(m) > 0, (104, 162, 66), 4, 3)
    p.im.alpha_composite(q.im.crop((1, 1, w + 1, h + 1)))
    p.d = ImageDraw.Draw(p.im)
    g = (128, 74, 172)
    for i in range(int(w / 26)):                                          # grapes
        x, y = 16 + i * 26 + rng.uniform(-4, 4), 24 + (i % 3) * 11
        for dx, dy in ((-7, 0), (0, 0), (7, 0), (-4, 6), (4, 6), (0, 12)):
            p.disc(x + dx, y + dy, 4, shade(g, 1.0 if dy else 1.16), shade(g, 0.4)).dot(x + dx - 1, y + dy - 2, WHITE)
    return p


def doormat(w=74, h=74):
    p = Pic(w, h)
    c = (176, 126, 78)
    for x in range(5, w - 4, 6):
        p.line([(x, 2), (x, h - 3)], shade(c, 1.3), 2)
    p.box(3, 7, w - 4, h - 8, c).d.rectangle([8, 12, w - 9, h - 13], outline=shade(c, 0.6), width=2)
    return p


def kitchen_plot(kind, rng):
    """Rows of something good to eat."""
    p = soil(160, 100)
    if kind == "pumpkin":
        for x, y, r in ((26, 25, 20), (74, 27, 16), (124, 24, 19), (48, 66, 16), (98, 68, 20)):
            q = pumpkin(rng, r)
            p.paste(q, int(x - r), int(y - r))
        return p
    for r in range(2):
        for k in range(4):
            a, b = 20 + k * 40, 27 + r * 48
            if kind == "beans":
                if r:
                    q = bean_pole(rng)
                    p.paste(q, int(a - q.im.width / 2), int(b - 74))
            else:
                q = {"cabbage": lambda: cabbage(rng), "purple": lambda: cabbage(rng, (164, 112, 178)), "salad": lambda: cabbage(rng, (190, 214, 100)), "carrot": lambda: carrot(rng)}[kind]()
                p.paste(q, int(a - q.im.width / 2), int(b - q.im.height / 2))
    return p


def falling_giants():
    """A warning, as on a mountain road: they come down over the brook."""
    p = Pic(84, 100)
    p.oval(24, 88, 70, 99, (0, 0, 0, 52), None)
    p.box(39, 66, 44, 94, (150, 154, 164))
    p.poly([(41.5, 1), (82, 71), (1, 71)], (216, 44, 44))
    p.poly([(41.5, 15), (70, 64), (13, 64)], (252, 250, 244))
    # the brook, and somebody large on his way over it
    for k in range(2):
        q = [(18 + 6 * k + i * 6, 60 - 4 * k + (2 if i % 2 else 0)) for i in range(9 - 2 * k)]
        p.line(q, (58, 130, 206), 2)
    f = (52, 44, 48)
    p.line([(56, 54), (40, 40)], f, 7)                      # his body
    p.d.ellipse([28, 28, 41, 41], fill=f)
    p.d.polygon([(25, 33), (36, 24), (39, 28), (28, 37)], fill=f)       # the pot
    p.line([(47, 46), (38, 51)], f, 3).line([(47, 45), (52, 36)], f, 3)
    p.line([(56, 54), (62, 50)], f, 4).line([(56, 54), (58, 59)], f, 4)
    for r in (15, 20):
        p.d.arc([56 - r - 14, 54 - r - 14, 56 + r + 14, 54 + r + 14], 246 + r, 262 + r, fill=f, width=2)
    return p


# -------------------------------------------------------------------- canvas

def even(a, r, times=2):
    """Numbers smoothed by running means over 2r + 1 pixels: without it the steps of the noise show as ragged specks."""
    n = 2 * r + 1
    for _ in range(times):
        for ax in (0, 1):
            pad = [(r + 1, r) if k == ax else (0, 0) for k in (0, 1)]
            c = np.cumsum(np.pad(a, pad, mode="edge"), ax, dtype=np.float64)
            a = ((c[n:] - c[:-n]) if ax == 0 else (c[:, n:] - c[:, :-n])).astype(np.float32) / n
    return a


def corners(floor, gap):
    """Where the way ends at the water and at firm ground at once its corner is square, as pixels: a round one would leave
    a black wedge between the three."""
    m = np.zeros((floor.shape[0] * C, floor.shape[1] * C), bool)
    h = C // 2
    for y, x in zip(*np.nonzero(floor[1:-1, 1:-1])):
        y, x = y + 1, x + 1
        for dy in (-1, 1):
            for dx in (-1, 1):
                a, b = (y, x + dx), (y + dy, x)
                if gap[a] and not floor[b] and not gap[b] or gap[b] and not floor[a] and not gap[a]:
                    v, u = y * C + (h if dy > 0 else 0), x * C + (h if dx > 0 else 0)
                    m[v:v + h, u:u + h] = True
    return m


class Garden(Scenery):
    """The canvas. Places are given in cells from the zone's upper left corner: a cell's middle is at .5."""

    def __init__(self, zone, base):
        super().__init__(zone, base)
        xx, yy = self.grid()
        self.x, self.y = (xx / C).astype(np.float32), (yy / C).astype(np.float32)
        t = art.leaf_tile()
        n = t.shape[0]
        self.leaf = np.tile(t, (self.h // n + 1, self.w // n + 1))[:self.h, :self.w]
        self.n40, self.n150 = noise((self.h, self.w), 40, 5) - 0.5, even(noise((self.h, self.w), 150, 8), 4)
        self.built = np.zeros((self.h, self.w), bool)   # walls and hedges
        self.at0 = (0, 0)                           # where this part's corner is, in pixels
        self.seen = np.zeros((zone.h, zone.w), bool)    # the cells that some view shows
        self.count = np.zeros((zone.h, zone.w), bool)   # ... and those that lie under the count of notes there
        for line in zone.things:
            if line.startswith("view "):
                l, t = map(int, line.split()[1:3])
                self.seen[t:t + 15, l:l + 33] = True
                self.count[t:t + 2, l:l + 7] = True

    # ------------------------------------------------------------- parts, masks

    def part(self, x0, y0, x1, y1):
        """This picture's part between those cells, to work on alone; places stay what they are."""
        w = np.s_[int(max(0, y0) * C):int(min(self.z.h, y1) * C), int(max(0, x0) * C):int(min(self.z.w, x1) * C)]
        s = object.__new__(Garden)
        s.__dict__.update(self.__dict__)
        s.a, s.built = self.a[w], self.built[w]
        s.h, s.w = s.a.shape[:2]
        s.leaf, s.x, s.y, s.n40, s.n150 = (v[w] for v in (self.leaf, self.x, self.y, self.n40, self.n150))
        s._grid = tuple(g[w] for g in self.grid())
        s.at0 = (w[1].start, w[0].start)
        s.w0 = w
        if hasattr(self, "way"):
            s.way, s.wet, s.gap, s.rest = self.way[w], self.wet[w], self.gap[w], self.rest[w]
        return s

    def blurred(self, cells, r):
        """A cell mask of the whole world blurred, this part of it: 0.5 on its edge."""
        x0, y0, k = self.at0[0] // C, self.at0[1] // C, 2
        x1, y1 = x0 + -(-self.w // C), y0 + -(-self.h // C)
        p = np.pad(cells, k, mode="edge")[y0:y1 + 2 * k, x0:x1 + 2 * k]
        dx, dy = self.at0[0] - x0 * C, self.at0[1] - y0 * C
        return blur(up(p), r)[k * C + dy:k * C + dy + self.h, k * C + dx:k * C + dx + self.w]

    def soft(self, cells, r):
        """A cell mask of the whole world blurred: 0.5 on its edge."""
        p = np.pad(cells, 2, mode="edge")
        return blur(up(p), r)[2 * C:-2 * C, 2 * C:-2 * C]

    def shape(self, draw):
        """What [draw](d, at) draws, as a mask; at(x, y, ...) turns cells into its pixels."""
        im = Image.new("1", (self.w, self.h))
        ox, oy = self.at0
        draw(ImageDraw.Draw(im), lambda *v: [(v[i] * C - ox, v[i + 1] * C - oy) for i in range(0, len(v), 2)])
        return np.asarray(im)

    def boxes(self, *rects):
        """Rectangles in cells, with fractions, as a mask."""
        def draw(d, at):
            for x0, y0, x1, y1 in rects:
                (a, b), (c, e) = at(x0, y0, x1, y1)
                d.rectangle([a, b, c - 1, e - 1], fill=1)
        return self.shape(draw)

    def track(self, pts, width):
        """A band [width] cells wide along a smooth curve."""
        m = np.full((self.h, self.w), 1e9, np.float32)
        for u, v in spline(pts, 0.25):
            np.minimum(m, (self.x - u) ** 2 + (self.y - v) ** 2, out=m)
        return m <= (width / 2) ** 2

    # ------------------------------------------------------------------- things

    def put(self, im, x, y, take=True):
        """A picture centred on (x, y); nothing else will be strewn there."""
        im = im.im if isinstance(im, Pic) else im
        self.paste(im, x * C - self.at0[0], y * C - self.at0[1])
        if take:
            w, h = im.size[0] / C / 2, im.size[1] / C / 2
            self.take(int(x - w), int(y - h), int(x + w), int(y + h))

    def mark(self, m):
        """Something is built here: nothing is strewn on the cells that this mask touches."""
        self.built[m] = True
        ys, xs = np.nonzero(m[4::8, 4::8])
        self.taken[(ys * 8 + 4 + self.at0[1]) // C, (xs * 8 + 4 + self.at0[0]) // C] = True

    def strew(self, make, n, where, jitter=0.7, take=True):
        """[n] small things on free cells of [where], none of them over the edge of the way, a wall or water. Every cell
        has its turn and its own dice: where something new is built, the things elsewhere stay as they are."""
        no = dilate(self.way | self.built, 4) | dilate(self.wet, 14)
        turn = self.rng.random(self.taken.shape)
        ys, xs = np.nonzero(where & ~self.taken)
        for i in np.argsort(turn[ys, xs]):
            if n == 0:
                break
            dice = np.random.default_rng(int(turn[ys[i], xs[i]] * 1e9))
            im = make(dice).im
            w, h = im.size
            for _ in range(5):
                x, y = ((v + 0.5 + dice.uniform(-0.5, 0.5) * jitter) * C for v in (xs[i], ys[i]))
                there = no[int(y - h / 2):int(y - h / 2) + h, int(x - w / 2):int(x - w / 2) + w]
                if there.shape == (h, w) and not (there & (np.asarray(im)[..., 3] > 0)).any():
                    self.paste(im, x, y)
                    if take:
                        self.taken[ys[i], xs[i]] = True
                    n -= 1
                    break

    # ------------------------------------------------------------- green things

    def hedge(self, m, c=HEDGE, front=13, cast=9):
        """A clipped hedge, [front] pixels of its south side showing."""
        self.mark(m)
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

    # ------------------------------------------------------- water, stone, wood

    def water(self, m, bank=True, kerb=None, c=WATER):
        """[m]: where it is. With a sandy bank, or a stone kerb around it."""
        if kerb:
            self.ring(m, 13)
            self.ring(m, 11, kerb)
            self.a[dilate(m, 11) & ~dilate(m, 9)] = shade(kerb, 1.3)
        elif bank:
            self.ring(m, 13, (100, 156, 74))
            self.ring(m, 9, (214, 198, 150))
        self.ring(m, 3)
        self.fill(m, c)
        self.fill(m & (blur(self.n150 > 0.60, 12) > 0.5), shade(c, 0.93))              # (no spots too small to be deep water)
        inner = self.y > 0.3
        self.fill(m & inner & ~shift(m, 0, 13), shade(c, 0.80))
        self.fill(m & inner & ~shift(m, 0, 7), shade(c, 0.66))

    def quay(self, m, high=13, c=(176, 162, 136), brick=(28, 9), water=WATER):
        """The side of the ground [m] that stands in the water, as seen from the south, and its shadow."""
        side = shift(m, 0, high) & self.wet & ~m
        self.fill(shift(side, 4, 11) & self.wet & ~m, shade(water, 0.70))
        self.ring(side, 3)
        self.fill(side, c)
        xx, yy = self._grid
        if brick:
            self.a[side & ((xx + (yy // brick[1] % 2) * brick[0] // 2) % brick[0] == 0)] = shade(c, 0.68)
            self.a[side & (yy % brick[1] == 0)] = shade(c, 0.78)
        else:
            self.a[side & ~shift(side, 0, 4)] = shade(c, 0.74)

    def wall(self, m, c=BRICK, cap=(222, 170, 140), front=16, cast=12):
        """A wall: its coping seen from above, [front] pixels of brickwork below."""
        self.mark(m)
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
        self.paste(p, (w[0] + w[2]) / 2 - self.at0[0], (w[1] + w[3]) / 2 - self.at0[1])


# ------------------------------------------------------------- what one walks on

def patchy(o, m, c, k=0.965, at=0.57):
    o.fill(m, c)
    o.fill(m & (o.n150 > at), shade(c, k))


def flagstones(o, m, c=PAVING, bw=72, bh=36, dark=0.90, var=0.035):
    o.fill(m, o.bricks(c, bw, bh, dark, var))


def tiles(o, m, c=TILES, size=48):
    o.fill(m, o.checker(c, shade(c, 0.955), size, shade(c, 0.90)))


def planks(o, m, upright=False, c=(206, 156, 98)):
    """Boards; [upright]: they lie across a way that goes up and down."""
    k = o._grid[1] if upright else o._grid[0]
    o.fill(m, c)
    o.a[m & (k // 16 % 2 == 0)] = shade(c, 0.95)
    o.a[m & (k % 16 == 0)] = shade(c, 0.58)


def grit(o, m, n, rng, kind="stone"):
    """Pebbles, or blades of grass with daisies, [n] to a cell, away from the edge."""
    ok = m & ~dilate(~m, 9)
    ys, xs = np.nonzero(ok[::4, ::4])
    if not len(xs):
        return
    for i in rng.integers(0, len(xs), int(n * m.sum() / C / C)):
        u, v = int(xs[i]) * 4 + int(rng.integers(0, 4)), int(ys[i]) * 4 + int(rng.integers(0, 4))
        if not (8 < v < o.h - 6 and 6 < u < o.w - 6 and ok[v, u]):
            continue
        c = o.a[v, u].copy()
        if kind == "grass":
            if i % 9 == 0:
                o.a[v - 1:v + 2, u - 3:u + 4] = o.a[v - 3:v + 4, u - 1:u + 2] = (252, 250, 236)
                o.a[v - 1:v + 2, u - 1:u + 2] = (240, 196, 70)
            else:
                for dx, h in ((-3, 4), (0, 7), (3, 5)):
                    o.a[v - h:v, u + dx] = c * 0.82
            continue
        r = int(rng.integers(1, 4))
        if r == 3:
            o.a[v:v + 3, u:u + 4] = c * 0.84
            o.a[v:v + 2, u:u + 3] = np.minimum(255, c * 1.06)
        else:
            o.a[v:v + r, u:u + r + 1] = c * 0.88


def hooves(s, rects, rng):
    """Prints on the way: (x0, y0, x1, y1, how many)."""
    for u0, v0, u1, v1, n in rects:
        for u, v, turn in rng.uniform((u0, v0, 0), (u1, v1, 360), (n, 3)):
            u, v = int(u * C), int(v * C)
            if s.way[v - 10:v + 11, u - 10:u + 11].all():
                p = Pic(12, 12)
                c = shade(tuple(s.a[v, u]), 0.86)
                p.d.ellipse([1, 2, 4, 8], fill=c); p.d.ellipse([6, 2, 9, 8], fill=c)
                s.paste(art.turned(p, turn), u, v)


def ruts(o, pts, apart=0.33, t=4):
    """Two wheel tracks."""
    def draw(d, at):
        for k in (-1, 1):
            q = []
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                n = math.hypot(bx - ax, by - ay) or 1
                q += at(ax - (by - ay) / n * apart * k, ay + (bx - ax) / n * apart * k)
            d.line(q, fill=1, width=t)
    m = o.shape(draw) & o.way & (o.n40 > -0.14)
    o.a[m] *= 0.90
    o.a[shift(m, 0, 2) & ~m & o.way] *= 1.03


# --------------------------------------------------------------------- paint

ROOM = {name: (x, y, flip) for name, x, y, flip in zone_gardens.ROOMS}


def place(name):
    x, y, _ = ROOM[name]
    return x, y


def thing(s, room, kind, i=0):
    """The middle of the first cell of the room's [i]th button, sheep, ... as it stands now."""
    X, Y, r = s.z.rooms[room]
    u, v = [t for t in r.things if t.kind == kind][i].at
    return X + u + 0.5, Y + v + 0.5


def paint():
    z = zone_gardens.build()
    s = Garden(z, GRASS)
    g = z.g
    floor, gap = g == FLOOR, g == GAP
    rng = np.random.default_rng(21)
    x, n40, n150 = s.x, s.n40, s.n150

    # ------------------------------------------------------- the lie of the land
    # plain where the palace ends, sand where the desert begins
    s.fill(n150 - 0.5 * np.clip(1 - x / 3.5, 0, 1) > 0.58, (117, 177, 85))
    dry = (x - 229) / 7.0 + (1.1 * (n150 - 0.5) + 0.5 * n40) * np.clip((239.6 - x) / 3, 0, 1)
    s.fill(dry > 0.20, (150, 186, 92))
    s.fill(dry > 0.46, (190, 194, 106))
    s.fill(dry > 0.70, (218, 202, 128))
    s.fill(dry > 0.92, SAND)

    # Abram's side is dry hill country, Lot's plain as green as the garden of the Lord (Genesis 13:10)
    X, Y = place("abram_and_lot")
    rough = 1.9 * (n150 - 0.5) + 0.8 * n40
    hill = np.where(x < X + 16.5, np.minimum(x - 130.2, 19.5 - s.y) + rough, -9)
    s.fill(hill > 0.0, (150, 186, 92))
    s.fill(hill > 0.5, (184, 190, 106))
    s.fill(hill > 0.9, (204, 188, 116))
    s.fill(hill > 1.3, HILL)
    s.fill((hill > 1.3) & (n150 > 0.56), shade(HILL, 0.945))
    lush = np.where(x > X + 16.5, np.minimum(165.6 - x, 19.5 - s.y) + rough, -9)
    s.fill(lush > 0.3, (112, 184, 84))
    s.fill((lush > 0.3) & (n150 > 0.55), (100, 173, 78))
    dry = np.where(x < 200, hill * 0.75, dry)

    # ------------------------------------------------- where water is, and the way
    near = np.zeros_like(gap)
    for a in (0, 1):
        for k in (-1, 1):
            near |= np.roll(gap, k, a)
    square = np.zeros_like(gap)
    for a, b in map(place, ROOM):
        square[b:b + 15, a:a + 33] = True
    s.way = np.where(up(square), s.soft(floor, 11), s.soft(floor, 23)) > 0.5
    s.way |= corners(floor, gap)
    s.way = np.where((x < 4) | (x > 239), up(floor), s.way)
    s.rest = up(floor) & ~s.way                     # what its round corners leave of its cells: a wall fills that, too
    s.gap = up(gap)
    s.wet = up(gap | near & floor)
    for name, scene in WATERS.items():
        scene(s, *ROOM.get(name, (0, 0))[:2])

    for name, scene in SCENES.items():
        scene(s, *ROOM.get(name, (0, 0))[:2], rng)
    surfaces(s, rng)
    for name, marks in MARKS.items():
        marks(s, *ROOM.get(name, (0, 0))[:2], rng)
    strewn(s, dry, rng)
    return s


def surfaces(s, rng):
    """What he walks on: always calmer and lighter than what is beside it."""
    s.ring(s.way, 3)
    for name, x0, y0, x1, y1, lay, *rough in FLOORS:
        if name in ROOM:
            a, b = place(name)
            x0, y0, x1, y1 = x0 + a, y0 + b, x1 + a, y1 + b
        sides = rough[0] if rough else ""
        o = s.part(x0 - ("l" in sides), y0 - ("t" in sides), x1, y1 + ("b" in sides))
        m = o.way.copy()
        for k, inside in (("l", o.x - x0), ("t", o.y - y0), ("b", y1 - o.y)):
            if k in sides:
                m &= inside + 1.5 * o.n40 > 0
        if m.any():
            lay(o, m, rng)
    # walls and hedges throw a little shade on it
    s.drop(~s.way & ~s.wet, s.way, 0, 8, 0.13)


def strewn(s, dry, rng):
    """Grass and flowers, where nobody mows."""
    cell = lambda m: m[C // 2::C, C // 2::C]
    shore = s.wet.reshape(s.z.h, C, s.z.w, C).mean((1, 3)) > 0.01
    wild = (s.z.g == SOLID) & ~shore & s.seen & ~s.count
    wild[:, 0] = wild[:, -1] = False
    green, sand = wild & cell(dry < 0.3), wild & cell(dry > 0.6)

    def bunch(r):
        """A few flowers of a kind."""
        p = Pic(40, 34)
        c = [WHITE, art.GOLD, art.RED, (150, 120, 230), art.PINK][int(r.integers(0, 5))]
        for i in range(int(r.integers(3, 7))):
            u, v = r.uniform(5, 34), r.uniform(5, 26)
            p.line([(u, v), (u + 1, v + 6)], (84, 146, 62), 2)
            art.blossom(p, u, v, c, 3, (246, 180, 40) if c != art.GOLD else (200, 120, 30))
        return p

    # stones first, and nothing right beside them: a stone between two red flowers was taken for an animal
    before = s.taken.copy()
    s.strew(lambda r: rock(r, int(r.integers(14, 24)), int(r.integers(12, 19))), 10, green)
    s.strew(lambda r: rock(r, int(r.integers(12, 24)), int(r.integers(10, 18)), (206, 176, 130)), 18, sand)
    new = s.taken & ~before
    for a in (0, 1):
        new = new | np.roll(new, 1, a) | np.roll(new, -1, a)
    s.strew(bunch, 90, green & ~new, take=False)
    s.strew(grass_tuft, 90, green & ~new, take=False)
    s.strew(dry_tuft, 34, sand & ~new, take=False)


# ------------------------------------------------------------ helpers of the scenes

def around(o, zone_cells, r=27, at=0.12):
    """A band beside the way, for a hedge along it."""
    return (o.blurred(zone_cells, r) > at) & ~dilate(o.way, 3)


def bridge_site(s, x0, y0, x1, y1, c, upright=False, water=WATER):
    """Where a bridge will be: old piles in the water, and ribbons in its button's colour at both ends (cells, both included)."""
    if upright:
        for i in range(y1 - y0 + 1):
            for u in (x0 + 0.02, x1 + 0.98):
                s.put(art.pile(None, water), u, y0 + 0.5 + i, False)
    else:
        for i in range(x1 - x0 + 1):
            for v in (y0 + 0.12, y1 + 0.88):
                s.put(art.pile(None, water), x0 + 0.5 + i, v, False)


def ribbons(s, x0, y0, x1, y1, c, upright=False):
    """The landings' posts (they stand on the way)."""
    if upright:
        ends = [(u, v) for u in (x0 - 0.04, x1 + 1.04) for v in (y0 - 0.14, y1 + 1.10)]
    else:
        ends = [(u, v) for u in (x0 - 0.16, x1 + 1.16) for v in (y0 + 0.05, y1 + 0.88)]
    for u, v in ends:
        s.put(art.pile(c), u, v, False)


def lilies(s, spots, rng):
    for u, v, f, r in spots:
        s.put(lily(rng, {"p": (250, 170, 200), "w": (252, 250, 250), "y": (250, 224, 110), "": None}[f], r), u, v)


def trees(s, spots, rng, fruit=None):
    for u, v, r, k in spots:
        s.put(tree(rng, r, [(84, 150, 70), (100, 160, 72), (74, 142, 74), (92, 156, 70), (112, 168, 78)][k % 5], fruit), u, v)


# ---------------------------------------------------------------------- the scenes

def first_way(s, X, Y, rng):
    """The gate of the king's gardens with its rules, and the gravel up to the pond."""
    s.put(rule_board(), 3.05, 11.35)
    s.put(art.finder(), 6.8, 11.1)
    s.put(basket(rng, (236, 236, 240)), 6.3, 13.2)
    for u, v in ((4.72, 15.95), (4.72, 20.55)):
        s.put(stone_lion(), u, v)
    trees(s, [(8.6, 7.6, 40, 1), (1.3, 15.35, 32, 2), (7.3, 7.0, 26, 3)], rng)
    # do not
    s.put(footprints(5), 14.3, 13.7)
    s.put(keep_off(), 13.4, 17.0)


def topiary_ball(r=12, c=HEDGE):
    """A little round box tree, from above."""
    n = 2 * r + 12
    p = Pic(n, n)
    p.disc(r + 7, r + 8, r + 1, (0, 0, 0, 56), None)
    p.paste(art.leafy(2 * r + 4, 2 * r + 4, lambda d: d.ellipse([2, 2, 2 * r + 1, 2 * r + 1], fill=1), c, 4), 1, 0)
    return p


def still_waters(s, X, Y, rng):
    """A clipped garden around a pond, and a psalm that waits for a bridge."""
    o = s.part(X - 10, Y, X + 33, 25)
    path = s.z.g != SOLID
    path[Y + 15:, X + 21:] = False
    garden = (o.y < Y + 1.6) & (o.x > 10.6) | (o.x > 10.6) & (o.x < X + 14.5) & (o.y < 20.9) | (o.y > 19.4) & (o.y < 20.9) & (o.x > 5) & (o.x < X + 14.5)
    o.lawn(garden & ~o.way & ~o.wet)
    band = around(o, path) & ~o.wet & (o.x > 4.35) & (o.y < 23.6)
    band |= o.boxes((4.35, 20.35, X + 14.2, 20.95)) & ~dilate(o.way, 3)      # the garden ends here
    o.hedge(band)
    # behind the hedge, above: beds and little trees
    for u, k in ((8.7, "sea"), (13.0, "mix"), (20.0, "mix"), (24.3, "sea")):
        s.put(beds(150, 42, k, rng), X + u, Y + 0.72)
    for u in (6.65, 10.85, 22.15, 26.4):
        s.put(cypress(), X + u, Y + 0.7)
    for u in (15.1, 16.5, 17.9):
        s.put(topiary_ball(14), X + u, Y + 0.72)
    for v in (4.4, 6.6, 8.8):
        s.put(topiary_ball(13), X + 32.35, Y + v)
    # below: the bench where he sat, and what he wrote
    s.put(bench(), X + 4.35, Y + 14.42)
    s.put(psalm(), X + 9.0, Y + 14.16)
    s.put(inkpot(), X + 12.55, Y + 14.4)
    for u, k in ((21.6, "rose"), (26.2, "sun")):
        s.put(beds(170, 40, k, rng), X + u, Y + 14.45)
    for u in (19.25, 23.9, 28.5):
        s.put(cypress(), X + u, Y + 14.42)
    # on the water
    bridge_site(s, X + 15, Y + 5, X + 17, Y + 9, (47, 107, 224), True)
    lilies(s, [(X + 8.75, Y + 5.95, "", 14), (X + 9.6, Y + 5.85, "p", 13), (X + 8.6, Y + 9.3, "w", 14), (X + 13.9, Y + 6.0, "", 12), (X + 13.6, Y + 9.45, "p", 13), (X + 12.6, Y + 9.5, "", 12),
               (X + 22.2, Y + 5.85, "w", 14), (X + 23.2, Y + 6.0, "", 15), (X + 24.2, Y + 5.8, "p", 13), (X + 24.3, Y + 8.2, "", 14), (X + 23.5, Y + 9.3, "y", 15), (X + 19.4, Y + 9.6, "", 12),
               (X + 24.4, Y + 9.4, "", 12), (X + 20.5, Y + 9.6, "w", 12)], rng)
    s.put(nest(), X + 21.95, Y + 7.5)
    for u, v in ((8.35, 7.4), (24.62, 7.0)):
        s.put(reeds(rng, 7), X + u, Y + v)


def pond_marks(s, X, Y, rng):
    """A kerb around the water; the landings of the bridge."""
    o = s.part(X + 5, Y + 3, X + 28, Y + 12)
    kerb(o)
    ribbons(s, X + 15, Y + 5, X + 17, Y + 9, (47, 107, 224), True)


def kerb(o, c=(214, 204, 182), w=9, water=WATER, side=(176, 162, 136)):
    """The way's edge where it stands at a pond's: hewn stones."""
    pond = o.wet & ~o.way
    k = o.way & dilate(pond, w)
    xx, yy = o._grid
    o.fill(k, c)
    along = shift(k, 12, 0) & shift(k, -12, 0)
    o.a[k & np.where(along, xx % 24 == 0, yy % 24 == 0)] = shade(c, 0.80)
    o.a[k & ~shift(k, 1, 1) & ~dilate(pond, 2)] = shade(c, 1.5)
    o.a[o.way & ~k & dilate(k, 2)] *= 0.80
    o.quay(o.way, c=side, water=water)


def to_the_sheep(s, X, Y, rng):
    """Out of the clipped garden: washing day, a maze with somebody in it, and the first sign of sheep."""
    for u in (18.3, 23.3):
        s.put(pole(), u, 23.3)
    p = Pic(5 * C, 24)
    line = art.curve((3, 3), (120, 20), (237, 3), 16)
    p.line(line, BLACK, 3).line(line, (250, 246, 234), 1)
    s.put(p, 20.83, 22.42)
    s.put(basket(rng, (236, 236, 240)), 23.6, 24.6)
    s.take(18, 20, 23, 24)                                  # (nothing grows under the king's washing)
    m = maze_walls(np.random.default_rng(5), 5, 4, 42, 13)
    h, w = m.shape
    o = s.part(18, 25, 23, 30)
    full = np.zeros((o.h, o.w), bool)
    full[8:8 + h, 6:6 + w] = m[:o.h - 8, :o.w - 6]
    o.fill(o.boxes((18.2, 25.3, 22.6, 28.8)), (142, 198, 104))
    o.hedge(full, front=6, cast=5)
    s.take(18, 25, 22, 29)
    for u, v in ((23.75, 23.35), (31.95, 23.35)):            # the hedges' ends
        s.put(topiary_ball(15), u, v)
    s.put(sheep_sign(), 33.5, 24.1)
    s.take(29, 23, 32, 25)                                  # (a snail)
    trees(s, [(33.7, 21.8, 34, 4), (31.4, 30.0, 34, 2), (25.6, 30.4, 34, 0)], rng)


def his_pasture(s, X, Y, rng):
    """The fold: the rest of the flock looks on."""
    f = lambda *pts, **k: s.fence([(X + u, Y + v) for u, v in pts], **k)
    # the pen in the middle
    o = s.part(X + 12, Y + 7, X + 20, Y + 12)
    o.fill(o.boxes((X + 13, Y + 8, X + 19, Y + 11)), (150, 196, 100))
    for i, (u, v) in enumerate(zone_gardens.FLOCK):
        s.put(flock_sheep(rng, 0.98, (100, 92, 100) if i == 2 else (250, 248, 240), False, 1.0, {1: "rings", 4: "specks", 7: "spots"}.get(i)), X + u, Y + v)
    f((13.12, 8.36), (18.88, 8.36), rails=((-9, 3), (-2, 3)))
    f((13.1, 8.3), (13.1, 10.86)); f((18.9, 8.3), (18.9, 10.86)); f((13.1, 10.86), (18.9, 10.86))
    # around it
    f((-0.4, 5.62), (1.66, 5.62), (1.66, 1.72), (31.36, 1.72), (31.36, 4.3))
    f((3.7, 13.36), (29.3, 13.36))
    s.put(pairs_sign(), X + 31.47, Y + 5.07)
    s.put(hut(), X + 1.76, Y + 11.62)
    s.put(bales(rng), X + 31.25, Y + 9.3)
    s.put(kennel(), X + 30.5, Y + 12.35)
    s.take(X + 13, Y + 13, X + 18, Y + 14)                  # (somebody grazes here)
    trees(s, [(X + 8.6, Y + 0.5, 34, 1), (X + 25.4, Y + 0.45, 36, 4), (X + 28.0, Y + 0.6, 30, 0), (X + 0.4, Y + 3.2, 34, 3), (X + 6.0, Y + 14.7, 36, 2), (X + 10.9, Y + 14.8, 32, 1), (X + 21.0, Y + 14.7, 36, 0), (X + 25.3, Y + 14.8, 30, 4)], rng)


def pasture_marks(s, X, Y, rng):
    hooves(s, [(X + 2.5, Y + 5.5, X + 28, Y + 8, 60), (X + 4, Y + 2.5, X + 28, Y + 13, 70)], rng)
    for u, v in ((10.4, 3.7), (25.6, 11.0), (6.2, 11.3), (21.6, 6.0)):
        s.put(clover(rng), X + u, Y + v)
    s.put(watering_trough(), X + 23.55, Y + 4.47)


def up_the_brook(s, X, Y, rng):
    """The miller's: the brook has some work to do here. And beside the way the trees elect a king."""
    s.put(millhouse(rng).im.transpose(Image.Transpose.FLIP_LEFT_RIGHT), 78.5, 18.45)
    s.put(sack(), 76.95, 19.95, False)
    s.put(well(rng), 70.3, 22.2)
    s.take(71, 22, 74, 25)                                  # (the donkey)
    s.take(73, 27, 77, 29)                                  # (the hens)
    lilies(s, [(81.6, 16.6, "p", 14), (84.3, 21.3, "", 13), (81.7, 26.4, "", 14), (84.9, 28.9, "p", 14), (84.0, 22.1, "w", 12)], rng)
    for u, v in ((80.2, 24.6), (86.1, 19.4), (80.9, 28.4), (86.6, 27.4), (81.6, 22.6)):
        s.put(reeds(rng), u, v)
    s.put(baby_on_board(), 85.05, 25.1)
    # the olive, the fig and the vine have better things to do; so it became the bramble (Judges 9:8-15)
    s.put(olive(rng, 36), 58.0, 18.85)
    s.put(fig_tree(rng), 60.5, 17.75)
    s.put(vines(rng, 118), 66.4, 17.35)
    s.put(bramble(), 63.4, 18.95)
    for u, v in ((59.2, 19.35), (61.75, 18.55), (67.0, 18.75)):
        s.put(says("NO"), u, v)
    s.put(says("YES!", ink=(46, 130, 60)), 65.25, 19.3)
    trees(s, [(56.1, 20.3, 26, 3), (68.2, 20.6, 30, 0), (79.0, 28.6, 38, 4)], rng)


def mill_marks(s, X, Y, rng):
    """Flour goes this way, on the donkey's cart."""
    ruts(s.part(67, 15, 80, 30), spline([(68, 27.5), (72.5, 27.6), (76, 26), (77, 23.6), (75.6, 21), (72.4, 19.6), (71.6, 17)]))


def straw_giant(s, X, Y, rng):
    """The rehearsal for the real one."""
    s.put(gallows(), X + 21.5, Y + 4.95)
    s.put(haystack(rng, 132, 88), X + 9.6, Y + 8.1)
    s.put(tree(rng, 40, (92, 156, 70)), X + 27.1, Y + 6.05)
    s.put(board([("GOLIATH", 3, None), ("REHEARSAL", 3, (200, 48, 52))], 182, 62, foot=16), X + 26.9, Y + 0.97)
    s.put(falling_giants(), X + 2.55, Y + 13.95)
    s.put(paint_pots(), X + 8.1, Y + 14.2)
    s.put(board([("RESERVED FOR", 3, None), ("PHILISTINES", 3, (200, 48, 52))], 224, 58, c=(250, 246, 236), foot=8), X + 22.85, Y + 14.25)
    s.put(reserved(), X + 28.6, Y + 14.15)
    # where he will fall
    bridge_site(s, X + 14, Y + 8, X + 19, Y + 10, (224, 60, 49))
    lilies(s, [(X + 14.8, Y + 2.9, "p", 14), (X + 15.6, Y + 3.3, "", 12), (X + 18.8, Y + 3.2, "", 14), (X + 16.9, Y + 6.5, "", 13), (X + 15.9, Y + 13.3, "w", 14), (X + 16.8, Y + 13.8, "", 12), (X + 18.6, Y + 14.4, "y", 13), (X + 16.4, Y + 0.7, "", 13)], rng)
    for u, v in ((14.55, 5.1), (19.4, 1.0), (14.6, 13.9), (19.5, 14.2)):
        s.put(reeds(rng, 8), X + u, Y + v)
    trees(s, [(X + 8.0, Y + 0.6, 40, 0), (X + 11.0, Y + 0.4, 34, 4), (X + 31.9, Y + 3.6, 40, 2), (X + 31.9, Y + 12.0, 38, 1), (X + 10.75, Y + 14.6, 38, 1)], rng)
    for u, v, a, b in ((0.9, 5.2, 44, 36), (1.1, 6.3, 28, 22), (0.8, 11.6, 40, 32), (24.4, 1.5, 34, 26)):
        s.put(rock(rng, a, b), X + u, Y + v)


def giant_marks(s, X, Y, rng):
    ribbons(s, X + 14, Y + 8, X + 19, Y + 10, (224, 60, 49))
    u, v = thing(s, "straw_giant", "sling")
    s.put(pebbles_five(rng), u, v + 0.92, False)
    hooves(s, [(X + 9, Y + 2.5, X + 13.8, Y + 7.5, 26)], rng)


def ewe_lamb(s, X, Y, rng):
    """The poor man had nothing, save one little ewe lamb; and the rich man had exceeding many flocks."""
    # the rich man's fold, beyond the fence in the north
    o = s.part(X + 15.5, Y, X + 33, Y + 15)
    o.lawn(~o.way & ~dilate(o.wet, 14) & (o.x + 1.4 * o.n40 < X + 32.6) & ((o.x > X + 24.4) | (o.y < 1.9)))
    s.put(rich_house(424), X + 17.0, Y + 0.72)
    m = np.random.default_rng(12)
    herd = [(X + 7.2 + i * 1.12 + (j % 2) * 0.5, Y + 0.42 + j * 0.72) for j in range(2) for i in range(5)] + [(X + 22.4 + i * 1.12 + (j % 2) * 0.5, Y + 0.42 + j * 0.72) for j in range(2) for i in range(9)]
    for u, v in herd:
        if not (X + 11.9 < u < X + 22.0 or X + 23.0 < u < X + 29.3):
            s.put(flock_sheep(m, 0.74, look=True, fat=1.3), u, v)
    s.put(board([("EXCEEDING MANY", 3, None), ("NOT FOR LOAN", 3, (200, 48, 52))], 258, 58, c=(250, 246, 236), foot=8), X + 26.17, Y + 0.80)
    s.fence([(X + 1.6, Y + 1.72), (X + 32.9, Y + 1.72)])
    # the poor man's: a hut, a bush, a bed; one of everything
    s.put(poor_hut(), X + 8.05, Y + 7.42)
    s.put(berry_bush(), X + 2.46, Y + 2.46)
    s.put(berry_bush(), X + 3.48, Y + 2.52)
    s.put(one_sock(), X + 5.7, Y + 14.05)
    p = soil(92, 62)
    p.paste(cabbage(rng), 28, 12)
    s.put(p, X + 9.6, Y + 14.2)
    s.put(watering_can(), X + 11.45, Y + 14.35)
    # the canal around the rich man's lawn, and what stands in it
    bridge_site(s, X + 12, Y + 10, X + 15, Y + 11, (47, 107, 224), False, CANAL)
    bridge_site(s, X + 21, Y + 4, X + 24, Y + 5, (224, 60, 49), False, CANAL)
    s.put(golden_sheep(), X + 23.35, Y + 8.6)
    for u, v, f in ((12.8, 2.75, "p"), (13.9, 2.7, "p"), (15.0, 2.75, "p"), (22.4, 2.7, "w"), (23.5, 2.75, "w")):        # planted in a row
        s.put(lily(rng, {"p": (250, 170, 200), "w": (252, 250, 250)}[f], 14), X + u, Y + v)
    # clipped, all of it
    for u, v, k, q in ((32.05, 3.9, "sheep", 0.8), (32.05, 11.3, "sheep", 0.8), (32.05, 13.6, "balls", 0.8), (25.0, 14.35, "cone", 0.62)):
        s.put(small(topiary(k, int(u)), q), X + u, Y + v)
    trees(s, [(X + 0.4, Y + 4.4, 42, 0), (X + 0.6, Y + 7.6, 36, 4), (X + 1.9, Y + 14.4, 40, 1)], rng)


def berry_bush(r=20):
    p = Pic(56, 56)
    p.disc(29, 32, 22, (0, 0, 0, 50), None)
    q = art.leafy(48, 46, lambda d: [d.ellipse([x - a, y - a, x + a, y + a], fill=1) for x, y, a in ((14, 26, 12), (24, 15, 12), (34, 26, 12), (24, 32, 13), (24, 24, 14))], (92, 158, 74), 5)
    p.paste(q, 2, 2)
    for x, y in ((14, 24), (24, 13), (34, 24), (22, 28), (29, 19), (32, 33), (16, 34)):
        p.disc(x, y, 3, art.RED).dot(x - 1, y - 1, WHITE)
    return p


def mown(o, lines, x, y, k=8, gap=3):
    """Words left standing in a lawn, [k] pixels to a dot, their middle at x: one runs over them."""
    im = Image.new("L", (o.w, o.h), 0)
    p = Pic(2, 2)
    p.d = ImageDraw.Draw(im)
    for i, t in enumerate(lines):
        art.write(p, x * C - o.at0[0], y * C - o.at0[1] + i * (7 + gap) * k, t, 255, k)
    m = blur(np.asarray(im) > 0, 1.6) > 0.5
    o.a[m & o.way] *= np.array((0.83, 0.90, 0.70), np.float32)


def lamb_marks(s, X, Y, rng):
    mown(s.part(X + 25, Y + 2, X + 31, Y + 13), ("KEEP", "OFF", "THE", "GRASS"), X + 28.12, Y + 4.1)
    o = s.part(X + 11, Y, X + 16, Y + 14)
    o.quay(o.way & (o.x < X + 14), 9, (150, 112, 74), None, CANAL)
    kerb(s.part(X + 14, Y, X + 27, Y + 14), MARBLE, 8, CANAL, (214, 206, 196))
    ribbons(s, X + 12, Y + 10, X + 15, Y + 11, (47, 107, 224))
    ribbons(s, X + 21, Y + 4, X + 24, Y + 5, (224, 60, 49))
    u, v = thing(s, "ewe_lamb", "sheep")
    s.put(lamb_bed(), u + 0.05, v + 0.12, False)
    s.put(cup(), u + 1.25, v + 0.4, False)
    hooves(s, [(X + 2.4, Y + 6, X + 5, Y + 8, 12)], rng)


def abram_and_lot(s, X, Y, rng):
    """Is not the whole land before thee? Separate thyself, I pray thee, from me (Genesis 13:9)."""
    # ---- Abram's hills, with the oaks of Mamre
    s.put(abrams_tent(), X + 9.6, Y + 1.0)
    s.put(altar(), X + 0.95, Y + 6.3)
    o = s.part(X, Y + 9, X + 13, Y + 12)
    dry_wall(o, o.boxes((X, Y + 10.0, X + 11, Y + 11.0)) & ~dilate(o.way, 2), rng)
    for u, v, r in ((0.7, 8.6, 34), (1.0, 12.4, 30), (0.9, 14.5, 34), (7.9, 14.5, 38), (13.4, 1.2, 30)):
        s.put(oak(rng, r), X + u, Y + v)
    s.put(olive(rng, 26), X + 5.9, Y + 0.7)
    s.put(dust_count(), X + 10.15, Y + 14.43)
    # ---- Lot's plain: green everywhere
    s.put(lots_tent(), X + 25.03, Y + 5.0)
    s.put(arrow_sign([("SODOM", 3, None), ("SEA VIEW", 3, (206, 48, 52))], 146, 61), X + 26.55, Y + 1.0)
    s.put(like_egypt(), X + 21.9, Y + 0.95)
    s.put(lots_wife(), X + 31.68, Y + 6.5)
    for u, v in ((31.95, 2.7), (32.0, 12.2), (23.9, 14.5), (28.6, 14.4)):
        s.put(palm(rng), X + u, Y + v)
    for u, k in ((26.3, "mix"), (31.0, "rose")):
        s.put(beds(110, 44, k, rng), X + u, Y + 14.35)
    # ---- the Jordan between them
    bridge_site(s, X + 14, Y + 7, X + 18, Y + 8, (47, 107, 224), False, JORDAN)
    s.put(grate(), X + 16.5, Y + 14.42)
    lilies(s, [(X + 14.8, Y + 5.2, "w", 13), (X + 18.3, Y + 10.2, "", 14), (X + 15.6, Y + 11.8, "", 12), (X + 14.8, Y + 11.4, "p", 14)], rng)
    for u, v in ((14.55, 9.6), (18.5, 6.1), (18.4, 0.9), (14.6, 1.2), (14.5, 3.6), (18.4, 12.3)):
        s.put(reeds(rng, 8), X + u, Y + v)


def oak(rng, r=30):
    return tree(rng, r, [(104, 140, 62), (118, 150, 66), (94, 134, 66)][int(rng.integers(0, 3))])


def palm(rng, r=36):
    """From above."""
    p = Pic(2 * r + 18, 2 * r + 18)
    c = (74, 160, 84)
    m = r + 5
    p.disc(m + 6, m + 8, r - 4, (0, 0, 0, 50), None)
    a0 = rng.uniform(0, 1)
    for i in range(9):
        a = a0 + i * 2 * math.pi / 9
        tip = (m + r * math.cos(a), m + r * math.sin(a))
        side = (math.cos(a + math.pi / 2), math.sin(a + math.pi / 2))
        mid = (m + r * 0.55 * math.cos(a), m + r * 0.55 * math.sin(a))
        p.poly([(m, m), (mid[0] + 7 * side[0], mid[1] + 7 * side[1]), tip, (mid[0] - 7 * side[0], mid[1] - 7 * side[1])], shade(c, [0.86, 1.0, 1.14][i % 3]))
        p.line([(m, m), (m + r * 0.86 * math.cos(a), m + r * 0.86 * math.sin(a))], shade(c, 0.6))
    for x, y in ((m - 4, m - 2), (m + 4, m - 1), (m, m + 5)):
        p.disc(x, y, 4, (150, 96, 50))
    return p


def abram_marks(s, X, Y, rng):
    ribbons(s, X + 14, Y + 7, X + 18, Y + 8, (47, 107, 224))
    hooves(s, [(X + 3, Y + 7.5, X + 13.8, Y + 9.5, 30), (X + 19.5, Y + 7.5, X + 30, Y + 9.5, 30)], rng)


def lay_dry_and_green(o, m, rng):
    """Abram's hills are dry, Lot's plain is well watered."""
    x = place("abram_and_lot")[0] + 16.5
    patchy(o, m, (242, 224, 180), 0.955, 0.55)
    grit(o, m & (o.x < x), 3, rng)
    k = m & (o.x > x)
    patchy(o, k, (196, 222, 138), 0.955, 0.52)
    grit(o, k, 4, rng, "grass")


def lay_lamb(o, m, rng):
    """A yard of trodden earth; then grass like a carpet."""
    x = place("ewe_lamb")[0]
    lay_dry(o, m & (o.x < x + 14), rng)
    k = m & (o.x > x + 14)
    o.lawn(k, (216, 230, 150), (205, 221, 138))
    lay_meadow(o, k & (o.x + 1.2 * o.n40 > x + 32.4), rng)


def lay_dry(o, m, rng):
    patchy(o, m, (232, 206, 162), 0.95, 0.55)
    grit(o, m, 3, rng)


def fruits(s, spots, rng):
    """Fruit trees, their middles at those places: (x, y, radius, what grows on it, a ladder?)."""
    for u, v, r, f, l in spots:
        t = fruit_tree(rng, r, [(206, 44, 60), (246, 146, 36), (250, 220, 70)][f], l)
        s.put(t, u + (t.w / 2 - r - 5) / C, v + (t.h / 2 - r - 5) / C)


def orchard(s, X, Y, rng):
    """The king's orchard: there are older gardens it reminds one of."""
    fruits(s, [(131.4, 20.2, 38, 2, True), (140.3, 20.15, 40, 0, False), (144.4, 20.3, 38, 1, True), (148.6, 20.2, 40, 2, False), (152.4, 20.2, 38, 0, True),
               (123.3, 22.9, 40, 0, False), (123.4, 30.0, 40, 1, False), (152.9, 25.4, 38, 1, False),
               (126.4, 33.5, 40, 2, True), (149.6, 33.5, 34, 1, False)], rng)
    s.take(122, 24, 124, 27)
    s.take(152, 27, 154, 30)
    for u, v in ((151.5, 21.9), (153.5, 22.5)):
        s.put(molehill(rng), u, v)
    s.put(art.eden_bush(), 123.45, 26.25)
    # take us the foxes, the little foxes
    s.put(vines(rng, 11 * C), 136.0, 33.15)
    s.put(board([("LITTLE FOXES", 3, None), ("KEEP OUT", 3, (200, 48, 52))], 222, 60, foot=12), 144.7, 33.17)
    for u, v, f in ((133.7, 21.1, 2), (142.4, 21.2, 0), (150.5, 21.0, 2), (129.5, 33.2, 1)):
        s.put(basket(rng, [(206, 44, 60), (246, 146, 36), (250, 220, 70)][f]), u, v)


def orchard_marks(s, X, Y, rng):
    t = zone_gardens.THINGS
    mid = lambda k: ((t[k][0] + t[k][2] + 1) / 2, (t[k][1] + t[k][3] + 1) / 2)
    u, v = mid("knowledge")
    s.put(knowledge(rng), u, v)
    u, v = mid("oranges")
    fruits(s, [(u, v, 35, 1, False)], rng)
    s.put(barrow(), *mid("barrow"))
    u, v = mid("hives")
    for k in (-1, 0, 1):
        s.put(hive(), u + k, v - 0.02)


def race(s, X, Y, rng):
    """A track around the pond in the rose garden."""
    o = s.part(X, Y, X + 33, Y + 15)
    for q in (o, s.part(X, Y - 1, X + 33, Y)):
        q.lawn(~q.way & ~q.gap, across=True)
        q.ring(q.gap, 3)
    b = lambda *r: o.boxes(*[(X + x0, Y + y0, X + x1, Y + y1) for x0, y0, x1, y1 in r])
    wall = b((1.1, 1.0, 26.96, 2.0), (1.1, 1.0, 2.0, 9.96), (1.1, 12.98, 24.96, 14.0), (1.1, 12.04, 2.0, 13.9), (24.0, 7.0, 24.96, 13.9), (24.0, 7.0, 32.0, 8.0), (31.0, 1.0, 32.0, 7.9), (30.04, 1.0, 32.0, 2.0),
             (24.0, 1.0, 25.0, 4.0), (24.0, 6.0, 25.0, 8.0))
    o.wall((wall | o.rest) & ~dilate(o.way, 3) & ~dilate(o.gap, 2))
    for u, v, w, h, c in ((4.6, 1.42, 150, 40, art.RED), (8.4, 1.42, 130, 40, art.PINK), (22.0, 1.42, 130, 40, art.RED), (1.55, 4.4, 40, 130, art.PINK), (4.8, 13.42, 170, 40, WHITE),
                          (10.2, 13.42, 150, 40, art.RED), (16.0, 13.42, 170, 40, art.PINK), (21.6, 13.42, 150, 40, WHITE), (24.5, 11.7, 40, 90, art.RED), (31.5, 6.2, 40, 60, art.PINK)):
        s.put(climber(w, h, rng, c), X + u, Y + v)
    s.put(asahel(), X + 0.98, Y + 8.0)
    s.put(grandstand(rng), X + 28.62, Y + 9.36)
    s.put(in_flowers("harp", rng), X + 28.95, Y + 12.35)
    for u, c in ((25.9, art.RED), (32.0, art.PINK)):
        s.put(mound(90, 60, rng, c), X + u, Y + 13.0)
    for u, c in ((8.0, art.PINK),):
        s.put(mound(110, 34, rng, c), X + u, Y + 0.5)
    s.put(rowboat(), X + 16.9, Y + 7.3)
    bridge_site(s, X + 11, Y + 4, X + 18, Y + 5, (47, 107, 224))
    lilies(s, [(X + 11.8, Y + 3.0, "", 14), (X + 12.7, Y + 3.2, "p", 13), (X + 18.2, Y + 3.0, "w", 14), (X + 11.8, Y + 8.2, "p", 14), (X + 12.7, Y + 8.4, "", 13), (X + 18.3, Y + 6.9, "", 13)], rng)


def race_marks(s, X, Y, rng):
    o = s.part(X + 9, Y, X + 21, Y + 11)
    kerb(o, w=7)
    ribbons(s, X + 11, Y + 4, X + 18, Y + 5, (47, 107, 224))
    s.put(podium(), X + 8.0, Y + 7.9)
    for u, v, w in ((27.95, 2.06, 290),):
        s.put(bunting(w), X + u, Y + v - 0.1, False)


def lions_mouth(s, X, Y, rng):
    """A lion as big as a house, cut out of a golden hedge. One can walk through him."""
    o = s.part(X, 0, X + 41, 26)
    path = s.z.g != SOLID
    path[Y + 15:, :X + 33] = False
    o.lawn(~o.way & ((o.y > Y) & (o.y < np.where(o.x < X + 23, Y + 14, Y + 15)) & (o.x < X + 33) | (o.x > X + 27) & (o.x < X + 35) & (o.y > 4) & (o.y < Y + 15.5)))
    # the hedge around the garden, and along the way over the lion's back (not around the lion)
    inside = o.boxes((X + 11.9, Y + 1.9, X + 24.1, Y + 11.1))
    band = around(o, path) & ~inside & ~((o.x > X + 11.0) & (o.x < X + 24.9) & (o.y < Y + 2)) & ~((o.x > X + 37.97) & (o.y > 11.6)) & (o.y < 23.55)
    band |= o.boxes((X, Y - 0.62, X + 25.7, Y - 0.02), (X + 23.06, Y + 15.1, X + 33.2, Y + 15.7), (X + 37.3, Y + 12.95, X + 37.97, Y + 13.6)) & ~dilate(o.way, 3)
    o.hedge(band)
    o = s.part(X, Y - 1, X + 33, Y + 15)
    lion(o, X, Y, rng)
    s.take(X + 12, Y + 4, X + 24, Y + 11)                   # (no stones in his bed)
    # animals of box, in tubs
    for u, k in ((7.7, "sheep"), (9.35, "balls")):
        s.put(small(topiary(k, 5), 0.62), X + u, Y + 0.72)
    s.put(small(topiary("spiral", 3), 0.62), X + 31.4, Y + 0.72)
    for u, k in ((2.0, "crown"), (4.6, "cone"), (7.2, "sheep"), (9.8, "balls"), (12.4, "spiral")):       # (seen from below)
        s.put(small(topiary(k, int(u)), 0.72), X + u, Y + 14.98)
    for u, k in ((24.8, "crown"), (27.4, "cone"), (30.0, "sheep")):
        s.put(small(topiary(k, int(u)), 0.72), X + u, Y + 14.12)
    for v in (4.2, 6.6, 9.0):
        s.put(topiary_ball(13), X + 0.55, Y + v)
    bear(o, X, Y)                                           # not finished yet (1 Samuel 17:34 has both)


def small(p, k):
    im = p.im
    return im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)


GOLDEN, MANE = (218, 186, 82), (220, 132, 52)


def lion(o, X, Y, rng):
    """He faces left. His mouth is where the sheep stands, the lane in his body comes out at his tail."""
    free = ~dilate(o.way, 3)
    e = lambda cx, cy, rx, ry: ((o.x - X - cx) / rx) ** 2 + ((o.y - Y - cy) / ry) ** 2 < 1
    b = lambda *r: o.boxes(*[(X + x0, Y + y0, X + x1, Y + y1) for x0, y0, x1, y1 in r])
    poly = lambda *q: o.shape(lambda d, at: d.polygon(at(*[v + (X if i % 2 == 0 else Y) for i, v in enumerate(q)]), fill=1))
    round_ = lambda m, r=9: blur(m, r) > 0.5                 # (scissors make no sharp corners)
    # the bed he lies in
    bed = b((12, 4, 24, 11))
    o.fill(bed & free, (104, 164, 82))
    for _ in range(70):
        u, v = X + rng.uniform(12.3, 23.7), Y + rng.uniform(4.3, 10.8)
        p = Pic(14, 14)
        art.blossom(p, 7, 7, [WHITE, art.PINK, art.RED][int(rng.integers(0, 3))], 3)
        o.put(p, u, v, False)
    # body, thigh, paws
    back = Y - 0.3 + 0.022 * np.clip(o.x - X - 17.5, 0, 9) ** 2
    body = (e(20.4, 3.6, 4.5, 4.9) | b((15.5, -0.5, 21, 8.2)) | e(16.6, 7.2, 3.2, 2.9)) & (o.y > back) & (o.x < X + 24.6)
    o.hedge(round_(body) & free, GOLDEN, 12, 6)
    o.hedge((e(21.2, 8.4, 2.7, 2.5) | e(18.9, 10.15, 1.9, 0.75)) & free & (o.y < Y + 10.92), shade(GOLDEN, 1.08), 11, 8)
    leg = e(16.2, 8.7, 1.5, 1.9) | b((14.3, 9.2, 16.4, 10.86)) | e(14.3, 10.02, 1.55, 0.84)
    o.hedge(round_(leg, 12) & free & (o.y < Y + 10.92), shade(GOLDEN, 1.08), 11, 8)
    for cx, n in ((13.0, 3), (17.35, 3)):                    # claws
        for i in range(n):
            u = X + cx + i * 0.42
            p = Pic(12, 22)
            p.line([(5, 1), (4, 16)], (120, 92, 40), 3)
            o.put(p, u, Y + 10.35, False)
    # the tail over his back, with its tuft
    tail = o.track([(X + 23.75, Y + 6.2), (X + 23.3, Y + 5.0), (X + 21.9, Y + 4.75), (X + 20.9, Y + 5.6), (X + 21.0, Y + 6.7)], 0.5)
    o.hedge(tail & free, shade(GOLDEN, 1.0), 7, 6)
    # (the tuft is a sprite: it swings)
    # the mane: a great scalloped ring
    mane = e(15.55, 2.8, 3.05, 3.0)
    for i in range(20):
        a = i * math.pi / 10
        mane |= e(15.55 + 2.95 * math.cos(a), 2.8 + 2.9 * math.sin(a), 0.62, 0.6)
    mane &= (o.x > X + 13.1) | (o.y > Y + 3.95) & (o.x > X + 12.9)
    o.hedge(mane & free, MANE, 12, 8)
    for i in range(44):                                     # marigolds in it
        a, r = rng.uniform(-2.2, 2.4), rng.uniform(2.0, 3.3)
        u, v = 15.55 + r * math.cos(a), 2.8 + r * math.sin(a)
        if -0.3 < v < 1.6 or v > 4.3:
            p = Pic(18, 18)
            art.blossom(p, 8, 8, [(255, 206, 60), (255, 170, 40)][i % 2], 4, (190, 90, 30))
            o.put(p, X + u, Y + v, False)
    # the face: cheek, snout above the mouth, jaw below it
    ear = lambda k: e(15.75, 0.12, 0.62 * k, 0.6 * k)
    o.hedge(ear(1) & free, shade(GOLDEN, 1.12), 6, 4)
    o.fill(ear(0.55), shade(MANE, 0.82))
    face = e(14.3, 1.45, 1.7, 1.75) | poly(11.35, 0.95, 11.7, 0.55, 13.0, 0.3, 14.6, 0.0, 14.6, 1.98, 11.75, 1.98, 11.3, 1.5)
    o.hedge(round_(face | b((13, 1.5, 14.6, 2.6)), 8) & free & (o.y < Y + 1.97), shade(GOLDEN, 1.12), 10, 5)
    jaw = poly(12.02, 3.1, 14.9, 3.1, 15.3, 4.6, 14.2, 5.35, 12.8, 5.1, 12.1, 4.2)
    o.hedge(round_(jaw | b((12.02, 2.4, 14.6, 3.4)), 12) & free & (o.y > Y + 3), shade(GOLDEN, 1.12), 11, 7)
    p = Pic(46, 40)                                         # his nose
    p.d.rounded_rectangle([3, 3, 40, 26], 10, fill=(96, 58, 50), outline=BLACK)
    p.d.ellipse([8, 6, 22, 13], fill=(166, 112, 100))
    o.put(p, X + 11.72, Y + 0.88, False)
    for k in range(3):                                      # whiskers
        q = Pic(70, 40)
        q.line([(66, 20), (6, 8 + 12 * k)], BLACK, 3).line([(66, 20), (6, 8 + 12 * k)], WHITE, 1)
        o.put(q, X + 11.9, Y + 1.62, False)
    q = Pic(60, 44)                                         # a beard
    for i in range(5):
        q.poly([(8 + i * 10, 2), (18 + i * 10, 2), (12 + i * 9, 30 + (i % 2) * 8)], MANE, shade(MANE, 0.6))
    o.put(q, X + 13.35, Y + 5.45, False)
    # out of the strong came forth sweetness (Judges 14:14): honeycombs
    comb = e(18.9, 4.55, 1.75, 0.62) & (o.y > Y + 4.06)
    o.fill(dilate(comb, 3) & free, BLACK[:3])
    o.fill(comb & free, (250, 190, 50))
    ox, oy = o.at0
    for j in range(5):
        for i in range(14):
            u, v = (X + 17.2 + i * 0.29 + (j % 2) * 0.145) * C - ox, (Y + 4.12 + j * 0.25) * C - oy
            p = Pic(16, 16)
            p.poly([(7.5 + 6 * math.cos(math.radians(30 + 60 * k)), 7.5 + 6 * math.sin(math.radians(30 + 60 * k))) for k in range(6)], [(236, 160, 34), (255, 214, 96), (206, 128, 28)][(i * 2 + j) % 3], (150, 88, 20))
            iu, iv = int(u), int(v)
            if 8 < iv < o.h - 8 and comb[iv - 7:iv + 8, iu - 7:iu + 8].all():
                o.put(p, u / C + ox / C, v / C + oy / C, False)


def bear(o, X, Y):
    """Head and arms are done; from the belly down it is still a block of hedge."""
    c = (142, 110, 74)
    e = lambda cx, cy, rx, ry: ((o.x - X - cx) / rx) ** 2 + ((o.y - Y - cy) / ry) ** 2 < 1
    free = ~dilate(o.way, 3)
    o.hedge(o.boxes((X + 30.4, Y + 6.5, X + 32.75, Y + 7.85)), HEDGE, 14, 8)
    o.hedge((e(31.6, 6.2, 0.95, 0.78) | e(30.5, 5.75, 0.38, 0.62) | e(32.6, 5.75, 0.38, 0.62)) & free, c, 8, 5)
    o.hedge((e(31.95, 4.75, 0.78, 0.72) | e(31.42, 4.18, 0.28, 0.28) | e(32.5, 4.18, 0.28, 0.28)) & free, shade(c, 1.1), 8, 5)
    p = Pic(60, 46)
    p.oval(18, 20, 40, 38, shade(c, 1.45)).oval(25, 21, 34, 28, (60, 44, 40))
    for x in (17, 41):
        p.disc(x, 15, 4, WHITE).disc(x, 15, 2, BLACK, None)
    p.line([(29, 28), (29, 33)], BLACK)
    o.put(p, X + 31.95, Y + 4.72, False)


def lion_marks(s, X, Y, rng):
    # his belly: a way that one sees at once, the lightest floor of all, between two rows of ribs
    o = s.part(X + 13, Y + 1, X + 25, Y + 5)
    k = o.way & (o.x > X + 13.6) & (o.x < X + 25) & (o.n40 > np.maximum(X + 14.4 - o.x, o.x - X - 23.6) * 0.5 - 0.1)
    o.a[k] = np.minimum(255, o.a[k] * 0.45 + np.array((255, 247, 220), np.float32) * 0.55 + 4)
    for i in range(8):
        x = X + 14.75 + i * 1.22
        for y in (Y + 2.0, Y + 4.0):
            m = (np.abs((o.x - x) / 0.30) ** 2.4 + np.abs((o.y - y) / 0.22) ** 2.4 < 1) & o.way
            o.ring(m & o.way, 2)
            o.fill(m, shade(GOLDEN, 0.98))
            o.a[m & (o.leaf == 1)] = shade(GOLDEN, 1.3)
            o.a[m & (o.leaf == 2)] = shade(GOLDEN, 0.76)
    # teeth, above and below the mouth: he has had them done
    for n, u, v, up in ((6, 11.55, 2.0, False), (4, 12.1, 3.0, True)):
        p = Pic(12 * n + 2, 28)
        for i in range(n):
            y0, y1 = (1, 20) if up else (6, 23)
            p.d.rounded_rectangle([12 * i, y0 + (3 if up else -12), 12 * i + 11, y1 + (12 if up else 0)], 5, fill=WHITE, outline=BLACK)
        q = np.array(p.im)
        q[14:] = 0 if up else q[14:]
        q[:13] = q[:13] if up else 0
        s.put(art.picture(q), X + u + (12 * n + 2) / 96, Y + v, False)


def over_the_lion(s, X, Y, rng):
    """What the gardener thinks of: the story so far, in flowers. And the king's cabbages."""
    old = originals()
    s.put(in_flowers("david", rng), 179.0, 3.2)
    s.put(bedded(old["note0"], 1.9, rng), 181.5, 2.4)
    s.put(bedded(old["note0"], 1.9, rng), 182.9, 3.4)
    s.put(in_flowers("spear", rng).im.rotate(90, Image.NEAREST, expand=True), 184.75, 1.05)
    s.put(in_flowers("saul", rng), 187.2, 2.68)
    s.put(statue(), 195.95, 7.4)
    s.put(greenhouse(), 206.4, 3.2)
    s.put(sundial(), 205.75, 8.2)
    for i, (u, v) in enumerate(((203.9, 0.9), (203.6, 9.8), (204.3, 5.3), (207.7, 0.8))):
        s.put(sunflower(rng, 15 + i * 7 % 5), u, v)
    s.put(ladder(76), 204.1, 7.4)
    # below the lion's garden: beans on the king's spears
    for u, k in ((189.85, "cabbage"), (197.65, "beans")):
        s.put(kitchen_plot(k, rng), u, 23.35)
    s.put(naboth(rng), 193.75, 23.3)
    s.put(watering_can(), 200.15, 23.7)
    s.put(basket(rng), 199.9, 24.65)


def doorkeeper(s, X, Y, rng):
    """A yard of the palace, with a gate that leads to nothing but a landing stage."""
    o = s.part(X, Y, X + 33, Y + 15)
    b = lambda *r: o.boxes(*[(X + x0, Y + y0, X + x1, Y + y1) for x0, y0, x1, y1 in r])
    # the porter's corner, paved like the yard
    niche = b((17.95, 0, 22.0, 3.5)) & ~o.way
    o.fill(niche, o.checker(shade(TILES, 0.90), shade(TILES, 0.86), 48, shade(TILES, 0.80)))
    q = s.part(X + 16, Y - 1, X + 24, Y + 1)
    q.wall(q.boxes((X + 17.1, Y - 0.72, X + 23.0, Y + 0.2), (X + 17.1, Y - 0.72, X + 18.0, Y + 1), (X + 22.1, Y - 0.72, X + 23.0, Y + 1)), (184, 174, 156), (226, 218, 200))
    free = ~dilate(o.way, 3) & ~dilate(o.gap, 2)
    c, cap = (184, 174, 156), (226, 218, 200)
    wall = b((1.05, 1.0, 18.0, 2.0), (22.3, 1.0, 25.0, 2.0), (22.0, 1.0, 23.0, 5.0), (22.0, 7.0, 23.0, 10.0), (28.0, 1.0, 31.0, 2.0), (1.05, 1.0, 2.0, 8.0), (1.05, 11.0, 2.0, 14.0), (1.05, 13.0, 31.0, 14.0), (30.0, 1.0, 31.0, 14.0),
             (13.0, 9.0, 23.0, 10.0), (18.0, 8.0, 23.0, 9.0))
    o.wall((wall | o.rest & ~niche) & free, c, cap)
    o.hedge(b((0.1, 6.06, 4.94, 6.94)) & free, front=11)
    for u, v, w, h, q in ((8.4, 1.42, 130, 40, art.RED), (11.1, 13.42, 84, 40, WHITE), (3.6, 13.42, 110, 40, art.PINK), (20.0, 13.42, 170, 40, art.RED), (27.0, 13.42, 130, 40, art.PINK),
                          (1.5, 3.8, 40, 120, art.PINK), (30.5, 9.2, 40, 150, art.RED), (15.6, 9.42, 150, 40, art.PINK)):
        s.put(climber(w, h, rng, q), X + u, Y + v)
    s.take(X + 17, Y, X + 22, Y + 2)
    s.put(orange_tub(rng), X + 18.85, Y + 1.15)
    # the sons of Korah kept the gates, and wrote the psalm (1 Chronicles 9:19)
    s.put(board([("SONS OF KORAH", 3, None), ("DOORS AND KEYS", 3, (200, 48, 52))], 262, 56, foot=8), X + 15.1, Y + 14.33)
    # for a day in thy courts is better than a thousand (84:10)
    s.put(board([("1 DAY HERE", 3, None), ("> 1000 ELSEWHERE", 3, (48, 80, 150))], 280, 56, c=(250, 246, 236), foot=8), X + 7.9, Y + 14.33)
    s.take(X + 9, Y - 2, X + 15, Y)
    q = swallows_nest()
    s.put(q, X + 10.5 + q.w / 2 / C, Y + q.h / 2 / C)          # (the sprite's upper left corner is there, too)
    for u in (3.9, 24.2):
        s.put(cypress(20), X + u, Y + 14.55)
    # on the water
    lilies(s, [(X + 13.8, Y + 2.8, "p", 14), (X + 14.7, Y + 3.0, "", 13), (X + 17.3, Y + 2.7, "", 13), (X + 13.7, Y + 7.6, "w", 14), (X + 17.2, Y + 8.2, "p", 14), (X + 16.4, Y + 8.4, "", 12), (X + 13.8, Y + 8.5, "", 12)], rng)
    for v in (3.1, 4.6, 6.1, 7.6):
        s.put(art.pile(), X + 17.92, Y + v, False)


def tree_mosaic(w=264, h=312, t=4):
    """On the floor of the yard, older than the gate: the tree of life with seven branches, and two harts that drink at its
    foot (as the hart panteth after the water brooks: the sons of Korah sang that, too, Psalm 42:1). Faded, for it is only
    a floor: little stones of [t] pixels, hardly darker than the tiles around."""
    im = Image.new("RGB", (w, h), (0, 0, 0))
    d = ImageDraw.Draw(im)
    out, cx = Image.new("L", (w, h), 0), w // 2
    ground, line = (250, 240, 216), (222, 192, 152)
    bark, leaf, leaf2, fruit, hart, blue = (212, 178, 136), (196, 210, 160), (212, 220, 176), (232, 184, 152), (220, 184, 144), (188, 214, 218)

    def apse(q, e, c):
        """The panel, [e] pixels in from its edge: round at the top."""
        r = w / 2 - e
        q.ellipse([e, e, w - e, e + 2 * r], fill=c)
        q.rectangle([e, e + r, w - e, h - e], fill=c)
    apse(ImageDraw.Draw(out), 0, 255)
    for e, c in ((0, line), (t, ground), (3 * t, (226, 204, 172)), (4 * t, ground)):
        apse(d, e, c)
    # trunk, and three branches on each side that all reach the same height
    y0 = 128
    d.line([(cx, 74), (cx, 258)], fill=bark, width=12)
    d.polygon([(cx - 6, 232), (cx - 30, 262), (cx + 30, 262), (cx + 6, 232)], fill=bark)
    for r in (30, 58, 86):
        d.arc([cx - r, y0 - r, cx + r, y0 + r], 0, 180, fill=bark, width=8)
        for k in (-1, 1):
            d.line([(cx + k * (r - 4), y0), (cx + k * (r - 4), y0 - 26 + r // 12)], fill=bark, width=8)
    tips = [(cx, 70)] + [(cx + k * (r - 4), 100 - 6 + r // 12) for r in (30, 58, 86) for k in (-1, 1)]
    for r in (30, 58, 86):                                             # leaves along them
        for a in range(18, 180, 1700 // r):
            if abs(a - 90) < 12:
                continue
            u, v = cx + (r + 5) * math.cos(math.radians(a)), y0 + (r + 5) * math.sin(math.radians(a))
            d.ellipse([u - 7, v - 5, u + 7, v + 5], fill=leaf if a // 10 % 2 else leaf2)
    for u, v in tips:                                                  # and a pomegranate on each
        d.ellipse([u - 12, v - 2, u - 1, v + 9], fill=leaf)
        d.ellipse([u + 1, v - 2, u + 12, v + 9], fill=leaf2)
        d.ellipse([u - 9, v - 17, u + 9, v + 2], fill=fruit)
        d.polygon([(u - 5, v - 14), (u - 6, v - 23), (u, v - 18), (u + 6, v - 23), (u + 5, v - 14)], fill=fruit)
    # the spring at its foot, and the harts
    for j, y in enumerate((266, 276, 286)):
        d.line([(cx - 62 + 14 * j, y), (cx + 62 - 14 * j, y)], fill=blue, width=6)
    for k in (-1, 1):
        q = lambda *v: [(cx + k * v[i], v[i + 1]) for i in range(0, len(v), 2)]
        for x in (66, 72, 94, 100):
            d.line(q(x, 238, x, 268), fill=hart, width=4)
        d.polygon(q(62, 224, 94, 221, 104, 229, 103, 243, 92, 241, 68, 246, 60, 236), fill=hart)      # body
        d.polygon(q(70, 226, 60, 222, 50, 234, 44, 248, 54, 250, 62, 246), fill=hart)                 # neck, bent down
        d.polygon(q(54, 242, 46, 240, 32, 256, 36, 262, 46, 258), fill=hart)                          # head
        d.line(q(104, 230, 110, 224), fill=hart, width=5)
        for q2 in (q(50, 241, 48, 228, 40, 216), q(48, 230, 38, 230), q(54, 240, 58, 226, 56, 212), q(57, 224, 66, 214)):      # antlers
            d.line(q2, fill=bark, width=4)
    # laid in stones: every one has the colour of the picture's middle there, and a shade of its own
    a = np.asarray(im, np.float32)
    rng = np.random.default_rng(12)
    n, m = h // t, w // t
    c = a[t // 2::t, t // 2::t][:n, :m] * rng.choice((0.982, 1.0, 1.016), (n, m, 1))
    lost = (noise((n, m), 9, 4) > 0.85) | (rng.random((n, m)) < 0.012)
    c[lost] = (234, 216, 186)
    b = np.repeat(np.repeat(c, t, 0), t, 1)
    g = np.zeros(b.shape[:2], bool)
    g[::t] = g[:, ::t] = True
    b[g] *= 0.955
    alpha = np.asarray(out)[t // 2::t, t // 2::t][:n, :m] > 0
    full = np.zeros((*b.shape[:2], 4), np.uint8)
    full[..., :3] = np.clip(b, 0, 255)
    full[..., 3] = np.repeat(np.repeat(alpha, t, 0), t, 1) * 255
    return art.picture(full)


def door_marks(s, X, Y, rng):
    s.put(tree_mosaic(), X + 26.5, Y + 9.45, False)
    kerb(s.part(X + 10, Y, X + 14, Y + 12), w=7)
    s.put(doormat(), *thing(s, "doorkeeper", "plate"), False)


def lay_yard(o, m, rng):
    """Tiles; and boards on the landing stage."""
    X, Y = place("doorkeeper")
    tiles(o, m)
    planks(o, m & (o.x > X + 17.9) & (o.x < X + 22) & (o.y > Y + 2.9) & (o.y < Y + 8.1), True)


def last_way(s, X, Y, rng):
    """The grass gives up."""
    s.put(well(rng), 221.7, 9.5)
    s.put(board([("LAST WELL", 3, (48, 80, 150)), ("FOR 40 YEARS", 3, None)], 218, 62, c=(250, 246, 236), foot=18), 217.95, 9.15)
    s.put(wanted(), 225.0, 8.6)
    # I had rather be a doorkeeper in the house of my God, than to dwell in the tents of wickedness (Psalm 84:10)
    s.put(wicked_tents(), 211.35, 8.75)
    s.put(board([("VACANCIES", 3, (252, 216, 54))], 178, 35, c=(60, 40, 66), foot=14), 210.95, 10.75)
    trees(s, [(215.6, 7.1, 32, 0), (222.8, 6.6, 30, 3)], rng)
    for u, v, a, b in ((238.4, 8.2, 50, 40), (239.15, 15.0, 30, 24), (234.2, 12.6, 26, 20)):
        s.put(rock(rng, a, b, (206, 176, 130)), u, v)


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


def fill_water(o, more=None, c=WATER, **how):
    """The gaps, and [more] in the scenery; and what lies under the way's edges."""
    m = o.gap.copy()
    if more is not None:
        m |= more & ~o.way
    o.water(m, c=c, **how)
    o.fill(o.wet & ~m, c)
    o.wet |= m


def ripples(o, n, rng, c=WATER, down=True):
    """Water that is on its way: light strokes along it."""
    ok = o.wet & ~dilate(~o.wet, 10)
    ys, xs = np.nonzero(ok[::6, ::6])
    for i in rng.integers(0, len(xs), n):
        u, v, l = int(xs[i]) * 6, int(ys[i]) * 6, int(rng.integers(16, 40))
        k = 3 * math.sin(i)
        im = Pic(14, l + 4)
        q = art.curve((7, 2), (7 + k, 2 + l / 2), (7 - k / 2, 2 + l), 6)
        im.line(q, shade(c, [1.3, 1.45, 0.88][i % 3]), 2)
        im = im.im if down else im.im.transpose(Image.Transpose.ROTATE_90)
        x0, y0 = u - im.width // 2, v - im.height // 2
        if 0 <= x0 and 0 <= y0 and x0 + im.width < o.w and y0 + im.height < o.h and ok[y0:y0 + im.height, x0:x0 + im.width].all():
            o.paste(im, u, v)


def water_pond(s, X, Y):
    fill_water(s.part(X + 6, Y + 3, X + 27, Y + 12))


def water_brook(s, X, Y):
    o = s.part(X + 10, 0, X + 24, 36)
    m = o.track([(X + 17, -2), (X + 17, Y + 5)], 6) & (o.y < Y + 4) | o.track([(X + 17, Y + 12), (X + 17, 18), (X + 16.4, 22), (X + 17.4, 27), (X + 17, 32), (X + 16, 38)], 6) & (o.y >= Y + 11)
    m |= ((o.x - (X + 13.5)) / 1.75) ** 2 + ((o.y - 20.95) / 0.8) ** 2 < 1                  # the mill's
    fill_water(o, blur(m, 4) > 0.5)


def water_island(s, X, Y):
    o = s.part(X + 10, 0, X + 27, 20)
    # white tiles, seen through it
    fill_water(o, o.boxes((X + 15.6, 13, X + 21.4, 20)), CANAL, kerb=MARBLE)
    xx, yy = o._grid
    o.a[o.wet & ((xx % 24 == 0) | (yy % 24 == 0))] *= 0.955
    for u, v in np.random.default_rng(3).uniform((X + 11, 2), (X + 26, 15), (90, 2)):       # and the light on it
        o.put(glint(), u, v, False) if clear(o, o.wet, u, v, 16) else None


def water_abram(s, X, Y):
    o = s.part(X + 12, 0, X + 21, 21)
    fill_water(o, o.boxes((X + 14, 0, X + 19, Y + 2), (X + 14, Y + 13, X + 19, Y + 14)), JORDAN)
    ripples(o, 60, np.random.default_rng(7), JORDAN)
    o.a[(o.a == np.array((100, 156, 74), np.float32)).all(-1) & (o.x < X + 16)] = shade(HILL, 0.84)


def water_race(s, X, Y):
    fill_water(s.part(X + 9, Y, X + 21, Y + 11))


def water_door(s, X, Y):
    fill_water(s.part(X + 11, Y, X + 24, Y + 12))


def lay_gravel(o, m, rng):
    patchy(o, m, GRAVEL)
    grit(o, m, 3, rng)


def lay_meadow(o, m, rng):
    patchy(o, m, MEAD, 0.955, 0.55)
    grit(o, m, 3, rng, "grass")


def lay_orchard(o, m, rng):
    """Long grass in the sun, and the last blossoms on it."""
    patchy(o, m, (220, 226, 158), 0.955, 0.55)
    grit(o, m, 3, rng, "grass")
    ok = m & ~dilate(~m, 6)
    ys, xs = np.nonzero(ok[::3, ::3])
    for i in rng.integers(0, len(xs), 420):
        u, v = int(xs[i]) * 3, int(ys[i]) * 3
        c = [(255, 214, 224), WHITE, (250, 184, 204)][i % 3]
        o.a[v:v + 3, u:u + 4] = c
        o.a[v + 2:v + 3, u:u + 4] = shade(c, 0.82)


def lay_earth(o, m, rng):
    patchy(o, m, EARTH, 0.95)
    grit(o, m, 3, rng)


def lay_flags(o, m, rng):
    flagstones(o, m)


def lay_track(o, m, rng):
    """Red cinder with white lines: every lane is as wide as a cell."""
    X, Y = place("race")
    c = (240, 186, 146)
    patchy(o, m, c, 0.965)
    grit(o, m, 2, rng)
    d = lambda x0, y0, x1, y1: np.hypot(np.maximum(np.maximum(X + x0 - o.x, o.x - X - x1), 0), np.maximum(np.maximum(Y + y0 - o.y, o.y - Y - y1), 0))
    d = np.minimum(d(11, 2, 19, 9), d(5, 7, 19, 9))
    white = (254, 244, 232)
    k = m & (o.x < X + 24) & (o.x > X + 1.9)
    for i in (1, 2, 3):
        o.fill(k & (np.abs(d - i) < 0.035), white)
    # this way round
    for u, v, way in ((8.6, 10.5, 1), (9.2, 10.5, 1), (14.6, 11.5, 1), (15.2, 11.5, 1), (20.5, 7.6, 0), (20.5, 7.0, 0)):
        a = lambda t, w: (X + u + t, Y + v + w) if way else (X + u + w, Y + v - t)
        o.fill(m & o.shape(lambda dr, at: dr.line(at(*a(-0.16, -0.26), *a(0.14, 0), *a(-0.16, 0.26)), fill=1, width=6)), white)
    # the finish
    q = m & (o.x > X + 23.12) & (o.x < X + 23.88) & (o.y > Y + 3.9) & (o.y < Y + 6.1)
    xx, yy = o._grid
    o.fill(q, WHITE)
    o.a[q & ((xx // 12 + yy // 12) % 2 == 0)] = (52, 50, 60)


def lay_first(o, m, rng):
    lay_gravel(o, m, rng)
    k = m & (o.x < 4)
    o.fill(k, o.bricks((214, 200, 170), 48, 24, 0.80, 0.05))


def lay_last(o, m, rng):
    patchy(o, m, EARTH, 0.95)
    k = m & ((o.x - 232.5) / 4 + 0.8 * o.n40 > 0)
    o.fill(k, TRACK)
    grit(o, m, 3, rng)


# ------------------------------------------------------ what belongs where, and in which order

WATERS = dict(still_waters=water_pond, straw_giant=water_brook, ewe_lamb=water_island, abram_and_lot=water_abram, race=water_race, doorkeeper=water_door)
SCENES = dict(still_waters=still_waters, first_way=first_way, to_the_sheep=to_the_sheep, his_pasture=his_pasture, up_the_brook=up_the_brook,
              straw_giant=straw_giant, ewe_lamb=ewe_lamb, abram_and_lot=abram_and_lot, orchard=orchard, race=race, lions_mouth=lions_mouth,
              over_the_lion=over_the_lion, doorkeeper=doorkeeper, last_way=last_way)
# (a room's name, or "" for places of the zone; from and to, in cells; at which of its sides - l, t, b - it runs into the
# ground that is there already, which has to reach a cell farther for that)
FLOORS = [("", 0, 0, 14, 36, lay_first), ("still_waters", 0, 0, 33, 15, lay_flags), ("", 14, 20, 36, 36, lay_gravel), ("his_pasture", 0, 0, 34, 15, lay_meadow, "l"),
          ("", 68, 16, 90, 36, lay_earth, "l"), ("straw_giant", 0, 0, 34, 15, lay_meadow, "b"), ("ewe_lamb", 0, 0, 34, 15, lay_lamb, "l"),
          ("abram_and_lot", 0, 0, 33, 16, lay_dry_and_green, "l"), ("", 122, 19, 156, 36, lay_orchard, "t"), ("race", 0, -1, 33, 15, lay_track, "l"),
          ("lions_mouth", 0, 0, 33, 15, lay_gravel, "b"), ("", 185, 0, 210, 6, lay_gravel), ("", 198, 6, 202, 30, lay_gravel), ("doorkeeper", 0, 0, 33, 15, lay_yard),
          ("", 210, 0, 235, 12, lay_last), ("", 235, 0, 240, 36, lay_last)]
MARKS = dict(still_waters=pond_marks, up_the_brook=mill_marks, his_pasture=pasture_marks, straw_giant=giant_marks, ewe_lamb=lamb_marks,
             abram_and_lot=abram_marks, orchard=orchard_marks, race=race_marks, lions_mouth=lion_marks, doorkeeper=door_marks)


if __name__ == "__main__":
    paint().save()
