"""The desert's own sprites: what moves in the scenery (decor), and Saul asleep."""
import math

import numpy as np
from PIL import Image

import sprites as base
from sprites import BLACK, Pic, shade

FUR = (206, 156, 92)            # camels, as the one Saul rides
CLEAR = (0, 0, 0, 0)


def turned(pic, deg):
    """The picture turned by [deg] clockwise, without blurring its lines."""
    im = pic.im if isinstance(pic, Pic) else pic
    return im.rotate(-deg, Image.NEAREST, expand=True)


def curve(p0, p1, p2, n=10):
    """Points on a bent line from p0 to p2, pulled towards p1."""
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]))
    return out


def ribbon(pts, widths):
    """The outline of a line with a width at each point (a leaf, a horn, a tail)."""
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy) or 1
        w = widths[i] / 2
        left.append((x - dy / n * w, y + dx / n * w))
        right.append((x + dy / n * w, y - dx / n * w))
    return left + right[::-1]


# ------------------------------------------------------------------- plants

def palm(size=70, n=9, turn=0.0, seed=1):
    """A date palm from above, [size] pixels from its heart to a leaf's tip."""
    rng = np.random.default_rng(seed)
    q = 2 * size + 8
    p = Pic(q, q)
    c = q / 2
    order = list(range(0, n, 2)) + list(range(1, n, 2))
    for k, i in enumerate(order):
        a = turn + i * 2 * math.pi / n + rng.uniform(-0.1, 0.1)
        r = size * rng.uniform(0.88, 1.0)
        g = (64, 146, 70) if k < (n + 1) // 2 else (92, 176, 80)
        tip = (c + r * math.cos(a), c + r * math.sin(a))
        mid = (c + 0.55 * r * math.cos(a - 0.20), c + 0.55 * r * math.sin(a - 0.20))
        line = curve((c, c), mid, tip, 12)
        w = [3 + 19 * math.sin(math.pi * min(1, (j / 12) ** 0.8)) ** 0.8 for j in range(13)]
        w[-1] = 1
        edge = ribbon(line, w)
        # teeth along both edges
        m = len(edge) // 2
        jag = []
        for j, (x, y) in enumerate(edge):
            jag.append((x, y))
            if 1 < j % (m + 1) < m - 1 and j + 1 < len(edge):
                x2, y2 = edge[j + 1]
                l = line[min(12, j if j <= m else len(edge) - 1 - j)]
                jag.append(((x + x2) / 2 * 0.72 + l[0] * 0.28, (y + y2) / 2 * 0.72 + l[1] * 0.28))
        p.poly(jag, g)
        p.line(line, shade(g, 0.72))
    for a in (0.6, 2.4, 4.4):
        p.disc(c + 9 * math.cos(a), c + 9 * math.sin(a), 5, (226, 138, 44))
    p.disc(c, c, 6, (150, 104, 60))
    return p


def weed(seed=3):
    """Tumbleweed."""
    p = Pic(46, 46)
    rng = np.random.default_rng(seed)
    p.disc(22, 22, 17, (186, 142, 84, 110), None)
    for i in range(26):
        a, b = rng.uniform(0, 2 * math.pi, 2)
        r = rng.uniform(13, 20)
        c = [(120, 82, 44), (150, 108, 60), (98, 66, 38)][i % 3]
        p.line(curve((22 + r * math.cos(a), 22 + r * math.sin(a)), (22 + rng.uniform(-9, 9), 22 + rng.uniform(-9, 9)),
                     (22 + r * math.cos(b), 22 + r * math.sin(b)), 7), c)
    return p


# ------------------------------------------------------------------ animals

