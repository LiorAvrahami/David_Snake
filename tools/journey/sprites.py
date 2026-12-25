"""The journey's small pictures, drawn in the way of the original sprites
(flat colours, black one pixel outlines, 48 pixels to a cell), packed with
the original ones into sheets: app/src/main/assets/journey/atlas.png for what
every world needs, atlas_X.png for what only world X does, and atlas.txt
(name x y w h, and the world, if it is in a world's sheet). A sprite is drawn
centred on its place."""
import glob
import importlib
import math
import os

import numpy as np
from PIL import Image, ImageDraw

from worldlib import ASSETS, ROOT

RES = os.path.join(ROOT, "app", "src", "main", "res", "drawable-nodpi")
BLACK = (0, 0, 0, 255)
COLORS = dict(red=(224, 60, 49), blue=(47, 107, 224), green=(47, 168, 79), yellow=(242, 194, 0),
              purple=(154, 79, 208), orange=(240, 128, 32), teal=(32, 128, 128), white=(244, 244, 244))


def shade(c, k):
    """Darker (k < 1) or lighter (k > 1)."""
    if k <= 1:
        return tuple(int(v * k) for v in c[:3])
    return tuple(int(v + (255 - v) * (k - 1)) for v in c[:3])


class Pic:
    """A small canvas; shapes get a black outline unless told otherwise."""

    def __init__(self, w=48, h=48):
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.w, self.h = w, h

    def disc(self, x, y, r, fill, line=BLACK):
        self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=line)
        return self

    def oval(self, x0, y0, x1, y1, fill, line=BLACK):
        self.d.ellipse([x0, y0, x1, y1], fill=fill, outline=line)
        return self

    def box(self, x0, y0, x1, y1, fill, line=BLACK):
        self.d.rectangle([x0, y0, x1, y1], fill=fill, outline=line)
        return self

    def poly(self, pts, fill, line=BLACK):
        self.d.polygon(pts, fill=fill, outline=line)
        return self

    def line(self, pts, fill, width=1):
        self.d.line(pts, fill=fill, width=width)
        return self

    def dot(self, x, y, fill):
        self.d.point([(x, y)], fill=fill)
        return self

    def paste(self, other, x, y):
        im = other.im if isinstance(other, Pic) else other
        self.im.alpha_composite(im, (x, y))
        return self

    def outline(self, line=BLACK):
        """A one pixel black line around everything drawn so far."""
        a = np.array(self.im)
        m = a[..., 3] > 0
        g = np.zeros_like(m)
        g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        a[g & ~m] = line
        self.im = Image.fromarray(a)
        self.d = ImageDraw.Draw(self.im)
        return self


def star_points(x, y, r, inner, n=4, rot=0.0):
    pts = []
    for i in range(2 * n):
        a = math.pi * i / n - math.pi / 2 + rot
        k = r if i % 2 == 0 else inner
        pts.append((x + math.cos(a) * k, y + math.sin(a) * k))
    return pts


def button(c, on):
    p = Pic()
    p.oval(4, 7, 43, 44, (120, 116, 108))            # the stone ring it sits in
    p.oval(4, 4, 43, 41, (176, 172, 160))
    p.oval(8, 8, 39, 37, (92, 88, 82))
    if on:
        p.oval(11, 12, 36, 35, shade(c, 0.62), None)
        p.oval(13, 14, 34, 33, shade(c, 0.78), None)
    else:
        p.oval(10, 9, 37, 34, shade(c, 0.55))
        p.oval(10, 5, 37, 29, c)
        p.oval(14, 8, 24, 14, shade(c, 1.6), None)
    return p.im


def plate(c, on):
    p = Pic()
    if on:
        p.box(3, 3, 44, 44, (96, 92, 86))
        p.box(7, 7, 40, 40, shade((190, 184, 168), 0.8))
        p.box(11, 11, 36, 36, shade(c, 1.25))
        p.box(16, 16, 31, 31, shade((190, 184, 168), 0.8))
    else:
        p.box(3, 6, 44, 45, (110, 104, 96))
        p.box(3, 2, 44, 41, (206, 200, 184))
        p.box(8, 7, 39, 36, shade(c, 0.85))
        p.box(13, 12, 34, 31, (206, 200, 184))
        p.line([(4, 3), (43, 3)], (236, 232, 220)).line([(4, 3), (4, 40)], (236, 232, 220))
    # four studs
    for x, y in ((6, 5 if not on else 6), (41, 5 if not on else 6), (6, 38 if not on else 41), (41, 38 if not on else 41)):
        p.dot(x, y, (60, 56, 50))
    return p.im


def gate(c):
    """One cell of a gate that runs up and down."""
    p = Pic()
    w = (148, 98, 52)
    p.d.rectangle([13, 0, 34, 47], fill=w)
    p.d.rectangle([13, 0, 15, 47], fill=shade(w, 1.25))
    p.d.rectangle([31, 0, 34, 47], fill=shade(w, 0.72))
    p.line([(12, 0), (12, 47)], BLACK).line([(35, 0), (35, 47)], BLACK)
    p.d.rectangle([20, 0, 27, 47], fill=c)
    p.line([(19, 0), (19, 47)], BLACK).line([(28, 0), (28, 47)], BLACK)
    for y in (6, 36):
        p.d.rectangle([10, y, 37, y + 6], fill=(150, 150, 158), outline=BLACK)
        p.dot(14, y + 3, BLACK).dot(33, y + 3, BLACK)
    return p.im


