"""Sprites only the gardens use (moving things), and the ways of drawing
plants that their painter shares with them."""
import math

import numpy as np
from PIL import Image, ImageDraw

from sprites import BLACK, Pic, plank, rail, shade, star_points

HEDGE = (86, 156, 70)
WOOD = (166, 110, 60)
STONE = (208, 198, 174)
GOLD = (246, 208, 62)
RED = (222, 62, 66)
PINK = (246, 140, 168)
WHITE = (252, 250, 244)
SKIN = (222, 184, 135)
STRAW = (236, 200, 104)
MAIL = (150, 156, 172)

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


# ------------------------------------------------------------------ letters

_FONT = """A:01110 10001 10001 11111 10001 10001 10001|B:11110 10001 10001 11110 10001 10001 11110|C:01110 10001 10000 10000 10000 10001 01110
D:11110 10001 10001 10001 10001 10001 11110|E:11111 10000 10000 11110 10000 10000 11111|F:11111 10000 10000 11110 10000 10000 10000
G:01110 10001 10000 10111 10001 10001 01110|H:10001 10001 10001 11111 10001 10001 10001|I:111 010 010 010 010 010 111
J:00111 00010 00010 00010 00010 10010 01100|K:10001 10010 10100 11000 10100 10010 10001|L:10000 10000 10000 10000 10000 10000 11111
M:10001 11011 10101 10101 10001 10001 10001|N:10001 11001 11001 10101 10011 10011 10001|O:01110 10001 10001 10001 10001 10001 01110
P:11110 10001 10001 11110 10000 10000 10000|Q:01110 10001 10001 10001 10101 10010 01101|R:11110 10001 10001 11110 10100 10010 10001
S:01111 10000 10000 01110 00001 00001 11110|T:11111 00100 00100 00100 00100 00100 00100|U:10001 10001 10001 10001 10001 10001 01110
V:10001 10001 10001 10001 01010 01010 00100|W:10001 10001 10001 10101 10101 11011 10001|X:10001 01010 01010 00100 01010 01010 10001
Y:10001 10001 01010 00100 00100 00100 00100|Z:11111 00001 00010 00100 01000 10000 11111|0:0110 1001 1001 1001 1001 1001 0110
1:010 110 010 010 010 010 111|2:01110 10001 00001 00110 01000 10000 11111|3:11110 00001 00001 01110 00001 00001 11110
4:10010 10010 10010 11111 00010 00010 00010|5:11111 10000 11110 00001 00001 10001 01110|6:01110 10000 10000 11110 10001 10001 01110
7:11111 00001 00010 00100 00100 01000 01000|8:01110 10001 10001 01110 10001 10001 01110|9:01110 10001 10001 01111 00001 00001 01110
.:0 0 0 0 0 0 1|,:00 00 00 00 00 01 10|!:1 1 1 1 1 0 1|?:01110 10001 00001 00110 00100 00000 00100|':1 1 0 0 0 0 0
::0 0 1 0 0 1 0|-:000 000 000 111 000 000 000|&:01100 10010 10100 01000 10101 10010 01101|>:1000 0100 0010 0001 0010 0100 1000"""
FONT = {q[0]: q[2:].split(" ") for line in _FONT.split("\n") for q in line.split("|")}


def text_width(text, k=2):
    return sum((len(FONT[ch][0]) + 1 if ch != " " else 3) * k for ch in text) - k


def write(p, x, y, text, c=BLACK, k=2, bold=False):
    """Letters of [k] pixels to a dot (seven dots high), their middle at x, their top at y."""
    x -= text_width(text, k) / 2
    x = int(round(x))
    for ch in text:
        if ch == " ":
            x += 3 * k
            continue
        for r, row in enumerate(FONT[ch]):
            for q, b in enumerate(row):
                if b == "1":
                    p.d.rectangle([x + q * k, y + r * k, x + q * k + k - 1 + (1 if bold else 0), y + r * k + k - 1], fill=c)
        x += (len(FONT[ch][0]) + 1) * k
    return p


# ------------------------------------------------------- people, seen from the front