def camel(step=0, cloth=(47, 107, 190), saddle=True):
    """A camel lying down, from above, facing up."""
    p = Pic(64, 104)
    dark = shade(FUR, 0.82)
    for x, y in ((14, 48), (48, 48), (13, 76), (49, 76)):       # knees
        p.oval(x - 6, y - 8, x + 7, y + 8, dark)
    p.line(curve((31, 88), (36, 96), (33, 102), 6), BLACK, 3)
    p.oval(14, 34, 49, 92, FUR)
    s = [-1, 1, 0][step]
    p.poly(ribbon([(31, 48), (31, 36), (31 + s, 24), (31 + 2 * s, 14)], [19, 15, 12, 12]), FUR)
    p.oval(22 + 2 * s, 2, 41 + 2 * s, 24, FUR)
    p.oval(26 + 2 * s, 0, 37 + 2 * s, 9, shade(FUR, 1.35))
    p.dot(29 + 2 * s, 4, BLACK).dot(34 + 2 * s, 4, BLACK)
    p.oval(20 + 2 * s, 17, 25 + 2 * s, 23, dark).oval(38 + 2 * s, 17, 43 + 2 * s, 23, dark)
    p.line([(25 + 2 * s, 12), (27 + 2 * s, 14)], BLACK, 2).line([(36 + 2 * s, 14), (38 + 2 * s, 12)], BLACK, 2)
    if saddle:
        p.box(12, 50, 51, 78, cloth)
        for y in (54, 74):
            p.line([(14, y), (49, y)], (250, 214, 90), 2)
        for x in range(16, 50, 6):
            p.line([(x, 79), (x, 83)], (250, 214, 90), 2)
    p.oval(22, 55, 41, 74, shade(FUR, 1.18))
    p.oval(26, 58, 36, 66, shade(FUR, 1.45), None)
    return p


def leg(p, x, y, h, c, foot=(50, 36, 30), w=5):
    p.box(x, y, x + w, y + h, c)
    p.d.rectangle([x + 1, y + h - 3, x + w - 1, y + h - 1], fill=foot)


def goat(step=0, c=(66, 56, 62)):
    """One of the Bedouins' black goats, from the side, facing left."""
    p = Pic(64, 58)
    p.oval(12, 47, 58, 56, (0, 0, 0, 50), None)
    pale = (236, 226, 208)
    for x in (24, 48):                              # the legs behind
        leg(p, x, 32, 18, shade(c, 0.7))
    p.line([(55, 24), (60, 18 if step else 22)], BLACK, 5).line([(55, 24), (59, 18 if step else 22)], c, 3)
    p.oval(17, 18, 57, 41, c)
    p.d.pieslice([33, 16, 53, 34], 200, 350, fill=pale)          # a white patch
    p.oval(17, 18, 57, 41, None)
    for x in (18, 42):
        leg(p, x, 34, 18, c)
    for x in (22, 29, 36):                          # shaggy
        p.line([(x, 39), (x - 2, 44)], shade(c, 0.6), 2)
    y = 20 if step else 2                           # now and then it takes a bite
    p.poly([(16, 34), (27, 22), (19, 12 + y * 0.8), (9, 16 + y)], c)
    p.poly([(4, 19 + y), (2, 14 + y), (12, 7 + y), (20, 9 + y), (20, 17 + y), (10, 22 + y)], shade(c, 1.15))
    p.line([(17, 9 + y), (21, 1 + y), (28, 1 + y)], BLACK, 5).line([(17, 9 + y), (21, 1 + y), (27, 1 + y)], (190, 174, 146), 3)
    p.poly([(16, 11 + y), (25, 15 + y), (23, 20 + y), (17, 15 + y)], pale)
    p.line([(5, 20 + y), (6, 25 + y)], pale, 2)
    p.dot(10, 13 + y, (250, 214, 60)).dot(11, 13 + y, BLACK)
    if step:
        p.line([(1, 41), (5, 38)], (110, 150, 60), 2).line([(3, 44), (7, 40)], (110, 150, 60), 2)
    return p


