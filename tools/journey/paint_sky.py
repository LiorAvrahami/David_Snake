"""Over the rainbow: the day's sky that turns to evening and to night; clouds,
the ark on its mountain, the tower of Babel, a sleepy sun, Jacob's ladder;
then stars, planets, the moon, and a galaxy with the throne in its middle."""
import math

import numpy as np
from PIL import Image, ImageDraw

import zone_sky
from paint import C, NIGHT, SKY, Scenery, blur, dilate, noise, shift, smooth
from sprites import BLACK, COLORS, Pic, shade, star_points
from worldlib import FLOOR, spline

RAINBOW = [(228, 48, 48), (244, 140, 36), (250, 222, 60), (76, 184, 80), (84, 190, 240), (52, 92, 214), (140, 70, 190)]
WHITE = (252, 252, 255)
GOLD = (250, 206, 60)
WOOD = (166, 108, 58)
EDGE = (250, 240, 190)          # the light along every way in the dark

# a cloud's top, its shaded side, and its front
DAY = ((253, 253, 255), (218, 230, 248), (166, 192, 232))
DUSK = ((255, 250, 250), (250, 222, 230), (224, 150, 186))
MOONLIT = ((234, 238, 252), (208, 215, 242), (118, 126, 194))


def masked(im, mask):
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


class Turned(Pic):
    """A picture drawn turned by [deg] around (cx, cy): no ragged edges."""

    def __init__(self, w, h, deg, cx, cy):
        super().__init__(w, h)
        self.k = math.cos(math.radians(deg)), -math.sin(math.radians(deg)), cx, cy

    def at(self, pts):
        c, s, x0, y0 = self.k
        return [(x0 + (x - x0) * c - (y - y0) * s, y0 + (x - x0) * s + (y - y0) * c) for x, y in pts]

    def poly(self, pts, *a, **k):
        return super().poly(self.at(pts), *a, **k)

    def line(self, pts, *a, **k):
        return super().line(self.at(pts), *a, **k)

    def box(self, x0, y0, x1, y1, *a, **k):
        return self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], *a, **k)

    def disc(self, x, y, *a, **k):
        (x, y), = self.at([(x, y)])
        return super().disc(x, y, *a, **k)

    def oval(self, x0, y0, x1, y1, *a, **k):
        (x, y), = self.at([((x0 + x1) / 2, (y0 + y1) / 2)])
        w, h = (x1 - x0) / 2, (y1 - y0) / 2
        return super().oval(x - w, y - h, x + w, y + h, *a, **k)

    def dot(self, x, y, *a, **k):
        (x, y), = self.at([(x, y)])
        return super().dot(x, y, *a, **k)


# ------------------------------------------------------------------ the props

def glyph(p, kind, x, y, c=BLACK):
    """Letters of three languages, drawn by hand."""
    if kind == "alef":
        p.line([(x - 6, y - 7), (x + 6, y + 7)], c, 3).line([(x + 6, y - 7), (x + 3, y)], c, 3).line([(x - 6, y + 7), (x - 3, y - 2)], c, 3)
    elif kind == "omega":
        p.d.arc([x - 7, y - 8, x + 7, y + 6], 130, 410, fill=c, width=3)
        p.line([(x - 8, y + 7), (x - 3, y + 7), (x - 4, y + 3)], c, 2).line([(x + 8, y + 7), (x + 3, y + 7), (x + 4, y + 3)], c, 2)
    elif kind == "a":
        p.line([(x - 6, y + 7), (x, y - 8), (x + 6, y + 7)], c, 3).line([(x - 3, y + 2), (x + 3, y + 2)], c, 2)
    else:
        p.d.arc([x - 5, y - 9, x + 5, y + 1], 180, 450, fill=c, width=3)
        p.line([(x, y), (x, y + 3)], c, 3).disc(x, y + 7, 1.6, c, None)


def bubble(kind, left):
    p = Pic(50, 54)
    p.oval(3, 3, 46, 37, (255, 255, 255))
    x = 14 if left else 34
    p.poly([(x - 5, 34), (x + 7, 34), (x + (-8 if left else 9), 50)], (255, 255, 255))
    p.d.ellipse([5, 5, 44, 35], fill=(255, 255, 255))
    glyph(p, kind, 24, 20, (52, 60, 110))
    return p