def rope(p, pts, c, w=5):
    """A line with an outline and round ends: arms, tails, ribbons."""
    p.d.line(pts, fill=BLACK, width=w + 2, joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = (w + 2) / 2
        p.d.ellipse([x - r, y - r, x + r, y + r], fill=BLACK)
    p.d.line(pts, fill=c, width=w, joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = w / 2
        p.d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    return p


def ground(p, x, y, rx, ry=None):
    """The shadow somebody stands on."""
    ry = ry or max(3, rx * 0.28)
    p.d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=(0, 0, 0, 56))
    return p


def eyes(p, x, y, kind="dots", look=0, gap=5):
    for k in (-1, 1):
        u = x + k * gap
        if kind == "dots":
            p.d.ellipse([u - 1 + look, y - 2, u + 1 + look, y + 1], fill=BLACK)
        elif kind == "shut":
            p.d.arc([u - 3, y - 3, u + 3, y + 2], 10, 170, fill=BLACK)
        elif kind == "glad":
            p.d.arc([u - 3, y - 1, u + 3, y + 4], 190, 350, fill=BLACK)
        elif kind == "wide":
            p.d.ellipse([u - 4, y - 4, u + 4, y + 4], fill=WHITE, outline=BLACK)
            p.d.ellipse([u - 1 + look, y - 1, u + 1 + look, y + 1], fill=BLACK)
        elif kind == "angry":
            p.d.ellipse([u - 1 + look, y - 1, u + 1 + look, y + 2], fill=BLACK)
            p.line([(u - 3 * k, y - 3), (u + 3 * k, y - 6)], BLACK, 2)


def mouth(p, x, y, kind="smile"):
    if kind == "smile":
        p.d.arc([x - 4, y - 5, x + 4, y + 2], 20, 160, fill=BLACK)
    elif kind == "grin":
        p.d.chord([x - 5, y - 5, x + 5, y + 4], 0, 180, fill=WHITE, outline=BLACK)
    elif kind == "flat":
        p.line([(x - 3, y), (x + 3, y)], BLACK)
    elif kind == "sad":
        p.d.arc([x - 4, y - 1, x + 4, y + 6], 200, 340, fill=BLACK)
    elif kind == "o":
        p.d.ellipse([x - 2, y - 2, x + 2, y + 3], fill=(120, 40, 50), outline=BLACK)
    elif kind == "shout":
        p.d.ellipse([x - 4, y - 3, x + 4, y + 5], fill=(120, 40, 50), outline=BLACK)


def head(p, x, y, r=12, skin=(244, 204, 160), eye="dots", look=0, lips="smile", hair=None, beard=None, blush=False):
    """A face. [hair]: (colour, how); [beard]: (colour, how)."""
    if hair and hair[1] == "long":
        p.d.rounded_rectangle([x - r - 3, y - r, x + r + 3, y + r + 8], 6, fill=hair[0], outline=BLACK)
    for k in (-1, 1):
        p.disc(x + k * r, y + 1, 3, skin)
    p.oval(x - r, y - r, x + r, y + r, skin)
    if beard and beard[1] == "full":
        p.d.chord([x - r, y - r + 1, x + r, y + r + 5], 8, 172, fill=beard[0], outline=BLACK)
    elif beard and beard[1] == "long":
        p.d.polygon([(x - r, y + 3), (x - 6, y + 5), (x + 6, y + 5), (x + r, y + 3), (x + r - 3, y + r + 8), (x, y + r + 17), (x - r + 3, y + r + 8)], fill=beard[0], outline=BLACK)
    if blush:
        for k in (-1, 1):
            p.d.ellipse([x + k * 8 - 3, y + 2, x + k * 8 + 2, y + 5], fill=(250, 158, 150))
    if hair and hair[1] in ("cap", "long"):
        p.d.chord([x - r, y - r, x + r, y + r], 200, 340, fill=hair[0], outline=BLACK)
    elif hair and hair[1] == "sides":
        for k in (-1, 1):
            p.disc(x + k * (r - 1), y - 2, 4, hair[0])
    elif hair and hair[1] == "mop":
        for i in range(7):
            a = math.pi + i * math.pi / 6
            p.disc(x + (r - 1) * math.cos(a), y + (r - 1) * math.sin(a), 5, hair[0])
        p.d.chord([x - r + 1, y - r, x + r - 1, y + r - 1], 195, 345, fill=hair[0])
    eyes(p, x, y - 1, eye, look)
    p.d.ellipse([x - 2 + look, y + 1, x + 2 + look, y + 5], fill=shade(skin, 0.88))
    mouth(p, x, y + 8, lips)
    return p


def body(p, x, y0, y1, w0, w1, c, belt=None, trim=None, feet=(90, 62, 48), stripe=None):
    """A gown from the shoulders (y0, half as wide as w0) to the hem (y1)."""
    if feet:
        for k in (-1, 1):
            p.oval(x + k * 7 - 6, y1 - 3, x + k * 7 + 5, y1 + 6, feet)
    p.poly([(x - w0 + 3, y0), (x + w0 - 3, y0), (x + w0, y0 + 5), (x + w1, y1), (x - w1, y1), (x - w0, y0 + 5)], c)
    if stripe:
        for k in (-0.55, 0, 0.55):
            p.line([(x + k * w0, y0 + 3), (x + k * w1, y1 - 2)], stripe, 3)
    if trim:
        p.d.polygon([(x - w1, y1 - 5), (x + w1, y1 - 5), (x + w1, y1), (x - w1, y1)], fill=trim, outline=BLACK)
    if belt:
        q = (y0 * 0.45 + y1 * 0.55)
        w = w0 + (w1 - w0) * 0.55
        p.box(x - w, q - 2, x + w, q + 2, belt)
    return p


def arm(p, x, y, pts, c, skin=(244, 204, 160), w=6):
    """From the shoulder (x, y) over [pts] (steps from it); the hand at the end."""
    l = [(x, y)] + [(x + a, y + b) for a, b in pts]
    rope(p, l, c, w)
    p.disc(l[-1][0], l[-1][1], 4, skin)
    return l[-1]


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


def zzz(i):
    if i == 0:
        return Pic(4, 4)
    p = Pic(62, 66)
    for k in range(3):
        if (i % 4) <= k:
            continue
        s = 9 + 4 * k
        x, y = 5 + 15 * k, 58 - 18 * k
        z = [(x, y - s), (x + s, y - s), (x, y), (x + s, y)]
        p.line(z, BLACK, 6).line(z, WHITE, 3)
    return p


SERPENT = (244, 214, 66)


def serpent(i):
    """More subtil than any beast of the field (Genesis 3:1): its head and neck, which hang out of the tree, with an
    apple. The rest of it is painted."""
    p = Pic(100, 92)
    c, d = SERPENT, (222, 96, 60)
    dy = (0, 1, 2, 1)[i]
    neck = curve((26, 6), (20, 40 + dy), (56, 44 + dy), 10)
    p.d.line(neck, fill=BLACK, width=17, joint="curve")
    p.d.line(neck, fill=c, width=14, joint="curve")
    for k in range(1, 9, 2):
        x, y = neck[k]
        p.poly([(x - 5, y), (x, y - 4), (x + 5, y), (x, y + 4)], d, None)
    x, y = 64, 44 + dy
    p.poly([(x - 14, y - 8), (x - 4, y - 14), (x + 12, y - 10), (x + 20, y - 1), (x + 12, y + 8), (x - 6, y + 9), (x - 14, y + 5)], c)
    p.oval(x - 5, y - 13, x + 5, y - 3, WHITE)
    if i == 3:
        p.oval(x - 5, y - 13, x + 5, y - 3, shade(c, 0.86)).line([(x - 4, y - 8), (x + 4, y - 8)], BLACK, 2)          # a wink
    else:
        p.box(x + 1, y - 11, x + 2, y - 5, BLACK)
    p.d.arc([x - 2, y - 7, x + 16, y + 6], 20, 150, fill=BLACK, width=2)
    p.dot(x + 15, y - 4, BLACK).dot(x + 16, y - 4, BLACK)
    if i in (1, 2):
        q = [(x + 20, y), (x + 27, y + 1)]
        p.line(q, (214, 40, 60), 2).line([q[1], (x + 32, y - 3)], (214, 40, 60), 2).line([q[1], (x + 32, y + 5)], (214, 40, 60), 2)
    # the tip of its tail holds the apple out
    tail = curve((14, 10), (2, 58), (36, 70), 10)
    p.d.line(tail, fill=BLACK, width=9, joint="curve")
    p.d.line(tail, fill=c, width=6, joint="curve")
    u, v = 46, 74 + dy // 2
    p.disc(u, v, 12, (214, 40, 48))
    p.d.arc([u - 9, v - 9, u + 6, v + 6], 180, 270, fill=(255, 190, 190), width=3)
    p.line([(u, v - 11), (u + 2, v - 17)], BLACK, 2).oval(u + 2, v - 19, u + 11, v - 13, (96, 176, 84))
    return p


def now_and_then(picture, i, on):
    """The picture in some of a loop's steps, and nothing in the others."""
    return picture if i in on else Pic(4, 4)


def eden_bush():
    """Somebody hides here, and has sewed fig leaves together (Genesis 3:7): one is still on the needle."""
    p = Pic(120, 104)
    p.oval(8, 74, 116, 103, (0, 0, 0, 52), None)
    q = leafy(116, 66, lambda d: [d.ellipse([x - a, y - a * 0.92, x + a, y + a * 0.92], fill=1) for x, y, a in ((20, 38, 18), (38, 28, 19), (58, 24, 20), (80, 27, 19), (97, 39, 17), (58, 44, 20), (36, 46, 17), (80, 46, 17))], (92, 156, 74), 8, 2)
    p.paste(q, 1, 34)
    k = Image.new("RGBA", (40, 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    d.polygon([(20, 2), (25, 11), (36, 8), (31, 20), (38, 29), (26, 28), (20, 38), (14, 28), (2, 29), (9, 20), (4, 8), (15, 11)], fill=(150, 206, 92), outline=BLACK)
    for v in ((20, 36), (32, 12), (8, 12)):
        d.line([(20, 21), v], fill=(82, 132, 54), width=2)
    p.im.alpha_composite(k.rotate(18, Image.BICUBIC, expand=True), (10, 58))
    p.d = ImageDraw.Draw(p.im)
    p.line(curve((38, 74), (54, 98), (62, 82)), WHITE, 2)
    p.line([(60, 88), (72, 72)], BLACK, 4).line([(61, 87), (71, 73)], (226, 232, 240), 2)
    return p


def hiding(i):
    """Adam and his wife hid themselves amongst the trees of the garden (Genesis 3:8). Where art thou?
    The upper 58 pixels of the bush's picture, and they look over it."""
    p = Pic(120, 58)
    up = ((0, 0), (0, 0), (17, 3), (0, 20), (2, 0), (24, 22))[i]              # how far each has ducked
    look = (0, 4, 3, 0, -4, 0)[i]
    for (x, hair, skin, long), d in zip(((38, (110, 70, 44), (222, 172, 124), False), (80, (196, 120, 52), (244, 204, 160), True)), up):
        y = 26 + d
        if long:
            p.d.rounded_rectangle([x - 17, y - 13, x + 17, y + 34], 8, fill=hair, outline=BLACK)
        p.oval(x - 13, y - 14, x + 13, y + 16, skin)
        p.d.chord([x - 14, y - 16, x + 14, y + 14], 188, 352, fill=hair, outline=BLACK)
        if not long:
            p.poly([(x - 14, y - 4), (x - 10, y - 18), (x - 3, y - 12), (x + 3, y - 20), (x + 9, y - 12), (x + 14, y - 3), (x + 6, y - 7), (x - 6, y - 7)], hair)
        else:
            p.oval(x + 6, y - 17, x + 15, y - 8, RED)                           # a flower
        for k in (-1, 1):
            p.oval(x + k * 6 - 5, y - 4, x + k * 6 + 5, y + 7, WHITE).box(x + k * 6 - 1 + look, y, x + k * 6 + look, y + 3, BLACK)
    p.im.alpha_composite(eden_bush().im.crop((0, 0, 120, 58)))
    p.d = ImageDraw.Draw(p.im)
    return p


def flaming_sword():
    """Which turned every way, to keep the way of the tree of life; at the east of the garden, of course (Genesis 3:24)."""
    n = 112
    p = Pic(n, n)
    c = n / 2
    rng = np.random.default_rng(4)
    for col, r0, w in (((232, 74, 40), 1.0, 17), ((250, 150, 40), 0.86, 12), ((255, 224, 90), 0.70, 7)):
        q = []
        for i in range(9):                                                   # tongues of fire on both sides of the blade
            x = c - 42 + i * 11
            q.append((x, c - w * (1.0 if i % 2 else 0.55) * r0 - 2))
        q.append((c + 54 * r0, c))
        for i in reversed(range(9)):
            x = c - 40 + i * 11
            q.append((x, c + w * (0.55 if i % 2 else 1.0) * r0 + 2))
        p.poly(q, col, BLACK if r0 == 1.0 else None)
    p.poly([(c - 30, c - 4), (c + 36, c - 4), (c + 46, c), (c + 36, c + 4), (c - 30, c + 4)], (232, 238, 246))
    p.line([(c - 28, c), (c + 38, c)], (170, 180, 200), 1)
    p.box(c - 34, c - 13, c - 28, c + 13, GOLD).box(c - 50, c - 4, c - 34, c + 4, (120, 76, 46)).disc(c - 51, c, 5, GOLD)
    return p


def little_fox(i):
    """Take us the foxes, the little foxes, that spoil the vines (Song of Songs 2:15)."""
    if i in (0, 7):
        return Pic(4, 4)
    p = Pic(56, 58)
    c = (232, 122, 50)
    y = (0, 40, 24, 20, 20, 22, 36)[i]
    q = Pic(56, 90)
    for k in (-1, 1):
        q.poly([(28 + k * 6, y + 4), (28 + k * 19, y - 14), (28 + k * 20, y + 8)], c).poly([(28 + k * 11, y + 2), (28 + k * 17, y - 7), (28 + k * 17, y + 5)], (70, 46, 46), None)
    q.poly([(9, y + 6), (17, y), (39, y), (47, y + 6), (44, y + 18), (33, y + 30), (28, y + 33), (23, y + 30), (12, y + 18)], c)
    for k in (-1, 1):
        q.poly([(28 + k * 18, y + 8), (28 + k * 4, y + 17), (28 + k * 4, y + 28), (28 + k * 14, y + 19)], WHITE, None)
        if i == 4:
            q.d.arc([28 + k * 9 - 4, y + 7, 28 + k * 9 + 4, y + 15], 190, 350, fill=BLACK, width=2)
        else:
            q.disc(28 + k * 9, y + 11, 3, BLACK).dot(28 + k * 9 + (2 if i == 3 else 0) - 1, y + 10, WHITE)
    q.oval(24, y + 25, 32, y + 32, (50, 40, 46))
    if i in (3, 4, 5):                                                             # and what was that?
        for u, v in ((0, 0), (6, 1), (3, 5), (9, 6), (5, 10)):
            q.disc(36 + u, y + 27 + v, 4, (124, 70, 168))
    p.im.alpha_composite(q.im.crop((0, 0, 56, 56)))
    p.d = ImageDraw.Draw(p.im)
    return p


def glad_tree(i):
    """All the trees of the field shall clap their hands (Isaiah 55:12)."""
    p = Pic(124, 88)
    x, c = 62, (150, 104, 60)
    for k in (-1, 1):
        if i == 3:
            p.d.arc([x + k * 12 - 6, 6, x + k * 12 + 6, 18], 190, 350, fill=BLACK, width=3)
        else:
            p.oval(x + k * 12 - 7, 3, x + k * 12 + 7, 19, WHITE).disc(x + k * 11, 12, 3, BLACK)
    p.d.chord([x - 13, 8, x + 13, 34], 15, 165, fill=(120, 40, 50), outline=BLACK)
    p.d.chord([x - 8, 23, x + 8, 38], 200, 340, fill=(236, 120, 130))
    near = i in (1, 3)
    leaf = (164, 214, 92)
    for k in (-1, 1):
        hx, hy = (x + k * 9, 64) if near else (x + k * 40, 58)
        rope(p, curve((x + k * 46, 24), (x + k * 60, 56), (hx + k * 10, hy + 9), 8), c, 5)
        q = []                                                             # a hand is a leaf with five tips
        for j in range(5):
            a = math.radians(-90 - k * 22 + (j - 2) * 34)
            for r, da in ((19 if j == 2 else 16, 0), (9, math.radians(17))):
                q.append((hx + r * math.cos(a + da), hy + 2 + r * math.sin(a + da)))
        q += [(hx + k * 9, hy + 12), (hx - k * 3, hy + 13)]
        p.poly(q, leaf if k < 0 else shade(leaf, 0.90))
        for a in (-110, -90, -70):
            u = math.radians(a - k * 22)
            p.line([(hx + k * 3, hy + 9), (hx + 11 * math.cos(u), hy + 2 + 11 * math.sin(u))], shade(leaf, 0.66))
    if near:
        for a in (-168, -138, -42, -12):
            u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.line([(x + 24 * u, 62 + 21 * v), (x + 33 * u, 62 + 27 * v)], BLACK, 5).line([(x + 24 * u, 62 + 21 * v), (x + 33 * u, 62 + 27 * v)], GOLD, 3)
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


def snail(i):
    """It is on its way to the sheep as well, and will be there on Sunday."""
    p = Pic(72, 54)
    skin = (240, 214, 160)
    p.oval(6, 42, 68, 53, (0, 0, 0, 50), None)
    # foot, neck, head: it looks to the right, where the way goes
    e = (0, 1, 2, 1)[i]
    p.poly([(4, 47), (14, 40), (40, 38), (48, 30), (50, 20 - e), (56, 15 - e), (64, 17 - e), (66, 25 - e), (61, 34), (61, 39), (67, 43), (67, 47)], skin)
    p.line([(8, 46), (65, 46)], shade(skin, 0.78), 2)
    for k, (u, v) in enumerate(((54, 1), (66, 3))):                               # an eye on either horn
        w = v + (3 if (i + k) % 4 == 2 else 0) - e
        p.line([(56 + k * 5, 17 - e), (u, w + 5)], BLACK, 5).line([(56 + k * 5, 17 - e), (u, w + 5)], skin, 3)
        p.disc(u, w + 5, 5, WHITE).disc(u + 1, w + 5, 2, BLACK, None)
    p.d.arc([55, 21 - e, 65, 31 - e], 20, 130, fill=BLACK, width=2)
    p.d.ellipse([54, 25 - e, 57, 28 - e], fill=(250, 150, 140))
    # the house on its back
    c = (206, 104, 66)
    p.disc(28, 25, 20, c)
    p.d.arc([10, 7, 46, 43], 195, 280, fill=shade(c, 1.5), width=3)
    q = [(28 + (17 - 1.18 * t) * math.cos(0.9 + t * 0.62), 26 + (17 - 1.18 * t) * math.sin(0.9 + t * 0.62)) for t in np.linspace(0, 14, 60)]
    p.d.line(q, fill=shade(c, 0.52), width=3, joint="curve")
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


class Sized(Pic):
    """Whatever is drawn on it comes out [k] times as large; its outlines stay as thin as they are."""

    def __init__(self, w, h, k):
        super().__init__(int(w * k) + 1, int(h * k) + 1)
        self.k = k

    def at(self, v):
        return [tuple(c * self.k for c in q) for q in v] if isinstance(v[0], (tuple, list)) else [c * self.k for c in v]

    def wide(self, w):
        return max(1, round(w * self.k))

    def disc(self, x, y, r, fill, line=BLACK):
        return self.oval(x - r, y - r, x + r, y + r, fill, line)

    def oval(self, x0, y0, x1, y1, fill, line=BLACK):
        self.d.ellipse(self.at((x0, y0, x1, y1)), fill=fill, outline=line)
        return self

    def box(self, x0, y0, x1, y1, fill, line=BLACK):
        self.d.rectangle(self.at((x0, y0, x1, y1)), fill=fill, outline=line)
        return self

    def poly(self, pts, fill, line=BLACK):
        self.d.polygon(self.at(pts), fill=fill, outline=line)
        return self

    def line(self, pts, fill, width=1):
        self.d.line(self.at(pts), fill=fill, width=self.wide(width) if width > 1 else 1)
        return self

    def dot(self, x, y, fill):
        self.d.point([(x * self.k, y * self.k)], fill=fill)
        return self

    def arc(self, x0, y0, x1, y1, a, b, fill=BLACK, width=1):
        self.d.arc(self.at((x0, y0, x1, y1)), a, b, fill=fill, width=self.wide(width))
        return self

    def chord(self, x0, y0, x1, y1, a, b, fill, line=None):
        self.d.chord(self.at((x0, y0, x1, y1)), a, b, fill=fill, outline=line)
        return self


def donkey(i, k=0.86):
    """The miller's, with a sack on its back, and off duty. 0, 1: it looks, and chews; 2, 3: its nose in the grass; 4: the
    tail; 5: a nap."""
    p = Sized(136, 116, k)
    c, d, pale = (164, 162, 174), (92, 86, 100), (236, 230, 222)
    p.oval(28, 101, 118, 115, (0, 0, 0, 50), None)
    down = i in (2, 3)
    # the tail with its tuft
    e = (0, 3, 0, -3, 12, 0)[i]
    t = curve((108, 60), (119 + e * 0.6, 66), (116 + e, 82))
    p.line(t, BLACK, 7).line(t, c, 5)
    p.poly([(111 + e, 80), (120 + e, 80), (121 + e, 92), (116 + e, 99), (111 + e, 91)], d)
    # legs: the far ones, then the near ones
    for x, q in ((55, 0.74), (97, 0.74), (46, 1), (87, 1)):
        y = 2 if q == 1 else -1
        p.poly([(x, 72), (x + 12, 72), (x + 10, 84), (x + 10, 104 + y), (x + 1, 104 + y), (x + 1, 84)], shade(c, q))
        p.poly([(x + 1, 98 + y), (x + 10, 98 + y), (x + 11, 106 + y), (x - 1, 106 + y)], (62, 54, 60))
    # the barrel, its pale belly
    p.poly([(42, 58), (50, 51), (66, 53), (90, 52), (106, 54), (113, 62), (113, 74), (106, 82), (90, 87), (64, 88), (48, 83), (41, 73)], c)
    p.chord(47, 46, 107, 86, 24, 156, pale)
    p.line([(44, 77), (49, 83), (64, 88), (90, 87), (106, 82), (111, 76)], BLACK)
    # what it carries
    p.poly([(62, 49), (96, 48), (98, 76), (62, 77)], (190, 74, 66)).line([(63, 71), (97, 70)], GOLD, 3)
    p.poly([(62, 52), (64, 36), (74, 31), (92, 33), (98, 44), (97, 57), (86, 61), (70, 60)], (240, 226, 190))
    p.poly([(61, 38), (53, 33), (53, 44)], (240, 226, 190)).line([(62, 35), (61, 44)], (150, 104, 56), 3)
    p.line([(72, 40), (88, 40)], (252, 247, 230), 3).line([(80, 32), (82, 76)], (120, 76, 46), 3)
    # neck and head
    if down:
        x, y = 21, 78 + (i == 3)
        p.poly([(43, 76), (28, 82), (20, 66), (42, 54), (52, 52), (54, 68)], c, None)
        p.line([(43, 76), (30, 84)], BLACK).line([(20, 66), (42, 54), (52, 52)], BLACK)
        p.line([(24, 62), (36, 55), (48, 51)], d, 5)
        ears = [((26, 65), (44, 62 + (i == 3) * 3), (36, 73)), ((20, 63), (28, 44 - (i == 3) * 2), (28, 64))]
    else:
        x, y = 26, 40
        p.poly([(41, 74), (26, 48), (36, 28), (47, 36), (56, 52), (56, 66)], c, None)
        p.line([(41, 74), (30, 54)], BLACK).line([(37, 29), (48, 37), (56, 51)], BLACK)
        p.line([(38, 29), (48, 38), (54, 49)], d, 5)
        ears = [((39, 31), (58, 14), (46, 36)), ((30, 27), (32, 1), (39, 28))]
        if i in (1, 4):                                                       # one ear hears something
            ears[0] = ((38, 31), (63, 29), (44, 38))
    for a, b, e in ears:
        m = ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2)
        half = lambda u: (u[0] + (b[0] - u[0]) * 0.45 + (u[0] - m[0]) * 0.35, u[1] + (b[1] - u[1]) * 0.45 + (u[1] - m[1]) * 0.35)
        p.poly([a, half(a), b, half(e), e], c)
        p.line([(m[0] + (b[0] - m[0]) * t, m[1] + (b[1] - m[1]) * t) for t in (0.2, 0.75)], (240, 176, 178), 4)
    if down:
        p.poly([(x + 9, y - 14), (x - 4, y - 15), (x - 12, y - 2), (x - 13, y + 15), (x - 4, y + 20), (x + 6, y + 14), (x + 13, y - 2)], c)
        p.poly([(x - 12, y + 4), (x - 13, y + 15), (x - 4, y + 20), (x + 6, y + 14), (x + 4, y + 5)], pale)
        p.oval(x - 6, y - 10, x + 5, y + 1, pale).disc(x - 1, y - 4, 3, BLACK, None)
        for j in range(8):                                                    # the best of the meadow
            a, r = math.radians(200 + j * 20), 11 + 4 * (j % 2)
            p.line([(x - 8 + j * 2.4, y + 26), (x - 8 + j * 2.4 + r * 0.5 * math.cos(a), y + 26 - r)], shade((78, 150, 60), 0.8 + 0.14 * (j % 3)), 3)
    else:
        p.poly([(x + 12, y - 14), (x + 1, y - 15), (x - 8, y - 6), (x - 18, y + 4), (x - 17, y + 14), (x - 8, y + 17), (x + 4, y + 13), (x + 16, y + 4), (x + 18, y - 6)], c)
        p.poly([(x - 10, y - 4), (x - 18, y + 4), (x - 17, y + 14), (x - 8, y + 17), (x + 1, y + 14), (x - 1, y + 3)], pale)
        p.box(x - 14, y + 4, x - 13, y + 5, BLACK).arc(x - 16, y + 1, x + 2, y + 13, 40, 130, BLACK, 2)
        p.oval(x - 3, y - 11, x + 9, y + 1, pale)
        if i == 5:
            p.arc(x - 1, y - 9, x + 7, y - 2, 10, 170, BLACK, 2)
        else:
            p.disc(x + 2, y - 5, 3, BLACK, None).dot(x + 1, y - 7, WHITE)
        if i < 2:                                                             # something green sticks out
            p.line([(x - 13, y + 13), (x - 21, y + (18 if i else 13))], (70, 140, 60), 3).line([(x - 11, y + 14), (x - 16, y + (21 if i else 20))], (98, 172, 76), 3)
    return p


def straw_tuft(p, x, y, ang, n=9, r=22, spread=1.3, c=STRAW, w=3):
    """A bunch of straw that sticks out of (x, y) towards [ang] (degrees, 0: right)."""
    for i in range(n):
        a = math.radians(ang) + (i / (n - 1) - 0.5) * spread
        q = r * (0.78 + 0.22 * math.cos(i * 2.1))
        p.line([(x, y), (x + q * math.cos(a), y + q * math.sin(a))], BLACK, w + 2)
    for i in range(n):
        a = math.radians(ang) + (i / (n - 1) - 0.5) * spread
        q = r * (0.78 + 0.22 * math.cos(i * 2.1))
        p.line([(x, y), (x + (q - 1) * math.cos(a), y + (q - 1) * math.sin(a))], shade(c, [0.82, 1.0, 1.25][i % 3]), w)


def target_mark(p, x, y, r=17):
    """What cannot be missed."""
    p.oval(x - r * 0.86, y - r, x + r * 0.86, y + r, WHITE)
    for k, c in ((0.74, RED), (0.48, WHITE), (0.24, RED)):
        p.oval(x - r * 0.86 * k, y - r * k, x + r * 0.86 * k, y + r * k, c, None)


def giant_head(p, x, y, k=1.0, beard=34):
    """The straw giant's head from the side, looking left; (x, y) is its middle."""
    skin = (226, 196, 142)                                              # sackcloth
    f = lambda u, v: (x + u * k, y + v * k)
    straw_tuft(p, x + 2 * k, y + 44 * k, 100, 13, beard * k, 1.9)            # beard, and what comes out at the back
    p.poly([f(-46, -30), f(-30, -48), f(20, -52), f(46, -30), f(48, 20), f(30, 46), f(-14, 50), f(-38, 40), f(-44, 22), f(-60, 14), f(-62, 4), f(-48, -4)], skin)
    p.line([f(20, -48), f(30, -10), f(24, 44)], shade(skin, 0.72), 2)      # a seam
    for i in range(6):
        u, v = 22 + 6 * math.sin(i), -40 + i * 15
        p.line([f(u - 5, v), f(u + 7, v + 3)], shade(skin, 0.55), 2)
    # the eye (a button) under a bushy brow, the mouth sewn up
    p.disc(*f(-20, 2), 8 * k, (70, 62, 84)).disc(*f(-22, 0), 3 * k, (200, 200, 220), None)
    p.line([f(-34, -8), f(-6, -14)], BLACK, max(3, int(7 * k)))
    p.line([f(-42, 28), f(-10, 24)], BLACK, 3)
    for i in range(5):
        u = -38 + i * 7
        p.line([f(u, 22 - i * 0.6), f(u + 1, 32 - i * 0.6)], BLACK, 2)
    # ear
    p.oval(*f(4, -4), *f(20, 18), shade(skin, 0.86))


def pile(c=None, water=(82, 164, 218)):
    """The head of a post, from above; with a ribbon in the colour of its button."""
    p = Pic(26, 34)
    if c:
        p.oval(4, 20, 25, 33, (0, 0, 0, 56), None)
        p.box(5, 10, 19, 26, shade(WOOD, 0.8)).box(5, 15, 19, 21, c)
        p.oval(5, 4, 19, 16, shade(WOOD, 1.35)).oval(9, 7, 15, 13, None, shade(WOOD, 0.8))
    else:
        p.oval(1, 9, 23, 27, (188, 224, 244, 190), None).oval(3, 11, 21, 25, water, None)
        p.box(6, 10, 18, 19, shade(WOOD, 0.66)).oval(6, 5, 18, 14, shade(WOOD, 1.1)).oval(9, 7, 15, 12, None, shade(WOOD, 0.7))
    return p


def upright_bridge(p, x, y, n=6):
    """The bridge itself, standing on its end: three cells wide and [n] high, the very planks that will lie over the brook."""
    im = Image.new("RGBA", (n * 48, 3 * 48), (0, 0, 0, 0))
    for i in range(n):
        for j in range(3):
            im.alpha_composite(plank(), (i * 48, j * 48))
        im.alpha_composite(rail(), (i * 48, 0))
        im.alpha_composite(rail(), (i * 48, 3 * 48 - 10))
    im = im.transpose(Image.Transpose.ROTATE_90)
    p.d.rectangle([x - 1, y - 1, x + im.width, y + im.height], fill=BLACK)
    p.im.alpha_composite(im, (x, y))
    p.d = ImageDraw.Draw(p.im)
    return p


def lashing(p, pts, knot=None):
    """A rope around him and the planks."""
    p.d.line(pts, fill=BLACK, width=8, joint="curve")
    p.d.line(pts, fill=(222, 196, 140), width=6, joint="curve")
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 7))
        for i in range(n):
            u, v = ax + (bx - ax) * (i + 0.5) / n, ay + (by - ay) * (i + 0.5) / n
            p.line([(u - 2, v + 2), (u + 2, v - 2)], (166, 128, 76), 1)
    if knot:
        x, y = knot
        p.line([(x, y), (x - 9, y + 13)], BLACK, 5).line([(x, y), (x - 9, y + 12)], (222, 196, 140), 3)
        p.line([(x, y), (x + 8, y + 14)], BLACK, 5).line([(x, y), (x + 8, y + 13)], (222, 196, 140), 3)
        p.oval(x - 7, y - 6, x + 7, y + 6, (222, 196, 140))


