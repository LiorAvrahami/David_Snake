"""The desert's scenery: past the golden calf to the sheepfold, Masada, Jericho,
the king's camp at night, the dunes with a caravan, the valley of the shadow of
death, the witch of Endor's house, the pass of Michmash, the red canyon, the
valley of Elah, and the harbour behind it.

Every room is painted in a window of its own, in its own cells: (0, 0) is its
upper left one. `python3 paint_desert.py` paints all of it; with names after it
(rooms, or the ways: start night field shadow dusk bones prints sea) only those,
the rest stays as it was saved last."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

import art_desert as art
import zone_desert
from art_desert import (BLUE, BRASS, BROWN, CREAM, DARK, DARKWOOD, GOLD, GREEN, GREY, IRON, OLIVE, PINK, PURPLE, RED, SKIN, STEEL, STRAW, TAN, TEAL, WHITE, WOOD,
                        arm, board, body, curve, ground, hat, head, rbox, ribbon, rope, text)
from paint import C, SAND, SEA, SLICE, Scenery, blur, dilate, fewer, noise, shift, up
from sprites import BLACK, Pic, shade, star_points
from worldlib import ASSETS, FLOOR, SOLID, spline

TRACK = (252, 241, 214)         # the way in the open
STONE = (204, 182, 144)         # what the king builds with
RUNNER, BRAID = (218, 88, 98), (255, 230, 160)     # the carpet on the walls Saul runs along: light, so that his purple robe and his crown stand out
INK = (70, 40, 30)              # soft outline of rock


def mean(a, k):
    """Every pixel the mean of the 2 k + 1 around it, along both sides."""
    for ax in (0, 1):
        c = np.cumsum(np.pad(a, [(k + 1, k) if i == ax else (0, 0) for i in (0, 1)], mode="edge"), axis=ax, dtype=np.float64)
        n = a.shape[ax]
        a = ((np.take(c, range(2 * k + 1, 2 * k + 1 + n), ax) - np.take(c, range(n), ax)) / (2 * k + 1)).astype(np.float32)
    return a


class Cut:
    """A piece of the zone's ground."""

    def __init__(self, g):
        self.g = g
        self.h, self.w = g.shape