def door():
    """One cell of the great doors with the sockets."""
    p = Pic()
    w = (122, 66, 34)
    p.d.rectangle([5, 0, 42, 47], fill=w)
    p.d.rectangle([5, 0, 8, 47], fill=(244, 206, 40))
    p.d.rectangle([39, 0, 42, 47], fill=(214, 168, 24))
    for x in (4, 9, 38, 43):
        p.line([(x, 0), (x, 47)], BLACK)
    for y in (0, 16, 32):
        p.line([(10, y), (37, y)], shade(w, 0.7))
    return p.im


def tiny_note(c, line=BLACK, s=1.0):
    p = Pic(int(22 * s), int(26 * s))
    f = lambda *v: [int(round(a * s)) for a in v]
    p.d.rectangle(f(9, 3, 12, 19), fill=c)
    p.d.polygon([tuple(f(9, 2)), tuple(f(20, 3)), tuple(f(20, 9)), tuple(f(12, 9))], fill=c)
    p.d.ellipse(f(2, 15, 12, 23), fill=c)
    return p.outline(line) if line else p


def socket(on):
    p = Pic(30, 30)
    if on:
        p.disc(14, 14, 13, (255, 232, 120, 110), None)
        p.paste(tiny_note((255, 226, 40)), 4, 2)
    else:
        p.paste(tiny_note((52, 26, 14), (92, 50, 26, 255)), 4, 2)
    return p.im


def gem(c, on):
    p = Pic(26, 26)
    if on:
        p.disc(12, 12, 12, (*shade(c, 1.4), 110), None)
    p.poly([(12, 3), (21, 12), (12, 21), (3, 12)], shade(c, 1.35) if on else shade(c, 0.6))
    p.line([(8, 11), (12, 7)], (255, 255, 255, 255) if on else shade(c, 0.95))
    return p.im


def plank():
    """A cell of a bridge that runs left to right."""
    p = Pic()
    for i in range(3):
        w = [(176, 122, 66), (164, 112, 60), (186, 132, 74)][i]
        p.d.rectangle([i * 16, 1, i * 16 + 14, 46], fill=w)
        p.line([(i * 16 + 2, 1), (i * 16 + 2, 46)], shade(w, 1.25))
        p.line([(i * 16 + 15, 0), (i * 16 + 15, 47)], BLACK)
        p.dot(i * 16 + 7, 5, BLACK).dot(i * 16 + 7, 42, BLACK)
    p.line([(0, 0), (47, 0)], BLACK).line([(0, 47), (47, 47)], BLACK)
    return p.im


def rail():
    p = Pic(48, 10)
    p.d.rectangle([0, 3, 47, 5], fill=(206, 170, 104))
    p.line([(0, 2), (47, 2)], BLACK).line([(0, 6), (47, 6)], BLACK)
    p.disc(23, 4, 4, (120, 76, 38))
    return p.im


def lamp(frame):
    """The checkpoint: an oil lamp on a medallion in the floor; frame -1 is unlit."""
    p = Pic(48, 48)
    lit = frame >= 0
    rim, floor, clay = ((206, 170, 104), (252, 240, 208), (226, 150, 52)) if lit else ((134, 130, 122), (178, 174, 166), (148, 134, 114))
    p.disc(23, 26, 20.5, rim).disc(23, 26, 17, floor)
    if lit:
        p.disc(37, 17, (9, 11, 10)[frame], (255, 226, 130), None)
    # from the side: a bowl on a foot, the handle at the left, the wick in the spout at the right
    p.d.arc([5, 21, 19, 35], 90, 290, fill=BLACK, width=5)
    p.d.arc([6, 22, 18, 34], 90, 290, fill=clay, width=3)
    p.poly([(17, 37), (29, 37), (31, 41), (15, 41)], shade(clay, 0.82))
    p.poly([(11, 26), (28, 26), (35, 22), (40, 24), (37, 30), (31, 36), (25, 38), (19, 38), (13, 34)], clay)
    p.d.line([(14, 28), (29, 28)], fill=shade(clay, 1.25), width=2)
    p.oval(14, 23, 27, 28, shade(clay, 0.6))
    if lit:
        h, w = ((17, 5), (20, 4.4), (15, 5.4))[frame]
        p.poly([(37.5, 23 - h), (37.5 + w * 0.8, 17), (37.5 + w * 0.55, 22), (37.5, 24), (37.5 - w * 0.55, 22), (37.5 - w * 0.8, 17)], (255, 140, 30))
        p.poly([(37.5, 23 - h * 0.6), (37.5 + w * 0.4, 19), (37.5, 22.5), (37.5 - w * 0.4, 19)], (255, 246, 170), None)
    return p.im


