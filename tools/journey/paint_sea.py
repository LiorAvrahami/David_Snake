"""The sea's scenery: islands in the shallows, a ship at the pier, the bottom
of the sea with its walls of water, the lighthouse, Saul's galley, the raft,
the whale, and the edge of the world, where the water pours down and the
rainbow begins."""
import glob
import math
import os

import numpy as np
from PIL import Image, ImageDraw

import art_sea as art
import zone_sea
from art_sea import curve, ribbon, turned
from paint import C, SEA, SKY, SLICE, Scenery, blur, dilate, noise, shift, up
from sprites import BLACK, Pic, shade
from worldlib import ASSETS, FLOOR, GAP, SOLID, spline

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
SKIN = (62, 84, 134)            # the whale
TONGUE = art.TONGUE
BACK = (178, 203, 228)          # and where one walks on it
RAINBOW = [(228, 48, 48), (244, 140, 36), (250, 222, 60), (76, 184, 80), (84, 190, 240), (52, 92, 214), (140, 70, 190)]


class Sea(Scenery):
    """The canvas, worked on in windows (cells x0, y0, x1, y1)."""

    def soft(self, m, r):
        """A cell mask blurred to a field 0..1 (its edge at 0.5)."""
        p = np.pad(m, 2, mode="edge")
        return blur(up(p), r)[2 * C:-2 * C, 2 * C:-2 * C]

    def win(self, x0, y0, x1, y1):
        return np.s_[max(0, int(y0 * C)):min(self.h, int(y1 * C)), max(0, int(x0 * C)):min(self.w, int(x1 * C))]

    def on(self, w):
        """A canvas that is a window of this one."""
        o = object.__new__(Sea)
        o.a = self.a[w]
        o.h, o.w = o.a.shape[:2]
        o._grid = None
        return o

    def ring_in(self, m, w, width, but=None, color=(0, 0, 0)):
        """A line around a mask, worked out in a window, and not on [but]."""
        q = dilate(m[w], width) & ~m[w]
        if but is not None:
            q &= ~but[w]
        self.a[w][q] = color

    def put(self, im, cx, cy):
        """A prop at a cell (fractions allowed); nothing else will be strewn there."""
        im = im.im if isinstance(im, Pic) else im
        self.cell(im, cx, cy)
        w, h = im.size[0] / C / 2, im.size[1] / C / 2
        self.take(int(cx + 0.5 - w), int(cy + 0.5 - h), int(cx + 0.5 + w), int(cy + 0.5 + h))

    def shape(self, pts, x0=0.0, y0=0.0):
        """The mask of a polygon (cells, their edges on whole numbers) and
        the window it lies in."""
        x = [int(round((a + x0) * C)) for a, _ in pts]
        y = [int(round((b + y0) * C)) for _, b in pts]
        w = np.s_[max(0, min(y) - 24):min(self.h, max(y) + 25), max(0, min(x) - 24):min(self.w, max(x) + 25)]
        im = Image.new("L", (w[1].stop - w[1].start, w[0].stop - w[0].start), 0)
        ImageDraw.Draw(im).polygon([(a - w[1].start, b - w[0].start) for a, b in zip(x, y)], fill=255)
        return np.asarray(im) > 0, w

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

    def save(self, colors=256):
        """As Scenery.save, with a palette that spares the small things: of
        the two colours told apart least (weighed by how much there is of
        them) the rarer goes, until few enough are left."""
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
        print(len(u), "colours")
        return self.image()


def kinds(z, *names):
    return np.isin(z.kind, names) & (z.g == FLOOR)


def down(m, h):
    """The mask and the [h] pixels under it."""
    out = m.copy()
    n = 1
    while n < h:
        k = min(n, h - n)
        out |= shift(out, 0, k)
        n += k
    return out


# ----------------------------------------------------- the way under the sea

def sea_bed(s, z, cells, where, color, rng):
    """The bottom of a parted way, in a window of cells [where]: walls of
    water around it, all inside its cells, so that the closed sea covers
    them; outside a line of floats, which tells the way from the water when
    it is closed."""
    w = s.win(*where)
    o = s.on(w)
    x0, y0 = w[1].start, w[0].start
    mine = up(cells)[w]
    bad = ~up(z.g == FLOOR)[w]
    # a lighter line on the water along it
    o.fill(dilate(mine, 7) & bad & (np.abs(o.a - SEA).sum(2) < 60), NEAR)
    # the walls: a high one above, where one sees its front, narrow ones else
    inner = ~(down(bad, 24) | dilate(bad, 7))
    inner = (blur(inner, 6) > 0.5) & mine
    o.fill(mine, (44, 112, 180))
    o.fill(mine & down(bad, 15), (70, 150, 212))
    xs = np.arange(o.w)
    streak = (noise((1, o.w), 9, 5)[0] > 0.56)[None, :] | (xs % 37 < 3)[None, :]
    o.fill(mine & streak & down(bad, 24) & ~down(bad, 7), (92, 170, 224))
    o.fill(mine & (down(bad, 6) | dilate(bad, 3)), (176, 224, 240))
    o.fill(mine & dilate(inner, 3) & ~inner, BLACK[:3])
    o.fill(inner, BED)
    big = noise((o.h, o.w), 90, 8)
    o.tint(inner & (big > 0.58), (240, 218, 168), 1)
    o.tint(inner & (big < 0.36), (222, 194, 136), 1)
    o.fill(inner & down(~inner, 9) & ~dilate(~inner, 2), (206, 178, 124))
    # ripples in the sand
    yy, xx = np.mgrid[0:o.h, 0:o.w]
    for _ in range(int(cells.sum() * 0.9)):
        cy, cx = [int(v) for v in rng.choice(np.argwhere(cells))]
        x, y = (cx + rng.random()) * C - x0, (cy + rng.random()) * C - y0
        q = int(rng.integers(10, 17))
        im = Image.new("L", (2 * q + 2, 12), 0)
        ImageDraw.Draw(im).arc([0, 2, 2 * q, 16], 215, 325, fill=255, width=2)
        m = np.asarray(im) > 0
        a, b = int(x) - q, int(y) - 5
        if a > 0 and b > 0 and a + m.shape[1] < o.w and b + m.shape[0] < o.h and inner[b:b + m.shape[0], a:a + m.shape[1]].all():
            o.a[b:b + m.shape[0], a:a + m.shape[1]][m] = (208, 178, 122)


