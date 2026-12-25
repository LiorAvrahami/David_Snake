"""What moves in the sky, and the tools it is drawn with (paint_sky.py draws
the scenery with them, too): balloons, birds, hailstones that hang in the
air, angels, fireworks, and all who come to see the crown. Side views where a
thing is only known from the side. Most frames of the shooting stars and the
fireworks are an empty picture: that is how they come and go.

    python3 art_sky.py OUT.png [scale]     a sheet to look at"""
import math

import numpy as np
from PIL import Image, ImageDraw

from sprites import BLACK, Pic, shade, star_points

C = 48
WHITE = (250, 250, 252)
INK = (40, 42, 78)
GOLD = (250, 206, 60)
SKIN = (232, 186, 144)


# ----------------------------------------------------------------- the tools

def masked(im, mask):
    """[im] where [mask] (an image of mode L) is set."""
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


class Fig(Pic):
    """A drawing at any size: all measures are [k] pixels, line widths [kw]."""

    def __init__(self, w, h, k=1.0, kw=None):
        super().__init__(int(math.ceil(w * k)), int(math.ceil(h * k)))
        self.k, self.kw = k, k if kw is None else kw

    def _w(self, width):
        return max(1, int(round(width * self.kw)))

    def disc(self, x, y, r, fill, line=BLACK):
        k = self.k
        self.d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=fill, outline=line)
        return self

    def oval(self, x0, y0, x1, y1, fill, line=BLACK):
        self.d.ellipse([x0 * self.k, y0 * self.k, x1 * self.k, y1 * self.k], fill=fill, outline=line)
        return self

    def box(self, x0, y0, x1, y1, fill, line=BLACK):
        self.d.rectangle([x0 * self.k, y0 * self.k, x1 * self.k, y1 * self.k], fill=fill, outline=line)
        return self

    def rbox(self, x0, y0, x1, y1, r, fill, line=BLACK, width=1):
        self.d.rounded_rectangle([x0 * self.k, y0 * self.k, x1 * self.k, y1 * self.k], r * self.k, fill=fill, outline=line, width=width)
        return self

    def poly(self, pts, fill, line=BLACK):
        self.d.polygon([(x * self.k, y * self.k) for x, y in pts], fill=fill, outline=line)
        return self

    def line(self, pts, fill, width=1):
        self.d.line([(x * self.k, y * self.k) for x, y in pts], fill=fill, width=self._w(width), joint="curve")
        return self

    def rope(self, pts, fill, width, line=BLACK):
        """A line with an outline of its own and round ends."""
        w0 = self._w(width)
        for w, c in ((w0 + 2, line), (w0, fill)):
            if c is None:
                continue
            q = [(x * self.k, y * self.k) for x, y in pts]
            self.d.line(q, fill=c, width=w, joint="curve")
            for x, y in (q[0], q[-1]):
                self.d.ellipse([x - w / 2, y - w / 2, x + w / 2 - 1, y + w / 2 - 1], fill=c)
        return self

    def arc(self, x0, y0, x1, y1, a0, a1, fill, width=1):
        self.d.arc([x0 * self.k, y0 * self.k, x1 * self.k, y1 * self.k], a0, a1, fill=fill, width=self._w(width))
        return self

    def pie(self, x0, y0, x1, y1, a0, a1, fill, line=BLACK):
        self.d.pieslice([x0 * self.k, y0 * self.k, x1 * self.k, y1 * self.k], a0, a1, fill=fill, outline=line)
        return self

    def loop(self, x0, y0, x1, y1, color, width=1):
        """The outline of an oval."""
        self.d.ellipse([x0 * self.k, y0 * self.k, x1 * self.k, y1 * self.k], outline=color, width=self._w(width))
        return self

    def dot(self, x, y, fill):
        self.d.point([(x * self.k, y * self.k)], fill=fill)
        return self

    def put(self, im, x, y):
        """Another drawing with its middle there."""
        im = im.im if isinstance(im, Pic) else im
        x0, y0 = int(round(x * self.k - im.size[0] / 2)), int(round(y * self.k - im.size[1] / 2))
        a, b = max(0, -x0), max(0, -y0)
        c, d = min(im.size[0], self.w - x0), min(im.size[1], self.h - y0)
        if c > a and d > b:
            self.im.alpha_composite(im.crop((a, b, c, d)), (x0 + a, y0 + b))
        return self

    def write(self, text, x, y, h, *a, **k):
        """Letters [h] pixels high."""
        letters(self, text, x * self.k, y * self.k, h, *a, **k)
        return self


def Big(w, h):
    """A drawing whose measures are cells (line widths stay pixels)."""
    return Fig(w, h, C, 1)


# ------------------------------------------------------------------- letters

# strokes on a grid 6 high: every letter as somebody paints it on a board with a broad brush
GLYPHS = {
    "A": (4, [(0, 6), (2, 0), (4, 6)], [(0.8, 4), (3.2, 4)]), "B": (3.7, [(2.4, 3), (0, 3), (0, 0), (2.4, 0), (3.3, 0.7), (3.3, 2.2), (2.4, 3), (3.6, 3.8), (3.6, 5.2), (2.6, 6), (0, 6), (0, 3)]),
    "C": (3.8, [(3.8, 1), (2.8, 0), (1.2, 0), (0, 1.3), (0, 4.7), (1.2, 6), (2.8, 6), (3.8, 5)]), "D": (3.9, [(0, 0), (0, 6), (2.3, 6), (3.9, 4.5), (3.9, 1.5), (2.3, 0), (0, 0)]),
    "E": (3.3, [(3.3, 0), (0, 0), (0, 6), (3.3, 6)], [(0, 3), (2.6, 3)]), "F": (3.3, [(3.3, 0), (0, 0), (0, 6)], [(0, 3), (2.6, 3)]),
    "G": (3.9, [(3.8, 1), (2.8, 0), (1.2, 0), (0, 1.3), (0, 4.7), (1.2, 6), (2.8, 6), (3.9, 5), (3.9, 3.3), (2.3, 3.3)]), "H": (3.8, [(0, 0), (0, 6)], [(3.8, 0), (3.8, 6)], [(0, 3), (3.8, 3)]),
    "I": (0.4, [(0.2, 0), (0.2, 6)]), "J": (2.9, [(2.9, 0), (2.9, 4.8), (2.1, 6), (0.9, 6), (0, 5)]), "K": (3.7, [(0, 0), (0, 6)], [(3.5, 0), (0, 3.5)], [(1.3, 2.5), (3.7, 6)]),
    "L": (3.1, [(0, 0), (0, 6), (3.1, 6)]), "M": (4.8, [(0, 6), (0, 0), (2.4, 3.8), (4.8, 0), (4.8, 6)]), "N": (3.9, [(0, 6), (0, 0), (3.9, 6), (3.9, 0)]),
    "O": (4.1, [(1.3, 0), (2.8, 0), (4.1, 1.4), (4.1, 4.6), (2.8, 6), (1.3, 6), (0, 4.6), (0, 1.4), (1.3, 0)]), "P": (3.6, [(0, 6), (0, 0), (2.6, 0), (3.6, 0.9), (3.6, 2.5), (2.6, 3.4), (0, 3.4)]),
    "Q": (4.1, [(1.3, 0), (2.8, 0), (4.1, 1.4), (4.1, 4.6), (2.8, 6), (1.3, 6), (0, 4.6), (0, 1.4), (1.3, 0)], [(2.5, 4.4), (4.3, 6.4)]),
    "R": (3.7, [(0, 6), (0, 0), (2.5, 0), (3.5, 0.9), (3.5, 2.4), (2.5, 3.2), (0, 3.2)], [(1.8, 3.2), (3.7, 6)]),
    "S": (3.7, [(3.6, 1), (2.7, 0), (1.1, 0), (0.1, 0.9), (0.1, 2), (1, 2.8), (2.8, 3.2), (3.7, 4), (3.7, 5.1), (2.7, 6), (1, 6), (0, 5)]),
    "T": (4, [(0, 0), (4, 0)], [(2, 0), (2, 6)]), "U": (3.9, [(0, 0), (0, 4.6), (1.2, 6), (2.7, 6), (3.9, 4.6), (3.9, 0)]), "V": (4, [(0, 0), (2, 6), (4, 0)]),
    "W": (5.4, [(0, 0), (1.3, 6), (2.7, 1.6), (4.1, 6), (5.4, 0)]), "X": (3.9, [(0, 0), (3.9, 6)], [(3.9, 0), (0, 6)]), "Y": (4, [(0, 0), (2, 3), (4, 0)], [(2, 3), (2, 6)]),
    "Z": (3.8, [(0, 0), (3.8, 0), (0, 6), (3.8, 6)]),
    "0": (3.6, [(1.2, 0), (2.4, 0), (3.6, 1.4), (3.6, 4.6), (2.4, 6), (1.2, 6), (0, 4.6), (0, 1.4), (1.2, 0)]), "1": (1.7, [(0, 1.4), (1.5, 0), (1.5, 6)]),
    "2": (3.5, [(0, 1.2), (1, 0), (2.5, 0), (3.5, 1), (3.5, 2.3), (0, 6), (3.5, 6)]), "3": (3.5, [(0, 0.8), (1, 0), (2.5, 0), (3.4, 0.8), (3.4, 2.1), (2.3, 2.9), (3.5, 3.8), (3.5, 5.1), (2.5, 6), (1, 6), (0, 5.2)]),
    "4": (3.7, [(2.7, 6), (2.7, 0), (0, 4), (3.7, 4)]), "5": (3.5, [(3.3, 0), (0.3, 0), (0.1, 2.7), (2.3, 2.4), (3.5, 3.4), (3.5, 4.9), (2.4, 6), (0.9, 6), (0, 5.1)]),
    "6": (3.6, [(3.2, 0.3), (2, 0), (0.6, 1.2), (0, 3.4), (0, 4.8), (1.1, 6), (2.5, 6), (3.6, 4.9), (3.6, 3.6), (2.5, 2.6), (1.1, 2.7), (0, 3.8)]), "7": (3.5, [(0, 0), (3.5, 0), (1.2, 6)]),
    "8": (3.6, [(1.8, 2.8), (0.3, 2), (0.3, 0.8), (1.2, 0), (2.4, 0), (3.3, 0.8), (3.3, 2), (1.8, 2.8), (0, 3.8), (0, 5.1), (1, 6), (2.6, 6), (3.6, 5.1), (3.6, 3.8), (1.8, 2.8)]),
    "9": (3.6, [(0.4, 5.7), (1.6, 6), (3, 4.8), (3.6, 2.6), (3.6, 1.2), (2.5, 0), (1.1, 0), (0, 1.1), (0, 2.4), (1.1, 3.4), (2.5, 3.3), (3.6, 2.2)]),
    ".": (0.4, [(0.2, 5.8), (0.2, 6)]), ",": (0.5, [(0.4, 5.6), (0, 6.9)]), "!": (0.4, [(0.2, 0), (0.2, 3.8)], [(0.2, 5.8), (0.2, 6)]), "'": (0.4, [(0.2, 0), (0.2, 1.3)]), ":": (0.4, [(0.2, 1.8), (0.2, 2)], [(0.2, 5), (0.2, 5.2)]),
    "?": (3.3, [(0, 1.1), (0.9, 0), (2.4, 0), (3.3, 0.9), (3.3, 2), (1.6, 3.2), (1.6, 4.1)], [(1.6, 5.8), (1.6, 6)]), "-": (2.2, [(0, 3.2), (2.2, 3.2)]), "+": (3, [(0, 3.2), (3, 3.2)], [(1.5, 1.7), (1.5, 4.7)]),
    "/": (2.6, [(0, 6.4), (2.6, -0.4)]), ">": (4.4, [(0, 3), (4.4, 3)], [(2.7, 1.2), (4.4, 3), (2.7, 4.8)]), "<": (4.4, [(4.4, 3), (0, 3)], [(1.7, 1.2), (0, 3), (1.7, 4.8)]), " ": (2.2,),
    "=": (3, [(0, 2.2), (3, 2.2)], [(0, 4.2), (3, 4.2)]),
}


