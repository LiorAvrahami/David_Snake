"""Sprites only the gardens use (moving things), and the ways of drawing
plants that their painter shares with them."""
import math

import numpy as np
from PIL import Image, ImageDraw

from sprites import BLACK, Pic, shade, star_points

HEDGE = (86, 156, 70)
WOOD = (166, 110, 60)
STONE = (208, 198, 174)
GOLD = (246, 208, 62)
RED = (222, 62, 66)
PINK = (246, 140, 168)
WHITE = (252, 250, 244)
SKIN = (222, 184, 135)

_tile = None


def leaf_tile(n=240, seed=11):
    """Little arcs of leaves that go on over the edges: 1 light, 2 dark."""
    global _tile
    if _tile is None:
        im = Image.new("L", (n, n), 0)
        d = ImageDraw.Draw(im)
        rng = np.random.default_rng(seed)
        for j in range(0, n - 8, 9):
            for i in range(0, n - 8, 9):
                if rng.random() < 0.42:
                    continue
                x, y = i + rng.integers(0, 6), j + rng.integers(0, 6)
                v = 1 if rng.random() < 0.6 else 2
                for a in (-n, 0, n):
                    for b in (-n, 0, n):
                        d.arc([x + a - 4, y + b - 3, x + a + 4, y + b + 4], 185, 325, fill=v)
        _tile = np.asarray(im)
    return _tile


