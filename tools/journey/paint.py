"""Paints a zone's scenery: one picture as wide as the zone, 48 pixels to a
cell, in the original's manner: flat colours, black outlines, a little
pattern. Shared tools; each zone has its own painter (paint_<zone>.py)."""
import glob
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from sprites import BLACK, Pic, shade
from worldlib import ASSETS, FLOOR, GAP, H, SOLID

C = 48
SLICE = 20                      # columns in one background picture (Scene.SLICE)

# The grounds. A zone starts with its own ground (gardens grass, desert sand,
# sea water, sky the day's blue), and its last columns turn into the next one's.
GRASS = (126, 186, 92)
SAND = (236, 208, 146)
SEA = (58, 140, 206)
SKY = (122, 182, 236)
NIGHT = (22, 20, 58)


def up(cells):
    """A cell mask as pixels."""
    return np.repeat(np.repeat(cells, C, 0), C, 1)


def blur(mask, r):
    im = Image.fromarray((mask * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), dtype=np.float32) / 255


def smooth(cells, r=10, wobble=0.0, seed=1, grow=0.0):
    """A cell mask as pixels with rounded corners ([r] pixels), a [wobble]
    for natural edges, and grown outwards by about [grow] pixels."""
    # pad, so that a path running off the picture keeps its width there
    p = np.pad(cells, 2, mode="edge")
    b = blur(up(p), r)[2 * C:-2 * C, 2 * C:-2 * C]
    t = 0.5 - 0.40 * grow / max(1.0, r)
    if wobble:
        t = t + wobble * (noise(b.shape, 40, seed) - 0.5)
    return b > t