def portal(c):
    n = 84
    y, x = np.mgrid[0:n, 0:n]
    dx, dy = x - n / 2 + 0.5, y - n / 2 + 0.5
    r = np.hypot(dx, dy)
    a = np.arctan2(dy, dx)
    k = np.sin(3 * a + r * 0.28)
    out = np.zeros((n, n, 4), np.uint8)
    cols = [shade(c, 0.45), c, shade(c, 1.5)]
    idx = np.where(k > 0.45, 2, np.where(k > -0.35, 1, 0))
    for i, q in enumerate(cols):
        out[idx == i, :3] = q
    out[r < 7, :3] = (255, 255, 255)
    out[..., 3] = np.where(r < 34, 255, 0)
    im = Image.fromarray(out)
    d = ImageDraw.Draw(im)
    d.ellipse([7, 7, n - 8, n - 8], outline=BLACK)
    d.ellipse([6, 6, n - 7, n - 7], outline=(*shade(c, 1.4), 255))
    d.ellipse([5, 5, n - 6, n - 6], outline=BLACK)
    return im


def sheep(step):
    """From above, facing up."""
    p = Pic()
    leg = (50, 46, 50)
    s = 3 if step else 0
    for x, y in ((13, 14 - s), (33, 14 + s), (13, 36 + s), (33, 36 - s)):
        p.oval(x - 3, y - 4, x + 3, y + 4, leg)
    wool = (246, 244, 236)
    q = Pic()
    for x, y, r in ((23, 27, 13), (15, 21, 7), (31, 21, 7), (13, 29, 7), (33, 29, 7), (17, 37, 7), (29, 37, 7), (23, 40, 6), (23, 17, 7)):
        q.d.ellipse([x - r, y - r, x + r, y + r], fill=wool)
    q.outline()
    for x, y in ((18, 26), (27, 24), (23, 33), (30, 32), (15, 32)):
        q.d.arc([x - 4, y - 3, x + 4, y + 4], 200, 340, fill=(186, 182, 172))
    p.paste(q, 0, 0)
    p.oval(9, 8, 18, 14, (232, 186, 178)).oval(28, 8, 37, 14, (232, 186, 178)) # ears (dark ones looked like a skull's eyes from afar)
    p.oval(16, 1, 30, 18, (104, 92, 96))                                       # face, with eyes that one sees from every side
    for x in (19.5, 26.5):
        p.disc(x, 8, 3, (255, 255, 255)).disc(x, 7, 1, BLACK)
    p.d.line([(21, 3), (22, 3)], fill=(60, 52, 56)); p.d.line([(24, 3), (25, 3)], fill=(60, 52, 56))
    p.d.ellipse([17, 13, 29, 21], fill=wool)
    return p.im


def gong(c, on):
    p = Pic()
    p.box(3, 3, 8, 45, (150, 96, 50)).box(38, 3, 43, 45, (150, 96, 50)).box(1, 2, 45, 8, (172, 114, 60))
    p.line([(16, 8), (18, 13)], BLACK).line([(30, 8), (28, 13)], BLACK)
    g = (255, 214, 60) if on else (214, 160, 40)
    p.disc(23, 27, 15, g)
    p.disc(23, 27, 10, c if on else shade(c, 0.75))
    p.disc(23, 27, 5, g)
    p.line([(13, 20), (18, 16)], (255, 250, 200))
    return p.im


def rope(cut):
    p = Pic()
    r = (201, 166, 107)
    if not cut:
        p.d.rectangle([0, 21, 47, 26], fill=r)
        p.line([(0, 20), (47, 20)], BLACK).line([(0, 27), (47, 27)], BLACK)
        for x in range(2, 48, 6):
            p.line([(x, 26), (x + 4, 21)], shade(r, 0.65))
    else:
        for x0, x1 in ((0, 14), (34, 47)):
            p.d.rectangle([x0, 21, x1, 26], fill=r)
            p.line([(x0, 20), (x1, 20)], BLACK).line([(x0, 27), (x1, 27)], BLACK)
        for k in (-3, 0, 3):
            p.line([(14, 23), (19, 23 + 2 * k)], shade(r, 0.65)).line([(34, 23), (29, 23 - 2 * k)], shade(r, 0.65))
    return p.im


def star(on):
    p = Pic(56, 56)
    if on:
        p.disc(27, 27, 25, (255, 240, 150, 60), None).disc(27, 27, 17, (255, 240, 150, 90), None)
        p.poly(star_points(27, 27, 23, 7), (255, 236, 90))
        p.poly(star_points(27, 27, 11, 4), (255, 255, 255), None)
    else:
        p.poly(star_points(27, 27, 19, 6), (70, 80, 130), (150, 164, 220, 255))
    return p.im


def spark():
    p = Pic(16, 16)
    p.poly(star_points(7.5, 7.5, 7, 2), (255, 240, 60), None)
    return p.im