def wide(text, h, gap=1.7):
    """How many pixels wide a word is, its letters [h] pixels high."""
    return (sum(GLYPHS[c][0] + gap for c in text) - gap) * h / 6


def letters(p, text, x, y, h, color=INK, width=None, line=None, align="m", gap=1.7, turn=0.0):
    """Writes by hand, letters [h] pixels high; (x, y) is the middle of the word (align "l": of its left end). [line]: the colour
    of an outline."""
    w = wide(text, h, gap)
    k = h / 6
    b = width or max(2, round(h * 0.2))
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    x0 = -w / 2 if align == "m" else 0
    todo = []
    for ch in text:
        for stroke in GLYPHS[ch][1:]:
            todo.append([(x + (x0 + u * k) * c - (v * k - h / 2) * s, y + (x0 + u * k) * s + (v * k - h / 2) * c) for u, v in stroke])
        x0 += (GLYPHS[ch][0] + gap) * k
    for q, col in ((b + 4, line), (b, color)):
        if col is None:
            continue
        for pts in todo:
            p.d.line(pts, fill=col, width=int(q), joint="curve")
            for u, v in (pts[0], pts[-1]):
                p.d.ellipse([u - q / 2, v - q / 2, u + q / 2 - 1, v + q / 2 - 1], fill=col)
    return p


def sign(text, h=16, wood=(222, 176, 112), ink=(84, 48, 26), post=None, pad=10):
    """A board with a word on it (several lines: "A|B"); [post]: on a post so many pixels long."""
    rows = text.split("|")
    w, t = int(max(wide(r, h) for r in rows) + 2 * pad), int(len(rows) * h * 1.55 - 0.55 * h + 2 * pad)
    p = Pic(w + 6, t + 6 + (post or 0))
    if post:
        p.box(w / 2 - 3, t - 4, w / 2 + 6, t + post, shade(wood, 0.72))
    p.box(2, 5, w + 2, t + 5, shade(wood, 0.66)).box(2, 2, w + 2, t + 1, wood).line([(4, 4), (w, 4)], shade(wood, 1.4))
    for i, r in enumerate(rows):
        letters(p, r, w / 2 + 2, 2 + pad + h / 2 + i * h * 1.55, h, ink)
    return p


def bubble(text, h=14, left=True, tail=16):
    """What somebody says."""
    rows = text.split("|")
    w, t = int(max(wide(r, h) for r in rows) + 26), int(len(rows) * h * 1.6 - 0.6 * h + 22)
    p = Pic(w + 4, t + tail + 4)
    x = w * (0.26 if left else 0.74)
    d = -1 if left else 1
    p.d.rounded_rectangle([1, 1, w, t], min(16, t // 2), fill=(255, 255, 255), outline=BLACK)
    p.poly([(x - 7, t - 1), (x + 9, t - 1), (x + d * 10, t + tail)], (255, 255, 255))
    p.d.line([(x - 6, t), (x + 8, t)], fill=(255, 255, 255), width=3)
    for i, r in enumerate(rows):
        letters(p, r, w / 2, 11 + h / 2 + i * h * 1.6, h, (52, 60, 110))
    return p


class Tilted(Fig):
    """A drawing turned by [deg] around (cx, cy), at any size: no ragged edges."""

    def __init__(self, w, h, deg, cx, cy, k=1.0, dx=0, dy=0):
        super().__init__(w, h, k)
        self.t = math.cos(math.radians(deg)), -math.sin(math.radians(deg)), cx, cy, dx, dy

    def at(self, pts):
        c, s, x0, y0, dx, dy = self.t
        return [(x0 + (x + dx - x0) * c - (y + dy - y0) * s, y0 + (x + dx - x0) * s + (y + dy - y0) * c) for x, y in pts]

    def poly(self, pts, *a, **k):
        return super().poly(self.at(pts), *a, **k)

    def line(self, pts, *a, **k):
        return super().line(self.at(pts), *a, **k)

    def box(self, x0, y0, x1, y1, *a, **k):
        return self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], *a, **k)

    def disc(self, x, y, *a, **k):
        (x, y), = self.at([(x, y)])
        return super().disc(x, y, *a, **k)

    def oval(self, x0, y0, x1, y1, *a, **k):
        (x, y), = self.at([((x0 + x1) / 2, (y0 + y1) / 2)])
        w, h = (x1 - x0) / 2, (y1 - y0) / 2
        return super().oval(x - w, y - h, x + w, y + h, *a, **k)

    def dot(self, x, y, *a, **k):
        (x, y), = self.at([(x, y)])
        return super().dot(x, y, *a, **k)


def person(robe=(60, 110, 200), head="hair", hair=(110, 70, 44), beard=None, left=(-10, 18), right=(10, 18), eyes="dot", mouth="smile", belt=None,
           skin=SKIN, legs=None, stripes=None, cape=None, wings=False, halo=False, sit=False, face=True, trim=None, k=1.0):
    """Somebody from the front, some 80 pixels high. [left], [right]: where his hands are, from the shoulders. [head]: hair, bald, helmet, crown,
    turban, cloth."""
    p = Fig(92, 104, k)
    x, y = 46, 32
    if wings:
        for d in (-1, 1):
            q = [(x + 5 * d, y + 20), (x + 18 * d, y - 4), (x + 32 * d, y - 8), (x + 37 * d, y + 2), (x + 33 * d, y + 8), (x + 34 * d, y + 16), (x + 27 * d, y + 20), (x + 26 * d, y + 28), (x + 16 * d, y + 31), (x + 6 * d, y + 32)]
            p.poly(q, (250, 250, 255)).line([(x + 29 * d, y + 4), (x + 12 * d, y + 20)], (200, 208, 236), 2).line([(x + 26 * d, y + 16), (x + 12 * d, y + 25)], (200, 208, 236), 2)
    if cape:
        p.poly([(x - 13, y + 15), (x + 13, y + 15), (x + 24, y + 60), (x - 24, y + 60)], cape)
    hem = y + (44 if sit else 58)
    for d in (-1, 1):                                                               # his feet
        lx = x + 8 * d + (legs[0 if d < 0 else 1] if legs else 0)
        if legs:
            p.rope([(x + 6 * d, hem - 6), (lx, hem + 4)], skin, 6)
        p.oval(lx - 7, hem - 2 + (4 if legs else 0), lx + 7, hem + 7 + (4 if legs else 0), (124, 78, 44))
    p.poly([(x - 11, y + 13), (x + 11, y + 13), (x + 18, hem), (x - 18, hem)], robe)
    if stripes:
        for sx in (-9, 0, 9):
            p.line([(x + sx * 0.7, y + 15), (x + sx * 1.3, hem - 1)], stripes, 3)
    if trim:
        p.line([(x - 17, hem - 4), (x + 17, hem - 4)], trim, 3)
    if belt:
        p.line([(x - 13, y + 33), (x + 13, y + 33)], belt, 5)
    if head == "cloth":
        p.poly([(x - 15, y + 18), (x - 16, y - 4), (x - 9, y - 15), (x + 9, y - 15), (x + 16, y - 4), (x + 15, y + 18)], hair)
    p.disc(x, y, 13, skin)
    if beard:
        p.poly([(x - 13, y + 1), (x - 6, y + 4), (x + 6, y + 4), (x + 13, y + 1), (x + 10, y + 13), (x, y + 22), (x - 10, y + 13)], beard)
    if head == "hair":
        p.pie(x - 13, y - 14, x + 13, y + 12, 170, 370, hair)
    elif head == "helmet":
        p.pie(x - 15, y - 16, x + 15, y + 12, 180, 360, hair)
        p.box(x - 16, y - 4, x + 16, y - 1, shade(hair, 0.75)).disc(x, y - 17, 3, shade(hair, 1.4))
    elif head == "crown":
        p.pie(x - 13, y - 14, x + 13, y + 12, 170, 370, hair)
        p.poly([(x - 13, y - 6), (x - 15, y - 20), (x - 7, y - 13), (x, y - 23), (x + 7, y - 13), (x + 15, y - 20), (x + 13, y - 6)], GOLD).disc(x, y - 11, 2, (224, 60, 49), None)
    elif head == "turban":
        p.oval(x - 16, y - 18, x + 16, y - 2, hair).arc(x - 14, y - 22, x + 18, y + 2, 100, 200, shade(hair, 0.7), 2)
        p.disc(x, y - 10, 3, (224, 60, 49))
    elif head == "cloth":
        p.pie(x - 14, y - 15, x + 14, y + 11, 180, 360, hair)
        p.line([(x - 14, y - 5), (x + 14, y - 5)], shade(hair, 0.6), 4)
    if face:
        for d in (-1, 1):
            ex = x + 5 * d
            if eyes == "dot":
                p.disc(ex, y + 1, 1.6, BLACK)
            elif eyes == "wide":
                p.disc(ex, y, 4, (255, 255, 255)).disc(ex, y, 1.5, BLACK)
            elif eyes == "shut":
                p.arc(ex - 4, y - 3, ex + 4, y + 4, 20, 160, BLACK, 2)
            elif eyes == "up":
                p.disc(ex, y - 1, 4, (255, 255, 255)).disc(ex, y - 3, 1.5, BLACK)
        if mouth == "smile":
            p.arc(x - 5, y + 1, x + 5, y + 10, 20, 160, BLACK, 2)
        elif mouth == "o":
            p.oval(x - 3, y + 5, x + 3, y + 11, (120, 40, 44))
        elif mouth == "flat":
            p.line([(x - 4, y + 8), (x + 4, y + 8)], BLACK, 2)
        elif mouth == "sad":
            p.arc(x - 5, y + 6, x + 5, y + 14, 200, 340, BLACK, 2)
    for d, (dx, dy) in ((-1, left), (1, right)):                                     # sleeves and hands
        a, b = (x + 11 * d, y + 18), (x + 11 * d + dx, y + 18 + dy)
        m = ((a[0] + b[0]) / 2 + 3 * d, (a[1] + b[1]) / 2)
        p.rope([a, m, b], shade(robe, 1.12), 8)
        p.disc(b[0], b[1], 4.5, skin)
    if halo:
        p.loop(x - 13, y - 25, x + 13, y - 16, BLACK, 5).loop(x - 12, y - 24, x + 12, y - 17, GOLD, 3)
    return p