# where the giant's picture has its upper left corner, in the room's pixels; the planks begin at column 20, row 2
GIANT_AT = (930, 44)


def giant():
    """Goliath of straw: a pot for a helmet, a sieve of mail, buckets on his shins, a rake like a weaver's beam. He is
    tied to a bridge that stands on its end; what the stone has to hit is on his forehead, at column 20, row 4 of the room."""
    w, h = 196, 356
    p = Pic(w, h)
    ox, oy = 960 - GIANT_AT[0], 96 - GIANT_AT[1]            # the planks' corner
    # the rake looks out behind the planks
    p.box(ox + 112, 14, ox + 119, oy + 4, (150, 96, 50))
    p.box(ox + 86, 13, ox + 145, 23, (150, 96, 50)).line([(ox + 88, 15), (ox + 143, 15)], shade((150, 96, 50), 1.35), 2)
    for i in range(6):
        p.poly([(ox + 88 + i * 9.6, 13), (ox + 95 + i * 9.6, 13), (ox + 91.5 + i * 9.6, 0)], (190, 196, 208))
    upright_bridge(p, ox, oy)
    x = ox + 76
    # legs: two posts in buckets
    for u in (-24, 24):
        p.box(x + u - 9, oy + 220, x + u + 9, oy + 252, WOOD)
        p.poly([(x + u - 21, oy + 232), (x + u + 21, oy + 232), (x + u + 16, oy + 280), (x + u - 16, oy + 280)], MAIL)
        p.line([(x + u - 19, oy + 241), (x + u + 19, oy + 241)], shade(MAIL, 0.6), 2).line([(x + u - 13, oy + 238), (x + u - 10, oy + 276)], shade(MAIL, 1.5), 3)
        straw_tuft(p, x + u, oy + 283, 90, 7, 9, 2.6)
    # his arms are tied to the rails
    c = (128, 78, 148)
    y = oy + 154
    p.poly([(x + 30, y + 6), (x + 62, y - 26), (x + 74, y - 14), (x + 46, y + 28)], shade(c, 0.86))
    straw_tuft(p, x + 68, y - 22, -45, 10, 22, 2.4)
    p.poly([(x - 32, y + 6), (x - 66, y - 18), (x - 74, y - 4), (x - 46, y + 28)], shade(c, 1.12))
    straw_tuft(p, x - 71, y - 13, 200, 10, 22, 2.4)
    # the coat: an old carpet with a sieve on the chest
    p.poly([(x - 42, y), (x + 42, y - 2), (x + 50, y + 18), (x + 50, y + 80), (x + 22, y + 73), (x, y + 84), (x - 24, y + 73), (x - 50, y + 82), (x - 52, y + 20)], c)
    p.disc(x + 6, y + 30, 23, shade(MAIL, 0.7)).disc(x + 6, y + 30, 19, MAIL)
    for i in range(-2, 3):
        k = math.sqrt(max(0, 18 ** 2 - (i * 7) ** 2))
        p.line([(x + 6 + i * 7, y + 30 - k), (x + 6 + i * 7, y + 30 + k)], shade(MAIL, 0.55), 1).line([(x + 6 - k, y + 30 + i * 7), (x + 6 + k, y + 30 + i * 7)], shade(MAIL, 0.55), 1)
    for v in (62, 74):
        p.line([(x - 48, y + v), (x + 48, y + v - 2)], GOLD, 3)
    for i in range(8):
        p.poly([(x - 45 + i * 12.5, y + 68), (x - 40 + i * 12.5, y + 64), (x - 35 + i * 12.5, y + 68), (x - 40 + i * 12.5, y + 72)], RED, None)
    for u, v, q in ((-68, -14, 1), (66, -22, -1)):
        lashing(p, [(x + u - 8, y + v - 7 * q), (x + u + 8, y + v + 7 * q)])
    lashing(p, [(ox - 2, y + 48), (x - 46, y + 52), (x + 2, y + 54), (x + 46, y + 51), (ox + 145, y + 45)], (x + 30, y + 52))
    # the head, a pot on it, and a feather duster for a plume
    tx, ty = 984 - GIANT_AT[0], 216 - GIANT_AT[1]           # where the forehead has to be
    k = 0.9
    hx, hy = tx + 47 * k, ty + 12 * k
    giant_head(p, hx, hy, k, 26)
    m = (190, 130, 74)
    f = lambda u, v: (hx + (u - 80) * k, hy + (v - 148) * k)
    p.poly([f(26, 112), f(30, 72), f(44, 60), f(108, 58), f(126, 70), f(132, 108)], m)
    p.poly([f(18, 110), f(136, 104), f(138, 114), f(20, 121)], shade(m, 1.3))
    p.line([f(40, 74), f(36, 106)], shade(m, 1.6), 4)
    p.line([f(56, 70), f(100, 68)], shade(m, 0.8), 2)
    straw_tuft(p, *f(78, 62), 270, 11, 26, 1.7, RED, 4)
    target_mark(p, tx, ty, 23)
    # (the landing's post stands in front of the planks)
    q = pile((224, 60, 49))
    p.paste(q, 968 - GIANT_AT[0] - q.w // 2, 386 - GIANT_AT[1] - q.h // 2)
    return p


# he lies in four pieces, for the planks are his belly: name, and the piece's middle in cells from the bridge's upper left corner
DOWN = {"head": (-1.0, 1.5), "arm": (1.6, -0.72), "helm": (3.1, 3.95), "boots": (6.55, 1.5)}


def giant_down():
    """What is seen of him when he lies across the brook: head, hands and boots."""
    coat = (128, 78, 148)
    out = {}
    # the head on the near bank, looking at the sky
    p = Pic(150, 150)
    hx, hy, skin = 74, 76, (226, 196, 142)
    straw_tuft(p, hx + 36, hy, 0, 15, 36, 2.4)
    p.oval(hx - 50, hy - 56, hx + 44, hy + 56, skin)
    p.line([(hx - 42, hy - 27), (hx - 6, hy - 33), (hx + 34, hy - 29)], shade(skin, 0.7), 2)
    for i in range(5):
        p.line([(hx - 35 + i * 14, hy - 35), (hx - 31 + i * 14, hy - 23)], shade(skin, 0.55), 2)
    for v in (-20, 20):
        p.line([(hx + 4 - 8, hy + v - 8), (hx + 4 + 8, hy + v + 8)], BLACK, 4).line([(hx + 4 + 8, hy + v - 8), (hx + 4 - 8, hy + v + 8)], BLACK, 4)
    p.oval(hx + 19, hy - 8, hx + 34, hy + 8, (110, 50, 56))
    target_mark(p, hx - 27, hy, 19)
    p.oval(hx - 37, hy - 9, hx - 19, hy + 8, (150, 154, 164)).oval(hx - 33, hy - 6, hx - 28, hy - 2, (222, 226, 232), None)      # there it is
    out["head"] = p
    # one arm in the water, and the coat that looks out from under the planks
    p = Pic(260, 78)
    p.poly([(36, 78), (50, 66), (150, 62), (232, 66), (236, 78)], coat).line([(48, 71), (236, 71)], GOLD, 3)
    p.poly([(98, 72), (136, 70), (70, 18), (44, 30)], coat)
    straw_tuft(p, 54, 22, -120, 11, 26, 1.7)
    for q in range(3):
        a = 14 + 9 * q
        p.d.arc([52 - a * 1.5, 12 - a * 0.5, 52 + a * 1.5, 12 + a * 0.5], 180, 360, fill=(206, 232, 246), width=2)
    out["arm"] = p
    # the other one; and his helmet floats
    p = Pic(300, 96)
    p.poly([(6, 8), (16, 24), (112, 28), (206, 22), (210, 8)], coat).line([(16, 14), (208, 14)], GOLD, 3)
    p.poly([(58, 18), (96, 18), (34, 72), (8, 60)], coat)
    straw_tuft(p, 18, 68, 120, 11, 26, 1.7)
    u, v, m = 218, 56, (190, 130, 74)
    for a in (34, 44):
        p.d.ellipse([u - a, v - 2 - a * 0.3, u + a, v + 18 + a * 0.3], outline=(206, 232, 246), width=2)
    p.poly([(u - 29, v - 14), (u + 29, v - 14), (u + 24, v + 14), (u - 24, v + 14)], m).oval(u - 32, v - 23, u + 32, v - 5, shade(m, 1.3)).oval(u - 26, v - 20, u + 26, v - 8, shade(m, 0.5))
    straw_tuft(p, u + 24, v + 2, 10, 7, 22, 1.4, RED, 4)
    out["helm"] = p
    # legs and buckets on the far bank
    p = Pic(120, 130)
    for k in (-1, 1):
        y = 65 + k * 32
        p.box(6, y - 10, 66, y + 10, WOOD)
        p.poly([(46, y - 22), (90, y - 16), (90, y + 16), (46, y + 22)], MAIL)
        p.line([(55, y - 20), (55, y + 20)], shade(MAIL, 0.6), 2).line([(52, y - 14), (86, y - 10)], shade(MAIL, 1.5), 3)
        straw_tuft(p, 93, y, 0, 9, 16, 2.2)
    out["boots"] = p
    return out


def bump_stars():
    """They go round his head (the game turns them)."""
    p = Pic(120, 120)
    for k in range(5):
        a = 2 * math.pi * k / 5
        p.poly(star_points(60 + 48 * math.cos(a), 60 + 48 * math.sin(a), 9, 4, 5, a), GOLD)
    return p


def nathan(i):
    """The prophet leans on the fence. He has a story to tell, and lifts a finger (2 Samuel 12)."""
    p = Pic(84, 88)
    x = 40
    c = (150, 104, 74)
    body(p, x, 40, 88, 15, 20, c, belt=(228, 196, 120), feet=None)
    p.line([(x + 6, 44), (x + 9, 86)], shade(c, 0.75), 2)
    head(p, x, 27, 12, (222, 172, 124), "dots", (0, 0, 2, 0)[i], ("flat", "o", "shout", "flat")[i], beard=((240, 238, 232), "long"))
    p.d.chord([x - 14, 11, x + 14, 40], 180, 360, fill=(236, 226, 204), outline=BLACK)          # his head cloth
    p.poly([(x - 14, 25), (x - 10, 25), (x - 12, 42), (x - 18, 44)], (236, 226, 204)).poly([(x + 14, 25), (x + 10, 25), (x + 12, 42), (x + 18, 44)], (236, 226, 204))
    p.line([(x - 13, 20), (x + 13, 20)], (178, 70, 62), 3)
    skin = (222, 172, 124)
    arm(p, x - 13, 48, [(-9, 14), (4, 24)], shade(c, 0.86), skin)
    if i in (0, 3):
        arm(p, x + 13, 48, [(9, 14), (-2, 24)], shade(c, 0.86), skin)
    else:
        hx, hy = arm(p, x + 13, 48, [(11, 6), (13 + (i == 2) * 3, -12)], shade(c, 0.86), skin)
        p.line([(hx, hy), (hx + (i == 2) * 3, hy - 13)], BLACK, 6).line([(hx, hy), (hx + (i == 2) * 3, hy - 12)], skin, 4)
    return p


def traveller(i):
    """There came a traveller unto the rich man (2 Samuel 12:4), and he is hungry."""
    p = Pic(112, 92)
    x = 56
    c, skin = (178, 92, 84), (222, 172, 124)
    ground(p, x, 86, 44, 5)
    body(p, x, 38, 76, 14, 17, c, feet=None)
    head(p, x, 25, 12, skin, "wide", (-2, -2, 0, -2)[i], ("grin", "o", "smile", "grin")[i], beard=((96, 64, 44), "full"))
    p.d.chord([x - 14, 8, x + 14, 38], 180, 360, fill=(110, 150, 190), outline=BLACK)                   # a turban, dusty from the way
    p.d.arc([x - 13, 11, x + 13, 30], 200, 340, fill=(160, 196, 226), width=3)
    if i == 2:
        p.oval(x + 2, 32, x + 9, 38, (232, 110, 120))                                               # his tongue
    p.poly([(x - 9, 42), (x + 9, 42), (x + 5, 58), (x, 62), (x - 5, 58)], WHITE)                       # a napkin
    # the table, laid; there is nothing on the plate yet
    p.poly([(10, 62), (102, 62), (108, 80), (4, 80)], WHITE).box(4, 80, 108, 88, shade(WHITE, 0.86))
    for k in range(8):
        p.d.rectangle([6 + k * 13, 81, 11 + k * 13, 87], fill=(214, 84, 76))
    p.oval(x - 17, 64, x + 17, 77, (214, 224, 236)).oval(x - 11, 66, x + 11, 74, WHITE, (170, 180, 196))
    up = (0, -5, 0, -2)[i]
    for k in (-1, 1):
        u, v = x + k * 30, 60 + (up if k > 0 else -5 - up)
        arm(p, x + k * 13, 46, [(k * 9, 9), (u - x - k * 13, v - 46)], shade(c, 0.86), skin)
        p.line([(u, v - 1), (u, v - 25)], BLACK, 5).line([(u, v - 1), (u, v - 24)], (206, 212, 222), 3)
        if k < 0:                                                                                 # fork, and knife
            for q in (-4, 0, 4):
                p.line([(u + q, v - 24), (u + q, v - 34)], BLACK, 3)
            p.line([(u - 5, v - 24), (u + 5, v - 24)], BLACK, 3)
            for q in (-4, 0, 4):
                p.line([(u + q, v - 25), (u + q, v - 33)], (206, 212, 222), 1)
        else:
            p.poly([(u - 3, v - 20), (u - 3, v - 37), (u + 4, v - 32), (u + 3, v - 20)], (226, 232, 240))
        p.disc(u, v, 5, skin)
    return p


def lick(i):
    """Salt!"""
    p = Pic(66, 60)
    c = (236, 226, 208)
    p.oval(10, 47, 60, 58, (0, 0, 0, 46), None)
    for x in (20, 27, 44, 51):
        p.box(x, 38, x + 4, 53, shade(c, 0.76))
    p.oval(15, 22, 59, 45, c)
    p.poly([(56, 26), (64, 20 - (i % 2) * 3), (61, 32)], c)
    x, y = 17, 15 + (0, 2, 0, -2)[i]
    p.poly([(18, 36), (28, 24), (x + 9, y - 3), (x + 1, y + 7)], c, None)
    p.line([(18, 36), (x + 1, y + 7)], BLACK).line([(28, 24), (x + 9, y - 3)], BLACK)
    for k in (0, 5):
        p.d.arc([x + 1 + k, y - 14, x + 15 + k, y + 4], 180, 300, fill=(92, 76, 66), width=4)
    p.poly([(x - 9, y + 5), (x + 1, y - 5), (x + 11, y - 2), (x + 8, y + 7), (x - 5, y + 10)], c)
    p.oval(x + 8, y - 2, x + 16, y + 3, shade(c, 0.8))
    if i in (0, 2):
        p.d.arc([x - 2, y - 2, x + 4, y + 3], 190, 350, fill=BLACK, width=2)                               # eyes shut: how good this is
    else:
        p.dot(x + 1, y, BLACK).dot(x + 1, y + 1, BLACK).dot(x + 2, y, BLACK)
    q = [(x - 7, y + 6), (x - 13, y + (4 if i == 1 else 8 if i == 3 else 6))]
    p.line(q, BLACK, 6).line(q, (240, 120, 140), 4)
    return p


def spit(i):
    """The golden sheep's jet of water: from its mouth, at (58, 8), into the canal."""
    p = Pic(66, 76)
    a, b = (226, 248, 250), (150, 214, 226)
    q = curve((58, 8), (28, 2), (22, 60), 14)
    p.d.line(q, fill=(70, 150, 170, 200), width=8, joint="curve")
    p.d.line(q, fill=b, width=6, joint="curve")
    for k in range(4):
        n = int((k / 4 + i / 16) * 14)
        p.d.line(q[n:n + 3], fill=a, width=4)
    for r in (8, 14):
        r += i * 1.5
        p.d.ellipse([22 - r, 64 - r * 0.4, 22 + r, 64 + r * 0.4], outline=a, width=2)
    for k in range(4):
        u = (k / 4 + i / 4) % 1
        x, y = 22 + (k - 1.5) * 9 * (0.5 + u), 60 - 22 * u * (1 - u) * 2
        p.d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=a, outline=b)
    return p


