"""What moves in the sky zone: balloons, birds, a kite, lanterns, things in
orbit, comets, Elijah's chariot, fireworks. Side views where a thing is only
known from the side. A decor with more frames than there are pictures is
away in between: that is how the shooting stars come and go."""
import math

import numpy as np
from PIL import Image, ImageDraw

from sprites import BLACK, Pic, shade, star_points

WHITE = (250, 250, 252)
GOLD = (250, 206, 60)


def masked(im, mask):
    """[im] where [mask] (an image of mode L) is set."""
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


def glass(p, x, y, r):
    """A round helmet over what is drawn already: one sees through it."""
    q = Pic(p.w, p.h)
    q.d.ellipse([x - r, y - r, x + r, y + r], fill=(176, 216, 255, 84))
    p.paste(q, 0, 0)
    p.d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], outline=BLACK)
    p.d.ellipse([x - r, y - r, x + r, y + r], outline=(222, 238, 255, 255), width=2)
    k = r - 5
    p.d.arc([x - k, y - k, x + k, y + k], 192, 246, fill=WHITE, width=max(2, r // 7))


# ------------------------------------------------------------------- balloons

def balloon(a, b, band, rider=None):
    """A hot-air balloon with gores in two colours and a band."""
    w, h = 116, 168
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([6, 4, 108, 104], fill=255)
    d.polygon([(11, 70), (103, 70), (72, 122), (42, 122)], fill=255)
    q = Pic(w, h)
    q.d.rectangle([0, 0, w, h], fill=a)
    for k, c in ((38, b), (22, a), (8, b)):
        q.d.ellipse([57 - k, -8, 57 + k, 118], fill=c)
    q.d.rectangle([0, 112, w, h], fill=shade(a, 0.8))
    # a band with stars around the middle
    q.d.polygon([(0, 52), (57, 60), (w, 52), (w, 74), (57, 82), (0, 74)], fill=band)
    for x, y in ((18, 65), (38, 69), (57, 71), (76, 69), (96, 65)):
        q.d.polygon(star_points(x, y, 6, 2.6, 5), fill=GOLD if band != GOLD else WHITE)
    q.d.arc([15, 12, 80, 90], 185, 245, fill=shade(a, 1.75), width=5)
    p = Pic(w, h)
    p.paste(masked(q.im, m), 0, 0)
    p.outline()
    for x0, x1 in ((43, 47), (71, 67), (57, 57)):
        p.line([(x0, 122), (x1, 143)], (60, 44, 34))
    if rider == "sheep":
        p.disc(57, 136, 8, WHITE)
        p.oval(52, 131, 62, 143, (90, 80, 84))
        p.dot(55, 136, WHITE).dot(59, 136, WHITE)
        p.oval(46, 131, 52, 135, (70, 62, 66)).oval(62, 131, 68, 135, (70, 62, 66))
    p.poly([(44, 142), (70, 142), (67, 160), (47, 160)], (176, 122, 66))
    for y in (147, 152, 157):
        p.line([(46, y), (68, y)], (140, 92, 48))
    for x in (51, 57, 63):
        p.line([(x, 143), (x, 159)], (140, 92, 48))
    p.box(42, 140, 72, 144, (206, 150, 84))
    return p


# ---------------------------------------------------------------------- birds

def goose(f, c=(236, 238, 244), tip=(120, 124, 140)):
    """From above, flying to the right; [f] 0..3 is the beat of its wings."""
    p = Pic(40, 44)
    s = [18, 14, 9, 14][f]
    back = [0, 3, 6, 3][f]
    for k in (-1, 1):
        p.poly([(24, 21 + 2 * k), (22 - back, 21 + s * k), (17 - back, 21 + s * k), (14, 21 + 2 * k)], c)
        p.poly([(22 - back, 21 + s * k), (17 - back, 21 + s * k), (17 - back * 0.6, 21 + (s - 5) * k), (22 - back * 0.6, 21 + (s - 5) * k)], tip)
    p.oval(8, 17, 29, 25, c)
    p.poly([(8, 21), (2, 17), (2, 25)], tip)
    p.oval(27, 18, 35, 24, c)
    p.poly([(34, 20), (39, 21), (34, 22)], (244, 160, 40))
    p.dot(31, 20, BLACK).dot(31, 22, BLACK)
    return p


def flock(f):
    """Five geese on their way, in a wedge."""
    p = Pic(150, 150)
    for i, (x, y) in enumerate(((108, 53), (72, 28), (72, 78), (36, 3), (36, 103))):
        p.paste(goose((f + i) % 4), x, y)
    return p


def dove(f):
    """Noah's dove, from the side, with the olive leaf."""
    p = Pic(72, 64)
    y = [6, 14, 40, 14][f]
    p.poly([(20, 30), (4, 22), (2, 30), (6, 38)], WHITE)                       # tail
    p.poly([(30, 30), (24, y), (34, y + 3), (44, 30)], (226, 232, 244))         # far wing
    p.oval(14, 22, 48, 42, WHITE)
    p.disc(50, 24, 8, WHITE)
    p.poly([(57, 22), (64, 25), (57, 27)], (244, 160, 40))
    p.dot(52, 22, BLACK).dot(53, 22, BLACK)
    p.poly([(24, 32), (12, y + 4 if f != 2 else y + 8), (24, y + 2 if f != 2 else y + 12), (42, 30)], WHITE)   # near wing
    p.line([(62, 25), (70, 34)], (96, 70, 40))
    for x, yy in ((64, 30), (68, 27), (69, 35), (65, 36)):
        p.oval(x - 3, yy - 2, x + 3, yy + 2, (76, 160, 70))
    return p


def kite(f):
    p = Pic(96, 170)
    tail = [(48, 92), (44 + 4 * f, 104), (54 - 4 * f, 118), (44 + 4 * f, 132), (52 - 3 * f, 146), (47, 160)]
    p.line(tail, (70, 60, 90), 2)
    for (x, y), c in zip(tail[1:], ((228, 60, 60), (250, 210, 60), (70, 170, 90), (60, 110, 220), (228, 60, 60))):
        p.poly([(x, y), (x - 9, y - 5), (x - 9, y + 5)], c).poly([(x, y), (x + 9, y - 5), (x + 9, y + 5)], c)
    p.poly([(48, 3), (84, 38), (48, 92), (12, 38)], (244, 90, 70))
    p.poly([(48, 3), (84, 38), (48, 38)], (250, 214, 70), None).poly([(48, 92), (12, 38), (48, 38)], (70, 140, 230), None)
    p.line([(48, 3), (48, 92)], BLACK).line([(12, 38), (84, 38)], BLACK).line([(48, 3), (84, 38), (48, 92), (12, 38), (48, 3)], BLACK)
    # a face: it enjoys the wind
    p.disc(38, 46, 4, WHITE).disc(58, 46, 4, WHITE).dot(39, 46, BLACK).dot(59, 46, BLACK)
    p.d.arc([40, 50, 56, 64], 10, 170, fill=BLACK, width=2)
    return p


def lantern(f):
    """A paper lantern with a light in it."""
    p = Pic(64, 80)
    p.disc(31, 40, 30, (255, 190, 90, 40), None).disc(31, 40, 24, (255, 190, 90, 60), None)
    p.poly([(16, 18), (46, 18), (49, 42), (42, 60), (20, 60), (13, 42)], (244, 130, 50))
    p.poly([(23, 22), (39, 22), (41, 42), (37, 57), (25, 57), (21, 42)], (252, 178, 70), None)
    p.oval(24, 40 - 2 * f, 38, 58, (255, 236, 150), None)
    p.line([(24, 19), (21, 42), (25, 59)], (206, 96, 36)).line([(38, 19), (41, 42), (37, 59)], (206, 96, 36))
    p.box(19, 15, 43, 19, (160, 70, 30)).box(20, 58, 42, 62, (160, 70, 30))
    return p


def angel(f):
    """One of Jacob's: up the ladder and down again."""
    p = Pic(76, 72)
    y = -5 if f else 0
    for k in (-1, 1):
        w = [(36 + 6 * k, 34), (36 + 26 * k, 18 + 2.2 * y), (36 + 33 * k, 26 + 1.6 * y), (36 + 28 * k, 38 + y), (36 + 20 * k, 42), (36 + 8 * k, 46)]
        p.poly(w, (250, 250, 255)).line([(36 + 27 * k, 27 + 1.6 * y), (36 + 10 * k, 38)], (200, 208, 236))
    p.poly([(29, 34), (43, 34), (50, 66), (22, 66)], (255, 246, 214)).line([(36, 40), (36, 65)], (226, 206, 150))
    p.line([(30, 38), (26, 50)], (232, 186, 144), 4).line([(42, 38), (46, 50)], (232, 186, 144), 4)
    p.disc(36, 26, 9, (232, 186, 144))
    p.d.pieslice([27, 16, 45, 34], 180, 360, fill=(150, 94, 52), outline=BLACK)
    p.dot(33, 27, BLACK).dot(39, 27, BLACK)
    p.d.ellipse([26, 7, 46, 14], outline=GOLD, width=3)
    return p


# ---------------------------------------------------------------- in orbit

def space_sheep(f):
    """Lost, and quite happy."""
    p = Pic(92, 104)
    leg = (70, 64, 72)
    k = 2 * f
    for x, y, dx in ((26, 60, -8 - k), (62, 60, 8 + k), (30, 76, -6 + k), (58, 76, 6 - k)):
        p.poly([(x - 4, y - 4), (x + 4, y - 4), (x + 4 + dx, y + 16), (x - 4 + dx, y + 16)], leg)
        p.oval(x - 6 + dx, y + 12, x + 6 + dx, y + 21, (214, 218, 230))
    q = Pic(92, 104)
    for x, y, r in ((44, 58, 20), (28, 52, 11), (60, 52, 11), (26, 66, 10), (62, 66, 10), (36, 76, 10), (52, 76, 10), (44, 44, 12)):
        q.d.ellipse([x - r, y - r, x + r, y + r], fill=(248, 246, 240))
    q.outline()
    for x, y in ((34, 56), (54, 54), (44, 66), (32, 70), (56, 70)):
        q.d.arc([x - 6, y - 4, x + 6, y + 6], 200, 340, fill=(190, 186, 178), width=2)
    p.paste(q, 0, 0)
    p.box(22, 60, 66, 66, (224, 60, 49)).box(38, 57, 50, 69, GOLD)              # the belt of its suit
    p.oval(24, 20, 33, 28, (98, 86, 92)).oval(55, 20, 64, 28, (98, 86, 92))
    p.oval(32, 12, 56, 42, (124, 108, 114))
    p.d.ellipse([33, 8, 55, 20], fill=(248, 246, 240))
    p.disc(38, 26, 4, WHITE).disc(50, 26, 4, WHITE)
    p.dot(38, 27, BLACK).dot(39, 27, BLACK).dot(49, 27, BLACK).dot(50, 27, BLACK)
    p.d.arc([38, 28, 50, 38], 20, 160, fill=(240, 200, 200), width=1)
    glass(p, 44, 25, 22)
    p.line([(64, 40), (76, 26)], (214, 218, 230), 2).disc(78, 24, 3, (240, 80, 70))
    return p


def satellite():
    """Two panels, a dish, and a harp for an aerial."""
    p = Pic(150, 80)
    for x in (4, 100):
        p.box(x, 22, x + 45, 54, (46, 84, 178))
        for i in range(1, 4):
            p.line([(x + i * 11, 23), (x + i * 11, 53)], (120, 160, 236))
        p.line([(x + 1, 38), (x + 44, 38)], (120, 160, 236))
        p.line([(x + 2, 24), (x + 12, 24)], (190, 214, 255))
    p.box(49, 35, 100, 41, (190, 194, 206))
    p.box(58, 22, 91, 56, (236, 196, 80)).box(62, 26, 87, 40, (250, 224, 130)).box(66, 45, 72, 51, (120, 124, 140)).box(77, 45, 83, 51, (224, 60, 49))
    p.poly([(60, 60), (89, 60), (82, 70), (67, 70)], (220, 224, 234)).line([(74, 70), (74, 77)], (220, 224, 234), 2).disc(74, 76, 2, (240, 80, 70))
    p.line([(70, 21), (66, 4), (74, 3), (86, 8), (71, 21)], GOLD, 2)
    for x in (71, 75, 79):
        p.line([(x, 7), (x, 18 - (x - 71))], (255, 240, 190))
    return p


def rocket(f):
    p = Pic(84, 176)
    # the flame
    k = [0, 10, 4][f]
    p.poly([(28, 122), (42, 158 + k), (56, 122)], (250, 140, 40))
    p.poly([(33, 122), (42, 142 + k), (51, 122)], (255, 232, 120), None)
    p.poly([(22, 86), (4, 118), (8, 128), (24, 118)], (214, 60, 50)).poly([(62, 86), (80, 118), (76, 128), (60, 118)], (214, 60, 50))
    p.poly([(42, 4), (54, 24), (62, 56), (62, 96), (56, 122), (28, 122), (22, 96), (22, 56), (30, 24)], (240, 242, 248))
    p.poly([(42, 4), (54, 24), (58, 38), (26, 38), (30, 24)], (214, 60, 50))
    p.poly([(52, 40), (62, 56), (62, 96), (56, 121), (49, 121), (54, 90)], (200, 206, 222), None)
    p.disc(42, 60, 11, (120, 124, 140)).disc(42, 60, 8, (120, 196, 244))
    p.oval(38, 56, 46, 67, (94, 84, 90)).oval(35, 55, 39, 59, (70, 62, 66)).oval(45, 55, 49, 59, (70, 62, 66))    # guess who flies it
    p.dot(41, 60, WHITE).dot(44, 60, WHITE)
    p.box(22, 88, 62, 94, (47, 107, 224)).box(28, 116, 56, 123, (120, 124, 140))
    p.poly([(39, 98), (45, 98), (46, 126), (38, 126)], (214, 60, 50))
    return p


def comet(f, c=(190, 226, 255)):
    """Flies to the lower left; the tail flickers."""
    p = Pic(190, 110)
    rng = np.random.default_rng(3 + f)
    head = (34, 78)
    for i, (r, col, reach) in enumerate(((17, (70, 92, 190), 1.0), (12, (112, 150, 230), 0.8), (7, c, 0.58))):
        for a, l in ((-0.50, 0.80), (-0.36, 1.0), (-0.22, 0.86)):
            l = l * reach * (140 + 16 * rng.random())
            x, y = head[0] + math.cos(a) * l, head[1] + math.sin(a) * l
            nx, ny = -math.sin(a) * r * 0.8, math.cos(a) * r * 0.8
            p.poly([(head[0] + nx, head[1] + ny), (x, y), (head[0] - nx, head[1] - ny)], col, None)
    p.disc(head[0], head[1], 17, (112, 150, 230), None).disc(head[0], head[1], 13, c, None).disc(head[0] - 2, head[1] + 2, 8, (255, 255, 255), None)
    return p


def meteor(f):
    """Four pictures of a star falling to the lower left."""
    p = Pic(200, 120)
    a, b = [(0.0, 0.30), (0.12, 0.62), (0.45, 0.95), (0.80, 1.0)][f]
    x0, y0, x1, y1 = 192, 8, 10, 108
    f2 = lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
    p.line([f2(a), f2(b)], (150, 170, 240), 5).line([f2((a + b) / 2), f2(b)], (255, 255, 255), 3)
    if f < 3:
        x, y = f2(b)
        p.poly(star_points(x, y, 9, 3), (255, 250, 210), None)
    return p


def twinkle(size, c, f):
    """A star that swells and shrinks."""
    p = Pic(40, 40)
    r = [0.55, 0.8, 1.0, 0.8][f] * size
    if f == 2:
        p.disc(19, 19, r * 0.55, (*c, 60), None)
    p.poly(star_points(19.5, 19.5, r, r * 0.22), c, None)
    p.disc(19, 19, max(1, r * 0.16), (255, 255, 255), None)
    return p


def chariot(f):
    """Elijah on his way up, with horses of fire. (He is a bit early.)"""
    p = Pic(236, 120)
    fire, hot = (246, 120, 36), (255, 214, 90)
    k = [0, 1, 2][f]
    # fire behind the wheels
    for i, y in enumerate((66, 80, 94)):
        x = 62 - 9 * ((i + k) % 3)
        p.poly([(x + 44, y - 9), (x - 44, y - 2), (x + 44, y + 9)], fire, None)
        p.poly([(x + 44, y - 5), (x - 14, y), (x + 44, y + 5)], hot, None)
    # two horses
    for x, y, s in ((136, 40, 1), (150, 52, 0)):
        c = (238, 96, 40) if s else (250, 140, 50)
        up = [0, 5, 10][k] if s else [10, 5, 0][k]
        for lx, t in ((10, -up), (18, up - 6), (44, up - 6), (52, 8 - up)):
            p.line([(x + lx, y + 26), (x + lx + t, y + 48)], shade(c, 0.8), 5)
        p.oval(x, y + 6, x + 58, y + 32, c)
        p.poly([(x + 44, y + 14), (x + 60, y - 14), (x + 72, y - 8), (x + 60, y + 24)], c)
        p.poly([(x + 58, y - 16), (x + 82, y - 8), (x + 80, y), (x + 60, y - 4)], c)
        p.poly([(x + 58, y - 16), (x + 44, y - 22 + k), (x + 48, y - 10), (x + 34, y - 8 + k), (x + 44, y + 2), (x + 36, y + 8), (x + 52, y + 8)], hot, None)   # mane
        p.poly([(x + 2, y + 16), (x - 22, y + 4 + 3 * k), (x - 6, y + 20)], hot, None)
        p.dot(x + 68, y - 9, BLACK).dot(x + 69, y - 9, BLACK)
    # the car, and the old man in it
    p.line([(118, 76), (152, 68)], (120, 66, 30), 3)
    p.poly([(78, 46), (84, 86), (120, 86), (122, 58), (106, 66), (92, 62)], (206, 60, 44)).line([(80, 50), (86, 84)], GOLD, 2)
    p.poly([(88, 62), (90, 34), (108, 34), (110, 66)], (232, 226, 210))
    p.disc(99, 24, 9, (232, 188, 146))
    p.poly([(91, 27), (107, 27), (103, 48), (95, 48)], (240, 240, 244))         # the beard
    p.d.pieslice([90, 13, 108, 31], 180, 360, fill=(240, 240, 244), outline=BLACK)
    p.dot(97, 23, BLACK).dot(102, 23, BLACK)
    p.line([(107, 44), (132, 56)], (232, 226, 210), 4)
    p.disc(98, 90, 15, None, BLACK).disc(98, 90, 14, GOLD).disc(98, 90, 10, (0, 0, 0, 0), BLACK)
    a0 = [0, 0.26, 0.52][f]
    for i in range(3):
        a = a0 + i * math.pi / 3
        p.line([(98 - 11 * math.cos(a), 90 - 11 * math.sin(a)), (98 + 11 * math.cos(a), 90 + 11 * math.sin(a))], GOLD, 2)
    p.disc(98, 90, 3, GOLD)
    return p


def alien(f):
    """Looks out of his crater, blinks, and is gone again."""
    p = Pic(72, 60)
    y = [18, 4, 4, 4][f]
    g = (120, 206, 110)
    q = Pic(72, 60)
    q.line([(27, y + 10), (21, y + 1)], BLACK, 3).line([(45, y + 10), (51, y + 1)], BLACK, 3)
    q.disc(21, y + 2, 3, (250, 214, 70)).disc(51, y + 2, 3, (250, 214, 70))
    q.oval(18, y + 6, 54, y + 46, g)
    if f != 2:
        q.disc(29, y + 22, 7, WHITE).disc(44, y + 22, 7, WHITE)
        dx = 2 if f == 1 else -2
        q.disc(29 + dx, y + 23, 3, BLACK, None).disc(44 + dx, y + 23, 3, BLACK, None)
    else:
        q.line([(22, y + 22), (36, y + 22)], shade(g, 0.55), 2).line([(38, y + 22), (52, y + 22)], shade(g, 0.55), 2)
    q.d.arc([28, y + 24, 45, y + 38], 25, 155, fill=(40, 90, 40), width=2)
    # only what is above the crater's rim
    m = Image.new("L", (72, 60), 0)
    ImageDraw.Draw(m).rectangle([0, 0, 72, 40], fill=255)
    ImageDraw.Draw(m).ellipse([6, 30, 66, 54], fill=255)
    p.paste(masked(q.im, m), 0, 0)
    return p


def hail(f):
    """One of his family, out of another hole, with both arms in the air."""
    p = Pic(72, 60)
    y = [3, 7][f]
    g = (120, 206, 110)
    q = Pic(72, 60)
    for d in (-1, 1):
        x = 36 + d * 16
        hx, hy = (36 + d * 28, 8) if f == 0 else (36 + d * 31, 21)
        q.line([(x, 40), (36 + d * 25, 30), (hx, hy)], BLACK, 9).line([(x, 40), (36 + d * 25, 30), (hx, hy)], shade(g, 0.86), 6)
        q.disc(hx, hy, 5, g)
        q.line([(36 + d * 7, y + 9), (36 + d * 12, y + 1)], BLACK, 3).disc(36 + d * 12, y + 2, 3, (250, 214, 70))
    q.oval(19, y + 6, 53, y + 46, g)
    for x in (29, 43):
        q.disc(x, y + 19, 6, WHITE).disc(x, y + 18, 3, BLACK, None)
    q.oval(29, y + 27, 43, y + 38, (120, 40, 44)).oval(32, y + 33, 40, y + 37, (232, 110, 110), None)
    m = Image.new("L", (72, 60), 0)
    ImageDraw.Draw(m).rectangle([0, 0, 72, 42], fill=255)
    ImageDraw.Draw(m).ellipse([12, 32, 60, 52], fill=255)
    p.paste(masked(q.im, m), 0, 0)
    return p


def firework(c, f):
    """It opens, hangs and falls in five pictures."""
    p = Pic(150, 150)
    m = 74
    if f == 0:
        p.disc(m, m, 7, (255, 255, 255), None).disc(m, m, 11, (*c, 120), None)
        return p
    r0, r1 = [(0, 0), (10, 34), (26, 56), (46, 68), (60, 71)][f]
    fall = [0, 0, 0, 3, 8][f]
    for i in range(12):
        a = i * math.pi / 6
        k = 1.0 if i % 2 == 0 else 0.74
        x0, y0 = m + math.cos(a) * r0 * k, m + math.sin(a) * r0 * k + fall
        x1, y1 = m + math.cos(a) * r1 * k, m + math.sin(a) * r1 * k + fall
        col = c if i % 2 == 0 else shade(c, 1.55)
        if f < 4:
            p.line([(x0, y0), (x1, y1)], col, 4 if f < 3 else 3)
        p.disc(x1, y1, 4 if f < 3 else 2, (255, 255, 255) if f < 3 else col, None)
    return p


def fan(f, wool=(248, 246, 240), sign=None):
    """A sheep in a helmet that has come to see the crown."""
    p = Pic(64, 90)
    y = 31 - 5 * f
    if sign:
        p.line([(50, y + 34), (52, y - 10)], (150, 100, 56), 3)
        p.box(36, y - 24, 62, y - 6, sign)
        p.poly([(43, y - 11), (41, y - 19), (45, y - 16), (49, y - 21), (53, y - 16), (57, y - 19), (55, y - 11)], GOLD, None)
    q = Pic(64, 90)
    for x, yy, r in ((30, y + 32, 15), (18, y + 28, 8), (42, y + 28, 8), (18, y + 40, 8), (42, y + 40, 8), (30, y + 44, 9)):
        q.d.ellipse([x - r, yy - r, x + r, yy + r], fill=wool)
    q.outline()
    p.paste(q, 0, 0)
    p.oval(22, y + 48, 28, y + 56, (70, 62, 66)).oval(33, y + 48, 39, y + 56, (70, 62, 66))
    p.oval(14, y + 10, 21, y + 16, (98, 86, 92)).oval(39, y + 10, 46, y + 16, (98, 86, 92))
    p.oval(20, y + 4, 40, y + 28, (124, 108, 114))
    p.d.ellipse([21, y, 39, y + 10], fill=wool)
    p.disc(26, y + 14, 3, WHITE).disc(34, y + 14, 3, WHITE).dot(26, y + 14, BLACK).dot(34, y + 14, BLACK)
    if f:
        p.oval(27, y + 19, 33, y + 25, (150, 50, 60))
    else:
        p.d.arc([25, y + 15, 35, y + 24], 20, 160, fill=(240, 200, 200))
    glass(p, 30, y + 14, 18)
    return p


def zzz(f):
    """The sun's snore."""
    p = Pic(90, 100)
    ink = (255, 250, 230)
    for i, (x, y, s) in enumerate(((10, 78, 8), (30, 52, 12), (56, 18, 17))[:f + 1]):
        pts = [(x, y), (x + s, y), (x, y + s), (x + s, y + s)]
        p.line(pts, (120, 50, 90), 6).line(pts, ink, 3)
    return p


def snore(f):
    """The sun's mouth, open and shut."""
    p = Pic(56, 48)
    r = [7, 11, 14, 11][f]
    p.oval(27 - r, 23 - r * 0.8, 27 + r, 23 + r * 0.8, (150, 60, 50))
    p.d.chord([27 - r + 3, 23, 27 + r - 3, 23 + r * 0.8 - 2], 0, 360, fill=(230, 110, 100))
    return p


def asteroid(seed, r=26):
    p = Pic(72, 72)
    rng = np.random.default_rng(seed)
    n = 11
    pts = [(35 + math.cos(2 * math.pi * i / n) * r * (0.78 + 0.3 * rng.random()),
            35 + math.sin(2 * math.pi * i / n) * r * (0.78 + 0.3 * rng.random())) for i in range(n)]
    c = [(142, 124, 136), (124, 112, 150), (156, 130, 116)][seed % 3]
    p.poly(pts, c)
    for x, y, q in ((28, 28, 7), (44, 40, 5), (30, 46, 4), (43, 25, 3)):
        p.disc(x, y, q, shade(c, 0.75), shade(c, 0.55))
    p.d.arc([18, 18, 52, 52], 190, 250, fill=shade(c, 1.4), width=3)
    return p


def bulb(f):
    """One of the lamps around Saul's ship."""
    p = Pic(46, 46)
    c = [(255, 84, 84), (255, 214, 80), (124, 240, 160), (110, 180, 255)][f]
    p.disc(22, 22, 19, (*c, 46), None).disc(22, 22, 14, (*c, 80), None)
    return p.disc(22, 22, 9, c).disc(19, 19, 3, (255, 255, 255), None)


def radar():
    """It turns, looking for a boy with a harp."""
    p = Pic(74, 74)
    p.disc(36, 36, 9, (96, 104, 130))
    p.line([(36, 36), (36, 18)], BLACK, 7).line([(36, 36), (36, 18)], (186, 193, 214), 5)
    p.poly([(4, 6), (14, 17), (36, 22), (58, 17), (68, 6), (62, 22), (36, 32), (10, 22)], (222, 228, 240))
    p.line([(9, 14), (18, 21), (36, 26), (54, 21), (63, 14)], (150, 158, 186), 2)
    return p.disc(36, 36, 4, (230, 70, 60)).disc(36, 10, 3, (230, 70, 60))


def siren(f):
    """Alarm! His own spear has hit something it should not have."""
    p = Pic(80, 80)
    m = 39
    if f:
        for i in range(8):
            a = i * math.pi / 4 + 0.2
            p.poly([(m + 14 * math.cos(a - 0.16), m + 14 * math.sin(a - 0.16)), (m + 36 * math.cos(a), m + 36 * math.sin(a)),
                    (m + 14 * math.cos(a + 0.16), m + 14 * math.sin(a + 0.16))], (255, 96, 80), None)
    return p.disc(m, m, 15, (96, 104, 130)).disc(m, m, 11, (255, 70, 60) if f else (150, 34, 40)).disc(m - 4, m - 4, 3, WHITE if f else (214, 120, 120), None)


def smoke(f):
    p = Pic(96, 110)
    c = [(96, 98, 118), (120, 122, 142), (146, 148, 166), (174, 176, 192)][f]
    y = 88 - 18 * f
    q = Pic(96, 110)
    for x, dy, r in ((40, 0, 11), (54, -4, 13), (46, -14, 11), (32, -9, 8))[:4 if f else 2]:
        r = r * (0.7 + 0.24 * f)
        q.d.ellipse([47 + (x - 45) * (0.7 + 0.3 * f) - r, y + dy - r, 47 + (x - 45) * (0.7 + 0.3 * f) + r, y + dy + r], fill=c)
    q.outline()
    p.paste(q, 0, 0)
    return p


LION = ((88, 90, 184), (108, 94, 196), (150, 158, 230))         # the great lion's face, his mane, the light along his edge


def lion_eyes(f):
    """The great lion's: shut (0), half open (1), on David and his gate (2), and a glance at us (3)."""
    p = Pic(104, 50)
    for k in (-1, 1):
        x = 51 + k * 27
        if f == 0:
            p.d.arc([x - 14, 14, x + 14, 36], 15, 165, fill=(34, 30, 84), width=4)
            for dx, dy in ((-11, 3), (0, 6), (11, 3)):
                p.line([(x + dx, 30 + dy), (x + dx * 1.35, 36 + dy)], (34, 30, 84), 3)
            continue
        q = Pic(104, 50)
        q.disc(x, 26, 14, (255, 236, 130)).disc(x, 26, 14, None, (34, 30, 84))
        dx = -5 if f == 2 else 0
        q.disc(x + dx, 27, 6, (28, 22, 60), None).disc(x + dx - 2, 24, 2, WHITE, None)
        if f == 1:
            q.d.pieslice([x - 14, 12, x + 14, 40], 180, 360, fill=LION[1], outline=(34, 30, 84))
        p.paste(q, 0, 0)
        p.line([(x - 15 * k, 12 if f > 1 else 14), (x + 10 * k, 6 if f > 1 else 10)], (34, 30, 84), 4)      # his brows
    return p


def lion_tail(f):
    """It lies over his back; awake, he beats it."""
    p = Pic(140, 84)
    y = [44, 26, 37, 54][f]
    b0 = np.array([(122, 82), (124, 56), (108, 36 + (y - 44) * 0.3), (82, 38 + (y - 44) * 0.7), (54, y)], float)
    c = []
    for i in range(41):                          # a Bezier curve through the air
        b = b0
        while len(b) > 1:
            b = b[:-1] + (b[1:] - b[:-1]) * (i / 40)
        c.append((float(b[0][0]), float(b[0][1])))
    x, y = c[-1]
    tuft = [(x + 14, y - 9), (x - 2, y - 17), (x - 20, y - 16), (x - 14, y - 10), (x - 38, y - 7), (x - 24, y), (x - 40, y + 8), (x - 16, y + 8),
            (x - 22, y + 17), (x, y + 15), (x + 14, y + 8)]
    for w, col, k in ((13, LION[2], 5), (8, (76, 78, 168), 0)):                    # at its root it runs into his back
        p.line(c[k:], col, w)
        for q in c[k::2]:
            p.disc(*q, w / 2 - 0.5, col, None)
    return p.poly(tuft, LION[1], None).line([*tuft, tuft[0]], LION[2], 2)


def lion_teeth():
    """Whoever goes in goes in between them."""
    p = Pic(110, 110)
    m = 54
    for deg, r, w in ((-122, 25, 9), (-90, 33, 6), (-58, 25, 9), (-140, 37, 5), (-40, 37, 5), (62, 29, 8), (118, 29, 8), (90, 36, 6)):
        a, h = math.radians(deg), w / 46
        p.poly([(m + 46 * math.cos(a - h), m + 46 * math.sin(a - h)), (m + r * math.cos(a), m + r * math.sin(a)),
                (m + 46 * math.cos(a + h), m + 46 * math.sin(a + h))], WHITE)
    return p


def sprites():
    s = {}
    s["sky_lion_sleep"] = lion_eyes(0)
    for f, k in enumerate((1, 2, 2, 2, 2, 3, 2, 2)):
        s[f"sky_lion_look{f}"] = lion_eyes(k)
    for f in range(4):
        s[f"sky_lion_tail{f}"] = lion_tail(f)
    s["sky_lion_teeth"] = lion_teeth()
    s["sky_balloon_a"] = balloon((226, 58, 52), (252, 214, 70), (52, 92, 170))
    s["sky_balloon_b"] = balloon((60, 130, 220), (246, 248, 252), (224, 60, 60), "sheep")
    s["sky_balloon_c"] = balloon((150, 80, 200), (250, 150, 60), (250, 222, 90))
    s["sky_balloon_d"] = balloon((70, 170, 100), (250, 236, 170), (240, 120, 50), "sheep")
    for f in range(4):
        s[f"sky_geese{f}"] = flock(f)
        s[f"sky_dove{f}"] = dove(f)
        s[f"sky_snore{f}"] = snore(f)
        s[f"sky_twa{f}"] = twinkle(17, (255, 250, 214), f)
        s[f"sky_twb{f}"] = twinkle(11, (196, 220, 255), f)
        s[f"sky_meteor{f}"] = meteor(f)
        s[f"sky_alien{f}"] = alien(f)
    for f in range(2):
        s[f"sky_hail{f}"] = hail(f)
        s[f"sky_kite{f}"] = kite(f)
        s[f"sky_lantern{f}"] = lantern(f)
        s[f"sky_angel{f}"] = angel(f)
        s[f"sky_sheep{f}"] = space_sheep(f)
        s[f"sky_fan_a{f}"] = fan(f, sign=(224, 60, 49))
        s[f"sky_fan_b{f}"] = fan(f, (236, 220, 190))
        s[f"sky_fan_c{f}"] = fan(f, (110, 104, 120), (47, 107, 224))
    for f in range(3):
        s[f"sky_rocket{f}"] = rocket(f)
        s[f"sky_comet{f}"] = comet(f)
        s[f"sky_chariot{f}"] = chariot(f)
        s[f"sky_zzz{f}"] = zzz(f)
        s[f"sky_rock{f}"] = asteroid(f)
    for f in range(5):
        s[f"sky_fwr{f}"] = firework((250, 90, 90), f)
        s[f"sky_fwg{f}"] = firework((120, 230, 130), f)
        s[f"sky_fwy{f}"] = firework((255, 214, 80), f)
        s[f"sky_fwb{f}"] = firework((110, 180, 255), f)
    s["sky_satellite"] = satellite()
    s["sky_radar"] = radar()
    for f in range(4):
        s[f"sky_bulb{f}"] = bulb(f)
        s[f"sky_smoke{f}"] = smoke(f)
    for f in range(2):
        s[f"sky_siren{f}"] = siren(f)
    # as images: a Pic made here is not the one "python3 sprites.py" knows
    return {k: v.im for k, v in s.items()}


if __name__ == "__main__":
    # a sheet to look at: art_sky.py OUT.png [scale]
    import sys
    pics = list(sprites().items())
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    x = y = row = 0
    place = []
    for name, im in pics:
        w, h = im.size
        if x + w + 8 > 1900 // k:
            x, y, row = 0, y + row + 20, 0
        place.append((name, im, x + 4, y + 4))
        x += w + 8
        row = max(row, h)
    out = Image.new("RGBA", (1900 // k, y + row + 20), (92, 92, 150, 255))
    for name, im, px, py in place:
        out.alpha_composite(im, (px, py))
    out = out.resize((out.size[0] * k, out.size[1] * k), Image.NEAREST)
    d = ImageDraw.Draw(out)
    for name, im, px, py in place:
        d.text((px * k, (py + im.size[1]) * k + 2), name[4:], fill=(255, 255, 255))
    out.convert("RGB").save(sys.argv[1])
    print(out.size, len(pics))