def hailstone(r, face="o", seed=0):
    """A big one (Joshua 10:11), and rather surprised."""
    p = Fig(60, 60, r / 26)
    m = 30
    rng = np.random.default_rng(seed)
    pts = [(m + math.cos(a) * 26 * q, m + math.sin(a) * 26 * q) for a, q in zip(np.linspace(0, 2 * math.pi, 14)[:-1], 0.90 + 0.11 * rng.random(13))]
    p.poly(pts, (184, 212, 242))
    p.poly([(m + (x - m) * 0.84 - 2, m + (y - m) * 0.84 - 2) for x, y in pts], (230, 243, 254), None)
    p.line([(m - 15, m - 8), (m - 8, m - 15)], (255, 255, 255), 4)
    if face:
        for d in (-1, 1):
            p.disc(m + 8 * d, m - 2, 5, (255, 255, 255)).disc(m + 8 * d, m - 1, 2, BLACK)
        if face == "o":
            p.oval(m - 4, m + 7, m + 4, m + 16, (88, 110, 160))
        else:
            p.arc(m - 7, m + 9, m + 7, m + 19, 200, 340, BLACK, 2)
    return p


def falling(f):
    """One of them on its way: it is quick, and bursts below."""
    if f > 6:
        return Pic(2, 2)                             # then for a while there is none
    p = Fig(64, 152)
    if f < 5:
        y = (20, 35, 56, 83, 114)[f]
        for x, n in ((-10, 10), (0, 16), (10, 10)):
            p.line([(32 + x, max(0, y - 22 - n - 4 * f)), (32 + x, max(0, y - 21))], (236, 246, 255), 2)
        return p.put(hailstone(17, "o", 3), 32, y)
    for i in range(7):                               # crack!
        a = math.pi * (1.02 + 0.16 * i)
        r = (17, 27)[f - 5] * (1 if i % 2 else 0.8)
        x, y, q = 32 + r * math.cos(a), 136 + r * math.sin(a) + 6 * (f - 5), (6, 4)[f - 5]
        p.poly([(x - q, y), (x, y - q), (x + q, y + 1), (x + 1, y + q)], (230, 243, 254))
    if f == 5:
        p.oval(18, 126, 46, 140, (230, 243, 254))
    return p