def crown():
    p = Pic()
    y = (255, 216, 0)
    p.poly([(5, 38), (2, 14), (13, 24), (23, 6), (33, 24), (44, 14), (41, 38)], y)
    p.box(5, 34, 41, 41, (232, 186, 0))
    for x, yy in ((2, 12), (23, 5), (44, 12)):
        p.disc(x if x > 2 else 3, yy, 3, (255, 240, 120))
    p.poly([(23, 34), (27, 38), (23, 42), (19, 38)], (224, 60, 49))
    p.disc(12, 37, 2, (47, 107, 224)).disc(34, 37, 2, (47, 107, 224))
    p.line([(9, 30), (7, 20)], (255, 250, 190))
    return p.im


def water(i):
    p = Pic()
    p.d.rectangle([0, 0, 47, 47], fill=(58, 140, 206))
    for k in range(3):
        x = (8 + 17 * k + 5 * i) % 48
        y = 8 + 15 * k
        p.d.arc([x - 7, y - 3, x + 1, y + 4], 200, 340, fill=(150, 208, 240))
        p.d.arc([x + 1, y - 3, x + 9, y + 4], 200, 340, fill=(150, 208, 240))
    return p.im


def foam(i):
    p = Pic()
    rng = np.random.default_rng(5 + i)
    for _ in range(12):
        x, y = rng.integers(2, 46, 2)
        r = int(rng.integers(3, 8))
        p.disc(int(x), int(y), r, (240, 250, 255, 220), None)
    return p.im


# ------------------------------------------------------- Saul's disguises

def rug():
    """A piece of the king's own carpet, to stand on."""
    p = Pic(56, 72)
    for x in range(8, 48, 4):
        p.line([(x, 8), (x, 67)], (250, 236, 190))
    p.box(5, 12, 50, 63, (250, 206, 60)).box(10, 17, 45, 58, (178, 34, 46), (120, 20, 30))
    return p.im


def bush():
    """The bush Saul hides behind, in front of him (he faces up)."""
    p = Pic(72, 72)
    g = (58, 140, 62)
    q = Pic(72, 72)
    for x, y, r in ((18, 24, 9), (54, 24, 9), (28, 17, 9), (44, 17, 9), (36, 15, 9)):
        q.d.ellipse([x - r, y - r, x + r, y + r], fill=g)
    q.outline()
    for x, y in ((20, 22), (30, 14), (42, 16), (52, 22), (36, 18)):
        q.d.arc([x - 4, y - 3, x + 3, y + 3], 180, 320, fill=shade(g, 1.4))
    p.paste(q, 0, 0)
    for x, y in ((25, 20), (47, 21)):
        p.disc(x, y, 2, (240, 90, 120))
    return p.im


def camel():
    """From above, facing up, under Saul."""
    p = Pic(72, 96)
    c = (206, 156, 92)
    p.oval(20, 30, 51, 88, c)
    p.oval(28, 22, 43, 44, c, None)
    p.poly([(29, 34), (31, 12), (40, 12), (42, 34)], c, None)
    p.oval(28, 2, 43, 22, c)
    p.line([(30, 20), (29, 34)], BLACK).line([(41, 20), (42, 34)], BLACK)
    p.dot(32, 9, BLACK).dot(39, 9, BLACK)
    p.box(22, 40, 49, 66, (190, 50, 50))
    p.line([(24, 44), (47, 44)], (250, 214, 90)).line([(24, 62), (47, 62)], (250, 214, 90))
    p.line([(35, 88), (37, 94)], BLACK, 2)
    return p.im


def boat():
    p = Pic(84, 84)
    w = (164, 104, 54)
    p.poly([(41, 3), (62, 26), (64, 60), (54, 79), (28, 79), (18, 60), (20, 26)], w)
    p.poly([(41, 11), (56, 29), (58, 58), (50, 72), (32, 72), (24, 58), (26, 29)], shade(w, 0.65))
    p.box(24, 58, 58, 64, shade(w, 1.2)).box(25, 28, 57, 32, shade(w, 1.2))
    return p.im


def cloud():
    p = Pic(96, 84)
    for x, y, r in ((26, 48, 17), (70, 48, 17), (48, 36, 20), (48, 54, 20), (34, 34, 14), (62, 34, 14)):
        p.d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    p.outline((120, 150, 190, 255))
    return p.im


def saucer():
    p = Pic(96, 96)
    p.disc(47, 47, 40, (150, 158, 176))
    p.disc(47, 47, 31, (110, 118, 140))
    for i in range(8):
        a = i * math.pi / 4
        p.disc(47 + 35 * math.cos(a), 47 + 35 * math.sin(a), 3, (255, 90, 90) if i % 2 else (120, 240, 160))
    return p.im


def helmet():
    p = Pic(64, 64)
    p.disc(31, 34, 23, (180, 220, 255, 90))
    p.d.arc([14, 17, 48, 50], 190, 250, fill=(255, 255, 255, 230), width=3)
    return p.im


# --------------------------------------------- Jonathan, the sling, the sun, Jericho

