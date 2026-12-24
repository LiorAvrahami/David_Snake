"""The sea's own sprites: what moves in the scenery (decor)."""
import math

import numpy as np
from PIL import Image, ImageDraw

import sprites as base
from sprites import BLACK, Pic, shade

CLEAR = (0, 0, 0, 0)
TONGUE = (240, 146, 158)        # the whale's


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
    """The outline of a line with a width at each point (a leaf, an arm, a tail)."""
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy) or 1
        w = widths[i] / 2
        left.append((x - dy / n * w, y + dx / n * w))
        right.append((x + dy / n * w, y - dx / n * w))
    return left + right[::-1]


# ----------------------------------------------------------- on board (painted)

def shield(i=0):
    """A round shield, seen from outside."""
    p = Pic(32, 32)
    c, e = [((204, 56, 52), (250, 214, 90)), ((52, 98, 190), (244, 244, 236)), ((240, 190, 60), (150, 52, 44)), ((244, 238, 222), (52, 98, 190))][i % 4]
    p.disc(15, 15, 14, e).disc(15, 15, 11, c)
    if i % 2:
        for a in (0, math.pi):
            p.poly([(15 + 9 * math.sin(a + k * 2 * math.pi / 3), 15 - 9 * math.cos(a + k * 2 * math.pi / 3)) for k in range(3)], None, e)
    else:
        p.line([(15, 5), (15, 25)], e, 3).line([(5, 15), (25, 15)], e, 3)
    p.disc(15, 15, 3, (222, 222, 214))
    return p


def horsehead(c=(236, 178, 60)):
    """The ship's figurehead."""
    p = Pic(70, 80)
    p.poly([(26, 78), (28, 52), (20, 38), (6, 42), (2, 34), (14, 20), (26, 12), (30, 2), (36, 12), (48, 24), (52, 44), (48, 78)], c)
    p.poly([(36, 12), (48, 24), (52, 44), (48, 78), (43, 78), (45, 46), (41, 28), (32, 14)], (190, 70, 50))
    p.dot(24, 24, BLACK).dot(25, 24, BLACK).dot(24, 25, BLACK).dot(25, 25, BLACK).dot(7, 35, BLACK).dot(8, 35, BLACK)
    p.line([(8, 40), (16, 36)], shade(c, 0.6))
    p.line([(28, 52), (34, 42)], shade(c, 0.75))
    p.line([(27, 66), (43, 66)], (250, 230, 150), 3)
    return p


def coil(r=15, c=(206, 170, 112)):
    p = Pic(2 * r + 12, 2 * r + 8)
    m = r + 2
    p.line([(m + r - 4, m + r - 5), (m + r + 8, m + r + 3)], BLACK, 6).line([(m + r - 4, m + r - 5), (m + r + 7, m + r + 2)], c, 4)
    p.disc(m, m, r, c)
    for k in range(r - 4, 2, -4):
        p.disc(m, m, k, None, shade(c, 0.6))
    p.disc(m, m, 3, shade(c, 0.45))
    return p


def barrel(r=15, c=(164, 108, 62), top=None):
    p = Pic(2 * r + 4, 2 * r + 4)
    m = r + 1
    p.disc(m, m, r, shade(c, 0.7)).disc(m, m, r - 3, c if top is None else top)
    if top is None:
        for x in range(-r + 7, r - 3, 6):
            h = math.sqrt(max(0, (r - 4) ** 2 - x * x))
            p.line([(m + x, m - h), (m + x, m + h)], shade(c, 0.72))
    return p


def crate(w=30, h=28, c=(196, 150, 92)):
    p = Pic(w + 2, h + 2)
    p.box(0, 0, w, h, c)
    p.box(4, 4, w - 4, h - 4, shade(c, 0.86))
    p.line([(4, 4), (w - 4, h - 4)], shade(c, 0.6), 3)
    p.box(0, 0, w, h, None)
    return p


def capstan():
    """What the anchor's rope is wound on: from above, its bars and all."""
    p = Pic(112, 112)
    m = 51
    q = lambda r, a: (m + r * math.cos(a), m + r * math.sin(a))
    p.d.ellipse([m - 22, m - 14, m + 34, m + 42], fill=(0, 0, 0, 56))
    for i in range(6):
        a = i * math.pi / 3 + 0.3
        p.line([q(0, a), q(47, a)], BLACK, 8).line([q(0, a), q(46, a)], (206, 164, 108), 6)
        p.disc(*q(46, a), 4, (226, 190, 136))
    p.disc(m, m, 25, (120, 80, 48)).disc(m, m, 21, (206, 170, 112))
    for r in (17, 13):
        p.disc(m, m, r, None, (150, 112, 66))
    p.disc(m, m, 10, (150, 100, 60)).disc(m, m, 4, (90, 60, 40))
    return p


def crowsnest():
    """The mast's top from above, its shadow on the deck."""
    p = Pic(76, 78)
    m = 32
    p.d.ellipse([12, 16, 72, 76], fill=(0, 0, 0, 56))
    p.disc(m, m, 30, (128, 82, 48)).disc(m, m, 24, (176, 126, 78))
    for i in range(14):
        a = i * math.pi / 7
        p.line([(m + 25 * math.cos(a), m + 25 * math.sin(a)), (m + 29 * math.cos(a), m + 29 * math.sin(a))], (84, 52, 32), 2)
    for i in range(-21, 22, 7):
        h = math.sqrt(23 * 23 - i * i)
        p.line([(m + i, m - h), (m + i, m + h)], (150, 102, 62))
    return p


# --------------------------------------------------------------------- birds

def gull(f=0):
    """Gliding to the right, from above, its shadow on the water below it."""
    span = [30, 26, 17, 25][f % 4]
    q = Pic(76, 84)
    for k in (-1, 1):
        y = lambda v: 38 + k * v
        x = 34
        q.poly([(x + 8, y(3)), (x + 12, y(span * 0.5)), (x + 3, y(span)), (x - 6, y(span + 5)), (x - 2, y(span * 0.62)), (x - 8, y(4))], (176, 188, 204))
        q.poly([(x + 3, y(span)), (x - 6, y(span + 5)), (x - 4, y(span * 0.86)), (x + 2, y(span * 0.84))], (52, 54, 64), None)
        q.line([(x + 10, y(span * 0.5)), (x + 3, y(span))], (250, 250, 250), 2)
    q.poly([(20, 34), (6, 31), (9, 38), (6, 45), (20, 42)], (250, 250, 250))
    q.oval(14, 32, 52, 44, (250, 250, 250))
    q.oval(43, 31, 57, 45, (250, 250, 250))
    q.d.rectangle([40, 34, 49, 42], fill=(250, 250, 250))
    q.poly([(56, 36), (66, 38), (56, 41)], (246, 164, 40))
    q.dot(52, 35, BLACK).dot(53, 35, BLACK).dot(52, 41, BLACK).dot(53, 41, BLACK)
    return q


def shadow(im, a=60):
    im = im.im if isinstance(im, Pic) else im
    q = np.array(im)
    q[..., :3] = 0
    q[..., 3] = np.where(q[..., 3] > 0, a, 0)
    return Image.fromarray(q)


def flying(f=0):
    g = gull(f)
    p = Pic(96, 120)
    p.im.alpha_composite(shadow(g, 50).resize((57, 63), Image.NEAREST), (0, 56))
    p.im.alpha_composite(g.im, (16, 0))
    return Pic_of(p.im)


def Pic_of(im):
    p = Pic(*im.size)
    p.im = im
    p.d = ImageDraw.Draw(p.im)
    return p


def gull_sitting(f=0):
    """From the side, looking left (and now and then at us)."""
    p = Pic(40, 42)
    p.oval(8, 35, 32, 41, (0, 0, 0, 50), None)
    p.line([(18, 30), (18, 38), (14, 38)], (240, 150, 40), 2).line([(23, 30), (23, 38), (19, 38)], (240, 150, 40), 2)
    p.poly([(28, 20), (38, 24), (30, 28)], (52, 54, 64))
    p.oval(9, 14, 33, 32, (250, 250, 250))
    p.d.pieslice([14, 13, 36, 30], 330, 170, fill=(176, 188, 204), outline=BLACK)
    if f % 4 != 2:
        p.oval(5, 3, 19, 18, (250, 250, 250))
        p.d.rectangle([10, 12, 17, 18], fill=(250, 250, 250))
        p.poly([(6, 9), (-1, 12), (6, 14)], (246, 164, 40))
        p.dot(10, 9, BLACK).dot(11, 9, BLACK).dot(10, 8, BLACK).dot(11, 8, BLACK)
    else:
        p.oval(6, 3, 20, 18, (250, 250, 250))
        p.d.rectangle([10, 12, 18, 18], fill=(250, 250, 250))
        p.poly([(10, 11), (16, 11), (13, 17)], (246, 164, 40))
        p.dot(9, 8, BLACK).dot(9, 9, BLACK).dot(17, 8, BLACK).dot(17, 9, BLACK)
    return p


# ------------------------------------------------------------- in the water

def ripples(p, x, y, r, c=(214, 238, 250, 255)):
    p.d.arc([x - r, y - r * 0.4, x + r, y + r * 0.4], 0, 360, fill=c, width=2)


def splash(p, x, y, k, rng):
    for _ in range(9):
        a = rng.uniform(math.pi * 1.1, math.pi * 1.9)
        r = rng.uniform(6, 22) * k
        q = int(rng.integers(2, 5))
        p.disc(x + r * math.cos(a) * 1.2, y + r * math.sin(a), q, (240, 250, 255), (150, 208, 240))


def dolphin(f=0):
    """A leap from left to right in six pictures."""
    p = Pic(170, 116)
    rng = np.random.default_rng(3 + f)
    c, belly = (108, 132, 164), (226, 234, 242)
    # her back follows the arc of the leap; t is where her middle is
    t = [None, 0.17, 0.42, 0.62, 0.86, None][f]
    way = curve((22, 118), (85, -52), (150, 118), 100)
    if t is None:
        ripples(p, 22 if f == 0 else 148, 98, 12 if f == 0 else 16)
        if f == 5:
            ripples(p, 148, 98, 8)
        else:
            splash(p, 22, 96, 0.6, rng)
        return p
    n = 26
    body = []
    for j in range(n + 1):
        u = t + 0.20 - 0.42 * j / n
        i = int(round(max(0, min(1, u)) * 100))
        body.append(way[i] if 0 <= u <= 1 else (way[0] if u < 0 else way[100]))
    w = [2 + 24 * math.sin(math.pi * min(1, (j / n) ** 0.62)) for j in range(n + 1)]
    w[0], w[-1] = 7, 5
    q = Pic(170, 116)
    # tail fluke, fins
    a, b = body[-1], body[-4]
    d = math.atan2(a[1] - b[1], a[0] - b[0])
    for k in (-1, 1):
        q.poly([a, (a[0] + 17 * math.cos(d + k * 0.8), a[1] + 17 * math.sin(d + k * 0.8)), (a[0] + 7 * math.cos(d + k * 0.2), a[1] + 7 * math.sin(d + k * 0.2))], shade(c, 0.85))
    m, m2 = body[11], body[14]
    d = math.atan2(m[1] - m2[1], m[0] - m2[0])
    up = (math.sin(d), -math.cos(d))
    q.poly([(m[0] + up[0] * 9, m[1] + up[1] * 9), (m2[0] - 6 * math.cos(d) + up[0] * 26, m2[1] - 6 * math.sin(d) + up[1] * 26), (m2[0] - 8 * math.cos(d) + up[0] * 9, m2[1] - 8 * math.sin(d) + up[1] * 9)], shade(c, 0.85))
    e = ribbon(body, w)
    q.poly(e, c)
    half = len(e) // 2
    lower = e[:half] if sum(v[1] for v in e[6:half - 6]) > sum(v[1] for v in e[half + 6:-6]) else e[half:][::-1]
    q.poly([body[j] for j in range(1, n - 5)] + [(lower[j][0] * 0.86 + body[j][0] * 0.14, lower[j][1] * 0.86 + body[j][1] * 0.14) for j in range(n - 6, 0, -1)], belly, None)
    # the snout and the eye
    h, h2 = body[0], body[3]
    d = math.atan2(h[1] - h2[1], h[0] - h2[0])
    q.poly([(h[0] - 4 * math.sin(d), h[1] + 4 * math.cos(d)), (h[0] + 12 * math.cos(d), h[1] + 12 * math.sin(d)), (h[0] + 4 * math.sin(d), h[1] - 4 * math.cos(d))], c)
    g = body[4]
    q.disc(g[0] + 1, g[1] - 1, 2, BLACK, None)
    fl = body[8]
    d = math.atan2(body[7][1] - body[9][1], body[7][0] - body[9][0])
    q.poly([(fl[0], fl[1] + 3), (fl[0] - 14 * math.cos(d) - 10 * math.sin(d), fl[1] - 14 * math.sin(d) + 13 * math.cos(d)), (fl[0] - 9 * math.cos(d), fl[1] - 9 * math.sin(d) + 5)], shade(c, 0.85))
    a = np.array(q.im)
    a[98:] = 0                                      # under water
    p.im.alpha_composite(Image.fromarray(a))
    if f in (1, 2):
        ripples(p, 24, 98, 18)
        splash(p, 24, 96, 1.0 if f == 1 else 0.6, rng)
    if f in (3, 4):
        ripples(p, 146, 98, 18 if f == 4 else 8)
        if f == 4:
            splash(p, 146, 96, 1.0, rng)
    return Pic_of(p.im)


def shark(r=84):
    """Her shadow under the water and her fin above it, off the middle of a
    clear square: spin sends her round in circles."""
    q = 2 * r + 60
    p = Pic(q, q)
    m = q / 2
    dark, dim = (38, 100, 162), (44, 112, 176)
    at = lambda a, rr=r: (m + rr * math.cos(a), m + rr * math.sin(a))
    line = [at(-math.pi / 2 + 0.62 - 0.062 * i) for i in range(21)]
    w = [6, 14, 20, 25, 28, 30, 30, 29, 27, 24, 21, 18, 15, 12, 10, 8, 7, 6, 5, 4, 4]
    t = -math.pi / 2 + 0.62 - 0.062 * 20
    p.poly([at(t + 0.05), at(t - 0.20, r + 24), at(t - 0.07, r), at(t - 0.16, r - 18)], dark, None)
    for k in (-1, 1):
        a = -math.pi / 2 + 0.62 - 0.062 * 6
        p.poly([at(a, r + k * 10), at(a - 0.16, r + k * 36), at(a - 0.24, r + k * 32), at(a - 0.22, r + k * 11)], dark, None)
    p.poly(ribbon(line, w), dark, None)
    # the fin, with its wake
    a = -math.pi / 2 + 0.62 - 0.062 * 7
    for k in (-1, 1):
        p.d.line([at(a + 0.05), at(a - 0.18, r + k * 9), at(a - 0.40, r + k * 17)], fill=(230, 244, 252), width=2)
    p.poly([at(a + 0.13, r), at(a - 0.05, r + 6), at(a - 0.21, r + 3), at(a - 0.14, r), at(a - 0.21, r - 3), at(a - 0.05, r - 6)], (120, 134, 152))
    p.line([at(a + 0.10), at(a - 0.12)], (186, 198, 212), 2)
    return p