def ibex(step=0):
    """An ibex on its rock, from the side, facing left: all horns."""
    p = Pic(84, 84)
    c = (190, 138, 88)
    pale = (244, 230, 204)
    dark = (84, 58, 44)
    p.oval(16, 72, 74, 82, (0, 0, 0, 50), None)
    for x in (32, 62):
        leg(p, x, 50, 26, shade(c, 0.72), dark)
    k = [0, 0, 3, 0][step % 4]
    p.line([(70, 40), (76, 36 - k)], BLACK, 6).line([(70, 40), (75, 36 - k)], dark, 4)
    p.oval(22, 32, 72, 60, c)
    p.d.pieslice([26, 38, 68, 60], 20, 160, fill=pale)
    p.oval(22, 32, 72, 60, None)
    for x in (24, 55):
        leg(p, x, 52, 25, c, dark, 6)
        p.d.rectangle([x + 1, 60, x + 5, 64], fill=dark)
    y = [0, 1, 1, 0][step % 4]
    p.poly([(21, 50), (39, 36), (31, 20 + y), (19, 24 + y)], c)
    # the horns: a great bow back over the shoulders, with ridges
    for dx, sh in ((5, 0.72), (0, 1.0)):
        a = curve((22 + dx, 17 + y), (34 + dx, -12 + y), (56 + dx * 0.6, 24 + y), 16)
        w = [9 - 6.5 * j / 16 for j in range(17)]
        e = ribbon(a, w)
        p.poly(e, shade((136, 108, 80), sh))
        for j in range(2, 14, 2):
            p.line([e[j], e[len(e) - 1 - j]], (74, 54, 42), 2)
    p.poly([(4, 29 + y), (3, 24 + y), (16, 14 + y), (29, 15 + y), (31, 26 + y), (16, 34 + y)], shade(c, 1.08))
    p.poly([(4, 29 + y), (3, 24 + y), (9, 20 + y), (12, 32 + y)], pale, None)
    p.line([(4, 29 + y), (3, 24 + y), (16, 14 + y)], BLACK)
    ear = [(27, 19), (38, 15), (36, 23)] if step % 4 != 1 else [(27, 19), (38, 21), (34, 26)]
    p.poly([(a, b + y) for a, b in ear], shade(c, 0.86))
    p.line([(12, 33 + y), (11, 43 + y)], dark, 4)       # the beard
    p.dot(16, 21 + y, BLACK).dot(17, 21 + y, BLACK).dot(16, 22 + y, BLACK)
    p.dot(4, 25 + y, BLACK)
    return p


def hyrax(step=0):
    """A rock hyrax: a loaf with a face."""
    p = Pic(46, 38)
    c = (160, 118, 80)
    p.oval(3, 27, 43, 36, (0, 0, 0, 50), None)
    p.oval(9, 8, 42, 34, c)
    p.d.arc([15, 12, 40, 32], 250, 20, fill=shade(c, 0.72), width=2)
    p.oval(9, 8, 42, 34, None)
    y = -2 if step else 0
    p.disc(21, 9 + y, 4, shade(c, 0.8))
    p.poly([(3, 20 + y), (4, 13 + y), (12, 6 + y), (23, 9 + y), (25, 20 + y), (14, 26 + y)], shade(c, 1.14))
    p.dot(3, 18 + y, BLACK).dot(4, 18 + y, BLACK).dot(4, 19 + y, BLACK)
    p.disc(12, 14 + y, 2, BLACK, None)
    p.line([(10, 10 + y), (15, 10 + y)], (246, 234, 208), 2)
    p.line([(4, 23 + y), (10, 23 + y)], shade(c, 0.6))
    for x in (13, 32):
        p.oval(x, 30, x + 8, 36, shade(c, 0.8))
    return p


def lizard(step=0):
    """Facing right."""
    p = Pic(60, 32)
    c = (116, 156, 92)
    k = 3 if step else -3
    p.poly(ribbon(curve((26, 16), (12, 16 + 2 * k), (1, 16 - k), 10), [9 - 0.8 * j for j in range(11)]), c)
    for x, d in ((27, -1), (27, 1), (39, -1), (39, 1)):
        f = k * d * (1 if x < 30 else -1)
        p.line([(x, 16 + 4 * d), (x + f, 16 + 10 * d)], BLACK, 4).line([(x, 16 + 4 * d), (x + f, 16 + 9 * d)], c, 2)
    p.oval(22, 10, 45, 22, c)
    p.poly([(42, 11), (52, 12), (57, 16), (52, 20), (42, 21)], shade(c, 1.15))
    p.dot(50, 13, BLACK).dot(50, 19, BLACK).dot(49, 13, BLACK).dot(49, 19, BLACK)
    for x in (27, 32, 37):
        p.disc(x, 16, 2, (232, 196, 90))
    return p