def jonathan():
    """David's friend, the king's son: dark hair, a circlet, his bow (1 Samuel 18:4). From above, facing up."""
    p = Pic()
    skin, blue, bow = (222, 184, 135), (70, 110, 200), (150, 92, 44)
    # the bow before him, and its string
    p.d.arc([5, 5, 42, 35], 195, 345, fill=BLACK, width=5)
    p.d.arc([6, 6, 41, 34], 197, 343, fill=bow, width=3)
    p.line([(7, 17), (40, 17)], (250, 250, 240))
    # arms: sleeves and hands
    q = Pic()
    for sg in (-1, 1):
        x = 23.5 + 11 * sg
        q.d.polygon([(23.5 + 7 * sg, 33), (x + 3 * sg, 29), (x + 2 * sg, 20), (x - 3 * sg, 20), (x - 3 * sg, 27), (23.5 + 5 * sg, 28)], fill=blue)
        q.d.ellipse([x - 4, 13, x + 3, 21], fill=skin)
    p.paste(q.outline(), 0, 0)
    # his head
    p.oval(14, 20, 33, 42, (92, 56, 32))
    for x, y0, y1 in ((18, 28, 33), (21, 33, 38), (24, 25, 30), (27, 32, 37), (30, 27, 32)):
        p.line([(x, y0), (x, y1)], (128, 82, 48))
    # the circlet lies over his brow only (a whole ring looked like a face on his back), and his nose shows the way
    p.poly([(21, 21), (26, 21), (23, 15)], skin)
    q = Pic()
    q.d.arc([14, 21, 33, 41], 190, 350, fill=(255, 216, 0), width=4)
    p.paste(q, 0, 0)
    p.d.arc([18, 25, 29, 37], 200, 340, fill=(150, 110, 0))
    p.poly([(23, 19), (26, 23), (23, 27), (20, 23)], (80, 170, 240))
    return p.im


def sling(on):
    """A sling on a round slab, with a stone in its pouch. The four marks tell that it can go any way."""
    p = Pic(52, 52)
    p.disc(25, 27, 23, (150, 132, 104)).disc(25, 25, 23, (226, 212, 180)).disc(25, 25, 18, (206, 188, 150))
    for d in range(4):
        a = math.pi / 2 * d
        ux, uy = math.sin(a), -math.cos(a)
        t = lambda f, w: (25 + ux * f - uy * w, 25 + uy * f + ux * w)
        p.poly([t(21.5, 0), t(17, 4), t(17, -4)], (170, 108, 54) if on else (180, 164, 134), None)
    if not on:
        # empty: the strap lies there slack, and nothing in it
        p.disc(25, 25, 18, (172, 162, 140))
        for w, c in ((5, BLACK), (3, (150, 132, 110))):
            p.d.arc([12, 20, 26, 36], 90, 300, fill=c, width=w)
            p.d.arc([24, 16, 39, 32], 250, 100, fill=c, width=w)
            p.d.arc([18, 27, 34, 38], 10, 150, fill=c, width=w)
        return p.im
    cord = (122, 74, 36)
    for w, c in ((4, BLACK), (2, cord)):
        p.d.arc([9, 14, 27, 44], 60, 262, fill=c, width=w)
        p.d.arc([23, 10, 41, 40], 240, 80, fill=c, width=w)
    q = Pic(52, 52)
    q.d.ellipse([15, 18, 35, 32], fill=(164, 98, 48))
    q.outline()
    p.paste(q, 0, 0)
    p.d.arc([17, 19, 33, 30], 20, 160, fill=(120, 68, 30))
    if on:
        p.oval(18, 17, 32, 29, (150, 154, 164))
        p.oval(20, 19, 26, 23, (214, 218, 226), None)
    return p.im


def stone():
    p = Pic(18, 18)
    p.oval(2, 3, 15, 14, (150, 154, 164))
    p.oval(4, 5, 9, 8, (222, 226, 232), None)
    return p.im


def sun(on):
    """Joshua's sun in the floor. (Three times as large as it lies on one cell, so that a great one is smooth, too: Scene.drawSun.)"""
    k = 3
    n = 64 * k
    p = Pic(n, n)
    m = 31.5 * k
    def disc(x, y, r, c, line=2):
        if line:
            p.d.ellipse([x - r - line, y - r - line, x + r + line, y + r + line], fill=BLACK)
        p.d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    disc(m, m + 2 * k, 25 * k, (40, 44, 80))
    disc(m, m, 25 * k, (92, 104, 170) if not on else (255, 206, 60))
    disc(m, m, 21 * k, (44, 52, 112) if not on else (255, 236, 140), 0)
    c = (255, 206, 40) if on else (216, 170, 60)
    p.d.polygon(star_points(m, m, 20.6 * k, 12.4 * k, 12), fill=BLACK)
    p.d.polygon(star_points(m, m, 19.4 * k, 11.6 * k, 12), fill=c)
    disc(m, m, 11 * k, (255, 226, 80) if on else (240, 196, 80))
    if on:                                       # wide awake
        for u in (-4, 4):
            disc(m + u * k, m - 2 * k, 1.8 * k, BLACK, 0)
        p.d.arc([m - 5 * k, m - 3 * k, m + 5 * k, m + 6.5 * k], 15, 165, fill=BLACK, width=3)
    else:
        for u in (-4, 4):
            p.d.arc([m + (u - 2.4) * k, m - 4 * k, m + (u + 2.4) * k, m + 0.8 * k], 10, 170, fill=BLACK, width=3)
        p.d.line([(m - 2 * k, m + 5 * k), (m + 2 * k, m + 5 * k)], fill=BLACK, width=3)
    return p.im