def duck():
    """A rubber duck that keeps cool."""
    p = Pic(56, 54)
    p.d.arc([5, 34, 51, 52], 0, 360, fill=(214, 238, 250), width=2)
    y = (255, 218, 50)
    p.poly([(46, 24), (54, 16), (50, 34), (38, 42)], y)
    p.oval(12, 22, 49, 47, y)
    p.d.pieslice([24, 24, 48, 42], 300, 140, fill=shade(y, 0.86), outline=BLACK)
    p.disc(19, 17, 13, y)
    p.poly([(8, 18), (-1, 21), (0, 25), (10, 25)], (244, 128, 36))
    p.box(6, 11, 16, 17, (30, 30, 36)).box(19, 11, 27, 17, (30, 30, 36))
    p.line([(6, 12), (31, 12)], BLACK, 2)
    p.line([(8, 13), (11, 13)], (200, 214, 230)).line([(21, 13), (24, 13)], (200, 214, 230))
    return p


def tinted(im, s):
    im = im.resize((max(1, int(im.size[0] * s)), max(1, int(im.size[1] * s))), Image.LANCZOS)
    a = np.array(im)
    a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    return Image.fromarray(a)


def octopus(f=0):
    """She plays four harps at once, and beats the time."""
    p = Pic(276, 210)
    c = (232, 104, 120)
    dark = shade(c, 0.78)
    s = [0, 1, 0, -1][f % 4]
    p.d.ellipse([52, 142, 224, 202], fill=(44, 118, 184))
    for r in (0, 9):
        p.d.arc([44 - r, 136 - r / 2, 232 + r, 206 + r / 2], 0, 360, fill=(214, 238, 250), width=2)
    # arms: from the body out, up and round
    arms = [((112, 150), (54, 176 + 4 * s), (30, 112 - 5 * s)), ((164, 150), (222, 176 - 4 * s), (246, 112 + 5 * s)),
            ((104, 140), (44, 120 - 6 * s), (62, 44 + 5 * s)), ((172, 140), (232, 120 + 6 * s), (214, 44 - 5 * s))]
    for a, b, e in arms:
        l = curve(a, b, e, 16)
        q = ribbon(l, [24 - 15 * j / 16 for j in range(17)])
        p.poly(q, c)
        for j in range(3, 15, 3):
            x, y = l[j]
            p.disc(x, y, 3 - j // 7, (255, 206, 206), None)
    for x0, k in ((92, -1), (138, 0), (184, 1)):        # and some just lie in the water
        l = curve((138 + 16 * k, 158), (x0, 186 + 3 * s), (138 + 66 * k + 10, 188 - 4 * s), 10)
        p.poly(ribbon(l, [22 - 14 * j / 10 for j in range(11)]), dark)
    p.oval(88, 26, 188, 158, c)                          # the head
    p.d.arc([98, 36, 150, 100], 185, 260, fill=shade(c, 1.45), width=6)
    for x, y, r in ((150, 44, 6), (166, 60, 4), (124, 36, 4), (168, 76, 3)):
        p.disc(x, y, r, shade(c, 1.25), None)
    for k in (-1, 1):
        x = 138 + 22 * k
        p.oval(x - 15, 78, x + 15, 114, (255, 255, 255))
        p.oval(x - 7 + 3 * s, 90, x + 7 + 3 * s, 108, BLACK, None)
        p.disc(x - 2 + 3 * s, 94, 3, (255, 255, 255), None)
        p.oval(x - 11 + 14 * k, 116, x + 11 + 14 * k, 126, (250, 150, 150), None)
    p.d.chord([124, 112, 152, 138], 0, 180, fill=(120, 30, 50), outline=BLACK)
    p.poly([(114, 142), (138, 150), (114, 160)], (52, 92, 170)).poly([(162, 142), (138, 150), (162, 160)], (52, 92, 170))
    p.disc(138, 151, 5, (250, 214, 70))
    harp = np.array(base.originals()["harp%d" % (f % 3)])
    gold = (harp[..., 0] > 150) & (harp[..., 2] < 140)              # hers are of silver: they are not for David
    harp[gold, :3] = (222, 232, 244)
    harp = Image.fromarray(harp)
    for (a, b, e), k in zip(arms, (1.0, 1.0, 1.0, 1.0)):
        h = tinted(harp, 0.98)
        p.im.alpha_composite(h, (int(e[0] - h.size[0] / 2), int(e[1] - h.size[1] / 2 - 6)))
    for i, (x, y) in enumerate(((22, 40), (106, 8), (176, 6), (244, 44))):
        n = base.tiny_note([(32, 128, 128), (224, 60, 49), (154, 79, 208), (47, 107, 224)][i], s=0.72 + 0.12 * ((i + f) % 3))
        p.im.alpha_composite(n.im, (x, y + 5 * ((i + f) % 3)))
    return Pic_of(p.im)


def spout(f=0):
    """The whale's breath: a fountain on her blowhole."""
    p = Pic(150, 150)
    w, b = (240, 250, 255), (150, 214, 244)
    s = [0, 4, 2][f % 3]
    q = Pic(150, 150)
    q.d.polygon([(62, 148), (66, 70), (60, 44), (90, 44), (84, 70), (88, 148)], fill=b)
    q.d.polygon([(69, 148), (72, 60), (78, 60), (81, 148)], fill=w)
    for k in (-1, 1):
        l = curve((75 + 6 * k, 66), (75 + 14 * k, 6 - s), (75 + 46 * k + s * k, 26 - s), 10) + curve((75 + 46 * k + s * k, 26 - s), (75 + 66 * k, 42), (75 + 62 * k, 78 + 2 * s), 8)[1:]
        q.d.polygon(ribbon(l, [20] * 4 + [22] * 8 + [16, 13, 10, 8, 6, 4, 3]), fill=b)
        q.d.polygon(ribbon(l, [8] * 4 + [9] * 8 + [6, 5, 4, 3, 2, 2, 1]), fill=w)
    for x, y, r in ((75, 24 - s, 17), (58, 30 - s, 12), (92, 30 - s, 12)):
        q.d.ellipse([x - r, y - r, x + r, y + r], fill=b)
        q.d.ellipse([x - r + 4, y - r + 3, x + r - 5, y + r - 6], fill=w)
    q.outline((84, 160, 210, 255))
    p.im.alpha_composite(q.im)
    rng = np.random.default_rng(f)
    for _ in range(11):
        x, y, r = rng.uniform(6, 144), rng.uniform(40, 120), int(rng.integers(2, 5))
        if abs(x - 75) > 26:
            Pic.disc(p, x, y, r, w, (84, 160, 210))
    return Pic_of(p.im)


def eye(f=0):
    """The whale's eye; it looks after David, and blinks."""
    p = Pic(74, 74)
    skin = (62, 84, 134)
    p.disc(36, 36, 34, shade(skin, 1.42), None)
    if f == 5:
        p.disc(36, 36, 30, shade(skin, 1.22))
        p.d.arc([10, 8, 62, 56], 25, 155, fill=BLACK, width=5)
        return p
    p.disc(36, 36, 30, (255, 255, 255))
    dx, dy = [(-9, 0), (-9, 0), (-7, 4), (5, 2), (-7, -4)][f]
    p.disc(36 + dx, 36 + dy, 19, (64, 44, 40), None).disc(36 + dx, 36 + dy, 15, BLACK, None)
    p.disc(30 + dx, 29 + dy, 6, (255, 255, 255), None).disc(42 + dx, 42 + dy, 3, (255, 255, 255), None)
    p.d.arc([4, 4, 68, 68], 200, 340, fill=BLACK, width=3)
    return p


SKIN = (62, 84, 134)


def flipper(low=False):
    """The whale's fin, spread on the water; its root has the colour of her
    side, where it lies on her."""
    p = Pic(150, 190)
    line = curve((40, 188), (64, 96), (132, 14), 18)
    w = [66 - 1 * j for j in range(12)] + [52, 48, 43, 37, 30, 20, 8]
    e = ribbon(line, w)
    p.poly(e, SKIN)
    p.line(e[1:18], shade(SKIN, 1.42), 4) if not low else p.line(e[20:37], shade(SKIN, 0.75), 4)
    p.line(e[:19], BLACK, 3).line(e[19:], BLACK, 3)
    for t in (0.55, 0.75, 0.92):
        j = int(18 * t)
        a, b = e[j], e[len(e) - 1 - j]
        p.line([(a[0] * 0.8 + b[0] * 0.2, a[1] * 0.8 + b[1] * 0.2), (a[0] * 0.45 + b[0] * 0.55, a[1] * 0.45 + b[1] * 0.55 - 8)], shade(SKIN, 0.75), 3)
    p.d.rectangle([0, 172, 90, 189], fill=CLEAR)
    return Pic_of(p.im.transpose(Image.FLIP_TOP_BOTTOM)) if low else p


def calf(f=0):
    """The whale's little one."""
    p = Pic(160, 124)
    c = (86, 122, 186)
    y = 78
    p.oval(14, y - 24, 118, y + 32, (44, 118, 184), None)
    s = [0, 3, -3][f % 3]
    for k in (-1, 1):
        p.poly([(56, y + 20 * k), (78, y + (42 + s) * k), (84, y + (36 + s) * k), (72, y + 18 * k)], c)
        p.poly([(118, y), (142, y + 22 * k + s), (150, y + 14 * k + s), (134, y + s)], c)
    p.poly([(8, y - 6), (12, y - 20), (30, y - 29), (58, y - 30), (90, y - 21), (122, y - 7), (134, y - 4 + s), (134, y + 5 + s), (120, y + 8), (90, y + 22), (58, y + 30), (30, y + 29), (12, y + 20), (8, y + 6)], c)
    p.line([(14, y - 18), (30, y - 26), (58, y - 27), (90, y - 18)], shade(c, 1.45), 3)
    for k in (-1, 1):
        p.disc(36, y + 17 * k, 7, (255, 255, 255)).disc(34, y + 17 * k, 4, BLACK, None).dot(33, y + 17 * k - 2, (255, 255, 255))
        p.oval(42, y + 21 * k - 3, 52, y + 21 * k + 3, (240, 140, 160), None)
    p.d.arc([13, y - 13, 39, y + 13], 110, 250, fill=shade(c, 0.45), width=3)
    p.oval(66, y - 4, 74, y + 4, shade(c, 0.6), None)
    h = [0, 14, 22][f % 3]
    if h:
        q = Pic(160, 124)
        for k in (-1, 1):
            q.d.polygon(ribbon(curve((70, y), (70 + 3 * k, y - 2 * h), (70 + (6 + h * 0.8) * k, y - h), 8), [6, 6, 7, 8, 9, 9, 8, 6, 3]), fill=(214, 238, 250))
        q.outline((84, 160, 210, 255))
        p.im.alpha_composite(q.im)
    return Pic_of(p.im)


def rowing_boat(w=60, h=124, c=(176, 112, 62)):
    """From above, its bow up."""
    p = Pic(w + 2, h + 2)
    m = w / 2
    f = lambda k: [(m, 0), (m + k * m * 0.62, h * 0.18), (m + k * m, h * 0.42), (m + k * m * 0.96, h * 0.72), (m + k * m * 0.72, h), (m, h)]
    p.poly(f(1) + f(-1)[::-1], c)
    g = lambda k, d: [(m, d * 1.9), (m + k * (m * 0.62 - d), h * 0.18 + d), (m + k * (m - d), h * 0.42), (m + k * (m * 0.96 - d), h * 0.72), (m + k * (m * 0.72 - d), h - d), (m, h - d)]
    p.poly(g(1, 6) + g(-1, 6)[::-1], shade(c, 0.62))
    for y in range(int(h * 0.24), int(h * 0.94), 12):
        p.line([(m - m * 0.6, y), (m + m * 0.6, y)], shade(c, 0.5))
    return p


def fisher(f=0):
    """Asleep in his boat, a boot on the line."""
    p = Pic(190, 104)
    p.d.ellipse([30, 34, 172, 100], fill=(44, 118, 184))
    b = turned(rowing_boat(58, 130, (92, 156, 120)), -90)
    p.im.alpha_composite(b, (36, 36))
    p = Pic_of(p.im)
    # legs over the thwart, body, hat on the face
    p.box(74, 40, 82, 92, (206, 160, 104))
    for y in (59, 71):
        p.poly([(72, y - 4), (98, y - 5), (98, y + 5), (72, y + 4)], (70, 96, 160))
        p.oval(60, y - 5, 74, y + 4, (222, 170, 128))
    p.oval(92, 50, 134, 80, (240, 236, 224))
    for x in range(100, 130, 8):
        p.line([(x, 54), (x, 76)], (204, 84, 72), 3)
    p.oval(92, 50, 134, 80, None)
    p.poly([(118, 52), (138, 44), (150, 52), (138, 58), (124, 58)], (222, 170, 128)).poly([(118, 78), (138, 86), (150, 78), (138, 72), (124, 72)], (222, 170, 128))
    p.disc(143, 65, 16, (238, 206, 118)).disc(143, 65, 9, (248, 222, 146)).disc(143, 65, 9, None, (178, 92, 60))
    # the rod, wedged under his foot, and what he caught
    y = [0, 3, 1][f % 3]
    p.line([(84, 88), (30, 30)], BLACK, 4).line([(84, 88), (30, 30)], (206, 166, 96), 2)
    p.line([(30, 30), (18, 46 + y)], (250, 250, 250))
    p.poly([(12, 46 + y), (23, 46 + y), (23, 60 + y), (22, 68 + y), (3, 68 + y), (3, 61 + y), (12, 58 + y)], (120, 78, 52))
    p.line([(4, 68 + y), (22, 68 + y)], (70, 44, 34), 3).line([(12, 49 + y), (22, 49 + y)], (196, 150, 104), 2)
    ripples(p, 14, 73, 15)
    for i in range(f % 3 + 1):
        z(p, 156 + 9 * i, 40 - 14 * i, 5 + 2 * i)
    return p


def z(p, x, y, r, c=(255, 255, 255)):
    l = [(x - r, y - r), (x + r, y - r), (x - r, y + r), (x + r, y + r)]
    p.line(l, BLACK, 5).line(l, c, 2)


def moses(up=False, f=0):
    """He has done it before: [up] when the sea parts, else he leans on his
    staff and waits (all within the outline of the other picture)."""
    p = Pic(140, 148)
    p.oval(34, 130, 106, 145, (0, 0, 0, 60), None)
    r, d, skin, wood, white = (178, 72, 60), (128, 48, 44), (222, 170, 128), (156, 104, 58), (244, 244, 238)
    h = [0, 3][f % 2] if up else 0
    if up:
        # his staff, high above his head, and what comes from it
        for i in range(9):
            a = math.pi * (1.02 + 0.98 * i / 8)
            q = [15, 20][(i + f) % 2]
            p.line([(110 + q * math.cos(a), 26 + h + q * math.sin(a)), (110 + (q + 9) * math.cos(a), 26 + h + (q + 9) * math.sin(a))], (255, 236, 130), 4)
        p.d.arc([90, 13 + h, 112, 35 + h], 168, 40, fill=BLACK, width=8)
        p.line([(94, 100 + h), (108, 27 + h)], BLACK, 8).line([(94, 99 + h), (108, 27 + h)], wood, 5)
        p.d.arc([91, 14 + h, 111, 34 + h], 172, 40, fill=wood, width=5)
        for k in (-1, 1):                                   # sleeves, hands
            p.poly([(70 + 10 * k, 78), (70 + 22 * k, 46 + h), (70 + 38 * k, 52 + h), (70 + 24 * k, 92)], r)
            p.poly([(70 + 21 * k, 48 + h), (70 + 27 * k, 45 + h), (70 + 39 * k, 51 + h), (70 + 34 * k, 57 + h)], d, None)
            p.oval(70 + 32 * k - 7, 38 + h, 70 + 32 * k + 7, 53 + h, skin)
    p.poly([(52, 76), (88, 76), (100, 139), (40, 139)], r)
    p.poly([(61, 78), (79, 78), (84, 139), (56, 139)], (238, 226, 200))
    p.line([(41, 131), (99, 131)], (250, 214, 90), 3)
    p.line([(47, 106), (93, 106)], d, 5)
    if not up:
        p.line([(70, 140), (70, 98)], BLACK, 8).line([(70, 139), (70, 98)], wood, 5)
        p.poly([(52, 80), (46, 100), (64, 108), (68, 98), (60, 94)], r).poly([(88, 80), (94, 100), (76, 108), (72, 98), (80, 94)], r)
        p.oval(61, 90, 73, 102, skin).oval(67, 92, 79, 104, skin)
    p.oval(55, 44, 85, 78, skin)
    p.d.pieslice([51, 38, 89, 80], 180, 360, fill=white, outline=BLACK)               # hair, beard
    p.d.rectangle([59, 55, 81, 64], fill=skin)
    p.poly([(54, 62), (62, 68), (70, 66), (78, 68), (86, 62), (84, 84), (70, 100 if up else 92), (56, 84)], white)
    if up:
        p.oval(64, 69, 76, 79, (150, 60, 66))
    else:
        p.line([(65, 72), (75, 72)], (150, 90, 80), 2)
    for x in (64, 76):
        p.disc(x, 60, 2, BLACK, None)
        y = 53 if up else 55 - f % 2
        p.line([(x - 4, y), (x + 3, y)], (206, 206, 198), 2)
    return p


def lookout():
    """In the crow's nest, from above. Turns to and fro."""
    p = Pic(76, 76)
    blue, white, skin = (52, 98, 190), (250, 248, 240), (222, 170, 128)
    p.box(35, 6, 41, 30, (214, 164, 60)).box(33, 0, 43, 12, (246, 206, 104)).box(32, 0, 44, 3, (90, 60, 40))
    m = Image.new("L", p.im.size, 0)
    d = ImageDraw.Draw(m)
    d.ellipse([16, 34, 60, 56], fill=255)                   # shoulders, and sleeves up to the spyglass
    d.polygon([(17, 42), (28, 19), (36, 22), (31, 44)], fill=255)
    d.polygon([(59, 42), (48, 19), (40, 22), (45, 44)], fill=255)
    a = np.asarray(m) > 0
    yy = np.arange(76)[:, None]
    q = np.zeros((76, 76, 4), np.uint8)
    q[a] = (*white, 255)
    q[a & (yy % 8 < 3)] = (*blue, 255)
    p.im.alpha_composite(Pic_of(Image.fromarray(q)).outline().im)
    p.oval(28, 15, 37, 24, skin).oval(39, 15, 48, 24, skin)
    p.disc(38, 42, 10, (214, 60, 52))
    for x, y in ((33, 38), (40, 36), (37, 43), (32, 45), (43, 43), (38, 48)):
        p.d.rectangle([x, y, x + 1, y + 1], fill=(255, 255, 255))
    p.poly([(36, 51), (31, 60), (38, 55), (45, 60), (40, 51)], (214, 60, 52))
    return p


def tablets():
    p = Pic(64, 50)
    p.oval(2, 40, 60, 49, (0, 0, 0, 50), None)
    for x in (4, 32):
        p.d.pieslice([x, 2, x + 26, 30], 180, 360, fill=(196, 190, 180), outline=BLACK)
        p.d.rectangle([x, 16, x + 26, 45], fill=(196, 190, 180), outline=BLACK)
        p.d.rectangle([x + 1, 14, x + 25, 18], fill=(196, 190, 180))
        for y in range(13, 42, 6):
            p.line([(x + 6, y), (x + 20 - (y * 7) % 5, y)], (120, 114, 106), 2)
    return p


def thornbush(f=0):
    """It burns, and is not burnt."""
    p = Pic(66, 74)
    p.oval(8, 62, 58, 72, (0, 0, 0, 50), None)
    s = [0, 3, -3][f % 3]
    p.d.polygon([(10, 58), (6, 38), (14, 44), (14 + s, 16), (24, 32), (31 + s, 2), (40, 30), (50 + s, 14), (51, 42), (60, 36), (55, 58)], fill=(250, 150, 40), outline=(180, 60, 20))
    for x, y in ((18, 50), (30, 44), (43, 48), (24, 58), (38, 60), (50, 57), (14, 60)):
        p.disc(x, y, 9, (76, 150, 78), (40, 92, 50))
    for x, y in ((18, 48), (32, 42), (44, 47), (28, 57)):
        p.d.arc([x - 5, y - 5, x + 4, y + 4], 180, 300, fill=(140, 200, 110))
    p.d.polygon([(19, 56), (17, 42), (24, 47), (31 + s, 20), (37, 44), (46, 38), (45, 56)], fill=(255, 226, 90))
    return p


def beam():
    """The lighthouse's light, both ways."""
    q = 336
    p = Pic(q, q)
    m = q / 2
    for d in (0, math.pi):
        for w, r, a in ((0.20, 164, 46), (0.12, 164, 52)):
            pts = [(m, m)] + [(m + r * math.cos(d + w * t / 5), m + r * math.sin(d + w * t / 5)) for t in range(-5, 6)]
            l = Pic(q, q)
            l.d.polygon(pts, fill=(255, 244, 170, a))
            p.im.alpha_composite(l.im)
    return Pic_of(p.im)


def buoy(c=(226, 62, 52), light=(255, 240, 150)):
    p = Pic(56, 70)
    p.d.ellipse([4, 48, 52, 66], fill=(44, 118, 184), outline=(214, 238, 250))
    p.poly([(12, 54), (18, 40), (38, 40), (44, 54), (36, 60), (20, 60)], c)
    p.poly([(19, 40), (24, 18), (32, 18), (37, 40)], c)
    p.poly([(21, 32), (23, 24), (33, 24), (35, 32)], (250, 250, 244))
    p.box(23, 10, 33, 18, light).box(21, 7, 35, 10, (70, 74, 84))
    return p


def no_harps():
    """Saul has thought of the sea as well."""
    p = Pic(64, 92)
    p.d.ellipse([8, 70, 56, 88], fill=(44, 118, 184), outline=(214, 238, 250))
    p.poly([(16, 76), (21, 64), (43, 64), (48, 76), (40, 82), (24, 82)], (250, 206, 60))
    p.box(29, 46, 35, 66, (120, 84, 54))
    p.disc(32, 27, 25, (224, 48, 44)).disc(32, 27, 18, (250, 250, 246))
    h = tinted(base.originals()["harp0"], 0.62)
    p.im.alpha_composite(h, (32 - h.size[0] // 2, 28 - h.size[1] // 2))
    p = Pic_of(p.im)
    p.line([(19, 40), (45, 14)], BLACK, 8).line([(18, 41), (46, 13)], (224, 48, 44), 6)
    p.disc(32, 27, 25, None)
    return p


def crab(f=0, c=(230, 84, 56)):
    p = Pic(54, 42)
    p.oval(10, 30, 44, 40, (0, 0, 0, 40), None)
    k = 2 if f else 0
    for i, y in enumerate((20, 25, 30)):
        for d in (-1, 1):
            p.line([(27 + 10 * d, y), (27 + 19 * d, y - 3 + (k if i % 2 else -k)), (27 + 22 * d, y + 6)], shade(c, 0.62), 3)
    for d in (-1, 1):
        x, y = 27 + 16 * d, 9 - k
        p.line([(27 + 9 * d, 18), (x, y + 4)], BLACK, 5).line([(27 + 9 * d, 18), (x, y + 4)], c, 3)
        p.d.pieslice([x - 8, y - 8, x + 8, y + 8], 300 if d < 0 else 285, 255 if d < 0 else 240, fill=c, outline=BLACK)
    p.oval(12, 13, 42, 35, c)
    p.d.arc([15, 15, 39, 33], 190, 290, fill=shade(c, 1.45), width=2)
    for d in (-1, 1):
        p.line([(27 + 5 * d, 15), (27 + 5 * d, 9)], BLACK, 2)
        p.disc(27 + 5 * d, 7, 4, (255, 255, 255)).disc(27 + 5 * d, 8, 1, BLACK)
    p.d.arc([21, 18, 33, 28], 20, 160, fill=shade(c, 0.45), width=2)
    return p


def turtle(f=0):
    """An island that swims: a sea turtle with a palm on her back."""
    p = Pic(196, 168)
    c, d = (118, 176, 110), (84, 138, 84)
    p.d.ellipse([26, 34, 176, 152], fill=(44, 118, 184))
    s = [6, -6][f % 2]
    for k in (-1, 1):
        y = lambda v: 92 + k * v
        p.poly([(62, y(38)), (44, y(58)), (34 + s, y(74)), (50 + s, y(75)), (76, y(60)), (88, y(48))], c)
        p.poly([(132, y(40)), (150, y(52)), (162 - s, y(56)), (158 - s, y(46)), (142, y(32))], c)
        p.line([(58, y(52)), (46 + s, y(68))], d, 3)
    p.poly([(168, 86), (184, 92), (168, 98)], c)
    p.oval(8, 72, 52, 112, c)                               # her head, to the left
    for k in (-1, 1):
        p.disc(24, 92 + 13 * k, 6, (255, 255, 255)).disc(22, 92 + 13 * k, 3, BLACK, None)
    p.d.arc([12, 82, 36, 102], 115, 245, fill=shade(c, 0.45), width=2)
    p.oval(40, 44, 172, 140, (150, 104, 62))                # the shell
    p.oval(46, 49, 166, 134, (182, 132, 78))
    for x in (70, 105, 140):
        p.line([(x, 50), (x, 134)], (150, 104, 62), 3)
    p.line([(48, 92), (164, 92)], (150, 104, 62), 3)
    p.oval(60, 56, 152, 124, (236, 214, 158), (196, 164, 106))
    p.oval(70, 62, 144, 114, (122, 184, 92), (84, 146, 62))
    p.im.alpha_composite(palm(38, 7, 0.4, 5).im, (64, 40))
    p = Pic_of(p.im)
    p.box(126, 104, 144, 117, (164, 104, 54)).line([(126, 109), (144, 109)], BLACK).box(133, 107, 137, 112, (250, 214, 70))
    return p


def palm(size=56, n=8, turn=0.0, seed=1):
    """A coconut palm from above, [size] pixels from its heart to a leaf's tip."""
    rng = np.random.default_rng(seed)
    q = 2 * size + 10
    p = Pic(q, q)
    c = q / 2
    for k, i in enumerate(list(range(0, n, 2)) + list(range(1, n, 2))):
        a = turn + i * 2 * math.pi / n + rng.uniform(-0.12, 0.12)
        r = size * rng.uniform(0.86, 1.0)
        g = (52, 138, 78) if k < (n + 1) // 2 else (86, 178, 92)
        line = curve((c, c), (c + 0.55 * r * math.cos(a + 0.24), c + 0.55 * r * math.sin(a + 0.24)), (c + r * math.cos(a), c + r * math.sin(a)), 12)
        w = [(4 + 0.30 * size * math.sin(math.pi * min(1, (j / 12) ** 0.7)) ** 0.8) for j in range(13)]
        w[-1] = 1
        e = ribbon(line, w)
        jag = []
        m = len(e) // 2
        for j, (x, y) in enumerate(e):
            jag.append((x, y))
            i2 = j if j < m else len(e) - 1 - j
            if 1 < i2 < m - 1 and j + 1 < len(e) and size > 30:
                x2, y2 = e[j + 1]
                l = line[min(12, i2)]
                jag.append(((x + x2) / 2 * 0.70 + l[0] * 0.30, (y + y2) / 2 * 0.70 + l[1] * 0.30))
        p.poly(jag, g)
        p.line(line, shade(g, 0.72))
    r = max(3, size // 9)
    for a in (0.5, 2.6, 4.6):
        p.disc(c + 1.5 * r * math.cos(a), c + 1.5 * r * math.sin(a), r, (136, 90, 54))
        p.dot(int(c + 1.5 * r * math.cos(a) - 1), int(c + 1.5 * r * math.sin(a) - 1), (206, 160, 110))
    return p


def bottle():
    p = Pic(66, 40)
    p.d.ellipse([4, 14, 60, 38], fill=(44, 118, 184), outline=(214, 238, 250))
    q = Pic(66, 40)
    q.d.rounded_rectangle([8, 10, 42, 28], 6, fill=(150, 222, 196, 235), outline=BLACK)
    q.poly([(42, 13), (48, 16), (56, 16), (56, 22), (48, 22), (42, 25)], (150, 222, 196, 235))
    q.box(54, 14, 61, 24, (190, 138, 88))
    q.d.rectangle([14, 13, 36, 25], fill=(252, 244, 220), outline=(170, 140, 90))
    q.im.alpha_composite(base.tiny_note((190, 60, 60), None, 0.5).im, (20, 13))
    q.d = ImageDraw.Draw(q.im)
    q.line([(12, 12), (38, 12)], (232, 250, 244))
    p.im.alpha_composite(turned(q, -14).resize(turned(q, -14).size), (0, -8) if False else (0, 0))
    return Pic_of(p.im)


def rower(f=0):
    """He has seen where the water goes."""
    p = Pic(176, 124)
    p.d.ellipse([26, 34, 160, 96], fill=(44, 118, 184))
    b = turned(rowing_boat(48, 116, (206, 92, 66)), -90)
    p.im.alpha_composite(b, (34, 40))
    p = Pic_of(p.im)
    a = [-0.75, 0.1, 0.8, 0.1][f % 4]
    for k in (-1, 1):
        x, y = 92, 64 + 20 * k
        e = (x - 46 * math.sin(a), y + 34 * k * math.cos(a) + 4 * k)
        p.line([(x + 14 * math.sin(a), y - 12 * k), e], BLACK, 6).line([(x + 14 * math.sin(a), y - 12 * k), e], (222, 180, 122), 4)
        p.disc(e[0], e[1], 7, (222, 180, 122))
        if f % 4 != 2:
            p.d.arc([e[0] - 12, e[1] - 6, e[0] + 12, e[1] + 8], 0, 360, fill=(230, 244, 252), width=2)
        hx = 100 + 8 * math.sin(a)
        p.line([(108, 64 + 9 * k), (hx, 64 + 12 * k)], BLACK, 8).line([(108, 64 + 9 * k), (hx, 64 + 12 * k)], (222, 170, 128), 6)
    p.oval(98 + 5 * a, 52, 122 + 5 * a, 77, (250, 206, 60))
    p.disc(108 + 6 * a, 64, 10, (222, 170, 128))
    p.d.pieslice([98 + 6 * a, 54, 118 + 6 * a, 74], 280, 80, fill=(96, 60, 40), outline=BLACK)
    for k in (-1, 1):                                       # wide eyes
        p.disc(103 + 6 * a, 64 + 4 * k, 3, (255, 255, 255)).dot(102 + 6 * a, 64 + 4 * k, BLACK)
    rng = np.random.default_rng(f)
    for i in range(4):                                      # sweat
        t = rng.uniform(-1.2, 1.2)
        x, y = 114 + 24 * math.cos(t), 62 + 22 * math.sin(t) - 8
        p.poly([(x, y - 5), (x + 3, y + 1), (x, y + 4), (x - 3, y + 1)], (190, 232, 252))
    for i in range(4):                                      # the pull of the water
        y = 40 + 16 * i
        x = 146 + (f * 7 + i * 11) % 18
        p.line([(x, y), (x + 14, y)], (230, 244, 252), 2)
    return p


def brink(f=0, n=4):
    """[n] rows of water going over the edge of the world."""
    p = Pic(150, n * 48)
    rng = np.random.default_rng(20)
    for i in range(n * 6):
        y = int(rng.uniform(2, n * 48 - 6))
        l, x0 = rng.uniform(20, 58), rng.uniform(0, 1)
        x = 14 + ((x0 + f / 3) % 1) * 104
        c = (246, 251, 254) if i % 3 else (196, 232, 250)
        p.d.rectangle([x, y, min(148, x + l * (1 - 0.3 * (x - 14) / 104)), y + (3 if i % 2 else 2)], fill=c)
    return p


def fish_jump(f=0, c=(250, 170, 50), d=(226, 92, 56)):
    p = Pic(84, 66)
    t = [None, 0.2, 0.5, 0.8, None][f % 5]
    w = (214, 238, 250)
    if t is None:
        x = 14 if f == 0 else 70
        ripples(p, x, 56, 9 if f == 0 else 12)
        for a in (-0.7, 0, 0.7):
            p.disc(x + 11 * a, 47 - 5 * (a == 0), 2, (240, 250, 255), None)
        return p
    way = curve((14, 60), (42, -30), (70, 60), 40)
    x, y = way[int(t * 40)]
    a = math.atan2(way[int(t * 40) + 2][1] - way[int(t * 40) - 2][1], way[int(t * 40) + 2][0] - way[int(t * 40) - 2][0])
    q = Pic(44, 30)
    q.poly([(12, 15), (2, 5), (5, 15), (2, 25)], d)
    q.oval(9, 6, 38, 24, c)
    q.poly([(18, 7), (28, 1), (30, 7)], d)
    q.d.pieslice([24, 6, 38, 24], 270, 90, fill=shade(c, 1.4))
    q.disc(31, 13, 3, (255, 255, 255)).dot(32, 13, BLACK)
    im = turned(q, math.degrees(a))
    p.im.alpha_composite(im, (max(0, int(x - im.size[0] / 2)), max(0, int(y - im.size[1] / 2))))
    p = Pic_of(p.im)
    if f == 1:
        ripples(p, 14, 56, 12)
    if f == 3:
        ripples(p, 70, 56, 8)
    return p


def school(f=0):
    """Small fish that keep together, in the shape of a note."""
    p = Pic(168, 176)
    cells = []
    for y in np.arange(18, 140, 15):
        cells.append((104, y))
    cells += [(118, 24), (131, 32), (141, 43), (146, 57), (118, 40), (130, 49)]
    for y, xs in ((128, (62, 78, 92)), (141, (48, 64, 80, 95)), (154, (52, 68, 84))):
        cells += [(x, y) for x in xs]
    rng = np.random.default_rng(4)
    c = [(255, 214, 80), (250, 178, 60), (255, 226, 120)]
    for i, (x, y) in enumerate(cells):
        x, y = x + rng.uniform(-2, 2), y + rng.uniform(-2, 2)
        k = 1 if (i + f) % 2 else -1
        q = c[i % 3]
        p.poly([(x + 5, y), (x + 12, y - 4 + k * 2), (x + 12, y + 4 + k * 2)], shade(q, 0.8), (60, 70, 90))
        p.oval(x - 7, y - 4, x + 7, y + 4, q, (60, 70, 90))
        p.dot(x - 4, y - 1, BLACK)
    return p


def periscope(f=0):
    """Who may that be, under the water?"""
    p = Pic(64, 78)
    p.d.ellipse([10, 58, 54, 76], fill=(44, 118, 184))
    ripples(p, 32, 67, 21)
    g = (124, 134, 146)
    k = [1, 1, 0, -1, -1, 0][f % 6]
    p.box(27, 30, 37, 68, g).line([(29, 32), (29, 66)], shade(g, 1.5), 2)
    p.box(24, 26, 40, 34, shade(g, 0.8))
    if k:
        x = 32 + 13 * k
        p.poly([(32 - 9 * k, 14), (32 + 10 * k, 14), (32 + 10 * k, 29), (32 - 9 * k, 29)], g)
        p.oval(x - 6, 12, x + 6, 31, shade(g, 0.6)).oval(x - 4, 15, x + 4, 28, (170, 226, 250)).disc(x, 20, 2, (255, 255, 255), None)
    else:
        p.oval(21, 11, 43, 32, g).oval(25, 14, 39, 29, (170, 226, 250)).disc(32, 21, 4, BLACK, None).disc(30, 19, 1, (255, 255, 255), None)
    p.poly([(23, 13), (21, 2), (27, 7), (32, 0), (37, 7), (43, 2), (41, 13)], (255, 216, 0))
    return p


def serpent(f=0):
    """Leviathan as an old gentleman, taking his bath."""
    p = Pic(336, 136)
    c, b = (92, 178, 132), (246, 226, 140)
    s = [3, -3][f % 2]
    base_y = 112
    q = Pic(336, 136)
    for i, (x, r) in enumerate(((286, 17), (226, 25), (158, 31))):          # three humps
        d = [s, -s, s][i]
        q.d.pieslice([x - r - 12, base_y - 2 * r - 6 + d, x + r + 12, base_y + 2 * r + d], 180, 360, fill=c, outline=BLACK)
        q.d.pieslice([x - r + 6, base_y - 2 * r + 20 + d, x + r - 6, base_y + 2 * r + d], 180, 360, fill=(58, 140, 206), outline=BLACK)
        for k in range(-2, 3):
            t = -math.pi / 2 + k * 0.42
            X, Y = x + (r + 12) * math.cos(t), base_y - 3 + d + (2 * r + 3) * math.sin(t)
            q.poly([(X - 5, Y + 3), (X + 5, Y + 3), (X + 2, Y - 8)], (232, 120, 84))
        for k in (-1, 0, 1):
            t = -math.pi / 2 + k * 0.7
            q.disc(x + (r + 3) * math.cos(t), base_y - 2 + d + (2 * r - 8) * math.sin(t), 3, b, None)
    q.poly(ribbon(curve((318, base_y + 10), (322, base_y - 26 - s), (332, base_y - 38 - s), 6), [16, 14, 11, 8, 6, 4, 2]), c)
    neck = curve((106, base_y + 20), (112, 34 + s), (74, 36 + s), 14)
    q.poly(ribbon(neck, [44 - 1.2 * j for j in range(15)]), c)
    for j in range(2, 13, 2):
        x, y = neck[j]
        q.d.arc([x - 20, y - 5, x + 4, y + 7], 60, 180, fill=shade(c, 0.7), width=2)
    q.poly([(24, 46 + s), (22, 34 + s), (40, 20 + s), (66, 14 + s), (90, 22 + s), (94, 44 + s), (74, 58 + s), (40, 58 + s)], c)
    q.poly([(24, 46 + s), (40, 58 + s), (74, 58 + s), (70, 48 + s), (44, 46 + s)], b)
    q.line([(26, 45 + s), (46, 48 + s), (68, 44 + s), (74, 38 + s)], shade(c, 0.4), 2)
    q.dot(27, 37 + s, BLACK).dot(28, 37 + s, BLACK).dot(28, 38 + s, BLACK)
    q.poly([(78, 18 + s), (92, 4 + s), (92, 24 + s)], (232, 120, 84)).poly([(64, 15 + s), (70, 0 + s), (80, 19 + s)], (232, 120, 84))
    q.disc(54, 30 + s, 9, (255, 255, 255)).disc(51, 31 + s, 4, BLACK, None)      # with an eyeglass
    q.disc(54, 30 + s, 11, None, (214, 168, 24)).disc(54, 30 + s, 12, None, (214, 168, 24)).line([(65, 34 + s), (80, 60 + s)], (214, 168, 24), 1)
    q.poly([(34, 45 + s), (20, 50 + s), (15, 59 + s), (28, 58 + s), (36, 51 + s), (46, 60 + s), (60, 60 + s), (54, 51 + s), (42, 45 + s)], (250, 250, 250))  # moustache
    a = np.array(q.im)
    a[base_y + 2:] = 0
    p.im.alpha_composite(Image.fromarray(a))
    p = Pic_of(p.im)
    for x, r in ((284, 30), (226, 40), (158, 46), (102, 30), (320, 14)):
        ripples(p, x, base_y + 2, r)
    return p


# ------------------------------------------------------------- on dry ground

def barnacles(cells=3, seed=1, skin=(63, 84, 134)):
    """What grows on a fold of the whale's skin, [cells] long: between the
    places where Saul may stand, so that his helmet isn't one of them."""
    rng = np.random.default_rng(seed)
    p = Pic(64, cells * 48 + 16)
    spots = []
    for row in range(cells + 1):
        side = (row + seed) % 2
        for dx, dy, r in ((13, 1, 9), (26, -5, 6), (22, 9, 5), (9, 14, 5), (10, -13, 6)):
            if row in (0, cells) and r == 5 or rng.random() < 0.15:
                continue
            x = 64 - dx if side else dx
            spots.append((x + rng.uniform(-1.5, 1.5), 8 + row * 48 + dy * 0.8 + rng.uniform(-1.5, 1.5) + (10 if row == 0 else -10 if row == cells else 0), r))
    for x, y, r in spots:
        p.d.ellipse([x - r + 3, y - r + 4, x + r + 3, y + r + 4], fill=(*shade(skin, 0.55), 255))
    for x, y, r in sorted(spots, key=lambda s: s[1]):
        c = [(226, 214, 190), (212, 200, 178), (236, 226, 206)][int(rng.integers(0, 3))]
        p.disc(x, y, r, c)
        if r > 6:
            for k in range(7):
                a = k * math.tau / 7 + x
                p.line([(x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a)), (x + (r - 1) * math.cos(a), y + (r - 1) * math.sin(a))], shade(c, 0.78))
        p.disc(x, y, max(2, r * 0.42), (104, 90, 96), None)
    return p


def _bend(pts):
    from worldlib import spline
    return [tuple(v) for v in spline(pts, 5.0)]


def flag(f=0, king=False):
    """The ship's pennant: a harp's worth of blue and gold. The king's own is
    red, with a crown."""
    p = Pic(92, 40)
    s = [0, 5, 0, -5][f % 4]
    top = [(6, 6), (28, 6 + s), (54, 9 - s), (88, 18 + s)]
    low = [(6, 32), (28, 30 + s), (54, 27 - s), (88, 18 + s)]
    p.poly([tuple(v) for v in _bend(top)] + [tuple(v) for v in _bend(low)][::-1], (206, 48, 48) if king else (52, 98, 190))
    if king:
        y = 18 + s // 2
        p.poly([(18, y + 7), (16, y - 6), (22, y), (26, y - 8), (30, y), (36, y - 6), (34, y + 7)], (252, 216, 70))
    else:
        p.line([((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(_bend(top), _bend(low))][:-3], (250, 214, 90), 5)
    p.disc(5, 19, 4, (214, 164, 104))
    return p


# ------------------------------------------------- Saul's galley (painted)

GOLD = (244, 198, 66)


def golden_saul():
    """The figurehead: who else."""
    p = Pic(62, 74)
    g, d = GOLD, shade(GOLD, 0.72)
    p.poly([(12, 72), (14, 58), (24, 50), (38, 50), (48, 58), (50, 72)], g)
    p.line([(20, 72), (24, 58)], d, 2).line([(42, 72), (38, 58)], d, 2)
    p.poly([(16, 34), (18, 46), (24, 56), (31, 62), (38, 56), (44, 46), (46, 34)], d)           # the beard
    p.oval(17, 18, 45, 48, g)
    p.poly([(19, 38), (24, 40), (31, 37), (38, 40), (43, 38), (40, 50), (31, 56), (22, 50)], d)
    p.d.arc([25, 38, 37, 46], 200, 340, fill=BLACK, width=1)
    for k in (-1, 1):                                       # looking down on everybody
        p.line([(31 + 4 * k, 27 - 1), (31 + 11 * k, 25 - 1)], shade(GOLD, 0.5), 2)
        p.d.arc([31 + 7 * k - 4, 28, 31 + 7 * k + 4, 34], 20, 160, fill=BLACK, width=1)
    p.line([(31, 29), (33, 35), (30, 36)], shade(GOLD, 0.55), 1)
    p.poly([(14, 22), (11, 5), (21, 13), (31, 1), (41, 13), (51, 5), (48, 22)], (255, 222, 96))
    for x, c in ((21, (214, 52, 52)), (31, (60, 110, 220)), (41, (214, 52, 52))):
        p.disc(x, 18, 2, c)
    return p


def throne():
    """From above: the back, the arms, a cushion."""
    p = Pic(64, 62)
    p.d.rounded_rectangle([10, 14, 60, 60], 6, fill=(0, 0, 0, 60))
    p.d.rounded_rectangle([6, 8, 54, 52], 5, fill=shade(GOLD, 0.8), outline=BLACK)
    p.d.rounded_rectangle([14, 16, 46, 50], 7, fill=(196, 44, 52), outline=BLACK)
    p.d.arc([18, 20, 42, 46], 180, 300, fill=(232, 100, 100), width=2)
    p.disc(30, 33, 2, shade(GOLD, 0.8))
    p.d.rounded_rectangle([3, 2, 57, 13], 4, fill=GOLD, outline=BLACK)
    for x in (8, 19, 30, 41, 52):
        p.disc(x, 5, 3, (255, 226, 110))
    return p


def spear_barrel(r=15):
    """What he throws all day must come from somewhere."""
    p = Pic(64, 66)
    m = 32
    p.d.ellipse([m - r + 3, m - r + 6, m + r + 5, m + r + 8], fill=(0, 0, 0, 60))
    p.disc(m, m, r, (118, 74, 44)).disc(m, m, r - 3, (70, 44, 30))
    for a, l in ((-2.5, 25), (-1.9, 28), (-1.45, 26), (-0.9, 29), (-0.35, 24), (0.4, 22), (2.8, 22)):
        c, s = math.cos(a), math.sin(a)
        q = lambda u, v: (m + c * u - s * v, m + s * u + c * v)
        p.line([q(3, 0), q(l - 7, 0)], BLACK, 5).line([q(3, 0), q(l - 7, 0)], (190, 122, 66), 3)
        p.poly([q(l, 0), q(l - 8, 4), q(l - 6, 0), q(l - 8, -4)], (206, 210, 216))
    return p


def crowned_shield():
    p = Pic(26, 26)
    p.disc(12, 12, 11, GOLD).disc(12, 12, 9, (176, 40, 52))
    p.poly([(7, 16), (6, 8), (10, 12), (12, 7), (14, 12), (18, 8), (17, 16)], GOLD, None)
    return p


def bell_buoy():
    """What the gong stands on, out in the water: a ring of floats and a deck of boards."""
    p = Pic(104, 100)
    p.d.ellipse([6, 14, 96, 92], fill=(44, 118, 184), outline=(214, 238, 250))
    p.d.ellipse([14, 20, 88, 82], fill=(44, 118, 184), outline=None)
    m, n = 51, 48
    for i in range(12):
        a, b = i * 30 - 90, i * 30 - 60
        p.d.pieslice([m - 34, n - 30, m + 34, n + 30], a, b, fill=(232, 74, 60) if i % 2 == 0 else (250, 248, 240))
    p.d.ellipse([m - 34, n - 30, m + 34, n + 30], fill=None, outline=BLACK)
    p.d.ellipse([m - 25, n - 21, m + 25, n + 21], fill=(196, 148, 92), outline=BLACK)
    for x in range(-18, 25, 9):
        h = 20 * math.sqrt(max(0, 1 - (x / 25) ** 2))
        p.line([(m + x, n - h), (m + x, n + h)], (150, 104, 62))
    return p


# ------------------------------------------------------------- the whale's tongue

def tongue_tip(f=0):
    """Its end lies on the bottom of the sea, or floats when the water is
    back; now and then it licks. To the left; the painted part goes on at the
    right edge."""
    h = [44, 50, 44, 38][f % 4]
    p = Pic(122, 106)
    x1, m = 61 + 30, 53                                     # (four pixels over it, for no seam to show)
    q = lambda g, k=1.0: [(x1 - 26 - (h + g) * k * math.sin(a), m + (48 + g) * k * math.cos(a)) for a in [math.pi * i / 28 for i in range(29)]]
    p.d.polygon([(x + 5, y + 9) for x, y in q(0)] + [(x1, m - 39), (x1, m + 57)], fill=(0, 0, 0, 46))
    p.d.polygon(q(2) + [(x1, m - 50), (x1, m + 50)], fill=BLACK)
    p.d.polygon(q(0) + [(x1, m - 48), (x1, m + 47)], fill=TONGUE)
    p.d.polygon(q(0, 0.86) + [(x1, m - 41), (x1, m + 41)], fill=shade(TONGUE, 1.07))
    p.line([(x1, m), (x1 - 26 - h * 0.45, m)], shade(TONGUE, 0.90), 4)
    for x, y in ((-30, -24), (-44, -12), (-40, 14), (-26, 27), (-12, -30), (-10, 20)):
        x, y = x1 - 14 + x * h / 50, m + y
        p.dot(x, y, shade(TONGUE, 0.86)).dot(x + 1, y, shade(TONGUE, 0.86))
    return p


def jonah(f=0):
    """At home on the whale: a deck chair, a sunshade, a book."""
    p = Pic(150, 132)
    p.oval(22, 96, 128, 122, (0, 0, 0, 60), None)
    p.line([(98, 112), (98, 26)], BLACK, 6).line([(98, 112), (98, 26)], (236, 232, 220), 4)
    # the chair and the man in it
    p.line([(30, 112), (74, 74)], BLACK, 5).line([(30, 112), (74, 74)], (176, 122, 66), 3)
    p.line([(24, 76), (74, 114)], BLACK, 5).line([(24, 76), (74, 114)], (176, 122, 66), 3)
    p.poly([(14, 62), (22, 58), (48, 92), (78, 92), (80, 98), (44, 99)], (232, 100, 84))
    p.line([(20, 62), (47, 94), (78, 95)], (250, 248, 240), 2)
    p.poly([(26, 58), (42, 54), (58, 84), (46, 92)], (92, 160, 170))               # shirt
    p.poly([(48, 84), (84, 78), (92, 92), (100, 92), (100, 98), (86, 99), (80, 89), (52, 95)], (238, 214, 140))
    p.oval(94, 90, 106, 99, (222, 170, 128))
    p.disc(27, 47, 13, (222, 170, 128))
    p.d.pieslice([13, 33, 41, 61], 175, 330, fill=(84, 56, 44), outline=BLACK)
    p.poly([(26, 52), (40, 50), (40, 60), (30, 63), (22, 58)], (84, 56, 44))
    p.line([(33, 46), (35, 46)], BLACK, 2)
    y = [0, 0, 0, -2][f % 4]                         # a page turns
    p.poly([(46, 60 + y), (58, 50 + y), (62, 62 + y), (50, 72 + y)], (250, 246, 232)).poly([(58, 50 + y), (70, 48 + y), (74, 60 + y), (62, 62 + y)], (250, 246, 232))
    if f % 4 == 3:
        p.poly([(58, 50 + y), (62, 40 + y), (68, 52 + y), (62, 62 + y)], (255, 255, 255))
    p.line([(41, 62), (52, 68)], BLACK, 6).line([(41, 62), (52, 68)], (222, 170, 128), 4)
    # the sunshade
    c = [(240, 190, 60), (250, 248, 240)]
    n = 7
    for i in range(n):
        a, b = 180 + 180 * i / n, 180 + 180 * (i + 1) / n
        pts = [(98 + 48 * math.cos(math.radians(a + (b - a) * t / 6)), 44 + 40 * math.sin(math.radians(a + (b - a) * t / 6))) for t in range(7)]
        p.poly([(98, 6)] + pts, c[i % 2])
    p.disc(98, 5, 3, (226, 62, 52))
    # tea on a crate
    p.box(112, 84, 136, 106, (196, 150, 92)).line([(112, 95), (136, 95)], (130, 90, 54))
    p.box(118, 75, 128, 84, (250, 248, 240)).d.arc([125, 76, 133, 83], 270, 90, fill=BLACK, width=2)
    for i in range(2):
        x = 120 + 5 * i
        p.line([(x, 72), (x + (2 if (f + i) % 2 else -2), 67), (x, 62)], (255, 255, 255, 210), 2)
    return p


def seal(f=0):
    """With a ball."""
    p = Pic(78, 100)
    c = (112, 118, 136)
    p.oval(8, 86, 70, 98, (0, 0, 0, 50), None)
    k = [-2, 0, 2, 0][f % 4]
    p.poly([(60, 82), (76, 76), (72, 86), (76, 95), (60, 92)], c)
    p.poly(ribbon(curve((64, 88), (28, 96), (30, 52), 12), [14, 18, 22, 26, 29, 31, 32, 31, 30, 28, 26, 24, 22]), c)
    p.poly([(22, 74), (8, 92), (24, 93), (34, 82)], shade(c, 0.85))
    p.oval(18 + k // 2, 36, 42 + k // 2, 62, c)
    p.d.rectangle([24, 52, 38, 66], fill=c)
    p.poly([(23 + k // 2, 43), (29 + k // 2, 30), (36 + k // 2, 43)], c)
    p.oval(26 + k // 2, 27, 33 + k // 2, 33, (50, 50, 60))
    p.disc(25 + k // 2, 46, 2, BLACK, None).disc(35 + k // 2, 46, 2, BLACK, None)
    for s in (-1, 1):
        p.line([(30 + k // 2 + 3 * s, 38), (30 + k // 2 + 11 * s, 36)], (230, 232, 240))
    b = Pic(30, 30)
    b.disc(14, 14, 13, (250, 250, 244))
    for i in range(3):
        a = math.radians(120 * i + 40 * f)
        pts = [(14, 14)] + [(14 + 13 * math.cos(a + t * 0.26), 14 + 13 * math.sin(a + t * 0.26)) for t in range(5)]
        b.d.polygon(pts, fill=[(226, 62, 52), (47, 107, 224), (250, 206, 60)][i])
    b.disc(14, 14, 13, None).disc(14, 14, 3, (250, 250, 244))
    p.im.alpha_composite(b.im, (15 + k, 0 if f % 2 == 0 else 1))
    return Pic_of(p.im)


def parrot(f=0):
    p = Pic(52, 74)
    p.box(22, 44, 29, 72, (150, 104, 62)).box(10, 42, 42, 47, (176, 126, 76))
    k = [0, 0, 3, 0][f % 4]
    p.poly([(26, 40), (34, 40), (36, 62), (30, 58), (26, 62)], (47, 107, 224))
    p.oval(16, 16, 38, 45, (224, 60, 49))
    p.d.pieslice([24, 18, 42, 46], 290, 120, fill=(250, 206, 60), outline=BLACK)
    p.d.pieslice([27, 25, 42, 46], 300, 120, fill=(47, 107, 224), outline=BLACK)
    p.disc(22 - k, 13, 10, (224, 60, 49))
    p.disc(19 - k, 12, 5, (250, 250, 246)).disc(18 - k, 12, 2, BLACK, None)
    p.d.pieslice([4 - k, 7, 20 - k, 25], 180, 330, fill=(60, 60, 70), outline=BLACK)
    for x in (22, 28):
        p.line([(x, 44), (x, 48)], (240, 170, 60), 3)
    return p


def bather():
    """A sheep on holiday."""
    p = Pic(84, 84)
    p.d.ellipse([6, 10, 78, 80], fill=(44, 118, 184))
    p.disc(41, 42, 33, (246, 130, 170))
    for i in range(6):
        a = i * math.pi / 3
        p.d.pieslice([8, 9, 74, 75], math.degrees(a), math.degrees(a) + 26, fill=(255, 246, 250))
    p.disc(41, 42, 33, None).disc(41, 42, 19, (44, 118, 184))
    q = base.sheep(0)
    p.im.alpha_composite(q, (18, 20))
    p = Pic_of(p.im)
    p.box(33, 25, 40, 30, (30, 30, 36)).box(43, 25, 50, 30, (30, 30, 36)).line([(33, 26), (50, 26)], BLACK, 2)
    # a coconut with a straw
    p.disc(66, 22, 8, (136, 90, 54)).disc(66, 21, 5, (250, 248, 240)).line([(67, 21), (73, 8)], (226, 62, 52), 2)
    return p


def cat(f=0):
    """Fishing with her tail."""
    p = Pic(62, 66)
    c = (120, 124, 136)
    s = [0, 3, 0, -3][f % 4]
    p.line(curve((36, 34), (56, 34), (50 + s, 62), 8), BLACK, 8).line(curve((36, 34), (56, 34), (50 + s, 61), 8), c, 5)
    p.oval(12, 18, 42, 44, c)
    for y in (24, 30, 36):
        p.line([(30, y), (40, y - 1)], shade(c, 0.66), 2)
    p.poly([(8, 12), (8, 0), (17, 6)], c).poly([(20, 6), (29, 0), (29, 12)], c)
    p.oval(6, 4, 31, 26, c)
    for x in (13, 24):
        p.disc(x, 14, 3, (250, 220, 80)).line([(x, 12), (x, 16)], BLACK)
    p.poly([(16, 19), (21, 19), (18, 22)], (240, 140, 160))
    for k in (-1, 1):
        p.line([(18 + 5 * k, 20), (18 + 15 * k, 19)], (240, 240, 244))
    p.oval(12, 36, 22, 45, shade(c, 1.4)).oval(24, 37, 34, 46, shade(c, 1.4))
    return p


def glitter(f=0, c=(255, 255, 255)):
    p = Pic(26, 26)
    r = [3, 8, 12, 7][f % 4]
    p.poly(base.star_points(12.5, 12.5, r, max(1, r * 0.22)), c, None)
    return p


# ------------------------------------------------- painted into the scenery

def boulder(w=52, h=46, seed=1, c=(158, 152, 146)):
    rng = np.random.default_rng(seed)
    p = Pic(w + 8, h + 10)
    n = 12
    pts = [(w / 2 + 1 + math.cos(2 * math.pi * i / n) * w / 2 * rng.uniform(0.88, 1.0),
            h / 2 + 1 + math.sin(2 * math.pi * i / n) * h / 2 * rng.uniform(0.88, 1.0)) for i in range(n)]
    p.d.polygon([(x + 5, y + 7) for x, y in pts], fill=(0, 0, 0, 60))
    p.poly(pts, shade(c, 0.72))
    m = lambda k, dy: [(w / 2 + (x - w / 2) * k, h / 2 + (y - h / 2) * k + dy) for x, y in pts]
    p.d.polygon(m(0.90, -3), fill=c)
    p.d.polygon([(x - 2, y) for x, y in m(0.52, -h * 0.15)], fill=shade(c, 1.34))
    p.poly(pts, None)
    for _ in range(2):
        x, y = w * rng.uniform(0.35, 0.65), h * rng.uniform(0.5, 0.75)
        p.line([(x, y), (x + rng.uniform(4, 9), y + rng.uniform(-4, 5)), (x + rng.uniform(8, 15), y + rng.uniform(-2, 7))], shade(c, 0.6))
    return p


def shrub(seed=1, r=20, c=(70, 156, 82), flower=(240, 90, 120)):
    rng = np.random.default_rng(seed)
    p = Pic(2 * r + 22, 2 * r + 22)
    m = r + 9
    p.disc(m + 4, m + 6, r + 2, (0, 0, 0, 55), None)
    q = Pic(2 * r + 22, 2 * r + 22)
    for i in range(9):
        a = i * 2 * math.pi / 9 + rng.uniform(-0.2, 0.2)
        q.disc(m + r * 0.62 * math.cos(a), m + r * 0.62 * math.sin(a), r * 0.42, c if i % 2 else shade(c, 0.88), None)
    q.disc(m, m, r * 0.7, c, None)
    q.outline()
    p.im.alpha_composite(q.im)
    p = Pic_of(p.im)
    for i in range(7):
        a, d = rng.uniform(0, 2 * math.pi), r * rng.uniform(0.1, 0.72)
        x, y = m + d * math.cos(a), m + d * math.sin(a)
        p.d.arc([x - 5, y - 4, x + 5, y + 5], 190, 320, fill=shade(c, 1.45))
    if flower:
        for i in range(4):
            a, d = rng.uniform(0, 2 * math.pi), r * rng.uniform(0.2, 0.75)
            x, y = m + d * math.cos(a), m + d * math.sin(a)
            for k in range(5):
                p.disc(x + 3 * math.cos(k * 1.257), y + 3 * math.sin(k * 1.257), 2, flower, None)
            p.disc(x, y, 1, (255, 230, 90), None)
    return p


def lighthouse():
    p = Pic(196, 196)
    p.poly([(8, 184), (4, 158), (28, 140), (58, 132), (138, 132), (168, 142), (190, 162), (184, 186), (148, 193), (46, 193)], (150, 144, 140))
    p.d.polygon([(30, 160), (42, 146), (68, 138), (132, 138), (156, 148), (164, 162), (118, 168), (68, 168)], fill=(176, 170, 164))
    for x, y in ((22, 174), (56, 180), (146, 180), (166, 170)):
        p.line([(x, y), (x + 10, y - 4), (x + 18, y)], (112, 106, 104), 2)
    m = 98
    l = lambda t: m - 37 + 13 * t               # its sides, t = 0 at the foot, 1 at the top
    y = lambda t: 168 - 110 * t
    for i in range(5):
        a, b = i / 5, (i + 1) / 5
        c = (222, 62, 54) if i % 2 == 0 else (250, 248, 240)
        r = lambda t: 2 * m - l(t)
        p.poly([(l(a), y(a)), (r(a), y(a)), (r(b), y(b)), (l(b), y(b))], c)
        p.d.polygon([(r(a) - 14, y(a) - 1), (r(a) - 1, y(a) - 1), (r(b) - 1, y(b) + 1), (r(b) - 13, y(b) + 1)], fill=shade(c, 0.82))
    p.d.pieslice([m - 14, 130, m + 14, 164], 180, 360, fill=(96, 62, 44), outline=BLACK)
    p.box(m - 14, 146, m + 14, 168, (96, 62, 44)).line([(m - 13, 146), (m + 13, 146)], (96, 62, 44))
    p.disc(m + 9, 157, 1, (250, 214, 70), None)
    for yy in (104, 80):
        p.d.pieslice([m - 7, yy - 8, m + 7, yy + 8], 180, 360, fill=(60, 74, 104), outline=BLACK)
        p.box(m - 7, yy, m + 7, yy + 9, (60, 74, 104)).line([(m - 6, yy), (m + 6, yy)], (60, 74, 104))
    p.box(m - 31, 50, m + 31, 58, (92, 96, 108))
    for x in range(m - 29, m + 34, 10):
        p.line([(x, 50), (x, 40)], (92, 96, 108), 2)
    p.line([(m - 31, 40), (m + 31, 40)], (92, 96, 108), 3)
    p.box(m - 17, 26, m + 17, 50, (255, 240, 150))
    p.disc(m, 38, 8, (255, 255, 236), None)
    for x in (-17, -6, 6, 17):
        p.line([(m + x, 26), (m + x, 50)], BLACK, 2)
    p.d.pieslice([m - 23, 7, m + 23, 47], 180, 360, fill=(222, 62, 54), outline=BLACK)
    p.line([(m - 23, 27), (m + 23, 27)], BLACK, 2)
    p.disc(m, 5, 4, (250, 214, 70))
    return p


def hut():
    """A fisherman's: palm leaves, a door, a line with today's catch."""
    p = Pic(176, 168)
    p.oval(16, 140, 162, 164, (0, 0, 0, 50), None)
    w = (214, 170, 110)
    p.box(34, 80, 142, 152, w)
    for x in range(42, 142, 9):
        p.line([(x, 81), (x, 151)], shade(w, 0.80), 2)
    p.box(34, 80, 142, 152, None)
    p.box(74, 100, 104, 152, (92, 62, 44))
    p.poly([(74, 100), (82, 104), (82, 152), (74, 152)], (150, 104, 62))
    p.box(48, 104, 64, 120, (70, 92, 120)).box(114, 104, 130, 120, (70, 92, 120))
    g = [(196, 160, 84), (176, 138, 70), (212, 178, 100)]
    for row in range(5):
        y0 = 14 + row * 15
        a, b = 88 - 26 - 11 * row, 88 + 26 + 11 * row
        pts = [(a, y0 + 14), (a + 14, y0 - 6), (b - 14, y0 - 6), (b, y0 + 14)]
        n = 10 + 2 * row
        for i in range(n):
            x = b - (b - a) * i / (n - 1)
            pts.append((x, y0 + (24 if i % 2 else 15)))
        p.poly(pts, g[row % 3])
    p.poly([(70, 14), (76, 4), (100, 4), (106, 14)], g[1])
    return p


def fishline():
    p = Pic(150, 66)
    for x in (6, 144):
        p.box(x - 3, 8, x + 2, 62, (150, 104, 62))
        p.oval(x - 7, 58, x + 6, 64, (0, 0, 0, 60), None)
    p.line(curve((6, 12), (75, 24), (144, 12), 12), (240, 236, 220), 2)
    for i, c in enumerate(((250, 170, 50), (150, 170, 196), (226, 92, 86), (150, 170, 196), (250, 206, 60))):
        x, y = 26 + 25 * i, 20 + (3 if 0 < i < 4 else 0)
        p.poly([(x - 6, y - 4), (x + 6, y - 4), (x, y + 6)], shade(c, 0.8))
        p.oval(x - 7, y + 1, x + 7, y + 30, c)
        p.dot(x - 3, y + 24, BLACK).dot(x + 3, y + 24, BLACK)
        p.line([(x - 3, y + 12), (x + 3, y + 12)], shade(c, 0.8))
    return p


def chest():
    p = Pic(70, 60)
    p.oval(4, 46, 66, 58, (0, 0, 0, 50), None)
    w, g = (150, 92, 48), (250, 214, 70)
    p.poly([(8, 24), (12, 4), (58, 4), (62, 24)], shade(w, 0.8)).line([(12, 8), (58, 8)], g, 3)
    p.poly([(10, 26), (18, 16), (28, 20), (36, 12), (46, 18), (54, 15), (60, 26)], g)
    for x, y in ((22, 20), (34, 17), (48, 20)):
        p.disc(x, y, 4, (255, 232, 130))
    p.disc(42, 18, 4, (224, 60, 49)).disc(28, 22, 3, (47, 168, 79))
    p.box(6, 26, 64, 52, w)
    for x in (16, 54):
        p.box(x - 3, 26, x + 3, 52, g)
    p.box(29, 24, 41, 36, g).box(33, 28, 37, 34, BLACK)
    return p


def wreck():
    """She lies on her side, half under water."""
    p = Pic(284, 236)
    under, w = (72, 112, 138), (150, 100, 62)
    p.d.ellipse([10, 60, 274, 226], fill=(44, 118, 184))
    # under the water: the hull as a shadow of itself
    p.d.polygon([(26, 160), (60, 206), (150, 218), (236, 190), (262, 140), (220, 120), (60, 130)], fill=under)
    for i in range(7):
        x = 66 + 24 * i
        p.d.line([(x, 150), (x + 8, 206)], fill=shade(under, 0.82), width=3)
    # above it: the bow, ribs, the broken mast with a rag of its sail
    p.poly([(26, 160), (14, 96), (30, 74), (62, 100), (128, 120), (176, 122), (206, 134), (176, 158), (110, 172), (60, 172)], w)
    for k in range(1, 4):
        p.line([(20 + 5 * k, 84 + 22 * k), (70 + 12 * k, 108 + 17 * k), (178 - 6 * k, 126 + 11 * k)], shade(w, 0.68), 2)
    p.poly([(82, 126), (112, 130), (106, 150), (88, 148)], (58, 40, 40)).poly([(134, 132), (150, 132), (146, 146), (136, 144)], (58, 40, 40))
    for i in range(3):
        x = 196 + 22 * i
        p.poly(ribbon(curve((x, 146 + 3 * i), (x + 18, 128), (x + 10, 96 + 9 * i), 8), [9, 9, 8, 8, 7, 7, 6, 5, 4]), shade(w, 0.86))
    p.poly(ribbon([(128, 128), (150, 78), (170, 26)], [13, 11, 8]), shade(w, 1.15))
    p.poly(ribbon([(106, 40), (158, 58), (214, 76)], [6, 7, 6]), shade(w, 1.05))
    p.poly([(112, 44), (156, 60), (150, 76), (156, 92), (140, 88), (132, 104), (122, 86), (110, 88), (116, 66)], (240, 232, 212))
    p.line([(118, 56), (146, 68)], (206, 196, 172), 2).line([(120, 74), (142, 82)], (206, 196, 172), 2)
    p.poly([(172, 26), (200, 20), (194, 30), (204, 38), (170, 36)], (52, 54, 64))
    p.disc(182, 29, 3, (244, 244, 238), None)
    # the water's line around it
    p.d.line([(16, 150), (40, 172), (66, 180), (112, 182), (180, 166), (212, 142)], fill=(214, 238, 250), width=4)
    for x in (206, 228, 250):
        p.d.arc([x - 16, 142 + (x - 206) // 5, x + 8, 154 + (x - 206) // 5], 0, 360, fill=(214, 238, 250), width=2)
    # and somebody lives there
    for x, y, c, k in ((118, 200, (250, 170, 50), 1), (150, 196, (250, 206, 60), -1), (214, 178, (240, 130, 160), 1)):
        p.poly([(x - 10 * k, y), (x - 17 * k, y - 6), (x - 17 * k, y + 6)], shade(c, 0.8))
        p.oval(x - 11, y - 7, x + 11, y + 7, c)
        p.dot(int(x + 6 * k), y - 2, BLACK).dot(int(x + 6 * k), y - 1, BLACK)
    return p


# --------------------------------- on the bottom of the sea: flat, in brown ink

INK = (120, 86, 52, 255)


def starfish(r=15, c=(240, 134, 84), turn=0.3):
    p = Pic(2 * r + 4, 2 * r + 4)
    m = r + 1
    p.poly(base.star_points(m, m, r, r * 0.45, 5, turn), c, INK)
    for i in range(5):
        a = -math.pi / 2 + turn + i * 2 * math.pi / 5
        for k in (0.3, 0.6):
            p.disc(m + r * k * math.cos(a), m + r * k * math.sin(a), 1, shade(c, 1.6), None)
    return p


def shell(c=(250, 214, 206), r=12):
    p = Pic(2 * r + 4, 2 * r + 4)
    m = r + 1
    p.d.pieslice([m - r, m - r + 3, m + r, m + r + 3], 200, 340, fill=c, outline=INK)
    p.poly([(m - r + 1, m - 1), (m + r - 1, m - 1), (m + 3, m + r - 1), (m - 3, m + r - 1)], c, None)
    p.line([(m - r + 1, m - 1), (m - 3, m + r - 1), (m + 3, m + r - 1), (m + r - 1, m - 1)], INK)
    for k in (-0.6, 0, 0.6):
        p.line([(m + k * 3, m + r - 3), (m + k * r, m - r * 0.62 + abs(k) * 4)], shade(c, 0.74))
    return p


def jar(c=(206, 122, 76)):
    """Tilted, half in the sand."""
    p = Pic(58, 40)
    p.d.arc([14, 0, 30, 18], 150, 20, fill=INK, width=3)
    p.poly([(2, 12), (10, 10), (10, 28), (2, 26)], shade(c, 1.2), INK)
    p.poly([(10, 14), (24, 6), (42, 8), (54, 20), (50, 32), (24, 32), (10, 25)], c, INK)
    p.line([(28, 7), (26, 31)], (244, 214, 160), 3).line([(36, 8), (35, 31)], (90, 60, 60), 2)
    p.poly([(38, 38), (32, 30), (42, 26), (56, 28), (56, 38)], (232, 206, 150), None)
    return p


def anchor(c=(116, 128, 142)):
    p = Pic(64, 72)
    p.line([(31, 14), (31, 60)], INK, 9).line([(31, 14), (31, 60)], c, 6)
    p.line([(17, 22), (45, 22)], INK, 8).line([(18, 22), (44, 22)], c, 5)
    p.d.arc([6, 20, 56, 64], 15, 165, fill=INK, width=9)
    p.d.arc([7, 21, 55, 63], 16, 164, fill=c, width=6)
    for k in (-1, 1):
        p.poly([(31 + 27 * k, 38), (31 + 29 * k, 54), (31 + 17 * k, 48)], c, INK)
    p.d.ellipse([23, 0, 39, 16], outline=INK, width=6)
    p.d.ellipse([24, 1, 38, 15], outline=c, width=4)
    return p


def wheel(r=25, c=(176, 126, 72)):
    """Pharaoh won't need it any more."""
    p = Pic(2 * r + 4, 2 * r + 4)
    m = r + 1
    p.d.ellipse([m - r, m - r, m + r, m + r], outline=INK, width=8)
    p.d.ellipse([m - r + 1, m - r + 1, m + r - 1, m + r - 1], outline=c, width=5)
    for i in range(6):
        a = i * math.pi / 3 + 0.2
        p.line([(m, m), (m + (r - 6) * math.cos(a), m + (r - 6) * math.sin(a))], INK, 5)
        p.line([(m, m), (m + (r - 6) * math.cos(a), m + (r - 6) * math.sin(a))], c, 3)
    p.disc(m, m, 6, (236, 190, 84), INK)
    return p


def pharaoh():
    """His golden mask."""
    p = Pic(52, 58)
    g, b = (244, 200, 80), (60, 104, 180)
    p.poly([(8, 16), (14, 5), (37, 5), (43, 16), (49, 44), (36, 50), (15, 50), (2, 44)], g, INK)
    for k in (-1, 1):
        for i in range(5):
            y = 14 + 7 * i
            p.line([(25 + 13 * k, y), (25 + (17 + 1.5 * i) * k, y + 3)], b, 3)
    for x in (17, 25, 33):
        p.line([(x, 6), (x, 12)], b, 3)
    p.oval(13, 11, 37, 41, (248, 214, 112), INK)
    for x in (19, 31):
        p.line([(x - 4, 23), (x + 4, 23)], (50, 50, 60), 2).disc(x, 24, 1, (50, 50, 60), None)
    p.line([(20, 33), (30, 33)], (170, 110, 50), 2)
    p.box(22, 41, 28, 54, b, INK)
    p.disc(25, 6, 3, (60, 160, 120), INK)
    return p


def fishbone(c=(250, 246, 232)):
    p = Pic(64, 32)
    p.line([(18, 15), (54, 15)], INK, 5).line([(18, 15), (54, 15)], c, 3)
    for i in range(5):
        x, h = 25 + 6 * i, 10 - i
        p.line([(x, 15 - h), (x + 3, 15), (x, 15 + h)], INK, 4).line([(x, 15 - h), (x + 3, 15), (x, 15 + h)], c, 2)
    p.poly([(52, 15), (62, 6), (60, 15), (62, 24)], c, INK)
    p.poly([(2, 16), (12, 5), (21, 9), (21, 22), (12, 26)], c, INK)
    p.disc(12, 13, 2, INK, None)
    return p


def coral(c=(240, 110, 120), seed=1, h=34):
    """Grows at the foot of the wall."""
    rng = np.random.default_rng(seed)
    p = Pic(52, h + 8)

    def branch(x, y, a, l, w, out):
        x2, y2 = x + l * math.cos(a), y + l * math.sin(a)
        out.append((x, y, x2, y2, w))
        if w > 3:
            for k in (-1, 1):
                branch(x2, y2, a + k * rng.uniform(0.35, 0.75), l * rng.uniform(0.62, 0.8), w - 2, out)
    out = []
    branch(26, h + 5, -math.pi / 2, h * 0.36, 9, out)
    for x, y, x2, y2, w in out:
        p.line([(x, y), (x2, y2)], INK, w + 3)
        p.disc(x2, y2, w / 2 + 1, INK, None)
    for x, y, x2, y2, w in out:
        p.line([(x, y), (x2, y2)], c, w)
        p.disc(x2, y2, w / 2, c, None)
    for x, y, x2, y2, w in out:
        p.disc(x2 - 1, y2 - 1, 1, shade(c, 1.6), None)
    return p


def chest_flat():
    """A treasure, sunk into the sand."""
    p = Pic(70, 56)
    w, g = (170, 112, 62), (250, 214, 90)
    p.poly([(8, 24), (13, 6), (57, 6), (62, 24)], shade(w, 0.85), INK)
    p.poly([(10, 26), (18, 15), (28, 19), (36, 11), (46, 17), (54, 14), (60, 26)], g, INK)
    for x, y in ((22, 19), (34, 16), (48, 19)):
        p.disc(x, y, 3, (255, 236, 150), None)
    p.box(6, 26, 64, 44, w, INK)
    for x in (16, 54):
        p.box(x - 3, 26, x + 3, 44, g, INK)
    p.box(30, 24, 40, 35, g, INK)
    p.poly([(2, 48), (4, 40), (18, 43), (34, 39), (50, 43), (66, 40), (68, 48)], (232, 206, 150), None)
    for x, y in ((8, 50), (60, 51), (34, 50)):
        p.oval(x - 4, y - 3, x + 4, y + 3, g, INK)
    return p


def face(i=0, f=0):
    """A fish looks out of the wall of water at whoever walks there. [f]: he
    turns his eyes, blinks, says something."""
    p = Pic(40, 34)
    c, d = [((250, 160, 50), (255, 255, 255)), ((250, 212, 70), (60, 104, 180)), ((150, 120, 214), (240, 190, 90)), ((236, 110, 130), (255, 236, 220)), ((110, 196, 150), (250, 226, 110))][i % 5]
    for k in (-1, 1):
        p.poly([(19 + 11 * k, 16), (19 + 18 * k, 9), (19 + 18 * k, 22)], shade(c, 0.8))
    p.poly([(12, 6), (19, 0), (26, 6)], shade(c, 0.8))
    p.oval(7, 3, 31, 31, c)
    if i % 5 in (0, 2):
        p.d.rectangle([11, 7, 27, 10], fill=d)
    look = [0, 2, 0, -2, 0, 0][f % 6]
    for k in (-1, 1):
        if f % 6 == 4:
            p.disc(19 + 7 * k, 14, 5, shade(c, 0.85)).d.arc([14 + 7 * k, 9, 24 + 7 * k, 17], 30, 150, fill=BLACK)
        else:
            p.disc(19 + 7 * k, 14, 5, (255, 255, 255)).disc(19 + (7 if look else 6) * k + look, 16, 2, BLACK, None)
    q = 2 if f % 6 in (1, 5) else 0
    p.oval(15 + q // 2, 21 - q // 2, 23 - q // 2, 28 + q // 2, shade(c, 0.6))
    return p


def pot():
    """For lobsters."""
    p = Pic(56, 44)
    c = (190, 142, 84)
    p.oval(4, 34, 52, 43, (0, 0, 0, 50), None)
    p.d.pieslice([4, 2, 50, 70], 180, 360, fill=(96, 70, 48), outline=BLACK)
    for x in (12, 20, 27, 34, 42):
        p.line([(x, 38), (x, 6 + abs(x - 27) // 3)], c, 2)
    for y in (14, 22, 30):
        p.line([(6, y), (48, y)], c, 2)
    p.d.arc([4, 2, 50, 70], 180, 360, fill=c, width=3)
    p.box(3, 35, 51, 39, c)
    p.disc(27, 25, 7, (40, 28, 24), c)
    return p


def stones(word="SOS"):
    """Written with stones."""
    f = {"S": ["01110", "10001", "10000", "01110", "00001", "10001", "01110"], "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"]}
    p = Pic(len(word) * 58 + 6, 74)
    rng = np.random.default_rng(6)
    for i, ch in enumerate(word):
        for y, row in enumerate(f[ch]):
            for x, v in enumerate(row):
                if v == "1":
                    a, b = 8 + i * 58 + x * 9 + rng.uniform(-1, 1), 7 + y * 9.5 + rng.uniform(-1, 1)
                    r = rng.uniform(5, 6.5)
                    p.d.ellipse([a - r, b - r + 3, a + r, b + r + 3], fill=(150, 124, 80))
                    p.oval(a - r, b - r, a + r, b + r, [(226, 222, 214), (206, 200, 192), (240, 236, 228)][int(rng.integers(0, 3))], (96, 88, 80))
    return p


def hammock():
    """From above, with a cushion."""
    p = Pic(150, 56)
    p.line([(1, 27), (30, 27)], BLACK, 3).line([(120, 27), (149, 27)], BLACK, 3)
    p.line([(1, 27), (30, 27)], (240, 236, 220)).line([(120, 27), (149, 27)], (240, 236, 220))
    e = curve((26, 27), (75, -10), (124, 27), 16)
    pts = e + [(x, 54 - y) for x, y in e[::-1]]
    m = Image.new("L", p.im.size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    q = Pic(150, 56)
    for k in range(7):
        q.d.rectangle([0, 6 + 6 * k, 150, 11 + 6 * k], fill=[(232, 96, 76), (250, 246, 232), (52, 128, 190), (250, 206, 60)][k % 4])
    p.im.paste(q.im, (0, 0), m)
    p = Pic_of(p.im)
    p.poly(pts, None)
    p.oval(34, 17, 54, 37, (250, 248, 240))
    return p


def keel(w=196, c=(70, 128, 176)):
    """A boat laid up with its bottom to the sun."""
    p = Pic(w + 8, 50)
    q = lambda k, y: [(4, 22), (w * 0.12, 22 - k), (w * 0.35, 22 - 1.25 * k), (w * 0.72, 22 - 1.2 * k), (w * 0.94, 22 - 0.9 * k), (w * 0.97, 22 + 0.9 * k), (w * 0.72, 22 + 1.2 * k), (w * 0.35, 22 + 1.25 * k), (w * 0.12, 22 + k)]
    p.d.polygon([(x + 5, y + 7) for x, y in q(15, 0)], fill=(0, 0, 0, 60))
    p.poly(q(15, 0), c)
    p.poly(q(10, 0), shade(c, 1.22), shade(c, 0.7))
    p.line([(6, 22), (w * 0.95, 22)], BLACK, 7).line([(6, 22), (w * 0.95, 22)], (240, 236, 224), 5)
    p.poly([(w * 0.55, 9), (w * 0.68, 8), (w * 0.67, 17), (w * 0.56, 18)], (214, 170, 110))         # a patch
    for x, y in ((0.57, 11), (0.66, 10), (0.655, 15), (0.575, 16)):
        p.dot(int(w * x), y, BLACK)
    return p


def brim_sign():
    """Mind the edge."""
    p = Pic(76, 104)
    p.d.ellipse([14, 80, 62, 98], fill=(44, 118, 184), outline=(214, 238, 250))
    p.poly([(22, 86), (27, 74), (49, 74), (54, 86), (46, 92), (30, 92)], (250, 206, 60))
    p.box(35, 56, 41, 76, (120, 84, 54))
    p.poly([(38, 1), (74, 62), (2, 62)], (224, 48, 44)).poly([(38, 15), (62, 56), (14, 56)], (250, 250, 246), None)
    p.d.rectangle([20, 47, 38, 55], fill=(58, 140, 206))
    p.line([(39, 48), (42, 51), (42, 56)], (58, 140, 206), 2)
    p.d.polygon([(32, 45), (36, 47), (52, 41), (48, 36)], fill=(30, 30, 36))          # the boat tips over
    p.line([(42, 40), (37, 28)], (30, 30, 36), 2)
    p.d.polygon([(38, 27), (47, 31), (42, 38)], fill=(30, 30, 36))
    return p


LETTERS = {
    "י": ([[(5, 1), (5, 6)], [(2, 1), (5, 1)]], 7),
    "ו": ([[(4, 1), (4, 15)], [(1, 1), (4, 1)]], 7),
    "נ": ([[(2, 1), (6, 1), (6, 15), (1, 15)]], 9),
    "ן": ([[(4, 1), (4, 20)], [(1, 1), (4, 1)]], 7),
    "ה": ([[(1, 1), (9, 1), (9, 15)], [(2, 6), (2, 15)]], 13),
    "כ": ([[(1, 1), (7, 1), (9, 4), (9, 12), (7, 15), (1, 15)]], 12),
    "א": ([[(1, 1), (10, 15)], [(9, 1), (8, 6), (6, 8)], [(4, 6), (2, 10), (2, 15)]], 13),
    " ": ([], 8),
}


def carved(text, c, k=1.0):
    """Hebrew, scratched with a knife."""
    w = sum(LETTERS[t][1] for t in text)
    p = Pic(int(w * k) + 6, int(24 * k))
    x = w + 2
    for i, t in enumerate(text):
        lines, a = LETTERS[t]
        x -= a
        for l in lines:
            p.line([((x + u) * k, (v + (i * 5) % 3) * k) for u, v in l], c, 3)
    return p


# ------------------------------------------- Noah's ark, and who missed it

def elephant(c=(150, 160, 178), bow=None):
    p = Pic(66, 62)
    for k in (-1, 1):
        p.oval(33 + k * 17 - 13, 6, 33 + k * 17 + 13, 38, c)
        p.oval(33 + k * 17 - 8, 11, 33 + k * 17 + 8, 33, (222, 170, 178), None)
    p.oval(17, 4, 49, 40, c)
    p.poly(ribbon(curve((33, 30), (33, 50), (43, 56), 8), [13, 12, 11, 11, 10, 9, 9, 8, 8]), c)
    p.d.rectangle([28, 26, 38, 33], fill=c)
    for y in (40, 45, 50):
        p.line([(30, y), (36, y + 1)], shade(c, 0.75))
    for k in (-1, 1):
        p.poly([(33 + k * 8, 34), (33 + k * 12, 34), (33 + k * 13, 43)], (250, 246, 230))
        p.oval(33 + k * 7 - 3, 17, 33 + k * 7 + 3, 24, (255, 255, 255)).box(33 + k * 7 - 1, 20, 33 + k * 7 + 1, 22, BLACK, None)
    if bow:
        p.poly([(33, 5), (24, 0), (24, 11)], bow).poly([(33, 5), (42, 0), (42, 11)], bow).disc(33, 5, 3, bow)
    return p


def lion(mane=True):
    p = Pic(40, 38)
    c = (240, 188, 92)
    if mane:
        p.poly(base.star_points(20, 18, 18, 14, 11, 0.2), (190, 106, 40))
    else:
        for k in (-1, 1):
            p.disc(20 + k * 9, 9, 5, c)
    p.disc(20, 19, 11, c)
    p.oval(14, 21, 26, 30, (252, 232, 190), None)
    p.poly([(17, 21), (23, 21), (20, 25)], (96, 50, 40))
    for k in (-1, 1):
        p.box(20 + k * 5 - 1, 15, 20 + k * 5 + 1, 18, BLACK, None)
        p.line([(20, 25), (20 + k * 4, 27)], (96, 50, 40))
    return p


def ark():
    """Seen like the ship, with a little of its side: a house on a hull,
    two of everything on board."""
    p = Pic(460, 236)
    w = (176, 120, 70)
    top = curve((12, 96), (58, 22), (200, 22), 14) + curve((200, 22), (366, 20), (446, 92), 16)[1:]
    low = curve((446, 92), (378, 166), (212, 166), 16)[1:] + curve((212, 166), (62, 166), (12, 96), 14)[1:]
    deck = top + low
    for dy in range(34, 0, -1):
        p.poly([(x, y + dy) for x, y in deck], shade(w, 0.72), None)
    for dy in (11, 22):
        p.line([(x, y + dy) for x, y in low], shade(w, 0.5), 2)
    for x in range(40, 440, 34):                            # nails, tar
        y = min(b for a, b in [(a, b) for a, b in low if abs(a - x) < 24] or [(0, 0)])
        for dy in (16, 27):
            p.dot(x, y + dy, shade(w, 0.4)).dot(x + 1, y + dy, shade(w, 0.4))
    p.outline()
    dark = Pic(460, 236)
    dark.d.polygon([(x + 6, y + 48) for x, y in deck], fill=(0, 0, 0, 50))
    dark.d.line([(x, y + 38) for x, y in low], fill=(214, 238, 250), width=5)
    p.im = Image.alpha_composite(dark.im, p.im)
    p.d = ImageDraw.Draw(p.im)
    p.poly(deck, (214, 160, 100))
    mx, my = 229, 94
    inner = [(mx + (x - mx) * 0.965, my + (y - my) * 0.88) for x, y in deck]
    p.poly(inner, (190, 138, 88), shade(w, 0.5))
    im = Image.new("L", p.im.size, 0)
    ImageDraw.Draw(im).polygon(inner, fill=255)
    a = np.array(p.im)
    m = np.asarray(im) > 0
    m = m & np.roll(m, 1, 0) & np.roll(m, -1, 0)
    xx = np.mgrid[0:a.shape[0], 0:a.shape[1]][1]
    a[m & (xx % 16 == 0)] = (*shade((190, 138, 88), 0.78)[:3], 255)
    p.im = Image.fromarray(a)
    p.d = ImageDraw.Draw(p.im)
    # the house: its front, then the roof, from above
    dark = Pic(460, 236)
    dark.d.polygon([(126, 70), (356, 70), (362, 124), (350, 124), (350, 152), (128, 152)], fill=(0, 0, 0, 50))
    p.paste(dark, 0, 0)
    p.box(122, 112, 338, 146, (222, 176, 116))
    for x in range(134, 338, 12):
        p.line([(x, 113), (x, 145)], (180, 134, 82))
    for x in (148, 189, 271, 312):
        p.disc(x, 129, 11, (142, 96, 56)).disc(x, 129, 8, (40, 30, 44))
    p.poly([(112, 78), (348, 78), (354, 118), (106, 118)], (214, 104, 70))
    p.poly([(112, 78), (348, 78), (336, 42), (124, 42)], (176, 78, 56))
    for i, y in enumerate((88, 98, 108)):
        p.line([(110 - i, y), (350 + i, y)], (166, 74, 52))
        for x in range(118 + i % 2 * 9, 346, 18):
            p.line([(x, y), (x, y + 9)], (166, 74, 52))
    for i, y in enumerate((52, 65)):
        p.line([(120 - 5 * i, y), (340 + 5 * i, y)], (140, 58, 44))
        for x in range(128 + i % 2 * 9, 336, 18):
            p.line([(x, y), (x, y + 11)], (140, 58, 44))
    p.poly([(108, 75), (352, 75), (352, 81), (108, 81)], (236, 142, 96))
    # two hatches, and who looks out
    for x, im in ((172, lion()), (286, lion(False))):
        p.box(x - 21, 86, x + 21, 112, (62, 34, 40))
        p.paste(im, x - 20, 74)
        p.box(x - 21, 106, x + 21, 113, (236, 142, 96))
    # the elephants at the stern, their two sheep behind them
    p.paste(elephant((166, 174, 190), (240, 110, 150)), 54, 48)
    p.paste(elephant(), 28, 76)
    # the giraffes' backs at the bow (their necks move)
    for x, y in ((372, 98), (404, 90)):
        p.oval(x - 17, y - 9, x + 13, y + 11, (246, 204, 100))
        for dx, dy, r in ((-10, 0, 3), (-3, 5, 3), (-2, -4, 3), (5, 2, 3)):
            p.oval(x + dx - r, y + dy - r, x + dx + r, y + dy + r, (178, 108, 50), None)
        p.line([(x - 17, y), (x - 24, y + 7)], BLACK, 3).line([(x - 17, y), (x - 24, y + 7)], (178, 108, 50), 1)
    return p


def giraffe(k=1.0):
    """Neck and head; it turns about the neck's foot, the picture's middle."""
    h = int(70 * k)
    p = Pic(80, 2 * h + 20)
    x, y = 40, h + 10
    c, s = (246, 204, 100), (178, 108, 50)
    neck = ribbon([(x, y + 3), (x + 3, y - h * 0.4), (x + 8, y - h * 0.82)], [15, 11, 10])
    p.poly(neck, c)
    for i in range(4):
        q = 0.12 + 0.18 * i
        p.oval(x + 8 * q - 3 + i % 2 * 2 - 1, y - h * q - 4, x + 8 * q + 3 + i % 2 * 2 - 1, y - h * q + 2, s, None)
    p.line([(x - 5, y - h * 0.1), (x + 3, y - h * 0.80)], s, 3)
    hx, hy = x + 9, y - h * 0.88
    for dx in (-3, 4):
        p.line([(hx + dx, hy - 5), (hx + dx - 1, hy - 14)], BLACK, 3)
        p.disc(hx + dx - 1, hy - 15, 3, s)
    p.poly([(hx - 7, hy - 1), (hx - 16, hy - 6), (hx - 8, hy - 7)], c)
    p.poly([(hx - 8, hy - 7), (hx + 5, hy - 8), (hx + 20, hy), (hx + 22, hy + 7), (hx + 14, hy + 10), (hx - 5, hy + 8), (hx - 9, hy + 1)], c)
    p.poly([(hx + 14, hy - 2), (hx + 20, hy), (hx + 22, hy + 7), (hx + 14, hy + 10)], (232, 172, 96))
    p.dot(int(hx + 18), int(hy + 3), BLACK).dot(int(hx + 18), int(hy + 4), BLACK)
    p.oval(hx - 2, hy - 6, hx + 5, hy + 1, (255, 255, 255)).box(hx + 2, hy - 4, hx + 3, hy - 2, BLACK, None)
    return p


def noah(f=0):
    """Is it raining still?"""
    p = Pic(64, 84)
    p.oval(12, 68, 52, 82, (0, 0, 0, 56), None)
    p.poly([(24, 40), (42, 40), (46, 76), (20, 76)], (250, 214, 70))
    p.line([(33, 44), (33, 75)], (206, 160, 40), 2)
    p.box(22, 72, 31, 78, (190, 60, 52)).box(35, 72, 44, 78, (190, 60, 52))
    # the hand held out
    y = 46 - 2 * f
    p.poly(ribbon([(41, 46), (50, y + 2), (57, y)], [9, 8, 6]), (250, 214, 70)).disc(58, y, 4, (222, 168, 122))
    p.disc(33, 32, 10, (222, 168, 122))
    p.poly([(23, 32), (43, 32), (42, 46), (33, 54), (24, 46)], (244, 244, 240))
    p.line([(29, 38), (37, 38)], (150, 90, 80))
    ey = 27 if f else 29
    for k in (-1, 1):
        p.box(33 + 4 * k - 1, ey, 33 + 4 * k, ey + 1, BLACK, None)
    p.poly([(22, 30), (24, 21), (33, 18), (42, 21), (44, 30), (38, 25), (28, 25)], (250, 214, 70))
    # the umbrella in the other
    p.line([(17, 50), (17, 14)], BLACK, 4).line([(17, 49), (17, 14)], (120, 84, 54), 2)
    p.poly(ribbon([(26, 46), (20, 48)], [8, 7]), (250, 214, 70)).disc(17, 47, 4, (222, 168, 122))
    p.d.pieslice([0, 2, 36, 38], 180, 360, fill=(226, 72, 66), outline=BLACK)
    p.d.pieslice([9, 2, 27, 38], 180, 360, fill=(250, 240, 226), outline=BLACK)
    p.line([(18, 2), (18, 0)], BLACK, 2)
    return p


def dove(f=0):
    """With a twig from somewhere."""
    p = Pic(62, 48)
    up = f % 2 == 0
    c = (252, 252, 250)
    if up:
        p.poly([(22, 24), (14, 4), (32, 10), (34, 24)], (226, 232, 240))
    p.poly([(4, 26), (12, 20), (30, 18), (42, 20), (44, 27), (32, 33), (16, 31), (2, 33)], c)
    p.disc(42, 20, 6, c)
    p.poly([(47, 19), (53, 22), (47, 23)], (250, 170, 70))
    p.box(43, 18, 44, 19, BLACK, None)
    if up:
        p.poly([(18, 25), (6, 6), (26, 8), (34, 25)], c)
    else:
        p.poly([(18, 24), (12, 42), (28, 40), (34, 25)], c)
    p.line([(50, 23), (54, 31)], (96, 74, 40), 2)
    for x, y in ((49, 27), (55, 27), (51, 32), (55, 33)):
        p.oval(x - 3, y - 2, x + 2, y + 2, (96, 176, 72))
    return p


def peek(f=0):
    """Two pairs of eyes in the dark of a porthole."""
    p = Pic(18, 18)
    if f == 3:
        p.line([(5, 9), (8, 9)], (250, 240, 140), 1).line([(11, 9), (14, 9)], (250, 240, 140), 1)
    else:
        dx = (0, 1, 0, 0, -1, 0)[f % 6]
        for x in (6, 12):
            p.oval(x - 2, 6, x + 2, 11, (250, 240, 140), None).box(x + dx, 8, x + dx, 10, BLACK, None)
    return p


def unicorns(f=0):
    """Late."""
    p = Pic(112, 84)
    p.oval(4, 52, 108, 82, (44, 118, 184), None)
    for y in (58, 66, 74):                                  # a few logs
        p.box(14, y - 5, 98, y + 3, (190, 134, 80))
        p.oval(9, y - 5, 19, y + 3, (226, 180, 122)).oval(12, y - 3, 16, y + 1, None, (150, 100, 58))
    for x in (34, 76):
        p.box(x, 53, x + 4, 77, (226, 206, 150))
    for i, (x, mane) in enumerate(((26, (240, 120, 180)), (62, (130, 110, 220)))):
        dy = -1 if (f + i) % 2 else 0
        c = (252, 250, 252)
        p.poly(ribbon(curve((x - 8, 42 + dy), (x - 20, 42 + dy), (x - 18, 60), 6), [6, 8, 9, 9, 8, 6, 3]), mane)
        for lx in (-5, 1, 12, 18):
            p.box(x + lx, 46, x + lx + 4, 64, c)
            p.box(x + lx, 61, x + lx + 4, 64, (240, 200, 80))
        p.oval(x - 9, 34 + dy, x + 25, 54 + dy, c)
        p.poly([(x + 10, 42 + dy), (x + 17, 20 + dy), (x + 28, 22 + dy), (x + 25, 46 + dy)], c)
        p.poly([(x + 15, 22 + dy), (x + 22, 12 + dy), (x + 30, 14 + dy), (x + 43, 23 + dy), (x + 42, 30 + dy), (x + 34, 31 + dy), (x + 25, 30 + dy)], c)
        p.d.line([(x + 13, 40 + dy), (x + 24, 40 + dy)], fill=c, width=5)
        p.poly([(x + 28, 14 + dy), (x + 33, 15 + dy), (x + 39, -1 + dy)], (252, 206, 70))
        p.poly([(x + 22, 12 + dy), (x + 28, 11 + dy), (x + 20, 24 + dy), (x + 14, 42 + dy), (x + 6, 40 + dy), (x + 12, 22 + dy)], mane)
        # not amused
        p.box(x + 30, 20 + dy, x + 31, 22 + dy, BLACK, None).line([(x + 27, 17 + dy), (x + 32, 19 + dy)], BLACK)
        p.line([(x + 36, 29 + dy), (x + 40, 27 + dy)], BLACK).dot(x + 40, 24 + dy, BLACK)
    return p


def snail(f=0):
    """Two of them are still on their way to the ark. To the left."""
    p = Pic(40, 34)
    c, h = (232, 196, 130), (214, 118, 74)
    s = [0, 1, 2, 1][f % 4]                                 # it makes itself long, and draws its house after it
    p.oval(6, 26, 38, 32, (0, 0, 0, 50), None)
    p.poly([(4 - s, 22), (2 - s, 27), (5 - s, 30), (34, 30), (39 - s, 28), (30, 25), (14, 24), (11 - s, 17), (6 - s, 17)], c)
    for k, x in enumerate((5, 10)):
        y = 8 + (1 if (f + k) % 4 == 0 else 0)
        p.line([(x - s + 1, 18), (x - s - 1, y + 2)], BLACK, 3).line([(x - s + 1, 18), (x - s - 1, y + 2)], c, 1)
        p.disc(x - s - 1, y, 3, (255, 255, 255)).dot(x - s - 2, y, BLACK).dot(x - s - 2, y + 1, BLACK)
    p.dot(5 - s, 25, BLACK).dot(6 - s, 26, BLACK).dot(7 - s, 26, BLACK)
    x = 23 - s // 2
    p.disc(x, 18, 10, h)
    p.d.arc([x - 7, 11, x + 7, 25], 100, 440, fill=shade(h, 0.62), width=2)
    p.d.arc([x - 4, 15, x + 4, 23], 280, 560, fill=shade(h, 0.62), width=2)
    p.dot(x - 4, 12, shade(h, 1.5)).dot(x - 3, 11, shade(h, 1.5)).dot(x - 2, 11, shade(h, 1.5))
    return p


def sprites():
    s = {}
    for f in range(4):
        s[f"sea_gull{f}"] = flying(f)
        s[f"sea_sit{f}"] = gull_sitting(f)
        s[f"sea_rower{f}"] = rower(f)
        s[f"sea_flag{f}"] = flag(f)
        s[f"sea_royal{f}"] = flag(f, True)
        s[f"sea_tip{f}"] = turned(tongue_tip(f), 90)        # up: she licks at the gate
        s[f"sea_jonah{f}"] = jonah(f)
        s[f"sea_seal{f}"] = seal(f)
        s[f"sea_parrot{f}"] = parrot(f)
        s[f"sea_cat{f}"] = cat(f)
        s[f"sea_glint{f}"] = glitter(f)
        s[f"sea_snail{f}"] = snail(f)
    for f in range(3):
        s[f"sea_spout{f}"] = spout(f)
        s[f"sea_octopus{f}"] = octopus(f)
        s[f"sea_calf{f}"] = calf(f)
        s[f"sea_fisher{f}"] = fisher(f)
        s[f"sea_fire{f}"] = thornbush(f)
        s[f"sea_brink{f}"] = brink(f)
    for f in range(6):
        s[f"sea_dolphin{f}"] = dolphin(f)
        s[f"sea_eye{f}"] = eye(f)
        s[f"sea_orange{f}"] = face(0, f)
        s[f"sea_yellow{f}"] = face(1, f)
        s[f"sea_scope{f}"] = periscope(f)
        s[f"sea_peek{f}"] = peek(f)
    for f in range(5):
        s[f"sea_jump{f}"] = fish_jump(f)
    for f in range(2):
        s[f"sea_moses{f}"] = moses(False, f)
        s[f"sea_parting{f}"] = moses(True, f)
        s[f"sea_turtle{f}"] = turtle(f)
        s[f"sea_serpent{f}"] = serpent(f)
        s[f"sea_crab{f}"] = crab(f)
        s[f"sea_school{f}"] = school(f)
        s[f"sea_noah{f}"] = noah(f)
        s[f"sea_dove{f}"] = dove(f)
        s[f"sea_unicorns{f}"] = unicorns(f)
    s["sea_shark"] = shark()
    s["sea_duck"] = duck()
    s["sea_flipper_a"], s["sea_flipper_b"] = turned(flipper(), 38), flipper(True)           # (the upper one laid back, for the atoll is close)
    s["sea_giraffe_a"], s["sea_giraffe_b"] = giraffe(1.0), giraffe(0.86)
    s["sea_beam"] = beam()
    s["sea_lookout"] = lookout()
    s["sea_buoy"] = buoy()
    s["sea_noharps"] = no_harps()
    s["sea_brim"] = brim_sign()
    s["sea_bottle"] = bottle()
    s["sea_bather"] = bather()
    s["sea_palm_a"], s["sea_palm_b"], s["sea_palm_c"] = palm(58, 8, 0.1, 1), palm(46, 7, 0.5, 3), palm(64, 9, 0.0, 6)
    return {k: trim(v) for k, v in s.items()}


def trim(im):
    """Without its empty margins, its middle where it was (as an image: a Pic
    made here is not the one "python3 sprites.py" knows)."""
    im = im.im if isinstance(im, Pic) else im
    (x0, y0, x1, y1), cx, cy = im.getbbox(), im.size[0] / 2, im.size[1] / 2
    w, h = max(cx - x0, x1 - cx), max(cy - y0, y1 - cy)
    return im.crop((int(cx - w), int(cy - h), int(cx + w), int(cy + h)))
