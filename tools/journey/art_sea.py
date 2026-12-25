"""The sea's own sprites: what moves in the scenery (decor)."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageOps

import sprites as base
from sprites import BLACK, Pic, shade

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


def gull_shade(k=0.76, a=54):
    """What a gull, or a raven, throws on the ground below: a picture of its own, that stays on its side whichever way she flies (decor's shade=)."""
    im = shadow(gull(1), a)
    return Pic_of(im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST))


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


def shark(r=50):
    """She goes round and round the duck, and all of her is to be seen: off the middle of a clear square, spin sends her round in circles."""
    k = r / 62
    q = int(2 * r + 76 * k) + 4
    p = Pic(q, q)
    m = q / 2
    c = (150, 172, 194)
    k0 = 0.062 * 84 / 62
    a0 = -math.pi / 2 + 10 * k0
    at = lambda a, d=0: (m + (r + d * k) * math.cos(a), m + (r + d * k) * math.sin(a))
    line = [at(a0 - k0 * i) for i in range(21)]
    w = [k * v for v in (7, 17, 24, 28, 31, 32, 32, 31, 29, 26, 23, 20, 17, 14, 12, 10, 8, 7, 7, 6, 6)]
    b = Pic(q, q)
    t = a0 - k0 * 20
    b.d.polygon([at(t + 0.10), at(t - 0.24, 23), at(t - 0.30, 21), at(t - 0.10), at(t - 0.26, -17), at(t - 0.20, -18)], fill=c)
    for s in (-1, 1):                                       # her fins
        a = a0 - k0 * 6
        b.d.polygon([at(a + 0.05, s * 11), at(a - 0.26, s * 33), at(a - 0.36, s * 30), at(a - 0.28, s * 10)], fill=shade(c, 0.86))
    b.d.polygon(ribbon(line, w), fill=c)
    b.d.line([at(a0 - k0 * i, 7) for i in range(3, 12)], fill=shade(c, 1.45), width=3)
    p.paste(b.outline(), 0, 0)
    for s in (-1, 1):                                       # eyes, gills
        p.disc(*at(a0 - k0 * 2.4, s * 9), 4, (255, 255, 255)).disc(*at(a0 - k0 * 1.9, s * 9), 2, BLACK, None)
        for i in (4.6, 5.6):
            p.line([at(a0 - k0 * i, s * 8), at(a0 - k0 * i, s * 13)], shade(c, 0.62), 2)
    # the fin on her back, and its wake
    a = a0 - k0 * 8
    for s in (-1, 1):
        p.d.line([at(a + 0.02, s * 5), at(a - 0.26, s * 13), at(a - 0.5, s * 21)], fill=(240, 248, 252), width=2)
    p.poly([at(a + 0.2), at(a - 0.05, 6), at(a - 0.26, 2), at(a - 0.26, -2), at(a - 0.05, -6)], shade(c, 0.66))
    p.line([at(a + 0.15), at(a - 0.2)], shade(c, 1.2), 2)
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