def grazing_king(i):
    """He was driven from men, and did eat grass as oxen, till his hairs were grown like eagles' feathers, and his nails
    like birds' claws (Daniel 4:33). It is Nebuchadnezzar, and it agrees with him."""
    p = Pic(118, 72)
    skin, robe, hair = (222, 172, 124), (70, 96, 176), (150, 120, 84)
    p.oval(10, 57, 112, 71, (0, 0, 0, 50), None)
    # knees and feet, a robe with a royal hem that has seen better days
    p.poly([(86, 44), (108, 52), (113, 62), (84, 64)], skin).poly([(104, 57), (114, 55), (113, 66), (103, 65)], shade(skin, 0.86))
    p.poly([(44, 26), (66, 17), (92, 20), (104, 34), (103, 54), (94, 49), (88, 57), (78, 50), (68, 58), (58, 50), (48, 53)], robe)
    p.line([(47, 47), (57, 45), (68, 52), (78, 44), (88, 51), (94, 43), (102, 47)], GOLD, 3)
    for x, y in ((62, 30), (78, 27), (90, 35), (70, 41)):
        p.poly(star_points(x, y, 5, 2, 5), GOLD, None)
    # arms, and his nails
    for x in (42, 58):
        p.poly([(x + 3, 38), (x + 13, 38), (x + 7, 62), (x - 3, 62)], skin if x < 50 else shade(skin, 0.86))
        for k in range(3):
            p.line([(x - 2 + k * 4, 62), (x - 6 + k * 4, 68)], BLACK, 3).line([(x - 2 + k * 4, 62), (x - 5 + k * 4, 67)], (246, 236, 206), 1)
    down = i in (1, 2)
    x, y = (24, 44) if down else (28, 26)
    # his hair, like feathers, and his beard
    for k in range(6):
        p.poly([(x + 6, y - 13 + k * 3), (x + 30 - k, y - 9 + k * 6), (x + 25 - k * 2, y - 1 + k * 5)], shade(hair, 0.86 + 0.07 * (k % 3)))
    p.oval(x - 13, y - 13, x + 13, y + 13, skin)
    p.poly([(x - 13, y + 3), (x - 4, y + 5), (x + 8, y + 2), (x + 13, y + 6), (x + 7, y + 17), (x + 1, y + 13), (x - 3, y + 21), (x - 7, y + 14), (x - 13, y + 17)], hair)
    p.d.chord([x - 14, y - 14, x + 14, y + 12], 190, 350, fill=hair, outline=BLACK)
    for u in (-7, 3):
        if i == 3:
            p.d.arc([x + u - 4, y - 4, x + u + 4, y + 4], 190, 350, fill=BLACK, width=2)                      # delicious
        else:
            p.oval(x + u - 4, y - 5, x + u + 4, y + 4, WHITE).box(x + u - 3, y - 1 + down, x + u - 2, y + 1 + down, BLACK)
    p.poly([(x - 9, y - 10), (x - 14, y - 23), (x - 5, y - 18), (x + 1, y - 27), (x + 5, y - 18), (x + 14, y - 21), (x + 11, y - 8)], GOLD)      # the crown sits askew
    p.disc(x + 1, y - 14, 2, RED)
    # what he eats
    g = (84, 160, 62)
    n = 5 if not down else 7
    for k in range(n):
        a = math.radians((150 if not down else 200) + k * (60 if not down else 50) / n - (6 if i == 3 else 0))
        p.line([(x - 9, y + 7), (x - 9 + 15 * math.cos(a), y + 7 + 15 * abs(math.sin(a)) * (1 if down else -0.4) + (3 if not down else 0))], shade(g, 0.8 + 0.15 * (k % 3)), 2)
    return p


