"""The palace, like a doll's house without its roof: every wall shows its top
and, towards the player, its front. The music room (the classic game's board)
comes first, then every riddle as a stage of its own, one screen big, and what
goes on around the ways between them."""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw

import art_palace as art
import zone_palace
from art_palace import (BLACK, BLUE, BRASS, GOLD, GREEN, IRON, PURPLE, Pic, RED, SKIN, STEEL, STRAW, TAN, TEAL, WHITE, WINE, curve, flipped, rope,
                        shade, turned)
from paint import C, GRASS, Scenery, blur, dilate, shift, up
from sprites import star_points
from worldlib import FLOOR, spline

FLOORBLUE = (166, 202, 240)              # the original's floor
MARBLE, MARBLE2 = (247, 238, 219), (238, 226, 202)
CAP, CAPLIGHT = (146, 118, 112), (176, 148, 138)      # the walls' tops
FACE = 50                                # how much of a wall's front shows above a way (pixels)
THICK = 13                               # a wall's top
W, H = 33 * C, 15 * C                    # a stage
K = (0, 0, 0)


def e(cells):
    """An edge between cells, as pixels: cell c lies between e(c) and e(c + 1)."""
    return int(round(cells * C))


def picture(p):
    return p.im if isinstance(p, Pic) else p


def risen(m, h):
    """The mask and the [h] pixels above it."""
    out = m.copy()
    n = 1
    while n <= h:
        k = min(n, h + 1 - n)
        out |= shift(out, 0, -k)
        n += k
    return out


def stand(p, im, x, y):
    """In a picture: a thing standing at (x, y), the middle of its lower side."""
    return art.put(p, im, x, y)


# ---------------------------------------------------------------- the canvas

class Palace(Scenery):
    """The whole world. Places are given in cells, from edge to edge."""
    way = None                              # what he walks on: no line is drawn across it

    def ring(self, m, width, color=(0, 0, 0)):
        line = dilate(m, width) & ~m
        self.a[line & ~self.way if self.way is not None else line] = color

    def rect(self, x0, y0, x1, y1):
        m = np.zeros((self.h, self.w), bool)
        m[max(0, e(y0)):max(0, e(y1)), max(0, e(x0)):max(0, e(x1))] = True
        return m

    def at(self, p, x, y):
        """A picture with its upper left corner on an edge point (cells)."""
        im = picture(p)
        self.paste(im, e(x) + im.width / 2, e(y) + im.height / 2)

    def feet(self, p, x, y):
        """A picture standing on an edge point: the middle of its lower side."""
        im = picture(p)
        self.paste(im, e(x), e(y) - im.height / 2)

    def through(self, m, im, x, y):
        """A picture (upper left corner on an edge point), only where the mask is."""
        im = picture(im).convert("RGBA")
        x0, y0 = e(x), e(y)
        x1, y1 = min(self.w, x0 + im.width), min(self.h, y0 + im.height)
        s = np.asarray(im, np.float32)[:y1 - y0, :x1 - x0]
        d = self.a[y0:y1, x0:x1]
        k = s[..., 3:4] / 255 * m[y0:y1, x0:x1, None]
        d[:] = d * (1 - k) + s[..., :3] * k


class Stage(Pic):
    """A part of the world as a picture of its own, [w] x [h] cells, its upper left corner at cell (x0, y0). Its [way] is
    what he walks on there. Places in cells of the stage, from edge to edge."""

    def __init__(self, z, x0, y0, w=33, h=15, back=CAP):
        super().__init__(w * C, h * C)
        self.x0, self.y0, self.cw, self.ch = x0, y0, w, h
        self.im.paste(tuple(back) + (255,), (0, 0, self.w, self.h))
        self.d = ImageDraw.Draw(self.im)
        self.g = z.g[y0:y0 + h, x0:x0 + w] == FLOOR
        self.way = up(self.g)

    def rect(self, x0, y0, x1, y1):
        m = np.zeros((self.h, self.w), bool)
        m[max(0, e(y0)):max(0, e(y1)), max(0, e(x0)):max(0, e(x1))] = True
        return m

    def _set(self, a):
        self.im = Image.fromarray(a)
        self.d = ImageDraw.Draw(self.im)

    def fill(self, m, c, at=(0, 0)):
        """Paints a mask: with a colour, or with a picture whose upper left corner lies at [at] (cells)."""
        a = np.array(self.im)
        if isinstance(c, (Pic, Image.Image)):
            q = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
            q.paste(picture(c), (e(at[0]), e(at[1])))
            q = np.asarray(q)
            m = m & (q[..., 3] > 0)
            a[m] = q[m]
        else:
            a[m] = tuple(c[:3]) + (255,)
        self._set(a)
        return self

    def dim(self, m, k):
        a = np.array(self.im).astype(np.float32)
        a[m, :3] *= k
        self._set(a.astype(np.uint8))
        return self

    def tint(self, m, c, k):
        a = np.array(self.im).astype(np.float32)
        a[m, :3] = a[m, :3] * (1 - k) + np.array(c[:3], np.float32) * k
        self._set(a.astype(np.uint8))
        return self

    def ring(self, m, k, c=K):
        a = np.array(self.im)
        a[dilate(m, k) & ~m] = tuple(c[:3]) + (255,)
        self._set(a)
        return self

    def at(self, im, x, y):
        im = picture(im)
        stand(self, im, e(x) + im.width / 2, e(y) + im.height)
        return self

    def feet(self, im, x, y):
        stand(self, im, x * C, y * C)
        return self