def babel():
    """The tower of Babel, not quite finished; its builders don't understand
    each other any more."""
    p = Pic(300, 470)
    stone, dark = (226, 190, 134), (190, 146, 96)
    y = 110
    for i, w in enumerate((96, 136, 178, 218, 252, 280)):
        x0, x1, h = 150 - w // 2, 150 + w // 2, 60
        p.poly([(x0 + 6, y), (x1 - 6, y), (x1, y + h), (x0, y + h)], stone)
        p.poly([(x1 - 6 - w // 5, y + 1), (x1 - 7, y + 1), (x1 - 1, y + h - 1), (x1 - w // 5, y + h - 1)], dark, None)
        # the ramp that winds up
        p.poly([(x0 + 1, y + h - 8), (x1 - 1, y + h - 20), (x1, y + h - 8), (x0, y + h + 2)], (246, 220, 172))
        n = 2 + i
        for k in range(n):
            x = x0 + 14 + (w - 28) * (k + 0.5) / n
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
    p.paste(bubble("alef", True), 146, 4)
    p.paste(bubble("omega", True), 200, 0)
    return p


def ark():
    """Noah's ark, high and dry. The giraffes are still looking for the sea."""
    p = Pic(340, 330)
    rock, lit, snow = (132, 118, 142), (164, 150, 172), (246, 248, 255)
    p.poly([(4, 326), (66, 220), (96, 196), (150, 150), (206, 150), (250, 196), (276, 226), (336, 326)], rock)
    p.poly([(5, 325), (66, 221), (96, 197), (150, 151), (168, 151), (130, 230), (110, 325)], lit, None)
    p.poly([(96, 196), (150, 150), (206, 150), (250, 196), (232, 214), (214, 200), (196, 222), (172, 200), (150, 224), (128, 202), (112, 214)], snow)
    q = Turned(340, 330, 6, 176, 174)
    turn = q.at
    q.at = lambda pts: turn([(x + 26, y + 14) for x, y in pts])
    # animals
    for x, h, f in ((112, 34, -1), (132, 20, 1)):
        q.line([(x, 96), (x, h + 12)], BLACK, 12).line([(x, 96), (x, h + 12)], (246, 200, 92), 10)
        for yy in range(h + 20, 92, 12):
            q.disc(x + (3 if yy // 12 % 2 else -2), yy, 3, (176, 112, 50), None)
        q.oval(x - 9 + 8 * f, h, x + 9 + 8 * f, h + 14, (246, 200, 92))
        for dx in (-3, 3):
            q.line([(x + dx, h + 2), (x + dx, h - 6)], BLACK, 2).disc(x + dx, h - 7, 2, (120, 76, 40), None)
        q.dot(x + 9 * f, h + 5, BLACK).dot(x + 9 * f + f, h + 5, BLACK)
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
    q.dot(103, 102, BLACK).dot(109, 102, BLACK)
    q.disc(146, 103, 8, (240, 170, 70)).disc(146, 104, 5, (252, 214, 140), None).dot(144, 102, BLACK).dot(148, 102, BLACK)              # a lion
    q.poly([(178, 98), (180, 90), (185, 96), (189, 96), (193, 90), (195, 98), (186, 110)], (110, 116, 130)).dot(183, 100, WHITE).dot(190, 100, WHITE)
    # the hull
    q.poly([(34, 118), (266, 118), (250, 152), (222, 174), (78, 174), (50, 152)], WOOD)
    for yy, a, b in ((131, 41, 260), (144, 47, 253), (157, 58, 242)):
        q.line([(a, yy), (b, yy)], (124, 76, 38))
    for x, yy in ((90, 124), (150, 124), (210, 124), (120, 137), (180, 137), (70, 137), (234, 137), (100, 150), (160, 150), (210, 150)):
        q.line([(x, yy - 5), (x, yy + 6)], (124, 76, 38))
    q.box(28, 112, 272, 120, (206, 146, 84))
    p.im.alpha_composite(q.im)
    return p


def sun():
    """It has been a long day."""
    p = Pic(420, 420)
    m = 210
    for i in range(16):
        a = i * math.pi / 8 + 0.1
        r = 186 if i % 2 else 168
        w = 0.105
        p.poly([(m + 136 * math.cos(a - w), m + 136 * math.sin(a - w)), (m + r * math.cos(a), m + r * math.sin(a)),
                (m + 136 * math.cos(a + w), m + 136 * math.sin(a + w))], (255, 190, 70))
    p.disc(m, m, 128, (255, 214, 84))
    q = Pic(420, 420)
    q.disc(m, m, 127, (250, 184, 62), None).disc(m - 16, m - 18, 127, (0, 0, 0, 0), None)
    mk = Image.new("L", (420, 420), 0)
    d = ImageDraw.Draw(mk)
    d.ellipse([m - 126, m - 126, m + 126, m + 126], fill=255)
    d.ellipse([m - 16 - 126, m - 18 - 126, m - 16 + 126, m - 18 + 126], fill=0)
    full = Image.new("RGBA", (420, 420), (248, 180, 62, 255))
    p.im.alpha_composite(masked(full, mk))
    p.disc(m - 62, m + 26, 20, (252, 156, 96), None).disc(m + 62, m + 26, 20, (252, 156, 96), None)
    for x in (m - 44, m + 44):
        p.d.arc([x - 25, m - 24, x + 25, m + 14], 20, 160, fill=(110, 56, 40), width=6)
        for dx, dy in ((-20, 9), (0, 15), (20, 9)):
            p.line([(x + dx, m + dy - 7), (x + dx * 1.3, m + dy + 4)], (110, 56, 40), 3)
    # the nightcap
    cap = (74, 98, 196)
    p.poly([(m - 112, m - 60), (m - 82, m - 118), (m - 30, m - 158), (m + 40, m - 174), (m + 102, m - 156), (m + 142, m - 112), (m + 146, m - 62),
            (m + 124, m - 98), (m + 100, m - 112), (m + 108, m - 60)], cap)
    for x, y, r in ((m - 62, m - 104, 9), (m - 10, m - 136, 8), (m + 24, m - 98, 9), (m + 62, m - 142, 8), (m + 112, m - 128, 7)):
        p.poly(star_points(x, y, r, r * 0.42, 5), GOLD, None)
    brim = [(m - 124, m - 84), (m - 62, m - 76), (m, m - 74), (m + 62, m - 76), (m + 122, m - 86)]
    p.poly(brim + [(x * 0.985 + m * 0.015, y + 26) for x, y in reversed(brim)], WHITE)
    p.disc(m + 146, m - 52, 15, WHITE)
    return p


def jacob():
    """Asleep on a stone, and what a dream."""
    p = Pic(190, 110)
    g = (112, 98, 132)
    p.poly([(6, 60), (30, 44), (120, 40), (176, 52), (184, 66), (150, 84), (120, 104), (84, 90), (40, 86)], g)
    p.poly([(6, 60), (30, 44), (120, 40), (176, 52), (184, 66), (140, 70), (60, 72)], (126, 170, 104))
    p.oval(28, 38, 62, 60, (170, 166, 180))
    p.d.arc([32, 41, 56, 56], 190, 280, fill=(206, 204, 214), width=2)
    p.poly([(62, 40), (78, 32), (118, 34), (150, 46), (152, 58), (70, 60)], (206, 84, 70))
    for x in (84, 100, 116, 132):
        p.line([(x, 34 if x < 118 else 40), (x - 2, 59)], (246, 206, 110), 3)
    p.disc(54, 40, 11, (232, 186, 144))
    p.d.pieslice([43, 28, 65, 50], 150, 330, fill=(110, 70, 44), outline=BLACK)
    p.d.arc([48, 38, 55, 44], 20, 160, fill=BLACK, width=1)
    p.oval(148, 48, 162, 60, (232, 186, 144))
    return p


def ball(r, c, lit=(-0.32, -0.30)):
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
    p.poly(P([(36, -22), (52, -24), (58, -10), (42, -4)]), (222, 196, 120), None)
    for x, y, a in ((-40, 6, 34), (24, -46, 30), (14, 52, 36), (-52, 34, 24), (50, 26, 26)):
        p.oval(m + x * u, m + y * u, m + (x + a) * u, m + (y + 9) * u, w, None)
        p.oval(m + (x + 8) * u, m + (y - 5) * u, m + (x + a - 8) * u, m + (y + 7) * u, w, None)
    p.oval(m - 26 * u, m - 72 * u, m + 26 * u, m - 58 * u, w, None).oval(m - 22 * u, m + 60 * u, m + 22 * u, m + 74 * u, w, None)
    return shaded(clip(p, m, r), m, r, 0.62)


def prince():
    """A very small planet with a rose, a sheep and one tree too many."""
    p = Pic(190, 190)
    m, r = 95, 52
    p.disc(m, m + 8, r, (190, 172, 214))
    q = Pic(190, 190)
    q.disc(m, m + 8, r, (160, 140, 192), None)
    k = np.asarray(p.im).copy()
    yy, xx = np.mgrid[0:190, 0:190]
    s = ((xx - m) ** 2 + (yy - m - 8) ** 2 < (r - 1) ** 2) & ((xx - m + 14) ** 2 + (yy - m + 6) ** 2 > r * r)
    k[s] = (156, 138, 190, 255)
    p.im.paste(Image.fromarray(k), (0, 0))
    p.d = ImageDraw.Draw(p.im)
    for x, y, a in ((-14, 24, 9), (12, 34, 6), (18, 8, 7), (-30, 6, 6)):
        p.oval(m + x - a, m + y - a * 0.7, m + x + a, m + y + a * 0.7, (164, 146, 196), (128, 108, 164))
    # the tree
    p.poly([(140, 74), (150, 58), (158, 64), (149, 86)], (142, 94, 54))
    for x, y, a in ((150, 46, 15), (166, 54, 13), (138, 42, 11), (160, 38, 12)):
        p.disc(x, y, a, (76, 160, 84))
    p.disc(150, 45, 11, (76, 160, 84), None).disc(162, 50, 9, (76, 160, 84), None).disc(152, 38, 4, (120, 196, 110), None)
    # the rose under its glass
    p.line([(95, 50), (95, 36)], (60, 140, 70), 3).oval(96, 40, 103, 45, (76, 170, 84), None)
    p.disc(95, 31, 6, (226, 50, 70)).disc(95, 31, 3, (250, 120, 130), None)
    p.d.pieslice([79, 14, 111, 58], 180, 360, outline=(220, 238, 255), width=2)
    p.line([(79, 36), (79, 52), (111, 52), (111, 36)], (220, 238, 255), 2)
    # the sheep
    for x in (45, 55):
        p.line([(x, 76), (x + 2, 86)], (60, 54, 60), 3)
    for x, y, a in ((44, 66, 8), (54, 62, 9), (62, 68, 8), (52, 72, 9)):
        p.disc(x, y, a, (250, 248, 242))
    p.disc(53, 67, 9, (250, 248, 242), None).disc(46, 66, 5, (250, 248, 242), None).disc(60, 67, 5, (250, 248, 242), None)
    p.oval(28, 56, 42, 69, (90, 82, 88)).dot(33, 61, WHITE).dot(34, 61, WHITE).oval(38, 52, 45, 58, (70, 62, 68))
    return p


def panel(w, h):
    """A solar panel seen from above."""
    p = Pic(w, h)
    p.box(1, 1, w - 2, h - 2, (34, 62, 142))
    for x in range(0, w - 2, 24):
        p.line([(x + 1, 1), (x + 1, h - 2)], (106, 146, 226))
    for y in range(0, h - 2, 24):
        p.line([(1, y + 1), (w - 2, y + 1)], (106, 146, 226))
    for x in range(8, w, 72):
        p.line([(x, h - 10), (min(w - 6, x + 30), 8)], (150, 186, 246), 2)
    p.d.rectangle([0, 0, w - 1, h - 1], outline=BLACK)
    p.d.rectangle([1, 1, w - 2, h - 2], outline=(200, 206, 222))
    return p


def mast():
    """The station's mast: a wing full of solar cells on either side, a dish
    on its top."""
    p = Pic(330, 275)
    p.box(38, 82, 292, 92, (150, 158, 186))
    p.box(158, 40, 172, 272, (176, 184, 208))
    for y in range(56, 264, 18):
        p.line([(159, y + 9), (171, y)], (112, 120, 150), 3)
    for x in (66, 264):
        w = panel(116, 74)
        p.im.alpha_composite(w.im, (x - w.im.width // 2, 87 - w.im.height // 2))
    p.box(150, 76, 180, 98, GOLD)
    p.oval(140, 14, 190, 46, (232, 236, 246)).oval(147, 19, 183, 40, (186, 194, 218), None)
    p.line([(165, 30), (165, 8)], BLACK, 5).disc(165, 8, 6, (230, 70, 60))
    return p


def viewer():
    """What stands wherever there is something to see: a telescope for coins."""
    p = Pic(74, 92)
    p.oval(14, 76, 52, 90, (96, 102, 146))
    p.box(27, 44, 38, 84, (138, 146, 190)).box(27, 44, 31, 84, (176, 184, 216), None)
    p.oval(22, 38, 44, 50, (96, 102, 146))
    p.poly([(12, 14), (22, 6), (48, 4), (62, 8), (62, 32), (48, 38), (22, 36), (12, 28)], (72, 112, 190))
    p.poly([(13, 15), (22, 7), (48, 5), (61, 9), (61, 14), (22, 16)], (118, 158, 226), None)
    p.oval(54, 6, 72, 34, (214, 220, 236)).oval(59, 11, 70, 29, (40, 52, 104))
    p.d.arc([60, 13, 69, 27], 190, 270, fill=WHITE, width=2)
    p.box(26, 21, 36, 31, GOLD).line([(31, 23), (31, 29)], BLACK, 1)
    return p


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


def throne():
    """For a shepherd."""
    p = Pic(176, 122)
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


def lion(left=False):
    """One of the throne's lions, in gold."""
    p = Pic(74, 84)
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
    p.dot(31, 25, BLACK).dot(32, 25, BLACK).dot(40, 25, BLACK).dot(41, 25, BLACK)
    p.d.arc([31, 30, 37, 38], 30, 150, fill=BLACK)
    p.d.arc([36, 30, 42, 38], 30, 150, fill=BLACK)
    for x in (24, 46):
        p.oval(x - 7, 58, x + 7, 69, (255, 220, 120))
    if left:
        p.im = p.im.transpose(Image.FLIP_LEFT_RIGHT)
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


PROPS = dict(babel=babel, ark=ark, sun=sun, jacob=jacob, prince=prince, mast=mast, viewer=viewer, lander=lander, flag=flag, mouse=mouse, throne=throne, lion=lion,
             earth=lambda: earth(74), panel=lambda: panel(150, 90),
             saturn=lambda: planet(100, (236, 196, 130), [(-0.55, 0.22, (246, 218, 160)), (-0.1, 0.26, (214, 160, 100)), (0.4, 0.2, (246, 218, 160))], ring=[(230, 206, 170), (190, 160, 140), (240, 224, 196)]),
             red=lambda: planet(74, (222, 110, 84), spots=[(-0.4, -0.3, 0.2, (198, 88, 70)), (0.2, 0.1, 0.28, (198, 88, 70)), (-0.1, 0.6, 0.14, (198, 88, 70)), (0.45, -0.5, 0.12, (198, 88, 70))]),
             teal=lambda: planet(52, (96, 200, 190), [(-0.3, 0.3, (140, 224, 206)), (0.35, 0.26, (64, 164, 170))], ring=[(250, 214, 120)]),
             rock=lambda: rock(np.random.default_rng(2), 170, 90))


# ------------------------------------------------------------------ the sky

# each band's colour, where it begins, and how much later it does so at the horizon below
BANDS = [((168, 200, 236), 8, 3), ((244, 204, 178), 14, 5), ((238, 150, 132), 19, 6), ((196, 98, 140), 24, 7),
         ((128, 70, 146), 29, 8), ((74, 48, 118), 34, 8), (NIGHT, 40, 8)]


def border(i, y):
    """Where band [i] begins, in pixels, on pixel row(s) [y]."""
    _, x, lean = BANDS[i]
    return (x + lean * (y / 1728 - 0.45)) * C + 60 * np.sin(y / 210 + i) + 30 * np.sin(y / 87 + 2 * i)


def sky(s):
    xx, yy = s.grid()
    wide = np.s_[:, :52 * C]
    for i, (c, _, _) in enumerate(BANDS):
        s.a[wide][xx[wide] > border(i, yy[wide][:, :1])] = c
    s.a[:, 52 * C:] = NIGHT


def stars(s, n, x0=22, x1=120, near=None, seed=5, big=1.0):
    """Stars where it is dark; [near] (x, y) says how many there are where."""
    rng = np.random.default_rng(seed)
    dim, mid, full = (112, 122, 190), (176, 188, 240), (255, 255, 255)
    for _ in range(n):
        x, y = rng.integers(x0 * C, x1 * C), rng.integers(4, s.h - 6)
        night = (x - border(4, y)) / (9 * C)
        if rng.random() > min(1, night) or near is not None and rng.random() > near(x / C, y / C):
            continue
        k = rng.random()
        if k < 0.62:
            s.a[y:y + 2, x:x + 2] = dim if rng.random() < 0.6 else mid
        elif k < 0.88:
            s.a[y:y + 3, x:x + 3] = mid if rng.random() < 0.7 else (250, 226, 170)
        elif k < 0.97:
            s.a[y - 2:y + 3, x] = s.a[y, x - 2:x + 3] = full
            s.a[y - 1:y + 2, x - 1:x + 2] = full
        else:
            r = (7 + rng.random() * 7) * big
            p = Pic(40, 40)
            p.poly(star_points(20, 20, r, r * 0.24), [full, (255, 240, 190), (190, 220, 255)][int(rng.integers(0, 3))], None)
            s.paste(p, x, y)


def haze(s, x0, y0, x1, y1, f, tones):
    """Flat patches of light in the night: where [f](x, y) in cells is above
    a limit it takes that limit's colour ([tones]: limit, colour)."""
    part = np.s_[y0 * C:y1 * C, x0 * C:x1 * C]
    yy, xx = np.mgrid[y0 * C:y1 * C:2, x0 * C:x1 * C:2] / C
    v = np.repeat(np.repeat(f(xx.astype(np.float32), yy.astype(np.float32)), 2, 0), 2, 1)
    if x0 < 52:                 # not over the evening's last bands
        q = v[:, :(52 - x0) * C]
        q[np.arange(x0 * C, 52 * C)[None, :] <= border(6, np.arange(y0 * C, y1 * C)[:, None])] = -9
    a = s.a[part]
    for lim, c in tones:
        a[v > lim] = c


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


def bank(s, x0, x1, y, color, seed):
    """A sea of clouds: its puffy surface about row [y], down to the bottom;
    it ends round on the left and slopes away to the right."""
    rng = np.random.default_rng(seed)
    a, b = int(max(0, (x0 - 1) * C)), int(min(s.w, (x1 + 2) * C))
    t = int((y - 2.4) * C)
    yy, xx = np.mgrid[t:s.h, a:b]
    m = np.zeros(xx.shape, bool)
    for cy in np.arange(y + 0.7, 38, 1.15):
        r = 0.85 + 0.35 * rng.random()
        m |= (xx - (x0 + 1.3) * C) ** 2 + (yy - cy * C) ** 2 <= (r * C) ** 2
    x = x0 + 1.5
    while x < x1:
        r = (0.75 + 0.85 * rng.random()) * C
        k = max(0, 1 - (x1 - x) / 8)
        cy = (y + k ** 1.7 * (36.6 - y)) * C
        m |= (xx - x * C) ** 2 + (yy - cy) ** 2 <= r * r
        m |= (np.abs(xx - x * C) <= r * 0.8) & (yy >= cy)
        x += r / C * 1.05
    part = s.a[t:s.h, a:b]
    part[m] = color
    part[m & ~shift(m, 5, 11)] = WHITE


# ------------------------------------------------------------------ the way

def field(curve, w, h, step=1.5):
    """For the pixels around a road ([curve]: x, y, width in cells): the
    distance from its middle line (negative on its left), the road's half
    width there, and how far along it they lie."""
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
    end = (idx == 0) | (idx == len(q) - 1)                                               # flat ends
    inside = (best <= hw[idx] ** 2) & (~end | (np.abs(dx * tx[idx] + dy * ty[idx]) < 1))
    return np.s_[y0:y1, x0:x1], inside, np.where(best < 1e8, d, 1e9), hw[idx], q[idx]


def puffy(m, r=40, out=13, seed=0):
    """A mask with a rim of puffs: discs about [r] pixels big, some smaller,
    some bigger, that stand out by [out]."""
    rng = np.random.default_rng(seed)
    edge = m & ~(shift(m, 1, 0) & shift(m, -1, 0) & shift(m, 0, 1) & shift(m, 0, -1))
    ys, xs = np.nonzero(edge)
    b = blur(m, 14)
    gy, gx = np.gradient(b)
    m = m.copy()
    done = []
    size = r * (0.66 + 0.72 * rng.random(len(xs)))
    for i in rng.permutation(len(xs)):
        x, y, q = xs[i], ys[i], size[i]
        if any((x - u) ** 2 + (y - v) ** 2 < (0.60 * (q + w)) ** 2 for u, v, w in done):
            continue
        done.append((x, y, q))
        n = math.hypot(gx[y, x], gy[y, x]) or 1
        cx, cy = x + gx[y, x] / n * (q - out), y + gy[y, x] / n * (q - out)
        a0, a1, b0, b1 = int(max(0, cx - q)), int(cx + q + 1), int(max(0, cy - q)), int(cy + q + 1)
        yy, xx = np.ogrid[b0:min(b1, m.shape[0]), a0:min(a1, m.shape[1])]
        m[b0:b1, a0:a1] |= (xx - cx) ** 2 + (yy - cy) ** 2 <= q * q
    return m


class Way:
    """Everything one can walk on: masks first, all together, so that one
    line runs around the whole; then the surfaces."""

    def __init__(self, s):
        self.s = s
        self.all = np.zeros((s.h, s.w), bool)
        self.thick = np.zeros((s.h, s.w), bool)       # floats: show its front below
        self.front = np.zeros((s.h, s.w, 3), np.uint8)
        self.jobs = []

    def add(self, part, m, paint, front=None):
        self.all[part] |= m
        if front is not None:
            self.thick[part] |= m
            self.front[part][m] = front
        self.jobs.append((part, m, paint))

    def draw(self, depth=15):
        s = self.s
        f = shift(self.thick, 0, depth) & ~self.all
        body = self.all | f
        xx, yy = s.grid()
        halo = dilate(body, 6) & ~body
        halo[:, :42 * C] &= xx[:, :42 * C] > border(5, yy[:, :1])
        s.a[halo] = EDGE
        s.ring(body, 3)
        # each front has the colour of what floats above it
        col = np.zeros_like(self.front)
        col[depth:] = self.front[:-depth]
        s.a[f] = col[f]
        low = f & ~shift(body, 0, -5)
        s.a[low] *= 0.82
        s.a[dilate(self.all, 3) & f] = 0
        for part, m, paint in self.jobs:
            paint(s.a[part], m)


def cells_window(m, pad=3):
    ys, xs = np.nonzero(m)
    x0, x1, y0, y1 = max(0, xs.min() - pad), xs.max() + pad + 1, max(0, ys.min() - pad), min(m.shape[0], ys.max() + pad + 1)
    return x0, y0, min(m.shape[1], x1), y1


def cloud(way, m, tones, seed, discs=(), under=None):
    """An island of cloud to walk on; [discs] (x, y, r) belong to it. It
    reaches a little under the path cells [under], which are painted later."""
    if under is not None:
        g = m.copy()
        for _ in range(2):
            g[1:-1, 1:-1] |= (g[1:-1, :-2] | g[1:-1, 2:]) & under[1:-1, 1:-1]
        m = g
    x0, y0, x1, y1 = cells_window(m)
    k = smooth(m[y0:y1, x0:x1], 13)
    yy, xx = np.mgrid[y0 * C:y1 * C, x0 * C:x1 * C]
    k = puffy(k, seed=seed)
    for cx, cy, r in discs:
        k |= (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
    rng = np.random.default_rng(seed)
    inner = ~dilate(~k, 40)
    curls = []
    for _ in range(int(m.sum() * 3)):
        x, y = int(rng.integers(0, k.shape[1])), int(rng.integers(0, k.shape[0]))
        if inner[y, x] and all(abs(x - u) * 0.7 + abs(y - v) > 92 for u, v in curls):
            curls.append((x, y))

    def paint(a, k):
        a[k] = tones[0]
        a[k & ~shift(k, -6, -15)] = tones[1]
        a[dilate(k, 0) & ~shift(k, 4, 6)] = WHITE
        im = Image.fromarray(np.zeros(k.shape, np.uint8))
        d = ImageDraw.Draw(im)
        for x, y in curls:
            d.arc([x - 15, y - 9, x + 3, y + 7], 180, 350, fill=255, width=3)
            d.arc([x + 1, y - 6, x + 17, y + 8], 190, 350, fill=255, width=3)
        a[(np.asarray(im) > 0) & k] = tones[1]

    way.add(np.s_[y0 * C:y1 * C, x0 * C:x1 * C], k, paint, tones[2])


def rainbow(way, c, s):
    part, inside, d, hw, q = field(c, s.w, s.h)
    u = np.clip(((d / hw + 1) * 3.5).astype(int), 0, 6)

    def paint(a, m):
        a[m] = np.array(RAINBOW, np.float32)[u[m]]

    way.add(part, inside, paint)


def star_road(way, c, s):
    """Slabs of starlight between golden kerbs."""
    part, inside, d, hw, q = field(c, s.w, s.h)

    def paint(a, m):
        lane = np.clip(((d / hw + 1) * 2).astype(int), 0, 3)
        t = q + 26 * (lane % 2)
        n = (t // 52).astype(int)
        two = (n * 7 + lane * 5) % 3 == 0
        a[m] = (212, 218, 246)
        a[m & two] = (198, 206, 240)
        joint = (t % 52 < 2) | (np.abs(d / hw * 2 - np.round(d / hw * 2)) * hw / 2 < 1.1)
        a[m & joint] = (166, 176, 222)
        # a star let into it every few steps
        v = q % 208 - 104
        r, w = np.hypot(v, d), np.arctan2(d, v)
        k = np.abs(((w / (math.pi / 2)) % 1) - 0.5) * 2                     # 1 on a point, 0 between two
        edge = 7 / (1 - 0.78 * k)
        a[m & (r < edge + 3)] = (166, 176, 222)
        a[m & (r < edge)] = (240, 243, 255)
        kerb = m & (np.abs(d) > hw - 11)
        a[kerb] = GOLD
        a[kerb & (np.abs(d) < hw - 8)] = (150, 116, 60)
        a[kerb & (q % 24 < 2)] = (206, 158, 40)

    way.add(part, inside, paint, (104, 110, 180))


def plaza(way, m, s, where):
    """A round place of the same slabs, laid in rings around a star."""
    cx, cy, rx, ry = where
    x0, y0, x1, y1 = cells_window(m)
    w = np.s_[y0 * C:y1 * C, x0 * C:x1 * C]
    k = round_mask(x0, y0, x1, y1, cx, cy, rx, ry)
    yy, xx = np.mgrid[w].astype(np.float32)
    g = zone_sky.EDGE + 0.06
    u, v = (xx / C - 0.5 - cx) / (rx + g), (yy / C - 0.5 - cy) / (ry + g)
    r, a = np.hypot(u, v), np.arctan2(v, u) / (2 * math.pi) + 0.5

    def paint(p, k):
        p[k] = (212, 218, 246)
        px = min(rx, ry) * C                        # about one pixel in units of r: 1 / px
        for i, (r0, r1, n) in enumerate(((0.36, 0.58, 12), (0.58, 0.80, 18), (0.80, 1.1, 24)) if rx > 3 else ((0.36, 0.68, 8), (0.68, 1.1, 14))):
            t = a * n + 0.5 * (i % 2)
            ring = k & (r >= r0) & (r < r1)
            p[ring & (((np.floor(t).astype(int) * 7 + i * 5) % 3) == 0)] = (198, 206, 240)
            p[ring & (np.abs(t - np.round(t)) / n * 2 * math.pi * r * px < 1.2)] = (166, 176, 222)
            p[k & (np.abs(r - r0) * px < 1.3)] = (166, 176, 222)
        # the star: sixteen points, the long ones to the four winds
        hub = k & (r < 0.36)
        p[hub] = (184, 194, 236)
        for turn, long, c0, c1 in ((0.0, 0.25, (224, 228, 250), (206, 212, 244)), (0.5, 0.345, (246, 236, 200), (228, 208, 150))):
            t = (a * 4 + turn) % 1 - 0.5                                    # 0 on a point
            e = np.abs(t) * 2
            lim = long * 0.20 / (0.20 + 0.80 * e)
            p[hub & (r < lim)] = c0
            p[hub & (r < lim) & (t > 0)] = c1
        # a golden kerb, but not where the road comes in and the gangway leaves
        out = ~way.all[w]
        rim = k & dilate(out, 11)
        p[rim] = GOLD
        p[k & dilate(out, 14) & ~rim] = (150, 116, 60)
        p[rim & ((a * 96) % 1 < 0.09)] = (206, 158, 40)

    way.add(w, k, paint, (104, 110, 180))


def gangway(way, c, s):
    """One cell wide, with the plate on it."""
    part, inside, d, hw, q = field(c, s.w, s.h)

    def paint(a, m):
        a[m] = (214, 220, 232)
        a[m & (q % 24 < 3)] = (158, 168, 192)
        rim = m & (np.abs(d) > hw - 9)
        a[rim] = GOLD
        a[rim & (q % 26 < 12)] = (52, 54, 74)

    way.add(part, inside, paint, (112, 120, 156))


def carpet_road(way, c, s):
    """The king's carpet, all the way from the palace."""
    part, inside, d, hw, q = field(c, s.w, s.h)

    def paint(a, m):
        lane = (d > 0).astype(int)
        n = ((q + 24 * lane) // 48).astype(int)
        a[m] = (226, 220, 248)
        a[m & (n % 2 == 0)] = (210, 204, 240)
        a[m & ((q + 24 * lane) % 48 < 2)] = (178, 172, 220)
        kerb = m & (np.abs(d) > hw - 11)
        a[kerb] = GOLD
        a[kerb & (np.abs(d) < hw - 8)] = (150, 116, 60)
        a[kerb & (q % 24 < 2)] = (206, 158, 40)
        e = np.abs(d)
        for r, col in ((35, (0, 0, 0)), (34, (150, 24, 34)), (28, GOLD), (23, (186, 38, 46))):
            a[m & (e < r)] = col

    way.add(part, inside, paint, (112, 84, 160))


def round_mask(x0, y0, x1, y1, cx, cy, rx, ry):
    """The painted round place (pixels of a window in cells) over the cells
    of an ellipse: a little bigger, so that he stands well inside."""
    yy, xx = np.mgrid[y0 * C:y1 * C, x0 * C:x1 * C].astype(np.float32)
    k = zone_sky.EDGE + 0.06
    return ((xx / C - 0.5 - cx) / (rx + k)) ** 2 + ((yy / C - 0.5 - cy) / (ry + k)) ** 2 <= 1


def ground(way, c, m, s, moon):
    """The moon's plain, and the way to it."""
    part, inside, _, _, _ = field(c, s.w, s.h)
    k = np.zeros((s.h, s.w), bool)
    k[part] = inside
    x0, y0, x1, y1 = cells_window(m)
    w = np.s_[y0 * C:y1 * C, x0 * C:x1 * C]
    k[w] |= round_mask(x0, y0, x1, y1, *zone_sky.MOON)
    k[int(23.6 * C):int(29.4 * C), 90 * C:int(92.6 * C)] = True
    k = blur(k, 9) > 0.5
    x0 = int(c[0][0])
    w = np.s_[y0 * C:y1 * C, x0 * C:x1 * C]
    rng = np.random.default_rng(6)

    def paint(a, m):
        a[m] = (208, 208, 212)
        yy, xx = np.ogrid[0:m.shape[0], 0:m.shape[1]]
        ox, oy = moon[0] - x0 * C, moon[1] - y0 * C
        # dust in two tones
        n = noise(m.shape, 130, 9)
        a[m & (n > 0.60)] = (199, 199, 205)
        for _ in range(150):
            x, y = int(rng.integers(8, m.shape[1] - 8)), int(rng.integers(8, m.shape[0] - 8))
            if m[y, x] and m[y - 6, x - 6] and m[y + 6, x + 6]:
                a[y:y + 3, x:x + 4] = (180, 180, 188)
        # flat little craters: only a picture
        for x, y, r in ((-245, -40, 26), (210, -96, 20), (96, -190, 24), (-116, 196, 26), (232, 118, 28), (-60, -120, 15), (120, 100, 17), (-300, 70, 15), (40, 230, 14)):
            d = (xx - ox - x) ** 2 + ((yy - oy - y) * 1.25) ** 2
            a[(d < r * r) & m] = (186, 186, 194)
            a[(d < (r - 4) ** 2) & m] = (194, 194, 202)
        # somebody got off here, walked up to the hole, looked in, and ran
        im = Image.fromarray(np.zeros(m.shape, np.uint8))
        d = ImageDraw.Draw(im)
        for pts, step in (((79.9, 22.5), (81.3, 22.7), (82.2, 23.9), (82.5, 25.2)), 32), (((83.3, 25.0), (83.0, 23.4), (82.1, 22.0), (80.9, 21.4)), 58):
            c = np.array(spline([(x, y, 0) for x, y in pts], 0.02))[:, :2]
            c = (c + 0.5 - (x0, y0)) * C
            at = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
            for i, q in enumerate(np.arange(6, at[-1], step)):
                x, y = np.interp(q, at, c[:, 0]), np.interp(q, at, c[:, 1])
                u, v = np.interp(q + 3, at, c[:, 0]) - x, np.interp(q + 3, at, c[:, 1]) - y
                n = math.hypot(u, v) or 1
                u, v, side = u / n, v / n, 8 if i % 2 else -8
                for a0, a1, r in ((1, 9, 4.8), (-9, -7, 3.8)):                  # the sole and the heel
                    for k in range(5):
                        f = a0 + (a1 - a0) * k / 4
                        px, py = x + u * f - v * side, y + v * f + u * side
                        d.ellipse([px - r, py - r, px + r, py + r], fill=255)
        a[(np.asarray(im) > 0) & m] = (160, 160, 178)
        # what the six stars want to become, drawn in the dust
        im = Image.fromarray(np.zeros(m.shape, np.uint8))
        d = ImageDraw.Draw(im)
        ring = [((x + 0.5 - x0) * C, (y + 0.5 - y0) * C) for x, y in zone_sky.RING]
        for tri in (0, 1):
            for e in range(3):
                (ax, ay), (bx, by) = ring[tri + 2 * e], ring[(tri + 2 * e + 2) % 6]
                n = 26
                for i in range(1, n):
                    x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
                    if i % 2:
                        d.line([(x, y), (x + (bx - ax) / n, y + (by - ay) / n)], fill=255, width=5)
        a[(np.asarray(im) > 0) & m] = (150, 154, 184)
        for x, y in ring:
            d2 = (xx - x) ** 2 + (yy - y) ** 2
            a[(d2 < 37 ** 2) & m] = (228, 228, 230)
            a[(d2 < 33 ** 2) & m] = (120, 122, 150)
            a[(d2 < 30 ** 2) & m] = (54, 56, 96)

    way.add(w, k[w], paint)


def moon_disc(s, x, y, r):
    """The whole moon under the plain: grey highlands full of craters."""
    x0, x1, y0, y1 = int(x - r - 110), int(x + r + 110), int(y - r - 110), min(s.h, int(y + r + 110))
    yy, xx = np.ogrid[y0:y1, x0:x1]
    a = s.a[y0:y1, x0:x1]
    d = (xx - x) ** 2 + (yy - y) ** 2
    for q, col in ((100, (32, 30, 76)), (62, (46, 44, 96)), (28, (72, 70, 124))):
        a[d < (r + q) ** 2] = col
    rng = np.random.default_rng(12)
    stars_left = [(int(rng.integers(0, a.shape[1])), int(rng.integers(0, a.shape[0]))) for _ in range(40)]
    for u, v in stars_left:
        a[v:v + 2, u:u + 2] = (176, 188, 240)
    ball = d <= r * r
    a[(d <= (r + 3) ** 2)] = 0
    a[ball] = (140, 140, 160)
    away = ball & ((xx - x + 0.16 * r) ** 2 + (yy - y + 0.20 * r) ** 2 > r * r)
    a[ball & ((xx - x - 0.10 * r) ** 2 + (yy - y - 0.13 * r) ** 2 > r * r)] = (160, 160, 178)
    doors = [((u + 0.5) * C, (v + 0.75) * C) for u, v in zone_sky.CHOIR]        # somebody lives in these
    holes = [(cx, cy, 32) for cx, cy in doors]
    for _ in range(4000):
        q = 9 + 34 * rng.random() ** 2.2
        t, l = rng.random() * 2 * math.pi, math.sqrt(rng.random()) * (r - q * 0.6)
        cx, cy = x + math.cos(t) * l, y + math.sin(t) * l
        if any((cx - u) ** 2 + (cy - v) ** 2 < (q + w + 7) ** 2 for u, v, w in holes):
            continue
        holes.append((cx, cy, q))
    for cx, cy, q in holes[len(doors):]:
        e = (xx - cx) ** 2 + (yy - cy) ** 2
        a[ball & (e < q * q)] = (184, 184, 200)
        a[ball & (e < q * q) & ((xx - cx - q * 0.16) ** 2 + (yy - cy - q * 0.20) ** 2 < (q * 0.98) ** 2)] = (104, 104, 128)
        a[ball & ((xx - cx - q * 0.14) ** 2 + (yy - cy - q * 0.18) ** 2 < (q * 0.72) ** 2) & (e < (q - 1) ** 2)] = (120, 120, 142)
    a[away] *= 0.74
    for cx, cy in doors:
        for q, k, col in ((38, 17, 0), (36, 15, (196, 196, 208)), (30, 11, 0), (28, 9.5, (58, 56, 82))):
            a[ball & (((xx - cx) / q) ** 2 + ((yy - cy) / k) ** 2 < 1)] = col


def station(way, m, s, pads):
    """The deck of a space station."""
    x0, y0, x1, y1 = cells_window(m)
    k = smooth(m[y0:y1, x0:x1], 9)
    yy, xx = np.mgrid[y0 * C:y1 * C, x0 * C:x1 * C]
    for cx, cy, r in pads:
        k |= (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r

    def paint(a, k):
        a[k] = (214, 220, 232)
        two = (xx // 96 + yy // 96) % 2 == 0
        a[k & two] = (202, 209, 224)
        a[k & ((xx % 96 < 2) | (yy % 96 < 2))] = (158, 168, 192)
        for ox, oy in ((10, 10), (84, 10), (10, 84), (84, 84)):
            a[k & (np.abs(xx % 96 - ox) < 2) & (np.abs(yy % 96 - oy) < 2)] = (140, 150, 176)
        rim = k & dilate(~k, 9)
        a[rim] = (250, 206, 60)
        a[rim & ((xx + yy) % 36 < 16)] = (52, 54, 74)

    way.add(np.s_[y0 * C:y1 * C, x0 * C:x1 * C], k, paint, (112, 120, 156))


def round_place(way, m, s, cx, cy):
    """Where the crown lies: gold, marble, and a star in the middle."""
    x0, y0, x1, y1 = cells_window(m)
    k = round_mask(x0, y0, x1, y1, *zone_sky.THRONE)
    yy, xx = np.mgrid[y0 * C:y1 * C, x0 * C:x1 * C]
    u, v = xx - cx, (yy - cy) * 1.34
    r, w = np.hypot(u, v), np.arctan2(v, u)
    dx, dy = xx - cx, yy - cy
    e = np.hypot(dx, dy)

    def paint(a, k):
        a[k] = (252, 240, 206)
        ray = (np.floor(w / (math.pi / 12)).astype(int) % 2 == 0)
        a[k & ray] = (246, 222, 158)
        rim = k & dilate(~k, 14)
        a[rim] = GOLD
        a[k & dilate(~k, 17) & ~rim] = (150, 116, 60)
        a[rim & (np.floor(w / (math.pi / 28)).astype(int) % 2 == 0)] = (232, 176, 46)
        for q, col in ((62, (150, 116, 60)), (59, GOLD), (52, (150, 116, 60)), (50, (52, 74, 176))):
            a[k & (e < q)] = col
        for i in range(12):
            t = i * math.pi / 6
            a[k & (np.abs(dx - 41 * math.cos(t)) + np.abs(dy - 41 * math.sin(t)) < 4)] = (255, 250, 214)

    way.add(np.s_[y0 * C:y1 * C, x0 * C:x1 * C], k, paint, (150, 110, 60))


# ------------------------------------------------------------------ the night

def galaxy(s, cx, cy):
    """Two arms of light that wind into the throne's place."""
    n = noise((36 * 24, 44 * 24), 90, 21, 3)

    def f(x, y):
        u, v = x - cx, (y - cy) * 1.22
        r = np.hypot(u, v) + 0.01
        w = np.arctan2(v, u)
        q = n[:x.shape[0], :x.shape[1]]
        return 1.75 - r / 9.4 + 0.42 * np.cos(2 * (w + 2.0 * np.log(r)) - 0.6) * np.clip(r / 4, 0, 1) + 1.1 * (q - 0.5)

    haze(s, 82, 0, 120, 30, f, [(0.40, (30, 27, 74)), (0.66, (42, 35, 96)), (0.92, (60, 45, 122)), (1.22, (84, 58, 150)), (1.52, (116, 78, 178)), (1.80, (158, 108, 204))])


def milky_way(s):
    n = noise((36 * 24, 62 * 24), 80, 33, 3)

    def f(x, y):
        mid = 74 - y * 0.86 + 1.6 * np.sin(y / 4.4)
        q = n[:x.shape[0], :x.shape[1]]
        return 1 - np.abs(x - mid) / 7.5 + 1.0 * (q - 0.5)

    haze(s, 38, 0, 92, 36, f, [(0.30, (28, 25, 70)), (0.62, (36, 32, 86)), (0.90, (46, 40, 102))])
    stars(s, 900, 40, 86, lambda x, y: max(0, 1 - abs(x - 74 + y * 0.86) / 4), 11)


LION = dict(body=[(2.2, 2.4), (3.6, 1.3), (5.6, 1.5), (7.8, 1.4), (8.9, 2.3), (9.0, 4.2), (9.3, 6.3), (8.3, 6.3), (7.9, 4.5), (6.2, 4.2), (4.7, 4.5), (4.6, 6.3), (3.6, 6.3), (3.3, 4.4)],
            discs=[(10.4, 0.2, 0.5)], mane=(2.4, 1.95, 1.95), face=[(2.2, 2.1, 1.12), (1.15, 2.55, 0.66)], tail=[(8.7, 1.9), (9.7, 2.0), (10.1, 1.1), (10.4, 0.3)],
            stars=[(0.4, 2.6), (1.5, 0.5), (3.2, 0.4), (4.0, 2.2), (3.4, 4.1), (4.1, 6.1), (6.3, 1.6), (8.5, 1.7), (8.4, 4.2), (8.8, 6.1), (10.4, 0.2)],
            lines=[(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (4, 5), (3, 6), (6, 7), (7, 8), (8, 9), (7, 10), (4, 8)])
HARP = dict(body=[(0.2, 0.0), (0.9, 0.1), (1.8, 1.0), (2.8, 0.5), (3.9, 0.9), (4.0, 1.6), (0.9, 5.3), (0.0, 5.3)], discs=[], tail=[],
            stars=[(0.4, 0.2), (1.8, 1.1), (3.8, 1.1), (0.4, 5.1)], lines=[(0, 1), (1, 2), (2, 3), (3, 0)],
            strings=[((1.0, 0.9), (1.0, 4.4)), ((1.6, 1.4), (1.6, 3.7)), ((2.2, 1.3), (2.2, 3.0)), ((2.8, 1.1), (2.8, 2.3))])


def constellation(s, fig, x, y, k=1.0, flip=False):
    """A figure hardly brighter than the night, and the stars that made
    somebody think of it."""
    P = lambda q: ((x + (-q[0] if flip else q[0]) * k + 0.5) * C, (y + q[1] * k + 0.5) * C)
    round_ = fig["discs"] + ([fig["mane"]] if "mane" in fig else [])
    pts = [P(q) for q in fig["body"]] + [P((a + r, b + r)) for a, b, r in round_] + [P((a - r, b - r)) for a, b, r in round_]
    x0, y0 = int(min(q[0] for q in pts)) - 30, int(min(q[1] for q in pts)) - 30
    x1, y1 = int(max(q[0] for q in pts)) + 30, int(max(q[1] for q in pts)) + 30
    Q = lambda q: (P(q)[0] - x0, P(q)[1] - y0)
    p = Pic(x1 - x0, y1 - y0)
    ink = (42, 42, 104)
    p.poly([Q(q) for q in fig["body"]], ink, None)
    for a, b, r in fig["discs"]:
        u, v = Q((a, b))
        p.disc(u, v, r * k * C, ink, None)
    if fig["tail"]:
        p.line([Q(q) for q in fig["tail"]], ink, 12)
    if "mane" in fig:
        a, b, r = fig["mane"]
        u, v = Q((a, b))
        p.poly(star_points(u, v, r * k * C, r * k * C * 0.80, 15), (58, 56, 130), None)
        for a, b, r in fig["face"]:
            u, v = Q((a, b))
            p.disc(u, v, r * k * C, ink, None)
        u, v = Q((2.0, 1.75))
        p.d.arc([u - 9, v - 6, u + 9, v + 8], 200, 340, fill=(112, 122, 190), width=3)
    for a, b in fig.get("strings", ()):
        p.line([Q(a), Q(b)], (66, 68, 138), 2)
    s.paste(p, (x0 + x1) / 2, (y0 + y1) / 2)
    p = Pic(x1 - x0, y1 - y0)
    for a, b in fig["lines"]:
        p.line([Q(fig["stars"][a]), Q(fig["stars"][b])], (112, 122, 190), 2)
    for i, q in enumerate(fig["stars"]):
        u, v = Q(q)
        r = 13 if i % 3 == 0 else 10
        p.disc(u, v, r * 0.6, (66, 68, 138), None)
        p.poly(star_points(u, v, r, r * 0.3), (255, 250, 220), None)
    s.paste(p, (x0 + x1) / 2, (y0 + y1) / 2)


def ladder(s, x0, y0, x1, y1):
    """Set up on the earth, and its top reached to heaven."""
    a, b = np.array([(x0 + 0.5) * C, (y0 + 0.5) * C]), np.array([(x1 + 0.5) * C, (y1 + 0.5) * C])
    n = b - a
    ln = np.hypot(*n)
    n = n / ln
    side = np.array([-n[1], n[0]])
    x, y = min(a[0], b[0]) - 80, min(a[1], b[1]) - 80
    p = Pic(int(abs(b[0] - a[0]) + 160), int(abs(b[1] - a[1]) + 160))
    o = np.array([x, y])
    glow, wood = (255, 226, 130, 46), (255, 232, 160)
    q = [a + side * 44 - o, b + side * 30 - o, b - side * 30 - o, a - side * 44 - o]
    p.poly([tuple(v) for v in q], glow, None)
    for col, w in ((BLACK, 9), (wood, 7)):
        t = 14
        while t < ln:
            k = 26 - 10 * t / ln
            c = a + n * t - o
            p.line([tuple(c - side * k), tuple(c + side * k)], col, w - 2)
            t += 27
        for k in (-1, 1):
            p.line([tuple(a + side * 26 * k - o), tuple(b + side * 16 * k - o)], col, w)
    s.paste(p, x + p.w / 2, y + p.h / 2)


def cable(s, pts):
    """What a wire of the game runs in, across the empty sky."""
    q = [((x + 0.5) * C, (y + 0.5) * C) for x, y in pts]
    x0, y0 = min(v[0] for v in q) - 30, min(v[1] for v in q) - 30
    p = Pic(int(max(v[0] for v in q) - x0 + 30), int(max(v[1] for v in q) - y0 + 30))
    q = [(a - x0, b - y0) for a, b in q]
    for col, w in ((BLACK, 21), ((132, 140, 184), 19), ((92, 98, 146), 13)):
        p.line(q, col, w)
        for a, b in q[1:-1]:
            p.disc(a, b, (w + 5) / 2, col, None)
    s.paste(p, x0 + p.w / 2, y0 + p.h / 2)


def trail(s, way, a, b, color, bend=0.0):
    """Star dust between two portals: these two belong together."""
    c = np.array(COLORS[color], float)
    (x0, y0), (x1, y1) = [((x + 0.5) * C, (y + 0.5) * C) for x, y in (a, b)]
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(ln / 17))
    for i in range(n + 1):
        t = i / n
        k = 4 * t * (1 - t) * bend * C
        x, y = x0 + (x1 - x0) * t - (y1 - y0) / ln * k, y0 + (y1 - y0) * t + (x1 - x0) / ln * k
        if min(math.hypot(x - x0, y - y0), math.hypot(x - x1, y - y1)) < 62:
            continue
        r = 5 if i % 2 else 3
        p = Pic(20, 20)
        p.poly(star_points(10, 10, r + 3, r * 0.6), tuple(int(v) for v in c + (255 - c) * (0.45 if i % 2 else 0.1)), None)
        s.paste(p, x, y)


def post(s, x, y, c):
    """Holds the end of a gate."""
    p = Pic(52, 58)
    p.box(5, 14, 46, 54, (96, 102, 146)).box(5, 6, 46, 44, (176, 184, 216)).box(11, 11, 40, 39, (138, 146, 190))
    p.disc(26, 25, 9, shade(c, 0.7)).disc(25, 24, 6, c, None).disc(23, 22, 2, (255, 255, 255), None)
    s.cell(p, x, y)


def sparkles(s, way, n, seed, x1):
    """The rainbow glitters."""
    rng = np.random.default_rng(seed)
    left = n
    while left:
        x, y = int(rng.integers(3 * C, x1 * C)), int(rng.integers(20, s.h - 20))
        if not way[y, x] or not (way[y - 14, x] and way[y + 14, x]) or min(s.a[y, x]) > 200:
            continue
        r = 5 + rng.random() * 6
        p = Pic(26, 26)
        p.poly(star_points(13, 13, r, r * 0.26), (255, 255, 255), None)
        s.paste(p, x, y)
        left -= 1


# ------------------------------------------------------------- the whole picture

def paint():
    z = zone_sky.build()
    s = Scenery(z, SKY)
    rng = np.random.default_rng(8)
    way = Way(s)
    sky(s)
    milky_way(s)
    galaxy(s, 101, 9)
    stars(s, 2300)

    # ---- far away, on the day's side
    for x, y, w, k in ((3.4, 3.6, 5.2, 0.8), (2.6, 9.4, 3.0, 0.65), (14.3, 21.6, 3.4, 0.6), (26.6, 2.6, 4.6, 0.45), (23.6, 11.4, 3.2, 0.45),
                       (28.6, 25.4, 3.6, 0.4), (37.8, 27.4, 5.4, 0.34), (35.6, 34.6, 6.0, 0.3), (42.4, 21.0, 4.4, 0.26), (39.2, 16.6, 3.4, 0.24), (24.6, 21.8, 4.0, 0.4)):
        far_cloud(s, x, y, w, k)
    bank(s, 2.6, 22, 31.3, (196, 216, 240), 3)
    s.cell(babel(), 4.6, 26.6)
    s.cell(ark(), 11.6, 26.6)
    bank(s, 0.9, 20.5, 31.6, (222, 232, 248), 4)
    bank(s, 2.4, 17.5, 33.8, (240, 245, 253), 5)
    s.cell(sun(), 25.4, 16.2)
    ladder(s, 43.2, 33.0, 47.6, 18.4)
    far_cloud(s, 48.4, 19.3, 5.4, 0.62)
    s.cell(jacob(), 42.7, 33.6)

    # ---- the night's side
    s.cell(planet(50, (240, 150, 96), [(-0.45, 0.24, (250, 184, 124)), (0.12, 0.3, (214, 112, 82))], ring=[(250, 214, 150), (214, 160, 130)], tilt=-16), 39.4, 13.0)
    constellation(s, HARP, 65.0, 0.8, 0.95)
    constellation(s, LION, 69.9, 9.65, 0.67)
    s.cell(prince(), 64.6, 24.0)
    for x, y, w, h in ((52.6, 32.0, 90, 60), (68.0, 33.6, 120, 70), (74.2, 32.6, 70, 48), (88.6, 5.5, 210, 84), (115.4, 5.6, 270, 92)):
        s.cell(rock(rng, w, h), x, y)
    mx, my = 84.5 * C, 27.0 * C
    moon_disc(s, mx, my, 8.55 * C)
    s.cell(lander(), 78.1, 20.5)
    s.cell(flag(), 89.4, 20.4)
    s.cell(mouse(), 78.2, 32.3)
    s.cell(earth(74), 95.4, 20.4)
    s.cell(planet(100, (236, 196, 130), [(-0.55, 0.22, (246, 218, 160)), (-0.1, 0.26, (214, 160, 100)), (0.4, 0.2, (246, 218, 160))],
                  ring=[(230, 206, 170), (190, 160, 140), (240, 224, 196)]), 110.4, 30.4)
    s.cell(planet(66, (222, 110, 84), spots=[(-0.4, -0.3, 0.2, (198, 88, 70)), (0.2, 0.1, 0.28, (198, 88, 70)), (-0.1, 0.6, 0.14, (198, 88, 70)), (0.45, -0.5, 0.12, (198, 88, 70))]), 88.0, 13.6)
    s.cell(planet(40, (96, 200, 190), [(-0.3, 0.3, (140, 224, 206)), (0.35, 0.26, (64, 164, 170))], ring=[(250, 214, 120)]), 115.2, 14.6)
    s.cell(mast(), 69.5, 22.6)

    # ---- the way
    pads = {(x, y): ((x + 0.5) * C, (y + 0.5) * C, 54) for x, y in z.notes["pads"]}
    near = lambda m: [q for (x, y), q in pads.items() if m[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any()]
    isles = [(n, m, i) for i, (n, m) in enumerate(z.notes["isles"])]
    roads = dict(rainbow=[])
    for name, c in z.notes["roads"]:
        roads.setdefault(name, []).append(c)
    for name, m, i in isles:
        if name == "bay":
            cloud(way, m, DAY if np.nonzero(m)[1].min() < 20 else DUSK, i, under=z.g == FLOOR)
    for c in roads["rainbow"]:
        rainbow(way, c, s)
    gangway(way, roads["gangway"][0], s)
    star_road(way, roads["stars"][0], s)
    for name, m, i in isles:
        if name == "cloud":
            cloud(way, m, DAY if np.nonzero(m)[1].min() < 18 else DUSK, i)
        elif name == "isle":
            cloud(way, m, MOONLIT, i, near(m))
        elif name in ("plaza", "balcony"):
            plaza(way, m, s, getattr(zone_sky, name.upper()))
        elif name == "deck":
            station(way, m, s, near(m))
        elif name == "moon":
            ground(way, roads["moonway"][0], m, s, (mx, my))
        elif name == "throne":
            round_place(way, m, s, 101.5 * C, 9.5 * C)
    carpet_road(way, roads["galaxy"][0], s)
    # a little cloud under the portals at the ends of the roads
    for q in ((37, 8), (65, 28)):
        m = np.zeros((z.h, z.w), bool)
        m[q[1], q[0]] = True
        cloud(way, m, MOONLIT, q[0], [pads[q]])
    for w in z.things:
        w = w.split()
        if w[0] == "wire":
            cable(s, [tuple(int(v) for v in q.split(",")) for q in w[2:]])
    pairs = {}
    for w in z.things:
        w = w.split()
        if w[0] == "portal":
            pairs.setdefault(w[1], []).append((int(w[2]), int(w[3])))
    for c, (a, b) in pairs.items():
        trail(s, way.all, a, b, c)
    way.draw()
    sparkles(s, way.all, 26, 2, 36)

    # ---- on it and close to it
    for (x, y) in pads:
        c = next(k for k, v in pairs.items() if (x, y) in v)
        px, py = (x + 0.5) * C, (y + 0.5) * C
        yy, xx = np.ogrid[int(py - 60):int(py + 60), int(px - 60):int(px + 60)]
        d = np.hypot(xx - px, yy - py)
        a = s.a[int(py - 60):int(py + 60), int(px - 60):int(px + 60)]
        a[(d < 50) & (d > 40)] = shade(COLORS[c], 0.62)
    p = Pic(170, 120)
    p.oval(6, 8, 163, 112, (196, 196, 204)).oval(16, 18, 153, 104, (120, 120, 142)).oval(26, 28, 143, 100, (52, 50, 76))
    s.paste(p, mx, my)
    for x, y, c in ((61, 9.9, "green"), (61, 14.1, "green"), (71, 24.9, "blue"), (71, 29.1, "blue"), (92, 22.9, "white"), (92, 29.1, "white")):
        post(s, x, y, COLORS[c])
    s.cell(viewer(), 86.5, 8.35)
    s.cell(throne(), 101, 6.66)
    s.cell(lion(), 98.0, 6.7)
    s.cell(lion(True), 104.0, 6.7)
    return s


def sheet(out):
    pics = [(k, f()) for k, f in PROPS.items()]
    x = y = row = 0
    place = []
    for name, p in pics:
        w, h = p.im.size
        if x + w > 1880:
            x, y, row = 0, y + row + 8, 0
        place.append((p.im, x, y))
        x += w + 8
        row = max(row, h)
    im = Image.new("RGBA", (1880, y + row), (70, 64, 130, 255))
    for p, px, py in place:
        im.alpha_composite(p, (px, py))
    im.convert("RGB").save(out)
    print(im.size)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        sheet(sys.argv[1])                  # only the props, to look at
    else:
        paint().save()