def glass(p, x, y, r):
    """A round helmet over what is drawn already: one sees through it."""
    q = Pic(p.w, p.h)
    q.d.ellipse([x - r, y - r, x + r, y + r], fill=(176, 216, 255, 84))
    p.paste(q, 0, 0)
    p.d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], outline=BLACK)
    p.d.ellipse([x - r, y - r, x + r, y + r], outline=(222, 238, 255, 255), width=2)
    k = r - 5
    p.d.arc([x - k, y - k, x + k, y + k], 192, 246, fill=WHITE, width=max(2, r // 7))


def balloon(a, b, band, rider=None):
    """A hot-air balloon with gores in two colours and a band."""
    w, h = 116, 168
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([6, 4, 108, 104], fill=255)
    d.polygon([(11, 70), (103, 70), (72, 122), (42, 122)], fill=255)
    q = Pic(w, h)
    q.d.rectangle([0, 0, w, h], fill=a)
    for k, c in ((38, b), (22, a), (8, b)):
        q.d.ellipse([57 - k, -8, 57 + k, 118], fill=c)
    q.d.rectangle([0, 112, w, h], fill=shade(a, 0.8))
    # a band with stars around the middle
    q.d.polygon([(0, 52), (57, 60), (w, 52), (w, 74), (57, 82), (0, 74)], fill=band)
    for x, y in ((18, 65), (38, 69), (57, 71), (76, 69), (96, 65)):
        q.d.polygon(star_points(x, y, 6, 2.6, 5), fill=GOLD if band != GOLD else WHITE)
    q.d.arc([15, 12, 80, 90], 185, 245, fill=shade(a, 1.75), width=5)
    p = Pic(w, h)
    p.paste(masked(q.im, m), 0, 0)
    p.outline()
    for x0, x1 in ((43, 47), (71, 67), (57, 57)):
        p.line([(x0, 122), (x1, 143)], (60, 44, 34))
    if rider == "sheep":
        p.disc(57, 136, 8, WHITE)
        p.oval(52, 131, 62, 143, (90, 80, 84))
        p.dot(55, 136, WHITE).dot(59, 136, WHITE)
        p.oval(46, 131, 52, 135, (70, 62, 66)).oval(62, 131, 68, 135, (70, 62, 66))
    p.poly([(44, 142), (70, 142), (67, 160), (47, 160)], (176, 122, 66))
    for y in (147, 152, 157):
        p.line([(46, y), (68, y)], (140, 92, 48))
    for x in (51, 57, 63):
        p.line([(x, 143), (x, 159)], (140, 92, 48))
    p.box(42, 140, 72, 144, (206, 150, 84))
    return p


def stork(f, bundle=False):
    """From the side, flying to the right, neck and legs stretched out; [f] 0..3 is the beat of its wings. One of them has work to do."""
    p = Fig(78, 60)
    white, black, red = (252, 252, 254), (52, 50, 64), (232, 84, 52)
    y = 32
    tip = (y - 27, y - 14, y + 20, y - 14)[f]
    p.line([(20, y + 3), (2, y + 7)], BLACK, 4).line([(20, y + 3), (3, y + 7)], red, 2)                                   # legs
    p.poly([(34, y - 3), (27, tip + 5), (37, tip + 3), (46, y - 2)], shade(white, 0.86))                                  # the far wing
    p.poly([(22, y - 4), (10, y), (22, y + 5)], black)
    p.rope([(46, y), (56, y - 5)], white, 5).oval(16, y - 7, 50, y + 8, white).line([(45, y - 1), (55, y - 5)], white, 5)
    p.poly([(60, y - 9), (77, y - 5), (60, y - 3)], red).disc(58, y - 6, 5, white).disc(60, y - 7, 1.4, BLACK, None)
    # the near wing, with its black feathers
    q = [(26, y), (14, tip + 6), (22, tip), (44, y - 1)]
    p.poly(q, white).poly([(26 + (14 - 26) * 0.5, y + (tip + 6 - y) * 0.5), (14, tip + 6), (22, tip), (44 + (22 - 44) * 0.5, y - 1 + (tip - y + 1) * 0.5)], black)
    if bundle:
        p.line([(74, y - 5), (70, y + 4)], BLACK, 1).poly([(62, y + 6), (72, y + 1), (78, y + 8), (76, y + 18), (66, y + 20), (60, y + 14)], (250, 220, 226)).disc(69, y + 11, 3.4, SKIN)
    return p


def flock(f):
    """Yea, the stork in the heaven knoweth her appointed times (Jeremiah 8:7): in spring and in autumn they all come through here."""
    p = Pic(186, 176)
    for i, (x, y) in enumerate(((104, 58), (52, 30), (54, 88), (2, 0), (4, 116))):
        p.paste(stork((f + i) % 4, i == 0), x, y)
    return p


def dove(f):
    """Noah's dove, from the side, with the olive leaf."""
    p = Pic(72, 64)
    y = [6, 14, 40, 14][f]
    p.poly([(20, 30), (4, 22), (2, 30), (6, 38)], WHITE)                       # tail
    p.poly([(30, 30), (24, y), (34, y + 3), (44, 30)], (226, 232, 244))         # far wing
    p.oval(14, 22, 48, 42, WHITE)
    p.disc(50, 24, 8, WHITE)
    p.poly([(57, 22), (64, 25), (57, 27)], (244, 160, 40))
    p.dot(52, 22, BLACK).dot(53, 22, BLACK)
    p.poly([(24, 32), (12, y + 4 if f != 2 else y + 8), (24, y + 2 if f != 2 else y + 12), (42, 30)], WHITE)   # near wing
    p.line([(62, 25), (70, 34)], (96, 70, 40))
    for x, yy in ((64, 30), (68, 27), (69, 35), (65, 36)):
        p.oval(x - 3, yy - 2, x + 3, yy + 2, (76, 160, 70))
    return p


def kite(f):
    p = Pic(96, 170)
    tail = [(48, 92), (44 + 4 * f, 104), (54 - 4 * f, 118), (44 + 4 * f, 132), (52 - 3 * f, 146), (47, 160)]
    p.line(tail, (70, 60, 90), 2)
    for (x, y), c in zip(tail[1:], ((228, 60, 60), (250, 210, 60), (70, 170, 90), (60, 110, 220), (228, 60, 60))):
        p.poly([(x, y), (x - 9, y - 5), (x - 9, y + 5)], c).poly([(x, y), (x + 9, y - 5), (x + 9, y + 5)], c)
    p.poly([(48, 3), (84, 38), (48, 92), (12, 38)], (244, 90, 70))
    p.poly([(48, 3), (84, 38), (48, 38)], (250, 214, 70), None).poly([(48, 92), (12, 38), (48, 38)], (70, 140, 230), None)
    p.line([(48, 3), (48, 92)], BLACK).line([(12, 38), (84, 38)], BLACK).line([(48, 3), (84, 38), (48, 92), (12, 38), (48, 3)], BLACK)
    # a face: it enjoys the wind
    p.disc(38, 46, 4, WHITE).disc(58, 46, 4, WHITE).dot(39, 46, BLACK).dot(59, 46, BLACK)
    p.d.arc([40, 50, 56, 64], 10, 170, fill=BLACK, width=2)
    return p


def lantern(f):
    """A paper lantern with a light in it."""
    p = Pic(64, 80)
    p.disc(31, 40, 30, (255, 190, 90, 40), None).disc(31, 40, 24, (255, 190, 90, 60), None)
    p.poly([(16, 18), (46, 18), (49, 42), (42, 60), (20, 60), (13, 42)], (244, 130, 50))
    p.poly([(23, 22), (39, 22), (41, 42), (37, 57), (25, 57), (21, 42)], (252, 178, 70), None)
    p.oval(24, 40 - 2 * f, 38, 58, (255, 236, 150), None)
    p.line([(24, 19), (21, 42), (25, 59)], (206, 96, 36)).line([(38, 19), (41, 42), (37, 59)], (206, 96, 36))
    p.box(19, 15, 43, 19, (160, 70, 30)).box(20, 58, 42, 62, (160, 70, 30))
    return p


def angel(f):
    """One of Jacob's: up the ladder and down again."""
    p = Pic(76, 72)
    y = -5 if f else 0
    for k in (-1, 1):
        w = [(36 + 6 * k, 34), (36 + 26 * k, 18 + 2.2 * y), (36 + 33 * k, 26 + 1.6 * y), (36 + 28 * k, 38 + y), (36 + 20 * k, 42), (36 + 8 * k, 46)]
        p.poly(w, (250, 250, 255)).line([(36 + 27 * k, 27 + 1.6 * y), (36 + 10 * k, 38)], (200, 208, 236))
    p.poly([(29, 34), (43, 34), (50, 66), (22, 66)], (255, 246, 214)).line([(36, 40), (36, 65)], (226, 206, 150))
    p.line([(30, 38), (26, 50)], (232, 186, 144), 4).line([(42, 38), (46, 50)], (232, 186, 144), 4)
    p.disc(36, 26, 9, (232, 186, 144))
    p.d.pieslice([27, 16, 45, 34], 180, 360, fill=(150, 94, 52), outline=BLACK)
    p.dot(33, 27, BLACK).dot(39, 27, BLACK)
    p.d.ellipse([26, 7, 46, 14], outline=GOLD, width=3)
    return p


def space_sheep(f):
    """Lost, and quite happy."""
    p = Pic(92, 104)
    leg = (70, 64, 72)
    k = 2 * f
    for x, y, dx in ((26, 60, -8 - k), (62, 60, 8 + k), (30, 76, -6 + k), (58, 76, 6 - k)):
        p.poly([(x - 4, y - 4), (x + 4, y - 4), (x + 4 + dx, y + 16), (x - 4 + dx, y + 16)], leg)
        p.oval(x - 6 + dx, y + 12, x + 6 + dx, y + 21, (214, 218, 230))
    q = Pic(92, 104)
    for x, y, r in ((44, 58, 20), (28, 52, 11), (60, 52, 11), (26, 66, 10), (62, 66, 10), (36, 76, 10), (52, 76, 10), (44, 44, 12)):
        q.d.ellipse([x - r, y - r, x + r, y + r], fill=(248, 246, 240))
    q.outline()
    for x, y in ((34, 56), (54, 54), (44, 66), (32, 70), (56, 70)):
        q.d.arc([x - 6, y - 4, x + 6, y + 6], 200, 340, fill=(190, 186, 178), width=2)
    p.paste(q, 0, 0)
    p.box(22, 60, 66, 66, (224, 60, 49)).box(38, 57, 50, 69, GOLD)              # the belt of its suit
    p.oval(24, 20, 33, 28, (98, 86, 92)).oval(55, 20, 64, 28, (98, 86, 92))
    p.oval(32, 12, 56, 42, (124, 108, 114))
    p.d.ellipse([33, 8, 55, 20], fill=(248, 246, 240))
    p.disc(38, 26, 4, WHITE).disc(50, 26, 4, WHITE)
    p.dot(38, 27, BLACK).dot(39, 27, BLACK).dot(49, 27, BLACK).dot(50, 27, BLACK)
    p.d.arc([38, 28, 50, 38], 20, 160, fill=(240, 200, 200), width=1)
    glass(p, 44, 25, 22)
    p.line([(64, 40), (76, 26)], (214, 218, 230), 2).disc(78, 24, 3, (240, 80, 70))
    return p


def rocket(f):
    p = Pic(84, 176)
    # the flame
    k = [0, 10, 4][f]
    p.poly([(28, 122), (42, 158 + k), (56, 122)], (250, 140, 40))
    p.poly([(33, 122), (42, 142 + k), (51, 122)], (255, 232, 120), None)
    p.poly([(22, 86), (4, 118), (8, 128), (24, 118)], (214, 60, 50)).poly([(62, 86), (80, 118), (76, 128), (60, 118)], (214, 60, 50))
    p.poly([(42, 4), (54, 24), (62, 56), (62, 96), (56, 122), (28, 122), (22, 96), (22, 56), (30, 24)], (240, 242, 248))
    p.poly([(42, 4), (54, 24), (58, 38), (26, 38), (30, 24)], (214, 60, 50))
    p.poly([(52, 40), (62, 56), (62, 96), (56, 121), (49, 121), (54, 90)], (200, 206, 222), None)
    p.disc(42, 60, 11, (120, 124, 140)).disc(42, 60, 8, (120, 196, 244))
    p.oval(38, 56, 46, 67, (94, 84, 90)).oval(35, 55, 39, 59, (70, 62, 66)).oval(45, 55, 49, 59, (70, 62, 66))    # guess who flies it
    p.dot(41, 60, WHITE).dot(44, 60, WHITE)
    p.box(22, 88, 62, 94, (47, 107, 224)).box(28, 116, 56, 123, (120, 124, 140))
    p.poly([(39, 98), (45, 98), (46, 126), (38, 126)], (214, 60, 50))
    return p


def meteor(f):
    """Four pictures of a star falling to the lower left."""
    p = Pic(200, 120)
    a, b = [(0.0, 0.30), (0.12, 0.62), (0.45, 0.95), (0.80, 1.0)][f]
    x0, y0, x1, y1 = 192, 8, 10, 108
    f2 = lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
    p.line([f2(a), f2(b)], (150, 170, 240), 5).line([f2((a + b) / 2), f2(b)], (255, 255, 255), 3)
    if f < 3:
        x, y = f2(b)
        p.poly(star_points(x, y, 9, 3), (255, 250, 210), None)
    return p


def twinkle(size, c, f):
    """A star that swells and shrinks."""
    p = Pic(40, 40)
    r = [0.55, 0.8, 1.0, 0.8][f] * size
    if f == 2:
        p.disc(19, 19, r * 0.55, (*c, 60), None)
    p.poly(star_points(19.5, 19.5, r, r * 0.22), c, None)
    p.disc(19, 19, max(1, r * 0.16), (255, 255, 255), None)
    return p


def chariot(f):
    """Elijah on his way up, with horses of fire. (He is a bit early.)"""
    p = Fig(236, 120, 0.8)
    fire, hot = (246, 120, 36), (255, 214, 90)
    k = [0, 1, 2][f]
    # fire behind the wheels
    for i, y in enumerate((66, 80, 94)):
        x = 62 - 9 * ((i + k) % 3)
        p.poly([(x + 44, y - 9), (x - 44, y - 2), (x + 44, y + 9)], fire, None)
        p.poly([(x + 44, y - 5), (x - 14, y), (x + 44, y + 5)], hot, None)
    # two horses
    for x, y, s in ((136, 40, 1), (150, 52, 0)):
        c = (238, 96, 40) if s else (250, 140, 50)
        up = [0, 5, 10][k] if s else [10, 5, 0][k]
        for lx, t in ((10, -up), (18, up - 6), (44, up - 6), (52, 8 - up)):
            p.line([(x + lx, y + 26), (x + lx + t, y + 48)], shade(c, 0.8), 5)
        p.oval(x, y + 6, x + 58, y + 32, c)
        p.poly([(x + 44, y + 14), (x + 60, y - 14), (x + 72, y - 8), (x + 60, y + 24)], c)
        p.poly([(x + 58, y - 16), (x + 82, y - 8), (x + 80, y), (x + 60, y - 4)], c)
        p.poly([(x + 58, y - 16), (x + 44, y - 22 + k), (x + 48, y - 10), (x + 34, y - 8 + k), (x + 44, y + 2), (x + 36, y + 8), (x + 52, y + 8)], hot, None)   # mane
        p.poly([(x + 2, y + 16), (x - 22, y + 4 + 3 * k), (x - 6, y + 20)], hot, None)
        p.dot(x + 68, y - 9, BLACK).dot(x + 69, y - 9, BLACK)
    # the car, and the old man in it
    p.line([(118, 76), (152, 68)], (120, 66, 30), 3)
    p.poly([(78, 46), (84, 86), (120, 86), (122, 58), (106, 66), (92, 62)], (206, 60, 44)).line([(80, 50), (86, 84)], GOLD, 2)
    p.poly([(88, 62), (90, 34), (108, 34), (110, 66)], (232, 226, 210))
    p.disc(99, 24, 9, (232, 188, 146))
    p.poly([(91, 27), (107, 27), (103, 48), (95, 48)], (240, 240, 244))         # the beard
    p.pie(90, 13, 108, 31, 180, 360, (240, 240, 244))
    p.dot(97, 23, BLACK).dot(102, 23, BLACK)
    p.line([(107, 44), (132, 56)], (232, 226, 210), 4)
    p.disc(98, 90, 15, None, BLACK).disc(98, 90, 14, GOLD).disc(98, 90, 10, (0, 0, 0, 0), BLACK)
    a0 = [0, 0.26, 0.52][f]
    for i in range(3):
        a = a0 + i * math.pi / 3
        p.line([(98 - 11 * math.cos(a), 90 - 11 * math.sin(a)), (98 + 11 * math.cos(a), 90 + 11 * math.sin(a))], GOLD, 2)
    p.disc(98, 90, 3, GOLD)
    return p


def alien(f):
    """Looks out of his crater, blinks, and is gone again."""
    p = Pic(72, 60)
    y = [18, 4, 4, 4][f]
    g = (120, 206, 110)
    q = Pic(72, 60)
    q.line([(27, y + 10), (21, y + 1)], BLACK, 3).line([(45, y + 10), (51, y + 1)], BLACK, 3)
    q.disc(21, y + 2, 3, (250, 214, 70)).disc(51, y + 2, 3, (250, 214, 70))
    q.oval(18, y + 6, 54, y + 46, g)
    if f != 2:
        q.disc(29, y + 22, 7, WHITE).disc(44, y + 22, 7, WHITE)
        dx = 2 if f == 1 else -2
        q.disc(29 + dx, y + 23, 3, BLACK, None).disc(44 + dx, y + 23, 3, BLACK, None)
    else:
        q.line([(22, y + 22), (36, y + 22)], shade(g, 0.55), 2).line([(38, y + 22), (52, y + 22)], shade(g, 0.55), 2)
    q.d.arc([28, y + 24, 45, y + 38], 25, 155, fill=(40, 90, 40), width=2)
    # only what is above the crater's rim
    m = Image.new("L", (72, 60), 0)
    ImageDraw.Draw(m).rectangle([0, 0, 72, 40], fill=255)
    ImageDraw.Draw(m).ellipse([6, 30, 66, 54], fill=255)
    p.paste(masked(q.im, m), 0, 0)
    return p


def hail(f):
    """One of his family, out of another hole, with both arms in the air."""
    p = Pic(72, 60)
    y = [3, 7][f]
    g = (120, 206, 110)
    q = Pic(72, 60)
    for d in (-1, 1):
        x = 36 + d * 16
        hx, hy = (36 + d * 28, 8) if f == 0 else (36 + d * 31, 21)
        q.line([(x, 40), (36 + d * 25, 30), (hx, hy)], BLACK, 9).line([(x, 40), (36 + d * 25, 30), (hx, hy)], shade(g, 0.86), 6)
        q.disc(hx, hy, 5, g)
        q.line([(36 + d * 7, y + 9), (36 + d * 12, y + 1)], BLACK, 3).disc(36 + d * 12, y + 2, 3, (250, 214, 70))
    q.oval(19, y + 6, 53, y + 46, g)
    for x in (29, 43):
        q.disc(x, y + 19, 6, WHITE).disc(x, y + 18, 3, BLACK, None)
    q.oval(29, y + 27, 43, y + 38, (120, 40, 44)).oval(32, y + 33, 40, y + 37, (232, 110, 110), None)
    m = Image.new("L", (72, 60), 0)
    ImageDraw.Draw(m).rectangle([0, 0, 72, 42], fill=255)
    ImageDraw.Draw(m).ellipse([12, 32, 60, 52], fill=255)
    p.paste(masked(q.im, m), 0, 0)
    return p


def firework(c, f):
    """It goes up, opens, hangs and falls in five pictures."""
    p = Pic(150, 150)
    m = 74
    if f == 0:                                       # (a spark with a tail: eight of them once stood there as pale dots)
        p.line([(m, 146), (m, m + 12)], shade(c, 0.62), 3).line([(m, 118), (m, m + 6)], shade(c, 1.5), 4)
        p.poly(star_points(m, m, 15, 5, 4), (255, 255, 255), None).poly(star_points(m, m, 11, 5, 4, math.pi / 4), c, None)
        return p
    r0, r1 = [(0, 0), (10, 34), (26, 56), (46, 68), (60, 71)][f]
    fall = [0, 0, 0, 3, 8][f]
    for i in range(12):
        a = i * math.pi / 6
        k = 1.0 if i % 2 == 0 else 0.74
        x0, y0 = m + math.cos(a) * r0 * k, m + math.sin(a) * r0 * k + fall
        x1, y1 = m + math.cos(a) * r1 * k, m + math.sin(a) * r1 * k + fall
        col = c if i % 2 == 0 else shade(c, 1.55)
        if f < 4:
            p.line([(x0, y0), (x1, y1)], col, 4 if f < 3 else 3)
        p.disc(x1, y1, 4 if f < 3 else 2, (255, 255, 255) if f < 3 else col, None)
    return p


CONFETTI = 10                   # so many pictures, then it begins again


def confetti(f):
    """Paper in all colours comes down, tumbling: 3 x 5 cells of it. After a round every row of bits is where the next one was, and one such picture
    goes on in the one below it."""
    w, h = 144, 240
    p = Pic(w, h)
    rng = np.random.default_rng(17)
    cols = [(236, 66, 62), (252, 208, 60), (84, 196, 96), (76, 150, 246), (250, 140, 190), (252, 252, 252), (248, 146, 50), (176, 104, 226)]
    t = f / CONFETTI
    for j in range(13):
        far = (80, 120, 60, 120, 80)[j % 5]          # so deep it falls in a round
        x0, y0, u, big = 9 + j * 10.5, rng.random() * far, rng.random(), 5.2 if far == 120 else 4.4
        for i in range(-1, h // far + 1):
            x, y = x0 + 5 * math.sin(2 * math.pi * (t + u)), y0 + (i + t) * far
            a, flat = 0.6 * math.sin(2 * math.pi * (t + u * 3)) + j, 0.22 + 0.78 * abs(math.cos(math.pi * (t + u * 2)))      # it turns over once
            c, s_ = math.cos(a), math.sin(a)
            q = [(x + big * k * c - 3.4 * flat * l * s_, y + big * k * s_ + 3.4 * flat * l * c) for k, l in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            p.poly(q, cols[j % 8] if flat > 0.5 else shade(cols[j % 8], 0.8), (30, 24, 60))
    return p


def fan(f, wool=(248, 246, 240), sign=None):
    """A sheep in a helmet that has come to see the crown."""
    p = Pic(64, 90)
    y = 31 - 5 * f
    if sign:
        p.line([(50, y + 34), (52, y - 10)], (150, 100, 56), 3)
        p.box(36, y - 24, 62, y - 6, sign)
        p.poly([(43, y - 11), (41, y - 19), (45, y - 16), (49, y - 21), (53, y - 16), (57, y - 19), (55, y - 11)], GOLD, None)
    q = Pic(64, 90)
    for x, yy, r in ((30, y + 32, 15), (18, y + 28, 8), (42, y + 28, 8), (18, y + 40, 8), (42, y + 40, 8), (30, y + 44, 9)):
        q.d.ellipse([x - r, yy - r, x + r, yy + r], fill=wool)
    q.outline()
    p.paste(q, 0, 0)
    p.oval(22, y + 48, 28, y + 56, (70, 62, 66)).oval(33, y + 48, 39, y + 56, (70, 62, 66))
    p.oval(14, y + 10, 21, y + 16, (98, 86, 92)).oval(39, y + 10, 46, y + 16, (98, 86, 92))
    p.oval(20, y + 4, 40, y + 28, (124, 108, 114))
    p.d.ellipse([21, y, 39, y + 10], fill=wool)
    p.disc(26, y + 14, 3, WHITE).disc(34, y + 14, 3, WHITE).dot(26, y + 14, BLACK).dot(34, y + 14, BLACK)
    if f:
        p.oval(27, y + 19, 33, y + 25, (150, 50, 60))
    else:
        p.d.arc([25, y + 15, 35, y + 24], 20, 160, fill=(240, 200, 200))
    glass(p, 30, y + 14, 18)
    return p


def zzz(f):
    """The sun's snore."""
    p = Pic(90, 100)
    ink = (255, 250, 230)
    for i, (x, y, s) in enumerate(((10, 78, 8), (30, 52, 12), (56, 18, 17))[:f + 1]):
        pts = [(x, y), (x + s, y), (x, y + s), (x + s, y + s)]
        p.line(pts, (120, 50, 90), 6).line(pts, ink, 3)
    return p



def wide_awake():
    """Somebody is standing on his nose: the sun holds his breath, and the whole world with him. (Over his sleeping face, see bed().)"""
    p = Fig(152, 84)
    m, n = 76, 31                                    # his nose
    face = (255, 214, 84)
    for d in (-1, 1):
        x = m + 49 * d
        p.disc(m + 47 * d, n + 1, 14, face, None)
        p.disc(m + 50 * d, n + 22, 14, (252, 156, 96)).arc(m + 50 * d - 10, n + 11, m + 50 * d + 4, n + 25, 190, 280, (255, 206, 160), 2)      # his cheeks, full of air
        p.disc(x, n - 5, 11, WHITE).disc(x - 3.5 * d, n - 2, 5, BLACK).disc(x - 3.5 * d - 1.5, n - 4, 1.6, WHITE, None)
    p.disc(m, n + 40, 12, face, None)                # (his open mouth is shut; where it would be are the rays of the sun that he is)
    return p


def pan(color, down, just=None):
    """One of the great balance's pans, on its chains: it hangs from the middle of the picture. [down]: something weighs on it, and its gem burns.
    [just] (0, 1): both do, and they shine for joy: a glow so large that it covers the pan as it hung before."""
    p = Fig(230, 230) if just is not None else Fig(190, 176)
    m, y = 95, 138 if down else 106
    if just is not None:
        m, y = 115, 165
        for more, c in ((0, (255, 206, 70)), (-7, (255, 240, 170))):                  # a burst with 18 points, long and short ones by turns
            q = []
            for i in range(36):
                a = i * math.pi / 18
                k = 0 if i % 2 else (17 if i % 4 == 2 * just else 11)
                q.append((m + math.cos(a) * (99 + k + more), 145 + math.sin(a) * (53 + (k if math.sin(a) < 0.3 else k * 0.25) + more)))
            p.poly(q, c, BLACK if not more else None)
        for x in (m - 77, m, m + 77):
            p.line([(m, 115), (x, y)], BLACK, 4).line([(m, 115), (x, y)], (232, 176, 60), 2)
        p.pie(m - 83, y - 30, m + 83, y + 30, 0, 180, GOLD)
        p.arc(m - 77, y - 24, m + 77, y + 25, 20, 90, (196, 140, 36), 6)
        p.oval(m - 83, y - 9, m + 83, y + 9, (255, 240, 170))
        p.poly(star_points(m, y + 13, 30, 10, 8, 0.2 * just), (255, 255, 240))
        return p.poly([(m, y + 1), (m + 12, y + 13), (m, y + 25), (m - 12, y + 13)], shade(color, 1.3))
    for x in (18, m, 172):
        p.line([(m, 88), (x, y)], BLACK, 4).line([(m, 88), (x, y)], (255, 236, 150), 2)
    p.pie(12, y - 30, 178, y + 30, 0, 180, GOLD)
    p.arc(18, y - 24, 172, y + 25, 20, 90, (196, 140, 36), 6)
    p.oval(12, y - 9, 178, y + 9, (255, 240, 170))
    if down:
        p.poly(star_points(m, y + 15, 26, 9, 8), (255, 252, 214), None)
    return p.poly([(m, y + 5), (m + 10, y + 15), (m, y + 25), (m - 10, y + 15)], shade(color, 1.35) if down else shade(color, 0.55))


def ding(f):
    """Both pans hang level: the star on top of the balance shines."""
    p = Pic(130, 130)
    for i in range(10):
        a = i * math.pi / 5 + (0.314 if f else 0)
        r0, r1 = 35, (58 if i % 2 == f else 48)
        q = [(65 + math.cos(a) * r, 65 + math.sin(a) * r) for r in (r0, r1)]
        p.line(q, BLACK, 8).line(q, (255, 236, 130), 5)
    return p


def writing(text, h, ink=(52, 60, 110)):
    """What stands on the wall (several lines: "A|B")."""
    rows = text.split("|")
    p = Pic(int(max(wide(r, h) for r in rows)) + 12, int(len(rows) * h * 1.55 - 0.55 * h) + 12)
    for i, r in enumerate(rows):
        letters(p, r, p.w / 2, 6 + h / 2 + i * h * 1.55, h, ink)
    return p


def writing_hand(f):
    """The fingers of a man's hand, and no man (Daniel 5:5)."""
    p = Fig(92, 92)
    y = 3 * f
    p.rope([(8, 74 + y), (54, 26 + y)], (150, 100, 56), 7)
    p.poly([(4, 78 + y), (6, 68 + y), (14, 76 + y)], (60, 60, 90))
    p.rope([(74, 78), (60, 50 + y)], (250, 250, 255), 20)
    p.oval(36, 28 + y, 70, 58 + y, SKIN)
    for i in range(4):
        p.rope([(56 - 3 * i, 34 + 6 * i + y), (38 - 2 * i, 32 + 7 * i + y)], SKIN, 7)
    p.rope([(54, 32 + y), (40, 24 + y)], SKIN, 7)
    return p


def belshazzar(f):
    """And his knees smote one against another (Daniel 5:6)."""
    p = person((150, 60, 150), "crown", (40, 34, 40), left=(-4 - 3 * f, -10), right=(4 + 3 * f, -10), eyes="wide", mouth="o", legs=(6, -6) if f else (-3, 3), trim=GOLD)
    for d in (-1, 1):
        x = 46 + d * (26 + 3 * f)
        p.line([(x, 84), (x + 4 * d, 88), (x, 92), (x + 4 * d, 96)], (255, 255, 255), 2)
    return p


def spaceman():
    """Jonathan under glass, like David: in the sky everybody has a helmet."""
    from sprites import jonathan
    p = Pic(64, 64)
    p.disc(31, 34, 23, (176, 216, 255, 120)).disc(31, 34, 22, None, (232, 244, 255, 255))
    im = jonathan()
    p.im.alpha_composite(im if isinstance(im, Image.Image) else im.im, (8, 3))
    p.d = ImageDraw.Draw(p.im)
    p.d.arc([13, 16, 49, 52], 190, 236, fill=WHITE, width=3)
    return p


def hopping(f):
    """A sheep to be counted: over the hurdle, and the next one, and the next one."""
    p = Fig(220, 104)
    x, y = [(24, 76), (66, 44), (110, 26), (154, 44), (196, 76)][f]
    leg = (70, 64, 72)
    for d in (-1, 1):
        t = [0, 8, 12, 4, 0][f]
        p.rope([(x + 9 * d, y + 10), (x + (9 + t) * d, y + 21)], leg, 4)
    for u, v, r in ((-12, 0, 9), (0, -5, 11), (12, 0, 9), (-6, 6, 9), (7, 6, 9)):
        p.disc(x + u, y + v, r, WHITE, None)
    q = Fig(220, 104)
    q.im, q.d = p.im, ImageDraw.Draw(p.im)
    p.outline()
    for u, v in ((-8, -2), (4, -4), (0, 6)):
        p.arc(x + u - 4, y + v - 3, x + u + 4, y + v + 4, 200, 340, (190, 186, 178), 1)
    p.oval(x + 13, y - 12, x + 27, y + 5, (98, 86, 92)).oval(x + 10, y - 12, x + 17, y - 6, (70, 62, 66)).disc(x + 22, y - 6, 1.5, WHITE)
    return p


def lad(f):
    """"And as the lad ran, he shot an arrow beyond him." He has some already."""
    p = person((206, 120, 70), "hair", (90, 60, 40), left=(-12, -10), right=(12, 4), legs=((-12, 8), (10, -8))[f], eyes="wide", mouth="o", k=0.86)
    q = Fig(100, 104, 0.86)
    for x in (22, 28, 34):
        q.line([(x, 56), (x - 10, 14)], BLACK, 4).line([(x, 56), (x - 10, 14)], (206, 160, 100), 2)
        q.poly([(x - 11, 20), (x - 16, 8), (x - 8, 4), (x - 5, 17)], (236, 240, 250))
    q.im.alpha_composite(p.im)
    return q


def owl(f):
    """"I am like an owl of the desert" (Psalm 102:6). She looks this way and that way, and now and then she blinks."""
    p = Fig(54, 62)
    c, lt, dk = (150, 116, 110), (226, 206, 184), (108, 80, 84)
    p.oval(11, 18, 43, 58, c).oval(17, 30, 37, 57, lt, None)
    for y in (36, 43, 50):
        for x in (21, 27, 33):
            p.arc(x - 3, y - 3, x + 3, y + 3, 20, 160, (176, 146, 130), 1)
    for d in (-1, 1):
        p.poly([(27 + 15 * d, 28), (27 + 18 * d, 42), (27 + 12 * d, 53), (27 + 11 * d, 32)], dk)
        p.poly([(27 + 5 * d, 11), (27 + 15 * d, 3), (27 + 15 * d, 17)], c)
        p.oval(27 + 5 * d - 3, 56, 27 + 5 * d + 3, 61, (236, 170, 60))
    p.oval(10, 7, 44, 33, c)
    look = (0, 3, 3, 0, 0, -3, -3, 0)[f]
    for d in (-1, 1):
        x = 27 + 8 * d
        p.disc(x, 19, 8.5, lt)
        if f in (3, 7):
            p.arc(x - 5, 15, x + 5, 23, 20, 160, BLACK, 2)
        else:
            p.disc(x, 19, 6, (255, 214, 90)).disc(x + look, 19, 3, BLACK, None)
    return p.poly([(24, 22), (30, 22), (27, 29)], (236, 170, 60))


def firefly(f):
    p = Pic(28, 28)
    r = (3, 6, 10, 6)[f]
    if f:
        p.disc(13, 13, r, (214, 255, 130, (0, 50, 76, 50)[f]), None)
    p.disc(13, 13, 3 if f else 2, (236, 255, 170) if f else (150, 180, 110), None)
    return p


def hamster(f):
    """He looks on with respect."""
    p = Fig(128, 128)
    m = 64
    p.disc(m, m, 60, (206, 214, 232)).disc(m, m, 52, (60, 56, 104))
    for i in range(12):
        a = (i + f / 3) * math.pi / 6
        p.line([(m + 45 * math.cos(a), m + 45 * math.sin(a)), (m + 52 * math.cos(a), m + 52 * math.sin(a))], (206, 214, 232), 4)
    for i in range(3):
        a = (i + f / 6) * math.pi / 3 * 1.0
        p.line([(m - 50 * math.cos(a), m - 50 * math.sin(a)), (m + 50 * math.cos(a), m + 50 * math.sin(a))], (110, 116, 160), 2)
    c, lt = (222, 160, 92), (252, 236, 212)
    y = m + 20 - (2 if f == 1 else 0)
    t = (-6, 0, 6)[f]
    for d, u in ((-1, t), (1, -t)):
        p.oval(m + 13 * d + u - 6, y + 14, m + 13 * d + u + 6, y + 23, (240, 190, 180))
    p.oval(m - 29, y - 22, m + 25, y + 19, c).oval(m - 18, y - 2, m + 22, y + 18, lt, None)
    p.disc(m + 6, y - 24, 6, c).disc(m + 6, y - 24, 3, (240, 170, 170), None).disc(m + 20, y - 10, 15, c).disc(m + 18, y - 24, 6, c)
    p.oval(m + 14, y - 8, m + 34, y + 4, lt, None).disc(m + 24, y - 14, 3, BLACK).disc(m + 34, y - 6, 2, (240, 120, 130))
    p.arc(m - 52, m - 52, m + 52, m + 52, 195, 245, WHITE, 4)
    return p


def cutlery(f):
    """The crew bangs on the table with knife and fork: it is hungry. (Two arms, for each of them: see crew().)"""
    p = Fig(84, 96)
    for d in (-1, 1):
        x, y = 42 + 28 * d, 66 + (6 if (d > 0) == bool(f) else -6)
        p.rope([(x, y + 10), (x, y - 26)], (206, 214, 230), 4)
        if d > 0:
            for e in (-4, 0, 4):
                p.line([(x + e, y - 26), (x + e, y - 36)], (206, 214, 230), 2)
        else:
            p.oval(x - 4, y - 42, x + 4, y - 22, (206, 214, 230))
        p.disc(x, y, 6, (124, 108, 114))
    return p


def helping(quail):
    """What there is when the gong has rung: manna, a heap of it, or for once a quail."""
    p = Fig(60, 42)
    if quail:
        c = (188, 112, 58)
        p.oval(10, 12, 46, 36, c).oval(38, 16, 52, 26, c).rope([(50, 20), (57, 15)], (250, 244, 230), 4).arc(16, 16, 38, 32, 190, 280, (226, 160, 96), 3)
        return p.oval(8, 24, 22, 36, c)
    for x, y in ((14, 30), (26, 31), (38, 31), (47, 30), (20, 21), (32, 20), (42, 21), (26, 12), (36, 12)):
        p.disc(x, y, 7, (252, 246, 224)).arc(x - 4, y - 4, x + 3, y + 3, 190, 280, WHITE, 2)
    return p


def perched(f):
    """While time stands still a dove has found a place to sit: the king's crown. She looks about."""
    p = Fig(46, 44)
    d = (-1, -1, 1, 1)[f]
    p.poly([(23 - 8 * d, 28), (23 - 21 * d, 33), (23 - 20 * d, 38), (23 - 6 * d, 36)], (232, 236, 246))
    p.oval(11, 18, 35, 40, WHITE).oval(23 + 1 * d - 7, 22, 23 + 1 * d + 7, 37, (222, 228, 242))
    p.disc(23 + 6 * d, 13, 8, WHITE).poly([(23 + 13 * d, 11), (23 + 20 * d, 14), (23 + 13 * d, 16)], (244, 160, 40))
    if f == 1:
        p.line([(23 + 6 * d, 12), (23 + 10 * d, 12)], BLACK, 2)
    else:
        p.disc(23 + 8 * d, 12, 1.8, BLACK, None)
    return p


def next_to_him(f):
    """"Thou shalt be king over Israel, and I shall be next unto thee" (1 Samuel 23:17). All the way he has done what David did: now he has a
    crown on, too, of paper. [f]: 0 before."""
    p = Fig(110, 126)
    p.arc(8, 34, 92, 118, 196, 344, BLACK, 7).arc(9, 35, 91, 117, 197, 343, (150, 92, 44), 5)                             # his bow
    q = person((70, 110, 200), "hair", (92, 56, 32), left=(-4, 14) if not f else (-14, -20 - 3 * f), right=(4, 14) if not f else (14, -26 + 3 * f), trim=GOLD, belt=(150, 92, 44),
               eyes="dot" if not f else "shut", mouth="smile" if not f else "o")
    p.put(q, 55, 72)
    p.rope([(43, 45), (67, 45)], (255, 216, 0), 3).poly([(55, 40), (59, 45), (55, 50), (51, 45)], (80, 170, 240))
    if f:
        p.poly([(41, 44), (38, 26), (47, 34), (55, 22), (63, 34), (72, 26), (69, 44)], (252, 250, 244)).line([(42, 40), (68, 40)], (240, 150, 170), 3)
        for x in (46, 55, 64):
            p.disc(x, 34, 1.6, (120, 170, 230), None)
    return p


def coach(f):
    """"They shall mount up with wings as eagles; they shall run, and not be weary" (Isaiah 40:31): this one has a stopwatch."""
    p = Fig(88, 96)
    c, dk, lt, beak = (128, 84, 56), (92, 58, 42), (168, 118, 80), (250, 196, 60)
    x, y = 48, 30                                    # his head
    p.poly([(60, 70), (80, 88), (70, 93), (52, 84)], dk)                                                                  # his tail
    for d in (-1, 1):
        p.line([(46 + 8 * d, 82), (46 + 8 * d, 91)], beak, 5).line([(40 + 8 * d, 92), (52 + 8 * d, 92)], beak, 4)
    p.oval(28, 42, 68, 88, c)
    for v in (60, 68, 76):
        for u in (40, 47, 54):
            p.arc(u - 4, v - 4, u + 4, v + 4, 20, 160, lt, 1)
    p.poly([(60, 48), (72, 58), (72, 78), (58, 86), (56, 62)], dk).line([(64, 62), (64, 80)], c, 2)                           # one wing at rest
    k = (0, 0, -5, 0)[f]                             # and the watch in the other
    p.poly([(34, 50), (40, 62), (24, 70 + k), (13, 62 + k), (24, 56 + k)], dk)
    p.box(10, 48 + k, 16, 53 + k, (150, 156, 176)).disc(13, 62 + k, 9, (150, 156, 176)).disc(13, 62 + k, 6.5, WHITE)
    a = (0, 1, 2, 3)[f] * math.pi / 2
    p.line([(13, 62 + k), (13 + 5 * math.sin(a), 62 + k - 5 * math.cos(a))], (214, 44, 44), 2)
    p.poly([(x - 12, y + 6), (x - 16, y + 20), (x - 7, y + 15), (x, y + 22), (x + 7, y + 15), (x + 16, y + 20), (x + 12, y + 6)], (250, 248, 242))         # white feathers
    p.disc(x, y, 14, (250, 248, 242))
    p.poly([(x - 10, y - 5), (x - 22, y - 1), (x - 25, y + 9), (x - 18, y + 5), (x - 9, y + 7)], beak).line([(x - 20, y + 3), (x - 10, y + 3)], (190, 130, 30), 1)
    if f == 2:
        p.disc(x - 4, y - 3, 3.4, WHITE).disc(x - 5, y - 1, 1.8, BLACK, None)                                          # he looks at it
    else:
        p.disc(x - 4, y - 3, 3.4, WHITE).disc(x - 6, y - 3, 1.8, BLACK, None)
    p.line([(x - 11, y - 10), (x + 2, y - 5)], dk, 3)
    p.rope([(x - 9, y + 18), (x - 1, y + 30), (x + 9, y + 18)], (214, 44, 44), 2, None).rope([(x - 6, y + 32), (x + 2, y + 32)], (214, 218, 230), 6)         # a whistle
    glass(p, x - 4, y, 27)
    return p


def bee(f):
    p = Fig(40, 34)
    for d in (-1, 1):
        p.oval(18 + (2 if d > 0 else -8), (2 if f else 6), 28 + (4 if d > 0 else -8), 18, (230, 242, 255, 230))
    p.oval(6, 12, 32, 28, GOLD)
    for x in (13, 19, 25):
        p.line([(x, 14), (x, 26)], (60, 44, 40), 3)
    p.disc(31, 19, 5, (60, 44, 40)).disc(33, 18, 1.5, WHITE, None).line([(33, 15), (37, 10)], BLACK, 1)
    return p


def doorman(open_, f):
    """The angel at the gate of light shakes his head, or nods."""
    p = Fig(120, 132)
    q = person((250, 250, 255), "hair", (230, 190, 90), wings=True, halo=True, left=(-4, 16), right=(6, 12) if not open_ else (14, -14), trim=GOLD,
               eyes="shut" if not open_ and f else "dot", mouth="flat" if not open_ else "smile")
    dx, dy = (0, 4 * f) if open_ else (5 * (1 - 2 * f), 0)
    p.put(q, 60 + (0 if open_ else dx * 0.4), 74 + dy)
    if open_:
        p.put(bubble("WELCOME", 14, True, 8), 64, 17)
    else:
        p.put(bubble("NOT YET", 14, True, 8), 60 + dx * 0.6, 17)
    return p


def polite(text, f, left=True):
    """One of Jacob's angels: up the ladder and down again, and makes room."""
    b = bubble(text, 14, left, 8)
    p = Fig(max(96, b.w + 6), 124)
    y = -5 if f else 0
    x = p.w / 2 + (-6 if left else 6)
    for k in (-1, 1):
        w = [(x + 6 * k, 86), (x + 26 * k, 70 + 2.2 * y), (x + 33 * k, 78 + 1.6 * y), (x + 28 * k, 90 + y), (x + 20 * k, 94), (x + 8 * k, 98)]
        p.poly(w, (250, 250, 255)).line([(x + 27 * k, 79 + 1.6 * y), (x + 10 * k, 90)], (200, 208, 236), 1)
    p.put(person((255, 246, 214), "hair", (150, 94, 52) if left else (70, 50, 46), halo=True, left=(-6, 16), right=(12, 6) if left else (6, 16), eyes="shut" if left else "dot"), x, 74)
    return p.put(b, p.w / 2, 18)


def herald(f):
    """With a trumpet, for the king."""
    p = Fig(130, 116)
    y = -5 if f else 0
    x = 50
    for k in (-1, 1):
        w = [(x + 6 * k, 60), (x + 26 * k, 44 + 2.2 * y), (x + 33 * k, 52 + 1.6 * y), (x + 28 * k, 64 + y), (x + 20 * k, 68), (x + 8 * k, 72)]
        p.poly(w, (250, 250, 255)).line([(x + 27 * k, 53 + 1.6 * y), (x + 10 * k, 64)], (200, 208, 236), 1)
    p.put(person((255, 240, 200), "hair", (230, 190, 90), halo=True, left=(-2, 14), right=(16, -8), eyes="shut", mouth=None), x, 58)
    p.line([(56, 44), (112, 30)], BLACK, 7).line([(56, 44), (112, 30)], GOLD, 5).poly([(104, 24), (124, 10), (127, 40), (107, 38)], GOLD)
    p.poly([(76, 42), (98, 36), (100, 62), (88, 58), (80, 66)], (178, 40, 54))
    return p


def mirrored(p):
    return p.im.transpose(Image.FLIP_LEFT_RIGHT)


def flock_with_banner(f):
    """Psalm 23, seen from the other side."""
    p = Fig(236, 132)
    for x, c in ((34, WHITE), (118, (236, 220, 190)), (202, WHITE)):
        im = fan((f + (x // 84)) % 2, c)
        p.put(im, x, 84)
    p.rope([(18, 96), (18, 8)], (150, 100, 56), 4).rope([(218, 96), (218, 8)], (150, 100, 56), 4)
    y = 2 * f
    p.poly([(16, 8), (118, 14 + y), (220, 8), (220, 42), (118, 48 + y), (16, 42)], (252, 252, 255))
    letters(p, "OUR SHEPHERD", 118, 28 + y, 18, (178, 40, 54), 4)
    return p


def little_rock(seed):
    p = Fig(44, 44)
    rng = np.random.default_rng(seed)
    pts = [(22 + math.cos(a) * 17 * k, 22 + math.sin(a) * 17 * k) for a, k in zip(np.linspace(0, 2 * math.pi, 10)[:-1], 0.8 + 0.25 * rng.random(9))]
    c = [(142, 124, 156), (156, 130, 116)][seed % 2]
    p.poly(pts, c)
    for x, y, r in ((17, 18, 4), (27, 25, 3), (18, 28, 2)):
        p.disc(x, y, r, shade(c, 0.75), shade(c, 0.55))
    return p


# ------------------------------------------------------------------ all of them

def sprites():
    s = {}
    # the day
    s["sky_balloon_a"] = balloon((226, 58, 52), (252, 214, 70), (52, 92, 170))
    s["sky_balloon_b"] = balloon((60, 130, 220), (246, 248, 252), (224, 60, 60), "sheep")
    for f in range(4):
        s[f"sky_storks{f}"] = flock(f)
        s[f"sky_dove{f}"] = dove(f)
    for f in range(2):
        s[f"sky_kite{f}"] = kite(f)
    for k, r, q in (("a", 25, 1), ("b", 20, 2), ("c", 30, 5)):
        s[f"sky_ice_{k}"] = hailstone(r, "o" if k != "b" else "sad", q)
    for f in range(13):
        s[f"sky_fall{f}"] = falling(f)
    s["sky_jonathan"] = spaceman()
    # the scales
    for k, c in (("blue", (47, 107, 224)), ("red", (224, 60, 49))):
        s[f"sky_pan_{k}_up"], s[f"sky_pan_{k}_down"] = pan(c, False), pan(c, True)
        for f in range(2):
            s[f"sky_pan_{k}_just{f}"] = pan(c, True, f)
    s["sky_tekel"], s["sky_just"] = writing("TEKEL", 30), writing("A JUST|WEIGHT", 25)
    for f in range(2):
        s[f"sky_hand{f}"] = writing_hand(f)
        s[f"sky_king{f}"] = belshazzar(f)
        s[f"sky_ding{f}"] = ding(f)
        # the field by night, and the sun's bed
        s[f"sky_lad{f}"] = lad(f)
        s[f"sky_lantern{f}"] = lantern(f)
        # the ladder, and what flows with milk and honey
        s[f"sky_bee{f}"] = bee(f)
        s[f"sky_no{f}"], s[f"sky_yes{f}"] = doorman(False, f), doorman(True, f)
        s[f"sky_sorry{f}"], s[f"sky_after{f}"] = polite("SORRY", f), polite("AFTER YOU", f, False)
        s[f"sky_angel{f}"] = angel(f)
        s[f"sky_hail{f}"] = hail(f)
        s[f"sky_sheep{f}"] = space_sheep(f)
        # for the king
        s[f"sky_herald{f}"], s[f"sky_heralr{f}"] = herald(f), mirrored(herald(f))
        s[f"sky_banner{f}"] = flock_with_banner(f)
        s[f"sky_fan_a{f}"] = fan(f, sign=(224, 60, 49))
        s[f"sky_fan_c{f}"] = fan(f, (110, 104, 120), (47, 107, 224))
    s["sky_wake"] = wide_awake()
    for f in range(4):
        s[f"sky_coach{f}"] = coach(f)
    s["sky_go"] = bubble("GO!", 18, False, 10)
    s["sky_km0"], s["sky_km1"] = (writing(f"384 {n} KM", 22, (122, 240, 150)) for n in ("400", "399"))
    s["sky_arms0"], s["sky_arms1"], s["sky_manna"], s["sky_quail"] = cutlery(0), cutlery(1), helping(False), helping(True)
    for f in range(4):
        s[f"sky_perched{f}"] = perched(f)
    s["sky_next"] = next_to_him(0)
    for f in (0, 1):
        s[f"sky_next_glad{f}"] = next_to_him(f + 1)
    for f in range(8):
        s[f"sky_owl{f}"] = owl(f)
    for f in range(4):
        s[f"sky_fly{f}"] = firefly(f)
    for f in range(3):
        s[f"sky_zzz{f}"] = zzz(f)
        s[f"sky_hamster{f}"] = hamster(f)
        s[f"sky_rocket{f}"] = rocket(f)
        s[f"sky_chariot{f}"] = chariot(f)
    for f in range(4):
        s[f"sky_twa{f}"] = twinkle(17, (255, 250, 214), f)
        s[f"sky_twb{f}"] = twinkle(11, (196, 220, 255), f)
        s[f"sky_meteor{f}"] = meteor(f)
        s[f"sky_alien{f}"] = alien(f)
    for f in range(5):
        s[f"sky_hop{f}"] = hopping(f)
    s["sky_rock0"], s["sky_rock1"] = little_rock(1), little_rock(2)
    # away in between: an empty picture for all these frames (it is in the atlas only once)
    for f in range(4, 41):
        s[f"sky_meteor{f}"] = Pic(2, 2)
    # fireworks: what a colour switches on begins with its first picture, so of each there are three that begin at another one. They don't all go off at once
    for k, c, some in (("r", (250, 90, 90), "ab"), ("g", (120, 230, 130), "ab"), ("y", (255, 214, 80), "abc"), ("b", (110, 180, 255), "bc")):
        q = [firework(c, f) if f < 5 else Pic(2, 2) for f in range(12)]
        for i in some:
            for f in range(12):
                s[f"sky_fw{k}{i}{f}"] = q[(f + 4 * "abc".index(i)) % 12]
    for f in range(CONFETTI):
        s[f"sky_confetti{f}"] = confetti(f)
    # as images: a Pic made here is not the one "python3 sprites.py" knows
    return {k: v if isinstance(v, Image.Image) else v.im for k, v in s.items()}


if __name__ == "__main__":
    # a sheet to look at: art_sky.py OUT.png [scale]
    import sys
    pics = list(sprites().items())
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    x = y = row = 0
    place = []
    for name, im in pics:
        w, h = im.size
        if x + w + 8 > 1900 // k:
            x, y, row = 0, y + row + 20, 0
        place.append((name, im, x + 4, y + 4))
        x += w + 8
        row = max(row, h)
    out = Image.new("RGBA", (1900 // k, y + row + 20), (92, 92, 150, 255))
    for name, im, px, py in place:
        out.alpha_composite(im, (px, py))
    out = out.resize((out.size[0] * k, out.size[1] * k), Image.NEAREST)
    d = ImageDraw.Draw(out)
    for name, im, px, py in place:
        d.text((px * k, (py + im.size[1]) * k + 2), name[4:], fill=(255, 255, 255))
    out.convert("RGB").save(sys.argv[1])
    print(out.size, len(pics))