def wolf_and_lamb(i):
    """The wolf also shall dwell with the lamb (Isaiah 11:6). The wolf sleeps well."""
    p = Pic(128, 66)
    g = (128, 134, 150)
    p.oval(6, 46, 122, 65, (0, 0, 0, 50), None)
    b = (0, 1, 1)[i]
    # the wolf, curled up on the left
    p.d.arc([4, 22, 44, 62], 60, 200, fill=BLACK, width=15)
    p.d.arc([5, 23, 43, 61], 62, 198, fill=shade(g, 0.86), width=12)
    p.oval(12, 14 - b, 76, 56, g)
    for x in (26, 38, 50):
        p.d.arc([x - 8, 20 - b, x + 8, 34], 200, 330, fill=shade(g, 0.74), width=2)
    x, y = 66, 42
    p.poly([(x - 14, y - 12), (x - 12, y - 25), (x - 3, y - 14)], g).poly([(x + 4, y - 14), (x + 12, y - 24), (x + 13, y - 11)], g)
    p.oval(x - 17, y - 16, x + 15, y + 12, g)
    p.poly([(x - 6, y - 2), (x + 14, y - 5), (x + 27, y + 4), (x + 25, y + 11), (x + 4, y + 13), (x - 8, y + 8)], (206, 210, 220))
    p.oval(x + 20, y, x + 29, y + 7, (46, 42, 52))
    p.d.arc([x - 8, y - 9, x, y - 2], 10, 170, fill=BLACK, width=2)
    p.d.arc([x + 4, y - 10, x + 12, y - 3], 10, 170, fill=BLACK, width=2)
    p.d.arc([x + 2, y - 2, x + 22, y + 11], 40, 140, fill=BLACK, width=2)
    p.poly([(x + 9, y + 9), (x + 13, y + 9), (x + 11, y + 14)], WHITE)
    # the lamb does not
    u, v = 104 + (0, 0, 1)[i], 44
    for a, c, r in ((u - 12, v + 1, 9), (u - 2, v - 8, 10), (u + 10, v - 5, 10), (u + 13, v + 6, 9), (u, v + 7, 11)):
        p.disc(a, c, r, WHITE)
    p.d.ellipse([u - 14, v - 12, u + 16, v + 13], fill=WHITE)
    p.d.rounded_rectangle([u - 11, v - 9, u + 7, v + 14], 7, fill=(92, 80, 84), outline=BLACK)
    p.oval(u - 9, v - 16, u + 5, v - 5, WHITE)
    for k in (-1, 1):
        p.poly([(u - 2 + k * 9, v - 5), (u - 2 + k * 19, v - 7), (u - 2 + k * 17, v + 1), (u - 2 + k * 10, v)], (92, 80, 84))
        p.disc(u - 2 + k * 5, v, 5, WHITE)
        look = (-3, 0, 2)[i]
        p.box(u - 2 + k * 5 + look - 1, v - 1, u - 2 + k * 5 + look, v + 1, BLACK)
    p.line([(u - 6, v + 9), (u - 3, v + 7), (u, v + 9), (u + 3, v + 7)], (240, 220, 220), 2)
    return p


