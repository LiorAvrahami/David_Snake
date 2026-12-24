"""The palace: the king's music room (the classic game's board), and the rooms
David runs through and past, like a doll's house without its roof: every wall
shows its top and, towards the player, a little of its front."""
import glob
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

import art_palace as art
import zone_palace
from art_palace import (BLACK, BRASS, DARKWOOD, GOLD, RED, SKIN,
                        STRAW, TAN, TEAL, WHITE, WINE, Pic, curve, rope, shade, turned)
from paint import C, SLICE, Scenery, dilate, shift, up
from sprites import star_points
from worldlib import ASSETS, spline

FLOORBLUE = (166, 202, 240)              # the original's floor
MARBLE, MARBLE2 = (247, 238, 219), (238, 226, 202)
CAP, CAPLIGHT = (146, 118, 112), (176, 148, 138)      # the walls' tops
FACE = 50                                # how much of a wall's front shows above the way (pixels)
THICK = 13                               # a wall's top
OUT = 114                                # from here on the lawn


K = (0, 0, 0)


def e(cells):
    """An edge between cells, as pixels: cell c lies between e(c) and e(c + 1)."""
    return int(round(cells * C))


def picture(p):
    return p.im if isinstance(p, Pic) else p


def stand(p, im, x, y):
    """In a room's picture: a thing standing at (x, y), the middle of its lower side."""
    im = picture(im)
    p.im.alpha_composite(im.crop((max(0, -int(x - im.width / 2)), max(0, -int(y - im.height)), im.width, im.height)),
                         (max(0, int(x - im.width / 2)), max(0, int(y - im.height)))) if x - im.width / 2 < p.w and y - im.height < p.h and x + im.width / 2 > 0 and y > 0 else None