def robe():
    """What Saul wears when nothing hides him: the king's purple, seen from above, lined with ermine. (He faces up; the original picture of him,
    a grey head in a golden ring, is drawn over it.)"""
    p = Pic(72, 72)
    q = Pic(72, 72)
    ermine = (250, 246, 236)
    q.d.polygon([(21, 44), (54, 44), (62, 64), (52, 68), (23, 68), (13, 64)], fill=ermine)
    q.d.polygon([(24, 44), (51, 44), (56, 60), (48, 63), (27, 63), (19, 60)], fill=(126, 54, 158))
    q.d.ellipse([17, 38, 58, 57], fill=(148, 70, 182))
    q.outline()
    for x, y in ((16, 62), (22, 65), (29, 66), (37, 66), (45, 66), (52, 65), (59, 62)):
        q.d.line([(x, y - 1), (x, y + 1)], fill=(40, 34, 40))
    q.d.arc([22, 44, 53, 64], 20, 160, fill=(110, 44, 140), width=2)
    p.paste(q, 0, 0)
    return p.im


def points():
    """... and the points of his crown, over that ring."""
    p = Pic(72, 72)
    cx, cy = 37.5, 46.5
    q = Pic(72, 72)
    for i in range(8):
        a = math.pi / 4 * i + math.pi / 8
        t = lambda r, w: (cx + r * math.cos(a) - w * math.sin(a), cy + r * math.sin(a) + w * math.cos(a))
        q.d.polygon([t(7, 3), t(13, 0), t(7, -3)], fill=(255, 226, 40))
    q.outline()
    q.d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(0, 0, 0, 0))
    p.paste(q, 0, 0)
    for i in range(8):
        a = math.pi / 4 * i
        p.disc(cx + 7.5 * math.cos(a), cy + 7.5 * math.sin(a), 1, (226, 40, 60) if i % 2 else (60, 150, 230), None)
    return p.im


def post(c, on):
    """What a gate slides into; its gem tells the gate's colour also while it stands open."""
    p = Pic(34, 34)
    p.box(3, 5, 29, 31, (84, 86, 98)).box(3, 2, 29, 28, (150, 154, 168))
    p.line([(4, 3), (28, 3)], (206, 210, 222)).line([(4, 3), (4, 27)], (206, 210, 222))
    p.disc(16, 15, 9, (70, 72, 84))
    p.poly([(16, 7), (24, 15), (16, 23), (8, 15)], shade(c, 1.35) if on else shade(c, 0.72))
    p.line([(12, 14), (16, 10)], (255, 255, 255, 255) if on else shade(c, 1.1))
    return p.im


def gem_not(c, on):
    """The gem of a gate that its colour shuts: a ring with a bar, as on a road sign."""
    p = Pic(30, 30)
    if on:
        p.disc(14, 14, 14, (*shade(c, 1.4), 110), None)
    k = shade(c, 1.3) if on else shade(c, 0.72)
    p.disc(14, 14, 10, k)
    p.box(7, 11, 21, 16, (255, 255, 255) if on else (190, 190, 190))
    return p.im


def jericho(crack):
    """One cell of the walls of Jericho, from above; [crack] 0..3."""
    p = Pic()
    c = (214, 176, 118)
    p.d.rectangle([0, 0, 47, 47], fill=c)
    for r, y in enumerate((0, 16, 32)):
        for x in range(-12 if r % 2 else 0, 48, 24):
            k = 1 + 0.09 * math.sin(7.1 * x + 3.3 * y)
            p.d.rectangle([x + 1, y + 1, x + 22, y + 14], fill=shade(c, k))
            p.line([(x + 1, y + 1), (x + 22, y + 1)], shade(c, 1.35))
            p.line([(x, y + 15), (x + 23, y + 15)], shade(c, 0.55)).line([(x + 23, y), (x + 23, y + 15)], shade(c, 0.55))
    cracks = [[(8, 0), (14, 9), (11, 18), (20, 27)], [(47, 12), (36, 17), (33, 28), (24, 31), (21, 47)], [(0, 33), (10, 30), (17, 38), (29, 36), (40, 44)]]
    for line in cracks[:crack]:
        p.line(line, BLACK, 2 if crack > 1 else 1)
    return p.im


def horn(on):
    """A ram's horn: one for each time around the walls."""
    p = Pic(30, 26)
    c = (255, 214, 70) if on else (120, 104, 84)
    q = Pic(30, 26)
    q.d.polygon([(2, 7), (9, 9), (17, 8), (22, 2), (28, 4), (28, 14), (20, 17), (9, 14), (3, 11)], fill=c)
    p.paste(q.outline(), 0, 0)
    p.oval(23, 2, 29, 14, shade(c, 0.6))
    if on:
        p.line([(9, 11), (18, 11)], (255, 250, 200))
    return p.im