def in_the_basket(i):
    """An ark of bulrushes, and a child in it (Exodus 2:3)."""
    p = Pic(100, 84)
    w = (226, 244, 252, 220)
    for r in (40, 47):
        p.d.ellipse([50 - r, 62 - r * 0.32, 50 + r, 62 + r * 0.32], outline=w, width=2)
    c = (206, 160, 92)
    # the child: a tuft of hair, and it waves
    p.oval(22, 28, 78, 50, shade(c, 0.5))
    p.poly([(26, 46), (30, 34), (58, 32), (74, 38), (76, 50), (40, 54)], (150, 192, 240))
    for x, y in ((56, 40), (66, 44), (60, 47)):
        p.disc(x, y, 2, WHITE, None)
    p.disc(38, 34, 13, (238, 196, 150))
    p.d.arc([33, 14, 43, 26], 200, 420, fill=(96, 62, 40), width=3)
    for u in (33, 42):
        p.box(u, 32, u + 1, 34, BLACK)
    p.d.chord([33, 34, 43, 44], 0, 180, fill=(150, 60, 70), outline=BLACK)
    hx, hy = ((62, 16), (70, 21), (54, 18))[i]
    rope(p, [(50, 38), (58, 30), (hx, hy)], (238, 196, 150), 5)
    p.disc(hx, hy, 5, (238, 196, 150))
    # the basket, daubed with slime and with pitch
    p.poly([(14, 40), (30, 48), (50, 51), (70, 48), (86, 40), (78, 66), (66, 74), (34, 74), (22, 66)], c)
    for y in (52, 59, 66):
        p.d.arc([12, y - 22, 88, y + 5], 25, 155, fill=shade(c, 0.70), width=2)
    for x in range(24, 80, 9):
        p.line([(x, 50), (x + (50 - x) * 0.14, 72)], shade(c, 0.78), 2)
    p.d.arc([12, 28, 88, 52], 0, 180, fill=BLACK, width=5)
    p.d.arc([13, 29, 87, 51], 0, 180, fill=shade(c, 1.3), width=3)
    return p


def swallow(p, x, y, up, to=-1, worm=False):
    """She, from the side; (x, y) is the tip of her beak, [to]: -1 she flies to the left, [up]: her wings."""
    b, belly = (40, 66, 150), (252, 246, 232)
    q = lambda *v: [(x - to * v[i], y + v[i + 1]) for i in range(0, len(v), 2)]
    # the far wing, the forked tail, body, throat, the near wing
    p.poly(q(20, -2, 36, -24 if up else 14, 45, -27 if up else 20, 32, 0), shade(b, 0.72))
    p.poly(q(34, -4, 62, -15, 48, -4, 63, 5, 36, 5), b)
    p.poly(q(6, -5, 13, -9, 24, -7, 38, -5, 42, 0, 36, 6, 22, 9, 11, 6), b)
    p.poly(q(12, 4, 22, 9, 36, 6, 40, 2, 26, 3), belly, None)
    p.poly(q(6, -5, 13, -9, 17, -3, 14, 6, 9, 4), (212, 92, 58), None)
    p.poly(q(5, -5, 12, -10, 19, -7, 15, -3, 9, -3), b, None)
    p.poly(q(18, -4, 30, -4, 46, -30 if up else 24, 38, -27 if up else 21), shade(b, 1.12))
    p.poly(q(0, 0, 8, -4, 8, 2), (62, 58, 72))
    u, v = q(12, -5)[0]
    p.disc(u, v, 2, WHITE, None).dot(u, v, BLACK)
    if worm:
        w = curve(q(1, 1)[0], q(-7, 5)[0], q(0, 7)[0], 5) + curve(q(0, 7)[0], q(5, 10)[0], q(-2, 13)[0], 5)
        for r, c in ((3.6, BLACK), (2, (244, 150, 140))):
            for u, v in w:
                p.d.ellipse([u - r, v - r, u + r, v + r], fill=c)


def chicks(i):
    """The nest of mud under the ledge that is painted there (swallows_nest), from the same corner: three who are always
    hungry, and she, who comes back with a worm. 0: they wait; 1, 2: she comes; 3, 4: one of them gets it; 5: she is off."""
    p = Pic(192, 96)
    for k, x in enumerate((38, 56, 74)):
        fed = k == 2 and i in (4, 5)
        wide = i > 0 and not fed
        y = 49 - (3 if wide and (i + k) % 2 else 0) + (2 if i == 0 else 0)
        down = [(214, 206, 204), (200, 196, 206), (222, 210, 196)][k]
        for u in (-4, 0, 4):                                                     # fluff
            p.line([(x + u * 0.5, y - 9), (x + u, y - 13)], (96, 88, 98))
        p.disc(x, y, 10, down)
        for u in (-5, 5):
            if fed:
                p.d.arc([x + u - 3, y - 6, x + u + 3, y], 190, 350, fill=BLACK, width=2)
            else:
                p.disc(x + u, y - 4, 3, WHITE).dot(x + u + 1, y - 5 if i else y - 4, BLACK).dot(x + u + 1, y - 4, BLACK)
        if wide:                                                                 # nothing but beak
            p.poly([(x - 9, y + 3), (x, y - 5), (x + 9, y + 3), (x, y + 13)], (252, 206, 60))
            p.poly([(x - 5, y + 3), (x, y - 1), (x + 5, y + 3), (x, y + 9)], (214, 62, 72), None)
        else:
            p.poly([(x - 4, y), (x + 4, y), (x, y + 5)], (252, 206, 60))
    # the cup: pellets of mud, one on the other, and a few straws
    c = (156, 114, 78)
    cup = [(27, 58)] + [(56 + 31 * math.cos(a), 60 + 27 * math.sin(a)) for a in np.linspace(math.pi - 0.1, 0.1, 15)] + [(85, 58)]
    p.poly(cup, c)
    m = Image.new("L", p.im.size, 0)
    ImageDraw.Draw(m).polygon(cup, fill=255)
    inside = np.asarray(m) > 0
    for r in range(5):
        for u in range(9):
            x, y = 26 + u * 8 + (r % 2) * 4, 62 + r * 6
            if y + 3 < 96 and inside[y - 3:y + 4, x - 4:x + 5].all():
                p.oval(x - 4, y - 3, x + 4, y + 3, shade(c, (0.86, 1.0, 1.16)[(u * 2 + r) % 3]), shade(c, 0.6))
    for (x, y), (u, v) in (((36, 66), (25, 71)), ((70, 74), (83, 79)), ((52, 82), (47, 91))):
        p.line([(x, y), (u, v)], BLACK, 4).line([(x, y), (u, v)], STRAW, 2)
    p.d.rounded_rectangle([24, 55, 88, 63], 4, fill=shade(c, 1.24), outline=BLACK)
    for x in range(32, 84, 9):
        p.line([(x, 57), (x + 3, 61)], shade(c, 0.8))
    if i:
        x, y, up, to = ((124, 32, 1, -1), (102, 36, 0, -1), (84, 47, 1, -1), (84, 47, 0, -1), (182, 32, 1, 1))[i - 1]
        swallow(p, x, y, up, to, i < 4)
    return p


