"""The desert's scenery: red canyon, oasis, Saul's fortress on its rock, the
gorge, the cave of Ein Gedi, the cliffs of Qumran, the beach."""
import glob
import math
import os

import numpy as np
from PIL import Image

import art_desert as art
import sprites as base
import zone_desert
from paint import C, SAND, SEA, SLICE, Scenery, blur, dilate, noise, shift, up
from sprites import BLACK, Pic, shade, star_points
from worldlib import ASSETS, FLOOR, GAP, SOLID, spline

TRACK = (252, 241, 214)         # the way, everywhere in the open
FLAG = (243, 232, 208)          # the way inside the fortress: flagstones
ROCK = (214, 150, 98)           # the canyon's red plateau
STONE = (204, 182, 144)         # the fortress's walls
YARD = (196, 164, 116)          # the ground inside the fortress
MOUNT = (176, 150, 122)         # the mountain over the cave
MARL = (222, 190, 136)          # the cliffs of Qumran
WET = (206, 172, 114)           # wet sand
DARK = (58, 50, 64)             # rock inside the cave
CAVE = (122, 110, 134)          # the way in the cave

INK = (70, 40, 30)              # soft outline of rock


# ------------------------------------------------------------------- props

def rock(rng, w=40, h=34, c=(196, 134, 88)):
    """A boulder: lit from the upper left."""
    p = Pic(w + 6, h + 8)
    n = int(rng.integers(7, 10))
    a0 = rng.uniform(0, 6)
    pts = []
    for i in range(n):
        a = a0 + i * 2 * math.pi / n
        r = rng.uniform(0.82, 1.0)
        pts.append((w / 2 + 2 + w / 2 * r * math.cos(a), h / 2 + 2 + h / 2 * r * math.sin(a)))
    p.poly([(x + 3, y + 5) for x, y in pts], (0, 0, 0, 50), None)
    p.poly(pts, shade(c, 0.78))
    cx, cy = w / 2 + 2, h / 2 + 2
    q = [(cx + (x - cx) * 0.74 - w * 0.06, cy + (y - cy) * 0.70 - h * 0.10) for x, y in pts]
    p.poly(q, c, None)
    q = [(cx + (x - cx) * 0.42 - w * 0.12, cy + (y - cy) * 0.38 - h * 0.17) for x, y in pts]
    p.poly(q, shade(c, 1.28), None)
    if w > 30:
        x, y = pts[int(rng.integers(0, n))]
        p.line([(x, y), (cx + (x - cx) * 0.5, cy + (y - cy) * 0.4), (cx + 3, cy + 2)], shade(c, 0.55))
    return p


def tuft(rng, c=(150, 138, 70)):
    """Dry grass."""
    p = Pic(30, 26)
    for i in range(9):
        a = -math.pi / 2 + (i - 4) * 0.27 + rng.uniform(-0.1, 0.1)
        r = rng.uniform(11, 19)
        p.line([(14, 23), (14 + r * math.cos(a), 23 + r * math.sin(a))], shade(c, [0.7, 1.0, 1.25][i % 3]), 2)
    return p


def bush(rng, c=(126, 140, 78)):
    """A thorny bush, round, from above."""
    p = Pic(50, 46)
    p.oval(6, 10, 47, 44, (0, 0, 0, 46), None)
    q = Pic(50, 46)
    for i in range(9):
        a = i * 2 * math.pi / 9
        q.disc(23 + 12 * math.cos(a), 21 + 10 * math.sin(a), rng.uniform(6, 9), c, None)
    q.disc(23, 21, 12, c, None)
    q.outline()
    for i in range(14):
        a, r = rng.uniform(0, 6.3), rng.uniform(0, 15)
        x, y = 23 + r * math.cos(a), 20 + r * 0.8 * math.sin(a)
        q.d.arc([x - 4, y - 3, x + 4, y + 4], 180, 320, fill=shade(c, 1.35 if i % 3 else 0.68))
    p.paste(q, 0, 0)
    return p


def sabra(rng):
    """A prickly pear with its fruit."""
    p = Pic(84, 74)
    p.oval(14, 40, 78, 72, (0, 0, 0, 46), None)
    g = (98, 162, 88)

    def pad(x, y, w, h, a, k):
        q = Pic(60, 60)
        q.oval(30 - w / 2, 30 - h / 2, 30 + w / 2, 30 + h / 2, shade(g, k))
        for i in range(-2, 3):
            for j in range(-2, 3):
                X, Y = 30 + i * w / 6 + (j % 2) * 2, 30 + j * h / 6
                if ((X - 30) / (w / 2)) ** 2 + ((Y - 30) / (h / 2)) ** 2 < 0.7:
                    q.dot(X, Y, (246, 246, 214)).dot(X + 1, Y - 1, (60, 100, 56))
        im = q.im.rotate(a, Image.NEAREST)
        p.paste(im, int(x - 30), int(y - 30))

    pad(26, 48, 26, 34, 24, 0.86)
    pad(56, 48, 26, 34, -26, 0.92)
    pad(41, 40, 28, 38, 0, 1.0)
    pad(17, 26, 22, 28, 34, 1.06)
    pad(64, 24, 22, 28, -30, 1.1)
    pad(42, 17, 22, 28, 6, 1.16)
    for x, y in ((6, 14), (15, 10), (36, 4), (46, 3), (68, 10), (76, 15), (29, 24)):
        p.oval(x - 3, y - 4, x + 4, y + 5, (214, 60, 74))
        p.dot(x, y - 2, (255, 190, 190))
    return p


def acacia(rng, w=150, h=118):
    """The flat crown of an acacia; the trunk shows in a gap."""
    p = Pic(w + 20, h + 26)
    p.oval(22, 26, w + 16, h + 22, (0, 0, 0, 52), None)
    g = (120, 146, 66)
    # branches
    cx, cy = w / 2 + 6, h / 2 + 8
    q = Pic(w + 20, h + 26)
    blobs = []
    for i in range(15):
        a = i * 2 * math.pi / 15 + rng.uniform(-0.15, 0.15)
        r = 0.74 if i % 3 else 0.40
        blobs.append((cx + w * 0.40 * r / 0.74 * math.cos(a) * 1.0, cy + h * 0.38 * r / 0.74 * math.sin(a), rng.uniform(15, 21)))
    for x, y, r in blobs:
        q.d.ellipse([x - r * 1.15, y - r, x + r * 1.15, y + r], fill=g)
    q.outline()
    for x, y, r in blobs:
        q.d.ellipse([x - r * 0.86 - 2, y - r * 0.8 - 3, x + r * 0.7 - 2, y + r * 0.5 - 3], fill=shade(g, 1.18))
    for i in range(46):
        x, y, r = blobs[int(rng.integers(0, len(blobs)))]
        X, Y = x + rng.uniform(-r, r) * 0.8, y + rng.uniform(-r, r) * 0.7
        q.d.arc([X - 4, Y - 3, X + 4, Y + 4], 180, 330, fill=shade(g, 0.62 if i % 3 == 0 else 1.5))
    p.paste(q, 0, 0)
    # a look through at the forked trunk
    p.line([(cx - 2, cy + 8), (cx, cy - 2), (cx - 12, cy - 12)], BLACK, 7).line([(cx, cy - 2), (cx + 12, cy - 9)], BLACK, 7)
    p.line([(cx - 2, cy + 8), (cx, cy - 2), (cx - 12, cy - 12)], (132, 92, 58), 5).line([(cx, cy - 2), (cx + 12, cy - 9)], (132, 92, 58), 5)
    return p


def dune(w, h, flip=False):
    """A sickle of sand: its sunny back and its steep dark side."""
    p = Pic(w, h)
    out = [(w * (0.5 - 0.5 * math.cos(math.pi * i / 24)), h * 0.92 - h * 0.90 * math.sin(math.pi * i / 24) ** 0.8) for i in range(25)]
    inn = [(w * (0.5 - 0.5 * math.cos(math.pi * i / 24)), h * 0.92 - h * 0.36 * math.sin(math.pi * i / 24) ** 1.3) for i in range(25)]
    cre = [(x, y + (v - y) * 0.52) for (x, y), (_, v) in zip(out, inn)]
    p.poly(out + inn[::-1], (246, 224, 170), None)
    p.poly(cre + inn[::-1], (212, 176, 112), None)
    p.line(cre, (184, 144, 84), 2)
    if flip:
        p.im = p.im.transpose(Image.FLIP_LEFT_RIGHT)
    return p


def ripples(rng, n=4, w=92, c=(216, 182, 120)):
    p = Pic(w + 8, n * 11 + 10)
    for i in range(n):
        a, b = rng.uniform(0, 0.3) * w, rng.uniform(0.7, 1.0) * w
        f = rng.uniform(0, 6)
        p.line([(x, 8 + i * 11 + 2.6 * math.sin(x / 9 + f)) for x in range(int(a), int(b), 3)], c, 2)
    return p


def crack(rng, w=70, h=50, c=(140, 84, 56)):
    p = Pic(w, h)
    x, y = 2.0, rng.uniform(0.2, 0.8) * h
    pts = [(x, y)]
    while x < w - 6:
        x += rng.uniform(7, 14)
        y = min(h - 3, max(2, y + rng.uniform(-9, 9)))
        pts.append((x, y))
        if rng.random() < 0.4:
            d = 1 if rng.random() < 0.5 else -1
            p.line([(x, y), (x + rng.uniform(2, 9), y + d * rng.uniform(7, 13))], c, 1)
    p.line(pts, c, 2)
    return p


def skull(rng=None):
    """A long horned skull in the sand."""
    p = Pic(64, 48)
    b = (244, 238, 222)
    for k in (-1, 1):
        a = art.curve((32 + 8 * k, 14), (32 + 26 * k, 18), (32 + 27 * k, 2), 10)
        p.poly(art.ribbon(a, [9 - 0.7 * j for j in range(11)]), (206, 190, 160))
    p.poly([(21, 10), (43, 10), (44, 22), (38, 30), (37, 42), (32, 45), (27, 42), (26, 30), (20, 22)], b)
    p.oval(22, 17, 29, 25, (60, 48, 44)).oval(35, 17, 42, 25, (60, 48, 44))
    p.oval(28, 36, 31, 41, (60, 48, 44), None).oval(33, 36, 36, 41, (60, 48, 44), None)
    p.line([(32, 12), (31, 24)], shade(b, 0.8))
    return p


def ribs(rng=None):
    p = Pic(104, 62)
    b = (240, 232, 212)
    p.line([(6, 31), (98, 30)], BLACK, 7).line([(7, 31), (97, 30)], b, 5)
    for i, x in enumerate(range(16, 92, 13)):
        r = 24 - abs(i - 2.5) * 3
        for k in (-1, 1):
            a = art.curve((x, 31), (x + 13, 31 + k * r * 0.7), (x + 4, 31 + k * r), 8)
            p.line(a, BLACK, 5).line(a, b, 3)
    return p