def edge(im, k=2, color=(255, 255, 255, 235)):
    """A light border around a figure, to be drawn under it: so it is seen on any ground."""
    im = im if isinstance(im, Image.Image) else im.im
    q = Image.new("RGBA", (im.width + 2 * k, im.height + 2 * k))
    q.paste(im, (k, k))
    m = np.array(q)[..., 3] > 0
    g = m.copy()
    for _ in range(k):
        q = g.copy()
        q[1:] |= g[:-1]; q[:-1] |= g[1:]; q[:, 1:] |= g[:, :-1]; q[:, :-1] |= g[:, 1:]
        g = q
    out = np.zeros(m.shape + (4,), np.uint8)
    out[g] = color
    return Image.fromarray(out)


def golden(im):
    """A note that has become score."""
    a = np.array(im)
    m = (a[..., 3] > 0) & (a[..., 0] < 90) & (a[..., 1] > 90) & (a[..., 2] > 90)
    a[m, :3] = (255, 206, 20)
    return Image.fromarray(a)


def originals():
    names = dict(david="davide", saul_steady="attacker_steady", saul_throw="attacker_throw",
                 harp0="harp1", harp1="harp2", harp2="harp3", note0="note1", note1="note2", note2="note3",
                 spear="spear", spear_stuck="spear_stuck")
    return {k: Image.open(os.path.join(RES, v + ".png")).convert("RGBA") for k, v in names.items()}


ART = {}            # what comes out of the worlds' own art_X.py


def everything():
    s = originals()
    for n, c in COLORS.items():
        for on in (0, 1):
            s[f"button_{n}_{on}"] = button(c, on)
            s[f"plate_{n}_{on}"] = plate(c, on)
            s[f"gem_{n}_{on}"] = gem(c, on)
            s[f"gong_{n}_{on}"] = gong(c, on)
            s[f"post_{n}_{on}"] = post(c, on)
            s[f"gemnot_{n}_{on}"] = gem_not(c, on)
        s[f"gate_{n}"] = gate(c)
        s[f"portal_{n}"] = portal(c)
    s["door"] = door()
    s["socket_off"], s["socket_on"] = socket(0), socket(1)
    s["plank"], s["rail"] = plank(), rail()
    s["lamp_off"] = lamp(-1)
    for i in range(3):
        s[f"lamp_on{i}"] = lamp(i)
        s[f"water{i}"] = water(i)
        s[f"foam{i}"] = foam(i)
    s["sheep0"], s["sheep1"] = sheep(0), sheep(1)
    s["rope"], s["rope_cut"] = rope(0), rope(1)
    s["star_off"], s["star_on"] = star(0), star(1)
    s["spark"], s["crown"] = spark(), crown()
    s["note_small"] = tiny_note((32, 128, 128)).im
    s["note_count"] = lit(s["note1"])
    s["note_gold"] = golden(s["note1"])
    s["score_count"] = lit(s["note_gold"])
    s["david_edge"] = edge(s["david"])
    s["jonathan"] = jonathan()
    s["sling_0"], s["sling_1"], s["stone"] = sling(0), sling(1), stone()
    s["sun_0"], s["sun_1"] = sun(0), sun(1)
    s["horn_0"], s["horn_1"] = horn(0), horn(1)
    for i in range(4):
        s[f"jericho{i}"] = jericho(i)
    # Saul's costumes: what is drawn under him and over him ("plain": the king's own robe)
    s["under_plain"], s["over_plain"] = robe(), points()
    s["under_rug"] = rug()
    s["over_bush"] = bush()
    s["under_camel"] = camel()
    s["under_boat"] = boat()
    s["under_cloud"] = cloud()
    s["under_ufo"], s["over_ufo"] = saucer(), helmet()
    s["helmet"] = helmet()
    # each zone's own: art_<zone>.py has sprites() -> {name: picture}
    here = os.path.dirname(os.path.abspath(__file__))
    for f in sorted(glob.glob(os.path.join(here, "art_*.py"))):
        try:
            mod = importlib.import_module(os.path.basename(f)[:-3])
            # (a Pic from there isn't this Pic when this file is run by itself)
            own = {k: v if isinstance(v, Image.Image) else v.im for k, v in mod.sprites().items()}
            ART.update(own)
            s.update(own)
        except Exception as e:      # another zone's art must not stop this one
            print("SKIPPED", os.path.basename(f), repr(e))
    return s


def lit(im, r=3):
    """With a light edge, to be seen on dark ground too."""
    o = Image.new("RGBA", (im.width + 2 * r, im.height + 2 * r), (255, 255, 255, 0))
    a = Image.new("L", o.size)
    shape = im.getchannel("A").point(lambda v: 255 if v > 90 else 0)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + 1:
                a.paste(255, (r + dx, r + dy), shape)
    o.putalpha(a)
    o.alpha_composite(im, (r, r))
    return o