class Palace(Scenery):
    def rect(self, x0, y0, x1, y1):
        """A mask, from edge to edge (cells)."""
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
        sx, sy = max(0, -x0), max(0, -y0)
        x1, y1 = min(self.w, x0 + im.width), min(self.h, y0 + im.height)
        s = np.asarray(im, np.float32)[sy:y1 - y0, sx:x1 - x0]
        d = self.a[y0 + sy:y1, x0 + sx:x1]
        k = s[..., 3:4] / 255 * m[y0 + sy:y1, x0 + sx:x1, None]
        d[:] = d * (1 - k) + s[..., :3] * k

    def save(self, colors=256):
        """As Scenery.save, but every slice has its own palette, and one that
        spares the small things: of the two colours told apart least (weighed
        by how much there is of them) the rarer goes, until few enough are
        left. Large areas keep their colour exactly, so no seam shows."""
        os.makedirs(ASSETS, exist_ok=True)
        for f in glob.glob(os.path.join(ASSETS, f"{self.z.name}_*.png")):
            os.remove(f)
        whole = np.asarray(self.image())
        out = []
        for i in range(self.z.w // SLICE):
            im = fewer(whole[:, i * SLICE * C:(i + 1) * SLICE * C], colors)
            im.save(os.path.join(ASSETS, f"{self.z.name}_{i}.png"), optimize=True)
            out.append(np.asarray(im.convert("RGB")))
        return Image.fromarray(np.concatenate(out, 1))


def fewer(v, colors):
    """A picture with a palette of its own."""
    v = v.astype(np.uint32) & 0xFE          # neighbours in steps of 2 are one colour
    key = (v[..., 0] << 16) | (v[..., 1] << 8) | v[..., 2]
    u, n = np.unique(key, return_counts=True)
    rgb = np.stack([u >> 16, (u >> 8) & 255, u & 255], 1).astype(np.float32)
    top = np.argsort(-n)[:2400]
    c = rgb[top].astype(np.float32)
    w = n[top].astype(np.float32) ** 0.5
    d = ((c[:, None] - c[None]) ** 2 * np.array((2, 4, 3), np.float32)).sum(2)
    cost = np.minimum(w[:, None], w[None]) * d
    np.fill_diagonal(cost, np.inf)
    left = np.ones(len(c), bool)
    best, near = cost.min(1), cost.argmin(1)
    for _ in range(max(0, len(c) - colors)):
        i = int(best.argmin())
        j = int(near[i])
        i, j = (i, j) if w[i] >= w[j] else (j, i)
        left[j] = False
        cost[j] = cost[:, j] = np.inf
        best[j] = np.inf
        w[i] = (w[i] ** 2 + w[j] ** 2) ** 0.5
        row = np.where(left, np.minimum(w[i], w) * d[i], np.inf)
        row[i] = np.inf
        cost[i] = cost[:, i] = row
        for q in np.nonzero(left & ((near == j) | (near == i)))[0]:
            near[q] = cost[q].argmin()
            best[q] = cost[q, near[q]]
        near[i] = row.argmin()
        best[i] = row[near[i]]
    keep = c[left]
    to = np.empty(len(rgb), np.uint8)
    for a in range(0, len(rgb), 4096):
        to[a:a + 4096] = ((rgb[a:a + 4096, None] - keep[None]) ** 2 * np.array((2, 4, 3), np.float32)).sum(2).argmin(1)
    im = Image.fromarray(to[np.searchsorted(u, key)])
    im.putpalette(keep.astype(np.uint8).tobytes())
    return im


def risen(m, h):
    """The mask and the [h] pixels above it."""
    out = m.copy()
    n = 1
    while n <= h:
        k = min(n, h + 1 - n)
        out |= shift(out, 0, -k)
        n += k
    return out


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


def flags(w, h, c, seed=8, var=0.05, bh=48):
    """Slabs of different lengths, row by row."""
    p = Pic(w, h)
    rng = np.random.default_rng(seed)
    for r in range(h // bh + 1):
        x = -int(rng.integers(0, 60))
        while x < w:
            n = int(rng.integers(44, 100))
            p.d.rectangle([x, r * bh, x + n, r * bh + bh], fill=shade(c, 1 + var * (2 * rng.random() - 1)))
            p.d.line([(x, r * bh), (x, r * bh + bh)], fill=shade(c, 0.84))
            x += n
        p.d.line([(0, r * bh), (w, r * bh)], fill=shade(c, 0.84))
    return p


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

    # ---- the wall at the far end; the notes are counted over its left corner,
    #      which is therefore a dark panel with nothing on it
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
        stand(w, art.window(64, 126, (176, 220, 250), False, (226, 208, 186)), C + x, w.h - 12)
        for k in (-1, 1):
            stand(w, art.dimmed(art.curtain(30, 140, (62, 90, 176), k, (44, 62, 130)), 0.86, art.STALLS), C + x + k * 41, w.h - 6)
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
    put(dark(art.throne(), 0.74), W / 2)
    for x in zone_palace.CANDLES:
        put(dark(art.candelabrum(3)), x)
    put(dark(art.drum(RED, 58), 0.6), 884)
    put(dark(turned(art.lute(0.74), 58)), 962, base + 1)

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


# ---------------------------------------------------------------- the rooms

def rooms(s):
    """Everything around the way, each room in its rectangle, walls between them."""
    s.fill(s.rect(0, 0, OUT, 36), CAP)
    roofs(s)
    crowd = [None if who.startswith("*") else (who, n) for who, n in zone_palace.WAITING]
    make = {
        "range": art.range_room, "bedroom": art.bedroom, "dungeon": art.dungeon, "bath": art.bath, "posters": art.poster_room,
        "smithy": art.smithy, "treasury": art.treasury, "chess": art.chess_room, "waiting": lambda w, h: art.waiting_room(w, h, crowd),
        "maps": art.map_room, "tailor": art.tailor_room, "privy": art.privy, "cards": art.card_room, "porter": art.porter_room,
        "court": court, "mice": mice, "desk": desk, "kitchen": lambda w, h: art.kitchen_wall(w, h),
    }
    for n, (x0, y0, x1, y1) in zone_palace.ROOMS.items():
        s.at(make[n](e(x1) - e(x0), e(y1) - e(y0)), x0, y0)
        s.ring(s.rect(x0, y0, x1, y1), 2)


def roofs(s):
    """What is hardly ever on the screen: tiles."""
    a = (196, 104, 80)
    t = Pic(48, 48)
    t.d.rectangle([0, 0, 48, 48], fill=a)
    for y in (0, 24):
        for x in range(-24 + (y // 24) * 12, 48, 24):
            t.d.chord([x, y - 14, x + 24, y + 22], 0, 180, fill=a, outline=shade(a, 0.72))
    im = np.asarray(t.im.convert("RGB"), np.float32)
    big = np.tile(im, (36, OUT, 1))
    for r in ((0, 0, 30.7, 9), (0, 9, 5, 36), (5, 26.6, 64.7, 36), (97.6, 0, 112.2, 9.05)):
        m = s.rect(*r)
        s.a[:, :OUT * C][m[:, :OUT * C]] = big[m[:, :OUT * C]]
        s.ring(m, 2)


def court(w, h):
    """Under the open sky, inside the walls."""
    f = Pic(w, h)
    f.d.rectangle([0, 0, w, h], fill=(112, 166, 104))
    rng = np.random.default_rng(5)
    for _ in range(26):                      # darker patches, tufts, daisies
        x, y, r = int(rng.integers(0, w)), int(rng.integers(0, h)), int(rng.integers(26, 60))
        f.d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(102, 154, 96))
    for _ in range(170):
        x, y = int(rng.integers(6, w - 6)), int(rng.integers(8, h))
        for d in (-3, 0, 3):
            f.d.line([(x + d, y), (x + d * 1.6, y - 6 + abs(d) // 2)], fill=(74, 124, 74), width=1)
    for _ in range(46):
        x, y = int(rng.integers(6, w - 6)), int(rng.integers(8, h - 6))
        f.disc(x, y, 3, WHITE, None).disc(x, y, 1, GOLD, None)
    for x, y in ((880, 420), (930, 404), (984, 410), (1036, 398)):       # stepping stones to the well
        f.oval(x - 20, y - 11, x + 20, y + 11, (196, 190, 178))
    stand(f, art.stable(212, 128), 118, 418)
    for x, y in ((44, 470), (72, 482), (58, 456)):          # hay
        f.poly([(x - 26, y), (x - 18, y - 22), (x + 4, y - 28), (x + 22, y - 18), (x + 26, y)], STRAW)
        for k in (-12, 0, 11):
            f.line([(x + k, y - 3), (x + k + 4, y - 17)], (190, 156, 76), 2)
    stand(f, art.fig_tree(), 990, 196)
    stand(f, art.well(), 1080, 372)
    for x, y in ((890, 60), (1120, 90), (846, 512), (1112, 500)):
        stand(f, art.potplant((196, 104, 76), (110, 164, 84), 60), x, y)
    return f


def mice(w, h):
    """The other banquet: at the same time, one floor down."""
    p = art.mouse_hall(w, h)
    x0, x1 = 150, w - 170
    for x in range(int(x0) + 30, int(x1), 150):             # candle ends
        p.d.ellipse([x + 62, 4, x + 88, 30], fill=(140, 100, 90))
    cols = ((176, 174, 186), (196, 150, 110), (226, 222, 214), (150, 148, 160))
    n = int((x1 - x0) / 46)
    for k in range(n):
        x = x0 + 26 + k * 46
        if abs(k - n // 2) == 0:
            stand(p, art.mouse_guest(cols[1], True), x, 50)
        elif (k * 5) % 7 != 3:
            stand(p, art.mouse_guest(cols[(k * 3) % 4]), x, 50 + k % 2)
    p.box(x0, 48, x1, 58, (232, 196, 120))                  # a ruler
    for x in range(int(x0) + 6, int(x1), 8):
        p.d.line([(x, 49), (x, 52 + 3 * ((x - x0) // 8 % 5 == 0))], fill=(120, 84, 50))
    for x in range(int(x0) + 14, int(x1), 118):
        p.box(x, 58, x + 34, 71, (206, 90, 84)).box(x + 4, 61, x + 30, 68, (240, 220, 170))      # match boxes
    for k, x in enumerate(range(int(x0) + 60, int(x1) - 20, 92)):
        if k % 3 == 0:
            p.poly([(x - 14, 50), (x + 14, 50), (x + 10, 34)], (250, 210, 90)).disc(x + 3, 45, 2, (226, 178, 60))
        elif k % 3 == 1:
            p.disc(x, 43, 7, (206, 60, 70)).line([(x, 36), (x + 3, 32)], (70, 120, 60), 2)
        else:
            p.box(x - 3, 40, x + 3, 50, WHITE)
    for x in (60, w - 80):                                  # their front doors
        p.d.pieslice([x - 24, 26, x + 24, 116], 180, 360, fill=(48, 34, 40), outline=BLACK)
    return p


def desk(w, h):
    """Where the librarian sits, between two doors."""
    p = art.shelf_wall(w, h)
    p.box(0, h - 14, w, h, (176, 118, 68))
    return p


# ------------------------------------------------------------------ the way

def the_way(s, z):
    """The floors, as exact shapes: the way with the furniture on it filled in."""
    m = s.rect(6, 12, 27, 25) | s.rect(27, 17, 38, 20)
    s.stairs = Bend(s, zone_palace.STAIRS, 33, 3, 50, 22)
    s.terrace = Bend(s, zone_palace.TERRACE, 88, 22, 107, 35)
    wide = zone_palace.WIDE * C
    m |= s.stairs.mask(wide) & s.rect(34, 0, 47.2, 36)
    m |= s.rect(47, 5, 58, 8) | s.rect(58, 3, 76, 13) | s.rect(76, 5, 77, 8) | s.rect(77, 4, 81, 9)
    m |= s.rect(72, 13, 75, 25) | s.rect(75, 16, 78, 19) | s.rect(78, 13, 89, 22)
    m |= s.rect(66, 25, 88, 34) | s.rect(88, 25, 91.4, 28)
    m |= s.terrace.mask(wide) & (s.rect(88.9, 25, 96, 36) | s.rect(96, 19, 120, 36)) & ~s.rect(88, 28, 89.2, 36)
    cx, cy, r = zone_palace.HALL
    xx, yy = s.grid()
    m |= (xx - (cx + 0.5) * C) ** 2 + (yy - (cy + 0.5) * C) ** 2 <= (r * C) ** 2
    m |= s.rect(102, 16, OUT, 19)
    return m


def check_way(s, z, way):
    """Every cell of the way must be painted as way, and no other."""
    c = way[C // 2::C, C // 2::C].copy()
    for x0, y0, x1, y1 in zone_palace.ISLES:
        c[y0:y1 + 1, x0:x1 + 1] = False
    g = z.g == 1
    c[:, OUT:] = g[:, OUT:]
    for y, x in zip(*np.nonzero(c != g)):
        print("painted" if c[y, x] else "NOT PAINTED", x, y)


def carpet(b, lo, hi, half=46):
    """A red runner along a bend."""
    m = (b.along > lo) & (b.along < hi) & (b.far < 140)
    k = np.abs(b.beside)
    b.paint(m & (k < half + 6), K)
    b.paint(m & (k < half + 4), GOLD)
    b.paint(m & (k < half - 2), (150, 30, 48))
    b.paint(m & (k < half - 4), (206, 52, 60))


def floors(s, way):
    s.fill(way, MARBLE)
    s.through(way & s.rect(27, 16, 58, 20), inlaid(31 * C, 4 * C, MARBLE, (226, 200, 160), MARBLE2), 27, 16)

    # the gallery's runner goes on up the stairs
    b = s.stairs
    x0, y0, x1, y1 = b.box
    on = way[y0:y1, x0:x1]
    lo, hi, n = 40, b.length - 96, 27
    st = ((b.along - lo) // n).astype(int)
    f = (b.along - lo) % n
    steps = on & (b.along > lo) & (b.along < hi)
    col = np.where((st % 2 == 0)[..., None], np.array(MARBLE, np.float32), np.array((236, 224, 200), np.float32))
    b.paint(steps, col)
    y = 18.5 * C
    for h, c in ((52, K), (50, GOLD), (44, (150, 30, 48)), (42, (206, 52, 60))):
        s.a[int(y - h):int(y + h), 28 * C + 4:e(34.5) + 2] = c
    carpet(b, -6, b.length - 14)
    b.paint(steps & (f > n - 7), b.s.a[y0:y1, x0:x1] * 0.86)
    b.paint(steps & (f < 2.2), (70, 40, 44))
    # its end, with a fringe
    ex = e(49.5) - 14
    for yy in range(int(6.5 * C) - 48, int(6.5 * C) + 48, 8):
        s.a[yy:yy + 3, ex:ex + 12] = GOLD

    s.through(way & s.rect(48.6, 5, 58, 8), inlaid(10 * C, 3 * C, MARBLE, (226, 200, 160), MARBLE2), 48, 5)
    s.through(way & (s.rect(58, 3, 76, 13) | s.rect(76, 4, 81, 9)), tiles(23 * C, 10 * C, (252, 252, 248), (210, 234, 226)), 58, 3)
    s.through(way & s.rect(72, 13, 75, 25), inlaid(3 * C, 12 * C, MARBLE, (150, 180, 214), MARBLE2), 72, 13)
    s.through(way & (s.rect(75, 16, 78, 19) | s.rect(78, 13, 89, 22)), boards(14 * C, 9 * C, (238, 208, 156)), 75, 13)
    s.through(way & s.rect(66, 25, 89, 34), inlaid(23 * C, 9 * C, (238, 242, 250), (140, 166, 214), (214, 222, 236)), 66, 25)
    s.through(way & s.rect(89, 24, 106, 34), flags(17 * C, 10 * C, (246, 228, 190)), 89, 24)

    # the round hall: a sun
    cx, cy, r = zone_palace.HALL
    R = int((r + 0.2) * C)
    p = Pic(2 * R + 1, 2 * R + 1)
    p.d.ellipse([0, 0, 2 * R, 2 * R], fill=(250, 240, 220))
    for q, c in ((R - 14, (226, 170, 110)), (R - 24, (250, 240, 220)), (R - 30, (150, 186, 214)), (R - 36, (250, 240, 220))):
        p.d.ellipse([R - q, R - q, R + q, R + q], fill=c)
    for k, (rr, ri, c) in enumerate(((R - 44, 150, (240, 214, 160)), (R - 86, 140, (246, 226, 180)))):
        p.d.polygon([(R + (rr if i % 2 == 0 else ri) * math.sin(math.pi * (i + k) / 12), R - (rr if i % 2 == 0 else ri) * math.cos(math.pi * (i + k) / 12)) for i in range(24)], fill=c)
    s.through(way & s.rect(94, 9, 109.6, 23.4), p, cx + 0.5 - R / C, cy + 0.5 - R / C)
    s.through(way & s.rect(109.2, 16, OUT, 19), flags(5 * C, 3 * C, (238, 224, 196), 3), 109, 16)


def isles(s, way):
    """Furniture on the way: solid things with a shadow, no floor around their feet."""
    def lay(p, k, dy=7):
        x0, y0, x1, y1 = zone_palace.ISLES[k]
        if dy:
            s.a[e(y0) + dy:e(y1 + 1) + dy, e(x0) + 4:e(x1 + 1) + 6] *= 0.80
        s.at(p, x0, y0)
        return x0, y0
    # two plinths the guards sleep on
    for k in (0, 1):
        q = Pic(3 * C, C)
        q.box(0, 0, 3 * C - 1, C - 1, (186, 150, 140)).box(0, 0, 3 * C - 1, C - 10, (214, 180, 166))
        q.d.rectangle([5, 5, 3 * C - 6, C - 15], outline=(186, 150, 140))
        lay(q, k)
    lay(art.work_table(5 * C, 4 * C), 2)
    lay(art.bread_oven(3 * C, 3 * C), 3, 0)
    lay(art.reading_table(4 * C, C, "worm"), 4)
    lay(art.reading_table(4 * C, C, "sleep"), 5)
    lay(art.king_table(11 * C, 3 * C, zone_palace.GUESTS), 6)
    lay(art.carousel_floor(4 * C, 3 * C), 7)
    for x, y in ((108.52, 15.9), (108.34, 20.72)):          # two palms beside the great door
        s.shadow(x - 0.5, y - 0.56, 0.42, 0.15, 0.22)
        s.feet(art.palm(), x, y)


def faces(s, way, face):
    """The walls' fronts above the way, and what hangs on them."""
    def fill(r, wall, stripe=None, skirting=None):
        m = face & s.rect(*r)
        s.fill(m, wall)
        if stripe:
            xx = s.grid()[0]
            s.fill(m & (xx % 24 < 12), stripe)
        low = m & shift(way, 0, -7)
        s.fill(low, skirting or shade(wall, 0.72))
    top = np.where(way.any(0), way.argmax(0), 0)

    # the gallery and the stairs: royal blue, and him, him, him
    fill((27, 0, 57.8, 20), (92, 118, 184), (100, 127, 194), (222, 168, 62))
    for k, n in enumerate(("baby", "boy", "king", "spear", "horse", "back")):
        s.paste(art.portrait(n), e(28.56) + k * 45, e(17) - 28)
    for x in (35.3, 38.6, 43.9, 48.6, 54.6):
        y = top[e(x)] if x < 47 else e(5)
        s.paste(art.wall_torch(), e(x), y - 26)
        s.torches = getattr(s, "torches", []) + [(x, round(y / C, 2))]
    # the kitchen's far side is a room of its own; the pantry's shelves
    fill((75.8, 3, 77, 6), (176, 118, 68), None, (120, 78, 46))              # a beam over the pantry's door
    s.through(face & s.rect(76.9, 2.9, 81, 4), art.dimmed(art.pantry_wall(4 * C + 4, FACE), 0.8, (60, 50, 60)), 77 - 2 / C, 4 - FACE / C)
    # books
    s.through(face & s.rect(75, 14.9, 78, 16), art.dimmed(art.shelf_wall(3 * C, FACE), 0.76, (56, 40, 50)), 75, 16 - FACE / C)
    s.through(face & s.rect(77.9, 11.9, 89, 13), art.dimmed(art.shelf_wall(11 * C + 4, FACE), 0.76, (56, 40, 50)), 78 - 2 / C, 13 - FACE / C)
    # the hall
    fill((66, 23, 72, 25), (74, 96, 160), (82, 105, 170), (222, 168, 62))
    m = face & s.rect(88.9, 23, 101, 32)
    s.fill(m, s.bricks((176, 178, 196), 32, 16, 0.84, 0.04))
    s.fill(m & shift(way, 0, -5), (140, 142, 164))
    rng = np.random.default_rng(6)
    for x in (90.2, 92.6, 95.2, 97.4, 99.6):                # ivy
        y = top_from(way, e(x), e(24))
        q = Pic(56, 54)
        for _ in range(30):
            u = 28 + (rng.random() - 0.5) * 46
            v = rng.random() * (46 - abs(u - 28) * 1.3)
            q.disc(u, max(4, v), 4, ((84, 146, 84), (104, 168, 96), (70, 128, 76))[int(rng.integers(0, 3))], (50, 92, 58))
        s.through(m, q, x - 28 / C, y / C - FACE / C - 2 / C)
    # the round hall: pillars and banners
    fill((94, 9, 114, 24), (226, 160, 130), (232, 170, 140), (222, 168, 62))
    for k in range(7):
        x = 97.6 + k * 1.8
        y = top[e(x)]
        s.a[y - FACE:y, e(x) - 8:e(x) + 8] = 0
        s.a[y - FACE:y, e(x) - 7:e(x) + 7] = (250, 244, 232)
        s.a[y - FACE:y, e(x) + 2:e(x) + 4] = (222, 212, 196)
        if k < 6:
            x += 0.9
            y = top[e(x)]
            q = Pic(26, 36)
            c = ((206, 60, 74), (80, 120, 200))[k % 2]
            q.poly([(2, 1), (23, 1), (23, 33), (12, 25), (2, 33)], c)
            q.poly([(7, 18), (6, 8), (10, 12), (12, 6), (15, 12), (19, 8), (18, 18)], GOLD)
            s.paste(q, e(x), y - FACE + 20)


def top_from(way, x, y):
    """Where, from [y] down, the way begins in a column of pixels."""
    return y + int(way[y:, x].argmax())


def hall_wall(s):
    """Between the library and the hall: a wall high enough for Goliath."""
    x0, y0, x1, y1 = 75.27, 22.27, 88.9, 25
    w, h = e(x1) - e(x0), e(y1) - e(y0)
    p = Pic(w, h)
    p.d.rectangle([0, 0, w, h], fill=(74, 96, 160))
    for x in range(0, w, 24):
        p.d.rectangle([x, 0, x + 11, h], fill=(82, 105, 170))
    p.d.rectangle([0, h - 9, w, h], fill=(222, 168, 62))
    p.d.line([(0, h - 10), (w, h - 10)], fill=BLACK)
    p.d.line([(0, 9), (w, 9)], fill=BLACK, width=5)
    p.d.line([(0, 9), (w, 9)], fill=(222, 168, 62), width=3)
    stand(p, art.dimmed(art.tapestry(592, 100), 0.82, (74, 70, 110)), w / 2, h - 16)      # wool, not paint: and Saul stands before it
    s.at(p, x0, y0)
    s.ring(s.rect(x0, y0, x1, y1), 2)


def great_wall(s):
    """The palace ends here: a wall from top to bottom, two towers at the gate."""
    x0, x1 = e(112.2), e(OUT)
    way = e(16) - 3, e(19) + 3
    c, d = (204, 190, 172), (160, 144, 130)
    for y0, y1 in ((0, way[0]), (way[1], s.h)):
        s.a[y0:y1, x0:x1] = c
        for y in range(y0 - y0 % 24, y1, 24):
            a, b = max(y, y0), min(y + 1, y1)
            s.a[a:b, x0:x1] = d
            m = x0 + 24 + (y // 24 % 2) * 22
            s.a[max(y, y0):min(y + 24, y1), m:m + 1] = d
        for x, sgn in ((x0, 1), (x1 - 16, -1)):             # battlements on either side
            for y in range(y0 - y0 % 48, y1, 48):
                a, b = max(y + 4, y0), min(y + 32, y1)
                if b > a:
                    s.a[a:b, x:x + 16] = 0
                    s.a[a + 1:b - 1, x + 1:x + 15] = (232, 220, 202)
        s.a[y0:y1, x0 - 2:x0] = 0
        s.a[y0:y1, x1 - 1:x1 + 1] = 0
    for y in (14.75, 20.25):                                # the towers, from above
        q = Pic(132, 132)
        q.disc(66, 66, 62, (204, 190, 172))
        for k in range(12):
            t = math.radians(30 * k + 15)
            u = turned(Pic(20, 14).box(0, 0, 19, 13, (232, 220, 202)), 30 * k + 105)
            q.im.alpha_composite(u, (int(66 + 54 * math.cos(t) - u.width / 2), int(66 + 54 * math.sin(t) - u.height / 2)))
        q.disc(66, 66, 42, (176, 160, 146)).disc(66, 66, 36, (190, 174, 158))
        q.poly(star_points(66, 66, 24, 12, 6), (214, 200, 182), (150, 134, 122))
        s.paste(q, e(113.1), e(y))


def lawn(s):
    """The first grass: beds, a cypress or two, the sentry's box."""
    def tree(x, y):
        s.shadow(x - 0.4, y - 0.4, 0.62, 0.3)
        q = Pic(44, 92)
        q.box(19, 76, 25, 90, DARKWOOD)
        q.poly([(22, 1), (34, 24), (40, 58), (33, 78), (11, 78), (4, 58), (10, 24)], (78, 140, 78))
        for a, b in ((16, 30), (26, 44), (14, 56), (28, 66), (22, 18)):
            q.line([(a, b), (a + 5, b + 7)], (58, 114, 62), 2)
        s.feet(q, x, y)
    for x, y in ((115.2, 4), (115, 8.4), (115.2, 27), (115.6, 32.6), (117.2, 6.4), (117.4, 30)):
        tree(x, y)
    s.paste(art.flower_bed(132, ((230, 80, 90), WHITE, (250, 200, 80)), 1), e(116.3), e(12.3))
    s.paste(art.flower_bed(132, ((250, 200, 80), (170, 110, 210), WHITE), 2), e(116.3), e(24.2))
    s.feet(art.crown_bush(), 116.3, 22.3)
    s.feet(art.crown_bush(), 117, 10.9)


def paint(z):
    s = Palace(z, CAP)
    out = s.rect(OUT, 0, z.w, 36)
    s.grass(out, 0.10)
    far = music_room(s)
    board = s.a[12 * C:25 * C, 6 * C:27 * C].copy()
    rooms(s)
    way = the_way(s, z)
    check_way(s, z, way)

    whole = risen(way & ~s.rect(6, 0, 27, 36), FACE) | s.rect(6, 12, 27, 25)
    whole &= ~out & ~s.rect(27, 0, 28, 17)
    whole &= way | ~s.rect(104.5, 23.2, 112, 36)            # an edge that leans to the left shows no front
    kitchen = s.rect(58, 1, 76, 3)                          # its far side is painted as a room
    wall = dilate(whole, THICK) & ~whole & ~out & ~kitchen
    # no slivers of floor between two walls
    wall |= (s.rect(76, 1.6, 77, 4) | s.rect(76, 8, 77, 9.3) | s.rect(32.9, 15.1, 34, 16.4)) & ~whole & ~kitchen
    face = whole & ~way
    s.fill(wall, CAP)
    faces(s, way, face & ~kitchen)
    floors(s, way)
    s.a[12 * C:25 * C, 6 * C:27 * C] = board
    s.drop(face, way, 0, 8, 0.16)
    s.ring(whole | wall | kitchen, 2)
    s.ring(whole | kitchen, 2)
    kitchen_side(s)
    hall_wall(s)
    s.ring(way & ~out, 3)
    isles(s, way)
    music_props(s, far)
    box_of_courtiers(s, 9, 15.68, 10.85, 15.6, UPPER)
    box_of_courtiers(s, 20.38, 27, 20.5, 25.72, LOWER)
    great_wall(s)
    lawn(s)
    walk = up(z.g == 1) & out
    s.ring(walk, 3)
    s.fill(walk, s.bricks((214, 200, 170), 48, 24, 0.80, 0.05))
    return s


def kitchen_side(s):
    """The counter between the cooks and the way."""
    items = [(34, "veg"), (180, "fish"), (246, "pie"), (400, "loaf"), (462, "loaf"), (524, "loaf"), (590, "cheese"), (716, "cake"), (778, "jug"), (832, "ham")]
    c = art.counter(18 * C, items)
    s.at(c, 58, 3 - (c.h + 2) / C)


if __name__ == "__main__":
    s = paint(zone_palace.build())
    if "raw" in sys.argv:                # only a look: not saved
        im = s.image()
    else:
        im = s.save()
        print("torches", [(x, float(y)) for x, y in s.torches])
    if len(sys.argv) > 1:
        im.save(sys.argv[1])