def basket(f=0):
    """An ark of bulrushes, and him in it (Exodus 2:3)."""
    p = Pic(118, 104)
    stalk, dark = (110, 168, 84), (74, 128, 62)

    def reed(x, y, h, lean, head=True):
        a = curve((x, y), (x + lean * 0.3, y - h * 0.6), (x + lean, y - h), 8)
        p.line(a, BLACK, 5).line(a, stalk if (x // 7) % 2 else dark, 3)
        if head:
            b = a[-1]
            p.d.rounded_rectangle([b[0] - 4, b[1] - 9, b[0] + 4, b[1] + 9], 4, fill=(132, 84, 50), outline=BLACK)
    p.d.ellipse([10, 62, 108, 100], fill=(44, 118, 184))
    for x, y, h, l in ((20, 80, 62, -6), (30, 76, 48, 3), (92, 76, 60, 5), (102, 82, 44, 8)):
        reed(x, y, h, l)
    ripples(p, 59, 86, 44)
    c = (206, 158, 92)
    p.oval(27, 50, 93, 80, shade(c, 0.6))                    # inside
    p.oval(30, 52, 86, 74, (244, 244, 250))
    p.oval(62, 52, 88, 70, (190, 214, 244), None)            # his blanket
    # he sucks his thumb, or has a look
    y = [-9, -8, -9, -9][f % 4]
    for k in (-1, 1):
        p.disc(50 + 14 * k, 56 + y, 4, FACE)
    p.disc(50, 55 + y, 14, FACE)
    for k in (-1, 1):
        p.oval(50 + 9 * k - 3, 57 + y, 50 + 9 * k + 3, 61 + y, (244, 150, 140), None)
    for x in (45, 55):
        if f % 4 == 3:
            p.disc(x, 54 + y, 2, BLACK, None)
        else:
            closed(p, x, 52 + y, 3)
    p.oval(45, 58 + y, 55, 66 + y, (120, 196, 226)).disc(50, 62 + y, 2, (250, 226, 90))      # his dummy
    p.d.arc([44, 36 + y, 54, 46 + y], 170, 350, fill=(96, 62, 40), width=3)                  # one curl
    # the basket before him
    q = Pic(118, 104)
    q.d.pieslice([24, 38, 96, 96], 0, 180, fill=c, outline=BLACK)
    for k in range(3):
        for x in range(26, 96, 10):
            q.d.arc([x + 5 * (k % 2), 66 + 9 * k, x + 10 + 5 * (k % 2), 74 + 9 * k], 180, 360, fill=shade(c, 0.66), width=2)
    b = np.array(q.im)
    m = Image.new("L", (118, 104), 0)
    ImageDraw.Draw(m).pieslice([24, 38, 96, 96], 0, 180, fill=255)
    b[np.asarray(m) == 0] = 0
    p.im.alpha_composite(Image.fromarray(b))
    p = Pic_of(p.im)
    p.d.pieslice([24, 38, 96, 96], 0, 180, outline=BLACK)
    p.d.rounded_rectangle([22, 63, 98, 71], 4, fill=shade(c, 1.25), outline=BLACK)
    p.d.arc([22, 74, 98, 100], 10, 170, fill=(214, 238, 250), width=2)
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


def no_harps():
    """Saul has thought of the sea as well: no harps. (One plain shape: the game's own harp, in black, before the bar, not under it.)"""
    p = Pic(92, 122)
    p.d.ellipse([12, 96, 80, 119], fill=(44, 118, 184), outline=(214, 238, 250))
    p.poly([(24, 104), (30, 90), (62, 90), (68, 104), (58, 111), (34, 111)], (250, 206, 60))
    p.box(42, 72, 50, 92, (120, 84, 54))
    p.disc(46, 40, 38, (224, 48, 44)).disc(46, 40, 30, (252, 252, 248))
    p.line([(25, 19), (67, 61)], (224, 48, 44), 11)
    for r in (32, 34, 36):
        p.d.ellipse([46 - r, 40 - r, 46 + r, 40 + r], outline=(224, 48, 44), width=3)
    p.disc(46, 40, 38, None)
    a = np.array(base.originals()["harp0"])
    yellow = (a[..., 3] > 100) & (a[..., 0] > 150) & (a[..., 2] < 140)
    line = (a[..., 3] > 100) & (a[..., :3].max(2) < 90)
    yy, xx = np.nonzero(yellow)
    m = (yellow | line)[yy.min() - 1:yy.max() + 2, xx.min() - 1:xx.max() + 2]
    q = np.zeros(m.shape + (4,), np.uint8)
    q[m] = (28, 28, 36, 255)
    h = Image.fromarray(q)
    k = 43 / max(h.size)
    h = tinted(h, k)
    q = Image.new("RGBA", p.im.size, CLEAR)
    q.alpha_composite(base.edge(ImageOps.expand(h, 4, CLEAR), 2, (252, 252, 248, 255)), (48 - h.width // 2 - 4, 43 - h.height // 2 - 4))
    q = np.array(q)
    yy, xx = np.mgrid[0:122, 0:92]
    q[(xx - 46) ** 2 + (yy - 40) ** 2 > 29 ** 2] = 0
    p.im.alpha_composite(Image.fromarray(q))
    p.im.alpha_composite(h, (48 - h.width // 2, 43 - h.height // 2))
    return Pic_of(p.im)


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


def serpent(f=0):
    """Leviathan as an old gentleman, taking his bath. Canst thou draw him out with an hook (Job 41:1)? The line is painted, on the isle."""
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
    # the hook in the corner of his mouth
    q.d.line([(37, 60 + s), (37, 50 + s)], fill=BLACK, width=5)
    q.d.arc([37, 41 + s, 53, 60 + s], 190, 20, fill=BLACK, width=5)
    q.d.line([(37, 60 + s), (37, 50 + s)], fill=(214, 220, 232), width=3)
    q.d.arc([38, 42 + s, 52, 59 + s], 190, 10, fill=(214, 220, 232), width=3)
    a = np.array(q.im)
    a[base_y + 2:] = 0
    p.im.alpha_composite(Image.fromarray(a))
    p = Pic_of(p.im)
    for x, r in ((284, 30), (226, 40), (158, 46), (102, 30), (320, 14)):
        ripples(p, x, base_y + 2, r)
    return p


def _bend(pts):
    from worldlib import spline
    return [tuple(v) for v in spline(pts, 5.0)]


# ------------------------------------------------------------- Saul's treasures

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
    """His seat on board, from the front, in purple and gold: a high back with a crown on it, two arms, feet."""
    p = Pic(76, 100)
    g, d, purple = GOLD, shade(GOLD, 0.74), (126, 62, 160)
    p.d.ellipse([6, 82, 74, 99], fill=(0, 0, 0, 80))
    for x in (13, 53):                                      # feet
        p.box(x, 82, x + 9, 93, d)
    p.d.rounded_rectangle([12, 14, 62, 76], 12, fill=g, outline=BLACK)
    p.d.rounded_rectangle([18, 21, 56, 76], 8, fill=purple, outline=BLACK)
    for x, y in ((28, 32), (46, 32), (37, 42)):
        p.disc(x, y, 2, (250, 226, 130), None)
    # the crown on top of it
    p.poly([(20, 18), (17, 2), (27, 9), (37, -1), (47, 9), (57, 2), (54, 18)], (255, 222, 96))
    # the seat
    p.d.rounded_rectangle([14, 52, 60, 68], 7, fill=shade(purple, 1.25), outline=BLACK)
    p.line([(20, 56), (50, 56)], shade(purple, 1.6), 2)
    p.box(12, 68, 62, 84, g).line([(16, 76), (58, 76)], d, 3)
    for x in (5, 59):                                       # its arms, a knob at each end
        p.d.rounded_rectangle([x, 44, x + 10, 84], 4, fill=g, outline=BLACK)
        p.line([(x + 3, 54), (x + 3, 80)], (255, 236, 150), 2)
        p.disc(x + 5, 47, 7, (255, 222, 96))
    return p


def bather():
    """A sheep on holiday, in a ring that is a flamingo: she lies on her back and looks at us, a coconut in her hoof."""
    p = Pic(118, 116)
    pink, wool, dark, water = (250, 134, 172), (250, 248, 240), (84, 74, 80), (44, 118, 184)
    p.d.ellipse([8, 60, 110, 112], fill=water)
    # the far side of the ring
    p.oval(12, 48, 104, 104, pink)
    p.oval(32, 60, 84, 88, water)
    # she: legs, wool, face
    for x in (40, 76):
        p.d.rounded_rectangle([x - 5, 70, x + 5, 100], 5, fill=dark, outline=BLACK)
    q = Pic(118, 116)
    for x, y, r in ((58, 66, 19), (42, 62, 11), (74, 62, 11), (46, 76, 11), (70, 76, 11), (58, 80, 12), (58, 46, 12)):
        q.d.ellipse([x - r, y - r, x + r, y + r], fill=wool)
    p.paste(q.outline(), 0, 0)
    for x, y in ((48, 70), (62, 74), (70, 66), (56, 82)):
        p.d.arc([x - 5, y - 4, x + 5, y + 5], 200, 340, fill=(190, 186, 176), width=2)
    for k in (-1, 1):
        p.poly([(58 + 11 * k, 34), (58 + 27 * k, 30), (58 + 26 * k, 38), (58 + 12 * k, 42)], (232, 168, 170))
    p.oval(44, 22, 72, 58, dark)
    p.oval(50, 44, 66, 56, shade(dark, 1.5), None)
    p.line([(55, 48), (56, 50)], BLACK, 2).line([(61, 48), (60, 50)], BLACK, 2)
    p.d.arc([51, 45, 65, 55], 25, 155, fill=(250, 240, 240), width=2)
    q = Pic(118, 116)
    for x, y, r in ((50, 24, 8), (58, 20, 9), (66, 24, 8)):
        q.d.ellipse([x - r, y - r, x + r, y + r], fill=wool)
    p.paste(q.outline(), 0, 0)
    p.d.rounded_rectangle([44, 31, 57, 41], 3, fill=(28, 28, 36), outline=BLACK)          # she keeps cool, too
    p.d.rounded_rectangle([59, 31, 72, 41], 3, fill=(28, 28, 36), outline=BLACK)
    p.line([(44, 32), (72, 32)], BLACK, 3).line([(47, 34), (52, 34)], (170, 190, 220), 2).line([(62, 34), (67, 34)], (170, 190, 220), 2)
    # the near side of the ring, before her
    q = Pic(118, 116)
    q.d.ellipse([12, 48, 104, 104], fill=pink)
    q.d.ellipse([32, 56, 84, 86], fill=CLEAR)
    a = np.array(q.im)
    a[:82] = 0
    p.im.alpha_composite(Image.fromarray(a))
    p = Pic_of(p.im)
    p.d.arc([12, 48, 104, 104], 0, 180, fill=BLACK)
    p.d.arc([32, 56, 84, 86], 40, 140, fill=BLACK)
    p.d.arc([18, 54, 98, 98], 30, 150, fill=shade(pink, 1.5), width=4)
    # its neck and its head, and a coconut with a straw
    neck = curve((98, 84), (116, 58), (100, 46), 8) + curve((100, 46), (88, 34), (98, 26), 8)[1:]
    p.d.line(neck, fill=BLACK, width=13, joint="curve")
    p.d.line(neck, fill=pink, width=11, joint="curve")
    p.disc(99, 24, 9, pink).d.rectangle([92, 27, 100, 32], fill=pink)
    p.poly([(106, 20), (115, 25), (112, 34), (106, 29)], (252, 246, 240)).poly([(114, 25), (112, 34), (109, 30)], BLACK)
    p.disc(101, 22, 2, BLACK, None)
    p.line([(74, 66), (86, 58)], BLACK, 9).line([(74, 66), (86, 58)], wool, 7)
    p.disc(88, 54, 9, (136, 90, 54)).oval(81, 46, 95, 54, (250, 248, 240)).line([(89, 50), (84, 34)], (226, 62, 52), 3)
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


def brim_sign():
    """Mind the edge: somebody falls off. (One plain shape.)"""
    p = Pic(112, 138)
    p.d.ellipse([20, 112, 92, 135], fill=(44, 118, 184), outline=(214, 238, 250))
    p.poly([(34, 120), (40, 106), (72, 106), (78, 120), (68, 127), (44, 127)], (250, 206, 60))
    p.box(52, 90, 60, 108, (120, 84, 54))
    p.poly([(56, 1), (109, 94), (3, 94)], (224, 48, 44)).poly([(56, 22), (91, 84), (21, 84)], (252, 252, 248))
    k = (28, 28, 34)
    p.d.polygon([(28, 72), (45, 72), (45, 84), (21, 84)], fill=k)        # the edge, and he beyond it
    p.d.ellipse([52, 64, 68, 80], fill=k)
    p.d.line([(62, 62), (59, 46)], fill=k, width=11)
    for a in (((64, 60), (74, 64), (80, 74)), ((57, 59), (50, 62), (46, 56)), ((61, 47), (69, 44), (66, 34)), ((57, 47), (51, 42), (54, 32))):
        p.d.line(a, fill=k, width=6, joint="curve")
        p.disc(*a[-1], 3, k, None)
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


# ----------------------------------------------------------------- lettering

STROKES = {
    "A": ([[(0, 6), (0, 2), (2, 0), (4, 2), (4, 6)], [(0, 4), (4, 4)]], 4), "B": ([[(0, 0), (0, 6), (3, 6), (4, 5), (4, 4), (3, 3), (0, 3)], [(0, 0), (3, 0), (4, 1), (4, 2), (3, 3)]], 4),
    "C": ([[(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5)]], 4), "D": ([[(0, 0), (0, 6), (2.6, 6), (4, 4.4), (4, 1.6), (2.6, 0), (0, 0)]], 4),
    "E": ([[(3.6, 0), (0, 0), (0, 6), (3.6, 6)], [(0, 3), (3, 3)]], 3.6), "F": ([[(3.6, 0), (0, 0), (0, 6)], [(0, 3), (3, 3)]], 3.6),
    "G": ([[(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5), (4, 3.2), (2.4, 3.2)]], 4), "H": ([[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]], 4),
    "I": ([[(0, 0), (0, 6)]], 0), "J": ([[(3, 0), (3, 5), (2, 6), (1, 6), (0, 5)]], 3), "K": ([[(0, 0), (0, 6)], [(3.8, 0), (0, 3.6)], [(1.3, 2.6), (4, 6)]], 4),
    "L": ([[(0, 0), (0, 6), (3.4, 6)]], 3.4), "M": ([[(0, 6), (0, 0), (2.5, 3.4), (5, 0), (5, 6)]], 5), "N": ([[(0, 6), (0, 0), (4, 6), (4, 0)]], 4),
    "O": ([[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)]], 4), "P": ([[(0, 6), (0, 0), (3, 0), (4, 1), (4, 2.4), (3, 3.4), (0, 3.4)]], 4),
    "Q": ([[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)], [(2.4, 4), (4.4, 6.4)]], 4), "R": ([[(0, 6), (0, 0), (3, 0), (4, 1), (4, 2.4), (3, 3.4), (0, 3.4)], [(2, 3.4), (4, 6)]], 4),
    "S": ([[(4, 1), (3, 0), (1, 0), (0, 1), (0, 2), (1, 3), (3, 3), (4, 4), (4, 5), (3, 6), (1, 6), (0, 5)]], 4), "T": ([[(0, 0), (4, 0)], [(2, 0), (2, 6)]], 4),
    "U": ([[(0, 0), (0, 5), (1, 6), (3, 6), (4, 5), (4, 0)]], 4), "V": ([[(0, 0), (2, 6), (4, 0)]], 4), "W": ([[(0, 0), (1.3, 6), (2.6, 2), (3.9, 6), (5.2, 0)]], 5.2),
    "X": ([[(0, 0), (4, 6)], [(4, 0), (0, 6)]], 4), "Y": ([[(0, 0), (2, 3), (4, 0)], [(2, 3), (2, 6)]], 4), "Z": ([[(0, 0), (4, 0), (0, 6), (4, 6)]], 4),
    "0": ([[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)]], 4), "1": ([[(0, 1.4), (1.6, 0), (1.6, 6)]], 1.8), "2": ([[(0, 1), (1, 0), (3, 0), (4, 1), (4, 2.2), (0, 6), (4, 6)]], 4),
    "3": ([[(0, 0), (4, 0), (2, 2.4), (3.2, 2.6), (4, 3.6), (4, 5), (3, 6), (1, 6), (0, 5)]], 4), "4": ([[(3, 6), (3, 0), (0, 4), (4, 4)]], 4), "5": ([[(4, 0), (0, 0), (0, 2.6), (3, 2.6), (4, 3.6), (4, 5), (3, 6), (0, 6)]], 4),
    "6": ([[(3.6, 0), (1.4, 0), (0, 2), (0, 5), (1, 6), (3, 6), (4, 5), (4, 3.8), (3, 2.8), (0, 2.9)]], 4), "7": ([[(0, 0), (4, 0), (1.4, 6)]], 4),
    "8": ([[(1, 0), (3, 0), (4, 1), (4, 2), (3, 3), (1, 3), (0, 4), (0, 5), (1, 6), (3, 6), (4, 5), (4, 4), (3, 3)], [(1, 3), (0, 2), (0, 1), (1, 0)]], 4), "9": ([[(0.4, 6), (2.6, 6), (4, 4), (4, 1), (3, 0), (1, 0), (0, 1), (0, 2.2), (1, 3.2), (4, 3.1)]], 4),
    "!": ([[(0, 0), (0, 4)], [(0, 5.6), (0, 6)]], 0), "?": ([[(0, 1), (1, 0), (3, 0), (4, 1), (4, 2), (2, 3.4), (2, 4.2)], [(2, 5.6), (2, 6)]], 4), ".": ([[(0, 5.6), (0, 6)]], 0),
    ",": ([[(0.4, 5.4), (0, 7)]], 0.4), "-": ([[(0, 3), (2.4, 3)]], 2.4), "'": ([[(0, 0), (0, 1.6)]], 0), ":": ([[(0, 1.8), (0, 2.2)], [(0, 5), (0, 5.4)]], 0), "/": ([[(0, 6), (3, 0)]], 3), " ": ([], 1.4),
    ">": ([[(0, 3), (5, 3)], [(3, 1), (5, 3), (3, 5)]], 5), "<": ([[(5, 3), (0, 3)], [(2, 1), (0, 3), (2, 5)]], 5), "%": ([[(0, 6), (4, 0)], [(0.4, 0.4), (0.8, 0.8)], [(3.4, 5.4), (3.8, 5.8)]], 4), "&": ([[(4, 6), (0.6, 1.6), (1, 0), (2.4, 0), (2.8, 1.4), (0, 4), (0.4, 5.6), (2, 6), (4, 3.6)]], 4),
}


def width_of(s, h, w=2):
    k = h / 6
    return sum(STROKES[c][1] * k + w + 0.3 * h for c in s) - 0.3 * h


def write(p, x, y, s, h=16, c=(40, 34, 44), w=3, middle=False):
    """Capitals, painted with a brush [w] pixels wide; (x, y) is the upper left corner, or the middle of the upper edge."""
    if middle:
        x -= width_of(s, h, w) / 2
    k = h / 6
    for ch in s:
        lines, a = STROKES[ch]
        for l in lines:
            q = [(round(x + w / 2 + u * k), round(y + v * k)) for u, v in l]
            p.d.line(q, fill=c, width=w, joint="curve")
            if w > 2:                                       # round ends
                for a0, b0 in (q[0], q[-1]):
                    p.d.ellipse([a0 - w / 2 + 0.5, b0 - w / 2 + 0.5, a0 + w / 2 - 0.5, b0 + w / 2 - 0.5], fill=c)
        x += a * k + w + 0.3 * h
    return p


def sign(lines, w, h, c=(214, 170, 108), ink=(70, 44, 30), size=16, post=16, brush=3):
    """A board on a post, with something to read on it."""
    p = Pic(w + 6, h + post + 8)
    if post:
        p.oval(w // 2 - 11, h + post - 3, w // 2 + 15, h + post + 5, (0, 0, 0, 60), None)
        p.box(w // 2 - 4, h - 2, w // 2 + 4, h + post, (138, 92, 54))
    p.poly([(1, 3), (w - 2, 0), (w, h - 3), (0, h)], c)
    p.line([(3, 5), (w - 4, 2)], shade(c, 1.35))
    p.line([(2, h - 3), (w - 2, h - 5)], shade(c, 0.78), 2)
    gap = (h - len(lines) * size) / (len(lines) + 1)
    for i, s in enumerate(lines):
        write(p, w / 2, gap + i * (size + gap) - 1, s, size, ink, brush, True)
    return p


# ------------------------------------------------------- the pier and the atoll

def post(r=11, sea=(44, 118, 184)):
    """A pile of the pier, in the water."""
    p = Pic(3 * r + 1, 3 * r + 3)
    x = r + 3
    p.d.ellipse([4, r + 1, 3 * r, 3 * r + 2], fill=sea)
    p.disc(x, x + 3, r, (112, 74, 46)).disc(x, x - 1, r, (186, 134, 84)).disc(x, x - 1, r * 0.55, None, (140, 96, 58))
    return p


def pier_head():
    """Where the quay ends and the sea opens: a stone with an iron ring."""
    p = Pic(34, 52)
    p.d.ellipse([2, 34, 33, 51], fill=(44, 118, 184))
    p.d.rounded_rectangle([2, 4, 28, 44], 4, fill=(150, 140, 124), outline=BLACK)
    p.line([(3, 34), (27, 34)], (118, 108, 94))
    p.d.rounded_rectangle([2, 4, 28, 24], 4, fill=(214, 205, 188), outline=BLACK)
    p.disc(15, 14, 5, None, BLACK).disc(15, 14, 4, None, (32, 158, 158))
    return p


def fishes_in():
    p = Pic(34, 34)
    for x, y, c in ((11, 12, (250, 170, 50)), (21, 16, (190, 204, 220)), (13, 22, (226, 92, 86))):
        p.oval(x - 7, y - 4, x + 7, y + 4, c).dot(x - 4, y - 1, BLACK)
    return p


def catch():
    """The day's catch, in a crate: two tails look out of it."""
    p = Pic(64, 82)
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
    return p


def tower_light():
    """The lighthouse, that stands across its mole: the portal at its foot is the door."""
    p = Pic(156, 152)
    m, y0, y1 = 78, 150, 56
    half = lambda t: 47 - 17 * t                            # its sides, t = 0 at the foot, 1 at the top
    y = lambda t: y0 + (y1 - y0) * t
    n = 5
    for i in range(n):
        a, b = i / n, (i + 1) / n
        c = (222, 62, 54) if i % 2 == 0 else (250, 248, 240)
        p.poly([(m - half(a), y(a)), (m + half(a), y(a)), (m + half(b), y(b)), (m - half(b), y(b))], c)
        p.d.polygon([(m + half(a) - 15, y(a) - 1), (m + half(a) - 1, y(a) - 1), (m + half(b) - 1, y(b) + 1), (m + half(b) - 13, y(b) + 1)], fill=shade(c, 0.82))
        p.d.polygon([(m - half(a) + 5, y(a) - 1), (m - half(a) + 9, y(a) - 1), (m - half(b) + 9, y(b) + 1), (m - half(b) + 5, y(b) + 1)], fill=shade(c, 1.3))
    # the door's arch, of blocks
    cx, cy = m, y0 + 24
    p.d.pieslice([cx - 50, cy - 50, cx + 50, cy + 50], 200, 340, fill=(188, 178, 160), outline=BLACK)
    for a in range(205, 340, 15):
        t = math.radians(a)
        p.line([(cx + 40 * math.cos(t), cy + 40 * math.sin(t)), (cx + 50 * math.cos(t), cy + 50 * math.sin(t))], (120, 110, 96))
    p.d.pieslice([cx - 40, cy - 40, cx + 40, cy + 40], 195, 345, fill=(52, 34, 66), outline=BLACK)
    for x, yy in ((m, 106), (m, 82)):
        p.d.pieslice([x - 7, yy - 8, x + 7, yy + 8], 180, 360, fill=(60, 74, 104), outline=BLACK)
        p.box(x - 7, yy, x + 7, yy + 8, (60, 74, 104)).line([(x - 6, yy), (x + 6, yy)], (60, 74, 104))
    p.box(m - 38, 48, m + 38, 57, (92, 96, 108))
    for x in range(m - 36, m + 40, 9):
        p.line([(x, 48), (x, 38)], (92, 96, 108), 2)
    p.line([(m - 38, 38), (m + 38, 38)], (92, 96, 108), 3)
    p.box(m - 19, 24, m + 19, 48, (255, 240, 150))
    p.disc(m, 36, 8, (255, 255, 236), None)
    for x in (-19, -7, 7, 19):
        p.line([(m + x, 24), (m + x, 48)], BLACK, 2)
    p.d.pieslice([m - 26, 4, m + 26, 46], 180, 360, fill=(222, 62, 54), outline=BLACK)
    p.d.arc([m - 20, 9, m + 14, 44], 190, 260, fill=(250, 150, 140), width=3)
    p.line([(m - 26, 25), (m + 26, 25)], BLACK, 2)
    p.disc(m, 5, 4, (250, 214, 70))
    return p


def jawbones():
    """A whale's skull, bleached by the sun; its mouth is where the portal is (46 pixels below the picture's middle). It lies on the sand,
    as thick as a wall: a heavy edge, one sees its side below, and it throws a dark shadow."""
    p = Pic(212, 180)
    m, bone, dim, side = 106, (246, 241, 226), (206, 196, 172), (168, 152, 124)
    arch = [(m + 47 * math.cos(math.radians(a)), 136 + 47 * math.sin(math.radians(a))) for a in range(330, 209, -8)]
    out = [(-74, 99), (-80, 73), (-70, 45), (-48, 26), (-22, 17), (0, 14), (22, 17), (48, 26), (70, 45), (80, 73), (74, 99), (64, 108), (50, 107)]
    whole = [(m + x, y) for x, y in out] + arch + [(m - 50, 107), (m - 64, 108)]
    p.d.polygon([(m + x + 18, y + 17) for x, y in out] + [(m - 50, 123), (m - 56, 110)], fill=(0, 0, 0, 84))
    for k in range(10, -1, -1):                             # its side, ten pixels high
        p.d.polygon([(x, y + k) for x, y in whole], fill=side if k else bone)
    for x in (-72, -62, 60, 70):                            # (a little rough)
        p.line([(m + x, 102), (m + x + 1, 114)], shade(side, 0.82), 2)
    a = np.array(p.im)
    on = a[..., 3] == 255                                   # around all of it, thick and black
    g = on.copy()
    for _ in range(3):
        n = g.copy()
        n[1:] |= g[:-1]; n[:-1] |= g[1:]; n[:, 1:] |= g[:, :-1]; n[:, :-1] |= g[:, 1:]
        g = n
    a[g & ~on] = BLACK
    p = Pic_of(Image.fromarray(a))
    p.d.polygon(whole, fill=bone, outline=BLACK)
    p.d.polygon([(m + 72, 55), (m + 78, 74), (m + 72, 98), (m + 64, 106), (m + 52, 104), (m + 58, 92), (m + 64, 74)], fill=dim)
    p.d.polygon([(m - 72, 75), (m - 66, 53), (m - 52, 36), (m - 56, 54), (m - 62, 78), (m - 62, 99), (m - 68, 99)], fill=(253, 251, 242))
    # cracks, the holes of its eyes; somebody lives in one of them
    for l in ([(24, 19), (28, 26), (24, 32)], [(57, 47), (52, 52), (56, 59)], [(-36, 94), (-30, 99), (-32, 104)]):
        p.line([(m + x, y) for x, y in l], dim, 2)
    for x in (m - 51, m + 51):
        p.oval(x - 16, 69, x + 16, 95, dim).oval(x - 13, 72, x + 13, 93, (70, 52, 58))
    for k in (-1, 1):
        p.disc(m + 51 + 5 * k, 81, 4, (255, 255, 255)).disc(m + 51 + 5 * k, 82, 1, BLACK)
        p.line([(m + 51 + 5 * k, 85), (m + 51 + 4 * k, 89)], (230, 84, 56), 3)
    # teeth around the mouth
    for a in range(216, 330, 12):
        t, u = math.radians(a), math.radians(a + 8)
        r = lambda q, v: (m + q * math.cos(v), 136 + q * math.sin(v))
        p.poly([r(47, t), r(47, u), r(39, (t + u) / 2)], (252, 250, 240))
    write(p, m, 30, "JONAH", 15, (134, 104, 78), 3, True)
    write(p, m, 50, "WAS HERE", 15, (134, 104, 78), 3, True)
    return p


def keeper(f=0):
    """Of the lighthouse: he fishes from a deck chair, to the right."""
    p = Pic(200, 120)
    p.oval(24, 88, 116, 110, (0, 0, 0, 56), None)
    wood, skin = (176, 122, 66), (222, 170, 128)
    p.line([(36, 104), (82, 66)], BLACK, 5).line([(36, 104), (82, 66)], wood, 3)
    p.line([(30, 68), (82, 106)], BLACK, 5).line([(30, 68), (82, 106)], wood, 3)
    p.poly([(18, 52), (27, 48), (54, 84), (86, 84), (88, 91), (49, 92)], (52, 128, 190))
    p.line([(24, 52), (52, 87), (86, 88)], (250, 248, 240), 2)
    # he: a blue jersey, white trousers and beard, a captain's cap
    p.poly([(54, 78), (92, 70), (104, 88), (112, 88), (112, 95), (96, 96), (88, 82), (58, 90)], (244, 240, 226))
    p.oval(105, 86, 119, 96, (110, 72, 48))
    p.poly([(32, 50), (50, 46), (66, 78), (52, 86)], (44, 66, 122))
    y = [0, 0, 2, 0][f % 4]
    p.line([(47, 56), (72, 64 + y)], BLACK, 9).line([(47, 56), (72, 64 + y)], (44, 66, 122), 7)
    p.disc(74, 64 + y, 4, skin)
    p.disc(35, 38, 13, skin)
    p.poly([(30, 38), (47, 38), (50, 46), (44, 56), (34, 54), (27, 46)], (246, 246, 240))
    p.line([(40, 44), (46, 44)], (150, 90, 80), 2)
    p.box(41, 35, 43, 37, BLACK, None)
    p.poly([(20, 33), (22, 22), (46, 20), (49, 30)], (250, 250, 246)).poly([(21, 34), (48, 30), (57, 34), (46, 36), (22, 38)], (36, 44, 74))
    # the rod, the line, the float
    a, b = (72, 66 + y), (166, 22 + 2 * y)
    p.line([a, b], BLACK, 4).line([a, b], (206, 166, 96), 2)
    d = [0, 2, 9, 3][f % 4]
    p.line([b, (180, 84 + d)], (250, 250, 250))
    ripples(p, 180, 92, 13 + d // 3)
    p.disc(180, 88 + d, 5, (250, 250, 244)).d.pieslice([175, 83 + d, 185, 93 + d], 180, 360, fill=(226, 62, 52), outline=BLACK)
    return p


def snout(f=0):
    """A dolphin holds her head out of the water, and looks to the right: is that my tail over there?"""
    p = Pic(60, 58)
    c, belly = (108, 132, 164), (226, 234, 242)
    ripples(p, 28, 50, 22)
    y = [0, 1, 0, -2][f % 4]
    p.poly([(15, 52), (12, 30 + y), (16, 14 + y), (28, 7 + y), (38, 13 + y), (42, 20 + y), (56, 22 + y), (57, 27 + y), (44, 31 + y), (40, 52)], c)
    p.poly([(26, 51), (27, 34 + y), (36, 27 + y), (55, 25 + y), (56, 27 + y), (44, 31 + y), (39, 51)], belly, None)
    p.line([(38, 26 + y), (55, 25 + y)], shade(c, 0.5))
    p.disc(33, 19 + y, 3, (255, 255, 255)).disc(34 + (f % 4 == 1), 19 + y, 1, BLACK, None)
    p.line([(18, 16 + y), (26, 10 + y)], shade(c, 1.5), 2)
    p.d.rectangle([0, 51, 60, 58], fill=CLEAR)
    p.d.arc([10, 44, 46, 56], 0, 180, fill=(214, 238, 250), width=2)
    return p


def crest(f=0):
    """Two cells of the water that stands beside a parted way: seen from above, its top curls away to the left."""
    h = 96
    p = Pic(40, h)
    a = np.zeros((h, 40, 4), np.uint8)
    yy, xx = np.mgrid[0:h, 0:40]
    w = 2 * math.pi / h
    s = f * 2 * math.pi / 3
    edge = 9 + 3.2 * np.sin(2 * w * yy + s) + 2.0 * np.sin(3 * w * yy - s + 1)
    curl = edge + 7 + 1.8 * np.sin(4 * w * yy + 2 * s)
    a[xx >= edge - 2] = (150, 200, 230, 255)                # an edge around the foam
    a[xx >= edge] = (250, 253, 255, 255)
    a[xx >= curl] = (150, 214, 240, 255)
    a[xx >= curl + 4] = (82, 160, 216, 255)
    a[(xx >= curl + 4) & ((yy * 3 + xx + 5 * f) % 23 < 4)] = (120, 190, 232, 255)
    a[xx >= 30] = (44, 112, 180, 255)
    a[(xx >= 30) & (yy % 16 < 7)] = (56, 128, 196, 255)
    a[xx >= 38] = BLACK
    return Pic_of(Image.fromarray(a))


# ------------------------------------------------------------------- people

FACE = (222, 170, 128)


def limb(p, pts, c, w=7):
    p.d.line(pts, fill=BLACK, width=w + 2, joint="curve")
    p.d.line(pts, fill=c, width=w, joint="curve")


def figure(p, x, y, robe, k=1.0, skin=FACE, hair=(84, 56, 44), left=(-17, 22), right=(17, 22), hat=None, hat_c=(250, 248, 240), beard=None, trim=None, belt=None,
           mouth=0, look=0, wide=1.0, sleeve=True, legs=None, shadow=True):
    """Somebody standing, seen from the front, his feet at (x, y), about 78 pixels tall. [left], [right]: his hands, from the shoulders."""
    f = lambda a, b: (x + a * k, y + b * k)
    if shadow:
        p.d.ellipse([x - 19 * k * wide, y - 5 * k, x + 21 * k * wide, y + 6 * k], fill=(0, 0, 0, 56))
    if legs:                                                # a short tunic, and legs under it
        for s in (-1, 1):
            p.box(*f(6 * s - 3, -22), *f(6 * s + 3, -2), legs)
            p.oval(*f(6 * s - 5, -5), *f(6 * s + 5, 2), shade(robe, 0.5))
    else:
        for s in (-1, 1):
            p.oval(*f(7 * s - 6, -5), *f(7 * s + 6, 3), shade(robe, 0.5))
    low = -18 if legs else -2
    p.poly([f(-10 * wide, -47), f(10 * wide, -47), f((14 if legs else 17) * wide, low), f(-(14 if legs else 17) * wide, low)], robe)
    p.d.polygon([f(4 * wide, -46), f(9 * wide, -46), f((13 if legs else 16) * wide, low - 1), f(7 * wide, low - 1)], fill=shade(robe, 0.86))
    if trim:
        p.line([f(-(13 if legs else 16) * wide, low - 4), f((13 if legs else 16) * wide, low - 4)], trim, max(2, int(3 * k)))
    if belt:
        p.line([f(-12 * wide, -30), f(12 * wide, -30)], belt, max(2, int(4 * k)))
    for s, h in ((-1, left), (1, right)):
        if h is None:
            continue
        a, b = f(10 * s * wide, -43), f(10 * s * wide + h[0], -43 + h[1])
        mid = ((a[0] + b[0]) / 2 + 3 * s * k, (a[1] + b[1]) / 2 + 2 * k)
        limb(p, [a, mid, b], robe if sleeve else skin, max(3, int(7 * k)))
        p.disc(b[0], b[1], 4 * k, skin)
    hx, hy = f(0, -59)
    r = 11.5 * k
    if hat == "scarf":
        p.d.ellipse([hx - r - 3 * k, hy - r - 3 * k, hx + r + 3 * k, hy + r + 5 * k], fill=hat_c, outline=BLACK)
        p.poly([f(-14, -56), f(-15, -38), f(-6, -44), f(6, -44), f(15, -38), f(14, -56)], hat_c)
        p.d.ellipse([hx - r - 2 * k, hy - r - 2 * k, hx + r + 2 * k, hy + r + 4 * k], fill=hat_c)
    elif hat == "nemes":
        p.poly([f(-10, -71), f(10, -71), f(17, -42), f(9, -40), f(-9, -40), f(-17, -42)], (244, 200, 80))
        for j in range(4):
            for s in (-1, 1):
                p.line([f(s * (9 + 1.6 * j), -64 + 6 * j), f(s * (12 + 1.6 * j), -62 + 6 * j)], (60, 104, 180), max(2, int(3 * k)))
    elif hair and hat not in ("cap", "straw", "bath", "helm"):
        p.d.pieslice([hx - r - 2 * k, hy - r - 2 * k, hx + r + 2 * k, hy + r + 2 * k], 170, 370, fill=hair, outline=BLACK)
    p.oval(hx - 9 * k, hy - 10 * k, hx + 9 * k, hy + 11 * k, skin)
    if hair and not hat:
        p.d.pieslice([hx - 10 * k, hy - 12 * k, hx + 10 * k, hy + 8 * k], 190, 350, fill=hair)
    if beard:
        p.poly([f(-9, -58), f(-5, -53), f(5, -53), f(9, -58), f(8, -46), f(0, -39), f(-8, -46)], beard)
    for s in (-1, 1):
        e = f(4 * s + look, -60)
        p.d.ellipse([e[0] - 1.4 * k, e[1] - 1.8 * k, e[0] + 1.4 * k, e[1] + 1.8 * k], fill=BLACK)
    m = f(look * 0.6, -53)
    if mouth == 0:
        p.d.arc([m[0] - 4 * k, m[1] - 4 * k, m[0] + 4 * k, m[1] + 2 * k], 20, 160, fill=(120, 50, 50), width=max(1, int(2 * k)))
    elif mouth == 1:
        p.d.ellipse([m[0] - 3.5 * k, m[1] - 3 * k, m[0] + 3.5 * k, m[1] + 3 * k], fill=(120, 40, 50), outline=BLACK)
    else:
        p.line([(m[0] - 3 * k, m[1]), (m[0] + 3 * k, m[1])], (120, 50, 50), max(1, int(2 * k)))
    if hat == "cap":
        p.poly([f(-12, -65), f(-13, -74), f(13, -74), f(12, -65)], hat_c)
        p.poly([f(-12, -65), f(12, -65), f(15, -61), f(-9, -61)], (30, 34, 52))
        p.disc(*f(0, -69), 2.4 * k, (250, 214, 70))
    elif hat == "straw":
        p.oval(*f(-18, -70), *f(18, -62), (238, 206, 118)).oval(*f(-9, -78), *f(9, -64), (248, 222, 146))
    elif hat == "bath":
        p.d.pieslice([hx - r - k, hy - r - 2 * k, hx + r + k, hy + r], 180, 360, fill=hat_c, outline=BLACK)
        for j in (-1, 0, 1):
            p.disc(hx + 6 * j * k, hy - 7 * k, 2.2 * k, shade(hat_c, 1.5), None)
    elif hat == "helm":
        p.d.pieslice([hx - r - k, hy - r - 3 * k, hx + r + k, hy + r], 180, 360, fill=hat_c, outline=BLACK)
        p.box(hx - r - 2 * k, hy - 2 * k, hx + r + 2 * k, hy, shade(hat_c, 0.8))
    elif hat == "toque":
        p.box(*f(-8, -72), *f(8, -64), hat_c)
        q = Pic(*p.im.size)
        for a, b, c in ((-7, -76, 6), (0, -80, 7), (7, -76, 6), (0, -75, 7)):
            q.d.ellipse([*f(a - c, b - c), *f(a + c, b + c)], fill=hat_c)
        p.im.alpha_composite(q.outline().im)
        p.d.rectangle([*f(-7, -73), *f(7, -65)], fill=hat_c)
    elif hat == "band":
        p.box(hx - 10 * k, hy - 7 * k, hx + 10 * k, hy - 4 * k, hat_c)
    elif hat == "turban":
        p.d.ellipse([hx - 13 * k, hy - 18 * k, hx + 13 * k, hy - 2 * k], fill=hat_c, outline=BLACK)
        p.line([f(-10, -66), f(8, -74)], shade(hat_c, 0.8), 2)
        p.line([f(-6, -62), f(12, -69)], shade(hat_c, 0.8), 2)
    return p


# ------------------------------------------------------ the shore of the exodus

def timbrel(p, x, y, k=0):
    p.disc(x, y, 9, (244, 226, 184)).disc(x, y, 9, None, (150, 96, 50)).disc(x, y, 8, None, (150, 96, 50))
    for i in range(5):
        a = i * math.tau / 5 + k
        p.disc(x + 9 * math.cos(a), y + 9 * math.sin(a), 2, (250, 214, 70))


def miriam(i=0, up=False, f=0):
    """She and the women with their timbrels: they strike up when the sheep has come across ([up]), not when David has."""
    p = Pic(96, 112)
    robe, scarf = [((206, 70, 110), (250, 214, 90)), ((60, 130, 190), (250, 248, 240)), ((120, 90, 190), (246, 150, 90))][i % 3]
    s = (1 if f % 2 else -1) if up else 0
    if up:
        figure(p, 48 + 2 * s, 104 - 3 * (f % 2), robe, 1.0, left=(-15 + 3 * s, -26), right=(17 + 3 * s, -24), hat="scarf", hat_c=scarf, trim=scarf, mouth=1)
        timbrel(p, 24 + 3 * s, 28 - 3 * (f % 2), f)
        for x, y, c in ((78, 14 + 5 * (f % 2), (224, 60, 49)), (8, 6 + 6 * ((f + 1) % 2), (47, 107, 224))):
            p.im.alpha_composite(base.tiny_note(c, s=0.7).im, (x, y))
    else:
        figure(p, 48, 104, robe, 1.0, left=(6, 20), right=(8, 24), hat="scarf", hat_c=scarf, trim=scarf, mouth=2, look=-2 if f % 2 == 0 else 0)
        timbrel(p, 62, 88, 0.5)
    return Pic_of(p.im)


def chariot(clamped=True):
    """One of Pharaoh's six hundred, stuck in the sand; its wheel is clamped."""
    p = Pic(172, 116)
    red, gold = (196, 58, 48), (244, 200, 80)
    p.d.ellipse([18, 84, 156, 110], fill=(0, 0, 0, 52))
    p.line([(8, 74), (76, 66)], BLACK, 7).line([(8, 74), (76, 66)], (150, 96, 50), 5)       # the shaft
    p.line([(8, 66), (8, 82)], BLACK, 6).line([(8, 66), (8, 82)], (150, 96, 50), 4)
    p.poly([(66, 78), (62, 34), (74, 22), (92, 26), (104, 44), (132, 46), (138, 78)], red)
    p.poly([(66, 78), (62, 34), (74, 22), (82, 24), (74, 40), (78, 78)], shade(red, 1.25), None)
    p.line([(62, 34), (74, 22), (92, 26), (104, 44), (132, 46)], gold, 4)
    p.disc(100, 62, 9, gold).disc(100, 62, 6, (60, 104, 180)).disc(100, 62, 2, gold)
    for x, y in ((128, 20), (136, 24)):                     # a quiver
        p.line([(x, y), (x - 8, 58)], BLACK, 3).line([(x, y), (x - 8, 58)], (190, 122, 66), 1)
    p.poly([(114, 40), (130, 36), (134, 60), (120, 64)], (120, 78, 52))
    m = (100, 82)
    p.d.ellipse([m[0] - 27, m[1] - 27, m[0] + 27, m[1] + 27], fill=(0, 0, 0, 0), outline=BLACK, width=9)
    p.d.ellipse([m[0] - 26, m[1] - 26, m[0] + 26, m[1] + 26], outline=(186, 132, 74), width=6)
    for i in range(6):
        a = i * math.pi / 3 + 0.3
        q = (m[0] + 21 * math.cos(a), m[1] + 21 * math.sin(a))
        p.line([m, q], BLACK, 5).line([m, q], (186, 132, 74), 3)
    p.disc(*m, 6, gold)
    if clamped:
        y = (252, 212, 30)
        p.poly([(108, 60), (126, 56), (134, 66), (130, 98), (114, 100), (110, 90), (120, 86), (120, 72), (110, 72)], y)
        p.disc(113, 80, 6, (90, 94, 104)).disc(113, 80, 2, BLACK)
        for k in range(3):
            p.line([(121 + 3 * k, 62 + 11 * k), (128 + k, 60 + 11 * k)], BLACK, 3)
    p.poly([(60, 112), (66, 100), (84, 104), (100, 98), (118, 104), (136, 99), (146, 112)], (222, 191, 129), None)       # half under the sand
    p.line([(66, 101), (84, 105), (100, 99), (118, 105), (135, 100)], (196, 160, 104), 2)
    return p


def warden(f=0):
    """An Egyptian writes a parking ticket."""
    p = Pic(84, 104)
    d = [(0, 0), (3, 1), (0, 3), (3, 3)][f % 4]
    figure(p, 40, 98, (250, 248, 240), 1.0, skin=(190, 130, 88), left=(6, 12), right=(4 + d[0], 14 + d[1]), hat="nemes", trim=(244, 200, 80), belt=(60, 104, 180), mouth=2, look=-2, legs=(190, 130, 88), sleeve=False)
    p.poly([(24, 60), (42, 56), (46, 76), (28, 80)], (252, 240, 170))
    for i in range(3):
        p.line([(28 + i, 64 + 5 * i), (40 + i, 61 + 5 * i)], (120, 110, 90))
    p.line([(50 + d[0], 60 + d[1]), (43 + d[0], 71 + d[1])], BLACK, 4).line([(50 + d[0], 60 + d[1]), (43 + d[0], 71 + d[1])], (224, 60, 49), 2)
    return p


def frog(f=0):
    """The second plague has stayed for the beach."""
    p = Pic(52, 44)
    c = (96, 178, 84)
    p.oval(6, 32, 46, 42, (0, 0, 0, 50), None)
    for s in (-1, 1):
        p.oval(26 + 14 * s - 9, 20, 26 + 14 * s + 9, 38, shade(c, 0.85))
        p.oval(26 + 9 * s - 6, 33, 26 + 9 * s + 6, 40, c)
    p.oval(12, 12, 40, 37, c)
    p.oval(17, 24, 35, 37, (216, 236, 160), None)
    for s in (-1, 1):
        p.disc(26 + 9 * s, 11, 7, c)
        if f % 4 == 3:
            p.line([(26 + 9 * s - 4, 11), (26 + 9 * s + 4, 11)], BLACK, 2)
        else:
            p.disc(26 + 9 * s, 10, 4, (255, 255, 240)).disc(26 + 9 * s, 10, 2, BLACK, None)
    p.d.arc([17, 12, 35, 27], 20, 160, fill=shade(c, 0.45), width=2)
    if f % 4 == 1:
        p.oval(20, 26, 32, 36, (236, 246, 190))
    return p


def snorkel(f=0):
    """He has it the wrong way round."""
    p = Pic(56, 60)
    q = face(3, f)
    p.im.alpha_composite(q.im, (8, 10))
    p = Pic_of(p.im)
    p.d.rounded_rectangle([13, 17, 41, 31], 6, outline=BLACK, width=4)
    p.d.rounded_rectangle([14, 18, 40, 30], 5, outline=(52, 128, 190), width=2)
    p.line([(33, 38), (45, 40), (45, 56)], BLACK, 7).line([(33, 38), (45, 40), (45, 56)], (250, 206, 60), 5)     # it hangs down
    p.box(41, 52, 49, 58, (226, 62, 52))
    return p


def tent(c=(214, 120, 86)):
    """Of the people on the way."""
    p = Pic(150, 116)
    p.d.ellipse([10, 88, 144, 114], fill=(0, 0, 0, 50))
    p.line([(74, 14), (74, 4)], BLACK, 5).line([(74, 14), (74, 4)], (150, 96, 50), 3)
    p.poly([(74, 10), (140, 96), (8, 96)], c)
    for k in (-2, 0, 2):
        p.d.polygon([(74, 11), (74 + 22 * k + 6, 95), (74 + 22 * k - 6, 95)], fill=shade(c, 1.35))
    p.poly([(74, 34), (92, 96), (56, 96)], shade(c, 0.45))
    p.poly([(74, 34), (56, 96), (46, 96)], shade(c, 0.8))
    p.poly([(74, 10), (140, 96), (8, 96)], None)
    for x, s in ((8, -1), (140, 1)):
        p.line([(x, 96), (x + 8 * s, 104)], BLACK, 2)
    return p


def suitcase(p, x, y, w=30, h=22, c=(176, 110, 60)):
    p.d.arc([x + w / 2 - 7, y - 8, x + w / 2 + 7, y + 6], 180, 360, fill=BLACK, width=3)
    p.box(x, y, x + w, y + h, c)
    for a in (x + 5, x + w - 8):
        p.box(a, y, a + 3, y + h, shade(c, 0.7), None)
    p.line([(x + 1, y + 1), (x + w - 1, y + 1)], shade(c, 1.4))
    p.box(x, y, x + w, y + h, None)


def luggage(i=0):
    """Forty years are long."""
    p = Pic(92, 74)
    p.oval(6, 58, 88, 72, (0, 0, 0, 50), None)
    suitcase(p, 6, 40, 44, 24, (150, 92, 60))
    suitcase(p, 46, 44, 34, 20, (90, 130, 170))
    suitcase(p, 18, 18, 34, 20, (206, 150, 70))
    p.box(58, 26, 70, 44, (120, 170, 110)).d.arc([57, 16, 71, 34], 180, 360, fill=BLACK, width=2)
    return p


# ------------------------------------------------------------------- Jaffa

STRAW = (252, 222, 122)


def in_the_light(im, size=1.0, k=2):
    """A friend whom the riddle turns on: with a light edge all around, so that he is seen on a dark plate, too (and [size] times as large)."""
    im = im.im if isinstance(im, Pic) else im
    if size != 1.0:
        im = im.resize((round(im.width * size), round(im.height * size)), Image.LANCZOS)
        a = np.array(im)
        a[..., 3] = np.where(a[..., 3] > 120, 255, 0)
        im = Image.fromarray(a)
    o = Image.new("RGBA", (im.width + 2 * k + 2, im.height + 2 * k + 2), CLEAR)
    o.alpha_composite(im, (k + 1, k + 1))
    e = base.edge(o, k)
    e.alpha_composite(o)
    return Pic_of(e)


def bundle(p, x, y, r=11, c=(70, 120, 210)):
    """All he has, tied up in a cloth."""
    for s in (-1, 1):
        p.poly([(x, y - r + 3), (x + 9 * s, y - r - 6), (x + 3 * s, y - r + 5)], c)
    p.disc(x, y, r, c)
    for dx, dy in ((-5, -3), (4, -5), (0, 3), (6, 4), (-6, 6)):
        p.disc(x + dx, y + dy, 2, (250, 250, 244), None)


def jonah():
    """He fled from the presence of the LORD: from above, facing up. Shoulders, a beard before him and eyes that look back all the time;
    the straw hat is pushed back, and over his shoulder hangs all he has. Larger than others and in red: one has to see from afar
    that this is a man, who he is, and which way he goes."""
    p = Pic(82, 84)
    coat, dark, hair = (222, 48, 52), (166, 28, 42), (96, 60, 42)
    for s in (-1, 1):                                       # sandals, and the skirts of his coat
        p.oval(40 + 11 * s - 7, 62, 40 + 11 * s + 7, 78, (110, 72, 48))
    q = Pic(82, 84)
    q.d.polygon([(18, 46), (62, 46), (60, 70), (50, 74), (30, 74), (20, 70)], fill=dark)
    p.paste(q.outline(), 0, 0)
    q = Pic(82, 84)                                         # shoulders and arms: one waves, one holds the stick
    q.d.polygon([(28, 60), (13, 52), (4, 37), (6, 22), (17, 22), (18, 34), (30, 42)], fill=coat)
    q.d.ellipse([4, 9, 19, 24], fill=FACE)
    q.d.polygon([(54, 60), (69, 54), (71, 40), (62, 32), (52, 42)], fill=coat)
    q.d.ellipse([13, 38, 67, 67], fill=coat)
    p.paste(q.outline(), 0, 0)
    # the hat, pushed back
    p.disc(40, 49, 19, STRAW).disc(40, 49, 15, None, shade(STRAW, 0.78))
    # beard and hair, and his face in them
    q = Pic(82, 84)
    q.d.ellipse([24, 22, 56, 54], fill=hair)
    q.d.polygon([(25, 38), (24, 24), (27, 15), (31, 11), (34, 6), (40, 2), (46, 6), (49, 11), (53, 15), (56, 24), (55, 38)], fill=hair)
    p.paste(q.outline(), 0, 0)
    for a, b in (((30, 24), (32, 15)), ((50, 24), (48, 15)), ((37, 12), (38, 6)), ((43, 12), (42, 6))):
        p.line([a, b], shade(hair, 1.25), 2)
    p.oval(28, 21, 52, 46, FACE, None)
    p.d.pieslice([30, 11, 50, 29], 0, 180, fill=hair)       # moustache
    p.oval(35, 14, 45, 20, (176, 66, 62))
    p.oval(37, 24, 43, 31, shade(FACE, 0.88))
    for s in (-1, 1):
        p.disc(40 + 6 * s, 35, 4, (255, 255, 255)).disc(40 + 6 * s + 1, 36, 2, BLACK, None)
        p.line([(40 + 2 * s, 41), (40 + 9 * s, 42)], shade(hair, 0.8), 2)
    # the stick, and the bundle at its end
    p.line([(58, 16), (66, 60)], BLACK, 6).line([(58, 17), (66, 60)], (196, 146, 88), 4)
    p.disc(61, 31, 6, FACE)
    bundle(p, 67, 68, 12)
    return p


def captain(f=0):
    """All aboard for Tarshish. He has a list, too."""
    p = Pic(96, 104)
    w = [(-20, -14), (-22, -20), (-20, -14), (-16, -10)][f % 4]
    figure(p, 50, 98, (44, 66, 122), 1.0, left=w, right=(12, 12), hat="cap", beard=(120, 72, 40), belt=(250, 214, 70), mouth=1 if f % 4 == 1 else 0, look=1)
    p.poly([(60, 58), (76, 56), (78, 78), (62, 80)], (252, 246, 226))
    for i in range(4):
        p.line([(64, 62 + 4 * i), (74, 61 + 4 * i)], (120, 110, 100))
    return p


def lurk(f=0, night=False):
    """Something large waits beside the ship. It has brought a napkin. By [night] one sees little but its eyes."""
    p = Pic(130, 76)
    c = (46, 62, 112) if night else (62, 84, 134)
    y = [0, 1, 2, 1][f % 4]
    p.d.ellipse([6, 38, 124, 74], fill=(28, 48, 98) if night else (44, 118, 184))
    p.d.pieslice([14, 16 + y, 116, 96 + y], 180, 360, fill=c, outline=BLACK)
    p.d.arc([22, 21 + y, 108, 90 + y], 200, 300, fill=shade(c, 1.4), width=3)
    look = [-3, -3, 3, 3][f % 4]
    for s in (-1, 1):
        p.disc(65 + 22 * s, 30 + y, 12, (255, 255, 255)).disc(65 + 22 * s + look, 32 + y, 6, BLACK, None).disc(63 + 22 * s + look, 29 + y, 2, (255, 255, 255), None)
    p.d.rectangle([0, 58, 130, 76], fill=CLEAR)
    p.poly([(53, 47 + y), (77, 47 + y), (70, 60), (60, 60)], (196, 200, 226) if night else (252, 250, 244))
    p.line([(58, 51 + y), (72, 51 + y)], (150, 60, 90) if night else (226, 62, 52), 2)
    p.d.arc([4, 48, 126, 70], 0, 180, fill=(116, 136, 190) if night else (214, 238, 250), width=2)
    return p


def beaver(f=0):
    """He has never seen so much wood."""
    sea, p = Pic(100, 78), Pic(100, 78)
    c = (150, 98, 58)
    sea.d.ellipse([6, 44, 96, 74], fill=(44, 118, 184))
    p.poly([(66, 50), (90, 44), (92, 56), (68, 60)], shade(c, 0.6))
    for x in (74, 81):
        p.line([(x, 49), (x + 2, 57)], shade(c, 0.42))
    p.oval(16, 32, 72, 72, c)
    p.d.rectangle([0, 60, 100, 78], fill=CLEAR)
    for x in range(8, 92, 12):                              # as far as the water stands
        p.d.arc([x, 55, x + 13, 65], 20, 160, fill=(214, 238, 250), width=2)
    sea.im.alpha_composite(p.im)
    p = sea
    p.disc(20, 20, 5, c).disc(38, 17, 5, c)
    p.oval(10, 16, 46, 48, c)
    for x in (21, 35):                                      # hearts for eyes
        r = 5 + (f % 2)
        p.poly([(x, 33 + (f % 2)), (x - r, 26), (x - r + 2, 23), (x, 25), (x + r - 2, 23), (x + r, 26)], (230, 60, 70))
    p.oval(20, 34, 36, 44, shade(c, 1.45)).oval(25, 32, 31, 37, (50, 40, 44))
    p.box(25, 42, 28, 48, (255, 255, 250)).box(28, 42, 31, 48, (255, 255, 250))
    if f % 4 == 1:
        p.poly([(58, 12), (52, 5), (54, 2), (58, 5), (62, 2), (64, 5)], (240, 110, 120))
    return p


def seller(f=0):
    p = Pic(60, 60)
    figure(p, 30, 84, (250, 214, 90), 1.0, left=None, right=None, hat="turban", hat_c=(196, 62, 60), beard=(60, 44, 40), look=[-2, 0, 0, 2][f % 4], mouth=2 if f % 4 else 0, shadow=False)
    p.d.rectangle([0, 50, 60, 60], fill=CLEAR)
    return p


def bricks_on(p, x0, y0, x1, y1, c, rng, n=7):
    """A few stones show in a plastered wall."""
    for _ in range(n):
        x, y = int(rng.integers(x0 + 3, max(x0 + 4, x1 - 14))), int(rng.integers(y0 + 3, max(y0 + 4, y1 - 8)))
        p.d.rectangle([x, y, x + 11, y + 5], outline=shade(c, 0.84))


def house(w=140, h=124, wall=(236, 214, 170), top=(248, 234, 204), roof=54, door=(52, 110, 150), windows=2, dome=None, seed=1, laundry=False):
    """A house of Jaffa: its flat roof seen from above, and its front."""
    p = Pic(w + 10, h + 8)
    rng = np.random.default_rng(seed)
    p.d.polygon([(6, h - 2), (w + 9, h - 2), (w + 9, 14), (w, 6), (6, h)], fill=(0, 0, 0, 52))
    p.box(0, 0, w, roof, top)
    p.box(6, 6, w - 6, roof - 5, shade(top, 0.86))
    p.d.rectangle([7, 7, w - 7, 13], fill=shade(top, 0.76))
    p.box(0, roof, w, h, wall)
    p.d.rectangle([1, roof + 1, w - 1, roof + 6], fill=shade(wall, 0.84))
    p.d.rectangle([w - 9, roof + 1, w - 1, h - 1], fill=shade(wall, 0.9))
    bricks_on(p, 4, roof + 8, w - 10, h - 6, wall, rng, w // 16)
    slots = windows + (1 if door else 0)
    d = slots // 2
    for i in range(slots):
        x = int(w * (i + 0.5) / slots)
        if door and i == d:
            p.d.pieslice([x - 13, h - 52, x + 13, h - 24], 180, 360, fill=shade(door, 0.7), outline=BLACK)
            p.box(x - 13, h - 38, x + 13, h, door).line([(x - 12, h - 38), (x + 12, h - 38)], shade(door, 0.8))
            p.line([(x, h - 37), (x, h - 1)], shade(door, 0.7)).disc(x + 6, h - 18, 1, (250, 214, 70), None)
        else:
            y = roof + (h - roof) // 2 - 4
            p.d.pieslice([x - 8, y - 14, x + 8, y + 2], 180, 360, fill=(60, 74, 104), outline=BLACK)
            p.box(x - 8, y - 6, x + 8, y + 10, (60, 74, 104)).line([(x - 7, y - 6), (x + 7, y - 6)], (60, 74, 104))
            p.line([(x, y - 13), (x, y + 9)], shade(wall, 0.9), 2)
            p.box(x - 11, y + 10, x + 11, y + 14, (206, 116, 80))
            for k in (-7, -2, 3, 8):
                p.disc(x + k, y + 9, 3, [(240, 90, 120), (250, 206, 60)][(k + i) % 2], None)
    if dome:
        cx, cy, r = w // 2, roof // 2, roof // 2 - 5
        p.disc(cx + 3, cy + 4, r, (0, 0, 0, 46), None)
        p.disc(cx, cy, r, dome)
        p.d.arc([cx - r + 4, cy - r + 4, cx + r - 6, cy + r - 6], 190, 270, fill=shade(dome, 1.5), width=3)
        p.disc(cx, cy, 3, (250, 214, 70))
    if laundry:
        y = 16
        p.line([(10, y), (w - 10, y)], (90, 80, 80))
        for i, c in enumerate(((250, 250, 246), (226, 90, 80), (90, 150, 210), (250, 214, 90), (250, 250, 246))):
            x = 14 + i * (w - 34) // 5
            if i % 2:
                p.poly([(x, y), (x + 16, y), (x + 20, y + 7), (x + 14, y + 9), (x + 14, y + 22), (x + 2, y + 22), (x + 2, y + 9), (x - 4, y + 7)], c)
            else:
                p.box(x, y, x + 16, y + 19, c)
    return p


def clock_tower():
    """Jaffa's; it goes wrong, as everybody there knows."""
    p = Pic(74, 146)
    c, d = (232, 206, 156), (196, 164, 112)
    p.d.polygon([(12, 140), (72, 140), (72, 40), (62, 30)], fill=(0, 0, 0, 52))
    p.box(10, 74, 58, 138, c).box(13, 38, 55, 74, c)
    p.d.rectangle([48, 75, 57, 137], fill=shade(c, 0.88))
    p.box(7, 70, 61, 77, d).box(9, 34, 59, 41, d)
    p.d.pieslice([24, 96, 44, 120], 180, 360, fill=(92, 62, 44), outline=BLACK)
    p.box(24, 108, 44, 138, (92, 62, 44)).line([(25, 108), (43, 108)], (92, 62, 44))
    p.d.pieslice([15, 12, 53, 58], 180, 360, fill=(82, 146, 126), outline=BLACK)
    p.d.arc([20, 16, 46, 54], 195, 270, fill=(160, 214, 190), width=3)
    p.line([(34, 12), (34, 2)], BLACK, 3)
    p.disc(34, 3, 3, (250, 214, 70))
    p.disc(34, 56, 14, (250, 248, 240)).disc(34, 56, 14, None).disc(34, 56, 13, None, (150, 110, 60))
    for i in range(12):
        a = i * math.pi / 6
        p.dot(int(34 + 11 * math.cos(a)), int(56 + 11 * math.sin(a)), BLACK)
    p.line([(34, 56), (34, 47)], BLACK, 2).line([(34, 56), (41, 60)], BLACK, 2)
    return p


def orange_tree(r=36, seed=1):
    p = shrub(seed, r, (74, 150, 78), None)
    rng = np.random.default_rng(seed + 5)
    for i in range(9):
        a, d = i * 2.4 + rng.uniform(-0.3, 0.3), r * 0.72 * math.sqrt((i + 0.6) / 9)
        x, y = r + 9 + d * math.cos(a), r + 9 + d * math.sin(a)
        p.disc(x, y, 6, (250, 150, 40)).disc(x - 2, y - 2, 1, (255, 220, 150), None)
    return p


def oranges(text="JAFFA"):
    """A crate of them."""
    p = Pic(104, 66)
    p.box(8, 20, 102, 64, (0, 0, 0, 50), None)
    for i in range(6):
        p.disc(13 + 15 * i, 15 + (i % 2) * 2, 9, (250, 150, 40)).disc(10 + 15 * i, 12 + (i % 2) * 2, 2, (255, 220, 150), None)
    p.box(0, 20, 96, 58, (214, 170, 108))
    p.line([(1, 21), (95, 21)], (240, 206, 150)).line([(1, 57), (95, 57)], (160, 114, 66))
    write(p, 48, 31, text, 16, (190, 70, 40), 3, True)
    return p


def booth():
    """He paid the fare thereof, and went down into it."""
    p = Pic(150, 150)
    p.d.ellipse([10, 128, 146, 148], fill=(0, 0, 0, 52))
    w = (150, 98, 60)
    p.box(12, 50, 134, 138, shade(w, 0.55))
    p.box(12, 96, 134, 138, w)
    for x in range(26, 134, 14):
        p.line([(x, 97), (x, 137)], shade(w, 0.76))
    p.box(6, 88, 140, 98, shade(w, 1.3))
    for x in (12, 128):
        p.box(x, 40, x + 6, 92, w)
    n = 8
    for i in range(n):                                      # the awning
        a, b = 4 + 138 * i / n, 4 + 138 * (i + 1) / n
        c = (222, 62, 54) if i % 2 == 0 else (250, 248, 240)
        p.poly([(a + (73 - a) * 0.12, 30), (b + (73 - b) * 0.12, 30), (b, 56), (a, 56)], c)
        p.d.pieslice([a, 49, b, 64], 0, 180, fill=c, outline=BLACK)
    p.box(8, 2, 138, 30, (250, 240, 206))
    write(p, 73, 8, "TICKETS", 16, (60, 44, 60), 3, True)
    p.box(20, 104, 62, 132, (250, 246, 226))
    write(p, 25, 110, "ONE", 0.1, (0, 0, 0), 1)
    for i in range(4):
        p.line([(25, 110 + 5 * i), (50 + (i * 5) % 8, 110 + 5 * i)], (120, 110, 100))
    return p


def arrow_sign(text, right=True, c=(214, 170, 108), size=16):
    w = int(width_of(text, size, 3)) + 40
    p = Pic(w + 4, 34)
    pts = [(2, 3), (w - 18, 1), (w, 15), (w - 18, 30), (2, 29)]
    if not right:
        pts = [(w - x, y) for x, y in pts]
    p.poly(pts, c)
    write(p, (9 if right else 27), 7, text, size, (70, 44, 30), 3)
    return p


def signpost(boards):
    """Boards on one pole: (text, right, height)."""
    p = Pic(200, 170)
    p.oval(88, 156, 118, 168, (0, 0, 0, 60), None)
    p.box(96, 6, 104, 162, (138, 92, 54))
    p.disc(100, 6, 6, (176, 122, 66))
    for text, right, y, c in boards:
        s = arrow_sign(text, right, c)
        p.im.alpha_composite(s.im, (max(0, 100 - 30) if right else min(200 - s.im.size[0], 130 - s.im.size[0]) if s.im.size[0] < 130 else 0, y))
    return Pic_of(p.im)


def amphora(c=(206, 122, 76), h=44):
    p = Pic(36, h + 8)
    p.oval(4, h - 6, 34, h + 6, (0, 0, 0, 56), None)
    p.d.arc([5, 5, 31, 25], 150, 30, fill=BLACK, width=4)
    p.poly([(12, 2), (24, 2), (23, 10), (30, 18), (28, h - 12), (21, h), (15, h), (8, h - 12), (6, 18), (13, 10)], c)
    p.line([(7, 20), (29, 20)], shade(c, 1.35), 3).line([(8, 26), (28, 26)], shade(c, 0.6), 2)
    p.line([(10, 18), (12, h - 12)], shade(c, 1.3), 2)
    return p


def bollard():
    p = Pic(30, 34)
    p.oval(3, 18, 28, 32, (0, 0, 0, 60), None)
    p.box(7, 10, 19, 26, (96, 100, 112)).oval(3, 4, 23, 17, (128, 134, 148)).d.arc([6, 6, 18, 14], 190, 280, fill=(190, 196, 208), width=2)
    return p


def logs():
    """More of them on their way."""
    p = Pic(150, 92)
    p.d.ellipse([4, 40, 146, 90], fill=(44, 118, 184))
    c = (214, 156, 106)
    for x, y, w in ((14, 52, 118), (24, 36, 110), (20, 20, 100)):
        p.d.rounded_rectangle([x, y, x + w, y + 18], 8, fill=c, outline=BLACK)
        p.line([(x + 8, y + 5), (x + w - 14, y + 5)], shade(c, 1.4), 2)
        p.line([(x + 20, y + 12), (x + w - 30, y + 12)], shade(c, 0.78))
        p.oval(x + w - 10, y, x + w + 4, y + 18, (240, 200, 150)).oval(x + w - 7, y + 5, x + w + 1, y + 13, None, (190, 140, 96))
    for x in (46, 98):
        p.line([(x, 20), (x + 4, 70)], BLACK, 6).line([(x, 20), (x + 4, 70)], (238, 214, 160), 4)
    return p


# -------------------------------------------------- bread upon the waters

def stump():
    """What is left of a mast; the ship's bell still hangs there."""
    p = Pic(66, 66)
    p.d.ellipse([12, 14, 62, 62], fill=(0, 0, 0, 60))
    p.disc(32, 32, 24, (120, 80, 48)).disc(32, 32, 20, (190, 138, 88))
    for r in (15, 10, 5):
        p.disc(32, 32, r, None, (150, 102, 62))
    p.line([(32, 32), (48, 22)], (120, 80, 48), 2)
    return p


def pedestal(c=(186, 178, 168)):
    """A round block of stone under what stands on the open floor and can't be walked over (its middle: that of the thing on it)."""
    p = Pic(88, 92)
    x, y, r = 44, 42, 33
    p.d.ellipse([x - r + 9, y - r + 20, x + r + 13, y + r + 20], fill=(0, 0, 0, 60))
    for d in range(12):                                      # its side, and a heavy line around it all, as around the ways
        p.d.ellipse([x - r - 3, y - r - 3 + d, x + r + 3, y + r + 3 + d], fill=BLACK)
    for d in range(12):
        p.d.ellipse([x - r, y - r + d, x + r, y + r + d], fill=shade(c, 0.56))
    for i in range(1, 8):
        a = math.radians(180 - 22.5 * i)
        q = (x + r * math.cos(a), y + r * math.sin(a))
        p.line([(q[0], q[1] + 1), (q[0], q[1] + 11)], shade(c, 0.4), 2)
    p.d.ellipse([x - r, y - r, x + r, y + r], fill=c, outline=BLACK)
    p.d.ellipse([x - r + 2, y - r + 2, x + r - 2, y + r - 2], outline=shade(c, 1.4), width=2)
    for i in range(16):
        a = math.radians(22.5 * i + 11)
        p.line([(x + (r - 9) * math.cos(a), y + (r - 9) * math.sin(a)), (x + (r - 1) * math.cos(a), y + (r - 1) * math.sin(a))], shade(c, 0.66), 2)
    p.disc(x, y, r - 9, shade(c, 0.86), shade(c, 0.6))
    return p


def loaf(k=0, s=1.0):
    p = Pic(46, 46)
    c = (222, 164, 84)
    q = Pic(46, 46)
    q.d.ellipse([23 - 17 * s, 23 - 10 * s, 23 + 17 * s, 23 + 10 * s], fill=c, outline=BLACK)
    if s > 0.6:
        q.d.arc([23 - 14 * s, 23 - 8 * s, 23 + 10 * s, 23 + 7 * s], 190, 290, fill=(248, 206, 130), width=3)
        for x in (-8, 0, 8):
            q.line([(23 + x * s - 2, 23 + 5 * s), (23 + x * s + 3, 23 - 5 * s)], (160, 104, 48), 2)
    p.im.alpha_composite(q.im.rotate(-40 * k, Image.NEAREST))
    return Pic_of(p.im)


def baker(f=0):
    """Cast thy bread upon the waters: for thou shalt find it after many days."""
    p = Pic(110, 120)
    left, hand = [((-14, 20), None), ((-24, -8), 1), ((-30, -20), 1), ((-30, 0), None)][f]
    figure(p, 62, 112, (250, 248, 242), 1.0, left=left, right=(14, 16), hat="toque", beard=(96, 60, 40), belt=(120, 170, 210), mouth=1 if f == 2 else 0, look=-1)
    if hand:
        p.im.alpha_composite(loaf(0 if f == 1 else 2).im, (int(62 - 10 + left[0] - 25), int(112 - 43 + left[1] - 33)))
    return Pic_of(p.im)


def bread_boat():
    """A baker's oven at sea."""
    p = Pic(236, 170)
    w = (162, 104, 62)
    p.d.ellipse([4, 108, 232, 168], fill=(44, 118, 184))
    p.poly([(40, 112), (204, 110), (192, 88), (54, 90)], (214, 166, 108))
    for x in range(66, 200, 14):
        p.line([(x, 90), (x - 6 + (x - 60) // 10, 110)], (176, 130, 80))
    # the oven, its fire, its chimney
    for i, (x, y, r) in enumerate(((176, 14, 9), (188, 4, 6))):
        p.disc(x, y, r, (236, 240, 246, 210), None)
    p.box(166, 24, 180, 56, (150, 84, 66))
    p.d.pieslice([134, 38, 196, 128], 180, 360, fill=(212, 120, 88), outline=BLACK)
    p.box(134, 82, 196, 102, (212, 120, 88)).line([(135, 82), (195, 82)], (212, 120, 88))
    for y, xs in ((58, (150, 176)), (70, (142, 164, 186)), (84, (150, 172))):
        for x in xs:
            p.line([(x - 9, y), (x + 9, y)], (160, 84, 62))
    p.d.pieslice([146, 66, 182, 114], 180, 360, fill=(60, 36, 40), outline=BLACK)
    p.box(146, 90, 182, 101, (60, 36, 40)).line([(147, 90), (181, 90)], (60, 36, 40))
    p.poly([(150, 100), (154, 84), (160, 92), (165, 76), (170, 92), (176, 84), (179, 100)], (250, 150, 40), None).poly([(157, 100), (165, 86), (172, 100)], (255, 226, 90), None)
    # a basket of loaves
    for x, y, k in ((58, 80, 0), (74, 78, 1), (66, 70, 0)):
        p.im.alpha_composite(loaf(k).im, (x - 23, y - 23))
    p = Pic_of(p.im)
    p.poly([(42, 82), (92, 82), (86, 102), (48, 102)], (206, 160, 92))
    for x in range(50, 90, 8):
        p.line([(x, 83), (x - 1, 101)], (160, 114, 60))
    # the hull
    p.poly([(6, 92), (24, 104), (44, 112), (200, 110), (216, 100), (232, 84), (220, 128), (196, 152), (46, 152), (22, 132)], w)
    p.poly([(6, 92), (24, 104), (44, 112), (200, 110), (216, 100), (232, 84), (230, 92), (214, 108), (200, 118), (44, 120), (22, 111)], shade(w, 1.3))
    p.line([(28, 138), (208, 138)], shade(w, 0.72), 2)
    write(p, 118, 122, "BREAD", 17, (255, 232, 150), 3, True)
    p.d.arc([14, 134, 226, 166], 10, 170, fill=(214, 238, 250), width=3)
    return p


def mallard(f=0, fat=1.0):
    """He lives where the bread comes out again, and one can see it. To the right."""
    p = Pic(84, 72)
    p.d.ellipse([4, 42, 76, 68], fill=(44, 118, 184))
    ripples(p, 38, 58, 33)
    p.poly([(12, 40), (2, 28), (6, 46)], (120, 92, 74))
    p.oval(8, 24, 66, 62, (196, 178, 156))
    p.oval(16, 27, 48, 50, (150, 118, 92))
    p.d.arc([20, 30, 46, 48], 20, 170, fill=(110, 84, 66), width=2)
    p.d.rectangle([0, 58, 84, 72], fill=CLEAR)
    p.d.arc([6, 48, 70, 66], 0, 180, fill=(214, 238, 250), width=2)
    p.oval(46, 24, 64, 40, (250, 250, 246), None)
    y = [0, 0, -2][f % 3]
    p.disc(57, 20 + y, 13, (40, 132, 92))
    p.d.arc([47, 10 + y, 62, 28 + y], 190, 270, fill=(120, 200, 160), width=2)
    if f % 3 == 2:                                          # wide open
        p.poly([(67, 12 + y), (82, 6 + y), (80, 13 + y), (69, 19 + y)], (250, 180, 50)).poly([(68, 21 + y), (80, 27 + y), (74, 31 + y), (66, 27 + y)], (250, 180, 50))
    else:
        p.poly([(68, 16 + y), (82, 19 + y), (81, 24 + y), (67, 25 + y)], (250, 180, 50)).line([(69, 21 + y), (81, 21 + y)], (180, 110, 30))
    if f % 3 == 1:
        p.line([(56, 17), (62, 17)], BLACK, 2)
    else:
        p.disc(60, 16 + y, 3, (255, 255, 255)).disc(61, 16 + y, 1, BLACK, None)
    return p


def nest():
    p = Pic(62, 42)
    p.oval(5, 14, 58, 40, (0, 0, 0, 56), None)
    p.oval(3, 8, 55, 36, (176, 132, 78)).oval(11, 12, 47, 29, (104, 74, 48))
    for x, y in ((22, 20), (33, 18), (30, 24)):
        p.oval(x - 6, y - 5, x + 6, y + 5, (226, 238, 236))
    rng = np.random.default_rng(3)
    for _ in range(26):
        a = rng.uniform(0, math.tau)
        x, y = 29 + 24 * math.cos(a), 22 + 12 * math.sin(a)
        p.line([(x - 6, y + rng.uniform(-3, 3)), (x + 6, y + rng.uniform(-3, 3))], [(214, 172, 108), (138, 98, 58)][int(rng.integers(0, 2))], 2)
    return p


# ---------------------------------------------------------- the ark on its mountain

def ark_home():
    """On the top of Ararat, open where Jonathan stands: its sides are 206 pixels apart, his place is the third cell of the third row."""
    p = Pic(210, 242)
    w = (168, 112, 66)
    # the deck, and what is on it
    p.poly([(2, 94), (206, 94), (208, 150), (1, 150)], (206, 160, 104))
    for x in range(14, 206, 15):
        p.line([(x, 95), (x, 149)], (170, 126, 78))
    # the house: its front, and the roof
    p.box(66, 50, 196, 96, (226, 182, 122))
    for x in range(78, 196, 12):
        p.line([(x, 51), (x, 95)], (186, 140, 88))
    for x in (88, 176):
        p.disc(x, 72, 13, (142, 96, 56)).disc(x, 72, 10, (40, 30, 44))
    p.poly([(56, 54), (206, 54), (194, 26), (70, 26)], (214, 104, 70)).poly([(70, 26), (194, 26), (184, 6), (82, 6)], (176, 78, 56))
    for i, y in enumerate((35, 44)):
        p.line([(66 - 4 * i, y), (198 + 4 * i, y)], (166, 74, 52))
        for x in range(72 + i % 2 * 9, 196, 18):
            p.line([(x, y), (x, y + 9)], (166, 74, 52))
    p.line([(76, 16), (190, 16)], (140, 58, 44))
    p.poly([(66, 23), (198, 23), (199, 30), (65, 30)], (236, 142, 96))
    # a hatch, light inside, and who looks out of it
    p.box(106, 54, 158, 96, (120, 72, 46)).box(110, 58, 154, 96, (255, 244, 186))
    p.paste(lion(), 119, 52)                                 # (beside the line that goes up from his plate)
    p.box(106, 85, 158, 94, (236, 142, 96)).line([(107, 86), (157, 86)], (250, 190, 140), 2)
    # ... and the light that falls out of it on the deck, where Jonathan has his place (a plate as dark as his hair)
    p.d.polygon([(107, 95), (157, 95), (164, 148), (84, 148)], fill=(255, 246, 204))
    # the elephants keep the door
    p.paste(elephant((166, 174, 190), (240, 110, 150)), 16, 92)
    # her side
    side = [(1, 148), (208, 148), (205, 178), (194, 206), (170, 230), (138, 240), (72, 240), (40, 230), (16, 206), (5, 178)]
    p.poly(side, w)
    for k, y in enumerate((166, 184, 202, 220)):
        a = [5, 8, 18, 34][k]
        p.line([(a, y), (209 - a, y)], shade(w, 0.72), 2)
    p.poly([(1, 148), (208, 148), (207, 158), (2, 158)], shade(w, 1.35))
    for x in (34, 176):
        p.disc(x, 180, 13, shade(w, 0.75)).disc(x, 180, 10, (40, 30, 44))
    p.box(64, 170, 146, 194, (250, 236, 196))
    write(p, 105, 174, "NOAH", 16, (120, 62, 44), 3, True)
    p.poly([(16, 206), (40, 230), (72, 240), (138, 240), (170, 230), (194, 206), (180, 226), (150, 241), (60, 241), (30, 226)], shade(w, 0.7), None)
    return p


def ark_gates(shut=False):
    """The gates of the ark's hold (its middle: the doorway's, or a cell further out where they stand open)."""
    c, iron = (232, 134, 52), (74, 78, 92)
    if shut:
        p = Pic(56, 124)
        p.box(3, 6, 51, 117, shade(c, 0.6))
        for y0, y1 in ((9, 60), (63, 114)):
            p.box(6, y0, 48, y1, c)
            for x in (16, 27, 38):
                p.line([(x, y0 + 1), (x, y1 - 1)], shade(c, 0.76))
            p.line([(8, y0 + 2), (46, y0 + 2)], shade(c, 1.4))
        for y in (18, 98):
            p.box(4, y, 50, y + 8, iron)
            for x in (10, 27, 44):
                p.disc(x, y + 4, 2, (170, 176, 190), None)
        # the bolt, and a lock on it
        p.box(1, 54, 53, 70, iron).line([(3, 57), (51, 57)], (150, 156, 172), 2)
        p.d.arc([19, 44, 35, 66], 180, 360, fill=BLACK, width=5)
        p.box(17, 56, 37, 76, (250, 206, 60)).disc(27, 64, 3, BLACK).line([(27, 65), (27, 70)], BLACK, 3)
        return p
    p = Pic(84, 172)
    for y0 in (6, 118):                                     # wide open, one leaf on either side of the gangway
        p.d.polygon([(28, y0 + 48), (62, y0 + 48), (62, y0 + 8), (56, y0 + 4)], fill=(0, 0, 0, 60))
        p.box(24, y0, 54, y0 + 46, c)
        for x in (32, 39, 46):
            p.line([(x, y0 + 1), (x, y0 + 45)], shade(c, 0.74))
        p.line([(25, y0 + 1), (53, y0 + 1)], shade(c, 1.5), 2)
        for y in (y0 + 7, y0 + 32):
            p.box(20, y, 52, y + 6, iron)
            p.disc(26, y + 3, 1, (180, 186, 200), None).disc(44, y + 3, 1, (180, 186, 200), None)
        p.disc(47, y0 + 23, 5, None, BLACK).disc(47, y0 + 23, 4, None, (200, 206, 218))
    return p


def dove_sits(f=0):
    p = Pic(48, 44)
    c = (252, 252, 250)
    p.poly([(6, 30), (14, 18), (28, 15), (38, 18), (38, 30), (28, 36), (12, 35), (2, 38)], c)
    p.poly([(10, 26), (26, 20), (32, 28), (20, 33)], (226, 232, 240))
    y = [0, 0, 1, 0][f % 4]
    p.disc(34, 13 + y, 7, c)
    p.poly([(40, 12 + y), (46, 15 + y), (40, 17 + y)], (250, 170, 70))
    p.box(35, 11 + y, 36, 12 + y, BLACK, None)
    p.line([(43, 16 + y), (47, 24 + y)], (96, 74, 40), 2)
    for x, yy in ((42, 20), (47, 20), (44, 25)):
        p.oval(x - 3, yy - 2 + y, x + 1, yy + 2 + y, (96, 176, 72))
    return p


def raven(f=0):
    """He went forth to and fro, until the waters were dried up."""
    a = np.array(gull(f).im)
    body = (a[..., 3] == 255) & (a[..., :3].min(2) > 150)
    grey = (a[..., 3] == 255) & (np.abs(a[..., :3].astype(int) - (176, 188, 204)).sum(2) < 30)
    a[body, :3] = (62, 64, 82)
    a[grey, :3] = (44, 46, 62)
    return Pic_of(Image.fromarray(a))


def snowman():
    """The first after the flood, and he has a crown."""
    p = Pic(76, 104)
    p.oval(10, 84, 72, 102, (0, 0, 0, 50), None)
    for y, r in ((74, 25), (42, 17)):
        p.disc(36, y, r, (250, 252, 255))
        p.d.arc([36 - r + 3, y - r + 3, 36 + r - 3, y + r - 3], 20, 110, fill=(204, 220, 242), width=5)
    for s, x in ((-1, 14), (1, 58)):                        # arms
        p.line([(36 + 20 * s, 60), (36 + 34 * s, 44)], (104, 70, 44), 4).line([(36 + 30 * s, 49), (36 + 36 * s, 50)], (104, 70, 44), 3)
    for x in (30, 43):
        p.disc(x, 38, 2, BLACK, None)
    p.poly([(36, 42), (36, 47), (20, 47)], (250, 150, 50))
    for y in (62, 72, 82):
        p.disc(37, y, 2, BLACK, None)
    p.d.rounded_rectangle([20, 53, 54, 60], 3, fill=(206, 50, 60), outline=BLACK)
    p.poly([(46, 58), (56, 58), (58, 76), (48, 76)], (206, 50, 60))
    p.poly([(22, 28), (18, 10), (28, 18), (36, 6), (44, 18), (54, 10), (50, 28)], (250, 214, 60))
    return p


# ------------------------------------------------------------ Ezion-Geber

def merchantman(k=0.82):
    """Hiram's ship in the dock, from above, her bow to the left: nine cells long, and less than three wide."""
    n = int(544 * k)
    p = Pic(n, 132)
    w = (160, 104, 60)
    side = [(4, 62), (30, 38), (70, 18), (130, 7), (230, 3), (400, 3), (490, 10), (530, 26), (538, 62)]
    line = [(x * k, y) for x, y in _bend(side)]
    pts = line + [(x, 124 - y) for x, y in line[::-1]]
    m0 = 272 * k
    p.d.polygon([(x + 7, y + 8) for x, y in pts], fill=(28, 88, 150, 120))
    p.poly(pts, w)
    q = lambda d: [(m0 + (x - m0) * (1 - d / m0), 62 + (y - 62) * (1 - d / 62)) for x, y in pts]
    p.poly(q(5), shade(w, 1.3)).poly(q(10), (222, 180, 124))
    inner = Image.new("L", p.im.size, 0)
    ImageDraw.Draw(inner).polygon(q(11), fill=255)
    a = np.array(p.im)
    m = np.asarray(inner) > 0
    a[m & (np.arange(n)[None, :] % 18 == 0)] = (184, 140, 90, 255)
    p.im = Image.fromarray(a)
    p.d = ImageDraw.Draw(p.im)
    # the hatch and what is in it
    x0 = 238
    p.box(x0, 34, x0 + 88, 92, (120, 78, 48)).box(x0 + 6, 40, x0 + 82, 86, (64, 42, 40))
    for x, y in ((18, 52), (40, 48), (62, 54), (26, 72), (50, 70), (70, 74)):
        x += x0
        p.poly([(x - 10, y + 6), (x - 6, y - 6), (x + 6, y - 6), (x + 10, y + 6)], GOLD).line([(x - 6, y - 5), (x + 5, y - 5)], (255, 240, 170))
    for x, y in ((76, 36), (92, 78), (344, 32)):
        p.im.alpha_composite(crate(32, 28).im, (x, y))
    p.im.alpha_composite(barrel(14).im, (348, 76))
    p.im.alpha_composite(coil(13).im, (42, 50))
    p = Pic_of(p.im)
    # the yard with its sail rolled up, and the mast's top
    p.d.rounded_rectangle([172, 6, 190, 124], 8, fill=(0, 0, 0, 50))
    p.d.rounded_rectangle([164, 2, 170, 122], 3, fill=(150, 104, 62), outline=BLACK)
    p.d.rounded_rectangle([168, 8, 186, 116], 8, fill=(250, 244, 230), outline=BLACK)
    for y in range(18, 112, 24):
        p.poly([(169, y), (169, y + 10), (185, y + 7), (185, y - 3)], (60, 130, 190), None)
    p.im.alpha_composite(tinted(crowsnest().im, 0.86), (144, 32))
    p = Pic_of(p.im)
    p.box(n - 46, 40, n - 28, 84, (170, 118, 70)).box(n - 42, 58, n - 8, 66, (150, 104, 62))         # the tiller
    return p


def chest_stack(text="OPHIR"):
    """Three cells wide, two deep: from the land of gold."""
    p = Pic(156, 116)
    p.d.ellipse([6, 86, 154, 114], fill=(0, 0, 0, 56))
    c = (206, 156, 96)
    for x, y, w, h in ((78, 2, 58, 50), (6, 8, 70, 46)):
        p.box(x, y, x + w, y + h, shade(c, 1.12))
        p.box(x + 5, y + 5, x + w - 5, y + h - 5, None, shade(c, 0.72))
        p.line([(x + 5, y + 5), (x + w - 5, y + h - 5)], shade(c, 0.72), 3)
    p.disc(41, 31, 11, (40, 30, 44))                         # a knot-hole (somebody looks out of it)
    p.box(3, 46, 147, 104, c)
    for y in (60, 75, 90):
        p.line([(4, y), (146, y)], shade(c, 0.74))
    for x in (3, 137):
        p.box(x, 46, x + 10, 104, shade(c, 0.82))
    p.box(26, 60, 124, 90, (250, 236, 196))
    write(p, 75, 67, text, 16, (150, 70, 40), 3, True)
    return p


def gold_pile():
    """Four hundred and twenty talents, less one."""
    p = Pic(108, 108)
    p.d.ellipse([6, 78, 106, 104], fill=(0, 0, 0, 56))
    p.box(3, 62, 101, 92, (150, 98, 60))
    for x in (14, 44, 74):
        p.box(x, 84, x + 14, 96, (112, 72, 46))
    d = shade(GOLD, 0.74)

    def bar(x, y):
        p.poly([(x, y), (x + 26, y), (x + 30, y + 14), (x - 4, y + 14)], GOLD)
        p.poly([(x + 3, y - 8), (x + 23, y - 8), (x + 26, y), (x, y)], (255, 232, 130))
        p.line([(x - 2, y + 12), (x + 28, y + 12)], d, 2)
    for y, xs in ((56, (8, 38, 68)), (38, (22, 54)), (20, (38,))):
        for x in xs:
            bar(x, y)
    return p


def carpets():
    """Tied up, ready to go."""
    p = Pic(104, 66)
    p.d.ellipse([4, 46, 102, 64], fill=(0, 0, 0, 52))
    for x, y, c in ((2, 30, (186, 40, 50)), (4, 14, (52, 98, 190)), (8, -1, (80, 150, 96))):
        p.d.rounded_rectangle([x, y + 1, x + 84, y + 18], 8, fill=c, outline=BLACK)
        p.oval(x + 72, y + 1, x + 92, y + 18, shade(c, 1.4)).oval(x + 77, y + 5, x + 87, y + 14, None, shade(c, 0.6))
        for k in (12, 24, 54, 64):
            p.line([(x + k, y + 3), (x + k, y + 16)], (250, 214, 90), 2)
    return p


def ivory():
    p = Pic(104, 66)
    p.d.ellipse([4, 46, 102, 64], fill=(0, 0, 0, 52))
    for k in range(5):
        a = curve((8 + 13 * k, 52), (12 + 13 * k, 10), (46 + 10 * k, 4 + 3 * k), 12)
        p.poly(ribbon(a, [11 - 0.8 * j for j in range(13)]), (250, 246, 230))
    p.line([(6, 40), (76, 40)], BLACK, 8).line([(6, 40), (76, 40)], (206, 160, 100), 5)
    return p


def customs():
    """The customs' hut: gold, ivory, apes and peacocks to declare?"""
    p = Pic(132, 96)
    p.oval(6, 78, 130, 95, (0, 0, 0, 50), None)
    p.box(10, 26, 116, 90, (236, 222, 190))
    p.d.rectangle([11, 78, 115, 89], fill=(214, 196, 160))
    p.poly([(4, 28), (122, 28), (112, 3), (14, 3)], (60, 130, 170))
    for k in range(7):
        p.line([(19 + 15 * k, 4), (13 + 17 * k, 27)], (40, 100, 140))
    p.box(8, 31, 119, 52, (206, 58, 52))
    x = 63 - width_of("CUSTOMS", 14) / 2
    write(p, x, 34, "CUSTOMS", 14, (255, 250, 236), 2)
    p.box(18, 57, 62, 78, (60, 74, 104)).line([(40, 58), (40, 77)], (236, 222, 190), 2)
    p.box(14, 77, 66, 82, (176, 122, 76))
    p.box(80, 57, 104, 90, (150, 84, 60)).disc(99, 74, 1, (250, 214, 70), None)
    return p


def paper_boat(c=(226, 62, 52)):
    """King Solomon had at sea a navy: a small one, folded from yesterday's news."""
    p = Pic(74, 62)
    p.oval(4, 40, 70, 60, (44, 118, 184), None)
    p.poly([(37, 4), (56, 40), (18, 40)], (250, 250, 244))
    p.poly([(37, 4), (56, 40), (38, 40)], (222, 226, 232))
    p.poly([(5, 26), (22, 34), (52, 34), (69, 26), (56, 50), (18, 50)], (252, 252, 248))
    p.poly([(37, 34), (52, 34), (69, 26), (56, 50), (37, 50)], (228, 232, 238))
    for x, y, l in ((15, 38, 14), (19, 43, 15), (42, 38, 12), (42, 43, 10)):
        p.line([(x, y), (x + l, y)], (150, 156, 170))
    p.line([(37, 4), (37, -2)], BLACK).poly([(38, 0), (50, 4), (38, 8)], c)
    p.d.arc([10, 40, 64, 58], 20, 160, fill=(214, 238, 250), width=2)
    return p


def officer(f=0):
    """Anything to declare?"""
    p = Pic(92, 104)
    a = [(16, 10), (16, 10), (18, 2), (16, 14)][f % 4]
    figure(p, 40, 98, (60, 120, 90), 1.0, left=(-4, 24), right=a, hat="cap", hat_c=(60, 120, 90), beard=None, belt=(40, 40, 50), mouth=2, look=[2, 2, 0, 2][f % 4])
    p.d.arc([32, 40, 48, 50], 180, 360, fill=(84, 56, 44), width=4)       # moustache
    p.box(64, 72, 84, 78, (150, 98, 60)).box(68, 78, 72, 98, (120, 78, 48)).box(78, 78, 82, 98, (120, 78, 48))
    y = 60 + a[1] - 10
    p.box(62, y, 72, y + 10, (150, 60, 50)).box(60, y + 8, 74, y + 12, (60, 50, 50))
    p.poly([(66, 68), (82, 66), (83, 72), (66, 73)], (252, 250, 240))
    if f % 4 == 3:
        p.line([(70, 69), (78, 69)], (206, 50, 44), 2)
    return p


# ------------------------------------------------- what stirs on the quay of Ezion-Geber

def heavy(p, k=2):
    """With a thick black edge around it: plainly a thing, not a picture on the ground (its shadow has none)."""
    im = p.im if isinstance(p, Pic) else p
    q = np.zeros((im.height + 2 * k, im.width + 2 * k, 4), np.uint8)
    q[k:-k, k:-k] = np.array(im)
    m = q[..., 3] == 255
    g = m.copy()
    for _ in range(k):
        n = g.copy()
        n[1:] |= g[:-1]; n[:-1] |= g[1:]; n[:, 1:] |= g[:, :-1]; n[:, :-1] |= g[:, 1:]
        g = n
    q[g & ~m] = BLACK
    return Pic_of(Image.fromarray(q))


def crane():
    """The harbour's crane, from the front: a mast, an arm to the left, from whose end the load hangs (decor: load), and at its foot the
    wheel that somebody drives (decor: wheel, mouse). The picture's middle is the arm's end, the mast is 125 pixels right of it."""
    p = Pic(380, 420)
    w, d = (190, 134, 80), (150, 102, 60)
    x0, y0 = 190, 210                                        # the arm's end
    m, top, foot = x0 + 125, y0 - 22, y0 + 172
    p.d.ellipse([m - 62, foot - 12, m + 46, foot + 14], fill=(0, 0, 0, 60))

    def beam(a, b, t, c=w):
        p.poly(ribbon([a, b], [t, t]), c)
    # the arm, its strut, the mast on its foot
    beam((m + 8, y0), (x0 - 2, y0), 13)
    beam((m, y0 + 74), (x0 + 48, y0 + 3), 9, d)
    beam((m, foot), (m, top), 17)
    p.line([(m - 5, top + 4), (m - 5, foot - 3)], shade(w, 1.3), 2)
    p.line([(x0 + 4, y0 - 3), (m - 12, y0 - 3)], shade(w, 1.3), 2)
    for x, y in ((m, y0), (x0 + 48, y0 + 1), (m, y0 + 72)):
        p.box(x - 11, y - 10, x + 11, y + 10, (104, 108, 122)).disc(x, y, 3, (190, 194, 206))
    # the rope goes from the wheel up to the arm and along it
    r = [(m + 14, foot - 60), (m + 14, y0 - 12), (m + 6, y0 - 16), (x0 + 6, y0 - 12)]
    p.d.line(r, fill=BLACK, width=5, joint="curve")
    p.d.line(r, fill=(232, 210, 160), width=3, joint="curve")
    p.disc(m + 10, y0 - 13, 7, (104, 108, 122)).disc(m + 10, y0 - 13, 2, (190, 194, 206))
    p.disc(x0, y0, 10, (104, 108, 122)).disc(x0, y0, 3, (190, 194, 206))
    for k in (-1, 1):                                        # wedges
        p.poly([(m + 12 * k, foot + 2), (m + 27 * k, foot + 2), (m + 6 * k, foot - 22)], d)
    p.box(m - 36, foot, m + 36, foot + 11, w).line([(m - 34, foot + 3), (m + 35, foot + 3)], shade(w, 1.3), 2)
    p.d.rounded_rectangle([m - 13, top - 4, m + 13, top + 4], 3, fill=d, outline=BLACK)
    return p


def crane_load(l=124):
    """What hangs from the crane: its middle is the arm's end, so that it swings from there. Ivory, still on its owner."""
    h = 2 * (l + 78)
    p = Pic(150, h)
    x, y = 75, h // 2
    rope = (232, 210, 160)
    p.line([(x, y), (x, y + l - 62)], BLACK, 5).line([(x, y), (x, y + l - 62)], rope, 3)
    top = y + l - 58
    p.d.arc([x - 8, top - 6, x + 8, top + 10], 270, 180, fill=BLACK, width=6)
    p.d.arc([x - 7, top - 5, x + 7, top + 9], 280, 170, fill=(150, 156, 172), width=3)
    c, grey = (206, 156, 96), (166, 174, 190)
    for k in (-1, 1):                                       # the slings
        a = [(x, top + 8), (x + 45 * k, y + l + 10)]
        p.line(a, BLACK, 5).line(a, rope, 3)
    y1 = y + l + 14
    p.oval(x - 38, y1 - 24, x + 38, y1 + 30, grey)
    e = elephant(grey, (240, 110, 150))
    p.im.alpha_composite(e.im, (x - e.im.width // 2, y + l - 40))
    p = Pic_of(p.im)
    p.box(x - 53, y1, x + 53, y1 + 52, c)
    for yy in (y1 + 13, y1 + 40):
        p.line([(x - 52, yy), (x + 52, yy)], shade(c, 0.74))
    for k in (-1, 1):
        p.box(x + 49 * k - 4, y1, x + 49 * k + 4, y1 + 52, shade(c, 0.82))
        p.line([(x + 49 * k, y1), (x + 49 * k, y1 + 52)], rope, 2)
    p.box(x - 43, y1 + 12, x + 43, y1 + 40, (250, 236, 196))
    write(p, x, y1 + 18, "IVORY", 16, (150, 70, 40), 3, True)
    return heavy(p, 1)


def load_shade():
    """Its shadow on what is far below."""
    p = Pic(110, 36)
    p.d.ellipse([1, 2, 109, 34], fill=(0, 0, 0, 60))
    return p


def tread_wheel():
    """The crane's wheel, from the side (it turns: spin)."""
    p = Pic(100, 100)
    w = (176, 122, 72)
    p.disc(49, 49, 46, BLACK).disc(49, 49, 44, w, None).disc(49, 49, 36, (250, 238, 210)).disc(49, 49, 37, None, shade(w, 0.6))
    for i in range(16):
        a = i * math.pi / 8
        p.line([(49 + 37 * math.cos(a), 49 + 37 * math.sin(a)), (49 + 45 * math.cos(a), 49 + 45 * math.sin(a))], shade(w, 0.6), 2)
    for i in range(3):
        a = i * math.pi / 3
        q = [(49 + 36 * math.cos(a), 49 + 36 * math.sin(a)), (49 - 36 * math.cos(a), 49 - 36 * math.sin(a))]
        p.line(q, BLACK, 5).line(q, shade(w, 0.86), 3)
    p.disc(49, 49, 6, (104, 108, 122))
    return p


def golden_mouse(f=0):
    """One of the five golden mice that the Philistines sent (1 Samuel 6:4). It runs the crane."""
    p = Pic(70, 48)
    c = (250, 206, 74)
    k = [0, 1, 2, 1][f % 4]
    tail = curve((14, 30), (4, 28), (2, 14 + 2 * k), 6)
    p.line(tail, BLACK, 4).line(tail, (240, 170, 150), 2)
    for x, d in ((22, 6), (32, -6), (44, 6), (52, -6)):      # its legs fly
        a = [(x, 34), (x + d * (k - 1), 42)]
        p.line(a, BLACK, 6).line(a, (240, 170, 150), 4)
    p.oval(12, 12 - k % 2, 56, 38 - k % 2, c)
    p.d.arc([18, 15, 48, 34], 190, 260, fill=shade(c, 1.6), width=3)
    p.oval(42, 12, 66, 32, c)
    p.disc(48, 11, 7, c).disc(48, 11, 4, (240, 170, 150), None)
    p.disc(58, 19, 3, BLACK, None).dot(57, 18, (255, 255, 255))
    p.disc(66, 23, 3, (240, 110, 120))
    for y in (24, 28):
        p.line([(62, y), (69, y + 1)], BLACK)
    return p


def parrot(f=0):
    """From Ophir. It has learnt one sentence, and that is how the king always knows (like the Ziphites, 1 Samuel 23:19). It looks to the
    left; its feet are 23 pixels right of the picture's middle and 34 below it."""
    p = Pic(190, 104)
    red, blue, yellow, black = (226, 52, 48), (52, 110, 214), (252, 210, 50), (60, 60, 70)
    n = f % 12
    cry = n in (3, 4, 5, 6)
    x = 118
    p.poly([(x + 6, 66), (x - 5, 66), (x + 4, 100), (x + 13, 98)], blue).line([(x + 2, 70), (x + 8, 97)], yellow, 2)       # its tail
    if cry:                                                 # wings up
        w = 6 * (n % 2)
        for k in (-1, 1):
            p.poly([(x + 8 * k, 48), (x + 20 * k, 24 + w), (x + 38 * k, 12 + w), (x + 40 * k, 26 + w), (x + 34 * k, 40), (x + 22 * k, 54), (x + 9 * k, 64)], red)
            p.d.polygon([(x + 30 * k, 20 + w), (x + 37 * k, 14 + w), (x + 39 * k, 26 + w), (x + 33 * k, 38)], fill=blue)
            p.d.polygon([(x + 22 * k, 27 + w), (x + 29 * k, 21 + w), (x + 32 * k, 39), (x + 23 * k, 50)], fill=yellow)
    p.oval(x - 14, 38, x + 14, 84, red)
    if not cry:
        for k in (-1, 1):
            p.d.pieslice([x + 11 * k - 9, 42, x + 11 * k + 9, 82], 0, 360, fill=red, outline=BLACK)
            p.d.pieslice([x + 11 * k - 7, 56, x + 11 * k + 7, 80], 0, 180, fill=blue)
            p.line([(x + 11 * k - 7, 66), (x + 11 * k + 7, 66)], yellow, 4)
    for k in (-1, 1):
        p.line([(x + 5 * k, 84), (x + 5 * k, 90)], (110, 110, 120), 4)
    d = 0 if cry else (0, 0, 0, 0, 0, 0, 0, 3, 3, 0, -3, -3)[n]
    p.disc(x + d, 32, 14, red)
    p.oval(x + d - 13, 23, x + d + 2, 39, (252, 250, 244))
    p.disc(x + d - 6, 29, 2, BLACK, None)
    if cry:
        p.poly([(x - 11, 24), (x - 24, 26), (x - 25, 34), (x - 12, 32)], black).poly([(x - 11, 35), (x - 19, 39), (x - 11, 42)], black)
        q = Pic(190, 104)
        q.d.rounded_rectangle([3, 12, 85, 62], 12, fill=(252, 252, 255))
        q.d.polygon([(80, 34), (91, 38), (76, 48)], fill=(252, 252, 255))
        p.im.alpha_composite(q.outline().im)
        p = Pic_of(p.im)
        write(p, 44, 19, "HE IS", 15, (40, 34, 44), 3, True)
        write(p, 44, 41, "HERE!", 15, (206, 50, 44), 3, True)
    else:
        p.poly([(x + d - 11, 26), (x + d - 22, 28), (x + d - 22, 40), (x + d - 12, 36)], black)
    return p


def keg():
    """A barrel from the side, full of water."""
    p = Pic(64, 68)
    x, y, c = 30, 60, (176, 118, 70)
    p.d.ellipse([x - 24, y - 7, x + 30, y + 6], fill=(0, 0, 0, 56))
    side = [(x - 18, y - 46), (x + 18, y - 46), (x + 23, y - 24), (x + 18, y), (x - 18, y), (x - 23, y - 24)]
    p.poly(side, c)
    for k in (-9, 2, 12):
        p.line([(x + k, y - 44), (x + k * 1.2, y - 24), (x + k, y - 1)], shade(c, 0.76))
    for yy in (y - 36, y - 11):
        p.d.line([(x - 20, yy), (x + 20, yy)], fill=(96, 100, 114), width=5)
    p.poly(side, None)
    p.oval(x - 19, y - 53, x + 19, y - 39, shade(c, 1.2)).oval(x - 15, y - 51, x + 15, y - 41, (90, 176, 226))
    return p


# the fish leaps from one barrel into the other and back, fourteen steps of its clock: where it is in each of them, seen from the middle
# between the barrels (which stand 64 pixels to either side of it); it is in the water in the steps 0, 6, 7 and 13
LEAP = {n: (((n % 7) / 3 - 1) * 64 * (1 if n < 7 else -1), -62 * math.sin(math.pi * (n % 7) / 6)) for n in range(14) if n % 7 not in (0, 6)}


def leaping(n):
    """The fish in this step of its leap."""
    p = Pic(64, 64)
    c = (90, 190, 210)
    p.poly([(20, 32), (4, 20), (8, 32), (4, 44)], shade(c, 0.8))
    p.oval(14, 20, 58, 44, c)
    p.d.pieslice([16, 22, 56, 42], 20, 160, fill=shade(c, 1.5))
    p.poly([(30, 20), (42, 14), (42, 22)], shade(c, 0.8))
    p.disc(48, 28, 5, (255, 255, 255)).disc(49, 28, 2, BLACK, None)
    deg = -math.degrees(math.atan2(-62 * math.pi * math.cos(math.pi * (n % 7) / 6), 128)) * 0.8
    im = p.im if n < 7 else p.im.transpose(Image.FLIP_LEFT_RIGHT)
    return Pic_of(im.rotate(deg if n < 7 else -deg, Image.NEAREST))


def plop(k=0):
    """What splashes up where it falls in."""
    p = Pic(52, 30)
    for i in range(7):
        u = math.pi * (1.1 + 0.8 * i / 6)
        r = (12 if k else 18) + 6 * (i % 2)
        p.disc(26 + r * math.cos(u), 27 + r * 0.9 * math.sin(u), 3, (240, 250, 255), (120, 190, 230))
    return p


def fishing_cat(f=0):
    """She sits between two barrels, and looks after the fish that leaps over her head from the one into the other."""
    p = Pic(80, 96)
    n = f % 14
    look = (n % 7) / 3 - 1
    look = look if n < 7 else -look
    up = math.sin(math.pi * (n % 7) / 6)
    c, m = (246, 164, 74), 34
    p.d.ellipse([8, 79, 64, 96], fill=(0, 0, 0, 56))
    tail = curve((54, 83), (76, 87), (70 + 4 * look, 63), 8)
    p.line(tail, BLACK, 9).line(tail, c, 6)
    p.poly([(18, 89), (16, 65), (24, 49), (44, 49), (52, 65), (50, 89)], c)
    p.oval(26, 59, 42, 87, (252, 240, 220), None)
    for k in (-1, 1):
        p.oval(m + 9 * k - 7, 81, m + 9 * k + 7, 92, c)
    hx, hy = m + 5 * look, 35 - 2 * up
    for k in (-1, 1):
        p.poly([(hx + 18 * k, hy - 4), (hx + 18 * k, hy - 25), (hx + 5 * k, hy - 14)], c).poly([(hx + 15 * k, hy - 10), (hx + 15 * k, hy - 19), (hx + 9 * k, hy - 13)], (250, 180, 170), None)
    p.oval(hx - 20, hy - 17, hx + 20, hy + 18, c)
    for k in (-1, 0, 1):
        p.line([(hx + 5 * k, hy - 16), (hx + 4 * k, hy - 9)], shade(c, 0.68), 2)
    for k in (-1, 1):
        p.disc(hx + 8 * k + 2 * look, hy - 3, 6, (252, 252, 220)).disc(hx + 8 * k + 5 * look, hy - 1 - 4 * up, 3, BLACK, None)
        for d in (0, 4):
            p.line([(hx + 10 * k, hy + 6 + d / 2), (hx + 25 * k, hy + 4 + d)], (90, 60, 40))
    x = hx + 2 * look
    p.poly([(x - 3, hy + 4), (x + 3, hy + 4), (x, hy + 8)], (240, 110, 120))
    p.d.arc([x - 6, hy + 6, x, hy + 13], 10, 160, fill=BLACK)
    p.d.arc([x, hy + 6, x + 6, hy + 13], 20, 170, fill=BLACK)
    return p


def chess(f=0):
    """The servants of Hiram and the servants of Solomon (1 Kings 9:27) have time: one makes his move, the other one can't believe it."""
    p = Pic(190, 112)
    n = f % 12
    left = n in (4, 5)                                       # Hiram's man makes his move
    right = n in (10, 11)
    figure(p, 34, 104, (214, 74, 62), 1.0, left=(4, 20) if left else (6, 16), right=None if left else (-1, 2) if n < 4 else (4, 22), beard=(60, 44, 40),
           hair=(60, 44, 40), belt=(250, 214, 90), mouth=0 if left or 6 <= n < 10 else 2, look=3)
    # his cap: a tall red one, as they wear it in Tyre
    p.poly([(23, 38), (27, 18), (38, 8), (44, 20), (45, 38)], (250, 244, 230)).line([(22, 38), (46, 38)], BLACK, 7).line([(23, 38), (45, 38)], (52, 98, 190), 5)
    figure(p, 156, 104, (70, 120, 200), 1.0, left=None if right else (1, 2) if 6 <= n < 10 else (-4, 22), right=(-4, 20) if right else (-6, 16), beard=(230, 226, 216), hat="turban", hat_c=(250, 240, 214),
           trim=(250, 214, 90), mouth=1 if 6 <= n < 10 else 0, look=-3)
    # the barrel, and the board on it
    p.d.ellipse([66, 94, 128, 110], fill=(0, 0, 0, 56))
    c = (176, 118, 70)
    p.poly([(74, 60), (116, 60), (122, 82), (116, 104), (74, 104), (68, 82)], c)
    for k in (-11, 0, 11):
        p.line([(95 + k, 61), (95 + k * 1.2, 82), (95 + k, 103)], shade(c, 0.76))
    for y in (70, 94):
        p.d.line([(71, y), (119, y)], fill=(96, 100, 114), width=5)
    p.poly([(74, 60), (116, 60), (122, 82), (116, 104), (74, 104), (68, 82)], None)
    p.poly([(68, 50), (122, 50), (130, 66), (60, 66)], (250, 240, 214))
    for r in range(3):
        for k in range(6):
            if (r + k) % 2 == 0:
                u = lambda i, j: (68 - 8 * j / 3 + i * (54 + 16 * j / 3) / 6, 50 + 16 * j / 3)
                p.d.polygon([u(k, r), u(k + 1, r), u(k + 1, r + 1), u(k, r + 1)], fill=(120, 80, 56))
    p.poly([(68, 50), (122, 50), (130, 66), (60, 66)], None)
    p.box(60, 66, 130, 70, (150, 98, 60))
    # the men on it: the king is the one with the crown
    for x, y, k, h in ((78, 58, (252, 250, 240), 12), (90, 63, (252, 250, 240), 9), (104, 57, (40, 36, 48), 12), (114, 62, (40, 36, 48), 9)):
        if left and x == 90:
            x, y = 97, 58
        if right and x == 104:
            x, y = 95, 63
        p.poly([(x - 4, y), (x + 4, y), (x + 2, y - h), (x - 2, y - h)], k).disc(x, y - h - 2, 3, k)
        if h == 12:
            p.line([(x - 3, y - h - 6), (x + 3, y - h - 6)], (250, 206, 60), 2)
    if left:                                                 # an arm over the board
        limb(p, [(44, 61), (66, 54), (92, 47)], (214, 74, 62))
        p.disc(95, 47, 4, FACE)
    if right:
        limb(p, [(146, 61), (124, 55), (100, 49)], (70, 120, 200))
        p.disc(97, 49, 4, FACE)
    if 6 <= n < 10:
        write(p, 176, 6, "!", 22, (206, 50, 44), 5)
    elif n < 4:
        write(p, 6, 8, "?", 18, (60, 90, 170), 4)
    return p


# ------------------------------------------------------ Nachshon jumps first

def nachshon(f=0):
    """The water comes up to his nose, and he puts his thumb up: it will part, you'll see."""
    p = Pic(80, 76)
    p.d.ellipse([6, 38, 74, 70], fill=(44, 118, 184))
    r = 15 + (f % 2)
    ripples(p, 36, 54, 24 + 3 * (f % 2))
    # his arm and his thumb
    limb(p, [(58, 56), (62, 34), (62, 24)], FACE, 9)
    p.disc(62, 20, 7, FACE)
    p.d.rounded_rectangle([59, 4, 66, 17], 3, fill=FACE, outline=BLACK)
    p.d.rectangle([60, 14, 65, 18], fill=FACE)
    for y in (18, 22):
        p.line([(56, y), (62, y)], (160, 110, 76))
    # his head, under a bathing cap
    p.oval(21, 22, 51, 62, FACE)
    p.d.pieslice([18, 14, 54, 52], 180, 360, fill=(226, 62, 52), outline=BLACK)
    p.box(18, 32, 54, 36, (250, 248, 240))
    for x, y in ((28, 24), (36, 20), (44, 24)):
        p.disc(x, y, 3, (250, 206, 60), None)
    for x in (30, 42):
        p.disc(x, 41, 4, (255, 255, 255))
        if f % 4 == 3:
            p.line([(x - 4, 41), (x + 4, 41)], BLACK, 2)
        else:
            p.disc(x + 1, 41, 2, BLACK, None)
    p.oval(32, 44, 40, 52, shade(FACE, 0.9))
    p.d.rectangle([0, 53, 80, 76], fill=CLEAR)
    p.d.ellipse([14, 47, 58, 62], fill=(58, 140, 206))
    p.d.arc([14, 45, 58, 62], 0, 180, fill=(214, 238, 250), width=2)
    p.line([(20, 53), (32, 53)], (214, 238, 250), 2).line([(41, 53), (52, 53)], (214, 238, 250), 2)
    return p


def ducker(f=0):
    """One of Pharaoh's men, up to his neck in it. When a stone flies past, he ducks."""
    p = Pic(56, 56)
    p.d.ellipse([6, 28, 50, 50], fill=(44, 118, 184))
    y = (0, 0, 16, 30)[f]
    if y < 30:
        q = Pic(56, 90)
        figure(q, 28, 96, (250, 248, 240), 0.95, skin=(190, 130, 88), left=None, right=None, hat="nemes", mouth=1 if y else 2, look=2 if f == 1 else -1, shadow=False)
        q = q.im.crop((0, 22 - y, 56, 22 - y + 36))
        p.im.alpha_composite(q, (0, 2))
        p = Pic_of(p.im)
    else:
        for x, r in ((22, 3), (30, 4), (26, 2)):
            p.disc(x, 34 - r, r, (214, 238, 250), (150, 208, 240))
    p.d.rectangle([0, 39, 56, 56], fill=CLEAR)
    p.d.arc([8, 28, 48, 46], 0, 180, fill=(214, 238, 250), width=2)
    return p


PEOPLE = [((206, 120, 70), (250, 240, 214), "scarf", None), ((70, 130, 170), (84, 56, 44), None, (84, 56, 44)), ((150, 110, 190), (250, 214, 90), "scarf", None), ((96, 150, 96), (60, 44, 40), "turban", (230, 230, 226)),
          ((214, 170, 80), (196, 62, 60), "turban", (60, 44, 40)), ((190, 80, 90), (250, 248, 240), "scarf", None)]


def pilgrim(i=0, f=0, k=0.9):
    """The people of Israel, waiting, with suitcases."""
    p = Pic(74, 94)
    robe, c, hat, beard = PEOPLE[i % 6]
    look = [-1, 2, 0, 0][(f + i) % 4]
    figure(p, 32, 88, robe, k, left=(-4, 24) if i % 2 else (6, 14), right=(6, 26), hat=hat, hat_c=c, hair=c if hat is None else (84, 56, 44), beard=beard, belt=shade(robe, 0.6), mouth=2 if i % 3 else 0, look=look)
    suitcase(p, 44, 66, 24, 18, [(150, 92, 60), (90, 130, 170), (190, 80, 70), (120, 150, 90)][i % 4])
    return p


# -------------------------------------------------------- the sleepers' harbour

NIGHTCAP = (70, 100, 190)


def closed(p, x, y, w=4, c=BLACK):
    """An eye that is shut."""
    p.d.arc([x - w, y - w, x + w, y + w], 20, 160, fill=c, width=2)


def king(f=0):
    """The king asleep in the camp, his nightcap on."""
    p = Pic(236, 150)
    skin, grey = (214, 172, 132), (150, 146, 150)
    b = [0, 1, 2, 1][f % 4]
    bed(p, 74, b)
    # beard, face, the cap hanging down
    p.poly([(52, 64), (78, 68), (92, 84), (78, 100), (52, 104)], grey)
    p.oval(30, 62, 68, 106, skin)
    p.poly([(56, 70), (72, 74), (80, 84), (72, 94), (56, 98)], grey, None)
    closed(p, 47, 74), closed(p, 47, 93)
    p.oval(57, 80, 65, 88 + b, (96, 40, 50))
    p.oval(48, 80, 58, 88, shade(skin, 0.9))
    p.poly([(42, 60), (28, 62), (12, 50), (2, 34), (-2, 40), (6, 62), (20, 88), (30, 108), (42, 106), (36, 84)], NIGHTCAP)
    p.line([(42, 60), (35, 84), (42, 106)], (250, 250, 250), 7)
    p.disc(5, 34, 7, (250, 250, 250))
    return p


BLANKET, CROWNS = (150, 70, 170), (250, 214, 110)


def bed(p, x0, b=0):
    """The king's: the pillow, and the blanket from [x0] on."""
    p.d.rounded_rectangle([12, 44, 82, 124], 14, fill=(238, 236, 250), outline=BLACK)
    p.d.rounded_rectangle([19, 51, 75, 117], 10, fill=None, outline=(200, 200, 226))
    p.d.rounded_rectangle([x0, 40 - b, 226, 128 + b], 16, fill=BLANKET, outline=BLACK)
    p.d.rounded_rectangle([x0 + 5, 45 - b, 221, 123 + b], 12, fill=None, outline=shade(BLANKET, 1.3))
    p.d.rectangle([x0, 48, x0 + 12, 120], fill=(238, 236, 250), outline=BLACK)
    for x, y in ((118, 66), (154, 62), (190, 68), (134, 100), (172, 98), (204, 104)):
        if x > x0 + 20:
            p.poly([(x - 9, y + 7), (x - 10, y - 5), (x - 4, y), (x, y - 8), (x + 4, y), (x + 10, y - 5), (x + 9, y + 7)], CROWNS, None)


def spear_and_jug(p, x, y, c=BLACK, k=1.0, w=3):
    """Both as one large plain shape: what he looks for."""
    f = lambda a, b: (x + a * k, y + b * k)
    p.d.line([f(-13, 24), f(-13, -14)], fill=c, width=max(2, int(w * 1.4 * k)))
    p.d.polygon([f(-13, -28), f(-6, -12), f(-13, -7), f(-20, -12)], fill=c)
    p.d.polygon([f(3, -8), f(13, -8), f(13, -2), f(20, 6), f(17, 24), f(-1, 24), f(-4, 6), f(3, -2)], fill=c)
    p.d.arc([*f(12, -4), *f(27, 15)], 250, 110, fill=c, width=max(2, int(w * k)))


def woken(f=0):
    """He has started up out of his sleep, and there is nobody. He shakes his fist at the one who isn't there; and then: where is his
    spear, and the jug that stood at his bolster (1 Samuel 26:12)? The first eight steps he rages, the other eight he looks for them."""
    p = Pic(236, 150)
    skin, grey, gown = (214, 172, 132), (150, 146, 150), (246, 240, 226)
    rage = f % 16 < 8
    up = f % 2
    # the bed, its blanket thrown back
    p.d.rounded_rectangle([12, 44, 82, 124], 14, fill=(238, 236, 250), outline=BLACK)
    p.d.rounded_rectangle([19, 51, 75, 117], 10, fill=None, outline=(200, 200, 226))
    p.d.rounded_rectangle([74, 40, 226, 128], 16, fill=(226, 224, 242), outline=BLACK)
    p.d.rounded_rectangle([148, 40, 226, 128], 16, fill=BLANKET, outline=BLACK)
    p.d.rounded_rectangle([153, 45, 221, 123], 12, fill=None, outline=shade(BLANKET, 1.3))
    p.d.rounded_rectangle([140, 36, 162, 132], 10, fill=shade(BLANKET, 1.12), outline=BLACK)
    for x, y in ((190, 68), (176, 98), (206, 104)):
        p.poly([(x - 9, y + 7), (x - 10, y - 5), (x - 4, y), (x, y - 8), (x + 4, y), (x + 10, y - 5), (x + 9, y + 7)], CROWNS, None)
    # he
    step = (f % 16 - 8) // 2 if not rage else 0
    side = 0 if rage else (-1, 1, -1, 1)[step]                 # which way he looks
    q = Pic(236, 150)
    left = (-20, -20 - 9 * up) if rage else (-22, 16) if side < 0 else (-2, 24)
    right = (-1, 24) if rage else (24, 16) if side > 0 else (2, 24)
    figure(q, 98, 140, gown, 1.25, skin=skin, left=left, right=right, beard=grey, mouth=1, look=3 * side, shadow=False)
    p.im.alpha_composite(q.im)
    p = Pic_of(p.im)
    for x in (93, 103):                                        # wide awake
        p.disc(x + 2 * side, 64, 6, (255, 255, 255)).disc(x + 4 * side, 65, 2, BLACK, None)
    if rage:
        for x0, x1 in ((86, 96), (110, 100)):                  # frowning
            p.line([(x0, 60), (x1, 65)], shade(skin, 0.9), 6).line([(x0, 60), (x1, 65)], BLACK, 3)
        x, y = 98 - 12.5 - 25, 140 - 54 - 25 - 11 * up         # his fist, and how he shakes it
        p.d.rounded_rectangle([x - 9, y - 9, x + 9, y + 8], 5, fill=skin, outline=BLACK)
        for k in (-3, 2):
            p.line([(x + k, y - 7), (x + k, y - 1)], shade(skin, 0.6), 1)
        for dx, dy in ((-13, -9), (-16, 1), (-4, -15)):        # (it is shaking)
            p.line([(x + dx, y + dy), (x + dx * 1.45, y + dy * 1.45)], (255, 255, 255), 2)
    # the nightcap, its end flies to and fro
    k = (1 if up else -1) if rage else -side
    a = [(80, 57), (84, 42), (98, 34), (114, 40), (118, 57)]
    p.poly(a, NIGHTCAP)
    end = curve((99, 37), (99 + 20 * k, 28), (99 + 30 * k, 46), 8)
    p.poly(ribbon(end, [16, 15, 14, 13, 12, 10, 8, 6, 5]), NIGHTCAP)
    p.d.polygon([(84, 54), (87, 43), (98, 37), (111, 42), (114, 54)], fill=NIGHTCAP)
    p.line([(79, 57), (119, 57)], BLACK, 9).line([(80, 57), (118, 57)], (250, 250, 250), 7)
    p.disc(99 + 31 * k, 48, 7, (250, 250, 250))
    if rage:
        for x, y, k in ((138, 40, 4), (158, 34, 7)):
            y += 3 * up
            p.poly([(x + k - 5, y), (x + k + 6, y), (x + 3, y + 24), (x - 3, y + 24)], (255, 226, 110)).disc(x - 1, y + 32, 4, (255, 226, 110))
    else:                                                      # what he thinks of
        q = Pic(236, 150)
        q.d.rounded_rectangle([134, 32, 230, 96], 18, fill=(252, 252, 255))
        q.d.polygon([(142, 78), (122, 84), (150, 92)], fill=(252, 252, 255))
        p.im.alpha_composite(q.outline().im)
        p = Pic_of(p.im)
        spear_and_jug(p, 168, 66, (54, 58, 96))
        write(p, 199, 48, "?", 30, (206, 50, 44), 6)
    return p


def abner(f=0):
    """The captain of the host sleeps as deep as he snores."""
    p = Pic(200, 86)
    b = [0, 1, 2, 1][f % 4]
    c = (70, 118, 104)
    p.d.rounded_rectangle([54, 16 - b, 190, 74 + b], 14, fill=c, outline=BLACK)
    p.d.rounded_rectangle([59, 21 - b, 185, 69 + b], 10, fill=None, outline=shade(c, 1.35))
    for x in range(84, 180, 24):
        p.line([(x, 18 - b), (x, 72 + b)], shade(c, 0.8), 3)
    p.poly([(38, 22), (62, 26), (76, 44), (62, 62), (38, 66)], (128, 74, 44))
    p.oval(18, 22, 56, 66, (206, 156, 116))
    p.poly([(44, 30), (60, 34), (66, 44), (60, 54), (44, 58)], (128, 74, 44), None)
    closed(p, 35, 34), closed(p, 35, 54)
    p.oval(46, 39, 56, 50 + b, (96, 40, 50))
    p.d.pieslice([8, 16, 48, 72], 80, 280, fill=(176, 168, 176), outline=BLACK)
    p.line([(28, 17), (28, 71)], (120, 114, 126), 3)
    p.poly([(14, 38), (2, 28), (-2, 44), (2, 60), (14, 50)], (206, 60, 60))
    return p


def snore(f=0, c=(214, 224, 255)):
    p = Pic(74, 92)
    for i in range(f % 4 + 0):
        z(p, 16 + 15 * i, 76 - 24 * i, 6 + 3 * i, c)
    return p


def jonah_sleeps(f=0):
    """But Jonah was gone down into the sides of the ship; and he lay, and was fast asleep."""
    p = Pic(150, 74)
    b = [0, 1, 1, 0][f % 4]
    for x, y in ((8, 20), (52, 26), (92, 24)):              # sacks
        p.d.rounded_rectangle([x, y, x + 50, y + 42], 14, fill=(150, 126, 110), outline=BLACK)
    bundle(p, 17, 39, 14)
    coat, straw = (206, 46, 54), (252, 222, 122)
    p.poly([(44, 26 - b), (92, 24 - b), (100, 38), (92, 54 + b), (44, 52 + b)], coat)
    p.poly([(92, 28), (128, 26), (134, 32), (128, 38), (96, 40)], (96, 104, 140)).poly([(94, 42), (126, 42), (132, 48), (126, 54), (92, 54)], (96, 104, 140))
    p.oval(126, 25, 140, 38, (110, 72, 48)).oval(124, 41, 138, 55, (110, 72, 48))
    p.oval(18, 20, 50, 56, (70, 46, 36)).oval(26, 24, 52, 52, FACE)
    p.poly([(42, 40), (56, 36), (60, 44), (50, 54), (40, 52)], (70, 46, 36), None)
    closed(p, 38, 32, 3), closed(p, 38, 43, 3)
    p.oval(47, 38, 52, 43 + b, (96, 40, 50))
    p.line([(60, 52), (50, 58), (38, 56)], BLACK, 8).line([(60, 52), (50, 58), (38, 56)], coat, 6)
    x, y = 80, 38 - 2 * b                                   # his hat goes up and down on his belly
    p.disc(x, y, 15, straw).disc(x, y, 12, None, shade(straw, 0.84)).disc(x, y, 8, (178, 40, 48)).disc(x, y, 6, shade(straw, 1.4))
    return p


def guard(f=0, awake=False):
    """He sleeps standing."""
    p = Pic(70, 110)
    p.line([(56, 104), (56, 8)], BLACK, 5).line([(56, 104), (56, 8)], (150, 104, 72), 3)
    p.poly([(56, 0), (62, 14), (56, 20), (50, 14)], (206, 210, 226))
    y = [0, 1, 2, 1][f % 4] if not awake else 0
    figure(p, 32, 102 + y, (128, 48, 70), 1.0, left=(4, 20), right=(13, 2), hat="helm", hat_c=(150, 150, 170), belt=(214, 172, 78), mouth=1 if awake else 2, legs=(206, 156, 116))
    if not awake:
        for x in (28, 36):
            p.d.rectangle([x - 3, 39 + y, x + 3, 45 + y], fill=FACE)
            closed(p, x, 40 + y, 3)
    return p


def owl(f=0):
    """The only one who doesn't sleep."""
    p = Pic(46, 54)
    c = (150, 122, 110)
    p.oval(8, 16, 38, 50, c).oval(14, 26, 32, 48, (206, 184, 160), None)
    for y in (32, 38, 44):
        p.d.arc([16, y - 4, 24, y + 2], 20, 160, fill=c, width=2).__class__
        p.d.arc([22, y - 4, 30, y + 2], 20, 160, fill=c, width=2)
    p.poly([(8, 16), (8, 4), (17, 11)], c).poly([(38, 16), (38, 4), (29, 11)], c)
    p.oval(6, 8, 40, 32, c)
    for s in (-1, 1):
        if f % 6 == 4:
            closed(p, 23 + 8 * s, 18, 5)
        else:
            p.disc(23 + 8 * s, 19, 7, (255, 226, 110)).disc(23 + 8 * s + (0, 0, 2, 0, 0, -2)[f % 6], 19, 3, BLACK, None)
    p.poly([(20, 24), (26, 24), (23, 30)], (240, 160, 60))
    p.line([(17, 50), (17, 53)], (240, 160, 60), 3).line([(29, 50), (29, 53)], (240, 160, 60), 3)
    return p


def night_spear():
    """It stuck in the ground at his bolster (1 Samuel 26:7)."""
    p = Pic(40, 116)
    p.oval(10, 100, 36, 112, (0, 0, 0, 80), None)
    p.line([(20, 106), (20, 14)], BLACK, 6).line([(20, 106), (20, 14)], (176, 122, 84), 4)
    p.poly([(20, 0), (28, 18), (20, 26), (12, 18)], (214, 218, 236))
    p.line([(20, 3), (20, 22)], (250, 250, 255))
    p.box(16, 26, 24, 31, (214, 172, 78))
    return p


def jug():
    p = Pic(40, 44)
    p.oval(4, 32, 38, 43, (0, 0, 0, 80), None)
    c = (120, 140, 196)
    p.d.arc([22, 10, 38, 32], 260, 100, fill=BLACK, width=5)
    p.d.arc([23, 11, 37, 31], 260, 100, fill=c, width=3)
    p.poly([(11, 4), (24, 4), (23, 12), (30, 20), (27, 36), (8, 36), (5, 20), (12, 12)], c)
    p.oval(11, 1, 24, 7, shade(c, 0.6))
    p.line([(9, 20), (11, 32)], shade(c, 1.5), 2)
    return p


def chalked(p, c=(250, 246, 226)):
    """Where something stood that is gone: its outline, in dashes, as if drawn with chalk."""
    a = np.array(p.im)
    m = np.pad(a[..., 3] > 200, 3)
    g = np.zeros_like(m)
    for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        g |= np.roll(np.roll(m, dx, 1), dy, 0)
    yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
    out = np.zeros(m.shape + (4,), np.uint8)
    out[(g | np.roll(g, 1, 0) | np.roll(g, 1, 1)) & ~m & ((xx + yy) % 13 < 8)] = (*c, 255)
    return Pic_of(Image.fromarray(out))


def night_house(w=110, h=104, seed=0, lit_=()):
    """By night, a window lit here and there."""
    wall = [(92, 100, 158), (104, 98, 152), (84, 104, 156), (98, 92, 148), (90, 98, 154)][seed % 5]
    p = house(w, h, wall=wall, top=shade(wall, 1.16), roof=40, door=(58, 52, 96), windows=2 if w < 130 else 3, dome=(80, 110, 160) if seed % 2 else None, seed=seed + 20)
    a = np.array(p.im)
    dark = (a[..., 0] == 60) & (a[..., 1] == 74) & (a[..., 2] == 104)          # its windows
    a[dark, :3] = (38, 42, 84)
    p = Pic_of(Image.fromarray(a))
    slots = (2 if w < 130 else 3) + 1
    d = slots // 2
    xs = [int(w * (i + 0.5) / slots) for i in range(slots) if i != d]
    for i in lit_:
        x, y = xs[i % len(xs)], 40 + (h - 40) // 2 - 4
        p.d.pieslice([x - 7, y - 13, x + 7, y + 1], 180, 360, fill=(255, 222, 120))
        p.d.rectangle([x - 7, y - 6, x + 7, y + 9], fill=(255, 222, 120))
        p.line([(x, y - 13), (x, y + 9)], (190, 140, 90), 2)
    return p


def lantern():
    p = Pic(60, 84)
    for r, a in ((28, 40), (20, 60)):
        q = Pic(60, 84)
        q.d.ellipse([30 - r, 24 - r, 30 + r, 24 + r], fill=(255, 220, 130, a))
        p.im.alpha_composite(q.im)
    p = Pic_of(p.im)
    p.box(27, 34, 33, 78, (72, 60, 92))
    p.box(22, 12, 38, 34, (255, 226, 120)).line([(30, 13), (30, 33)], (190, 140, 70), 2)
    p.poly([(18, 13), (30, 4), (42, 13)], (72, 60, 92)).box(20, 33, 40, 37, (72, 60, 92))
    p.box(22, 76, 38, 81, (72, 60, 92))
    return p


# ------------------------------------------- the ship of Tarshish, and the world's end

def ape():
    """He apes whatever David does: from above, facing up; a face, large ears, long arms and a tail, and for a harp he has a banana.
    Nothing else: from afar one has to see an ape."""
    p = Pic(84, 92)
    fur, light, y = (126, 78, 46), (234, 190, 142), (255, 222, 50)
    m = 42
    tail = curve((m, 70), (m + 11, 92), (m + 28, 82), 8) + curve((m + 28, 82), (m + 38, 70), (m + 26, 64), 8)[1:]
    p.d.line(tail, fill=BLACK, width=10, joint="curve")
    p.d.line(tail, fill=fur, width=7, joint="curve")
    # the banana
    p.poly(ribbon(curve((m - 29, 24), (m, -12), (m + 29, 24), 14), [4, 8, 10, 12, 13, 14, 14, 14, 14, 14, 13, 12, 10, 8, 4]), y)
    p.d.line(curve((m - 22, 18), (m, -7), (m + 22, 18), 14), fill=(255, 242, 160), width=2)
    p.poly([(m - 31, 26), (m - 28, 19), (m - 23, 22), (m - 27, 28)], (150, 110, 50))
    for s in (-1, 1):                                       # long arms
        a = [(m + 14 * s, 56), (m + 32 * s, 50), (m + 34 * s, 34), (m + 26 * s, 22)]
        p.d.line(a, fill=BLACK, width=16, joint="curve")
        p.d.line(a, fill=fur, width=12, joint="curve")
        p.disc(m + 25 * s, 20, 8, light)
    p.oval(m - 22, 44, m + 22, 76, fur)
    for s in (-1, 1):
        p.disc(m + 22 * s, 44, 10, fur).disc(m + 22 * s, 44, 7, light, None)
    p.oval(m - 21, 24, m + 21, 66, fur)
    p.oval(m - 16, 19, m + 16, 46, light)
    for s in (-1, 1):
        p.disc(m + 6 * s, 31, 5, (255, 255, 255)).disc(m + 6 * s, 29, 2, BLACK, None)
    p.d.arc([m - 8, 30, m + 8, 42], 20, 160, fill=(140, 70, 60), width=2)
    for a, b in (((-6, 52), (-7, 60)), ((0, 54), (0, 63)), ((6, 52), (7, 60))):
        p.line([(m + a[0], a[1]), (m + b[0], b[1])], shade(fur, 0.72), 2)
    return p


def porthole():
    """A ring of brass for the portal."""
    p = Pic(124, 124)
    m, c = 61, (226, 176, 72)
    p.disc(m, m, 49, c).disc(m, m, 46, None, shade(c, 1.4)).disc(m, m, 38, (60, 44, 52))
    for i in range(12):
        a = i * math.pi / 6
        p.disc(m + 43 * math.cos(a), m + 43 * math.sin(a), 3, shade(c, 0.66))
    return p


def banana_crate():
    p = Pic(76, 58)
    p.box(4, 17, 70, 54, (96, 66, 44))
    for i in range(5):
        p.d.arc([4 + 11 * i, 6, 32 + 11 * i, 36], 195, 335, fill=BLACK, width=10)
        p.d.arc([5 + 11 * i, 7, 31 + 11 * i, 35], 198, 332, fill=(252, 218, 60), width=7)
    p.box(4, 24, 70, 54, (196, 150, 92))
    for y in (34, 44):
        p.line([(5, y), (69, y)], (140, 98, 56))
    p.box(4, 24, 70, 29, (214, 170, 108))
    return p


def ape_cage():
    """His cousin holds the key already."""
    p = Pic(92, 84)
    p.box(4, 8, 86, 78, (92, 62, 50))
    fur, light = (136, 88, 54), (222, 176, 128)
    for x in (24, 64):
        p.disc(x, 36, 7, light)
    p.oval(26, 18, 62, 58, fur).oval(31, 28, 57, 56, light)
    p.poly([(28, 60), (60, 60), (66, 77), (22, 77)], fur)
    for x in (38, 50):
        p.disc(x, 37, 4, (255, 255, 255)).disc(x + 1, 38, 2, BLACK, None)
    p.d.arc([36, 40, 52, 52], 15, 165, fill=(120, 60, 50), width=2)
    for x in range(8, 88, 13):
        p.line([(x, 9), (x, 77)], BLACK, 5).line([(x, 9), (x, 77)], (150, 154, 168), 3)
    p.box(2, 4, 88, 12, (120, 124, 138)).box(2, 74, 88, 81, (120, 124, 138))
    p.disc(76, 58, 5, None, (250, 214, 60)).line([(76, 62), (76, 74)], (250, 214, 60), 3).line([(76, 72), (81, 72)], (250, 214, 60), 3)
    return p


def gold_small():
    p = Pic(74, 58)
    p.oval(4, 40, 72, 56, (0, 0, 0, 52), None)
    d = shade(GOLD, 0.74)
    for x, y in ((6, 34), (38, 34), (22, 17)):
        p.poly([(x, y), (x + 24, y), (x + 28, y + 13), (x - 4, y + 13)], GOLD).poly([(x + 3, y - 7), (x + 21, y - 7), (x + 24, y), (x, y)], (255, 232, 130))
        p.line([(x - 2, y + 11), (x + 26, y + 11)], d, 2)
    return p


def peacock(f=0):
    """He finds it all beneath him."""
    p = Pic(156, 132)
    cx, cy = 78, 112
    s = [0, 0.02, 0, -0.02][f % 4]
    for ring_, r, c in ((9, 100, (44, 146, 110)), (7, 74, (60, 176, 130)), (5, 50, (90, 196, 140))):
        for i in range(ring_):
            a = math.pi * (1.08 + 0.84 * i / (ring_ - 1)) + s
            x, y = cx + r * 0.72 * math.cos(a), cy + r * math.sin(a)
            q = ribbon([(cx, cy), ((cx + x) / 2, (cy + y) / 2), (x, y), (cx + (x - cx) * 1.12, cy + (y - cy) * 1.12)], [4, 12, 22, 6])
            p.poly(q, c)
            p.disc(x, y, 7, (240, 196, 70)).disc(x, y, 5, (40, 90, 200), None).disc(x, y, 2, (24, 40, 90), None)
    p.oval(60, 78, 96, 126, (44, 92, 206))
    p.poly(ribbon([(78, 92), (77, 74), (76, 56)], [20, 15, 14]), (44, 92, 206))
    p.disc(76, 48, 10, (44, 92, 206))
    for k in (-1, 0, 1):
        p.line([(76, 39), (76 + 6 * k, 28)], BLACK, 1)
        p.disc(76 + 6 * k, 27, 2, (60, 176, 130))
    p.poly([(67, 47), (57, 51), (67, 54)], (250, 190, 70))
    p.oval(68, 41, 78, 51, (255, 255, 255))
    x = 72 if f % 4 != 2 else 74
    p.disc(x, 47, 2, BLACK, None)
    p.d.pieslice([68, 41, 78, 51], 180, 360, fill=(30, 66, 160), outline=BLACK)          # half shut
    for x in (70, 86):
        p.line([(x, 125), (x, 131)], (200, 150, 70), 3)
    return p


def rooster(f=0):
    """Between the night and the day."""
    p = Pic(74, 82)
    up = f % 6 in (3, 4)
    for i, c in enumerate(((44, 110, 90), (60, 90, 160), (150, 60, 90))):
        p.poly(ribbon(curve((52, 46), (76 - 4 * i, 30 + 6 * i), (70, 8 + 12 * i), 8), [12, 11, 10, 9, 8, 7, 5, 4, 2]), c)
    p.oval(18, 30, 58, 64, (214, 112, 52))
    p.d.pieslice([30, 34, 60, 60], 330, 170, fill=(160, 74, 44), outline=BLACK)
    y = -8 if up else 0
    p.poly([(20, 44), (16, 24 + y), (24, 14 + y), (36, 20 + y), (40, 40)], (240, 170, 80))
    p.poly([(16, 14 + y), (13, 4 + y), (19, 8 + y), (22, 1 + y), (26, 8 + y), (32, 4 + y), (31, 15 + y)], (226, 50, 44))
    p.disc(24, 18 + y, 9, (240, 170, 80))
    if up:
        p.poly([(16, 14 + y), (4, 8 + y), (14, 20 + y)], (250, 206, 70)).poly([(16, 20 + y), (6, 24 + y), (18, 26 + y)], (250, 206, 70))
        for a in (0, 1, 2):
            p.line([(2 + a, 2 + 8 * a), (0, 1 + 8 * a)], (255, 255, 255), 2)
    else:
        p.poly([(16, 15), (6, 19), (16, 23)], (250, 206, 70))
    p.oval(14, 24 + y, 21, 34 + y, (226, 50, 44))
    p.disc(23, 16 + y, 2, BLACK, None)
    for x in (32, 44):
        p.line([(x, 63), (x, 76), (x - 6, 78)], BLACK, 5).line([(x, 63), (x, 76), (x - 6, 78)], (250, 190, 70), 3)
    return p


def few_barnacles(seed=1):
    p = Pic(48, 36)
    rng = np.random.default_rng(seed)
    for _ in range(4):
        x, y, r = rng.uniform(10, 38), rng.uniform(9, 27), int(rng.integers(4, 8))
        p.disc(x, y, r, (226, 214, 190), shade((62, 84, 134), 0.5)).disc(x, y, max(1, r - 4), (120, 104, 96), None)
    return p


def fishs_list(f=0):
    """She has a list, too, and one thing on it."""
    p = Pic(150, 116)
    p.poly([(10, 6), (142, 10), (138, 110), (6, 104)], (252, 248, 230))
    p.poly([(142, 10), (127, 10), (141, 25)], (214, 206, 180))
    write(p, 72, 20, "TO DO", 16, (60, 60, 80), 3, True)
    p.line([(20, 43), (126, 46)], (160, 150, 130), 2)
    p.box(17, 57, 30, 70, (255, 255, 255))
    write(p, 38, 55, "JONAH", 16, (206, 50, 44), 3)
    p.line([(18, 86), (104, 89)], (206, 198, 176), 2).line([(18, 96), (84, 98)], (206, 198, 176), 2)
    # held by her fin; a pencil behind it
    c = (62, 84, 134)
    p.poly([(56, 0), (98, 0), (94, 13), (80, 17), (64, 13)], shade(c, 1.1))
    if f % 4 in (1, 2):                                     # shall she tick it off already?
        p.line([(24, 72), (20, 63)], (206, 50, 44), 3)
    return p


def mist():
    """Her breath, out of which the rainbow rises."""
    p = Pic(120, 200)
    q = Pic(120, 200)
    for x, y, r in ((44, 36, 20), (70, 30, 16), (34, 66, 22), (60, 62, 24), (40, 100, 26), (66, 96, 20), (34, 134, 22), (62, 132, 24), (46, 164, 20), (72, 166, 15), (82, 80, 13), (84, 116, 13)):
        q.d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 253, 255))
    q.outline((130, 180, 220, 255))
    for x, y, r in ((40, 100, 16), (60, 62, 13), (62, 132, 13), (44, 36, 10)):
        q.d.arc([x - r, y - r, x + r, y + r], 200, 330, fill=(200, 226, 244), width=3)
    p.im.alpha_composite(q.im)
    return Pic_of(p.im)


# ------------------------------------------------- the second round of pictures

def hats(f=0):
    """The sea has parted: hats, scarves and a sandal go up. Each has its shadow, the farther off the higher it is: so one sees that they
    are in the air, and don't lie on the beach."""
    p = Pic(190, 136)

    def turban(c):
        q = Pic(44, 44)
        q.oval(7, 12, 37, 32, c).line([(11, 26), (33, 16)], shade(c, 0.78), 2).line([(13, 29), (35, 21)], shade(c, 0.78), 2)
        return q

    def cloth(c):
        q = Pic(44, 44)
        q.poly([(6, 12), (16, 8), (26, 13), (38, 9), (36, 22), (39, 34), (28, 30), (17, 35), (8, 30), (10, 21)], c)
        return q.line([(9, 28), (18, 32), (28, 27), (37, 31)], shade(c, 0.78), 2)

    def straw():
        q = Pic(44, 44)
        return q.oval(3, 14, 41, 32, (238, 206, 118)).oval(12, 11, 32, 26, (248, 222, 146)).line([(13, 23), (31, 23)], (178, 40, 48), 3)

    def shoe():
        q = Pic(44, 44)
        q.d.rounded_rectangle([15, 8, 28, 36], 6, fill=(186, 130, 80), outline=BLACK)
        return q.line([(16, 16), (27, 21)], (110, 70, 44), 3).line([(27, 16), (16, 21)], (110, 70, 44), 3)
    under, over = [], []
    for i, (q, x, top) in enumerate(((turban((196, 62, 60)), 22, 60), (cloth((250, 240, 214)), 52, 82), (straw(), 82, 66), (shoe(), 106, 88), (cloth((150, 110, 190)), 130, 70), (turban((96, 150, 96)), 156, 78))):
        t = ((f + 1.7 * i) % 4) / 4
        up = top * math.sin(math.pi * t)
        im = q.im.rotate(150 * t * (1 if i % 2 else -1) + 24 * i, Image.NEAREST)
        x, y = x - 15, 86 - up
        under.append((shadow(im, 70), (int(x + 6 + 0.10 * up), int(y + 9 + 0.22 * up))))
        over.append((im, (int(x), int(y))))
    for im, at in under + over:
        p.im.alpha_composite(im, (at[0], max(0, at[1])))
    return Pic_of(p.im)


def cloud_guide(f=0):
    """The pillar of cloud, that went before them to lead them the way (Exodus 13:21): with a little flag, so that nobody gets lost."""
    p = Pic(112, 142)
    s = [0, 1, 2, 1][f % 4]
    p.d.ellipse([18, 124, 82, 140], fill=(0, 0, 0, 50))
    # the flag, higher than all heads
    p.line([(84, 104), (90, 12)], BLACK, 6).line([(84, 103), (90, 13)], (206, 160, 100), 3)
    w = [0, 3, 0, -3][f % 4]
    p.poly([(90, 9), (75, 13 + w), (60, 15), (43, 22 - w), (60, 27), (75, 31 + w), (89, 33)], (246, 146, 44))
    p.poly([(82, 11 + w * 0.4), (75, 13 + w), (75, 31 + w), (82, 32 + w * 0.4)], (252, 248, 236), None)
    q = Pic(112, 142)
    puffs = ((48, 120, 17), (30, 118, 13), (66, 118, 13), (40, 102, 18), (60, 100, 16), (48, 84, 19), (32, 80, 13), (64, 80, 13), (46, 62, 18), (62, 58, 12), (34, 54, 11), (48, 44, 15))
    for x, y, r in puffs:
        q.d.ellipse([x - r, y - r + s, x + r, y + r + s], fill=(252, 253, 255))
    q.d.ellipse([74, 84 + s, 96, 104 + s], fill=(252, 253, 255))              # what he holds it with
    q.outline()
    a = np.array(q.im)
    body = a[..., :3].min(2) > 200
    low = np.zeros_like(body)                                                 # the side the light does not come from
    low[8:, 5:] = body[:-8, :-5]
    low[-1:] = False
    a[body & ~np.roll(body, -7, 0) | body & ~np.roll(np.roll(body, -4, 1), -4, 0)] = (206, 224, 244, 255)
    q = Pic_of(Image.fromarray(a))
    for x, y, r in ((40, 104, 9), (56, 86, 9), (40, 122, 8)):
        q.d.arc([x - r, y - r + s, x + r, y + r + s], 200, 320, fill=(206, 224, 244), width=3)
    p.im.alpha_composite(q.im)
    p = Pic_of(p.im)
    for x in (40, 54):
        if f % 4 == 3:
            p.d.arc([x - 4, 56 + s, x + 4, 64 + s], 200, 340, fill=BLACK, width=2)
        else:
            p.oval(x - 3, 54 + s, x + 3, 64 + s, BLACK, None).dot(x - 1, 57 + s, (255, 255, 255)).dot(x - 1, 56 + s, (255, 255, 255))
    p.d.arc([40, 60 + s, 54, 73 + s], 20, 160, fill=(80, 60, 80), width=2)
    for x in (33, 61):
        p.oval(x - 4, 65 + s, x + 4, 69 + s, (250, 190, 200), None)
    return p


def crowd(cells, seed=1):
    """The people behind those with the suitcases: heads, and heads, and heads."""
    n = int(cells * 48)
    p = Pic(n, 62)
    rng = np.random.default_rng(seed)
    for row, (y, k) in enumerate(((70, 0.80), (82, 0.86))):
        x = -6 + 18 * row
        while x < n + 10:
            i = int(rng.integers(0, 6))
            robe, c, hat, beard = PEOPLE[i]
            robe = [robe, (90, 140, 120), (190, 150, 90), (120, 120, 170)][int(rng.integers(0, 4))]
            figure(p, x, y + int(rng.integers(-3, 4)), shade(robe, 0.94), k, left=None, right=None, hat=hat, hat_c=c, hair=c if hat is None else (84, 56, 44), beard=beard,
                   mouth=int(rng.integers(0, 3)), look=int(rng.integers(0, 3)), shadow=False)
            x += int(rng.integers(33, 43))
    return p


def road_sign():
    """Forty years: there has been some traffic."""
    p = Pic(146, 78)
    p.oval(24, 68, 124, 77, (0, 0, 0, 50), None)
    for x in (32, 110):
        p.box(x, 44, x + 5, 73, (150, 156, 168))
    p.d.rounded_rectangle([2, 2, 142, 50], 6, fill=(34, 128, 84), outline=BLACK)
    p.d.rounded_rectangle([5, 5, 139, 47], 4, outline=(250, 250, 246), width=2)
    write(p, 72, 8, "CANAAN", 15, (250, 250, 246), 3, True)
    write(p, 72, 28, "40 YEARS", 15, (250, 250, 246), 3, True)
    return p


def bread(k=0, c=(222, 164, 84), bite=False):
    """One that has been found."""
    q = Pic(46, 34)
    q.d.ellipse([5, 7, 41, 28], fill=c, outline=BLACK)
    q.d.arc([8, 9, 32, 26], 190, 290, fill=shade(c, 1.5), width=3)
    for x in (-8, 0, 8):
        q.line([(21 + x, 22), (26 + x, 12)], shade(c, 0.68), 2)
    if bite:
        q.d.ellipse([33, 3, 47, 17], fill=CLEAR)
        q.d.arc([32, 2, 47, 18], 90, 200, fill=BLACK)
    return Pic_of(q.im.rotate(-k, Image.NEAREST))


def lost_and_found():
    """For thou shalt find it after many days. Some of it has gone green."""
    p = Pic(222, 100)
    w = (184, 130, 82)
    p.d.ellipse([10, 82, 216, 99], fill=(0, 0, 0, 52))
    p.box(12, 22, 206, 90, shade(w, 0.52))
    green, old = (140, 176, 96), (176, 150, 116)
    for x, y, q in ((26, 29, bread()), (64, 30, bread(0, green)), (138, 29, bread(0, (222, 164, 84), True)), (176, 30, bread(0, old)),
                    (28, 63, bread(0, old)), (104, 64, bread()), (142, 63, bread(0, green)), (178, 64, bread(0, (206, 146, 74)))):
        p.im.alpha_composite(q.im, (x - 12, y - 7))
    # between them, who was here
    p = Pic_of(p.im)
    p.oval(93, 43, 129, 54, (252, 222, 122)).oval(102, 35, 120, 50, (252, 226, 150)).line([(103, 46), (119, 46)], (178, 40, 48), 3)
    # and a boot
    p.poly([(58, 64), (71, 64), (71, 74), (81, 76), (83, 85), (57, 85)], (112, 72, 46)).line([(57, 83), (83, 83)], (60, 40, 30), 2)
    for y in (54, 86):
        p.box(8, y, 210, y + 5, w).line([(9, y + 1), (209, y + 1)], shade(w, 1.4))
    for x in (6, 205):
        p.box(x, 20, x + 7, 94, w)
    # every one has its ticket
    for x, y in ((32, 50), (70, 50), (146, 50), (184, 50), (34, 82), (112, 82), (150, 82), (186, 82)):
        p.box(x, y - 3, x + 10, y + 5, (252, 248, 236)).line([(x + 2, y + 1), (x + 7, y + 1)], (180, 60, 50))
    p.box(1, 1, 218, 23, (250, 240, 214)).line([(2, 21), (217, 21)], (214, 196, 160), 2)
    write(p, 109, 4, "LOST & FOUND", 15, (170, 56, 46), 3, True)
    return p


def wheat(seed=4):
    """Bread to come: four rows of it, and stubble where it has been cut."""
    p = Pic(176, 118)
    rng = np.random.default_rng(seed)
    soil, stem, ear, edge = (150, 112, 74), (214, 164, 72), (242, 204, 104), (148, 102, 42)
    p.poly([(6, 60), (14, 34), (40, 24), (150, 22), (168, 36), (172, 84), (160, 104), (120, 110), (30, 108), (8, 96)], soil)
    for x, y in ((14, 92), (22, 78), (17, 66), (28, 100), (34, 88), (27, 58), (38, 72), (40, 101)):       # stubble
        for dx in (-3, 0, 3):
            p.line([(x + dx, y), (x + dx, y - 5)], stem, 2)
    for row, (y, x0, x1) in enumerate(((52, 40, 162), (70, 47, 168), (88, 50, 168), (105, 48, 158))):
        x = x0 + int(rng.integers(0, 4))
        q = Pic(176, 118)
        while x < x1:
            dx, h = int(rng.integers(-3, 4)), 30 + int(rng.integers(-3, 4))
            q.line([(x, y), (x + dx, y - h + 8)], edge, 4).line([(x, y), (x + dx, y - h + 8)], stem, 2)
            q.d.ellipse([x + dx - 4, y - h - 4, x + dx + 4, y - h + 11], fill=ear, outline=edge)
            q.line([(x + dx - 1, y - h - 1), (x + dx - 1, y - h + 6)], (255, 236, 170))
            q.line([(x + dx + 2, y - h), (x + dx + 2, y - h + 8)], shade(ear, 0.8))
            x += 9 + int(rng.integers(0, 3))
        p.im.alpha_composite(q.im)
    return Pic_of(p.im)


def gleaner(f=0):
    """Ruth, his great-grandmother, picks up what is left (Ruth 2)."""
    p = Pic(96, 108)
    figure(p, 46, 102, (74, 150, 160), 1.0, left=[(-14, 22), (-16, 26), (-16, 26), (-12, 16)][f % 4], right=(8, 12), hat="scarf", hat_c=(246, 226, 180), trim=(250, 214, 90), belt=(190, 80, 90), mouth=0, look=[-2, -2, -2, 0][f % 4])
    # her sheaf
    for i in range(7):
        x = 58 + 4 * i
        p.line([(66 + i, 86), (x, 44 + abs(i - 3) * 2)], (176, 124, 52), 2)
        p.d.ellipse([x - 3, 34 + abs(i - 3) * 2, x + 3, 46 + abs(i - 3) * 2], fill=(238, 194, 92), outline=(150, 100, 40))
    p.line([(63, 70), (76, 70)], (190, 80, 90), 4)
    p.disc(64, 71, 4, FACE)
    if f % 4 in (1, 2):
        p.line([(18, 88), (22, 78)], (176, 124, 52), 2).oval(14, 84, 20, 95, (238, 194, 92), (150, 100, 40))
    return p


def periscope(f=0):
    """Somebody is after this ship. To the left, to the right; and blinks."""
    p = Pic(96, 116)
    c = (98, 112, 140)
    p.d.ellipse([18, 88, 78, 112], fill=(44, 118, 184))
    for r in (24, 32):
        p.d.arc([48 - r, 99 - r * 0.36, 48 + r, 99 + r * 0.36], 0, 360, fill=(214, 238, 250), width=2)
    p.box(40, 40, 56, 98, c).d.rectangle([43, 41, 46, 97], fill=shade(c, 1.45))
    p.d.rectangle([52, 41, 55, 97], fill=shade(c, 0.76))
    p.box(37, 62, 59, 69, shade(c, 0.8))
    p.d.arc([38, 92, 58, 104], 0, 180, fill=(214, 238, 250), width=2)
    k = [-1, -1, 0, 1, 1, 0][f % 6]
    if k:
        p.d.rounded_rectangle([38, 14, 58, 46], 7, fill=c, outline=BLACK)
        x = 48 + 14 * k
        p.poly([(48, 14), (x, 10), (x, 48), (48, 45)], c)
        p.line([(46, 19), (x, 16)], shade(c, 1.45), 3)
        p.oval(x - 14, 8, x + 14, 50, shade(c, 0.7))
        p.oval(x - 12, 11, x + 12, 47, (255, 255, 255))
        p.disc(x + 5 * k, 30, 8, (64, 44, 40), None).disc(x + 5 * k, 30, 6, BLACK, None).disc(x + 5 * k - 3, 26, 3, (255, 255, 255), None)
    else:
        p.disc(48, 30, 21, shade(c, 0.7)).disc(48, 30, 18, (255, 255, 255))
        if f % 6 == 5:
            p.disc(48, 30, 18, (62, 84, 134)).d.arc([34, 18, 62, 42], 25, 155, fill=BLACK, width=4)
        else:
            p.disc(48, 32, 9, (64, 44, 40), None).disc(48, 32, 7, BLACK, None).disc(45, 28, 3, (255, 255, 255), None)
    return p


def sandals():
    """Put off thy shoes from off thy feet (Exodus 3:5)."""
    p = Pic(52, 48)
    for x, y, a in ((14, 24, -8), (34, 23, 8)):
        q = Pic(28, 44)
        q.d.polygon([(10, 8), (20, 7), (24, 16), (22, 38), (12, 41), (8, 30)], fill=(0, 0, 0, 50))
        q.d.rounded_rectangle([7, 4, 20, 36], 7, fill=(196, 142, 88), outline=BLACK)
        q.line([(8, 13), (19, 20)], (110, 68, 42), 4).line([(19, 13), (8, 20)], (110, 68, 42), 4)
        q.line([(8, 28), (19, 28)], (110, 68, 42), 3)
        p.im.alpha_composite(q.im.rotate(a, Image.NEAREST), (x - 14, y - 22))
    return Pic_of(p.im)


def net():
    """A fisherman's, with what is left in it: from above."""
    p = Pic(100, 46)
    p.d.ellipse([6, 14, 98, 45], fill=(0, 0, 0, 50))
    m = Image.new("L", p.im.size, 0)
    d = ImageDraw.Draw(m)
    d.polygon([(4, 22), (14, 8), (34, 4), (52, 8), (72, 3), (90, 12), (95, 26), (84, 38), (60, 36), (40, 41), (16, 37)], fill=255)
    a = np.asarray(m) > 0
    yy, xx = np.mgrid[0:46, 0:100]
    q = np.zeros((46, 100, 4), np.uint8)
    q[a] = (152, 120, 84, 255)
    q[a & (((xx + yy) % 9 < 2) | ((xx - yy) % 9 < 2))] = (222, 194, 146, 255)
    p.im.alpha_composite(Pic_of(Image.fromarray(q)).outline().im)
    p = Pic_of(p.im)
    p.oval(40, 14, 62, 27, (250, 170, 50)).poly([(41, 20), (32, 14), (33, 27)], (226, 92, 56)).disc(56, 18, 2, (255, 255, 255)).dot(56, 18, BLACK)
    for x, y in ((14, 10), (34, 6), (72, 5), (92, 18), (84, 36), (60, 35), (38, 39), (10, 30)):
        p.disc(x, y, 5, (226, 62, 52)).dot(x - 1, y - 2, (255, 200, 190)).dot(x - 2, y - 1, (255, 200, 190))
    return p


def sack(c=(222, 196, 146)):
    """From above, tied up."""
    p = Pic(46, 46)
    p.d.ellipse([7, 9, 45, 45], fill=(0, 0, 0, 56))
    pts = [(21 + (18 + 1.5 * (-1) ** i) * math.cos(i * math.pi / 8), 21 + (18 + 1.5 * (-1) ** i) * math.sin(i * math.pi / 8)) for i in range(16)]
    p.poly(pts, c)
    for i in range(8):
        a = i * math.pi / 4 + 0.2
        p.line([(21 + 7 * math.cos(a), 21 + 7 * math.sin(a)), (21 + 13 * math.cos(a), 21 + 13 * math.sin(a))], shade(c, 0.74), 2)
    p.disc(21, 21, 6, (150, 60, 50)).disc(21, 20, 3, shade(c, 1.4))
    return p


def cap_stone():
    """A gate's pillar from above."""
    p = Pic(50, 48)
    c = (222, 214, 196)
    p.d.rectangle([9, 9, 48, 46], fill=(0, 0, 0, 50))
    p.box(2, 2, 40, 40, c).box(8, 8, 34, 34, shade(c, 1.35))
    p.line([(3, 39), (39, 39)], shade(c, 0.74), 2).line([(39, 3), (39, 39)], shade(c, 0.74), 2)
    p.disc(21, 21, 5, shade(c, 0.86))
    return p


def nap(c=(240, 164, 84)):
    """Asleep in the sun."""
    p = Pic(56, 48)
    p.d.ellipse([7, 9, 53, 45], fill=(0, 0, 0, 50))
    p.oval(4, 5, 48, 40, c)
    for a in (200, 240, 280, 320):
        r = math.radians(a)
        p.line([(26 + 13 * math.cos(r), 23 + 11 * math.sin(r)), (26 + 19 * math.cos(r), 22 + 15 * math.sin(r))], shade(c, 0.7), 3)
    p.d.arc([10, 14, 50, 44], 20, 150, fill=BLACK, width=8)
    p.d.arc([11, 15, 49, 43], 22, 148, fill=shade(c, 1.3), width=6)
    p.poly([(7, 22), (6, 11), (15, 17)], c).poly([(18, 17), (27, 12), (26, 23)], c)
    p.oval(6, 14, 28, 34, c)
    for x in (12, 21):
        p.d.arc([x - 3, 20, x + 3, 26], 20, 160, fill=BLACK, width=1)
    p.poly([(15, 27), (18, 27), (16, 29)], (240, 130, 140))
    return p


def wrong_side_up():
    """This side up, it says. Whose legs are these?"""
    p = Pic(100, 78)
    p.d.ellipse([8, 60, 96, 77], fill=(0, 0, 0, 52))
    c, leg, ink = (206, 156, 96), (240, 160, 50), (70, 50, 44)
    for x, k in ((38, -1), (56, 1)):
        p.line([(x, 34), (x + 2 * k, 13)], BLACK, 5).line([(x, 34), (x + 2 * k, 13)], leg, 3)
        for dx in (-7, 0, 7):
            p.line([(x + 2 * k, 14), (x + 2 * k + dx, 4)], BLACK, 5).line([(x + 2 * k, 14), (x + 2 * k + dx, 5)], leg, 3)
    p.box(3, 28, 90, 70, c)
    for y in (42, 56):
        p.line([(4, y), (89, y)], shade(c, 0.74))
    for x in (3, 82):
        p.box(x, 28, x + 8, 70, shade(c, 0.82))
    p.poly([(22, 33), (32, 33), (32, 50), (40, 50), (27, 66), (14, 50), (22, 50)], ink, None)      # the arrow points down
    q = Pic(36, 24)
    write(q, 3, 4, "UP", 15, ink, 3)
    p.im.alpha_composite(q.im.rotate(180), (45, 37))
    return Pic_of(p.im)


def fish_heap():
    """Two small boats could not hold them."""
    p = Pic(48, 62)
    rng = np.random.default_rng(12)
    for i in range(16):
        x, y = rng.uniform(13, 35), 8 + 3 * i
        c = [(250, 170, 50), (190, 204, 220), (226, 92, 86), (150, 190, 214)][i % 4]
        q = Pic(28, 28)
        q.poly([(8, 14), (1, 8), (2, 20)], shade(c, 0.8)).oval(6, 9, 26, 19, c).disc(21, 13, 2, (255, 255, 255)).dot(22, 13, BLACK)
        p.im.alpha_composite(q.im.rotate(float(rng.uniform(0, 360)), Image.NEAREST), (int(x - 14), int(max(0, y - 14))))
    return Pic_of(p.im)


def sand_pyramid():
    """Pharaoh's children have been at the beach, too."""
    p = Pic(74, 58)
    c = (238, 206, 140)
    p.d.ellipse([4, 40, 73, 57], fill=(0, 0, 0, 44))
    p.poly([(32, 2), (60, 48), (4, 48)], c)
    p.poly([(32, 2), (60, 48), (42, 48)], shade(c, 0.80))
    for i, y in enumerate((14, 25, 36)):
        w = (y - 2) * 28 / 46
        p.line([(32 - w + 1, y), (32 + w - 1, y)], shade(c, 0.68))
        for k in range(-3, 4):
            x = 32 + 10 * k + 5 * (i % 2)
            if abs(x - 32) < w - 3:
                p.line([(x, y), (x, y + 10)], shade(c, 0.68))
    p.poly([(32, 2), (60, 48), (4, 48)], None)
    p.line([(32, 4), (32, -4)], BLACK, 2)
    p.poly([(56, 40), (68, 40), (66, 53), (58, 53)], (226, 62, 52)).oval(56, 37, 68, 43, (150, 36, 36))
    return p


def bucket():
    """And a spade."""
    p = Pic(74, 58)
    p.d.ellipse([6, 38, 70, 56], fill=(0, 0, 0, 50))
    p.line([(48, 46), (64, 18)], BLACK, 6).line([(48, 46), (64, 18)], (206, 160, 100), 4)
    p.poly([(40, 40), (52, 47), (46, 58), (33, 54)], (76, 160, 210))
    p.poly([(8, 18), (38, 18), (34, 48), (12, 48)], (226, 62, 52))
    p.oval(8, 12, 38, 24, (150, 36, 36)).oval(11, 14, 35, 23, (232, 206, 150), None)
    p.d.arc([9, 3, 37, 33], 180, 360, fill=BLACK, width=2)
    p.poly(base.star_points(23, 36, 7, 3, 5), (255, 226, 110), None)
    return p


def by_night(im, k=(0.44, 0.50, 0.80), add=(6, 10, 26)):
    """What was painted for the day."""
    im = im.im if isinstance(im, Pic) else im
    a = np.array(im).astype(np.float32)
    a[..., :3] = a[..., :3] * np.array(k, np.float32) + np.array(add, np.float32) * (a[..., :3].sum(2, keepdims=True) > 0)
    return Pic_of(Image.fromarray(a.clip(0, 255).astype(np.uint8)))


# the loaf's round, step by step: how far it is turned, how large it is
LOAF = {2: (0, 1.0), 3: (1, 1.0), 4: (2, 1.0), 5: (4, 0.9), 6: (6, 0.7), 7: (8, 0.4), 8: (1, 0.4), 9: (3, 0.7), 10: (4, 1.0), 11: (5, 1.0)}


def sprites():
    s = {}

    def film(name, n, make, *a):
        for f in range(n):
            s[f"sea_{name}{f}"] = make(f, *a)

    def one(name, im):
        s["sea_" + name] = im

    # the pier
    film("fisher", 3, fisher)
    film("cat", 4, cat)
    film("sit", 4, gull_sitting)
    film("gull", 4, gull)
    one("bird_shade", gull_shade())
    one("noharps", no_harps())
    one("shark", shark())
    one("duck", duck())
    # the lighthouse
    one("beam", beam())
    film("keeper", 4, keeper)
    film("dolphin", 6, dolphin)
    film("snout_r", 4, snout)
    film("snout_l", 4, lambda f: snout(f).im.transpose(Image.FLIP_LEFT_RIGHT))
    film("crab", 2, crab)
    one("bottle", bottle())
    one("palm_a", palm(58, 8, 0.1, 1))
    one("palm_b", palm(46, 7, 0.5, 3))
    one("palm_c", palm(64, 9, 0.0, 6))
    # the parted sea
    film("moses", 2, lambda f: moses(False, f))
    film("parting", 2, lambda f: moses(True, f))
    film("fire", 3, thornbush)
    film("basket", 4, basket)
    film("orange", 6, lambda f: face(0, f))
    film("yellow", 6, lambda f: face(1, f))
    film("school", 2, school)
    film("crest_l", 3, crest)
    film("crest_r", 3, lambda f: crest(f).im.transpose(Image.ROTATE_180))
    film("crest_u", 3, lambda f: crest(f).im.transpose(Image.ROTATE_270))
    film("crest_d", 3, lambda f: crest(f).im.transpose(Image.ROTATE_90))
    # the shore of the exodus
    for i in range(3):
        film(f"bored{i}_", 2, lambda f: miriam(i, False, f))
        film(f"timbrel{i}_", 2, lambda f: miriam(i, True, f))
    film("warden", 4, warden)
    film("frog", 4, frog)
    film("snorkel", 6, snorkel)
    film("octopus", 3, octopus)
    film("turtle", 2, turtle)
    film("jump", 5, fish_jump)
    # Jaffa
    s["jonah"] = in_the_light(jonah())
    film("captain", 4, captain)
    film("lurk", 4, lurk)
    film("beaver", 4, beaver)
    film("seller", 4, seller)
    # bread upon the waters: 14 steps of a loaf's round (a picture on its way is seen in one of them only)
    none = Image.new("RGBA", (1, 1))
    for i, (step, (k, size)) in enumerate(LOAF.items()):
        film(f"loaf{step}_", 14, lambda f: loaf(k, size) if f == (step + 7 * i) % 14 else none)
    film("baker", 14, lambda f: baker((0, 1, 2, 3, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0)[f]))
    film("mallard", 3, mallard)
    film("eater", 14, lambda f: mallard(2 if f in (4, 5) else 1 if f == 11 else 0))
    # the ark
    one("giraffe_a", giraffe(1.0))
    one("giraffe_b", giraffe(0.86))
    film("peek", 6, peek)
    film("noah", 2, noah)
    film("snail", 4, snail)
    film("unicorns", 2, unicorns)
    film("dove", 2, dove)
    film("coo", 4, dove_sits)
    film("raven", 4, raven)
    one("gates_open", ark_gates())
    one("gates_shut", ark_gates(True))
    # Ezion-Geber
    film("serpent", 2, serpent)
    one("lookout", lookout())
    film("officer", 4, officer)
    film("glint", 4, glitter)
    for i, c in enumerate(((226, 62, 52), (250, 206, 60), (76, 160, 90))):
        one(f"navy{i}", paper_boat(c))
    one("load", crane_load())
    one("load_shade", load_shade())
    one("wheel", tread_wheel())
    film("mouse", 4, lambda f: tinted(golden_mouse(f).im, 0.74))
    film("parrot", 12, parrot)
    # the cat between the barrels, and the fish that leaps over her: in each of its steps it is a thing of its own (they follow each other
    # in the zone's file, first the cat: each thing's clock is seven steps ahead of the one's before)
    film("fishing", 14, fishing_cat)
    for i, n in enumerate(LEAP):
        film(f"leap{n}_", 14, lambda f: leaping(n) if f == (n + 7 * (i + 1)) % 14 else none)
    for i, at in enumerate(((13, 0), (6, 7))):
        film(f"plop{i}_", 14, lambda f: next((plop(k) for k, n in enumerate(at) if f == (n + 7 * (len(LEAP) + i + 1)) % 14), none))
    film("chess", 12, chess)
    # Nachshon
    film("nachshon", 4, nachshon)
    film("ducker", 8, lambda f: ducker((0, 0, 1, 0, 1, 2, 3, 2)[f]))
    for i in range(6):
        film(f"pilgrim{i}_", 4, lambda f: pilgrim(i, f))
    # the sleepers
    film("king", 4, king)
    film("woken", 16, woken)
    one("spear", night_spear())
    one("jug", jug())
    one("spear_gone", chalked(night_spear()))
    one("jug_gone", chalked(jug()))
    film("abner", 4, abner)
    film("snore", 4, snore)
    film("jonah_sleeps", 4, jonah_sleeps)
    film("guard", 4, guard)
    one("alert", guard(0, True))
    film("owl", 6, owl)
    film("lurk_n", 4, lurk, True)
    # the sea before his nose
    film("hats", 4, hats)
    film("guide", 4, cloud_guide)
    film("gleaner", 4, gleaner)
    film("periscope", 6, periscope)
    # the end of the world
    s["ape"] = in_the_light(ape())
    s["jonathan_lit"] = in_the_light(base.jonathan(), 1.22)
    film("peacock", 4, lambda f: tinted(peacock(f).im, 0.86))
    film("rooster", 6, rooster)
    film("eye", 6, eye)
    film("list", 4, fishs_list)
    one("bather", bather())
    film("brink", 3, brink)
    return {k: trim(v) for k, v in s.items()}


def trim(im):
    """Without its empty margins, its middle where it was (as an image: a Pic
    made here is not the one "python3 sprites.py" knows)."""
    im = im.im if isinstance(im, Pic) else im
    if not im.getbbox():
        return im.crop((0, 0, 1, 1))
    (x0, y0, x1, y1), cx, cy = im.getbbox(), im.size[0] / 2, im.size[1] / 2
    w, h = max(cx - x0, x1 - cx), max(cy - y0, y1 - cy)
    return im.crop((int(cx - w), int(cy - h), int(cx + w), int(cy + h)))