def trim(im):
    """Without its empty border, as far as the middle stays the middle."""
    b = im.getchannel("A").getbbox()
    if not b:
        return im.crop((0, 0, 1, 1))
    w, h = im.size
    x, y = min(b[0], w - b[2]), min(b[1], h - b[3])
    return im.crop((x, y, w - x, h - y))


def pack(sprites, width=2048):
    """Shelves, tallest first, two clear pixels around each picture; the
    same picture under two names is there once."""
    first, same = {}, {}
    for name, im in sprites.items():
        im = trim(im)
        k = (im.size, im.tobytes())
        if k in first:
            same[name] = first[k][0]
        else:
            first[k] = (name, im)
    items = sorted(first.values(), key=lambda kv: (-kv[1].size[1], kv[0]))
    x = y = shelf = 0
    place = {}
    for name, im in items:
        w, h = im.size
        if x + w + 2 > width:
            x, y, shelf = 0, y + shelf, 0
        place[name] = (x + 1, y + 1, w, h)
        x += w + 2
        shelf = max(shelf, h + 2)
    atlas = Image.new("RGBA", (width, y + shelf), (0, 0, 0, 0))
    for name, im in items:
        atlas.paste(im, place[name][:2])
    for name, other in same.items():
        place[name] = place[other]
    return atlas, place


def needed():
    """The pictures that the worlds' files ask for: {name: the worlds that do}."""
    out = {}
    for f in glob.glob(os.path.join(ASSETS, "*.txt")):
        zone = os.path.basename(f)[:-4]
        for line in open(f, encoding="utf-8"):
            w = line.split()
            opts = dict(a.split("=", 1) for a in w if "=" in a)
            names = set()
            if w[:1] == ["decor"]:
                n = int(opts.get("frames", 1))
                names |= {w[1]} if n <= 1 else {w[1] + str(i) for i in range(n)}
                if "shade" in opts:
                    names.add(opts["shade"].split(",")[0])
            elif w[:1] in (["saul:"], ["gaps"], ["wear:"]):
                for a in w[1:]:
                    names |= {a, "under_" + a, "over_" + a}
            if "skin" in opts:
                names |= {opts["skin"], opts["skin"] + "_0", opts["skin"] + "_1"}
            if w[:1] == ["twin"]:
                names.add(opts.get("skin", "jonathan") + "_edge")
            for n in names:
                out.setdefault(n, set()).add(zone)
    return out


# A sheet that unpacks to more than 32 MB makes a browser draw ten times slower and more (measured 25 Dec 2026), and a phone's graphics
# chip may take no picture that is larger than 4096 pixels. So every world has a sheet of its own, beside the one for them all.
LARGEST = 4096
MOST = 24 * 2 ** 20 // 4


def save(extra=None):
    s = everything()
    s.update(extra or {})
    # what a world's art_X.py still has and nothing uses any more only costs memory
    used = needed()
    idle = [n for n in s if n in ART and n not in used and n not in (extra or {})]
    for n in idle:
        del s[n]
    if idle:
        print(f"{len(idle)} pictures are left out, as no world uses them: " + " ".join(sorted(idle)[:60]) + (" ..." if len(idle) > 60 else ""))
    # who copies David has a light edge, as he has
    for n in used:
        if n.endswith("_edge") and n[:-5] in s:
            s[n] = edge(s[n[:-5]])
    sheets = {}
    for n, im in s.items():
        zones = used.get(n, ())
        sheets.setdefault(next(iter(zones)) if n in ART and len(zones) == 1 else "", {})[n] = im
    os.makedirs(ASSETS, exist_ok=True)
    # whole files at once: somebody may be reading them
    tmp = os.path.join(ASSETS, f"tmp{os.getpid()}.")
    lines, sizes = [], []
    for sheet, own in sorted(sheets.items()):
        # (as near to a square as it goes)
        for width in (1024, 2048, LARGEST):
            atlas, place = pack(own, width)
            if atlas.height <= 1.4 * width:
                break
        if atlas.height > LARGEST or atlas.width * atlas.height > MOST:
            print(f"BAD: the sheet '{sheet}' is {atlas.width} x {atlas.height}: too large, see MOST in sprites.py")
        lines += [" ".join([name] + list(map(str, place[name])) + ([sheet] if sheet else [])) for name in place]
        atlas.save(tmp + "png", optimize=True)
        os.replace(tmp + "png", os.path.join(ASSETS, f"atlas{'_' * bool(sheet)}{sheet}.png"))
        sizes.append(f"{sheet or 'for all'} {atlas.width} x {atlas.height}")
    for f in glob.glob(os.path.join(ASSETS, "atlas_*.png")):
        if os.path.basename(f)[6:-4] not in sheets:
            os.remove(f)
    with open(tmp + "txt", "w") as f:
        f.write("".join(l + "\n" for l in sorted(lines)))
    os.replace(tmp + "txt", os.path.join(ASSETS, "atlas.txt"))
    return s, sizes


if __name__ == "__main__":
    s, sizes = save()
    print(len(s), "sprites; sheets: " + ", ".join(sizes))