def striped(w, h, c, stripe=None, skirt=None, step=24, top=None):
    """A wall's front: stripes, a skirting board, and a moulding along its [top]."""
    p = Pic(w, h)
    p.d.rectangle([0, 0, w, h], fill=c)
    if stripe:
        for x in range(0, w, step):
            p.d.rectangle([x, 0, x + step // 2 - 1, h], fill=stripe)
    p.d.rectangle([0, h - 9, w, h], fill=skirt or shade(c, 0.72))
    p.d.line([(0, h - 10), (w, h - 10)], fill=shade(c, 0.45))
    if top:
        p.d.rectangle([0, 0, w, 9], fill=top)
        p.d.line([(0, 10), (w, 10)], fill=BLACK)
    return p


def shell(z, name, floor, far, wall, stripe=None, skirt=None, inner=34, tall=2):
    """An empty riddle: its floor, the front of the far wall ([far]: a picture, [tall] cells high), and the fronts and tops
    of the walls inside it."""
    x, y, _ = zone_palace.PLACES[name]
    s = Stage(z, x, y)
    way = s.way
    front = striped(W, H, wall, stripe) if not isinstance(wall, Pic) else wall
    low = risen(way, inner) & ~way
    s.fill(low, front)
    s.fill(low & shift(way, 0, -8), skirt or shade(wall if not isinstance(wall, Pic) else CAP, 0.72))
    s.fill(s.rect(0, 0, 33, tall) & ~way, far)
    whole = way | low | s.rect(0, 0, 33, tall)
    s.fill(way, floor)
    s.dim(way & shift(whole & ~way, 0, 8), 0.86)
    s.ring(whole, 2)
    s.ring(way, 3)
    return s


# ----------------------------------------------------------------- the floors

def tiles(w, h, c1, c2, size=48, line=None, off=(0, 0)):
    p = Pic(w, h)
    for r in range(-1, h // size + 1):
        for q in range(-1, w // size + 1):
            x, y = q * size + off[0], r * size + off[1]
            p.d.rectangle([x, y, x + size - 1, y + size - 1], fill=c1 if (q + r) % 2 else c2)
            if line:
                p.d.line([(x, y), (x + size - 1, y)], fill=line)
                p.d.line([(x, y), (x, y + size - 1)], fill=line)
    return p


def inlaid(w, h, c, dia, line, size=48, r=7):
    """Slabs with a small diamond where they meet."""
    p = Pic(w, h)
    p.d.rectangle([0, 0, w, h], fill=c)
    for x in range(0, w + 1, size):
        p.d.line([(x, 0), (x, h)], fill=line)
    for y in range(0, h + 1, size):
        p.d.line([(0, y), (w, y)], fill=line)
    for x in range(0, w + 1, size):
        for y in range(0, h + 1, size):
            p.d.polygon([(x - r, y), (x, y - r), (x + r, y), (x, y + r)], fill=dia, outline=line)
    return p


def boards(w, h, c, bw=16, var=0.05, seed=5):
    """Boards lying across the picture."""
    p = Pic(w, h)
    rng = np.random.default_rng(seed)
    for r in range(h // bw + 1):
        x = -int(rng.integers(0, 160))
        while x < w:
            n = int(rng.integers(110, 210))
            p.d.rectangle([x, r * bw, x + n, r * bw + bw - 1], fill=shade(c, 1 + var * (2 * rng.random() - 1)))
            p.d.line([(x, r * bw), (x, r * bw + bw)], fill=shade(c, 0.78))
            for u in (x + 5, x + n - 5):
                p.d.point((u, r * bw + bw // 2), fill=shade(c, 0.6))
            x += n
        p.d.line([(0, r * bw), (w, r * bw)], fill=shade(c, 0.82))
    return p


def flags(w, h, c, seed=8, var=0.05, bh=48, line=0.84):
    """Slabs of different lengths, row by row."""
    p = Pic(w, h)
    rng = np.random.default_rng(seed)
    for r in range(h // bh + 1):
        x = -int(rng.integers(0, 60))
        while x < w:
            n = int(rng.integers(44, 100))
            p.d.rectangle([x, r * bh, x + n, r * bh + bh], fill=shade(c, 1 + var * (2 * rng.random() - 1)))
            p.d.line([(x, r * bh), (x, r * bh + bh)], fill=shade(c, line))
            x += n
        p.d.line([(0, r * bh), (w, r * bh)], fill=shade(c, line))
    return p


# ------------------------------------------------------------------ the bends

class Bend:
    """A band along a curve: how far along it, and how far beside it, each pixel lies."""

    def __init__(self, s, pts, x0, y0, x1, y1):
        c = (spline(pts, 0.1) + 0.5) * C
        self.box = e(x0), e(y0), e(x1), e(y1)
        bx0, by0, bx1, by1 = self.box
        yy, xx = np.mgrid[by0:by1, bx0:bx1].astype(np.float32)
        t = np.gradient(c, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        best = np.full(xx.shape, 1e12, np.float32)
        near = np.zeros(xx.shape, np.int32)
        for i, (px, py) in enumerate(c):
            d = (xx - px) ** 2 + (yy - py) ** 2
            m = d < best
            best[m] = d[m]
            near[m] = i
        dx, dy = xx - c[near, 0], yy - c[near, 1]
        self.along = l[near] + dx * t[near, 0] + dy * t[near, 1]
        self.beside = dx * -t[near, 1] + dy * t[near, 0]
        self.far = np.sqrt(best)
        self.length = l[-1]
        self.s = s

    def mask(self, width):
        m = np.zeros((self.s.h, self.s.w), bool)
        x0, y0, x1, y1 = self.box
        m[y0:y1, x0:x1] = self.far <= width / 2
        return m

    def paint(self, m, colour):
        """[m]: a mask of the box; [colour]: one, or a picture of the box."""
        x0, y0, x1, y1 = self.box
        a = self.s.a[y0:y1, x0:x1]
        colour = np.asarray(colour, np.float32)
        a[m] = colour[m] if colour.ndim == 3 else colour


# ------------------------------------------------------------- the music room

def music_room(s):
    """What stands around the classic's board, and the light and the carpet on it."""
    W, H = 21 * C, 13 * C
    # ---- the floor: the classic's blue, with a carpet hardly darker
    p = Pic(W, H)
    p.d.rectangle([0, 0, W, H], fill=FLOORBLUE)
    for x in range(0, W, C):
        p.d.line([(x, 0), (x, H)], fill=(159, 195, 234))
    for y in range(0, H, C):
        p.d.line([(0, y), (W, y)], fill=(159, 195, 234))
    x0, y0, x1, y1 = 3 * C + 24, 2 * C + 24, 17 * C + 24, 10 * C + 24
    a, b, c, dd = (153, 188, 234), (143, 176, 227), (172, 201, 241), (186, 212, 247)
    for y in range(y0 + 3, y1, 7):
        p.d.line([(x0 - 9, y), (x0, y)], fill=c, width=2)
        p.d.line([(x1, y), (x1 + 9, y)], fill=c, width=2)
    p.d.rectangle([x0, y0, x1, y1], fill=b, outline=(126, 158, 212))
    p.d.rectangle([x0 + 8, y0 + 8, x1 - 8, y1 - 8], outline=c, width=3)
    p.d.rectangle([x0 + 34, y0 + 34, x1 - 34, y1 - 34], fill=a, outline=c, width=3)
    for i in range(27):                                     # the border: crowns and dots by turns
        x = x0 + 34 + i * (x1 - x0 - 68) / 26
        for y in (y0 + 22, y1 - 22):
            q = [(x - 7, y + 5), (x - 8, y - 5), (x - 3, y - 1), (x, y - 7), (x + 3, y - 1), (x + 8, y - 5), (x + 7, y + 5)] if i % 2 else [(x - 4, y), (x, y - 4), (x + 4, y), (x, y + 4)]
            p.d.polygon(q, fill=c)
    for i in range(1, 14):
        y = y0 + 34 + i * (y1 - y0 - 68) / 14
        for x in (x0 + 22, x1 - 22):
            p.d.polygon([(x - 5, y), (x, y - 5), (x + 5, y), (x, y + 5)], fill=c)
    mx, my = W / 2, H / 2
    p.d.ellipse([mx - 150, my - 118, mx + 150, my + 118], fill=b, outline=c, width=3)
    p.d.ellipse([mx - 134, my - 104, mx + 134, my + 104], outline=c)
    for k in (0, 1):                                        # a star of David, woven in
        q = [(mx + 92 * math.sin(math.radians(120 * i + 60 * k)), my - 92 * math.cos(math.radians(120 * i + 60 * k))) for i in range(3)]
        p.d.line(q + [q[0], q[1]], fill=c, width=7, joint="curve")
    for i in range(12):
        t = i * math.pi / 6
        p.d.ellipse([mx + 142 * math.cos(t) - 3, my + 111 * math.sin(t) - 3, mx + 142 * math.cos(t) + 3, my + 111 * math.sin(t) + 3], fill=dd)
    for sx in (-1, 1):                                      # and in the corners, leaves
        for sy in (-1, 1):
            ux, uy = mx + sx * ((x1 - x0) / 2 - 44), my + sy * ((y1 - y0) / 2 - 44)
            for t in (12, 45, 78):
                vx, vy = ux - sx * 66 * math.cos(math.radians(t)), uy - sy * 66 * math.sin(math.radians(t))
                nx, ny = (uy - vy) * 0.18, (vx - ux) * 0.18
                p.d.polygon([(ux, uy), ((ux + vx) / 2 + nx, (uy + vy) / 2 + ny), (vx, vy), ((ux + vx) / 2 - nx, (uy + vy) / 2 - ny)], fill=c)
    # light falls in through the windows
    light = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(light)
    for x in WINDOWS:
        for i in (0, 1):
            for j, (u, v) in enumerate(((10, 88), (96, 214))):
                k = 0.62
                l, r = x - 26 + i * 28, x - 26 + i * 28 + 23
                d.polygon([(l + u * k, u), (r + u * k, u), (r + v * k, v), (l + v * k, v)], fill=66)
    im = p.im.convert("RGB")
    im.paste(Image.new("RGB", (W, H), (236, 244, 255)), (0, 0), light)
    s.at(im.convert("RGBA"), 6, 12)

    # ---- the wall at the far end: only its lowest cell is ever seen, so all that hangs or stands there is low. The notes
    #      are counted over its left corner, which is therefore a dark panel with nothing on it
    w = Pic(W + 2 * C, 3 * C)
    w.d.rectangle([0, 0, w.w, w.h], fill=WINE)
    for x in range(12, w.w, 24):
        for y in range(8, w.h, 24):
            o = 12 if (y // 24) % 2 else 0
            w.d.polygon([(x + o - 3, y), (x + o, y - 4), (x + o + 3, y), (x + o, y + 4)], fill=(158, 42, 60))
    w.d.rectangle([0, 0, C + 148, w.h], fill=(74, 24, 40))
    w.d.line([(C + 148, 0), (C + 148, w.h)], fill=BLACK)
    w.d.rectangle([0, w.h - 16, w.w, w.h], fill=(110, 24, 42))
    w.d.rectangle([0, w.h - 16, C + 148, w.h], fill=(62, 20, 34))
    w.d.line([(0, w.h - 16), (w.w, w.h - 16)], fill=BLACK)
    w.d.line([(C + 149, w.h - 13), (w.w, w.h - 13)], fill=BRASS, width=2)
    w = art.dimmed(w, 0.80, art.STALLS)
    for x in WINDOWS:                                       # the light comes from here: only they are bright
        stand(w, art.low_window(), C + x, w.h - 9)
        for k in (-1, 1):
            stand(w, art.dimmed(art.low_curtain(k, tie=(44, 62, 130)), 0.86, art.STALLS), C + x + k * 47, w.h - 3)
    return w


WINDOWS = (214, 380, 628, 794)           # their middles, from the board's left edge (pixels)


def music_props(s, w):
    """The wall strips around the board. Saul stands here when he throws, a
    small ring from above: so it is half dark, as in a theatre, with nothing
    yellow, white or round where he may be; the stage is bright."""
    W = 21 * C
    dark = lambda p, k=0.66: art.dimmed(picture(p), k, art.STALLS)
    s.at(w, 5, 9)
    base = 12 * C - 2                    # where things on the far side stand
    def put(p, x, y=base):
        im = picture(p)
        s.paste(im, 6 * C + x, y - im.height / 2)
    put(dark(art.low_throne(), 0.74), W / 2)
    for x in zone_palace.CANDLES:
        put(dark(art.candelabrum(3, 24, 6)), x)
    put(dark(art.drum(RED, 58), 0.6), 884)
    put(dark(turned(art.lute(0.66), 78)), 958, base + 1)

    # ---- left: a cabinet of instruments
    p = Pic(50, 13 * C + 8)
    p.d.rectangle([0, 0, 49, p.h - 1], fill=(120, 74, 44), outline=BLACK)
    things = [None, art.tambourine(16), art.trumpet(), art.shofar(), Pic(2, 2), art.scrolls(), art.pipes(), art.drum(TEAL, 38)]
    n = len(things)
    for i, t in enumerate(things):
        y0 = 4 + i * (p.h - 8) / n
        y1 = 4 + (i + 1) * (p.h - 8) / n
        if t is None:                                       # a closed door: here, too, the counter needs calm
            p.box(4, y0 + 2, 45, y1 - 3, (92, 56, 36)).box(9, y0 + 8, 40, y1 - 9, (84, 50, 34))
            continue
        p.box(4, y0 + 2, 45, y1 - 3, (84, 50, 34))
        p.d.rectangle([5, y1 - 11, 44, y1 - 4], fill=(150, 98, 58))
        p.d.line([(5, y1 - 11), (44, y1 - 11)], fill=BLACK)
        im = picture(t)
        if im.height > y1 - y0 - 14:
            im = im.resize((im.width, int(y1 - y0 - 14)), Image.NEAREST)
        p.im.alpha_composite(im, (int(25 - im.width / 2), int(y1 - 8 - im.height)))
    s.paste(dark(p, 0.72), 6 * C - 28, 18.5 * C)

    # ---- in front: the audience, seen from behind
    y0 = 25 * C + 3
    board = s.a[25 * C - 40:25 * C + 3, 5 * C:28 * C].copy()
    s.fill(s.rect(5, 25, 28, 27), (74, 22, 42))
    s.a[y0:y0 + 9, 5 * C:28 * C] = (124, 44, 62)
    s.a[y0 + 9:y0 + 11, 5 * C:28 * C] = 0
    who = [("feather", TEAL), ("bun", (214, 110, 150)), ("bald", (90, 120, 90)), ("helmet", (200, 60, 60)), ("turban", (90, 90, 170)), ("", (226, 160, 70)),
           ("tall", (70, 90, 170)), ("sheep", RED), ("bun", (120, 170, 110)), ("feather", (150, 70, 150)), ("", (90, 150, 170)), ("bun", (170, 50, 90)),
           ("bald", (200, 130, 70)), ("turban", TEAL), ("helmet", (200, 60, 60)), ("bun", (110, 100, 190)), ("tall", (60, 60, 70)), ("feather", (200, 90, 70))]
    hairs = [(110, 70, 40), (60, 44, 40), (206, 160, 80), (150, 74, 40), (130, 130, 132)]
    for i, (k, c) in enumerate(who):
        s.paste(dark(art.back_of_head(k, c, hairs[(i * 3) % 5], (SKIN, TAN, art.BROWN)[(i * 2) % 3]), 0.52), 6 * C + 28 + i * 56, y0 + 20 + (i % 2) * 3)
    s.a[25 * C - 40:25 * C + 3, 5 * C:28 * C] = board       # tall hats stay below the board

    # ---- right: the wall with the door
    for y0, y1 in ((9, 17), (20, 27)):
        s.fill(s.rect(27, y0, 28, y1), CAP)
        s.a[e(y0):e(y1), 27 * C + 8:27 * C + 12] = CAPLIGHT
        s.a[e(y0):e(y1), 28 * C - 12:28 * C - 8] = CAPLIGHT
        s.a[e(y0):e(y1), 28 * C - 3:28 * C] = 0
    for y in (16.62, 20.38):                                # the door's posts
        q = Pic(62, 38)
        q.box(1, 1, 60, 36, (226, 210, 180)).box(7, 7, 54, 30, (240, 228, 204))
        q.poly(star_points(31, 19, 9, 4, 6), (190, 154, 104))
        s.paste(q, 27.5 * C, y * C)


# who sits where; those named "" move, and come from the zone's decor
UPPER = [["cross", "", "eater", ""], ["hat", "clapper", "", "lady"]]
LOWER = [["glasses", "old", "", "cross"], ["", "hat", "clapper", ""]]


def box_of_courtiers(s, y0, y1, seen, last, rows):
    """Two rows of listeners behind velvet rails, the last one at [last]; the
    screen shows the box from [seen] on (edges)."""
    x0, x1 = 28, 32.62
    w, h = e(x1) - e(x0), e(y1) - e(y0)
    p = Pic(w, h)
    p.d.rectangle([0, 0, w, h], fill=(150, 44, 66))
    for x in range(0, w, 26):
        p.d.rectangle([x, 0, x + 12, h], fill=(166, 54, 76))
    g = e(seen) - e(y0)
    p.d.rectangle([0, 0, w, g + 34], fill=(104, 30, 50))
    p.d.line([(0, g + 34), (w, g + 34)], fill=BLACK)
    for x in range(-8, w + 20, 58):                         # a garland, and lamps
        rope(p, curve((x, g + 6), (x + 29, g + 40), (x + 58, g + 6), 8), BRASS, 3)
        p.disc(x, g + 7, 5, (206, 80, 96))
    for r, row in enumerate(rows):
        y = e(last) - e(y0) - 82 * (len(rows) - 1 - r)
        for i, who in enumerate(row):
            if who:
                stand(p, art.courtier(who), 30 + i * 53 + (r % 2) * 4, y - 2)
        # the rail they sit behind
        p.d.rectangle([-1, y - 20, w, y], fill=(206, 56, 80), outline=BLACK)
        p.d.line([(0, y - 17), (w, y - 17)], fill=(236, 110, 124), width=2)
        for x in range(3, w, 9):
            p.d.line([(x, y - 8), (x, y - 2)], fill=BRASS, width=3)
        p.d.line([(0, y - 9), (w, y - 9)], fill=BRASS, width=2)
    s.at(art.dimmed(p), x0, y0)
    s.fill(s.rect(x1, y0, x1 + THICK / C, y1), CAP)
    s.a[e(y0):e(y1), e(x1) - 1:e(x1) + 1] = 0
    s.a[e(y0):e(y1), e(x1) + THICK - 1:e(x1) + THICK + 1] = 0




# -------------------------------------------------------------- the riddles

def honey_cake(z):
    """The kitchen: what boils over, who sleeps, and whose finger was in the honey."""
    far = Pic(W, 96)
    far.im.paste(tiles(W, 96, (238, 243, 246), (224, 233, 239), 16, (208, 219, 227)).im, (0, 0))
    far.d = ImageDraw.Draw(far.im)
    far.d.rectangle([0, 0, W, 7], fill=(92, 140, 160))
    far.d.line([(0, 8), (W, 8)], fill=BLACK)
    far.d.rectangle([0, 84, W, 96], fill=(150, 178, 188))
    far.d.line([(0, 84), (W, 84)], fill=shade((150, 178, 188), 0.6))
    s = shell(z, "honey_cake", tiles(W, H, (253, 253, 249), (226, 241, 235)), far, (150, 190, 196), None, (112, 150, 158))
    # on the far wall: what the king has to say, a window, pans
    s.at(art.board(["NOBODY EATS", "BEFORE EVENING!", "SAUL"], (160, 36, 44)), 7.35, 0.24)
    s.feet(art.window(64, 66, (176, 220, 250), True, (226, 208, 186)), 12.7, 1.72)
    s.d.line([(19.6 * C, 18), (28.6 * C, 18)], fill=BLACK, width=4)
    s.d.line([(19.6 * C, 18), (28.6 * C, 18)], fill=BRASS, width=2)
    x = 962
    for k, c in enumerate((IRON, (200, 120, 80), IRON)):
        s.im.alpha_composite(art.pan(k * 2 - 1, c).im, (x, 16))
        x += 36
    s.im.alpha_composite(art.sausages(5).im, (x - 2, 14))
    x += 114
    for k, c in enumerate(((200, 120, 80), IRON)):
        s.im.alpha_composite(art.pan(1 - k * 2, c).im, (x, 16))
        x += 36
    s.im.alpha_composite(turned(art.food("ham"), -70), (x + 4, 12))
    # the pantry's shelves: the honey is the lowest she can reach
    jars = [[art.jar(c) for c in q] for q in (((214, 90, 80), (120, 170, 90), (230, 180, 90)), ((140, 110, 180), (230, 180, 90), (90, 160, 170)))]
    f = art.food
    s.at(art.rack(90, 507, [(jars[0], 1.05), ([art.honey_pot()], 1.95), ([f("loaf")], 1.0), (jars[1], 1.05), ([f("cheese")], 1.0), ([f("jug")], 1.05), ([art.sack()], 1.4)]), 0, 2.04)
    s.dim(s.way & s.rect(2, 2, 2.14, 12), 0.88)
    # drops lead away: out of the pantry, through the kitchen, and out at the door
    way = curve((104, 268), (118, 420), (200, 500), 9)[1:] + curve((200, 500), (560, 560), (1010, 520), 13)[1:] + curve((1010, 520), (1240, 500), (1310, 660), 9)[1:]
    s.im.alpha_composite(art.honey([(x + (k * 7) % 5 - 2, y - 6) for k, (x, y) in enumerate(way)], W, H).im)
    s.d = ImageDraw.Draw(s.im)
    # what stands in the middle
    for p, x, y in ((art.stove(7 * C, 6 * C), 10, 3), (art.cheese_tower(2 * C, 3 * C), 5, 5), (art.work_bench(5 * C, 3 * C), 21, 6)):
        m = s.rect(x, y, x + p.w / C, y + p.h / C)
        s.dim(s.way & shift(m, 7, 7), 0.84)
        s.at(p, x, y)
    for x in (11.6, 15.42):
        s.feet(art.cake_in_tin(), x, 7.36)
    # behind the back door: the washing up
    m = s.rect(30.27, 5.27, 33, 11.73)
    s.fill(m, tiles(W, H, (166, 190, 194), (154, 178, 184), 24, (138, 162, 168)))
    s.ring(m, 2)
    s.feet(art.dishes(9), 32.1, 11.4)
    s.feet(art.dishes(5), 31.2, 11.66)
    return s


def not_a_mirror(z):
    """Jonathan's chamber. The left half is painted, the right half is its mirror image to the pixel; and then seven things
    are changed there: the king's face, the clock, the vase, the sign at the door, the cat (that one moves: zone_palace.py),
    and two buttons."""
    s = shell(z, "not_a_mirror", boards(W, H, (246, 228, 194), 24, 0.03), striped(W, 96, (92, 118, 184), (100, 127, 194), (222, 168, 62)), (92, 118, 184), None, (222, 168, 62))
    half = W // 2
    s.fill(s.rect(3.5, 2.8, 12.5, 7.2), art.carpet(9 * C, int(4.4 * C)), (3.5, 2.8))
    # his things stand on a step around the room
    for r in ((0, 2, 2, 6), (0, 9, 2, 13), (0, 13, 10, 15), (13, 13, 16.5, 15)):
        m = s.rect(*r)
        s.fill(m, art.ledge(W, H))
        s.ring(m | s.way, 2)
    s.ring(s.way, 3)
    s.feet(art.armour_tree(), 0.98, 5.86)
    s.feet(art.small_target(), 1.0, 12.5)
    s.feet(art.gift_chest(), 2.2, 14.92)
    s.at(art.over_door("EXIT", 1), 6.9, 13.8)
    s.feet(art.potplant((96, 146, 216), (104, 176, 96), 84), 15.0, 14.86)
    s.at(art.bed(4 * C, 2 * C), 5, 9)
    s.dim(s.way & shift(s.rect(5, 9, 9, 11), 7, 7), 0.88)
    s.at(art.great_mirror(5 * C, 11 * C), 14, 2)
    s.dim(s.way & shift(s.rect(14, 2, 19, 13), -7, 5), 0.88)
    s.feet(art.mirror_crest(), 16.5, 2.12)
    # and now the glass
    left = s.im.crop((0, 0, half, H))
    s.im.paste(left.transpose(Image.FLIP_LEFT_RIGHT), (half, 0))
    s.d = ImageDraw.Draw(s.im)
    for x, here, there in ((8.05, art.saul_portrait(), art.saul_portrait(True)), (10.2, art.wall_clock(10, 8), art.wall_clock(4, 45))):
        y = 0.12 + (x > 9) * 0.1
        s.at(here, x, y)
        s.at(there, 33 - x - there.w / C, y)
    s.feet(art.vase(), 5.3, 14.92)
    s.feet(art.vase(False), 33 - 5.3, 14.92)
    # (in the mirror's own writing)
    s.at(flipped(art.over_door("NO EXIT")), 24.29, 13.8)
    # the door over there is painted, too: the game only knows the one on this side
    s.at(art.shut_gate(3), 19, 13)
    return s


def ice_cream_last(z):
    """The feast of the new moon: the king at the long table, and David's empty chair (1 Samuel 20:25)."""
    far = striped(W, 144, (74, 96, 160), (82, 105, 170), (222, 168, 62), top=(222, 168, 62))
    s = shell(z, "ice_cream_last", inlaid(W, H, (238, 242, 250), (140, 166, 214), (214, 222, 236)), far, (74, 96, 160), None, (222, 168, 62), tall=3)
    for r in ((0, 3, 2, 13), (31, 3, 33, 13), (0, 13, 33, 15)):
        m = s.rect(*r)
        s.fill(m, art.ledge(W, H, (118, 84, 104)))
        s.ring(m, 2)
    s.ring(s.way, 3)
    for x in (8.0, 10.3):
        s.feet(art.night_window(64, 104), x, 2.76)
        for k in (-1, 1):
            s.feet(art.curtain(24, 116, (176, 44, 74), k, GOLD), x + k * 0.72, 2.84)
    s.at(art.tapestry(486, 100), 18.9, 0.42)
    s.feet(art.candelabrum(3, 60), 29.95, 2.8)
    # the table
    p = art.feast(19 * C, 4 * C, (8 * C, 11 * C, 2 * C))
    a = np.asarray(p.im)[..., 3] > 0
    m = np.zeros((H, W), bool)
    m[6 * C:10 * C, 7 * C:26 * C] = a
    s.dim(s.way & shift(m, 7, 7), 0.86)
    s.at(p, 7, 6)
    # beside the hall: where the dishes come from
    s.at(art.board(["SNOW", "FROM", "LEBANON"], (40, 90, 150), (226, 240, 250), (120, 160, 200), 2, 3, 4, 0, 3), 0.02, 7.1)
    s.feet(art.palm(118), 1.0, 11.6)
    f = art.food
    s.at(art.rack(88, 446, [([f("cake")], 1.0), ([f("pie")], 0.9), ([f("jug")], 1.0), ([f("loaf")], 0.9), ([f("veg")], 1.0), ([f("cheese")], 0.95), ([f("fish")], 0.9)]), 31.12, 3.3)
    s.at(art.board(["1 BIRTHRIGHT"], (150, 40, 40), k=2, pad=5), 6.9, 13.65)
    s.at(art.board(["KEPT FOR YOU"], (90, 110, 50), k=2, pad=5), 21.9, 13.65)
    mice(s, 10.6, 18.6)
    return s


def mice(s, x0, x1):
    """The other banquet: at the same time, one floor down. Their table is a ruler."""
    x0, x1 = e(x0), e(x1)
    p = art.mouse_hall(x1 - x0, 84)
    w = p.w
    cols = ((176, 174, 186), (196, 150, 110), (226, 222, 214), (150, 148, 160))
    n = int((w - 100) / 44)
    for k in range(n):
        x = 72 + k * 44
        if k == n // 2:
            stand(p, art.mouse_guest(cols[1], True), x, 52)
        elif (k * 5) % 7 != 3:
            stand(p, art.mouse_guest(cols[(k * 3) % 4]), x, 52 + k % 2)
    p.box(48, 50, w - 49, 60, (232, 196, 120))
    for x in range(54, w - 50, 8):
        p.d.line([(x, 51), (x, 54 + 3 * ((x - 54) // 8 % 5 == 0))], fill=(120, 84, 50))
    for x in range(64, w - 90, 104):
        p.box(x, 60, x + 34, 73, (206, 90, 84)).box(x + 4, 63, x + 30, 70, (240, 220, 170))
    for k, x in enumerate(range(94, w - 60, 88)):
        if k % 3 == 0:
            p.poly([(x - 14, 52), (x + 14, 52), (x + 10, 36)], (250, 210, 90)).disc(x + 3, 47, 2, (226, 178, 60))
        elif k % 3 == 1:
            p.disc(x, 45, 7, (206, 60, 70)).line([(x, 38), (x + 3, 34)], (70, 120, 60), 2)
        else:
            p.box(x - 3, 42, x + 3, 52, WHITE)
    for x in (22, w - 22):                                  # their front doors
        p.d.pieslice([x - 18, 34, x + 18, 110], 180, 360, fill=(48, 34, 40), outline=BLACK)
    m = np.zeros((s.h, s.w), bool)
    m[s.h - 86:s.h - 2, x0:x1] = True
    s.at(p, x0 / C, (s.h - 86) / C)
    s.ring(m, 2)


def doormats(z):
    """Merab's room and Michal's, one behind the other, and the servants' quarters around the back."""
    s = shell(z, "doormats", boards(W, H, (240, 216, 178), 24, 0.04), striped(W, 96, (226, 160, 130), (232, 170, 140), (222, 168, 62)), (212, 146, 118), None, (150, 98, 58))
    way = s.way
    # every room has a floor and a wall of its own
    s.fill(way & s.rect(2, 2, 33, 6), inlaid(W, H, MARBLE, (226, 200, 160), MARBLE2))
    s.fill(way & s.rect(9, 2, 14, 6), tiles(W, H, (255, 246, 247), (251, 230, 236)))
    s.fill(way & s.rect(15, 2, 20, 6), tiles(W, H, (248, 243, 255), (234, 225, 249)))
    s.fill(s.rect(8.5, 0, 14.5, 2) & ~way, striped(W, 96, (244, 190, 206), (248, 200, 214), (222, 168, 62)))
    s.fill(s.rect(14.5, 0, 20.5, 2) & ~way, striped(W, 96, (196, 170, 226), (204, 180, 232), (222, 168, 62)))
    s.fill(s.rect(20.5, 0, 33, 2) & ~way, striped(W, 96, (122, 172, 196), (132, 182, 206), (222, 168, 62)))
    for x in (8.5, 14.5, 20.5):
        s.fill(s.rect(x - 0.13, 0, x + 0.13, 2), CAP)
        s.ring(s.rect(x - 0.13, 0, x + 0.13, 2), 2)
    s.dim(way & s.rect(2, 2, 30, 2.17), 0.86)
    s.ring(way, 3)
    for r in ((0, 2, 2, 15), (2, 13, 4, 15), (7, 13, 33, 15), (30, 4, 33, 13)):
        s.fill(s.rect(*r) & ~way, art.ledge(W, H, (150, 104, 84)))
    s.ring(way, 3)
    s.ring(s.rect(0, 0, 33, 2) | way, 2)
    # ---- Merab's: a dress, and a change of plan
    s.at(art.invitation(134, 70), 8.75, 0.5)
    s.feet(art.wedding_dress(0.54), 12.75, 1.98)
    # ---- Michal's: a different kind of wallpaper
    s.at(art.love_notes(), 15.1, 0.2)
    # ---- the hall beyond: the whole family, painted while they were still talking to each other
    s.at(art.family_portrait(), 21.6, 0.16)
    for x in (27.6,):
        s.feet(art.window(66, 76, (176, 220, 250), True, (226, 208, 186)), x, 1.86)
    # (the middle one hangs in Merab's room, where it is needed: over the door the room's title would hide it)
    for x, text, arrow in ((8.5, "COME IN", 0), (12.75, "OTHER SIDE", 1), (20.5, "OTHER SIDE", 1)):
        q = art.over_door(text, arrow)
        s.at(q, x - q.w / 2 / C, 0.02)
    # the mats: only on one side of every door
    for x in (6, 15, 21):
        s.at(art.doormat(), x + 0.02, 2.04)
    # ---- the servants' quarters
    for p, x, y in ((art.cupboard(2 * C, 4 * C, "linen"), 10, 7), (art.ironing(2 * C, 4 * C), 16, 9), (art.cupboard(2 * C, 4 * C, "plates"), 22, 7)):
        m = s.rect(x, y, x + 2, y + 4)
        s.dim(way & shift(m, 7, 7), 0.86)
        s.at(p, x, y)
    s.at(art.servants_bells(), 12.5, 6.3)
    s.at(art.rack(86, 500, [([art.shoes("boots")], 1), ([art.shoes("gold")], 1), ([art.shoes("bunny")], 1), ([art.shoes("sandals")], 1), ([art.shoes("boots", (70, 60, 70))], 1),
                            ([art.shoes("gath", (150, 110, 70))], 1.1), ([art.shoes("sandals")], 1)]), 0.06, 2.2)
    s.feet(art.broom(), 2.7, 14.94)
    s.feet(art.basket(), 8.2, 14.9)
    s.feet(art.basket((176, 126, 84)), 10.1, 14.9)
    s.at(art.washing_line(330), 11.9, 13.12)
    s.feet(art.basket(), 20.2, 14.9)
    s.feet(art.broom(), 21.8, 14.94)
    # (the yard's view begins with column 32: nothing is to be cut in half there)
    s.feet(art.sack(), 30.72, 6.9)
    s.feet(art.sack((206, 180, 140)), 31.45, 7.1)
    s.feet(art.basket((206, 160, 104), False), 31.05, 8.7)
    return s


def stonework(w, h, c, bw=64, bh=32, var=0.05, line=0.8, seed=11):
    """A wall of cut stones."""
    p = Pic(w, h)
    rng = np.random.default_rng(seed)
    for r in range(h // bh + 1):
        for q in range(-1, w // bw + 1):
            x = q * bw + (bw // 2 if r % 2 else 0)
            p.d.rectangle([x, r * bh, x + bw - 1, r * bh + bh - 1], fill=shade(c, 1 + var * (2 * rng.random() - 1)), outline=shade(c, line))
    return p


def after_you(z):
    """The armoury: whose armour is too big for whom, and who does whatever David does."""
    stones = stonework(W, H, (140, 148, 170))
    s = shell(z, "after_you", flags(W, H, (228, 233, 243), line=0.91), stones, stones, None, (96, 102, 122), tall=0)
    way = s.way
    m = s.rect(0, 0, 33, 7) & ~way                          # all this is the far wall of the hall
    s.fill(m, stones)
    s.fill(m & shift(way, 0, -9), (96, 102, 122))
    for r in ((0, 7, 2, 15), (31, 7, 33, 15), (0, 13, 33, 15)):
        s.fill(s.rect(*r), art.ledge(W, H, (124, 98, 92)))
    q = art.emblem(90)                      # (well away from the shaft: nobody is to think that he has to stand on it)
    s.at(q, 6.9 - q.w / 2 / C, 10.95 - q.h / 2 / C)
    s.dim(way & shift(m, 0, 8), 0.88)
    s.ring(way | m, 2)
    s.ring(way, 3)
    # the king's own, and where somebody tried it on
    s.feet(art.giant_armour(), 4.6, 6.86)
    s.feet(art.board(["DAVID:", "TOO BIG"], (150, 40, 40), k=2, post=34), 1.75, 6.84)
    art.footprints(s, [(404, 356), (372, 366), (340, 370), (308, 368), (276, 360), (250, 346)])
    art.footprints(s, [(226, 372), (244, 398), (276, 412), (310, 416), (344, 414), (378, 408), (410, 396), (436, 380)])
    # between the two lanes, and on
    s.feet(art.shield((190, 50, 60), "crown"), 11, 5.9)
    s.feet(art.suit((206, 158, 66), BLUE), 16.1, 6.86)
    for x, c, q, v in ((18.0, STEEL, RED, "slit"), (19.9, (150, 160, 180), GREEN, "open"), (21.6, STEEL, PURPLE, "slit")):
        s.feet(art.suit(c, q, 1.0, v), x, 6.86)
    s.at(art.board(["WHATEVER YOU SAY", "I WILL DO FOR YOU"], (40, 70, 150), k=2, pad=5), 17.75, 1.76)
    # behind the wall: where all the spears come from
    p = art.small_smithy(490, 296)
    s.at(p, 22.75, 0.2)
    m = s.rect(22.75, 0.2, 22.75 + 490 / C, 0.2 + 296 / C)
    s.fill(dilate(m, THICK) & ~m & ~way, CAP)
    s.ring(dilate(m, THICK) | way, 2)
    s.ring(m, 2)
    # the bench, and what leans along the walls
    s.dim(way & shift(s.rect(19, 9, 25, 11), 7, 7), 0.86)
    s.at(art.helmets(6 * C, 2 * C), 19, 9)
    for n, x in zip(art.TRIBES, (2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 17.2, 19.2, 21.2, 23.2, 25.2, 27.2)):
        s.feet(art.tribe(n), x, 14.86)
    s.feet(art.helmet_upturned(), 14.6, 14.86)
    s.feet(art.barrel_of_spears(6), 1.0, 9.6)
    s.feet(art.barrel_of_spears(8), 1.0, 12.4)
    s.feet(art.barrel_of_spears(7), 32.0, 9.6)
    s.feet(art.barrel_of_spears(5), 32.0, 12.4)
    return s


def samsons_mill(z):
    """The prison: the mill where Samson ground (Judges 16:21), and in the cells above it who else was forgotten."""
    dark = stonework(W, H, (110, 118, 148), 48, 24, 0.05, 0.84)
    s = shell(z, "samsons_mill", flags(W, H, (216, 218, 230), line=0.88), dark, dark, None, (78, 86, 112), tall=0)
    way = s.way
    m = s.rect(0, 0, 33, 6) & ~way
    s.fill(m, dark)
    s.fill(m & shift(way, 0, -8), (78, 86, 112))
    s.fill(way & s.rect(12, 1, 31, 4), flags(W, H, (236, 230, 216), line=0.86, seed=4))
    s.fill(way & s.rect(12, 5, 33, 13), boards(W, H, (228, 210, 180), 24, 0.04))
    s.dim(way & shift(m, 0, 8), 0.86)
    for r in ((0, 6, 2, 11), (0, 13, 33, 15), (31, 2, 33, 7), (31, 10, 33, 13), (30, 2, 31, 6)):
        s.fill(s.rect(*r) & ~way, art.ledge(W, H, (104, 92, 104)))
    s.ring(way | m, 2)
    s.ring(way, 3)
    # who was here
    art.write(s, 122, 98, "SAMSON WAS HERE", (232, 234, 244), 4, rng=3, edge=(60, 64, 88))
    art.tally(s, 126, 156, 20, (214, 220, 236), 5, 9, 1.0)
    # the cells over the gallery: Pharaoh's baker, and his cupbearer; the king's old band; and who has to listen to them
    y, h = art.CELL_TOP / C, art.CELL_H / C
    for k, (x, w) in enumerate(art.CELLS):
        c = s.rect(x / C, y, (x + w) / C, y + h)
        s.fill(c, (54, 58, 84))
        s.fill(c & s.rect(0, 1.5, 33, 2), (84, 88, 116))
        s.ring(c, 2)
        if k == 0:
            s.at(art.baker().im.crop((0, 0, 120, art.CELL_H)), (x + w / 2 - 60) / C, y)
        s.at(art.bars(w, art.CELL_H), x / C, y)
    s.at(art.board(["WRONG PALACE"], (150, 40, 40), k=2, pad=4, edge=3), 16.0, 4.18)
    # pillars on the gallery's edge
    for x in (17, 22, 27):
        s.at(art.pillar(62), x, 2.72)
    # what hangs on the guards' wall: David, David, and David
    kinds = ("good", "sheep", "tash", "top", "upside", "monster", "scribble")
    for k, n in enumerate(kinds):
        s.at(turned(art.poster(n), ((k * 37) % 7) - 3), 19.9 + k * 1.24, 4.34 + (k % 2) * 0.04)
    # the mill, and what they took from him
    s.dim(way & shift(s.rect(4, 8, 8, 11), 7, 7), 0.84)
    s.at(art.mill_base(4 * C, 3 * C), 4, 8)
    s.feet(art.hair_heap(), 1.0, 8.4)
    s.feet(art.sack(), 0.6, 10.8)
    s.feet(art.sack((206, 180, 140)), 1.45, 10.7)
    # the guards
    s.dim(way & shift(s.rect(17, 10, 22, 12), 7, 7), 0.84)
    s.at(art.dice_players(5 * C, 2 * C), 17, 10)
    # keys, a bucket, chains
    for k in range(3):
        x, y = 31.35 * C + k * 26, 3.2 * C
        s.d.line([(x, y - 14), (x, y)], fill=BLACK, width=3)
        s.d.ellipse([x - 9, y, x + 9, y + 18], outline=BLACK, width=6)
        s.d.ellipse([x - 8, y + 1, x + 8, y + 17], outline=BRASS, width=4)
        for j in range(3):
            s.d.line([(x - 5 + 5 * j, y + 16), (x - 9 + 9 * j, y + 40)], fill=BLACK, width=5)
            s.d.line([(x - 5 + 5 * j, y + 16), (x - 9 + 9 * j, y + 39)], fill=BRASS, width=3)
    s.feet(art.crate(80, 54), 3.4, 14.86)
    s.feet(art.barrel_table(), 6.6, 14.9)
    s.feet(art.crate(64, 46, (176, 126, 74)), 9.4, 14.86)
    for k in range(9):                      # crumbs (zone_palace.py puts somebody there who picks them up)
        x, y = 14.6 * C + 11 * k, 14.55 * C + (k * 7) % 13
        s.d.ellipse([x, y, x + 5, y + 4], fill=(236, 206, 130))
    return s


def he_is_sick(z):
    """Michal's bedroom at night (1 Samuel 19:11-17): the bed, the curtain on its cord, an eye in the keyhole, the window."""
    paper = art.starry(W, H)
    s = shell(z, "he_is_sick", tiles(W, H, (224, 218, 246), (212, 205, 240)), paper, paper, None, (60, 54, 106), tall=0)
    way = s.way
    m = s.rect(0, 0, 33, 6) & ~way
    s.fill(m, paper)
    s.fill(m & shift(way, 0, -8), (60, 54, 106))
    s.fill(m & shift(way, 0, -8) & s.rect(5, 0, 33, 6), (222, 168, 62))
    s.fill(way & s.rect(8, 3, 27, 4), boards(W, H, (232, 214, 188), 16, 0.04))
    # moonlight falls through the windows, a long way
    q = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(q)
    for x in (430, 1040):
        for k in (0, 1):
            d.polygon([(x + k * 62, 300), (x + 50 + k * 62, 300), (x + 150 + k * 62, 560), (x + 100 + k * 62, 560)], fill=255)
    s.tint(way & (np.asarray(q) > 0) & s.rect(2, 6, 31, 12), (250, 248, 255), 0.45)
    s.dim(way & shift(m, 0, 8), 0.86)
    for r in ((0, 6, 2, 12.27), (31, 6, 33, 12.27)):
        s.fill(s.rect(*r), art.ledge(W, H, (110, 84, 132)))
    s.ring(way | m, 2)
    # ---- the night outside, and his picture over her bed
    for x in (7.3, 13.0, 19.4, 24.4):
        s.feet(art.night_window(62, 100), x, 2.72)
        for k in (-1, 1):
            s.feet(art.curtain(24, 110, (150, 110, 200), k, GOLD), x + k * 0.72, 2.8)
    s.at(art.dear_david(), 9.45, 0.72)
    # ---- the bed
    s.at(art.bed_from_above(258, 116), 6.95, 2.3)
    s.fill(way & s.rect(8, 3, 12, 4), (252, 250, 244))
    s.fill(way & s.rect(9.2, 3, 12, 4), art.quilt(150, 48), (9.2, 3))
    s.d.line([(9.2 * C, 3 * C), (9.2 * C, 4 * C)], fill=BLACK)
    for y in (2, 4):                        # its curtain hangs between a gate's two posts; it comes from the game
        q = art.curtain_post()
        s.at(q, 12.5 - q.width / 2 / C, y + 0.5 - q.height / 2 / C)
    # ---- who is offended; who is sent to look
    s.feet(art.teraphim(), 6.2, 5.86)
    s.feet(art.guarded_door(), 16.5, 6)
    s.feet(art.where_is_he(), 19.0, 5.1)
    m = s.rect(20.7, 4.2, 26, 6)
    s.fill(m, stonework(W, H, (122, 118, 150), 48, 24))
    s.fill(m & s.rect(0, 5.5, 33, 6), (96, 92, 124))
    s.ring(m, 2)
    # ---- the table with the medicines; her things along the walls
    s.dim(way & shift(s.rect(20, 8, 25, 10), 7, 7), 0.86)
    s.at(art.medicines(5 * C, 2 * C), 20, 8)
    s.at(art.rack(88, 288, [([art.teddy()], 1.5), ([art.shoes("bunny")], 1.0), ([art.jar((240, 150, 180)), art.jar((150, 190, 240)), art.jar((190, 230, 170))], 0.9)]), 0.06, 6.1)
    s.feet(art.palm(130), 32.0, 9.2)
    s.feet(art.basket((176, 140, 190)), 32.0, 11.7)
    s.ring(way, 3)
    # ---- below: the palace from outside, and the way down
    m = s.rect(0, 12.27, 33, 15)
    out = way & m
    s.fill(m, art.facade(W, H))
    s.fill(s.rect(0, 12, 33, 12.27) & ~way, CAP)
    s.ring(s.rect(0, 12, 33, 12.27), 2)
    s.dim(s.rect(0, 12.27, 33, 12.44) & ~way, 0.8)
    for x, on, who in ((2.0, True, None), (4.6, False, None), (7.2, True, "crown"), (9.8, False, None), (18.4, True, None), (21.0, True, "man"), (23.6, False, None), (26.2, True, None), (28.8, False, None), (31.2, True, None)):
        s.feet(art.lit_window(54, 74, on, who), x, 14.3)
    for x, k in ((3.3, 1), (11.3, 2), (17.2, 3), (24.9, 4), (30.0, 5)):
        s.at(art.ivy(58, 88, k, 34), x - 0.6, 12.32)
    s.fill(out | way & s.rect(13, 12, 16, 15), art.sheets(3 * C, 4 * C, 4), (13, 11.9))
    s.ring(way, 3)
    return s


STAGES = dict(honey_cake=honey_cake, not_a_mirror=not_a_mirror, ice_cream_last=ice_cream_last, doormats=doormats, after_you=after_you,
              samsons_mill=samsons_mill, he_is_sick=he_is_sick)


# ------------------------------------------------------- the ways between them

def roofs(s, *areas):
    """What is not to be seen from anywhere: tiles."""
    a = (196, 104, 80)
    t = Pic(48, 48)
    t.d.rectangle([0, 0, 48, 48], fill=a)
    for y in (0, 24):
        for x in range(-24 + (y // 24) * 12, 48, 24):
            t.d.chord([x, y - 14, x + 24, y + 22], 0, 180, fill=a, outline=shade(a, 0.72))
    im = np.asarray(t.im.convert("RGB"), np.float32)
    for x0, y0, x1, y1 in areas or [(0, 0, s.z.w, s.z.h)]:
        s.a[e(y0):e(y1), e(x0):e(x1)] = np.tile(im, (int(y1 - y0), int(x1 - x0), 1))


def check_way(s, z, way):
    """Every cell of the way must be painted as way, and no other."""
    c = way[C // 2::C, C // 2::C]
    g = z.g == FLOOR
    n = 0
    for y, x in zip(*np.nonzero(c != g)):
        n += 1
        if n < 20:
            print("painted" if c[y, x] else "NOT PAINTED", x, y)


def the_way(s, z):
    """What he walks on, as exact shapes."""
    m = up(z.g == FLOOR)
    s.stairs = Bend(s, zone_palace.STAIRS, 28, 15, 66, 26)
    s.garden = Bend(s, zone_palace.OUT, 214, 14, 240, 28)
    s.loop = Bend(s, zone_palace.LOOP, 214, 18, 240, 31)
    wide = zone_palace.WIDE * C
    # the two bends have edges of their own instead of the cells'
    a = s.rect(33.6, 16, 64, 25)
    b = s.stairs.mask(wide) & ~s.rect(35, 0, 100, 19) & ~s.rect(28, 20, 33, 30)
    m = (m & ~a) | (a & (b | s.rect(33, 17, 34.6, 20) | s.rect(61, 16, 64, 20.4)))
    a = s.rect(217, 20, 240, 30)
    b = s.garden.mask(zone_palace.WIDE_OUT * C) | s.loop.mask(zone_palace.WIDE_LOOP * C)
    # its lower edge runs out into the next world's, which lies at row 20
    x, y = (spline([(236, 23.2), (237, 22.3), (238, 21.3), (238.5, 20.8), (239, 20.4), (239.5, 20.13), (240, 20), (242, 20)], 0.05) * C).T
    xx, yy = s.grid()
    b &= yy < np.interp(xx[0], x, y, left=1e9)[None, :]
    q = (slice(e(20), e(30)), slice(e(214), e(240)))        # no sharp corner where the loop leaves it
    b[q] = blur(b[q], 16) > 0.5
    # and the upper one lies along the foot of the house
    return (m & ~a) | (a & (b | s.rect(217, 19, 220, 21.4) | s.rect(217, 19, 236, 21)))


def neighbour(s, name, make):
    """A room beside the way, with a line around it."""
    x, y, w, h = zone_palace.BESIDE[name]
    p = make(e(w), e(h))
    s.at(p, x, y)
    s.ring(s.rect(x, y, x + p.w / C, y + p.h / C), 2)


def carpet(b, lo, hi, half=46):
    """A red runner along a bend."""
    m = (b.along > lo) & (b.along < hi) & (b.far < 140)
    k = np.abs(b.beside)
    b.paint(m & (k < half + 6), K)
    b.paint(m & (k < half + 4), GOLD)
    b.paint(m & (k < half - 2), (150, 30, 48))
    b.paint(m & (k < half - 4), (206, 52, 60))


def great_stairs(s, way):
    """From the music room down to the kitchen: the gallery, the stairs with their red runner, the lower passage."""
    s.fill(s.rect(32.9, 19, 68, 31), CAP)
    neighbour(s, "range", art.range_room)
    neighbour(s, "posters", art.poster_room)
    neighbour(s, "bath", art.bath)
    m = way & s.rect(28, 16, 65, 25)
    # the front of the wall between the kitchen above and the passage below, three cells high
    front = s.rect(35, 16.27, 61, 23) & ~m
    k = m.argmax(0)
    yy = s.grid()[1]
    front &= yy < np.where(m.any(0), k, 0)[None, :]
    low = m.copy()
    low |= front
    whole = low | risen(m & s.rect(28, 0, 35, 25), FACE)
    s.fill(dilate(whole, THICK) & ~whole & s.rect(28, 15, 66, 25) & ~s.rect(28, 0, 32.9, 16.2) & ~s.rect(28, 20.3, 32.9, 36) & ~s.rect(61, 0, 66, 19) & ~way, CAP)
    s.ring(dilate(whole, THICK) & s.rect(33, 19, 66, 25) & ~s.rect(61, 0, 66, 19), 2)
    face = whole & ~m
    s.fill(face, (92, 118, 184))
    xx = s.grid()[0]
    s.fill(face & (xx % 24 < 12), (100, 127, 194))
    s.fill(face & shift(m, 0, -9), (222, 168, 62))
    s.fill(face & shift(m, 0, -10) & ~shift(m, 0, -9), shade((92, 118, 184), 0.45))
    # ---- the floor: marble, and the stairs between the gallery and the passage
    s.a[m] = np.asarray(MARBLE, np.float32)
    im = np.asarray(inlaid(e(38), e(11), MARBLE, (226, 200, 160), MARBLE2).im.convert("RGB"), np.float32)
    w = (slice(e(15), e(15) + im.shape[0]), slice(e(28), e(28) + im.shape[1]))
    s.a[w][m[w]] = im[m[w]]
    b = s.stairs
    x0, y0, x1, y1 = b.box
    on = m[y0:y1, x0:x1]
    lo, hi, n = 300, 700, 25
    st = ((b.along - lo) // n).astype(int)
    f = (b.along - lo) % n
    steps = on & (b.along > lo) & (b.along < hi)
    b.paint(steps, np.where((st % 2 == 0)[..., None], np.array(MARBLE, np.float32), np.array((236, 224, 200), np.float32)))
    carpet(b, 96, hi + 92)
    b.paint(on & (b.along < 97) & (b.along > 93) & (np.abs(b.beside) < 50), K)
    b.paint(steps & (f > n - 7), s.a[y0:y1, x0:x1] * 0.86)
    b.paint(steps & (f < 2.2), (70, 40, 44))
    end = on & (b.along > hi + 92) & (b.along < hi + 104) & (np.abs(b.beside) < 46)       # its end, with a fringe
    b.paint(end & ((b.beside % 8) < 4), GOLD)
    s.drop(face, m, 0, 8, 0.16)
    s.ring(m, 3)
    # honey: somebody has gone this way with sticky fingers
    x0, y0 = 54, 15
    s.paste(art.honey([((x - x0) * C, (y - y0) * C) for x, y in ((62.05, 17.3), (62.2, 18.2), (61.9, 19.2), (61.1, 20.0), (60.1, 20.55), (59.0, 20.85), (57.9, 21.4), (56.4, 21.75), (55.2, 21.6))], 10 * C, 9 * C, 5), e(x0 + 5), e(y0 + 4.5))
    # ---- what hangs there
    for k, n in enumerate(("baby", "boy", "king", "spear", "horse", "back")):
        s.paste(art.portrait(n), e(28.56) + k * 45, e(17) - 28)
    y = 17.55
    for p, x in ((art.big_portrait("hero"), 37.4), (art.lost_donkeys(), 40.6), (art.big_portrait("bath"), 43.8), (art.hit_song(), 48.6), (art.big_portrait("harp"), 53.4), (art.banner(), 55.9), (art.big_portrait("cat"), 58.4)):
        s.paste(p, e(x), e(y) + 4)
    for x in zone_palace.TORCHES:
        s.paste(art.wall_torch(), e(x), e(17.9))
    s.a[e(16):e(16) + 3, e(37) - 3:e(61) + 3] = 0            # (the kitchen's lower edge)
    # the two boxes' wall ends here
    s.fill(s.rect(32.62, 20.3, 32.9, 27), CAP)
    s.a[e(20.3):e(27), e(32.62) - 1:e(32.62) + 1] = 0
    s.a[e(20.3):e(27), e(32.9) - 1:e(32.9) + 1] = 0


def lines_along(s, m, *lines):
    """Inlaid lines that follow the edges of a floor: (how far inside, how wide, colour)."""
    y0, y1 = np.nonzero(m.any(1))[0][[0, -1]]
    x0, x1 = np.nonzero(m.any(0))[0][[0, -1]]
    w = (slice(max(0, y0 - 2), y1 + 3), slice(max(0, x0 - 2), x1 + 3))
    q = m[w]
    for d, k, c in lines:
        a = ~dilate(~q, d)
        s.a[w][a & dilate(~a, k)] = c


def to_the_hall(s, way):
    """From Jonathan's chamber to the dining hall: who waits, who plays, who reads."""
    s.fill(s.rect(70, 15, 101, 21) | s.rect(70, 20, 90, 25), CAP)
    crowd = [None if who.startswith("*") else (who, n) for who, n in zone_palace.WAITING]
    neighbour(s, "waiting", lambda w, h: art.waiting_room(w, h, crowd))
    neighbour(s, "cards", art.card_room)
    neighbour(s, "privy", art.privy)
    m = way & s.rect(78, 15, 96, 21)
    face = s.rect(81, 15.27, 96, 17) & ~m
    whole = m | face
    s.fill(dilate(whole, THICK) & ~whole & ~s.rect(70, 0, 101, 15) & ~s.rect(90, 21, 101, 30) & ~way, CAP)
    s.ring(dilate(whole, THICK) & s.rect(70, 15, 101, 21), 2)
    s.fill(face, (226, 160, 130))
    xx = s.grid()[0]
    s.fill(face & (xx % 24 < 12), (232, 170, 140))
    s.fill(face & shift(m, 0, -9), (222, 168, 62))
    s.ring(whole, 2)
    s.fill(m, (252, 243, 225))
    lines_along(s, m, (14, 9, (236, 190, 136)), (29, 5, (160, 194, 220)))
    s.drop(face, m, 0, 8, 0.16)
    s.ring(m, 3)
    y = e(17)
    for k in range(6):                                      # pillars, and banners between them
        x = e(81.7 + k * 2.75)
        s.a[y - 81:y, x - 9:x + 9] = 0
        s.a[y - 81:y, x - 8:x + 8] = (250, 244, 232)
        s.a[y - 81:y, x + 2:x + 5] = (222, 212, 196)
        s.a[y - 9:y, x - 11:x + 11] = 0
        s.a[y - 8:y, x - 10:x + 10] = (236, 226, 208)
        if k in (1, 3, 4):
            s.paste(art.banner(((206, 60, 74), (80, 120, 200), (206, 60, 74))[k % 3], 68, 40), x + e(1.37), y - 42)
    s.paste(art.board(["TAKE A", "NUMBER"], (150, 40, 60), k=2), e(83.1), y - 46)
    s.paste(art.prophets(), e(88.6), y - 44)


def corridor(s, way, area, wall, stripe, skirt, front, floor, out=()):
    """A corridor between two riddles: [area]: the rectangles of its floor; [front]: the rectangles of its walls' fronts;
    [out]: what its walls must not cover. Returns its floor and its fronts, for more."""
    m = np.zeros((s.h, s.w), bool)
    for r in area:
        m |= way & s.rect(*r)
    face = np.zeros_like(m)
    for r in front:
        face |= s.rect(*r)
    face &= ~m
    whole = m | face
    keep = np.ones_like(m)
    for r in out:
        keep &= ~s.rect(*r)
    s.fill(dilate(whole, THICK) & ~whole & keep & ~way, CAP)
    s.ring(dilate(whole, THICK) & keep, 2)
    xx = s.grid()[0]
    s.fill(face, wall)
    s.fill(face & (xx % 24 < 12), stripe)
    s.fill(face & shift(m, 0, -9), skirt)
    s.ring(whole, 2)
    if isinstance(floor, tuple):
        s.fill(m, floor)
    else:
        s.through(m, floor, area[0][0], area[0][1])
    s.drop(face, m, 0, 8, 0.16)
    return m, face


def the_yard(s, way):
    """Where the king's guards practise; those who are awake."""
    x0, y0, x1, y1 = zone_palace.YARD
    x1, y1 = x1 + 1, y1 + 1
    m = way & s.rect(x0, y0, x1, y1 + 1)
    # the front of the house, and who looks out of it
    wall = s.rect(x0, y0 - 3, x1, y0)
    s.at(art.facade(e(x1) - e(x0), e(3)), x0, y0 - 3)
    s.fill(wall & s.rect(x0, y0 - 0.2, x1, y0), (168, 152, 136))
    # (the first seven cells are the counter's; and on the way up to the prison it stands here once more, from the general on:
    # there its figures fall between the windows)
    for x, who in ((7.7, "tailor"), (14.6, "general"), (17.4, "money"), (20.2, "baby"), (23.0, "queen")):
        s.feet(art.onlooker(who), x0 + x, y0 - 0.26)
    for x, y, a in ((9.0, 1.05, 20), (13.45, 0.8, -24), (18.72, 0.75, 14), (21.6, 1.0, -16)):         # yesterday: aiming
        s.feet(art.stuck(180 + a, 50), x0 + x, y0 - y)
    s.at(art.pennants(e(x1 - x0) - 8), x0 + 0.1, y0 - 2.02)
    s.at(art.board(["TODAY: AIMING", "TOMORROW: AIMING"], (250, 246, 236), (52, 74, 66), k=2, pad=6), x0 + 9.3, y0 - 1.7)
    # sand, with chalk lines like on any sports ground
    full = m.copy()
    for i in zone_palace.ISLES:
        full |= s.rect(i[0], i[1], i[2] + 1, i[3] + 1)
    s.through(full, flags(e(x1 - x0), e(y1 - y0 + 1), (246, 230, 192), seed=5, var=0.035, line=0.93), x0, y0)
    lines_along(s, full & s.rect(x0, y0, x1, y1), (26, 4, (255, 251, 238)))
    xx, yy = s.grid()
    r = np.hypot((xx - e(145)) / 1.18, yy - e(13.5))
    s.fill(m & (r > 166) & (r < 170), (255, 251, 238))
    s.drop(wall, m, 0, 8, 0.16)
    for i in zone_palace.ISLES:
        s.drop(s.rect(i[0], i[1], i[2] + 1, i[3] + 1), m, 7, 7, 0.16)
    s.ring(full, 3)
    s.at(art.fountain_bed(), 143, 12)
    for (x, y, _, _), k in zip(zone_palace.ISLES[1:], (0, 2, 1, 3)):
        s.feet(art.straw_david(k), x + 1, y + 2)
    # the wall between the yard and the stairs to the prison: from above
    c, d = (204, 190, 172), (160, 144, 130)
    r = s.rect(x1, y0 - 3, x1 + 1.72, 20)
    s.fill(r, c)
    s.fill(r & (yy % 24 == 0), d)
    s.ring(r | full, 2)
    for y in range(e(y0 - 3), e(20), 48):
        q = Pic(22, 30).box(0, 0, 21, 29, (232, 220, 202))
        s.at(q, x1 + 0.04, (y + 6) / C)
        s.at(q, x1 + 1.72 - 26 / C, (y + 6) / C)
    # in front: the squad stands on a step (those that nod are put there by the game)
    for r in ((x0, y1, 149, y1 + 2), (149, y1, 156, y1 + 1)):
        q = s.rect(*r)
        s.at(art.ledge(e(r[2] - r[0]), e(r[3] - r[1]), (158, 122, 84)), r[0], r[1])
        s.ring(q | full, 2)
    s.at(art.over_door("ARMOURY", 2), 152.3, y1 + 0.25)
    for k in range(zone_palace.SQUAD[0]):
        if k not in zone_palace.SQUAD[1]:
            s.feet(art.recruit() if k == 5 else art.guard(1), 134 + (158 + 74 * k) / C, y1 + 2)
    s.ring(full, 3)


def to_the_prison(s, way):
    """Up from the armoury: the savings of the state, a game of chess, and a guard who lies down for it."""
    s.fill(s.rect(160.72, 5, 168, 20) | s.rect(164, 15, 184, 20), CAP)
    neighbour(s, "treasury", art.small_treasury)
    neighbour(s, "chess", art.chess_room)
    neighbour(s, "nap", lambda w, h: art.room(w, h, (110, 104, 130), art.tiled((400, 200), (176, 170, 190), (164, 158, 180), 24, (146, 140, 162)), 34))
    neighbour(s, "library", art.library_nook)
    p = Pic(e(8), e(9))
    p.d.rectangle([0, 0, p.w, p.h], fill=(228, 224, 216))
    for k, y in enumerate(range(e(2.2), p.h, 24)):
        p.d.rectangle([0, y, p.w, y + 23], fill=((228, 224, 216), (218, 213, 204))[k % 2])
        p.d.rectangle([0, y + 17, p.w, y + 23], fill=(194, 188, 180))
        p.d.line([(0, y), (p.w, y)], fill=(120, 112, 108), width=2)
    for x in range(0, p.w, 48):
        p.d.line([(x, 0), (x, e(2.2))], fill=(204, 198, 190))
    p.d.line([(0, 48), (p.w, 48)], fill=(204, 198, 190))
    m, _ = corridor(s, way, [(161, 11, 168, 20)], (124, 130, 150), (132, 138, 158), (92, 98, 116), [(161, 10.06, 168, 11)], p,
                       [(0, 0, 160.72, 36), (168, 0, 240, 15), (0, 20, 240, 36)])
    s.ring(m, 3)
    for x, n in ((161.7, "spear"), (163.2, "back"), (164.7, "horse"), (166.2, "king")):
        s.paste(art.portrait(n).im.resize((36, 36), Image.NEAREST), e(x), e(10.5))


def to_michal(s, way):
    """Up, over and down to Michal's rooms: past the generals' map of the way ahead."""
    s.fill(s.rect(200.9, 0, 224, 5) | s.rect(200.9, 0, 204, 16), CAP)
    neighbour(s, "maps", art.map_room)
    neighbour(s, "tailor", art.small_tailor)
    neighbour(s, "closet", art.baggage)
    m, _ = corridor(s, way, [(201, 1, 209, 5), (201, 1, 204, 10)], (150, 122, 186), (160, 132, 196), (222, 168, 62), [(201, 0.06, 209, 1)], (244, 236, 250),
                       [(0, 0, 201, 36), (204, 5, 240, 36)])
    s.fill(s.rect(204.06, 4.06, 205.94, 5), CAP)
    lines_along(s, m, (16, 7, (222, 168, 62)), (24, 200, (214, 190, 232)), (33, 3, (232, 214, 244)))
    s.ring(m, 3)
    for k, n in enumerate(("baby", "horse", "king", "spear", "back")):
        s.paste(art.portrait(n).im.resize((38, 38), Image.NEAREST), e(201.9 + k * 1.5), e(0.46))


def the_garden(s, way):
    """Below Michal's window: the walk goes round the well, and on into the next world's grass."""
    m = way & (s.rect(214, 20, 240, 30) | s.rect(236.99, 16, 240, 26))
    lawn = (s.rect(200, 20, 240, 36) | s.rect(237, 0, 240, 36)) & ~m
    s.grass(lawn, 0.12)
    # (its darker patches end, in a curve, before the next world's grass begins)
    xx, yy = s.grid()
    plain = lawn & (xx > e(238.6) + 16 * np.sin(yy / 41)) & (np.abs(s.a - (np.array(GRASS) * 0.45 + np.array((110, 170, 80)) * 0.55)).max(-1) < 1.5)
    s.fill(plain, GRASS)
    s.fill(s.rect(204, 20, 237, 20.2) & lawn, (96, 150, 74))                  # the house's shadow
    s.a[e(5):e(20), e(237) - 1:e(237) + 1] = 0
    # the walk: the same stones as in the gardens
    s.fill(m, s.bricks((214, 200, 170), 48, 24, 0.80, 0.05))
    s.ring(m, 3)
    # the last sheets: down to the grass
    s.through(m, art.sheets(3 * C, 60, 1), 217, 19.9)
    s.at(art.sheet_end(), 216.86, 20.85)
    def bush(x, y, k=1.0):
        s.feet(art.crown_bush(k), x, y)
    def flowers(x, y, w, cols, n):
        s.paste(art.flower_bed(w, cols, n), e(x), e(y))
    # ---- the island: the well between two flower beds
    s.feet(art.well(), 227.6, 25.9)
    flowers(225.2, 24.45, 118, ((230, 80, 90), WHITE, (250, 200, 80)), 1)
    flowers(230.0, 24.45, 118, ((250, 200, 80), (170, 110, 210), WHITE), 2)
    # ---- left: whoever has lost three donkeys may collect them here (1 Samuel 10:2)
    x, y = zone_palace.STABLE
    s.feet(art.stable(312, 134, 3), x, y)
    s.at(art.board(["FOUND!"], (40, 110, 60), k=3, pad=6), x - 1.5, y - 3.62)
    for u, v in ((214.9, 25.2), (215.75, 25.5), (215.2, 24.85)):               # hay
        q = Pic(56, 32)
        q.poly([(2, 31), (10, 9), (32, 2), (50, 12), (54, 31)], STRAW)
        for k in (16, 28, 40):
            q.line([(k, 28), (k + 4, 13)], (190, 156, 76), 2)
        s.feet(q, u, v)
    s.shadow(211.75, 27.1, 1.62, 1.55, 0.22)
    s.paste(Pic(150, 150).disc(74, 74, 72, (206, 150, 196)).disc(74, 74, 66, (150, 108, 146)), e(212.1), e(27.5))      # what the merry-go-round stands on
    bush(208.7, 28.9, 1.0)
    # ---- right
    s.feet(art.board(["GARDENS >"], (40, 100, 50), k=2, post=30), 238.1, 24.7)
    flowers(219.4, 29.35, 132, ((230, 80, 90), (170, 110, 210), (250, 200, 80)), 3)


def paint(z):
    s = Palace(z, CAP)
    roofs(s)
    far = music_room(s)
    board = s.a[12 * C:25 * C, 6 * C:27 * C].copy()
    way = the_way(s, z)
    check_way(s, z, way)
    s.way = way
    s.fill(s.rect(27, 15.5, 33, 21), CAP)
    s.ring(s.rect(6, 12, 27, 25), 3)
    for n, make in STAGES.items():
        x, y, _ = zone_palace.PLACES[n]
        s.at(make(z), x, y)
    great_stairs(s, way)
    to_the_hall(s, way)
    the_yard(s, way)
    to_the_prison(s, way)
    to_michal(s, way)
    the_garden(s, way)
    music_props(s, far)
    box_of_courtiers(s, 9, 15.68, 10.85, 15.6, UPPER)
    box_of_courtiers(s, 20.38, 27, 20.5, 25.72, LOWER)
    for x, y in ((35.02, 18.02), (32.06, 20.06)):           # the two corners around which the stairs turn
        s.at(art.newel(), x, y)
    s.a[12 * C:25 * C, 6 * C:27 * C] = board
    # on the roof beside the music room, where one hears it as well
    s.feet(art.chimney(), 2.05, 17.4)
    s.feet(art.pigeon(), 3.7, 14.96)
    s.feet(art.pigeon((190, 176, 170), True), 1.0, 20.96)
    s.feet(art.pigeon((226, 226, 232)), 3.2, 22.96)
    return s


if __name__ == "__main__":
    s = paint(zone_palace.build())
    im = s.image() if "raw" in sys.argv else s.save()        # raw: only a look, not saved
    for f in sys.argv[1:]:
        if f.endswith(".png"):
            im.save(f)