def herdsman(i, c, cloth, left=False):
    """One of those who quarrel over the water (Genesis 13:7): he shakes his fist."""
    p = Pic(76, 92)
    x = 38
    ground(p, x, 86, 20)
    body(p, x, 40, 80, 13, 16, c, belt=(90, 62, 48), stripe=shade(c, 0.78))
    skin = (222, 172, 124)
    head(p, x, 27, 12, skin, "angry", 2, ("shout", "grin", "shout", "sad")[i], beard=((70, 50, 40), "full"))
    p.d.chord([x - 14, 11, x + 14, 40], 180, 360, fill=cloth, outline=BLACK)
    p.poly([(x - 14, 25), (x - 9, 25), (x - 12, 40), (x - 18, 42)], cloth)
    p.line([(x - 13, 20), (x + 13, 20)], BLACK, 3)
    # the crook
    p.line([(x - 20, 84), (x - 20, 22)], BLACK, 6).line([(x - 20, 84), (x - 20, 22)], (150, 104, 60), 4)
    p.d.arc([x - 29, 12, x - 18, 26], 180, 20, fill=BLACK, width=6)
    p.d.arc([x - 28, 13, x - 19, 25], 180, 20, fill=(150, 104, 60), width=4)
    arm(p, x - 11, 46, [(-8, 8), (-9, 12)], shade(c, 0.86), skin)
    up = (0, -7, 0, -3)[i]
    hx, hy = arm(p, x + 12, 46, [(12, 4), (18, -14 + up)], shade(c, 0.86), skin)
    p.disc(hx, hy, 6, skin).line([(hx - 3, hy - 2), (hx + 3, hy - 2)], shade(skin, 0.7))
    if up:
        for a in (-60, -20, 20):
            u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.line([(hx + 10 * u, hy + 10 * v), (hx + 15 * u, hy + 15 * v)], (222, 62, 66), 2)
    if left:
        p.im = p.im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return p


def looks(i):
    """Two eyes for the sheep in the pen: they follow whoever walks by, and blink."""
    p = Pic(16, 9)
    for x in (3.5, 11.5):
        if i == 3:
            p.line([(x - 3, 4), (x + 3, 4)], BLACK)
        else:
            p.d.ellipse([x - 3, 1, x + 3, 7], fill=WHITE)
            u = (-1, 1, 1)[i]
            p.d.rectangle([x + u - 1, 3, x + u, 5], fill=BLACK)
    return p


def bubble(lines, w, h, tail=(0.2, 1), c=WHITE, line=BLACK):
    """Something said: [lines] of (text, size, colour); [tail]: where it points to (0..1 of the width, 1 down or -1 up)."""
    p = Pic(w + 2, h + 16)
    y0 = 0 if tail[1] > 0 else 14
    p.d.rounded_rectangle([0, y0, w, y0 + h], 9, fill=c, outline=line)
    x = w * tail[0]
    y, k = (y0 + h, 1) if tail[1] > 0 else (y0, -1)
    p.poly([(x - 7, y), (x + 7, y), (x - 2, y + 13 * k)], c)
    p.d.rectangle([x - 6, y - 1, x + 5, y + 1], fill=c)
    total = sum(7 * q + 5 for _, q, _ in lines) - 5
    y = y0 + (h - total) // 2 + 1
    for text, q, col in lines:
        write(p, w / 2 + 1, y, text, col, q, True)
        y += 7 * q + 5
    return p


def smoke(i):
    """Over a chimney or an altar."""
    p = Pic(40, 70)
    for k in range(3):
        t = (k + i / 4) / 3
        x, y, r = 20 + 7 * math.sin(t * 6), 62 - 54 * t, 4 + 8 * t
        p.d.ellipse([x - r, y - r, x + r, y + r], fill=(236, 236, 240, int(200 * (1 - t) + 20)), outline=(150, 154, 170, int(190 * (1 - t))))
    return p


def lion_eye(i):
    """The hedge lion's eye, two daisies big: it looks about, and blinks. 4, 5: somebody has taken its sheep."""
    p = Pic(64, 58)
    lid = (226, 194, 92)
    p.oval(12, 14, 52, 50, WHITE)
    if i < 4:
        u = (-7, -7, 3, 0)[i]
        if i == 3:
            p.oval(12, 14, 52, 50, lid).d.arc([14, 18, 50, 46], 15, 165, fill=BLACK, width=3)
        else:
            p.oval(24 + u, 22, 42 + u, 44, (70, 48, 40)).oval(28 + u, 25, 34 + u, 31, WHITE, None)
            p.d.chord([12, 14, 52, 50], 195, 345, fill=lid, outline=BLACK)
        p.line([(12, 12), (28, 5), (50, 10)], BLACK, 5)
    else:
        u = -3 if i == 4 else 3
        p.oval(26 + u, 27, 42 + u, 45, (70, 48, 40)).oval(30 + u, 30, 35 + u, 35, WHITE, None)
        p.poly([(10, 20), (20, 10), (54, 24), (54, 32)], lid)
        p.line([(8, 14), (54, 30)], BLACK, 7)
        p.d.polygon([(56, 34), (61, 45), (51, 45)], fill=(150, 210, 250), outline=BLACK)
        p.d.ellipse([51, 40, 61, 50], fill=(150, 210, 250), outline=BLACK)
        p.d.rectangle([53, 40, 59, 45], fill=(150, 210, 250))
    return p


def tail_tuft():
    """The tuft of the hedge lion's tail; it swings, though the rest of him is only a hedge."""
    c = (220, 132, 52)
    w, h = 74, 84

    def draw(d):                                               # a brush: round where it begins, and a tip that curls
        d.ellipse([13, 6, 61, 50], fill=1)
        d.polygon([(14, 30), (60, 30), (58, 44), (49, 60), (40, 70), (27, 82), (30, 70), (22, 58), (15, 44)], fill=1)
        for x, y in ((15, 40), (21, 53), (59, 39), (54, 52)):
            d.ellipse([x - 6, y - 8, x + 6, y + 8], fill=1)
        d.rectangle([30, 0, 44, 12], fill=1)
    q = leafy(w, h, draw, c, 8, 3)
    p = Pic(q.im.width, 2 * q.im.height)                       # (the picture's middle is where it hangs)
    p.im.alpha_composite(q.im, (0, q.im.height))
    p.d = ImageDraw.Draw(p.im)
    return p


def cheer(i):
    """Everybody in the stand is beside himself."""
    p = Pic(150, 54)
    rng = np.random.default_rng(3)
    for k in range(12):
        u = (k / 12 + i / 3) % 1
        x, y = 8 + rng.uniform(0, 134), 50 - 44 * u + 6 * math.sin(k)
        c = [RED, GOLD, (110, 128, 232), WHITE, PINK][k % 5]
        if k % 3 == 0:                                         # hats in the air, and paper
            p.poly([(x - 8, y + 3), (x + 8, y + 3), (x + 4, y - 7), (x - 4, y - 7)], c).line([(x - 11, y + 4), (x + 11, y + 4)], BLACK, 3)
        else:
            a = k + i * 1.3
            p.poly([(x + 5 * math.cos(a + b), y + 4 * math.sin(a + b)) for b in (0, 1.57, 3.14, 4.71)], c)
    return p