def borders(z, cells):
    """The outline of some path cells against what is not path: lists of
    corner points, clockwise around the cells."""
    floor = z.g == FLOOR
    nxt = {}
    for cy, cx in np.argwhere(cells):
        for a, b, dx, dy in (((0, 0), (1, 0), 0, -1), ((1, 0), (1, 1), 1, 0), ((1, 1), (0, 1), 0, 1), ((0, 1), (0, 0), -1, 0)):
            if not floor[cy + dy, cx + dx]:
                nxt[(cx + a[0], cy + a[1])] = (cx + b[0], cy + b[1])
    ends = set(nxt.values())
    out = []
    while nxt:
        p = next((q for q in nxt if q not in ends), next(iter(nxt)))
        line = [p]
        while p in nxt:
            p = nxt.pop(p)
            line.append(p)
        out.append(line)
    return out


def beside(line, d):
    """The points [d] pixels outside a clockwise outline of cells, one
    pixel apart."""
    pts = [(x * C, y * C) for x, y in line]
    out = []
    n = len(pts)
    closed = pts[0] == pts[-1]
    for i in range(n - 1):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        l = abs(bx - ax) + abs(by - ay)
        ux, uy = (bx - ax) // l, (by - ay) // l
        nx, ny = uy, -ux                                    # outwards
        a, b = 0, l
        def turn(j, k):
            (px, py), (qx, qy), (rx, ry) = pts[j], pts[k], pts[(k + 1) % n if k + 1 < n else 1]
            return np.sign((qx - px) * (ry - qy) - (qy - py) * (rx - qx))
        before = turn(i - 1, i) if i else (turn(n - 2, 0) if closed else 0)
        after = turn(i, i + 1) if i + 2 < n else (turn(n - 2, 0) if closed else 0)
        if before < 0:
            a = d
        if after < 0:
            b = l - d
        out += [(ax + ux * t + nx * d, ay + uy * t + ny * d) for t in range(a, b)]
        if after > 0:                                       # around the corner
            m = int(d * 1.6)
            out += [(bx + d * (nx * math.cos(t * math.pi / 2 / m) + ux * math.sin(t * math.pi / 2 / m)),
                     by + d * (ny * math.cos(t * math.pi / 2 / m) + uy * math.sin(t * math.pi / 2 / m))) for t in range(1, m)]
    return out