def noise(shape, scale, seed=1, octaves=2):
    """Smooth noise 0..1 with features about [scale] pixels big."""
    rng = np.random.default_rng(seed)
    out = np.zeros(shape, np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        s = max(2, int(scale / 2 ** o))
        g = rng.random((shape[0] // s + 3, shape[1] // s + 3)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize(((shape[1] // s + 3) * s, (shape[0] // s + 3) * s), Image.BICUBIC)
        out += amp * np.asarray(im, np.float32)[:shape[0], :shape[1]] / 255
        total += amp
        amp *= 0.5
    return out / total


def dilate(m, k):
    """The mask grown by [k] pixels on every side (square corners)."""
    if k <= 0:
        return m.copy()
    out = m
    for ax in (0, 1):
        # a running "any" over 2k+1 pixels, by doubling
        cur = np.concatenate([out, np.zeros_like(out[:k] if ax == 0 else out[:, :k])], ax)
        n = 1
        while n < 2 * k + 1:
            s = min(n, 2 * k + 1 - n)
            new = cur.copy()
            if ax == 0:
                new[s:] |= cur[:-s]
            else:
                new[:, s:] |= cur[:, :-s]
            cur = new
            n += s
        out = cur[k:] if ax == 0 else cur[:, k:]
    return out


def shift(m, dx, dy):
    out = np.zeros_like(m)
    h, w = m.shape
    out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = m[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return out


def fewer(v, colors):
    """The picture (an array) with a palette of its own. Of the two colours
    told apart least (weighed by how much there is of them) the rarer goes,
    until few enough are left: what is there in plenty keeps its exact
    colour, and a small thing its own."""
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


class Scenery:
    def __init__(self, zone, base):
        self.z = zone
        self.w, self.h = zone.w * C, zone.h * C
        self.a = np.zeros((self.h, self.w, 3), np.float32)
        self.a[:] = base
        self.rng = np.random.default_rng(len(zone.name) * 7 + 3)
        self.taken = np.zeros((zone.h, zone.w), bool)     # cells a prop stands on
        self._grid = None

    # ------------------------------------------------------------ surfaces

    def fill(self, m, color):
        """Paint a mask: with a colour, or with a picture of the same size."""
        color = np.asarray(color, np.float32)
        self.a[m] = color[m] if color.ndim == 3 else color

    def tint(self, m, color, k):
        c = np.asarray(color, np.float32)
        self.a[m] = self.a[m] * (1 - k) + c * k

    def ring(self, m, width, color=(0, 0, 0)):
        """A line of [width] pixels around a mask."""
        self.a[dilate(m, width) & ~m] = color

    def rim(self, m, width, color, k=1.0):
        """A line of [width] pixels just inside a mask."""
        inner = ~dilate(~m, width)
        self.tint(m & ~inner, color, k)

    def drop(self, m, onto, dx, dy, k=0.35):
        """The shadow of mask [m] cast on [onto]."""
        s = onto & shift(m, dx, dy) & ~m
        self.a[s] *= 1 - k

    def grid(self):
        """The pixels' x and y."""
        if self._grid is None:
            yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.int32)
            self._grid = xx, yy
        return self._grid

    def checker(self, c1, c2, size=48, line=None):
        c1, c2 = np.array(c1, np.float32), np.array(c2, np.float32)
        k = (np.arange(self.w) // size % 2 == 0)[:, None]
        rows = [np.where(k, c1, c2), np.where(k, c2, c1)]
        out = np.empty((self.h, self.w, 3), np.float32)
        for r in range((self.h + size - 1) // size):
            out[r * size:(r + 1) * size] = rows[r % 2]
        if line is not None:
            out[::size] = line
            out[:, ::size] = line
        return out

    def bricks(self, c, bw=32, bh=16, dark=0.8, var=0.06):
        # row by row of bricks: two kinds of rows, each brick with its own shade
        c = np.array(c, np.float32)
        out = np.empty((self.h, self.w, 3), np.float32)
        rnd = np.random.default_rng(3).random((self.h // bh + 2, self.w // bw + 3))
        for r in range((self.h + bh - 1) // bh):
            x = np.arange(self.w) + (r % 2) * (bw // 2)
            line = c * (1 + var * (2 * rnd[r, x // bw] - 1))[:, None]
            line[x % bw == 0] = c * dark
            out[r * bh:(r + 1) * bh] = line
            out[r * bh] = c * dark
        return out

    # --------------------------------------------------------------- props

    def paste(self, im, x, y):
        """A picture (RGBA) centred on pixel (x, y)."""
        im = im.im if isinstance(im, Pic) else im
        w, h = im.size
        x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
        sx0, sy0 = max(0, -x0), max(0, -y0)
        sx1, sy1 = min(w, self.w - x0), min(h, self.h - y0)
        if sx1 <= sx0 or sy1 <= sy0:
            return
        s = np.asarray(im, np.float32)[sy0:sy1, sx0:sx1]
        d = self.a[y0 + sy0:y0 + sy1, x0 + sx0:x0 + sx1]
        k = s[..., 3:4] / 255
        d[:] = d * (1 - k) + s[..., :3] * k

    def cell(self, im, cx, cy):
        """A picture centred on a cell."""
        self.paste(im, (cx + 0.5) * C, (cy + 0.5) * C)

    def shadow(self, cx, cy, rx, ry, k=0.28):
        """A round shadow on the ground (cells)."""
        x, y = (cx + 0.5) * C, (cy + 0.5) * C
        x0, x1 = int(max(0, x - rx * C)), int(min(self.w, x + rx * C))
        y0, y1 = int(max(0, y - ry * C)), int(min(self.h, y + ry * C))
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1]
        m = ((xx - x) / (rx * C)) ** 2 + ((yy - y) / (ry * C)) ** 2 <= 1
        self.a[y0:y1, x0:x1][m] *= 1 - k

    def free(self, x0, y0, x1, y1, gap=0, kinds=(SOLID,)):
        """No path within [gap] cells of the rectangle, and nothing on it."""
        g = self.z.g
        a0, b0 = max(0, x0 - gap), max(0, y0 - gap)
        a1, b1 = min(self.z.w - 1, x1 + gap), min(self.z.h - 1, y1 + gap)
        if x0 < 0 or y0 < 0 or x1 >= self.z.w or y1 >= self.z.h:
            return False
        if (g[b0:b1 + 1, a0:a1 + 1] == FLOOR).any():
            return False
        if not np.isin(g[y0:y1 + 1, x0:x1 + 1], kinds).all():
            return False
        return not self.taken[y0:y1 + 1, x0:x1 + 1].any()

    def take(self, x0, y0, x1, y1):
        self.taken[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = True

    def scatter(self, make, n, size=(1, 1), gap=1, kinds=(SOLID,), where=None, shadow=0.0, tries=60, jitter=0.0):
        """Puts [n] props ([make](rng) gives a picture) on free places."""
        put = 0
        for _ in range(n):
            for _ in range(tries):
                x = int(self.rng.integers(0, self.z.w - size[0] + 1))
                y = int(self.rng.integers(0, self.z.h - size[1] + 1))
                if where is not None and not where(x, y):
                    continue
                if not self.free(x, y, x + size[0] - 1, y + size[1] - 1, gap, kinds):
                    continue
                self.take(x, y, x + size[0] - 1, y + size[1] - 1)
                cx = x + (size[0] - 1) / 2 + (self.rng.random() - 0.5) * jitter
                cy = y + (size[1] - 1) / 2 + (self.rng.random() - 0.5) * jitter
                if shadow:
                    self.shadow(cx + 0.12, cy + 0.16, size[0] * shadow, size[1] * shadow)
                self.cell(make(self.rng), cx, cy)
                put += 1
                break
        return put

    # ------------------------------------------------------------- grounds

    def grass(self, m, flowers=0.0, seed=4):
        """Grass with tufts, and [flowers] per cell."""
        self.fill(m, GRASS)
        k = noise(m.shape, 150, seed) > 0.58
        self.tint(m & k, (110, 170, 80), 0.55)
        rng = np.random.default_rng(seed)
        n = int(self.z.w * self.z.h * 1.1)
        for x, y in zip(rng.integers(6, self.w - 6, n), rng.integers(6, self.h - 6, n)):
            if m[y, x] and m[y - 4, x - 4] and m[y - 4, x + 4]:
                c = (84, 146, 62)
                for dx, h in ((-3, 4), (0, 7), (3, 5)):
                    self.a[y - h:y, x + dx] = c
        n = int(self.z.w * self.z.h * flowers)
        cols = [(255, 255, 255), (250, 214, 60), (240, 110, 130), (150, 120, 230)]
        for x, y in zip(rng.integers(6, self.w - 6, n), rng.integers(6, self.h - 6, n)):
            if m[y - 3:y + 4, x - 3:x + 4].all():
                c = cols[int(rng.integers(0, len(cols)))]
                self.a[y - 3:y + 4, x - 1:x + 2] = c
                self.a[y - 1:y + 2, x - 3:x + 4] = c
                self.a[y - 1:y + 2, x - 1:x + 2] = (240, 170, 40)

    # -------------------------------------------------------------- output

    def image(self):
        return Image.fromarray(np.clip(self.a, 0, 255).astype(np.uint8))

    def save(self, colors=256):
        """Writes the slices, each with a palette of its own (large areas keep
        their colour exactly, so no seam shows), and returns the whole picture."""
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