def long_snake(s, pts, step=0.42):
    """The bones of a very, very long snake, half in the sand."""
    b = (246, 240, 224)
    line = spline(pts, 0.05)
    # even steps along the back
    d = np.hypot(*np.diff(line, axis=0).T)
    at = np.concatenate([[0], np.cumsum(d)])
    n = int(at[-1] / step)
    q = np.array([[np.interp(k * at[-1] / n, at, line[:, i]) for i in (0, 1)] for k in range(n + 1)])
    x0, y0 = q.min(0) - 2.4
    x1, y1 = q.max(0) + 2.4
    p = Pic(int((x1 - x0) * C), int((y1 - y0) * C))
    P = (q - (x0, y0)) * C
    dirs = np.gradient(P, axis=0)
    dirs /= np.hypot(*dirs.T)[:, None]
    bones = []
    for i in range(1, n - 1):
        t = i / n
        r = 50 * min(1, 0.45 + 3 * t, 0.12 + 3.2 * (1 - t))
        u, v = dirs[i], np.array([-dirs[i][1], dirs[i][0]])
        for k in (-1, 1):
            if (i * 7 + k * 3) % 19 == 0:
                continue                    # a rib is missing here and there
            bones.append(art.curve(P[i], P[i] + v * k * r * 0.80 + u * 4, P[i] + v * k * r - u * 20 * r / 50, 7))
    for a in bones:
        p.line([(x + 3, y + 6) for x, y in a], (0, 0, 0, 56), 6)
    for w, c in ((8, BLACK), (6, b)):
        for a in bones:
            p.line(a, c, w)
            p.d.ellipse([a[-1][0] - w / 2, a[-1][1] - w / 2, a[-1][0] + w / 2 - 1, a[-1][1] + w / 2 - 1], fill=c)
    for i in range(0, n):
        t = i / n
        r = 10 * min(1, 0.7 + t, 0.4 + 2 * (1 - t))
        p.disc(P[i][0], P[i][1], r, b)
        p.disc(P[i][0] - 2, P[i][1] - 2, r * 0.35, (255, 255, 250), None)
    # its head, at the first point
    h = Pic(120, 132)
    h.poly([(59, 10), (75, 18), (90, 44), (87, 72), (73, 90), (45, 90), (31, 72), (28, 44), (43, 18)], b)
    h.oval(37, 42, 54, 62, (60, 48, 44)).oval(64, 42, 81, 62, (60, 48, 44))
    h.oval(51, 19, 55, 28, (60, 48, 44), None).oval(63, 19, 67, 28, (60, 48, 44), None)
    h.poly([(46, 15), (54, 12), (48, -3)], (255, 252, 240)).poly([(64, 12), (72, 15), (70, -3)], (255, 252, 240))
    h.line([(59, 34), (59, 82)], shade(b, 0.8), 2)
    h.line([(45, 76), (52, 82)], shade(b, 0.8), 2).line([(73, 76), (66, 82)], shade(b, 0.8), 2)
    u = -dirs[0]
    im = art.turned(h, math.degrees(math.atan2(u[1], u[0])) + 90)
    dark = art.shadow(im, 56)
    x, y = P[0][0] + u[0] * 22 - im.size[0] / 2, P[0][1] + u[1] * 22 - im.size[1] / 2
    p.paste(dark, int(x) + 5, int(y) + 9)
    p.paste(im, int(x), int(y))
    s.paste(p, (x0 + x1) / 2 * C + C / 2, (y0 + y1) / 2 * C + C / 2)
    # the wind has blown sand over some of it
    for t, w, hh in ((0.30, 150, 92), (0.56, 128, 86), (0.80, 150, 80)):
        i = int(t * n)
        x, y = (q[i] + 0.5) * C
        s.paste(drift(w, hh), x, y)


def drift(w, h):
    """Sand blown over something."""
    p = Pic(w, h)
    rng = np.random.default_rng(w)
    pts = []
    for i in range(18):
        a = i * 2 * math.pi / 18
        r = rng.uniform(0.80, 1.0)
        pts.append((w / 2 + w / 2 * r * math.cos(a), h / 2 + h / 2 * r * math.sin(a)))
    p.poly(pts, SAND, None)
    p.poly([(w / 2 + (x - w / 2) * 0.74 - 5, h / 2 + (y - h / 2) * 0.62 - 7) for x, y in pts], (244, 220, 164), None)
    return p


def sign_camels():
    """Beware of camels, as on every road down here."""
    p = Pic(72, 100)
    p.oval(24, 88, 52, 98, (0, 0, 0, 50), None)
    p.box(33, 54, 38, 94, (150, 150, 156))
    p.poly([(35, 3), (68, 60), (3, 60)], (214, 48, 44))
    p.poly([(35, 15), (57, 54), (14, 54)], (250, 248, 240), None)
    k = (30, 26, 28)
    p.d.ellipse([25, 34, 43, 46], fill=k)
    p.d.ellipse([28, 29, 34, 38], fill=k)
    p.d.ellipse([35, 29, 41, 38], fill=k)
    for x in (27, 31, 37, 41):
        p.line([(x, 43), (x, 52)], k, 2)
    p.line([(42, 40), (46, 38), (47, 31)], k, 3).line([(46, 31), (50, 32)], k, 3)
    return p


def sign_snake():
    """The brown board of a famous path: the Snake Path."""
    p = Pic(92, 84)
    p.oval(12, 72, 84, 82, (0, 0, 0, 50), None)
    for x in (16, 72):
        p.box(x, 34, x + 5, 78, (120, 82, 50))
    p.box(3, 4, 88, 50, (124, 76, 44))
    p.box(6, 7, 85, 47, (124, 76, 44), (240, 228, 200, 255))
    line = [(14 + x, 28 + 9 * math.sin(x / 7.2)) for x in range(0, 52)]
    p.line(line, (250, 244, 226), 6)
    x, y = line[-1]
    p.poly([(x - 2, y - 6), (x + 9, y - 5), (x + 14, y), (x + 9, y + 5), (x - 2, y + 6)], (250, 244, 226), None)
    p.dot(x + 7, y - 2, BLACK).dot(x + 8, y - 2, BLACK)
    p.line([(x + 14, y), (x + 18, y - 2)], (250, 120, 100)).line([(x + 14, y), (x + 18, y + 2)], (250, 120, 100))
    return p


def signpost():
    """Where to now? The palace, the sea, the stars."""
    p = Pic(118, 146)
    w, d = (206, 160, 104), (150, 104, 62)
    p.oval(38, 132, 80, 144, (0, 0, 0, 50), None)
    p.box(55, 40, 62, 138, d)
    p.poly([(58, 1), (75, 17), (75, 52), (41, 52), (41, 17)], w)            # up: the stars
    p.poly(star_points(58, 20, 9, 4, 5), (250, 214, 60))
    p.poly([(53, 47), (53, 37), (58, 31), (63, 37), (63, 47)], (244, 244, 250))
    p.poly([(53, 41), (49, 48), (53, 47)], (214, 48, 44)).poly([(63, 41), (67, 48), (63, 47)], (214, 48, 44))
    p.poly([(6, 71), (20, 57), (92, 57), (92, 85), (20, 85)], w)            # left: the palace
    p.poly([(38, 78), (36, 64), (45, 71), (52, 61), (59, 71), (68, 64), (66, 78)], (246, 206, 60))
    p.poly([(112, 105), (98, 91), (26, 91), (26, 119), (98, 119)], w)       # right: the sea
    for y in (99, 106, 113):
        p.line([(x, y + 2.4 * math.sin(x / 3.6 + y)) for x in range(38, 88, 2)], (47, 120, 200), 3)
    return p


def cairn():
    """Stones on stones: this way."""
    p = Pic(44, 50)
    p.oval(4, 34, 42, 48, (0, 0, 0, 50), None)
    c = (206, 196, 180)
    p.oval(3, 28, 38, 45, shade(c, 0.78)).oval(8, 18, 34, 34, shade(c, 0.9)).oval(12, 9, 30, 23, c).oval(16, 2, 26, 12, shade(c, 1.4))
    return p


def jar_tall(rng, c=(204, 128, 78), lid=True, scroll=False):
    """A scroll jar from Qumran, standing."""
    p = Pic(34, 54)
    p.oval(4, 42, 33, 53, (0, 0, 0, 50), None)
    p.poly([(6, 16), (25, 16), (26, 44), (21, 50), (10, 50), (5, 44)], c)
    p.line([(9, 18), (9, 43)], shade(c, 1.4), 2)
    p.line([(6, 24), (25, 24)], shade(c, 0.7)).line([(6, 40), (25, 40)], shade(c, 0.7))
    if scroll:
        p.oval(6, 11, 25, 20, (70, 42, 32))
        for x, y in ((10, 2), (17, 0)):
            p.box(x, y, x + 6, 16, (244, 230, 196))
            p.oval(x, y - 1, x + 6, y + 3, (226, 206, 160))
    elif lid:
        p.oval(4, 9, 27, 19, shade(c, 1.12))
        p.poly([(9, 11), (11, 3), (20, 3), (22, 11)], shade(c, 1.2))
    else:
        p.oval(5, 11, 26, 20, (70, 42, 32))
    return p


def jar_lying(c=(204, 128, 78)):
    p = Pic(62, 36)
    p.oval(6, 22, 58, 35, (0, 0, 0, 50), None)
    p.poly([(10, 6), (42, 5), (47, 12), (47, 22), (42, 29), (10, 28), (4, 22), (4, 12)], c)
    p.line([(12, 9), (40, 8)], shade(c, 1.4), 2)
    p.oval(41, 6, 53, 28, shade(c, 0.9)).oval(44, 10, 51, 24, (70, 42, 32))
    return p


def psalm():
    """A scroll that rolled open: a new song."""
    p = Pic(120, 62)
    v = (246, 234, 204)
    p.poly([(12, 8), (108, 12), (106, 54), (14, 52)], (0, 0, 0, 46), None)
    p.poly([(10, 6), (106, 9), (104, 50), (12, 48)], v)
    for i in range(5):
        p.line([(20, 15 + 5 * i), (96, 17 + 5 * i)], (170, 146, 110))
    for i, (x, y) in enumerate(((28, 32), (40, 27), (52, 22), (64, 29), (76, 24), (88, 19))):
        p.oval(x - 4, y - 3, x + 3, y + 3, (32, 100, 110), None)
        p.line([(x + 3, y), (x + 3, y - 13)], (32, 100, 110), 2)
        if i % 2:
            p.line([(x + 3, y - 13), (x + 9, y - 10)], (32, 100, 110), 2)
    p.line([(22, 43), (60, 44)], (170, 146, 110), 2)
    for x, y in ((4, 3), (101, 6)):
        p.box(x, y, x + 10, y + 46, shade(v, 0.86))
        p.box(x + 3, y - 3, x + 7, y, (150, 100, 56)).box(x + 3, y + 46, x + 7, y + 50, (150, 100, 56))
    return p