def floats(s, z, cells, color, dry, step=15, r=5):
    """A rope with floats along the edges of a way under water."""
    for line in borders(z, cells):
        pts = [p for p in beside(line, 12) if 0 <= p[0] < s.w and 0 <= p[1] < s.h and not dry[int(p[1]), int(p[0])]]
        if len(pts) < 20:
            continue
        for x, y in pts:
            x, y = int(x), int(y)
            s.a[y:y + 2, x:x + 2] = (250, 246, 232)
        for i in range(0, len(pts), step):
            c = color if (i // step) % 2 == 0 else (250, 248, 240)
            p = Pic(2 * r + 3, 2 * r + 3)
            p.disc(r + 1, r + 1, r, c)
            p.d.point([(r - 1, r - 2), (r, r - 2), (r - 1, r - 1)], fill=shade(c, 1.6))
            s.paste(p, *pts[i])


# ---------------------------------------------------------------- the paths

def boards(s, m, w, color, line, step=24, lie=False, seed=5, spread=0.16):
    """Planks in a window: across the way, or along it."""
    o = s.on(w)
    m = m[w]
    y0, x0 = w[0].start, w[1].start
    yy, xx = np.mgrid[y0:y0 + o.h, x0:x0 + o.w]
    t = yy if lie else xx
    k = np.random.default_rng(seed).random(t.max() // step + 2)[t // step]
    c = np.array(color, np.float32) * (1 - spread / 2 + spread * k)[..., None]
    c[t % step == 0] = line
    o.fill(m, c)


def pier(s, way):
    w = s.win(0, 14, 10, 18)
    way = way.copy()
    way[w] = True                                           # (under the barrel, too)
    m = np.zeros_like(way)
    m[w] = True
    o = s.on(s.win(0, 13, 10, 19))
    o.a[(down(m, 14) & ~way)[13 * C:19 * C, :10 * C]] *= 0.75
    s.ring_in(m, s.win(0, 13, 10, 19), 3, way)
    boards(s, m, w, WOOD, (120, 82, 50))
    for y in (14 * C + 5, 18 * C - 12):
        o = s.on(np.s_[y:y + 7, 0:10 * C])
        o.a[:] = o.a * 0.3 + np.array((150, 104, 62), np.float32) * 0.7
    for x in range(10, 10 * C, 24):
        for y in (14 * C + 17, 18 * C - 20):
            s.a[y:y + 2, x:x + 2] = (90, 60, 40)


def ship(s, way, z):
    """The ship at the pier: hull, shields and oars; its deck is the way."""
    side = [(14.9, 6.1), (16.5, 8.2), (17.42, 10.6), (17.5, 13), (17.5, 17), (17.3, 19.2), (16.4, 21.3), (15.3, 22.12)]
    pts = [(13.5, 4.5)] + side
    right = [tuple(p) for p in spline(pts, 0.25)]
    line = right + [(27 - x, y) for x, y in right[::-1]]
    hull, w = s.shape(line)
    o = s.on(w)
    dry = ~way[w]
    o.a[shift(hull, 10, 16) & ~hull] *= 0.78
    # oars
    p = Pic(o.w + 200, o.h)
    im = p.im
    x0, y0 = w[1].start, w[0].start
    for i in range(8):
        y = (10.9 + 1.05 * i) * C
        for k in (1, -1):
            if k < 0 and 12.8 < y / C < 19.2 or k > 0 and y / C < 12.5:     # (the pier, the isle)
                continue
            ax, bx = (17.3, 19.7) if k > 0 else (9.7, 7.3)
            a, b = (ax * C - x0 + 100, y - y0), (bx * C - x0 + 100, y - y0 + 22)
            p.line([a, b], BLACK, 7).line([a, b], (206, 164, 108), 5)
            t = lambda u, v: (b[0] + (a[0] - b[0]) * u / 118 - v * (b[1] - a[1]) / 118 * -k, b[1] + (a[1] - b[1]) * u / 118 + v)
            p.poly([t(-4, 0), t(4, -7), t(36, -6), t(42, 0), t(36, 6), t(4, 7)], (226, 188, 132))
    s.paste(p, x0 + o.w / 2, y0 + o.h / 2)
    o.ring(hull, 2)
    o.fill(hull, (112, 68, 40))
    for d, c in ((5, (160, 104, 58)), (12, (92, 56, 34)), (13, (214, 160, 100)), (17, (92, 56, 34)), (18, (170, 122, 74))):
        o.fill(~dilate(~hull, d), c)
    inside = ~dilate(~hull, 18)
    yy, xx = np.mgrid[y0:y0 + o.h, x0:x0 + o.w]
    o.fill(inside & (xx % 24 == 0), (138, 94, 56))
    # the deck
    m = way.copy()
    m[:, :10 * C] = False
    m[:, 17 * C + 1:] = False
    m[22 * C + 4:] = False
    m[:7 * C] = False
    dw = s.win(9.8, 7, 17.2, 22.2)
    s.ring_in(m, dw, 3)
    boards(s, m, dw, (226, 186, 130), (188, 144, 92), seed=8, spread=0.10)
    rng = np.random.default_rng(4)
    for x in range(10 * C, 17 * C, 24):                     # butts and nails
        y = int(rng.integers(7 * C, 10 * C))
        while y < 22 * C:
            if m[y, x + 1] and m[y, min(s.w - 1, x + 22)]:
                s.a[y, x:x + 24] = (188, 144, 92)
                s.a[y - 4:y - 2, x + 11:x + 13] = (150, 108, 66)
                s.a[y + 4:y + 6, x + 11:x + 13] = (150, 108, 66)
            y += int(rng.integers(3 * C, 6 * C))
    # a compass laid into it
    p = Pic(128, 128)
    a, b = (206, 160, 104), (178, 130, 80)
    p.disc(63, 63, 50, None, b).disc(63, 63, 44, None, b)
    for i in range(8):
        r, t = (58 if i % 2 == 0 else 34), i * math.pi / 4
        q = (63 + r * math.sin(t), 63 - r * math.cos(t))
        for k, c in ((-1, a), (1, b)):
            u = t + k * math.pi / 8
            p.poly([(63, 63), q, (63 + 14 * math.sin(u), 63 - 14 * math.cos(u))], c, b)
    s.cell(p, 13, 17.2)
    # shields along the sides
    for i in range(9):
        y = 10.9 + 1.0 * i
        for k in (1, -1):
            if k < 0 and 13.4 < y < 18.7:
                continue
            x = 13.5 + k * 3.86
            s.paste(art.shield(i + (k < 0)), x * C, y * C)
    s.paste(art.horsehead(), 13.5 * C - 6, 4.3 * C)
    # what lies in the bow and at the stern
    s.paste(art.coil(15), 13.5 * C, 6.75 * C)
    s.paste(art.capstan(), 13.5 * C + 5, 9.05 * C + 5)
    s.paste(art.barrel(), 11.15 * C, 10.25 * C)
    s.paste(art.barrel(), 15.85 * C, 10.25 * C)
    s.paste(art.coil(12), 15.75 * C, 21.2 * C)
    s.paste(art.crate(), 11.3 * C, 21.2 * C)
    # the mast's top
    s.paste(art.crowsnest(), 13.5 * C + 6, 13.5 * C + 7)


def galley(s):
    """Saul's own ship, alongside the round island: red and gold, a carpet to
    run up and down on, and enough spears for a long day."""
    mid = 30.33                                             # (his back is there, his arms reach over it)
    side = [(31.18, 26.0), (31.81, 27.6), (32.03, 29.4), (32.05, 32.5), (31.88, 34.6), (31.53, 35.75)]
    right = [tuple(p) for p in spline([(mid, 24.75)] + side, 0.25)]
    line = right + [(2 * mid - x, y) for x, y in right[::-1]]
    hull, w = s.shape(line)
    o = s.on(w)
    y0, x0 = w[0].start, w[1].start
    o.a[shift(hull, 10, 16) & ~hull] *= 0.78
    o.ring(hull, 2)
    o.fill(hull, (112, 26, 34))
    for d, c in ((4, (190, 48, 48)), (11, (120, 28, 36)), (12, art.GOLD), (16, (150, 104, 30)), (17, (170, 122, 74))):
        o.fill(~dilate(~hull, d), c)
    inside = ~dilate(~hull, 17)
    yy, xx = np.mgrid[y0:y0 + o.h, x0:x0 + o.w]
    o.fill(inside & (xx % 24 == 12), (138, 94, 56))
    # the carpet
    a, b = int((mid - 0.6) * C), int((mid + 0.6) * C)
    m = (xx >= a) & (xx < b) & (yy >= 28.6 * C) & (yy < 35.3 * C)
    o.ring(m, 1)
    o.fill(m, art.GOLD)
    m = m & (xx >= a + 4) & (xx < b - 4)
    o.fill(m, (186, 40, 50))
    o.fill(m & (yy % 48 < 2) & (abs(xx - mid * C) < 9), (214, 72, 72))
    # the rolled up sail on its yard, the mast's top
    p = Pic(220, 60)
    p.d.rounded_rectangle([18, 26, 214, 50], 9, fill=(0, 0, 0, 56))
    p.d.rounded_rectangle([3, 20, 212, 27], 3, fill=(150, 104, 62), outline=BLACK)
    p.d.rounded_rectangle([14, 13, 201, 34], 9, fill=(250, 244, 230), outline=BLACK)
    for x in range(28, 190, 32):
        p.poly([(x, 14), (x + 15, 14), (x + 11, 33), (x - 4, 33)], (206, 52, 48), None)
    for x in (50, 78, 138, 166):
        p.line([(x, 12), (x, 35)], (120, 82, 50), 3)
    s.paste(p, mid * C + 2, 27.05 * C)
    s.paste(art.crowsnest(), mid * C + 6, 27.0 * C + 7)
    s.paste(art.throne(), mid * C + 2, 28.75 * C)
    s.paste(art.spear_barrel(), (mid - 1.04) * C, 30.2 * C)
    s.paste(art.spear_barrel(), (mid - 1.02) * C, 34.35 * C)
    s.paste(art.coil(11), (mid + 1.0) * C, 34.75 * C)
    for i in range(6):
        for k in (1, -1):
            s.paste(art.crowned_shield(), (mid + k * 1.62) * C, (28.9 + 1.05 * i) * C)
    s.paste(art.golden_saul(), mid * C, 24.75 * C)


def raft(s, way, z):
    """Logs tied together, a fold for one sheep."""
    x0, y0, x1, y1 = 42, 27, 51, 34
    p = Pic((x1 - x0) * C + 60, (y1 - y0) * C + 60)
    rng = np.random.default_rng(12)
    n = 14
    p.box(20, 34, (x1 - x0) * C + 52, (y1 - y0) * C + 52, (0, 0, 0, 60), None)
    for i in range(n):
        y = 30 + i * 24
        a, b = int(rng.integers(8, 19)), (x1 - x0) * C + 60 - int(rng.integers(8, 19))
        c = shade((176, 126, 76), float(rng.uniform(0.92, 1.06)))
        p.d.rounded_rectangle([a, y, b, y + 23], 9, fill=c, outline=BLACK)
        p.oval(a - 3, y, a + 11, y + 23, (226, 190, 136)).oval(a + 1, y + 6, a + 7, y + 17, (200, 158, 104), None)
        p.oval(b - 11, y, b + 3, y + 23, (226, 190, 136)).oval(b - 7, y + 6, b - 1, y + 17, (200, 158, 104), None)
    s.paste(p, (x0 + x1) / 2 * C, (y0 + y1) / 2 * C)
    m = np.zeros_like(way)
    w = s.win(x0, y0, x1, y1)
    m[w] = way[w]
    s.ring_in(m, s.win(x0 - 1, y0 - 1, x1 + 1, y1 + 1), 3, way)
    boards(s, m, w, (214, 168, 108), (156, 110, 66), lie=True, seed=3, spread=0.12)
    for x in (x0 * C + 30, (x0 + x1) * C // 2 - 6, x1 * C - 42):           # the ropes
        o = s.on(np.s_[y0 * C + 2:y1 * C - 2, x:x + 12])
        yy = np.arange(o.h)[:, None]
        xx = np.arange(12)[None, :]
        o.a[:] = np.where(((yy + xx) % 8 < 2)[..., None], (150, 112, 66), (228, 200, 146))
        o.a[:, 0] = o.a[:, 11] = (110, 78, 46)
    p = Pic(130, 116)                                       # where the sheep sleeps
    for _ in range(150):
        a, r, t = rng.random() * 6.3, rng.random() ** 0.5, rng.random() * 3.2
        x, y, l = 64 + 50 * r * math.cos(a), 57 + 43 * r * math.sin(a), rng.integers(6, 12)
        p.line([(x - l * math.cos(t), y - l * math.sin(t)), (x + l * math.cos(t), y + l * math.sin(t))],
               [(244, 214, 116), (228, 190, 88), (250, 228, 150)][int(rng.integers(0, 3))], 2)
    s.cell(p, 45, 29)
    w = s.win(51, 30, 54, 33)
    m[:] = False
    m[w] = way[w]
    s.drop(m, ~way, 4, 12, 0.25)
    s.ring_in(m, s.win(51, 29, 54, 34), 3, way)
    boards(s, m, w, (222, 178, 118), (150, 104, 62), seed=11)


def rainbow(s):
    """Line for line as the next zone goes on with it."""
    y = [17 * C + k for k in (0, 28, 55, 82, 110, 137, 165, 192)]
    s.a[y[0] - 3:y[-1] + 3, 92 * C + 4:] = 0
    for i, c in enumerate(RAINBOW):
        s.a[y[i]:y[i + 1], 92 * C:] = c


def edge(s, n40, rng):
    """Where the world ends: the water pours over, into the sky."""
    xx, yy = s.grid()
    w = s.win(90, 0, 100, 36)
    o = s.on(w)
    x, y = xx[w], yy[w]
    rim = (92.75 + 0.30 * np.sin(yy[:, :1] / C * 0.9) + 0.22 * np.sin(yy[:, :1] / C * 2.3 + 1) + 0.12 * np.sin(yy[:, :1] / C * 6.1)) * C
    o.fill(x > rim - 60, NEAR)
    o.fill(x > rim - 34, SHOAL)
    o.fill(x > rim, SKY)
    # the falling water: streaks, longer and shorter, thinner and thinner
    r = np.random.default_rng(9)
    yb = 0
    while yb < s.h:
        h = int(r.integers(3, 9))
        l = r.uniform(1.6, 4.6) * C
        c = [(150, 210, 240), (174, 222, 246), (208, 236, 250), (132, 198, 236)][int(r.integers(0, 4))]
        e = rim[min(s.h - 1, yb), 0]
        m = (y >= yb) & (y < yb + h) & (x > e) & (x < e + l)
        o.fill(m, c)
        yb += h
    for _ in range(170):                                    # drops
        yb, l = int(r.integers(0, s.h - 4)), r.uniform(1.0, 5.2)
        e = rim[yb, 0] + l * C
        if e < 98.4 * C:
            k = int(r.integers(6, 26))
            m = (y >= yb) & (y < yb + int(r.integers(2, 4))) & (x > e) & (x < e + k)
            o.fill(m, (236, 247, 253) if r.random() < 0.6 else (160, 214, 242))
    # foam on the brink
    im = Image.new("L", (o.w, o.h), 0)
    d = ImageDraw.Draw(im)
    for yb in range(0, s.h, 9):
        e = rim[yb, 0] - w[1].start
        q = r.uniform(6, 14)
        a = r.uniform(-6, 10)
        d.ellipse([e + a - q, yb - q, e + a + q, yb + q], fill=255)
    m = np.asarray(im) > 0
    o.ring(m, 2, (190, 226, 242))
    o.fill(m, FOAM)


def whale(s, way, z):
    """She lies there with her mouth open, and David walks in."""
    up_ = [(65.1, 18.7), (65.05, 17.5), (65.8, 16.2), (67.8, 15.3), (71.0, 14.95), (75, 15.15), (79.5, 15.9), (84, 16.35), (87.6, 16.1), (90.0, 15.7), (91.4, 16.1)]
    low = [(91.6, 22.0), (90.4, 23.0), (87.4, 23.9), (83, 24.8), (78.5, 25.5), (73.5, 26.0), (69.2, 25.9), (66.4, 25.0), (65.15, 23.7), (65.1, 22.3)]
    line = [tuple(p) for p in spline(up_, 0.25)] + [tuple(p) for p in spline(low, 0.25)]
    # the flukes
    fl1 = [(88.4, 16.6), (90.0, 15.5), (91.3, 14.0), (92.9, 13.0), (94.3, 12.95), (94.5, 13.5), (93.8, 14.5), (93.3, 15.7), (93.0, 17.1), (90.5, 17.6)]
    fl2 = [(90.5, 21.2), (93.0, 20.9), (93.2, 22.0), (93.6, 23.1), (94.3, 24.2), (94.1, 24.8), (92.8, 24.8), (91.3, 24.1), (90.0, 23.0), (88.4, 22.4)]
    w = s.win(64, 12.5, 95.5, 27)
    o = s.on(w)
    x0, y0 = w[1].start, w[0].start
    masks = []
    for f in (line, [tuple(p) for p in spline(fl1, 0.25)], [tuple(p) for p in spline(fl2, 0.25)]):
        im = Image.new("L", (o.w, o.h), 0)
        ImageDraw.Draw(im).polygon([(x * C - x0, y * C - y0) for x, y in f], fill=255)
        masks.append(np.asarray(im) > 0)
    body, fins = masks[0], masks[1] | masks[2]
    m = body | fins
    dark = shift(m, 8, 20) & ~m
    dark[:, int(92.2 * C) - x0:] = False
    o.a[dark] *= 0.80
    o.ring(m, 3)
    o.fill(m, SKIN)
    o.fill(m & ~shift(m, 0, 12), shade(SKIN, 1.22))
    o.fill(m & ~shift(m, 0, 5), shade(SKIN, 1.42))
    o.fill(m & ~shift(m, 0, -16), shade(SKIN, 0.82))
    p = Pic(o.w, o.h)                                       # ribs in her tail
    for k, x, y, a, b in ((1, 92.0, 16.3, 93.5, 13.6), (1, 91.2, 16.0, 92.4, 13.7), (1, 90.5, 16.1, 91.4, 14.5),
                          (-1, 92.1, 21.7, 93.3, 24.2), (-1, 91.2, 22.2, 92.0, 23.9)):
        g = curve((x * C - x0, y * C - y0), ((x * 0.6 + a * 0.4 - 0.25) * C - x0, (y * 0.4 + b * 0.6) * C - y0), (a * C - x0, b * C - y0), 12)
        p.line(g, shade(SKIN, 0.72), 4)
    ribs = (np.asarray(p.im)[..., 3] > 0) & ~dilate(~m, 8)
    o.fill(ribs, shade(SKIN, 0.72))
    p = Pic(o.w, o.h)
    q = lambda x, y: ((x) * C - x0, (y) * C - y0)
    # the mouth: dark, with her baleen like two combs
    mouth = [(64.6, 18.75), (65.5, 18.35), (67.3, 18.3), (68.9, 18.8), (69.75, 19.7), (69.9, 20.5), (69.75, 21.3), (68.9, 22.2), (67.3, 22.7), (65.5, 22.65), (64.6, 22.25)]
    pts = [q(*v) for v in spline(mouth, 0.2)]
    lip = [q(x + (0.16 if x > 68 else 0), 20.5 + (y - 20.5) * 1.12) for x, y in spline(mouth, 0.2)]
    p.poly(lip, shade(SKIN, 1.42))
    p.poly(pts, (84, 34, 62))
    # smile
    for k in (-1, 1):
        g = [q(x, 20.5 + k * y) for x, y in curve((65.3, 2.35), (67.5, 4.9), (71.0, 3.5), 18)]
        p.line(g, shade(SKIN, 0.55), 5)
        g = [q(x, 20.5 + k * y) for x, y in curve((70.7, 3.05), (71.3, 3.4), (71.5, 4.0), 8)]
        p.line(g, shade(SKIN, 0.55), 5)
        # cheeks
        a = q(70.0, 20.5 + k * 2.95)
        p.oval(a[0] - 26, a[1] - 13, a[0] + 26, a[1] + 13, (214, 120, 140), None)
    # the blowhole's hill
    a = q(77.5, 20.5)
    p.oval(a[0] - 66, a[1] - 58, a[0] + 66, a[1] + 58, shade(SKIN, 1.22), None)
    p.oval(a[0] - 54, a[1] - 48, a[0] + 54, a[1] + 48, shade(SKIN, 0.75), None)
    # barnacles, spots
    r = np.random.default_rng(2)
    for x, y, n in ((74.0, 16.4, 5), (75.6, 24.4, 6), (80.2, 17.0, 4), (85.4, 23.8, 4), (72.8, 20.4, 3)):
        for _ in range(n):
            a = q(x + r.uniform(-0.7, 0.7), y + r.uniform(-0.35, 0.35))
            k = int(r.integers(4, 8))
            p.disc(a[0], a[1], k, (226, 214, 190), shade(SKIN, 0.5)).disc(a[0], a[1], max(1, k - 4), (120, 104, 96), None)
    for x, y in ((71.9, 18.7), (72.6, 19.1), (72.1, 22.1), (74.4, 18.3), (74.9, 22.8), (73.7, 21.6), (75.4, 18.9)):
        a = q(x, y)
        k = int(r.integers(5, 12))
        p.oval(a[0] - k, a[1] - k * 0.7, a[0] + k, a[1] + k * 0.7, shade(SKIN, 1.22), None)
    p.d.rectangle([0, 0, 65 * C - x0 - 1, o.h], fill=(0, 0, 0, 0))          # there the sea's way is
    s.paste(p, x0 + o.w / 2, y0 + o.h / 2)
    # the tongue and the back
    for y in range(int(18.2 * C), int(22.8 * C)):           # her lips' edge
        if not way[y, 65 * C + 2]:
            s.a[y, 65 * C:65 * C + 3] = BLACK[:3]
    m = s.soft(kinds(z, "tongue") | (z.xx < 61) & (z.xx > 57) & (z.yy >= 9) & (z.yy <= 10), 20) > 0.5
    m[:, :61 * C] = False                                   # (there its tip goes on: decor)
    w = s.win(61, 8, 70, 23)
    o = s.on(w)
    o.a[shift(m, 5, 9)[w] & ~m[w]] *= 0.82
    s.ring_in(m, w, 3)
    o.fill(m[w], TONGUE)
    o.fill(m[w] & ~dilate(~m[w], 7), shade(TONGUE, 1.07))
    p = Pic(o.w, o.h)
    y0, x0 = w[0].start, w[1].start
    p.line([(x * C - x0, y * C - y0) for x, y in spline([(68.0, 20.5), (66.2, 20.45), (64.6, 20.1), (63.4, 19.0), (63.0, 17.2), (63.0, 12.6), (62.75, 10.9), (62.0, 10.1), (60.9, 10.0)], 0.2)], shade(TONGUE, 0.90), 4)
    s.paste(p, x0 + o.w / 2, y0 + o.h / 2)
    m = np.zeros_like(way)
    m[:, 76 * C:92 * C] = way[:, 76 * C:92 * C]
    w = s.win(76.5, 16, 92.4, 24)
    s.ring_in(m, w, 3, way)
    o = s.on(w)
    m = m[w]
    o.fill(m, BACK)
    o.fill(m & down(~m, 9), (150, 178, 210))
    big = noise(m.shape, 80, 4)
    o.tint(m & (big > 0.60) & ~down(~m, 9), (192, 215, 236), 1)


# ------------------------------------------------------- what stands around

def posts(s, x0, y0, x1, y1, color, lie):
    """The piles a bridge comes to lie on (its cells): they stand there
    before it does."""
    c = art.base.COLORS[color]
    for i in range((x1 - x0 if lie else y1 - y0) + 2):
        for k in (0, 1):
            x, y = (x0 + i, y0 + k * (y1 - y0 + 1)) if lie else (x0 + k * (x1 - x0 + 1), y0 + i)
            x, y = x * C + (0 if lie else 13 * k - 7), y * C + (13 * k - 7 if lie else 0)
            p = Pic(30, 32)
            p.d.ellipse([3, 9, 29, 31], fill=(0, 0, 0, 50))
            p.disc(13, 14, 9, (120, 80, 48)).disc(13, 12, 9, (176, 122, 66)).disc(13, 12, 5, c)
            s.paste(p, x + 2, y + 2)


def greenery(s, isle, way, n40):
    """Grass on the islands, away from the way and the water."""
    m = ~dilate(~isle, 24) & ~dilate(way, 15)
    m = (blur(m, 11) + 0.5 * n40) > 0.52
    m &= ~dilate(way, 9)
    s.ring(m, 2, (150, 150, 84))
    s.fill(m, GREEN)
    s.tint(m & ~shift(m, 0, 7) & ~shift(m, 5, 5), (146, 204, 110), 1)
    rng = np.random.default_rng(12)
    ys, xs = np.nonzero(m[::6, ::6])
    for i in rng.choice(len(ys), 420):
        x, y = xs[i] * 6, ys[i] * 6
        if y > 12 and 8 < x < s.w - 8 and m[y, x] and m[y - 8, x - 5] and m[y - 8, x + 5]:
            for dx, h in ((-3, 4), (0, 7), (3, 5)):
                s.a[y - h:y, x + dx:x + dx + 1] = (84, 150, 66)


def marks(s, m, rng, n):
    """The way's sand: little dents, a shell now and then."""
    ys, xs = np.nonzero(~dilate(~m, 14)[::4, ::4])
    for i in rng.choice(len(ys), n):
        x, y = int(xs[i]) * 4, int(ys[i]) * 4
        k = rng.random()
        if k < 0.80:
            s.a[y:y + 2, x:x + int(rng.integers(4, 9))] = (232, 214, 172)
            s.a[y + 2:y + 4, x + 2:x + 5] = (232, 214, 172)
        else:
            p = Pic(17, 17)
            p.d.pieslice([1, 3, 15, 17], 205, 335, fill=[(250, 214, 200), (246, 222, 150)][int(rng.integers(0, 2))], outline=(200, 160, 120))
            s.paste(p, x, y)


def on_the_bed(s):
    """What lies on the bottom, and who looks on."""
    put = s.cell
    # the first way: Egypt's chariots never got out
    put(art.wheel(), 35.2, 7.5)
    put(art.pharaoh(), 38.6, 6.95)
    put(turned(art.wheel(18), 20), 40.6, 7.9)
    put(art.starfish(), 33.8, 6.8)
    put(art.shell(), 36.9, 8.05)
    put(art.starfish(11, (236, 96, 110), 0.9), 41.6, 6.9)
    put(art.crab(), 36.9, 6.9)
    # the long one
    put(turned(art.anchor(), 25), 50.2, 18.4)
    put(art.starfish(14, (236, 96, 110)), 47.4, 18.2)
    put(art.shell((246, 222, 150)), 52.4, 18.9)
    put(turned(art.chest_flat(), 0), 54.6, 18.35)
    put(art.jar(), 54.7, 21.0)
    put(art.starfish(), 52.6, 22.3)
    put(art.shell(), 50.4, 23.7)
    put(art.fishbone(), 47.8, 23.3)
    put(turned(art.jar((150, 170, 120)), -30), 44.6, 22.9)
    put(art.starfish(12, (250, 190, 80), 0.1), 42.0, 23.5)
    put(art.crab(1), 49.2, 22.9)
    put(art.shell((246, 222, 150)), 39.6, 21.6)
    put(art.wheel(20), 40.5, 20.0)
    put(art.starfish(13, (236, 96, 110), 0.5), 41.9, 18.3)
    put(art.shell(), 38.2, 17.8)
    put(art.jar((120, 150, 170)), 36.0, 18.7)
    put(art.starfish(12, (250, 190, 80), 0.6), 33.6, 19.4)
    put(art.fishbone(), 34.4, 22.6)
    put(art.shell((250, 214, 206)), 33.7, 24.4)
    # the third
    put(art.starfish(), 58.5, 23.6)
    put(turned(art.fishbone(), 70), 59.9, 21.2)
    put(art.shell((246, 222, 150)), 58.4, 18.9)
    put(turned(art.jar((206, 122, 76)), 20), 59.6, 15.4)
    put(art.shell((250, 214, 206)), 58.4, 12.6)
    put(art.starfish(12, (250, 190, 80), 0.6), 58.3, 10.4)
    # corals at the foot of the walls, fish in them
    for i, (x, y) in enumerate(((33.7, 5.95), (39.7, 5.95), (42.2, 5.95), (45.4, 17), (53.1, 17), (56.1, 17), (45.6, 22), (50.2, 22), (40.8, 17), (35.9, 17))):
        im = art.coral([(240, 110, 120), (250, 170, 80), (190, 120, 210), (250, 206, 110)][i % 4], i + 1, 26 + i % 3 * 4)
        s.paste(im, (x + 0.5) * C, y * C + 30 - im.im.size[1] / 2 + 9)
    for i, (x, y) in enumerate(((35.5, 6), (40.9, 6), (48.4, 17), (51.0, 17), (54.0, 17), (43.6, 22), (48.8, 22), (41.95, 17), (39.0, 17))):
        s.paste(art.face(i * 2 + i // 5), (x + 0.5) * C, y * C + 16)


def props(s):
    put = s.put
    # beside the pier: a landing with the day's catch, and one who counts it
    p = Pic(136, 60)
    p.box(4, 6, 130, 58, (0, 0, 0, 60), None).box(0, 0, 126, 50, (164, 118, 72))
    for x in range(14, 126, 14):
        p.line([(x, 1), (x, 49)], (120, 82, 50))
    s.paste(p, 6.5 * C, 13.38 * C)
    s.paste(art.barrel(16), 5.65 * C, 13.2 * C)
    b = art.barrel(16, top=(70, 150, 200))
    for x, y, c in ((12, 12, (250, 170, 50)), (21, 16, (190, 204, 220)), (13, 22, (226, 92, 86))):
        b.oval(x - 7, y - 4, x + 7, y + 4, c).dot(x - 4, y - 1, BLACK)
    s.paste(b, 6.42 * C, 13.45 * C)
    p = Pic(64, 82)                                         # more of it in his way, in a crate (closed: Saul may stand on it)
    p.box(10, 34, 60, 80, (0, 0, 0, 80), None)
    for x, y, c in ((15, 5, (170, 190, 212)), (37, 1, (240, 120, 90))):
        p.poly([(x - 9, 32), (x - 7, y + 21), (x - 2, y + 12), (x + 2, y + 12), (x + 7, y + 21), (x + 9, 32)], c)
        p.line([(x - 4, y + 24), (x + 4, y + 24)], shade(c, 0.8))
        p.poly([(x - 2, y + 13), (x - 6, y + 8), (x - 11, y), (x, y + 6), (x + 11, y), (x + 6, y + 8), (x + 2, y + 13)], shade(c, 0.84))
    p.box(4, 28, 50, 74, (92, 62, 60)).box(4, 28, 50, 63, (142, 96, 84))
    for x in (15, 27, 39):
        p.line([(x, 29), (x, 62)], (104, 68, 62)).line([(x, 64), (x, 73)], (64, 42, 44))
    p.box(4, 32, 50, 38, (176, 126, 104)).box(4, 53, 50, 59, (176, 126, 104))
    for x in (9, 21, 33, 45):
        p.dot(x, 35, BLACK).dot(x, 56, BLACK)
    p.box(3, 27, 51, 75, None).box(4, 28, 50, 74, None)
    s.cell(p, 5.1, 16.79)
    # the pier's posts, and a rope to the ship's bow
    for x, y in ((0.9, 13.9), (3.2, 13.9), (9.0, 13.75), (1.9, 18.15), (4.6, 18.15), (7.3, 18.15)):
        p = Pic(34, 36)
        p.d.ellipse([4, 12, 33, 35], fill=(44, 118, 184))
        p.disc(14, 17, 11, (112, 74, 46)).disc(14, 13, 11, (186, 134, 84)).disc(14, 13, 6, None, (140, 96, 58))
        s.paste(p, x * C, y * C)
    line = curve((9.0 * C, 13.6 * C), (8.2 * C, 10.6 * C), (10.15 * C, 9.5 * C), 14)
    p = Pic(s.w // 4, 18 * C)
    p.line(line, BLACK, 6).line(line, (214, 178, 118), 4)
    s.paste(p, s.w / 8, 9 * C)

    # the island with the palms
    for cx in (14.5, 4.5):
        s.cell(art.shrub(int(cx), 17), cx - 0.45, 30.06)
        s.cell(art.boulder(34, 28, 3), cx + 0.55, 30.12)
    put(art.shrub(3, 20), 7.5, 26.7)
    put(art.boulder(40, 34, 5), 10.6, 25.4)
    put(art.stones(), 7.0, 34.4)
    put(art.chest(), 3.75, 34.0)
    put(art.shrub(6, 17, flower=(250, 206, 60)), 4.2, 26.2)
    put(art.pot(), 16.4, 25.7)
    put(art.shrub(8, 20), 16.7, 34.6)
    put(art.boulder(44, 36, 7), 10.7, 35.2)

    # the sandbank
    s.cell(turned(art.rowing_boat(46, 142, (240, 190, 60)), 90), 26.05, 26.0)
    s.cell(art.boulder(80, 46, 5), 22.5, 23.0)
    s.cell(art.boulder(64, 42, 9), 23.75, 23.06)

    # Moses' rock, the isle in front of it
    put(art.tablets(), 32.55, 3.55)
    put(art.hammock(), 23.45, 1.85)
    put(art.shrub(11, 21), 19.1, 3.1)
    put(art.boulder(46, 38, 2), 17.75, 6.75)
    put(art.shrub(12, 17, flower=(250, 206, 60)), 17.9, 3.95)
    put(art.shrub(13, 18), 26.6, 12.4)
    put(art.boulder(40, 34, 9), 29.0, 11.0)
    put(art.shrub(15, 20), 31.6, 10.9)
    for y, i in ((5.5, 4), (8.5, 8)):
        s.cell(art.boulder(46, 88, i), 28.05, y)

    s.cell(art.wreck(), 29.3, 16.6)

    # the lighthouse
    s.paste(art.lighthouse(), 49 * C, 8 * C - 96)
    s.cell(art.keel(), 45.15, 9.0)
    s.cell(art.crate(34, 32), 47.02, 8.12)
    s.cell(art.boulder(38, 34, 6), 47.1, 9.05)
    put(art.shrub(21, 18), 42.6, 2.0)
    put(art.boulder(42, 36, 4), 43.3, 3.6)
    put(art.shrub(23, 19), 41.9, 12.4)
    put(art.boulder(40, 32, 12), 42.0, 15.1)
    put(art.shrub(24, 18, flower=(250, 206, 60)), 50.0, 14.6)
    put(art.pot(), 50.6, 12.9)
    put(art.boulder(44, 36, 14), 54.6, 4.4)
    for x, i in ((44.5, 3), (47.5, 10)):
        s.cell(art.boulder(88, 44, i), x, 12.0)
    s.cell(art.boulder(46, 88, 4), 44.95, 10.5)

    # the fisherman's island
    put(art.hut(), 65.05, 29.0)
    put(art.fishline(), 57.0, 33.9)
    put(art.pot(), 60.6, 34.0)
    put(art.pot(), 61.9, 34.3)
    put(art.shrub(35, 18), 63.6, 32.4)
    put(art.shrub(36, 19), 53.7, 26.9)
    put(art.crate(36, 32), 56.3, 25.7)
    put(art.barrel(17), 57.0, 25.9)
    s.cell(art.boulder(42, 40, 9), 58.0, 26.0)
    s.cell(art.boulder(46, 44, 8), 60.05, 26.0)
    s.cell(art.boulder(44, 88, 3), 60.1, 27.6)
    put(turned(art.rowing_boat(44, 104, (240, 190, 60)), 74), 54.4, 34.3)
    put(art.boulder(40, 34, 16), 63.6, 26.4)

    # on the whale's back
    s.cell(art.barnacles(3, 3, SKIN), 82, 19)
    s.cell(art.barnacles(3, 8, SKIN), 86, 21)

    # Noah's ark (its passengers' heads are decor)
    x, y = zone_sea.ARK
    s.paste(art.ark(), x * C + 230, y * C + 118)

    # scratched into the whale's lip
    s.paste(art.carved("יונה היה כאן", shade(SKIN, 1.42)), 68.2 * C, 17.5 * C)


def paint():
    z = zone_sea.build()
    s = Sea(z, SEA)
    floor = z.g == FLOOR
    n40 = noise((s.h, s.w), 40, 3) - 0.5
    n150 = noise((s.h, s.w), 190, 5)
    rng = np.random.default_rng(31)
    xx, yy = s.grid()

    sand, bed = kinds(z, "sand"), kinds(z, "bed")
    land = z.kind == "land"
    rocks = (z.kind == "rock") & (z.g == SOLID)
    lanes = up(bed)

    # ------------------------------------------------------------- the water
    s.fill((n150 - 0.5 * np.clip(1 - xx / C / 5, 0, 1) > 0.60) & (xx < 91 * C), DEEP)
    isle = (s.soft(sand | land | (rocks & (z.xx > 19)) | (rocks & (z.yy > 25)), 26) + 0.22 * n40) > 0.36
    isle &= ~(dilate(lanes, 13) & ~dilate(up(sand), 30))    # the closed sea ends in water, not in a beach
    for k, c in ((58, NEAR), (30, SHOAL)):
        s.fill(dilate(isle, k // 2) & ((blur(dilate(isle, k), 14) + 0.5 * n40) > 0.5), c)
    s.waves(~isle, 1.3, 7)
    edge(s, n40, rng)

    # -------------------------------------------------------------- the land
    s.ring(isle, 5, FOAM)
    s.fill(isle, WET)
    s.fill(~dilate(~isle, 8), BEACH)

    way = (s.soft(floor, 18) + 0.15 * n40) > 0.5
    square = kinds(z, "pier", "deck", "raft", "plank", "rainbow")
    way = np.where(dilate(up(square), 12) & ~dilate(up(sand), 12), s.soft(floor, 7) > 0.5, way)
    way = np.where(lanes, True, way)
    greenery(s, isle, way, n40)

    # --------------------------------------------------------------- the way
    open_ = way & ~lanes & ~up(square) & isle & dilate(up(sand), 16)
    s.ring(open_, 3)
    s.fill(open_, TRACK)
    s.tint(open_ & (n150 > 0.57), (247, 234, 204), 1)
    s.tint(open_ & dilate(~(open_ | lanes), 7), (230, 210, 170), 1)
    f = s.soft(bed, 9) + 0.22 * n40                         # wet where the sea ends
    s.fill(open_ & (f > 0.10), (236, 214, 172))
    s.fill(open_ & (f > 0.22), (214, 184, 130))
    sea = dilate(lanes, 9)
    s.fill(open_ & sea & (blur(up(bed), 5) + 0.30 * n40 > 0.16), (236, 226, 200))
    s.fill(open_ & sea & (blur(up(bed), 5) + 0.30 * n40 > 0.27), FOAM)
    marks(s, open_ & (f < 0.02), rng, 240)

    for ch, where in (("yellow", (32, 5, 44, 10)), ("green", (31, 16, 58, 27)), ("purple", (57, 8, 65, 27))):
        m = np.zeros_like(bed)
        a, b, c, d = where
        m[b:d, a:c] = bed[b:d, a:c]
        sea_bed(s, z, m, where, None, rng)
        floats(s, z, m, dict(yellow=(250, 206, 30), green=(60, 184, 92), purple=(166, 92, 222))[ch], isle)

    whole = s.a.copy()                                      # nothing of it may stick out where the closed sea doesn't cover it
    on_the_bed(s)
    s.a = np.where(lanes[..., None], s.a, whole)
    posts(s, 12, 22, 14, 25, "red", False)
    posts(s, 20, 29, 22, 31, "blue", True)
    posts(s, 23, 16, 23, 17, "purple", False)
    posts(s, 40, 29, 41, 29, "orange", True)
    s.cell(art.bell_buoy(), 40.02, 32.27)
    ship(s, way, z)
    galley(s)
    pier(s, way)
    raft(s, way, z)
    whale(s, way, z)
    rainbow(s)
    props(s)
    return s


if __name__ == "__main__":
    paint().save()