def gardener(i):
    """Snip, snip: he has got as far as the bear's ears."""
    p = Pic(86, 104)
    x = 34
    for u in (14, 46):                                    # his ladder
        p.box(u, 30, u + 4, 102, shade(WOOD, 1.2))
    for y in range(40, 100, 12):
        p.box(18, y, 46, y + 3, shade(WOOD, 1.4))
    body(p, x, 38, 74, 12, 14, (92, 138, 160), belt=(120, 76, 46), feet=(80, 60, 50))
    p.poly([(x - 8, 46), (x + 8, 46), (x + 10, 70), (x - 10, 70)], (110, 156, 82))
    head(p, x, 25, 11, SKIN, "dots" if i else "glad", 2, "smile", beard=((150, 90, 50), "full"))
    p.oval(x - 21, 11, x + 21, 21, (236, 204, 116)).d.chord([x - 12, 2, x + 12, 28], 180, 360, fill=(236, 204, 116), outline=BLACK)
    p.box(x - 12, 11, x + 12, 15, (196, 74, 60))
    k = 9 if i else 3
    hx, hy = x + 28, 42                                   # the shears
    p.line([(hx, hy), (hx + 22, hy - k)], BLACK, 6).line([(hx, hy), (hx + 21, hy - k)], (206, 212, 222), 4)
    p.line([(hx, hy), (hx + 22, hy + k - 2)], BLACK, 6).line([(hx, hy), (hx + 21, hy + k - 2)], (206, 212, 222), 4)
    arm(p, x + 10, 44, [(8, 4 - k // 3), (17, -3 - k // 2)], (78, 120, 140), SKIN)
    arm(p, x + 10, 48, [(8, 8), (17, 0 + k // 2)], (78, 120, 140), SKIN)
    return p


def snip(i):
    """Leaves fly."""
    p = Pic(40, 40)
    rng = np.random.default_rng(2)
    for k in range(6):
        t = ((k / 6) + i / 4) % 1
        x, y = 6 + rng.uniform(0, 26), 4 + t * 32
        p.poly([(x, y), (x + 4, y - 2), (x + 7, y + 2), (x + 3, y + 3)], shade(HEDGE, 1.2))
    return p


def key(p, x, y, deg, c, r=26):
    """A key that hangs from (x, y): its ring there, its bit at the other end; [deg]: where it points to (90: down)."""
    ux, uy = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    q = lambda t, w: (x + t * ux - w * uy, y + t * uy + w * ux)
    p.poly([q(4, -3), q(r, -3), q(r, 9), q(r - 4, 9), q(r - 4, 5), q(r - 8, 5), q(r - 8, 9), q(r - 12, 9), q(r - 12, 3), q(4, 3)], c)
    p.line([q(8, 0), q(r - 2, 0)], shade(c, 1.5))
    u, v = q(5, 0)
    p.disc(u, v, 6, c).disc(u, v, 2, shade(c, 0.35), None)
    return p


def keeper(i):
    """The doorkeeper, asleep in his chair, and has been since the gate was new. All the keys hang from one finger."""
    p = Pic(118, 108)
    x = 46
    b = (0, 1, 2, 1)[i]
    ground(p, x + 2, 96, 32, 6)
    w = shade(WOOD, 0.9)
    p.box(x - 27, 18, x - 21, 94, w).box(x + 21, 18, x + 27, 94, w)                      # the chair's back
    p.d.rounded_rectangle([x - 23, 22, x + 23, 62], 6, fill=(178, 62, 66), outline=BLACK)
    for u, v in ((-14, 32), (0, 32), (14, 32), (-7, 44), (7, 44)):
        p.disc(x + u, v, 2, GOLD, None)
    p.box(x - 27, 62, x + 27, 72, w)
    c = (74, 100, 168)
    p.poly([(x - 14, 44 - b), (x + 14, 44 - b), (x + 19, 72), (x - 19, 72)], c)                # his belly goes up and down
    p.oval(x - 16, 48 - b, x + 16, 74, c).line([(x, 48), (x, 73)], shade(c, 0.7), 2)
    for v in (54, 61, 68):
        p.disc(x, v, 2, GOLD, None)
    for k in (-1, 1):
        p.poly([(x + k * 4, 70), (x + k * 15, 70), (x + k * 14, 92), (x + k * 5, 92)], shade(c, 0.8))
        p.oval(x + k * 10 - 9, 89, x + k * 10 + 8, 99, (80, 58, 48))
    head(p, x + 3, 34 + b, 12, SKIN, "shut", 0, "o" if b else "flat", beard=((236, 236, 232), "full"), blush=True)
    p.d.chord([x - 11, 16 + b, x + 17, 44 + b], 180, 360, fill=c, outline=BLACK)
    p.box(x - 12, 27 + b, x + 18, 31 + b, GOLD)
    arm(p, x - 14, 50, [(-7, 10), (2, 18)], shade(c, 0.86), SKIN)
    p.box(x + 61, 2, x + 64, 94, (150, 96, 50)).poly([(x + 62.5, 0), (x + 68, 6), (x + 62.5, 14), (x + 57, 6)], (190, 196, 208))       # his halberd leans at the wall
    # the other arm hangs over the side of the chair, and from its hand the ring with the keys
    u, v, t = x + 39, 66, (0, 2, 4, 2)[i]
    for deg, q in ((58, (206, 212, 224)), (124, (196, 122, 62)), (90, GOLD)):
        a = math.radians(deg + t)
        key(p, u + 9 * math.cos(a), v + 9 * math.sin(a), deg + t, q)
    p.d.ellipse([u - 11, v - 11, u + 11, v + 11], outline=BLACK, width=6)
    p.d.ellipse([u - 10, v - 10, u + 10, v + 10], outline=(214, 220, 230), width=4)
    arm(p, x + 14, 50, [(12, 4), (u - x - 14, 6)], shade(c, 0.86), SKIN)
    p.line([(u - 1, 57), (u - 1, 61)], shade(SKIN, 0.7))
    return p


def finder():
    """A gardener who has found the king's own bed sheet. His head and one arm are a sprite: he wonders."""
    p = Pic(150, 118)
    x = 104
    ground(p, x, 111, 24)
    body(p, x, 56, 104, 13, 16, (92, 138, 160), feet=(80, 60, 50))
    p.poly([(x - 9, 66), (x + 9, 66), (x + 12, 98), (x - 12, 98)], (110, 156, 82))
    # the sheet: royal purple, with stars, and a knot of the next one on it
    c = (128, 66, 160)
    p.poly([(10, 30), (30, 26), (52, 30), (76, 24), (79, 60), (73, 94), (53, 90), (35, 97), (13, 92), (7, 60)], c)
    for u in (24, 46, 66):
        p.line([(u, 32), (u + 1, 90)], shade(c, 0.76), 2)
    for u, v in ((18, 46), (38, 60), (60, 44), (22, 78), (58, 78)):
        p.poly(star_points(u, v, 7, 3, 5), GOLD, None)
    p.line([(10, 31), (30, 27), (52, 31), (76, 25)], GOLD, 3)
    p.poly([(12, 92), (2, 96), (4, 104), (14, 101), (20, 108), (22, 96)], (150, 192, 240))
    arm(p, x - 12, 62, [(-9, 1), (-18, -30)], (78, 120, 140), SKIN)
    return p


def wonders(i):
    """What moves of him: the part of his picture from (80, 6) on, 70 by 82 pixels."""
    p = Pic(150, 118)
    x = 104
    head(p, x, 42, 12, SKIN, "dots" if i != 1 else "wide", -3, ("flat", "o", "flat")[i], beard=((232, 230, 224), "full"))
    p.oval(x - 22, 27, x + 22, 38, (236, 204, 116)).d.chord([x - 13, 17, x + 13, 45], 180, 360, fill=(236, 204, 116), outline=BLACK)
    p.box(x - 13, 27, x + 13, 31, (90, 140, 80))
    if i == 1:                                                              # he scratches his head
        arm(p, x + 12, 62, [(12, -2), (12, -20)], (78, 120, 140), SKIN)
    else:
        arm(p, x + 12, 62, [(9, 12), (0, 22)], (78, 120, 140), SKIN)
    if i != 0:
        q = [(x + 24, 12), (x + 26, 7), (x + 32, 7), (x + 36, 11), (x + 33, 16), (x + 30, 19), (x + 30, 23)]
        p.line(q, BLACK, 6).line(q, GOLD, 3)
        p.disc(x + 30, 29, 2, GOLD)
    return picture(np.array(p.im.crop((80, 6, 150, 90))))


def backward_shade():
    """The shadow on the dial of Ahaz, which went ten degrees backward (2 Kings 20:11). It has not stopped since."""
    p = Pic(64, 64)
    p.poly([(32, 27), (62, 26), (64, 32), (62, 38), (32, 37)], (92, 84, 78, 170), None)
    p.disc(32, 32, 5, shade(GOLD, 0.8))
    return p


def brood(i):
    """A duck on her nest. She is a little cross that one egg lies outside."""
    p = Pic(60, 52)
    c = WHITE
    p.poly([(44, 26), (58, 16), (54, 32)], shade(c, 0.86))
    p.oval(12, 16, 52, 46, c)
    p.d.arc([20, 18, 46, 40], 20, 150, fill=shade(c, 0.74), width=2)
    y = (0, 0, -2, 0)[i]
    p.poly([(12, 34), (16, 14 + y), (28, 12 + y), (30, 32)], c, None)
    p.oval(8, 3 + y, 28, 22 + y, c)
    p.poly([(9, 11 + y), (-1 + 1, 15 + y), (10, 19 + y)] if i != 2 else [(9, 9), (0, 9), (10, 14), (1, 18), (10, 17)], (246, 156, 40))
    if i == 3:
        p.line([(13, 11), (18, 11)], BLACK, 2)
    else:
        p.disc(15, 11 + y, 2, BLACK, None)
        p.line([(11, 6 + y), (19, 8 + y)], BLACK, 2)
    return p


def ding():
    """He has been counted as a sheep."""
    p = bubble([("DING!", 3, (222, 62, 66))], 108, 36, (0.12, -1))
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
        s[f"gardens_zzz{i}"] = zzz(i)
        s[f"gardens_crow{i}"] = crow(i)
        s[f"gardens_lost{i}"] = lost(i)
        s[f"gardens_goat{i}"] = goat(i)
        s[f"gardens_snail{i}"] = snail(i)
        s[f"gardens_cat{i}"] = cat(i)
    for i in range(6):
        s[f"gardens_frog{i}"] = frog(i)
        s[f"gardens_donkey{i}"] = donkey(i)
        s[f"gardens_chicks{i}"] = chicks(i)
    for i in range(8):
        s[f"gardens_mole{i}"] = mole(i)
        s[f"gardens_psst{i}"] = now_and_then(bubble([("PSST!", 2, BLACK)], 70, 24, (0.14, 1)), i, (5, 6, 7))
        s[f"gardens_fox{i}"] = little_fox(i)
    for i in range(6):
        s[f"gardens_hidden{i}"] = hiding(i)
    for i in range(4):
        s[f"gardens_glad{i}"] = glad_tree(i)
    s["gardens_sword"] = flaming_sword()
    for i in range(10):
        s[f"gardens_fish{i}"] = fish(i)
    s["gardens_dog0"], s["gardens_dog1"] = dog(0), dog(1)
    s["gardens_scare"] = scarecrow()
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
    s["gardens_shade"], s["gardens_tuft"] = backward_shade(), tail_tuft()
    s["gardens_flag"] = flag()
    s["gardens_giant"], s["gardens_stars"] = giant(), bump_stars()
    for k, v in giant_down().items():
        s["gardens_giant_" + k] = v
    for i in range(4):
        s[f"gardens_nathan{i}"] = nathan(i)
        s[f"gardens_traveller{i}"] = traveller((0, 1, 0, 2)[i])
        s[f"gardens_serpent{i}"] = serpent(i)
        s[f"gardens_lick{i}"] = lick(i)
        s[f"gardens_grazing{i}"] = grazing_king(i)
        s[f"gardens_wolf{i}"] = wolf_and_lamb((0, 1, 0, 2)[i])
        s[f"gardens_basket{i}"] = in_the_basket((0, 1, 0, 2)[i])
        s[f"gardens_spit{i}"] = spit(i)
        s[f"gardens_herdsman{i}"] = herdsman(i, (96, 140, 90), (236, 226, 204))
        s[f"gardens_lotsman{i}"] = herdsman((i + 1) % 4, (96, 120, 190), (230, 190, 90), True)
        s[f"gardens_smoke{i}"] = smoke(i)
        s[f"gardens_looks{i}"] = looks(i)
        s[f"gardens_lioneye{i}"] = lion_eye(i)
        s[f"gardens_snip{i}"] = snip(i)
        s[f"gardens_keeper{i}"] = keeper(i)
        s[f"gardens_wonders{i}"] = wonders((0, 1, 0, 2)[i])
        s[f"gardens_cheer{i}"] = cheer((0, 1, 2, 1)[i])
        s[f"gardens_brood{i}"] = brood(i)
    for i in range(2):
        s[f"gardens_lionhuff{i}"] = lion_eye(4 + i)
        s[f"gardens_gardener{i}"] = gardener(i)
    s["gardens_ding"] = ding()
    return {k: v.im for k, v in s.items()}      # sprites.py, run by itself, does not know this Pic