def scorpion(step=0):
    """Facing up."""
    p = Pic(48, 56)
    c = (226, 176, 62)
    s = 2 if step else 0
    for i, y in enumerate((22, 27, 32, 37)):
        for k in (-1, 1):
            q = s if (i + (k > 0)) % 2 else -s
            p.line([(23 + 5 * k, y), (23 + 13 * k, y - 3 + q), (23 + 17 * k, y + 5 + q)], (90, 60, 24), 2)
    for k in (-1, 1):
        p.line([(23 + 4 * k, 17), (23 + 12 * k, 14), (23 + 11 * k, 7)], BLACK, 5)
        p.line([(23 + 4 * k, 17), (23 + 12 * k, 14), (23 + 11 * k, 7)], c, 3)
        x = 23 + 11 * k
        p.oval(x - 5 - s // 2, 0, x + 1 - s // 2, 9, shade(c, 0.86)).oval(x - 1 + s // 2, 0, x + 5 + s // 2, 9, shade(c, 0.86))
    p.oval(15, 13, 32, 42, c)
    for y in (22, 27, 32, 37):
        p.line([(17, y), (30, y)], shade(c, 0.6))
    p.dot(20, 17, BLACK).dot(27, 17, BLACK)
    # the tail, curled over the back
    for x, y, r in ((23, 43, 5), (26 + s, 48, 4), (32 + s, 49, 4), (37 + s, 45, 4), (38 + s, 39, 4)):
        p.disc(x, y, r, shade(c, 0.94))
    p.poly([(35 + s, 37), (41 + s, 37), (37 + s, 28)], (120, 50, 30))
    return p


def bird(c1, c2, tip):
    """A vulture gliding, from above, facing up."""
    p = Pic(96, 56)
    for k in (-1, 1):
        x = lambda v: 47 + k * v
        for j, (a, b) in enumerate(((46, 20), (45, 26), (42, 32), (38, 36))):     # the fingers
            p.poly([(x(28), 14 + 3 * j), (x(a), b - 6), (x(a - 2), b), (x(24), 22 + 3 * j)], tip)
        p.poly([(x(0), 16), (x(16), 9), (x(34), 13), (x(38), 22), (x(30), 32), (x(12), 36), (x(0), 36)], c1)
        p.poly([(x(2), 16), (x(16), 11), (x(31), 15), (x(20), 22), (x(4), 25)], c2, None)
    p.poly([(38, 36), (56, 36), (60, 52), (47, 49), (34, 52)], tip)
    p.oval(39, 12, 55, 42, c1)
    p.oval(42, 3, 52, 16, (244, 232, 214))
    p.poly([(45, 4), (49, 4), (47, -1)], (90, 80, 76))
    return p


def circling(pic, r, line=None):
    """The picture off the middle of a clear square, [r] pixels out and
    flying along the ring: spin turns it into a bird in circles."""
    im = pic.im if isinstance(pic, Pic) else pic
    q = 2 * r + im.size[1] + 8
    q = max(q, im.size[0] + 4)
    out = Image.new("RGBA", (q, q), CLEAR)
    side = im.rotate(-90, Image.NEAREST, expand=True)       # now it flies to the right, along the top of the ring
    out.alpha_composite(side, (q // 2 - side.size[0] // 2, q // 2 - r - side.size[1] // 2 if q // 2 - r - side.size[1] // 2 > 0 else 0))
    return out


def shadow(im, a=60):
    im = im.im if isinstance(im, Pic) else im
    q = np.array(im)
    q[..., :3] = 0
    q[..., 3] = np.where(q[..., 3] > 0, a, 0)
    return Image.fromarray(q)


def bat(step=0):
    p = Pic(52, 30)
    c = (84, 62, 104)
    y = [4, 12, 20][step]
    for k in (-1, 1):
        x = lambda v: 25 + k * v
        p.poly([(x(3), 13), (x(12), y), (x(24), y + 3), (x(20), (y + 24) // 2), (x(14), (y + 22) // 2 + 3), (x(9), 20), (x(3), 21)], c)
    p.oval(20, 9, 30, 25, shade(c, 0.7))
    p.poly([(20, 12), (21, 5), (25, 10)], shade(c, 0.7)).poly([(25, 10), (29, 5), (30, 12)], shade(c, 0.7))
    p.dot(23, 13, (255, 230, 90)).dot(27, 13, (255, 230, 90))
    return p


def duck(s=1.0, c=(250, 214, 70), beak=(240, 128, 40)):
    f = lambda *v: [int(round(a * s)) for a in v]
    p = Pic(int(30 * s), int(40 * s))
    p.oval(*f(4, 12, 25, 36), c)
    p.poly([tuple(f(10, 33)), tuple(f(19, 33)), tuple(f(14, 39))], c)
    p.oval(*f(5, 16, 12, 31), shade(c, 0.86)).oval(*f(17, 16, 24, 31), shade(c, 0.86))
    p.poly([tuple(f(11, 5)), tuple(f(18, 5)), tuple(f(15, 0))], beak)
    p.oval(*f(8, 3, 21, 16), c)
    p.dot(*f(11, 8), BLACK).dot(*f(18, 8), BLACK)
    return p


def crab(step=0):
    p = Pic(52, 40)
    c = (228, 92, 60)
    s = 2 if step else 0
    for i, y in enumerate((20, 25, 30)):
        for k in (-1, 1):
            p.line([(25 + 10 * k, y), (25 + 19 * k, y - 3 + (s if i % 2 else -s)), (25 + 21 * k, y + 5)], (150, 50, 36), 3)
    for k in (-1, 1):
        x = 25 + 14 * k
        p.line([(25 + 9 * k, 17), (x, 11)], BLACK, 4)
        p.disc(x + k, 7 - s // 2, 6, c)
        p.poly([(x + k - 2, 7 - s // 2), (x + k + 2, 7 - s // 2), (x + k, -1 - s // 2)], CLEAR, None)
    p.oval(12, 13, 38, 35, c)
    p.oval(17, 16, 28, 24, shade(c, 1.3), None)
    p.line([(21, 14), (21, 8)], BLACK, 1).line([(29, 14), (29, 8)], BLACK, 1)
    p.disc(21, 8, 2, (255, 255, 255)).disc(29, 8, 2, (255, 255, 255))
    p.dot(21, 8, BLACK).dot(29, 8, BLACK)
    return p


# ------------------------------------------------------------------- people

def asleep(step=0):
    """King Saul in his cave, seen from above: his own crown and arms, a rug,
    the royal blanket, slippers, and the corner David will need."""
    p = Pic(196, 148)
    # the rug
    p.box(8, 14, 187, 139, (150, 34, 44))
    p.box(14, 20, 181, 133, (222, 178, 74)).box(18, 24, 177, 129, (166, 42, 52))
    for x in range(26, 176, 14):
        p.poly([(x, 27), (x + 4, 31), (x, 35), (x - 4, 31)], (236, 200, 110), None)
        p.poly([(x, 118), (x + 4, 122), (x, 126), (x - 4, 122)], (236, 200, 110), None)
    for y in range(16, 139, 6):
        p.line([(3, y), (8, y)], (222, 178, 74), 2).line([(187, y), (192, y)], (222, 178, 74), 2)
    # mattress, pillow
    p.box(34, 44, 160, 109, (232, 222, 200))
    p.oval(24, 46, 70, 107, (250, 246, 236))
    p.line([(33, 60), (40, 66)], (206, 198, 184)).line([(33, 92), (40, 87)], (206, 198, 184))
    # Saul's own head, crown and all, lying on it; he faces left
    q = base.originals()["saul_steady"].rotate(90, Image.NEAREST)
    b = [0, 2, 3, 2][step % 4]
    k = 1.55
    q = q.resize((int(48 * k), int(48 * k)), Image.NEAREST)
    p.paste(q, 14, 76 - int(24 * k))
    # the blanket: it rises and falls
    x0, y0, x1, y1 = 70, 38 - b, 170 + b // 2, 115 + b
    c = (120, 60, 150)
    # one corner is cut off
    p.poly([(x0, y0), (x1, y0), (x1, y1 - 24), (x1 - 8, y1 - 21), (x1 - 12, y1 - 13), (x1 - 21, y1 - 9), (x1 - 24, y1), (x0, y1)], c)
    p.box(x0, y0, x0 + 12, y1, (206, 170, 226))
    for i, y in enumerate(range(y0 + 12, y1 - 6, 17)):
        for x in range(x0 + 24 + (i % 2) * 9, x1 - 6, 19):
            if x > x1 - 28 and y > y1 - 30:
                continue
            p.poly(base.star_points(x, y, 5, 2), (240, 200, 50), None)
    # his feet make a hill
    p.d.arc([x1 - 40, y0 + 16, x1 - 14, y0 + 42], 200, 20, fill=shade(c, 0.6), width=2)
    p.d.arc([x1 - 40, y1 - 62, x1 - 14, y1 - 36], 200, 20, fill=shade(c, 0.6), width=2)
    p.line([(x0 + 20, 70), (x0 + 44, 74)], shade(c, 0.72), 2)
    p.oval(20, 24, 36, 40, (204, 128, 78)).oval(24, 28, 32, 36, (70, 42, 32))
    p.line([(35, 30), (40, 27)], BLACK, 4).line([(35, 30), (39, 28)], (204, 128, 78), 2)
    for x in (152, 164):
        p.oval(x, 112, x + 9, 129, (226, 150, 50)).oval(x + 2, 121, x + 7, 127, (120, 60, 30), None)
    return p


def zzz(step=0):
    """The snoring."""
    p = Pic(64, 84)

    def z(x, y, s, c=(255, 255, 255, 255)):
        l = [(x, y), (x + s, y), (x, y + s), (x + s, y + s)]
        p.line(l, BLACK, 5 if s > 12 else 4)
        p.line(l, c, 3 if s > 12 else 2)

    if step >= 1:
        z(6, 60, 10)
    if step >= 2:
        z(20, 38, 14)
    if step >= 3:
        z(36, 8, 19)
    return p


def floater():
    """A man on his back in the Dead Sea, reading the paper."""
    p = Pic(76, 100)
    skin = (238, 190, 146)
    # legs
    for k in (-1, 1):
        p.poly(ribbon([(37 + 6 * k, 58), (37 + 9 * k, 76), (37 + 8 * k, 92)], [11, 10, 8]), skin)
        p.oval(37 + 8 * k - 5, 88, 37 + 8 * k + 5, 98, skin)
    p.oval(23, 26, 51, 62, skin)
    p.box(24, 50, 50, 68, (47, 150, 200))
    for x in range(28, 50, 7):
        p.line([(x, 51), (x, 67)], (255, 255, 255), 2)
    # head, sun hat, glasses
    p.disc(37, 17, 14, (246, 226, 150)).disc(37, 18, 9, (232, 206, 120))
    p.line([(29, 20), (45, 20)], (200, 60, 50), 2)
    # arms and the paper over his belly
    p.line([(25, 34), (14, 42), (22, 46)], BLACK, 8).line([(25, 34), (14, 42), (22, 46)], skin, 6)
    p.line([(49, 34), (60, 42), (52, 46)], BLACK, 8).line([(49, 34), (60, 42), (52, 46)], skin, 6)
    p.box(16, 38, 58, 60, (246, 244, 234))
    p.line([(37, 38), (37, 60)], (150, 146, 136))
    p.box(19, 41, 34, 47, (120, 124, 132), None)
    for y in (50, 53, 56):
        p.line([(19, y), (34, y)], (150, 150, 150))
    for y in (42, 45, 48, 51, 54, 57):
        p.line([(40, y), (55 - (y % 4), y)], (150, 150, 150))
    return p


# ------------------------------------------------------------------- things

def fire(step=0):
    """A camp fire with the coffee pot on it."""
    p = Pic(64, 64)
    p.disc(31, 34, 30, (255, 190, 70, 46), None)
    for i in range(9):
        a = i * 2 * math.pi / 9
        x, y = 31 + 21 * math.cos(a), 36 + 19 * math.sin(a)
        p.oval(x - 7, y - 6, x + 7, y + 6, [(150, 140, 130), (176, 166, 152), (128, 120, 114)][i % 3])
    p.poly([(17, 44), (43, 30), (46, 34), (20, 48)], (120, 78, 44)).poly([(17, 30), (20, 27), (46, 43), (43, 47)], (138, 90, 50))
    h = [(24, 6), (31, 2), (27, 9)][step]
    k = [0, 2, -2][step]
    p.poly([(18, 38), (20, 24), (25 + k, 26), (28 + k, h[1] + 4), (34, 20), (39 - k, 14), (44, 28), (43, 39), (31, 46)], (240, 116, 30))
    p.poly([(23, 38), (26 + k, 26), (31, 16 + k), (36, 28), (38, 38), (31, 43)], (255, 214, 70), None)
    p.poly([(27, 38), (31 + k, 28), (34, 38), (31, 41)], (255, 250, 200), None)
    return p


def pot(step=0):
    """The finjan, steaming."""
    p = Pic(40, 56)
    s = [0, 1, 0, -1][step]
    p.line(curve((18, 22), (12 + 3 * s, 14), (18 + 2 * s, 8), 6), (255, 255, 255, 170), 2)
    p.line(curve((24, 20), (28 - 3 * s, 10), (22 - 2 * s, 3), 6), (255, 255, 255, 130), 2)
    p.line([(28, 32), (38, 26)], BLACK, 5).line([(28, 32), (37, 27)], (150, 96, 50), 3)
    p.poly([(10, 24), (28, 24), (30, 48), (8, 48)], (196, 120, 60))
    p.oval(9, 20, 29, 29, (90, 56, 36)).oval(12, 22, 26, 27, (60, 34, 24), None)
    p.line([(12, 34), (12, 44)], (232, 170, 110), 2)
    return p


def flag(step=0, c=(150, 34, 60)):
    p = Pic(64, 48)
    p.line([(6, 4), (6, 46)], BLACK, 4).line([(6, 5), (6, 46)], (196, 150, 80), 2)
    p.disc(6, 4, 3, (240, 200, 50))
    w = lambda x: 4 * math.sin(x / 9 - step * 2 * math.pi / 4) * (x / 44)
    top = [(8 + x, 8 + w(x)) for x in range(0, 45, 5)]
    low = [(8 + x, 34 + w(x)) for x in range(0, 45, 5)]
    low[-1] = (low[-1][0] - 10, (low[-1][1] + top[-1][1]) / 2)          # a swallow's tail
    p.poly(top + [low[-1]] + [(low[-1][0] + 10, low[-1][1] + 13)] + low[-2::-1], c)
    # Saul's crown on it
    y = 21 + w(20)
    p.poly([(18, y + 6), (16, y - 5), (22, y), (26, y - 7), (30, y), (36, y - 5), (34, y + 6)], (246, 206, 60), None)
    return p


def laundry(step=0):
    """The royal washing on its line."""
    p = Pic(236, 84)
    s = [0, 2, 0, -2][step]
    for x in (6, 226):
        p.box(x, 4, x + 5, 80, (150, 100, 56))
    line = curve((8, 10), (118, 22), (229, 10), 20)
    p.line(line, BLACK, 2)
    at = lambda x: 10 + 12 * (1 - ((x - 118) / 110) ** 2) * 0.5

    def peg(x):
        p.box(x - 1, at(x) - 4, x + 2, at(x) + 5, (240, 214, 150))

    # the purple cloak with stars
    y = at(44)
    p.poly([(22, y), (66, y), (72 + s, y + 48), (18 + s, y + 50)], (120, 60, 150))
    for dx, dy in ((8, 12), (24, 18), (38, 11), (12, 32), (28, 36), (42, 30)):
        p.poly(base.star_points(22 + dx + s * dy / 40, y + dy, 5, 2), (240, 200, 50), None)
    p.box(22, y, 66, y + 5, (206, 170, 226))
    # the shorts: white, with little hearts
    y = at(104)
    p.poly([(84, y), (126, y), (131 + s, y + 34), (110 + s, y + 34), (105, y + 16), (100 + s, y + 34), (79 + s, y + 34)], (250, 248, 240))
    p.box(84, y, 126, y + 5, (214, 60, 60))
    for dx, dy in ((3, 13), (17, 10), (31, 13), (2, 25), (38, 25), (14, 22), (29, 22)):
        x0, y0 = 84 + dx + s * dy / 40, y + dy
        p.oval(x0, y0, x0 + 3, y0 + 3, (226, 60, 70), None).oval(x0 + 3, y0, x0 + 6, y0 + 3, (226, 60, 70), None)
        p.poly([(x0, y0 + 2), (x0 + 6, y0 + 2), (x0 + 3, y0 + 6)], (226, 60, 70), None)
    # striped socks, one with a hole
    for i, x in enumerate((148, 170)):
        y = at(x)
        p.poly([(x, y), (x + 12, y), (x + 12 + s, y + 26), (x + 21 + s, y + 31), (x + 18 + s, y + 39), (x + s, y + 36)], (240, 236, 224))
        for k in range(5, 27, 8):
            p.poly([(x + 1 + s * k / 40, y + k), (x + 11 + s * k / 40, y + k), (x + 11 + s * k / 40, y + k + 3), (x + 1 + s * k / 40, y + k + 3)], (47, 107, 200), None)
        if i:
            p.disc(x + 7 + s, y + 32, 3, (190, 150, 110))
    # a towel
    y = at(208)
    p.poly([(196, y), (220, y), (222 + s, y + 40), (196 + s, y + 41)], (70, 170, 150))
    for k in (8, 14, 28, 34):
        p.line([(197 + s * k / 40, y + k), (220 + s * k / 40, y + k)], (240, 240, 230), 2)
    for x in (26, 62, 88, 122, 151, 158, 173, 180, 199, 217):
        peg(x)
    return p


def fall(step=0):
    """Falling water, over the step in the gorge."""
    h = 72
    p = Pic(56, h)
    p.d.rectangle([4, 0, 51, h - 1], fill=(118, 190, 224))
    rng = np.random.default_rng(8)
    for x in range(7, 51, 6):
        o, l = int(rng.integers(0, h)), int(rng.integers(20, 40))
        y = (o + step * h // 3) % h
        for yy in (y, y - h):
            p.d.rectangle([x, yy, x + 2, yy + l], fill=(236, 248, 255))
        p.d.rectangle([x + 3, 0, x + 4, h - 1], fill=(84, 160, 208))
    p.line([(3, 0), (3, h - 1)], BLACK).line([(52, 0), (52, h - 1)], BLACK)
    p.d.ellipse([1, -7, 54, 7], fill=(84, 160, 208))            # it bends over the edge
    p.d.arc([5, -8, 50, 5], 10, 170, fill=(200, 232, 246), width=2)
    return p


def spray(step=0):
    """Where the water lands."""
    p = Pic(92, 44)
    rng = np.random.default_rng(20 + step)
    for i in range(16):
        x, y = rng.integers(8, 84), rng.integers(12, 34)
        p.disc(int(x), int(y), int(rng.integers(4, 9)), (244, 252, 255), None)
    return p


def glint(step=0):
    """Light on water."""
    p = Pic(40, 16)
    if step < 3:
        w = [9, 15, 9][step]
        for x, y in ((12, 6), (26, 10)):
            p.d.arc([x - w / 2, y - 3, x + w / 2, y + 4], 200, 340, fill=(236, 248, 255), width=2)
    return p


def wave(h=92):
    """The crest of a small wave on its way to the beach (the beach is left)."""
    p = Pic(26, h + 4)
    for dx, c, w in ((7, (170, 222, 236, 255), 5), (0, (250, 254, 255, 255), 6)):
        pts = [(13 + dx - 9 * math.sin(math.pi * t / 16), 2 + t * h / 16) for t in range(17)]
        p.d.polygon([tuple(q) for q in ribbon(pts, [max(0.6, w * math.sin(math.pi * t / 16)) for t in range(17)])], fill=c)
    return p


def mirrored(pic):
    return pic.im.transpose(Image.FLIP_LEFT_RIGHT)


def sprites():
    s = {}
    s["desert_palm"] = palm()
    s["desert_palm_small"] = palm(52, 8, 0.4, 5)
    s["desert_weed"] = weed()
    for i in range(3):
        s[f"desert_camel{i}"] = camel(i)
        s[f"desert_mare{i}"] = camel(i, (54, 142, 104))            # (red is Saul's)
        s[f"desert_bat{i}"] = bat(i)
        s[f"desert_fire{i}"] = fire(i)
        s[f"desert_fall{i}"] = fall(i)
        s[f"desert_spray{i}"] = spray(i)
    for i in range(2):
        s[f"desert_goat{i}"] = goat(i)
        s[f"desert_goatr{i}"] = mirrored(goat(i))
        s[f"desert_hyrax{i}"] = hyrax(i)
        s[f"desert_lizard{i}"] = lizard(i)
        s[f"desert_scorpion{i}"] = scorpion(i)
        s[f"desert_crab{i}"] = crab(i)
    for i in range(4):
        s[f"desert_ibex{i}"] = ibex(i)
        s[f"desert_ibexr{i}"] = mirrored(ibex(i))
        s[f"desert_saul{i}"] = asleep(i)
        s[f"desert_zzz{i}"] = zzz(i)
        s[f"desert_pot{i}"] = pot(i)
        s[f"desert_flag{i}"] = flag(i)
        s[f"desert_laundry{i}"] = laundry(i)
        s[f"desert_glint{i}"] = glint(i)
    s["desert_wave"] = wave()
    s["desert_wave_small"] = wave(56)
    v = bird((104, 78, 58), (138, 106, 78), (62, 48, 42))
    s["desert_vulture"] = circling(v, 62)
    s["desert_vulture_shadow"] = shadow(circling(v, 62), 46)
    s["desert_duck"] = duck()
    s["desert_duckling"] = duck(0.6)
    s["desert_floater"] = floater()
    return {k: v if isinstance(v, Image.Image) else v.im for k, v in s.items()}
