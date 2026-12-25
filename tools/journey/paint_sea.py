"""The sea's scenery, place after place, each painted in its own cells: the
pier, the lighthouse on its atoll, the parted sea, the shore of the exodus,
the bank where the cedars land, Jaffa by day, its harbour by night with the
king's galley, the ark on its mountain, Ezion-Geber, the ship of Tarshish and
what follows her, the bread upon the waters, the bank by the lonely isle, the
Red Sea once more, and the great fish at the end of the world.

    python3 paint_sea.py                    paints everything
    python3 paint_sea.py lighthouse,hoof    only these places (to try them out)
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

import art_sea as art
import zone_sea
from art_sea import turned
from paint import C, SEA, SKY, SLICE, Scenery, blur, dilate, fewer, noise, shift, up
from sprites import BLACK, Pic, shade
from worldlib import ASSETS, FLOOR, spline

WAVE = (150, 208, 240)          # as in sprites.water()
DEEP = (50, 130, 197)
NEAR = (88, 172, 212)           # shallow, and
SHOAL = (126, 200, 216)         # shallower: as at the desert's beach
FOAM = (244, 250, 250)
BEACH = (222, 191, 129)
WET = (206, 172, 114)
TRACK = (252, 241, 214)         # the way, as everywhere in the open
GREEN = (122, 184, 92)
BED = (232, 206, 150)           # the bottom of the sea
WOOD = (196, 148, 92)           # the pier, as the desert's end of it
STONE = (240, 233, 217)         # what one walks on in a harbour
RAINBOW = [(228, 48, 48), (244, 140, 36), (250, 222, 60), (76, 184, 80), (84, 190, 240), (52, 92, 214), (140, 70, 190)]
NIGHT_SEA = (36, 60, 116)
DUSK = [(NIGHT_SEA, 0.62), ((62, 70, 134), 0.52), ((118, 92, 150), 0.42), ((202, 128, 146), 0.32), ((244, 176, 130), 0.24)]     # the water's colour, and how much of it falls on other things
SQUARE = ("pier", "mole", "landing", "quay", "jetty", "arise_go", "sleeper", "ape_of_tarshish")      # floors with corners


def down(m, h):
    """The mask and the [h] pixels under it."""
    out = m.copy()
    n = 1
    while n < h:
        k = min(n, h - n)
        out |= shift(out, 0, k)
        n += k
    return out


def above(m, h):
    """The mask and the [h] pixels over it."""
    return down(m[::-1], h)[::-1]


class Sea(Scenery):
    """The canvas, and what is worked out once for all of it."""

    def __init__(self, z):
        super().__init__(z, SEA)
        self.n40 = noise((self.h, self.w), 40, 3) - 0.5
        self.n150 = self.smoke(190, 5)
        floor = (z.g == FLOOR) & (z.kind != "pad")
        self.lanes = up(z.kind == "bed")
        square = np.isin(z.kind, SQUARE)
        round_ = self.soft(floor, 17) + 0.13 * self.n40 > 0.5
        self.way = np.where(dilate(up(square), 14) & ~dilate(up(floor & ~square), 14), self.soft(floor, 5) > 0.5, round_)
        self.way |= self.lanes
        self.way &= up(floor) | ~dilate(self.lanes, 20)     # (beside a lane there is nothing but water)
        self.isles = np.zeros((self.h, self.w), bool)      # what is an island, of all places together

    def smoke(self, scale, seed):
        """Large noise, bent and stirred, so that one can't see the squares it is made of."""
        h, w = self.h // 4, self.w // 4
        yy, xx = np.mgrid[0:h, 0:w]
        n = noise((h + 80, w + 80), scale / 4, seed)
        y = yy + 40 + 14 * np.sin(xx / 17.0 + 1) + 9 * np.sin(yy / 13.0 + xx / 29.0)
        x = xx + 40 + 14 * np.sin(yy / 19.0) + 9 * np.sin(xx / 15.0 - yy / 23.0 + 2)
        im = Image.fromarray(n[y.astype(int), x.astype(int)].astype(np.float32))       # (in floats: in 255 steps its edges would fray)
        return np.asarray(im.resize((w // 6, h // 6), Image.BOX).resize((self.w, self.h), Image.BICUBIC), np.float32)

    def soft(self, m, r):
        """A cell mask blurred to a field 0..1 (its edge at 0.5)."""
        p = np.pad(m, 2, mode="edge")
        return blur(up(p), r)[2 * C:-2 * C, 2 * C:-2 * C]

    def water(self, where, wave=WAVE, deep=DEEP):
        xx = np.arange(self.w)[None, :]
        self.fill(where & (self.n150 - 0.5 * np.clip(1 - xx / C / 5, 0, 1) > 0.60), deep)

    def dusk(self, p, dist, where, edges=(0.5, 1.35, 2.2, 3.0, 3.7), order=(0, 1, 2, 3, 4), rest=5):
        """Between day and night the water has other colours: [dist] tells how far a place (columns and rows of the zone) is
        from where it is night. Paints the water in [where], and returns which of DUSK every pixel has ([rest]: none)."""
        f = dist(p.xx / C + p.cx0, p.yy / C + p.cy0)
        f = f + 0.20 * np.sin(p.xx / 31.0) + 0.10 * np.sin(p.xx / 12.0 + 1) + 0.16 * np.sin(p.yy / 26.0) + 0.06 * np.sin(p.yy / 9.0)
        when = np.full(f.shape, rest)
        for e, i in list(zip(edges, order))[::-1]:
            when[f < e] = i
        when[~where] = 5
        water = where & (np.minimum(np.abs(p.a - np.array(SEA, np.float32)).sum(2), np.minimum(np.abs(p.a - np.array(DEEP, np.float32)).sum(2), np.abs(p.a - np.array(WAVE, np.float32)).sum(2))) < 12)
        for i, (c, k) in enumerate(DUSK):
            m = water & (when == i)
            p.fill(m, c)
            p.fill(m & (p.n150 > 0.56), shade(c, 0.92))
            self.on_waves(p, m, shade(c, 1.35), 0.9, 5 + i)
            p.tint(where & ~water & (when == i), c, k)
        return when

    def on_waves(self, p, where, color, per_cell, seed):
        """Waves in a place of its own colour."""
        o = object.__new__(Sea)
        o.a, o.h, o.w = p.a, p.h, p.w
        o.waves(where, per_cell, seed, color)

    def waves(self, where, per_cell, seed=1, color=WAVE):
        """Pairs of small arcs, as on the water's sprite."""
        rng = np.random.default_rng(seed)
        im = Image.new("L", (19, 9), 0)
        d = ImageDraw.Draw(im)
        d.arc([1, 1, 9, 8], 200, 340, fill=255)
        d.arc([9, 1, 17, 8], 200, 340, fill=255)
        m = np.asarray(im) > 0
        for r in range(self.h // 16):
            x = (r % 3) * 17 + int(rng.integers(0, 12))
            while x < self.w - 20:
                y = r * 16 + int(rng.integers(0, 5))
                if rng.random() < per_cell / 3 and y < self.h - 9 and where[y:y + 9:8, x:x + 19:9].all():
                    self.a[y:y + 9, x:x + 19][m] = color
                x += 48 + int(rng.integers(-5, 6))


class Place:
    """A piece of the world, painted in cells of its own: (0, 0) is the upper
    left corner of its first cell, and what it is told to draw may lie outside
    of it as far as [margin]. Pictures are put at the middle of a cell (as the
    zone's things are), shapes at its edges."""

    def __init__(self, s, x, y, w=33, h=15, margin=(0, 0, 0, 0)):
        l, t, r, b = margin
        self.s, self.x, self.y = s, x, y
        self.cx0, self.cy0 = max(0, x - l), max(0, y - t)
        self.cx1, self.cy1 = min(s.z.w, x + w + r), min(s.z.h, y + h + b)
        self.win = np.s_[self.cy0 * C:self.cy1 * C, self.cx0 * C:self.cx1 * C]
        self.a = s.a[self.win]
        self.h, self.w = self.a.shape[:2]
        self.dx, self.dy = x - self.cx0, y - self.cy0
        self.n40, self.n150 = s.n40[self.win], s.n150[self.win]
        self.way, self.lanes = s.way[self.win], s.lanes[self.win]
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w].astype(np.int32)
        self.rng = np.random.default_rng(x * 41 + y)

    @property
    def isle(self):
        return self.s.isles[self.win]

    def island(self, m):
        """Land in the sea: it gets its beach together with that of the places beside it."""
        self.s.isles[self.win] |= m & ~self.lanes

    # ------------------------------------------------------------------ where

    def px(self, x, y):
        return (x + self.dx) * C, (y + self.dy) * C

    def kinds(self, *names):
        """The floor's cells of these kinds, as pixels."""
        c = np.s_[self.cy0:self.cy1, self.cx0:self.cx1]
        return up(np.isin(self.s.z.kind[c], names) & (self.s.z.g[c] == FLOOR))

    def ways(self, *names):
        """The floor of these kinds, with its smooth edge."""
        mine = self.kinds(*names)
        return self.way & dilate(mine, 16) & ~(up((self.s.z.g[self.cy0:self.cy1, self.cx0:self.cx1] == FLOOR)) & ~mine)

    def none(self):
        return np.zeros((self.h, self.w), bool)

    def poly(self, pts):
        im = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(im).polygon([self.px(*p) for p in pts], fill=255)
        return np.asarray(im) > 0

    def blob(self, *pts, step=0.3):
        """What lies within a smooth line around these points."""
        c = spline([*pts[-2:], *pts, *pts[:3]], step)
        a, b = np.array(pts[0], float), np.array(pts[1], float)
        at = np.nonzero(np.hypot(*(c - a).T) < 1e-6)[0]
        return self.poly([tuple(q) for q in c[at[0]:at[-1] + 1]] if len(at) > 1 else [tuple(q) for q in c])

    def rect(self, x0, y0, x1, y1, r=0):
        """Edges, not cells; [r]: rounded corners, in pixels."""
        im = Image.new("L", (self.w, self.h), 0)
        a, b = self.px(x0, y0), self.px(x1, y1)
        ImageDraw.Draw(im).rounded_rectangle([a[0], a[1], b[0] - 1, b[1] - 1], r, fill=255)
        return np.asarray(im) > 0

    def disc(self, x, y, rx, ry=None):
        (a, b), ry = self.px(x, y), ry or rx
        return ((self.xx - a) / (rx * C)) ** 2 + ((self.yy - b) / (ry * C)) ** 2 <= 1

    # ------------------------------------------------------------------ paint

    def fill(self, m, color):
        color = np.asarray(color, np.float32)
        self.a[m] = color[m] if color.ndim == 3 else color

    def tint(self, m, color, k):
        self.a[m] = self.a[m] * (1 - k) + np.asarray(color, np.float32) * k

    def dark(self, m, k=0.25):
        self.a[m] *= 1 - k

    def ring(self, m, width, color=(0, 0, 0), but=None):
        q = dilate(m, width) & ~m
        if but is not None:
            q &= ~but
        self.a[q] = color

    def bank(self, m, width=3):
        """The dark line around a piece of the way, but not where the way goes on."""
        self.a[dilate(m, width) & ~self.way] = 0

    def inside(self, m, d):
        """The mask without its outermost [d] pixels."""
        return ~dilate(~m, d)

    def put(self, im, x, y, shadow=None):
        """A picture, its middle on the middle of cell (x, y)."""
        if shadow:
            self.shade(x, y, *shadow)
        self.s.paste(im, (self.x + x + 0.5) * C, (self.y + y + 0.5) * C)

    def shade(self, x, y, rx, ry, k=0.24):
        self.dark(self.disc(x + 0.5, y + 0.5, rx, ry), k)

    def canvas(self):
        """An empty picture as large as the place, to draw on; [lay] puts it down."""
        return Pic(self.w, self.h)

    def lay(self, p):
        im = np.asarray(p.im if isinstance(p, Pic) else p, np.float32)
        k = im[..., 3:4] / 255
        self.a[:] = self.a * (1 - k) + im[..., :3] * k

    def line(self, pts, color, width, edge=None):
        """A line through points (cells); [edge]: the width of a black one under it."""
        p = self.canvas()
        q = [self.px(*v) for v in pts]
        if edge:
            p.d.line(q, fill=BLACK, width=edge, joint="curve")
        p.d.line(q, fill=color, width=width, joint="curve")
        self.lay(p)

    def spots(self, m, n, seed=0):
        """[n] places at random on a mask, in pixels of the window."""
        ys, xs = np.nonzero(m[::4, ::4])
        if len(ys) == 0:
            return []
        rng = np.random.default_rng(seed + 11)
        return [(int(xs[i]) * 4, int(ys[i]) * 4) for i in rng.integers(0, len(ys), n)]

    def smudge(self, im, x, y):
        """A picture with its middle on a pixel of the window."""
        self.s.paste(im, x + self.cx0 * C, y + self.cy0 * C)


# ------------------------------------------------------------------- grounds

def beach(p, isle, but=None):
    """An island: shoals around it, foam, wet sand and dry. [but]: no beach there."""
    q = isle if but is None else isle & ~but
    for k, c in ((58, NEAR), (30, SHOAL)):
        p.fill(dilate(q, k // 2) & ((blur(dilate(q, k), 14) + 0.5 * p.n40) > 0.5), c)
    p.ring(q, 5, FOAM)
    p.fill(q, WET)
    p.fill(p.inside(q, 8), BEACH)
    m = p.inside(q, 14)
    for x, y in p.spots(m & ~dilate(p.way, 6), int(q.sum() / C / C * 0.5), 3):
        p.a[y:y + 2, x:x + 6] = (204, 172, 112)


def greenery(p, isle, more=0.0, gap=15):
    """Grass on an island, away from the way and the water."""
    m = ~dilate(~isle, 22) & ~dilate(p.way, gap)
    m = (blur(m, 11) + 0.5 * p.n40) > 0.52 - more
    m &= ~dilate(p.way, 9)
    p.ring(m, 2, (150, 150, 84))
    p.fill(m, GREEN)
    p.tint(m & ~shift(m, 0, 7) & ~shift(m, 5, 5), (146, 204, 110), 1)
    for x, y in p.spots(m, int(m.sum() / C / C * 5), 5):
        if y > 12 and 8 < x < p.w - 8 and m[y - 8, x - 5] and m[y - 8, x + 5]:
            for dx, h in ((-3, 4), (0, 7), (3, 5)):
                p.a[y - h:y, x + dx:x + dx + 1] = (84, 150, 66)
    return m


def track(p, m, but=None):
    """A way of sand."""
    p.bank(m)
    p.fill(m, TRACK)
    p.tint(m & (p.n150 > 0.57), (247, 234, 204), 1)
    p.tint(m & dilate(~p.way, 7), (230, 210, 170), 1)
    f = blur(p.lanes, 9) + 0.22 * p.n40                      # wet where the sea begins
    if p.lanes.any():
        near = dilate(p.lanes, 24)
        p.fill(m & near & (f > 0.08), (236, 214, 172))
        p.fill(m & near & (f > 0.20), (214, 184, 130))
        lane = dilate(p.lanes, 8)
        p.fill(m & lane & (blur(p.lanes, 5) + 0.30 * p.n40 > 0.16), (236, 226, 200))
        p.fill(m & lane & (blur(p.lanes, 5) + 0.30 * p.n40 > 0.27), FOAM)
    for x, y in p.spots(p.inside(m, 14) & ~dilate(p.lanes, 30), int(m.sum() / C / C * 0.35), 7):
        if p.rng.random() < 0.8:
            p.a[y:y + 2, x:x + int(p.rng.integers(4, 9))] = (232, 214, 172)
            p.a[y + 2:y + 4, x + 2:x + 5] = (232, 214, 172)
        else:
            q = Pic(17, 17)
            q.d.pieslice([1, 3, 15, 17], 205, 335, fill=[(250, 214, 200), (246, 222, 150)][int(p.rng.integers(0, 2))], outline=(200, 160, 120))
            p.smudge(q, x, y)


def slabs(p, m, color=STONE, joint=(212, 202, 182), w=96, h=48, x0=0, y0=0, seed=3, spread=0.035):
    """A floor of large flat stones."""
    r = (p.yy - y0) // h
    u = p.xx - x0 + (r % 2) * (w // 2)
    k = np.random.default_rng(seed).random((p.h // h + 3, p.w // w + 4))[r % (p.h // h + 3), (u // w) % (p.w // w + 4)]
    c = np.array(color, np.float32) * (1 - spread / 2 + spread * k)[..., None]
    c[((p.yy - y0) % h < 2) | (u % w < 2)] = joint
    p.fill(m, c)


def boards(p, m, color, line, step=24, lie=False, seed=5, spread=0.16, at=0):
    """Planks across the way, or ([lie]) along it."""
    t = (p.yy if lie else p.xx) + at
    k = np.random.default_rng(seed).random(t.max() // step + 2)[t // step]
    c = np.array(color, np.float32) * (1 - spread / 2 + spread * k)[..., None]
    c[t % step == 0] = line
    p.fill(m, c)


def nails(p, m, step=24, lie=False, inset=17, but=False):
    """Two rows of them along a jetty's edges (none in [but]), and the beams they hold."""
    e = p.inside(m, 5) & ~p.inside(m, 12)
    p.tint(e, (150, 104, 62), 0.7)
    n = p.inside(m, inset) & ~p.inside(m, inset + 2) & ~but
    t = (p.yy if lie else p.xx) % step
    p.fill(n & (t >= 10) & (t < 12), (90, 60, 40))


def wall(p, m, h, top, front, joint=None, foam=True, but=None):
    """Something built that stands in the water: the mask is its top, and [h] pixels of its front are seen below."""
    whole = down(m, h + 1)
    side = whole & ~m
    if but is not None:
        side &= ~but
    if foam:
        p.fill(down(whole, 12) & dilate(whole, 6) & ~whole & (True if but is None else ~but), NEAR)
        p.fill(shift(whole, 0, 4) & ~whole & (True if but is None else ~but), (214, 238, 250))
    p.ring(whole, 2, but=but)
    p.fill(side, front)
    if joint is not None:
        p.fill(side & ((p.xx + (p.yy // 12 % 2) * 17) % 34 < 2), joint)
        p.fill(side & ~shift(whole, 0, -4), shade(front, 0.8))
    p.fill(m, top)
    p.fill(side & shift(m, 0, 1) & ~m, BLACK[:3])


def cliff(p, m, h=22, top=(172, 162, 150), front=(118, 106, 102), seed=1, foam=False):
    """Rock: its top seen from above, and [h] pixels of its front wherever it ends towards the bottom. All of it lies in the mask."""
    lit, dim = shade(top, 1.28), shade(top, 0.90)
    if foam:
        p.fill(dilate(m, 15) & ~m & ~p.way, NEAR)
        p.fill(dilate(m, 8) & ~m & ~p.way, FOAM)
    p.a[dilate(m, 3) & ~m & ~p.way] = 0
    side = m & above(~m, h)
    p.fill(m, top)
    big = noise((p.h, p.w), 74, 20 + seed)
    p.fill(m & (big > 0.60), lit)
    p.fill(m & (big < 0.40), dim)
    p.fill(m & ~shift(m, 5, 7) & ~side, shade(top, 1.45))
    p.fill(side, front)
    streak = (noise((1, p.w), 13, 30 + seed)[0] > 0.60)[None, :]
    p.fill(side & streak, shade(front, 0.80))
    streak = (noise((1, p.w), 11, 60 + seed)[0] > 0.66)[None, :]
    p.fill(side & streak, shade(front, 1.18))
    p.a[side & dilate(m & ~side, 2)] = 0
    rng = np.random.default_rng(seed)
    for x, y in p.spots(p.inside(m & ~side, 14), int(m.sum() / C / C * 0.55), seed):       # cracks
        q = Pic(34, 26)
        a = [(3, 4), (int(rng.integers(8, 14)), int(rng.integers(6, 14))), (int(rng.integers(17, 24)), int(rng.integers(8, 18))), (30, int(rng.integers(12, 24)))]
        q.line(a, shade(top, 0.62), 1).line([(x0, y0 + 1) for x0, y0 in a], shade(top, 1.4), 1)
        p.smudge(q, x, y)


# ----------------------------------------------------- the ways under the sea

def sea_bed(p, m, rng):
    """The bottom of a parted way (a pixel mask of whole cells): walls of
    water around it, all inside its cells, so that the closed sea covers them."""
    bad = ~p.way
    p.fill(dilate(m, 7) & bad & (np.abs(p.a - SEA).sum(2) < 60), NEAR)
    # the walls: a high one above, where one sees its front, narrower ones else
    inner = ~(down(bad, 24) | dilate(bad, 9))
    inner = (blur(inner, 6) > 0.5) & m
    p.fill(m, (44, 112, 180))
    p.fill(m & down(bad, 15), (70, 150, 212))
    p.fill(m & dilate(bad, 6), (70, 150, 212))
    xs = np.arange(p.w)
    streak = (noise((1, p.w), 9, 5)[0] > 0.56)[None, :] | (xs % 37 < 3)[None, :]
    p.fill(m & streak & down(bad, 24) & ~down(bad, 7), (92, 170, 224))
    p.fill(m & (down(bad, 6) | dilate(bad, 3)), (176, 224, 240))
    p.fill(m & dilate(inner, 3) & ~inner, BLACK[:3])
    p.fill(inner, BED)
    big = noise((p.h, p.w), 90, 8)
    p.tint(inner & (big > 0.58), (240, 218, 168), 1)
    p.tint(inner & (big < 0.36), (222, 194, 136), 1)
    p.fill(inner & down(~inner, 9) & ~dilate(~inner, 2), (206, 178, 124))
    # ripples in the sand
    for x, y in p.spots(p.inside(inner, 12), int(m.sum() / C / C * 0.8), 4):
        q = int(rng.integers(10, 17))
        im = Pic(2 * q + 2, 12)
        im.d.arc([0, 2, 2 * q, 16], 215, 325, fill=(208, 178, 122), width=2)
        p.smudge(im, x, y)
    return inner


def borders(z, cells):
    """The outline of some path cells against what is not path: lists of
    corner points, clockwise around the cells."""
    floor = (z.g == FLOOR) & (z.kind != "pad")
    nxt = {}
    for cy, cx in np.argwhere(cells):
        for a, b, dx, dy in (((0, 0), (1, 0), 0, -1), ((1, 0), (1, 1), 1, 0), ((1, 1), (0, 1), 0, 1), ((0, 1), (0, 0), -1, 0)):
            if not floor[cy + dy, cx + dx]:
                nxt[(cx + a[0], cy + a[1])] = (cx + b[0], cy + b[1])
    ends = set(nxt.values())
    out = []
    while nxt:
        q = next((q for q in nxt if q not in ends), next(iter(nxt)))
        line = [q]
        while q in nxt:
            q = nxt.pop(q)
            line.append(q)
        out.append(line)
    return out


def floats(p, cells, color, step=15, r=5, d=11):
    """A rope with floats along the straight edges of a way under water."""
    for line in borders(p.s.z, cells):
        # straight runs only
        runs, a = [], line[0]
        for q, r2 in zip(line[1:], line[2:] + [None]):
            if r2 is None or (q[0] - a[0]) * (r2[1] - q[1]) != (q[1] - a[1]) * (r2[0] - q[0]):
                runs.append((a, q))
                a = q
        for (ax, ay), (bx, by) in runs:
            l = (abs(bx - ax) + abs(by - ay)) * C
            ux, uy = np.sign(bx - ax), np.sign(by - ay)
            nx, ny = uy, -ux
            x0, y0 = (ax - p.cx0) * C + nx * d, (ay - p.cy0) * C + ny * d
            q = p.canvas()
            q.d.line([(x0, y0), (x0 + ux * l, y0 + uy * l)], fill=(250, 246, 232), width=2)
            n = int(l // step)
            for i in range(n + 1):
                t = l * i / n
                c = color if i % 2 == 0 else (250, 248, 240)
                x, y = x0 + ux * t, y0 + uy * t
                q.disc(x, y, r, c)
                q.d.point([(x - 2, y - 3), (x - 1, y - 3), (x - 2, y - 2)], fill=shade(c, 1.6))
            p.lay(q)


# =================================================================== the places

class Start:
    """The pier, on from the desert's beach, to the atoll."""
    window = 0, 14, 10, 14

    def ground(self, p):
        self.deck = p.ways("pier")
        m = self.deck
        q = p.rect(2.8, 6, 5, 7.55) | p.rect(6.15, 1.2, 7.85, 3.1)        # two landings beside it
        self.side = q & ~dilate(m, 1)
        p.dark(shift(down(m | q, 16), 5, 6) & ~(m | q), 0.22)

    def floor(self, p):
        m = self.deck
        p.bank(m)
        across = p.rect(-1, 0, 5, 9) | p.rect(4.9, 3, 8.1, 6)
        boards(p, m & across, WOOD, (120, 82, 50))
        boards(p, m & ~across, WOOD, (120, 82, 50), lie=True)
        nails(p, m, but=p.rect(7, 9, 10, 11))
        p.fill(m & p.rect(4.96, 5.9, 8.1, 6.0), (120, 82, 50))
        p.ring(self.side, 2)
        boards(p, self.side, (164, 118, 72), (120, 82, 50), step=14)

    def props(self, p):
        for x, y in ((0.9, 2.9), (2.7, 2.9), (4.6, 2.9), (7.98, 2.9), (1.9, 6.15), (4.95, 9.0), (4.95, 11.6), (8.0, 8.0)):
            p.put(art.post(), x - 0.5, y - 0.5)
        p.put(art.barrel(16), 3.75, 5.9)
        p.put(art.barrel(16, top=(70, 150, 200)), 3.95, 6.65)
        p.put(art.fishes_in(), 3.95, 6.65)
        p.put(art.catch(), 6.6, 1.64)


class Lighthouse:
    """The lighthouse has two sides."""
    window = 9, 14, 33, 15
    margin = (3, 2, 7, 3)

    def land(self, p):
        self.isle = p.blob((1.2, 6.62), (6, 6.56), (10, 6.72), (14, 6.6), (17.5, 6.72), (23, 6.52), (25.7, 7.0), (26.6, 8.6), (26.5, 10.6), (25.9, 12.2), (23.5, 13.2), (18, 13.55),
     (12, 13.25), (6, 13.6), (2, 13.3), (0.2, 12.9), (-0.7, 12.5), (-0.75, 11.2), (-0.6, 9.7), (0.6, 9.1), (0.95, 7.6))
        p.island(self.isle)

    def ground(self, p):
        greenery(p, self.isle, 0.06, gap=10)
        # the mole, its two ends and the lighthouse's foot
        cells = p.ways("mole", "landing") & ~p.rect(1, 6.3, 40, 20)
        lane = p.rect(33.92, 6, 38.1, 20)                       # (where the sea parts, there is no wall)
        self.stone = cells
        self.planks(p, cells)
        top = (dilate(cells, 11) | p.disc(13.5, 4.52, 1.52)) & ~p.rect(-4, 6.24, 33, 20)
        top = (blur(top, 5) > 0.5) & ~lane & ~p.rect(33.5, 6.24, 40, 20)
        self.top = top
        wall(p, top, 15, (196, 186, 168), (150, 140, 124), (118, 108, 94), but=lane)

    def planks(self, p, cells):
        """The keeper's platform: old boards on piles beside the mole, darker than the quay and with water to be seen between them, so that
        nobody takes it for a piece of the way."""
        for x in (7.75, 9.2, 10.65):                            # its piles
            q = p.rect(x - 0.13, 1.7, x + 0.13, 2.3)
            p.ring(q, 2)
            p.fill(q, (104, 72, 48))
        deck = p.rect(7.45, 1.95, 10.95, 3.72)
        p.dark(shift(deck, 5, 12) & ~deck & ~dilate(cells, 11), 0.25)
        p.ring(deck, 3)
        p.fill(deck, (40, 84, 128))                             # (what one sees through the gaps)
        for i, (a, b) in enumerate(((0, 0), (0, 0.10), (0.06, 0), (0, 0))):
            y = 1.95 + 0.4425 * i
            q = p.rect(7.45 + a, y + 0.03, 10.95 - b, y + 0.4125)
            c = shade((160, 112, 68), (1.0, 0.93, 1.05, 0.96)[i])
            p.ring(q, 1, BLACK[:3], but=~deck)
            p.fill(q, c)
            p.fill(q & ~shift(q, 0, 3), shade(c, 1.28))
            for x in (7.75, 9.2, 10.65):                        # nails
                p.fill(p.disc(x, y + 0.22, 0.045), (70, 48, 34))

    def floor(self, p):
        m = p.ways("which_way_in")
        whole = p.way.copy()
        block = p.rect(11.7, 8.7, 15.3, 11.3)                # (under the skull there is sand, too)
        p.way |= block
        track(p, m | block)
        p.way[:] = whole
        s = self.stone & p.ways("mole")
        slabs(p, self.top & ~self.stone, (206, 197, 179), (176, 166, 147), 34, 24, seed=9)
        p.bank(s)
        slabs(p, s, STONE, (214, 205, 186), 64, 48)
        p.tint(s & ~shift(s, 0, 6), (222, 213, 194), 1)
        # round the lighthouse's foot
        foot = p.disc(13.5, 4.52, 1.30) & ~s
        for a in range(0, 360, 30):
            x, y = 13.5 + 1.52 * math.cos(math.radians(a)), 4.52 + 1.52 * math.sin(math.radians(a))
            p.fill(p.disc(13.5, 4.52, 1.5) & ~s & (np.abs((p.xx - p.px(13.5, 0)[0]) * math.sin(math.radians(a)) - (p.yy - p.px(0, 4.52)[1]) * math.cos(math.radians(a))) < 1), (176, 166, 147))

    def props(self, p):
        p.put(art.tower_light(), 13, 2.32)
        # the whale's jaw on the beach, and the portal in it
        p.put(art.jawbones(), 13, 10.1)
        # the keeper's terrace
        p.put(art.sign(("NOTHING", "HERE"), 134, 46), 4.2, 6.28)
        p.put(art.bucket(), 25.35, 8.3)
        p.put(art.boulder(40, 34, 8), 25.4, 10.9)
        for x, y, i in ((3.0, 12.72, 4), (15.4, 12.75, 11), (22.3, 12.7, 15)):
            p.put(art.shrub(i, 16), x - 0.5, y - 0.5)


class FirstSea:
    """Moses, and the first way through the sea."""
    window = 42, 14, 6, 17
    margin = (1, 0, 8, 2)

    def land(self, p):
        self.rock = p.blob((5.0, 1.9), (6.8, 1.3), (8.6, 1.9), (9.3, 3.4), (8.9, 5.2), (7.2, 5.9), (5.4, 5.7), (4.6, 4.2))
        p.island(self.rock)

    def ground(self, p):
        greenery(p, self.rock, 0.1)

    def floor(self, p):
        s = p.ways("landing")
        p.bank(s)
        slabs(p, s, STONE, (214, 205, 186), 64, 48)
        m = p.kinds("bed") & p.rect(0, 4, 6, 14)
        sea_bed(p, m, np.random.default_rng(3))
        floats(p, (p.s.z.kind == "bed") & (p.s.z.xx < 50), (32, 158, 158))
        # what lies on the bottom
        whole = p.a.copy()
        for im, x, y in ((art.wheel(), 1.8, 7.3), (art.starfish(), 3.6, 6.9), (art.pharaoh(), 3.0, 9.0), (art.shell(), 1.6, 9.4), (art.starfish(12, (236, 96, 110), 0.9), 1.65, 11.6),
                         (turned(art.wheel(18), 20), 3.7, 11.2), (art.crab(), 3.3, 11.9)):
            p.put(im, x, y)
        p.a[~m] = whole[~m]

    def props(self, p):
        p.put(art.tablets(), 7.9, 4.3)
        p.put(art.sandals(), 5.55, 4.0)
        p.put(art.pier_head(), 0.28, 5.84)
        p.put(art.pier_head(), 4.86, 5.84)


class Hoof:
    """Not a hoof shall be left behind: the shore of the exodus, and the other one."""
    window = 48, 21, 33, 15
    margin = (6, 1, 7, 0)

    def land(self, p):
        self.left = p.blob((-5.55, 6.4), (-5.7, 7.8), (-5.3, 9.5), (-3.2, 10.0), (-1.4, 10.6), (-1.5, 12.5), (-1.2, 16), (4, 17), (12.0, 17), (12.1, 14.5), (11.95, 11.5), (12.05, 9.1),
                           (12.05, 5.9), (11.9, 3.2), (12.1, 1.4), (10.8, 0.62), (8, 0.5), (4, 0.72), (1.8, 0.6), (0.7, 1.3), (0.35, 2.7), (0.4, 4.1), (-0.4, 5.1), (-1.6, 5.8), (-4, 6.2))
        self.right = p.blob((20.95, 17), (20.85, 12), (20.98, 9.1), (20.98, 5.9), (20.85, 3.2), (21.2, 1.3), (23, 0.58), (27, 0.72), (30, 0.5), (32.4, 0.7), (38.5, 1), (38.6, 6), (38.5, 17), (30, 17.5))
        p.island(self.left)
        p.island(self.right)

    def ground(self, p):
        greenery(p, self.left & p.rect(-2, 0, 12, 1.6), 0.0)
        greenery(p, self.right, 0.02)
        for x, y in ((1.0, 13.6), (5.8, 12.75), (7.2, 14.4), (11.2, 13.9)):      # dunes
            q = Pic(66, 22)
            q.d.arc([2, 3, 62, 40], 205, 335, fill=(200, 166, 108), width=3)
            p.put(q, x, y)

    def floor(self, p):
        m = p.ways("not_a_hoof", "shore")
        whole = p.way.copy()
        for x, y in ((8, 8), (23, 7)):
            p.way |= p.rect(x - 0.1, y - 0.1, x + 1.1, y + 1.1)
            m |= p.rect(x - 0.1, y - 0.1, x + 1.1, y + 1.1)
        track(p, m)
        p.way[:] = whole
        # the sheep's meadow
        g = (p.disc(8.6, 3.75, 2.25, 1.6) & m) & (blur(p.disc(8.6, 3.75, 2.0, 1.35), 12) + 0.5 * p.n40 > 0.42)
        p.ring(g, 2, (206, 214, 160), but=~m)
        p.fill(g, (222, 232, 178))
        for x, y in p.spots(p.inside(g, 9), 26, 2):
            for dx, h in ((-3, 4), (0, 7), (3, 5)):
                p.a[y - h:y, x + dx:x + dx + 1] = (150, 186, 108)
        for x, y in p.spots(p.inside(g, 12), 7, 5):
            c = [(255, 255, 255), (250, 214, 60), (240, 130, 150)][(x + y) % 3]
            p.a[y - 3:y + 4, x - 1:x + 2] = c
            p.a[y - 1:y + 2, x - 3:x + 4] = c
            p.a[y - 1:y + 2, x - 1:x + 2] = (240, 170, 40)
        # little hoofs have been here before
        for i in range(9):
            for dx, dy in ((0, 0), (12, 11)):
                x, y = p.px(4.3 + 0.86 * i + dx / C, 7.38 + dy / C + 0.05 * math.sin(i * 2.1))
                q = Pic(12, 10)
                q.d.pieslice([0, 0, 8, 7], 20, 340, fill=(226, 204, 160))
                p.smudge(q, x, y)
        # the sea, and the way through it
        m = p.kinds("bed") & p.rect(6, 0, 30, 15)
        rng = np.random.default_rng(6)
        inner = sea_bed(p, m, rng)
        floats(p, (p.s.z.kind == "bed") & (p.s.z.xx > 53) & (p.s.z.xx < 78), (60, 120, 226))
        whole = p.a.copy()
        for im, x, y in ((art.starfish(), 12.9, 6.55), (art.wheel(18), 14.7, 7.85), (art.shell(), 16.6, 6.5), (art.fishbone(), 18.2, 7.95), (art.starfish(12, (236, 96, 110), 0.9), 19.9, 6.7), (art.shell((246, 222, 150)), 13.2, 7.95)):
            p.put(im, x, y)
        for i, x in enumerate((13.6, 16.1, 18.9)):
            im = art.coral([(240, 110, 120), (250, 170, 80), (190, 120, 210)][i], i + 1, 26 + i % 3 * 4)
            q = p.px(x, 6)
            p.smudge(im, q[0], q[1] + 38 - im.im.size[1] / 2)
        p.a[~m] = whole[~m]

    def props(self, p):
        for x, y, i in ((8, 8, 3), (23, 7, 9)):
            p.put(art.boulder(50, 46, i), x, y)
        # Egypt has parked here
        p.put(art.chariot(), 4.55, 13.15)
        p.put(art.chariot(False), 9.85, 13.35)
        p.put(art.sign(("NO", "PARKING"), 128, 46), 1.05, 13.0)
        p.put(art.sand_pyramid(), 0.52, 9.05)
        # the camp of the other side
        p.put(art.tent((214, 120, 86)), 27.6, 13.4)
        p.put(art.tent((120, 160, 206)), 30.6, 13.0)
        p.put(art.luggage(0), 24.7, 13.3)


class SandWay:
    """Up a bank of sand to Jaffa, where the cedars come in that Hiram sends."""
    window = 66, 13, 20, 15
    margin = (0, 0, 2, 0)

    def land(self, p):
        p.way &= ~((p.xx > p.px(19.89, 0)[0] + 1.4 * np.sin(p.yy / 23.0)) & p.rect(19, 2, 21, 12.95))       # (its line is not to be seen at the edge of the next picture)
        p.island(p.blob((14.6, 9.6), (15.1, 8.0), (15.0, 6.4), (15.9, 5.0), (16.2, 3.4), (16.1, 1.6), (18, 1.4), (20.3, 1.4), (20.62, 4), (20.5, 8), (20.6, 12), (20.3, 15), (15, 13)))

    def ground(self, p):
        pass

    def floor(self, p):
        track(p, p.ways("sand"))

    def props(self, p):
        p.put(art.logs(), 3.1, 5.5)
        p.put(art.logs(), 11.6, 5.4)
        p.put(art.sign(("CEDARS",), 112, 30), 7.6, 4.0)
        p.put(art.boulder(44, 36, 5), 15.2, 7.6)


class Jaffa:
    """Arise, go to Nineveh: the harbour of Jaffa, and a ship that goes the other way."""
    window = 71, 0, 33, 15
    margin = (1, 0, 1, 2)

    def ground(self, p):
        quay = (p.rect(4.85, 2.72, 33.45, 6) | p.rect(-1.2, 4.95, 33.45, 15.2)) & ~p.rect(-2, 2, 2.95, 5.0)
        wall(p, quay, 16, (214, 194, 156), (172, 148, 112), (140, 118, 88), but=dilate(p.way, 3) & p.rect(0, 14.9, 33, 17))
        slabs(p, quay, (216, 197, 160), (198, 178, 140), 40, 24, seed=8, spread=0.05)
        # the ship for Tarshish, its stern to the quay
        deck = p.blob((4.62, 2.5), (4.8, 3.0), (4.62, 3.7), (3.4, 4.02), (1, 4.1), (-3, 4.1), (-3, 1.3), (1, 1.3), (3.4, 1.62))
        side = down(deck, 38) & ~deck
        p.fill(shift(deck | side, 0, 6) & ~(deck | side), (44, 118, 184))
        p.ring(deck | side, 2)
        p.fill(side, (112, 62, 44))
        p.fill(side & down(deck, 5), (214, 160, 70))
        p.fill(side & ~shift(deck | side, 0, -5), (84, 44, 34))
        p.fill(deck, (150, 98, 60))
        inner = p.inside(deck, 9)
        p.ring(inner, 1)
        boards(p, inner, (224, 180, 122), (178, 132, 84), step=22)
        q = p.canvas()
        x, y = p.px(0.62, 4.28)
        art.write(q, x, y, "TARSHISH", 16, (250, 214, 90), 3)
        p.lay(q)

    def floor(self, p):
        m = p.ways("arise_go")
        jetty = m & p.rect(0, 2, 33, 4.5)
        p.bank(m)
        boards(p, jetty, (238, 212, 168), (200, 166, 118), spread=0.08)
        for x0, x1 in ((26.55, 28.1),):                         # where the plate is: one has to stay there
            q = jetty & p.rect(x0, 2, x1, 5)
            p.fill(q & ((p.xx + p.yy) // 12 % 2 == 0), (112, 190, 130))
            p.fill(q & ((p.xx + p.yy) // 12 % 2 == 1), (250, 248, 236))
        m = m & ~jetty
        slabs(p, m, STONE, (220, 210, 190), 96, 48)
        # a mosaic, that every child here knows: the great fish
        q = p.canvas()
        c = (224, 213, 190)
        a = lambda pts: [p.px(*v) for v in pts]
        q.d.line(a(spline([(9.6, 8.6), (10.6, 7.0), (13.4, 6.3), (16.6, 6.7), (19.4, 7.9), (21.6, 8.2), (23.2, 7.0), (23.0, 8.6), (23.4, 10.0), (21.6, 9.1), (18.6, 9.9), (14.6, 10.5), (11.2, 10.1), (9.6, 8.6)], 0.2)), fill=c, width=8, joint="curve")
        q.d.line(a(spline([(9.8, 8.8), (11.4, 9.0), (12.8, 8.5)], 0.2)), fill=c, width=5)
        q.d.ellipse([*p.px(11.7, 7.3), *p.px(12.05, 7.65)], fill=c)
        q.d.line(a(spline([(13.4, 6.2), (13.2, 5.6), (12.6, 5.35)], 0.2)), fill=c, width=5)
        q.d.line(a(spline([(13.4, 6.2), (13.6, 5.6), (14.2, 5.35)], 0.2)), fill=c, width=5)
        im = np.asarray(q.im)[..., 3] > 0
        p.fill(im & p.inside(m, 6) & ((p.xx // 6 + p.yy // 6) % 7 > 0), c)

    def props(self, p):
        # the wall between the square and the jetty
        w = p.rect(4.9, 4.2, 30.05, 4.8)
        p.ring(w, 2)
        slabs(p, w, (226, 208, 170), (190, 168, 128), 48, 40, y0=8)
        p.fill(w & ~shift(w, 0, -9), (178, 154, 116))
        for i in range(25):
            x, y = p.px(5.3 + i, 4.05)
            m = (p.xx >= x) & (p.xx < x + 22) & (p.yy >= y) & (p.yy < y + 22)
            p.ring(m, 1)
            p.fill(m, (238, 222, 188))
            p.fill(m & (p.yy >= y + 15), (196, 172, 132))
        for x in (6.1, 11.4, 17.2, 22.7):
            p.put(art.bollard(), x - 0.5, 2.12)
        p.put(art.crate(34, 30), -0.1, 1.9)
        p.put(art.barrel(14), 0.75, 1.95)
        p.put(art.coil(13), 0.35, 2.75)
        p.put(art.signpost([("NINEVEH", True, 14, (250, 214, 120))]), 29.0, 2.7)
        # the town
        p.put(art.booth(), 0.86, 6.75)
        for x, c, h in ((0.5, (206, 122, 76), 44), (1.25, (190, 150, 96), 38), (2.1, (150, 116, 90), 44)):
            p.put(art.amphora(c, h), x - 0.3, 9.6)
        p.put(art.barrel(17), 0.55, 11.0)
        p.put(art.crate(40, 36), 1.6, 11.05)
        p.put(art.orange_tree(38, 2), 31.0, 6.1)
        p.put(art.oranges(), 31.1, 8.0)
        p.put(art.amphora((206, 122, 76), 44), 30.6, 9.8)
        p.put(art.amphora((120, 150, 170), 40), 31.5, 9.95)
        p.put(art.house(146, 122, dome=(94, 160, 170), seed=2), 0.95, 13.15)
        p.put(art.house(150, 126, wall=(244, 226, 190), seed=3, laundry=True, door=(170, 70, 60)), 4.4, 13.1)
        p.put(art.orange_tree(30, 5), 6.95, 12.95)
        p.put(art.house(144, 118, wall=(230, 200, 156), seed=5, dome=(222, 128, 92), door=(80, 130, 90)), 9.55, 13.2)
        p.put(art.house(110, 116, seed=7, windows=1, door=(52, 110, 150)), 16.1, 13.2)
        p.put(art.clock_tower(), 18.2, 12.9)
        p.put(art.house(96, 120, wall=(244, 226, 190), seed=8, windows=1, door=(170, 70, 60)), 19.95, 13.15)
        p.put(art.house(146, 124, wall=(230, 200, 156), seed=9, laundry=True), 26.6, 13.1)
        p.put(art.orange_tree(28, 8), 28.65, 13.0)
        p.put(art.house(130, 120, dome=(94, 160, 170), seed=11), 31.0, 13.15)


class Sleeper:
    """What meanest thou, O sleeper? Jaffa's harbour by night, and the king's own galley."""
    window = 86, 15, 33, 15
    margin = (1, 0, 0, 0)

    def ground(self, p):
        # evening falls from the left and from above, where one comes from
        inward = lambda x, y: np.minimum(x - 86, np.where(x < 104.55, (y - 15) * 2.4, 9))
        self.when = p.s.dusk(p, inward, p.rect(-0.12, 0, 33, 15), edges=(0.45, 0.9, 1.4, 2.0, 99), order=(4, 3, 2, 1, 0))
        # the moon has fallen into the water
        q = p.canvas()
        x, y = p.px(29.7, 4.7)
        for i in range(-5, 24):
            if abs(i) <= 5:
                w, c = 34 * math.sqrt(1 - (i / 6.2) ** 2), (252, 242, 186)
            else:
                w, c = (26 - 0.7 * i) * (0.5 + 0.5 * math.sin(i * 2.4) ** 2), (212, 208, 178)
            dx = (3 if i % 2 else -3) + 4 * math.sin(i * 1.3)
            if w > 3:
                q.d.rounded_rectangle([x + dx - w, y + 7 * i, x + dx + w, y + 7 * i + (5 if abs(i) <= 5 else 3)], 2, fill=c)
        p.lay(q)
        for x, y in p.spots(p.rect(0, 0, 33, 15), 60, 3):    # stars, too
            p.a[y:y + 2, x:x + 2] = (190, 206, 240)
        # the town behind the quay
        town = (p.rect(-1, -1, 17.0, 2.35) | p.rect(-1, -1, 7.0, 2.94) | p.rect(10.0, -1, 17.0, 4.2) | p.rect(16.9, -1, 18.5, 0.98)) & ~dilate(p.way, 3)
        self.town = town
        p.ring(town, 2, but=p.way)
        p.fill(town, (44, 54, 100))
        p.fill(town & (p.n150 > 0.5), (40, 48, 92))
        p.fill(town & (p.rect(-1, 2.61, 6.9, 2.94) | p.rect(17.05, 0.62, 18.5, 0.98)), (66, 70, 118))
        p.fill(town & (p.rect(-1, 2.59, 6.9, 2.63) | p.rect(17.05, 0.60, 18.5, 0.64)), (20, 24, 50))
        for i, (c, k) in enumerate(DUSK[1:]):
            p.tint(town & (self.when == i + 1), c, 0.3 + 0.1 * i)
        # the quay
        cells = p.ways("sleeper") & p.rect(-1, 0, 17.0, 12)
        self.quay = cells
        top = (p.rect(1.68, 6.82, 17, 10.15) | p.rect(6.82, 2.36, 17, 10.15)) & ~town
        wall(p, top, 30, (104, 110, 162), (66, 70, 118), (52, 56, 100), foam=False, but=town)
        p.fill(shift(down(top, 31), 0, 4) & ~down(top, 32) & p.rect(1.6, 10, 17, 12), (96, 130, 190))
        # the galley: her bow is below
        side = [(27.06, 3.0), (27.42, 5), (27.5, 8), (27.3, 10.2), (26.2, 12.0), (24.4, 13.4), (22.2, 14.35)]
        line = [tuple(q) for q in spline(side, 0.25)]
        hull = p.poly([(17.02, 2.55), (26.6, 2.5)] + line + [(20.0, 13.5), (18.1, 12.2), (17.1, 10.4)])
        self.hull = hull
        p.dark(shift(hull, 8, 14) & ~hull, 0.3)
        p.ring(hull, 3)
        p.fill(hull, (104, 34, 58))
        for d, c in ((4, (150, 48, 70)), (9, (92, 30, 52)), (10, (214, 172, 78)), (14, (120, 88, 60)), (15, (112, 82, 86))):
            p.fill(p.inside(hull, d), c)
        q = p.inside(hull, 15)
        p.fill(q & (p.xx % 24 == 12), (88, 62, 70))

    def floor(self, p):
        m = p.ways("sleeper")
        q = m & self.quay
        p.bank(m)
        slabs(p, q, (150, 158, 204), (130, 138, 186), 64, 48, seed=8)
        d = m & ~q
        boards(p, d, (186, 160, 156), (134, 108, 118), step=24, seed=6, spread=0.10)
        out = d & p.rect(23, -1, 27, 2.6)
        boards(p, out, (172, 150, 160), (120, 98, 118), step=16, lie=True, spread=0.10)
        # the hold: there somebody sleeps, too
        hold = p.blob((17.9, 10.45), (20, 10.35), (22.5, 10.45), (22.65, 11.4), (22.3, 12.7), (21.3, 13.0), (19.8, 12.5), (18.4, 11.7))
        p.ring(hold, 3)
        p.ring(hold, 2, (214, 172, 78))
        p.fill(hold, (44, 30, 52))
        p.fill(hold & down(~hold, 10), (28, 20, 38))
        # where a lantern hangs it is warm
        for i, (c, k) in enumerate(DUSK[1:]):                  # (it is still a little light where he comes in)
            p.tint(q & (self.when == i + 1), c, k * 0.7)
        for x, y, r in ((11.0, 4.6, 2.3), (16.1, 8.7, 2.3), (26.2, 10.4, 2.0), (2.6, 8.0, 1.9)):
            for k, g in ((1.0, 0.10), (0.62, 0.12)):
                p.tint(p.disc(x, y, r * k) & m, (255, 214, 130), g)

    def props(self, p):
        # light boards under the two lines to the gates: one has to see what the bell does
        for y in (3.5, 4.5):
            q = p.rect(17.75, y - 0.27, 23.0, y + 0.27, 3)
            p.ring(q, 2, (72, 50, 58))
            p.fill(q, (164, 134, 132))
            p.fill(q & (p.xx % 72 == 20), (124, 98, 102))
            p.fill(q & ~shift(q, 0, 3), (182, 152, 148))
        # the king lies on his carpet, his spear at his head, the jug beside him
        rug = p.rect(17.35, 4.95, 22.75, 8.72)
        p.ring(rug, 2)
        p.fill(rug, (196, 158, 82))
        inner = p.rect(17.5, 5.1, 22.6, 8.57)
        p.fill(inner, (130, 34, 62))
        p.ring(p.rect(17.66, 5.26, 22.44, 8.41), 2, (196, 158, 82))
        p.fill(p.rect(17.66, 5.26, 22.44, 8.41), (112, 28, 56))
        p.put(art.stump(), 17, 4.1)
        p.line([(17.75, 4.62), (18.15, 5.05), (18.2, 5.45)], (238, 214, 160), 3, 5)      # the bell's rope is tied to his nightcap
        # houses, some still awake; and the bell must not be rung
        for x, w, k, lit_ in ((11.55, 112, 0, (0,)), (13.95, 104, 1, ()), (15.85, 74, 2, (1,))):
            p.put(art.night_house(w, 104, k, lit_), x, 2.35)
        for r, k in ((1.75, 0.16), (1.25, 0.20), (0.8, 0.22)):      # a lamp shines on Jaffa's oranges (right of the count in the corner)
            p.tint(p.disc(5.7, 1.95, r * 1.15, r) & self.town, (255, 206, 120), k)
        p.put(art.by_night(art.oranges(), (0.98, 0.93, 0.80), (0, 0, 0)), 4.35, 1.62)
        p.put(art.lantern(), 5.93, 1.43)
        p.put(art.throne(), 24.0, 11.55)
        for x, y in ((10.3, 3.05), (16.6, 9.9), (2.0, 6.2)):
            p.put(art.lantern(), x, y)
        # the two rocks of the harbour, each with a ring in it
        for x, y, i in ((3, 4, 4), (30, 9, 7)):
            q = p.disc(x + 0.5, y + 0.55, 1.28, 1.2)
            q = blur(q, 6) + 0.25 * p.n40 > 0.5
            p.fill(dilate(q, 5) & ~q, (96, 130, 190))
            p.ring(q, 2)
            p.fill(q, (86, 88, 128))
            p.fill(q & ~shift(q, 5, 6), (118, 122, 168))
            p.fill(q & ~shift(q, 0, -8), (60, 60, 98))
        p.put(art.golden_saul(), 21.75, 13.55)


class Ark:
    """And the LORD shut him in: the ark on the top of Ararat, above the clouds."""
    window = 115, 0, 33, 15
    margin = (11, 0, 0, 3)

    def ground(self, p):
        self.floor_ = p.ways("ark", "ridge")
        rock = p.blob((-5.5, 14.75), (-5.95, 13.8), (-5.85, 12), (-6.05, 9), (-5.9, 6.4), (-5.1, 5.3), (-2, 5.1), (0.6, 5.15), (1.7, 4.4), (1.55, 2.6), (2.4, 1.2), (5, 0.55), (9, 0.25), (14, 0.05), (19, 0.2), (24, 0.35),
                      (28, 0.5), (31, 0.55), (36, 0.6), (36, 8), (36, 14.8), (31, 14.3), (27, 14.15), (22, 13.9), (17, 14.3), (12, 13.95), (9, 13.86), (6.3, 13.72), (3.8, 13.75), (1.9, 13.0), (1.5, 11), (1.6, 9.8), (0.6, 9.6),
                      (-1.1, 9.55), (-2.05, 10.4), (-2.2, 12), (-2.05, 13.8), (-2.5, 14.75))
        self.rock = rock
        here = p.rect(-10.5, 0, 34, 15) | p.rect(4, 0, 34, 18)          # (what lies below is the sleepers')
        before = p.a.copy()
        dawn = self.dawn = p.s.dusk(p, lambda x, y: np.hypot(np.maximum(0, x - 119), np.maximum(0, 15.0 - y)), here & p.rect(-10.5, 0, 12, 18))
        # the clouds under it
        rng = np.random.default_rng(8)
        puffs = p.none()
        for i in range(60):
            a = i * math.tau / 60
            x, y = 16.5 + 18.0 * math.cos(a) + rng.uniform(-0.9, 0.9), 7.6 + 8.0 * math.sin(a) + rng.uniform(-0.5, 0.5)
            puffs |= p.disc(x, y, rng.uniform(1.1, 2.0), rng.uniform(0.9, 1.4))
        puffs |= dilate(rock, 30)
        puffs = (blur(puffs, 7) > 0.5) & ~p.blob((3.2, 14.6), (4.6, 13.55), (6.8, 13.35), (8.6, 13.7), (9.6, 14.8), (8.6, 16), (4, 16))
        low = p.blob((-12, 12.2), (-7, 11.9), (-4, 12.4), (-0.5, 11.6), (2.2, 12.5), (3.6, 14.4), (5, 19), (-12, 19), step=0.2)
        puffs = blur(((puffs & p.rect(-12, -1, 30.5, 19)) | dilate(rock, 14)) & ~low, 8) > 0.5
        p.ring(puffs, 2, (150, 190, 226))
        p.fill(puffs, (250, 252, 255))
        p.fill(puffs & ~shift(puffs, 0, -12), (206, 224, 244))
        q = p.canvas()
        for x, y in p.spots(p.inside(puffs, 22) & ~dilate(rock, 12), 60, 9):
            w = int(rng.integers(16, 34))
            q.d.arc([x - w, y - w // 2, x + w, y + w // 2], 190, 330, fill=(206, 224, 244), width=4)
        p.lay(q)
        cliff(p, rock & ~self.floor_, h=26, top=(150, 144, 156), front=(100, 94, 110), seed=9)
        # snow
        top = rock & ~self.floor_
        snow = p.inside(top, 8) & (p.n150 * 0.6 + p.n40 * 0.8 > 0.30) & ~above(~top, 34)
        snow = (blur(snow, 6) > 0.5) & ~p.rect(7, -4, 26, 1.95)          # (calm behind the title)
        p.fill(shift(snow, 0, 4) & top & ~snow, (112, 106, 122))
        p.fill(snow, (246, 250, 255))
        p.fill(snow & ~shift(snow, 0, -5), (214, 226, 244))
        for i, (c, k) in enumerate(DUSK):
            p.tint((rock | puffs) & (dawn == i), c, k * 0.8)
        p.a[~here] = before[~here]

    def floor(self, p):
        m = self.floor_ & ~p.rect(-12, 15, 3.5, 19)
        lane = m & p.rect(10.9, 5.9, 20.1, 7.1)
        m = m & ~lane
        p.bank(m)
        p.fill(m, (238, 234, 224))
        p.fill(m & (p.n150 > 0.56), (232, 227, 215))
        p.fill(m & dilate(~p.way, 6), (214, 208, 198))
        p.fill(m & down(self.rock & ~p.way, 13), (204, 198, 192))
        for x, y in p.spots(p.inside(m, 14), 90, 7):             # small stones, and the first green
            if p.rng.random() < 0.6:
                p.a[y:y + 3, x:x + 5] = (212, 206, 194)
                p.a[y + 3:y + 4, x + 1:x + 5] = (190, 184, 172)
            else:
                for dx, h in ((-3, 4), (0, 6), (3, 5)):
                    p.a[y - h:y, x + dx:x + dx + 1] = (150, 190, 120)
        self.tracks(p, m)
        for i, (c, k) in enumerate(DUSK):
            p.tint(m & (self.dawn == i), c, k * 0.6)
        self.lane = lane

    def tracks(self, p, m):
        """There went in two and two unto Noah into the ark (Genesis 7:9): once around the mountain, and up the gangway."""
        way = spline([(-1.0, 7.4), (0.4, 7.4), (3.0, 7.6), (5.4, 8.0), (6.4, 9.6), (8.4, 11.2), (13.0, 11.7), (18.0, 11.2), (22.2, 11.0), (24.6, 9.4), (24.6, 7.4), (23.4, 6.5), (22.3, 6.45)], 0.04)
        c = (213, 206, 193)
        q = p.canvas()
        left, last, kind, n = 0.0, None, 0, 0
        for a, b in zip(way[:-1], way[1:]):
            left -= math.dist(a, b)
            if left > 0:
                continue
            kind, step = (n // 7) % 4, (0.62, 0.40, 0.44, 0.40)[(n // 7) % 4]
            left, n = step, n + 1
            d = math.atan2(b[1] - a[1], b[0] - a[0])
            for side in (-1, 1):                               # two of a kind, each with a left foot and a right one
                foot = 1 if n % 2 else -1
                off = side * 17 + foot * (7, 3, 4, 4)[kind]
                x, y = p.px(*a)
                x, y = x - off * math.sin(d), y + off * math.cos(d)
                at = lambda u, v: (x + u * math.cos(d) - v * math.sin(d), y + u * math.sin(d) + v * math.cos(d))
                spot = lambda u, v, r: q.d.ellipse([at(u, v)[0] - r, at(u, v)[1] - r, at(u, v)[0] + r, at(u, v)[1] + r], fill=c)
                if kind == 0:                                  # elephants
                    spot(0, 0, 6)
                    for v in (-4, 0, 4):
                        spot(7, v, 2)
                elif kind == 1:                                # doves, or hens
                    for v in (-4, 0, 4):
                        q.d.line([at(-3, 0), at(5, v)], fill=c, width=2)
                    q.d.line([at(-3, 0), at(-6, 0)], fill=c, width=2)
                elif kind == 2:                                # lions
                    spot(0, 0, 3)
                    for u, v in ((4, -4), (6, -1), (6, 2), (4, 5)):
                        spot(u, v, 1)
                else:                                          # goats
                    for v in (-2, 2):
                        q.d.line([at(-3, v), at(3, v)], fill=c, width=3)
        on = (np.asarray(q.im)[..., 3] > 0) & p.inside(m, 8)
        p.fill(on, c)

    def props(self, p):
        # the ark itself, open where Jonathan stands; and its gangway
        p.put(art.ark_home(), 10.66, 6.0)
        lane = self.lane
        plank = p.rect(13.0, 5.86, 20.1, 7.14)
        p.dark(shift(plank, 0, 12) & ~plank & ~p.way, 0.3)
        p.ring(plank, 3)
        boards(p, plank, (222, 178, 118), (150, 104, 62), step=16)
        for y in (5.86, 7.14 - 7 / C):
            q = p.rect(13.0, y, 20.1, y + 7 / C)
            p.fill(q, (176, 122, 66))
        stall = p.rect(10.72, 5.97, 12.0, 7.08, 4)             # his place, light, framed in the colour of his plate: one sees that he stands on something
        p.ring(stall, 1)
        p.fill(stall, (84, 186, 112))
        p.fill(p.inside(stall, 4), (255, 251, 230))
        for y in (5.74, 7.02):                                 # the doorway's timbers
            q = p.rect(12.0, y, 13.12, y + 0.24)
            p.ring(q, 1)
            p.fill(q, (112, 72, 48))
        p.put(art.sign(("ARARAT",), 118, 32, c=(236, 214, 170)), 17.9, 4.5)
        p.put(art.snowman(), 30.62, 11.2)
        p.put(art.post(16, (52, 58, 116)), -7.9, 12.98)
        p.put(art.boulder(56, 46, 4, (92, 90, 128)), -2.86, 14.72)
        for x, y, i in ((15.2, 7.9, 3), (20.6, 5.0, 6), (20.4, 8.0, 9)):
            p.put(art.boulder(42, 36, i, (140, 134, 146)), x - 0.5, y - 0.5)


class Harbour:
    """Ezion-Geber, beside Eloth, on the shore of the Red Sea (1 Kings 9:26): the field. The quay goes on to the ship of Tarshish."""
    window = 147, 3, 45, 17
    margin = (0, 0, 2, 0)
    CARGO = [(x0 - 147, y0 - 3, x1 - 146, y1 - 2) for x0, y0, x1, y1 in zone_sea.GOODS]     # edges, in the place's own cells

    def ground(self, p):
        self.mountain = p.a[:, :C].copy()                       # (the last column of the ark's picture)
        self.quay = quay = p.rect(1, 1.8, 22.25, 5.98) | p.rect(1, 1.8, 12.95, 16.55) | p.rect(1, 8.95, 22.25, 16.55) | p.rect(5, 11.8, 45.3, 16.55)
        wall(p, quay, 16, (206, 200, 186), (150, 146, 140), (118, 114, 110))
        slabs(p, quay, (208, 202, 188), (186, 180, 166), 40, 24, seed=6, spread=0.05)
        p.a[:, :C] = self.mountain

    def floor(self, p):
        whole = p.way.copy()
        for x0, y0, x1, y1 in self.CARGO:                       # (the cargo stands on the quay itself)
            p.way |= p.rect(x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1)
        p.way |= p.rect(14.7, 9.02, 19.3, 11.3)                 # (and so does the customs)
        m = p.way & (p.ways("quay", "jetty") | p.rect(3, 5, 11, 12) | p.rect(14, 9.02, 20, 11.5))
        first = p.a[:, :C].copy()
        p.bank(m)
        p.a[:, :C] = first
        slabs(p, m, (238, 233, 222), (214, 208, 196), 96, 96, seed=5, spread=0.03)
        p.a[m & p.rect(1, 5, 1 + 3 / C, 15)] = 0                # (its edge on this side, all in this picture)
        self.rose(p, 10.5, 5.5, 2.15)
        self.shoal(p, m)
        # which way it goes on: white marks on the ground, as on every quay
        for y in (10.7, 11.8, 12.9):
            q = p.canvas()
            q.d.line([p.px(20.52, y), p.px(21.0, y + 0.42), p.px(21.48, y)], fill=(252, 250, 244), width=9, joint="curve")
            p.lay(q)
        q = m & p.rect(26, 12.9, 44, 13.1) & (p.xx % 60 < 34)   # and a white one, down the middle of the way
        p.fill(q, (250, 248, 240))
        p.way[:] = whole

    def shoal(self, p, m):
        """Fish in the mosaic, one behind the other, in the colour of its stones: they swim the way on which the three harps lie, in a
        large S round what the ships have brought, and on to the ship of Tarshish."""
        way = spline([(1.6, 3.6), (4.5, 3.4), (8.0, 3.9), (10.5, 5.6), (9.6, 7.6), (7.5, 8.5), (4.9, 9.2), (3.45, 10.7), (4.9, 12.4), (8.2, 12.9), (11.5, 12.6), (15.2, 12.2), (19.0, 12.4)], 0.04)
        q, left, n = p.canvas(), 0.0, 0
        for a, b in zip(way[:-1], way[1:]):
            left -= math.dist(a, b)
            if left > 0:
                continue
            left, n = 0.92, n + 1
            if math.dist(a, (10.5, 5.5)) < 2.45 or any(math.dist(a, (h + 0.5, v + 0.5)) < 0.75 for h, v in ((3, 10), (11, 12))):
                continue                                         # (the rose, and the harps)
            d = math.atan2(b[1] - a[1], b[0] - a[0])
            x, y = p.px(*a)
            w = 5 * (-1) ** n
            x, y = x - w * math.sin(d), y + w * math.cos(d)
            at = lambda u, v: (x + u * math.cos(d) - v * math.sin(d), y + u * math.sin(d) + v * math.cos(d))
            body = [at(13 * math.cos(t), 6.5 * math.sin(t)) for t in np.linspace(0, math.tau, 20, endpoint=False)]
            q.d.polygon(body, fill=(222, 214, 198))
            q.d.polygon([at(-10, 0), at(-20, -7), at(-17, 0), at(-20, 7)], fill=(222, 214, 198))
            e = at(7, -2)
            q.d.ellipse([e[0] - 1.5, e[1] - 1.5, e[0] + 1.5, e[1] + 1.5], fill=(246, 242, 234))
        on = (np.asarray(q.im)[..., 3] > 0) & p.inside(m, 6)
        im = np.asarray(q.im, np.float32)[..., :3]
        p.a[on] = im[on]

    def rose(self, p, x, y, r):
        """A compass rose in the pavement, in the colours of its stones."""
        a, b = (222, 214, 198), (229, 222, 208)
        d = np.hypot(p.xx - p.px(x, 0)[0], p.yy - p.px(0, y)[1]) / C
        p.fill(((d < r) & (d > r - 0.10) | (d < r - 0.22) & (d > r - 0.28)) & p.inside(p.ways("quay"), 4), a)
        q = p.canvas()
        for i in list(range(1, 8, 2)) + list(range(0, 8, 2)):
            k = r * (0.92 if i % 2 == 0 else 0.60)
            at = lambda t, l: p.px(x + l * math.sin(t), y - l * math.cos(t))
            t = i * math.pi / 4
            for side, c in ((-1, a), (1, b)):
                q.d.polygon([p.px(x, y), at(t, k), at(t + side * math.pi / 8, r * 0.27)], fill=c)
        p.lay(q)

    def props(self, p):
        # the ship in the dock, that is being unloaded, and what she has brought
        p.put(art.merchantman(), 17.0, 6.92)
        p.put(art.heavy(art.chest_stack("OPHIR")), 5, 6.42)
        p.put(art.heavy(art.gold_pile()), 8.5, 9.42)
        p.put(art.heavy(art.customs()), 16.45, 9.3)
        # the crane beside her (what hangs from it, and who drives it: zone_sea.moving)
        p.put(art.coil(14), 14.35, 2.1)
        p.put(art.crate(40, 36), 15.9, 2.15)
        p.put(art.crane(), 18.2, 1.65)
        for side in (-1, 1):                                    # two barrels of water; between them sits a cat
            p.put(art.keg(), 14.65 + side * 64 / 48, 4.2)
        # boats at the quay
        for x, c in ((7.6, (92, 156, 120)), (13.0, (240, 190, 60)), (17.0, (206, 92, 66))):
            p.put(art.rowing_boat(60, 120, c), x, -0.45)
        p.put(art.fish_heap(), 7.6, 0.12)                       # one is full, in one somebody sleeps, and one is being rowed away with the anchor out
        p.put(art.nap(), 13.0, 0.1)
        p.put(art.coil(13), 17.05, 0.05)
        for x in (3.9, 9.9, 15.6, 19.4):
            p.put(art.bollard(), x, 0.96)
        # along the lower edge, all of it lower than the edge of the picture; what is below that belongs to the ship of Tarshish
        for im, x in ((art.sack(), 1.75), (art.sack((206, 178, 126)), 2.6), (art.crate(40, 36), 4.2), (art.barrel(17), 5.25), (art.net(), 7.7), (turned(art.amphora((206, 122, 76), 42), 90), 10.1),
                      (turned(art.amphora((150, 170, 120), 42), 78), 11.1), (art.barrel(17, top=(70, 150, 200)), 13.2), (art.fishes_in(), 13.2), (art.barrel(17), 14.05), (art.sack((232, 208, 160)), 16.0), (art.crate(42, 36, (176, 132, 90)), 17.05)):
            p.put(im, x, 14.04)
        p.put(art.cap_stone(), 18.97, 14.02)
        p.put(art.cap_stone(), 22.09, 14.02)
        # and where the ships of Tarshish have been unloaded
        # (nothing within two cells of the harp at the end)
        p.put(art.wrong_side_up(), 35.1, 15.2)
        p.put(art.carpets(), 37.7, 15.2)
        p.put(art.amphora((206, 122, 76), 42), 39.6, 15.2)
        p.put(art.amphora((120, 150, 170), 38), 40.4, 15.3)


class Tarshish:
    """The ape of Tarshish: such ships were made in Ezion-Geber (2 Chronicles 20:36). Her stern is at the quay."""
    window = 152, 18, 33, 15
    margin = (0, 0, 3, 3)

    def ground(self, p):
        w = (156, 100, 60)
        hull = p.poly([(8.5, 2.15), (24.5, 2.15), (25.1, 2.7), (25.5, 5), (25.55, 9), (25.25, 13), (24.6, 18), (8.4, 18), (7.75, 13), (7.45, 9), (7.5, 5), (7.9, 2.7)])
        self.hull = hull
        p.fill(shift(hull, 8, 0) & ~hull & (p.yy > 2.4 * C), (48, 124, 190))
        p.ring(hull, 3)
        p.fill(hull, shade(w, 0.75))
        # (her stripe is red: a golden one ran beside the yellow line like its twin)
        for d, c in ((4, shade(w, 1.2)), (9, shade(w, 0.62)), (10, (196, 78, 58)), (13, shade(w, 0.62)), (14, (140, 92, 60))):
            p.fill(p.inside(hull, d), c)
        inner = p.inside(hull, 14)
        self.deck = inner
        p.fill(inner & (p.xx % 24 == 0), (112, 72, 48))
        p.fill(inner & (p.n150 > 0.55) & (p.xx % 24 > 0), (132, 86, 56))
        q = p.canvas()                                          # oars
        for i in range(5):
            for k in (-1, 1):
                x, y = p.px(16.5 + 9.0 * k, 4.4 + 1.4 * i)
                a, b = (x, y), (x + 104 * k, y + 18)
                q.line([a, b], BLACK, 7).line([a, b], (206, 164, 108), 5)
                t = lambda u, v: (b[0] - u * k, b[1] - u * 0.17 + v)
                q.poly([t(-3, 0), t(4, -7), t(34, -6), t(40, 0), t(34, 6), t(4, 7)], (226, 188, 132))
        keep = p.a[hull].copy()
        p.lay(q)
        p.a[hull] = keep

    def floor(self, p):
        m = p.ways("ape_of_tarshish")
        yard = m & p.rect(0, 11.9, 33, 13.1)
        hold = m & p.rect(8, 2.01, 25, 11.5)
        doors = m & ~yard & ~hold
        # the hold lies deeper: its walls
        wall_ = dilate(hold, 13) & ~hold & self.deck & ~doors
        p.ring(wall_ | hold, 2, but=p.way)
        p.fill(wall_, (206, 156, 100))
        p.fill(wall_ & dilate(hold, 4), (104, 66, 46))
        p.bank(m)
        boards(p, hold, (242, 216, 168), (208, 174, 122), step=24, seed=9, spread=0.06)
        p.fill(hold & down(~p.way, 12), (222, 190, 140))
        slabs(p, doors, (238, 233, 222), (214, 208, 196), 96, 96, seed=5)
        plank = (doors | hold) & p.rect(0, 1.45, 33, 2.75)
        boards(p, plank, (222, 180, 122), (160, 116, 72), step=16)
        # the yard: a spar as long as the ship is wide and longer. (No sail on it, and hardly anything lies about on the deck: whoever
        # comes in has to see at first sight the ape on his beam, and the two plates at its ends.)
        p.fill(shift(dilate(yard, 4), 6, 14) & ~dilate(yard, 4) & self.deck, (100, 64, 44))
        p.ring(yard, 3)
        y0 = p.px(0, 12)[1]
        p.fill(yard, (242, 210, 162))
        p.fill(yard & (p.yy < y0 + 9), (252, 228, 186))
        p.fill(yard & (p.yy >= y0 + 38), (214, 172, 120))
        for i in range(4):                                      # what it is tied with
            x = p.px((7.2, 12.7, 20.3, 25.8)[i], 0)[0]
            r = dilate(yard, 3) & (np.abs(p.xx - x) < 6)
            p.fill(r, (250, 240, 210))
            p.fill(r & ((p.xx + p.yy) % 8 < 2), (186, 146, 96))
        for x0, x1, c in ((1.9, 3.4, (250, 206, 40)), (29.6, 31.1, (176, 110, 224))):       # its ends, in the colours of their plates
            q = yard & p.rect(x0, 11, x1, 14)
            p.fill(q & ((p.xx + p.yy) // 12 % 2 == 0), c)
            p.fill(q & ((p.xx + p.yy) // 12 % 2 == 1), (252, 248, 236))

    def props(self, p):
        for x in (9, 23):                                       # brass rings around the portholes
            p.put(art.porthole(), x, 6)
        # what the ship has brought: gold, ivory, apes and peacocks (1 Kings 10:22)
        for im, x, y in ((art.ape_cage(), 13.75, 9.55), (art.banana_crate(), 18.0, 9.45), (art.crate(52, 34), 21.4, 10.85)):
            p.put(im, x, y)
        p.put(art.ivory(), 25.75, 0.45)
        p.put(art.gold_small(), 27.85, 0.5)
        p.put(art.sign(("SHIPS TO", "TARSHISH"), 166, 50, c=(250, 240, 206)), 2.2, 3.1)


class Stalker:
    """Something large has come after the ships, all the way from Jaffa: one sees her under the water, and her spyglass above it."""
    window = 179, 19, 14, 8

    def ground(self, p):
        c = (43, 118, 184)
        body = p.blob((0.9, 4.6), (1.15, 3.6), (2.2, 2.95), (4.2, 2.8), (6.6, 3.35), (8.6, 4.15), (9.6, 4.5), (9.6, 4.95), (8.6, 5.2), (6.6, 5.95), (4.2, 6.5), (2.2, 6.35), (1.15, 5.7), step=0.15)
        tail = p.blob((9.2, 4.72), (10.1, 4.2), (10.9, 3.1), (11.6, 2.9), (11.5, 3.9), (11.1, 4.72), (11.5, 5.6), (11.6, 6.5), (10.9, 6.3), (10.1, 5.25), step=0.15)
        fins = p.blob((3.9, 6.2), (5.3, 6.1), (6.2, 7.3), (5.6, 7.6), (4.4, 7.1), step=0.15) | p.blob((3.9, 3.1), (5.3, 3.2), (6.2, 2.0), (5.6, 1.7), (4.4, 2.2), step=0.15)
        m = body | tail | fins
        p.fill(m, c)
        p.fill(m & ~p.inside(m, 5), (48, 126, 192))
        on = p.inside(body, 12)
        p.fill(on & ~shift(on, 0, 9), (52, 130, 196))
        for y in (3.72, 5.58):                                 # her eyes, and her cheeks
            p.fill(p.disc(2.0, y, 0.36, 0.33), (150, 196, 232))
            p.fill(p.disc(1.92, y, 0.2, 0.2), (24, 72, 124))
            p.fill(p.disc(2.75, y + (0.32 if y > 5 else -0.32), 0.24, 0.13), (98, 134, 186))

    def floor(self, p):
        pass

    def props(self, p):
        pass


class Bread:
    """Cast thy bread upon the waters: two coves, and a cleft through the rock between them."""
    window = 170, 0, 33, 15
    margin = (0, 0, 2, 1)

    def land(self, p):
        self.rock = p.blob((3.75, 1.4), (6, 0.75), (10, 0.5), (15, 0.62), (20, 0.45), (25, 0.55), (28, 0.72), (31.0, 0.8), (33.0, 0.95), (33.9, 1.5), (33.75, 3), (33.7, 4.9), (33.2, 5.6), (32.2, 5.75), (29.6, 5.25), (26.1, 5.0), (25.95, 7),
                           (26.0, 10), (25.95, 12.0), (25.0, 12.9), (23.0, 13.3), (22.5, 15.4), (18.4, 15.4), (18.0, 13.3), (15.4, 12.3), (12, 11.95), (8, 12.3), (5.2, 12.1), (3.9, 11.2), (3.95, 8), (4.0, 5), (3.95, 3))

    def ground(self, p):
        self.floor_ = p.ways("bread")
        near = dilate(self.rock, 24)
        p.fill(near & (blur(near, 12) + 0.5 * p.n40 > 0.5), NEAR)
        whole = self.rock | self.floor_                         # (the foam goes round all of it, also where the sand reaches the water)
        p.fill(dilate(whole, 15) & ~whole & ~p.way, NEAR)
        p.fill(dilate(whole, 8) & ~whole & ~p.way, FOAM)
        cliff(p, self.rock & ~p.way, seed=4)
        # moss up there, where the goats don't come
        g = p.none()
        for x, y, rx, ry in ((8.2, 3.4, 0.8, 0.9), (15.6, 3.9, 0.9, 0.55), (18.7, 3.2, 0.9, 0.9), (10.4, 8.6, 0.9, 0.9), (15.5, 10.9, 0.8, 0.5), (22.6, 1.1, 0.9, 0.22)):
            g |= p.disc(x, y, rx, ry)
        g = (blur(g, 8) + 0.45 * p.n40 > 0.5) & self.rock & ~self.floor_
        p.ring(g, 2, (116, 124, 92))
        p.fill(g, (138, 176, 106))
        p.tint(g & ~shift(g, 0, 6), (160, 198, 124), 1)

    def floor(self, p):
        m = self.floor_
        p.bank(m)
        p.fill(m, TRACK)
        p.tint(m & (p.n150 > 0.56), (247, 234, 204), 1)
        shade_ = down(self.rock & ~m, 12) & m                    # the walls' shadow
        p.fill(m & dilate(~p.way, 6), (232, 212, 172))
        p.fill(shade_, (222, 200, 160))
        f = blur(p.rect(10, 5, 17, 8), 14) + 0.25 * p.n40
        for k in (0.45, 0.8):
            p.tint(m & p.rect(8, 5.9, 19, 7.1) & (f > k), (226, 206, 172), 0.4)
        # where the water comes up to
        sea = ~self.rock & ~m
        for d, c in ((30, (236, 214, 172)), (17, (214, 184, 130)), (6, FOAM)):
            p.fill(m & (blur(sea, d / 2) + 0.12 * p.n40 > 0.22) & dilate(sea, d) & (p.none() if c == FOAM else p.rect(3, 0, 6, 12) | p.rect(24, 4.9, 27, 12.2)), c)
        for x, y in p.spots(p.inside(m, 16), 34, 7):
            p.a[y:y + 2, x:x + 6] = (232, 214, 172)
            p.a[y + 2:y + 4, x + 2:x + 5] = (232, 214, 172)
        # grass for the sheep
        g = p.disc(5.6, 7.1, 1.25, 1.5) & p.inside(m, 5)
        g &= blur(g, 9) + 0.5 * p.n40 > 0.45
        p.fill(g, (222, 232, 178))
        for x, y in p.spots(p.inside(g, 8), 12, 2):
            for dx, h in ((-3, 4), (0, 7), (3, 5)):
                p.a[y - h:y, x + dx:x + dx + 1] = (150, 186, 108)

    def props(self, p):
        p.put(art.pedestal(), 7, 6)
        p.put(art.bread_boat(), 29.3, 10.15)
        p.put(art.nest(), 17.0, 3.1)
        p.put(art.lost_and_found(), 10.95, 3.13)                 # for thou shalt find it after many days
        p.put(art.wheat(), 12.95, 8.3)                           # and where it comes from: Ruth is picking up
        for x, y, i in ((19.0, 4.0, 7), (11.7, 10.75, 9)):
            p.put(art.boulder(40, 32, i, (150, 140, 134)), x - 0.5, y - 0.5)


class BankWay:
    """From the baker's rock over a bank of sand to the shore of the Red Sea."""
    window = 200, 0, 24, 16

    def land(self, p):
        p.island(p.blob((2.4, 1.2), (5, 0.9), (8.0, 1.0), (9.3, 2.0), (9.25, 5.5), (9.4, 8.6), (9.0, 11.2), (7.4, 12.1), (7.0, 14.4), (7.0, 18), (2.35, 18), (2.4, 14.0), (2.35, 11.4), (2.4, 8.6), (3.1, 7.3), (3.9, 6.5), (3.8, 5.6), (2.6, 5.4)))
        self.islet = p.blob((10.9, 10.9), (12.5, 9.5), (15.4, 9.2), (18.4, 9.6), (19.6, 11.0), (19.2, 12.8), (16.6, 13.7), (13.2, 13.6), (11.2, 12.7))
        p.island(self.islet)

    def ground(self, p):
        greenery(p, self.islet, 0.1)

    def hook(self, p):
        """Canst thou draw out leviathan with an hook (Job 41:1)? The rod is bent, the line is taut, and he takes no notice."""
        rod = spline([(12.55, 10.5), (12.05, 9.5), (11.35, 8.85), (10.72, 8.72)], 0.05)
        q = p.canvas()
        a = [p.px(*v) for v in rod]
        q.d.line([a[-1], p.px(12.2, 5.8)], fill=(250, 250, 250), width=2)       # up to his mouth
        for i in range(len(a) - 1):
            w = 7 - 4 * i / len(a)
            q.d.line([a[i], a[i + 1]], fill=BLACK, width=round(w + 3))
        for i in range(len(a) - 1):
            w = 7 - 4 * i / len(a)
            q.d.line([a[i], a[i + 1]], fill=(206, 160, 92), width=round(w))
        p.lay(q)
        for x, y, i in ((12.2, 10.42, 3), (12.85, 10.62, 8)):                    # wedged between two stones
            p.put(art.boulder(26, 22, i), x - 0.5, y - 0.5)

    def floor(self, p):
        track(p, p.ways("sand"))

    def props(self, p):
        self.hook(p)
        p.put(art.stones(), 14.6, 12.0)
        p.put(art.hut(), 16.7, 9.6)
        p.put(art.chest(), 12.0, 10.6)
        p.put(art.boulder(44, 36, 5), 8.2, 7.6)
        p.put(art.boulder(46, 40, 8), -7.75, 14.3)
        p.put(art.boulder(44, 38, 4), -12.06, 14.12)
        p.put(art.shrub(6, 17, flower=(250, 206, 60)), 8.1, 1.4)


class Nachshon:
    """Nachshon jumps first: the Red Sea once more."""
    window = 196, 15, 33, 15
    margin = (0, 2, 2, 2)

    def land(self, p):
        self.isle_ = p.blob((4.6, 1.6), (6.0, 1.0), (6.4, -0.6), (6.3, -4), (10.7, -4), (10.6, -0.6), (11.2, 0.85), (15, 1.15), (20, 0.95), (21.9, 1.7), (22.02, 4), (21.95, 8.9), (22.02, 12.1), (21.6, 13.0), (22.6, 14), (22.8, 17), (-2.6, 17), (-2.4, 13.4),
                            (-1, 12.7), (2.4, 12.75), (4.4, 12.3), (4.85, 11), (4.7, 7), (4.85, 4))
        self.far = p.blob((28.98, 9.0), (29.4, 8.45), (31, 8.3), (32.6, 8.4), (33.25, 9.0), (33.2, 12.2), (32.6, 12.9), (31, 13.0), (29.3, 12.7), (28.98, 12.0))
        p.island(self.isle_)
        p.island(self.far)

    def ground(self, p):
        greenery(p, self.isle_ & p.rect(-10, 12.2, 40, 20), 0.0, gap=12)
        greenery(p, self.isle_ & p.rect(-10, -1, 40, 1.9), 0.08, gap=9)

    def floor(self, p):
        m = p.ways("nachshon")
        whole = p.way.copy()
        block = p.rect(7.9, 8.9, 9.1, 10.1)
        p.way |= block
        track(p, m | block)
        p.way[:] = whole
        self.plan(p)
        m = p.kinds("bed")
        sea_bed(p, m, np.random.default_rng(12))
        floats(p, (p.s.z.kind == "bed") & (p.s.z.xx > 190), (60, 120, 226))
        whole = p.a.copy()
        for im, x, y in ((art.starfish(), 22.7, 10.7), (turned(art.jar(), 20), 24.4, 9.75), (art.shell(), 25.6, 11.0), (art.crab(1), 26.9, 9.7), (turned(art.anchor(), 25), 23.9, 11.0), (art.starfish(12, (236, 96, 110), 0.9), 28.2, 10.8)):
            p.put(im, x, y)
        for i, x in enumerate((23.0, 25.4, 27.9)):
            im = art.coral([(250, 170, 80), (240, 110, 120), (190, 120, 210)][i], i + 4, 26 + i % 3 * 4)
            q = p.px(x, 9)
            p.smudge(im, q[0], q[1] + 38 - im.im.size[1] / 2)
        p.a[~m] = whole[~m]

    def plan(self, p):
        """Somebody has drawn it into the sand: out of Egypt, round and round, and the grapes at the end (Numbers 13:23)."""
        q = p.canvas()
        a = lambda pts: [p.px(*v) for v in pts]
        line = lambda pts, w=5: q.d.line(a(pts), fill=BLACK, width=w, joint="curve")
        line([(10.0, 8.2), (11.1, 6.3), (12.2, 8.2), (9.95, 8.2)])
        line([(11.1, 6.3), (11.5, 8.2)])
        n = 260
        way = []
        for i in range(n + 1):
            t = i / n
            turn = t * 5.0 * math.tau
            way.append((12.7 + 5.0 * t + 0.72 * math.sin(turn), 7.3 - 0.5 * t - 0.95 * (1 - math.cos(turn)) * (0.75 + 0.25 * math.sin(3.1 * t))))
        line(way, 5)
        x, y = way[-1]
        line([(x, y), (x + 0.45, y - 0.05)])
        line([(x + 0.15, y - 0.35), (x + 0.5, y - 0.05), (x + 0.2, y + 0.3)])
        # two men, and a staff between them
        for x in (18.95, 21.0):
            q.d.ellipse([*p.px(x - 0.2, 5.0), *p.px(x + 0.2, 5.4)], outline=BLACK, width=5)
            line([(x, 5.4), (x, 6.6)])
            line([(x - 0.3, 7.4), (x, 6.6), (x + 0.3, 7.4)])
        line([(18.7, 5.7), (21.3, 5.7)])
        for i, w in enumerate((3, 3, 2, 1)):
            for j in range(w):
                x, y = p.px(19.98 + (j - (w - 1) / 2) * 0.32, 6.0 + 0.29 * i)
                q.d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=BLACK)
        m = np.asarray(q.im)[..., 3] > 0
        p.fill(m & p.inside(p.ways("nachshon"), 6), (231, 212, 170))
        p.fill(shift(m, 0, 2) & ~m & p.inside(p.ways("nachshon"), 6), (255, 248, 228))

    def props(self, p):
        p.put(art.pedestal(), 8, 9)
        p.put(art.sign(("ARE WE", "THERE YET?"), 190, 48, c=(250, 244, 224)), 6.6, 12.5)
        p.put(art.sign(("NO DIVING",), 158, 32, c=(250, 244, 224), ink=(206, 50, 44)), 17.9, 12.4)
        for x, y, i in ((2.4, 13.5, 0), (12.6, 13.55, 1), (16.2, 13.6, 0), (19.6, 13.5, 1)):
            p.put(art.luggage(i), x, y)
        p.put(art.crowd(22.4, 5), 10.2, 14.12)
        p.put(art.road_sign(), 30.55, 12.36)


class WorldsEnd:
    """The great fish, who has been waiting; over her back he comes to where the rainbow begins, and the world ends."""
    window = 207, 13, 33, 23
    SKIN = (62, 84, 134)

    def ground(self, p):
        self.brink = brink(p, 29.75, 28.5)
        brink(Place(p.s, 207, 0, 33, 13), 29.75, 28.5)
        skin = self.SKIN
        water = p.xx < self.brink - 60
        body = p.blob((25.5, 0.75), (27.3, 1.05), (28.7, 2.2), (29.25, 4.2), (29.3, 7), (29.0, 10), (28.2, 12.6), (27.3, 14.4), (26.7, 16.5), (24.3, 16.5), (23.6, 14.6), (22.9, 13), (22.4, 10), (22.1, 7), (22.12, 4.2), (22.5, 2.2), (23.7, 1.05), step=0.2)
        fluke = p.blob((24.6, 15.6), (26.4, 15.6), (28.4, 16.6), (30.2, 16.2), (30.3, 17.4), (28.2, 18.8), (25.5, 18.4), (22.8, 18.8), (20.7, 17.4), (20.8, 16.2), (22.6, 16.6), step=0.2)
        ramp = p.blob((23.6, 9.9), (22.5, 10.2), (22.08, 10.9), (22.05, 12.9), (22.3, 14.2), (23.4, 14.9), (24.4, 13.6), (24.2, 11), step=0.2)        # her fin, held out to him
        fin = p.blob((28.8, 5.6), (30.2, 6.4), (31.1, 8.0), (30.9, 9.2), (29.8, 8.9), (28.8, 8.2), step=0.2)
        whole = body | fluke | ramp | fin
        p.dark(shift(whole, 7, 16) & ~whole & water, 0.2)
        for k in (fluke, fin, ramp, body):
            p.ring(k, 3)
            p.fill(k, skin)
            p.fill(k & ~shift(k, 9, 9), shade(skin, 1.22))
            p.fill(k & ~shift(k, 4, 4), shade(skin, 1.42))
            p.fill(k & ~shift(k, -9, -11), shade(skin, 0.82))
        p.fill(body & dilate(ramp & ~body, 5), skin)

    def floor(self, p):
        m = p.ways("back")
        on = m & (p.xx < 27.3 * C)
        p.bank(on)
        belly = (253, 224, 212)
        p.fill(on, belly)
        x0 = p.px(24.0, 0)[0]
        p.fill(on & p.inside(on, 12) & (p.xx > x0 + 8) & ((p.xx - x0) % 29 < 2), (244, 203, 191))
        p.fill(on & down(~p.way, 9), (234, 188, 176))
        p.fill(on & dilate(~p.way, 5) & ~down(~p.way, 9), (241, 203, 192))
        e = p.xx - p.px(22.12, 0)[0] - 5 * np.sin(p.yy / 19.0) - 2 * np.sin(p.yy / 7.0)          # the sand ends, and she begins: water between them
        here = p.way & p.rect(21, 11, 24, 14)
        p.fill(here & (e < 0) & (e > -40) & m, TRACK)
        for d, c in ((30, (236, 214, 172)), (18, (214, 184, 130)), (8, FOAM), (3, shade(self.SKIN, 1.3))):
            p.fill(here & (e < 0) & (e > -d), c)
        # the rainbow rises out of her breath: line for line as the next world goes on with it
        y = [4 * C + round(3 * C * i / 7) for i in range(8)]
        x0 = int(27.2 * C)
        p.a[y[0] - 3:y[-1] + 3, x0 + 4:] = 0
        for i, c in enumerate(RAINBOW):
            p.a[y[i]:y[i + 1], x0:] = c

    def props(self, p):
        skin = self.SKIN
        q = p.canvas()
        a = lambda *v: p.px(*v)
        q.d.line([a(*v) for v in spline([(23.75, 2.35), (24.5, 1.62), (25.5, 1.4), (26.5, 1.62), (27.25, 2.35)], 0.1)], fill=shade(skin, 0.5), width=5, joint="curve")
        for x in (23.0, 28.0):
            x, y = a(x, 1.95)
            q.oval(x - 13, y - 8, x + 13, y + 8, (214, 120, 140), None)
        p.lay(q)
        for x, y in ((22.8, 6.3), (23.0, 8.6), (27.9, 12.4)):
            p.put(art.few_barnacles(int(x * 3)), x - 0.5, y - 0.5)
        p.put(art.mist(), 26.75, 5.0)
        p.put(art.brim_sign(), 28.75, 12.35)


def brink(p, x0, only=0.0):
    """Where the world ends: the water pours over, into the sky. [x0]: at which column; nothing is painted left of [only]."""
    y = p.yy / C + p.cy0
    left = p.a[:, :int((only + p.dx) * C)].copy()
    rim = ((x0 + 0.30 * np.sin(y * 0.9) + 0.22 * np.sin(y * 2.3 + 1) + 0.12 * np.sin(y * 6.1)) * C + p.dx * C)[:, :1]
    x = p.xx
    p.fill(x > rim - 60, NEAR)
    p.fill(x > rim - 34, SHOAL)
    p.fill(x > rim, SKY)
    r = np.random.default_rng(9)
    whole = p.s.z.h * C
    top = p.cy0 * C
    yb = 0
    while yb < whole:                                           # streaks, longer and shorter, thinner and thinner
        h, l = int(r.integers(3, 9)), r.uniform(1.4, 3.6) * C
        end = p.w - 40 * abs(math.sin(yb * 0.37)) - 8          # (nothing reaches the seam)
        c = [(150, 210, 240), (174, 222, 246), (208, 236, 250), (132, 198, 236)][int(r.integers(0, 4))]
        if top <= yb < top + p.h:
            e = rim[yb - top, 0]
            p.fill((p.yy >= yb - top) & (p.yy < yb - top + h) & (x > e) & (x < min(e + l, end)), c)
        yb += h
    for _ in range(150):                                        # drops
        yb, l, k = int(r.integers(0, whole - 4)), r.uniform(0.9, 3.9), int(r.integers(6, 24))
        c = (236, 247, 253) if r.random() < 0.6 else (160, 214, 242)
        if top <= yb < top + p.h - 4:
            e = int(rim[yb - top, 0] + l * C)
            p.a[yb - top:yb - top + 3, e:min(e + k, p.w - 6)] = c
    im = Image.new("L", (p.w, p.h), 0)
    d = ImageDraw.Draw(im)
    for yb in range(0, whole, 9):
        q, a = r.uniform(6, 14), r.uniform(-6, 10)
        if top - 20 <= yb < top + p.h + 20:
            e = rim[min(p.h - 1, max(0, yb - top)), 0]
            d.ellipse([e + a - q, yb - top - q, e + a + q, yb - top + q], fill=255)
    m = np.asarray(im) > 0
    p.ring(m, 2, (190, 226, 242))
    p.fill(m, FOAM)
    p.a[:, :left.shape[1]] = left
    return rim


# painted one after the other: where two of them touch, the later one lies on top
PLACES = [Start, Lighthouse, FirstSea, Hoof, SandWay, Jaffa, Sleeper, Ark, Stalker, Bread, Harbour, Tarshish, BankWay, Nachshon, WorldsEnd]


def paint(only=None):
    z = zone_sea.build()
    s = Sea(z)
    s.water(np.ones((s.h, s.w), bool))
    s.waves(np.ones((s.h, s.w), bool), 1.3, 7)
    ps = [(c(), Place(s, *c.window, getattr(c, "margin", (0, 0, 0, 0)))) for c in PLACES if not only or c.__name__.lower() in only]
    for c, p in ps:
        if hasattr(c, "land"):
            c.land(p)
    s.isles = (blur(s.isles, 5) > 0.5) & ~s.lanes
    beach(Place(s, 0, 0, z.w, z.h), s.isles)
    for what in ("ground", "floor", "props"):
        for c, p in ps:
            getattr(c, what)(p)
    return s, ps


def rough(s, where):
    """Writes only the slices that hold these windows, to look at them."""
    a = np.clip(s.a, 0, 255).astype(np.uint8)
    todo = sorted({i for p in where for i in range(p.cx0 // SLICE, (p.cx1 - 1) // SLICE + 1)})
    for i in todo:
        fewer(a[:, i * SLICE * C:(i + 1) * SLICE * C], 256).save(os.path.join(ASSETS, f"sea_{i}.png"))
    print("slices", todo)


if __name__ == "__main__":
    only = [v.lower() for v in sys.argv[1].split(",")] if len(sys.argv) > 1 else None
    s, ps = paint(only)
    rough(s, [p for _, p in ps]) if only else s.save()