class World(Scenery):
    def __init__(self, zone, only=()):
        super().__init__(zone, SAND)
        self.n40 = noise((self.h, self.w), 40, 3) - 0.5
        self.n150 = mean(noise((self.h, self.w), 170, 5), 6)                # (its small steps would speckle the patches' edges)
        self.only = set(only)
        self.touched = set()
        self.windows = []

    def spot(self, x0, y0, w=33, h=15):
        self.windows.append((x0, y0, w, h))
        for i in range(x0 // SLICE, (x0 + w - 1) // SLICE + 1):
            self.touched.add(i)
        return Spot(self, x0, y0, w, h)

    def room(self, name):
        x, y, r = self.z.rooms[name]
        c = self.spot(x, y)
        c.r = r
        return c

    def load(self):
        """What was saved last."""
        for i in range(self.z.w // SLICE):
            f = os.path.join(ASSETS, f"{self.z.name}_{i}.png")
            if os.path.exists(f):
                im = np.asarray(Image.open(f).convert("RGB"), np.float32)
                self.a[:, i * SLICE * C:(i + 1) * SLICE * C] = im

    def write(self):
        for i in sorted(self.touched) if self.only else range(self.z.w // SLICE):
            v = np.clip(self.a[:, i * SLICE * C:(i + 1) * SLICE * C], 0, 255).astype(np.uint8)
            fewer(v, 256).save(os.path.join(ASSETS, f"{self.z.name}_{i}.png"), optimize=True)


class Spot(Scenery):
    """A window of the world, painted in its own cells."""

    def __init__(self, s, x0, y0, w, h):
        self.s, self.x0, self.y0, self.cw, self.ch = s, x0, y0, w, h
        q = np.s_[y0 * C:(y0 + h) * C, x0 * C:(x0 + w) * C]
        self.a, self.n40, self.n150 = s.a[q], s.n40[q], s.n150[q]
        self.h, self.w = self.a.shape[:2]
        self.z = Cut(s.z.g[y0:y0 + h, x0:x0 + w])
        self.taken = np.zeros((h, w), bool)
        self.rng = np.random.default_rng(x0 * 31 + y0 * 7 + 5)
        self._grid = None

    # -------------------------------------------------------------- masks

    def soft(self, m, r):
        """A mask of the world's cells as a field 0..1 over this window, its edge at 0.5."""
        q = np.pad(m, 3, mode="edge")[self.y0:self.y0 + self.ch + 6, self.x0:self.x0 + self.cw + 6]
        return blur(up(q), r)[3 * C:-3 * C, 3 * C:-3 * C]

    def own(self, m, r):
        """The same of this window's own cells (what lies outside goes on as it is at the edge)."""
        return blur(up(np.pad(m, 3, mode="edge")), r)[3 * C:-3 * C, 3 * C:-3 * C]

    def way(self, r=14, wob=0.10, kind=FLOOR):
        """The path in here, its corners rounded. (A room is a picture for itself: its neighbours' ways are not seen.)"""
        f = self.own(self.z.g == kind, r) if hasattr(self, "r") else self.soft(self.s.z.g == kind, r)
        return f + wob * self.n40 > 0.5

    def cells(self, *rects):
        """These cells of the window (x0, y0, x1, y1), as pixels."""
        m = np.zeros((self.ch, self.cw), bool)
        for x0, y0, x1, y1 in rects:
            m[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = True
        return up(m)

    def poly(self, pts, wob=0.0, r=10):
        """The inside of a polygon (in cells, fractions allowed), with soft corners."""
        im = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(im).polygon([(x * C, y * C) for x, y in pts], fill=255)
        m = np.asarray(im) > 0
        return blur(m, r) + wob * self.n40 > 0.5 if r else m

    def disc(self, cx, cy, rx, ry=None):
        xx, yy = self.grid()
        return ((xx / C - cx) / rx) ** 2 + ((yy / C - cy) / (ry or rx)) ** 2 < 1

    # ------------------------------------------------------------ surfaces

    def ground(self, m, c, *patches):
        """A ground with patches: (from this noise on, colour), or (colour, up to this noise)."""
        self.fill(m, c)
        for a, b in patches:
            if isinstance(a, (int, float)):
                self.tint(m & (self.n150 > a), b, 1)
            else:
                self.tint(m & (self.n150 < b), a, 1)

    def floor(self, m, c, patch=None, rim=None, edge=3, inner=7, dark=0.16):
        """The path: calm, with an outline, a darker rim, and the shade of what stands around it."""
        self.ring(m, edge)
        self.fill(m, c)
        if patch:
            self.tint(m & (self.n150 > 0.57), patch, 1)
        if rim:
            self.rim(m, inner, rim, 1)
        if dark:
            self.drop(~m, m, 0, 9, dark)

    def all_cliffs(self, r, wob, on, layers, ink=INK, n=2):
        """The same for all ways of the world, also those that run along outside of this window."""
        x0, y0 = max(0, self.x0 - n), max(0, self.y0 - n)
        b = Spot(self.s, x0, y0, min(self.s.z.w, self.x0 + self.cw + n) - x0, min(self.s.z.h, self.y0 + self.ch + n) - y0)
        way = b.way(r, wob)
        x, y = (self.x0 - x0) * C, (self.y0 - y0) * C
        for h, d, c in layers:
            q = dilate(raised(way, h), d)
            for e, col in ((dilate(q, 1), ink), (q, c)):
                self.fill(e[y:y + self.h, x:x + self.w] & on, col)

    def cliffs(self, way, on, layers, ink=INK):
        """The walls of a hollow way cut into [on]: layers (height seen at the upper edge, width all around, colour), from
        the outside in."""
        for h, d, c in layers:
            q = dilate(raised(way, h), d) & on
            if ink:
                self.ring(q, 1, ink)
            self.fill(q, c)

    def plateau(self, m, colors, front, ink=INK):
        """Raised ground: the mask in the last colour, its layers around it, and at its lower edge the front."""
        n = len(colors) - 1
        for i, c in enumerate(colors[:-1]):
            k = n - i
            q = dilate(raised(m, front * k + 1, False), 3 * k)
            self.ring(q, 2 if i == 0 else 1, ink)
            self.fill(q, c)
        self.ring(m, 1, ink)
        self.fill(m, colors[-1])

    def drystone(self, band, colors, w=20, h=14, ink=(74, 58, 48)):
        """A wall of field stones all over the mask."""
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for j, y in enumerate(range(h // 2, self.h, h - 2)):
            for x in range((j % 2) * w // 2, self.w, w - 1):
                X, Y = x + self.rng.uniform(-3, 3), y + self.rng.uniform(-2, 2)
                if not band[min(self.h - 1, max(0, int(Y))), min(self.w - 1, max(0, int(X)))]:
                    continue
                a, b = w / 2 * self.rng.uniform(0.86, 1.12), h / 2 * self.rng.uniform(0.9, 1.15)
                c = colors[int(self.rng.integers(0, len(colors)))]
                d.rounded_rectangle([X - a, Y - b, X + a, Y + b], 5, fill=c, outline=ink)
                d.line([(X - a + 4, Y - b + 2), (X + a - 5, Y - b + 2)], fill=shade(c, 1.4))
        self.paste(im, self.w / 2, self.h / 2)

    # --------------------------------------------------------------- props

    def put(self, im, cx, cy, sh=0):
        """A prop with its middle at a cell (fractions allowed); nothing else will be strewn there."""
        im = im.im if isinstance(im, Pic) else im
        self.cell(im, cx, cy)
        w, h = im.size[0] / C / 2, im.size[1] / C / 2
        self.take(int(cx + 0.5 - w), int(cy + 0.5 - h), int(cx + 0.5 + w), int(cy + 0.5 + h))

    def strew(self, make, n, where=None, gap=1, jitter=0.5, wide=0, tries=40):
        """[n] small props on free cells ([where]: a mask of pixels their cells have to lie in)."""
        ok = ~self.taken if where is None else ~self.taken & where.reshape(self.ch, C, self.cw, C).all(axis=(1, 3))
        ys, xs = np.nonzero(ok)
        if not len(xs):
            return
        for _ in range(n):
            for _ in range(tries):
                i = int(self.rng.integers(0, len(xs)))
                x, y = int(xs[i]), int(ys[i])
                if self.free(x - wide, y, x + wide, y, gap) and ok[y, x - wide:x + wide + 1].all():
                    self.take(x - wide, y, x + wide, y)
                    self.cell(make(self.rng), x + (self.rng.random() - 0.5) * jitter, y + (self.rng.random() - 0.5) * jitter)
                    break

    def pebbles(self, m, n, colors=((206, 184, 146), (255, 250, 232))):
        """What makes a track of it."""
        ys, xs = np.nonzero(m[::4, ::4])
        if not len(xs):
            return
        for i in self.rng.integers(0, len(xs), n):
            x, y = int(xs[i]) * 4, int(ys[i]) * 4
            if 12 < y < self.h - 12 and 12 < x < self.w - 12 and m[y - 10:y + 11, x - 10:x + 11].all():
                r = int(self.rng.integers(1, 4))
                if r == 3:
                    self.a[y - 1:y + 3, x - 2:x + 4] = colors[0]
                    self.a[y - 1:y + 1, x - 2:x + 2] = colors[1]
                else:
                    self.a[y:y + r, x:x + r + 1] = shade(colors[0], 1.12)

    def prints(self, m, line, c=(236, 216, 178), step=0.62, from_=0.0):
        """The prints of sandals along a line of the world (cells)."""
        p = Pic(9, 15)
        p.d.ellipse([1, 0, 7, 8], fill=c)
        p.d.ellipse([2, 9, 6, 14], fill=c)
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
        for i, t in enumerate(np.arange(from_, d[-1], step)):
            x, y = np.interp(t, d, line[:, 0]), np.interp(t, d, line[:, 1])
            u = np.interp(min(d[-1], t + 0.2), d, line[:, 0]) - x, np.interp(min(d[-1], t + 0.2), d, line[:, 1]) - y
            n = math.hypot(*u) or 1
            k = 0.17 if i % 2 else -0.17
            X, Y = (x - self.x0 + 0.5 - u[1] / n * k) * C, (y - self.y0 + 0.5 + u[0] / n * k) * C
            a, b = int(X), int(Y)
            if 12 < a < self.w - 12 and 12 < b < self.h - 12 and m[b - 10:b + 11, a - 10:a + 11].all():
                self.paste(art.turned(p, math.degrees(math.atan2(u[1], u[0])) + 90), X, Y)


# ------------------------------------------------------------------ the lands

# What lies under and around the rooms: each land with its outline in the world's cells, so that every window paints its own
# piece of it and all of them join. A ground is (colour, patches ...) as in Spot.ground.
PASTURE = ((208, 192, 124), (0.60, (198, 181, 112)), ((218, 203, 138), 0.36))
MASSIF = ((172, 140, 110), (0.60, (160, 128, 100)), ((184, 152, 122), 0.36))
OASIS = ((150, 176, 92), (0.60, (138, 164, 82)), ((162, 186, 104), 0.36))
NIGHTLY = ((94, 96, 146), (0.60, (86, 88, 137)), ((103, 105, 156), 0.36))
DUNES = ((232, 196, 126), (0.60, (224, 186, 114)), ((240, 208, 142), 0.36))
REDROCK = ((178, 90, 74), (0.60, (166, 80, 68)), ((190, 102, 82), 0.36))
LIMESTONE = ((212, 194, 160), (0.60, (202, 183, 148)), ((222, 206, 174), 0.36))
MEADOWS = ((176, 190, 112), (0.60, (164, 178, 100)), ((188, 202, 124), 0.36))
SANDY = (SAND, (0.62, (228, 198, 134)), ((242, 217, 160), 0.36))

LANDS = dict(
    # the pasture around the sheepfold
    pasture=dict(ground=PASTURE, line=(176, 158, 92), at=[(6.6, 4), (7.0, -2), (44, -2), (44, 14.9), (36, 15.4), (30, 15.0), (22, 15.3), (14, 15.0), (10.5, 15.4), (8.4, 15.2), (7.4, 13), (6.7, 10), (7.6, 7.6)]),
    # the rock Masada stands on
    massif=dict(ground=MASSIF, walls=[(104, 78, 66), (128, 97, 78), (150, 118, 92)], front=4, ink=(58, 42, 38),
                at=[(42.66, -2), (79.2, -2), (78.5, 1.5), (79.4, 5), (78.3, 8.5), (79.1, 11), (77.9, 13.2), (76.3, 14.35), (74.6, 14.2), (72.9, 13.95), (71.6, 14.6), (69.8, 15.2), (67.6, 14.7), (65.6, 14.5), (63.4, 14.95), (61.2, 15.35), (59.2, 14.8),
                    (57.4, 15.25), (55, 15.5), (52.8, 15.35), (51.4, 16.05), (49.6, 15.7), (47.2, 16.3), (44.4, 15.6), (42.9, 14.4), (42.6, 10), (42.8, 6)]),
    # the town of palm trees
    oasis=dict(ground=OASIS, line=(126, 146, 78), at=[(47.6, 17.2), (48.4, 15.4), (50, 14.2), (77, 14.2), (81, 14.7), (83.6, 15.6), (84.3, 17.2), (83.9, 19.2), (83.65, 20.6), (83.6, 21.6), (83.9, 25), (83.9, 30.6), (82.6, 32), (70, 36.5), (61, 36.5), (58.6, 34.4), (54, 32.4),
                                                      (50, 31.6), (47.6, 29.4), (48.4, 25.6), (47.2, 21.4)]),
    # the valley of the shadow and all around it
    red=dict(ground=REDROCK, walls=[(112, 52, 46), (146, 70, 56)], front=7, ink=INK,
             at=[(119.3, 26), (118.7, 24), (118.66, 22.3), (118.35, 21.35), (117.75, 20.75), (117.1, 19.95), (117.0, 19.3), (118.0, 17.0), (118.9, 14.9), (121.2, 13.4), (124.4, 12.2), (127.4, 11.8), (129.9, 12.4), (131.3, 13.7), (131.8, 15.6), (144, 15.7), (157, 15.7), (160.6, 18.8), (161.9, 21.6), (160.4, 25), (162.2, 29), (160.8, 33), (161.8, 37), (118, 37)]),
    # the heights of Michmash
    lime=dict(ground=LIMESTONE, walls=[(118, 100, 88), (156, 136, 112), (190, 170, 138)], front=4, ink=(96, 80, 70),
              at=[(187, 2.2), (194, 1.6), (204, 2.1), (214, 1.4), (222, 2.0), (225.4, 4), (224.4, 8), (225.4, 11), (223.8, 14), (221.9, 15.8), (221.5, 17.4), (220.2, 18.3), (217.6, 18.95), (214.8, 18.5), (212.2, 18.9), (209.4, 18.35), (206.2, 18.85), (203.4, 18.45), (201, 18.75), (196, 18.6), (187, 18.55)]),
    # the red canyon
    canyon=dict(ground="strata", rim=(246, 186, 128), ink=(84, 30, 32),
                at=[(200.5, 20.4), (201.3, 18.0), (219, 18.0), (221.2, 15), (223.6, 12.6), (229, 10.6), (236.2, 9.6), (236.6, 14), (235.4, 19), (236.6, 24), (235.2, 30), (236.4, 37), (199.4, 37), (200.5, 33.4), (200.2, 27), (200.7, 23.6)]),
    # the valley of Elah
    meadow=dict(ground=MEADOWS, line=(148, 160, 90), at=[(236.5, 9), (238.4, 5.6), (243, 3.4), (249, 3.0), (274, 3), (274, 37), (234, 37), (235.6, 26), (236.0, 18), (236.1, 12)]),
)


def inside(c, name, front=0, wide=0):
    """Where in window [c] this land is, right up to the window's edge (with a wall [front] pixels high below it, and [wide] pixels more all around)."""
    x0, y0 = max(0, c.x0 - 1), max(0, c.y0 - 1)
    b = Spot(c.s, x0, y0, min(c.s.z.w, c.x0 + c.cw + 1) - x0, min(c.s.z.h, c.y0 + c.ch + 1) - y0)
    m = b.poly([(x - x0, y - y0) for x, y in LANDS[name]["at"]], LANDS[name].get("wob", 0.24), 12)
    if front:
        m = raised(m, front, False)
    m = dilate(m, wide)
    X, Y = (c.x0 - x0) * C, (c.y0 - y0) * C
    return m[Y:Y + c.h, X:X + c.w]


def land(c, *names):
    """Paints these lands, as far as they lie in window [c]. (What is one cell around it is looked at as well: a ledge hangs down into
    this window from the next one.)"""
    x0, y0 = max(0, c.x0 - 1), max(0, c.y0 - 1)
    b = Spot(c.s, x0, y0, min(c.s.z.w, c.x0 + c.cw + 1) - x0, min(c.s.z.h, c.y0 + c.ch + 1) - y0)
    was = b.a.copy()
    for n in names:
        a = LANDS[n]
        m = b.poly([(x - x0, y - y0) for x, y in a["at"]], a.get("wob", 0.24), 12)
        if not m.any():
            continue
        if "walls" in a:
            b.plateau(m, a["walls"] + [a["ground"][0]], a["front"], a["ink"])
        if a["ground"] == "strata":
            b.drop(m, ~m, 6, 8, 0.2)
            b.ring(m, 3, a["ink"])
            strata(b, m)
            b.rim(m, 6, a["rim"], 0.8)
        else:
            if "line" in a:
                b.ring(m, 2, a["line"])
            b.ground(m, *a["ground"])
    mine = c.a.copy()
    b.a[:] = was
    c.a[:] = mine


def night_from(c):
    """How far every place is from the night that lies over the king's camp (cells; below 0: night). Its border runs in waves just above
    the camp's own picture. Every window that has a piece of it draws it by this."""
    xx, yy = c.grid()
    X, Y = xx / C + c.x0, yy / C + c.y0
    edge = 20.60 + 0.22 * np.sin(0.93 * X + 1.1) + 0.09 * np.sin(2.3 * X + 0.6) + 0.03 * np.sin(6.1 * X)
    up_, aside = edge - Y, np.maximum(85.05 - X, X - 119.6) + 0.10 * np.sin(Y * 1.9) + 0.05 * np.sin(Y * 5.3)
    return np.where((up_ > 0) & (aside > 0), np.hypot(up_, aside), np.maximum(up_, aside))


def west_of_the_way(c):
    """The rock between the camp and the way down into the valley, as far as the night colours it."""
    xx, yy = c.grid()
    X, y = xx / C + c.x0, yy + (c.y0 - 20) * C
    return X < 119.30 + 0.12 * np.sin(y / 37) + 0.07 * np.sin(y / 13)


def dawn(c, m=None):
    """All around the king's camp it is evening, or morning: bands of colour on the ground, and then the night ([m]: only there)."""
    d = night_from(c)
    m = np.ones(d.shape, bool) if m is None else m
    for far, col in ((1.95, (226, 180, 134)), (1.25, (196, 142, 136)), (0.6, (150, 118, 146))):
        c.fill(m & (d < far), col)
    c.ground(m & (d < 0), *NIGHTLY)
    return d


def evening(c, m=None):
    """East of the dunes the sun goes down once more ([m]: only there)."""
    m = (c.grid()[1] + c.y0 * C < 15 * C) & (True if m is None else m)
    e, f = eastwards(c), dusk_height(c)
    for a, col in ((0, (226, 178, 126)), (1.4, (206, 152, 128)), (2.7, (178, 130, 132)), (3.9, (146, 114, 134))):
        c.fill((e >= a) & m, col)
    for a, col in EVENING:
        c.fill((e >= 4.9) & (f >= a) & m, col)
    c.tint((e >= 4.9) & (c.n150 > 0.60) & m, (70, 40, 80), 0.10)
    c.tint((e >= 4.9) & (c.n150 < 0.36) & m, (230, 190, 220), 0.10)


def eastwards(c):
    """How far east of the dunes' end a place is (cells): from 4.9 on it is all evening there."""
    xx, yy = c.grid()
    X, Y = xx / C + c.x0, yy / C + c.y0
    return X - 125.9 - 0.45 * np.sin(Y * 0.9) - 0.2 * np.sin(Y * 2.3 + 1) - 0.12 * np.maximum(0, 9 - Y)


def dusk_height(c):
    """How high a place lies in the evening's colours: below 0.9 the ground is as red as the rock."""
    xx, yy = c.grid()
    X = xx + (c.x0 - 130) * C
    return (13.6 - yy / C - c.y0) + 0.5 * np.sin(X / 55) + 0.3 * np.sin(X / 21 + 1)


def red_rock(c):
    """The red rock beside the dunes. Its edge is seen as long as the ground before it has another colour; then a boulder lies there."""
    land(c, "red")
    evening(c, (eastwards(c) >= 4.9) & (dusk_height(c) < 1.6))
    c.put(rock(np.random.default_rng(12), 74, 56, (170, 98, 88)), 130.0 - c.x0, 12.42)


EVENING = ((-9, (178, 90, 74)), (0.9, (190, 112, 96)), (3.0, (170, 116, 120)), (5.2, (142, 110, 134)), (7.4, (118, 100, 138)))


def country(s):
    """The land itself, from one end of the world to the other: the rooms and the ways are painted into it."""
    c = s.spot(0, 0, s.z.w, s.z.h)
    s.touched.clear()
    s.windows.clear()
    c.ground(np.ones((c.h, c.w), bool), *SANDY)
    # between Jericho and the king's camp, and behind the dunes
    e = s.spot(74, 0, 60, 24)
    x, y = e.grid()
    e.ground(x / C + 74 + 0.8 * np.sin(y / 70) + 0.4 * np.sin(y / 23) > 82, *DUNES)
    dawn(e)
    evening(e)
    for x0, w, names in ((40, 48, ("pasture", "oasis", "massif")), (114, 54, ("red",)), (184, 46, ("lime",)), (196, 46, ("canyon",)), (232, 44, ("meadow",))):
        q = s.spot(x0, 0, w, 36)
        land(q, *names)
    q = s.spot(150, 0, 44, 22)
    witch_wall(q, q.way(14, 0.12))
    c.put(art.palm(50, 9, 32.2, 225), 82.2, 18.2)                           # (it stands across the border of Jericho's screen)
    cable_car(s.spot(70, 4, 20, 16))
    # the brook of Elah flows down from the hills and on to the south
    q = s.spot(246, 0, 26, 36)
    valley_of_elah(q)
    for x, y, w, f in ((85.0, 12.4, 180, 0), (82.4, 8.0, 210, 0), (81.8, 3.2, 200, 1), (165, 21.6, 190, 0), (166, 33.6, 200, 1)):
        c.put(dune(w, int(w * 0.5), bool(f), ((246, 216, 152), (206, 164, 94), (178, 134, 70)) if 80 < x < 100 else ((246, 224, 170), (212, 176, 112), (184, 144, 84))), x, y)



def raised(m, h, up_=True):
    """The mask and the wall that is seen over (or under) it, [h] pixels high."""
    out = m.copy()
    n = 1
    while n < h:
        k = min(n, h - n)
        out |= shift(out, 0, -k if up_ else k)
        n += k
    return out


# ------------------------------------------------------------------- nature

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
    for kx, ky, dx, dy, s in ((0.74, 0.70, 0.06, 0.10, 1.0), (0.42, 0.38, 0.12, 0.17, 1.28)):
        p.poly([(cx + (x - cx) * kx - w * dx, cy + (y - cy) * ky - h * dy) for x, y in pts], shade(c, s), None)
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


def sabra(rng, g=(98, 162, 88)):
    """A prickly pear with its fruit."""
    p = Pic(84, 74)
    p.oval(14, 40, 78, 72, (0, 0, 0, 46), None)

    def pad(x, y, w, h, a, k):
        q = Pic(60, 60)
        q.oval(30 - w / 2, 30 - h / 2, 30 + w / 2, 30 + h / 2, shade(g, k))
        for i in range(-2, 3):
            for j in range(-2, 3):
                X, Y = 30 + i * w / 6 + (j % 2) * 2, 30 + j * h / 6
                if ((X - 30) / (w / 2)) ** 2 + ((Y - 30) / (h / 2)) ** 2 < 0.7:
                    q.dot(X, Y, (246, 246, 214)).dot(X + 1, Y - 1, shade(g, 0.6))
        p.paste(q.im.rotate(a, Image.NEAREST), int(x - 30), int(y - 30))

    for v in ((26, 48, 26, 34, 24, 0.86), (56, 48, 26, 34, -26, 0.92), (41, 40, 28, 38, 0, 1.0), (17, 26, 22, 28, 34, 1.06), (64, 24, 22, 28, -30, 1.1), (42, 17, 22, 28, 6, 1.16)):
        pad(*v)
    for x, y in ((6, 14), (15, 10), (36, 4), (46, 3), (68, 10), (76, 15), (29, 24)):
        p.oval(x - 3, y - 4, x + 4, y + 5, (214, 60, 74))
        p.dot(x, y - 2, (255, 190, 190))
    return p


def tree(rng, w=150, h=118, g=(120, 146, 66)):
    """The flat crown of an acacia; the trunk shows in a gap."""
    p = Pic(w + 44, h + 50)
    p.oval(34, 38, w + 28, h + 34, (0, 0, 0, 52), None)
    cx, cy = w / 2 + 18, h / 2 + 20
    q = Pic(w + 44, h + 50)
    blobs = []
    for i in range(15):
        a = i * 2 * math.pi / 15 + rng.uniform(-0.15, 0.15)
        r = 0.74 if i % 3 else 0.40
        blobs.append((cx + w * 0.40 * r / 0.74 * math.cos(a), cy + h * 0.38 * r / 0.74 * math.sin(a), rng.uniform(15, 21) * min(1, w / 120)))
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
    for c, k in ((BLACK, 7), ((132, 92, 58), 5)):
        p.line([(cx - 2, cy + 8), (cx, cy - 2), (cx - 12, cy - 12)], c, k).line([(cx, cy - 2), (cx + 12, cy - 9)], c, k)
    return p


def dune(w, h, flip=False, c=((246, 224, 170), (212, 176, 112), (184, 144, 84))):
    """A sickle of sand: its sunny back and its steep dark side."""
    p = Pic(w, h)
    out = [(w * (0.5 - 0.5 * math.cos(math.pi * i / 24)), h * 0.92 - h * 0.90 * math.sin(math.pi * i / 24) ** 0.8) for i in range(25)]
    inn = [(w * (0.5 - 0.5 * math.cos(math.pi * i / 24)), h * 0.92 - h * 0.36 * math.sin(math.pi * i / 24) ** 1.3) for i in range(25)]
    cre = [(x, y + (v - y) * 0.52) for (x, y), (_, v) in zip(out, inn)]
    p.poly(out + inn[::-1], c[0], None)
    p.poly(cre + inn[::-1], c[1], None)
    p.line(cre, c[2], 2)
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


def flower(rng, c=(240, 110, 90)):
    p = Pic(14, 16)
    p.line([(6, 8), (6, 15)], (100, 130, 60), 2)
    for a in range(5):
        p.disc(6 + 3.4 * math.cos(a * 1.257), 5 + 3.4 * math.sin(a * 1.257), 2, c, None)
    p.disc(6, 5, 1.5, (250, 214, 60), None)
    return p


# --------------------------------------------------- those few sheep (F)

def stable():
    """In Bethlehem, where Jesse's sheep are at home. Somebody has booked it, for a thousand years from now."""
    p = Pic(236, 214)
    p.d.ellipse([10, 190, 230, 212], fill=(0, 0, 0, 50))
    w = (176, 130, 82)
    p.box(18, 76, 216, 200, (92, 62, 44))                                       # inside it is dark
    for x in range(24, 214, 18):
        p.line([(x, 80), (x, 198)], (78, 50, 38), 2)
    for x in (16, 206):
        p.box(x, 72, x + 12, 202, w)
    for y, k in ((62, 1.1), (44, 1.0), (26, 0.9)):                              # the roof
        e = (y - 26) * 0.55
        p.poly([(30 - e, y), (202 + e, y), (212 + e, y + 20), (20 - e, y + 20)], shade((214, 180, 104), k))
        for x in range(int(24 - e), int(208 + e), 9):
            p.line([(x, y + 3), (x - 2, y + 18)], shade((214, 180, 104), k * 0.8))
    # the manger, with straw, and a sign at it
    for x in (70, 146):
        p.line([(x, 140), (x + 20, 196)], BLACK, 9).line([(x, 140), (x + 20, 196)], w, 7).line([(x + 20, 140), (x, 196)], BLACK, 9).line([(x + 20, 140), (x, 196)], w, 7)
    p.poly([(60, 140), (176, 140), (164, 168), (72, 168)], shade(w, 1.12))
    rng = np.random.default_rng(4)
    for i in range(44):
        x = rng.uniform(64, 172)
        p.line([(x, 146), (x + rng.uniform(-9, 9), 146 - rng.uniform(6, 20))], shade(STRAW, rng.uniform(0.8, 1.3)), 2)
    p.box(66, 146, 170, 154, w)
    q = Pic(118, 26)
    rbox(q, 0, 0, 116, 23, 3, CREAM)
    text(q, 59, 5, "reserved", RED, 2)
    p.paste(q, 60, 92)
    p.line([(76, 92), (76, 80)], BLACK, 2).line([(160, 92), (160, 80)], BLACK, 2)
    p.poly(star_points(116, 24, 23, 9, 8), GOLD)
    p.poly(star_points(116, 24, 11, 5, 8), (255, 250, 200), None)
    return p


def hay(rng, w=62):
    """A bale of straw."""
    p = Pic(w + 6, 44)
    p.d.ellipse([4, 30, w + 4, 43], fill=(0, 0, 0, 46))
    p.box(1, 10, w, 36, STRAW).poly([(1, 10), (9, 2), (w + 4, 2), (w, 10)], shade(STRAW, 1.3)).poly([(w, 10), (w + 4, 2), (w + 4, 28), (w, 36)], shade(STRAW, 0.8))
    for i in range(26):
        x, y = rng.uniform(4, w - 8), rng.uniform(13, 34)
        p.line([(x, y), (x + rng.uniform(3, 8), y + rng.uniform(-2, 2))], shade(STRAW, 0.76 if i % 2 else 1.4))
    for x in (w * 0.3, w * 0.7):
        p.line([(x, 10), (x, 36)], (150, 96, 56), 2).line([(x, 10), (x + 6, 2)], (150, 96, 56), 2)
    return p


def trough(w=96):
    """Water for the flock, hewn out of stone."""
    p = Pic(w + 8, 52)
    p.d.ellipse([4, 34, w + 6, 51], fill=(0, 0, 0, 46))
    c = (186, 180, 170)
    rbox(p, 1, 8, w, 44, 6, shade(c, 0.86))
    rbox(p, 1, 2, w, 28, 6, c)
    rbox(p, 8, 7, w - 7, 23, 5, (96, 168, 206))
    p.d.arc([20, 10, 34, 19], 200, 340, fill=(206, 236, 248), width=2)
    p.d.arc([50, 12, 66, 21], 200, 340, fill=(206, 236, 248), width=2)
    return p


def slate():
    """How many they are today."""
    p = Pic(150, 104)
    p.d.ellipse([10, 90, 140, 103], fill=(0, 0, 0, 46))
    for x in (22, 118):
        p.box(x, 60, x + 7, 96, DARKWOOD)
    p.box(3, 3, 143, 72, WOOD).box(9, 9, 137, 66, (62, 74, 68))
    text(p, 73, 15, "few sheep:", (240, 240, 226), 2)
    p.line([(60, 38), (58, 60)], (250, 250, 240), 4)                            # one stroke; the others were wiped off
    for x in (72, 84, 96):
        p.line([(x + 1, 39), (x, 59)], (84, 98, 90), 4)
    p.box(104, 60, 118, 65, (240, 240, 240))
    return p


def wanted():
    """There came a lion, and a bear, and took a lamb out of the flock (1 Samuel 17:34). Not any more."""
    p = Pic(150, 104)
    p.d.ellipse([12, 90, 142, 103], fill=(0, 0, 0, 46))
    for x in (20, 122):
        p.box(x, 66, x + 6, 97, DARKWOOD)
    p.box(3, 3, 144, 80, WOOD).box(8, 7, 139, 76, (246, 232, 196))
    text(p, 74, 11, "wanted", (90, 50, 40), 2)
    for x, c, m in ((42, (240, 190, 90), (190, 112, 44)), (106, (150, 104, 74), None)):
        if m:                                                               # the lion has a mane
            for k in range(14):
                a = k * math.pi / 7
                p.disc(x + 18 * math.cos(a), 52 + 15 * math.sin(a), 6, m)
        for k in (-1, 1):                                                   # ears
            p.disc(x + 13 * k, 39, 6, c)
        p.oval(x - 16, 36, x + 16, 68, c).oval(x - 8, 51, x + 8, 65, shade(c, 1.45))
        p.poly([(x - 4, 53), (x + 4, 53), (x, 58)], BLACK)
        p.d.arc([x - 5, 55, x + 5, 63], 20, 160, fill=BLACK)
        for k in (-1, 1):
            p.disc(x + 7 * k, 47, 2, BLACK)
        for w, col in ((5, BLACK), (3, (226, 40, 40))):                     # done
            p.line([(x - 23, 31), (x + 23, 72)], col, w).line([(x + 23, 31), (x - 23, 72)], col, w)
    return p


def pillar():
    """Where a dry wall ends at a gate."""
    p = Pic(58, 62)
    p.d.ellipse([12, 34, 57, 61], fill=(0, 0, 0, 56))
    p.d.rounded_rectangle([5, 4, 49, 49], 8, fill=(170, 154, 130), outline=(74, 58, 48), width=2)
    for x, y, a, b, k in ((8, 7, 26, 24, 1.1), (28, 7, 46, 21, 1.22), (8, 26, 23, 46, 1.2), (25, 24, 46, 46, 1.08)):
        p.d.rounded_rectangle([x, y, a, b], 5, fill=shade((186, 172, 146), k), outline=(74, 58, 48))
    return p


FOLD_GATE = ((9.5, 5.95), (9.5, 10.05))                                     # (in the world's cells)


def few_sheep(c):
    soil = (249, 237, 208)
    c.ground(np.ones((c.h, c.w), bool), *PASTURE)
    land(c, "massif")
    way = c.way(13, 0.10)
    wall = dilate(way, 26) & ~way
    c.drop(wall, ~way, 7, 11, 0.24)
    c.floor(way, soil, (243, 229, 195), (228, 208, 168))
    c.fill(wall, (112, 94, 78))
    c.drystone(wall, [(206, 194, 168), (190, 176, 150), (218, 208, 184), (178, 164, 140), (200, 180, 146)])
    c.pebbles(way, 60)
    # straw where the sheep stands
    q = Pic(200, 170)
    rng = np.random.default_rng(9)
    for i in range(54):
        a, r = rng.uniform(0, 6.3), rng.uniform(20, 78)
        x, y = 100 + r * math.cos(a), 85 + 0.8 * r * math.sin(a)
        b = rng.uniform(0, 3.2)
        q.line([(x, y), (x + 11 * math.cos(b), y + 11 * math.sin(b))], (232, 206, 130) if i % 3 else (222, 192, 112), 2)
    c.cell(q, 23, 10)
    for x, y in FOLD_GATE:
        c.put(pillar(), x - c.x0, y - c.y0)
    c.put(tree(rng, 98, 96, (146, 156, 84)), 1.25, 4.6)
    c.put(trough(), 0.9, 11.2)
    c.put(slate(), 24.2, 5.9)
    c.put(art.crook(), 21.8, 6.0)
    c.put(stable(), 30.05, 10.75)
    c.put(hay(rng), 27.9, 13.6)
    c.put(hay(rng, 52), 29.4, 13.9)
    for x, y in ((9.35, 6.5), (18.9, 6.6)):
        c.put(bush(rng, (150, 150, 84)), x, y)
    c.put(wanted(), 11.75, 5.82)
    c.take(13, 5, 17, 7)
    c.take(6, 13, 11, 14)
    out = ~dilate(way, 40)
    c.strew(lambda r: tuft(r, (158, 146, 72)), 16, out, 1)
    c.strew(lambda r: flower(r, [(240, 110, 90), (250, 250, 244), (200, 130, 220)][int(r.integers(0, 3))]), 12, out, 0)
    c.strew(lambda r: rock(r, int(r.integers(14, 26)), int(r.integers(12, 20)), (190, 178, 152)), 7, out, 1)


# ------------------------------------------------------- under the bell (U)

def merlons(c, x0, y0, x1, y1, side, stone=STONE):
    """A wall to walk on (cells, both ends included): a broad dark runner on its stones, for the king to stand out on, and
    battlements on its far side."""
    X0, Y0, X1, Y1 = x0 * C, y0 * C, (x1 + 1) * C, (y1 + 1) * C
    e = 15                                                      # the battlements stand outside the cells
    X0, Y0, X1, Y1 = X0 - (e if side == "L" else 0), Y0 - (e if side == "U" else 0), X1 + (e if side == "R" else 0), Y1 + (e if side == "D" else 0)
    w, h = int(X1 - X0), int(Y1 - Y0)
    p = Pic(w + 14, h + 14)
    lie = side in "UD"
    p.box(8, 10, w + 12, h + 12, (0, 0, 0, 70), None)
    p.box(0, 0, w, h, shade(stone, 1.12))
    a = {"R": 3, "L": e + 3, "D": 3, "U": e + 3}[side]
    wide, gold = 41, BRAID
    p.box(*((0, a, w, a + wide) if lie else (a, 0, a + wide, h)), RUNNER)
    for k in (4, wide - 4):
        p.line([(0, a + k), (w, a + k)] if lie else [(a + k, 0), (a + k, h)], gold, 2)
    n = max(3, int((w if lie else h) / 22) | 1)
    for i in range(n):
        a, b = i * (w if lie else h) / n, (i + 1) * (w if lie else h) / n
        k = shade(stone, 1.5) if i % 2 == 0 else shade(stone, 0.80)
        p.box(*{"R": (w - e, a, w, b), "L": (0, a, e, b), "D": (a, h - e, b, h), "U": (a, 0, b, e)}[side], k)
    c.paste(p, X0 + p.im.size[0] / 2, Y0 + p.im.size[1] / 2)
    c.take(int(x0) - 1, int(y0) - 1, int(x1) + 1, int(y1) + 1)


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


def mosaic(r=88, seed=2):
    """A floor of little stones, pale with age, and some of it gone."""
    W = 2 * r + 4
    p = Pic(W, W)
    x = y = r + 1
    red, blue, sand, ground_ = (226, 176, 158), (178, 194, 208), (242, 222, 178), (250, 243, 226)
    for q, c in ((r, red), (r - 7, ground_), (r - 12, blue), (r - 17, ground_), (r - 24, sand), (r - 30, ground_)):
        p.disc(x, y, q, c, None)
    b = r - 32
    for i in range(6):
        a = i * math.pi / 3
        p.poly(ribbon(curve((x, y), (x + b * 0.6 * math.cos(a - 0.5), y + b * 0.6 * math.sin(a - 0.5)), (x + b * math.cos(a), y + b * math.sin(a)), 8), [2, 7, 11, 13, 14, 12, 9, 5, 1]),
               [red, blue][i % 2], None)
    p.disc(x, y, 7, sand, None)
    g = np.array(p.im)
    yy, xx = np.mgrid[0:W, 0:W]
    g[((yy % 6 == 0) | (xx % 6 == 0)) & (g[..., 3] > 0), :3] = np.array((226, 214, 194))
    n = noise((W, W), 40, seed)
    g[(n > 0.60) & (np.hypot(xx - x, yy - y) > r * 0.45)] = 0                 # broken out
    p.im = Image.fromarray(g)
    return p


def stairs(w, h, n=6, c=(236, 224, 200)):
    p = Pic(w, h)
    for i in range(n):
        y0, y1 = i * h / n, (i + 1) * h / n
        p.d.rectangle([0, y0, w, y1], fill=shade(c, 1.02 - 0.035 * i))
        p.d.rectangle([0, y1 - 5, w, y1], fill=shade(c, 0.74 - 0.02 * i))
        p.line([(0, y0), (w, y0)], (120, 104, 88))
    return p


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


def deckchair(c1=(60, 130, 200), c2=WHITE):
    """From above, with a towel and a crown laid down on it."""
    p = Pic(64, 118)
    p.box(9, 9, 62, 114, (0, 0, 0, 46), None)
    for x in (4, 50):
        p.box(x, 3, x + 5, 108, WOOD)
    for i in range(9):
        p.d.rectangle([8, 5 + i * 11, 51, 16 + i * 11], fill=c1 if i % 2 else c2)
    p.d.rectangle([8, 5, 51, 104], outline=BLACK)
    rbox(p, 13, 8, 46, 24, 6, (250, 214, 90))
    return p


def spear_stall():
    """What he throws is sold again below."""
    p = Pic(250, 132)
    p.d.ellipse([8, 112, 244, 131], fill=(0, 0, 0, 50))
    p.box(14, 66, 236, 122, (150, 98, 58)).box(8, 58, 242, 70, (190, 134, 82))
    for x in range(26, 236, 22):
        p.line([(x, 71), (x, 121)], (126, 80, 48), 2)
    for i, x in enumerate((30, 42, 54, 66, 78)):                              # a barrel full
        p.line([(x + (i - 2) * 2, 4 + (i % 2) * 6), (54 + (i - 2) * 5, 64)], BLACK, 5).line([(x + (i - 2) * 2, 4 + (i % 2) * 6), (54 + (i - 2) * 5, 64)], (192, 128, 64), 3)
        art.pic_of(p.im).poly([(x + (i - 2) * 2 - 5, 12 + (i % 2) * 6), (x + (i - 2) * 2, (i % 2) * 6), (x + (i - 2) * 2 + 5, 12 + (i % 2) * 6)], STEEL)
    p.poly([(30, 44), (78, 44), (74, 84), (34, 84)], (176, 122, 70)).box(30, 50, 78, 54, IRON).box(32, 72, 76, 76, IRON)
    q = Pic(150, 46)
    rbox(q, 0, 0, 148, 43, 3, CREAM)
    text(q, 74, 5, "used spears", RED, 2)
    text(q, 74, 24, "like new!", (40, 32, 36), 2)
    p.paste(q, 92, 74)
    head(p, 160, 34, 13, TAN, "glad", lips="grin", beard=((60, 44, 36), "tash"))
    hat(p, 160, 34, 13, "turban", (240, 150, 60))
    p.poly([(144, 50), (176, 50), (180, 58), (140, 58)], TEAL)
    return p


def rope_posts(n, gap=52):
    """A cord on brass posts keeps the visitors back."""
    w = gap * (n - 1) + 14
    p = Pic(w, 40)
    for i in range(n - 1):
        l = curve((7 + i * gap, 9), (7 + (i + 0.5) * gap, 28), (7 + (i + 1) * gap, 9), 8)
        p.line(l, BLACK, 6).line(l, (190, 40, 60), 4)
    for i in range(n):
        x = 6 + i * gap
        p.oval(x - 6, 31, x + 7, 38, BRASS).box(x - 1, 6, x + 2, 34, BRASS).disc(x, 5, 4, GOLD)
    return p


def cable_car(c):
    """Its mast on the rock of Masada, another one down in the plain, and two ropes from one to the other."""
    top, low = (73.45, 8.82), (84.3, 14.5)                                  # (cells of the world)
    p = Pic(c.w, c.h)
    at = lambda q, dx=0, dy=0: ((q[0] - c.x0) * C + dx, (q[1] - c.y0) * C + dy)
    for k in (0, 12):
        p.d.line([at(top, 4, 26 + k), at(low, 4, 20 + k)], fill=(0, 0, 0, 36), width=4)
    for q in (top, low):
        x, y = at(q)
        for w, col in ((9, BLACK), (6, STEEL)):
            for d in (-18, 18):
                p.d.line([(x, y - 20), (x + d, y + 110)], fill=col, width=w)
        for k in range(4):
            v = 12 + 26 * k
            u = 18 * (v + 20) / 130
            p.line([(x - u, y + v), (x + u, y + v)], BLACK, 4).line([(x - u, y + v), (x + u, y + v)], STEEL, 2)
        p.box(x - 20, y - 26, x + 20, y - 14, IRON).disc(x - 12, y - 7, 7, GREY).disc(x + 12, y - 7, 7, GREY)
    for k in (0, 12):
        p.line([at(top, 0, k), at(low, 0, k)], BLACK, 4).line([at(top, 0, k), at(low, 0, k)], (90, 92, 104), 2)
    c.paste(p, c.w / 2, c.h / 2)


def puddle():
    """All that is left of the water. (Flat, and without an outline: it is nothing but wet floor.)"""
    p = Pic(96, 54)
    def blob(k):
        return [(46 + (38 + 4 * math.sin(3 * a + 1) + 3 * math.sin(2 * a)) * k * math.cos(a), 26 + (16 + 3 * math.sin(2 * a + 2) + 2 * math.sin(5 * a)) * k * math.sin(a)) for a in np.arange(0, 6.28, 0.1)]
    p.d.polygon(blob(1.16), fill=(224, 220, 206))
    p.d.polygon(blob(1.0), fill=(168, 208, 226))
    p.d.polygon([(x - 2, y + 3) for x, y in blob(0.72)], fill=(150, 196, 220))
    p.d.arc([20, 14, 62, 34], 195, 285, fill=(232, 245, 250), width=3)
    p.d.arc([58, 26, 78, 36], 20, 120, fill=(232, 245, 250), width=2)
    return p


def drain():
    """Where it has gone."""
    p = Pic(34, 34)
    p.d.ellipse([1, 1, 31, 31], fill=(214, 212, 200), outline=(180, 178, 166))
    for x, h in ((7, 6), (12, 10), (17, 11), (22, 9), (26, 5)):
        p.d.rectangle([x - 1, 16 - h, x, 16 + h], fill=(140, 146, 146))
    return p


def leaf(rng):
    p = Pic(14, 12)
    c = [(196, 146, 78), (176, 116, 62), (212, 176, 100)][int(rng.integers(0, 3))]
    p.d.polygon([(1, 6), (5, 2), (12, 5), (6, 9)], fill=c)
    p.line([(2, 6), (11, 5)], shade(c, 0.78))
    return pic_turned(p, int(rng.integers(0, 360)))


def pic_turned(p, deg):
    return art.pic_of(art.turned(p, deg))


def pool_ladder():
    """It leads down into nothing."""
    p = Pic(46, 74)
    for x in (9, 33):
        l = curve((x + (-6 if x < 20 else 6), 13), (x, -3), (x, 14), 8) + [(x, 70)]
        for w, col in ((7, BLACK), (5, STEEL)):
            p.d.line(l, fill=col, width=w, joint="curve")
        p.line([(x - 1, 12), (x - 1, 69)], WHITE)
    for y in (28, 42, 56):
        p.box(11, y, 31, y + 4, shade(STEEL, 0.9))
    return p


def rubber_ring(r=23, c=((250, 206, 60), (240, 110, 70))):
    """Somebody has forgotten it."""
    n = 2 * r + 10
    p = Pic(n, n)
    x = y = r + 2
    p.d.ellipse([x - r + 4, y - r + 7, x + r + 4, y + r + 7], fill=(0, 0, 0, 50))
    for i in range(8):
        p.d.pieslice([x - r, y - r, x + r, y + r], i * 45 + 10, i * 45 + 55, fill=c[i % 2])
    p.disc(x, y, r, None)
    p.d.arc([x - r + 4, y - r + 4, x + r - 4, y + r - 4], 200, 280, fill=(255, 246, 200), width=3)
    q = np.array(p.im)
    yy, xx = np.mgrid[0:n, 0:n]
    d = np.hypot(xx - x, yy - y)
    q[d < r * 0.46] = 0
    q[(d >= r * 0.46) & (d < r * 0.46 + 1.4)] = BLACK
    return art.pic_of(Image.fromarray(q))


def doorstep(c):
    """Between the pool of Masada and the race track at its foot: a sill, and a post on either side. (Both windows paint it.)"""
    xx, yy = c.grid()
    X, Y = xx + c.x0 * C, yy + c.y0 * C
    m = (X >= 54 * C) & (X < 57 * C) & (np.abs(Y - 15 * C + 0.5) < 6)
    c.fill(m, (222, 206, 172))
    c.fill(m & (np.abs(Y - 15 * C + 0.5) > 4.6), (150, 128, 98))
    c.fill(m & ((X - 54 * C) % 48 == 0) & (X > 54 * C), (150, 128, 98))
    for x in (53.62, 57.38):
        p = Pic(48, 50)
        p.d.rectangle([6, 9, 47, 49], fill=(0, 0, 0, 56))
        p.box(1, 1, 40, 42, shade(STONE, 0.92)).box(1, 1, 40, 36, shade(STONE, 1.25)).box(8, 7, 33, 30, shade(STONE, 1.05), (150, 128, 98, 255))
        c.paste(p, (x - c.x0) * C + 3, (15 - c.y0) * C + 4)


def under_the_bell(c):
    rng = c.rng
    c.ground(np.ones((c.h, c.w), bool), *OASIS)
    land(c, "massif")                                                       # (at its foot lie the palm trees of Jericho)
    c.strew(lambda r: crack(r, c=(130, 102, 80)), 16, None, 0, 0.2, wide=1)
    way = c.way(8, 0.02)
    upper = c.cells((-1, -1, 33, 5)) & way
    lower = c.cells((-1, 8, 33, 15)) & way
    # beyond the king's wall there is only air: the desert far below, in the haze
    yy = c.grid()[1]
    air = c.cells((0, 0, 32, 0)) & (c.grid()[0] > (1.35 + 0.15 * np.sin(yy / 9)) * C) & (c.grid()[0] < (31.95 + 0.15 * np.sin(yy / 7)) * C)
    c.fill(air, (232, 214, 184))
    for x, w in ((2, 7), (8, 9), (22, 8), (29, 6)):
        c.fill(c.disc(x, 1.1, w, 0.75) & air, (222, 198, 164))
    # the palace: its floor of flags, its low walls
    wall = dilate(upper, 24) & ~way
    c.ring(wall, 2)
    c.fill(wall, c.bricks(STONE, 32, 14, 0.80))
    c.rim(wall, 4, shade(STONE, 1.5), 0.8)
    c.ring(upper, 3)
    c.fill(upper, c.bricks((246, 236, 214), 96, 48, 0.93, 0.02))
    c.drop(~way, upper, 0, 10, 0.16)
    for x, r, sd in ((9.3, 84, 2), (18.4, 84, 5)):
        m = mosaic(r, sd)
        c.cell(m, x, 3.5)
    merlons(c, 2, 1, 30, 1, "U")
    for x in (0.9, 31.3):
        c.put(tower_square(64), x, 1.0)
    b = Pic(270, 34)                                                        # (who it is that runs there all day)
    for x in (20, 234):
        b.box(x, 22, x + 5, 33, DARKWOOD)
    rbox(b, 1, 1, 260, 24, 3, CREAM)
    text(b, 131, 6, "the king's jogging track", (150, 40, 60), 2)
    c.put(b, 12.35, -0.14)
    c.put(deckchair(), 31.42, 3.85)
    c.put(umbrella(r=30), 31.62, 2.95)
    # the rock between, seen from the cistern: layers, a niche for the bells, and what they are for
    xx, yy = c.grid()
    band = c.cells((6, 6, 32, 7)) & ~way & (xx < (32.05 + 0.25 * np.sin(yy / 9)) * C)
    top = c.cells((6, 6, 31, 6)) & (yy < 6 * C + 26)
    for a, b, q in ((6.0, 6.9, (150, 116, 90)), (6.9, 7.5, (132, 100, 80)), (7.5, 8.0, (112, 84, 70))):
        n = 5 * np.sin(c.grid()[0] / 31 + a * 7) + 3 * np.sin(c.grid()[0] / 11 + a * 3)
        c.fill(band & (yy >= a * C + n) & (yy < b * C + 20), q)
    tiles = c.checker((146, 198, 218), (168, 212, 228), 12, (126, 180, 202))
    edge = c.cells((1, 7, 29, 7)) & ~way & (yy >= 8 * C - 24) & (xx > 1.36 * C) & (xx < 29.64 * C)                    # the far wall of the pool
    c.fill(edge, tiles)
    c.fill(edge & (yy < 8 * C - 18), (242, 240, 230))
    c.fill(edge & (yy < 8 * C - 22), BLACK[:3])
    c.fill(top, c.bricks(STONE, 32, 13, 0.80))
    c.fill(top & (yy < 6 * C + 7), shade(STONE, 1.45))
    c.fill(top & (yy >= 6 * C + 24), BLACK[:3])
    c.fill(c.cells((6, 6, 6, 7)) & band & (c.grid()[0] < 6 * C + 3), BLACK[:3])
    c.put(tower_square(58), 31.2, 6.35)                                     # there the terrace ends
    q = Pic(132, 72)                                                        # the niche
    q.d.rounded_rectangle([2, 2, 128, 100], 26, fill=shade(STONE, 1.3), outline=BLACK)
    q.d.rounded_rectangle([12, 12, 118, 100], 20, fill=(84, 62, 66), outline=BLACK)
    c.put(q, 25.55, 6.62)
    s = Pic(152, 50)
    rbox(s, 1, 1, 118, 44, 4, CREAM)
    text(s, 60, 7, "room", (120, 40, 40), 2)
    text(s, 60, 25, "service", (120, 40, 40), 2)
    s.poly([(120, 12), (128, 12), (128, 4), (148, 22), (128, 41), (128, 33), (120, 33)], CREAM)
    c.put(s, 22.4, 6.9)
    for x in (9.0, 12.9):                                                   # little windows of the storerooms
        w = Pic(34, 40)
        w.d.rounded_rectangle([1, 1, 32, 60], 14, fill=shade(STONE, 1.2), outline=BLACK)
        w.d.rounded_rectangle([7, 7, 26, 60], 9, fill=(66, 50, 56), outline=BLACK)
        if x == 12.9:                                                       # somebody lives there
            for u in (12, 21):
                w.disc(u, 24, 4, (252, 240, 150)).disc(u + 1, 24, 1.5, BLACK)
        c.put(w, x, 7.0)
    c.put(stairs(4 * C, 2 * C, 7), 3.5, 6.5)
    for x in (1.86, 5.96):
        r_ = Pic(12, 2 * C + 14)
        r_.box(0, 0, 11, 2 * C + 12, shade(STONE, 1.3))
        c.paste(r_, (x + 0.14) * C, 7 * C)
    c.take(0, 0, 32, 7)
    # the cistern, where one used to swim: its walls are still tiled, but there has been no water in it for ages
    wall = dilate(lower, 30) & ~way & c.cells((0, 8, 32, 14))
    c.ring(wall, 2)
    c.fill(wall, tiles)
    c.rim(wall, 6, (242, 240, 230), 1)
    c.ring(lower, 3)
    c.fill(lower, c.bricks((243, 237, 221), 96, 96, 0.95, 0.012))
    c.tint(lower & (c.n150 > 0.57), (235, 227, 208), 1)
    for k, col in ((11, (208, 216, 212)), (15, (221, 224, 214)), (27, (226, 226, 214))):        # rings, as in a bath
        e = ~dilate(~lower, k)
        c.tint(e & ~(~dilate(~e, 3 if k == 11 else 2)), col, 1)
    c.drop(~way, lower, 0, 16, 0.14)
    for x, y, a_ in ((8.1, 9.3, 10), (19.2, 8.9, 170), (22.6, 10.6, 20)):   # cracks
        c.cell(art.turned(crack(rng, 84, 36, (224, 214, 192)), a_), x, y)
    c.cell(puddle(), 27.30, 10.62)                                          # the last of it, on its way out
    c.cell(drain(), 27.55, 9.72)
    for x, y, n, w in ((2.7, 11.15, 9, 0.9), (28.0, 8.35, 5, 0.4), (15.4, 11.2, 4, 0.7), (9.2, 11.2, 4, 0.8)):       # dry leaves, swept into the corners
        for _ in range(n):
            c.cell(leaf(rng), x + rng.uniform(-w, w), y + rng.uniform(-0.18, 0.18))
    # its visitors, behind a cord
    for i, (k, x, y) in enumerate((("guide", 15.6, 13.0), ("photo", 17.0, 13.12), ("lady", 18.4, 13.06), ("map", 19.8, 13.12), ("child", 21.0, 13.2))):
        if k != "guide":
            c.put(art.tourist(k), x, y)
    c.put(rope_posts(7), 18.1, 13.66)
    b = Pic(198, 48)                                                        # (right below the edge that he spikes with them; the strip beside
    rbox(b, 1, 1, 194, 43, 3, (238, 232, 214))                              # the visitors stays calm: there the room's title stands)
    for x in (6, 189):
        for y in (6, 38):
            b.disc(x, y, 2, IRON)
    text(b, 97, 6, "please don't", (120, 40, 40), 2)
    text(b, 97, 24, "touch the spears", (60, 36, 24), 2)
    c.put(b, 17.0, 6.92)
    c.put(spear_stall(), 5.2, 12.78)
    c.put(pool_ladder(), 19.95, 6.86)
    b = Pic(136, 48)                                                        # (Numbers 20:2 and 11)
    rbox(b, 1, 1, 130, 43, 3, (244, 248, 248)).d.rounded_rectangle([4, 4, 127, 40], 2, outline=(70, 130, 196), width=2)
    text(b, 66, 7, "no water", (196, 44, 44), 2)
    text(b, 66, 25, "call Moses", (44, 74, 120), 2)
    c.put(b, 28.45, 6.86)
    cable_car(c)                                                            # (its cabin is the game's)
    c.put(rubber_ring(), 29.85, 12.55)
    c.take(22, 7, 32, 14)
    for x, y, a, b in ((31.7, 13.2, 24, 18), (28.3, 13.7, 20, 15)):
        c.put(rock(rng, a, b, (170, 140, 112)), x, y)
    doorstep(c)


# ------------------------------------------- Jericho, the short version (J)

TAR = (62, 46, 52)               # what is written on a track


def start_line(c, x, y0, y1, k, on):
    """Two columns of squares, black and white, their middle at the left edge of column [x]; from [y0] to [y1] (pixels)."""
    xx, yy = c.grid()
    m = (xx >= x * C - k) & (xx < x * C + k) & (yy >= y0) & (yy < y1) & on
    c.ring(m, 2, TAR)
    c.fill(m, (255, 252, 244))
    c.fill(m & ((xx - x * C + 4 * k) // k + (yy - y0) // k) % 2 == 1, TAR)


def lap_board():
    """Joshua 6 has seven times around it. (A room's title may stand at the bottom: this must be seen, so it hangs above.)"""
    p = Pic(318, 74)
    p.box(8, 12, 310, 72, (0, 0, 0, 50), None)
    rbox(p, 2, 2, 306, 64, 6, (52, 56, 70)).box(8, 8, 300, 58, (28, 30, 40))
    text(p, 60, 23, "laps:", (250, 226, 90), 3)
    text(p, 134, 15, "7", (206, 80, 70), 5)
    p.line([(112, 52), (158, 15)], (250, 250, 246), 5)
    text(p, 196, 15, "3", (120, 240, 130), 5)
    q = Pic(84, 40)
    q.poly([(3, 9), (76, 2), (81, 28), (7, 36)], (224, 52, 48))
    text(q, 42, 12, "sale!", WHITE, 2)
    p.paste(q, 222, 13)
    return p


def stand(w, rng, n=2, seats=((196, 120, 80), (214, 140, 96))):
    """Benches full of people, from behind the lane."""
    h = 30 * n + 40
    p = Pic(w, h)
    skins = [SKIN, TAN, BROWN, DARK]
    cs = [RED, BLUE, GREEN, GOLD, PURPLE, TEAL, (240, 140, 60), WHITE, PINK]
    for r in range(n):
        y = 30 + r * 30
        p.d.rectangle([0, y + 6, w - 1, y + 34], fill=seats[r % 2])
        p.line([(0, y + 6), (w, y + 6)], BLACK).line([(0, y + 34), (w, y + 34)], BLACK)
        x = 16 + (r % 2) * 12
        while x < w - 12:
            if rng.random() < 0.86:
                s = skins[int(rng.integers(0, 4))]
                c = cs[int(rng.integers(0, len(cs)))]
                p.poly([(x - 11, y + 20), (x - 8, y + 6), (x + 8, y + 6), (x + 11, y + 20)], c)
                if rng.random() < 0.3:
                    for k in (-1, 1):
                        arm(p, x + k * 8, y + 9, [(k * 5, -12), (k * 4, -20)], c, s, 4)
                head(p, x, y - 3, 9, s, ["dots", "glad", "wide"][int(rng.integers(0, 3))], int(rng.integers(-1, 2)), ["smile", "grin", "sing", "o"][int(rng.integers(0, 4))],
                     hair=([(40, 32, 30), (110, 70, 40), (190, 130, 60), (230, 230, 226)][int(rng.integers(0, 4))], "cap"),
                     beard=((60, 44, 36), "full") if rng.random() < 0.3 else None)
            x += 27
    return p


def jericho(c):
    rng = c.rng
    clay = (246, 208, 170)
    c.ground(np.ones((c.h, c.w), bool), *SANDY)
    land(c, "oasis", "massif")                                              # (the town of palm trees at the foot of the rock)
    way = c.way(12, 0.03)
    c.drop(dilate(way, 12) & ~way, ~way, 5, 8, 0.2)
    c.ring(way, 15, BLACK[:3])
    c.ring(way, 13, (250, 246, 238))                                        # a kerb, white and red
    xx, yy = c.grid()
    k = dilate(way, 13) & ~way & (((xx + yy) // 34) % 2 == 0)
    c.fill(k, (222, 70, 60))
    c.floor(way, clay, (242, 200, 160), (232, 188, 148), edge=2, dark=0.10)
    # lanes around the city: whoever sees them knows how one runs here
    im = Image.new("L", (c.w, c.h), 0)
    d = ImageDraw.Draw(im)
    room = c.cells((2, 2, 30, 12))
    for e in (0.9, 2.3, 3.7):
        box = [(13 - e * 1.5) * C, (6 - e) * C, (20 + e * 1.5) * C, (9 + e) * C]
        d.rounded_rectangle(box, int((0.9 + e) * C), outline=255, width=4)
    dash = (np.arctan2(yy - 7.5 * C, (xx - 16.5 * C) * 0.55) * 24 / math.pi) % 1 < 0.62
    c.fill((np.asarray(im) > 0) & way & room & dash, (255, 246, 232))
    # the start: here the horn sounds (the room's line=15,10), from the wall straight down to the city, right under the board
    start_line(c, 15, 2 * C, 6 * C, 16, way)
    q = Pic(170, 40)
    text(q, 85, 2, "start", TAR, 5)
    c.cell(q, 12.38, 2.53)                                                  # (between two of the lines: none of them crosses it)
    # what will be left of the city: the ground plan, a market place, sherds
    city = c.cells((13, 6, 19, 8))
    c.tint(city, (232, 196, 150), 0.8)
    for x0, y0, x1, y1 in ((13.2, 6.15, 15.2, 7.0), (17.6, 6.2, 19.7, 7.2), (13.4, 7.7, 15.6, 8.8), (17.4, 7.8, 19.2, 8.8)):
        m = (xx > x0 * C) & (xx < x1 * C) & (yy > y0 * C) & (yy < y1 * C)
        c.ring(m, 4, (214, 174, 128))
        c.fill(m, (238, 204, 160))
    for i in range(44):
        x, y = rng.uniform(13.1, 19.9), rng.uniform(6.1, 8.9)
        s = Pic(16, 13)
        a = int(rng.integers(4, 13))
        s.box(1, 1, a, int(a * 0.7) + 1, shade((220, 182, 128), rng.uniform(0.85, 1.2)), (150, 112, 78))
        c.paste(art.turned(s, int(rng.integers(0, 180))), x * C, y * C)
    # around it: the town of palm trees (Deuteronomy 34:3), the stands, the priests in their lane
    c.put(stand(int(2.6 * C), rng, 1), 8.35, 0.25)
    c.put(stand(int(5.4 * C), rng, 1), 25.65, 0.25)
    c.put(lap_board(), 16.55, 0.28)
    lane = c.poly([(0.7, 12.95), (10.15, 12.95), (10.45, 14.9), (0.4, 14.9)], 0, 6)
    c.ring(lane, 2)
    c.fill(lane, (226, 214, 196))
    c.fill(lane & (yy > 14.62 * C), (250, 214, 60))
    c.fill(lane & (yy > 14.62 * C) & ((xx - yy) // 16 % 2 == 0), (50, 46, 50))
    for i in range(7):
        if i % 2:                                                           # (the others are the game's: they blow)
            c.put(art.priest(0), 1.0 + i * 1.3, 13.4)
    for x, y, r in ((19.0, 13.9, 44), (30.6, 13.6, 52), (0.6, 5.5, 44), (32.2, 3.2, 50), (32.3, 10.4, 44), (0.5, 9.6, 40)):
        c.put(art.palm(r, 9, x, int(x * 7)), x, y)
    c.take(0, 13, 10, 14)
    c.take(21, 12, 24, 14)
    doorstep(c)
    out = ~dilate(way, 40)
    c.strew(lambda r: tuft(r, (106, 140, 62)), 14, out, 1)
    c.strew(lambda r: flower(r, [(250, 250, 244), (240, 110, 90)][int(r.integers(0, 2))]), 10, out, 0)


# ------------------------------------------------- don't wake Abner (A)

NIGHT_FLOOR = (190, 193, 226)


def log_tops(c, band, w=19, col=(150, 108, 72)):
    """A palisade, seen from above: one round trunk beside the other."""
    im = Image.new("RGBA", (c.w, c.h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y in range((w // 2 - c.y0 * C) % w - w, c.h + w, w):                 # (the same rows, and the same logs, in every picture)
        for x in range((w // 2 - c.x0 * C) % w - w, c.w + w, w):
            if band[min(max(y, 0), c.h - 1), min(max(x, 0), c.w - 1)]:
                k = shade(col, 0.85 + 0.3 * (((x + c.x0 * C) * 7919 + (y + c.y0 * C) * 104729) % 997) / 997)
                r = w / 2 + 1
                d.ellipse([x - r, y - r, x + r, y + r], fill=shade(k, 0.7), outline=(20, 18, 34))
                d.ellipse([x - r + 3, y - r + 2, x + r - 4, y + r - 5], fill=k)
                d.ellipse([x - 3, y - 4, x + 2, y + 1], outline=shade(k, 0.75))
    c.paste(im, c.w / 2, c.h / 2)


def tent(w=250, h=130, c=(74, 58, 54), stripes=((196, 170, 130), (150, 56, 50))):
    """A long tent of goat hair, seen from above, open at its lower side."""
    p = Pic(w + 40, h + 40)
    x0, y0, x1, y1 = 20, 14, w + 20, h + 14
    p.poly([(x0 + 8, y0 + 12), (x1 + 12, y0 + 12), (x1 + 14, y1 + 14), (x0 + 6, y1 + 14)], (0, 0, 0, 50), None)
    n = max(2, w // 80)
    for i in range(n + 1):                                                  # ropes
        x = x0 + i * w / n
        for a, b in ((y0, y0 - 13), (y1, y1 + 20)):
            p.line([(x, a), (x + (i - n / 2) * 5, b)], (110, 84, 56), 2)
            p.disc(x + (i - n / 2) * 5, b, 2, (90, 60, 40))
    top, low = [], []                                                       # the cloth hangs between its poles
    for i in range(41):
        x = x0 + w * i / 40
        sag = abs(math.sin(math.pi * n * i / 40))
        top.append((x, y0 + 5 * sag))
        low.append((x, y1 - 9 * sag))
    p.poly(top + low[::-1], c)
    for k, col in ((0.16, stripes[0]), (0.24, stripes[1]), (0.32, stripes[0]), (0.70, stripes[0]), (0.78, stripes[1]), (0.86, stripes[0])):
        p.line([(tx, ty + (ly - ty) * k) for (tx, ty), (_, ly) in zip(top, low)], col, 4)
    p.line([(tx, ty + (ly - ty) * 0.5) for (tx, ty), (_, ly) in zip(top, low)], shade(c, 1.5), 2)
    for i in range(n + 1):
        x = x0 + i * w / n
        for k in (0.5, 0.98):
            p.disc(x, y0 + (y1 - y0) * k, 4, (176, 124, 70))
    p.line(top, BLACK).line(low, BLACK)
    return p


def pup_tents(rng, n, colors):
    """The soldiers' tents side by side, each with its ridge, a pair of feet, and sandals in front."""
    w = 112
    p = Pic(n * w + 8, 100)
    for i in range(n):
        x, c = i * w + 4, colors[i % len(colors)]
        p.poly([(x + 8, 16), (x + w + 2, 16), (x + w + 2, 94), (x + 8, 94)], (0, 0, 0, 56), None)
        p.poly([(x + 2, 12), (x + w / 2, 4), (x + w / 2, 74), (x + 2, 82)], shade(c, 1.18))
        p.poly([(x + w - 4, 12), (x + w / 2, 4), (x + w / 2, 74), (x + w - 4, 82)], shade(c, 0.82))
        for k in (0.25, 0.5, 0.75):
            p.line([(x + 2, 12 + 70 * k), (x + w / 2, 4 + 70 * k)], shade(c, 1.0)).line([(x + w - 4, 12 + 70 * k), (x + w / 2, 4 + 70 * k)], shade(c, 0.7))
        p.poly([(x + w / 2, 74), (x + w * 0.30, 80), (x + w * 0.70, 80)], (40, 34, 50))
        if i % 3 != 1:                                                      # somebody is too long for it
            for k in (-1, 1):
                u = x + w / 2 + k * 9
                rbox(p, u - 6, 76, u + 6, 94, 5, TAN)
                for t in (-4, -1, 2, 5):
                    p.d.ellipse([u + t - 2, 90, u + t + 1, 95], fill=TAN, outline=BLACK)
        else:
            for k in (-1, 1):
                p.oval(x + w / 2 + k * 8 - 5, 80, x + w / 2 + k * 8 + 5, 95, (150, 100, 60)).line([(x + w / 2 + k * 8 - 4, 86), (x + w / 2 + k * 8 + 4, 86)], (90, 56, 36), 2)
    return p


def bedroll(rng, c, hair, cap=None):
    """A soldier in his blanket, from above, his head at the top."""
    p = Pic(56, 112)
    p.box(8, 12, 54, 110, (0, 0, 0, 50), None)
    p.box(3, 4, 46, 104, (176, 150, 110))
    p.oval(9, 6, 40, 32, (240, 236, 224))
    p.oval(14, 9, 35, 33, hair)
    if cap:
        p.poly([(13, 20), (24, 4), (36, 20)], cap)
        p.disc(24, 5, 4, WHITE)
    b = rng.uniform(-2, 2)
    p.poly([(4, 30), (45, 30 + b), (47, 102), (2, 102)], c)
    p.d.rectangle([5, 31, 44, 39], fill=shade(c, 1.4))
    p.line(curve((12, 50), (26, 60), (20, 92), 8), shade(c, 0.72), 2)
    return p


def lost_property():
    """What people leave lying about: here, slings."""
    p = Pic(150, 136)
    p.d.ellipse([8, 118, 142, 135], fill=(0, 0, 0, 56))
    for x in (20, 124):
        p.box(x, 30, x + 6, 96, DARKWOOD)
    q = Pic(132, 46)
    rbox(q, 1, 1, 128, 42, 4, CREAM)
    text(q, 65, 5, "lost", (60, 40, 40), 2)
    text(q, 65, 23, "property", (60, 40, 40), 2)
    p.paste(q, 10, 0)
    p.box(14, 84, 136, 126, (176, 124, 74)).box(8, 76, 142, 88, (206, 152, 96))
    for x in range(28, 134, 18):
        p.line([(x, 90), (x, 125)], (130, 86, 52), 2)
    rope(p, [(30, 78), (24, 60), (42, 58), (44, 78)], (150, 100, 60), 4)     # a sling, a helmet, a boot, one more sling
    p.oval(26, 70, 46, 82, (150, 98, 56))
    p.d.chord([56, 54, 84, 94], 180, 360, fill=STEEL, outline=BLACK)
    p.box(54, 72, 86, 77, shade(STEEL, 0.8))
    p.poly([(94, 56), (106, 56), (107, 68), (122, 72), (122, 79), (94, 79)], RED).box(93, 53, 107, 59, WHITE)
    return p


def wagon(w=150, h=100):
    """A cart from above: part of the ring around the king (1 Samuel 26:5)."""
    p = Pic(w + 8, h + 8)
    p.box(9, 12, w + 6, h + 4, (0, 0, 0, 56), None)
    for x in (22, w - 44):
        for y in (0, h - 14):
            p.box(x, y, x + 26, y + 13, (92, 62, 42))
    p.box(4, 9, w, h - 10, (164, 112, 66))
    for y in range(20, h - 14, 13):
        p.line([(5, y), (w - 1, y)], (120, 78, 46), 2)
    for x, y, c in ((16, 18, (206, 170, 110)), (52, 16, (190, 150, 96)), (88, 20, (214, 184, 124)), (30, 48, (200, 160, 104)), (70, 50, (210, 176, 116)), (108, 46, (194, 154, 98))):
        if x + 32 < w and y + 30 < h:
            p.oval(x, y, x + 34, y + 30, c).line([(x + 10, y + 6), (x + 22, y + 10)], shade(c, 0.7), 2)
            p.disc(x + 17, y + 7, 3, shade(c, 0.6))
    return p


def jug():
    """The king's water jug, which will be missed tomorrow."""
    p = Pic(44, 60)
    p.d.ellipse([4, 46, 42, 59], fill=(0, 0, 0, 60))
    p.poly([(14, 12), (28, 12), (36, 28), (32, 50), (10, 50), (6, 28)], (120, 170, 200))
    p.box(12, 5, 30, 13, (150, 196, 220))
    p.d.arc([26, 12, 42, 34], 270, 90, fill=BLACK, width=5)
    p.d.arc([27, 13, 41, 33], 270, 90, fill=(120, 170, 200), width=3)
    p.line([(12, 26), (12, 42)], (200, 230, 244), 3)
    return p


def dont_wake_abner(c):
    rng, n = c.rng, art.night
    dunes = c.a.copy()
    c.ground(np.ones((c.h, c.w), bool), *NIGHTLY)
    c.strew(lambda r: ripples(r, int(r.integers(2, 4)), int(r.integers(50, 80)), (112, 114, 166)), 10, None, 0, wide=1)
    way = c.way(12, 0.08)
    b = Spot(c.s, c.x0 - 2, c.y0, 6, c.ch)                                  # (the way in runs along its corner: the palisade goes with it)
    m = b.way(12, 0.08)
    here = c.cells((0, 7, 1, 13))
    near, logs, line = (np.pad(q[:, 2 * C:], ((0, 0), (0, c.w - 4 * C))) & here for q in (m, dilate(m, 24), dilate(m, 3)))
    ring = (dilate(way, 24) | logs) & ~way & ~near
    c.drop(ring, ~way, 6, 9, 0.25)
    c.fill(ring, (70, 70, 112))
    log_tops(c, ring, 19, (118, 106, 124))
    c.floor(way | near, NIGHT_FLOOR, (180, 183, 218), (156, 159, 204), dark=0.2)
    c.fill(line & ~way & ~near, BLACK[:3])
    c.pebbles(way, 50, ((164, 166, 206), (226, 228, 246)))
    # the camp lies at the foot of the rocks: behind them it goes down into the valley
    xx, yy = c.grid()
    rock_ = inside(c, "red", 15, 6)                                         # (at the top it is the foot of the red rock, which the dunes' picture has)
    m = (xx > (32.42 + 0.10 * np.sin(yy / 31) + 0.06 * np.sin(yy / 11)) * C) & ((yy > 1.5 * C) | rock_)
    c.ring(m, 3, (30, 16, 40))
    c.fill(m, (92, 50, 82))
    # what stands in the middle: two rows of tents, and between them the runway
    cols = [(196, 166, 120), (170, 90, 80), (120, 140, 110), (180, 150, 200)]
    for y0 in (4, 8):
        block = c.cells((6, y0, 12, y0 + 1))
        c.fill(dilate(block, 5), (78, 78, 122))
        c.put(n(pup_tents(rng, 3, cols[:3] if y0 == 4 else cols[1:])), 9.0, y0 + 0.52)
    # the ring of carts around the king
    c.put(n(wagon(146, 100)), 18.0, 8.5)
    c.put(n(lost_property()), 18.65, 3.75)
    # Abner's chair stays where it is, also when he is gone
    c.put(n(art.chair()), 31.35, 8.95)
    # the king, his spear stuck in the ground at his bolster, and the jug of water beside it
    s = Pic(16, 118)
    s.d.ellipse([0, 100, 15, 112], fill=(0, 0, 0, 70))
    s.box(5, 0, 9, 104, (192, 128, 64)).box(3, 4, 11, 12, (220, 60, 50))
    c.take(17, 11, 23, 14)
    c.cell(n(s), 17.35, 11.7)
    c.cell(n(jug()), 17.95, 13.55)
    # and all his men
    hairs = [(60, 44, 36), (120, 76, 44), (40, 32, 34), (170, 120, 70)]
    for i in range(6):
        c.put(n(bedroll(rng, [BLUE, (150, 60, 60), OLIVE, TEAL, PURPLE, (190, 130, 60)][i], hairs[i % 4], (90, 130, 210) if i in (1, 4) else None)), 24.8 + 1.40 * i, 12.35 + 0.35 * (i % 2))
    for i in range(4):
        c.put(n(bedroll(rng, [TEAL, (150, 60, 60), BLUE, OLIVE][i], hairs[(i + 1) % 4], (200, 90, 90) if i == 2 else None)), 26.7 + 1.5 * i, 2.15 + 0.3 * (i % 2))
    for i in range(5):                                                      # shields and spears, stacked
        q = Pic(44, 44)
        q.disc(21, 21, 19, (226, 186, 70)).disc(21, 21, 14, [RED, BLUE, GREEN][i % 3]).disc(21, 21, 5, (226, 186, 70))
        c.put(n(q), 1.4 + i * 1.1, 13.75)
    c.put(n(tent(300, 74, (92, 70, 66))), 11.6, 14.15)
    c.cell(n(do_not_disturb()), 7.1, 5.35)
    out = ~dilate(way, 34)
    c.strew(lambda r: tuft(r, (104, 110, 130)), 8, out, 1)
    # in the upper right corner the foot of the red rock comes down from the dunes
    foot = dilate(rock_, 2) & (yy < 1.5 * C)
    c.a[foot] = dunes[foot]


def do_not_disturb():
    p = Pic(96, 62)
    p.line([(48, 0), (30, 14), (66, 14), (48, 0)], BLACK, 2)
    rbox(p, 1, 12, 92, 56, 4, (250, 246, 226))
    text(p, 47, 17, "do not", (190, 40, 40), 2)
    text(p, 47, 36, "disturb", (190, 40, 40), 2)
    return p


# ------------------------------------------ the valley of the shadow (V)

DEEP = [(206, 116, 92), (158, 74, 64), (122, 54, 54), (86, 38, 46)]          # its walls, from the outside in


WALLS = ((62, 26), (48, 20), (32, 14), (15, 8))                              # how high they are at the upper edge, how wide all around


def skull():
    """A long horned skull in the sand."""
    p = Pic(64, 48)
    b = (244, 238, 222)
    for k in (-1, 1):
        a = curve((32 + 8 * k, 14), (32 + 26 * k, 18), (32 + 27 * k, 2), 10)
        p.poly(ribbon(a, [9 - 0.7 * j for j in range(11)]), (206, 190, 160))
    p.poly([(21, 10), (43, 10), (44, 22), (38, 30), (37, 42), (32, 45), (27, 42), (26, 30), (20, 22)], b)
    p.oval(22, 17, 29, 25, (60, 48, 44)).oval(35, 17, 42, 25, (60, 48, 44))
    p.oval(28, 36, 31, 41, (60, 48, 44), None).oval(33, 36, 36, 41, (60, 48, 44), None)
    p.line([(32, 12), (31, 24)], shade(b, 0.8))
    return p


def camel_bones():
    """It lay down to rest, some time ago: one still sees the two humps in its back."""
    p = Pic(190, 104)
    b = (246, 240, 224)
    p.d.ellipse([6, 70, 184, 100], fill=(0, 0, 0, 46))
    back = [(18, 62), (34, 50), (48, 34), (62, 30), (76, 44), (88, 44), (102, 30), (116, 34), (130, 52), (148, 60)]
    for x0, y0 in back[1:9]:
        for w, c in ((7, BLACK), (4, b)):
            p.line(curve((x0, y0), (x0 + 12, y0 + 24), (x0 - 2, 88), 8), c, w)
    for w, c in ((13, BLACK), (10, b)):
        p.d.line(back, fill=c, width=w, joint="curve")
    for x, y in back:
        p.disc(x, y, 6, b)
    for w, c in ((9, BLACK), (6, b)):
        p.d.line([(20, 62), (10, 48), (14, 30)], fill=c, width=w, joint="curve")
        p.line([(140, 58), (158, 84), (176, 88)], c, w - 1).line([(44, 50), (30, 84), (12, 90)], c, w - 1)
    p.poly([(4, 14), (16, 8), (30, 14), (34, 24), (24, 30), (8, 28), (0, 22)], b).oval(16, 13, 23, 20, (60, 48, 44))
    p.line([(2, 24), (12, 25)], BLACK)
    return p


def laid_table():
    """A white cloth, two candles, a roast, and one chair."""
    p = Pic(250, 150)
    p.d.ellipse([14, 126, 238, 149], fill=(0, 0, 0, 70))
    p.poly([(28, 44), (222, 44), (240, 100), (10, 100)], (252, 250, 244))
    p.poly([(10, 100), (240, 100), (236, 134), (222, 124), (206, 136), (188, 124), (170, 136), (150, 124), (130, 136), (110, 124), (90, 136), (70, 124), (50, 136), (30, 124), (14, 134)], (232, 228, 222))
    for x in range(24, 236, 24):                                            # a red border
        p.poly([(x, 104), (x + 8, 110), (x, 116), (x - 8, 110)], (214, 60, 70), None)
    for x in (62, 188):                                                     # candles (their flames are the game's)
        p.oval(x - 11, 58, x + 11, 66, GOLD).box(x - 3, 32, x + 3, 60, (250, 246, 230)).box(x - 5, 56, x + 5, 62, GOLD)
    p.oval(92, 54, 158, 84, (214, 218, 226)).oval(98, 57, 152, 80, (236, 238, 242))
    p.d.ellipse([104, 46, 148, 76], fill=(196, 116, 56), outline=BLACK)
    p.poly([(144, 56), (164, 46), (168, 52), (148, 66)], (196, 116, 56)).disc(168, 48, 5, WHITE).disc(164, 44, 4, WHITE)
    p.line(curve((112, 54), (124, 47), (138, 52), 6), (240, 170, 100), 2)
    for x, y, c in ((98, 76, (110, 170, 80)), (110, 80, (230, 90, 70)), (142, 80, (110, 170, 80)), (152, 76, (250, 200, 80))):
        p.disc(x, y, 4, c)
    p.oval(28, 70, 62, 90, (240, 240, 244)).oval(34, 73, 56, 86, (250, 250, 252))
    p.line([(24, 72), (22, 92)], IRON, 3).line([(68, 72), (70, 92)], IRON, 3)
    return p


def rod_and_staff():
    """They comfort me (Psalm 23:4): and here one leaves them, like umbrellas."""
    p = Pic(92, 128)
    p.d.ellipse([10, 108, 84, 127], fill=(0, 0, 0, 70))
    w = [(52, 70), (56, 30), (58, 12), (68, 5), (78, 12), (76, 26)]         # the staff has a crook, the rod a knob
    for k, c in ((9, BLACK), (6, (196, 144, 84))):
        p.d.line(w, fill=c, width=k, joint="curve")
        p.line([(40, 72), (28, 14)], c, k)
    p.disc(27, 12, 8, (166, 110, 62))
    p.poly([(14, 62), (78, 62), (72, 116), (20, 116)], (150, 100, 66)).oval(12, 54, 80, 70, (96, 62, 46))
    for y in (76, 108):
        p.line([(16, y), (76, y)], BLACK, 5).line([(16, y), (76, y)], BRASS, 3)
    p.line([(52, 66), (54, 44)], BLACK, 9).line([(52, 66), (54, 44)], (196, 144, 84), 6).line([(40, 66), (35, 44)], BLACK, 9).line([(40, 66), (35, 44)], (196, 144, 84), 6)
    q = Pic(76, 42)
    rbox(q, 0, 0, 73, 38, 3, CREAM)
    text(q, 37, 4, "rod &", (90, 50, 50), 2)
    text(q, 37, 21, "staff", (90, 50, 50), 2)
    p.paste(q, 9, 74)
    return p


def shadow_sign():
    p = board(["thou art", "with me"], c=(196, 160, 130), posts=22)
    return p


def valley(c):
    rng = c.rng
    beside = c.a[:, :C].copy()                                              # (the way down runs along its left side)
    c.ground(np.ones((c.h, c.w), bool), *REDROCK)
    c.strew(lambda r: crack(r, c=(130, 60, 54)), 20, None, 0, 0.2, wide=1)
    way = c.way(11, 0.10)
    # high walls on both sides: the way lies deep, and most of it in the shadow
    c.all_cliffs(11, 0.10, np.ones_like(way), [(h, d, col) for (h, d), col in zip(WALLS, DEEP)], (56, 26, 32))
    c.floor(way, (240, 206, 188), (232, 196, 178), (206, 160, 146), dark=0.0)
    # it begins at the corner of the rock and falls aslant into the hall, not along a cell's edge
    xx, yy = c.grid()
    gorge = way & c.cells((11, 0, 32, 14)) & (xx - 11 * C > 0.95 * (yy - 6 * C) + 7 * np.sin(yy / 13) + 4 * np.sin(yy / 5.5))
    c.fill(gorge, (222, 186, 176))
    c.tint(gorge & (c.n150 > 0.57), (212, 175, 166), 1)
    c.tint(gorge & dilate(~way, 7), (186, 142, 138), 1)
    # the shadow of the wall above it lies in it, in two bands
    e = 6 * np.sin(xx / 60) + 4 * np.sin(xx / 23)
    for k, q in ((0.52, 0.10), (0.24, 0.12)):
        c.tint(gorge & c.cells((10, 6, 28, 7)) & (yy < (6 + k) * C + e), (90, 50, 80), q)
    c.drop(~way, way, 0, 13, 0.22)
    c.pebbles(way, 60, ((206, 166, 150), (252, 232, 220)))
    c.a[:, :C] = beside
    witch_wall(c, way)
    # the watch's gatepost with its bell
    q = Pic(86, 150)
    q.box(10, 12, 84, 148, (0, 0, 0, 60), None)
    q.box(2, 2, 74, 138, (150, 112, 96)).box(12, 14, 64, 126, (70, 44, 50))
    for y in range(20, 138, 18):
        q.line([(3, y), (11, y)], (112, 78, 70)).line([(65, y), (73, y)], (112, 78, 70))
    q.poly([(-2, 12), (38, -12), (78, 12)], (186, 146, 124))
    c.put(q, 0.95, 6.75)
    # on the heights above it, in the presence of mine enemies (verse 5)
    c.put(laid_table(), 17.3, 11.6)
    for k, x, y in ((0, 13.1, 11.2), (3, 14.0, 13.3), (1, 21.4, 11.0), (2, 22.6, 13.0)):
        if k != 1:
            c.put(art.enemy(k), x, y)
    c.take(20, 10, 22, 12)
    c.put(camel_bones(), 15.5, 3.35)
    c.put(skull(), 20.9, 4.1)
    c.put(shadow_sign(), 20.35, 2.2)
    c.put(rod_and_staff(), 23.0, 2.95)
    c.put(rock(rng, 70, 56, (170, 88, 74)), 12.6, 2.6)
    c.put(rock(rng, 60, 46, (170, 88, 74)), 26.2, 12.9)
    c.put(rock(rng, 84, 62, (170, 88, 74)), 30.3, 10.0)
    c.put(sabra(rng, (106, 140, 92)), 30.9, 3.0)
    # his rock at the end of it
    q = Pic(130, 132)
    q.oval(6, 20, 126, 130, (0, 0, 0, 60), None)
    q.poly([(14, 30), (44, 6), (92, 8), (118, 40), (114, 96), (82, 122), (34, 118), (8, 80)], (120, 62, 58))
    q.poly([(22, 32), (48, 13), (88, 15), (108, 42), (104, 86), (78, 106), (40, 103), (18, 74)], (164, 92, 78), None)
    q.poly([(34, 34), (54, 21), (82, 24), (92, 44), (84, 70), (52, 74), (32, 58)], (190, 114, 92), None)
    c.put(q, 29.6, 6.6)
    out = ~dilate(way, 70)
    for x, y, a, b in ((24.9, 10.3, 30, 24), (24.2, 13.3, 22, 18), (27.4, 11.1, 24, 18), (28.3, 13.9, 20, 16), (31.6, 12.0, 22, 18), (14.5, 4.6, 26, 20), (18.5, 0.8, 20, 16), (30.3, 0.7, 24, 18), (12.0, 9.3, 18, 15)):
        c.put(rock(rng, a, b, (170, 88, 74)), x, y)
    c.strew(lambda r: tuft(r, (120, 92, 56)), 11, out, 1)


# ------------------------------------------ why have you disturbed me? (E)

HOUSE, BOARDS = (66, 52, 82), (184, 170, 202)


def potion(c, h=30, w=20, label=None):
    p = Pic(w + 4, h + 10)
    p.poly([(w * 0.35, 4), (w * 0.65, 4), (w * 0.65, 12), (w, 22), (w, h + 4), (w - 3, h + 7), (4, h + 7), (1, h + 4), (1, 22), (w * 0.35, 12)], shade(c, 1.25))
    p.d.polygon([(2, 24), (w - 1, 24), (w - 1, h + 3), (w - 4, h + 6), (5, h + 6), (2, h + 3)], fill=c)
    p.box(w * 0.3, 0, w * 0.7, 5, (170, 120, 80))
    p.line([(5, 26), (5, h)], shade(c, 1.7), 2)
    return p


def witch_shelf(w, rng, label):
    """Jars, books, a skull; and one label for those who can read."""
    p = Pic(w, 86)
    p.box(0, 0, w - 1, 84, (92, 66, 60))
    p.d.rectangle([4, 4, w - 5, 80], fill=(48, 36, 52))
    for y in (40, 78):
        p.box(2, y, w - 3, y + 5, (142, 98, 72))
    x = 8
    while x < w - 26:
        k = int(rng.integers(0, 5))
        if k < 2:
            q = potion([(120, 220, 90), (220, 90, 160), (90, 170, 230), (240, 180, 60)][int(rng.integers(0, 4))], int(rng.integers(22, 28)), 18)
            p.paste(q, x, 41 - q.im.height + 1)
            x += 23
        elif k == 2:
            for j in range(3):
                h = int(rng.integers(20, 30))
                p.box(x, 40 - h, x + 7, 39, [(170, 60, 60), (70, 110, 160), (90, 140, 80)][j])
                x += 8
            x += 4
        elif k == 3:
            p.oval(x, 18, x + 20, 38, (236, 230, 214)).box(x + 5, 32, x + 15, 40, (236, 230, 214)).disc(x + 6, 27, 3, BLACK).disc(x + 14, 27, 3, BLACK)
            x += 26
        else:
            p.box(x, 20, x + 16, 39, (170, 190, 180)).disc(x + 6, 28, 3, WHITE).dot(x + 6, 28, BLACK).disc(x + 11, 33, 3, WHITE).dot(x + 11, 33, BLACK)
            x += 21
    n = art.text_width(label.upper(), 2) + 10
    q = Pic(n, 24)
    rbox(q, 0, 0, n - 2, 21, 2, CREAM)
    text(q, n / 2, 4, label, (70, 40, 70), 2)
    p.paste(q, 8, 52)
    x = n + 14
    while x < w - 24:
        q = potion([(120, 220, 90), (220, 90, 160), (90, 170, 230), (240, 180, 60)][int(rng.integers(0, 4))], int(rng.integers(18, 24)), 18)
        p.paste(q, x, 79 - q.im.height + 1)
        x += 23
    return p


def magic_circle(r=76):
    """Chalk on the boards."""
    p = Pic(2 * r + 6, 2 * r + 6)
    x = y = r + 2
    c = (240, 226, 252)
    for q, w in ((r, 3), (r - 14, 2)):
        p.d.ellipse([x - q, y - q, x + q, y + q], outline=c, width=w)
    pts = [(x + (r - 14) * math.cos(-math.pi / 2 + i * 4 * math.pi / 5), y + (r - 14) * math.sin(-math.pi / 2 + i * 4 * math.pi / 5)) for i in range(6)]
    p.d.line(pts, fill=c, width=2)
    for i in range(10):
        a = i * math.pi / 5 + 0.3
        u, v = x + (r - 7) * math.cos(a), y + (r - 7) * math.sin(a)
        if i % 2:
            p.disc(u, v, 2.4, c, None)
        else:
            p.d.arc([u - 4, v - 4, u + 4, v + 4], 40, 280, fill=c, width=2)
    return p


def cauldron(w=276, h=140):
    """As big as a bath. The fire under it is green."""
    p = Pic(w + 8, h + 14)
    p.d.ellipse([4, 24, w + 6, h + 12], fill=(0, 0, 0, 80))
    rng = np.random.default_rng(6)
    for i in range(26):                                                     # flames lick up all around
        a = i * 2 * math.pi / 26
        x, y = w / 2 + 2 + (w / 2 - 14) * math.cos(a), h / 2 + 6 + (h / 2 - 14) * math.sin(a)
        r = rng.uniform(9, 16)
        p.poly([(x - 8, y + 5), (x + 8, y + 5), (x + 13 * math.cos(a) + rng.uniform(-3, 3), y + r * math.sin(a) - 6)], (110, 220, 90), None)
        p.poly([(x - 4, y + 3), (x + 4, y + 3), (x + 7 * math.cos(a), y + 0.5 * r * math.sin(a) - 4)], (220, 255, 150), None)
    p.oval(14, 12, w - 12, h - 4, (44, 42, 56)).oval(20, 14, w - 18, h - 14, (84, 82, 100)).oval(34, 26, w - 32, h - 24, (40, 60, 44))
    p.oval(38, 30, w - 36, h - 26, (104, 186, 76))
    p.d.arc([24, 18, w - 22, h - 18], 190, 260, fill=(170, 170, 190), width=3)
    for x in (20, w - 26):
        p.d.ellipse([x - 8, h / 2 - 14, x + 12, h / 2 + 14], outline=BLACK, width=7)
        p.d.ellipse([x - 7, h / 2 - 13, x + 11, h / 2 + 13], outline=(120, 118, 136), width=4)
    return p


def brooms():
    """Where her guests park. (No wider than the wall is thick: beside it the darkness begins.)"""
    p = Pic(80, 172)
    rbox(p, 20, 0, 58, 38, 5, (56, 104, 206))
    p.d.rounded_rectangle([23, 3, 55, 35], 3, outline=WHITE, width=2)
    text(p, 40, 8, "P", WHITE, 3)
    rbox(p, 3, 42, 77, 62, 3, (250, 250, 244))
    text(p, 40, 46, "brooms", (40, 60, 120), 2)
    for x, a in ((20, 3), (41, -3), (60, 2)):
        p.line([(x, 66), (x + a, 124)], BLACK, 6).line([(x, 66), (x + a, 124)], (176, 122, 70), 4)
        p.poly([(x + a - 5, 122), (x + a + 5, 122), (x + a + 10, 164), (x + a - 10, 164)], (222, 184, 96))
        for u in (-6, -2, 2, 6):
            p.line([(x + a + u * 0.4, 128), (x + a + u, 162)], (176, 136, 60))
        p.box(x + a - 6, 124, x + a + 6, 129, RED)
    return p


def crystal_ball():
    """In it one sees somebody who runs about in a dark house."""
    p = Pic(96, 104)
    p.poly([(8, 60), (88, 60), (94, 102), (2, 102)], (110, 60, 130))
    for x in range(8, 92, 12):
        p.poly([(x, 96), (x + 6, 103), (x - 6, 103)], GOLD, None)
    p.poly([(30, 58), (66, 58), (72, 72), (24, 72)], BRASS)
    p.disc(48, 34, 31, (150, 206, 232)).disc(48, 34, 26, (96, 126, 168), None)
    q = base_david()
    p.paste(art.grown(q, 0.8), 30, 15)
    p.d.arc([24, 10, 64, 50], 190, 250, fill=(240, 252, 255), width=4)
    return p


def base_david():
    import sprites as base
    return base.originals()["david"]


def barrel(c=(150, 100, 62)):
    p = Pic(50, 58)
    p.d.ellipse([3, 44, 48, 57], fill=(0, 0, 0, 60))
    p.poly([(8, 10), (40, 10), (46, 30), (40, 52), (8, 52), (2, 30)], c)
    p.oval(8, 4, 40, 17, shade(c, 1.25))
    for y in (22, 40):
        p.line([(4, y), (44, y)], BLACK, 5).line([(4, y), (44, y)], IRON, 3)
    return p


def endor(c):
    rng = c.rng
    c.ground(np.ones((c.h, c.w), bool), HOUSE, (0.60, (60, 47, 75)), ((72, 57, 89), 0.36))
    way = c.way(7, 0.02)
    wall = dilate(way, 16) & ~way
    # plastered walls: their front is seen at the upper edges
    front = raised(way, 44) & ~way & ~c.cells((0, 0, 32, 0))
    c.ring(wall | front, 2)
    c.fill(wall, (112, 92, 128))
    c.fill(front, (134, 112, 150))
    c.fill(front & ~raised(way, 37), (98, 78, 112))
    c.rim(wall, 3, (150, 128, 166), 1)
    c.ring(way, 3)
    # boards
    b = np.empty((c.h, c.w, 3), np.float32)
    xx, yy = c.grid()
    n = yy // 24
    k = np.random.default_rng(5).random((c.h // 24 + 2, 40))
    m = (xx + (n % 3) * 90) // 260
    b[:] = np.array(BOARDS, np.float32) * (0.955 + 0.075 * k[n, m])[..., None]
    b[yy % 24 == 0] = (156, 142, 176)
    b[((xx + (n % 3) * 90) % 260 == 0)] = (156, 142, 176)
    c.fill(way, b)
    c.drop(~way, way, 0, 10, 0.2)
    # what lies on them: a circle of chalk around the plate, a rug, the shine of the fire
    c.fill(c.disc(11, 6.5, 5.0, 3.1) & way, (186, 204, 176))
    c.fill(c.disc(11, 6.5, 4.4, 2.6) & way, (190, 216, 172))
    c.cell(magic_circle(), 4, 10)
    c.put(cauldron(), 10.5, 6.05)
    for i in range(15):                                                     # the cat goes to and fro
        t = i / 14
        x, y = 12.6 + 4.4 * t + 0.5 * math.sin(5 * t), 12.05 - 1.9 * t + 0.35 * math.sin(9 * t) + (0.16 if i % 2 else -0.16)
        q = Pic(14, 14)
        q.d.ellipse([4, 6, 10, 12], fill=(140, 124, 164))
        for u, v in ((2, 4), (6, 2), (10, 4)):
            q.d.ellipse([u - 1, v - 1, u + 2, v + 2], fill=(140, 124, 164))
        c.cell(art.turned(q, 60), x, y)
    q = Pic(112, 76)
    q.box(2, 2, 106, 70, (150, 112, 92)).box(7, 7, 101, 65, (170, 130, 104), (120, 86, 70, 255))
    text(q, 54, 14, "good-", (96, 66, 60), 2)
    text(q, 54, 36, "bye", (96, 66, 60), 2)
    c.cell(q, 25.6, 3.5)
    # along the walls
    # (all of it keeps clear of the dark, which begins a quarter of a cell before the floor does)
    c.put(witch_shelf(300, rng, "eye of newt (kosher)"), 9.6, 0.34)
    c.put(witch_shelf(196, rng, "bat's milk"), 15.7, 0.34)
    c.put(brooms(), 0.30, 4.4)
    for x, y in ((0.47, 7.6), (0.42, 8.8)):
        c.put(barrel((120, 90, 80)), x, y)
    c.put(crystal_ball(), 2.8, 13.82)
    t = Pic(200, 60)                                                        # her guest at the table
    t.poly([(6, 14), (194, 14), (199, 58), (1, 58)], (150, 104, 74)).box(4, 8, 196, 18, (184, 130, 92))
    c.put(art.false_nose(), 14.7, 13.80)
    c.put(t, 14.7, 14.58)
    u = Pic(60, 40)
    u.oval(4, 12, 40, 34, WHITE).oval(8, 12, 36, 22, (170, 110, 60)).d.arc([34, 14, 52, 30], 270, 90, fill=BLACK, width=3)
    c.put(u, 16.0, 14.32)
    c.put(board(["never at home", "to kings"], c=(170, 140, 160), posts=14), 8.3, 13.75)
    for x, y in ((21.7, 0.52), (26.6, 0.52)):                               # portraits of those she has called up
        q = Pic(58, 66)
        q.box(0, 0, 55, 62, (196, 150, 70)).box(6, 6, 49, 56, (70, 80, 100))
        head(q, 28, 32, 11, (206, 220, 236), "shut" if x < 24 else "glad", lips="flat" if x < 24 else "smile", beard=((240, 244, 250), "full"))
        c.put(q, x, y)
    c.put(art.pic_of(coat_stand()), 24.1, 0.42)
    for x, y in ((29.0, 8.4), (30.2, 8.8), (29.4, 9.7), (30.6, 10.2), (29.2, 11.2)):
        c.put(barrel([(150, 100, 62), (130, 84, 60)][int(x * 10) % 2]), x, y)
    for x, y in ((21.8, 13.5), (23.2, 13.6), (24.6, 13.5), (26.0, 13.6)):
        c.put(potion([(120, 220, 90), (220, 90, 160), (90, 170, 230), (240, 180, 60)][int(x) % 4], 44, 32), x, y)
    for y in (0.55, 7.85):                                                  # a candle on either side of the doorway
        q = Pic(26, 40)
        q.oval(3, 28, 23, 37, BRASS).box(9, 10, 17, 32, (250, 246, 230))
        c.put(q, 20.0, y)
    # cobwebs in the corners
    for x, y, a in ((2.2, 1.95, 0), (19.0, 12.3, 180), (27.2, 2.0, 90)):
        q = Pic(56, 56)
        for r in (14, 27, 40, 52):
            q.d.arc([-r, -r, r, r], 0, 90, fill=(206, 196, 216), width=1)
        for g in (0.12, 0.4, 0.8, 1.2, 1.46):
            q.line([(0, 0), (54 * math.cos(g), 54 * math.sin(g))], (206, 196, 216))
        c.cell(q.im.rotate(-a), x, y)


def coat_stand():
    """A royal robe hangs there, that nobody has asked about."""
    p = Pic(76, 78)
    p.box(35, 2, 39, 70, WOOD)
    for k in (-1, 1):
        p.line([(37, 8), (37 + 18 * k, 4)], BLACK, 5).line([(37, 8), (37 + 18 * k, 4)], WOOD, 3).line([(37, 68), (37 + 14 * k, 75)], BLACK, 5).line([(37, 68), (37 + 14 * k, 75)], WOOD, 3)
    p.poly([(20, 6), (54, 6), (62, 60), (12, 60)], PURPLE)
    p.box(33, 8, 41, 60, (206, 170, 226))
    for x, y in ((22, 22), (52, 24), (20, 42), (54, 46)):
        p.poly(star_points(x, y, 5, 2), GOLD, None)
    return p.im


# --------------------------------------------- on his hands and feet (C)

LIME_WALLS = [(236, 222, 194), (190, 170, 138), (156, 136, 112), (118, 100, 88)]
CLIFF = (190, 104, 80)


def honeycomb():
    """His eyes brightened when he had tasted of it (1 Samuel 14:27)."""
    p = Pic(74, 78)
    p.poly([(8, 6), (66, 4), (60, 40), (44, 60), (30, 50), (14, 36)], (240, 176, 50))
    for r in range(4):
        for k in range(5 - r // 2):
            x, y = 17 + k * 12 + (r % 2) * 6 + r * 2, 13 + r * 10
            if x < 58 - r * 4:
                p.poly([(x + 6 * math.cos(math.pi / 6 + a * math.pi / 3), y + 6 * math.sin(math.pi / 6 + a * math.pi / 3)) for a in range(6)], (206, 130, 30), (130, 78, 20, 255))
    for x, y, h in ((36, 50, 18), (50, 48, 10)):
        p.poly(ribbon([(x, y), (x, y + h * 0.6), (x, y + h)], [5, 4, 7]), (252, 200, 70), None)
        p.disc(x, y + h, 3, (252, 200, 70), None)
    return p


def hole(eyes_=2, hand=False):
    """The Hebrews are crawling out of the holes."""
    p = Pic(72, 58)
    p.poly([(6, 48), (4, 26), (16, 10), (34, 3), (54, 8), (66, 26), (66, 48), (48, 55), (20, 55)], (156, 84, 68))
    p.poly([(13, 46), (13, 28), (22, 16), (36, 11), (52, 15), (59, 28), (59, 46), (46, 50), (24, 50)], (52, 34, 40))
    for i in range(eyes_):
        x = 36 + (i - (eyes_ - 1) / 2) * 24
        for k in (-1, 1):
            p.disc(x + 5 * k, 32, 4, (255, 252, 236)).disc(x + 5 * k + 1, 32, 1.6, BLACK)
    if hand:
        rope(p, [(46, 48), (54, 34), (52, 22)], TAN, 6)
        for u in (-4, 0, 4):
            p.line([(52 + u * 0.5, 22), (52 + u, 13)], BLACK, 5).line([(52 + u * 0.5, 22), (52 + u, 14)], TAN, 3)
    return p


def note_on_post(lines, tilt=-3):
    """A letter, pinned to a stake with a dagger."""
    w = max(art.text_width(s.upper(), 2) for s in lines) + 22
    h = len(lines) * 18 + 20
    q = Pic(w + 4, h + 4)
    q.poly([(2, 5), (w - 3, 1), (w, h - 4), (w - 12, h - 1), (4, h)], (250, 242, 216))
    for i, s in enumerate(lines):
        text(q, w / 2, 13 + i * 18, s, (70, 44, 40), 2)
    p = Pic(w + 20, h + 40)
    p.d.ellipse([w / 2 - 22, h + 24, w / 2 + 34, h + 38], fill=(0, 0, 0, 50))
    p.box(w / 2 + 2, 20, w / 2 + 10, h + 32, DARKWOOD)
    p.paste(art.turned(q, tilt), 4, 2)
    p.line([(w / 2 + 6, 2), (w / 2 + 6, 14)], BLACK, 6).line([(w / 2 + 6, 3), (w / 2 + 6, 13)], (190, 60, 50), 4)
    return p


def hand_mark(side=1, c=(255, 253, 246), edge=(214, 170, 128)):
    """Chalk: here somebody has held on."""
    p = Pic(22, 24)
    for k, col in ((3, edge), (0, c)):
        p.d.ellipse([6 - k / 2, 10 - k / 2, 15 + k / 2, 20 + k / 2], fill=col)
        for x0, x1, y in ((7, 5, 4), (10, 9, 2), (12, 13, 3), (14, 17, 5)):
            p.d.line([(x0, 13), (x1, y)], fill=col, width=3 + k // 2 * 2)
        p.d.line([(10 - 4 * side, 16), (10 - 8 * side, 11)], fill=col, width=3 + k // 2 * 2)
    return p


def foot_mark(c=(218, 174, 132)):
    p = Pic(14, 24)
    p.d.ellipse([2, 5, 10, 15], fill=c)
    p.d.ellipse([3, 13, 9, 22], fill=c)
    for x, y in ((2, 3), (5, 1), (8, 1), (10, 3)):
        p.d.ellipse([x - 1, y, x + 1, y + 3], fill=c)
    return p


def the_climb(c):
    rng = c.rng
    c.ground(np.ones((c.h, c.w), bool), *SANDY)
    land(c, "canyon", "lime")
    here = inside(c, "lime")
    c.strew(lambda r: crack(r, c=(168, 148, 118)), 14, ~dilate(~here, 30), 0, 0.2, wide=1)
    xx, yy = c.grid()
    was = c.a.copy()
    all_ = c.way(9, 0.05)
    way = all_ & ~c.cells((22, 0, 32, 14))
    c.cliffs(way, ~way, [(h, d, col) for (h, d), col in zip(((46, 16), (34, 12), (22, 9), (10, 6)), LIME_WALLS)], (96, 80, 70))
    c.floor(way, (250, 241, 220), (243, 232, 206), (222, 206, 176))
    c.pebbles(way, 50, ((216, 200, 168), (255, 252, 240)))
    witch_wall(c, way)
    # the cliff he hangs in, cut open: red rock in layers
    e = 7 * np.sin(yy / 37) + 4 * np.sin(yy / 13)
    m = (xx > 21.15 * C + e) & (xx < 26.6 * C + 6 * np.sin(yy / 29 + 2))
    c.drop(m, ~m, 12, 8, 0.25)
    c.ring(m, 3)
    c.fill(m, CLIFF)
    for i, y in enumerate(range(-20, c.h, 34)):
        w = 5 * np.sin(xx / 21 + i) + 3 * np.sin(xx / 9 + 2 * i)
        c.fill(m & (yy > y + w) & (yy < y + 13 + w), [(172, 88, 70), (204, 122, 90)][i % 2])
    his = c.own(c.z.g == FLOOR, 5) > 0.5
    his &= c.cells((22, 2, 24, 12))
    c.ring(his, 5, (110, 48, 46))
    c.ring(his, 3)
    c.fill(his, (252, 224, 188))
    c.drop(~his, his, 0, 12, 0.26)
    c.drop(~his, his, 7, 0, 0.16)
    # beside the rope is the way past the ledges: there the stone is worn, and full of the marks of hands and feet
    for y in (5.5, 9.5):
        c.fill(c.disc(24.42, y, 0.46, 1.30) & his & (xx > 24.02 * C), (255, 240, 214))
    for i, y in enumerate(np.arange(12.45, 2.5, -0.52)):
        hand, side = i % 4 < 2, -1 if i % 2 else 1
        q = hand_mark(side) if hand else foot_mark()
        c.paste(art.turned(q, 8 * side), (24.30 + 0.135 * side) * C, y * C)
    # the climbing rope
    r = Pic(22, int(10.7 * C))
    for y in range(0, r.h, 9):
        r.d.ellipse([5, y, 15, y + 12], fill=(210, 170, 104) if (y // 9) % 2 else (190, 146, 84), outline=BLACK)
    c.cell(r, 24.345, 6.95)
    for y in (3.2, 6.9, 10.4):                                              # with a knot now and then
        k = Pic(24, 20)
        k.oval(2, 2, 21, 17, (226, 186, 116))
        c.cell(k, 24.345, y)
    # the ledges themselves, thick slabs one can get a foot on
    for y in (5, 9, 13):
        s = Pic(int(2.1 * C) + 8, 62)
        w = s.w - 8
        s.poly([(0, 12), (w - 10, 6), (w + 2, 12), (w + 4, 26), (w - 6, 44), (0, 56)], (134, 62, 56))
        s.poly([(0, 12), (w - 10, 6), (w + 2, 12), (w + 4, 26), (0, 34)], (180, 92, 72))
        s.poly([(0, 4), (w - 10, 0), (w + 3, 8), (w + 2, 14), (0, 18)], (246, 200, 150))
        for x in (24, 52, 78):
            s.line([(x, 20), (x + 5, 32)], (110, 48, 46), 2)
        c.cell(s, 22.42, y + 0.12)                                          # (its end is the cell's: beside it he can go on)
    c.take(21, 0, 26, 14)
    # the other side of the gorge, full of holes
    far = c.cells((26, 0, 32, 14)) & ~dilate(m, 2) & (xx > 26.6 * C)
    gorge = (xx > 26 * C) & (xx < 28.1 * C + 8 * np.sin(yy / 33)) & ~dilate(m, 3)
    c.ring(gorge & far, 3)
    c.fill(gorge & far, (112, 62, 62))
    c.fill(gorge & far & (xx > 27.1 * C + 6 * np.sin(yy / 21)), (84, 46, 54))
    foot = ~here & (xx > 21 * C)                                            # (the heights end here, and both of them with it)
    c.a[foot] = was[foot]
    c.take(26, 0, 27, 14)
    c.put(hole(2), 30.0, 4.6)
    c.put(hole(1, True), 31.0, 7.6)
    c.put(hole(2), 29.6, 9.6)
    c.put(hole(1), 31.2, 12.0)
    c.put(honeycomb(), 21.75, 2.55)
    # the names of the two rocks (1 Samuel 14:4)
    for x, s in ((8.98, "bozez"), (14.98, "seneh")):
        c.put(rock(rng, 100, 74, (206, 186, 150)), x + 0.1, 5.6)
        b = Pic(84, 58)
        b.box(36, 26, 42, 54, DARKWOOD)
        rbox(b, 2, 2, 78, 28, 3, (238, 214, 160))
        text(b, 41, 8, s, (70, 44, 40), 2)
        c.put(b, x + 0.05, 6.55)
    c.put(note_on_post(["gone climbing.", "don't tell dad!", "Jonathan"]), 15.9, 12.35)
    c.put(tree(rng, 120, 96, (140, 152, 92)), 4.6, 12.7)
    c.put(sabra(rng, (118, 164, 100)), 19.9, 13.0)
    c.put(rock(rng, 70, 54, (200, 180, 146)), 1.3, 12.0)
    c.put(rock(rng, 58, 44, (200, 180, 146)), 12.4, 13.8)
    out = ~dilate(way, 52)
    c.strew(lambda r: tuft(r, (156, 146, 88)), 14, out, 1)
    c.strew(lambda r: rock(r, int(r.integers(14, 30)), int(r.integers(12, 22)), (200, 180, 146)), 9, out, 1)


# ---------------------------------------- on this side of the mountain (R)

STRATA = [(206, 92, 64), (224, 124, 78), (238, 162, 106), (196, 80, 60), (230, 142, 92), (214, 104, 70)]


def strata(c, m, colors=STRATA, scale=30.0, turn=0.0, line=0.55):
    """Rock in bands, as the wind and the water have cut it."""
    xx, yy = c.grid()
    xx, yy = xx + c.x0 * C, yy + (c.y0 - 19) * C                            # (it goes on from one picture to the next)
    f = yy + turn * xx + 34 * np.sin(xx / 150) + 13 * np.sin(xx / 53 + 1.3) + 90 * (c.n150 - 0.5) + 16 * c.n40
    k = np.floor(f / scale).astype(int) % len(colors)
    for i, col in enumerate(colors):
        c.fill(m & (k == i), col)
    e = (np.floor(f / scale) != np.floor((f + 1.6) / scale))
    c.tint(m & e, (120, 46, 40), line)


def falling_kings():
    """A warning, as on every road down here."""
    p = Pic(122, 158)
    p.oval(36, 146, 92, 157, (0, 0, 0, 56), None)
    p.box(57, 100, 64, 153, (150, 150, 156))
    for r, col in ((3, BLACK), (0, (214, 48, 44))):                         # a triangle with round corners
        for x, y in ((60, 12), (12, 94), (108, 94)):
            p.d.ellipse([x - 8 - r / 2, y - 8 - r / 2, x + 8 + r / 2, y + 8 + r / 2], fill=col)
        p.d.polygon([(60, 4 - r), (60 + 7 + r, 8), (115 + r, 90), (108, 102 + r / 2), (12, 102 + r / 2), (5 - r, 90), (60 - 7 - r, 8)], fill=col)
    p.d.polygon([(60, 22), (98, 88), (22, 88)], fill=(252, 250, 242))
    k = (26, 22, 24)
    p.d.polygon([(74, 47), (98, 88), (80, 88), (76, 74), (80, 62)], fill=(150, 104, 84))        # the rock, and who comes off it head first
    p.line([(58, 60), (65, 42)], k, 10).line([(64, 46), (58, 30)], k, 6).line([(66, 44), (72, 34)], k, 6)
    p.line([(60, 57), (45, 50)], k, 5).line([(60, 58), (71, 64)], k, 5)
    p.disc(54, 69, 8, k, None)
    p.poly([(41, 76), (45, 86), (57, 88), (64, 80), (57, 80), (53, 74), (49, 79)], (250, 196, 30), k)
    for x, y, h in ((44, 36, 10), (50, 27, 10), (36, 60, 9)):
        p.line([(x, y), (x, y + h)], k, 2)
    q = Pic(98, 48)
    rbox(q, 1, 1, 94, 43, 3, CREAM)
    text(q, 48, 7, "falling", (170, 36, 36), 2)
    text(q, 48, 25, "kings", (170, 36, 36), 2)
    p.paste(q, 13, 104)
    return p


def two_sides():
    """1 Samuel 23:26, for walkers: the king goes above, David below."""
    p = Pic(118, 158)
    p.oval(30, 144, 90, 157, (0, 0, 0, 56), None)
    p.box(56, 6, 63, 153, DARKWOOD)
    for pts, c, l1, l2, y in (([(59, 1), (113, 22), (113, 66), (5, 66), (5, 22)], (240, 190, 176), "Saul:", "this side", 28), ([(5, 74), (113, 74), (113, 118), (59, 139), (5, 118)], (178, 214, 214), "David:", "that side", 80)):
        p.poly(pts, c)
        p.d.line([(x + (4 if x < 59 else -4 if x > 59 else 0), v + (4 if v < 70 and v < 60 or v == 74 else -4)) for x, v in pts + pts[:1]], fill=shade(c, 1.5), width=2)
        ink = (150, 30, 36) if y < 60 else (24, 78, 92)
        text(p, 60, y, l1, ink, 2)
        text(p, 60, y + 18, l2, ink, 2)
    return p


def drawn_ibex(c):
    """As the people of old scratched them into the rock of this country."""
    p = Pic(190, 150)
    d = p.d
    d.line([(60, 84), (132, 78)], fill=c, width=15)
    for x0, x1 in ((66, 58), (78, 80), (118, 112), (130, 136)):
        d.line([(x0, 86), (x1, 134)], fill=c, width=5)
    d.line([(60, 82), (40, 52)], fill=c, width=9)
    d.polygon([(44, 46), (20, 62), (26, 68), (48, 60)], fill=c)
    d.line([(132, 76), (144, 62)], fill=c, width=5)
    d.line([(28, 66), (30, 80)], fill=c, width=4)
    for w in (0, 11):
        l = curve((42 + w * 0.4, 48), (52 + w, -26 + w), (128 + w * 0.4, 34 + w * 1.2), 18)
        d.line(l, fill=c, width=5, joint="curve")
        for i in range(3, 16, 2):
            x, y = l[i]
            d.line([(x, y), (x + 3, y - 7)], fill=c, width=3)
    return p


def pic_mirrored(p):
    return art.pic_of(art.mirrored(p))


def drawn_men(c, n=4):
    p = Pic(40 * n + 20, 104)
    for i in range(n):
        x, y = 22 + 40 * i, 30 + 5 * (i % 2)
        p.d.ellipse([x - 7, y - 14, x + 7, y], fill=c)
        p.d.line([(x, y), (x, y + 34)], fill=c, width=6)
        p.d.line([(x, y + 32), (x - 9, y + 58)], fill=c, width=5)
        p.d.line([(x, y + 32), (x + 10, y + 57)], fill=c, width=5)
        p.d.line([(x - 15, y + (2 if i % 2 else 18)), (x, y + 10), (x + 15, y + (18 if i % 2 else 2))], fill=c, width=5)
    return p


def old_story():
    """Nothing is new under the sun: a man with a crown throws a stick at a man with a harp, who runs."""
    p = Pic(330, 72)
    p.poly([(6, 30), (18, 8), (70, 3), (150, 6), (240, 2), (306, 8), (325, 32), (314, 58), (250, 68), (150, 64), (70, 69), (18, 60)], (122, 50, 46), (84, 30, 32, 255))
    c = (250, 206, 160)
    d = p.d

    def man(x, y, arms, legs):
        d.ellipse([x - 6, y - 12, x + 6, y], fill=c)
        d.line([(x, y), (x, y + 20)], fill=c, width=5)
        for (a, b) in legs:
            d.line([(x, y + 19), (x + a, y + 19 + b)], fill=c, width=4)
        for l in arms:
            d.line([(x, y + 7)] + [(x + a, y + 7 + b) for a, b in l], fill=c, width=4)

    man(46, 26, [[(10, -5), (18, -16)], [(-10, 7)]], [(-9, 15), (11, 14)])
    d.polygon([(38, 14), (36, 3), (42, 8), (46, 1), (50, 8), (56, 3), (54, 14)], fill=c)
    for x in (100, 142):                                                    # his sticks
        d.line([(x, 24), (x + 30, 27)], fill=c, width=3)
        d.polygon([(x + 28, 21), (x + 40, 28), (x + 27, 32)], fill=c)
    for i, x in enumerate((200, 220, 240)):                                 # notes, one behind the other
        y = 34 + 4 * (i % 2)
        d.ellipse([x - 5, y + 4, x + 3, y + 11], fill=c)
        d.line([(x + 2, y + 7), (x + 2, y - 9), (x + 9, y - 5)], fill=c, width=3)
    man(270, 27, [[(12, 2), (17, -6)], [(12, 8)]], [(-14, 12), (13, 13)])
    d.polygon([(284, 14), (302, 20), (290, 42)], outline=c, fill=(122, 50, 46))
    for a in ((287, 20, 291, 37), (293, 21, 294, 33)):
        d.line(a, fill=c, width=2)
    d.line([(284, 14), (302, 20), (290, 42), (284, 14)], fill=c, width=4)
    return p


def menu():
    """The kitchen on the heights: a table with bowls, and on its cloth what there is today (Genesis 25:34)."""
    p = Pic(178, 80)
    p.d.ellipse([8, 64, 172, 79], fill=(0, 0, 0, 50))
    p.box(7, 14, 167, 68, WOOD)
    p.d.polygon([(10, 16), (164, 16), (164, 58)] + [(164 - 11 * k, 66 if k % 2 else 58) for k in range(1, 14)] + [(10, 58)], fill=(54, 66, 60), outline=BLACK)
    text(p, 87, 21, "lentils", (250, 220, 90), 2)
    text(p, 87, 39, "or spear ribs", (246, 244, 232), 2)
    p.box(2, 8, 172, 18, shade(WOOD, 1.25))
    for x, col in ((24, (240, 236, 224)), (66, (206, 90, 70)), (108, (90, 150, 190)), (150, (240, 236, 224))):
        p.oval(x - 13, 1, x + 13, 13, shade(col, 0.8)).oval(x - 10, 2, x + 10, 9, (150, 90, 50))
    return p


def carpet_on_rock(c, x0, x1, y, roll=True):
    """The king has it laid wherever he walks; its end is not unrolled yet."""
    w = int((x1 - x0) * C)
    p = Pic(w + 44, 58)
    p.box(4, 9, w + 6, 56, (0, 0, 0, 60), None)
    p.box(0, 3, w, 47, RUNNER)
    for k in (8, 42):
        p.line([(0, k), (w, k)], BRAID, 2)
    for yy in range(6, 46, 5):
        p.line([(-1, yy), (3, yy)], BRAID)
    if roll:
        p.box(w - 4, 0, w + 20, 50, shade(RUNNER, 1.2)).line([(w + 2, 1), (w + 2, 49)], BRAID, 2).line([(w + 13, 1), (w + 13, 49)], shade(RUNNER, 0.8), 2)
        p.oval(w - 2, -2, w + 18, 8, BRAID).oval(w + 3, 0, w + 13, 6, RUNNER)
    c.paste(p, x0 * C + p.im.size[0] / 2, (y + 0.5) * C + 4)


SLAB = [(254, 232, 203), (252, 228, 197), (249, 222, 189), (252, 228, 197)]


def canyon_floor(c, m):
    """One great slab of sandstone, whose bands run on in it, pale."""
    strata(c, m, SLAB, 66.0, 0.0, 0.05)


CANYON_WALLS = [(44, 18, (246, 186, 128)), (32, 14, (200, 84, 60)), (20, 10, (152, 58, 50)), (9, 6, (106, 40, 42))]


def red_canyon(c):
    rng = c.rng
    every = np.ones((c.h, c.w), bool)
    strata(c, every)
    land(c, "lime")                                                         # (the foot of the heights above it)
    way = c.way(12, 0.08)
    low = c.cells((0, 2, 32, 14))
    c.all_cliffs(12, 0.08, ~way, CANYON_WALLS, (84, 30, 32))
    # the pavement: one great slab of sandstone, whose bands run on in it, pale; and what somebody drew on it three thousand years ago
    c.ring(way, 3)
    canyon_floor(c, way)
    for q, x, y, deg in ((drawn_ibex((240, 207, 171)), 4.4, 4.7, 0), (drawn_men((241, 209, 173)), 11.3, 10.75, 0), (pic_mirrored(drawn_ibex((240, 207, 171))), 17.7, 5.2, 0), (drawn_men((241, 209, 173), 2), 25.0, 10.6, 0)):
        c.cell(art.turned(q, deg), x, y)
    for x, y, a_ in ((6.6, 7.9, 30), (15.6, 3.3, 170), (20.9, 10.9, 10), (24.6, 7.4, 80), (3.4, 10.5, 175)):
        c.cell(art.turned(crack(rng, 90, 40, (234, 200, 164)), a_), x, y)
    c.rim(way, 7, (230, 188, 150), 1)
    c.drop(~way, way, 0, 9, 0.16)
    c.pebbles(way, 60, ((226, 180, 140), (255, 246, 228)))
    # the rim: he walks on it, on his carpet, and looks down
    ledge = c.poly([(0.9, 0.94), (6, 0.84), (14, 0.9), (22, 0.82), (31.6, 0.9), (32.2, 2.04), (0.55, 2.04)], 0.0, 4)
    c.ring(ledge, 2, (84, 30, 32))
    c.fill(ledge, (244, 178, 122))
    carpet_on_rock(c, 1.7, 30.9, 1)
    c.take(0, 0, 32, 1)
    # the great striped rock in the middle, waisted like a mushroom
    m = c.poly([(9.2, 5.5), (10.4, 5.1), (12.6, 5.15), (13.8, 5.7), (13.85, 7.9), (13.3, 8.7), (11.5, 8.9), (9.7, 8.75), (9.1, 7.8)], 0.0, 8)
    strata(c, m, [(238, 162, 106), (206, 92, 64), (250, 196, 140), (224, 124, 78)], 17.0)
    top = c.poly([(9.7, 5.6), (11.5, 5.3), (13.3, 5.7), (13.2, 6.9), (11.4, 7.2), (9.8, 6.9)], 0.0, 8)
    c.ring(top, 2, (120, 46, 40))
    strata(c, top, [(250, 206, 152), (244, 184, 128)], 13.0)
    # the kitchen on the heights, with its gong
    c.put(menu(), 30.42, 5.62)
    for x, y in ((28.9, 2.5), (31.9, 2.3)):
        c.put(rock(rng, 46, 36, (214, 104, 72)), x, y)
    # who goes here, reads this
    c.put(two_sides(), 9.78, 6.32)
    c.put(falling_kings(), 12.2, 6.42)
    c.put(old_story(), 5.15, 13.72)
    c.put(tree(rng, 124, 84, (134, 150, 76)), 25.6, 13.75)
    c.put(sabra(rng), 13.6, 13.7)
    c.put(rock(rng, 70, 50, (214, 104, 72)), 29.9, 12.2)
    c.put(rock(rng, 50, 38, (224, 124, 82)), 31.7, 11.6)
    out = ~dilate(way, 50) & low
    c.strew(lambda r: tuft(r, (150, 122, 56)), 8, out, 1)
    c.strew(lambda r: rock(r, int(r.integers(14, 28)), int(r.integers(12, 20)), (214, 104, 72)), 6, out, 1)


# ----------------------------------------------- Goliath of Gath (Z)

BROOK = (84, 162, 212)


def water(c, m, bank=(214, 196, 144)):
    """A brook, with its banks."""
    c.ring(m, 9, bank)
    c.ring(m, 7, shade(bank, 0.8))
    c.ring(m, 3)
    c.fill(m, BROOK)
    c.tint(m & (c.n150 > 0.58), (74, 150, 204), 1)
    c.rim(m, 9, (128, 196, 230), 1)
    c.rim(m, 4, (226, 244, 250), 1)
    e = ~dilate(~m, 14)
    im = Image.new("L", (c.w, c.h), 0)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(8)
    ys, xs = np.nonzero(e[::6, ::6])
    for i in rng.integers(0, max(1, len(xs)), len(xs) // 26):
        x, y = xs[i] * 6, ys[i] * 6
        d.arc([x - 9, y - 4, x, y + 4], 200, 340, fill=255, width=2)
        d.arc([x, y - 4, x + 9, y + 4], 200, 340, fill=255, width=2)
    c.fill((np.asarray(im) > 0) & e, (168, 216, 240))


def valley_of_elah(c):
    """The brook (columns 252 to 261 of the world), the lane behind it (262), a ditch (263), and the bank on which the giant
    walks up and down."""
    xx, yy = c.grid()
    X, Y = xx + c.x0 * C, yy + c.y0 * C
    east = X >= 264 * C
    c.fill(east, (206, 204, 138))
    c.tint(east & (c.n150 > 0.56), (196, 194, 126), 1)
    beach = X / C > 269.55 + 0.30 * np.sin((Y - 10 * C) / 47) + 0.16 * np.sin((Y - 10 * C) / 17 + 1)
    c.ring(beach & east, 2, (196, 184, 122))
    c.ground(beach & east, *SANDY)                                          # behind him the beach begins
    track = (X > 264 * C - 2) & (X < 265.15 * C + 5 * np.sin((Y - 10 * C) / 40))
    c.fill(track, (232, 214, 164))
    lane = (X >= 262 * C) & (X < 263 * C)
    ditch = (X >= 263 * C + 4) & (X < 264 * C - 4)
    c.fill(lane | (X >= 263 * C) & (X < 264 * C), (240, 226, 180))
    c.fill(ditch, BROOK)
    c.fill(ditch & ((X < 263 * C + 9) | (X > 264 * C - 9)), (226, 244, 250))
    water(c, (X >= 252 * C) & (X < 262 * C))
    c.fill((X > 262 * C + 3) & (X < 263 * C + 1), (240, 226, 180))
    for x in (262 * C, 263 * C + 2, 264 * C - 3):
        c.fill((X >= x) & (X < x + 3), BLACK[:3])
    for y in range(-(c.y0 * C) % 38 - 28, c.h + 10, 38):                    # footprints of one who goes up and down here
        q = Pic(16, 22)
        q.d.ellipse([3, 0, 12, 12], fill=(216, 196, 148))
        q.d.ellipse([4, 13, 11, 20], fill=(216, 196, 148))
        c.paste(q, (262.5 - c.x0) * C + (6 if ((y + c.y0 * C) // 38) % 2 else -6), y)


def height_board():
    """Six cubits and a span (1 Samuel 17:4)."""
    p = Pic(74, 300)
    p.box(4, 6, 40, 296, (0, 0, 0, 50), None)
    p.box(0, 0, 34, 290, (250, 232, 150))
    for i in range(1, 7):
        y = 290 - i * 43
        p.line([(0, y), (20, y)], BLACK, 3)
        text(p, 22, y + 5, str(i), (170, 40, 40), 2)
        p.line([(0, y + 21), (10, y + 21)], BLACK, 2)
    p.line([(0, 12), (34, 12)], (214, 48, 44), 4)
    p.poly([(36, 12), (50, 3), (50, 21)], (214, 48, 44))
    return p


def cheese_cart():
    """Ten loaves for the brothers, ten cheeses for their captain (17:17-18)."""
    p = Pic(104, 108)
    p.d.ellipse([6, 88, 98, 107], fill=(0, 0, 0, 50))
    p.box(10, 52, 90, 82, WOOD).box(4, 46, 96, 56, shade(WOOD, 1.2))
    for i, (x, y) in enumerate(((24, 40), (48, 40), (72, 40), (36, 25), (60, 25), (48, 11))):
        p.d.ellipse([x - 14, y - 6, x + 14, y + 12], fill=(222, 160, 40), outline=BLACK)
        p.oval(x - 14, y - 9, x + 14, y + 7, (252, 210, 80))
        for a, b in ((-5, -2), (4, 1), (1, -5)):
            p.oval(x + a - 2, y + b - 1, x + a + 2, y + b + 1, (222, 160, 40), None)
    for x in (24, 76):
        p.disc(x, 84, 14, DARKWOOD).disc(x, 84, 9, WOOD).disc(x, 84, 3, BLACK)
        p.line([(x - 9, 84), (x + 9, 84)], DARKWOOD, 2).line([(x, 75), (x, 93)], DARKWOOD, 2)
    return p


def sauls_armour():
    """He could not walk in it (17:39)."""
    p = Pic(104, 96)
    p.d.ellipse([6, 78, 100, 95], fill=(0, 0, 0, 50))
    p.poly([(14, 40), (64, 34), (70, 80), (18, 84)], STEEL)
    p.line([(40, 38), (44, 82)], shade(STEEL, 0.7), 3).line([(16, 56), (68, 52)], shade(STEEL, 0.7), 3)
    p.d.chord([52, 40, 102, 92], 170, 350, fill=shade(STEEL, 1.1), outline=BLACK)
    p.box(50, 62, 102, 69, shade(STEEL, 0.8))
    p.poly([(60, 42), (66, 26), (74, 38), (80, 24), (86, 40), (94, 30), (96, 48)], GOLD)
    q = Pic(96, 28)
    rbox(q, 0, 0, 84, 23, 3, CREAM)
    text(q, 42, 5, "too big", (150, 40, 40), 2)
    p.paste(q, 4, 4)
    return p


def goliath(c):
    rng = c.rng
    c.ground(np.ones((c.h, c.w), bool), *MEADOWS)
    xx = c.grid()[0]
    g = c.z.g
    floor = c.own(g == FLOOR, 12) + 0.10 * c.n40 > 0.5
    left = floor & c.cells((0, 0, 13, 14))
    valley_of_elah(c)                                                       # the brook runs through the valley from end to end
    # David's bank
    c.floor(left, (242, 236, 202), (232, 226, 186), (206, 200, 152))
    c.pebbles(left, 60, ((204, 198, 160), (255, 253, 238)))
    # five smooth stones, for five slings
    for y in (3, 5, 7, 9, 11):
        s = Pic(70, 60)
        s.oval(4, 9, 66, 58, (0, 0, 0, 40), None).oval(2, 3, 64, 52, (206, 204, 196)).oval(9, 7, 54, 38, (224, 222, 214), None)
        c.cell(s, 4, y + 0.05)
    for y in (4, 10):                                                       # the two rocks in the way
        c.cell(rock(rng, 100, 52, (170, 168, 156)), 8.5, y)
    # behind the giant: how tall he is, what one eats meanwhile, and how it stands
    c.put(height_board(), 28.35, 3.05)
    for i, (x, y) in enumerate(((26.45, 2.6), (26.75, 4.4), (26.4, 5.9), (26.7, 9.7), (26.4, 11.4))):
        q = Pic(30, 54)
        q.d.ellipse([3, 6, 24, 36], fill=(208, 186, 134))
        q.d.ellipse([6, 36, 22, 53], fill=(208, 186, 134))
        for t in range(4):
            q.d.ellipse([3 + 6 * t, 0 + (t > 2) * 3, 8 + 6 * t, 6 + (t > 2) * 3], fill=(208, 186, 134))
        c.cell(q, x, y)
    c.put(art.score(1, 0), 30.9, 2.55)
    # the way behind him
    back = c.own(g == FLOOR, 6) > 0.5
    back &= c.cells((26, 5, 32, 10))
    c.floor(back, (246, 232, 190), (238, 222, 176), (214, 196, 146))
    # Israel's side: bread and cheese for the brothers, and what was too big for David
    c.put(cheese_cart(), 0.75, 11.6)
    c.put(sauls_armour(), 0.85, 3.6)
    for i in range(10):
        if i not in (1, 4, 7):                                              # (those are the game's: they look out)
            c.put(art.shieldman(i % 2, False, i), 2.4 + i * 1.1, 13.6)
    c.take(2, 13, 13, 14)
    for x, y, r in ((12.0, 0.2, 104),):
        c.put(tree(rng, r, 80, (122, 150, 84)), x, y)
    c.put(tree(rng, 112, 88, (122, 150, 84)), 30.25, 12.9)
    c.put(bush(rng, (130, 158, 84)), 28.2, 13.7)
    for x, y in ((16.6, 3.5), (22.6, 12.9), (15.4, 11.7), (21.8, 1.9)):     # stones in the brook
        c.cell(rock(rng, 46, 32, (170, 172, 170)), x, y)
    for x, y in ((14.55, 5.1), (14.6, 9.4), (23.3, 3.9), (23.35, 10.4)):
        c.cell(reeds(rng), x, y)
    out = ~dilate(floor | (xx >= 14 * C) & (xx < 27.3 * C), 26)
    c.strew(lambda r: tuft(r, (128, 146, 70)), 16, out, 0)
    c.strew(lambda r: flower(r, [(250, 250, 244), (240, 90, 80), (250, 214, 80)][int(r.integers(0, 3))]), 14, out, 0)


def reeds(rng, c=(96, 152, 70)):
    p = Pic(34, 38)
    for i in range(7):
        x = 6 + i * 3.6
        h = rng.uniform(16, 31)
        p.line(curve((x, 36), (x + (i - 3) * 0.6, 36 - h * 0.6), (x + (i - 3) * 2.0, 36 - h), 6), shade(c, [0.75, 1.0, 1.25][i % 3]), 3)
    for x, y in ((12, 9), (22, 12)):
        p.line([(x, y + 8), (x, 34)], shade(c, 0.7), 2)
        p.oval(x - 2, y - 4, x + 2, y + 7, (132, 84, 48))
    return p


# ------------------------------------- in from the gardens, past the calf

NEAR = dict(start=("few_sheep",), night=("jericho", "dont_wake_abner"), field=("dont_wake_abner", "valley"), shadow=("dont_wake_abner", "valley"), dusk=("valley", "endor"),
            bones=("endor", "the_climb", "red_canyon"), prints=("red_canyon", "the_climb", "goliath"), sea=("goliath",))


def golden_calf():
    """Big, shiny, and a little embarrassed."""
    p = Pic(250, 246)
    g, d, l = (250, 202, 58), (214, 154, 34), (255, 240, 160)
    p.d.ellipse([10, 218, 242, 245], fill=(0, 0, 0, 56))
    # steps with a carpet
    for i, (x0, x1, y0, y1) in enumerate(((22, 228, 204, 232), (42, 208, 182, 206), (56, 194, 162, 184))):
        p.box(x0, y0, x1, y1, (222, 212, 196)).box(x0, y0, x1, y0 + 6, (244, 238, 224))
    p.poly([(104, 163), (146, 163), (158, 232), (92, 232)], (196, 44, 60)).line([(108, 164), (97, 231)], GOLD, 2).line([(142, 164), (153, 231)], GOLD, 2)
    # legs, body
    for x, k in ((84, 0.86), (150, 0.86), (72, 1.0), (162, 1.0)):
        p.box(x, 118, x + 15, 164, shade(g, k)).box(x - 1, 154, x + 16, 165, d)
    p.line([(182, 84), (202, 96), (200, 128)], BLACK, 8).line([(182, 84), (202, 96), (200, 126)], g, 5).disc(200, 132, 8, d)
    p.oval(56, 66, 190, 138, g)
    p.d.chord([60, 72, 186, 137], 20, 160, fill=d)
    p.oval(56, 66, 190, 138, None)
    p.d.arc([70, 73, 176, 122], 200, 320, fill=l, width=7)
    p.oval(134, 80, 154, 98, l, None)
    # head, turned to us; the eyes look somewhere else
    p.poly([(38, 70), (10, 56), (14, 78), (36, 84)], g).poly([(92, 66), (122, 50), (118, 74), (94, 82)], g)
    p.poly([(16, 62), (34, 72), (20, 75)], PINK, None).poly([(114, 58), (97, 70), (112, 71)], PINK, None)
    p.oval(34, 40, 98, 112, g)
    p.d.arc([40, 45, 84, 100], 190, 260, fill=l, width=6)
    for x in (48, 84):
        p.d.chord([x - 9, 30, x + 9, 58], 180, 360, fill=(255, 246, 214), outline=BLACK)
    p.oval(40, 82, 92, 118, shade(g, 1.35))
    for x in (56, 76):
        p.oval(x - 4, 94, x + 4, 101, (150, 90, 30), None)
    p.d.arc([54, 98, 78, 112], 200, 340, fill=BLACK, width=2)
    for x in (52, 80):
        p.oval(x - 9, 62, x + 9, 82, WHITE).disc(x + 5, 70, 4, BLACK).disc(x + 6, 68, 1.2, WHITE, None)
    p.line([(42, 58), (56, 55)], BLACK, 2).line([(76, 55), (90, 58)], BLACK, 2)
    for x in (42, 90):
        p.d.ellipse([x - 7, 84, x + 7, 92], fill=(250, 150, 110))
    # a garland, and a bell
    for i in range(11):
        t = i / 10
        x, y = 36 + 62 * t, 112 + 22 * math.sin(math.pi * t)
        p.disc(x, y, 7, [(240, 90, 110), (255, 255, 250), (120, 180, 240)][i % 3]).disc(x, y, 2.4, GOLD, None)
    p.poly([(60, 138), (74, 138), (78, 156), (56, 156)], d).disc(67, 158, 3, BLACK)
    return p


def bunting(w, sag=22, n=14, cols=((226, 70, 70), (250, 206, 70), (80, 150, 220), (110, 180, 100))):
    """Little flags on a string."""
    p = Pic(w, sag + 34)
    l = curve((0, 3), (w / 2, 2 * sag + 3), (w - 1, 3), 40)
    for i in range(n):
        t = (i + 0.5) / n
        x, y = np.interp(t, np.linspace(0, 1, 41), [q[0] for q in l]), np.interp(t, np.linspace(0, 1, 41), [q[1] for q in l])
        p.poly([(x - 9, y), (x + 9, y), (x, y + 20)], cols[i % len(cols)])
    p.line(l, BLACK, 2)
    return p


def grill():
    """Whoever dances gets hungry."""
    p = Pic(170, 128)
    ground(p, 82, 118, 70, 8)
    for x in (70, 138):
        p.box(x, 88, x + 6, 120, IRON)
    p.poly([(56, 66), (158, 66), (150, 92), (64, 92)], (70, 72, 86)).box(52, 60, 162, 68, (110, 112, 130))
    for x in range(62, 156, 10):
        p.line([(x, 61), (x, 67)], (50, 50, 60), 2)
    for x, c in ((68, (190, 90, 60)), (88, (200, 110, 70)), (108, (190, 90, 60)), (128, (214, 130, 80))):
        rbox(p, x, 52, x + 17, 61, 4, c)
        p.line([(x + 4, 54), (x + 7, 59)], shade(c, 0.6), 2).line([(x + 10, 54), (x + 13, 59)], shade(c, 0.6), 2)
    body(p, 30, 50, 112, 14, 17, (200, 90, 70), apron=(250, 248, 240), belt=None)
    text(p, 30, 82, "mmm", (190, 60, 50), 2)
    head(p, 30, 34, 13, BROWN, "glad", lips="grin", beard=((50, 38, 34), "full"))
    hat(p, 30, 34, 13, "chef")
    arm(p, 43, 58, [(8, 2), (22, -8)], (200, 90, 70), BROWN)
    p.line([(66, 50), (92, 34)], BLACK, 4).line([(66, 50), (92, 34)], STEEL, 2)
    p.d.line([(92, 34), (102, 32)], fill=BLACK, width=3)
    return p


def gold_box():
    """Everybody gave the rings that were in their ears (32:3)."""
    p = Pic(118, 104)
    p.d.ellipse([10, 88, 110, 103], fill=(0, 0, 0, 50))
    p.box(18, 46, 98, 94, (176, 72, 74)).box(14, 40, 102, 50, (206, 96, 92))
    p.box(44, 43, 72, 47, BLACK)
    rng = np.random.default_rng(3)
    for i in range(14):
        x, y = rng.uniform(18, 98), rng.uniform(26, 40)
        p.d.ellipse([x - 6, y - 6, x + 6, y + 6], outline=BLACK, width=4)
        p.d.ellipse([x - 5, y - 5, x + 5, y + 5], outline=GOLD, width=2)
    rbox(p, 24, 56, 92, 88, 3, CREAM)
    text(p, 58, 59, "gold", (150, 90, 20), 2)
    text(p, 58, 74, "please", (150, 90, 20), 2) if art.text_width("PLEASE", 2) < 66 else None
    return p


def sandals():
    """Put off thy shoes from off thy feet (Exodus 3:5)."""
    p = Pic(62, 44)
    p.d.ellipse([4, 26, 60, 43], fill=(0, 0, 0, 50))
    for x, a in ((17, -12), (42, 10)):
        q = Pic(26, 42)
        q.d.rounded_rectangle([3, 1, 21, 39], 9, fill=(196, 140, 84), outline=BLACK)
        q.line([(4, 14), (12, 7), (20, 14)], BLACK, 5).line([(4, 14), (12, 7), (20, 14)], (120, 70, 40), 3)
        q.line([(4, 26), (20, 26)], (120, 70, 40), 4)
        p.paste(q.im.rotate(a, Image.NEAREST, expand=True), x - 14, 0)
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


def cloud_bank(w, h, rng, c=(150, 152, 170)):
    p = Pic(w, h)
    p.d.ellipse([w * 0.15, h * 0.24, w * 0.85, h * 0.76], fill=c)
    for i in range(22):
        x, y = rng.uniform(20, w - 20), rng.uniform(h * 0.25, h * 0.7)
        r = rng.uniform(16, 34)
        p.d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=c)
    p.outline()
    for i in range(16):
        x, y = rng.uniform(24, w - 24), rng.uniform(h * 0.25, h * 0.6)
        p.d.arc([x - 14, y - 10, x + 14, y + 12], 190, 320, fill=shade(c, 1.35), width=3)
    return p


def edges(s):
    """Where a way runs along a room's screen it gets its outline and its shade on this side of it."""
    z = s.z
    inroom = np.zeros((z.h, z.w), bool)
    for x, y, _ in z.rooms.values():
        inroom[y:y + 15, x:x + 33] = True
    f = (z.g == FLOOR) & ~inroom
    f[29:34, 84:86] = False                                                 # (there the palisade of the camp stands,
    f[14:36, 120:126] = False                                               #  and here the way down is painted all in one)
    for y, x in zip(*np.nonzero(f)):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = x + dx, y + dy
            if 0 <= a < z.w and 0 <= b < z.h and inroom[b, a] and z.g[b, a] == SOLID:
                X, Y = x * C, y * C
                if dx:
                    q = np.s_[Y:Y + C, X + C - 3:X + C] if dx > 0 else np.s_[Y:Y + C, X:X + 3]
                else:
                    q = np.s_[Y + C - 3:Y + C, X:X + C] if dy > 0 else np.s_[Y:Y + 3, X:X + C]
                s.a[q] = 0
    # and where it goes around a corner there, that is round
    r = 17
    path = z.g == FLOOR
    path[29:34, 84:86] = path[14:36, 120:126] = False
    for x, y, _ in z.rooms.values():
        for cy in range(y, y + 15):
            for cx in range(x, x + 33) if cy in (y, y + 14) else (x, x + 32):
                for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                    a, b = cx + dx, cy + dy
                    if z.g[cy, cx] != SOLID or not (0 <= a < z.w and 0 <= b < z.h) or not (path[b, a] and path[cy, a] and path[b, cx]) or inroom[cy, a] and inroom[b, cx]:
                        continue
                    X, Y = (cx + (dx > 0)) * C, (cy + (dy > 0)) * C         # the corner, and the middle of the bow in it
                    ox, oy = X - dx * r, Y - dy * r
                    sx, sy = -3 * inroom[cy, a], -3 * inroom[b, cx]         # (a room draws its line on the other side of the edge)
                    for u in range(r + 4):
                        for v in range(r + 4):
                            d = math.hypot(u, v) - (sx * u + sy * v) / max(1, u + v)
                            i, j = ox + dx * u - (dx < 0), oy + dy * v - (dy < 0)
                            if r <= d < r + 3:
                                s.a[j, i] = 0
                            elif d >= r + 3:
                                s.a[j, i] = s.a[Y + dy * 9, X + dx * 9]


def start(s):
    c = s.spot(0, 0, 47, 36)
    rng = c.rng
    xx, yy = c.grid()
    c.fill(xx >= 0, SAND)
    c.ground(xx > (0.9 + 0.3 * np.sin(yy / 41) + 0.2 * np.sin(yy / 17)) * C, *SANDY)
    way = c.way(15, 0.14)
    # mount Sinai, with its head in the cloud (Exodus 19:18). (All of it lies below the counter, which takes the upper left 7 x 2 cells.)
    low = lambda pts: [(0.30 + (x - 0.55) * 0.93, 9.35 + (y - 7.6) * 0.80) for x, y in pts]

    def scratch(pts, width):
        im = Image.new("L", (c.w, c.h), 0)
        ImageDraw.Draw(im).line([(x * C, y * C) for x, y in low(pts)], fill=255, width=width, joint="curve")
        return (np.asarray(im) > 0) & m

    m = c.poly(low([(0.55, 14.35), (0.75, 13.3), (1.3, 12.5), (1.42, 11.6), (1.95, 10.9), (2.02, 9.9), (2.5, 9.1), (2.7, 7.6), (3.3, 7.6), (3.45, 8.9), (3.95, 9.6), (4.0, 10.6), (4.5, 11.4), (4.62, 12.4), (5.05, 13.3),
                    (5.2, 14.1), (4.0, 14.5), (2.2, 14.55)]), 0.16, 7)
    c.fill(c.poly(low([(0.4, 14.3), (2.4, 14.9), (5.0, 14.55), (5.3, 14.0), (3, 13.6)]), 0.1, 8), (206, 172, 116))
    c.ring(m, 3)
    c.fill(m, (158, 134, 122))
    shade_ = c.poly(low([(3.05, 7.4), (3.6, 7.4), (4.1, 9.6), (4.7, 11.3), (5.3, 13.3), (5.4, 14.6), (3.9, 14.6), (4.1, 13.2), (3.4, 12.2), (3.75, 11.1), (3.0, 10.1), (3.2, 8.9)]), 0.16, 7)
    c.fill(m & shade_, (124, 102, 98))
    for pts in ([(0.9, 13.5), (1.7, 12.9), (2.3, 13.3), (3.1, 12.9)], [(1.6, 11.7), (2.3, 11.5), (2.8, 11.9)], [(2.2, 10.1), (2.8, 9.9)], [(4.2, 13.6), (4.7, 13.2)], [(3.7, 12.0), (4.2, 11.8)], [(3.4, 10.4), (3.8, 10.2)]):
        c.fill(scratch(pts, 3), (104, 84, 82))
    light = c.poly(low([(0.8, 14.2), (1.0, 13.4), (1.5, 12.6), (1.62, 11.7), (2.15, 11.0), (2.2, 10.0), (2.7, 9.2), (2.85, 7.6), (2.95, 7.6), (2.82, 9.4), (2.4, 10.2), (2.36, 11.2), (1.86, 11.9), (1.75, 12.8), (1.2, 13.6), (1.05, 14.3)]), 0.1, 5)
    c.fill(m & light, (186, 162, 146))
    line = [(3.2, 14.5), (2.2, 13.75), (3.95, 12.95), (2.35, 12.2), (3.6, 11.4), (2.55, 10.6), (3.2, 9.8), (2.9, 8.9)]          # up there he went, and down again he comes
    c.fill(scratch(line, 11), (104, 84, 82))
    c.fill(scratch(line, 7), (228, 204, 170))
    land(c, "pasture", "massif")                                            # (the sheepfold's pasture begins already here)
    for h, d, col in ((17, 9, (218, 184, 120)), (8, 5, (192, 150, 94))):    # (its banks rise only here: in the gardens the way is flat)
        k = np.minimum(1, (xx - 6) / (1.7 * C))
        c.cliffs(way, ~way & ~m & ((yy < 16 * C) | (yy > 21 * C) | (yy > 17 * C - (h + d) * k) & (yy < 20 * C + d * k)), [(h, d, col)], None)
    c.floor(way, TRACK, (247, 234, 204), (230, 210, 170))
    c.pebbles(way, 80)
    c.prints(way, s.z.ways[0], from_=2.2)
    for x, y in FOLD_GATE:
        c.put(pillar(), x, y)
    c.put(board(["back in", "40 days.", "Moses"], c=(222, 184, 122)), 1.55, 14.95)
    c.cell(sandals(), 3.75, 15.35)
    c.put(cloud_bank(214, 96, rng), 2.32, 8.62)
    c.take(0, 0, 5, 15)
    # the feast around the calf
    lawn = c.poly([(9.4, 15.5), (20, 15.1), (33.5, 15.2), (34, 21.6), (8.8, 21.8), (8.2, 18.4)], 0.25, 20)
    c.fill(lawn, (224, 188, 122))
    c.tint(lawn & (c.n150 > 0.56), (216, 178, 112), 1)
    c.ring(lawn, 2, (190, 150, 92))
    for x, w in ((8.9, 7.6), (16.5, 8.0), (24.5, 8.9)):
        c.cell(bunting(int(w * C), 20, int(w * 1.7)), x + w / 2 - 0.5, 15.0)
    for x in (8.9, 16.5, 24.5, 33.3):
        q = Pic(12, 110)
        q.box(3, 0, 8, 106, WOOD).disc(5.5, 4, 5, GOLD)
        c.cell(q, x - 0.5, 15.75)
    c.put(golden_calf(), 20.6, 17.75)
    c.put(gold_box(), 24.2, 19.05)
    c.put(grill(), 12.05, 18.55)
    c.take(9, 14, 33, 21)
    # and the desert
    for x, y, w, f in ((5.2, 23.5, 180, 0), (14, 25.6, 220, 1), (27, 24.4, 190, 0), (37, 27.5, 230, 1), (8, 30.6, 210, 0), (21, 31.4, 180, 1), (32, 32.0, 210, 0), (43.4, 21.6, 170, 0)):
        c.put(dune(w, int(w * 0.55), bool(f)), x, y)
    c.strew(lambda r: ripples(r, int(r.integers(2, 5)), int(r.integers(60, 100))), 14, ~dilate(way, 30) & ~m & ~lawn, 1, wide=1)
    c.strew(lambda r: tuft(r), 16, ~dilate(way, 30) & ~m & ~lawn, 1)
    c.strew(lambda r: rock(r, int(r.integers(16, 30)), int(r.integers(14, 24)), (206, 170, 118)), 10, ~dilate(way, 30) & ~m & ~lawn, 1)


# ----------------------------------------------- out of Jericho into the night

def bands(c, m, stops, f):
    """Colours one after the other along a field [f] (cells): (from here on, colour)."""
    for a, col in stops:
        c.fill(m & (f >= a), col)


def torch_post():
    """The gate of a camp: a thick post, a torch on it."""
    p = Pic(64, 78)
    p.d.ellipse([14, 44, 60, 74], fill=(0, 0, 0, 70))
    p.d.ellipse([2, 2, 62, 62], fill=(255, 190, 90, 60))
    p.d.ellipse([10, 10, 54, 54], fill=(255, 210, 120, 60))
    p.disc(31, 36, 18, (96, 84, 104)).disc(31, 34, 15, (150, 134, 150)).disc(31, 34, 10, None, (112, 98, 118, 255))
    p.poly([(22, 34), (24, 20), (29, 24), (32, 8), (37, 22), (41, 18), (40, 34), (31, 42)], (250, 130, 40))
    p.poly([(27, 34), (28, 25), (32, 18), (35, 27), (36, 34), (31, 38)], (255, 226, 110), None)
    return p


CAMP_GATE = ((84.85, 26.42), (84.85, 33.55))


def night(s):
    c = s.spot(66, 21, 21, 15)
    rng = c.rng
    every = np.ones((c.h, c.w), bool)
    xx, yy = c.grid()
    # Jericho's gardens go on for a bit, and around them the sun goes down
    c.ground(every, *OASIS)
    out = np.hypot(np.maximum(0, xx / C - 17), np.maximum(0, yy / C - 9)) + 0.10 * np.sin(yy / 13) + 0.08 * np.sin(xx / 17 + 1)
    f = np.minimum(xx / C + 0.5 * np.sin(yy / 40) + 0.25 * np.sin(yy / 17 + 1), 10.4 + 3.6 * out)
    sand = (xx / C + 0.7 * np.sin(yy / 30) > 3.2) & (out > 0.62 + 0.10 * np.sin((xx + yy) / 23)) & ((xx < 12 * C) | (xx > 17 * C) | (yy > 10.4 * C))
    c.fill(sand, SAND)
    bands(c, sand, [(11.2, (226, 180, 134)), (13.4, (196, 142, 136)), (15.6, (150, 118, 146)), (17.6, NIGHTLY[0])], f)
    c.tint(sand & (f >= 17.6) & (c.n150 > 0.60), (86, 88, 137), 1)
    c.tint(sand & (f >= 17.6) & (c.n150 < 0.36), (103, 105, 156), 1)
    dawn(c, sand & (yy < 8 * C) & (xx > 17 * C))                            # (above the way as everywhere around the camp)
    clay = (xx < 12.4 * C) & (yy < 10 * C)
    way = np.where(clay, c.way(12, 0.03), c.way(12, 0.08))
    # the track comes out of the town, with its kerb, and ends at a line
    kerb = dilate(way & clay, 15) & ~way & (yy < 10 * C)
    for (h, d), k in zip(((17, 9), (8, 5)), (0.90, 0.90)):
        q = dilate(raised(way, h), d) & ~way & ~kerb
        c.a[q] *= k
    c.fill(kerb, BLACK[:3])
    kerb = dilate(way & clay, 13) & ~way & (yy < 10 * C - 2)
    c.fill(kerb, (250, 246, 238))
    c.fill(kerb & (((xx + yy + 22 * C) // 34) % 2 == 0), (222, 70, 60))
    # the palisade of the camp begins with two torches
    logs = dilate(way, 24) & ~way & np.where(yy < 9 * C, xx > 19.35 * C, (xx > 18.4 * C) & (yy < 12.9 * C))
    c.drop(logs, ~way, 6, 9, 0.25)
    c.fill(logs, (70, 70, 112))
    log_tops(c, logs, 19, (118, 106, 124))
    c.floor(way, TRACK, None, None, dark=0.0)
    g = xx / C + 0.4 * np.sin(yy / 33 + 2)
    bands(c, way, [(9.0, TRACK), (12.4, (250, 226, 196)), (14.4, (232, 200, 194)), (16.4, (208, 192, 210)), (18.4, NIGHT_FLOOR)], g)
    c.fill(way & clay, (246, 208, 170))
    c.tint(way & clay & (c.n150 > 0.57), (242, 200, 160), 1)
    c.tint(way & ~(~dilate(~way, 7)), (120, 90, 110), 0.22)
    c.drop(~way, way, 0, 9, 0.16)
    line = way & (xx < 12.4 * C) & (yy >= 10 * C - 14) & (yy < 10 * C + 6)
    c.fill(line, (255, 252, 244))
    c.fill(line & ((xx // 10 + (yy - 6) // 10) % 2 == 0), TAR)
    c.pebbles(way & ~clay, 40, ((214, 190, 176), (255, 248, 236)))
    c.prints(way & ~clay, s.z.ways[1], (232, 206, 180), from_=2.0)
    q = Pic(134, 32)
    text(q, 67, 2, "finish", TAR, 4)
    c.cell(q, 10, 8.86)
    # what stands across the border of the garden, once more
    for x, y, r in ((19.0, 13.9, 44), (30.6, 13.6, 52), (32.3, 10.4, 44)):
        c.put(art.palm(r, 9, x, int(x * 7)), x - 16, y - 6)
    for x, y in CAMP_GATE:
        c.put(torch_post(), x - c.x0, y - c.y0)
    c.put(board(["and there was", "evening"], c=(226, 178, 116)), 4.6, 11.4)
    for x, y in ((17.4, 13.7), (16.6, 12.9), (18.2, 14.2), (20.2, 13.6)):       # the first stars, on the ground: glow-worms
        c.cell(art.firefly(1), x, y)
    c.put(art.palm(40, 9, 0.4, 6), 1.2, 13.4)
    c.put(bush(rng, (134, 144, 84)), 7.4, 13.6)
    free = ~dilate(way, 26)
    c.strew(lambda r: tuft(r, (120, 116, 92)), 9, free, 0)


# ----------------------------------------------------- the dunes with the caravan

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


def well():
    p = Pic(100, 100)
    p.disc(51, 54, 44, (0, 0, 0, 50), None)
    p.disc(47, 47, 42, shade(STONE, 0.9)).disc(47, 47, 28, (52, 110, 150))
    for i in range(14):
        a = i * math.pi / 7
        p.line([(47 + 28 * math.cos(a), 47 + 28 * math.sin(a)), (47 + 42 * math.cos(a), 47 + 42 * math.sin(a))], BLACK)
    p.box(2, 44, 92, 51, (150, 100, 58))
    p.line([(47, 51), (47, 62)], (201, 166, 107), 2)
    p.disc(47, 66, 10, (176, 122, 66)).disc(47, 66, 6, (90, 170, 210), None)
    return p


def load(kind):
    """What a camel carries, from above."""
    p = Pic(96, 66)
    if kind == "jars":
        for x, y in ((14, 20), (14, 46), (80, 20), (80, 46)):
            p.disc(x, y, 13, (204, 120, 72)).disc(x, y, 7, shade((204, 120, 72), 0.7)).disc(x, y, 4, (50, 32, 26), None)
    elif kind == "rugs":
        for x, c in ((4, (178, 48, 54)), (18, (60, 110, 160)), (66, (110, 150, 80)), (80, (200, 130, 50))):
            p.box(x, 4, x + 13, 60, c)
            for y in (10, 54):
                p.line([(x + 1, y), (x + 12, y)], (240, 214, 130), 2)
            p.oval(x, 0, x + 13, 8, shade(c, 1.4))
    elif kind == "harps":                                                   # so that is where they all come from
        import sprites as base
        h = np.array(base.originals()["harp0"].convert("RGBA"))             # (bare wood still: nobody shall run after these)
        k = h[..., :3].mean(axis=2, keepdims=True) / 255
        h[..., :3] = np.where(k < 0.12, h[..., :3], (np.array((236, 176, 116)) * (0.35 + 0.65 * k)).astype(np.uint8))
        h = Image.fromarray(h)
        for x in (0, 52):
            p.box(x, 8, x + 42, 58, (176, 124, 74)).box(x + 4, 12, x + 38, 54, (120, 80, 48))
            p.paste(h.resize((38, 38), Image.NEAREST), x + 2, 14)
    return p


def field(s):
    c = s.spot(88, 0, 45, 23)                                               # (its last two rows lie under Abner's picture; that leaves the foot of the red rock)
    rng = c.rng
    c.ground(np.ones((c.h, c.w), bool), *DUNES)
    way = c.way(17, 0.16)
    far = dawn(c)                                                           # (the night ends where Abner's camp does)
    evening(c)
    for x, y, w, fl in ((3.0, 2.0, 240, 0), (12, 1.2, 260, 1), (23, 2.4, 250, 0), (33.6, 1.4, 240, 1), (6.8, 6.45, 190, 1), (24.6, 6.35, 210, 0), (33.8, 6.4, 180, 1),
                        (3.2, 11.0, 150, 0), (2.7, 16.6, 170, 1)):
        c.put(dune(w, int(w * 0.5), bool(fl), ((246, 216, 152), (206, 164, 94), (178, 134, 70))), x, y)
    # at its eastern end the red rock begins, and the way goes down into it
    red = inside(c, "red")
    red_rock(c)
    c.cliffs(way, ~way & ~red, [(15, 9, (212, 172, 102)), (7, 5, (186, 142, 80))], None)
    c.cliffs(way, red & ~way, [(h, d, col) for (h, d), col in zip(WALLS, DEEP)], (56, 26, 32))
    c.floor(way, (254, 243, 214), (249, 235, 200), (236, 212, 164))
    for d, col in ((1.8, (250, 226, 206)), (1.1, (232, 208, 210)), (0.45, (208, 198, 218)), (0, NIGHT_FLOOR)):
        c.fill(way & c.cells((19, 17, 23, 22)) & (far < d), col)
    for _ in range(34):                                                     # the wind has drawn on it
        x, y = rng.uniform(5, 36), rng.uniform(7.5, 18.5)
        q = ripples(rng, int(rng.integers(2, 4)), int(rng.integers(50, 90)), (243, 226, 188))
        X, Y = int(x * C), int(y * C)
        if way[max(0, Y - 30):Y + 30, max(0, X - 60):X + 60].all():
            c.paste(q, X, Y)
    c.pebbles(way, 70)
    # somebody has gone before: out of the camp, around the camels, and down into the valley
    trail = spline([(109, 21.6), (109.1, 17.6), (110.0, 13.6), (111.6, 10.7), (114.0, 9.5), (116.6, 10.0), (119.2, 12.4), (120.8, 15.6), (121, 19), (121, 22)])
    c.prints(way, trail, (226, 200, 154), 0.6)
    # the camp's palisade begins here, at the two torches
    xx, yy = c.grid()
    logs = dilate(way, 24) & ~dilate(way, 3) & (yy > 20.75 * C) & (xx < 25 * C)
    c.drop(logs, ~way, 6, 9, 0.25)
    c.fill(logs, (70, 70, 112))
    log_tops(c, logs, 19, (118, 106, 124))
    c.fill(dilate(way, 3) & ~way & (yy > 20.75 * C) & (xx < 25 * C), BLACK[:3])
    rock_ = inside(c, "red", 15, 6) & ~dilate(way, 26) & west_of_the_way(c) & (yy > 19 * C)
    c.tint(rock_ & (far < 0.55), (104, 56, 88), 0.55)
    c.ring(rock_ & (far < 0), 2, (56, 26, 32))
    c.fill(rock_ & (far < 0), (92, 50, 82))
    # the caravan: five camels on one rope, and what they carry
    for y0, y1 in ((11.8, 18.6),):
        c.paste(art.pic_of(Image.new("RGBA", (6, int((y1 - y0) * C)), (150, 110, 70, 255))), 26.5 * C, (y0 + y1 + 1) / 2 * C)
    for i, (y, cl, l) in enumerate(((13.55, (54, 142, 104), "harps"), (15.5, (150, 90, 170), None), (17.45, (47, 107, 190), "jars"), (19.4, (214, 120, 50), "rugs"))):
        c.shadow(26.1, y + 0.3, 0.8, 1.05, 0.2)
        if l:
            c.cell(load(l), 26, y + 0.35)
        c.cell(art.camel(i % 3, cl), 26, y)
        if l is None:
            q = Pic(44, 60)
            q.oval(2, 4, 40, 56, (196, 156, 104)).line([(12, 14), (28, 20)], (150, 110, 70), 2).disc(20, 12, 4, (150, 110, 70))
            c.cell(q, 25.05, y + 0.35)
    c.take(24, 10, 27, 21)
    # their tent, with coffee for whoever comes by
    c.put(tent(262, 124, (96, 72, 62)), 15.5, 7.75)
    c.put(rug(96, 40, (44, 88, 140), (236, 200, 110)), 15.2, 9.25)
    c.put(tray(), 15.2, 9.2)
    for x, y, col in ((13.95, 9.2, (226, 150, 50)), (16.5, 9.2, (150, 90, 170))):
        c.put(cushion(col), x, y)
    c.put(well(), 8.5, 13.5)
    c.shadow(17.8, 13.9, 1.35, 1.2, 0.16)
    c.cell(art.palm(62, 9, 0.2, 11), 17.5, 13.45)
    for x in (106.95, 111.05):                                              # the back gate of the camp
        c.put(torch_post(), x - c.x0, 20.2)
    c.put(board(["and there was", "morning"], c=(238, 206, 140), posts=14), 15.6, 19.55)
    c.put(sign_camels(), 8.9, 19.62)
    c.put(board(["Egypt express"], c=(236, 190, 110), posts=14), 26.0, 6.35)
    q = Pic(112, 56)                                                        # the way out lies in a corner
    q.d.ellipse([20, 44, 84, 55], fill=(0, 0, 0, 50))
    q.box(48, 24, 54, 50, DARKWOOD)
    q.poly([(2, 3), (88, 3), (107, 16), (88, 30), (2, 30)], (232, 180, 140)).line([(4, 5), (87, 5)], (248, 214, 184))
    text(q, 45, 10, "valley", (96, 36, 34), 2)
    c.put(q, 30.0, 19.02)
    c.strew(lambda r: tuft(r), 10, ~dilate(way, 24), 0)
    c.strew(lambda r: rock(r, int(r.integers(14, 26)), int(r.integers(12, 20)), (206, 164, 104)), 8, ~dilate(way, 24), 0)


# ----------------------------------------- into the valley of the shadow

def shadow(s):
    c = s.spot(117, 20, 26, 16)
    rng = c.rng
    first = c.a[:3 * C].copy()                                              # (the dunes' last rows)
    every = np.ones((c.h, c.w), bool)
    c.ground(every, *REDROCK)
    c.strew(lambda r: crack(r, c=(130, 60, 54)), 9, None, 0, 0.2, wide=1)
    xx, yy = c.grid()
    aside = west_of_the_way(c)
    c.tint(aside & (night_from(c) < 0.55), (104, 56, 88), 0.55)
    m = aside & (night_from(c) < 0)                                         # (up to here it is night)
    c.ring(m, 2, (56, 26, 32))
    c.fill(m, (92, 50, 82))
    way = c.way(11, 0.10)
    c.cliffs(way, ~way, [(h, d, col) for (h, d), col in zip(WALLS, DEEP)], (56, 26, 32))
    c.floor(way, (240, 206, 188), (232, 196, 178), (206, 160, 146))
    bands(c, way, [(-1, (254, 243, 214)), (1.6, (251, 230, 202)), (3.2, (245, 217, 194)), (4.8, (240, 206, 188))], yy / C + 0.3 * np.sin(xx / 20))
    q = way & ~(~dilate(~way, 7))
    c.tint(q & (yy < 1.6 * C + 9 * np.sin(xx / 20)), (236, 212, 164), 0.8)
    c.tint(q & (yy >= 1.6 * C + 9 * np.sin(xx / 20)), (206, 160, 146), 0.8)
    c.drop(~way, way, 0, 13, 0.2)
    c.pebbles(way, 40, ((206, 166, 150), (252, 232, 220)))
    c.prints(way, np.concatenate([[(121, y) for y in np.arange(21, 30, 0.2)], s.z.ways[2]]), (226, 186, 168))
    # a fire, and the light it throws on the rock: the shadow in it is the game's (art_desert.shadow_play)
    glow = c.poly([(14.2, 14.4), (16.4, 11.3), (18.2, 10.45), (20.4, 10.62), (22.4, 10.4), (23.55, 11.7), (23.35, 14.0), (22.7, 15.55), (18.5, 15.78), (15.4, 15.6)], 0.4, 10) & ~dilate(way, 36) & (yy > 10.12 * C)
    c.ring(glow, 5, (196, 104, 82))
    c.fill(glow, (220, 132, 96))
    c.fill(c.poly([(14.5, 14.4), (16.8, 11.9), (18.5, 11.0), (20.6, 11.1), (22.1, 10.95), (22.9, 12.0), (22.7, 13.9), (21.9, 15.05), (18.4, 15.3), (15.6, 15.2)], 0.4, 10) & glow, (232, 150, 106))
    c.take(13, 9, 24, 15)
    c.put(board(["valley of the shadow", "fear no evil"], c=(206, 160, 130), posts=14), 8.3, 14.24)
    c.put(skull(), 23.9, 8.2)
    out = ~dilate(way, 40)
    c.strew(lambda r: rock(r, int(r.integers(16, 34)), int(r.integers(14, 26)), (170, 88, 74)), 5, out, 0)
    c.a[:C] = first[:C]
    keep = west_of_the_way(c)[:3 * C] & ~dilate(way, 26)[:3 * C]            # (and the foot of the rock beside the camp)
    c.a[:3 * C][keep] = first[keep]


# ------------------------------------------ dusk again: the witch's garden

def costume_rack():
    """Saul put on other raiment (1 Samuel 28:8). Here is where he got it."""
    p = Pic(250, 206)
    p.d.ellipse([10, 186, 240, 205], fill=(0, 0, 0, 56))
    for x in (18, 222):
        p.box(x, 48, x + 8, 196, WOOD)
    p.box(10, 58, 240, 66, shade(WOOD, 1.2))
    q = Pic(214, 44)
    rbox(q, 0, 0, 212, 41, 5, (120, 60, 130))
    text(q, 106, 5, "disguises", GOLD, 3)
    p.paste(q, 18, 4)
    for x, c, kind in ((44, (120, 100, 76), 0), (84, (230, 230, 236), 1), (126, (70, 130, 90), 2), (168, (60, 50, 80), 3), (204, (220, 170, 60), 0)):
        p.line([(x, 66), (x, 76)], BLACK, 2)
        p.poly([(x - 14, 80), (x, 74), (x + 14, 80), (x + 19, 150), (x - 19, 150)], c)
        if kind == 1:
            for u, v in ((-8, 96), (6, 108), (-6, 124), (8, 136)):
                p.d.ellipse([x + u - 5, v - 4, x + u + 5, v + 4], fill=(40, 36, 44))      # a cow
        elif kind == 2:
            for v in (92, 110, 128):
                p.line([(x - 13, v), (x + 13, v)], (240, 220, 120), 3)
        elif kind == 3:
            p.poly(star_points(x, 112, 9, 4), (240, 220, 120))
    p.box(14, 150, 236, 160, shade(WOOD, 1.1))
    for i, x in enumerate((38, 80, 124, 168, 208)):                         # noses, beards, spectacles
        if i % 2 == 0:
            for k in (-1, 1):
                p.d.ellipse([x + k * 9 - 8, 164, x + k * 9 + 8, 180], outline=BLACK, width=3)
            p.oval(x - 6, 170, x + 6, 184, (246, 150, 130))
        else:
            p.d.chord([x - 16, 156, x + 16, 188], 0, 180, fill=[(230, 230, 230), (200, 110, 50)][i // 2], outline=BLACK)
    return p


def closed_by_order():
    p = Pic(196, 132)
    p.d.ellipse([20, 116, 176, 131], fill=(0, 0, 0, 56))
    for x in (34, 150):
        p.box(x, 80, x + 8, 124, DARKWOOD)
    rbox(p, 2, 2, 190, 84, 4, CREAM)
    p.d.rounded_rectangle([6, 6, 186, 80], 3, outline=(190, 40, 44), width=3)
    text(p, 96, 13, "witchcraft", (150, 30, 40), 2)
    text(p, 96, 32, "forbidden!", (150, 30, 40), 2)
    text(p, 96, 55, "King Saul", (60, 40, 50), 2)
    q = Pic(150, 34)
    q.poly([(2, 4), (124, 1), (146, 15), (125, 30), (3, 28)], (206, 160, 104))
    text(q, 64, 8, "back door", (60, 40, 40), 2)
    p.paste(q, 44, 92)
    return p


def pumpkin(rng, c=(230, 130, 50)):
    p = Pic(50, 44)
    p.d.ellipse([4, 30, 47, 43], fill=(0, 0, 0, 56))
    for x0, x1 in ((3, 22), (28, 47), (10, 40)):
        p.oval(x0, 10, x1, 38, c)
    p.d.arc([18, 10, 32, 38], 90, 270, fill=shade(c, 0.7), width=2)
    p.line([(25, 11), (28, 3)], (90, 130, 60), 5)
    return p


def toadstool(rng, c=(206, 60, 70)):
    p = Pic(44, 46)
    p.d.ellipse([8, 34, 36, 44], fill=(0, 0, 0, 56))
    p.poly([(17, 22), (27, 22), (30, 40), (14, 40)], (240, 232, 214))
    p.d.chord([3, 4, 41, 42], 180, 360, fill=c, outline=BLACK)
    for x, y, r in ((13, 14, 3), (24, 9, 4), (32, 17, 3)):
        p.disc(x, y, r, WHITE, None)
    return p


def dead_tree(rng):
    p = Pic(150, 170)
    p.d.ellipse([46, 150, 116, 168], fill=(0, 0, 0, 56))
    c = (74, 58, 74)
    def limb(pts, w):
        p.d.polygon(ribbon(pts, w), fill=c, outline=BLACK)
    limb([(80, 160), (76, 120), (84, 84), (78, 50)], [30, 22, 18, 10])
    limb([(82, 92), (108, 66), (122, 34), (138, 24)], [13, 10, 7, 2])
    limb([(78, 104), (50, 84), (36, 50), (16, 40)], [13, 10, 7, 2])
    limb([(78, 54), (66, 28), (70, 6)], [10, 6, 2])
    limb([(112, 58), (130, 60), (144, 50)], [6, 4, 1])
    limb([(42, 66), (28, 74), (10, 68)], [6, 4, 1])
    p.oval(70, 108, 88, 132, (40, 30, 44))
    for x in (75, 83):
        p.disc(x, 118, 3, (250, 226, 90))
    return p


def witch_wall(c, way):
    """The witch's house from outside: its wall of field stones, all around it."""
    x0, y0, x1, y1 = (156 - c.x0) * C, (4 - c.y0) * C, (189 - c.x0) * C, (19 - c.y0) * C
    xx, yy = c.grid()
    house = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
    wall = (xx >= x0 - 17) & (xx < x1 + 17) & (yy >= y0 - 17) & (yy < y1 + 17) & ~house & ~way
    c.drop(wall, ~way & ~house, -8, 8, 0.2)
    c.drop(wall, ~way & ~house, 8, 8, 0.2)
    c.fill(wall, (52, 42, 62))
    c.drystone(wall, [(112, 98, 128), (98, 84, 114), (126, 110, 140)], 20, 15, (34, 26, 44))


def dusk(s):
    c = s.spot(130, 0, 62, 15)
    rng = c.rng
    xx, yy = c.grid()
    f = (13.6 - yy / C) + 0.5 * np.sin(xx / 55) + 0.3 * np.sin(xx / 21 + 1)
    was = c.a[:, -4 * C:].copy()
    evening(c)
    red_rock(c)
    way = c.way(14, 0.12)
    c.cliffs(way, ~way, [(18, 9, (118, 82, 100)), (9, 5, (90, 60, 82))], None)
    for (h, d), col, y0 in zip(WALLS, DEEP, (14.35, 13.7, 12.9, 11.8)):     # towards the valley its walls rise, one layer after the other
        q = dilate(raised(way, h), d) & ~way & (yy > (y0 + 0.12 * np.sin(xx / 9)) * C)
        c.ring(q & (yy > (y0 + 0.2) * C), 1, (56, 26, 32))
        c.fill(q, col)
    c.floor(way, (226, 206, 220), None, None)
    bands(c, way, [(-3, (222, 186, 176)), (0.7, (230, 198, 188)), (2.2, (232, 204, 204)), (3.8, (226, 203, 213)), (5.6, (214, 198, 220))], f)
    c.tint(way & (f < 0.7) & (c.n150 > 0.57), (212, 175, 166), 1)
    c.rim(way, 7, (176, 150, 176), 0.8)
    c.drop(~way, way, 0, 9, 0.18)
    c.pebbles(way, 40, ((186, 164, 186), (246, 236, 246)))
    c.prints(way, s.z.ways[3], (202, 182, 200))
    house = c.cells((26, 4, 58, 14))
    witch_wall(c, way)
    c.put(costume_rack(), 6.6, 4.4)
    c.put(closed_by_order(), 13.2, 11.55)
    c.put(dead_tree(rng), 24.35, 7.3 + 0.2)
    for x, y in ((3.0, 12.4), (4.3, 13.0), (5.4, 12.2), (8.6, 12.9)):
        c.put(pumpkin(rng, [(230, 130, 50), (214, 110, 46)][int(x * 7) % 2]), x, y)
    for x, y in ((14.6, 1.2), (15.7, 2.0), (12.9, 0.9), (22.6, 12.6), (23.6, 13.3), (21.9, 5.6)):
        c.put(toadstool(rng, [(206, 60, 70), (150, 70, 170)][int(x * 3) % 2]), x, y)
    c.put(rock(rng, 58, 44, (130, 104, 128)), 1.0, 8.6)
    c.put(rock(rng, 44, 34, (130, 104, 128)), 10.6, 9.4)
    c.strew(lambda r: tuft(r, (96, 86, 104)), 22, ~dilate(way, 26) & ~dilate(house, 20), 0)
    m = xx[:, -4 * C:] > (59.6 + 0.3 * np.sin(yy[:, -4 * C:] / 29)) * C
    c.a[:, -4 * C:][m] = was[m]


# --------------------------------------------- the very long snake's bones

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


def drift(w, h, c=SAND, l=(244, 220, 164)):
    """Sand blown over something."""
    p = Pic(w, h)
    rng = np.random.default_rng(w)
    pts = []
    for i in range(18):
        a = i * 2 * math.pi / 18
        r = rng.uniform(0.80, 1.0)
        pts.append((w / 2 + w / 2 * r * math.cos(a), h / 2 + h / 2 * r * math.sin(a)))
    p.poly(pts, c, None)
    p.poly([(w / 2 + (x - w / 2) * 0.74 - 5, h / 2 + (y - h / 2) * 0.62 - 7) for x, y in pts], l, None)
    return p


def long_snake(c, pts, step=0.42, drifts=(0.34, 0.62)):
    """The bones of a very, very long snake, half in the sand. It has bitten itself: so ends whoever plays on for too long."""
    b = (246, 240, 224)
    line = spline(pts, 0.05)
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
        r = 46 * min(1, 0.45 + 3 * t, 0.12 + 3.2 * (1 - t))
        u, v = dirs[i], np.array([-dirs[i][1], dirs[i][0]])
        for k in (-1, 1):
            if (i * 7 + k * 3) % 19 == 0:
                continue                    # a rib is missing here and there
            bones.append(curve(P[i], P[i] + v * k * r * 0.80 + u * 4, P[i] + v * k * r - u * 20 * r / 50, 7))
    for a in bones:
        p.line([(x + 3, y + 6) for x, y in a], (0, 0, 0, 56), 6)
    for w, col in ((8, BLACK), (6, b)):
        for a in bones:
            p.line(a, col, w)
            p.d.ellipse([a[-1][0] - w / 2, a[-1][1] - w / 2, a[-1][0] + w / 2 - 1, a[-1][1] + w / 2 - 1], fill=col)
    for i in range(0, n):
        t = i / n
        r = 10 * min(1, 0.7 + t, 0.4 + 2 * (1 - t))
        p.disc(P[i][0], P[i][1], r, b)
        p.disc(P[i][0] - 2, P[i][1] - 2, r * 0.35, (255, 255, 250), None)
    im = Image.new("RGBA", p.im.size, (0, 0, 0, 0))
    im.alpha_composite(p.im)
    c.paste(p, (x0 + x1) / 2 * C + C / 2, (y0 + y1) / 2 * C + C / 2)
    for t, w, hh in zip(drifts, (150, 128, 150), (92, 86, 80)):             # the wind has blown sand over some of it
        x, y = (q[int(t * n)] + 0.5) * C
        c.paste(drift(w, hh), x, y)
    h = Pic(120, 132)                                                       # its head, at the first point
    h.poly([(59, 10), (75, 18), (90, 44), (87, 72), (73, 90), (45, 90), (31, 72), (28, 44), (43, 18)], b)
    h.oval(37, 42, 54, 62, (60, 48, 44)).oval(64, 42, 81, 62, (60, 48, 44))
    for x in (45, 72):                                                      # it is dizzy
        h.line([(x - 5, 47), (x + 5, 57)], (250, 240, 220), 3).line([(x - 5, 57), (x + 5, 47)], (250, 240, 220), 3)
    h.oval(51, 19, 55, 28, (60, 48, 44), None).oval(63, 19, 67, 28, (60, 48, 44), None)
    h.poly([(46, 15), (54, 12), (48, -3)], (255, 252, 240)).poly([(64, 12), (72, 15), (70, -3)], (255, 252, 240))
    h.line([(59, 34), (59, 82)], shade(b, 0.8), 2)
    h.line([(45, 76), (52, 82)], shade(b, 0.8), 2).line([(73, 76), (66, 82)], shade(b, 0.8), 2)
    u = -dirs[0]
    im = art.turned(h, math.degrees(math.atan2(u[1], u[0])) + 90)
    x, y = (q[0] + 0.5) * C + u * 22
    c.paste(art.shadow(im, 56), x + 5, y + 9)
    c.paste(im, x, y)
    return q


def tombstone():
    p = Pic(150, 128)
    p.d.ellipse([12, 106, 142, 127], fill=(0, 0, 0, 56))
    g = (178, 176, 184)
    p.d.rounded_rectangle([20, 4, 130, 160], 50, fill=shade(g, 0.8), outline=BLACK)
    p.d.rounded_rectangle([15, 2, 124, 160], 50, fill=g, outline=BLACK)
    p.d.rectangle([0, 118, 150, 128], fill=(0, 0, 0, 0))
    p.box(6, 104, 136, 118, shade(g, 0.9))
    text(p, 70, 28, "game", (70, 66, 78), 3)
    text(p, 70, 52, "over", (70, 66, 78), 3)
    text(p, 70, 80, "9999", (170, 50, 50), 2)
    return p


def bones(s):
    c = s.spot(158, 19, 43, 17)
    rng = c.rng
    every = np.ones((c.h, c.w), bool)
    c.ground(every, *SANDY)
    land(c, "red", "lime", "canyon")
    way = c.way(15, 0.14)
    witch_wall(c, way)
    c.cliffs(way, ~way, [(17, 9, (218, 184, 120)), (8, 5, (192, 150, 94))], None)
    rock_ = inside(c, "canyon") & ~way
    c.cliffs(way, rock_, CANYON_WALLS, (84, 30, 32))
    c.floor(way, TRACK, (247, 234, 204), (230, 210, 170))
    xx, yy = c.grid()
    m = way & (xx > (41.7 + 0.22 * np.sin(yy / 17) + 0.1 * np.sin(yy / 7)) * C)
    canyon_floor(c, m)
    c.rim(way, 7, (230, 198, 158), 0.7)
    c.drop(~way, way, 0, 9, 0.16)
    c.pebbles(way, 60)
    c.prints(way, s.z.ways[4])
    long_snake(c, [(19.1, 7.9), (21.6, 9.1), (25.0, 9.5), (27.9, 8.2), (28.8, 5.0), (26.4, 2.2), (22.2, 1.7), (18.7, 3.7), (17.4, 7.4), (18.8, 10.9), (22.8, 12.2), (26.6, 12.2), (29.0, 11.2)], drifts=(0.17, 0.44, 0.86))
    c.take(16, 0, 30, 14)
    c.put(tombstone(), 23.6, 5.35)
    c.put(sign_snake(), 31.2, 12.9)
    c.put(sabra(rng), 13.4, 12.4)
    c.take(0, 0, 32, 0)
    out = ~dilate(way, 30) & ~dilate(rock_, 20) & (xx > 5 * C)
    c.strew(lambda r: ripples(r, int(r.integers(2, 5)), int(r.integers(60, 100))), 7, out, 1, wide=1)
    c.strew(lambda r: tuft(r), 14, out, 0)
    c.strew(lambda r: rock(r, int(r.integers(16, 30)), int(r.integers(14, 24)), (206, 170, 118)), 7, out, 0)


# ------------------------------------------------------ the giant's footprints

def sock(w=120, h=150, c=(240, 236, 224), d=(206, 60, 60)):
    """One of a pair. Two people can sleep in it."""
    p = Pic(w, h)
    p.poly([(w * 0.30, 6), (w * 0.74, 6), (w * 0.76, h * 0.52), (w * 0.62, h * 0.74), (w * 0.34, h * 0.96), (w * 0.10, h * 0.92), (w * 0.06, h * 0.76), (w * 0.28, h * 0.58)], c)
    for i in range(4):
        y = 14 + i * 17
        p.d.polygon([(w * 0.30 + 1, y), (w * 0.745, y), (w * 0.75, y + 8), (w * 0.30, y + 8)], fill=d)
    p.d.chord([w * 0.04, h * 0.74, w * 0.34, h * 0.98], 60, 300, fill=d, outline=BLACK)
    p.poly([(w * 0.42, h * 0.60), (w * 0.60, h * 0.58), (w * 0.58, h * 0.72), (w * 0.44, h * 0.74)], (110, 150, 200))       # a patch
    p.poly([(w * 0.30, 6), (w * 0.74, 6), (w * 0.76, h * 0.52), (w * 0.62, h * 0.74), (w * 0.34, h * 0.96), (w * 0.10, h * 0.92), (w * 0.06, h * 0.76), (w * 0.28, h * 0.58)], None)
    return p


def giant_line():
    """Washing day in Gath."""
    p = Pic(376, 214)
    for x in (10, 362):
        p.box(x - 5, 6, x + 5, 204, DARKWOOD)
        p.d.ellipse([x - 14, 198, x + 16, 210], fill=(0, 0, 0, 50))
    l = curve((10, 16), (186, 44), (362, 16), 30)
    p.line(l, BLACK, 5).line(l, (226, 206, 160), 3)
    p.paste(sock(), 24, 26)
    # his shirt: XXXXL
    c = (206, 90, 70)
    p.poly([(176, 34), (206, 30), (226, 42), (262, 42), (282, 30), (312, 34), (340, 76), (310, 94), (300, 80), (302, 190), (186, 190), (188, 80), (178, 94), (148, 76)], c)
    p.d.chord([222, 26, 266, 62], 0, 180, fill=shade(c, 0.7), outline=BLACK)
    rbox(p, 194, 104, 296, 140, 4, CREAM)
    text(p, 245, 112, "xxxxl", (150, 40, 40), 3)
    for x in (60, 100, 196, 292):
        y = np.interp(x, [q[0] for q in l], [q[1] for q in l])
        p.box(x - 3, y - 9, x + 4, y + 13, (240, 214, 150))
    return p


def giant_sandal():
    p = Pic(230, 120)
    p.d.ellipse([8, 88, 224, 118], fill=(0, 0, 0, 56))
    c = (176, 118, 70)
    p.poly([(8, 72), (14, 50), (70, 42), (150, 40), (206, 52), (222, 74), (206, 96), (120, 102), (30, 100)], shade(c, 0.7))
    p.poly([(8, 62), (16, 42), (70, 32), (150, 30), (206, 42), (222, 64), (206, 84), (120, 90), (30, 90)], c)
    p.poly([(24, 60), (30, 48), (72, 40), (148, 38), (198, 48), (208, 64), (196, 76), (120, 82), (38, 80)], shade(c, 1.35), None)
    for a, b, m in (((72, 34), (66, 92), (118, 22)), ((168, 32), (170, 86), (206, 26))):
        q = curve(a, m, b, 12)
        p.line(q, BLACK, 17).line(q, (120, 66, 44), 14)
    return p


def big_print(k=1.0):
    p = Pic(int(34 * k) + 2, int(62 * k) + 2)
    c = (226, 204, 158)
    p.d.ellipse([5 * k, 9 * k, 30 * k, 40 * k], fill=c)
    p.d.ellipse([8 * k, 36 * k, 27 * k, 60 * k], fill=c)
    for i, (x, r) in enumerate(((8, 4.6), (15, 3.8), (21, 3.4), (26, 3.0), (31, 2.6))):
        p.d.ellipse([(x - r) * k, (5 + i * 1.2 - r) * k, (x + r) * k, (5 + i * 1.2 + r) * k], fill=c)
    return p


def prints(s):
    c = s.spot(218, 12, 40, 24)
    rng = c.rng
    every = np.ones((c.h, c.w), bool)
    c.ground(every, *MEADOWS)
    xx, yy = c.grid()
    red = xx / C < 18.1 + 0.6 * np.sin(yy / 60) + 0.35 * np.sin(yy / 23)
    red = (blur(red, 10) + 0.16 * c.n40) > 0.5
    c.drop(red, ~red, 6, 8, 0.2)
    c.ring(red, 3, (84, 30, 32))
    strata(c, red)
    c.rim(red, 6, (246, 186, 128), 0.8)
    land(c, "lime")
    way = c.way(14, 0.12)
    c.cliffs(way, red & ~way, CANYON_WALLS, (84, 30, 32))
    c.ring(way, 3)
    canyon_floor(c, way)
    g = xx / C + (13 - yy / C) * 0.35 + 0.3 * np.sin(yy / 30)
    bands(c, way, [(18.6, (247, 233, 200))], g)
    c.rim(way, 7, (222, 196, 154), 0.8)
    c.drop(~way, way, 0, 9, 0.16)
    # he came this way this morning
    line = s.z.ways[5]
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
    for i, t in enumerate(np.arange(1.0, d[-1] - 0.6, 1.75)):
        x, y = np.interp(t, d, line[:, 0]), np.interp(t, d, line[:, 1])
        u = np.interp(t + 0.4, d, line[:, 0]) - x, np.interp(t + 0.4, d, line[:, 1]) - y
        k = 0.52 if i % 2 else -0.52
        n = math.hypot(*u) or 1
        q = big_print(0.92)
        if i % 2:
            q = art.pic_of(art.mirrored(q))
        c.paste(art.turned(q, math.degrees(math.atan2(u[1], u[0])) + 90), (x - c.x0 + 0.5 - u[1] / n * k) * C, (y - c.y0 + 0.5 + u[0] / n * k) * C)
    c.put(board(["to Gath 5", "bring a sling"], c=(232, 190, 130), posts=20), 12.4, 4.7)
    c.put(sabra(rng), 8.0, 4.6)
    c.put(rock(rng, 60, 44, (214, 104, 72)), 5.0, 5.3)
    c.put(giant_line(), 24.35, 14.9)
    water(c, xx >= 34 * C)                                                  # the brook flows on
    c.take(34, 13, 39, 23)
    c.put(giant_sandal(), 31.1, 16.3)
    c.put(tree(rng, 110, 90, (122, 150, 84)), 21.2, 19.6)
    out = ~dilate(way, 26) & ~dilate(red, 20)
    c.strew(lambda r: tuft(r, (128, 146, 70)), 16, out, 0)
    c.strew(lambda r: flower(r, [(250, 250, 244), (240, 90, 80), (250, 214, 80)][int(r.integers(0, 3))]), 12, out, 0)
    c.strew(lambda r: rock(r, int(r.integers(14, 28)), int(r.integers(12, 20)), (214, 104, 72)), 8, red & ~dilate(way, 30), 0)


# ----------------------------------------------------- behind him, the sea

def towel(c1, c2, w=54, h=100):
    p = Pic(w + 4, h + 6)
    p.box(3, 5, w + 3, h + 5, (0, 0, 0, 40), None)
    p.box(1, 1, w, h, c1)
    for y in range(10, h - 6, 18):
        p.d.rectangle([2, y, w - 1, y + 7], fill=c2)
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
    for i, c in enumerate([(224, 60, 49), (250, 248, 240), (47, 107, 224), (250, 248, 240), (242, 194, 0), (250, 248, 240)]):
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


def matkot():
    """The national sport: two bats, one ball."""
    p = Pic(104, 70)
    for x, y, a, c in ((26, 30, -24, (232, 190, 120)), (72, 32, 30, (222, 170, 100))):
        q = Pic(64, 64)
        q.box(29, 38, 35, 60, (150, 90, 50))
        q.disc(32, 24, 18, c)
        q.disc(32, 24, 14, c, (150, 100, 56, 255))
        p.paste(q.im.rotate(a, Image.NEAREST), x - 32, y - 28)
    p.disc(50, 10, 5, (60, 60, 66))
    p.dot(48, 8, (200, 200, 200))
    return p


def kiosk():
    """Ice cream, at the gate to the pier: closed, everybody is at the fight."""
    p = Pic(116, 104)
    p.poly([(12, 30), (114, 30), (114, 100), (12, 100)], (0, 0, 0, 50), None)
    wall = (76, 176, 190)
    p.box(8, 40, 102, 94, wall)
    for x in range(20, 102, 12):
        p.line([(x, 72), (x, 93)], shade(wall, 0.84))
    p.box(18, 46, 92, 66, (44, 58, 78))
    for x, c in ((30, (250, 214, 70)), (46, (240, 130, 160)), (62, (126, 200, 120)), (78, (250, 246, 236))):
        p.poly([(x - 5, 58), (x + 5, 58), (x, 67)], (222, 166, 96))
        p.disc(x, 55, 6, c)
    p.box(4, 66, 106, 73, (214, 160, 98))
    for i in range(8):
        x = 3 + i * 13
        c = (224, 60, 49) if i % 2 == 0 else (250, 248, 240)
        p.d.pieslice([x, 40, x + 13, 53], 0, 180, fill=c, outline=BLACK)
        p.box(x, 20, x + 13, 46, c)
    p.box(51, 30, 57, 42, (222, 184, 130))                                  # one with a bite out of it, as big as a man
    p.d.rounded_rectangle([42, 1, 66, 34], 11, fill=(224, 60, 49), outline=BLACK)
    p.d.rectangle([43, 13, 65, 22], fill=(250, 214, 70))
    p.d.rectangle([43, 23, 65, 31], fill=(110, 190, 90))
    p.d.line([(47, 7), (47, 26)], fill=(255, 255, 255), width=2)
    q = Pic(98, 44)                                                         # (whoever is in it has hung this out and gone)
    rbox(q, 0, 0, 94, 40, 3, CREAM)
    text(q, 47, 4, "gone to", (170, 40, 40), 2)
    text(q, 47, 22, "the fight", (170, 40, 40), 2)
    p.paste(q, 8, 50)
    return p


def lifebuoy(r=17):
    """On its post, at both ends of the gate."""
    n = 2 * r + 8
    p = Pic(n, n)
    x = y = r + 2
    p.disc(x + 3, y + 5, r, (0, 0, 0, 56), None)
    for i in range(8):
        p.d.pieslice([x - r, y - r, x + r, y + r], i * 45 + 22, i * 45 + 67, fill=(224, 60, 49) if i % 2 else (250, 248, 240))
    p.disc(x, y, r, None)
    p.disc(x, y, r * 0.5, (176, 122, 66)).disc(x, y, 2, (110, 70, 40), None)
    return p


def duck_ring():
    """The giant could not swim."""
    p = Pic(176, 156)
    y = (255, 214, 60)
    p.d.ellipse([10, 40, 172, 154], fill=(0, 0, 0, 50))
    p.oval(6, 34, 160, 142, y).oval(48, 62, 120, 112, SAND)
    p.d.arc([16, 42, 150, 132], 200, 290, fill=(255, 244, 170), width=6)
    p.oval(48, 62, 120, 112, None)
    p.poly([(146, 74), (170, 58), (164, 92)], shade(y, 0.9))
    p.oval(20, 6, 82, 66, y)
    p.poly([(24, 36), (2, 40), (4, 50), (26, 50)], (240, 128, 40))
    p.disc(42, 28, 7, WHITE).disc(40, 28, 3, BLACK)
    rbox(p, 86, 112, 146, 132, 3, CREAM)
    text(p, 116, 115, "gol.", (150, 60, 40), 2)
    return p


def sea(s):
    c = s.spot(266, 0, 14, 36)
    rng = c.rng
    every = np.ones((c.h, c.w), bool)
    xx, yy = c.grid()
    c.ground(every, (206, 204, 138), (0.56, (196, 194, 126)))
    x = xx / C
    f = x + 0.45 * np.sin(yy / C * 0.8) + 0.3 * np.sin(yy / C * 1.9 + 1) + 0.9 * c.n40
    c.ground(f > 3.6, *SANDY)
    shore = 9.2 + 0.55 * np.sin(yy / C * 0.8) + 0.35 * np.sin(yy / C * 1.9 + 1) + 1.0 * c.n40
    for off, col in ((-1.5, (222, 191, 129)), (-0.85, (206, 172, 114)), (0, (244, 250, 250)), (0.16, (126, 200, 216)), (1.05, (88, 172, 212)), (2.0, SEA)):
        c.fill(x > shore + off, col)
    c.fill(x > 12.9, SEA)
    way = c.way(8, 0.03)
    deck = way & (x > 7.2)
    c.floor(way, (246, 232, 190), (238, 222, 176), (214, 196, 146))
    wood = np.empty((c.h, c.w, 3), np.float32)
    k = np.random.default_rng(5).random(c.w // 24 + 2)[xx // 24]
    wood[:] = np.array((196, 148, 92), np.float32) * (0.92 + 0.16 * k)[..., None]
    wood[xx % 24 == 0] = (120, 82, 50)
    c.drop(deck, ~way, 6, 14, 0.25)
    c.ring(deck, 3)
    c.fill(deck, wood)
    for y0 in (17.12, 19.6):                                                # its beams, with nails
        q = deck & (yy >= y0 * C) & (yy < y0 * C + 7)
        c.tint(q, (150, 104, 62), 0.7)
    for a in range(int(7.2 * C) + 10, c.w, 24):
        for b in (int(17 * C) + 17, int(20 * C) - 20):
            c.a[b:b + 2, a:a + 2] = (90, 60, 40)
    c.fill((x > 7.2) & (x < 7.2 + 3 / C) & way, BLACK[:3])
    for y in (16.15, 19.85):
        c.cell(lifebuoy(), 7.05, y)
    c.put(kiosk(), 5.85, 14.25)
    c.put(umbrella(r=46), 6.4, 11.2)
    c.put(towel((60, 150, 200), (250, 250, 240), 48, 86), 5.4, 12.0)
    c.put(matkot(), 6.2, 8.0)
    c.put(duck_ring(), 6.2, 22.25)
    c.put(castle(), 6.0, 25.4)
    c.put(ball(), 7.6, 24.0)
    c.put(shell(), 7.4, 12.9)
    c.put(starfish(), 7.6, 20.9)
    c.put(umbrella((47, 107, 224)), 5.6, 30.2)
    c.put(towel((240, 150, 60), (250, 250, 240), 50, 92), 6.4, 33.4)
    c.strew(lambda r: tuft(r), 8, f < 5.0, 0)


def plain(c):
    """Nothing but the ground, for what has no scene yet."""
    c.fill(np.ones((c.h, c.w), bool), SAND)
    way = c.way(14, 0.12)
    c.floor(way, TRACK, (247, 234, 204), (230, 210, 170))


SCENES = {}
for _n in ("start", "night", "field", "shadow", "dusk", "bones", "prints", "sea"):         # the ways first: the rooms' screens lie over them
    if _n in globals():
        SCENES[_n] = globals()[_n]
for _n in ("few_sheep", "under_the_bell", "jericho", "dont_wake_abner", "valley", "endor", "the_climb", "red_canyon", "goliath"):
    SCENES[_n] = lambda s, n=_n: globals().get(n, plain)(s.room(n))


def paint(only=()):
    only = {m for n in only for m in (n, *NEAR.get(n, ()))}
    s = World(zone_desert.build(), only)
    if only:
        s.load()
    else:
        country(s)
    for n, f in SCENES.items():
        if not only or n in only:
            f(s)
    edges(s)
    return s


if __name__ == "__main__":
    paint(sys.argv[1:]).write()
