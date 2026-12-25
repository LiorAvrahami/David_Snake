"""The sky's scenery: the day over Gibeon, a sunset of small clouds, and then
night: the scales among the stars, Jonathan's clouds, the sun's bedroom, the
moon, the space station, a land that flows with milk and honey, Jacob's
ladder, the airlock, the forecourt of heaven, and the throne.

    python3 paint_sky.py              paints it all
    python3 paint_sky.py 40:80        only the pictures with these columns"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

import zone_sky
from art_sky import GOLD, INK, SKIN, Big, Fig, Tilted, bubble, letters, masked, person, sign, wide
from paint import C, NIGHT, SKY, SLICE, Scenery, blur, dilate, fewer, noise, shift, up
from sprites import BLACK, Pic, shade, star_points
from worldlib import ASSETS, FLOOR, spline

RAINBOW = [(228, 48, 48), (244, 140, 36), (250, 222, 60), (76, 184, 80), (84, 190, 240), (52, 92, 214), (140, 70, 190)]
WHITE = (252, 252, 255)
WOOD = (166, 108, 58)
EDGE = (250, 240, 190)          # the light along every way in the dark

# a cloud's hollow, its shaded side, its front, and the puffs around it
DAY = ((222, 233, 250), (196, 213, 242), (150, 181, 228), (246, 250, 255))
SUNSET = [((254, 238, 226), (246, 214, 200), (226, 158, 140), (255, 250, 244)), ((253, 228, 218), (242, 200, 194), (218, 140, 146), (255, 246, 242)),
          ((250, 218, 220), (236, 188, 200), (206, 126, 160), (255, 241, 245)), ((240, 210, 228), (220, 180, 212), (176, 112, 168), (252, 236, 248))]
MOONLIT = ((196, 205, 240), (170, 181, 228), (106, 114, 186), (222, 229, 251))
GLOW = ((252, 240, 216), (240, 220, 190), (204, 160, 138), (255, 251, 240))
# the slabs of the roads up there: one, the other, and the joints between them
SLABS = ((184, 192, 235), (171, 180, 228), (140, 150, 209))


# ------------------------------------------------------------------ canvases

class Sky(Scenery):
    """The canvas. Everything is painted in windows of it; [part]: only these columns are wanted."""

    def __init__(self, zone, base, part=None):
        super().__init__(zone, base)
        a, b = part or (0, zone.w)
        self.part = a // SLICE * SLICE, -(-b // SLICE) * SLICE              # whole pictures

    def wants(self, x0, x1):
        """Something between these columns has to be painted."""
        return x1 > self.part[0] - 1 and x0 < self.part[1] + 1

    def on(self, x0, y0, x1, y1, ox=0, oy=0):
        return Pane(self, x0, y0, x1, y1, ox, oy)

    def room(self, name, margin=2):
        """The window of a riddle's screen, its own cells from 0,0 on."""
        x, y, r = self.z.rooms[name]
        p = Pane(self, x - margin, y - margin, x + 33 + margin, y + 15 + margin, x, y)
        p.r = r
        return p

    def save(self, colors=256):
        whole = np.clip(self.a, 0, 255).astype(np.uint8)
        os.makedirs(ASSETS, exist_ok=True)
        for i in range(self.z.w // SLICE):
            if (i + 1) * SLICE > self.part[0] and i * SLICE < self.part[1]:
                fewer(whole[:, i * SLICE * C:(i + 1) * SLICE * C], colors).save(os.path.join(ASSETS, f"{self.z.name}_{i}.png"), optimize=True)
        n = self.z.w // SLICE
        while os.path.exists(p := os.path.join(ASSETS, f"{self.z.name}_{n}.png")):
            os.remove(p)
            n += 1


class Pane:
    """A window of the canvas. Places are cells whose edges are whole numbers (so a cell's middle is at .5), counted
    from (ox, oy)."""

    def __init__(self, s, x0, y0, x1, y1, ox=0, oy=0):
        self.s, self.ox, self.oy = s, ox, oy
        a0, a1 = max(0, int(round(x0 * C))), min(s.w, int(round(x1 * C)))
        b0, b1 = max(0, int(round(y0 * C))), min(s.h, int(round(y1 * C)))
        self.at = np.s_[b0:b1, a0:a1]
        self.x0, self.y0 = a0, b0
        self.a = s.a[self.at]
        self.h, self.w = self.a.shape[:2]
        self.r = None

    @property
    def x(self):
        """Every pixel's place."""
        return ((np.arange(self.w, dtype=np.float32) + self.x0 + 0.5) / C - self.ox)[None, :]

    @property
    def y(self):
        return ((np.arange(self.h, dtype=np.float32) + self.y0 + 0.5) / C - self.oy)[:, None]

    def px(self, x, y):
        return (x + self.ox) * C - self.x0, (y + self.oy) * C - self.y0

    # ---- masks

    def none(self):
        return np.zeros((self.h, self.w), bool)

    def cells(self, kinds=(FLOOR,), where=None, r=0, grow=0.0):
        """The zone's cells of these kinds ([where](x, y): only those) as pixels, with corners rounded by [r] pixels, grown by [grow] pixels."""
        z = self.s.z
        x0, y0 = self.x0 // C - 2, self.y0 // C - 2
        x1, y1 = (self.x0 + self.w + C - 1) // C + 2, (self.y0 + self.h + C - 1) // C + 2
        g = np.zeros((y1 - y0, x1 - x0), bool)
        for y in range(max(0, y0), min(z.h, y1)):
            for x in range(max(0, x0), min(z.w, x1)):
                g[y - y0, x - x0] = z.g[y, x] in kinds and (where is None or bool(where(x - self.ox, y - self.oy)))
        m = up(g)
        if r or grow:
            b = blur(m, max(1, r))
            m = b > 0.5 - 0.40 * grow / max(1.0, r)
        return m[self.y0 - y0 * C:, self.x0 - x0 * C:][:self.h, :self.w]

    def box(self, x0, y0, x1, y1, r=0.0):
        """A rectangle, its corners rounded by [r] cells."""
        x, y = self.x, self.y
        m = (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
        if r:
            dx, dy = np.maximum(0, np.maximum(x0 + r - x, x - x1 + r)), np.maximum(0, np.maximum(y0 + r - y, y - y1 + r))
            m = m & (dx * dx + dy * dy <= r * r)
        return m

    def oval(self, cx, cy, rx, ry=None):
        ry = ry or rx
        return ((self.x - cx) / rx) ** 2 + ((self.y - cy) / ry) ** 2 <= 1

    def poly(self, pts):
        im = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(im).polygon([self.px(*p) for p in pts], fill=255)
        return np.asarray(im) > 0

    def line(self, pts, width):
        """A line [width] cells wide through the points, with round ends and corners."""
        im = Image.new("L", (self.w, self.h), 0)
        d = ImageDraw.Draw(im)
        q = [self.px(*p) for p in pts]
        d.line(q, fill=255, width=max(1, int(round(width * C))), joint="curve")
        r = width * C / 2
        for x, y in q:
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        return np.asarray(im) > 0

    # ---- paint

    def fill(self, m, color):
        color = np.asarray(color, np.float32)
        self.a[m] = color[m] if color.ndim == 3 else color

    def ring(self, m, width, color=(0, 0, 0), but=None):
        q = dilate(m, width) & ~m
        self.a[q if but is None else q & ~but] = color

    def rim(self, m, width, color):
        self.a[m & dilate(~m, width)] = color

    def drop(self, m, dx, dy, k=0.3, onto=None):
        """The shadow of [m], some pixels away."""
        q = shift(m, dx, dy) & ~m
        self.a[q if onto is None else q & onto] *= 1 - k

    def put(self, im, x, y):
        """A picture with its middle there."""
        self.s.paste(im, (x + self.ox) * C, (y + self.oy) * C)

    def lay(self, big, x=0.0, y=0.0):
        """A drawing made in cells, its corner there."""
        im = big.im if isinstance(big, Pic) else big
        self.s.paste(im, (x + self.ox) * C + im.size[0] / 2, (y + self.oy) * C + im.size[1] / 2)


# ------------------------------------------------------------------ the sky

# each band's colour, and the column where it begins (it leans a little)
BANDS = [((168, 200, 236), 29.6, 2.0), ((244, 204, 178), 32.6, 2.5), ((238, 150, 132), 35.6, 2.8), ((196, 98, 140), 39.0, 3.2),
         ((128, 70, 146), 43.2, 4.0), ((74, 48, 118), 48.8, 5.0), (NIGHT, 56.0, 6.0)]


def border(i, y):
    """Where band [i] begins, in pixels, on pixel row(s) [y]."""
    _, x, lean = BANDS[i]
    return (x + lean * (y / 1728 - 0.6)) * C + 60 * np.sin(y / 210 + i) + 30 * np.sin(y / 87 + 2 * i)


def sky(s):
    if s.wants(20, 66):
        yy = np.arange(s.h, dtype=np.float32)[:, None]
        xx = np.arange(66 * C, dtype=np.float32)[None, :]
        for i, (c, _, _) in enumerate(BANDS):
            s.a[:, :66 * C][np.broadcast_to(xx > border(i, yy), (s.h, 66 * C))] = c
    s.a[:, 66 * C:] = NIGHT


def night(x, y):
    """How dark it is there (pixels), 0..1."""
    return (x - border(4, y)) / (10 * C)


def stars(s, n, x0=40, y0=0, x1=240, y1=36, near=None, seed=5, big=1.0):
    """Stars where it is dark; [near](x, y) says how many there are where (cells)."""
    rng = np.random.default_rng(seed)
    dim, mid, full = (112, 122, 190), (176, 188, 240), (255, 255, 255)
    for _ in range(n):
        x, y = int(rng.integers(x0 * C, x1 * C)), int(rng.integers(max(4, y0 * C), min(s.h - 6, y1 * C)))
        r0, k, r1, r2, r3 = rng.random(5)
        if r0 > min(1, night(x, y)) or near is not None and r1 > near(x / C, y / C) or not s.wants(x / C, x / C):
            continue
        if k < 0.62:
            s.a[y:y + 2, x:x + 2] = dim if r2 < 0.6 else mid
        elif k < 0.88:
            s.a[y:y + 3, x:x + 3] = mid if r2 < 0.7 else (250, 226, 170)
        elif k < 0.97:
            s.a[y - 2:y + 3, x] = s.a[y, x - 2:x + 3] = full
            s.a[y - 1:y + 2, x - 1:x + 2] = full
        else:
            r = (7 + r2 * 7) * big
            p = Pic(40, 40)
            p.poly(star_points(20, 20, r, r * 0.24), [full, (255, 240, 190), (190, 220, 255)][int(r3 * 3)], None)
            s.paste(p, x, y)


def haze(s, x0, y0, x1, y1, f, tones):
    """Flat patches of light in the night: where [f](x, y) in cells is above a limit it takes that limit's colour ([tones]: limit, colour)."""
    if not s.wants(x0, x1):
        return
    part = np.s_[y0 * C:y1 * C, x0 * C:x1 * C]
    yy, xx = np.mgrid[y0 * C:y1 * C:2, x0 * C:x1 * C:2] / C
    v = np.repeat(np.repeat(f(xx.astype(np.float32), yy.astype(np.float32)), 2, 0), 2, 1)
    if x0 < 66:                 # not over the evening's last bands
        q = v[:, :(66 - x0) * C]
        q[np.arange(x0 * C, 66 * C)[None, :] <= border(6, np.arange(y0 * C, y1 * C)[:, None])] = -9
    a = s.a[part]
    for lim, c in tones:
        a[v > lim] = c


def nebula(s, x0, y0, x1, y1, tones, seed, scale=70, sink=0.35):
    """A patch of coloured mist that fades out to its edges."""
    n = noise(((y1 - y0) * 24, (x1 - x0) * 24), scale, seed, 3)
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2

    def f(x, y):
        d = np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
        side = np.maximum(0, 1 - (x - x0) / 9) * 0.9                                 # its left edge: no straight line
        return n[:x.shape[0], :x.shape[1]] * 1.5 - 0.25 - np.maximum(0, d - sink) * 1.35 - side

    haze(s, x0, y0, x1, y1, f, tones)


def far_cloud(s, x, y, w, k=0.5, seed=0):
    """A cloud far away, seen from the side: pale, without a line around it;
    nobody would step on it. Centre of its flat base (x, y), [w] cells wide."""
    rng = np.random.default_rng(int(x * 7 + y * 31) + seed)
    x0, x1 = int(max(0, (x - w * 0.62) * C)), int(min(s.w, (x + w * 0.62) * C))
    y0, y1 = int(max(0, (y - w * 0.5) * C)), int(min(s.h, y * C))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    m = np.zeros(xx.shape, bool)
    n = max(4, int(w * 1.5))
    for i in range(n):
        t = (i + 0.5) / n * 2 - 1
        r = w * C * (0.075 + 0.105 * (1 - t * t)) * (0.85 + 0.35 * rng.random())
        m |= (xx - (x + t * w * 0.40) * C) ** 2 + (yy - y * C + r * 0.45) ** 2 <= r * r
    top = m & shift(m, 0, int(w * 3.4)) & shift(m, int(-w * 1.6), int(w * 2.6))
    a = s.a[y0:y1, x0:x1]
    a[m] = a[m] * (1 - k * 0.55) + np.array(WHITE, np.float32) * k * 0.55
    a[m & ~top] = a[m & ~top] * (1 - k * 0.8) + np.array(WHITE, np.float32) * k * 0.8


# ------------------------------------------------------------------ the way

def field(curve, w, h, step=1.5, ends="flat"):
    """For the pixels around a road ([curve]: x, y, width in cells): the
    distance from its middle line (negative on its left), the road's half
    width there, and how far along it they lie. Its [ends] are "flat" or "round"."""
    p = np.array(curve, float)
    xy = (p[:, :2] + 0.5) * C
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
    q = np.linspace(0, s[-1], int(s[-1] / step))
    x, y, hw = np.interp(q, s, xy[:, 0]), np.interp(q, s, xy[:, 1]), np.interp(q, s, p[:, 2]) * C / 2
    tx, ty = np.gradient(x), np.gradient(y)
    ln = np.hypot(tx, ty)
    tx, ty = tx / ln, ty / ln
    r = hw.max() + 6
    x0, x1 = int(max(0, x.min() - r)), int(min(w, x.max() + r + 1))
    y0, y1 = int(max(0, y.min() - r)), int(min(h, y.max() + r + 1))
    best = np.full((y1 - y0, x1 - x0), 1e9, np.float32)
    idx = np.zeros(best.shape, np.int32)
    gx, gy = np.arange(x0, x1, dtype=np.float32) + 0.5, np.arange(y0, y1, dtype=np.float32) + 0.5
    for i in range(len(q)):
        a0, a1 = int(max(x0, x[i] - r)) - x0, int(min(x1, x[i] + r)) - x0
        b0, b1 = int(max(y0, y[i] - r)) - y0, int(min(y1, y[i] + r)) - y0
        if a1 <= a0 or b1 <= b0:
            continue
        d = ((gx[a0:a1] - np.float32(x[i])) ** 2)[None, :] + ((gy[b0:b1] - np.float32(y[i])) ** 2)[:, None]
        b = best[b0:b1, a0:a1]
        m = d < b
        b[m] = d[m]
        idx[b0:b1, a0:a1][m] = i
    dx, dy = gx[None, :] - x[idx].astype(np.float32), gy[:, None] - y[idx].astype(np.float32)
    d = dx * -ty[idx] + dy * tx[idx]
    if ends == "round":
        d = np.where(d < 0, -1, 1) * np.sqrt(best)
        return np.s_[y0:y1, x0:x1], best <= hw[idx] ** 2, d, hw[idx], q[idx]
    end = (idx == 0) | (idx == len(q) - 1)                                               # flat ends
    inside = (best <= hw[idx] ** 2) & (~end | (np.abs(dx * tx[idx] + dy * ty[idx]) < 1))
    return np.s_[y0:y1, x0:x1], inside, np.where(best < 1e8, d, 1e9), hw[idx], q[idx]


def puffy(m, r=40, out=13, seed=0, tight=0.60):
    """A mask with a rim of puffs: discs about [r] pixels big, some smaller,
    some bigger, that stand out by [out]."""
    rng = np.random.default_rng(seed)
    edge = m & ~(shift(m, 1, 0) & shift(m, -1, 0) & shift(m, 0, 1) & shift(m, 0, -1))
    ys, xs = np.nonzero(edge)
    b = blur(m, 14)
    gy, gx = np.gradient(b)
    m = m.copy()
    done = np.zeros((0, 3))
    size = r * (0.66 + 0.72 * rng.random(len(xs)))
    for i in rng.permutation(len(xs)):
        x, y, q = xs[i], ys[i], size[i]
        if len(done) and ((x - done[:, 0]) ** 2 + (y - done[:, 1]) ** 2 < (tight * (q + done[:, 2])) ** 2).any():
            continue
        done = np.vstack([done, (x, y, q)])
        n = math.hypot(gx[y, x], gy[y, x]) or 1
        cx, cy = x + gx[y, x] / n * (q - out), y + gy[y, x] / n * (q - out)
        a0, a1, b0, b1 = int(max(0, cx - q)), int(cx + q + 1), int(max(0, cy - q)), int(cy + q + 1)
        yy, xx = np.ogrid[b0:min(b1, m.shape[0]), a0:min(a1, m.shape[1])]
        m[b0:b1, a0:a1] |= (xx - cx) ** 2 + (yy - cy) ** 2 <= q * q
    return m


def wider(m, k):
    """The mask, [k] pixels wider to the left and to the right (or narrower)."""
    if k < 0:
        return ~wider(~m, -k)
    n = np.zeros((m.shape[0], m.shape[1] + 2 * k + 1), np.int32)
    np.cumsum(m, 1, out=n[:, k + 1:k + 1 + m.shape[1]])
    n[:, k + 1 + m.shape[1]:] = n[:, k + m.shape[1]:k + 1 + m.shape[1]]
    return n[:, 2 * k + 1:] > n[:, :-2 * k - 1]


class Way:
    """Everything one can walk on: masks first, all together, so that one
    line runs around the whole; then the surfaces."""

    def __init__(self, s):
        self.s = s
        self.all = np.zeros((s.h, s.w), bool)
        self.thick = np.zeros((s.h, s.w), bool)       # floats: show its front below
        self.front = np.zeros((s.h, s.w, 3), np.uint8)
        self.plain = np.zeros((s.h, s.w), bool)       # here it lies on something, and needs no light around it
        self.puffs = np.zeros((s.h, s.w), bool)       # clouds
        self.jobs = []

    def add(self, part, m, paint, front=None):
        """[part]: a window (slices, or a Pane), [m] its pixels, [paint](a, m) paints them; [front]: the colour of its edge below, if it floats."""
        part = part.at if isinstance(part, Pane) else part
        self.all[part] |= m
        if front is not None:
            self.thick[part] |= m
            self.front[part][m] = front
        self.jobs.append((part, m, paint))

    def draw(self, depth=15):
        s = self.s
        a0, a1 = max(0, (s.part[0] - 1) * C), min(s.w, (s.part[1] + 1) * C)
        for x0 in range(a0, a1, 960):                       # strip by strip, with a little more on both sides
            u0, u1 = max(0, x0 - 24), min(s.w, x0 + 960 + 24)
            w = np.s_[:, u0:u1]
            every, thick = self.all[w], self.thick[w]
            if not every.any():
                continue
            f = shift(thick, 0, depth) & ~every
            # not in the notches between a cloud's puffs: there it is but a black wedge
            g = f & wider(wider(f, -5), 6)
            f &= ~shift(self.puffs[w], 0, depth) | (g & (blur(g, 9) > 0.27))
            body = every | f
            halo = dilate(body, 6) & ~body
            halo &= (np.arange(u0, u1)[None, :] > border(5, np.arange(s.h)[:, None])) if u0 < 66 * C else True
            a = s.a[w].copy()
            a[halo & ~self.plain[w]] = EDGE
            a[dilate(body, 3) & ~body] = 0
            # each front has the colour of what floats above it
            col = np.zeros_like(self.front[w])
            col[depth:] = self.front[w][:-depth]
            a[f] = col[f]
            low = f & ~shift(body, 0, -5)
            a[low] *= 0.82
            a[dilate(every, 3) & f] = 0
            q = np.s_[:, x0:min(a1, x0 + 960)]
            s.a[q] = a[:, x0 - u0:x0 - u0 + s.a[q].shape[1]]
        for part, m, paint in self.jobs:
            if s.wants(part[1].start / C, part[1].stop / C):
                paint(s.a[part], m)


def curls(k, inner, seed, n, far=74):
    """Soft curls in a cloud's hollow."""
    rng = np.random.default_rng(seed)
    got = []
    for _ in range(n):
        x, y = int(rng.integers(0, k.shape[1])), int(rng.integers(0, k.shape[0]))
        if inner[y, x] and all(abs(x - u) * 0.66 + abs(y - v) > far for u, v in got):
            got.append((x, y))
    im = Image.fromarray(np.zeros(k.shape, np.uint8))
    d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(got):
        f = 1.0 + 0.5 * (i % 3) / 2
        d.arc([x - 20 * f, y - 11 * f, x + 2 * f, y + 9 * f], 180, 345, fill=255, width=4)
        d.arc([x, y - 8 * f, x + 19 * f, y + 9 * f], 195, 350, fill=255, width=4)
    return np.asarray(im) > 0


def cloud(way, p, k, tones, seed, puffs=40, out=13, depth=19):
    """A cloud to walk on in window [p]: [k] is the ground, with puffs all around it."""
    ground = k
    k = puffy(ground, puffs, out, seed)
    # a hollow to walk in
    hollow = ~dilate(~ground, depth)
    hollow = ~puffy(~hollow, 26, 7, seed + 40) & hollow
    c = curls(k, ~dilate(~hollow, 26), seed, int(ground.sum() / 2304 * 4))

    def paint(a, k):
        a[k] = tones[3]
        a[k & ~shift(k, -6, -13)] = tones[1]
        a[hollow] = tones[0]
        a[hollow & ~shift(hollow, 4, 7)] = tones[1]
        a[c & hollow] = tones[1]

    way.add(p, k, paint, tones[2])
    way.puffs[p.at] |= k


def rainbow(way, c, s, torn=()):
    """[torn]: how much each stripe falls short of the road's end, in pixels."""
    part, inside, d, hw, q = field(c, s.w, s.h)
    u = np.clip(((d / hw + 1) * 3.5).astype(int), 0, 6)
    if torn:
        inside &= q <= q[inside].max() - np.array(torn)[u]

    def paint(a, m):
        a[m] = np.array(RAINBOW, np.float32)[u[m]]

    way.add(part, inside, paint)


def slabs(way, p, m, front=(104, 110, 180), tones=SLABS, size=1.0, seed=0, kerb=GOLD, star=None):
    """A floor of large square slabs of starlight, with a golden kerb. [star]: one that is let into it (x, y, size)."""
    x, y = np.broadcast_to(p.x, (p.h, p.w)), np.broadcast_to(p.y, (p.h, p.w))

    def paint(a, m):
        a[m] = tones[0]
        i, j = np.floor(x / size).astype(int), np.floor(y / size).astype(int)
        a[m & ((i * 7 + j * 5 + seed) % 3 == 0)] = tones[1]
        u, v = (x / size) % 1, (y / size) % 1
        t = 1.1 / (C * size)
        a[m & ((u < t) | (u > 1 - t) | (v < t) | (v > 1 - t))] = tones[2]
        if star:
            for r, c in ((star[2] + 0.05, tones[2]), (star[2], shade(tones[0], 1.35))):
                a[m & p.poly([(q, w) for q, w in star_points(star[0], star[1], r, r * 0.3, 4)])] = c
        if kerb:
            out = ~way.all[p.at]
            rim = m & dilate(out, 11)
            a[rim] = kerb
            a[rim & ~dilate(out, 8)] = shade(kerb, 0.62)
            a[rim & (((x + y) * 2) % 1 < 0.06)] = shade(kerb, 0.82)

    way.add(p, m, paint, front)


def grow(m, r):
    """The mask grown by [r] pixels, round at its corners."""
    out = m.copy()
    for i in range(48):
        out |= shift(m, round(r * math.cos(i * math.pi / 24)), round(r * math.sin(i * math.pi / 24)))
    return out


def star_road(way, curve, s, tones=SLABS, front=(104, 110, 180), kerb=GOLD):
    """Slabs of starlight, laid along the curve, with a golden kerb and a star let into them now and then."""
    part, inside, d, hw, q = field(curve, s.w, s.h)
    p = Pane(s, part[1].start / C, part[0].start / C, part[1].stop / C, part[0].stop / C)
    whole = road_mask(p, curve)

    def paint(a, m):
        lane = np.clip(((d / hw + 1) * 1.5).astype(int), 0, 2)
        t = q + 26 * (lane % 2)
        n = (t // 52).astype(int)
        a[m] = tones[0]
        a[m & ((n * 7 + lane * 5) % 3 == 0)] = tones[1]
        joint = (t % 52 < 2) | (np.abs((d / hw + 1) * 1.5 - np.round((d / hw + 1) * 1.5)) * hw / 1.5 < 1.1)
        a[m & joint & inside] = tones[2]
        v = q % 208 - 104
        r, w = np.hypot(v, d), np.arctan2(d, v)
        k = np.abs(((w / (math.pi / 2)) % 1) - 0.5) * 2                     # 1 on a point, 0 between two
        edge = np.minimum(7 / (1 - 0.78 * k), hw - 14)
        a[m & (r < edge + 2)] = tones[2]
        a[m & (r < edge)] = shade(tones[0], 1.35)
        out = ~way.all[part]
        rim = m & dilate(out, 11)
        a[rim] = kerb
        a[rim & ~dilate(out, 8)] = shade(kerb, 0.62)
        a[rim & (q % 24 < 2)] = shade(kerb, 0.82)

    way.add(part, whole, paint, front)


def floor(p, r=6, grow=2, which=None):
    """The path in a room's window, straight up to the edge of its screen: it goes on behind its doors. [which](x, y): only these cells."""
    g = {(x, y) for y in range(15) for x in range(33) if p.r.g[y][x] == FLOOR and (which is None or which(x, y))}
    for t in p.r.things:
        if t.kind in ("in", "out"):
            dx, dy = {"U": (0, -1), "R": (1, 0), "D": (0, 1), "L": (-1, 0)}[t.args[0].upper()]
            if t.kind == "in":
                dx, dy = -dx, -dy
            for x, y in t.cells:
                if (x, y) in g and not (0 <= x + dx < 33 and 0 <= y + dy < 15):
                    g |= {(x + dx * k, y + dy * k) for k in (1, 2, 3)}
    m = p.none()
    for x, y in g:
        u, v = p.px(x, y)
        u, v = int(round(u)), int(round(v))
        m[max(0, v):max(0, v + C), max(0, u):max(0, u + C)] = True
    return (blur(m, r) > 0.5 - 0.40 * grow / r) & p.box(0, 0, 33, 15)


def cloud_road(way, s, curve, tones, seed, parts=3, puffs=30, lap=0.5):
    """A row of clouds, one overlapping the other."""
    p = np.array(curve)
    p = s.on(p[:, 0].min() - 3, p[:, 1].min() - 3, p[:, 0].max() + 4, p[:, 1].max() + 4)
    part, inside, d, hw, q = field(curve, s.w, s.h)
    k, along = p.none(), np.zeros((p.h, p.w), np.float32)
    at = np.s_[part[0].start - p.y0:part[0].stop - p.y0, part[1].start - p.x0:part[1].stop - p.x0]
    k[at], along[at] = inside, q
    full = q[inside].max()
    k |= road_mask(p, curve) & (along > 0)
    for i in range(parts):
        a, b = full * i / parts - lap * C, full * (i + 1) / parts + lap * C
        m = blur(k & (along >= a) & (along <= b), 12) > 0.5
        cloud(way, p, m, tones[i % len(tones)], seed + i, puffs, 10, 15)


def road_mask(p, curve):
    """Where a road lies in window [p]; right before the doors that it leads to it is as wide and as straight as they are."""
    part, inside, _, _, _ = field(curve, p.s.w, p.s.h)
    k = np.zeros((p.s.h, p.s.w), bool)
    k[part] = inside
    z = p.s.z
    room = z.inside & (z.g == FLOOR)
    near = np.zeros_like(room)
    for n in (1, 2):
        for dx, dy in ((n, 0), (-n, 0), (0, n), (0, -n)):
            near |= shift(room, dx, dy)
    near &= ~z.inside
    at = lambda m: lambda x, y: m[int(y + p.oy), int(x + p.ox)]
    k = blur(k[p.at] | p.cells(where=at(near | room), r=5, grow=2), 16) > 0.5             # no steps where they meet
    side = room | shift(room, 1, 0) | shift(room, -1, 0) | shift(room, 0, 1) | shift(room, 0, -1)
    return k & ~up(z.inside & side)[p.at]


DECK = ((216, 222, 234), (204, 211, 226), (160, 170, 194))


def deck(way, p, m, hazard=True, front=(74, 82, 116), late=(), tones=DECK, size=1.0):
    """The floor of a space station: steel plates with studs, and a warning line along its edge."""
    x, y = np.broadcast_to(p.x, (p.h, p.w)), np.broadcast_to(p.y, (p.h, p.w))

    def paint(a, m):
        a[m] = tones[0]
        i, j = np.floor(x / (2 * size)).astype(int), np.floor(y / (2 * size)).astype(int)
        a[m & ((i + j) % 2 == 0)] = tones[1]
        u, v = (x / (2 * size)) % 1 * 2 * C * size, (y / (2 * size)) % 1 * 2 * C * size
        a[m & ((u < 2) | (v < 2))] = tones[2]
        for ox in (10, 2 * C * size - 12):
            for oy in (10, 2 * C * size - 12):
                a[m & (np.abs(u - ox) < 2) & (np.abs(v - oy) < 2)] = shade(tones[2], 0.88)
        for f in late:
            f(a, m)
        if hazard:
            rim = m & dilate(~way.all[p.at], 9)
            a[rim] = GOLD
            a[rim & (((x + y) * C).astype(int) % 36 < 16)] = (52, 54, 74)

    way.add(p, m, paint, front)


# ------------------------------------------------------------------ the props

def moon_man(k=1.0, glad=False):
    """"And you, moon, in the valley of Aijalon." He does not like to be told. [glad]: in the end he does not mind any more."""
    p = Fig(150, 124, k)
    m, n, r = 75, 62, 54
    p.disc(m, n, r, (232, 228, 206))
    for x, y, a in ((-0.55, -0.45, 0.17), (0.5, -0.6, 0.13), (0.76, 0.02, 0.12), (-0.75, 0.05, 0.10), (0.1, -0.75, 0.09), (-0.2, 0.78, 0.12), (0.45, 0.70, 0.09)):
        p.disc(m + x * r, n + y * r, a * r, (206, 200, 176), (180, 172, 146))
    skin = (244, 240, 220)
    if glad:
        for d in (-1, 1):
            p.disc(m + 17 * d, n - 8, 10, (255, 255, 255)).disc(m + 17 * d - 3, n - 6, 4.5, BLACK)
        p.pie(m - 22, n - 6, m + 22, n + 32, 15, 165, (120, 60, 60))
        for d in (-1, 1):
            p.rope([(m + 48 * d, n + 10), (m + 64 * d, n - 12)], skin, 12)
            p.disc(m + 64 * d, n - 16, 8, skin)
        return p
    # heavy brows, eyes that look away, a mouth like a line
    for d in (-1, 1):
        p.disc(m + 17 * d, n - 10, 10, (255, 255, 255)).disc(m + 17 * d + 4, n - 8, 4.5, BLACK)
        p.poly([(m + 30 * d, n - 26), (m + 5 * d, n - 17), (m + 6 * d, n - 11), (m + 30 * d, n - 19)], (150, 142, 116))
    p.line([(m - 9, n + 11), (m + 11, n + 8)], BLACK, 3)
    # his arms, folded
    q = Fig(150, 124, k)
    q.rope([(m + 52, n + 6), (m + 47, n + 33), (m - 8, n + 37)], skin, 15)
    q.disc(m - 14, n + 36, 9, skin)
    q.rope([(m - 52, n + 6), (m - 45, n + 27), (m + 12, n + 24)], skin, 15)
    q.disc(m + 19, n + 23, 9, skin)
    for i in (-4, 0, 4):
        q.line([(m + 22 + i, n + 16), (m + 22 + i, n + 22)], (170, 162, 136), 1).line([(m - 17 + i, n + 29), (m - 17 + i, n + 35)], (170, 162, 136), 1)
    p.put(q, 75, 62)
    return p


def card(suit, k=1.0, back=False):
    p = Fig(27, 35, k)
    p.box(1, 1, 25, 33, (252, 252, 248) if not back else (60, 110, 200))
    x, y = 13, 17
    if back:
        p.box(5, 5, 21, 29, (60, 110, 200), (200, 220, 250))
    elif suit == "sun":
        p.poly(star_points(x, y, 10, 5, 8), (250, 190, 40))
    elif suit == "horn":
        p.poly([(x - 8, y + 4), (x + 2, y + 2), (x + 6, y - 8), (x + 9, y - 4), (x + 6, y + 6), (x - 7, y + 8)], (206, 160, 90))
    else:
        p.poly([(x, y - 10), (x + 8, y), (x, y + 10), (x - 8, y)], (224, 60, 49))
    return p


def gibeon_fort():
    """The hill town in the middle: high walls, and behind them Joshua's soldiers at cards. One is about to put his down. Since 3000 years."""
    w, h = 15.0, 3.75
    p = Big(w + 1, h + 1)
    o = 0.4
    stone, dark, top = (222, 184, 126), (182, 140, 90), (244, 214, 162)
    X = lambda v: v + o
    Y = lambda v: v + o
    # the walls' front
    p.box(X(0), Y(2.7), X(15), Y(3.42), dark)
    for i in range(30):
        x = i * 0.5
        p.line([(X(x + 0.25), Y(2.95)), (X(x + 0.25), Y(3.18))], shade(dark, 0.82), 1).line([(X(x), Y(3.18)), (X(x), Y(3.4))], shade(dark, 0.82), 1)
    p.line([(X(0), Y(3.18)), (X(15), Y(3.18))], shade(dark, 0.82), 1)
    # their top, with battlements, and the yard
    p.box(X(0), Y(0), X(15), Y(2.95), stone)
    p.box(X(0.55), Y(0.5), X(14.45), Y(2.45), (150, 116, 78))
    p.box(X(0.62), Y(0.66), X(14.38), Y(2.45), (214, 188, 138), None)
    rng = np.random.default_rng(4)
    for _ in range(46):
        x, y = 0.8 + rng.random() * 13.4, 0.8 + rng.random() * 1.5
        p.line([(X(x), Y(y)), (X(x + 0.06), Y(y))], (190, 160, 110), 2)
    for i in range(20):                                                              # merlons, above and below
        x = 0.92 + i * 0.67
        for y in (0.04, 2.5):
            p.box(X(x), Y(y), X(x + 0.42), Y(y + 0.36), top)
            p.line([(X(x + 0.02), Y(y + 0.36)), (X(x + 0.42), Y(y + 0.36))], dark, 2)
    for x in (-0.18, 14.02):                                                         # corner towers
        for y in (-0.18, 1.98):
            p.box(X(x), Y(y + 0.3), X(x + 1.16), Y(y + (1.62 if y > 0 else 1.2)), dark)
            p.box(X(x), Y(y), X(x + 1.16), Y(y + 1.1), stone).box(X(x + 0.26), Y(y + 0.24), X(x + 0.9), Y(y + 0.86), (150, 116, 78))
            for a, b in ((0, 0), (0.78, 0), (0, 0.72), (0.78, 0.72), (0.39, 0), (0.39, 0.72)):
                p.box(X(x + a), Y(y + b), X(x + a + 0.38), Y(y + b + 0.38), top)
    return p


def joshua():
    """He speaks to the sun as a policeman does (Joshua 10:12)."""
    p = Fig(130, 150)
    q = person((166, 60, 52), "helmet", (206, 166, 74), beard=(120, 80, 52), left=(-12, -26), right=(8, 12), belt=(92, 60, 40), trim=GOLD, eyes="wide", mouth="o", cape=(92, 40, 66))
    p.rope([(41, 70), (36, 34)], (214, 218, 230), 4)
    p.put(q, 76, 96)
    k = 29
    p.poly([(36 + k * math.cos(math.pi * (i + 0.5) / 4), 29 + k * math.sin(math.pi * (i + 0.5) / 4)) for i in range(8)], (250, 250, 252))
    p.poly([(36 + (k - 3) * math.cos(math.pi * (i + 0.5) / 4), 29 + (k - 3) * math.sin(math.pi * (i + 0.5) / 4)) for i in range(8)], (214, 44, 44), None)
    return p.write("STOP", 36, 29, 14, (255, 255, 255), 3)


def cave_of_kings():
    """The five kings fled, and hid themselves in a cave at Makkedah (Joshua 10:16). Nobody will find them here."""
    p = Fig(236, 150)
    p.poly([(4, 146), (10, 110), (30, 92), (44, 58), (74, 44), (104, 18), (140, 14), (164, 34), (190, 48), (206, 84), (228, 106), (232, 146)], (150, 136, 150))
    p.poly([(5, 145), (11, 111), (31, 93), (45, 59), (75, 45), (105, 19), (124, 18), (96, 50), (70, 74), (56, 112), (50, 145)], (178, 166, 176), None)
    p.poly([(40, 146), (46, 104), (70, 80), (118, 72), (164, 80), (190, 104), (196, 146)], (38, 32, 52))
    for i, (x, y, up_) in enumerate(((66, 124, 0), (92, 104, 1), (119, 122, 0), (146, 104, 1), (170, 124, 0))):
        p.poly([(x - 12, y - 11), (x - 13, y - 24), (x - 6, y - 17), (x, y - 26), (x + 6, y - 17), (x + 13, y - 24), (x + 12, y - 11)], (206, 166, 50))
        for d in (-1, 1):
            p.disc(x + 7 * d, y, 6, (255, 255, 255)).disc(x + 7 * d + (2 if i < 2 else -2 if i > 2 else 0), y + 1, 2.4, BLACK)
    for x, y, r in ((22, 128, 6), (212, 122, 7), (150, 34, 6), (84, 52, 5)):
        p.oval(x - r, y - r * 0.6, x + r, y + r * 0.6, (128, 114, 130), (110, 98, 114))
    return p


def amorite(i, k=0.8):
    """He runs, with something over his head."""
    robe = [(178, 74, 60), (92, 132, 74), (196, 140, 60)][i % 3]
    q = person(robe, "hair" if i != 1 else "bald", (60, 44, 40), left=(-6, -26), right=(6, -26), legs=((-12, 8), (4, 14), (-14, 2))[i % 3], eyes="up", mouth="o", k=k)
    p = Fig(92, 124, k)
    p.put(q, 46, 72)
    if i % 3 == 0:                                   # a shield
        p.oval(18, 4, 74, 30, (206, 166, 74)).oval(28, 9, 64, 25, (178, 60, 50)).disc(46, 17, 4, GOLD)
    elif i % 3 == 1:                                 # a cooking pot
        p.poly([(28, 34), (24, 12), (68, 12), (64, 34)], (90, 92, 110)).oval(22, 6, 70, 18, (120, 122, 142)).rope([(68, 14), (84, 10)], (90, 92, 110), 4)
    else:                                            # a carpet
        p.poly([(6, 24), (20, 10), (72, 10), (86, 24), (74, 30), (18, 30)], (150, 50, 70)).line([(22, 14), (70, 14)], GOLD, 2).line([(18, 25), (74, 25)], GOLD, 2)
    return p


def fluff(w, h, seed=0, tones=DAY):
    """A small cloud, [w] x [h] pixels, that somebody stands on: round above, flat below."""
    p = Pic(int(w), int(h))
    rng = np.random.default_rng(seed)
    n = max(4, int(w / 26))
    for col, d in ((tones[3], 0),):
        for i in range(n):
            t = (i + 0.5) / n
            r = h * (0.26 + 0.20 * math.sin(math.pi * t)) * (0.9 + 0.25 * rng.random())
            x = r + 2 + (w - 2 * r - 4) * t
            p.d.ellipse([x - r, h - 3 - 2 * r, x + r, h - 3], fill=col)
        p.d.rectangle([h * 0.3, h * 0.5, w - h * 0.3, h - 3], fill=col)
    p.outline()
    a = np.array(p.im)
    m = (a[..., :3] == tones[3]).all(2) & (a[..., 3] > 0)
    a[m & ~shift(m, -3, -9), :3] = tones[1]
    return Image.fromarray(a)


def tent(k=1.0):
    p = Fig(110, 84, k)
    p.poly([(55, 6), (100, 74), (10, 74)], (196, 90, 70))
    for x in (28, 46, 64, 82):
        p.line([(55, 8), (x, 73)], (226, 200, 150), 5)
    p.poly([(55, 26), (70, 74), (40, 74)], (70, 40, 44)).line([(55, 6), (100, 74), (10, 74), (55, 6)], BLACK, 1)
    p.line([(55, 8), (55, 0)], BLACK, 2)
    return p


def ark(k=1.0):
    """Noah's ark, high and dry. The giraffes are still looking for the sea."""
    p = Fig(340, 330, k)
    rock_, lit, snow = (132, 118, 142), (164, 150, 172), (246, 248, 255)
    p.poly([(4, 326), (66, 220), (96, 196), (150, 150), (206, 150), (250, 196), (276, 226), (336, 326)], rock_)
    p.poly([(5, 325), (66, 221), (96, 197), (150, 151), (168, 151), (130, 230), (110, 325)], lit, None)
    p.poly([(96, 196), (150, 150), (206, 150), (250, 196), (232, 214), (214, 200), (196, 222), (172, 200), (150, 224), (128, 202), (112, 214)], snow)
    q = Tilted(340, 330, 6, 176, 174, k, 26, 14)
    # animals
    for x, h, f in ((112, 34, -1), (132, 20, 1)):
        q.line([(x, 96), (x, h + 12)], BLACK, 12).line([(x, 96), (x, h + 12)], (246, 200, 92), 10)
        for yy in range(h + 20, 92, 12):
            q.disc(x + (3 if yy // 12 % 2 else -2), yy, 3, (176, 112, 50), None)
        q.oval(x - 9 + 8 * f, h, x + 9 + 8 * f, h + 14, (246, 200, 92))
        for dx in (-3, 3):
            q.line([(x + dx, h + 2), (x + dx, h - 6)], BLACK, 2).disc(x + dx, h - 7, 2, (120, 76, 40), None)
        q.disc(x + 9 * f, h + 5, 1.4, BLACK)
    # the house
    q.box(88, 78, 212, 122, (206, 150, 92))
    for x in range(98, 212, 12):
        q.line([(x, 80), (x, 121)], (182, 126, 74))
    q.poly([(76, 82), (96, 60), (204, 60), (224, 82)], (190, 66, 54))
    for x in range(100, 212, 16):
        q.line([(x - 4, 81), (x + 4 if x < 150 else x - 10, 61)], (156, 46, 40))
    for x in (106, 146, 186):
        q.box(x - 11, 90, x + 11, 112, (70, 46, 40))
    q.disc(106, 104, 8, (150, 154, 170)).oval(94, 97, 101, 110, (128, 132, 150)).oval(111, 97, 118, 110, (128, 132, 150))     # an elephant
    q.line([(106, 108), (106, 118), (111, 121)], BLACK, 6).line([(106, 108), (106, 117), (110, 120)], (150, 154, 170), 4)
    q.disc(103, 102, 1.3, BLACK).disc(109, 102, 1.3, BLACK)
    q.disc(146, 103, 8, (240, 170, 70)).disc(146, 104, 5, (252, 214, 140), None).disc(144, 102, 1.2, BLACK).disc(148, 102, 1.2, BLACK)              # a lion
    q.poly([(178, 98), (180, 90), (185, 96), (189, 96), (193, 90), (195, 98), (186, 110)], (110, 116, 130)).disc(183, 100, 1.2, WHITE, None).disc(190, 100, 1.2, WHITE, None)
    # the hull
    q.poly([(34, 118), (266, 118), (250, 152), (222, 174), (78, 174), (50, 152)], WOOD)
    for yy, a, b in ((131, 41, 260), (144, 47, 253), (157, 58, 242)):
        q.line([(a, yy), (b, yy)], (124, 76, 38))
    for x, yy in ((90, 124), (150, 124), (210, 124), (120, 137), (180, 137), (70, 137), (234, 137), (100, 150), (160, 150), (210, 150)):
        q.line([(x, yy - 5), (x, yy + 6)], (124, 76, 38))
    q.box(28, 112, 272, 120, (206, 146, 84))
    p.im.alpha_composite(q.im)
    return p


def glyph(p, kind, x, y, c=BLACK):
    """Letters of two more languages."""
    if kind == "alef":
        p.line([(x - 6, y - 7), (x + 6, y + 7)], c, 3).line([(x + 6, y - 7), (x + 3, y)], c, 3).line([(x - 6, y + 7), (x - 3, y - 2)], c, 3)
    else:
        p.arc(x - 7, y - 8, x + 7, y + 6, 130, 410, c, 3)
        p.line([(x - 8, y + 7), (x - 3, y + 7), (x - 4, y + 3)], c, 2).line([(x + 8, y + 7), (x + 3, y + 7), (x + 4, y + 3)], c, 2)


def babel(k=1.0):
    """The tower of Babel, not quite finished; its builders don't understand each other any more."""
    p = Fig(300, 470, k)
    stone, dark = (226, 190, 134), (190, 146, 96)
    y = 110
    for i, w in enumerate((96, 136, 178, 218, 252, 280)):
        x0, x1, h = 150 - w // 2, 150 + w // 2, 60
        p.poly([(x0 + 6, y), (x1 - 6, y), (x1, y + h), (x0, y + h)], stone)
        p.poly([(x1 - 6 - w // 5, y + 1), (x1 - 7, y + 1), (x1 - 1, y + h - 1), (x1 - w // 5, y + h - 1)], dark, None)
        # the ramp that winds up
        p.poly([(x0 + 1, y + h - 8), (x1 - 1, y + h - 20), (x1, y + h - 8), (x0, y + h + 2)], (246, 220, 172))
        n = 2 + i
        for j in range(n):
            x = x0 + 14 + (w - 28) * (j + 0.5) / n
            p.poly([(x - 7, y + 34), (x - 7, y + 18), (x, y + 10), (x + 7, y + 18), (x + 7, y + 34)], (110, 76, 60))
        y += h
    # the top: walls still growing, a scaffold, a crane with a block
    p.poly([(108, 110), (108, 84), (122, 84), (122, 96), (138, 96), (138, 78), (152, 78), (152, 92), (170, 92), (170, 100), (192, 100), (192, 110)], stone)
    for x in (186, 206):
        p.line([(x, 112), (x, 66)], (140, 92, 48), 3)
    for yy in (72, 90):
        p.line([(182, yy), (210, yy)], (140, 92, 48), 3)
    p.line([(184, 110), (208, 72)], (140, 92, 48), 2)
    p.line([(130, 84), (130, 22)], (120, 78, 40), 5).line([(130, 24), (78, 40)], (120, 78, 40), 4).line([(130, 40), (100, 34)], (120, 78, 40), 3)
    p.line([(80, 40), (80, 62)], (60, 50, 50), 1).box(68, 62, 92, 78, (236, 206, 154))
    # two builders
    for x, yy, c in ((146, 66, (60, 110, 200)), (198, 54, (210, 70, 60))):
        p.box(x - 5, yy, x + 5, yy + 12, c).disc(x, yy - 5, 5, (230, 180, 136))
    for kind, x0, y0, tx in (("alef", 146, 4, 14), ("omega", 200, 0, 34)):
        p.poly([(x0 + tx - 5, y0 + 34), (x0 + tx + 7, y0 + 34), (x0 + tx + (-8 if tx < 20 else 9), y0 + 50)], (255, 255, 255))
        p.oval(x0 + 3, y0 + 3, x0 + 46, y0 + 37, (255, 255, 255))
        p.line([(x0 + tx - 3, y0 + 35), (x0 + tx + 5, y0 + 35)], (255, 255, 255), 3)
        glyph(p, kind, x0 + 24, y0 + 20, (52, 60, 110))
    return p


def ball(r, c):
    """A planet's disc with a flat shade on the side away from the sun."""
    n = int(2 * r + 8)
    m = n // 2
    p = Pic(n, n)
    p.disc(m, m, r, c)
    return p, m


def shaded(p, m, r, k=0.72, dx=0.30, dy=0.26):
    """The shade on a ball already drawn, and its outline again."""
    a = np.asarray(p.im).astype(np.float32)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    d = (xx - m) ** 2 + (yy - m) ** 2 <= (r - 0.5) ** 2
    s = d & ((xx - m + dx * r) ** 2 + (yy - m + dy * r) ** 2 > r * r)
    a[s, :3] *= k
    p = Pic(*p.im.size)
    p.im.paste(Image.fromarray(a.astype(np.uint8)), (0, 0))
    p.d = ImageDraw.Draw(p.im)
    p.disc(m, m, r, None)
    return p


def clip(p, m, r):
    """Only what lies on the ball."""
    k = Image.new("L", p.im.size, 0)
    ImageDraw.Draw(k).ellipse([m - r, m - r, m + r, m + r], fill=255)
    q = Pic(*p.im.size)
    q.im = masked(p.im, k)
    q.d = ImageDraw.Draw(q.im)
    return q


def planet(r, c, bands=(), spots=(), ring=None, tilt=-18):
    """[bands] (y, height, colour) and [spots] (x, y, r, colour) in shares of
    [r], turned by [tilt] degrees; [ring]: its rings' colours, inside out."""
    n = int(2 * r * (1.42 + 0.26 * len(ring or ()) + 0.06)) | 1 if ring else int(2 * r + 8) | 1
    o = n // 2
    yy, xx = (np.mgrid[0:n, 0:n] - o) / r
    co, si = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    u, v = xx * co + yy * si, -xx * si + yy * co
    a = np.zeros((n, n, 4), np.uint8)
    line = lambda m: dilate(m, 1) & ~m

    def lay(m, col):
        a[m] = (*(int(q) for q in col[:3]), 255)

    d = xx ** 2 + yy ** 2 <= 1
    away = (xx + 0.30) ** 2 + (yy + 0.26) ** 2 > 1
    halves = []
    if ring:
        q = np.hypot(u, v / 0.30)
        for back in (True, False):
            halves.append([(q > 1.42 + 0.26 * i) & (q <= 1.42 + 0.26 * (i + 1)) & ((v < 0) == back) for i in range(len(ring))])
        for m, col in zip(halves[0], ring):
            lay(m, shade(col, 0.82))
        lay(line((q > 1.42) & (q <= 1.42 + 0.26 * len(ring))) & (v < 0), BLACK)
    tone = lambda m, col: (lay(m & ~away, col), lay(m & away, shade(col, 0.70)))
    lay(line(d), BLACK)
    tone(d, c)
    for y, h, col in bands:
        tone(d & (np.abs(v - y) <= h / 2), col)
    for x, y, q0, col in spots:
        s = (u - x) ** 2 + (v - y) ** 2
        tone(d & (s <= q0 ** 2), shade(col, 0.8))
        tone(d & (s <= (q0 - 0.03) ** 2), col)
    if ring:
        whole = (q > 1.42) & (q <= 1.42 + 0.26 * len(ring))
        for m, col in zip(halves[1], ring):
            lay(m, col)
        lay(line(whole) & (v >= 0), BLACK)
    p = Pic(n, n)
    p.im = Image.fromarray(a, "RGBA")
    p.d = ImageDraw.Draw(p.im)
    return p


def earth(r):
    """Home."""
    p, m = ball(r, (58, 140, 226))
    g, w = (92, 178, 92), WHITE
    u = r / 70
    P = lambda pts: [(m + x * u, m + y * u) for x, y in pts]
    p.poly(P([(-46, -44), (-20, -56), (4, -50), (10, -34), (-6, -24), (-10, -8), (-26, -2), (-34, -18), (-52, -22)]), g, (60, 130, 66))
    p.poly(P([(-24, 6), (-4, 8), (10, 22), (2, 44), (-10, 62), (-20, 44), (-30, 22)]), g, (60, 130, 66))
    p.poly(P([(26, -30), (60, -34), (72, -8), (58, 16), (44, 40), (30, 20), (20, 0), (32, -10)]), g, (60, 130, 66))
    for x, y, a in ((-40, 6, 34), (24, -46, 30), (14, 52, 36), (-52, 34, 24), (50, 26, 26)):
        p.oval(m + x * u, m + y * u, m + (x + a) * u, m + (y + 9) * u, w, None)
        p.oval(m + (x + 8) * u, m + (y - 5) * u, m + (x + a - 8) * u, m + (y + 7) * u, w, None)
    x, y = m + 38 * u, m - 14 * u                                                    # and a pin where he is going (Jerusalem, 384 400 km)
    p.line([(x, y), (x + 5, y - 13)], BLACK, 4).line([(x, y), (x + 5, y - 13)], (222, 226, 236), 2).disc(x + 7, y - 19, 7.5, (232, 52, 48)).disc(x + 5, y - 21, 2, (255, 190, 180), None)
    p.oval(m - 26 * u, m - 72 * u, m + 26 * u, m - 58 * u, w, None).oval(m - 22 * u, m + 60 * u, m + 22 * u, m + 74 * u, w, None)
    return shaded(clip(p, m, r), m, r, 0.62)


def prince(k=1.0):
    """A very small planet with a rose, a sheep and one tree too many."""
    p = Fig(190, 190, k)
    m, r = 95, 52
    p.disc(m, m + 8, r, (190, 172, 214))
    a = np.array(p.im)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]] / k
    a[((xx - m) ** 2 + (yy - m - 8) ** 2 < (r - 1.4) ** 2) & ((xx - m + 14) ** 2 + (yy - m + 6) ** 2 > r * r)] = (156, 138, 190, 255)
    p.im = Image.fromarray(a)
    p.d = ImageDraw.Draw(p.im)
    for x, y, q in ((-14, 24, 9), (12, 34, 6), (18, 8, 7), (-30, 6, 6)):
        p.oval(m + x - q, m + y - q * 0.7, m + x + q, m + y + q * 0.7, (164, 146, 196), (128, 108, 164))
    # the tree
    p.poly([(140, 74), (150, 58), (158, 64), (149, 86)], (142, 94, 54))
    for x, y, q in ((150, 46, 15), (166, 54, 13), (138, 42, 11), (160, 38, 12)):
        p.disc(x, y, q, (76, 160, 84))
    p.disc(150, 45, 11, (76, 160, 84), None).disc(162, 50, 9, (76, 160, 84), None).disc(152, 38, 4, (120, 196, 110), None)
    # the rose under its glass
    p.line([(95, 50), (95, 36)], (60, 140, 70), 3).oval(96, 40, 103, 45, (76, 170, 84), None)
    p.disc(95, 31, 7, (226, 50, 70)).disc(95, 31, 3, (250, 120, 130), None)
    p.arc(79, 14, 111, 58, 180, 360, (220, 238, 255), 3).line([(79, 36), (79, 52), (111, 52), (111, 36)], (220, 238, 255), 3)
    # the sheep
    for x in (45, 55):
        p.line([(x, 76), (x + 2, 86)], (60, 54, 60), 4)
    for x, y, q in ((44, 66, 8), (54, 62, 9), (62, 68, 8), (52, 72, 9)):
        p.disc(x, y, q, (250, 248, 242))
    p.disc(53, 67, 9, (250, 248, 242), None).disc(46, 66, 5, (250, 248, 242), None).disc(60, 67, 5, (250, 248, 242), None)
    return p.oval(28, 56, 42, 69, (90, 82, 88)).disc(33, 61, 1.6, WHITE, None).oval(38, 52, 45, 58, (70, 62, 68))


def telescope():
    """What stands wherever there is something to see: a telescope for coins."""
    p = Fig(74, 92)
    p.oval(14, 76, 52, 90, (96, 102, 146))
    p.box(27, 44, 38, 84, (138, 146, 190)).box(27, 44, 31, 84, (176, 184, 216), None)
    p.oval(22, 38, 44, 50, (96, 102, 146))
    p.poly([(12, 14), (22, 6), (48, 4), (62, 8), (62, 32), (48, 38), (22, 36), (12, 28)], (72, 112, 190))
    p.poly([(13, 15), (22, 7), (48, 5), (61, 9), (61, 14), (22, 16)], (118, 158, 226), None)
    p.oval(54, 6, 72, 34, (214, 220, 236)).oval(59, 11, 70, 29, (40, 52, 104)).arc(60, 13, 69, 27, 190, 270, WHITE, 2)
    return p.box(26, 21, 36, 31, GOLD).line([(31, 23), (31, 29)], BLACK, 1)


def parked():
    """One of the king's, and nobody is under its glass (he is busy). From the side, that one sees what it is; and it has got a ticket."""
    p = Fig(132, 96)
    for x0, x1 in ((44, 28), (88, 104), (66, 66)):                                    # it stands on three legs
        p.line([(x0, 58), (x1, 82)], BLACK, 7).line([(x0, 58), (x1, 82)], (150, 158, 176), 5)
        p.oval(x1 - 10, 79, x1 + 10, 88, (106, 114, 136))
    p.pie(38, 4, 94, 68, 180, 360, (150, 178, 226)).arc(43, 9, 89, 63, 195, 235, (236, 242, 255), 5)
    p.poly([(56, 32), (52, 15), (60, 22), (66, 11), (72, 22), (80, 15), (76, 32)], GOLD)
    p.oval(6, 32, 126, 66, (152, 160, 182)).oval(18, 32, 114, 52, (188, 196, 216), None).arc(18, 32, 114, 52, 0, 180, (106, 114, 136), 2)
    for i, x in enumerate((20, 38, 57, 76, 95, 113)):
        p.disc(x, (53, 58, 60, 60, 58, 53)[i], 4, (255, 84, 84) if i % 2 else (124, 240, 160))
    q = [(84, 26), (99, 29), (96, 45), (81, 42)]
    return p.poly(q, (255, 246, 190)).line([(86, 31), (95, 33)], (206, 60, 60), 2).line([(85, 36), (93, 38)], (120, 116, 130), 1)


def lander():
    p = Pic(96, 92)
    for a, b in (((30, 54), (8, 82)), ((66, 54), (88, 82)), ((48, 58), (48, 84))):
        p.line([a, b], BLACK, 5).line([a, b], (200, 204, 216), 3)
        p.oval(b[0] - 8, b[1] - 3, b[0] + 8, b[1] + 5, (236, 196, 80))
    p.poly([(22, 44), (74, 44), (80, 60), (66, 68), (30, 68), (16, 60)], (236, 196, 80))
    p.line([(36, 45), (34, 67)], (196, 150, 50)).line([(60, 45), (62, 67)], (196, 150, 50))
    p.poly([(30, 44), (26, 26), (38, 12), (58, 12), (70, 26), (66, 44)], (222, 226, 236))
    p.poly([(34, 28), (44, 24), (44, 36), (34, 36)], (70, 150, 220)).poly([(62, 28), (52, 24), (52, 36), (62, 36)], (70, 150, 220))
    p.line([(58, 12), (66, 3)], (222, 226, 236), 2).disc(67, 3, 2, (240, 80, 70))
    return p


def flag():
    """One small step for a harp player."""
    p = Pic(70, 84)
    p.line([(8, 82), (8, 4)], BLACK, 5).line([(8, 81), (8, 5)], (226, 230, 240), 3)
    p.poly([(10, 6), (64, 9), (62, 44), (10, 42)], (252, 252, 255))
    p.line([(11, 12), (63, 15)], (52, 92, 214), 4).line([(11, 37), (62, 39)], (52, 92, 214), 4)
    p.line([(28, 34), (27, 17), (45, 21), (28, 34)], GOLD, 3)
    p.line([(33, 20), (33, 29)], GOLD).line([(38, 21), (38, 26)], GOLD)
    return p


def mouse():
    """It was cheese after all."""
    p = Pic(84, 54)
    p.d.arc([2, 20, 40, 60], 170, 280, fill=(200, 160, 170), width=3)
    p.oval(14, 22, 48, 46, (168, 164, 178)).disc(44, 20, 8, (168, 164, 178)).disc(44, 20, 5, (240, 180, 190), None)
    p.oval(36, 22, 58, 40, (186, 182, 196)).dot(50, 29, BLACK).dot(51, 29, BLACK).disc(58, 32, 2, (240, 110, 130))
    p.poly([(56, 46), (56, 30), (80, 38), (80, 48)], (252, 212, 80)).disc(66, 42, 3, (226, 172, 40), None).disc(74, 44, 2, (226, 172, 40), None)
    return p


def rock(rng, w, h, c=(124, 112, 146)):
    """An asteroid, w x h pixels."""
    p = Pic(w + 8, h + 8)
    cx, cy, n = w / 2 + 3, h / 2 + 3, 13
    pts = [(cx + math.cos(2 * math.pi * i / n) * w / 2 * k, cy + math.sin(2 * math.pi * i / n) * h / 2 * k)
           for i, k in enumerate(0.80 + 0.2 * rng.random(n))]
    p.poly(pts, shade(c, 0.72))
    p.poly([(x * 0.94 + cx * 0.06 - 3, y * 0.86 + cy * 0.14 - 5) for x, y in pts], c, None)
    for _ in range(max(2, w * h // 2600)):
        x, y, r = cx + (rng.random() - 0.5) * w * 0.6, cy + (rng.random() - 0.5) * h * 0.5, 4 + rng.random() * min(w, h) * 0.09
        p.oval(x - r, y - r * 0.8, x + r, y + r * 0.8, shade(c, 0.76), shade(c, 0.56))
    p.line([pts[0], *pts[1:], pts[0]], BLACK)
    return p


def gibeon(s, way, late):
    """Joshua 10: the sun lies in the doorway and stands still, and so does everything else."""
    p = s.room("gibeon")
    if late:
        gibeon_things(s, p)
        return
    k = floor(p, 13) | p.box(8.6, 5.6, 24.4, 9.4)
    cloud(way, p, k, DAY, 3, 42, 14)


def gibeon_things(s, p):
    # the town on its hill, and behind its walls Joshua's soldiers at cards: one is about to put his down, for 3000 years now
    p.drop(p.box(9, 6, 24, 9.1), 6, 14, 0.16)
    p.lay(gibeon_fort(), 8.6, 5.3)
    q = Fig(700, 110)
    for i in range(23):                                                              # what they have done meanwhile
        x = 40 + (i % 12) * 17
        y = 24 if i < 12 else 50
        for j in range(4):
            q.line([(x + j * 3, y), (x + j * 3, y + 17)], (150, 116, 74), 1)
        q.line([(x - 2, y + 14), (x + 11, y + 3)], (150, 116, 74), 1)
    p.put(q, 16.5, 7.35)
    p.put(tent(), 22.35, 7.1)
    y = 7.06
    for x, a in ((13.2, dict(robe=(176, 66, 54), eyes="shut", mouth="flat", left=(-3, 14), right=(3, 14))),
                 (14.95, dict(robe=(70, 120, 90), left=(-4, 14), right=(6, 4), mouth="smile")),
                 (18.6, dict(robe=(60, 104, 178), left=(-26, -5), right=(4, 14), eyes="up", mouth="o")),
                 (20.45, dict(robe=(150, 96, 170), left=(-4, 14), right=(3, 14), eyes="shut", mouth="flat"))):
        p.put(person(head="helmet", hair=(206, 166, 74), k=1.04, sit=True, **a), x, y + 0.06)
    q = Fig(130, 64)                                                                 # the drum they play on
    q.oval(6, 20, 122, 60, (150, 60, 46)).oval(6, 8, 122, 48, (240, 226, 190)).oval(14, 12, 114, 44, (250, 240, 214), (206, 186, 146))
    for x, t, c in ((32, 28, "gem"), (60, 24, "sun"), (88, 30, "horn")):
        q.put(card(c, 0.66), x, t)
    p.put(q, 16.72, 7.92)
    q = Fig(60, 70)                                                                  # a cobweb from the card to his helmet
    for a, b in (((8, 26), (52, 8)), ((8, 30), (54, 30)), ((12, 28), (50, 19))):
        q.line([a, b], (250, 250, 250), 1)
    for t in (0.3, 0.55, 0.8):
        q.line([(8 + 44 * t, 26 - 18 * t), (10 + 40 * t, 29 - 10 * t), (8 + 46 * t, 30)], (250, 250, 250), 1)
    q.line([(30, 30), (30, 48)], (250, 250, 250), 1).disc(30, 52, 5, (50, 44, 54))
    for d in (-1, 1):
        q.line([(30 + 4 * d, 50), (30 + 10 * d, 46)], BLACK, 1).line([(30 + 4 * d, 54), (30 + 10 * d, 58)], BLACK, 1)
    p.put(q, 17.86, 6.5)
    p.put(card("sun", 0.92), 17.5, 6.78)
    # where the sun and the moon were told to stand
    p.put(sign("GIBEON", 17, post=40), 12.2, 2.86)
    p.put(joshua(), 19.62, 2.42)
    p.put(sign("AIJALON", 17, post=40), 22.35, 2.86)
    p.put(moon_man(0.98), 26.1, 1.75)
    p.put(sign("DITTO", 15, (250, 250, 244), INK, pad=8), 27.9, 2.95)
    # below: the Amorites, and what falls from heaven (just now it doesn't)
    p.put(fluff(420, 60, 3), 7.4, 14.35)
    for i, x in enumerate((3.9, 6.6, 9.6)):
        p.put(amorite(i, 0.82), x, 13.0)
    p.put(cave_of_kings(), 22.4, 13.2)


# ------------------------------------------------------------------ the scales

GOLDS = (GOLD, (196, 140, 36), (255, 238, 160))


def balance():
    """The constellation of the scales, as somebody must have seen it: all of gold. The beam's middle is Jonathan's."""
    w, h = 22, 5.2
    p = Big(w, h)
    g, dk, lt = GOLDS
    m = 11.0                                         # the middle (the room's 15.5)
    # the post behind it, and its foot on the hall's edge
    p.poly([(m - 0.34, 0.75), (m + 0.34, 0.75), (m + 0.5, 4.9), (m - 0.5, 4.9)], dk).poly([(m - 0.34, 0.75), (m + 0.05, 0.75), (m + 0.08, 4.9), (m - 0.5, 4.9)], g)
    p.poly([(m - 1.5, 5.15), (m - 1.1, 4.62), (m + 1.1, 4.62), (m + 1.5, 5.15)], g).line([(m - 1.05, 4.7), (m + 1.05, 4.7)], lt, 3)
    # the beam: arms that get thinner, and curl up at their ends
    for d in (-1, 1):
        up_, low = [], []
        for i in range(21):
            t = i / 20
            x = m + d * (1.6 + 7.4 * t)
            y = 3.42 - 0.34 * math.sin(t * math.pi * 0.95)
            half = 0.36 * (1 - t) + 0.13
            up_.append((x, y - half))
            low.append((x, y + half))
        p.poly(up_ + low[::-1], g)
        p.line(up_, lt, 3).line(low, dk, 3)
        p.line(up_ + low[::-1] + up_[:1], BLACK, 1)
        for t in (0.22, 0.5, 0.78):
            x, y = m + d * (1.6 + 7.4 * t), 3.42 - 0.34 * math.sin(t * math.pi * 0.95)
            p.poly(star_points(x, y, 0.19, 0.08), (255, 252, 226), None)
        x, y = m + d * 9.05, 3.35
        p.disc(x, y, 0.34, g).disc(x, y, 0.16, dk)
    # where he walks: three cells, with a rail
    p.rbox(m - 1.72, 2.80, m + 1.72, 4.14, 0.18, g).rbox(m - 1.56, 2.95, m + 1.56, 4.0, 0.1, (255, 244, 196), (170, 118, 30))
    p.line([(m - 0.5, 2.97), (m - 0.5, 3.98)], (232, 206, 130), 2).line([(m + 0.5, 2.97), (m + 0.5, 3.98)], (232, 206, 130), 2)
    # its tongue, and a star on top
    p.poly(star_points(m, 0.62, 0.58, 0.2, 5), (255, 240, 160))
    p.poly([(m - 0.11, 2.8), (m, 1.3), (m + 0.11, 2.8)], (255, 252, 226))
    return p


def duck():
    """They weighed with stone ducks in Babylon."""
    p = Fig(96, 70)
    c = (150, 156, 176)
    p.oval(8, 20, 84, 62, c).poly([(78, 34), (94, 22), (86, 46)], c)
    p.oval(24, 28, 70, 54, shade(c, 1.18), shade(c, 0.7))
    p.oval(16, 8, 44, 32, c).poly([(18, 18), (4, 24), (18, 27)], (214, 160, 70))
    p.arc(20, 14, 30, 24, 10, 170, BLACK, 2)
    p.line([(34, 42), (60, 42)], shade(c, 0.7), 2).line([(38, 47), (56, 47)], shade(c, 0.7), 2)
    return p


def weights():
    """The box with the weights, 5 x 3 cells: nobody gets past."""
    p = Big(5.4, 3.7)
    o = 0.2
    p.rbox(o - 0.05, o + 0.2, o + 5.05, o + 3.42, 0.14, (104, 60, 34)).rbox(o - 0.05, o - 0.05, o + 5.05, o + 3.08, 0.14, WOOD)
    p.rbox(o + 0.22, o + 0.2, o + 4.78, o + 2.84, 0.1, (92, 38, 48))
    g, dk, lt = GOLDS
    for x, y, r, t, h in ((1.15, 1.75, 0.78, "50", 21), (2.62, 1.95, 0.60, "20", 18), (3.72, 2.12, 0.44, "5", 17)):
        x, y = x + o, y + o
        p.oval(x - r, y - 0.25 * r, x + r, y + 0.62 * r + 0.2, dk).box(x - r, y - 0.62 * r, x + r, y + 0.2 * r, dk, None)
        p.line([(x - r, y - 0.62 * r), (x - r, y + 0.2 * r)], BLACK).line([(x + r, y - 0.62 * r), (x + r, y + 0.2 * r)], BLACK)
        p.poly([(x - r, y - 0.62 * r), (x - r * 0.4, y - 0.62 * r), (x - r * 0.4, y + 0.55 * r), (x - r, y + 0.2 * r)], g, None)
        p.oval(x - r, y - 1.05 * r, x + r, y - 0.18 * r, g).disc(x, y - 0.95 * r, 0.16, lt)
        p.write(t, x, y + 0.24 * r, h, (84, 46, 10), width=4)
    p.put(duck(), 3.7 + o, 0.86 + o)
    return p


def feast():
    """Belshazzar's table (the king himself is shaking beside it)."""
    p = Fig(330, 104)
    g, dk, lt = GOLDS
    p.poly([(10, 44), (320, 44), (312, 100), (18, 100)], (240, 236, 248)).box(6, 36, 324, 48, (252, 250, 255))
    for x in range(30, 312, 34):
        p.line([(x, 50), (x - 3, 98)], (208, 204, 226), 3)
    for x, h in ((44, 30), (112, 24), (262, 28)):                                    # the cups out of the temple
        p.box(x - 3, 34 - h * 0.45, x + 3, 36, dk).oval(x - 9, 32, x + 9, 38, g)
        p.poly([(x - 12, 36 - h), (x + 12, 36 - h), (x + 7, 36 - h * 0.45), (x - 7, 36 - h * 0.45)], g).oval(x - 12, 33 - h, x + 12, 39 - h, (150, 40, 60))
    p.oval(140, 20, 204, 40, (214, 220, 236))                                        # a roast, and grapes
    p.oval(150, 6, 196, 32, (176, 104, 56)).line([(192, 16), (208, 8)], (250, 244, 230), 6)
    for x, y in ((226, 30), (234, 30), (230, 23), (238, 24), (222, 24), (230, 16)):
        p.disc(x, y, 5, (130, 70, 160))
    return p


def wise(i, a):
    """One with a pointed hat full of stars."""
    p = Fig(92, 124, 0.9)
    p.put(person(head="bald", k=0.9, **a), 46, 72)
    c = a["robe"]
    p.poly([(30, 42), (62, 42), (50, 4)], shade(c, 0.8)).line([(30, 42), (62, 42)], GOLD, 4)
    for x, y in ((44, 32), (52, 24), (49, 14)):
        p.poly(star_points(x, y, 4, 1.6, 5), (255, 240, 160), None)
    if i == 1:                                       # he holds his book upside down
        p.poly([(30, 78), (46, 82), (62, 78), (62, 60), (46, 64), (30, 60)], (250, 246, 232)).line([(46, 64), (46, 82)], BLACK)
        letters(p, "V", 34, 63, 8, (90, 90, 120), 2)
        letters(p, "W", 49, 63, 8, (90, 90, 120), 2, turn=180)
    return p


def scales(s, way, late):
    """Daniel 5: thou art weighed in the balances, and art found wanting."""
    p = s.room("scales")
    if late:
        p.lay(balance(), 4.5, -0.1)
        p.drop(p.box(16, 7, 21, 10.2), 6, 12, 0.18)
        p.lay(weights(), 15.8, 6.78)
        p.put(feast(), 7.0, 14.1)
        # "but they could not read the writing": the king's wise men
        for i, (x, a) in enumerate(((13.4, dict(robe=(74, 90, 170), beard=(236, 236, 240), eyes="up", mouth="flat", right=(4, -14), left=(-2, 14), trim=GOLD)),
                                    (15.3, dict(robe=(60, 132, 120), beard=(120, 84, 56), eyes="up", mouth="o", left=(-3, 12), right=(-6, 12))),
                                    (17.2, dict(robe=(160, 80, 60), beard=(200, 200, 208), eyes="up", mouth="flat", left=(-6, -16), right=(4, 14), trim=GOLD)))):
            p.put(wise(i, a), x, 14.1)
        p.put(bubble("?", 20), 18.6, 13.3)
        # the wall that is written on
        q = Big(6.6, 3.2)
        q.rbox(0.05, 0.05, 6.5, 3.1, 0.12, (150, 112, 78)).rbox(0.2, 0.2, 6.35, 2.95, 0.08, (246, 236, 214))
        for a, b in (((0.5, 0.6), (0.9, 0.45)), ((5.4, 2.6), (6.0, 2.5)), ((0.4, 2.4), (0.7, 2.65))):
            q.line([a, b], (222, 206, 176), 2)
        p.lay(q, 25.3, 1.65)
        return
    slabs(way, p, floor(p))


# ------------------------------------------------- the field, and the stone Ezel

MEADOW = ((62, 108, 104), (54, 97, 98), (94, 148, 122))         # grass at night: one, the other, and its blades
CLIFF = ((112, 92, 128), (86, 70, 106), (138, 116, 148))
PATH = ((222, 214, 226), (208, 198, 216), (188, 176, 202))      # ground by moonlight


def island(p, k, depth=34, seed=1):
    """A piece of land that floats: grass on top, and rock hanging down below it. [k]: its shape."""
    n = noise((p.h, p.w), 38, seed)
    w = blur(k, 10)
    k = w > 0.5 + 0.30 * (n - 0.5)
    # the rock beneath: teeth of several lengths
    x = np.arange(p.w)
    teeth = (depth * (0.55 + 0.45 * np.abs(np.sin(x / 23.0 + 1.3 * np.sin(x / 61.0 + seed))) + 0.30 * np.sin(x / 9.0))).astype(int)
    low = p.none()
    for d in range(1, int(teeth.max()) + 1):
        low |= shift(k, 0, d) & (teeth >= d)[None, :]
    low &= ~k
    p.ring(k | low, 6, EDGE)
    p.ring(k | low, 3)
    p.fill(low, CLIFF[0])
    p.fill(low & (((x[None, :] + (np.arange(p.h)[:, None] // 11) * 17) % 46) < 17), CLIFF[1])
    p.fill(low & ~shift(low | k, 0, -7), CLIFF[1])
    p.fill(low & shift(k, 0, 9), (74, 60, 92))
    p.fill(k, MEADOW[0])
    p.fill(k & (noise((p.h, p.w), 150, seed + 3) > 0.56), MEADOW[1])
    p.a[dilate(k, 2) & ~k & low] = 0
    p.rim(k, 5, (116, 170, 134))
    return k


def tufts(p, m, n, seed, color=None, flowers=0):
    rng = np.random.default_rng(seed)
    color = color or MEADOW[2]
    ok = ~dilate(~m, 9)
    for _ in range(n):
        x, y = int(rng.integers(6, p.w - 6)), int(rng.integers(10, p.h - 4))
        if ok[y, x]:
            for dx, h in ((-4, 5), (0, 9), (4, 6)):
                p.a[y - h:y, x + dx:x + dx + 2] = color
    for _ in range(flowers):
        x, y = int(rng.integers(6, p.w - 6)), int(rng.integers(6, p.h - 6))
        if ok[y, x]:
            c = [(236, 232, 250), (250, 222, 130), (222, 164, 214)][int(rng.integers(0, 3))]
            p.a[y - 3:y + 4, x - 1:x + 2] = c
            p.a[y - 1:y + 2, x - 3:x + 4] = c
            p.a[y - 1:y + 2, x - 1:x + 2] = (240, 180, 60)


def trodden(way, p, m, seed=0, tones=PATH, front=None):
    """A path of bare ground."""
    n = noise((p.h, p.w), 90, seed + 11)
    rng = np.random.default_rng(seed)
    spots = [(int(rng.integers(6, p.w - 8)), int(rng.integers(6, p.h - 8))) for _ in range(p.w * p.h // 5200)]

    def paint(a, m):
        a[m] = tones[0]
        a[m & (n > 0.60)] = tones[1]
        inner = ~dilate(~m, 6)
        for x, y in spots:
            if inner[y, x]:
                a[y:y + 2, x:x + 4][m[y:y + 2, x:x + 4]] = tones[2]
        a[m & dilate(~way.all[p.at], 5)] = tones[2]

    way.add(p, m, paint, front)


def ezel():
    """"Thou shalt remain by the stone Ezel" (1 Samuel 20:19)."""
    p = Fig(290, 252)
    c, dk, lt = (150, 150, 176), (112, 110, 142), (186, 188, 208)
    q, p = p, Fig(290, 236)
    p.oval(10, 196, 280, 232, (44, 80, 84), None)
    p.poly([(24, 212), (16, 150), (34, 84), (66, 40), (118, 14), (168, 12), (214, 34), (248, 80), (266, 142), (262, 206), (210, 220), (84, 222)], c)
    p.poly([(214, 34), (248, 80), (266, 142), (262, 206), (210, 220), (226, 150), (216, 90)], dk, None)
    p.poly([(34, 84), (66, 40), (118, 14), (150, 13), (104, 40), (66, 78), (44, 130)], lt, None)
    p.line([(24, 212), (16, 150), (34, 84), (66, 40), (118, 14), (168, 12), (214, 34), (248, 80), (266, 142), (262, 206), (210, 220), (84, 222), (24, 212)], BLACK, 2)
    p.write("EZEL", 132, 104, 46, (78, 76, 110), 9).write("EZEL", 130, 101, 46, (92, 90, 124), 7)
    p.write("D + J", 118, 168, 20, (100, 98, 134), 4)
    p.loop(76, 148, 160, 190, (100, 98, 134), 3)
    for x, y, r in ((44, 196, 15), (66, 206, 12), (234, 196, 13), (24, 186, 9)):                 # moss, and a snail
        p.oval(x - r, y - r * 0.7, x + r, y + r * 0.7, (86, 142, 112), (60, 104, 92))
    p.line([(172, 28), (182, 46), (176, 66)], dk, 3).line([(182, 46), (196, 52)], dk, 2)
    q.oval(150, 16, 186, 27, (236, 214, 170)).disc(166, 14, 11, (196, 120, 90)).arc(160, 8, 172, 20, 0, 300, (140, 76, 60), 2)
    q.oval(178, 11, 190, 26, (236, 214, 170)).line([(186, 13), (190, 4)], BLACK, 2).line([(182, 12), (182, 3)], BLACK, 2)
    q.im.alpha_composite(p.im, (0, 16))
    return q


def stuck_arrow(deg=-38, k=1.0):
    """It came from the right."""
    p = Tilted(90, 90, deg, 45, 78, k)
    p.line([(45, 78), (45, 14)], BLACK, 5).line([(45, 77), (45, 15)], (206, 160, 100), 3)
    for d in (-1, 1):
        p.poly([(45, 12), (45 + 9 * d, 4), (45 + 9 * d, 20), (45, 30)], (236, 240, 250) if d < 0 else (224, 90, 80))
    q = Fig(90, 90, k)
    q.oval(33, 73, 57, 83, (44, 80, 84), None)
    q.im.alpha_composite(p.im)
    return q


def olive(k=1.0, seed=0):
    """A tree from the front, by night."""
    p = Fig(130, 170, k)
    c, dk, lt = (74, 128, 112), (56, 102, 98), (112, 164, 134)
    p.oval(22, 152, 112, 168, (44, 80, 84), None)
    p.poly([(54, 162), (58, 112), (44, 88), (52, 84), (64, 102), (70, 78), (80, 80), (76, 108), (92, 92), (98, 98), (80, 122), (84, 162)], (128, 96, 92))
    rng = np.random.default_rng(seed)
    q = Fig(130, 170, k)
    for x, y, r in ((36, 72, 25), (64, 46, 32), (96, 66, 27), (64, 82, 24), (40, 48, 22), (90, 40, 22)):
        q.disc(x, y, r, c, None)
    q.outline()
    for x, y, r in ((34, 60, 13), (60, 32, 16), (90, 50, 13), (62, 70, 11)):
        q.disc(x, y, r, lt, None)
    for x, y, r in ((44, 86, 12), (86, 82, 13), (104, 72, 10)):
        q.disc(x, y, r, dk, None)
    for _ in range(9):
        x, y = 24 + rng.random() * 86, 24 + rng.random() * 68
        q.disc(x, y, 3, (54, 60, 84))
    p.im.alpha_composite(q.im)
    return p


def stump(k=1.0):
    """An owl's (she is alive: a sprite)."""
    p = Fig(90, 90, k)
    bark = (120, 92, 96)
    p.oval(8, 66, 86, 86, (44, 80, 84), None)
    p.poly([(24, 34), (66, 34), (70, 66), (80, 78), (62, 74), (46, 80), (30, 74), (12, 78), (20, 64)], bark)
    p.oval(24, 26, 66, 42, (196, 164, 140)).loop(32, 29, 58, 39, (150, 116, 104), 2).loop(40, 32, 50, 36, (150, 116, 104), 2)
    for x, y in ((30, 48), (44, 52), (58, 46)):
        p.line([(x, y), (x + 1, y + 14)], shade(bark, 0.75), 2)
    p.poly([(66, 44), (82, 34), (84, 38), (69, 52)], bark).oval(78, 28, 90, 38, (86, 142, 112))
    return p


def arrow(s, way, late):
    """1 Samuel 20: the field where the two friends said goodbye, with the stone Ezel. Is not the arrow beyond thee?"""
    p = s.room("arrow", 3)
    if late:
        p.put(ezel(), 19.6, 4.62)
        for x, y, d in ((3.4, 6.55, -34), (5.0, 6.75, -42), (6.7, 6.5, -30)):
            p.put(stuck_arrow(d, 0.9), x, y)
        p.put(sign("< BEYOND", 17, post=18), 10.5, 1.32)                               # (go on, further to the left)
        p.put(stump(0.9), 0.98, 6.0)
        p.put(olive(0.92, 1), 30.9, 3.5)
        p.put(olive(0.74, 2), 14.95, 5.9)
        p.put(olive(0.80, 3), 30.95, 9.4)
        return
    # the land
    rng = np.random.default_rng(3)
    k = p.box(-0.1, 1.0, 32.6, 13.3, 1.2) | p.box(23.4, 0, 30.6, 3, 0.4)
    hole = blur(p.box(1.75, 7.8, 8.2, 11.1) | p.box(7.9, 8.8, 10.0, 10.1), 8) > 0.5
    k = island(p, k, 40, 5)
    way.plain[p.at] |= dilate(k, 8)
    tufts(p, k & ~hole, 900, 4, flowers=130)
    # a hole in it: one looks down past its rock to the stars
    inner = hole & shift(~hole, 0, 26)
    p.fill(hole, (14, 12, 44))
    p.fill(inner, CLIFF[1])
    p.fill(hole & shift(~hole, 0, 13), CLIFF[0])
    p.ring(inner, 2, (0, 0, 0), ~hole)
    p.ring(hole, 3)
    q = np.random.default_rng(12)
    ys, xs = np.nonzero(hole & ~inner)
    for i in q.integers(0, len(xs), 70):
        d = int(q.integers(2, 4))
        p.a[ys[i]:ys[i] + d, xs[i]:xs[i] + d][(hole & ~inner)[ys[i]:ys[i] + d, xs[i]:xs[i] + d]] = [(176, 188, 240), (255, 255, 255), (250, 226, 170)][int(q.integers(0, 3))]
    p.put(planet(30, (240, 150, 96), [(-0.45, 0.24, (250, 184, 124)), (0.12, 0.3, (214, 112, 82))], ring=[(250, 214, 150)], tilt=-16), 5.4, 10.0)
    # what it has to hit, over there on the other side: the gong hangs in the middle of a target
    for r, c in ((1.27, (0, 0, 0)), (1.21, (250, 250, 252)), (0.98, (60, 110, 200)), (0.76, (250, 250, 252))):
        p.fill(p.oval(1.5, 9.5, r), c)
    for x0, x1 in ((0.75, 0.45), (2.25, 2.55)):
        q = p.line([(x0, 10.5), (x1, 11.25)], 0.1)
        p.ring(q, 2)
        p.fill(q, (166, 116, 70))
    # the window that the stone has to fly through
    q = Big(1.5, 2.8)
    for y in (0.1, 1.9):
        q.rbox(0.05, y, 1.25, y + 0.82, 0.12, (150, 150, 176)).rbox(0.17, y + 0.1, 1.13, y + 0.42, 0.08, (178, 178, 202), None)
    p.lay(q, 7.85, 8.1)
    # the paths
    trodden(way, p, floor(p, 7, 3, lambda x, y: (x, y) != (8, 9)))


# -------------------------------------------------------- the sun goes to bed

BOARDS = ((242, 220, 184), (234, 208, 168), (208, 176, 132))


def boards(way, p, m, seed=0, tones=BOARDS, front=None, tall=0.5, long=3.2, upright=None):
    """A wooden floor. [upright](x, y): there the boards run up and down."""
    x, y = np.broadcast_to(p.x, (p.h, p.w)), np.broadcast_to(p.y, (p.h, p.w))
    if upright is not None:
        q = upright(x, y)
        x, y = np.where(q, y, x), np.where(q, x, y)

    def paint(a, m):
        row = np.floor(y / tall).astype(int)
        off = x / long + ((row * 7 + seed) % 5) / 5
        n = np.floor(off).astype(int)
        a[m] = tones[0]
        a[m & ((row * 5 + n * 3) % 3 == 0)] = tones[1]
        t = 1.0 / C
        a[m & (((y / tall) % 1 < 2 * t) | ((off % 1) < 0.7 * t))] = tones[2]
        a[m & dilate(~way.all[p.at], 4)] = tones[2]

    way.add(p, m, paint, front)


def bed():
    """The sun's own, and he in it: his rays are off for the night, and his nose is what Jonathan hops on. The sheet is
    white and calm there, so that one sees who stands on it. (In the room's cells; its corner is at 11.8, 4.7.)"""
    p = Big(9.5, 5.6)
    X, Y = (lambda x: x - 11.8), (lambda y: y - 4.7)
    P = lambda pts: [(X(x), Y(y)) for x, y in pts]
    wood, dk = (164, 104, 58), (118, 70, 40)
    # the head end, and the mattress
    p.rbox(X(12.2), Y(5.03), X(20.8), Y(5.62), 0.12, wood).rbox(X(12.4), Y(5.1), X(20.6), Y(5.2), 0.04, shade(wood, 1.3), None)
    p.rbox(X(12.34), Y(5.34), X(20.66), Y(9.3), 0.22, (250, 248, 252))
    # a pillow with frills
    q = Big(9.5, 5.6)
    for x in np.arange(13.86, 19.2, 0.3):
        for y in (5.42, 7.3):
            q.disc(X(x), Y(y), 0.19, WHITE, None)
    for y in np.arange(5.5, 7.3, 0.3):
        for x in (13.8, 19.2):
            q.disc(X(x), Y(y), 0.19, WHITE, None)
    p.im.alpha_composite(q.outline((120, 136, 180, 255)).im)
    p.d = ImageDraw.Draw(p.im)
    p.rbox(X(13.84), Y(5.4), X(19.16), Y(7.4), 0.4, (218, 228, 250), (150, 166, 208))
    for c in (((14.1, 5.8), (14.7, 6.1)), ((14.1, 6.9), (14.6, 6.7)), ((18.9, 6.95), (18.4, 6.75))):
        p.line(P(c), (190, 204, 238), 3)
    # a soft toy at his side: the moon, with a button for an eye
    q = Pic(60, 60)
    q.d.ellipse([5, 5, 53, 53], fill=(240, 236, 214))
    q.d.ellipse([22, -1, 62, 39], fill=(0, 0, 0, 0))
    q.outline()
    q.d.line([(14, 27), (20, 33)], fill=BLACK, width=2)
    q.d.line([(20, 27), (14, 33)], fill=BLACK, width=2)
    q.d.arc([18, 30, 34, 45], 40, 140, fill=(190, 110, 100), width=2)
    q.d.line([(8, 22), (12, 24)], fill=(200, 194, 168), width=2)
    q.d.line([(30, 47), (32, 43)], fill=(200, 194, 168), width=2)
    p.put(q, X(13.05), Y(6.7))
    # his head: round and warm, and sound asleep
    m, n, rx, ry = 16.5, 6.5, 1.44, 1.22
    face, warm = (255, 214, 84), (248, 190, 62)
    p.oval(X(m - rx), Y(n - ry), X(m + rx), Y(n + ry), warm)
    q = Big(9.5, 5.6)
    q.oval(X(m - rx + 0.02), Y(n - ry + 0.02), X(m + rx - 0.02), Y(n + ry - 0.02), face, None)
    a = np.array(q.im)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]] / C
    a[((xx - X(m) + 0.10) / rx) ** 2 + ((yy - Y(n) + 0.12) / ry) ** 2 > 0.98] = 0
    p.im.alpha_composite(Image.fromarray(a))
    p.d = ImageDraw.Draw(p.im)
    for d in (-1, 1):
        p.disc(X(m + 1.0 * d), Y(n + 0.42), 0.18, (252, 156, 96), None)
        x, y = X(m + 0.98 * d), Y(n - 0.04)
        p.arc(x - 0.22, y - 0.2, x + 0.22, y + 0.16, 15, 165, BLACK, 4)
        for i in (-1, 0, 1):
            p.line([(x + 0.14 * i, y + 0.13 - 0.03 * abs(i)), (x + 0.21 * i, y + 0.26 - 0.05 * abs(i))], BLACK, 2)
    p.oval(X(m - 0.17), Y(n + 0.72), X(m + 0.17), Y(n + 0.95), (150, 60, 50))
    # his nightcap
    cap = (74, 98, 196)
    p.poly(P([(15.24, 5.9), (15.4, 5.42), (15.9, 5.1), (16.7, 5.03), (17.5, 5.12), (18.2, 5.3), (18.72, 5.62), (18.92, 5.98), (18.5, 5.76), (17.95, 5.66), (17.64, 5.7)]), cap)
    p.line(P([(17.3, 5.16), (17.62, 5.44), (17.6, 5.68)]), shade(cap, 0.72), 3)
    for x, y, u in ((16.0, 5.42, 0.14), (16.72, 5.28, 0.12), (17.28, 5.45, 0.1), (18.26, 5.52, 0.09)):
        p.poly(star_points(X(x), Y(y), u, u * 0.42, 5), GOLD, None)
    p.rope(P([(15.3, 5.88), (16.5, 5.73), (17.72, 5.74)]), WHITE, 11).disc(X(18.98), Y(6.12), 0.2, WHITE)
    # the sheet folded over him, his hands that hold it, and what jumping does to it
    p.poly(P([(12.2, 7.56), (13.6, 7.48), (15.0, 7.56), (16.5, 7.62), (18.0, 7.56), (19.4, 7.48), (20.8, 7.56), (20.8, 8.5), (12.2, 8.5)]), (252, 252, 255))
    for d in (-1, 1):
        for x0, y0, x1, y1 in ((0.62, 7.96, 1.02, 7.84), (0.60, 8.2, 1.08, 8.24), (1.4, 8.02, 1.9, 7.94), (2.5, 8.2, 3.1, 8.16), (3.3, 7.86, 3.8, 7.8)):
            p.line(P([(m + d * x0, y0), (m + d * x1, y1)]), (206, 214, 238), 3)
        x = m + 2.05 * d
        p.oval(X(x - 0.33), Y(7.36), X(x + 0.33), Y(7.82), face)
        for i in (-1, 0, 1):
            p.line(P([(x + 0.13 * i, 7.58), (x + 0.13 * i, 7.77)]), (214, 150, 40), 2)
    # the quilt
    cols = [(224, 92, 84), (250, 200, 90), (110, 176, 214), (142, 190, 116), (196, 130, 190), (244, 150, 90), (246, 232, 200)]
    x0, y0, u, v = 12.24, 8.4, 8.52 / 13, 0.45
    for j in range(2):
        for i in range(13):
            c = cols[(i * 3 + j * 5 + (i * j) % 3) % 7]
            a, b = X(x0 + i * u), Y(y0 + j * v)
            p.box(a, b, a + u, b + v, c, shade(c, 0.78))
            cx, cy, k = a + u / 2, b + v / 2, (i + 2 * j) % 4
            if k == 0:
                p.poly(star_points(cx, cy, 0.2, 0.08, 5), shade(c, 1.45), None)
            elif k == 1:
                p.disc(cx, cy, 0.12, shade(c, 1.45), None)
            elif k == 2:
                p.line([(cx - 0.17, cy - 0.17), (cx + 0.17, cy + 0.17)], shade(c, 1.4), 3).line([(cx + 0.17, cy - 0.17), (cx - 0.17, cy + 0.17)], shade(c, 1.4), 3)
    p.box(X(x0), Y(y0), X(x0 + 8.52), Y(y0 + 2 * v), None)
    p.line(P([(x0, y0 + 0.04), (x0 + 8.5, y0 + 0.04)]), (120, 60, 60), 1)
    # the foot end
    p.rbox(X(12.12), Y(9.16), X(20.88), Y(9.56), 0.12, wood).rbox(X(12.35), Y(9.22), X(20.65), Y(9.33), 0.05, shade(wood, 1.28), None)
    for x in (12.24, 20.76):
        for y in (5.24, 9.3):
            p.disc(X(x), Y(y), 0.23, dk).disc(X(x - 0.05), Y(y - 0.05), 0.1, shade(wood, 1.3), None)
    return p


def bedside():
    """An alarm clock, set to MORNING, and what he reads."""
    p = Fig(200, 200)
    wood = (150, 92, 54)
    p.box(20, 104, 180, 190, wood).box(12, 92, 188, 108, shade(wood, 1.25))
    p.box(36, 118, 164, 142, shade(wood, 0.85)).disc(100, 130, 5, GOLD).box(36, 152, 164, 178, shade(wood, 0.85)).disc(100, 165, 5, GOLD)
    # the clock
    p.line([(62, 88), (54, 98)], BLACK, 5).line([(98, 88), (106, 98)], BLACK, 5)
    for x in (58, 102):
        p.pie(x - 14, 24, x + 14, 52, 180, 360, (240, 190, 70))
    p.line([(80, 36), (80, 24)], BLACK, 4)
    p.disc(80, 66, 31, (224, 80, 70)).disc(80, 66, 24, (255, 255, 255))
    p.line([(80, 66), (80, 50)], BLACK, 3).line([(80, 66), (92, 72)], BLACK, 3).disc(80, 66, 3, BLACK)
    for i in range(12):
        a = i * math.pi / 6
        p.disc(80 + 20 * math.cos(a), 66 + 20 * math.sin(a), 1.2, (60, 60, 90), None)
    # a book
    p.poly([(122, 92), (128, 58), (172, 58), (176, 92)], (70, 90, 170)).box(126, 84, 174, 92, (250, 246, 232))
    p.pie(138, 62, 162, 82, 90, 270, (250, 236, 170))
    return p


def rays_on_hangers():
    """What he wears by day."""
    p = Fig(250, 200)
    p.line([(20, 24), (20, 184)], BLACK, 9).line([(20, 24), (20, 184)], (140, 150, 180), 7).line([(230, 24), (230, 184)], BLACK, 9).line([(230, 24), (230, 184)], (140, 150, 180), 7)
    p.oval(4, 176, 38, 188, (110, 120, 150)).oval(212, 176, 246, 188, (110, 120, 150))
    p.rope([(14, 24), (236, 24)], (176, 184, 208), 7)
    for i, x in enumerate((48, 80, 112, 144, 176, 206)):
        t = (0, 6, 0, 8, 2, 5)[i]
        p.arc(x - 5, 16, x + 5, 30, 180, 60, BLACK, 2).line([(x, 30), (x - 13, 44)], (120, 84, 56), 3).line([(x, 30), (x + 13, 44)], (120, 84, 56), 3)
        c = [(255, 206, 70), (255, 178, 60), (255, 224, 110)][i % 3]
        p.poly([(x - 14, 44), (x + 14, 44), (x, 142 + t)], c).line([(x - 8, 48), (x - 1, 124)], shade(c, 1.5), 3)
    return p


def hurdle():
    p = Fig(64, 56)
    for x in (12, 32, 52):
        p.poly([(x - 5, 54), (x - 5, 12), (x, 4), (x + 5, 12), (x + 5, 54)], (250, 246, 236))
    for y in (18, 36):
        p.box(2, y, 62, y + 7, (250, 246, 236))
    return p


def slippers():
    p = Fig(100, 60)
    for x in (24, 68):
        p.oval(x - 17, 8, x + 17, 56, (240, 150, 70)).oval(x - 11, 26, x + 11, 52, (250, 232, 206))
        p.disc(x, 16, 7, WHITE)
        p.poly(star_points(x, 16, 9, 4, 8), (255, 220, 90), (190, 120, 30))
    return p


def toys():
    p = Fig(230, 200)
    # a chest
    p.box(12, 96, 132, 180, (88, 130, 196)).box(6, 84, 138, 100, (112, 156, 220)).box(62, 92, 82, 112, GOLD)
    p.poly(star_points(40, 142, 14, 6, 5), GOLD).poly(star_points(104, 142, 14, 6, 5), GOLD)
    # what looks out of it: a wooden giraffe, a ball
    p.line([(40, 86), (40, 34)], BLACK, 13).line([(40, 86), (40, 35)], (246, 200, 92), 11)
    for y in (48, 62, 76):
        p.disc(41, y, 3, (176, 112, 50), None)
    p.oval(28, 22, 60, 40, (246, 200, 92)).disc(36, 28, 1.6, BLACK).line([(38, 22), (38, 14)], BLACK, 2).line([(44, 22), (44, 14)], BLACK, 2)
    p.disc(98, 70, 20, (224, 90, 84)).pie(78, 50, 118, 90, 240, 300, (250, 244, 230)).pie(78, 50, 118, 90, 60, 120, (250, 244, 230))
    p.box(12, 84, 132, 100, (112, 156, 220)).box(62, 90, 82, 110, GOLD)
    # and blocks
    for x, y, t, c in ((150, 140, "S", (224, 92, 84)), (190, 140, "N", (110, 176, 110)), (170, 100, "U", (240, 170, 70))):
        p.box(x, y, x + 38, y + 38, c).box(x + 5, y + 5, x + 33, y + 33, shade(c, 1.5), None).write(t, x + 19, y + 19, 18, shade(c, 0.6), 4)
    return p


def slate():
    """There are only ninety and nine (Luke 15:4)."""
    p = Fig(230, 82)
    p.line([(115, 2), (60, 16)], (120, 78, 44), 2).line([(115, 2), (170, 16)], (120, 78, 44), 2)
    p.rbox(4, 14, 224, 78, 5, (170, 112, 62)).box(11, 21, 217, 71, (52, 66, 74))
    p.write("SHEEP:", 66, 46, 22, (240, 244, 240), 4).write("99", 148, 46, 24, (255, 226, 130), 4).write("?", 194, 46, 24, (250, 150, 140), 4)
    return p


def picture(k=1.0):
    """They never meet."""
    p = Fig(120, 88, k)
    p.box(4, 4, 116, 84, (214, 164, 60)).box(12, 12, 108, 76, (40, 48, 104))
    p.disc(52, 44, 22, (240, 236, 214)).disc(62, 38, 19, (40, 48, 104), None)
    p.poly([(88, 40), (80, 31), (82, 25), (88, 29), (94, 25), (96, 31)], (240, 90, 110))
    for x, y in ((24, 24), (98, 60), (30, 66)):
        p.disc(x, y, 1.5, (255, 255, 255), None)
    return p


def the_hop(s, way, late):
    """Joshua 10:13: the sun hasted not to go down. No wonder, with somebody jumping on his bed."""
    p = s.room("the_hop", 3)
    if late:
        p.drop(p.box(2.0, 5.0, 28.0, 10.0), 10, 17, 0.20, way.all[p.at])               # (the stage is higher than the floor)
        p.drop(p.box(12.4, 5.3, 20.7, 9.3), 6, 4, 0.25)
        p.lay(bed(), 11.8, 4.7)
        p.put(bedside(), 10.4, 7.3)
        p.put(rays_on_hangers(), 24.3, 7.15)
        p.put(slippers(), 21.75, 8.68)
        p.put(toys(), 7.0, 7.1)
        p.put(hurdle(), 24.3, 8.6)
        p.put(slate(), 25.4, 1.0)
        return
    # the room, without its ceiling
    wall, paper, top = (58, 66, 134), (72, 84, 158), (120, 130, 200)
    k = p.box(0.9, -0.25, 32.1, 14.35, 0.35)
    p.ring(k, 6, EDGE)
    p.ring(k, 3)
    p.fill(k, wall)
    way.plain[p.at] |= dilate(k, 8)
    p.fill(p.box(1.15, 0.02, 31.85, 14.1, 0.25) & k, top)
    p.fill(p.box(1.5, 0.35, 31.5, 13.75, 0.1), wall)
    m = p.box(1.5, 0.35, 31.5, 2.0)                                                  # the far wall, papered
    p.fill(m, paper)
    for i in range(38):
        for j in range(3):
            x, y = 1.9 + i * 0.8 + 0.4 * (j % 2), 0.62 + j * 0.5
            q = Pic(14, 14)
            q.poly(star_points(6.5, 6.5, 5, 2, 5), (150, 152, 206) if (i + j) % 4 else (236, 206, 110), None)
            if x < 31.2:
                p.put(q, x, y)
    # the stage in its middle, high and with a front of planks: nobody would run onto that. On it a carpet, and all that he has
    c = p.box(2.0, 4.98, 27.98, 10.02)
    lip, front = (178, 116, 66), (112, 68, 42)
    p.fill(c, front)
    p.fill(c & (p.y > 9.5) & (((p.x + 0.35) % 0.86) < 0.05), (74, 44, 30))
    p.fill(c & (p.y > 9.94), (74, 44, 30))
    top = p.box(2.0, 4.98, 27.98, 9.52)
    p.ring(top, 2, (0, 0, 0), ~c)
    p.fill(top, lip)
    p.rim(top, 4, shade(lip, 1.4))
    p.fill(p.box(2.0, 9.43, 27.98, 9.52), shade(lip, 1.4))
    k = p.box(2.3, 5.28, 27.68, 9.2, 0.06)
    p.ring(k, 2, shade(lip, 0.6))
    p.fill(k, (104, 86, 164))
    p.fill(k & ~shift(k, 5, 9), (84, 68, 142))                                       # (the lip's shadow on it)
    boards(way, p, floor(p, 5, 2), 1, upright=lambda x, y: ((x > 28) & (y > 5) & (y < 10)) | (y < 2) | (y > 13))


# ------------------------------------------------------- the moon and its stars

DUST = ((202, 202, 212), (191, 191, 203), (168, 168, 182))


def moon_ball(p, x, y, r):
    """The moon under the plain: grey highlands full of craters, and some of them have windows."""
    d = np.hypot(p.x - x, p.y - y)
    for q, col in ((2.0, (30, 28, 72)), (1.25, (42, 40, 92)), (0.55, (66, 64, 118))):
        p.a[d < r + q] = col
    rng = np.random.default_rng(12)
    for _ in range(60):
        u, v = int(rng.integers(0, p.w - 3)), int(rng.integers(0, p.h - 3))
        if d[v, u] > r + 0.1:
            p.a[v:v + 2, u:u + 2] = (176, 188, 240)
    ball = d <= r
    p.a[d <= r + 0.07] = 0
    p.a[ball] = (140, 140, 160)
    away = ball & (np.hypot(p.x - x + 0.10 * r, p.y - y + 0.14 * r) > r)
    p.a[ball & (np.hypot(p.x - x - 0.07 * r, p.y - y - 0.09 * r) > r)] = (160, 160, 178)
    holes = [(u + 0.5, v + 0.75, 1.0) for u, v in zone_sky.CHOIR]
    for _ in range(9000):
        q = 0.18 + 0.85 * rng.random() ** 2.2
        t, l = rng.random() * 2 * math.pi, math.sqrt(rng.random()) * (r - q * 0.6)
        cx, cy = x + math.cos(t) * l, y + math.sin(t) * l
        if not 20 < cy < 36 or any((cx - u) ** 2 + (cy - v) ** 2 < (q + w + 0.15) ** 2 for u, v, w in holes):
            continue
        holes.append((cx, cy, q))
    for cx, cy, q in holes[len(zone_sky.CHOIR):]:
        u, v = p.px(cx, cy)
        n = int(q * C) + 4
        w = np.s_[max(0, int(v) - n):min(p.h, max(0, int(v) + n)), max(0, int(u) - n):min(p.w, max(0, int(u) + n))]
        a, b = p.a[w], ball[w]
        if not a.size:
            continue
        yy, xx = np.mgrid[w]
        e = np.hypot(xx - u, yy - v) / C
        a[b & (e < q)] = (184, 184, 200)
        a[b & (e < q) & (np.hypot(xx - u - q * C * 0.16, yy - v - q * C * 0.20) / C < q * 0.98)] = (104, 104, 128)
        a[b & (np.hypot(xx - u - q * C * 0.14, yy - v - q * C * 0.18) / C < q * 0.72) & (e < q - 0.02)] = (120, 120, 142)
    p.a[away] *= 0.76
    for u, v in zone_sky.CHOIR:                                                      # somebody lives in these
        for a, b, col in ((0.80, 0.36, (0, 0, 0)), (0.76, 0.32, (200, 200, 214)), (0.63, 0.235, (0, 0, 0)), (0.59, 0.20, (58, 56, 82))):
            p.a[ball & p.oval(u + 0.5, v + 0.75, a, b)] = col


def dusty(way, p, m, late=()):
    """Moon dust."""
    n = noise((p.h, p.w), 130, 9)
    rng = np.random.default_rng(6)
    specks = [(int(rng.integers(8, p.w - 8)), int(rng.integers(8, p.h - 8))) for _ in range(420)]

    def paint(a, m):
        a[m] = DUST[0]
        a[m & (n > 0.60)] = DUST[1]
        inner = ~dilate(~m, 8)
        for x, y in specks:
            if inner[y, x]:
                a[y:y + 3, x:x + 4] = DUST[2]
        a[m & dilate(~way.all[p.at], 6)] = DUST[2]
        for f in late:
            f(a, m)

    way.add(p, m, paint, (128, 128, 150))


def moon(s, way, late):
    """Six stars around a crater, and somebody is at home."""
    cx, cy, rx, ry = zone_sky.MOON
    p = s.on(78, 19, 116, 36)
    if late:
        moon_things(s, p)
        return
    moon_ball(p, cx + 0.5, cy + 0.6, 13.7)
    plain = ((p.x - 0.5 - cx) / (rx + 0.28)) ** 2 + ((p.y - 0.5 - cy) / (ry + 0.28)) ** 2 <= 1
    k = plain.copy()
    for n, c in s.z.notes["roads"]:
        if n == "moonway":
            k |= road_mask(p, c)
    k = (blur(k, 14) > 0.5) & (p.y >= 21) & (p.x < 111)
    way.plain[p.at] |= np.hypot(p.x - cx - 0.5, p.y - cy - 0.6) < 13.6

    def craters(a, m):
        for x, y, r in ((89.6, 25.3, 0.5), (103.2, 28.2, 0.55), (98.6, 31.9, 0.42), (93.9, 25.1, 0.36), (87.6, 30.6, 0.42), (105.2, 26.3, 0.36), (94.0, 30.4, 0.3)):
            a[m & p.oval(x, y, r, r * 0.8)] = (174, 174, 188)
            a[m & p.oval(x, y, r - 0.08, r * 0.8 - 0.08)] = (184, 184, 197)

    def steps(a, m):
        # somebody got off here, walked up to the hole, looked in, and ran
        im = Image.fromarray(np.zeros(m.shape, np.uint8))
        d = ImageDraw.Draw(im)
        for pts, step in (((90.4, 28.6), (92.0, 28.9), (93.6, 28.6), (94.4, 28.4)), 30), (((94.5, 27.9), (93.4, 27.2), (92.0, 27.4), (90.6, 27.7)), 58):
            c = np.array(spline([(x, y, 0) for x, y in pts], 0.02))[:, :2] * C - (p.x0, p.y0)
            at = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
            for i, q in enumerate(np.arange(6, at[-1], step)):
                x, y = np.interp(q, at, c[:, 0]), np.interp(q, at, c[:, 1])
                u, v = np.interp(q + 3, at, c[:, 0]) - x, np.interp(q + 3, at, c[:, 1]) - y
                n = math.hypot(u, v) or 1
                u, v, side = u / n, v / n, 8 if i % 2 else -8
                for a0, a1, r in ((1, 9, 4.8), (-9, -7, 3.8)):                  # the sole and the heel
                    for j in range(5):
                        f = a0 + (a1 - a0) * j / 4
                        px, py = x + u * f - v * side, y + v * f + u * side
                        d.ellipse([px - r, py - r, px + r, py + r], fill=255)
        a[(np.asarray(im) > 0) & m] = (166, 166, 184)

    def wish(a, m):
        # what the six stars want to become, drawn in the dust
        im = Image.fromarray(np.zeros(m.shape, np.uint8))
        d = ImageDraw.Draw(im)
        ring = [p.px(x + 0.5, y + 0.5) for x, y in zone_sky.RING]
        for tri in (0, 1):
            for e in range(3):
                (ax, ay), (bx, by) = ring[tri + 2 * e], ring[(tri + 2 * e + 2) % 6]
                n = 26
                for i in range(1, n):
                    x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
                    if i % 2:
                        d.line([(x, y), (x + (bx - ax) / n, y + (by - ay) / n)], fill=255, width=5)
        a[(np.asarray(im) > 0) & m] = (150, 154, 186)
        for x, y in zone_sky.RING:
            for r, c in ((0.78, (230, 230, 234)), (0.69, (120, 122, 150)), (0.63, (54, 56, 96))):
                a[m & p.oval(x + 0.5, y + 0.5, r)] = c

    dusty(way, p, k, (craters, steps, wish))


def moon_things(s, p):
    # the crater in the middle
    q = Fig(196, 122)
    q.oval(6, 8, 189, 114, (194, 194, 206)).oval(17, 18, 178, 106, (120, 120, 142)).oval(27, 28, 168, 102, (52, 50, 76))
    p.put(q, 96.5, 28.6)
    for (x0, y0, x1, y1), im in zone_sky.ROCKS:
        cx, cy = (x0 + x1 + 1) / 2, (y0 + y1 + 1) / 2
        w, h = (x1 - x0 + 1) * C + 6, (y1 - y0 + 1) * C + 2
        if im == "rock":
            p.drop(p.oval(cx, cy, (x1 - x0 + 1) / 2, (y1 - y0 + 1) / 2), 6, 9, 0.2)
            p.put(rock(np.random.default_rng(x0 + y0), w + 12, h + 16, (150, 146, 170)), cx, cy - 0.05)
        elif im == "lander":
            p.drop(p.oval(cx, cy + 0.6, 1.0, 0.4), 4, 6, 0.2)
            p.put(lander(), cx, cy - 0.02)
    p.put(flag(), 91.0, 21.95)
    p.put(mouse(), 104.5, 34.3)
    p.drop(p.oval(102.3, 22.95, 1.15, 0.22), 3, 4, 0.3)
    p.put(parked(), 102.3, 22.15)
    p.put(sign("NO|PARKING", 15, (252, 252, 252), (206, 44, 44), post=16, pad=7), 99.55, 22.08)
    # one of the men who were here was called like David's trade; he played golf
    p.put(sign("SHEPARD|WAS HERE", 15, (214, 216, 230), INK, post=16, pad=8), 84.9, 33.6)
    q = Fig(40, 64)
    q.line([(30, 4), (14, 54)], BLACK, 5).line([(30, 4), (14, 54)], (214, 220, 236), 3).poly([(16, 50), (4, 54), (6, 60), (18, 58)], (120, 126, 150))
    q.disc(28, 57, 4.5, (255, 255, 255))
    p.put(q, 87.2, 33.9)


# ------------------------------------------------------------ the space station

HULL = ((118, 128, 164), (131, 141, 177), (90, 99, 135), (72, 80, 114))


def plates(p, m, seed=1, tones=HULL, size=2.4, line=2):
    """A hull of riveted plates."""
    p.ring(m, 6, EDGE)
    p.ring(m, 3)
    p.fill(m, tones[0])
    x, y = p.x, p.y
    i, j = np.floor(x / size + (np.floor(y / 1.6) % 2) * 0.5).astype(int), np.floor(y / 1.6).astype(int)
    p.fill(m & ((i * 5 + j * 3 + seed) % 4 == 0), tones[1])
    u, v = ((x / size + (np.floor(y / 1.6) % 2) * 0.5) % 1) * size * C, ((y / 1.6) % 1) * 1.6 * C
    p.fill(m & ((u < line) | (v < line)), tones[2])
    p.fill(m & (np.abs(u - 9) < 2) & ((np.abs(v - 10) < 2) | (np.abs(v - 1.6 * C + 9) < 2)), tones[3])
    p.fill(m & ~shift(m, 0, 7), (172, 182, 212))
    p.fill(m & ~shift(m, 0, -9), tones[3])


def porthole(p, x, y, r, inside=(46, 52, 96)):
    for q, c in ((r + 0.24, (0, 0, 0)), (r + 0.21, (222, 228, 240)), (r + 0.06, (0, 0, 0)), (r + 0.03, inside)):
        p.fill(p.oval(x, y, q), c)


def face(look):
    """One of the crew at a porthole: a sheep. It watches Jonathan go by, or sleeps ([look] 0)."""
    q = Fig(44, 44)
    for x, y, r in ((13, 17, 7), (31, 17, 7), (22, 12, 8)):
        q.disc(x, y, r, WHITE)
    for x, y, r in ((13, 17, 6), (31, 17, 6), (22, 12, 7)):
        q.disc(x, y, r, WHITE, None)
    q.oval(13, 13, 31, 38, (112, 98, 106)).oval(15, 9, 29, 20, WHITE, None)
    for d in (-1, 1):
        if look:
            q.disc(22 + 4.6 * d, 23, 3.6, WHITE).disc(22 + 4.6 * d + look, 23, 1.7, BLACK, None)
        else:
            q.arc(22 + 5 * d - 3, 20, 22 + 5 * d + 3, 26, 20, 160, BLACK, 2)
    return q.arc(19, 28, 25, 34, 20, 160, WHITE, 2)


def display(text, h=22, w=None, color=(122, 240, 150)):
    """Green on black: digits that are alight."""
    q = Pic(int(w or wide(text, h) + 34), h + 26)
    q.d.rounded_rectangle([0, 0, q.w - 1, q.h - 1], 7, fill=(120, 128, 156), outline=BLACK)
    q.d.rounded_rectangle([5, 5, q.w - 6, q.h - 6], 5, fill=(18, 34, 34), outline=BLACK)
    return letters(q, text, q.w / 2, q.h / 2, h, color, max(3, h // 7))


def rungs(p, x, y0, y1, half=0.42):
    """A ladder on the outside, seen from the front."""
    q = Big(1.4, y1 - y0 + 0.2)
    h = y1 - y0
    q.box(0.7 - half, 0.1, 0.7 + half, h + 0.1, (62, 66, 104), None)
    n = int(h / 0.5)
    for i in range(n):
        y = 0.1 + (i + 0.5) * h / n
        q.rope([(0.7 - half, y), (0.7 + half, y)], (222, 228, 240), 7)
    for d in (-1, 1):
        q.rope([(0.7 + d * half, 0.1), (0.7 + d * half, h + 0.1)], (190, 198, 218), 7)
    p.lay(q, x - 0.7, y0 - 0.1)


def vending():
    """Give us this day."""
    p = Fig(120, 150)
    p.rbox(4, 4, 116, 146, 8, (206, 70, 66)).box(14, 34, 84, 116, (44, 56, 96))
    p.write("MANNA", 60, 20, 16, (255, 244, 214), 4)
    for j in range(3):
        p.line([(16, 60 + 26 * j), (82, 60 + 26 * j)], (150, 160, 190), 3)
        for i in range(3):
            p.oval(18 + 22 * i, 44 + 26 * j, 36 + 22 * i, 59 + 26 * j, (250, 240, 214))
    p.box(92, 42, 108, 62, (30, 40, 40))
    for i in range(4):
        p.disc(96 + 8 * (i % 2), 74 + 9 * (i // 2), 3, (250, 226, 140))
    p.box(18, 122, 80, 138, (40, 34, 50))
    return p


def wheel(s, way, late):
    """Isaiah 40:31, in the running wheel of a space station."""
    p = s.room("wheel", 3)
    if late:
        q = display("", 22, 600)                                                      # (the kilometres are alive: there will be one less)
        p.put(letters(q, "JERUSALEM", 300 - 186.6 + 84, q.h / 2, 22, (122, 240, 150), 4), 15.5, 4.14)
        p.put(vending(), 24.6, 11.0)
        p.put(face(-1.6), 6.1, 10.93)
        p.put(face(0), 8.0, 10.93)
        return
    # its hull and its two docks
    hull = p.box(5.1, 3.02, 31.6, 9.3, 0.7) | p.box(5.1, 3.02, 23.2, 12.6, 0.7) | p.box(15.9, 12, 21.1, 14.2, 0.2) | p.box(22, 8, 31.1, 14.2, 0.4)
    plates(p, hull, 2)
    way.plain[p.at] |= dilate(hull, 9)
    # what Jonathan walks on: rungs up its side, and a gangway along its roof
    rungs(p, 4.5, 2.0, 13.0)
    g = p.box(4.0, 1.9, 29.05, 3.05)
    p.ring(g, 3)
    p.fill(g, (150, 158, 184))
    p.fill(p.box(4.0, 2.05, 29.0, 2.92), (222, 228, 240))
    p.fill(p.box(4.0, 2.05, 29.0, 2.92) & ((p.x % 0.5) < 0.05), (170, 178, 202))
    porthole(p, 6.95, 7.7, 1.42, (60, 56, 104))
    for x in (6.1, 8.0):
        porthole(p, x, 10.9, 0.42, (250, 226, 140))
    k = floor(p, 4, 2, lambda x, y: x > 4 and y > 2)

    def lanes(a, m):
        # where one runs, and runs, and runs
        x, y = p.x, p.y
        for h, along, across, lo, hi in ((True, x, y, 9, 22), (False, y, x, 5, 12)):
            mid = 8.5 if h else 15.5
            band_ = m & (np.abs(across - mid) < 0.40) & (along > lo) & (along < hi)
            a[band_] = (250, 226, 150) if h else (170, 214, 250)
            a[m & (np.abs(np.abs(across - mid) - 0.42) < 0.03) & (along > lo) & (along < hi)] = (90, 98, 130)
            v = (along + np.abs(across - mid) * (1 if h else -1)) % 1.0 if h else (along - np.abs(across - mid)) % 1.0
            a[band_ & (v > 0.35) & (v < 0.62)] = (232, 160, 50) if h else (74, 140, 226)

    deck(way, p, k, late=(lanes,))


def gangway(s, way, late):
    """From the moon over to the station."""
    p = s.on(108, 26, 133, 34)
    if late:
        # Exodus 3:5, for astronauts
        p.put(sign("PUT OFF|THY SHOES", 15, (250, 236, 150), INK, post=24, pad=8), 124.6, 33.55)
        for x in (127.4, 128.3, 129.5, 130.4):
            q = Fig(40, 46)
            q.poly([(8, 4), (28, 4), (28, 24), (36, 30), (36, 38), (8, 38)], (236, 240, 248)).box(6, 37, 37, 43, (110, 116, 140)).line([(8, 14), (28, 14)], (90, 130, 220), 4)
            p.put(q, x, 33.6 + 0.05 * ((x * 10) % 3))
        return
    for n, c in s.z.notes["roads"]:
        if n == "moonway" and c[0][0] > 100:
            deck(way, p, road_mask(p, c) & (p.x >= 111))


# -------------------------------------------------- Jacob's ladder, and its door

def golden_ladder(h, w=1.0):
    """Set up on the earth, and its top reached to heaven."""
    p = Big(w + 0.8, h)
    wood, dk = (255, 226, 130), (206, 156, 60)
    n = int(h / 0.52)
    for i in range(n):
        y = (i + 0.5) * h / n
        p.rope([(0.4, y), (0.4 + w, y)], (255, 240, 180), 9).line([(0.45, y + 0.07), (0.35 + w, y + 0.07)], dk, 2)
    for x in (0.34, 0.46 + w):
        p.rope([(x, 0.1), (x, h - 0.1)], wood, 11).line([(x + 0.07, 0.2), (x + 0.07, h - 0.2)], dk, 3)
    return p


def jacob(k=1.0):
    """Asleep on a stone, and what a dream."""
    p = Fig(210, 120, k)
    p.oval(38, 48, 72, 70, (170, 166, 180)).arc(42, 51, 66, 66, 190, 280, (206, 204, 214), 2)
    p.poly([(72, 50), (88, 42), (128, 44), (160, 56), (162, 68), (80, 70)], (206, 84, 70))
    for x in (94, 110, 126, 142):
        p.line([(x, 44 if x < 128 else 50), (x - 2, 69)], (246, 206, 110), 3)
    p.disc(64, 50, 12, SKIN).pie(52, 37, 76, 61, 150, 330, (110, 70, 44)).arc(57, 47, 65, 54, 20, 160, BLACK, 2)
    p.oval(158, 58, 172, 70, SKIN)
    return p


def suitcase(k, c):
    p = Fig(44, 40, k)
    p.arc(14, 2, 30, 18, 180, 360, BLACK, 5).arc(15, 3, 29, 17, 180, 360, (120, 84, 56), 3)
    return p.rbox(2, 9, 42, 38, 4, c).line([(12, 10), (12, 37)], shade(c, 0.7), 3).line([(32, 10), (32, 37)], shade(c, 0.7), 3)


def bored_sheep(k=1.0):
    """It has been standing here for some time."""
    p = Fig(84, 110, k)
    for d in (-1, 1):
        p.box(42 + 11 * d - 4, 84, 42 + 11 * d + 4, 104, (70, 62, 66))
    q = Fig(84, 110, k)
    for x, y, r in ((42, 68, 22), (24, 62, 12), (60, 62, 12), (26, 80, 12), (58, 80, 12)):
        q.disc(x, y, r, WHITE, None)
    p.im.alpha_composite(q.outline().im)
    p.d = ImageDraw.Draw(p.im)
    p.oval(17, 30, 30, 39, (98, 86, 92)).oval(54, 30, 67, 39, (98, 86, 92)).oval(29, 20, 55, 54, (124, 108, 114)).oval(30, 14, 54, 30, WHITE)
    for d in (-1, 1):                                # lids half down
        p.disc(42 + 6 * d, 36, 5, WHITE).disc(42 + 6 * d - 1, 38, 2, BLACK).pie(42 + 6 * d - 5, 31, 42 + 6 * d + 5, 41, 180, 360, (98, 86, 92))
    return p.line([(37, 48), (47, 48)], (240, 220, 220), 2)


def queue():
    """At heaven's gate one has to wait. They have brought their things; and one was in the canteen before. (In cells; the cord hangs before them.)"""
    p = Big(5.6, 2.9)
    p.put(green(False, 0.72), 0.95, 1.18).put(suitcase(0.72, (196, 92, 72)), 1.72, 1.72)
    p.put(bored_sheep(0.80), 2.85, 1.12).put(suitcase(0.80, (88, 130, 196)), 3.78, 1.68)
    # the cord
    for x in (0.4, 2.3, 4.2):
        p.rope([(x, 0.78), (x, 2.3)], GOLD, 6).oval(x - 0.3, 2.2, x + 0.3, 2.5, (196, 140, 36)).disc(x, 0.68, 0.14, (255, 240, 170))
    for x in (0.4, 2.3):
        for w, c in ((7, BLACK), (5, (178, 40, 54))):
            p.d.arc([x * C, 0.52 * C, (x + 1.9) * C, 1.45 * C], 0, 180, fill=c, width=w)
    return p


def lost_halos():
    p = Fig(150, 132)
    p.box(10, 50, 140, 126, (206, 150, 84)).box(4, 42, 146, 58, (226, 176, 108))
    p.write("LOST", 75, 78, 18, (90, 52, 28), 4).write("HALOS", 75, 106, 18, (90, 52, 28), 4)
    for x, y, d in ((40, 38, 0), (72, 28, 0), (108, 36, 0), (92, 16, 0)):
        p.loop(x - 22, y - 9, x + 22, y + 9, BLACK, 8).loop(x - 21, y - 8, x + 21, y + 8, GOLD, 5)
    p.box(4, 46, 146, 58, (226, 176, 108))
    return p


def jacobs_ladder(s, way, late):
    """Genesis 28:12: and behold the angels of God ascending and descending on it."""
    p = s.room("ladder", 3)
    if late:
        p.put(jacob(0.98), 6.35, 13.52)
        p.put(sign("KEEP|RIGHT", 15, (250, 236, 150), INK, post=20, pad=7), 0.92, 5.2)
        p.put(lost_halos(), 29.5, 8.7)
        p.put(prince(0.70), 30.9, 3.55)
        p.lay(queue(), 24.0, 3.05)
        return
    # a pale light from above, where the door is
    for r, c in ((9.0, (30, 27, 74)), (6.6, (44, 38, 98)), (4.4, (72, 58, 128)), (2.7, (122, 96, 150))):
        d = np.hypot(p.x - 19.5, (p.y + 0.6) * 0.9)
        p.a[(d < r) & (p.y > -3)] = c
    # "a ladder set up on the earth": a bit of meadow, with Jacob on it ...
    top = p.oval(4.95, 13.68, 3.85, 0.40)
    low = p.poly([(1.1, 13.68), (8.8, 13.68), (8.0, 13.98), (7.1, 14.06), (6.3, 14.34), (5.3, 14.14), (4.4, 14.36), (3.4, 14.08), (2.5, 14.2), (1.7, 13.96)]) & ~top
    p.ring(top | low, 6, EDGE)
    p.ring(top | low, 3)
    p.fill(low, CLIFF[0])
    p.fill(low & (((p.x * 1.6 + p.y * 2.3) % 1) < 0.3), CLIFF[1])
    p.fill(top, (112, 170, 104))
    p.fill(top & ~shift(top, 0, -6), (84, 138, 84))
    tufts(p, top, 260, 7, (150, 200, 120))
    p.lay(golden_ladder(12.35), 1.55, 1.3)
    # ... "and the top of it reached to heaven": there Jonathan can't get any further, and below the ground is the end
    m = blur(p.box(1.4, 0.95, 3.5, 1.66, 0.3), 4) > 0.5
    k = puffy(m, 17, 7, 31)
    p.ring(k, 6, EDGE)
    p.ring(k, 3)
    p.fill(k, (150, 160, 208))
    p.fill(k & ~shift(k, -4, -7), (122, 132, 186))
    for y in (2, 6, 10):                                                            # three rungs where one can stand
        m = blur(p.box(2.72, y - 0.1, 4.12, y + 3.1, 0.3), 5) > 0.5
        k = puffy(m, 20, 7, y)
        p.ring(k, 6, EDGE)
        p.ring(k, 3)
        p.fill(k, GLOW[3])
        p.fill(k & ~shift(k, -4, -8), GLOW[1])
        q = blur(p.box(2.86, y + 0.04, 3.98, y + 2.96, 0.2), 4) > 0.5
        p.fill(q, GLOW[0])
        p.fill(q & ~shift(q, 3, 5), GLOW[1])
    cloud(way, p, floor(p, 11, 2, lambda x, y: x > 4), GLOW, 21, 30, 12, 14)


# ----------------------------------------------------------------- the airlock

def crew(i, arms=True):
    """One of the crew, at table: they are sheep, and hungry. (In the canteen their arms are alive.)"""
    p = Fig(84, 96)
    wool = [(248, 246, 240), (236, 220, 190), (110, 104, 120)][i % 3]
    for x, y, r in ((42, 66, 22), (24, 60, 12), (60, 60, 12), (26, 76, 12), (58, 76, 12)):
        p.disc(x, y, r, wool, None)
    p.outline()
    p.oval(18, 26, 30, 35, (98, 86, 92)).oval(54, 26, 66, 35, (98, 86, 92)).oval(30, 18, 54, 50, (124, 108, 114)).oval(31, 13, 53, 28, wool)
    for d in (-1, 1):
        p.disc(42 + 6 * d, 32, 4.5, WHITE).disc(42 + 6 * d + 1.5, 31, 1.8, BLACK)
    p.oval(37, 39, 47, 46, (150, 50, 60))
    p.poly([(30, 50), (54, 50), (50, 72), (34, 72)], (252, 252, 255)).line([(34, 58), (50, 58)], (224, 90, 84), 3)
    for d, c in ((-1, 0), (1, 1)) if arms else ():                                  # a knife and a fork
        x = 42 + 28 * d
        p.rope([(x, 76), (x, 40)], (206, 214, 230), 4)
        if c:
            for e in (-4, 0, 4):
                p.line([(x + e, 40), (x + e, 30)], (206, 214, 230), 2)
        else:
            p.oval(x - 4, 24, x + 4, 44, (206, 214, 230))
        p.disc(x, 66, 6, (124, 108, 114))
    return p


def canteen():
    """They wait for the dinner gong."""
    p = Big(12.4, 3.0)
    p.rbox(0.1, 0.1, 12.3, 2.9, 0.4, (222, 228, 240)).rbox(0.28, 0.28, 12.12, 2.72, 0.3, (72, 82, 130))
    for x in range(1, 12):
        p.line([(x + 0.1, 0.33), (x + 0.1, 2.67)], (82, 93, 144), 2)
    for i, x in enumerate((3.55, 5.3, 7.05, 8.8)):
        p.put(crew(i, False), x + 0.1, 1.22)
    p.put(sign("CANTEEN", 15, (250, 236, 150), INK, pad=6), 1.72, 0.92)
    p.box(0.5, 2.0, 11.9, 2.32, (240, 236, 248)).box(0.7, 2.32, 11.7, 2.66, (206, 200, 224))
    for x in (1.8, 3.65, 5.4, 7.15, 8.9):
        p.oval(x - 0.5, 1.9, x + 0.5, 2.2, (252, 252, 255)).oval(x - 0.32, 1.95, x + 0.32, 2.12, (214, 220, 236), None)
    # the menu: manna, manna, and now and then a quail
    p.rbox(10.1, 0.42, 11.85, 2.0, 0.08, (52, 66, 74)).write("MANNA", 10.97, 0.70, 14, (240, 244, 240), 3).write("MANNA", 10.97, 1.17, 14, (240, 244, 240), 3).write("QUAIL", 10.97, 1.66, 14, (255, 226, 130), 3)
    return p


def airlock(s, way, late):
    """Joshua 10:14, on a space station: never both doors at once."""
    p = s.room("airlock", 3)
    if late:
        for u, name, open_ in ((22.5, "OUTER", True), (30.5, "INNER", False)):
            for y, d in ((5.0, 1), (9.0, -1)):
                q = Big(2.2, 1.7)
                if open_:                            # the leaf of the open door, drawn back into the wall: it will come out again
                    y1 = 1.28 if d > 0 else 0.42
                    q.rbox(0.82, min(0.85, y1), 1.38, max(0.85, y1), 0.06, (240, 128, 32)).box(0.82, y1 - 0.09, 1.38, y1 + 0.05, (40, 44, 60))
                for k in (-1, 1):                    # its frame
                    q.rbox(1.1 + 0.62 * k - 0.21, 0.36 if d > 0 else 0.36, 1.1 + 0.62 * k + 0.21, 1.34, 0.06, (88, 98, 136))
                    for v in (0.54, 1.16):
                        q.disc(1.1 + 0.62 * k, v, 0.06, (206, 212, 230))
                p.put(q, u, y + (0.35 if d > 0 else 0.65))
            p.put(sign(name, 14, (250, 250, 244), INK, pad=5), u - 2.05, 5.5)
        p.put(display("SHOOTING GALLERY", 17, 330, (255, 190, 90)), 15.2, 5.5)
        p.lay(canteen(), 1.3, 10.25)
        p.put(sign("PLEASE CLOSE THE|OUTER DOOR FIRST", 15, (250, 250, 244), INK, pad=8), 20.85, 11.1)
        p.put(sign("NO RUNNING", 15, (250, 226, 90), INK, pad=7), 20.85, 12.4)                 # (he can't do otherwise)
        p.put(sign("PUSH", 15, (122, 214, 140), INK, pad=6), 24.1, 10.75)
        p.put(sign("PULL", 15, (250, 160, 130), INK, pad=6), 24.1, 11.6)
        p.put(sign("DINNER", 15, (250, 236, 150), INK, pad=6), 1.95, 5.0)
        return
    hull = p.box(0.3, 1.72, 30.9, 13.3, 0.6) | p.box(13.8, 12, 19.2, 14.3, 0.2) | p.box(29.5, 1.72, 32.0, 6.0, 0.5) | p.box(28, 5.2, 33, 9.8, 0.2)
    plates(p, hull, 3)
    way.plain[p.at] |= dilate(hull, 9)
    # what hangs around the gong: a target
    for r, c in ((1.42, (0, 0, 0)), (1.38, (250, 250, 252)), (1.08, (224, 70, 60)), (0.78, (250, 250, 252))):
        p.fill(p.oval(3.5, 3.5, r) & (p.x < 4.05), c)
    # Saul's stand: light, that he is seen
    for r, c in ((1.34, (0, 0, 0)), (1.30, (120, 128, 156)), (1.12, (0, 0, 0)), (1.09, (178, 34, 46)), (0.94, GOLD), (0.86, (255, 250, 232))):
        p.fill(p.oval(30.55, 3.5, r, r * 1.1) & (p.x > 29.95), c)
    for i in range(-2, 3):
        a = i * 0.62
        x, y = 30.55 + 1.2 * math.cos(a), 3.5 + 1.32 * math.sin(a)
        p.fill(p.oval(x, y, 0.115), (0, 0, 0))
        p.fill(p.oval(x, y, 0.085), (255, 236, 130))

    def gallery(a, m):
        x, y = p.x, p.y
        g = m & (y > 2) & (y < 5) & (x > 4) & (x < 30)
        for yy in (3.0, 4.0):
            a[g & (np.abs(y - yy) < 0.035) & ((x % 0.8) < 0.45)] = (150, 160, 190)          # (not in the gong's own colour: that is the line's)
        a[g & (np.abs(y - 3.5) < 0.05) & ((x % 1.2) < 0.7)] = (128, 140, 178)
        # the thresholds of the two doors, with the rails that they run in
        for u in (22.5, 30.5):
            t = m & (np.abs(x - u) < 0.78) & (y > 6) & (y < 9)
            a[t] = (188, 196, 216)
            a[t & (np.abs(np.abs(x - u) - 0.74) < 0.045)] = (90, 98, 130)
            a[t & (np.abs(np.abs(x - u) - 0.56) < 0.05) & ((y * 2) % 1 < 0.18)] = (120, 128, 156)
        sill = m & (y > 14.76)
        a[sill] = (150, 158, 184)
        a[sill & (np.abs(y - 14.79) < 0.035)] = (90, 98, 130)
        a[sill & ((x * 4) % 1 < 0.2) & (y > 14.84)] = (120, 128, 156)
        lock = m & (x > 23.3) & (x < 29.7) & (y > 6)
        a[lock] = a[lock] * 0.55 + np.array((250, 226, 150), np.float32) * 0.45
        im = Pic(p.w, p.h)
        letters(im, "AIRLOCK", *p.px(26.5, 7.5), 32, (255, 255, 255), 8)
        a[lock & (np.asarray(im.im)[..., 3] > 0)] = (146, 126, 78)

    deck(way, p, floor(p, 4, 2), late=(gallery,))


# ----------------------------------------------- the forecourt, and the throne

MARBLE = ((242, 236, 250), (230, 220, 245), (206, 192, 230))


def marble(way, p, m, late=(), front=(150, 116, 170), kerb=GOLD, tones=MARBLE):
    """Large squares of marble in a golden frame."""
    x, y = np.broadcast_to(p.x, (p.h, p.w)), np.broadcast_to(p.y, (p.h, p.w))
    n = noise((p.h, p.w), 46, 31, 3)

    def paint(a, m):
        i, j = np.floor(x).astype(int), np.floor(y).astype(int)
        a[m] = tones[0]
        a[m & ((i + j) % 2 == 0)] = tones[1]
        a[m & (np.abs(n - 0.5) < 0.006)] = shade(tones[1], 0.95)
        a[m & (((x % 1) < 1.2 / C) | ((y % 1) < 1.2 / C))] = tones[2]
        for f in late:
            f(a, m)
        rim = m & dilate(~way.all[p.at], 11)
        a[rim] = kerb
        a[rim & ~dilate(~way.all[p.at], 8)] = shade(kerb, 0.62)
        a[rim & (((x + y) * 2) % 1 < 0.06)] = shade(kerb, 0.82)

    way.add(p, m, paint, front)


def gold_lion(k=1.0, left=False):
    """One of the twelve on the six steps (1 Kings 10:20)."""
    p = Fig(74, 84, k)
    g, m = (248, 204, 84), (206, 132, 44)
    p.box(8, 66, 65, 81, (214, 204, 222)).box(8, 66, 65, 71, (240, 234, 246))
    p.poly([(16, 67), (18, 40), (34, 30), (54, 40), (58, 67)], g)
    p.line([(58, 62), (67, 54), (66, 44)], BLACK, 5).line([(58, 62), (67, 54), (66, 45)], g, 3).disc(66, 43, 4, m)
    for i in range(12):
        a = i * math.pi / 6
        p.disc(36 + 15 * math.cos(a), 27 + 14 * math.sin(a), 6, m)
    p.disc(36, 27, 15, m, None).disc(36, 28, 12, g)
    p.disc(26, 16, 4, g).disc(46, 16, 4, g)
    p.oval(29, 28, 43, 40, (255, 232, 160)).poly([(33, 29), (39, 29), (36, 33)], (90, 40, 40), None)
    for d in (-1, 1):
        p.disc(36 + 5 * d, 25, 1.7, BLACK)
    p.arc(31, 30, 37, 38, 30, 150, BLACK, 1).arc(36, 30, 42, 38, 30, 150, BLACK, 1)
    for x in (24, 46):
        p.oval(x - 7, 58, x + 7, 69, (255, 220, 120))
    if left:
        p.im = p.im.transpose(Image.FLIP_LEFT_RIGHT)
    return p


def throne(k=1.0):
    """For a shepherd."""
    p = Fig(176, 122, k)
    red, dk = (178, 40, 54), (134, 26, 42)
    p.box(18, 92, 157, 119, shade(GOLD, 0.8)).box(24, 88, 151, 112, GOLD)
    p.poly([(44, 96), (44, 34), (58, 18), (66, 30), (88, 6), (110, 30), (118, 18), (132, 34), (132, 96)], GOLD)
    p.poly([(56, 88), (56, 42), (88, 26), (120, 42), (120, 88)], red)
    for x, y in ((72, 52), (88, 42), (104, 52), (72, 72), (88, 62), (104, 72)):
        p.disc(x, y, 3, GOLD, dk)
    p.poly([(52, 82), (124, 82), (132, 106), (44, 106)], (206, 60, 72))
    p.line([(48, 101), (128, 101)], GOLD, 2)
    for x in (34, 142):
        p.box(x - 10, 62, x + 10, 104, GOLD).disc(x, 62, 11, shade(GOLD, 1.15)).disc(x, 62, 5, shade(GOLD, 0.8))
    p.disc(88, 14, 6, (224, 60, 49)).disc(58, 22, 4, (60, 110, 230)).disc(118, 22, 4, (60, 110, 230))
    return p


def gatehouse(low=False):
    """What the last gate of all hangs in: gold, with the king's star, and below it his colours. (3.6 x 2 cells; the gate's post is in the middle of its
    third half cell row, which stays calm.)"""
    p = Big(3.8, 2.1)
    g, dk, lt = GOLDS
    red, blue = (186, 38, 46), (52, 74, 176)
    if low:
        for x in (0.62, 3.18):                       # banners
            p.poly([(x - 0.36, 0.7), (x + 0.36, 0.7), (x + 0.36, 1.78), (x, 1.58), (x - 0.36, 1.78)], red).line([(x - 0.29, 0.72), (x - 0.29, 1.68)], GOLD, 2).line([(x + 0.29, 0.72), (x + 0.29, 1.68)], GOLD, 2)
            p.poly([(x - 0.18, 1.3), (x - 0.22, 1.02), (x - 0.1, 1.14), (x, 0.96), (x + 0.1, 1.14), (x + 0.22, 1.02), (x + 0.18, 1.3)], GOLD)
        p.rbox(0.18, 0.02, 3.62, 0.74, 0.1, g).box(0.2, 0.52, 3.6, 0.72, dk, None).line([(0.26, 0.1), (3.54, 0.1)], lt, 3)
        for x in (0.62, 3.18):
            p.poly([(x, 0.1), (x + 0.17, 0.27), (x, 0.44), (x - 0.17, 0.27)], blue)
        return p
    # two turrets with round caps, and a gable with a star between them
    for x in (0.62, 3.18):
        p.rbox(x - 0.4, 0.72, x + 0.4, 2.02, 0.05, g).box(x + 0.16, 0.74, x + 0.38, 2.0, dk, None)
        p.pie(x - 0.46, 0.28, x + 0.46, 1.22, 180, 360, blue).line([(x - 0.44, 0.76), (x + 0.44, 0.76)], lt, 4).disc(x, 0.24, 0.1, lt)
        p.arc(x - 0.34, 0.38, x + 0.2, 1.1, 190, 260, (120, 142, 230), 3)
        p.pie(x - 0.15, 1.08, x + 0.15, 1.5, 180, 360, (60, 40, 70)).box(x - 0.15, 1.28, x + 0.15, 1.62, (60, 40, 70), None)
    p.poly([(1.0, 2.02), (1.0, 1.02), (1.9, 0.34), (2.8, 1.02), (2.8, 2.02)], g).poly([(1.0, 1.02), (1.9, 0.34), (2.8, 1.02), (2.8, 1.16), (1.9, 0.5), (1.0, 1.16)], lt)
    for t in (0, math.pi):                           # the star
        p.poly([(1.9 + 0.27 * math.sin(t + i * 2 * math.pi / 3), 0.86 - 0.27 * math.cos(t + i * 2 * math.pi / 3)) for i in range(3)], None, blue)
    q = [(1.9 + 0.26 * math.sin(i * math.pi / 3), 0.86 - 0.26 * math.cos(i * math.pi / 3)) for i in range(6)]
    for i in range(6):
        p.line([q[i], q[(i + 2) % 6]], blue, 4)
    return p


def well(top=False):
    """The pit: whoever wants to get up must go down."""
    p = Big(2.6, 2.6)
    c, dk, lt = (190, 180, 214), (150, 138, 184), (226, 220, 242)
    if top:                                          # where it ends, a ring of gold and cloud
        for i in range(12):
            a = i * math.pi / 6
            p.disc(1.3 + 0.92 * math.cos(a), 1.3 + 0.92 * math.sin(a), 0.3, GLOW[3], None)
        p.outline()
        return p.disc(1.3, 1.3, 0.84, GOLD).disc(1.3, 1.3, 0.72, (40, 36, 92))
    p.disc(1.3, 1.4, 1.1, dk).disc(1.3, 1.3, 1.1, c)
    for i in range(12):
        a = i * math.pi / 6 + 0.1
        p.line([(1.3 + 0.78 * math.cos(a), 1.3 + 0.78 * math.sin(a)), (1.3 + 1.08 * math.cos(a), 1.3 + 1.08 * math.sin(a))], dk, 2)
    p.arc(0.24, 0.24, 2.36, 2.36, 190, 270, lt, 3)
    return p.disc(1.3, 1.3, 0.78, (26, 24, 70))


# ---- who has come

def goliath():
    """No hard feelings: he has a plaster on his forehead."""
    p = person((156, 116, 70), "hair", (60, 44, 40), beard=(70, 50, 44), left=(-12, -22), right=(8, 16), belt=(92, 60, 40), k=1.5)
    q = Fig(92, 104, 1.5)
    q.im = p.im
    q.d = ImageDraw.Draw(q.im)
    q.poly([(37, 20), (40, 17), (53, 28), (50, 31)], (252, 248, 240)).poly([(50, 17), (53, 20), (40, 31), (37, 28)], (252, 248, 240))
    return q


def samson():
    p = Fig(92, 110)
    for d in (-1, 1):
        for i in range(4):
            p.rope([(46 + (6 + 3 * i) * d, 22), (46 + (12 + 4 * i) * d, 46), (46 + (10 + 5 * i) * d, 72 - 4 * i)], (112, 66, 38), 6)
    return p.put(person((224, 160, 80), "hair", (112, 66, 38), beard=(112, 66, 38), left=(-14, -20), right=(14, -20), belt=(120, 60, 40)), 46, 55)


def samuel():
    p = person((236, 232, 220), "cloth", (120, 130, 190), beard=(246, 246, 250), left=(-8, 16), right=(12, -18), trim=(120, 130, 190))
    p.poly([(66, 26), (82, 12), (90, 14), (84, 26), (72, 36)], (214, 170, 100)).oval(80, 8, 92, 18, (250, 214, 90))
    return p


def ruth():
    """David's great-grandmother, straight from the field, with what she has gleaned (Ruth 2:17)."""
    p = Fig(116, 110)
    p.put(person((206, 92, 120), "cloth", (112, 160, 206), left=(-8, 16), right=(15, 4), belt=(250, 222, 150)), 46, 56)
    p.pie(33, 24, 59, 50, 200, 340, (110, 66, 42), None)                          # (her hair under the cloth)
    p.line([(32, 31), (60, 31)], (70, 112, 160), 4)
    # a sheaf on her arm
    for i in range(7):
        x = 74 + 5 * i
        p.line([(80 + 1.4 * i, 72), (x, 34 + abs(i - 3) * 2)], BLACK, 4).line([(80 + 1.4 * i, 72), (x, 34 + abs(i - 3) * 2)], (222, 172, 70), 2)
        p.oval(x - 3.5, 18 + abs(i - 3) * 2, x + 3.5, 38 + abs(i - 3) * 2, (250, 206, 90))
    p.poly([(77, 72), (92, 72), (97, 92), (72, 92)], (222, 172, 70)).line([(82, 76), (80, 90)], (176, 122, 40), 1).line([(88, 76), (89, 90)], (176, 122, 40), 1)
    p.box(76, 66, 93, 73, (178, 60, 60)).disc(74, 66, 4.5, SKIN)
    return p


def noah():
    p = Fig(150, 170)
    p.line([(112, 166), (112, 40)], BLACK, 20).line([(112, 166), (112, 41)], (246, 200, 92), 18)
    for y in range(56, 160, 18):
        p.disc(112 + (5 if y // 18 % 2 else -4), y, 5, (176, 112, 50), None)
    p.oval(92, 20, 136, 46, (246, 200, 92)).oval(86, 28, 108, 46, (250, 222, 150)).disc(114, 30, 2, BLACK)
    for x in (112, 124):
        p.line([(x, 22), (x, 8)], BLACK, 4).disc(x, 7, 4, (120, 76, 40))
    return p.put(person((110, 140, 90), "cloth", (170, 116, 80), beard=(246, 246, 250), left=(-10, -20), right=(8, 16)), 50, 118)


def jonah():
    """And the whale."""
    p = Fig(230, 170)
    c = (62, 84, 134)
    p.pie(30, 40, 226, 236, 180, 360, c).box(30, 137, 226, 170, c, None).line([(30, 138), (30, 168)], BLACK, 1).line([(226, 138), (226, 168)], BLACK, 1)
    p.pie(44, 96, 212, 250, 190, 350, (178, 203, 228))
    for d in (-1, 1):
        p.disc(128 + 52 * d, 104, 9, WHITE).disc(128 + 52 * d, 106, 4, BLACK)
    p.arc(98, 96, 158, 136, 20, 160, BLACK, 3)
    for d in (-1, 1):
        p.rope([(128, 44), (128 + 10 * d, 24), (128 + 26 * d, 22), (128 + 30 * d, 34)], (150, 208, 240), 7)
    return p.put(person((90, 150, 170), "hair", (60, 50, 60), beard=(60, 50, 60), left=(-14, -18), right=(8, 14)), 40, 116)


def ape():
    """One of those that Solomon will send for (1 Kings 10:22)."""
    p = Fig(100, 110)
    c = (134, 92, 66)
    p.oval(24, 46, 76, 104, c).oval(34, 56, 66, 100, (206, 166, 126)).oval(20, 98, 44, 108, c).oval(56, 98, 80, 108, c)
    for d in (-1, 1):
        p.disc(50 + 27 * d, 32, 9, c).disc(50 + 27 * d, 32, 5, (206, 166, 126))
    p.disc(50, 32, 24, c).oval(34, 24, 66, 54, (222, 184, 146))
    for d in (-1, 1):
        p.disc(50 + 7 * d, 30, 2, BLACK)
    p.arc(38, 30, 62, 48, 20, 160, BLACK, 2)
    p.rope([(28, 62), (12, 44), (14, 22)], c, 11).rope([(72, 62), (88, 70)], c, 11)
    p.poly([(4, 24), (10, 8), (22, 2), (20, 14), (14, 26)], (250, 214, 70))
    return p


def ass():
    """Balaam's: she said so all along."""
    p = Fig(120, 120)
    c = (158, 150, 166)
    p.oval(30, 60, 112, 116, c)
    p.poly([(26, 26), (48, 12), (66, 30), (74, 78), (52, 86), (38, 60)], c, None).line([(66, 30), (74, 78)], BLACK, 1)
    for x, y in ((44, -2), (58, 2)):
        p.poly([(x - 5, 24), (x - 4, y + 8), (x + 3, y), (x + 8, y + 12), (x + 5, 26)], c).poly([(x - 1, 22), (x + 1, y + 8), (x + 4, y + 12), (x + 3, 22)], (226, 190, 200), None)
    p.oval(12, 24, 58, 58, c).oval(6, 40, 34, 62, (222, 216, 226)).disc(14, 49, 2, BLACK).disc(24, 50, 2, BLACK).disc(38, 36, 5, WHITE).disc(37, 37, 2.4, BLACK)
    p.arc(10, 44, 32, 60, 20, 160, BLACK, 2)
    p.poly([(60, 24), (68, 22), (80, 76), (72, 78)], (92, 80, 98))
    return p


def sulking():
    """He would have liked to come first. (His spear has had enough, too.)"""
    p = person((120, 40, 60), "crown", (70, 60, 70), beard=(90, 80, 92), left=(14, 12), right=(-14, 16), eyes="shut", mouth="sad", cape=(80, 30, 60), sit=True)
    p.line([(10, 92), (30, 86)], BLACK, 5).line([(11, 92), (29, 86)], (166, 108, 58), 3).line([(34, 94), (52, 90)], BLACK, 5).line([(35, 94), (51, 90)], (166, 108, 58), 3).poly([(50, 86), (62, 86), (54, 96)], (200, 206, 222))
    return p


def abner():
    p = person((90, 110, 150), "helmet", (170, 176, 196), beard=(100, 70, 50), left=(-4, 16), right=(8, 6), eyes="shut", mouth="o")
    return p.line([(72, 100), (72, 14)], BLACK, 5).line([(72, 99), (72, 15)], (166, 108, 58), 3).poly([(72, 2), (78, 16), (72, 22), (66, 16)], (222, 228, 238))


def big_cat(mane=True):
    """The lion and the bear came, too, and hold no grudge (1 Samuel 17:34)."""
    p = Fig(120, 110)
    c, m = ((236, 178, 90), (176, 100, 44)) if mane else ((122, 82, 60), (96, 62, 46))
    p.oval(24, 56, 96, 108, c)
    if mane:
        for i in range(14):
            a = i * math.pi / 7
            p.disc(60 + 27 * math.cos(a), 42 + 26 * math.sin(a), 11, m)
        p.disc(60, 42, 28, m, None)
    for d in (-1, 1):
        p.disc(60 + 21 * d, 20, 9, c).disc(60 + 21 * d, 20, 4.5, shade(c, 0.75), None)
    p.disc(60, 42, 25, c).oval(46, 42, 74, 64, shade(c, 1.45)).poly([(54, 42), (66, 42), (60, 49)], (70, 40, 40))
    for d in (-1, 1):
        p.disc(60 + 10 * d, 34, 2.4, BLACK)
        p.arc(60 - 5 + 5 * d, 46, 60 + 5 + 5 * d, 58, 20, 160, BLACK, 2)
        p.oval(60 + 22 * d - 11, 92, 60 + 22 * d + 11, 107, shade(c, 1.2))
    return p


def green(arms=True, k=1.0):
    """One of the family from the moon."""
    p = Fig(80, 104, k)
    c = (120, 206, 110)
    for d in (-1, 1):
        p.rope([(40 + 14 * d, 62), (40 + 26 * d, 50), (40 + 30 * d, 30 if arms else 70)], shade(c, 0.86), 7).disc(40 + 30 * d, 28 if arms else 72, 6, c)
        p.oval(40 + 11 * d - 9, 92, 40 + 11 * d + 9, 102, shade(c, 0.86))
        p.line([(40 + 8 * d, 24), (40 + 13 * d, 10)], BLACK, 3).disc(40 + 13 * d, 9, 4, (250, 214, 70))
    p.oval(20, 48, 60, 98, c).oval(17, 18, 63, 62, c)
    for d in (-1, 1):
        p.disc(40 + 10 * d, 36, 8, WHITE).disc(40 + 10 * d, 37, 3.6, BLACK)
    return p.pie(28, 38, 52, 58, 15, 165, (120, 40, 44))


def card_player():
    """He has put it down at last. (No: he still thinks.)"""
    p = Fig(120, 104)
    p.put(person((60, 104, 178), "helmet", (206, 166, 74), left=(-24, -12), right=(8, 14), eyes="up", mouth="flat"), 66, 52)
    return p.put(card("sun", 0.9), 24, 36)


def awake_jacob():
    return person((206, 84, 70), "hair", (110, 70, 44), left=(-16, -20), right=(16, -20), eyes="shut", mouth="o", stripes=(246, 206, 110))


def the_lost_one():
    """The hundredth (Luke 15:6)."""
    p = Fig(330, 150)
    p.line([(60, 140), (50, 148)], (120, 78, 44), 5).line([(200, 140), (210, 148)], (120, 78, 44), 5)
    p.rbox(10, 58, 250, 142, 5, (170, 112, 62)).box(18, 66, 242, 134, (52, 66, 74))
    p.write("SHEEP:", 82, 100, 23, (240, 244, 240), 4).write("100", 190, 100, 27, (150, 236, 150), 5)
    for x, y, r in ((286, 104, 22), (268, 98, 12), (304, 98, 12), (270, 116, 12), (302, 116, 12)):
        p.disc(x, y, r, WHITE, None)
    q = Fig(330, 150)
    for x, y, r in ((286, 104, 23), (268, 98, 13), (304, 98, 13), (270, 116, 13), (302, 116, 13)):
        q.disc(x, y, r, BLACK, None)
    q.im.alpha_composite(p.im)
    p = q
    p.oval(262, 66, 274, 75, (98, 86, 92)).oval(298, 66, 310, 75, (98, 86, 92)).oval(274, 58, 298, 90, (124, 108, 114)).oval(275, 53, 297, 68, WHITE)
    for d in (-1, 1):
        p.disc(286 + 6 * d, 72, 4.5, WHITE).disc(286 + 6 * d, 72, 1.8, BLACK)
    p.arc(279, 74, 293, 86, 20, 160, WHITE, 2)
    for d in (-1, 1):
        p.oval(286 + 9 * d - 5, 122, 286 + 9 * d + 5, 134, (70, 62, 66))
    return p


def awake(k=1.0):
    """The sun has slept well."""
    p = Fig(250, 250, k)
    m = 125
    for i in range(16):
        a = i * math.pi / 8 + 0.1
        r, w = (118 if i % 2 else 104), 0.11
        p.poly([(m + 84 * math.cos(a - w), m + 84 * math.sin(a - w)), (m + r * math.cos(a), m + r * math.sin(a)), (m + 84 * math.cos(a + w), m + 84 * math.sin(a + w))], (255, 190, 70))
    p.disc(m, m, 80, (255, 214, 84)).disc(m - 38, m + 18, 13, (252, 164, 96), None).disc(m + 38, m + 18, 13, (252, 164, 96), None)
    for d in (-1, 1):
        p.disc(m + 25 * d, m - 14, 13, WHITE).disc(m + 25 * d - 3, m - 11, 6, BLACK).disc(m + 25 * d - 5, m - 14, 2, WHITE, None)
    p.pie(m - 34, m - 12, m + 34, m + 50, 15, 165, (150, 60, 50)).arc(m - 34, m - 12, m + 34, m + 50, 15, 165, BLACK, 2)
    return p


def choir_seats(p, rows, seed=0):
    """Clouds one behind the other, for those who watch: (x0, x1, y, tones)."""
    rng = np.random.default_rng(seed)
    for x0, x1, y, tones in rows:
        m = p.none()
        x = x0
        while x < x1:
            r = 0.55 + 0.4 * rng.random()
            m |= p.oval(x, y + r * 0.75, r)
            x += r * 1.05
        m |= p.box(x0 + 0.3, y + 0.7, x1, y + 5)
        for i in range(8):                                                           # and round at its near end
            m |= p.oval(x0 + 0.42 + 0.12 * (i % 2), y + 0.9 + 0.62 * i, 0.5)
        yield m, tones


def seat(p, m, tones, only):
    """[only]: this part of it is painted."""
    for w, c in ((6, EDGE), (3, (0, 0, 0))):
        p.fill(dilate(m, w) & ~m & only, c)
    p.fill(m & only, tones[3])
    p.fill(m & ~shift(m, -5, -10) & only, tones[1])


def garland(p, x0, x1, y, seed=0):
    """Little flags."""
    cols = [(224, 60, 49), GOLD, (47, 107, 224), (47, 168, 79), (240, 128, 32)]
    q = Big(x1 - x0, 1.0)
    n = int((x1 - x0) / 0.62)
    at = lambda t: 0.1 + 0.34 * (1 - (2 * ((t * 2) % 1) - 1) ** 2)
    q.line([((x1 - x0) * i / 60, at(i / 60)) for i in range(61)], BLACK, 2)
    for i in range(n):
        t = (i + 0.5) / n
        x = (x1 - x0) * t
        q.poly([(x - 0.2, at(t)), (x + 0.2, at(t)), (x, at(t) + 0.42)], cols[(i + seed) % 5])
    p.lay(q, x0, y)


def glory(s):
    """The light around the throne: a mist of violet and gold, and rays."""
    nebula(s, 170, 0, 240, 24, [(0.30, (34, 29, 78)), (0.48, (48, 38, 104)), (0.66, (70, 50, 130)), (0.84, (98, 66, 156))], 21, 100, 0.75)
    if s.wants(172, 240):
        cx, cy = zone_sky.CROWN[0] + 0.5, 6.4
        p = s.on(172, 0, 240, 22)
        a = np.degrees(np.arctan2(p.y - cy, p.x - cx))
        d = np.hypot(p.x - cx, p.y - cy)
        ray = ((a / 12.0 + 0.27) % 1 < 0.5) & (d < 34)                              # (none quite level: that looks like a seam)
        p.a[ray] = p.a[ray] + (np.array((250, 214, 130), np.float32) - p.a[ray]) * (0.20 * np.clip(1 - d[ray] / 34, 0, 1)[:, None] // 0.03 * 0.03)


def forecourt(s, way, late):
    """1 Samuel 2:7: he bringeth low, and lifteth up."""
    p = s.room("throne", 3)
    if late:
        p.put(well(True), 23.5, 2.5)
        p.put(well(), 12.5, 12.5)
        p.lay(gatehouse(), 28.6, 0.92)
        p.lay(gatehouse(True), 28.6, 6.05)
        for x in (11.5,):                                                            # the rocks that turn him
            for y in (3.5, 11.5):
                q = Big(1.3, 1.5)
                q.rbox(0.15, 0.2, 1.15, 1.35, 0.12, (164, 138, 186)).rbox(0.15, 0.1, 1.15, 0.98, 0.12, (204, 182, 224))
                for x0 in (0.33, 0.49, 0.65, 0.81, 0.97):                                          # (fluted: a pillar, and nothing to press)
                    q.line([(x0, 1.03), (x0, 1.31)], (138, 112, 162), 2)
                q.line([(0.25, 0.2), (1.05, 0.2)], (226, 208, 242), 4)
                p.put(q, x, y - 0.02)
        for x in (14.6, 16.3, 18.0, 19.7, 25.5, 27.2):
            p.put(gold_lion(0.60, x > 23), x, 2.46)
        for x in (20.2, 21.35, 24.75, 25.9, 27.05, 28.2):
            p.put(gold_lion(0.60, x > 23), x, 7.32)                                   # (the gong's line runs above them)
        # and all who have come to see it
        for (m, tones), who in zip(choir_seats(p, ((19.75, 34, 10.35, GLOW), (19.55, 34, 13.45, GLOW)), 5), (BACK_ROW, FRONT_ROW)):
            for f, x, y in who:
                p.put(f(), x, y)
            seat(p, m & (p.x > 19.2), tones, np.broadcast_to(p.x < 32.5, m.shape))
        p.put(bubble("SAID SO", 14, True, 12), 23.6, 11.0)
        garland(p, 19.6, 32.5, 13.85)
        for i, x in enumerate((3.4, 8.0, 16.4)):
            p.put(player(i), x, 13.45)
        return
    # the floor hangs on golden light
    k = floor(p, 5, 2, lambda x, y: x > 3 or y > 8)
    hole = blur(p.box(8.86, 5.86, 16.14, 9.14), 5) > 0.5
    # the ladder that Jonathan stands on
    p.lay(golden_ladder(7.4, 0.9), 2.65, 1.2)
    m = blur(p.box(2.5, 6.55, 4.5, 8.2, 0.4), 5) > 0.5
    c = puffy(m, 20, 7, 4)
    p.ring(c, 6, EDGE)
    p.ring(c, 3)
    p.fill(c, GLOW[3])
    p.fill(c & ~shift(c, -4, -8), GLOW[1])

    def stairs(a, m):
        # six steps up to the gate
        x, y = np.broadcast_to(p.x, m.shape), np.broadcast_to(p.y, m.shape)
        q = m & (y > 3) & (y < 6) & (x > 13)
        n = np.clip(np.floor((x - 13) / 2.85), 0, 5)
        for i in range(6):
            t = q & (n == i)
            c = np.array((244, 228, 214), np.float32) * (1 - i / 9) + np.array((255, 246, 206), np.float32) * (i / 9)
            a[t & (y > 3.25) & (y < 5.75)] = c
            e = t & (np.abs(x - 13 - 2.85 * i) < 0.13) & (y > 3.25) & (y < 5.75)
            a[e] = (206, 172, 150)
            a[t & (np.abs(x - 13 - 2.85 * i - 0.17) < 0.05) & (y > 3.25) & (y < 5.75)] = (255, 254, 240)
        a[q & (((y > 3.17) & (y < 3.25)) | ((y > 5.75) & (y < 5.83)))] = (214, 164, 60)

    marble(way, p, k & ~hole, (stairs,))
    # the abyss in its middle
    p.fill(hole, (18, 15, 52))
    inner = hole & shift(~hole, 0, 24)
    p.fill(inner, (150, 116, 170))
    p.fill(hole & shift(~hole, 0, 10), (190, 160, 206))
    p.put(planet(24, (236, 196, 130), [(-0.55, 0.22, (246, 218, 160)), (-0.1, 0.26, (214, 160, 100))], ring=[(230, 206, 170)]), 11.0, 7.9)
    p.put(planet(15, (222, 110, 84), spots=[(-0.4, -0.3, 0.2, (198, 88, 70)), (0.2, 0.1, 0.28, (198, 88, 70))]), 14.6, 7.2)
    q = np.random.default_rng(3)
    free = hole & ~inner
    ys, xs = np.nonzero(free)
    for i in q.integers(0, len(xs), 80):
        d = int(q.integers(2, 4))
        w = np.s_[ys[i]:ys[i] + d, xs[i]:xs[i] + d]
        p.a[w][free[w]] = [(176, 188, 240), (255, 255, 255), (250, 226, 170)][int(q.integers(0, 3))]


BACK_ROW = [(samson, 20.7, 9.45), (noah, 23.4, 9.35), (ruth, 25.6, 9.4), (jonah, 28.4, 9.25), (samuel, 31.35, 9.4)]
FRONT_ROW = [(ape, 20.5, 12.6), (ass, 22.6, 12.7), (goliath, 25.0, 12.15), (lambda: big_cat(False), 27.3, 12.6), (big_cat, 29.5, 12.6), (abner, 31.55, 12.6)]


def player(i):
    """The heavenly host has a band, too."""
    p = Fig(120, 116)
    p.put(person([(236, 232, 250), (250, 236, 200), (214, 232, 250)][i], "hair", [(150, 94, 52), (230, 190, 90), (70, 50, 50)][i], wings=True, halo=True, sit=True,
                 left=[(10, 10), (12, -4), (6, 14)][i], right=[(4, 14), (4, 2), (-2, 8)][i], eyes=["shut", "dot", "shut"][i], mouth=["smile", "o", "smile"][i]), 56, 56)
    if i == 0:                                       # a harp
        p.poly([(62, 86), (58, 46), (66, 38), (88, 50), (90, 60), (72, 88)], None, BLACK)
        p.line([(62, 86), (58, 46), (66, 38), (88, 50), (70, 88), (62, 86)], BLACK, 6).line([(62, 86), (58, 46), (66, 38), (88, 50), (70, 88), (62, 86)], GOLD, 4)
        for x in (66, 72, 78):
            p.line([(x, 45), (x - 1, 80 - (x - 66))], (255, 246, 210), 1)
    elif i == 1:                                     # a trumpet
        p.line([(56, 40), (104, 34)], BLACK, 6).line([(56, 40), (104, 34)], GOLD, 4).poly([(98, 32), (114, 22), (116, 44), (99, 37)], GOLD)
    else:                                            # a drum
        p.oval(38, 72, 82, 92, (214, 120, 90)).oval(38, 64, 82, 82, (250, 240, 214))
        p.line([(48, 50), (56, 70)], BLACK, 4).line([(48, 50), (56, 70)], (206, 150, 84), 2)
    q = fluff(116, 40, 7 + i, GLOW)
    return p.put(q, 58, 96)


def before_the_throne(s, way, late):
    """The end of the journey."""
    p = s.on(204, -1, 241, 16)
    cx, cy, rx, ry = zone_sky.THRONE
    if late:
        p.put(throne(1.3), cx + 0.5, 6.5)
        for x, left in ((cx - 2.5, False), (cx + 3.5, True)):                         # (each on a cell of its own)
            p.drop(p.oval(x, 7.8, 0.62, 0.14), 4, 5, 0.25)
            p.put(gold_lion(0.96, left), x, 7.12)
        p.put(awake(0.74), 236.3, 2.75)
        p.put(moon_man(0.9, True), 232.0, 1.75)
        # and all whom he has met up here, but for one who would rather be alone
        for (m, tones), who in zip(choir_seats(p, ((206.6, 213.2, 10.35, GLOW), (206.2, 216.8, 13.45, GLOW)), 9), (((abraham, 208.8, 9.35), (awake_jacob, 211.0, 9.45), (card_player, 212.9, 9.5)),
                                   ((sulking, 208.4, 12.8), (lambda: crew(0), 210.6, 12.55), (lambda: wise(1, dict(robe=(60, 132, 120), beard=(120, 84, 56), left=(-3, 12), right=(-6, 12))), 212.6, 12.35),
                                    (lambda: crew(1), 214.6, 12.55), (green, 216.3, 12.55)))):
            for f, x, y in who:
                p.put(f(), x, y)
            seat(p, m & (p.x < (213.9 if y < 11 else 217.6)), tones, np.broadcast_to(p.x >= 207.5, m.shape))
        p.put(bubble("1000!", 14, True, 10), 209.6, 7.95)
        p.put(bubble("HMPH", 14, True, 10), 208.95, 11.15)
        p.put(bubble("NEXT|UNTO THEE", 14, False, 10), 217.2, 2.55)                    # (1 Samuel 23:17)
        q = Pic(330, 46)
        q.poly([(4, 8), (326, 8), (318, 23), (326, 38), (4, 38), (12, 23)], (178, 40, 54)).line([(12, 11), (318, 11)], GOLD, 2).line([(12, 35), (318, 35)], GOLD, 2)
        p.put(letters(q, "GOD SAVE THE KING", 165, 23, 17, (255, 240, 180), 4), 212.0, 14.5)
        for f, x, y in ((the_lost_one, 233.85, 8.76), (green, 237.65, 9.6), (lambda: green(False), 238.95, 9.75)):
            p.put(f(), x, y)
        p.put(fluff(450, 66, 21, GLOW), 235.05, 10.75)
        p.put(mouse(), 231.75, 9.85)
        return
    k = p.none()
    for n, c in s.z.notes["roads"]:
        if n == "carpet":
            k |= road_mask(p, c)
    k &= p.x >= 208
    e = ((p.x - 0.5 - cx) / (rx + 0.26)) ** 2 + ((p.y - 0.5 - cy) / (ry + 0.26)) ** 2
    round_ = e <= 1
    x, y = np.broadcast_to(p.x, k.shape), np.broadcast_to(p.y, k.shape)
    u, v = zone_sky.CROWN

    def sun(a, m):
        # gold in rays, and a star where the crown lies
        w = np.arctan2((y - 0.5 - v) * 1.5, x - 0.5 - u)
        a[m & round_] = (252, 240, 206)
        a[m & round_ & (np.floor(w / (math.pi / 12)).astype(int) % 2 == 0)] = (246, 222, 158)
        d = np.hypot(x - 0.5 - u, y - 0.5 - v)
        for q, col in ((1.29, (150, 116, 60)), (1.23, GOLD), (1.08, (150, 116, 60)), (1.04, (52, 74, 176))):
            a[m & (d < q)] = col
        for i in range(12):
            t = i * math.pi / 6
            a[m & (np.abs(x - 0.5 - u - 0.85 * math.cos(t)) + np.abs(y - 0.5 - v - 0.85 * math.sin(t)) < 0.085)] = (255, 250, 214)

    marble(way, p, k | round_, (sun,))
    for n, c in s.z.notes["roads"]:
        if n == "carpet":
            c = np.array(c, float)
            ln = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))])
            c = [tuple(q) for q in c[(ln > 2.2) & (ln < ln[-1] - 1.1)][::14][:, :2]]
            part, inside, d, hw, q = field(spline([(a, b, 2.2) for a, b in c], 0.05), s.w, s.h, ends="round")

            def cloth(a, m, d=d):
                e = np.abs(d)
                for r, col in ((1.10, (0, 0, 0)), (1.06, (150, 24, 34)), (0.90, GOLD), (0.78, (186, 38, 46))):
                    a[m & (e < r * C)] = col

            way.add(part, inside, cloth)


# --------------------------------------------------------------- between them

def abraham():
    """Tell the stars, if thou be able to number them (Genesis 15:5)."""
    p = Fig(170, 190)
    p.put(rock(np.random.default_rng(9), 150, 74, (132, 118, 160)), 84, 150)
    p.put(person((178, 150, 96), "cloth", (238, 232, 214), beard=(246, 246, 250), left=(-6, 14), right=(16, -22), eyes="up", mouth="o", belt=(130, 70, 60)), 62, 82)
    p.poly([(98, 124), (150, 112), (158, 58), (106, 70)], (196, 140, 90)).poly([(105, 117), (145, 108), (151, 66), (112, 76)], (250, 244, 224))
    for j in range(2):
        for i in range(4):
            x, y = 116 + i * 8, 80 + j * 16 - i * 1.6
            p.line([(x, y), (x - 2, y + 10)], INK, 2)
        p.line([(112, 90 + j * 16), (144, 78 + j * 16)], INK, 2)
    return p


def cow():
    """So that is where the Milky Way comes from. She did not mean to."""
    p = Fig(186, 150)
    white, dark, pink, hoof = (250, 248, 244), (64, 58, 72), (244, 176, 176), (96, 84, 92)
    # her tail, and the legs on the far side
    p.rope([(26, 62), (12, 74), (14, 96)], white, 4).oval(8, 92, 20, 110, dark)
    for x in (52, 104):
        p.box(x - 5, 96, x + 5, 128, shade(white, 0.86)).box(x - 5, 124, x + 5, 132, hoof)
    p.oval(60, 92, 84, 112, pink)
    for x in (66, 72, 78):
        p.line([(x, 109), (x, 115)], (220, 140, 146), 3)
    # her body, and its patches
    q = Fig(186, 150)
    q.oval(22, 46, 118, 106, white, None).poly([(92, 58), (118, 34), (140, 50), (116, 92)], white, None)
    m = np.array(q.im)[..., 3] > 0
    r = Fig(186, 150)
    for pts in ([(28, 40), (58, 42), (62, 66), (46, 78), (26, 74)], [(74, 74), (98, 70), (104, 88), (92, 110), (72, 104)], [(84, 40), (106, 44), (102, 60), (86, 62)]):
        r.poly(pts, dark, None)
    n = np.array(q.outline().im)
    n[m & (np.array(r.im)[..., 3] > 0)] = (*dark, 255)
    p.im.alpha_composite(Image.fromarray(n))
    p.d = ImageDraw.Draw(p.im)
    for x in (38, 90):
        p.box(x - 6, 96, x + 6, 130, white).box(x - 6, 126, x + 6, 134, hoof)
        p.line([(x - 5, 96), (x + 5, 96)], white, 3)
    # a bell
    p.line([(108, 84), (126, 76)], (196, 60, 60), 5).poly([(114, 84), (124, 80), (130, 96), (114, 100)], GOLD).disc(123, 99, 2.5, (120, 80, 30))
    # her head, and how sorry she is
    for d, x in ((-1, 122), (1, 150)):
        p.poly([(x - 2, 26), (x + 3 * d, 12), (x + 8 * d, 10), (x + 6 * d, 26)], (236, 222, 190))
    p.oval(100, 26, 122, 40, white).oval(152, 24, 172, 38, dark)
    p.oval(116, 20, 158, 66, white)
    p.pie(136, 20, 160, 60, 270, 90, dark, None)
    p.oval(118, 48, 160, 76, pink).oval(127, 58, 133, 64, (190, 110, 120), None).oval(145, 58, 151, 64, (190, 110, 120), None)
    p.arc(130, 66, 148, 80, 205, 335, BLACK, 2)
    for x in (128, 147):
        p.disc(x, 40, 7, WHITE).disc(x + 2.6, 43, 3, BLACK)
    p.line([(118, 31), (130, 27)], (120, 110, 120), 2).line([(145, 26), (156, 30)], (190, 184, 196), 2)
    # in the sky everybody has a helmet
    g = Pic(p.w, p.h)
    g.d.ellipse([96, 2, 180, 86], fill=(176, 216, 255, 60), outline=BLACK)
    g.d.ellipse([97, 3, 179, 85], outline=(222, 238, 255, 255), width=2)
    g.d.arc([104, 10, 172, 78], 195, 245, fill=(255, 255, 255, 255), width=4)
    p.im.alpha_composite(g.im)
    return p


def pail():
    """It has fallen over."""
    p = Fig(120, 90)
    tin, dk = (178, 188, 208), (130, 140, 166)
    p.arc(4, 14, 60, 80, 90, 270, (90, 98, 120), 4)
    p.poly([(26, 24), (84, 12), (84, 78), (26, 68)], tin).poly([(26, 54), (84, 60), (84, 78), (26, 68)], dk, None).line([(26, 24), (84, 12)], BLACK, 1).line([(26, 68), (84, 78)], BLACK, 1)
    p.oval(18, 24, 34, 68, dk)
    p.line([(44, 21), (44, 71)], dk, 3).line([(66, 17), (66, 75)], dk, 3)
    p.oval(72, 11, 98, 79, (96, 106, 132)).oval(76, 32, 97, 78, (252, 252, 255), None)
    p.arc(72, 11, 98, 79, 0, 360, BLACK, 1)
    return p


def honey_pot():
    p = Fig(170, 150)
    c = (240, 200, 120)
    p.poly([(40, 60), (130, 60), (146, 96), (130, 140), (40, 140), (24, 96)], c).oval(34, 48, 136, 72, (244, 176, 50))
    p.poly([(38, 62), (60, 64), (46, 138), (40, 138), (26, 96)], shade(c, 1.35), None)
    p.rbox(48, 86, 124, 120, 5, (252, 246, 226)).write("HONEY", 86, 103, 16, (150, 84, 20), 4)
    p.poly([(36, 60), (22, 62), (10, 80), (6, 110), (14, 146), (30, 146), (24, 112), (34, 84), (54, 70)], (244, 176, 50)).line([(16, 88), (13, 116)], (255, 226, 140), 4)
    p.rope([(98, 58), (126, 10)], (176, 122, 66), 7).oval(84, 46, 108, 66, (214, 150, 60))
    return p


def milk_and_honey(s, way, late):
    """A land that flows (Exodus 3:8): the Milky Way, and what flows beside it."""
    p = s.on(130, 27, 166, 36)
    if late:
        # a bit of meadow with a cow on it, and what she has done
        x, y = p.x, p.y
        top = p.oval(134.35, 33.35, 2.75, 0.42)
        low = (p.poly([(131.7, 33.35), (137.0, 33.35), (136.2, 34.1), (135.2, 34.35), (134.6, 34.95), (133.6, 34.5), (132.5, 34.2)])) & ~top
        p.ring(top | low, 6, EDGE, way.all[p.at])
        p.ring(top | low, 3, but=way.all[p.at])
        p.fill(low, CLIFF[0])
        p.fill(low & (((x * 1.6 + y * 2.3) % 1) < 0.3), CLIFF[1])
        p.fill(top, (112, 170, 104))
        p.fill(top & ~shift(top, 0, -6), (84, 138, 84))
        tufts(p, top, 160, 7, (150, 200, 120))
        spill = blur(p.line([(136.3, 33.25), (136.7, 33.3), (137.3, 33.05), (138.0, 32.4)], 0.62) | p.line([(136.5, 33.4), (136.9, 33.9), (136.92, 34.3)], 0.22) | p.oval(136.92, 34.75, 0.12, 0.17), 5) > 0.5
        inner = blur(p.line([(137.2, 33.0), (138.4, 32.0)], 0.5), 6) > 0.5
        p.ring(spill, 3, but=way.all[p.at])
        p.fill(spill, (252, 252, 255))
        p.fill(spill & ~shift(spill, -3, -5) & ~way.all[p.at] & ~inner, (214, 222, 246))
        p.put(cow(), 134.0, 32.1)
        p.put(pail(), 135.98, 33.0)
        p.put(bubble("OOPS", 16, True, 10), 134.75, 29.95)
        p.put(honey_pot(), 162.6, 34.0)
        p.put(sign("MILK + HONEY", 16, (250, 246, 232), INK, post=20, pad=8), 151.0, 34.95)
        return
    # the honey, down at the edge
    x = p.x
    y0 = 34.98 + 0.13 * np.sin(x * 1.3) + 0.08 * np.sin(x * 3.1)
    h = (p.y > y0) & (x > 136.5) & (x < 162.4) & (p.y < 35.75 + 0.1 * np.sin(x * 1.7))
    h &= (x > 137.6) | (((x - 137.6) / 1.05) ** 2 + ((p.y - 35.36) / 0.52) ** 2 < 1)                   # (a round tongue at its end)
    p.ring(h, 6, EDGE)
    p.ring(h, 3)
    p.fill(h, (244, 176, 50))
    p.fill(h & (p.y < y0 + 0.13), (255, 222, 130))
    p.fill(h & (np.abs(p.y - 35.42 - 0.08 * np.sin(x * 2.2)) < 0.05) & ((x * 0.7) % 1 < 0.55), (226, 144, 30))
    for n, c in s.z.notes["roads"]:
        if n != "milk":
            continue
        k = road_mask(p, c)
        part, inside, d, hw, q = field(c, s.w, s.h)
        dist, along = np.full((p.h, p.w), 0.0, np.float32), np.zeros((p.h, p.w), np.float32)
        at = np.s_[part[0].start - p.y0:part[0].stop - p.y0, part[1].start - p.x0:part[1].stop - p.x0]
        u = np.s_[max(0, at[0].start):min(p.h, at[0].stop), max(0, at[1].start):min(p.w, at[1].stop)]
        v = np.s_[u[0].start - at[0].start:u[0].stop - at[0].start, u[1].start - at[1].start:u[1].stop - at[1].start]
        dist[u], along[u] = np.where(np.abs(d[v]) < 1e6, d[v] / hw[v], 0), q[v]
        inner = blur(~dilate(~(k | up(s.z.inside)[p.at]), 10), 4) > 0.5
        rng = np.random.default_rng(5)
        flow = noise((p.h, p.w), 60, 14)

        def paint(a, m):
            a[m] = (252, 252, 255)
            a[m & inner] = (226, 230, 248)
            w = np.sin(along / 46.0 + dist * 2.2 + 5 * flow)
            a[m & inner & (w > 0.55)] = (238, 241, 252)
            a[m & inner & (np.abs(w - 0.55) < 0.03)] = (206, 212, 238)
            a[m & (np.abs(dist) < 0.30) & (w < 0.2)] = (240, 242, 253)
            ys, xs = np.nonzero(m & inner & (np.abs(dist) < 0.72))
            for i in rng.integers(0, len(xs), 110):
                n = int(rng.integers(2, 5))
                a[ys[i]:ys[i] + n, xs[i]:xs[i] + n] = [(176, 188, 240), (250, 214, 120), (255, 255, 255)][int(rng.integers(0, 3))]
            for i in rng.integers(0, len(xs), 16):
                r = 7 + 7 * rng.random()
                g = Pic(34, 34)
                g.poly(star_points(16.5, 16.5, r, r * 0.26), [(255, 226, 130), (150, 170, 236)][int(rng.integers(0, 2))], None)
                b = np.asarray(g.im)[..., 3] > 0
                yy, xx = ys[i] - 17, xs[i] - 17
                if 0 <= yy < a.shape[0] - 34 and 0 <= xx < a.shape[1] - 34:
                    a[yy:yy + 34, xx:xx + 34][b] = np.asarray(g.im)[..., :3][b]

        way.add(p, k, paint, (168, 178, 224))


HARP = dict(body=[(0.2, 0.0), (0.9, 0.1), (1.8, 1.0), (2.8, 0.5), (3.9, 0.9), (4.0, 1.6), (0.9, 5.3), (0.0, 5.3)],
            stars=[(0.4, 0.2), (1.8, 1.1), (3.8, 1.1), (0.4, 5.1)], lines=[(0, 1), (1, 2), (2, 3), (3, 0)],
            strings=[((1.0, 0.9), (1.0, 4.4)), ((1.6, 1.4), (1.6, 3.7)), ((2.2, 1.3), (2.2, 3.0)), ((2.8, 1.1), (2.8, 2.3))])


def star_changer():
    """"He made the stars also" (Genesis 1:16), and now and then one of them burns out. (He has wings, but there are rules.) In cells; his hand is at 0.95, 1.05."""
    p = Big(4.0, 4.6)
    wood = (214, 160, 92)
    p.put(fluff(172, 50, 5, MOONLIT), 2.1, 4.02)
    # a pair of steps
    for a, b in (((1.72, 2.2), (2.12, 3.85)), ((1.42, 2.2), (0.98, 3.85))):
        p.rope([a, b], shade(wood, 0.8 if a[0] > 1.5 else 1.0), 5)
    for t in (0.3, 0.56, 0.82):
        p.rope([(1.42 - 0.44 * t, 2.2 + 1.65 * t), (1.70 + 0.40 * t, 2.2 + 1.65 * t)], shade(wood, 1.15), 4)
    p.put(person((255, 246, 214), "hair", (206, 150, 70), wings=True, halo=True, left=(-10, -20), right=(12, 10), eyes="up", mouth="o"), 1.39, 1.51)
    # the old one, burnt out
    p.poly(star_points(2.02, 1.72, 0.24, 0.1, 5, 0.3), (120, 120, 148))
    # and the box with the new ones
    for x, y, u in ((2.62, 3.05, 0.1), (3.0, 2.98, 0.6), (3.32, 3.08, 0.3)):
        p.poly(star_points(x, y, 0.26, 0.11, 5, u), (255, 226, 110))
    p.box(2.22, 3.08, 3.84, 3.80, (206, 150, 84)).box(2.22, 3.08, 3.84, 3.2, (232, 182, 114))
    return p.write("STARS", 3.03, 3.52, 14, (84, 48, 26), 3)


def constellation(s, fig, x, y, k=1.0, but=None):
    """A figure hardly brighter than the night, and the stars that made somebody think of it ([but] one of them: that is a sprite)."""
    p = Big(5 * k, 6.2 * k)
    q = lambda v: ((v[0] + 0.4) * k, (v[1] + 0.4) * k)
    p.poly([q(v) for v in fig["body"]], (42, 42, 104), None)
    for a, b in fig["strings"]:
        p.line([q(a), q(b)], (66, 68, 138), 2)
    for a, b in fig["lines"]:
        p.line([q(fig["stars"][a]), q(fig["stars"][b])], (112, 122, 190), 2)
    for i, v in enumerate(fig["stars"]):
        if i == but:
            continue
        u, w = q(v)
        r = 0.27 if i % 3 == 0 else 0.21
        p.disc(u, w, r * 0.6, (66, 68, 138), None).poly(star_points(u, w, r, r * 0.3), (255, 250, 220), None)
    s.paste(p, (x + 2.5 * k) * C, (y + 3.1 * k) * C)


def day(s):
    """The sky by day, and the evening."""
    for x, y, w, k in ((3.4, 9.0, 4.6, 0.8), (8.4, 9.4, 3.0, 0.6), (26.4, 14.0, 3.6, 0.7), (2.4, 24.6, 3.6, 0.7), (4.6, 33.0, 4.4, 0.7), (27.6, 30.4, 3.2, 0.5), (39.0, 26.2, 3.4, 0.35), (32.0, 9.0, 3.4, 0.5), (36.8, 34.4, 4.0, 0.35)):
        far_cloud(s, x, y, w, k)
    p = s.on(4, 7, 30, 36)
    p.put(ark(0.60), 13.3, 15.75)
    # the top of the tower of Babel, up through the clouds
    p.put(babel(0.74), 16.0, 34.35)
    p.put(fluff(330, 84, 11), 13.6, 35.6)
    p.put(fluff(230, 66, 12), 18.6, 35.75)


def links(s, way, late):
    """What stands beside the ways."""
    if s.wants(4, 40) and not late:
        day(s)
    if s.wants(88, 99):
        if late:
            s.on(88, 0, 99, 7).lay(star_changer(), 93.72, 1.22)
        else:
            constellation(s, HARP, 91.2, 0.95, 0.8, 2)
    if s.wants(70, 84):
        if late:
            p = s.on(67, 17, 84, 34)
            p.put(abraham(), 77.6, 30.2)
            p.put(bubble("998, 999", 14, False, 10), 76.9, 27.75)
            p.put(rock(np.random.default_rng(4), 70, 38, (124, 112, 146)), 71.0, 21.05)
            p.put(telescope(), 70.97, 19.95)
            p.put(sign("1|SHEKEL", 14, (250, 236, 150), INK, pad=6), 71.0, 22.15)
    if s.wants(130, 166):
        milk_and_honey(s, way, late)


# ------------------------------------------------------------- the whole picture

ROOMS = dict(gibeon=gibeon, scales=scales, arrow=arrow, the_hop=the_hop, wheel=wheel, ladder=jacobs_ladder, airlock=airlock, throne=forecourt)


def paint(part=None):
    z = zone_sky.build()
    s = Sky(z, SKY, part)
    way = Way(s)
    sky(s)
    glory(s)
    stars(s, 9000)
    roads = {}
    for n, c in z.notes["roads"]:
        roads.setdefault(n, []).append(c)
    for c in roads["rainbow"]:
        rainbow(way, c, s)
    if s.wants(12, 23):
        x0, y0, x1, y1 = z.notes["puff"]
        p = s.on(x0 - 4, y0 - 4, x1 + 5, y1 + 5)
        cloud(way, p, blur(p.box(x0, y0, x1 + 1, y1 + 1.15), 9) > 0.5, DAY, 23, 26, 12, 12)
    if s.wants(78, 116):
        moon(s, way, False)
    if s.wants(108, 133):
        s.cell(earth(112), 111.2, 19.9)                              # home, far below
        gangway(s, way, False)
    for n, (x, _, _) in z.rooms.items():
        if not s.wants(x - 2, x + 35):
            continue
        if n in ROOMS:
            ROOMS[n](s, way, False)
        else:
            p = s.room(n)
            slabs(way, p, floor(p))
    if s.wants(204, 240):
        before_the_throne(s, way, False)
    if s.wants(18, 40):
        for c in roads["sunset"]:
            cloud_road(way, s, c, SUNSET, 60, 4)
    for c in roads["stars"]:
        star_road(way, c, s)
    if s.wants(70, 82):
        x0, y0, x1, y1 = z.notes["balcony"]
        p = s.on(x0 - 3, y0 - 3, x1 + 4, y1 + 4)
        street = p.none()
        for c in roads["stars"]:
            street |= road_mask(p, c)
        m = p.box(x0 - 1.6, y0, x1 + 1, y1 + 1, 0.7) & ~street                       # (it begins where the road's slabs end)
        slabs(way, p, m, star=(x0 + 1.5, y0 + 1.5, 1.35))
        way.add(p, m & dilate(street, 2), lambda a, m: a.__setitem__(m, SLABS[2]))
    for c in roads["clouds"]:
        cloud_road(way, s, c, [MOONLIT], 80, 4, 28)
    links(s, way, False)
    way.draw()
    links(s, way, True)
    if s.wants(204, 240):
        before_the_throne(s, way, True)
    if s.wants(78, 116):
        moon(s, way, True)
    if s.wants(108, 133):
        gangway(s, way, True)
    for n, (x, _, _) in z.rooms.items():
        if n in ROOMS and s.wants(x - 2, x + 35):
            ROOMS[n](s, way, True)
    return s


if __name__ == "__main__":
    paint(tuple(map(int, sys.argv[1].split(":"))) if len(sys.argv) > 1 and sys.argv[1] else None).save()