# ---------------------------------------------------- the Bedouins' camp

def rug(w, h, c=(178, 48, 54), d=(236, 200, 110)):
    p = Pic(w + 4, h + 4)
    p.box(1, 1, w, h, c)
    p.box(6, 6, w - 5, h - 5, c, (*d, 255))
    for x in range(16, w - 10, 14):
        p.poly([(x, h / 2 - 7), (x + 6, h / 2), (x, h / 2 + 7), (x - 6, h / 2)], d, None)
        p.poly([(x, h / 2 - 3), (x + 3, h / 2), (x, h / 2 + 3), (x - 3, h / 2)], (40, 90, 130), None)
    for y in range(3, h, 5):
        p.line([(0, y), (2, y)], d, 1).line([(w, y), (w + 3, y)], d, 1)
    return p


def tent(w=250, h=130, c=(74, 58, 54), stripes=((196, 170, 130), (150, 56, 50))):
    """A long tent of goat hair, seen from above, open at its lower side."""
    p = Pic(w + 40, h + 40)
    x0, y0, x1, y1 = 20, 14, w + 20, h + 14
    p.poly([(x0 + 8, y0 + 12), (x1 + 12, y0 + 12), (x1 + 14, y1 + 14), (x0 + 6, y1 + 14)], (0, 0, 0, 50), None)
    # ropes
    n = max(2, w // 80)
    for i in range(n + 1):
        x = x0 + i * w / n
        for a, b in ((y0, y0 - 13), (y1, y1 + 20)):
            p.line([(x, a), (x + (i - n / 2) * 5, b)], (110, 84, 56), 2)
            p.disc(x + (i - n / 2) * 5, b, 2, (90, 60, 40))
    # the cloth hangs between its poles
    top, low = [], []
    for i in range(41):
        x = x0 + w * i / 40
        sag = abs(math.sin(math.pi * n * i / 40))
        top.append((x, y0 + 5 * sag))
        low.append((x, y1 - 9 * sag))
    p.poly(top + low[::-1], c)
    for k, col in ((0.16, stripes[0]), (0.24, stripes[1]), (0.32, stripes[0]), (0.70, stripes[0]), (0.78, stripes[1]), (0.86, stripes[0])):
        a = [(tx, ty + (ly - ty) * k) for (tx, ty), (_, ly) in zip(top, low)]
        p.line(a, col, 4)
    ridge = [(tx, ty + (ly - ty) * 0.5) for (tx, ty), (_, ly) in zip(top, low)]
    p.line(ridge, shade(c, 1.5), 2)
    for i in range(n + 1):
        x = x0 + i * w / n
        for k in (0.5, 0.98):
            p.disc(x, y0 + (y1 - y0) * k, 4, (176, 124, 70))
    p.line(top, BLACK).line(low, BLACK)
    return p


def cushion(c):
    p = Pic(30, 26)
    p.box(3, 3, 25, 21, c)
    p.line([(6, 6), (22, 18)], shade(c, 1.4)).line([(22, 6), (6, 18)], shade(c, 1.4))
    for x, y in ((3, 3), (25, 3), (3, 21), (25, 21)):
        p.disc(x, y, 2, (240, 200, 90))
    return p


def tray():
    p = Pic(44, 40)
    p.oval(2, 4, 41, 36, (214, 170, 70)).oval(6, 7, 37, 32, (236, 200, 110))
    for x, y in ((14, 14), (27, 13), (30, 23), (18, 25)):
        p.disc(x, y, 4, (250, 250, 246)).disc(x, y, 2, (110, 64, 34), None)
    return p


# ------------------------------------------------------------- the fortress

def tower_square(size=70, c=STONE):
    """A corner tower: battlements around a floor of planks."""
    p = Pic(size + 14, size + 14)
    p.box(9, 11, size + 12, size + 12, (0, 0, 0, 60), None)
    p.box(2, 2, size, size, shade(c, 0.88))
    p.box(13, 13, size - 11, size - 11, (164, 120, 74))
    for x in range(20, size - 12, 9):
        p.line([(x, 14), (x, size - 12)], (132, 94, 56))
    k = (size - 2) / 5
    for i in range(5):
        if i % 2 == 0:
            for x, y in ((2 + i * k, 2), (2 + i * k, size - 12), (2, 2 + i * k), (size - 12, 2 + i * k)):
                w, h = (k, 12) if (y == 2 or y == size - 12) and not (x == 2 and i) else (12, k)
                p.box(x, y, min(size, x + w), min(size, y + h), shade(c, 1.4))
    return p


def store(rng, w=6, h=6, n=4):
    """Masada's store rooms: long, narrow, full of jars."""
    W, H = w * C, h * C
    p = Pic(W, H)
    p.box(0, 0, W - 1, H - 1, shade(STONE, 0.82))
    rw = (W - 8) / n
    for i in range(n):
        x0, x1 = 8 + i * rw, 8 + (i + 1) * rw - 9
        p.box(x0, 8, x1, H - 9, (176, 142, 98))
        door = H - 9
        p.d.rectangle([x0 + rw * 0.28, door - 1, x0 + rw * 0.28 + 20, H - 1], fill=(176, 142, 98))
        kind = i % 4
        for r in range(0, int((H - 44) / 27)):
            for k in range(2):
                x = x0 + 14 + k * (x1 - x0 - 27)
                y = 26 + r * 27
                if rng.random() < 0.13:
                    continue
                if kind == 1:            # sacks
                    p.oval(x - 11, y - 11, x + 11, y + 11, (222, 200, 156)).line([(x - 4, y - 3), (x + 5, y + 3)], (170, 140, 96), 2)
                elif kind == 3:          # baskets of dates
                    p.disc(x, y, 11, (180, 130, 70))
                    for q in range(6):
                        a = q * 1.05
                        p.disc(x + 5 * math.cos(a), y + 5 * math.sin(a), 3, (112, 52, 34), None)
                else:
                    c = [(204, 120, 72), (190, 150, 100)][kind // 2]
                    p.disc(x, y, 11, c).disc(x, y, 6, shade(c, 0.72)).disc(x, y, 4, (50, 32, 26), None)
                    p.d.arc([x - 9, y - 9, x + 9, y + 9], 190, 260, fill=shade(c, 1.5), width=2)
    return p


def barracks(rng, w=6, h=4):
    """Beds in two rows, made as soldiers make them."""
    W, H = w * C, h * C
    p = Pic(W, H)
    p.box(0, 0, W - 1, H - 1, shade(STONE, 0.82)).box(9, 9, W - 10, H - 10, (170, 134, 94))
    p.d.rectangle([W // 2 - 14, H - 10, W // 2 + 14, H - 1], fill=(170, 134, 94))
    n = (W - 30) // 42
    for i in range(n):
        x = 18 + i * 42
        for y, up_ in ((14, True), (H - 74, False)):
            if not up_ and abs(x + 14 - W / 2) < 34:
                continue
            p.box(x, y, x + 28, y + 58, (132, 88, 52))
            p.box(x + 3, y + 3, x + 25, y + 55, (92, 112, 82) if (i + up_) % 3 else (150, 70, 60))
            p.box(x + 4, y + 4 if up_ else y + 40, x + 24, y + 18 if up_ else y + 54, (244, 240, 228))
    return p


def cistern(w=5, h=3):
    """A pool cut into the rock, with steps."""
    W, H = w * C, h * C
    p = Pic(W, H)
    p.box(0, 0, W - 1, H - 1, shade(STONE, 1.1)).box(10, 10, W - 11, H - 11, (150, 122, 92))
    p.box(18, 18, W - 11, H - 11, (62, 140, 190))
    for i in range(4):
        p.box(10 + i * 9, 10, 18 + i * 9, H - 11, shade((196, 170, 130), 1 - 0.14 * i))
    for x, y in ((90, 40), (150, 66), (180, 34), (120, 92), (196, 100)):
        if x < W - 30 and y < H - 20:
            p.d.arc([x - 10, y - 4, x, y + 4], 200, 340, fill=(170, 220, 246), width=2)
            p.d.arc([x, y - 4, x + 10, y + 4], 200, 340, fill=(170, 220, 246), width=2)
    return p


def mosaic(w=4, h=4):
    W, H = w * C, h * C
    p = Pic(W, H)
    p.box(0, 0, W - 1, H - 1, shade(STONE, 0.82)).box(9, 9, W - 10, H - 10, (232, 220, 192))
    cx, cy = W / 2, H / 2
    k = min(W, H) / 2 - 16
    p.box(16, 16, W - 17, H - 17, (232, 220, 192), (150, 60, 50, 255)).box(20, 20, W - 21, H - 21, (232, 220, 192), (60, 90, 130, 255))
    for r, c in ((k - 8, (150, 60, 50)), (k - 13, (236, 206, 130)), (k - 20, (60, 96, 130))):
        p.disc(cx, cy, r, c, None)
    p.disc(cx, cy, k - 25, (240, 230, 206), None)
    for i in range(6):
        a = i * math.pi / 3
        b = (k - 27)
        p.poly(art.ribbon(art.curve((cx, cy), (cx + b * 0.6 * math.cos(a - 0.5), cy + b * 0.6 * math.sin(a - 0.5)),
                                    (cx + b * math.cos(a), cy + b * math.sin(a)), 8), [2, 7, 11, 13, 14, 12, 9, 5, 1]),
               [(150, 60, 50), (60, 96, 130)][i % 2], None)
    p.disc(cx, cy, 6, (236, 206, 130), None)
    # the little stones
    g = np.array(p.im)
    m = np.zeros(g.shape[:2], bool)
    m[17:H - 17, 17:W - 17] = True
    line = (np.arange(H) % 6 == 0)[:, None] | (np.arange(W) % 6 == 0)[None, :]
    q = m & line
    g[q, :3] = (g[q, :3] * 0.86).astype(np.uint8)
    p.im = Image.fromarray(g)
    return p


def dummy(k=0):
    """Saul's practice target: red hair, a harp, and many misses."""
    p = Pic(82, 86)
    p.oval(12, 70, 62, 84, (0, 0, 0, 56), None)
    p.box(33, 40, 38, 80, (132, 88, 52))
    p.box(8, 38, 64, 43, (150, 100, 58))
    straw = (232, 200, 104)
    p.poly([(22, 34), (50, 34), (54, 64), (18, 64)], straw)
    for x in range(22, 52, 5):
        p.line([(x, 60), (x + 1, 69)], shade(straw, 0.8), 2)
    for y in (42, 52):
        p.line([(20, y), (52, y + 1)], (150, 100, 58), 2)
    for x in (6, 60):
        for d in (-2, 1, 4):
            p.line([(x + 2, 40), (x + 2 + (d if x > 30 else -d), 46 + abs(d))], shade(straw, 0.85), 2)
    p.disc(36, 21, 15, (238, 196, 150))
    p.poly([(20, 22), (21, 9), (29, 2), (42, 2), (51, 9), (52, 22), (46, 13), (40, 16), (35, 11), (29, 16), (25, 13)], (222, 128, 20))
    p.line([(28, 20), (32, 24)], BLACK, 2).line([(32, 20), (28, 24)], BLACK, 2)
    p.line([(40, 20), (44, 24)], BLACK, 2).line([(44, 20), (40, 24)], BLACK, 2)
    p.line([(31, 30), (41, 30)], BLACK, 1)
    # the harp: three planks and some string
    plank = (164, 112, 64)
    for x in (55, 61, 67):
        p.line([(x, 36 + (x - 55) * 0.5), (x, 62)], (238, 226, 196), 1)
    p.line([(50, 34), (74, 45)], BLACK, 7).line([(50, 34), (74, 45)], plank, 5)
    p.line([(52, 65), (73, 46)], BLACK, 7).line([(52, 65), (73, 46)], shade(plank, 0.86), 5)
    p.line([(50, 32), (51, 66)], BLACK, 7).line([(50, 32), (51, 66)], shade(plank, 1.1), 5)
    return p


def spear_in(deg=0, k=1.0):
    """A spear that stuck, from above."""
    p = Pic(18, 58)
    p.poly([(4, 56), (14, 56), (17, 52)], (0, 0, 0, 50), None)
    p.box(6, 4, 9, 54, (192, 128, 64))
    return art.turned(p, deg)


def rack(n=7):
    p = Pic(18 * n + 14, 60)
    p.box(4, 20, 18 * n + 8, 28, (132, 88, 52))
    for i in range(n):
        x = 12 + i * 18
        p.box(x, 10, x + 3, 56, (192, 128, 64))
        p.poly([(x - 3, 12), (x + 1, 1), (x + 6, 12)], (200, 200, 206))
    return p


def shield(c):
    p = Pic(40, 40)
    p.disc(19, 19, 17, (226, 186, 70)).disc(19, 19, 13, c).disc(19, 19, 5, (226, 186, 70))
    for i in range(8):
        a = i * math.pi / 4
        p.dot(19 + 15 * math.cos(a), 19 + 15 * math.sin(a), BLACK)
    return p


def catapult():
    p = Pic(120, 150)
    w = (150, 100, 58)
    p.poly([(16, 26), (114, 26), (114, 148), (20, 148)], (0, 0, 0, 50), None)
    for x in (14, 92):
        p.box(x, 18, x + 12, 136, w)
    for y in (26, 72, 122):
        p.box(8, y, 110, y + 11, shade(w, 1.15))
    for x, y in ((6, 34), (112, 34), (6, 116), (112, 116)):
        p.box(x - 5, y - 13, x + 5, y + 13, shade(w, 0.7))
    p.box(54, 30, 65, 128, shade(w, 1.3))
    p.d.rectangle([50, 72, 69, 82], fill=(201, 166, 107), outline=BLACK)
    for y in (75, 78):
        p.line([(51, y), (68, y)], (130, 100, 60))
    p.disc(59, 24, 18, shade(w, 0.9)).disc(59, 24, 13, (180, 176, 170))
    p.disc(56, 20, 5, (214, 210, 204), None)
    return p


def balls(n=6):
    """Stone balls in a heap."""
    p = Pic(66, 56)
    p.oval(6, 34, 62, 54, (0, 0, 0, 50), None)
    c = (178, 172, 164)
    for x, y in ((14, 38), (32, 40), (50, 38), (23, 25), (41, 25), (32, 12))[:n]:
        p.disc(x, y, 11, c).disc(x - 3, y - 4, 4, shade(c, 1.5), None)
    return p


def well():
    p = Pic(86, 86)
    p.disc(44, 46, 38, (0, 0, 0, 50), None)
    p.disc(40, 40, 36, shade(STONE, 0.9)).disc(40, 40, 24, (52, 110, 150)).disc(40, 40, 24, None)
    for i in range(12):
        a = i * math.pi / 6
        p.line([(40 + 24 * math.cos(a), 40 + 24 * math.sin(a)), (40 + 36 * math.cos(a), 40 + 36 * math.sin(a))], BLACK)
    p.box(2, 37, 78, 43, (150, 100, 58))
    p.line([(40, 43), (40, 54)], (201, 166, 107), 2)
    p.disc(40, 57, 8, (176, 122, 66)).disc(40, 57, 5, (90, 170, 210), None)
    return p


# ---------------------------------------------------------------- the beach

def umbrella(c1=(224, 60, 49), c2=(250, 248, 240), r=52):
    p = Pic(2 * r + 22, 2 * r + 22)
    p.disc(r + 14, r + 16, r, (0, 0, 0, 56), None)
    x = y = r + 3
    for i in range(8):
        a, b = i * math.pi / 4 + 0.2, (i + 1) * math.pi / 4 + 0.2
        m = (a + b) / 2
        p.poly([(x, y), (x + r * math.cos(a), y + r * math.sin(a)), (x + r * 0.97 * math.cos(m), y + r * 0.97 * math.sin(m)),
                (x + r * math.cos(b), y + r * math.sin(b))], c1 if i % 2 else c2)
    p.disc(x, y, 4, (240, 200, 60))
    return p


def towel(c1, c2, w=54, h=100):
    p = Pic(w + 4, h + 6)
    p.box(3, 5, w + 3, h + 5, (0, 0, 0, 40), None)
    p.box(1, 1, w, h, c1)
    for y in range(10, h - 6, 18):
        p.d.rectangle([2, y, w - 1, y + 7], fill=c2)
    return p


def matkot():
    """The national sport: two bats, one ball."""
    p = Pic(104, 70)
    for x, y, a, c in ((26, 30, -24, (232, 190, 120)), (72, 32, 30, (222, 170, 100))):
        q = Pic(64, 64)
        q.box(29, 38, 35, 60, (150, 90, 50))
        q.disc(32, 24, 18, c)
        q.disc(32, 24, 14, c, (150, 100, 56, 255))
        im = q.im.rotate(a, Image.NEAREST)
        p.paste(im, x - 32, y - 28)
    p.disc(50, 10, 5, (60, 60, 66))
    p.dot(48, 8, (200, 200, 200))
    return p


def castle():
    p = Pic(96, 84)
    c = (226, 190, 124)
    p.oval(6, 20, 94, 82, (0, 0, 0, 40), None)
    p.oval(3, 12, 88, 76, shade(c, 0.86))
    for x, y, r in ((24, 34, 14), (66, 34, 14), (24, 60, 13), (66, 60, 13), (45, 44, 18)):
        p.disc(x, y, r, c).disc(x, y, r * 0.6, shade(c, 1.3))
        for i in range(6):
            a = i * math.pi / 3
            p.disc(x + r * 0.8 * math.cos(a), y + r * 0.8 * math.sin(a), 2, shade(c, 0.7), None)
    p.line([(45, 44), (45, 16)], BLACK, 3).line([(45, 44), (45, 17)], (150, 100, 56), 1)
    p.poly([(46, 15), (62, 20), (46, 26)], (224, 60, 49))
    return p


def ball(r=16):
    p = Pic(2 * r + 8, 2 * r + 8)
    p.disc(r + 5, r + 6, r, (0, 0, 0, 50), None)
    cols = [(224, 60, 49), (250, 248, 240), (47, 107, 224), (250, 248, 240), (242, 194, 0), (250, 248, 240)]
    for i, c in enumerate(cols):
        p.d.pieslice([2, 2, 2 + 2 * r, 2 + 2 * r], i * 60, i * 60 + 60, fill=c)
    p.d.ellipse([2, 2, 2 + 2 * r, 2 + 2 * r], outline=BLACK)
    p.disc(2 + r, 2 + r, 3, (250, 248, 240))
    return p


def starfish(c=(240, 130, 70)):
    p = Pic(34, 34)
    p.poly(star_points(16, 17, 15, 6, 5), c)
    for i in range(5):
        a = i * 2 * math.pi / 5 - math.pi / 2
        p.line([(16, 17), (16 + 9 * math.cos(a), 17 + 9 * math.sin(a))], shade(c, 1.5))
    return p


def shell(c=(250, 220, 206)):
    p = Pic(24, 22)
    p.poly([(11, 19), (2, 9), (5, 3), (11, 1), (17, 3), (20, 9)], c)
    for x in (5, 8, 11, 14, 17):
        p.line([(11, 18), (x, 4)], shade(c, 0.75))
    return p


def ring_float(c=(224, 60, 49)):
    p = Pic(56, 56)
    p.disc(27, 27, 25, (250, 248, 240))
    for i in range(4):
        p.d.pieslice([2, 2, 52, 52], i * 90 + 22, i * 90 + 67, fill=c)
    p.d.ellipse([2, 2, 52, 52], outline=BLACK)
    p.disc(27, 27, 12, (0, 0, 0, 0))
    return p


def cooler():
    p = Pic(50, 44)
    p.box(5, 8, 46, 40, (0, 0, 0, 46), None)
    p.box(2, 4, 42, 34, (60, 130, 200)).box(2, 4, 42, 13, (246, 246, 240))
    p.box(14, 1, 30, 5, (150, 150, 158))
    # half a watermelon beside it
    return p


def melon():
    p = Pic(52, 34)
    p.d.pieslice([2, -20, 48, 30], 0, 180, fill=(60, 140, 66), outline=BLACK)
    p.d.pieslice([6, -16, 44, 26], 0, 180, fill=(240, 246, 220))
    p.d.pieslice([9, -13, 41, 23], 0, 180, fill=(232, 70, 70))
    for x, y in ((17, 10), (24, 14), (31, 10), (25, 7)):
        p.oval(x - 1, y - 2, x + 1, y + 2, BLACK, None)
    return p


def cells(z, x0, y0, x1, y1):
    m = np.zeros((z.h, z.w), bool)
    m[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = True
    return m


def region(z, pts):
    """The cells inside a polygon."""
    yy, xx = np.mgrid[0:z.h, 0:z.w]
    inside = np.zeros((z.h, z.w), bool)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        if y0 != y1:
            inside ^= ((yy < y1) != (yy < y0)) & (xx < (x1 - x0) * (yy - y0) / (y1 - y0) + x0)
    return inside


def raised(m, h, up=True):
    """The mask and the wall that is seen over (or under) it, [h] pixels high."""
    out = m.copy()
    n = 1
    while n < h:
        k = min(n, h - n)
        out |= shift(out, 0, -k if up else k)
        n += k
    return out


class Desert(Scenery):
    """The canvas, with a few tools for rock and water. The big masks are
    worked on in windows (cells x0, y0, x1, y1), for speed."""

    def soft(self, m, r):
        """A cell mask blurred to a field 0..1 (its edge at 0.5)."""
        p = np.pad(m, 2, mode="edge")
        return blur(up(p), r)[2 * C:-2 * C, 2 * C:-2 * C]

    def win(self, x0, y0, x1, y1):
        return np.s_[max(0, int(y0 * C)):min(self.h, int(y1 * C)), max(0, int(x0 * C)):min(self.w, int(x1 * C))]

    def on(self, w):
        """A canvas that is a window of this one."""
        o = object.__new__(Desert)
        o.a = self.a[w]
        o.h, o.w = o.a.shape[:2]
        return o

    def save(self, colors=256):
        """As Scenery.save, with a palette that spares the small things: of
        the two colours that are told apart least (counted by how much there
        is of them) the rarer goes, until few enough are left. What is there
        in plenty keeps its exact colour, a towel stays orange."""
        v = np.asarray(self.image()).astype(np.uint32)
        key = (v[..., 0] << 16) | (v[..., 1] << 8) | v[..., 2]
        u, n = np.unique(key, return_counts=True)
        rgb = np.stack([u >> 16, (u >> 8) & 255, u & 255], 1).astype(np.float64)
        d = ((rgb[:, None] - rgb[None]) ** 2 * (2, 4, 3)).sum(2)
        w = n.astype(np.float64) ** 0.5
        cost = np.minimum(w[:, None], w[None]) * d
        np.fill_diagonal(cost, np.inf)
        left = np.ones(len(u), bool)
        for _ in range(len(u) - colors):
            i, j = np.unravel_index(np.argmin(cost), cost.shape)
            i, j = (i, j) if w[i] >= w[j] else (j, i)
            left[j] = False
            cost[j] = cost[:, j] = np.inf
            w[i] = (w[i] ** 2 + w[j] ** 2) ** 0.5
            row = np.where(left, np.minimum(w[i], w) * d[i], np.inf)
            row[i] = np.inf
            cost[i] = cost[:, i] = row
        keep = np.nonzero(left)[0]
        to = np.argmin(d[:, keep], axis=1).astype(np.uint8)
        im = Image.fromarray(to[np.searchsorted(u, key)])
        im.putpalette(rgb[keep].astype(np.uint8).tobytes())
        os.makedirs(ASSETS, exist_ok=True)
        for f in glob.glob(os.path.join(ASSETS, f"{self.z.name}_*.png")):
            os.remove(f)
        for i in range(self.z.w // SLICE):
            im.crop((i * SLICE * C, 0, (i + 1) * SLICE * C, self.h)).save(os.path.join(ASSETS, f"{self.z.name}_{i}.png"), optimize=True)
        return self.image()

    def plateau(self, m, colors, front, ink=INK):
        """Raised ground: the mask in the last colour, its layers around it,
        and at its lower edge the front, [front] pixels a layer."""
        n = len(colors) - 1
        for i, c in enumerate(colors[:-1]):
            k = n - i
            q = dilate(raised(m, front * k + 1, False), 3 * k)
            self.ring(q, 2 if i == 0 else 1, ink)
            self.fill(q, c)
        self.ring(m, 1, ink)
        self.fill(m, colors[-1])

    def cliffs(self, way, on, layers, ink=INK):
        """The walls of a hollow way cut into [on]: layers (height seen at
        the upper edge, width all around, colour), from the outside in."""
        for h, d, c in layers:
            q = dilate(raised(way, h), d) & on
            self.ring(q, 1, ink) if ink else None
            self.fill(q, c)

    def put(self, im, cx, cy):
        """A prop at a cell (fractions allowed); nothing else will be strewn there."""
        im = im.im if isinstance(im, Pic) else im
        self.cell(im, cx, cy)
        w, h = im.size[0] / C / 2, im.size[1] / C / 2
        self.take(int(cx + 0.5 - w), int(cy + 0.5 - h), int(cx + 0.5 + w), int(cy + 0.5 + h))

    def strew(self, make, n, where, gap=1, jitter=0.5, wide=0, tries=40):
        """[n] small props on free cells of a kind of ground ([wide]: that
        many cells more on both sides)."""
        ys, xs = np.nonzero(where & ~self.taken)
        for _ in range(n):
            for _ in range(tries):
                i = int(self.rng.integers(0, len(xs)))
                x, y = int(xs[i]), int(ys[i])
                if self.free(x - wide, y, x + wide, y, gap) and where[y, x - wide:x + wide + 1].all():
                    self.take(x - wide, y, x + wide, y)
                    self.cell(make(self.rng), x + (self.rng.random() - 0.5) * jitter, y + (self.rng.random() - 0.5) * jitter)
                    break


def merlons(s, x0, y0, x1, y1, side, c=STONE):
    """A wall to walk on (cells, both ends included): the king's red runner
    on its stones, and battlements on its far side."""
    X0, Y0, X1, Y1 = x0 * C, y0 * C, (x1 + 1) * C, (y1 + 1) * C
    e = 15                                                      # the battlements stand outside the cells
    X0, Y0, X1, Y1 = X0 - (e if side == "L" else 0), Y0 - (e if side == "U" else 0), X1 + (e if side == "R" else 0), Y1 + (e if side == "D" else 0)
    w, h = int(X1 - X0), int(Y1 - Y0)
    p = Pic(w + 14, h + 14)
    lie = side in "UD"
    p.box(8, 10, w + 12, h + 12, (0, 0, 0, 70), None)
    p.box(0, 0, w, h, shade(c, 1.12))
    for t in range(24, (w if lie else h), 24):                  # its paving
        p.line([(t, 0), (t, h)] if lie else [(0, t), (w, t)], shade(c, 0.9))
    p.line([(0, 0), (w, 0), (w, h), (0, h), (0, 0)], BLACK)
    a = {"R": 8, "L": e + 8, "D": 8, "U": e + 8}[side]
    red, gold = (176, 44, 52), (232, 190, 84)
    b = (0, a, w, a + 31) if lie else (a, 0, a + 31, h)
    p.box(*b, red)
    for k in (4, 27):
        p.line([(0, a + k), (w, a + k)] if lie else [(a + k, 0), (a + k, h)], gold, 2)
    n = max(3, int((w if lie else h) / 22) | 1)
    for i in range(n):
        a, b = i * (w if lie else h) / n, (i + 1) * (w if lie else h) / n
        k = shade(c, 1.5) if i % 2 == 0 else shade(c, 0.80)
        if side == "R":
            p.box(w - e, a, w, b, k)
        elif side == "L":
            p.box(0, a, e, b, k)
        elif side == "D":
            p.box(a, h - e, b, h, k)
        else:
            p.box(a, 0, b, e, k)
    s.paste(p, X0 + p.im.size[0] / 2, Y0 + p.im.size[1] / 2)
    s.take(int(x0) - 1, int(y0) - 1, int(x1) + 1, int(y1) + 1)


def rampart(s, x0, y0, x1, y1, side, c=STONE):
    """The plain outer wall."""
    X0, Y0, X1, Y1 = x0 * C, y0 * C, (x1 + 1) * C, (y1 + 1) * C
    w, h = int(X1 - X0), int(Y1 - Y0)
    p = Pic(w + 12, h + 14)
    lie = side in "UD"
    p.box(8, 12, w + 11, h + 13, (0, 0, 0, 60), None)
    p.box(0, 0, w, h, c)
    for t in range(24, (w if lie else h), 24):
        p.line([(t, 0), (t, h)] if lie else [(0, t), (w, t)], shade(c, 0.88))
    p.line([(0, h // 2), (w, h // 2)] if lie else [(w // 2, 0), (w // 2, h)], shade(c, 0.88))
    p.line([(0, 0), (w, 0), (w, h), (0, h), (0, 0)], BLACK)
    n = int((w if lie else h) / 22) | 1
    for i in range(0, n, 2):
        a, b = i * (w if lie else h) / n, (i + 1) * (w if lie else h) / n
        r = {"U": (a, 0, b, 11), "D": (a, h - 11, b, h), "L": (0, a, 11, b), "R": (w - 11, a, w, b)}[side]
        p.box(*r, shade(c, 1.5))
    s.paste(p, X0 + p.im.size[0] / 2, Y0 + p.im.size[1] / 2)
    s.take(int(x0), int(y0), int(x1), int(y1))


def river(s, pts, width, m, step=None):
    """Water at the bottom of a gorge (inside mask m); below [step] (cells)
    it lies deeper."""
    from PIL import ImageDraw
    line = [(x * C, y * C) for x, y in spline(pts, 0.05)]
    im = Image.new("L", (s.w, s.h), 0)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(6)
    side = [rng.uniform(0.8, 1.15) for _ in range(len(line) // 12 + 2)]
    for w, c in ((width + 8, (40, 28, 36)), (width, (46, 98, 134)), (width - 16, (60, 122, 162))):
        im.paste(0, (0, 0, s.w, s.h))
        for i in range(0, len(line), 3):
            x, y = line[i]
            j = i / 12
            k = side[int(j)] + (side[int(j) + 1] - side[int(j)]) * (j % 1)
            r = max(3, w * k / 2)
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        s.fill((np.asarray(im) > 0) & m, c)
    # small waves
    im.paste(0, (0, 0, s.w, s.h))
    for i in range(6, len(line) - 6, 9):
        x, y = line[i]
        o = rng.uniform(-0.28, 0.28) * width
        d.arc([x + o - 6, y - 3, x + o + 6, y + 5], 200, 340, fill=255, width=2)
    s.fill((np.asarray(im) > 0) & m, (150, 200, 222))


def paint():
    z = zone_desert.build()
    s = Desert(z, SAND)
    g = z.g
    floor = g == FLOOR
    gap = g == GAP
    xx, yy = s.grid()
    n40 = noise((s.h, s.w), 40, 3) - 0.5
    n150 = noise((s.h, s.w), 170, 5)
    rng = np.random.default_rng(31)

    fort = cells(z, 47, 6, 60, 14) | cells(z, 51, 12, 55, 21) | cells(z, 46, 20, 74, 33)
    pier = cells(z, 115, 14, 119, 17)

    # ------------------------------------------------------- lie of the land
    s.tint(n150 - 0.5 * np.clip(1 - xx / C / 3.5, 0, 1) > 0.63, (230, 200, 136), 1)        # (plain where the gardens end)

    red = region(z, [(9.5, -9), (8, 3), (9.6, 8), (7.4, 13), (8.6, 17), (5, 18.6), (5, 24.4), (4.2, 28), (5, 32.6), (9, 34.6),
                     (12, 45), (24, 45), (25.4, 32), (24.4, 27), (25.4, 22), (31.6, 21.6), (33, 17.6), (38, 16), (39.4, 11),
                     (37.8, 5), (39.6, -9)])
    red = (s.soft(red, 34) + 0.30 * n40 + 0.22 * (n150 - 0.5)) > 0.5
    w = s.win(0, 0, 44, 36)
    s.on(w).plateau(red[w], [(150, 84, 56), (178, 108, 68), (200, 132, 84), ROCK], 9)
    s.tint(red & (n150 > 0.57), (204, 139, 89), 1)
    s.tint(red & (n150 < 0.40), (223, 163, 111), 1)

    # the rock the fortress stands on
    base = region(z, [(47.6, 3), (60, 2.6), (77, 2.4), (77, 34.2), (60, 34.8), (45.4, 34.2), (45, 26), (45.6, 20), (45.4, 13), (46.6, 11), (46.6, 8)])
    base = (s.soft(base, 20) + 0.20 * n40) > 0.5
    w = s.win(42, 0, 80, 36)
    s.on(w).plateau(base[w], [(150, 118, 84), (172, 138, 98), (190, 156, 112), (212, 180, 132)], 9)

    # the mountain
    mount = region(z, [(77, -9), (77, 16), (81.4, 17.4), (84.6, 18.4), (88.4, 18.2), (92, 16.4), (97, 17.2), (102.6, 16), (103.4, 9), (103.6, 7.6),
                       (103.6, 1), (103, -9)])
    mount = (s.soft(mount, 26) + 0.26 * n40 + 0.16 * (n150 - 0.5)) > 0.5
    w = s.win(74, 0, 108, 22)
    s.on(w).plateau(mount[w], [(112, 88, 74), (134, 108, 88), (156, 130, 106), MOUNT], 12)
    s.tint(mount & (n150 > 0.56), (165, 139, 112), 1)

    # the beach: wet sand, foam, shallow water, the sea
    shore = 115.6 + 0.55 * np.sin(yy / C * 0.8) + 0.35 * np.sin(yy / C * 1.9 + 1) + 1.0 * n40
    x = xx / C
    for off, c in ((-1.5, (222, 191, 129)), (-0.85, WET), (0, (244, 250, 250)), (0.16, (126, 200, 216)), (1.05, (88, 172, 212)), (2.0, SEA)):
        s.fill((x > shore + off) & (x > 109), c)
    s.fill(x > 118.9, SEA)

    # Qumran
    marl = region(z, [(104, -9), (103.4, 1), (103.5, 8), (101.4, 12), (100.6, 18), (101, 24), (102.6, 28), (105.4, 31.2), (108.6, 31.6), (111.2, 30.2), (113.2, 28.9),
                      (113.2, 27.6), (111, 25), (110.6, 22.6), (110.7, 13.4), (112.2, 11), (112.6, 7), (112.3, 3), (111.3, 0), (111.1, -9)])
    marl = (s.soft(marl, 24) + 0.26 * n40 + 0.16 * (n150 - 0.5)) > 0.5
    w = s.win(98, 0, 116, 36)
    s.on(w).plateau(marl[w], [(166, 126, 82), (188, 148, 98), (206, 170, 118), MARL], 10)
    s.tint(marl & (n150 > 0.56), (214, 180, 126), 1)

    # ----------------------------------------------------------- the way
    way = (s.soft(floor, 17) + 0.16 * n40) > 0.5
    way = np.where(up(fort | pier), s.soft(floor, 8) > 0.5, way)
    inner = region(z, [(79.6, -9), (79.6, 12.6), (83, 13.6), (89, 13.6), (92, 14.0), (98.6, 14.0), (100.9, 13), (101, 7), (103.6, 6.6), (103.6, 1.6), (103.2, -9)])
    inner = (s.soft(inner, 14) + 0.30 * n40) > 0.5
    open_ = ~inner

    # the walls of the hollow ways, each in its own window
    q = s.win(0, 0, 46, 36)
    s.on(q).cliffs(way[q], red[q], [(46, 16, (228, 170, 116)), (34, 12, (202, 134, 84)), (22, 9, (174, 102, 64)), (10, 6, (134, 74, 52))])
    q = s.win(74, 0, 108, 22)
    s.on(q).cliffs(way[q], (mount & open_)[q], [(44, 14, (190, 164, 134)), (32, 11, (158, 130, 106)), (20, 8, (132, 104, 86)), (10, 5, (104, 78, 68))])
    q = s.win(98, 0, 118, 36)
    s.on(q).cliffs(way[q], (marl & open_)[q], [(52, 16, (236, 208, 158)), (40, 13, (210, 172, 118)), (26, 9, (184, 142, 92)), (12, 6, (150, 110, 70))])
    rest = ~(red | mount | marl | base) & (x < shore - 1.2)
    rest &= (x > 1.8) | (yy / C > 20 - 0.32 * x)                            # the bank begins flat at the seam
    s.cliffs(way, rest, [(17, 9, (216, 180, 120)), (8, 5, (190, 148, 94))], None)

    # the cave: the mountain cut open
    q = s.win(76, 0, 108, 18)
    o, m = s.on(q), inner[q]
    o.ring(m, 3)
    o.fill(m, DARK)
    o.tint(m & (n150[q] > 0.55), (52, 45, 58), 1)
    o.cliffs(way[q], m, [(26, 11, (92, 80, 98)), (15, 7, (76, 66, 84)), (6, 4, (44, 38, 52))], (30, 26, 36))

    # ------------------------------------------------------------ chasms
    chasm = ((s.soft(gap, 13) + 0.16 * n40) > 0.5) & ~way & (x < 100)
    pool = chasm & up(cells(z, 30, 25, 38, 31))
    chasm &= ~pool
    for q in (s.win(18, 0, 40, 20), s.win(70, 0, 82, 36)):
        o, m = s.on(q), chasm[q]
        o.ring(m, 3)
        o.fill(m, (150, 96, 64))
        for k, dy, c in ((8, 10, (118, 74, 56)), (16, 22, (88, 56, 52)), (26, 34, (60, 42, 48))):
            e = ~dilate(~m, k)
            o.fill(e & shift(e, 0, dy) & m, c)

    # ----------------------------------------------------- the way's surface
    s.ring(way, 3)
    s.fill(way, TRACK)
    s.tint(way & (n150 > 0.57), (247, 234, 204), 1)
    s.rim(way, 7, (230, 210, 170), 1)
    inside = way & inner
    s.fill(inside, CAVE)
    s.tint(inside & (n150 > 0.57), (112, 100, 124), 1)
    s.rim(inside, 7, (98, 86, 110), 1)
    # daylight falls in at both ends
    for cx, cy, rx, ry, dx, dy in ((86.5, 13.9, 2.6, 0.9, 0.0, 0.62), (103.9, 4.5, 0.9, 2.6, 0.62, 0.0)):
        for i in range(3, -1, -1):
            e = ((x - cx) / (rx + i * dx)) ** 2 + ((yy / C - cy) / (ry + i * dy)) ** 2 < 1
            k = (4 - i) / 4.5
            s.fill(inside & e, tuple(a * (1 - k) + b * k for a, b in zip(CAVE, TRACK)))
    s.drop(~way, way, 0, 9, 0.16)
    trodden(s, way & open_ & ~up(fort | pier))

    fortress(s, floor & fort, way, base & ~chasm, chasm, rng)
    gorge(s, chasm)
    canyon(s, rng)
    oasis(s, pool, rng)
    caves(s, way, inner, rng)
    qumran(s, rng)
    beach(s, way, pier, rng)

    # ------------------------------------------------------- strewn about
    cell = lambda m: m[C // 2::C, C // 2::C]
    # not across the layers of the walls: no cracks beside the way, no stones above it
    f = np.pad(floor, 1)
    beside = sum(f[1 + a:1 + a + z.h, 1 + b:1 + b + z.w].astype(int) for a in (-1, 0, 1) for b in (-1, 0, 1)) > 0
    above = f[2:, 1:-1] | f[2:, :-2] | f[2:, 2:]
    whole = lambda m: m.reshape(m.shape[0] // C, C, m.shape[1] // C, C).all(axis=(1, 3))
    high = red | base | mount | marl
    sand = whole(~(high | raised(high, 42, False))) & cell(x < 113) & (g == SOLID)      # (nor on their fronts)
    s.strew(lambda r: ripples(r, int(r.integers(2, 5)), int(r.integers(60, 100))), 26, sand, 1, wide=1)
    s.strew(lambda r: tuft(r), 34, sand, 1)
    s.strew(lambda r: rock(r, int(r.integers(16, 30)), int(r.integers(14, 24)), (206, 170, 118)), 18, sand, 1)
    rocks = whole(red) & (g == SOLID)
    s.strew(lambda r: crack(r), 14, rocks & ~beside, 1, 0.2, wide=1)
    s.strew(lambda r: rock(r, int(r.integers(18, 36)), int(r.integers(16, 28))), 20, rocks & ~above, 1)
    s.strew(lambda r: tuft(r, (150, 122, 56)), 14, rocks, 1)
    white = whole(marl) & (g == SOLID)
    s.strew(lambda r: crack(r, c=(168, 128, 82)), 6, white & ~beside, 0, 0.2, wide=1)
    s.strew(lambda r: rock(r, int(r.integers(16, 30)), int(r.integers(14, 24)), (214, 180, 128)), 10, white & ~above, 1)
    hill = whole(mount & ~inner) & (g == SOLID)
    s.strew(lambda r: crack(r, c=(124, 98, 80)), 5, hill & ~beside, 1, 0.2, wide=1)
    s.strew(lambda r: rock(r, int(r.integers(18, 34)), int(r.integers(16, 26)), (164, 138, 112)), 7, hill & ~above, 1)
    return s


def trodden(s, m):
    """What makes a track of it: pebbles, and the prints of many sandals."""
    rng = np.random.default_rng(12)
    ys, xs = np.nonzero(m[::4, ::4])
    for i in rng.integers(0, len(xs), 900):
        x, y = int(xs[i]) * 4, int(ys[i]) * 4
        if y > 12 and x > 12 and y < s.h - 12 and x < s.w - 12 and m[y - 10:y + 11, x - 10:x + 11].all():
            r = int(rng.integers(1, 4))
            if r == 3:
                s.a[y - 1:y + 3, x - 2:x + 4] = (206, 184, 146)
                s.a[y - 1:y + 1, x - 2:x + 2] = (255, 250, 232)
            else:
                s.a[y:y + r, x:x + r + 1] = (222, 202, 162)
    # prints along the way the bot walks
    z = s.z
    pts = [tuple(float(v) for v in t.split()[1:3]) for t in z.things if t.startswith("way ")]
    print_ = Pic(9, 15)
    print_.d.ellipse([1, 0, 7, 8], fill=(236, 216, 178))
    print_.d.ellipse([2, 9, 6, 14], fill=(236, 216, 178))
    for a, b in zip(pts, pts[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        if d < 1 or d > 22:
            continue
        ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
        im = art.turned(print_, math.degrees(math.atan2(uy, ux)) + 90)
        for i in range(int(d / 0.62)):
            k = 1 if i % 2 else -1
            x, y = (a[0] + 0.5 + ux * i * 0.62 - uy * 0.17 * k) * C, (a[1] + 0.5 + uy * i * 0.62 + ux * 0.17 * k) * C
            X, Y = int(x), int(y)
            if 12 < X < s.w - 12 and 12 < Y < s.h - 12 and m[Y - 10:Y + 11, X - 10:X + 11].all():
                s.paste(im, x, y)


def canyon(s, rng):
    # in from the gardens
    s.put(sign_camels(), 2.6, 17.7)
    s.put(sign_snake(), 2.4, 25.4)
    s.put(dune(190, 104), 2.6, 5.2)
    s.put(dune(120, 64, True), 6.2, 9.6)
    s.put(dune(150, 84), 2.0, 12.2)
    s.put(dune(140, 76, True), 1.8, 32.4)
    s.put(cairn(), 6.8, 18.6)
    # the red rock
    s.put(acacia(rng), 31.0, 2.4)
    s.put(rock(rng, 92, 74), 12.2, 1.6)
    s.put(rock(rng, 46, 38), 13.6, 2.2)
    s.put(sabra(rng), 10.0, 15.4)
    s.put(sabra(rng), 24.2, 12.2)
    s.put(rock(rng, 84, 70), 15.6, 21.4)
    s.put(rock(rng, 40, 32), 16.9, 22.4)
    s.put(bush(rng, (150, 142, 78)), 14.4, 23.2)
    s.put(rock(rng, 60, 50), 18.1, 9.8)
    s.put(bush(rng, (142, 146, 80)), 19.2, 11.8)
    s.put(sabra(rng), 24.0, 27.2)
    s.put(rock(rng, 66, 52), 24.4, 20.6)
    s.put(ribs(), 23.6, 31.4)
    s.put(skull(), 24.1, 33.6)
    s.put(rock(rng, 74, 60), 8.6, 33.4)
    s.put(bush(rng, (150, 142, 78)), 10.6, 34.2)
    s.put(sabra(rng), 6.7, 24.6)
    s.put(rock(rng, 78, 64), 37.6, 13.6)
    s.put(bush(rng, (142, 146, 80)), 38.0, 9.4)
    s.put(rock(rng, 58, 48), 31.6, 18.2)
    s.put(tuft(rng, (150, 122, 56)), 15.0, 29.0)


def reeds(rng, c=(96, 152, 70)):
    p = Pic(34, 38)
    for i in range(7):
        x = 6 + i * 3.6
        h = rng.uniform(16, 31)
        p.line(art.curve((x, 36), (x + (i - 3) * 0.6, 36 - h * 0.6), (x + (i - 3) * 2.0, 36 - h), 6), shade(c, [0.75, 1.0, 1.25][i % 3]), 3)
    for x, y in ((12, 9), (22, 12)):
        p.line([(x, y + 8), (x, 34)], shade(c, 0.7), 2)
        p.oval(x - 2, y - 4, x + 2, y + 7, (132, 84, 48))
    return p


def lily(c=(250, 200, 220)):
    p = Pic(30, 24)
    p.oval(2, 6, 27, 22, (92, 166, 88))
    p.poly([(14, 14), (27, 9), (27, 17)], (62, 152, 190), None)
    if c:
        p.poly(star_points(12, 11, 8, 4, 6), c)
        p.disc(12, 11, 2, (250, 214, 60), None)
    return p


def oasis(s, pool, rng):
    # water with a green bank all around
    s.fill(pool, (128, 172, 78))
    s.rim(pool, 6, (98, 142, 62))
    s.rim(pool, 3, (0, 0, 0))
    q = ~dilate(~pool, 13)
    s.ring(q, 2)
    s.fill(q, (62, 152, 190))
    e = ~dilate(~pool, 22)
    s.fill(e & shift(e, 0, 7), (88, 180, 210))
    for x, y in ((32.2, 28.8), (34.9, 26.9), (34.9, 28.6), (32.3, 27.0)):
        s.cell(reeds(rng), x, y)
    s.cell(lily(), 33.2, 28.4)
    s.cell(lily(None), 33.8, 28.8)
    # the Bedouins
    s.put(tent(206, 118), 37.4, 19.6)
    s.put(rug(112, 58), 36.6, 22.3)
    s.put(tray(), 36.6, 22.3)
    for x, y, c in ((35.2, 21.9, (60, 110, 170)), (38.0, 22.0, (70, 140, 90)), (38.0, 22.9, (226, 150, 50))):
        s.put(cushion(c), x, y)
    s.put(jar_tall(rng), 40.0, 21.6)
    s.put(jar_tall(rng, lid=False), 39.5, 22.0)
    s.put(bush(rng), 27.0, 33.2)


def fortress(s, floor, way, base, chasm, rng):
    w = s.win(44, 2, 82, 36)
    o = s.on(w)
    fw = (up(floor) & way)[w]
    ground, all_way = base[w], way[w]
    # the ground up there: beaten earth
    q = ground & ~all_way
    n = noise(fw.shape, 120, 8)
    o.tint(q & (n > 0.58), (204, 171, 122), 1)
    # its outer wall
    rampart(s, 48, 2.9, 73.6, 2.9, "U")
    wall = dilate(fw, 30) & ~all_way & ground
    o.drop(wall, q, 8, 12, 0.22)
    o.ring(wall & ground, 3)
    o.fill(wall, s.bricks(STONE, 32, 16, 0.82)[w])
    o.rim(wall, 4, shade(STONE, 1.5), 0.8)
    o.ring(fw, 3)
    o.fill(fw, s.bricks(FLAG, 64, 48, 0.9, 0.03)[w])
    o.drop(wall, fw, 0, 11, 0.20)
    o.drop(wall, fw, 7, 0, 0.12)
    # worn flags
    for x, y in ((49.2, 8.0), (56.4, 11.6), (48.6, 27.6), (60.3, 29.4), (59.0, 22.2), (70.4, 23.0), (70.2, 30.2), (53.0, 16.2)):
        s.cell(crack(rng, 56, 40, (206, 192, 164)), x, y)
    # the walls Saul runs along
    merlons(s, 59, 7, 59, 13, "R")
    merlons(s, 47, 32, 62, 32, "D")
    merlons(s, 80, 21, 80, 27, "R")
    for x, y in ((47.0, 5.9), (59.2, 5.9), (59.2, 14.1), (47.0, 14.1), (46.1, 32.3), (63.1, 32.3), (80.1, 20.0), (47.4, 2.9), (74.0, 2.9)):
        s.put(tower_square(56), x, y)
    s.put(tower_square(44), 80.1, 28.0)
    # stores, beds, baths
    s.put(store(rng), 64.5, 7.0)
    s.put(barracks(rng), 64.5, 13.1)
    s.put(mosaic(), 70.4, 6.4)
    s.put(cistern(), 70.4, 11.6)
    # the exercise yard: he practises on this one
    s.put(dummy(), 57.6, 17.0)
    for x, y, a in ((56.4, 18.4, 30), (58.9, 16.2, -40), (59.4, 18.2, 12), (57.0, 15.6, -16), (58.2, 18.8, -28)):
        s.put(spear_in(a), x, y)
    s.put(rack(), 62.4, 16.9)
    for i, c in enumerate(((60, 100, 170), (170, 50, 50), (80, 140, 80))):
        s.put(shield(c), 61.4 + i * 0.95, 18.5)
    s.put(catapult(), 66.8, 17.6)
    s.put(balls(), 68.7, 18.7)
    s.put(balls(), 69.8, 17.9)
    s.put(well(), 65.0, 27.9)
    for i, (x, y) in enumerate(((64.4, 30.8), (65.2, 30.6), (66.0, 30.9), (64.8, 31.6), (65.7, 31.7))):
        s.put(jar_tall(rng, [(204, 128, 78), (190, 150, 100)][i % 2]), x, y)
    s.put(no_harps(), 44.95, 15.3)
    s.put(signpost(), 43.4, 4.8)
    # the rope: from the wall, over the target's window, around to the drawbridge
    p = Pic(46, 62)
    p.box(0, 0, 44, 60, (150, 100, 58)).box(5, 6, 39, 54, (92, 66, 50))
    p.disc(22, 30, 17, (224, 60, 49)).disc(22, 30, 12, (250, 248, 240)).disc(22, 30, 7, (224, 60, 49)).disc(22, 30, 2, (250, 220, 80), None)
    s.put(p, 67.02, 26.0)
    x0, x1, y0, y1 = 67.5, 74.5, 25.2, 32.32
    line = [(x0, y0), (x0, y1), (x1, y1), (x1, 31.8)]
    rope_line(s, line)
    for x, y in ((x0, y0), (x0, y1), (x1, y1)):
        s.paste(pulley(), x * C, y * C)
    s.put(tower_square(38), 74.05, 28.0)
    s.take(67, 24, 67, 33)


def rope_line(s, pts):
    """A rope as thick as the one that can be cut (sprites.rope)."""
    rope = (201, 166, 107)
    for w, c in ((10, BLACK), (8, rope)):
        for (a, b), (c0, d) in zip(pts, pts[1:]):
            X0, X1 = sorted((a, c0))
            Y0, Y1 = sorted((b, d))
            s.a[int(Y0 * C - w / 2):int(Y1 * C + w / 2), int(X0 * C - w / 2):int(X1 * C + w / 2)] = c[:3]
    for (a, b), (c0, d) in zip(pts, pts[1:]):
        n = int((abs(a - c0) + abs(b - d)) * C / 7)
        for i in range(1, n):
            x, y = (a + (c0 - a) * i / n) * C, (b + (d - b) * i / n) * C
            for k in range(-3, 3):
                X, Y = (int(x + k), int(y - k)) if b == d else (int(x + k), int(y + k))
                s.a[Y:Y + 1, X:X + 1] = (142, 112, 66)


def pulley():
    p = Pic(34, 34)
    p.disc(16, 16, 14, (132, 88, 52)).disc(16, 16, 9, (178, 126, 78)).disc(16, 16, 3, (110, 110, 118))
    return p


def no_harps():
    """The house rules."""
    p = Pic(60, 86)
    p.oval(14, 74, 50, 84, (0, 0, 0, 50), None)
    p.box(27, 50, 32, 80, (132, 88, 52))
    p.disc(29, 29, 27, (214, 48, 44)).disc(29, 29, 21, (250, 248, 240), None)
    h = base.originals()["harp0"]
    p.paste(h.resize((40, 40), Image.NEAREST), 9, 9)
    p.line([(13, 14), (45, 45)], (214, 48, 44), 6)
    return p


STEP = (19.1, 72)           # where the stream falls over a step in the gorge: row, height in pixels


def gorge(s, chasm):
    # a stream down there; it falls over a step
    xx, yy = s.grid()
    lip = STEP[0] * C + 3 * np.sin(xx / 17) + 2 * np.sin(xx / 7 + 1)
    foot = lip + STEP[1] + 3 * np.sin(xx / 11 + 2)
    w = s.win(72, 0, 84, 36)
    o, m, y, a, b = s.on(w), chasm[w], yy[w], lip[w], foot[w]
    deep = (o.a[:, :, 0] == 60) & (o.a[:, :, 1] == 42) & m
    o.fill(deep & (y < a), (88, 62, 58))                                    # the upper floor
    n = 4
    for k, c in enumerate(((82, 56, 54), (74, 50, 50), (66, 45, 48), (58, 39, 45))):
        o.fill(m & (y >= a + (b - a) * k / n + (3 * np.sin(xx[w] / 9 + k * 2) if k else 0)) & (y < b), c)
    o.fill(m & (y >= a) & (y < a + 6), (128, 88, 70))                       # light on its edge
    o.fill(m & (y >= b) & (y < b + 16), (44, 30, 38))
    for e in (a, b):
        o.fill(m & (np.abs(y - e) < 1.6), BLACK[:3])
    pts = [(78.2, -1), (77.6, 5), (76.6, 9), (76.8, 14), (77.6, 18), (77.4, 24), (77.8, 30), (77.4, 37)]
    river(s, pts, 34, chasm & (yy < lip))
    x, y = 77.53 * C, STEP[0] * C + STEP[1] + 10
    s.fill(chasm & (yy > foot) & (((xx - x) / 44) ** 2 + ((yy - y) / 24) ** 2 < 1), (40, 28, 36))
    s.fill(chasm & (yy > foot) & (((xx - x) / 39) ** 2 + ((yy - y) / 20) ** 2 < 1), (46, 98, 134))
    river(s, pts, 34, chasm & (yy > foot + 6))
    s.take(74, 0, 80, 35)


def crystal(rng, c):
    """Glittering stones in the dark."""
    p = Pic(54, 50)
    for x, w, h, k in ((14, 13, 24, 0.8), (38, 13, 27, 0.9), (26, 16, 40, 1.05), (20, 9, 16, 1.2), (34, 9, 14, 1.25)):
        y = 46
        p.poly([(x - w / 2, y), (x - w / 2, y - h * 0.66), (x, y - h), (x + w / 2, y - h * 0.66), (x + w / 2, y)], shade(c, k))
        p.poly([(x - w / 2 + 1, y - 1), (x - w / 2 + 1, y - h * 0.66), (x - 1, y - h + 3), (x - 1, y - 1)], shade(c, k * 1.35), None)
    return p


def mushrooms(rng, c=(90, 220, 200)):
    p = Pic(50, 42)
    for x, y, r in ((14, 24, 10), (34, 19, 13), (26, 32, 7)):
        p.box(x - 2, y, x + 3, y + 11, (226, 220, 200))
        p.d.pieslice([x - r, y - r, x + r, y + r], 180, 360, fill=c, outline=BLACK)
        p.line([(x - r, y), (x + r, y)], BLACK)
        for a, b in ((-0.5, -0.35), (0.1, -0.62), (0.5, -0.3)):
            p.disc(x + a * r, y + b * r, 1.6, (240, 255, 240), None)
    return p


def painting(kind):
    """What people before him drew on the rock."""
    p = Pic(96, 60)
    o = (196, 116, 74)
    if kind == 0:                       # hunters and an ibex
        p.poly([(14, 34), (42, 32), (44, 42), (16, 43)], o, None)
        for x in (17, 22, 37, 42):
            p.line([(x, 40), (x - 2, 54)], o, 3)
        p.line([(43, 34), (52, 25), (58, 28)], o, 5)
        p.line(art.curve((52, 25), (48, 2), (28, 12), 9), o, 3)
        for x in (74, 88):
            p.disc(x, 22, 3, o, None)
            p.line([(x, 24), (x, 38), (x - 5, 52)], o, 3).line([(x, 38), (x + 5, 52)], o, 3).line([(x - 9, 30), (x + 6, 27)], o, 2)
            p.line([(x - 10, 18), (x - 10, 44)], o, 2)
    elif kind == 1:                     # hands
        for x, y in ((22, 34), (52, 28), (78, 36)):
            p.disc(x, y, 8, o, None)
            for i in range(5):
                a = -2.5 + i * 0.47
                p.line([(x, y), (x + 17 * math.cos(a), y + 17 * math.sin(a))], o, 4)
    else:                               # one with a harp, and all the others dancing
        for i, x in enumerate((12, 34, 56, 80)):
            k = 1 if i % 2 else -1
            p.disc(x, 16, 4, o, None)
            p.line([(x, 18), (x, 34), (x - 7, 50)], o, 3).line([(x, 34), (x + 7, 48 - 5 * (i % 2))], o, 3)
            p.line([(x - 10, 18 + 6 * k), (x, 26), (x + 10, 18 - 6 * k)], o, 3)
        p.line([(86, 14), (86, 36), (95, 18), (86, 14)], o, 2)
    return p


def caves(s, way, inner, rng):
    blue, pink, green = (110, 160, 240), (226, 120, 200), (110, 220, 170)
    for x, y, c in ((85.5, 3.2, blue), (79.95, 7.6, pink), (88.8, 11.6, green), (101.6, 6.6, blue), (91.2, 13.05, pink), (98.2, -0.1, pink),
                    (83.4, -0.1, green), (81.2, 13.0, blue)):
        s.put(crystal(rng, c), x, y)
    for x, y in ((88.9, 3.3), (85.5, 8.3), (97.4, 13.1), (100.6, 1.0), (91.6, -0.1), (79.95, 3.0)):
        s.put(mushrooms(rng), x, y)
    s.put(painting(0), 87.2, 3.3)
    s.put(painting(1), 87.3, 8.3)
    s.put(painting(2), 94.6, 0.0 - 0.1)
    s.take(80, 0, 103, 13)


def qumran(s, rng):
    for x, y in ((102.0, 24.4), (108.9, 15.3), (111.7, 3.0), (104.4, 29.2)):
        s.put(hole(), x, y)
    s.put(psalm(), 109.0, 19.0)
    s.put(jar_tall(rng, scroll=True), 109.9, 15.8)
    s.put(jar_tall(rng), 108.7, 20.8)
    s.put(jar_tall(rng, lid=False), 109.5, 21.0)
    s.put(jar_lying(), 109.4, 1.0)
    s.put(jar_tall(rng, scroll=True), 107.6, 0.6)
    s.put(jar_tall(rng), 106.8, 0.9)
    s.put(jar_lying(), 106.6, 30.3)
    s.put(jar_tall(rng, scroll=True), 108.6, 30.6)
    long_snake(s, [(93.0, 21.0), (96.0, 20.0), (98.6, 21.6), (98.0, 24.6), (94.6, 26.0), (92.6, 28.6), (94.4, 31.8), (98.0, 31.8), (100.4, 33.0), (102.4, 35.4)])
    s.take(90, 19, 100, 27)
    s.take(91, 27, 102, 35)


def hole():
    """The mouth of a cave in the cliff."""
    p = Pic(66, 50)
    p.poly([(5, 42), (4, 24), (14, 9), (30, 3), (48, 7), (60, 22), (61, 42), (44, 47), (20, 47)], (164, 124, 80))
    p.poly([(12, 40), (12, 26), (20, 14), (32, 10), (46, 13), (54, 25), (54, 40), (42, 43), (22, 43)], (52, 40, 42))
    p.poly([(5, 42), (20, 47), (44, 47), (61, 42), (54, 40), (42, 43), (22, 43), (12, 40)], (236, 208, 158))
    return p


def beach(s, way, pier, rng):
    w = s.win(110, 12, 120, 20)
    o = s.on(w)
    yy, xx = np.mgrid[0:o.h, 0:o.w]
    deck = way[w] & (xx > 4.6 * C) & (yy >= 2 * C) & (yy < 6 * C)
    wood = np.empty((o.h, o.w, 3), np.float32)
    board = xx // 24
    k = np.random.default_rng(5).random(o.w // 24 + 2)[board]
    wood[:] = np.array((196, 148, 92), np.float32) * (0.92 + 0.16 * k)[..., None]
    wood[xx % 24 == 0] = (120, 82, 50)
    o.drop(deck, ~way[w], 6, 14, 0.25)
    o.ring(deck, 3)
    o.fill(deck, wood)
    for y0 in (14, 17):                     # its beams, with nails
        y = int((y0 - 12) * C) + (5 if y0 == 14 else C - 12)
        q = deck & (yy >= y) & (yy < y + 7)
        o.tint(q, (150, 104, 62), 0.7)
    for x in range(int(4.6 * C) + 10, o.w, 24):
        for y in (int(2 * C) + 17, int(6 * C) - 20):
            o.a[y:y + 2, x:x + 2] = (90, 60, 40)

    s.put(umbrella(), 114.1, 2.5)
    s.put(towel((60, 150, 200), (250, 250, 240)), 113.62, 5.7)
    s.put(castle(), 114.0, 9.4)
    s.put(shell(), 114.6, 11.3)
    s.put(starfish(), 113.5, 11.7)
    s.put(umbrella((47, 107, 224)), 113.4, 31.8)
    s.put(towel((240, 150, 60), (250, 250, 240), 50, 92), 111.9, 34.4)
    s.put(matkot(), 114.0, 34.4)
    s.put(cooler(), 114.9, 32.6)
    s.put(melon(), 114.3, 30.4)
    s.put(ball(), 114.6, 29.4)


if __name__ == "__main__":
    paint().save()