def moved(m, dx, dy):
    out = np.zeros_like(m)
    h, w = m.shape
    out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = m[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return out


def grown(m):
    return m | moved(m, 1, 0) | moved(m, -1, 0) | moved(m, 0, 1) | moved(m, 0, -1)


def picture(a):
    p = Pic(2, 2)
    p.im = Image.fromarray(a)
    p.d = ImageDraw.Draw(p.im)
    p.w, p.h = p.im.size
    return p


def bushy(m, c=HEDGE, low=6, seed=0):
    """A mask as a clipped bush: leaves, light from the upper left, an outline."""
    m = np.pad(m, 1)
    h, w = m.shape
    t = leaf_tile()
    t = np.tile(np.roll(t, seed * 37, 1), (h // 240 + 1, w // 240 + 1))[:h, :w]
    a = np.zeros((h, w, 4), np.uint8)
    a[m] = (*c, 255)
    a[m & (t == 1), :3] = shade(c, 1.30)
    a[m & (t == 2), :3] = shade(c, 0.76)
    under = m & ~moved(m, 0, -low)
    a[under, :3] = shade(c, 0.64)
    a[under & (t == 1), :3] = shade(c, 0.82)
    a[m & ~moved(m, 2, 3) & ~under, :3] = shade(c, 1.36)
    a[grown(m) & ~m] = BLACK
    return picture(a)


def leafy(w, h, draw, c=HEDGE, low=6, seed=0):
    """Whatever [draw] draws, clipped out of a bush."""
    im = Image.new("L", (w, h), 0)
    draw(ImageDraw.Draw(im))
    return bushy(np.asarray(im) > 0, c, low, seed)


def turned(p, deg):
    im = p.im if isinstance(p, Pic) else p
    return im.rotate(-deg, Image.BICUBIC, expand=True)


def curve(a, b, c, n=8):
    """A bent line from a to c, pulled towards b."""
    return [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * c[0],
             (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * c[1]) for t in (i / n for i in range(n + 1))]


def blossom(p, x, y, c, r=3, heart=(250, 214, 70)):
    """A small flower from above."""
    d = p.d if isinstance(p, Pic) else p
    d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    d.point([(x - r + 1, y - r + 1), (x + r - 1, y + r - 1), (x - r + 1, y + r - 1), (x + r - 1, y - r + 1)], fill=shade(c, 0.8))
    if r > 2:
        d.rectangle([x - 1, y - 1, x, y], fill=heart)


# ------------------------------------------------------------------ sprites

def butterfly(k, c, c2):
    """Wings open, half open, up."""
    p = Pic(26, 24)
    w = (11, 8, 4)[k]
    for s in (-1, 1):
        p.poly([(12.5, 11), (12.5 + s * w, 3), (12.5 + s * (w + 1), 9), (12.5 + s * w * 0.8, 13)], c)
        p.poly([(12.5, 12), (12.5 + s * w * 0.85, 13), (12.5 + s * w * 0.7, 20), (12.5 + s * 2, 17)], c2)
        if w > 6:
            p.dot(12.5 + s * (w - 3), 7, WHITE).dot(12.5 + s * (w - 3), 8, WHITE)
    p.box(12, 7, 13, 18, (50, 40, 50), None)
    p.line([(12, 7), (9, 3)], BLACK).line([(13, 7), (16, 3)], BLACK)
    return p


def around(n, r, things, step, size=None):
    """Things that face up, put one behind the other on a circle: turned
    clockwise the picture shows them walking (or swimming) around."""
    w = size or int(2 * r + 44)
    p = Pic(w, w)
    for i in range(n):
        t = -i * step
        im = turned(things[min(i, len(things) - 1)], t + 180)
        x, y = w / 2 + r * math.cos(math.radians(t)), w / 2 + r * math.sin(math.radians(t))
        p.im.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
    return p


def duck(c=WHITE, k=1.0, head=None):
    """From above, swimming up, with its wake."""
    w, h = int(34 * k) + 6, int(50 * k) + 4
    p = Pic(w, h)
    x = w / 2
    f = lambda v: v * k + 2
    for d in (9, 14):
        p.line([(x - 3 * k, f(28)), (x - d * k, f(46))], (196, 230, 246, 170)).line([(x + 3 * k, f(28)), (x + d * k, f(46))], (196, 230, 246, 170))
    p.oval(x - 9 * k, f(13), x + 9 * k, f(38), c)
    p.poly([(x - 4 * k, f(36)), (x + 4 * k, f(36)), (x, f(43))], c)
    if k > 0.8:
        for s in (-1, 1):
            p.d.arc([x + s * 5 * k - 5, f(17), x + s * 5 * k + 5, f(36)], 90 if s > 0 else 200, 340 if s > 0 else 90, fill=shade(c, 0.72))
    p.poly([(x - 3 * k, f(5)), (x + 3 * k, f(5)), (x + 2 * k, f(-1)), (x - 2 * k, f(-1))], (246, 156, 40))
    p.oval(x - 5 * k, f(3), x + 5 * k, f(15), head or c)
    p.dot(x - 3 * k, f(7), BLACK).dot(x + 3 * k - 1, f(7), BLACK)
    return p


def koi(c, c2):
    p = Pic(18, 44)
    p.poly([(9, 32), (3, 42), (9, 39), (15, 42)], shade(c, 1.2))
    p.poly([(4, 16), (0, 22), (5, 22)], shade(c, 1.2)).poly([(14, 16), (18, 22), (13, 22)], shade(c, 1.2))
    p.poly([(9, 2), (13, 8), (14, 18), (11, 30), (9, 35), (7, 30), (4, 18), (5, 8)], c)
    p.d.ellipse([6, 9, 11, 16], fill=c2)
    p.d.ellipse([7, 20, 11, 26], fill=c2)
    p.dot(6, 7, BLACK).dot(12, 7, BLACK)
    a = np.array(p.im)
    a[..., 3] = (a[..., 3] * 0.78).astype(np.uint8)       # under the water
    return picture(a)


def bee():
    p = Pic(14, 18)
    p.oval(0, 4, 6, 10, (240, 248, 255, 200)).oval(7, 4, 13, 10, (240, 248, 255, 200))
    p.oval(4, 3, 9, 15, (250, 206, 50))
    p.line([(5, 8), (8, 8)], BLACK).line([(5, 11), (8, 11)], BLACK).oval(4, 1, 9, 5, (60, 46, 40))
    return p


def jet(i):
    """The fountain's play of water, over the painted basin."""
    n = 124
    p = Pic(n, n)
    c = n / 2
    for k in range(2):
        r = 26 + ((i * 7 + k * 14) % 28)
        p.d.ellipse([c - r, c + 3 - r, c + r, c + 3 + r], outline=(206, 236, 250, 255 - (r - 26) * 7), width=2)
    for k in range(8):
        a = k * math.pi / 4 + 0.2
        t = ((i + (k % 2) * 2) % 4) / 4
        for u in (t, t + 0.12, t + 0.24):
            r = 8 + 36 * u
            x, y = c + r * math.cos(a), c + r * math.sin(a) - 24 * u * (1 - u) * 2.4
            q = 3 if u == t else 2
            p.d.ellipse([x - q, y - q, x + q, y + q], fill=(232, 248, 255, 235))
    p.disc(c, c - 3, 7, (214, 240, 252)).disc(c - 1, c - 5, 3, (255, 255, 255), None)
    return p


def zzz(i):
    if i == 0:
        return Pic(4, 4)
    p = Pic(56, 60)
    for k in range(3):
        if (i % 4) <= k:
            continue
        s = 6 + 4 * k
        x, y = 6 + 13 * k, 46 - 16 * k
        z = [(x, y - s), (x + s, y - s), (x, y), (x + s, y)]
        p.line(z, BLACK, 5).line(z, WHITE, 3)
    return p


def mole(i):
    """Out of his hole, looking whether anybody is about."""
    p = Pic(56, 52)
    p.oval(5, 24, 53, 50, (134, 94, 62)).oval(11, 26, 47, 44, (166, 120, 80), None)
    p.oval(16, 27, 42, 41, (60, 40, 30))
    up = (0, 0, 0, 8, 19, 19, 19, 8)[i]
    look = (0, 0, 0, 0, -3, 3, 0, 0)[i]
    if up:
        q = Pic(56, 52)
        c = (92, 84, 96)
        q.poly([(20, 44), (20, 40 - up), (24, 33 - up), (34, 33 - up), (38, 40 - up), (38, 44)], c)
        q.oval(24 + look, 36 - up, 34 + look, 43 - up, shade(c, 1.4))
        q.disc(29 + look, 37 - up, 3, (244, 132, 150))
        if up > 10:
            for s in (-1, 1):
                q.disc(29 + s * 6 + look, 32 - up + 3, 4, (230, 240, 250), BLACK).dot(29 + s * 6 + look, 32 - up + 3, BLACK).dot(29 + s * 6 + look, 32 - up + 4, BLACK)
                q.oval(29 + s * 12 - 4, 34, 29 + s * 12 + 4, 42, (250, 190, 180))
            q.poly([(19, 31 - up), (39, 31 - up), (36, 24 - up), (22, 24 - up)], (240, 180, 40))       # a hard hat
            q.box(17, 30 - up, 41, 33 - up, (240, 180, 40))
        a = np.array(q.im)
        a[42:] = 0
        p.im.alpha_composite(Image.fromarray(a))
        p.d = ImageDraw.Draw(p.im)
        p.d.arc([16, 27, 42, 41], 0, 180, fill=BLACK)
        p.d.chord([10, 33, 48, 48], 20, 160, fill=(150, 106, 70))
    return p


def sprinkler():
    n = 150
    p = Pic(n, n)
    c = n / 2
    for k in range(3):
        a = k * 2 * math.pi / 3
        for j in range(9):
            r = 16 + j * 6.4
            b = a - j * 0.10
            x, y = c + r * math.cos(b), c + r * math.sin(b)
            q = 2.6 if j % 2 else 1.8
            p.d.ellipse([x - q, y - q, x + q, y + q], fill=(214, 240, 252, 240 - j * 16), outline=(90, 160, 210, 240 - j * 16))
        p.line([(c, c), (c + 13 * math.cos(a), c + 13 * math.sin(a))], BLACK, 6)
        p.line([(c, c), (c + 12 * math.cos(a), c + 12 * math.sin(a))], (214, 160, 40), 4)
    p.disc(c, c, 6, (190, 196, 206)).disc(c, c, 2, (90, 96, 106))
    return p


def frog(i):
    """King of the lily pad."""
    p = Pic(52, 52)
    c, d = (84, 166, 96), (116, 196, 70)
    p.d.pieslice([3, 6, 49, 50], 300, 610, fill=c, outline=BLACK)
    p.d.pieslice([7, 10, 45, 46], 320, 480, fill=shade(c, 1.18))
    puff = i in (2, 3)
    for s in (-1, 1):
        p.oval(26 + s * 11 - 5, 31, 26 + s * 11 + 5, 43, shade(d, 0.85))
        p.oval(26 + s * 8 - 3, 38, 26 + s * 8 + 3, 45, d)
    p.oval(15, 22, 37, 42, d)
    if puff:
        p.oval(18, 31, 34, 44, (240, 246, 190))
    else:
        p.d.arc([18, 24, 34, 36], 20, 160, fill=BLACK)
    for s in (-1, 1):
        p.disc(26 + s * 7, 22, 5, d)
        if i == 5:
            p.line([(26 + s * 7 - 3, 22), (26 + s * 7 + 3, 22)], BLACK)
        else:
            p.disc(26 + s * 7, 22, 3, WHITE, None).box(26 + s * 7 - 1, 21, 26 + s * 7 + 1, 23, BLACK)
    p.poly([(18, 17), (16, 5), (22, 11), (26, 2), (30, 11), (36, 5), (34, 17)], GOLD)
    p.dot(26, 13, RED).dot(26, 14, RED)
    return p


def crow(i):
    """0, 1: looks about; 2, 3: picks at the straw."""
    p = Pic(40, 38)
    c = (52, 50, 66)
    low = i >= 2
    p.line([(18, 30), (18, 36)], (240, 160, 40), 2).line([(23, 30), (23, 36)], (240, 160, 40), 2)
    p.poly([(10, 26), (0, 32), (3, 34), (14, 31)], c)
    p.oval(8, 14, 30, 32, c)
    p.d.arc([10, 14, 26, 30], 20, 150, fill=shade(c, 1.4), width=2)
    x, y = (30, 22) if low else (26, 10)
    s = -1 if i == 1 else 1
    if low:
        p.poly([(x + 4, y + 2), (x + 9, y + 11), (x + 1, y + 6)], (240, 170, 50))
    else:
        p.poly([(x + s * 5, y - 3), (x + s * 13, y + 1), (x + s * 5, y + 4)], (240, 170, 50))
    p.disc(x, y, 7, c)
    p.disc(x + s * 2, y - 1, 2, WHITE, None).dot(x + s * 2, y - 1, BLACK)
    return p


def scarecrow():
    """King Saul, to frighten the birds. It does not."""
    p = Pic(112, 132)
    p.oval(34, 118, 88, 131, (0, 0, 0, 52), None)
    p.box(53, 40, 58, 126, shade(WOOD, 0.9))
    p.box(8, 56, 103, 61, WOOD)
    for x in (3, 100):
        for k in range(-2, 3):
            p.line([(x + 4, 58), (x + 4 + (6 if x > 50 else -6), 58 + 4 * k)], (236, 200, 104), 2)
    c = (140, 66, 156)
    p.poly([(16, 51), (95, 51), (95, 68), (74, 68), (78, 108), (66, 103), (56, 110), (45, 103), (33, 108), (38, 68), (16, 68)], c)
    for x in (24, 86):
        p.line([(x, 52), (x, 67)], GOLD, 2)
    p.box(37, 80, 75, 85, GOLD)
    p.box(60, 88, 68, 96, (90, 150, 190)).line([(59, 87), (69, 97)], BLACK)
    p.poly([(38, 24), (44, 14), (67, 14), (73, 24), (72, 42), (63, 50), (48, 50), (39, 42)], (228, 200, 150))
    p.line([(47, 26), (53, 30)], BLACK, 2).line([(64, 26), (58, 30)], BLACK, 2)
    for x in (50, 61):
        p.line([(x - 2, 31), (x + 2, 35)], BLACK).line([(x + 2, 31), (x - 2, 35)], BLACK)
    p.line([(47, 43), (50, 40), (53, 43), (56, 40), (59, 43), (62, 40), (65, 43)], BLACK)
    p.poly([(38, 20), (36, 3), (46, 11), (55, 0), (65, 11), (75, 3), (73, 20)], GOLD)
    p.disc(55, 13, 2, RED)
    p.box(98, 18, 101, 116, (192, 128, 64)).poly([(99.5, 2), (105, 15), (99.5, 21), (94, 15)], (206, 206, 212))
    return p


def pinwheel():
    p = Pic(50, 50)
    for k in range(6):
        a = k * math.pi / 3
        x, y = 25 + 22 * math.cos(a), 25 + 22 * math.sin(a)
        u, v = 25 + 15 * math.cos(a + 0.85), 25 + 15 * math.sin(a + 0.85)
        p.poly([(25, 25), (x, y), (u, v)], [RED, WHITE, GOLD][k % 3])
    p.disc(25, 25, 4, (90, 130, 220))
    return p


def hanging(draw, w, h):
    """Something on a washing line: the picture's middle is where it is
    pegged, so that it swings from there."""
    p = Pic(w, 2 * h)
    q = Pic(w, h)
    draw(q)
    p.im.alpha_composite(q.im, (0, h))
    p.d = ImageDraw.Draw(p.im)
    return p


def underpants(q):
    """With little crowns, as befits."""
    q.poly([(5, 3), (56, 3), (60, 38), (37, 42), (30, 26), (24, 42), (1, 38)], WHITE)
    q.box(4, 2, 57, 8, (214, 70, 80))
    for x, y in ((14, 17), (30, 15), (46, 17), (10, 30), (51, 30)):
        q.poly([(x - 5, y + 4), (x - 5, y - 3), (x - 2, y), (x, y - 5), (x + 2, y), (x + 5, y - 3), (x + 5, y + 4)], GOLD, (150, 110, 20))
    for x in (9, 52):
        q.box(x - 2, 0, x + 2, 7, WOOD)


def shirt(q):
    c = (146, 72, 164)
    q.poly([(16, 3), (26, 7), (36, 3), (58, 10), (54, 24), (46, 22), (47, 56), (6, 56), (7, 22), (0, 24), (-3, 10)], c)
    q.d.arc([18, -4, 34, 10], 0, 180, fill=GOLD, width=3)
    q.line([(8, 51), (45, 51)], GOLD, 2)
    for x in (12, 42):
        q.box(x - 2, 0, x + 2, 8, WOOD)


def socks(q):
    for x, c in ((2, (90, 150, 214)), (24, (240, 150, 60))):
        q.poly([(x, 3), (x + 10, 3), (x + 10, 24), (x + 18, 30), (x + 14, 36), (x + 3, 33), (x, 26)], c)
        q.line([(x + 1, 9), (x + 9, 9)], WHITE, 2).line([(x + 1, 15), (x + 9, 15)], WHITE, 2)
        q.box(x + 3, 0, x + 7, 7, WOOD)


def peacock(i):
    """0-2 proud, 3-5 the wheel."""
    n = 118
    p = Pic(n, 100)
    x, y = n / 2, 74
    p.oval(x - 30, 84, x + 36, 99, (0, 0, 0, 46), None)
    b, g = (46, 104, 196), (58, 160, 120)
    if i >= 3:
        for r, k, c in ((66, 13, shade(g, 0.80)), (50, 11, g)):
            for j in range(k):
                a = math.pi + (j + 0.5) * math.pi / k
                u, v = x + r * math.cos(a) * 0.80, y + r * math.sin(a)
                p.line([(x, y), (u, v)], shade(g, 0.55), 5)
                p.oval(u - 8, v - 8, u + 8, v + 8, c)
                p.disc(u, v, 4, GOLD, None).disc(u, v, 2, b, None)
        p.d.pieslice([x - 26, y - 30, x + 26, y + 22], 180, 360, fill=shade(g, 1.25), outline=BLACK)
    else:
        p.poly([(x + 4, y - 4), (x + 52, y + 8), (x + 54, y + 16), (x + 6, y + 12)], g)
        for j in range(4):
            p.disc(x + 20 + j * 9, y + 5 + j * 2, 3, GOLD, None).disc(x + 20 + j * 9, y + 5 + j * 2, 1, b, None)
    p.line([(x - 4, 82), (x - 4, 92)], (120, 100, 90), 2).line([(x + 4, 82), (x + 4, 92)], (120, 100, 90), 2)
    p.oval(x - 13, y - 14, x + 13, y + 12, b)
    dx = (0, -2, 0, 0, 2, 0)[i]
    p.poly([(x - 9, y - 6), (x - 7 + dx, y - 34), (x + 3 + dx, y - 34), (x + 7, y - 4)], b)
    p.disc(x - 2 + dx, y - 36, 7, b)
    p.poly([(x - 8 + dx, y - 37), (x - 15 + dx, y - 34), (x - 8 + dx, y - 32)], GOLD)
    p.disc(x - 4 + dx, y - 37, 2, WHITE, None).dot(x - 4 + dx, y - 37, BLACK)
    for k in (-1, 0, 1):
        p.line([(x - 1 + dx, y - 42), (x - 1 + dx + 5 * k, y - 52)], BLACK).disc(x - 1 + dx + 5 * k, y - 52, 2, GOLD, None)
    return p


def lost(i):
    """Somebody has been in the maze for quite a while."""
    p = Pic(40, 60)
    p.oval(6, 46, 34, 58, (0, 0, 0, 50), None)
    p.poly([(12, 53), (14, 38), (26, 38), (28, 53)], (196, 84, 70)).box(12, 44, 28, 46, GOLD, None)
    s = -1 if i in (1, 2) else 1
    p.disc(20, 33, 8, SKIN)
    p.d.chord([11, 24, 29, 40], 180, 360, fill=(110, 70, 40), outline=BLACK)
    p.dot(20 + s * 3, 35, BLACK).dot(20 + s * 6, 35, BLACK)
    p.line([(13, 41), (6, 34 if i % 2 else 45)], SKIN, 3).line([(27, 41), (34, 45 if i % 2 else 34)], SKIN, 3)
    if i != 3:
        q = [(15, 8), (17, 4), (22, 4), (25, 8), (23, 12), (20, 14), (20, 17)]
        p.line(q, BLACK, 6).line(q, GOLD, 3)
        p.disc(20, 21, 2, GOLD)
    return p


def arch():
    """Roses over the gate: seen from above, across a path three cells wide."""
    w, h = 44, 214
    p = Pic(w, h)
    p.box(16, 10, 42, h - 4, (0, 0, 0, 40), None)
    for x in (6, 30):
        p.box(x, 6, x + 5, h - 8, shade(WOOD, 1.1))
    for y in range(18, h - 16, 15):
        p.box(4, y, 37, y + 4, shade(WOOD, 1.35))
    rng = np.random.default_rng(6)
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    for i in range(78):
        x, y, r = rng.uniform(8, w - 10), rng.uniform(9, h - 12), rng.uniform(5, 8)
        if 60 < y < h - 60 and rng.random() < 0.55:
            continue
        d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=1)
    q = bushy(np.asarray(m) > 0, (76, 142, 66), 3, 2)
    a = np.asarray(q.im)[..., 3] > 0
    for _ in range(170):
        x, y = int(rng.integers(6, w - 6)), int(rng.integers(6, h - 6))
        if a[y - 3:y + 4, x - 3:x + 4].all():
            c = [RED, PINK, WHITE][int(rng.integers(0, 3))]
            q.disc(x, y, 4, c, shade(c, 0.45)).dot(x, y, shade(c, 0.6)).dot(x - 1, y - 1, shade(c, 1.5))
    p.im.alpha_composite(q.im.crop((0, 0, w, h)))
    p.d = ImageDraw.Draw(p.im)
    return p


def dog(i):
    """The sheepdog, off duty: he breathes."""
    p = Pic(66, 46)
    b = i % 2
    p.oval(6, 20, 64, 45, (0, 0, 0, 46), None)
    c, d = (250, 246, 238), (62, 56, 62)
    p.d.arc([44, 14, 66, 40], 240, 70, fill=BLACK, width=7)
    p.d.arc([45, 15, 65, 39], 240, 70, fill=d, width=5)
    p.oval(16, 8 - b, 58, 40, d)
    p.d.chord([16, 8 - b, 58, 40], 70, 200, fill=c, outline=BLACK)
    p.oval(6, 18, 32, 38, c)
    p.oval(20, 12, 31, 26, d).oval(4, 16, 13, 28, d)
    p.oval(3, 29, 15, 38, c).disc(5, 32, 2, BLACK)
    p.line([(14, 27), (19, 28)], BLACK, 2)
    return p


def goat(i):
    """On the roof, where the best grass grows."""
    p = Pic(66, 62)
    c = (176, 128, 86)
    p.oval(10, 48, 60, 60, (0, 0, 0, 46), None)
    for x in (18, 25, 43, 50):
        p.box(x, 38, x + 4, 54, shade(c, 0.8))
    p.oval(14, 20, 58, 44, c)
    p.poly([(56, 24), (64, 18), (60, 30)], c)
    down = i in (1, 2)
    x, y = (12, 34) if down else (14, 14)
    p.poly([(16, 34), (24, 22), (x + 9, y - 3), (x + 1, y + 7)], c)
    for k in (0, 5):
        p.d.arc([x + 1 + k, y - 15, x + 15 + k, y + 3], 180, 300, fill=BLACK, width=4)
    p.poly([(x - 8, y + 6), (x + 2, y - 5), (x + 11, y - 2), (x + 8, y + 7), (x - 4, y + 11)], c)
    p.poly([(x - 4, y + 10), (x, y + 9), (x - 3, y + 17)], WHITE)
    p.oval(x + 8, y - 2, x + 16, y + 3, shade(c, 0.8))
    p.dot(x + 1, y, BLACK).dot(x + 1, y + 1, BLACK)
    if i == 3:
        p.line([(x - 8, y + 9), (x - 14, y + 6)], (70, 140, 60), 2)
    return p


def tumbleweed():
    p = Pic(48, 48)
    rng = np.random.default_rng(3)
    p.disc(24, 24, 20, (206, 176, 112, 120), None)
    for i in range(30):
        a, r = rng.uniform(0, 6.3), rng.uniform(8, 19)
        x, y = 24 + (20 - r) * math.cos(a), 24 + (20 - r) * math.sin(a)
        p.d.ellipse([x - r, y - r, x + r, y + r], outline=[(130, 98, 52), (168, 130, 72), (196, 160, 98)][i % 3])
    return p


def flag():
    p = Pic(34, 46)
    p.box(4, 4, 7, 42, (190, 196, 206))
    p.poly([(8, 5), (32, 10), (24, 15), (32, 21), (8, 24)], (60, 100, 200))
    p.disc(5.5, 4, 3, GOLD)
    return p


def cat(i):
    """She only looks."""
    p = Pic(50, 64)
    c = (238, 158, 70)
    p.oval(8, 34, 46, 58, (0, 0, 0, 46), None)
    e = (-13, -5, 9, 1)[i]
    t = curve((25, 48), (27 + e * 0.4, 62), (25 + e, 60), 8)
    p.line(t, BLACK, 8).line(t, shade(c, 0.9), 6)
    p.oval(12, 20, 38, 54, c)
    for y in (32, 39, 46):
        p.d.arc([16, y - 3, 34, y + 6], 200, 340, fill=shade(c, 0.66), width=2)
    p.poly([(14, 13), (15, 1), (23, 8)], c).poly([(36, 13), (35, 1), (27, 8)], c)
    p.oval(12, 5, 38, 28, c)
    for x in (21, 25, 29):
        p.line([(x, 7), (x, 13)], shade(c, 0.66), 2)
    return p


def fish(i):
    """One jumps, now and then."""
    if i > 5:
        return Pic(4, 4)
    p = Pic(76, 60)
    w = (226, 244, 252, 230)

    def ring(x, r):
        p.d.ellipse([x - r, 48 - r * 0.4, x + r, 48 + r * 0.4], outline=w, width=2)

    if i in (0, 1):
        ring(18, 6 + 5 * i)
    if i in (1, 2, 3):
        x, y, a = ((24, 32, -50), (38, 16, 0), (52, 32, 50))[i - 1]
        q = Pic(40, 24)
        q.poly([(8, 12), (0, 4), (3, 12), (0, 20)], (250, 140, 60))
        q.oval(6, 4, 36, 20, (250, 140, 60)).d.ellipse([14, 5, 24, 12], fill=WHITE)
        q.dot(31, 10, BLACK).dot(31, 11, BLACK)
        im = turned(q, a)
        p.im.alpha_composite(im, (int(x - im.width / 2), max(0, int(y - im.height / 2))))
        p.d = ImageDraw.Draw(p.im)
        ring(18, 6 + 5 * i)
    if i in (4, 5):
        ring(58, 6 + 6 * (i - 4))
        if i == 4:
            for dx in (-9, -3, 4, 10):
                p.disc(58 + dx, 38 - abs(dx) % 5, 2, w, None)
    return p


def wheel(n=98):
    """The mill's; it turns."""
    p = Pic(n, n)
    c = n / 2
    for k in range(10):
        a = k * math.pi / 5
        ux, uy = math.cos(a), math.sin(a)
        p.poly([(c + ux * r - uy * w, c + uy * r + ux * w) for r, w in ((30, -5), (47, -5), (47, 5), (30, 5))], shade(WOOD, 1.25 if k % 2 else 1.05))
    for r, w, col in ((39, 10, BLACK), (38, 8, shade(WOOD, 0.86))):
        p.d.ellipse([c - r, c - r, c + r, c + r], outline=col, width=w)
    for k in range(5):
        a = k * math.pi / 5 + 0.3
        q = [(c - 31 * math.cos(a), c - 31 * math.sin(a)), (c + 31 * math.cos(a), c + 31 * math.sin(a))]
        p.line(q, BLACK, 7).line(q, shade(WOOD, 1.1), 5)
    p.disc(c, c, 9, shade(WOOD, 0.7)).disc(c, c, 4, (190, 196, 206))
    return p


def splash(i):
    """The brook in front of the wheel, which so seems to stand in it, and the foam it makes."""
    p = Pic(118, 62)
    w = (82, 164, 218)
    p.d.chord([7, -34, 111, 60], 8, 172, fill=w)
    p.d.rectangle([7, 14, 111, 22], fill=w)
    f = (232, 246, 252)
    for k in range(9):
        x = 9 + k * 12.4
        r = (5, 7, 4, 6)[(k + i) % 4]
        y = 17 - (2 if (k + i) % 2 else 0)
        p.d.ellipse([x - r, y - r, x + r, y + r], fill=f)
    for k in range(3):
        x = (14 + 34 * k + 11 * i) % 96
        p.line([(x + 8, 31 + 8 * k), (x + 26, 31 + 8 * k)], (176, 216, 240), 2)
    for k, (x, y) in enumerate(((22, 6), (46, 3), (74, 5), (96, 7))):
        if (k + i) % 4 < 2:
            p.d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=f)
    return p


def hen(i, c=WHITE):
    """Two looks, two pecks."""
    p = Pic(44, 42)
    p.oval(8, 30, 36, 40, (0, 0, 0, 46), None)
    p.line([(19, 31), (19, 37)], (240, 160, 40), 2).line([(24, 31), (24, 37)], (240, 160, 40), 2)
    p.poly([(28, 22), (38, 8), (41, 18), (36, 28)], shade(c, 0.86))
    p.oval(9, 14, 35, 34, c)
    p.d.arc([14, 16, 30, 30], 20, 150, fill=shade(c, 0.7), width=2)
    down = i >= 2
    x, y = (6, 29) if down else (12, 10)
    p.poly([(12, 26), (20, 15), (x + 5, y - 2), (x - 3, y + 3)], c, None)
    p.poly([(x - 1, y - 5), (x + 1, y - 10), (x + 4, y - 6), (x + 7, y - 9), (x + 7, y - 3)], RED)
    p.disc(x + 2, y, 6, c)
    if down:
        p.poly([(x - 4, y + 2), (x - 5, y + 9), (x + 1, y + 5)], (246, 170, 40))
    else:
        p.poly([(x - 3, y - 2), (x - 11, y + 1), (x - 3, y + 3)], (246, 170, 40)).disc(x - 1, y + 7, 2, RED, None)
    if i == 1:
        p.line([(x - 1, y - 1), (x + 2, y - 1)], BLACK)
    else:
        p.dot(x, y - 1, BLACK).dot(x, y, BLACK).dot(x + 1, y - 1, BLACK)
    return p


def donkey(i):
    """The miller's, from above, with a sack on either side. It chews, and waves its ears."""
    p = Pic(60, 100)
    c, d = (172, 168, 174), (92, 84, 92)
    x = 30
    p.oval(x - 13, 34, x + 25, 92, (0, 0, 0, 46), None)
    # the tail with its tuft
    e = (0, -7, 0, 7, 0, 0)[i]
    t = curve((x, 76), (x + e * 0.3, 86), (x + e, 92))
    p.line(t, BLACK, 5).line(t, c, 3)
    p.oval(x + e - 3, 89, x + e + 3, 98, d)
    for k in (-1, 1):                                                         # hooves
        for y in (34, 70):
            p.oval(x + k * 10 - 4, y, x + k * 10 + 4, y + 9, (70, 62, 62))
    p.oval(x - 13, 28, x + 13, 82, c)
    p.d.arc([x - 11, 30, x + 11, 80], 130, 230, fill=shade(c, 1.35), width=2)
    p.line([(x, 34), (x, 80)], d, 3).line([(x - 9, 43), (x + 9, 43)], d, 3)       # the cross every donkey wears
    # the load
    for k in (-1, 1):
        p.oval(x + k * 15 - 8, 46, x + k * 15 + 8, 72, (236, 222, 186))
        p.line([(x + k * 15 - 4, 52), (x + k * 15 - 4, 66)], (252, 246, 226), 2)
    p.box(x - 12, 56, x + 12, 61, (178, 82, 62))
    # neck, head, muzzle
    n = (0, 0, -2, -2, 2, 0)[i]
    p.poly([(x - 8, 38), (x - 6 + n, 20), (x + 6 + n, 20), (x + 8, 38)], c)
    p.line([(x, 38), (x + n, 20)], d, 3)
    up = ((0, 0), (1, 0), (0, 0), (0, 1), (0, 0), (0, 0))[i]
    for k, u in ((-1, up[0]), (1, up[1])):
        ear = [(x + n + k * 4, 17), (x + n + k * (13 if u else 9), 13 if u else 22), (x + n + k * (21 if u else 15), 15 if u else 33), (x + n + k * (12 if u else 7), 20 if u else 27)]
        p.poly(ear, c).line([ear[0], ear[2]], (236, 190, 190), 2)
    p.oval(x + n - 8, 5, x + n + 8, 25, c)
    p.oval(x + n - 7, 1, x + n + 7, 12, (226, 220, 214))
    p.dot(x + n - 3, 4, BLACK).dot(x + n + 3, 4, BLACK)
    for k in (-1, 1):
        p.disc(x + n + k * 6, 14, 1, BLACK)
    if i % 2 == 0:                                                            # something green sticks out
        p.line([(x + n + 5, 7), (x + n + 12, 5)], (70, 140, 60), 2)
    else:
        p.line([(x + n - 5, 7), (x + n - 11, 4)], (70, 140, 60), 2)
    return p


def sprites():
    s = {}
    for i in range(3):
        s[f"gardens_fly{i}"] = butterfly(i, (250, 150, 50), (250, 206, 80))
        s[f"gardens_moth{i}"] = butterfly(i, (120, 128, 236), (190, 200, 250))
    yellow = duck((252, 216, 74), 0.56)
    s["gardens_ducks"] = around(5, 52, [duck(WHITE, 0.9), yellow], 33, 150)
    s["gardens_koi"] = around(3, 33, [koi((250, 130, 50), WHITE), koi(WHITE, (236, 70, 50)), koi((250, 196, 60), (250, 130, 50))], 120, 112)
    s["gardens_bees"] = around(4, 21, [bee()], 83, 66)
    for i in range(4):
        s[f"gardens_jet{i}"] = jet(i)
        s[f"gardens_zzz{i}"] = zzz(i)
        s[f"gardens_crow{i}"] = crow(i)
        s[f"gardens_lost{i}"] = lost(i)
        s[f"gardens_goat{i}"] = goat(i)
        s[f"gardens_cat{i}"] = cat(i)
    for i in range(6):
        s[f"gardens_frog{i}"] = frog(i)
        s[f"gardens_peacock{i}"] = peacock(i)
        s[f"gardens_donkey{i}"] = donkey(i)
    for i in range(8):
        s[f"gardens_mole{i}"] = mole(i)
    for i in range(10):
        s[f"gardens_fish{i}"] = fish(i)
    s["gardens_dog0"], s["gardens_dog1"] = dog(0), dog(1)
    s["gardens_sprinkler"] = sprinkler()
    s["gardens_scare"] = scarecrow()
    s["gardens_pinwheel"] = pinwheel()
    s["gardens_pants"] = hanging(underpants, 62, 44)
    s["gardens_shirt"] = hanging(shirt, 60, 58)
    s["gardens_socks"] = hanging(socks, 46, 38)
    s["gardens_arch"] = arch()
    s["gardens_arbour"] = picture(np.array(arch().im.transpose(Image.Transpose.ROTATE_90)))
    s["gardens_wheel"] = wheel()
    for i in range(4):
        s[f"gardens_splash{i}"] = splash(i)
        s[f"gardens_hen{i}"] = hen(i, (240, 190, 96))                      # white is for sheep
        s[f"gardens_rust{i}"] = hen((i + 1) % 4, (206, 122, 66))
    s["gardens_tumble"] = tumbleweed()
    s["gardens_flag"] = flag()
    return {k: v.im for k, v in s.items()}      # sprites.py, run by itself, does not know this Pic
