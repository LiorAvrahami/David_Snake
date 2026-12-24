"""The palace's own sprites (what moves in its rooms), and the ways of drawing
people, beasts and furniture that its painter shares with them.

People are seen from the front, a little from above: about 75 pixels high,
with a face one can read. King Saul has grey hair under a yellow crown and
David orange hair, as on the original sprites."""
import math

import numpy as np
from PIL import Image, ImageDraw

from sprites import BLACK, Pic, shade, star_points

SKIN, TAN, BROWN = (244, 204, 160), (222, 172, 124), (164, 112, 78)
GOLD, BRASS = (246, 206, 60), (206, 158, 66)
WOOD, DARKWOOD = (176, 118, 68), (122, 78, 46)
WHITE, CREAM = (252, 250, 244), (244, 234, 210)
RED, WINE = (208, 52, 58), (142, 32, 50)
PURPLE, LILAC = (128, 66, 160), (196, 164, 222)
BLUE, NAVY = (70, 118, 206), (48, 66, 128)
GREEN, TEAL = (96, 168, 92), (70, 160, 160)
STEEL, IRON = (190, 198, 212), (108, 116, 134)
STONE = (206, 198, 184)
ORANGE = (236, 134, 30)                 # David's hair
GREY = (150, 150, 152)                  # Saul's
STRAW = (232, 200, 110)
PINK = (246, 160, 176)


def pic_of(im):
    p = Pic(2, 2)
    p.im = im
    p.w, p.h = im.size
    p.d = ImageDraw.Draw(p.im)
    return p


def turned(p, deg):
    im = p.im if isinstance(p, Pic) else p
    return im.rotate(-deg, Image.BICUBIC if deg % 90 else Image.NEAREST, expand=True)


def flipped(p):
    return pic_of((p.im if isinstance(p, Pic) else p).transpose(Image.FLIP_LEFT_RIGHT))


def curve(a, b, c, n=10):
    """A bent line from a to c, pulled towards b."""
    return [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * c[0],
             (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * c[1]) for t in (i / n for i in range(n + 1))]


def rope(p, pts, c, w=5):
    """A line with an outline and round ends: arms, tails, ribbons."""
    p.d.line(pts, fill=BLACK, width=w + 2, joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = (w + 2) / 2
        p.d.ellipse([x - r, y - r, x + r, y + r], fill=BLACK)
    p.d.line(pts, fill=c, width=w, joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = w / 2
        p.d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    return p


def rbox(p, x0, y0, x1, y1, r, fill, line=BLACK):
    p.d.rounded_rectangle([x0, y0, x1, y1], r, fill=fill, outline=line)
    return p


def ground(p, x, y, rx, ry=None):
    """The shadow somebody stands on."""
    ry = ry or max(3, rx * 0.28)
    p.d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=(0, 0, 0, 58))
    return p


# -------------------------------------------------------------------- people

def eyes(p, x, y, kind="dots", look=0, gap=5):
    for k in (-1, 1):
        u = x + k * gap
        if kind == "dots":
            p.d.ellipse([u - 1 + look, y - 2, u + 1 + look, y + 1], fill=BLACK)
        elif kind == "shut":
            p.d.arc([u - 3, y - 3, u + 3, y + 2], 10, 170, fill=BLACK)
        elif kind == "glad":
            p.d.arc([u - 3, y - 1, u + 3, y + 4], 190, 350, fill=BLACK)
        elif kind == "wide":
            p.d.ellipse([u - 4, y - 4, u + 4, y + 4], fill=WHITE, outline=BLACK)
            p.d.ellipse([u - 1 + look, y - 1, u + 1 + look, y + 1], fill=BLACK)
        elif kind == "cross":
            p.line([(u - 2, y - 2), (u + 2, y + 2)], BLACK).line([(u - 2, y + 2), (u + 2, y - 2)], BLACK)
        elif kind == "angry":
            p.d.ellipse([u - 1 + look, y - 1, u + 1 + look, y + 2], fill=BLACK)
            p.line([(u - 3 * k - 0, y - 3), (u + 3 * k, y - 6)], BLACK, 2)


def mouth(p, x, y, kind="smile"):
    if kind == "smile":
        p.d.arc([x - 4, y - 5, x + 4, y + 2], 20, 160, fill=BLACK)
    elif kind == "grin":
        p.d.chord([x - 5, y - 5, x + 5, y + 4], 0, 180, fill=WHITE, outline=BLACK)
    elif kind == "flat":
        p.line([(x - 3, y), (x + 3, y)], BLACK)
    elif kind == "sad":
        p.d.arc([x - 4, y - 1, x + 4, y + 6], 200, 340, fill=BLACK)
    elif kind == "o":
        p.d.ellipse([x - 2, y - 2, x + 2, y + 3], fill=(120, 40, 50), outline=BLACK)
    elif kind == "sing":
        p.d.ellipse([x - 4, y - 3, x + 4, y + 5], fill=(120, 40, 50), outline=BLACK)


def head(p, x, y, r=12, skin=SKIN, eye="dots", look=0, lips="smile", hair=None, beard=None, blush=False, ears=True, nose=True):
    """A face. [hair]: (colour, how); [beard]: (colour, how)."""
    if hair and hair[1] == "long":
        p.d.rounded_rectangle([x - r - 3, y - r, x + r + 3, y + r + 8], 6, fill=hair[0], outline=BLACK)
    if ears:
        for k in (-1, 1):
            p.disc(x + k * r, y + 1, 3, skin)
    p.oval(x - r, y - r, x + r, y + r, skin)
    if beard and beard[1] == "full":
        p.d.chord([x - r, y - r + 1, x + r, y + r + 5], 8, 172, fill=beard[0], outline=BLACK)
    if blush:
        for k in (-1, 1):
            p.d.ellipse([x + k * 8 - 3, y + 2, x + k * 8 + 2, y + 5], fill=(250, 158, 150))
    if hair and hair[1] in ("cap", "long"):
        p.d.chord([x - r, y - r, x + r, y + r], 200, 340, fill=hair[0], outline=BLACK)
    elif hair and hair[1] == "sides":
        for k in (-1, 1):
            p.disc(x + k * (r - 1), y - 2, 4, hair[0])
    elif hair and hair[1] == "mop":
        for i in range(7):
            a = math.pi + i * math.pi / 6
            p.disc(x + (r - 1) * math.cos(a), y + (r - 1) * math.sin(a), 5, hair[0])
        p.d.chord([x - r + 1, y - r, x + r - 1, y + r - 1], 195, 345, fill=hair[0])
    eyes(p, x, y - 1, eye, look)
    if nose:
        p.d.ellipse([x - 2 + look, y + 1, x + 2 + look, y + 5], fill=shade(skin, 0.88))
    if beard and beard[1] == "tash":
        for k in (-1, 1):
            p.d.polygon([(x, y + 4), (x + k * 9, y + 8), (x + k * 5, y + 3)], fill=beard[0], outline=BLACK)
        mouth(p, x, y + 9, lips) if lips != "smile" else None
    else:
        mouth(p, x, y + 8, lips)
    return p


def hat(p, x, y, r, kind, c=RED):
    """On a head at (x, y)."""
    t = y - r
    if kind == "helmet":
        p.d.chord([x - r - 2, t - 5, x + r + 2, y + r - 4], 180, 360, fill=STEEL, outline=BLACK)
        p.box(x - r - 3, y - 5, x + r + 3, y - 1, shade(STEEL, 0.8))
        p.d.chord([x - r + 2, t - 2, x + 2, y], 190, 270, fill=(236, 240, 246))
        rope(p, curve((x, t - 5), (x + 2, t - 14), (x + 11, t - 7), 6), c, 4)
    elif kind == "chef":
        for u, v, q in ((-9, -9, 8), (9, -9, 8), (0, -13, 9)):
            p.disc(x + u, t + v + 2, q, WHITE)
        p.d.rectangle([x - 11, t - 8, x + 11, t + 2], fill=WHITE)
        p.box(x - r + 1, t - 2, x + r - 1, t + 6, WHITE)
        p.line([(x - 4, t - 9), (x - 4, t - 3)], (214, 212, 206)).line([(x + 4, t - 9), (x + 4, t - 3)], (214, 212, 206))
    elif kind == "crown":
        p.poly([(x - r + 1, t + 6), (x - r - 1, t - 8), (x - 5, t - 1), (x, t - 11), (x + 5, t - 1), (x + r + 1, t - 8), (x + r - 1, t + 6)], GOLD)
        p.disc(x, t + 2, 2, RED, None)
    elif kind == "turban":
        p.oval(x - r - 3, t - 6, x + r + 3, t + 9, c)
        p.d.arc([x - r - 3, t - 10, x + r + 3, t + 5], 20, 150, fill=shade(c, 0.7))
        p.disc(x, t, 3, GOLD)
    elif kind == "beret":
        p.oval(x - r - 5, t - 5, x + r + 1, t + 7, c).line([(x - 4, t - 5), (x - 3, t - 9)], BLACK, 2)
    elif kind == "night":
        p.poly([(x - r, t + 6), (x - 4, t - 7), (x + r + 5, t - 4), (x + r + 9, t + 8), (x + r + 3, t + 3), (x + r - 1, t + 6)], c)
        p.disc(x + r + 9, t + 9, 4, WHITE)
        p.box(x - r - 1, t + 3, x + r + 1, t + 8, WHITE)
    elif kind == "feather":
        p.oval(x - r - 5, t - 1, x + r + 5, t + 8, c).d.chord([x - r + 1, t - 8, x + r - 1, t + 9], 180, 360, fill=c, outline=BLACK)
        rope(p, curve((x + 5, t), (x + 18, t - 18), (x + 22, t - 5), 6), WHITE, 4)
    elif kind == "tall":
        p.poly([(x - 9, t + 4), (x - 7, t - 20), (x + 7, t - 20), (x + 9, t + 4)], c).box(x - r - 2, t + 2, x + r + 2, t + 6, c)
        p.box(x - 8, t - 3, x + 8, t + 1, GOLD)
    elif kind == "jester":
        for k, cc in ((-1, RED), (1, (90, 190, 110))):
            p.poly([(x, t - 6), (x + k * 14, t - 14), (x + k * 22, t - 2), (x + k * 13, t - 4), (x + k * (r + 1), t + 7), (x, t + 6)], cc)
            p.disc(x + k * 22, t, 3, GOLD)
    elif kind == "scarf":
        p.d.chord([x - r - 2, t - 3, x + r + 2, y + r], 180, 360, fill=c, outline=BLACK)
        p.line([(x - r - 1, y - 4), (x + r + 1, y - 4)], shade(c, 0.7), 2)
    return p


def body(p, x, y0, y1, w0, w1, c, belt=None, apron=None, trim=None, feet=(90, 62, 48), open_front=None):
    """A gown from the shoulders (y0, half as wide as w0) to the hem (y1)."""
    if feet:
        for k in (-1, 1):
            p.oval(x + k * 7 - 6, y1 - 3, x + k * 7 + 5, y1 + 6, feet)
    p.poly([(x - w0 + 3, y0), (x + w0 - 3, y0), (x + w0, y0 + 5), (x + w1, y1), (x - w1, y1), (x - w0, y0 + 5)], c)
    if open_front:
        p.poly([(x - 4, y0), (x + 4, y0), (x + 6, y1), (x - 6, y1)], open_front)
    if apron:
        p.poly([(x - w0 + 5, y0 + 5), (x + w0 - 5, y0 + 5), (x + w1 - 4, y1 - 2), (x - w1 + 4, y1 - 2)], apron)
    if trim:
        p.d.polygon([(x - w1, y1 - 5), (x + w1, y1 - 5), (x + w1, y1), (x - w1, y1)], fill=trim, outline=BLACK)
    if belt:
        q = (y0 * 0.45 + y1 * 0.55)
        w = w0 + (w1 - w0) * 0.55
        p.box(x - w, q - 2, x + w, q + 2, belt)
    return p


def arm(p, x, y, pts, c, skin=SKIN, w=6):
    """From the shoulder (x, y) over [pts] (steps from it); the hand at the end."""
    l = [(x, y)] + [(x + a, y + b) for a, b in pts]
    rope(p, l, c, w)
    p.disc(l[-1][0], l[-1][1], 4, skin)
    return l[-1]


def zzz(i, c=WHITE):
    """Sleep rises, letter by letter."""
    if i == 0:
        return Pic(4, 4)
    p = Pic(56, 58)
    for k in range(3):
        if (i % 4) <= k:
            continue
        s = 6 + 4 * k
        x, y = 6 + 13 * k, 46 - 15 * k
        z = [(x, y - s), (x + s, y - s), (x, y), (x + s, y)]
        p.line(z, BLACK, 5).line(z, c, 3)
    return p


def spear(p, x, y0, y1):
    p.box(x - 1, y0 + 10, x + 1, y1, (192, 128, 64))
    p.poly([(x, y0), (x + 4, y0 + 8), (x, y0 + 13), (x - 4, y0 + 8)], STEEL)
    return p


def guard(sleep=0, c=RED, side=1):
    """On his feet; asleep, he leans on his spear and nods."""
    p = Pic(64, 96)
    x, n = 32, sleep
    ground(p, x, 90, 22)
    body(p, x, 40, 84, 14, 16, c, belt=GOLD)
    p.poly([(x - 10, 41), (x + 10, 41), (x + 8, 58), (x, 63), (x - 8, 58)], STEEL)
    p.line([(x, 43), (x, 60)], shade(STEEL, 0.7))
    s = x + side * 20
    spear(p, s, 6, 90)
    if n:
        head(p, x + side * (3 + n), 27 + n * 2, 12, SKIN, "shut", lips="o" if n == 2 else "flat", nose=True)
        hat(p, x + side * (3 + n), 27 + n * 2, 12, "helmet", c)
    else:
        head(p, x, 26, 12, SKIN, "dots")
        hat(p, x, 26, 12, "helmet", c)
    arm(p, x + side * 13, 45, [(side * 8, 6), (side * 7, -4)], shade(c, 0.86))
    arm(p, x - side * 13, 45, [(-side * 4, 12), (side * 2, 20)], shade(c, 0.86))
    return p


def saul(p, x, y, r=12, eye="angry", lips="flat", look=0):
    """The king's head."""
    head(p, x, y, r, (222, 184, 135), eye, look, lips, hair=(GREY, "sides"), beard=(GREY, "full"))
    hat(p, x, y, r, "crown")
    return p


def david(p, x, y, r=10, eye="dots", lips="smile", look=0):
    head(p, x, y, r, (234, 192, 146), eye, look, lips, hair=(ORANGE, "mop"))
    return p


# ------------------------------------------------------------ the music room

def window(w=80, h=100, sky=(170, 216, 250), hills=True, frame=CREAM):
    """A tall window: a hill, a cloud, crossbars."""
    p = Pic(w + 8, h + 8)
    p.box(0, h, w + 7, h + 7, frame)
    p.box(3, 0, w + 4, h, shade(BRASS, 1.05))
    p.d.rectangle([8, 0, w - 1, h - 4], fill=sky, outline=BLACK)
    if hills:
        p.d.ellipse([-10, h - 34, w * 0.7, h + 30], fill=(134, 190, 112))
        p.d.ellipse([w * 0.4, h - 26, w + 30, h + 30], fill=(112, 172, 96))
    for x, y, r in ((24, h - 58, 9), (35, h - 62, 11), (47, h - 57, 8)):
        p.d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=WHITE)
    p.d.rectangle([0, h - 3, w + 7, h], fill=BLACK)
    p.box(0, h, w + 7, h + 7, frame)
    p.d.rectangle([3, 0, 8, h - 1], fill=frame, outline=BLACK)
    p.d.rectangle([w - 1, 0, w + 4, h - 1], fill=frame, outline=BLACK)
    p.d.rectangle([w // 2 + 1, 0, w // 2 + 5, h - 1], fill=frame, outline=BLACK)
    p.d.rectangle([8, h - 40, w - 1, h - 36], fill=frame, outline=BLACK)
    return p


def curtain(w=34, h=112, c=(70, 96, 176), side=1, tie=GOLD):
    """Half a pair of curtains, tied up on its [side]."""
    p = Pic(w, h)
    q = h - 40
    a = [(0, 0), (w - 1, 0)] + curve((w - 1, 0), (w - 2, q - 16), (w * 0.38, q), 8) + [(w * 0.62, h - 1), (0, h - 1)]
    b = [(x, y) for x, y in a]
    p.poly(b, c)
    for k in (0.2, 0.42, 0.66):
        p.line(curve((w * k * 1.35, 0), (w * k * 1.2, q - 12), (w * k * 0.5, q), 6), shade(c, 0.72))
        p.line([(w * k * 0.5, q + 6), (w * k * 0.86, h - 3)], shade(c, 0.72))
    p.d.polygon([(0, q - 1), (w * 0.44, q - 2), (w * 0.44, q + 5), (0, q + 5)], fill=tie, outline=BLACK)
    p.d.rectangle([1, h - 6, w * 0.6, h - 4], fill=tie)
    return p if side < 0 else flipped(p)


def flame(i):
    """The flame of a candle."""
    p = Pic(16, 22)
    k = (0, 2, -2)[i]
    p.poly([(8 + k, 1), (13, 11), (12, 17), (8, 20), (4, 17), (3, 11)], (255, 176, 40))
    p.d.polygon([(8 + k // 2, 8), (10, 13), (9, 17), (7, 17), (6, 13)], fill=(255, 246, 170))
    return p


def candelabrum(arms=3, h=36, candle=9):
    """Bronze; the flames are put on in the game, above the candles."""
    w = 24 * (arms - 1) + 16
    p = Pic(w, h)
    x = w // 2
    q = candle + 5
    for i in range(arms):
        u = 8 + 24 * i
        d = abs(u - x)
        if d:
            rope(p, curve((u, q), (u, q + d * 0.45), (x, q + d * 0.45), 8), BRASS, 3)
    p.box(x - 2, q, x + 2, h - 6, BRASS)
    p.poly([(x - 12, h - 1), (x + 12, h - 1), (x + 5, h - 8), (x - 5, h - 8)], BRASS)
    for i in range(arms):
        u = 8 + 24 * i
        p.box(u - 3, 1, u + 3, candle, WHITE)
        p.box(u - 5, candle, u + 5, candle + 4, BRASS)
    return p


def throne(h=62):
    """The king's chair, broad and low."""
    p = Pic(96, h)
    g, d = (222, 168, 62), (190, 138, 48)
    p.poly([(16, h - 14), (16, 18), (27, 7), (48, 2), (69, 7), (80, 18), (80, h - 14)], g)
    p.poly([(23, h - 22), (23, 21), (31, 12), (48, 8), (65, 12), (73, 21), (73, h - 22)], (176, 44, 74))
    for x in range(30, 72, 9):
        for y in (17, 26, 35):
            p.d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=GOLD)
    p.box(21, h - 24, 75, h - 14, (206, 60, 92)).box(21, h - 14, 75, h - 3, d)
    for x in (4, 78):
        p.box(x, h - 30, x + 14, h - 1, g)
        p.box(x - 3, h - 36, x + 17, h - 28, (206, 60, 92))           # (no round knobs: Saul's crown is round)
    p.poly(star_points(48, 8, 8, 4, 6), GOLD)
    return p


def napping_cat(i, c=(238, 150, 60)):
    """Rolled up on a cushion; breathes, and flicks its tail."""
    p = Pic(58, 34)
    n = (0, 1, 1, 0)[i]
    p.d.ellipse([2, 14, 55, 33], fill=(92, 120, 200), outline=BLACK)
    p.d.ellipse([10, 6 - n, 48, 28], fill=c, outline=BLACK)
    for x in (24, 31, 38):
        p.line(curve((x, 7 - n), (x + 4, 12), (x + 2, 17), 5), shade(c, 0.72), 2)
    p.poly([(8, 8), (10, 0), (16, 5), (21, 0), (24, 9)], c)
    p.d.ellipse([6, 5, 26, 22], fill=c, outline=BLACK)
    p.d.arc([9, 10, 14, 15], 10, 170, fill=BLACK)
    p.d.arc([18, 10, 23, 15], 10, 170, fill=BLACK)
    p.d.polygon([(15, 15), (17, 15), (16, 17)], fill=(220, 100, 110))
    tail = [curve((46, 22), (52, 30), (30, 29), 8), curve((46, 22), (54, 30), (34, 30), 8), curve((46, 22), (58, 24), (52, 12), 8), curve((46, 22), (54, 30), (34, 30), 8)][i]
    rope(p, tail, c, 4)
    return p


def drum(c=RED, w=58):
    p = Pic(w, 46)
    p.poly([(2, 12), (w - 3, 12), (w - 8, 40), (w // 2, 45), (7, 40)], c)
    for i in range(5):
        x = 4 + i * (w - 8) / 4
        p.line([(x, 14), (x + (w / 2 - x) * 0.1, 42)], GOLD, 2)
    p.oval(1, 2, w - 2, 20, (250, 240, 216))
    p.d.arc([1, 6, w - 2, 24], 0, 180, fill=BLACK)
    return p


def lute(k=1.0, c=(206, 140, 70)):
    """Standing, the neck bent back."""
    p = Pic(int(40 * k) + 2, int(104 * k) + 2)
    def q(*l):
        return [(x * k, y * k) for x, y in l]
    p.poly(q((15, 14), (25, 14), (24, 54), (16, 54)), DARKWOOD)
    p.poly(q((15, 14), (25, 14), (33, 4), (26, 0)), DARKWOOD)
    for i in range(3):
        p.disc((15 + i * 3) * k, (5 + i * 3) * k, 2, CREAM)
    p.d.ellipse(q((3, 46), (36, 102))[0] + q((3, 46), (36, 102))[1], fill=c, outline=BLACK)
    p.disc(20 * k, 66 * k, 6 * k, (92, 56, 34))
    p.d.rectangle([12 * k, 86 * k, 28 * k, 89 * k], fill=DARKWOOD, outline=BLACK)
    for x in (18, 22):
        p.d.line(q((x, 14), (x, 86)), fill=(252, 244, 220))
    return p


def tambourine(r=17, c=(236, 214, 170)):
    p = Pic(2 * r + 6, 2 * r + 6)
    m = r + 2
    p.disc(m, m, r, RED).disc(m, m, r - 5, c)
    for i in range(6):
        a = i * math.pi / 3
        p.disc(m + (r - 2) * math.cos(a), m + (r - 2) * math.sin(a), 3, (236, 216, 150))
    return p


def trumpet():
    p = Pic(20, 62)
    p.box(8, 2, 11, 44, BRASS)
    p.d.rectangle([6, 1, 13, 4], fill=BRASS, outline=BLACK)
    p.poly([(7, 42), (12, 42), (18, 60), (1, 60)], BRASS)
    p.poly([(12, 12), (19, 14), (19, 30), (12, 28)], RED)
    return p


def shofar():
    p = Pic(40, 34)
    a = curve((4, 28), (26, 34), (33, 6), 12)
    for w, c in ((13, BLACK), (11, (226, 204, 164))):
        for i, (x, y) in enumerate(a):
            r = w / 2 * (0.35 + 0.65 * i / 12)
            p.d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    p.d.ellipse([27, 1, 39, 11], fill=(120, 84, 58), outline=BLACK)
    return p


def pipes():
    p = Pic(34, 42)
    for i in range(5):
        p.box(2 + i * 6, 3, 7 + i * 6, 38 - i * 5, (214, 176, 100))
    p.d.polygon([(2, 12), (31, 9), (31, 14), (2, 17)], fill=RED, outline=BLACK)
    return p


def scrolls():
    """Sheets of music, rolled up."""
    p = Pic(38, 34)
    for x, y in ((7, 24), (18, 24), (29, 24), (12, 15), (23, 15), (18, 6)):
        p.disc(x, y + 3, 6, (226, 206, 166)).disc(x, y + 3, 2, (150, 116, 84), None)
    return p


def metronome(i):
    p = Pic(38, 60)
    p.poly([(12, 8), (26, 8), (35, 56), (3, 56)], (170, 108, 62))
    p.poly([(14, 14), (24, 14), (28, 44), (10, 44)], CREAM)
    x = (-12, 0, 12, 0)[i]
    p.line([(19, 42), (19 + x, 13 + abs(x) // 5)], BLACK, 2)
    p.box(19 + x * 0.6 - 3, 21, 19 + x * 0.6 + 3, 26, RED)
    p.box(5, 44, 33, 56, (150, 92, 52))
    return p


def back_of_head(kind, c=RED, hair=(110, 70, 40), skin=SKIN):
    """Somebody of the audience, seen from behind."""
    p = Pic(66, 76)
    x, y = 32, 40
    p.d.rounded_rectangle([x - 24, y + 13, x + 24, 75], 12, fill=c, outline=BLACK)
    for k in (-1, 1):
        p.disc(x + k * 14, y + 1, 4, skin)
    p.disc(x, y, 14, hair)
    for k in (-6, 0, 6):
        p.line([(x + k, y - 6), (x + k * 1.2, y + 8)], shade(hair, 0.8))
    if kind == "helmet":
        p.d.chord([x - 16, y - 18, x + 16, y + 16], 180, 360, fill=STEEL, outline=BLACK)
        p.box(x - 17, y - 3, x + 17, y + 1, shade(STEEL, 0.8))
        p.box(x - 2, y - 20, x + 2, y - 3, RED)
    elif kind == "tall":
        p.poly([(x - 10, y - 8), (x - 8, y - 36), (x + 8, y - 36), (x + 10, y - 8)], c).box(x - 17, y - 9, x + 17, y - 5, c)
        p.box(x - 9, y - 15, x + 9, y - 10, GOLD)
    elif kind == "turban":
        p.oval(x - 18, y - 20, x + 18, y + 1, WHITE).line(curve((x - 16, y - 8), (x, y - 2), (x + 14, y - 14), 6), (206, 204, 200))
        p.line(curve((x - 12, y - 15), (x, y - 8), (x + 17, y - 9), 6), (206, 204, 200))
    elif kind == "feather":
        p.oval(x - 19, y - 12, x + 19, y - 1, c).d.chord([x - 12, y - 20, x + 12, y + 2], 180, 360, fill=c, outline=BLACK)
        rope(p, curve((x + 4, y - 12), (x + 16, y - 34), (x + 24, y - 16), 6), WHITE, 5)
    elif kind == "bun":
        p.disc(x, y - 17, 8, hair).box(x - 9, y - 12, x + 9, y - 9, PINK)
    elif kind == "crown":
        p.poly([(x - 12, y - 8), (x - 14, y - 22), (x - 6, y - 15), (x, y - 25), (x + 6, y - 15), (x + 14, y - 22), (x + 12, y - 8)], GOLD)
    elif kind == "bald":
        p.d.ellipse([x - 9, y - 14, x + 9, y + 3], fill=skin)
        p.d.ellipse([x - 5, y - 11, x + 1, y - 7], fill=shade(skin, 1.08))
    elif kind == "sheep":
        for a in range(8):
            t = a * math.pi / 4
            p.disc(x + 11 * math.cos(t), y - 4 + 10 * math.sin(t), 8, WHITE, BLACK)
        p.d.ellipse([x - 12, y - 15, x + 12, y + 8], fill=WHITE)
        for k in (-1, 1):
            p.oval(x + k * 21 - 6, y - 4, x + k * 21 + 6, y + 4, (92, 82, 82))
        p.poly([(x, y + 12), (x - 11, y + 6), (x - 11, y + 18)], c).poly([(x, y + 12), (x + 11, y + 6), (x + 11, y + 18)], c).disc(x, y + 12, 3, GOLD)
    return p


STALLS = (44, 18, 44)                       # the dark of the music hall, away from the stage


def dimmed(p, k=0.80, c=(70, 24, 56)):
    """In the half dark of a theatre, so that the stage stays the brightest place."""
    a = np.asarray(p.im if isinstance(p, Pic) else p).astype(np.float32)
    a[..., :3] = a[..., :3] * k + np.array(c, np.float32) * (1 - k)
    return pic_of(Image.fromarray(a.astype(np.uint8)))


def courtier(who, i=0):
    """Somebody listening from a box, sitting: seen from the front, looking left."""
    p = Pic(76, 84)
    x = 38
    look = -2
    if who == "lady":                       # with a fan
        head(p, x, 32, 12, SKIN, "glad", look, "smile", hair=((150, 74, 40), "long"), blush=True)
        body(p, x, 46, 84, 14, 22, (170, 84, 170), feet=None)
        p.d.arc([x - 9, 40, x + 9, 56], 20, 160, fill=WHITE, width=2)
        p.poly(star_points(x, 19, 5, 2, 5), GOLD)
        k = (0, 5)[i % 2]
        hx, hy = x - 17, 52
        fan = [(hx, hy)] + [(hx - 6 - 18 * math.cos(math.radians(a - 60 + k * 3)), hy - 16 * math.sin(math.radians(a - 60 + k * 3)) - 6) for a in range(60, 171, 22)]
        arm(p, x - 13, 52, [(-5, 6), (-4, 0)], (150, 70, 150))
        p.poly(fan, PINK)
        for q in fan[2:-1]:
            p.line([fan[0], q], shade(PINK, 0.75))
    elif who == "old":                      # sleeps
        body(p, x, 44, 84, 14, 21, (96, 130, 120), feet=None)
        n = (0, 1, 2, 1)[i % 4]
        head(p, x + 3, 34 + n, 12, SKIN, "shut", 0, "o", hair=((226, 226, 222), "sides"))
        p.d.polygon([(x - 8, 43 + n), (x + 14, 43 + n), (x + 11, 62 + n), (x + 3, 74 + n), (x - 5, 62 + n)], fill=(236, 236, 232), outline=BLACK)
        p.d.ellipse([x + 1, 41 + n, x + 6, 46 + n], fill=(120, 40, 50), outline=BLACK)
        arm(p, x - 13, 50, [(-3, 12), (9, 20)], (80, 112, 104))
        arm(p, x + 14, 50, [(3, 12), (-8, 20)], (80, 112, 104))
    elif who == "eater":                    # a turban, a chicken leg
        body(p, x, 44, 84, 18, 25, (226, 150, 60), feet=None)
        head(p, x, 32, 13, TAN, "glad" if i % 2 else "dots", look if not i % 2 else 0, "grin" if i % 2 else "o", beard=((60, 44, 40), "tash"))
        hat(p, x, 32, 13, "turban", (70, 160, 160))
        hx, hy = (x - 13, 45) if i % 2 else (x - 20, 58)
        arm(p, x - 16, 50, [(-6, 10), (hx - x + 16, hy - 50)], (204, 130, 46))
        p.oval(hx - 9, hy - 13, hx + 3, hy - 2, (186, 104, 46)).line([(hx - 1, hy - 3), (hx + 2, hy + 3)], WHITE, 3)
        p.d.chord([x + 2, 60, x + 26, 82], 0, 180, fill=(210, 214, 224), outline=BLACK)
        p.disc(x + 9, 68, 4, (142, 60, 120)).disc(x + 18, 68, 4, (142, 60, 120)).disc(x + 14, 65, 4, (120, 170, 80))
    elif who == "glasses":                  # looks very closely
        body(p, x, 44, 84, 14, 20, (70, 100, 180), feet=None, belt=GOLD)
        head(p, x, 32, 12, SKIN, "dots", look, "o" if i % 2 else "smile", hair=((40, 34, 34), "cap"))
        k = -(i % 2) * 3
        for u in (-9, 2):
            p.d.ellipse([x + u - 5 + k, 25, x + u + 6 + k, 36], fill=(206, 232, 246), outline=BLACK, width=2)
        p.line([(x + 8 + k, 31), (x + 19, 52)], (120, 84, 40), 3)
        arm(p, x + 13, 50, [(8, 10), (6, 2)], (58, 84, 154))
        p.poly([(x - 5, 46), (x + 5, 46), (x, 60)], WHITE)
    elif who == "clapper":
        body(p, x, 44, 84, 14, 20, (208, 60, 70), feet=None)
        head(p, x, 32, 12, TAN, "glad", look, "grin", hair=((90, 54, 34), "mop"))
        d = (3, 11)[i % 2]
        arm(p, x - 13, 50, [(-6, 10), (13 - d, 14)], (180, 48, 58))
        arm(p, x + 13, 50, [(6, 10), (-13 + d, 14)], (180, 48, 58))
    elif who == "hat":                      # a hat nobody can see past
        head(p, x, 36, 12, SKIN, "glad", look, "smile", hair=((214, 160, 80), "long"), blush=True)
        body(p, x, 49, 84, 14, 21, (56, 130, 120), feet=None)
        p.poly([(x - 13, 28), (x - 16, 3), (x + 16, 3), (x + 13, 28)], (90, 176, 160))
        p.oval(x - 26, 23, x + 26, 32, (90, 176, 160)).box(x - 14, 19, x + 14, 24, GOLD)
        for u, v, c in ((-9, 9, RED), (3, 6, WHITE), (10, 13, (250, 214, 60)), (-2, 15, PINK)):
            p.disc(x + u, v, 5, c).disc(x + u, v, 1, GOLD, None)
    elif who == "cross":                    # sits behind the hat
        body(p, x, 44, 84, 14, 20, (128, 116, 170), feet=None)
        head(p, x, 32, 12, SKIN, "angry", (-3, 3)[i % 2], "sad", hair=((70, 50, 40), "cap"))
    elif who == "sheep":
        p.d.ellipse([x - 20, 44, x + 20, 92], fill=WHITE, outline=BLACK)
        for a, b in ((-15, 46), (15, 46), (-19, 60), (19, 60)):
            p.disc(x + a, b, 8, WHITE)
        p.d.ellipse([x - 16, 46, x + 16, 90], fill=WHITE)
        for k in (-1, 1):
            p.oval(x + k * 17 - 8, 24, x + k * 17 + 8, 32, (110, 98, 96))
        p.d.rounded_rectangle([x - 11, 18, x + 11, 46], 9, fill=(110, 98, 96), outline=BLACK)
        for a, b in ((-9, 18), (0, 14), (9, 18)):
            p.disc(x + a, b, 7, WHITE)
        p.d.rectangle([x - 8, 17, x + 8, 22], fill=WHITE)
        eyes(p, x - 1, 30, "wide", look, 5)
        p.d.arc([x - 5, 34, x + 3, 43], 10, 170, fill=WHITE)
        y = (0, -4)[i % 2]                  # a flag: a fan of David's
        p.line([(x + 18, 66), (x + 21, 30 + y)], DARKWOOD, 3)
        p.poly([(x + 21, 28 + y), (x + 4 + 8, 36 + y), (x + 21, 46 + y)], RED)
    return p


# ---------------------------------------------------------- rooms: the shell

def room(w, h, wall, floor, face=44, skirting=None, stripes=None):
    """An empty room: its far wall's front, and the floor (a colour, or a picture)."""
    p = Pic(w, h)
    if isinstance(floor, Pic):
        p.im.paste(floor.im.crop((0, 0, w, h)), (0, 0))
    else:
        p.d.rectangle([0, 0, w, h], fill=floor)
    p.d.rectangle([0, 0, w, face], fill=wall)
    if stripes:
        for x in range(0, w, 24):
            p.d.rectangle([x, 0, x + 11, face], fill=stripes)
    p.d.rectangle([0, face - 7, w, face], fill=skirting or shade(wall, 0.72))
    p.d.line([(0, face - 8), (w, face - 8)], fill=shade(wall, 0.5))
    p.d.line([(0, face), (w, face)], fill=BLACK, width=2)
    p.d.rectangle([0, face + 2, w, face + 9], fill=(0, 0, 0, 255))
    fl = floor.im.crop((0, face + 2, w, face + 10)) if isinstance(floor, Pic) else Image.new("RGBA", (w, 8), floor + (255,))
    p.im.paste(Image.eval(fl.convert("RGB"), lambda v: int(v * 0.82)), (0, face + 2))
    p.d = ImageDraw.Draw(p.im)
    return p


def put(p, im, x, y):
    """A thing standing at (x, y): the middle of its lower side."""
    im = im.im if isinstance(im, Pic) else im
    x0, y0 = int(round(x - im.width / 2)), int(round(y - im.height))
    a, b = max(0, -x0), max(0, -y0)
    if a < im.width and b < im.height and x0 < p.w and y0 < p.h:
        p.im.alpha_composite(im.crop((a, b, im.width, im.height)), (x0 + a, y0 + b))
    return p


def rug(p, x0, y0, x1, y1, c, trim=GOLD, fringe=True):
    if fringe:
        for y in range(int(y0) + 2, int(y1), 6):
            p.d.line([(x0 - 6, y), (x0, y)], fill=trim, width=2)
            p.d.line([(x1, y), (x1 + 6, y)], fill=trim, width=2)
    p.box(x0, y0, x1, y1, c)
    p.d.rectangle([x0 + 5, y0 + 5, x1 - 5, y1 - 5], outline=trim, width=2)
    return p


def stuck(deg, n=56):
    """A spear that has missed: its point in something."""
    p = Pic(12, n)
    p.box(5, 8, 7, n - 1, (192, 128, 64))
    p.poly([(6, 0), (9, 7), (6, 11), (3, 7)], STEEL)
    return turned(p, deg)


def potplant(c=(206, 110, 70), leaf=(86, 158, 84), h=64):
    p = Pic(56, h)
    for a in (-70, -40, -14, 14, 40, 70):
        t = math.radians(a)
        l = h * 0.62
        x, y = 28 + math.sin(t) * l * 0.62, h - 22 - math.cos(t) * l
        nx, ny = math.cos(t) * 5, math.sin(t) * 5
        p.poly([(28, h - 20), ((28 + x) / 2 - nx, (h - 20 + y) / 2 - ny), (x, y), ((28 + x) / 2 + nx, (h - 20 + y) / 2 + ny)], shade(leaf, 0.85 + 0.12 * (abs(a) % 3)))
    p.poly([(16, h - 24), (40, h - 24), (36, h - 1), (20, h - 1)], c).box(14, h - 28, 42, h - 22, shade(c, 1.15))
    return p


def palm(h=92):
    """In a tub, tall enough to fill a nook."""
    p = Pic(72, h)
    x = 36
    p.poly([(x - 4, h - 22), (x - 2, 34), (x + 3, 34), (x + 5, h - 22)], (170, 120, 76))
    for y in range(42, h - 24, 8):
        p.d.line([(x - 3, y), (x + 3, y - 2)], fill=(128, 86, 54), width=1)
    for k, (a, l) in enumerate(((-100, 30), (100, 30), (-62, 33), (62, 33), (-24, 31), (24, 31))):
        t = math.radians(a)
        u, v = x + l * math.sin(t), 34 - l * 0.9 * math.cos(t) + 6
        m, n = x + l * 0.6 * math.sin(t), 34 - l * math.cos(t) * 0.75 - 7
        p.poly([(x, 36)] + curve((x, 36), (m, n - 3), (u, v), 6) + curve((u, v), (m, n + 7), (x, 38), 6), (84 + 10 * (k // 2), 156 + 8 * (k // 2), 92))
        p.line(curve((x, 36), (m, n + 1), (u, v), 6), (58, 118, 70), 1)
    p.poly([(x - 16, h - 26), (x + 16, h - 26), (x + 12, h - 2), (x - 12, h - 2)], (70, 118, 196)).box(x - 18, h - 31, x + 18, h - 24, (96, 146, 216))
    p.d.line([(x - 14, h - 15), (x + 13, h - 15)], fill=WHITE, width=3)
    return p


def frame(w, h, back=(236, 220, 186), c=(214, 160, 58)):
    """A picture frame; what is drawn into it goes on from here."""
    p = Pic(w, h)
    p.box(0, 0, w - 1, h - 1, c).box(4, 4, w - 5, h - 5, back)
    p.d.line([(1, 1), (w - 2, 1)], fill=shade(c, 1.4))
    return p


def crate(w=44, h=36, c=(196, 144, 84)):
    p = Pic(w, h)
    p.box(0, 0, w - 1, h - 1, c)
    for y in range(9, h - 2, 9):
        p.line([(1, y), (w - 2, y)], shade(c, 0.75))
    p.box(3, 0, 8, h - 1, shade(c, 0.88)).box(w - 9, 0, w - 4, h - 1, shade(c, 0.88))
    return p


# -------------------------------------------- the practice range, and Saul's aim

def target():
    """On a stand; David's face is its middle, and not one spear in it."""
    p = Pic(124, 146)
    ground(p, 62, 138, 44, 7)
    p.line([(36, 100), (22, 140)], BLACK, 7).line([(36, 100), (22, 140)], WOOD, 5)
    p.line([(88, 100), (102, 140)], BLACK, 7).line([(88, 100), (102, 140)], WOOD, 5)
    for r, c in ((60, STRAW), (56, WHITE), (47, RED), (37, WHITE), (27, RED)):
        p.disc(62, 62, r, c)
    p.disc(62, 62, 19, CREAM)
    david(p, 62, 62, 12, "glad", "grin")
    return p


def trainer(i=0):
    """Behind the biggest shield there is; only his eyes show."""
    p = Pic(92, 92)
    k = (0, 2)[i % 2]
    ground(p, 44, 86, 30)
    for u in (-10, 10):
        p.oval(44 + u - 7, 78, 44 + u + 6, 88, (90, 62, 48))
    head(p, 44 + k, 24, 12, SKIN, "wide", -2, "flat")
    hat(p, 44 + k, 24, 12, "helmet", GREEN)
    p.d.ellipse([12 + k, 26, 76 + k, 84], fill=(70, 110, 170), outline=BLACK, width=2)
    p.d.ellipse([19 + k, 33, 69 + k, 77], outline=GOLD, width=2)
    p.poly(star_points(44 + k, 55, 15, 7, 6), GOLD)
    for u in (-1, 1):
        p.disc(44 + k + u * 25, 40, 4, SKIN)
    for x, y in ((6, 20), (82, 16), (86, 34)):          # he sweats
        p.d.polygon([(x, y - 4), (x + 3, y + 2), (x - 3, y + 2)], fill=(150, 210, 250), outline=BLACK) if i % 2 else None
    return p


def scoreboard():
    p = Pic(96, 40)
    p.box(0, 0, 95, 39, (170, 112, 62)).box(4, 4, 45, 35, (52, 74, 66)).box(50, 4, 91, 35, (52, 74, 66))
    digits(p, 17, 10, "0", WHITE, 3)
    digits(p, 58, 10, "99", (250, 170, 160), 3)
    return p


DIGITS = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001",
          "5": "111100111001111", "6": "111100111101111", "7": "111001010010010", "8": "111101111101111", "9": "111101111001111", ":": "000010000010000",
          "?": "111001010000010", "!": "010010010000010", "-": "000000111000000"}


def digits(p, x, y, text, c, k=2):
    for ch in text:
        for i, b in enumerate(DIGITS[ch]):
            if b == "1":
                p.d.rectangle([x + (i % 3) * k, y + (i // 3) * k, x + (i % 3) * k + k - 1, y + (i // 3) * k + k - 1], fill=c)
        x += 4 * k
    return x


def range_room(w, h):
    f = Pic(w, h)
    for y in range(0, h, 18):
        f.d.rectangle([0, y, w, y + 17], fill=(192, 172, 122) if (y // 18) % 2 else (184, 162, 114))
        f.d.line([(0, y), (w, y)], fill=(160, 138, 96))
    p = room(w, h, (108, 152, 112), f, 46, stripes=(118, 162, 120))
    put(p, scoreboard(), 236, 40)
    for x, d in ((128, 20), (166, -24), (318, 8), (30, -14)):            # in the wall
        put(p, stuck(180 + d, 50), x, 24 + 30)
    put(p, target(), 74, 196)
    for x, y, d in ((150, 118, 150), (178, 176, 208), (128, 222, 165), (24, 224, 200), (206, 128, 190), (222, 206, 160), (160, 246, 222)):
        ground(p, x, y + 2, 9, 3)
        put(p, stuck(d, 58), x, y + 4)
    q = potplant(h=70)                                                   # it has not missed the plant
    put(p, q, 288, 150)
    put(p, stuck(236, 54), 306, 118)
    # the basket of fresh spears, and the line nobody may step over
    for y in range(58, h, 16):
        p.d.rectangle([330, y, 335, y + 9], fill=WHITE)
    return p


# ---------------------------------------------------------- the king's bedroom

def teddy(k=1.0):
    p = Pic(62, 70)
    c, m = (186, 126, 74), (226, 184, 130)
    for u in (-1, 1):
        p.disc(31 + u * 15, 12, 7, c).disc(31 + u * 15, 12, 3, m, None)
        p.oval(31 + u * 22 - 7, 36, 31 + u * 22 + 7, 56, c)
    p.oval(12, 32, 50, 69, c).oval(20, 40, 42, 66, m, None)
    p.oval(11, 6, 51, 40, c).oval(22, 21, 40, 36, m)
    eyes(p, 31, 19, "dots", 0, 8)
    p.oval(27, 22, 35, 28, BLACK)
    p.line([(31, 28), (31, 31)], BLACK)
    p.poly([(22, 7), (20, -2 + 1), (26, 3), (31, -1 + 1), (36, 3), (42, 1), (40, 7)], GOLD)
    return p


def royal_bed():
    """A four-poster from the front; the king's side is empty, the bear's is not."""
    p = Pic(236, 210)
    p.d.rectangle([14, 190, 222, 200], fill=(0, 0, 0, 60))
    p.box(10, 10, 226, 120, (120, 60, 130))
    for x in range(22, 222, 20):
        p.line([(x, 12), (x, 120)], (104, 50, 114), 2)
    p.box(24, 56, 212, 128, (150, 92, 52))                                   # headboard
    p.poly([(98, 60), (94, 32), (106, 44), (118, 26), (130, 44), (142, 32), (138, 60)], GOLD)
    p.box(22, 92, 214, 190, WHITE)
    rbox(p, 34, 86, 108, 124, 12, (250, 244, 232))
    rbox(p, 126, 86, 202, 124, 12, (250, 244, 232))
    put(p, teddy(), 164, 146)
    p.box(18, 126, 218, 192, (196, 54, 92))
    p.box(18, 126, 218, 140, (250, 236, 214))
    for i in range(6):
        for j in range(2):
            p.poly(star_points(40 + 32 * i + 16 * (j % 2), 156 + 20 * j, 7, 3, 6), GOLD, None)
    p.d.ellipse([146, 128, 158, 138], fill=(186, 126, 74), outline=BLACK)
    p.d.ellipse([170, 128, 182, 138], fill=(186, 126, 74), outline=BLACK)
    p.box(8, 188, 228, 198, (150, 92, 52))
    p.box(4, 0, 232, 14, GOLD)
    for x in range(8, 230, 16):
        p.d.chord([x, 4, x + 16, 26], 0, 180, fill=(196, 54, 92), outline=BLACK)
    for x in (4, 222):
        p.box(x, 0, x + 10, 206, (222, 168, 62)).disc(x + 5, 1, 6, GOLD)
    return p


def crown_shelf():
    """A crown for every day of the week; today's is out."""
    p = Pic(256, 52)
    p.box(0, 34, 255, 41, WOOD).box(14, 41, 20, 49, DARKWOOD).box(236, 41, 242, 49, DARKWOOD)
    for i in range(7):
        x = 20 + 36 * i
        c = ((226, 170, 60), (214, 220, 230), (230, 130, 120), (120, 190, 220), (150, 200, 120), (200, 150, 220), (240, 210, 110))[i]
        if i == 3:
            p.d.ellipse([x - 11, 27, x + 11, 34], outline=(120, 90, 60))
        else:
            p.poly([(x - 12, 33), (x - 14, 13), (x - 6, 23), (x, 10), (x + 6, 23), (x + 14, 13), (x + 12, 33)], c)
            p.disc(x, 28, 2, RED, None)
    return p


def bunny_slippers():
    p = Pic(56, 40)
    for x in (4, 30):
        p.oval(x, 10, x + 21, 38, PINK).oval(x + 5, 20, x + 16, 36, (120, 60, 90))
        for u in (5, 15):
            p.oval(x + u - 3, 0, x + u + 3, 15, PINK).line([(x + u, 4), (x + u, 11)], WHITE, 2)
        p.disc(x + 7, 16, 1, BLACK).disc(x + 14, 16, 1, BLACK)
    return p


def rocking_horse():
    p = Pic(96, 84)
    p.d.arc([4, 20, 92, 82], 20, 160, fill=BLACK, width=8)
    p.d.arc([5, 21, 91, 81], 20, 160, fill=RED, width=6)
    for x in (28, 66):
        p.line([(x, 46), (x - 4 if x < 40 else x + 4, 72)], BLACK, 9).line([(x, 46), (x - 4 if x < 40 else x + 4, 72)], (230, 220, 206), 7)
    p.oval(18, 28, 74, 56, (238, 230, 216))
    p.poly([(60, 40), (68, 8), (80, 4), (92, 20), (88, 26), (78, 24), (74, 44)], (238, 230, 216))
    p.poly([(60, 38), (66, 8), (76, 2), (72, 12), (68, 38)], (150, 84, 48))
    rope(p, curve((20, 34), (6, 34), (8, 56), 6), (150, 84, 48), 5)
    p.disc(81, 13, 1, BLACK)
    p.poly([(36, 27), (58, 27), (56, 44), (38, 44)], (70, 110, 190))
    return p


def bedroom(w, h):
    f = Pic(w, h)
    for y in range(0, h, 26):
        for x in range(-26, w, 52):
            o = 26 if (y // 26) % 2 else 0
            f.d.rectangle([x + o, y, x + o + 51, y + 25], fill=(222, 186, 160) if ((x // 52) + y // 26) % 2 else (214, 176, 150), outline=(196, 156, 130))
    p = room(w, h, (150, 122, 186), f, 96, stripes=(160, 132, 196))
    for x in range(8, w, 48):
        for y in (16, 40, 64):
            p.poly(star_points(x + (24 if y == 40 else 0), y, 4, 2, 4), (190, 166, 220), None)
    put(p, crown_shelf(), 180, 74)
    rug(p, 270, 330, 560, 420, (92, 130, 200))
    put(p, royal_bed(), 420, 300)
    put(p, bunny_slippers(), 316, 330)
    # the bedside table: a candle, a glass with the king's teeth
    p.box(556, 196, 612, 204, WOOD).box(562, 204, 606, 250, (150, 98, 58))
    p.box(568, 212, 600, 226, (170, 114, 68)).disc(584, 219, 2, GOLD)
    p.box(570, 176, 576, 196, WHITE).box(566, 192, 580, 197, BRASS)
    p.box(588, 180, 602, 196, (200, 230, 246))
    p.d.chord([590, 184, 600, 193], 0, 180, fill=WHITE, outline=(220, 110, 120), width=2)
    put(p, rocking_horse(), 214, 260)
    # toys: a tower of blocks, a little drum
    for i, (x, y, c) in enumerate(((70, 250, RED), (96, 250, BLUE), (83, 226, GREEN), (122, 250, GOLD))):
        p.box(x - 12, y - 23, x + 11, y, c).box(x - 7, y - 18, x + 6, y - 5, shade(c, 1.3))
    put(p, drum(TEAL, 44), 160, 306)
    p.box(24, 96, 28, 150, BRASS)
    return p


# ---------------------------------------------------- the dungeon: a jail band

def jail_man(who, i=0):
    """The king's former musicians; they go on playing."""
    p = Pic(84, 92)
    x = 40
    ground(p, x, 87, 24)
    c = (226, 222, 214)
    body(p, x, 42, 82, 13, 17, c)
    for k in range(3):
        y = 48 + 11 * k
        w = 13 + 4 * (y - 42) / 40
        p.d.rectangle([x - w, y, x + w, y + 4], fill=(82, 88, 110))
    b = i % 2
    if who == "pots":
        head(p, x, 28 + b, 12, TAN, "glad", 0, "grin", hair=((60, 44, 40), "mop"), beard=((60, 44, 40), "full"))
        for u, r in ((-22, 11), (0, 14), (23, 10)):
            p.d.chord([x + u - r, 60, x + u + r, 60 + 2 * r], 0, 180, fill=IRON, outline=BLACK)
            p.d.ellipse([x + u - r, 60 + r - 4, x + u + r, 60 + r + 3], fill=shade(IRON, 1.3), outline=BLACK)
        arm(p, x - 13, 48, [(-9, 6), (0, -6 + 12 * b)], c)
        arm(p, x + 13, 48, [(9, 6), (0, 6 - 12 * b)], c)
        p.line([(x - 22, 48 + 12 * b), (x - 10, 58 + 8 * b)], WOOD, 3).line([(x + 22, 60 - 12 * b), (x + 10, 66 - 8 * b)], WOOD, 3)
    elif who == "horn":
        head(p, x, 28, 12, SKIN, "shut", 0, "flat", hair=((206, 206, 200), "long"), blush=True)
        body(p, x, 44, 82, 13, 17, c, feet=None)
        for k in range(3):
            y = 50 + 11 * k
            w = 13 + 4 * (y - 42) / 40
            p.d.rectangle([x - w, y, x + w, y + 4], fill=(82, 88, 110))
        d = -4 * b
        p.poly([(x + 2, 35), (x + 2, 38), (x + 26, 40 + d), (x + 40, 48 + d), (x + 40, 24 + d), (x + 26, 33 + d)], BRASS)
        arm(p, x + 13, 48, [(9, 2), (4, -8 + d)], c)
        arm(p, x - 13, 48, [(-3, 8), (18, -4)], c)
    else:                                   # sings
        head(p, x, 28 - b, 12, BROWN, "shut" if b else "glad", 0, "sing" if b else "o", hair=((40, 34, 34), "cap"))
        arm(p, x - 13, 48, [(-10, 2), (-8, -14 - 5 * b)], c)
        arm(p, x + 13, 48, [(10, 2), (8, -14 - 5 * b)], c)
    return p


def deaf_guard(i=0):
    """He has to listen to it all day: fingers in his ears."""
    p = Pic(76, 96)
    x = 38
    ground(p, x, 90, 22)
    body(p, x, 40, 84, 14, 16, (90, 130, 90), belt=GOLD)
    head(p, x, 27, 12, SKIN, "cross" if i % 2 else "shut", 0, "sad")
    hat(p, x, 27, 12, "helmet", GREEN)
    for k in (-1, 1):
        arm(p, x + k * 13, 46, [(k * 12, -2), (k * 3, -16)], (78, 114, 78))
    return p


def white_note(k, c=WHITE):
    p = Pic(26, 30)
    p.line([(9, 24), (9, 5)], BLACK, 5).line([(8, 5), (21, 3)], BLACK, 7)
    p.disc(6, 24, 5, c)
    p.line([(9, 24), (9, 5)], c, 3).line([(9, 5), (20, 3)], c, 4)
    if k:
        p.line([(20, 3), (20, 20)], BLACK, 5).disc(17, 20, 5, c).line([(20, 3), (20, 20)], c, 3)
    return p


def dungeon(w, h):
    f = Pic(w, h)
    for y in range(0, h, 24):
        for x in range(-24, w, 48):
            o = 24 if (y // 24) % 2 else 0
            f.d.rectangle([x + o, y, x + o + 47, y + 23], fill=(136, 148, 176) if (x // 48 + y // 24) % 3 else (126, 138, 166), outline=(108, 120, 148))
    p = room(w, h, (104, 114, 144), f, 40)
    for y in range(4, 32, 12):
        for x in range((y // 12 % 2) * 14, w, 28):
            p.d.rectangle([x, y, x + 27, y + 11], outline=(88, 98, 128))
    p.d.ellipse([500, 196, 604, 212], fill=(106, 114, 146))
    p.box(512, 150, 592, 158, WOOD).box(518, 158, 526, 204, DARKWOOD).box(578, 158, 586, 204, DARKWOOD)      # the guard's supper, and the keys
    put(p, food("ham"), 538, 152)
    put(p, food("jug"), 574, 151)
    for k in range(3):
        p.line([(470 + 12 * k, 48), (470 + 12 * k, 62)], (92, 66, 30), 3)
        p.d.ellipse([465 + 12 * k, 40, 475 + 12 * k, 50], outline=(92, 66, 30), width=3)
    for k in range(4):                      # how long already: on the wall
        for j in range(4):
            p.line([(16 + 34 * k + 6 * j, 12), (16 + 34 * k + 6 * j, 26)], (214, 220, 236), 2)
        p.line([(13 + 34 * k, 24), (38 + 34 * k, 14)], (214, 220, 236), 2)
    for x in (214, 368):                    # little windows with bars
        p.box(x, 6, x + 30, 26, (170, 216, 250))
        for k in (7, 15, 23):
            p.line([(x + k, 6), (x + k, 26)], BLACK, 2)
    return p


def bars(w, h):
    """A cell's front."""
    p = Pic(w, h)
    for x in range(4, w, 16):
        p.box(x - 1, 2, x + 2, h - 2, (74, 80, 98))
    p.box(0, 0, w - 1, 5, (92, 100, 120)).box(0, h - 7, w - 1, h - 1, (92, 100, 120))
    return p


# ----------------------------------------------- the workshop of wanted posters

HEB = {
    "m": ("1.11.", ".1..1", "1...1", "1...1", "1...1", "1.111"),
    "b": ("1111.", "...1.", "...1.", "...1.", "...1.", "11111"),
    "v": ("11", ".1", ".1", ".1", ".1", ".1"),
    "q": ("11111", "....1", "1...1", "1..1.", "1..1.", "1...."),
    "s": ("1.1.1", "1.1.1", "1.1.1", "1.1.1", "1.1.1", "11111"),
}


def hebrew(p, x, y, word, c=BLACK, k=1):
    """[word] from right to left, its last letter at x."""
    for ch in reversed(word):
        g = HEB[ch]
        for r, row in enumerate(g):
            for q, b in enumerate(row):
                if b == "1":
                    p.d.rectangle([x + q * k, y + r * k, x + q * k + k - 1, y + r * k + k - 1], fill=c)
        x += (len(g[0]) + 1) * k
    return x


def poster(kind, w=46, h=58):
    """WANTED: David, as seen by an artist who has never seen him."""
    p = Pic(w, h)
    p.box(0, 0, w - 1, h - 1, (250, 236, 200))
    hebrew(p, (w - 28) // 2, 4, "mbvqs", (150, 40, 40))
    x, y = w // 2, 31
    if kind == "good":
        david(p, x, y, 11, "dots", "smile")
    elif kind == "tash":
        david(p, x, y, 11, "angry", "flat")
        for k in (-1, 1):
            p.poly([(x, y + 4), (x + k * 11, y + 2), (x + k * 9, y + 9), (x, y + 7)], (60, 40, 40))
    elif kind == "upside":
        q = Pic(34, 34)
        david(q, 17, 19, 11, "wide", "o")
        p.im.alpha_composite(q.im.transpose(Image.ROTATE_180), (x - 17, y - 16))
    elif kind == "sheep":
        for a in range(8):
            t = a * math.pi / 4
            p.disc(x + 9 * math.cos(t), y - 4 + 8 * math.sin(t), 5, WHITE)
        rbox(p, x - 7, y - 8, x + 7, y + 11, 6, (96, 88, 88))
        eyes(p, x, y, "wide", 0, 4)
        for u in (-6, 0, 6):
            p.disc(x + u, y - 11, 5, ORANGE)
    elif kind == "monster":
        david(p, x, y, 12, "angry", "flat")
        p.box(x - 6, y + 5, x + 6, y + 10, WHITE)
        for u in (-3, 0, 3):
            p.line([(x + u, y + 5), (x + u, y + 10)], BLACK)
        for k in (-1, 1):
            p.poly([(x + k * 8, y - 11), (x + k * 13, y - 19), (x + k * 13, y - 8)], RED)
    elif kind == "top":                     # as the player knows him
        p.disc(x, y + 1, 11, ORANGE)
        for u in (-5, 0, 5):
            p.line([(x + u, y - 6), (x + u, y + 8)], shade(ORANGE, 0.78))
        p.oval(x - 15, y - 3, x - 9, y + 5, SKIN).oval(x + 9, y - 3, x + 15, y + 5, SKIN)
    elif kind == "scribble":
        p.disc(x, y, 11, None, (60, 60, 160))
        p.line([(x - 12, y - 8), (x - 6, y - 14), (x - 2, y - 7), (x + 3, y - 15), (x + 6, y - 7), (x + 12, y - 12)], ORANGE, 3)
        p.disc(x - 4, y - 2, 1, (60, 60, 160)).disc(x + 5, y - 3, 2, (60, 60, 160))
        p.d.arc([x - 7, y - 4, x + 7, y + 7], 20, 160, fill=RED, width=2)
    elif kind == "blank":
        digits(p, x - 5, y - 8, "?", (150, 40, 40), 4)
    if kind != "blank":
        for k in range(2):
            p.d.line([(8, h - 11 + 4 * k), (w - 9 - 8 * k, h - 11 + 4 * k)], fill=(170, 150, 120))
    return p


def painter_man(i=0):
    """With a beret and a palette, taking the measure."""
    p = Pic(88, 96)
    x = 46
    ground(p, x, 90, 24)
    body(p, x, 42, 84, 14, 20, (236, 232, 224), belt=(70, 90, 170))
    for u, v, c in ((-8, 58, RED), (6, 72, BLUE), (-4, 76, ORANGE), (9, 55, GREEN), (-12, 78, GOLD)):
        p.disc(x + u, v, 3, c, None)
    head(p, x, 29, 12, SKIN, "dots", -1, "flat", beard=((70, 46, 36), "tash"), hair=((70, 46, 36), "sides"))
    hat(p, x, 29, 12, "beret", (70, 90, 170))
    b = i % 2
    hx, hy = arm(p, x - 13, 48, [(-10, -2), (-10, -10 + 5 * b)], (214, 208, 198))
    p.line([(hx, hy), (hx - 13, hy - 7)], DARKWOOD, 3).disc(hx - 14, hy - 8, 3, ORANGE)
    p.d.ellipse([x + 12, 56, x + 40, 76], fill=(206, 150, 90), outline=BLACK)
    for u, v, c in ((18, 63, RED), (25, 60, BLUE), (32, 63, GOLD), (30, 70, GREEN), (21, 70, WHITE)):
        p.disc(x + u, v, 3, c)
    arm(p, x + 14, 48, [(7, 8), (6, 14)], (214, 208, 198))
    return p


def easel(kind="monster"):
    p = Pic(74, 110)
    for a, b in ((12, 2), (62, 72), (37, 37)):
        p.line([(37 + (a - 37) * 0.3, 2), (b, 108)], BLACK, 6).line([(37 + (a - 37) * 0.3, 2), (b, 108)], WOOD, 4)
    q = poster(kind)
    p.im.alpha_composite(q.im.resize((60, 76), Image.NEAREST), (7, 12))
    p.d.rectangle([7, 12, 66, 87], outline=BLACK)
    p.box(4, 87, 69, 92, WOOD)
    return p


def model(i=0):
    """A guard has to pose as David: an orange wig over the helmet."""
    p = Pic(84, 122)
    x = 42
    p.box(8, 104, 76, 120, (190, 150, 110)).d.ellipse([8, 96, 76, 112], fill=(214, 176, 134), outline=BLACK)
    for k in (-1, 1):
        p.box(x + k * 9 - 4, 88, x + k * 9 + 4, 103, STEEL)
    body(p, x, 46, 94, 14, 18, (240, 236, 226), belt=RED, feet=None)
    k = (0, 1)[i % 2]
    head(p, x, 32 + k, 12, SKIN, "dots", 0, "sad", beard=((60, 44, 40), "full"))
    p.box(x - 14, 26 + k, x + 14, 30 + k, STEEL)
    for u, v in ((-14, 22), (14, 22), (-12, 13), (12, 13), (-5, 8), (5, 8), (0, 14)):
        p.disc(x + u, v + k, 7, ORANGE)
    p.d.ellipse([x - 12, 10 + k, x + 12, 25 + k], fill=ORANGE)
    q = lute(0.62)
    p.im.alpha_composite(q.im.rotate(52, Image.NEAREST, expand=True), (x - 28, 48))
    arm(p, x - 14, 52, [(-7, 10), (10, 14)], (222, 216, 204))
    arm(p, x + 14, 52, [(8, 8), (-10, 4)], (222, 216, 204))
    return p


def paper_ball():
    p = Pic(16, 15)
    p.poly([(2, 5), (6, 1), (12, 2), (14, 8), (10, 13), (4, 12)], (250, 240, 214)).line([(5, 5), (9, 7), (7, 10)], (190, 176, 146))
    return p


def planks(size, c, bw=16, var=0.05, seed=5):
    """Boards lying across the picture."""
    w, h = size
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


def tiled(size, c1, c2, k=24, line=None):
    w, h = size
    p = Pic(w, h)
    for y in range(0, h, k):
        for x in range(0, w, k):
            p.d.rectangle([x, y, x + k - 1, y + k - 1], fill=c1 if (x // k + y // k) % 2 else c2, outline=line)
    return p


def poster_room(w, h):
    p = room(w, h, (236, 172, 84), planks((w, h), (206, 160, 112)), 84, stripes=(244, 182, 96))
    kinds = ["good", "tash", "upside", "sheep", "monster", "top", "scribble", "good", "sheep", "tash", "blank"]
    for i in range(w // 54 + 1):
        q = poster(kinds[i % len(kinds)])
        put(p, turned(q, ((i * 37) % 7) - 3), 34 + 54 * i, 74)
    put(p, easel("scribble"), 196, 250)
    # pots of orange: his hair takes a lot of it
    p.d.ellipse([92, 254, 130, 268], fill=ORANGE, outline=BLACK)
    for x, y, c in ((140, 226, BLUE), (110, 236, ORANGE), (132, 246, ORANGE), (96, 252, ORANGE)):
        p.box(x - 9, y - 16, x + 9, y, (190, 190, 198)).oval(x - 10, y - 21, x + 10, y - 11, c)
    rng = np.random.default_rng(4)
    for _ in range(9):
        put(p, paper_ball(), int(rng.integers(20, w - 20)), int(rng.integers(150, h - 6)))
    # a heap of finished ones
    put(p, crate(70, 30), 452, 268)
    for k in range(9):
        p.box(420 + (k * 5) % 7, 238 - 5 * k, 478 + (k * 5) % 7, 246 - 5 * k, (250, 236, 200))
    return p


# ------------------------------------------------------------ the royal bath

def duck(k=1.0, c=(250, 206, 60), crown=False):
    p = Pic(int(54 * k) + 2, int(50 * k) + 8)
    o = 6

    def b(x0, y0, x1, y1):
        return [x0 * k, y0 * k + o, x1 * k, y1 * k + o]
    p.d.ellipse(b(2, 18, 46, 46), fill=c, outline=BLACK)
    p.d.polygon([(4 * k, 26 * k + o), (0, 14 * k + o), (14 * k, 20 * k + o)], fill=c, outline=BLACK)
    p.d.ellipse(b(26, 2, 48, 26), fill=c, outline=BLACK)
    p.d.polygon([(45 * k, 12 * k + o), (54 * k, 15 * k + o), (45 * k, 20 * k + o)], fill=(240, 130, 50), outline=BLACK)
    p.d.ellipse(b(38, 8, 42, 13), fill=BLACK)
    p.d.arc(b(10, 22, 32, 40), 0, 180, fill=shade(c, 0.7), width=2)
    if crown:
        p.poly([(29 * k, 4 * k + o), (27 * k, 0), (33 * k, o - 2), (37 * k, 0), (41 * k, o - 2), (46 * k, 0), (44 * k, 4 * k + o)], (240, 130, 160))
    return p


def bather(i=0):
    """A guard off duty: helmet on, cucumber on his eyes."""
    p = Pic(120, 74)
    b = i % 2
    p.d.ellipse([10, 36 + b, 110, 73], fill=(160, 224, 236))
    p.oval(34, 34 + b, 86, 70, SKIN)
    for k in (-1, 1):
        rope(p, [(60 + k * 24, 46 + b), (60 + k * 46, 40 + b)], SKIN, 9)
    head(p, 60, 28 + b, 13, SKIN, "dots", 0, "smile", blush=True)
    for k in (-1, 1):
        p.disc(60 + k * 6, 27 + b, 5, (150, 206, 120)).disc(60 + k * 6, 27 + b, 2, (210, 236, 180), None)
    hat(p, 60, 28 + b, 13, "helmet", RED)
    for x, y, r in ((30, 62, 9), (44, 65, 8), (60, 63, 10), (77, 65, 8), (92, 62, 9)):
        p.disc(x, y, r, WHITE)
    for x, y, r in ((36, 64, 8), (52, 65, 8), (70, 65, 8), (85, 64, 8)):
        p.disc(x, y, r, WHITE, None)
    return p


def bubble(r):
    p = Pic(2 * r + 3, 2 * r + 3)
    p.disc(r + 1, r + 1, r, (214, 240, 250, 150), (90, 150, 190)).d.arc([4, 4, 2 * r - 3, 2 * r - 3], 190, 260, fill=WHITE, width=2)
    return p


def bath(w, h):
    p = room(w, h, (96, 188, 196), tiled((w, h), (196, 232, 232), (176, 220, 224), 24, (150, 204, 210)), 54, stripes=(112, 200, 206))
    for x in range(0, w, 24):               # a frieze of waves
        p.d.arc([x, 20, x + 23, 40], 180, 360, fill=WHITE, width=3)
    x0, y0, x1, y1 = w - 506, 110, w - 60, h - 40            # the pool, marble around it
    rbox(p, x0 - 16, y0 - 16, x1 + 16, y1 + 16, 34, (250, 246, 236))
    rbox(p, x0, y0, x1, y1, 24, (84, 182, 212))
    p.d.rounded_rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 14], 12, fill=(58, 150, 186))
    rng = np.random.default_rng(12)
    for _ in range(16):
        x, y = int(rng.integers(x0 + 20, x1 - 50)), int(rng.integers(y0 + 24, y1 - 12))
        p.d.arc([x, y, x + 26, y + 9], 180, 360, fill=(160, 222, 236), width=2)
    for _ in range(46):                     # foam in a corner
        t, r = rng.random(), rng.integers(9, 18)
        x, y = x1 - 20 - 150 * t * rng.random(), y1 - 14 - 90 * (1 - t) * rng.random()
        p.disc(x, y, int(r), WHITE, (150, 200, 214))
    # his clothes, folded; his boots, and those of a much bigger man
    x, y = w - 562, 210
    p.box(x - 26, y - 4, x + 26, y + 4, WOOD).box(x - 22, y + 4, x - 16, y + 20, WOOD).box(x + 16, y + 4, x + 22, y + 20, WOOD)
    for k, c in enumerate((RED, WHITE, (110, 84, 70))):
        p.box(x - 18, y - 12 - 8 * k, x + 18, y - 4 - 8 * k, c)
    for k, (u, r) in enumerate(((x - 14, 1.0), (x + 4, 1.0), (x - 66, 1.9), (x - 34, 1.9))):
        v = y + 52
        p.poly([(u, v - 20 * r), (u + 9 * r, v - 20 * r), (u + 9 * r, v - 7 * r), (u + 15 * r, v - 4 * r), (u + 15 * r, v), (u, v)], (120, 78, 52) if r == 1 else (92, 62, 60))
    for k, c in enumerate(((240, 130, 150), WHITE, (120, 160, 220))):
        p.box(w - 42, 176 + 14 * k, w - 12, 189 + 14 * k, c)
    return p


# ------------------------------------------- the smithy: where all the spears come from

def smith(i=0):
    p = Pic(112, 112)
    x = 58
    ground(p, x, 104, 30)
    p.poly([(12, 74), (52, 74), (52, 82), (40, 86), (42, 98), (20, 98), (22, 86), (6, 80)], IRON)
    p.box(24, 68, 62, 72, (250, 140, 60) if i % 3 else (255, 210, 120))
    body(p, x + 8, 44, 98, 17, 19, (120, 84, 60), apron=(166, 112, 70), belt=(80, 54, 40))
    head(p, x + 8, 30, 13, TAN, "angry" if i % 3 == 2 else "dots", -2, "flat", hair=((60, 44, 40), "sides"), beard=((60, 44, 40), "full"))
    up = i % 3
    if up == 0:                             # the hammer is down
        hx, hy = arm(p, x - 6, 50, [(-12, 4), (-8, 8)], TAN, TAN, 8)
        p.line([(hx, hy), (hx - 6, hy + 2)], WOOD, 4)
        p.box(hx - 17, hy - 2, hx - 5, hy + 9, STEEL)
        for a in (200, 235, 270, 305, 340):
            t = math.radians(a)
            p.line([(34 + 10 * math.cos(t), 66 + 9 * math.sin(t)), (34 + 22 * math.cos(t), 66 + 20 * math.sin(t))], (255, 214, 90), 3)
    elif up == 1:
        hx, hy = arm(p, x - 6, 50, [(-14, -4), (-3, -16)], TAN, TAN, 8)
        p.line([(hx, hy), (hx - 4, hy - 10)], WOOD, 4)
        p.box(hx - 12, hy - 20, hx + 2, hy - 9, STEEL)
    else:
        hx, hy = arm(p, x - 6, 50, [(-12, -10), (6, -20)], TAN, TAN, 8)
        p.line([(hx, hy), (hx + 8, hy - 8)], WOOD, 4)
        p.box(hx + 3, hy - 20, hx + 16, hy - 8, STEEL)
    arm(p, x + 24, 50, [(6, 12), (-10, 20)], TAN, TAN, 8)
    return p


def grinder(i=0):
    """A spear gets its point; sparks fly."""
    p = Pic(96, 82)
    ground(p, 48, 76, 38, 6)
    for u in (18, 42):
        p.line([(28, 46), (u, 76)], BLACK, 7).line([(28, 46), (u, 76)], WOOD, 5)
    p.disc(30, 42, 22, (178, 176, 170)).disc(30, 42, 5, IRON)
    a = i * 0.7
    p.line([(30 - 17 * math.cos(a), 42 - 17 * math.sin(a)), (30 + 17 * math.cos(a), 42 + 17 * math.sin(a))], (120, 118, 114), 2)
    p.line([(36, 20), (92, 8)], BLACK, 5).line([(36, 20), (92, 8)], (192, 128, 64), 3)
    p.poly([(26, 23), (36, 17), (38, 23)], STEEL)
    for k in range(5):
        t = math.radians(200 + 16 * k + 7 * i)
        r = 12 + (k * 7 + i * 5) % 14
        p.line([(26, 22), (26 + r * math.cos(t), 22 + r * math.sin(t))], ((255, 214, 90), (255, 160, 50))[(k + i) % 2], 2)
    return p


def barrel_of_spears(n=7):
    p = Pic(70, 112)
    ground(p, 35, 104, 26, 6)
    for k in range(n):
        u = (k - (n - 1) / 2)
        x0, x1 = 35 + u * 4, 35 + u * 8
        y = 4 + (k * 5) % 9
        p.line([(x0, 66), (x1, y + 10)], BLACK, 5).line([(x0, 66), (x1, y + 10)], (192, 128, 64), 3)
        p.poly([(x1 + u * 0.4, y), (x1 + 4, y + 9), (x1, y + 14), (x1 - 4, y + 9)], STEEL)
    p.poly([(12, 60), (58, 60), (62, 80), (57, 104), (13, 104), (8, 80)], (170, 112, 64))
    for x in (22, 35, 48):
        p.line([(x, 60), (x, 104)], (140, 90, 50))
    p.box(10, 68, 60, 72, IRON).box(10, 92, 60, 96, IRON)
    p.d.ellipse([12, 55, 58, 66], outline=BLACK)
    return p


def fire(i):
    p = Pic(64, 46)
    k = (0, 4, -4)[i % 3]
    p.poly([(4, 44), (8, 24), (16, 30), (22 + k, 8), (32, 24), (40 - k, 3), (48, 26), (55, 18), (60, 44)], (255, 140, 40))
    p.d.polygon([(14, 44), (20, 30), (26 + k / 2, 22), (33, 34), (40 - k / 2, 18), (47, 34), (50, 44)], fill=(255, 220, 90))
    return p


def smithy(w, h):
    f = Pic(w, h)
    for y in range(0, h, 30):
        for x in range(-30, w, 60):
            o = 30 if (y // 30) % 2 else 0
            f.d.rectangle([x + o, y, x + o + 59, y + 29], fill=(164, 168, 182) if (x // 60 + y // 30) % 2 else (154, 158, 172), outline=(134, 138, 152))
    p = room(w, h, (124, 120, 140), f, 60)
    for y in range(4, 52, 12):
        for x in range((y // 12 % 2) * 16, w, 32):
            p.d.rectangle([x, y, x + 31, y + 11], outline=(106, 102, 122))
    for x0 in (30, 330):                    # rack upon rack
        p.box(x0, 12, x0 + 170, 17, WOOD).box(x0, 40, x0 + 170, 45, WOOD)
        for k in range(10):
            spear(p, x0 + 12 + 16 * k, 0, 56)
    p.poly([(214, 66), (220, 0), (300, 0), (306, 66)], (182, 92, 74))         # the forge
    p.box(204, 62, 316, 130, (182, 92, 74))
    for y in range(66, 130, 12):
        for x in range(204 + (y // 12 % 2) * 12, 316, 24):
            p.d.line([(x, y), (x, y + 12)], fill=(150, 70, 58))
        p.d.line([(205, y), (315, y)], fill=(150, 70, 58))
    p.d.pieslice([224, 70, 296, 150], 180, 360, fill=(70, 34, 40), outline=BLACK)
    p.d.rectangle([224, 110, 296, 128], fill=(70, 34, 40))
    p.box(200, 128, 320, 138, (150, 150, 160))
    for x, y in ((60, 176), (120, 196), (70, 262), (138, 286), (60, 350), (250, 400), (330, 420), (420, 430)):
        put(p, barrel_of_spears(5 + (x * 7) % 4), x, y)
    for x, y in ((520, 180), (584, 176), (596, 440), (536, 470)):
        put(p, barrel_of_spears(5 + (x * 7) % 4), x, y)
    p.d.ellipse([398, 480, 500, 500], fill=(120, 122, 138))
    for k in range(6):                      # a heap of them, not even tied up yet
        y = 488 - 7 * k
        p.line([(396 + 4 * k, y), (500 - 5 * k, y - 2)], BLACK, 6).line([(396 + 4 * k, y), (500 - 5 * k, y - 2)], (192, 128, 64), 4)
        p.poly([(510 - 5 * k, y - 2), (500 - 5 * k, y - 6), (500 - 5 * k, y + 2)], STEEL)
    for x, y in ((275, 266), (250, 300), (300, 300)):
        put(p, crate(48, 38), x, y)
        p.poly([(x - 9, y - 10), (x - 11, y - 24), (x - 4, y - 17), (x, y - 26), (x + 4, y - 17), (x + 11, y - 24), (x + 9, y - 10)], GOLD)
    return p


# ---------------------------------------------------------------- the kitchen

def cook(who, i=0):
    """Behind the counter; the counter hides what is below the belt."""
    p = Pic(92, 78)
    x = 46
    b = i % 2
    if who == "stir":
        body(p, x, 42, 84, 15, 20, WHITE, feet=None)
        head(p, x, 32, 12, TAN, "dots", (-1, 1)[b], "smile", beard=((50, 38, 36), "tash"))
        hat(p, x, 32, 12, "chef")
        rope(p, [(x - 13, 48), (x - 24, 52), (x - 20 + 7 * b, 58)], (236, 234, 226), 6)
        rope(p, [(x + 13, 48), (x + 22, 54), (x + 6 + 5 * b, 58)], (236, 234, 226), 6)
        p.line([(x - 8 + 8 * b, 50), (x - 14 + 14 * b, 72)], WOOD, 4)
    elif who == "toss":                     # and the pancake stays up
        body(p, x, 42, 84, 14, 19, WHITE, feet=None)
        head(p, x, 32, 12, SKIN, "wide", 1, "o", hair=((190, 100, 50), "sides"))
        hat(p, x, 32, 12, "chef")
        rope(p, [(x + 12, 48), (x + 20, 52), (x + 26, 46 - 3 * b)], (236, 234, 226), 6)
        p.line([(x + 24, 46 - 3 * b), (x + 30, 44 - 3 * b)], DARKWOOD, 4)
        p.oval(x + 28, 39 - 3 * b, x + 45, 47 - 3 * b, IRON)
    elif who == "taste":
        body(p, x, 42, 84, 18, 25, WHITE, feet=None)
        head(p, x, 32, 13, SKIN, "glad" if b else "dots", 0, "grin" if b else "o", blush=True)
        hat(p, x, 32, 13, "chef")
        d = (10, 0)[b]
        rope(p, [(x - 16, 50), (x - 24, 58), (x - 8, 47 + d)], (236, 234, 226), 6)
        p.line([(x - 9, 46 + d), (x - 3, 42 + d)], STEEL, 4)
    elif who == "chase":                    # a net, and despair
        body(p, x, 42, 84, 14, 19, WHITE, feet=None)
        head(p, x, 32, 12, SKIN, "angry", (-3, 3)[b], "sing")
        hat(p, x, 32, 12, "chef")
        s = (-1, 1)[b]
        rope(p, [(x + 13, 48), (x + 24, 44), (x + 26, 30)], (236, 234, 226), 6)
        rope(p, [(x - 13, 48), (x - 24, 44), (x - 26, 30)], (236, 234, 226), 6)
        p.disc(x + 26, 28, 4, SKIN).disc(x - 26, 28, 4, SKIN)
        p.line([(x + s * 26, 34), (x + s * 26, 10)], DARKWOOD, 3)
        p.d.ellipse([x + s * 26 - 12, 0, x + s * 26 + 12, 14], outline=BLACK, width=3)
        p.d.ellipse([x + s * 26 - 10, 2, x + s * 26 + 10, 12], fill=(240, 240, 240, 150))
    return p


def pot_cook(i=0):
    p = Pic(92, 96)
    p.im.alpha_composite(cook("stir", i).im, (0, 0))
    put(p, food("pot"), 46, 95)
    x = 44 + 8 * (i % 2)
    p.line([(x, 52), (x - 4 + 8 * (i % 2), 66)], WOOD, 4)
    return p


def pancake(i):
    p = Pic(40, 74)
    y = (52, 26, 8, 6, 24, 50)[i]
    if i in (0, 5):
        p.oval(8, y, 32, y + 7, (232, 180, 96))
    elif i in (1, 4):
        p.oval(8, y, 32, y + 14, (232, 180, 96)).oval(12, y + 3, 28, y + 11, (214, 150, 70), None)
    else:
        p.oval(8, y, 32, y + 20, (232, 180, 96)).oval(12, y + 3, 28, y + 17, (214, 150, 70), None)
    return p


def chicken(i=0):
    """Runs to the right, for its life."""
    p = Pic(66, 60)
    b = i % 2
    ground(p, 32, 55, 20, 4)
    for x, d in ((28, -7 if b else 6), (36, 7 if b else -5)):
        p.line([(x, 42), (x + d, 54), (x + d + 5, 54)], BLACK, 5).line([(x, 42), (x + d, 54), (x + d + 5, 54)], (240, 150, 50), 3)
    p.poly([(14, 32), (2, 16), (12, 18), (10, 8), (24, 24)], WHITE)
    p.oval(10, 20, 48, 48, WHITE)
    p.poly([(36, 30), (42, 8), (54, 8), (56, 20), (48, 38)], WHITE)
    p.d.rectangle([38, 26, 47, 38], fill=WHITE)
    p.poly([(42, 9), (42, 1), (47, 5), (50, 0), (53, 5), (57, 2), (55, 11)], RED)
    p.poly([(55, 14), (65, 17), (55, 21)], (246, 180, 60))
    p.oval(54, 21, 60, 29, RED)
    p.disc(50, 14, 4, WHITE).disc(51, 14, 1, BLACK)
    w = [(18, 32), (6, 20 if b else 44), (30, 40)] if b else [(18, 30), (4, 40), (32, 40)]
    p.poly(w, (232, 232, 226))
    return p


def food(kind):
    p = Pic(52, 40)
    if kind == "loaf":
        p.oval(4, 14, 48, 38, (220, 154, 82))
        for x in (16, 25, 34):
            p.line([(x - 3, 18), (x + 3, 27)], (250, 214, 150), 3)
    elif kind == "pie":
        p.oval(3, 14, 49, 39, (210, 214, 224)).oval(8, 12, 44, 33, (226, 164, 90))
        p.line([(12, 20), (40, 26)], (180, 116, 56), 2).line([(14, 28), (38, 17)], (180, 116, 56), 2)
    elif kind == "fish":
        p.oval(4, 18, 48, 38, (210, 214, 224)).oval(8, 19, 38, 34, (110, 150, 190)).poly([(36, 26), (47, 18), (46, 34)], (110, 150, 190))
        p.disc(15, 25, 2, WHITE)
    elif kind == "veg":
        for x, y, c in ((12, 28, (224, 70, 60)), (26, 30, (240, 150, 50)), (38, 27, (110, 170, 80)), (19, 20, (140, 90, 160)), (32, 19, (224, 70, 60))):
            p.disc(x, y, 8, c)
        for x, y in ((12, 21), (32, 12)):
            p.line([(x, y), (x + 2, y - 4)], (70, 130, 60), 2)
    elif kind == "cake":
        p.box(6, 22, 46, 38, (250, 200, 210)).box(13, 10, 39, 22, WHITE)
        for x in range(9, 46, 7):
            p.disc(x, 24, 3, WHITE, None)
        p.disc(26, 8, 4, RED).line([(6, 30), (46, 30)], RED, 2)
    elif kind == "cheese":
        p.oval(4, 16, 48, 38, (246, 206, 90)).poly([(26, 27), (50, 20), (50, 34)], (0, 0, 0, 0), None)
        for x, y in ((14, 26), (22, 32), (24, 21)):
            p.disc(x, y, 3, (226, 178, 60))
    elif kind == "pot":
        p.box(6, 12, 46, 38, IRON).oval(4, 6, 48, 20, shade(IRON, 1.25)).oval(9, 9, 43, 17, (214, 120, 60))
        p.disc(20, 12, 2, (240, 180, 90), None).disc(32, 13, 2, (120, 170, 80), None)
    elif kind == "jug":
        p.d.arc([28, 12, 46, 30], 270, 90, fill=BLACK, width=6)
        p.d.arc([29, 13, 45, 29], 270, 90, fill=(120, 160, 210), width=4)
        p.poly([(14, 8), (32, 8), (36, 22), (32, 38), (14, 38), (10, 22)], (120, 160, 210)).box(12, 5, 34, 9, (120, 160, 210))
    elif kind == "ham":
        p.oval(4, 12, 36, 38, (206, 98, 82)).oval(10, 17, 28, 33, (232, 140, 118), None).line([(34, 20), (46, 14)], BLACK, 7).line([(34, 20), (46, 14)], WHITE, 5)
        p.disc(47, 12, 3, WHITE)
    return p


def pan(k=0, c=IRON):
    p = Pic(30, 48)
    p.line([(15, 2), (15, 24)], BLACK, 5).line([(15, 2), (15, 24)], shade(c, 0.8), 3)
    p.disc(15, 33, 12 + k, c).disc(15, 33, 8 + k, shade(c, 1.3), None)
    return p


def sausages(n=6, c=(196, 86, 66)):
    """A chain of them, hung up at both ends."""
    w = 20 * n + 14
    p = Pic(w, 44)
    pts = curve((7, 6), (w / 2, 58), (w - 7, 6), n)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        rope(p, [(x0 + (x1 - x0) * 0.16, y0 + (y1 - y0) * 0.16), (x0 + (x1 - x0) * 0.84, y0 + (y1 - y0) * 0.84)], c, 8)
    return p


def kitchen_wall(w, h):
    """Behind the counter: pans, shelves, the oven."""
    p = Pic(w, h)
    p.im.paste(tiled((w, h), (240, 244, 246), (222, 232, 238), 16, (204, 216, 224)).im, (0, 0))
    p.d = ImageDraw.Draw(p.im)
    p.d.rectangle([0, 0, w, 6], fill=(92, 140, 160))
    p.line([(0, 14), (w, 14)], BLACK, 4).line([(0, 14), (w, 14)], BRASS, 2)
    x = 26
    k = 0
    while x < w - 20:
        if 384 < x < 588:
            x = 600
            continue
        kind = ("pan", "pan", "ham", "pan", "saus", "jar", "pan", "pan")[k % 8]
        if kind == "pan":
            q = pan((k * 5) % 4 - 1, (IRON, (200, 120, 80), IRON, (200, 120, 80))[k % 4])
            p.im.alpha_composite(q.im, (x - 15, 12))
            x += 38
        elif kind == "ham":
            q = turned(food("ham"), -70)
            p.im.alpha_composite(q, (x - q.width // 2 + 6, 8))
            x += 46
        elif kind == "saus":
            q = sausages(5)
            p.im.alpha_composite(q.im, (x - 14, 10))
            x += 114
        else:
            p.box(x - 10, 46, x + 68, 51, WOOD)
            for j, c in enumerate(((214, 90, 80), (120, 170, 90), (230, 180, 90), (140, 110, 180))):
                p.box(x - 7 + 19 * j, 28, x + 7 + 19 * j, 45, c).box(x - 6 + 19 * j, 24, x + 6 + 19 * j, 28, CREAM)
            x += 92
        k += 1
    # the great oven
    p.poly([(412, 98), (412, 34), (440, 6), (540, 6), (568, 34), (568, 98)], (196, 104, 82))
    for y in range(18, 98, 12):
        p.d.line([(414 if y > 34 else 446 - y, y), (566 if y > 34 else 534 + y, y)], fill=(164, 80, 64))
    p.d.pieslice([446, 28, 534, 128], 180, 360, fill=(66, 32, 40), outline=BLACK, width=2)
    p.d.rectangle([447, 78, 533, 98], fill=(66, 32, 40))
    return p


def counter(w, items, front=(84, 150, 160)):
    """What parts the cooks from the way: a board with food on it, and its front."""
    p = Pic(w, 84)
    p.box(0, 56, w - 1, 83, front)
    for x in range(0, w, 48):
        p.d.rectangle([x + 6, 62, x + 41, 78], outline=shade(front, 0.72))
        p.disc(x + 24, 66, 2, GOLD, None)
    p.box(0, 36, w - 1, 56, (226, 178, 118))
    p.line([(1, 38), (w - 2, 38)], (244, 206, 154), 2)
    for x, k in items:
        put(p, food(k), x, 53)
    return p


def work_table(w, h):
    """In the middle of the kitchen: the cook stands behind it; what runs about
    on it is put on in the game."""
    p = Pic(w, h)
    # what stands left and right of the cook
    p.d.rounded_rectangle([2, 4, w - 3, h - 3], 8, fill=(108, 150, 152), outline=BLACK)
    for x in (8, w - 62):
        p.poly([(x + 2, 26), (x + 50, 26), (x + 46, 70), (x + 6, 70)], (176, 118, 68)).box(x, 22, x + 52, 28, (196, 138, 84))
    for x, y, c in ((18, 18, (236, 220, 170)), (30, 15, (236, 220, 170)), (42, 19, (236, 220, 170)), (24, 9, (236, 220, 170)), (36, 8, (236, 220, 170))):
        p.disc(x + 4, y + 2, 7, c)
    for x, y, c in ((w - 50, 17, (224, 70, 60)), (w - 38, 14, (110, 170, 80)), (w - 24, 18, (224, 70, 60)), (w - 44, 7, (240, 150, 50)), (w - 30, 6, (224, 70, 60))):
        p.disc(x, y + 2, 7, c)
    p.box(2, 148, w - 3, h - 3, (150, 98, 58))
    for x in range(10, w - 40, 56):
        p.box(x, 153, x + 46, h - 9, (170, 114, 70)).disc(x + 23, 165, 3, GOLD)
    p.box(0, 66, w - 1, 150, (232, 186, 126))
    p.d.rectangle([4, 70, w - 5, 146], outline=(210, 160, 100))
    for x, y in ((40, 82), (150, 88), (90, 138), (196, 134)):
        p.line([(x, y), (x + 34, y)], (210, 160, 100))
    for x, y, r in ((30, 132, 5), (56, 84, 4), (200, 82, 4), (128, 128, 5), (170, 120, 3)):      # spilt flour, and feathers
        p.disc(x, y, r, WHITE, None)
    return p


def bread_oven(w, h):
    """A dome of clay; loaves lie on its shelf."""
    p = Pic(w, h)
    c = (214, 132, 92)
    p.d.ellipse([4, h - 30, w - 4, h - 2], fill=(0, 0, 0, 60))
    dome = [(w / 2 - (w / 2 - 5) * math.cos(t), 84 - 78 * math.sin(t)) for t in (i * math.pi / 24 for i in range(25))]
    p.poly(dome + [(w - 5, h - 18), (4, h - 18)], c)
    for x, y in ((26, 56), (50, 28), (96, 30), (118, 60), (20, 96), (124, 98), (74, 18)):
        p.d.arc([x - 9, y - 5, x + 9, y + 7], 200, 340, fill=(184, 104, 72), width=2)
    q = [(w / 2 - 35 * math.cos(t), 90 - 40 * math.sin(t)) for t in (i * math.pi / 16 for i in range(17))]
    p.poly(q + [(w / 2 + 35, h - 22), (w / 2 - 35, h - 22)], (66, 32, 40))
    p.box(14, h - 26, w - 15, h - 12, (170, 170, 178))
    return p


def smoke(i):
    p = Pic(40, 44)
    for k in range(3):
        y = 36 - k * 13 - (i % 4) * 3
        r = 5 + k * 2
        x = 20 + (5, -4, 4)[k] * (1 if i % 2 else -1) * 0.5
        if y - r > 0:
            p.d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 150 - 36 * k))
    return p


def pantry_wall(w, h):
    """Shelves full of what a king eats between meals."""
    p = Pic(w, h)
    p.d.rectangle([0, 0, w, h], fill=(206, 176, 140))
    for y in (24, h - 3):
        p.box(0, y, w, y + 4, WOOD)
    for i, x in enumerate(range(8, w - 8, 18)):
        c = ((214, 90, 80), (120, 170, 90), (240, 200, 90), (140, 110, 180), (110, 170, 200))[i * 3 % 5]
        p.box(x - 6, 9, x + 6, 23, c).box(x - 5, 5, x + 5, 9, CREAM)
    x = 22
    for k in ("cheese", "loaf", "jug", "cheese", "ham"):
        if x > w - 20:
            break
        put(p, food(k), x, h - 3)
        x += 48
    return p


# ---------------------------------------------------------------- the library

BOOKS = ((196, 70, 66), (70, 110, 170), (96, 150, 90), (226, 170, 80), (130, 90, 160), (70, 150, 150), (180, 110, 70), (230, 220, 196))


def books(w, h, seed=2, gap=True):
    """A row of them, h pixels high."""
    p = Pic(w, h)
    rng = np.random.default_rng(seed)
    x = 1
    while x < w - 6:
        n = int(rng.integers(5, 11))
        t = int(rng.integers(0, h // 3))
        c = BOOKS[int(rng.integers(0, len(BOOKS)))]
        if gap and rng.random() < 0.08:
            x += 8
            continue
        p.box(x, t, min(w - 1, x + n), h - 1, c)
        if n > 6:
            p.d.line([(x + 2, t + 5), (min(w - 2, x + n - 2), t + 5)], fill=shade(c, 1.45), width=2)
        x += n
    return p


def shelf_wall(w, h):
    p = Pic(w, h)
    p.d.rectangle([0, 0, w, h], fill=(120, 76, 48))
    n = max(1, round(h / 26))
    for r in range(n):
        y1 = int((r + 1) * h / n) - 1
        hh = int(h / n) - 5
        for x in range(0, w - 12, 116):
            q = books(min(110, w - x - 4), hh, seed=r * 31 + x)
            p.im.alpha_composite(q.im, (x + 4, y1 - 3 - hh))
        p.box(-1, y1 - 3, w, y1, (170, 114, 70))
    for x in range(0, w, 116):
        p.box(x - 1, -1, x + 3, h, (170, 114, 70))
    return p


def open_book(w=44):
    p = Pic(w, 30)
    p.box(0, 4, w - 1, 29, (150, 60, 60))
    for s in (0, 1):
        x0 = 2 + s * (w // 2 - 1)
        p.box(x0, 1, x0 + w // 2 - 3, 26, (252, 246, 228))
        for k in range(4):
            p.d.line([(x0 + 4, 6 + 5 * k), (x0 + w // 2 - 7, 6 + 5 * k)], fill=(170, 160, 140))
    return p


def reading_table(w, h, who):
    p = Pic(w, h)
    p.d.rounded_rectangle([0, 0, w - 1, h - 1], 5, fill=(150, 96, 58), outline=BLACK)
    p.box(3, 2, w - 4, h - 11, (196, 136, 84))
    if who == "worm":
        put(p, books(44, 26, 5, False), 28, 36)
        put(p, open_book(), 130, 36)
        put(p, books(32, 22, 9, False), 172, 36)
    else:                                   # asleep over it
        for k, (x, c) in enumerate(((22, 0), (26, 1), (21, 3), (25, 4))):
            p.box(x - 18, 28 - 6 * k, x + 20, 34 - 6 * k, BOOKS[c])
        put(p, open_book(50), 96, 38)
        p.disc(96, 19, 13, (200, 130, 70))
        for a in range(-40, 41, 20):
            t = math.radians(a)
            p.line([(96, 17), (96 + 11 * math.sin(t), 17 + 11 * math.cos(t))], (170, 104, 54))
        for k in (-1, 1):
            rope(p, curve((96 + k * 12, 32), (96 + k * 30, 34), (96 + k * 24, 18), 6), (110, 150, 100), 7)
            p.disc(96 + k * 24, 16, 4, SKIN)
        p.box(156, 14, 162, 33, WHITE).box(150, 32, 168, 36, BRASS)
    return p


def bookworm(i=0):
    """Green, with glasses, eats its way through literature."""
    p = Pic(52, 44)
    b = i % 2
    for k, (x, y) in enumerate(((44, 36), (36, 34 - 3 * b), (28, 36), (20, 30))):
        p.disc(x, y, 7, (120, 190, 80) if k % 2 else (140, 206, 96))
    p.disc(14, 19 + b, 11, (140, 206, 96))
    for k in (-1, 1):
        p.disc(14 + k * 5, 17 + b, 5, WHITE).disc(14 + k * 5 - 1, 18 + b, 1, BLACK)
    p.line([(9, 25 + b), (15, 27 + b), (19, 25 + b)], BLACK)
    for k in (-1, 1):
        p.line([(14 + k * 5, 9 + b), (14 + k * 8, 2 + b)], BLACK, 2).disc(14 + k * 8, 2 + b, 2, RED)
    return p


def librarian(i=0):
    """Hair in a bun, a finger on the lips."""
    p = Pic(76, 84)
    x = 38
    p.disc(x, 12, 8, (170, 170, 176))
    head(p, x, 30, 13, SKIN, "angry", (-2, 2)[i % 2], "o", hair=((170, 170, 176), "cap"))
    for k in (-1, 1):
        p.d.ellipse([x + k * 6 - 5, 24, x + k * 6 + 5, 34], outline=(150, 60, 60), width=2)
    body(p, x, 44, 84, 14, 20, (96, 84, 140), feet=None)
    p.poly([(x - 7, 44), (x + 7, 44), (x, 54)], WHITE)
    arm(p, x + 13, 52, [(8, 8), (-10, -14)], (82, 70, 122))
    p.line([(x + 9, 46), (x + 3, 36)], BLACK, 5).line([(x + 9, 46), (x + 3, 36)], SKIN, 3)
    return p


def hush(i=0):
    """A bubble: shhh."""
    p = Pic(58, 34)
    if i % 3 == 2:
        return p
    p.d.rounded_rectangle([2, 2, 55, 24], 9, fill=WHITE, outline=BLACK)
    p.poly([(16, 23), (12, 33), (26, 23)], WHITE)
    p.d.line([(17, 23), (25, 23)], fill=WHITE, width=2)
    for k in range(3 if i % 3 else 2):
        hebrew(p, 9 + 14 * k, 7, "s", (150, 40, 60), 2)
    return p


# ------------------------------------------------------------ the king's table

def guest(who, i=0):
    """At the table: head and shoulders; the cloth hides the rest."""
    p = Pic(70, 74)
    x = 35
    b = i % 2
    if who == "soup":                       # asleep in the plate
        body(p, x, 52, 78, 15, 19, (90, 140, 190), feet=None)
        p.d.ellipse([x - 22, 54, x + 22, 72], fill=(214, 218, 228), outline=BLACK)
        p.d.ellipse([x - 17, 57, x + 17, 69], fill=(224, 130, 60))
        p.disc(x, 50 + b, 13, (120, 76, 44))
        for k in (-7, 0, 7):
            p.line([(x + k, 42 + b), (x + k * 1.1, 58 + b)], (96, 58, 34))
        for k in (-1, 1):
            p.disc(x + k * 13, 52 + b, 3, SKIN)
        p.disc(x + 20 + 2 * b, 60, 3, (240, 170, 90))
    elif who == "knight":                   # the visor is stuck; the spoon can't get in
        body(p, x, 46, 78, 16, 21, (120, 130, 150), feet=None)
        rbox(p, x - 14, 18, x + 14, 47, 10, STEEL)
        p.box(x - 15, 27, x + 15, 31, (60, 64, 78))
        for k in range(4):
            p.line([(x - 8 + 5 * k, 36), (x - 8 + 5 * k, 42)], (90, 96, 112), 2)
        rope(p, curve((x, 18), (x + 2, 2), (x + 14, 10), 6), PURPLE, 5)
        hx, hy = (x - 20, 46) if b else (x - 26, 58)
        rope(p, [(x - 14, 54), (x - 26, 62), (hx, hy)], shade(STEEL, 0.85), 6)
        p.line([(hx, hy), (hx + 9, hy - 7)], (236, 240, 246), 3).disc(hx + 10, hy - 8, 3, (236, 240, 246))
    elif who == "queen":
        head(p, x, 32, 12, SKIN, "shut" if b else "dots", 2, "flat", hair=((90, 54, 40), "long"), blush=True)
        body(p, x, 48, 78, 14, 20, (80, 150, 130), feet=None)
        hat(p, x, 32, 12, "crown")
        for k in range(5):
            p.disc(x - 8 + 4 * k, 49 + (2 - abs(k - 2)), 2, WHITE)
    elif who == "burp":                     # has had enough; has more
        body(p, x, 46, 78, 21, 29, (196, 90, 120), feet=None)
        head(p, x, 32, 14, SKIN, "glad" if b else "shut", 0, "o" if b else "smile", beard=((210, 150, 70), "full"), blush=True)
        hat(p, x, 32, 14, "turban", (80, 110, 180))
        if b:
            for k, r in ((0, 3), (1, 4), (2, 5)):
                p.d.ellipse([x + 14 + 8 * k - r, 36 - 7 * k - r, x + 14 + 8 * k + r, 36 - 7 * k + r], fill=(206, 230, 150), outline=(130, 160, 80))
    elif who == "drinker":
        body(p, x, 46, 78, 15, 20, (226, 170, 70), feet=None)
        head(p, x, 32, 12, TAN, "shut" if b else "glad", 0, "smile", hair=((40, 34, 34), "mop"), blush=True)
        hy = 40 if b else 56
        rope(p, [(x + 13, 52), (x + 24, 60), (x + (10 if b else 22), hy)], (200, 146, 52), 6)
        q = Pic(18, 22)
        q.poly([(2, 2), (15, 2), (12, 13), (5, 13)], (222, 168, 62)).box(7, 13, 10, 18, (222, 168, 62)).box(4, 18, 13, 20, (222, 168, 62))
        p.im.alpha_composite(q.im.rotate(60 if b else 0, Image.NEAREST), (int(x + (0 if b else 13)), hy - 16))
    elif who == "gossip":
        s = 1
        body(p, x, 46, 78, 14, 20, (150, 90, 170), feet=None)
        head(p, x + s * b * 3, 32, 12, SKIN, "wide", 2, "o", hair=((226, 190, 100), "long"))
        body(p, x, 48, 78, 14, 20, (150, 90, 170), feet=None)
        rope(p, [(x + 13, 54), (x + 20, 52), (x + 13 + 3 * b, 40)], (130, 74, 150), 6)
        p.disc(x + 13 + 3 * b, 38, 4, SKIN)
    elif who == "general":
        body(p, x, 46, 78, 17, 23, (90, 110, 80), feet=None)
        for k in (-1, 1):
            p.oval(x + k * 16 - 7, 45, x + k * 16 + 7, 53, GOLD)
        for k in range(4):
            p.disc(x - 9 + 6 * k, 60, 2, (RED, GOLD, BLUE, WHITE)[k])
        head(p, x, 31, 13, TAN, "angry", (-2, 2)[b], "flat", beard=((150, 150, 152), "tash"), hair=((150, 150, 152), "sides"))
    elif who == "baby":                     # throws its food about
        body(p, x, 50, 78, 11, 15, (250, 236, 180), feet=None)
        head(p, x, 38, 13, SKIN, "wide" if b else "glad", 0, "grin", blush=True)
        p.line([(x, 25), (x + 3, 19), (x + 6, 23)], (150, 90, 50), 2)
        for k in (-1, 1):
            rope(p, [(x + k * 10, 56), (x + k * 19, 46 if b else 60)], SKIN, 5)
        p.poly([(x - 8, 50), (x + 8, 50), (x + 6, 60), (x - 6, 60)], WHITE)
        if b:
            p.disc(x - 25, 30, 4, (120, 180, 90)).disc(x + 24, 24, 4, (240, 150, 60))
    return p


def king_table(w, h, guests):
    """The far side sits; the near side is the cloth."""
    p = Pic(w, h)
    p.box(4, 4, w - 5, 62, (120, 74, 48))                                      # the bench's back
    for x in range(12, w - 20, 40):
        p.box(x, 10, x + 30, 56, (146, 92, 58))
    p.d.line([(4, 9), (w - 5, 9)], fill=(176, 118, 68), width=3)
    n = len(guests)
    for k, g in enumerate(guests):
        if g:
            put(p, guest(g), 36 + k * (w - 72) / (n - 1), 80)
    p.box(0, 72, w - 1, 114, (252, 248, 240))
    p.box(0, 114, w - 1, h - 4, (232, 226, 214))
    for x in range(-2, w, 28):              # the cloth hangs down in folds
        p.d.chord([x, h - 18, x + 28, h - 1], 0, 180, fill=(232, 226, 214), outline=BLACK)
        p.d.line([(x + 14, 122), (x + 14, h - 14)], fill=(206, 198, 184))
    p.d.rectangle([1, h - 22, w - 2, h - 10], fill=(232, 226, 214))
    p.d.rectangle([1, 120, w - 2, 124], fill=(206, 70, 80))
    dishes = ("pie", "veg", "ham", "loaf", "cake", "fish", "veg", "cheese", "pie", "ham")
    for k, d in enumerate(dishes):
        put(p, food(d), 30 + k * (w - 60) / (len(dishes) - 1), 111)
    return p


def jester(i=0):
    """Dances and juggles."""
    p = Pic(104, 120)
    x = 52
    b = i % 4
    ground(p, x, 113, 22, 4)
    k = (-1, 0, 1, 0)[b]
    for s, c in ((-1, (90, 190, 110)), (1, RED)):
        up = 10 if s * k > 0 else 0
        rope(p, [(x + s * 6, 84), (x + s * (13 + up // 2), 98 - up), (x + s * 9, 110 - up)], c, 7)
        p.oval(x + s * 9 - 5 + s * 3, 106 - up, x + s * 9 + 6 + s * 3, 114 - up, GOLD)
    p.poly([(x - 14, 60), (x, 56), (x, 92), (x - 17, 88)], (90, 190, 110)).poly([(x + 14, 60), (x, 56), (x, 92), (x + 17, 88)], RED)
    for q in range(-14, 15, 7):
        p.poly([(x + q - 3, 59), (x + q + 4, 59), (x + q, 67)], GOLD if q % 2 else WHITE)
    head(p, x + k * 2, 45, 12, SKIN, "glad", 0, "grin", blush=True)
    hat(p, x + k * 2, 45, 12, "jester")
    for s, c in ((-1, (70, 160, 90)), (1, (180, 40, 46))):
        rope(p, [(x + s * 13, 64), (x + s * 25, 66), (x + s * 29, 54 - 4 * (b % 2))], c, 6)
        p.disc(x + s * 29, 52 - 4 * (b % 2), 4, SKIN)
    for j, c in enumerate(((250, 120, 150), (110, 180, 250), (255, 170, 60), (150, 220, 120))):      # the balls go round
        t = (j / 4 + b / 16) * 2 * math.pi
        p.disc(x + 38 * math.cos(t), 27 + 19 * math.sin(t) * (0.6 if math.sin(t) > 0 else 1.15), 6, c)
    return p


def thief_dog(i=0):
    """Under the cloth; a string of sausages goes with it."""
    p = Pic(118, 44)
    b = (0, 2, 4, 2)[i % 4]
    c = (206, 156, 100)
    p.d.chord([0, 4, 58, 70], 180, 360, fill=(70, 52, 60), outline=BLACK)
    p.oval(10, 12, 44, 40, c)
    for k, u in ((-1, 12), (1, 42)):
        p.poly([(u, 12), (u + k * 10, 16), (u + k * 9, 32), (u, 28)], shade(c, 0.7))
    p.oval(17, 25, 39, 40, (238, 210, 170)).oval(23, 23, 33, 30, BLACK)
    eyes(p, 28, 18, "glad" if b == 4 else "dots", 0, 6)
    pts = [(28, 38), (44 - b, 41), (62 - b, 36), (80 - b, 41), (98 - b, 37), (114 - b, 41)]
    for u, v in zip(pts, pts[1:]):
        rope(p, [(u[0] + (v[0] - u[0]) * 0.15, u[1] + (v[1] - u[1]) * 0.15), (u[0] + (v[0] - u[0]) * 0.85, min(40, u[1] + (v[1] - u[1]) * 0.85))], (196, 86, 66), 7)
    return p


def tapestry(w, h):
    """How it was with Goliath, embroidered; the king has had himself added."""
    p = Pic(w, h)
    p.box(0, 0, w - 1, h - 1, (156, 46, 60)).box(5, 5, w - 6, h - 6, (238, 212, 156))
    for x in range(10, w - 10, 10):
        p.d.polygon([(x, 2), (x + 3, 4), (x, 6), (x - 3, 4)], fill=GOLD)
        p.d.polygon([(x, h - 7), (x + 3, h - 5), (x, h - 3), (x - 3, h - 5)], fill=GOLD)
    g = h - 8
    p.d.rectangle([6, g - 14, w - 7, g], fill=(150, 180, 108))
    for x in range(20, w, 46):
        p.d.chord([x - 30, g - 26, x + 30, g + 6], 180, 360, fill=(150, 180, 108))
    p.d.line([(6, g - 2), (w - 7, g - 2)], fill=(120, 150, 84))
    def sheep(x, y):
        for a, b in ((-7, 0), (0, -4), (7, 0), (0, 3)):
            p.disc(x + a, y + b, 6, WHITE)
        p.d.ellipse([x - 9, y - 6, x + 9, y + 6], fill=WHITE)
        p.oval(x + 8, y - 6, x + 17, y + 3, (96, 86, 86))
        for a in (-5, 4):
            p.line([(x + a, y + 7), (x + a, y + 12)], BLACK, 2)
    for x, y in ((34, g - 16), (70, g - 12), (106, g - 17)):
        sheep(x, y)
    x = 176                                 # David and his sling
    p.poly([(x - 9, g - 30), (x + 9, g - 30), (x + 12, g - 8), (x - 12, g - 8)], (110, 160, 210))
    for k in (-1, 1):
        p.line([(x + k * 5, g - 8), (x + k * 6, g - 1)], BLACK, 5).line([(x + k * 5, g - 8), (x + k * 6, g - 1)], SKIN, 3)
    david(p, x, g - 40, 10, "dots", "smile")
    rope(p, [(x + 9, g - 27), (x + 20, g - 38)], (92, 140, 190), 5)
    p.d.arc([x + 6, g - 74, x + 44, g - 36], 150, 60, fill=(120, 76, 44), width=2)
    for k in range(4):                      # the stone's way
        p.disc(x + 60 + 26 * k, g - 60 + abs(k - 1) * 3, 2, (120, 76, 44), None)
    p.disc(x + 166, g - 56, 5, (150, 146, 140))
    x = 372                                 # Goliath, already leaning
    q = Pic(110, 100)
    for k in (-1, 1):
        q.box(52 + k * 12 - 7, 66, 52 + k * 12 + 7, 92, (190, 138, 48))
    q.poly([(30, 34), (74, 34), (80, 70), (24, 70)], (120, 130, 150)).box(24, 58, 80, 63, GOLD)
    head(q, 52, 20, 14, TAN, "cross", 0, "o", beard=((60, 40, 36), "full"))
    q.d.chord([36, 0, 68, 32], 180, 360, fill=(190, 138, 48), outline=BLACK)
    q.disc(52, 8, 4, (250, 120, 110)).box(35, 12, 69, 15, (150, 104, 36))
    rope(q, [(76, 40), (92, 26), (98, 10)], TAN, 8)
    rope(q, [(28, 40), (12, 28), (8, 12)], TAN, 8)
    put(p, turned(q, 11), x, g + 24)
    p.d.chord([x - 86, g - 12, x + 74, g + 24], 180, 360, fill=(150, 180, 108))
    p.d.line([(6, g - 2), (w - 7, g - 2)], fill=(120, 150, 84))
    p.d.rectangle([0, h - 6, w - 1, h - 1], fill=(156, 46, 60))
    p.d.line([(5, h - 6), (w - 6, h - 6)], fill=BLACK)
    p.d.line([(0, h - 1), (w - 1, h - 1)], fill=BLACK)
    for k in range(10, w - 10, 10):
        p.d.polygon([(k, h - 6), (k + 3, h - 4), (k, h - 2), (k - 3, h - 4)], fill=GOLD)
    for k in range(5):                      # those behind him run
        u = x + 84 + 27 * k
        p.poly([(u - 6, g - 24), (u + 6, g - 24), (u + 7, g - 8), (u - 7, g - 8)], ((90, 110, 80), (150, 90, 60), (90, 90, 130))[k % 3])
        p.disc(u, g - 30, 7, (SKIN, TAN)[k % 2])
        p.d.chord([u - 8, g - 39, u + 8, g - 23], 180, 360, fill=STEEL, outline=BLACK)
        for s, d in ((-1, 9), (1, 3)):
            p.line([(u + s * 3, g - 8), (u + s * 3 + d - 3, g - 1)], BLACK, 4)
        p.line([(u - 6, g - 21), (u - 13, g - 30)], BLACK, 4).line([(u + 6, g - 21), (u + 13, g - 30)], BLACK, 4)
    return p


# ------------------------------------------------------------- the round hall

def carousel(r=71):
    """The king's own merry-go-round, from above; it turns."""
    n = 2 * r + 2
    p = Pic(n, n)
    m = n / 2
    R = r - 18
    cols = [(232, 92, 104), (255, 250, 240)]
    for k in range(8):                      # the horses' noses look out from under the roof
        t = math.radians(k * 45 + 22)
        q = Pic(40, 40)
        c = ((240, 236, 228), (196, 140, 90), (120, 120, 134), (246, 200, 120))[k % 4]
        q.poly([(12, 39), (11, 18), (15, 5), (24, 5), (28, 18), (27, 39)], c)
        q.poly([(12, 11), (12, 1), (17, 6)], c).poly([(27, 11), (27, 1), (22, 6)], c)
        q.dot(16, 15, BLACK).dot(23, 15, BLACK)
        q.line([(13, 23), (26, 23)], RED, 2)
        im = turned(q, math.degrees(t) + 90)
        x, y = m + (r - 22) * math.cos(t), m + (r - 22) * math.sin(t)
        p.im.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
    for k in range(16):
        a0 = k * 22.5
        p.d.pieslice([m - R, m - R, m + R, m + R], a0, a0 + 22.5, fill=cols[k % 2], outline=BLACK)
    p.d.ellipse([m - R, m - R, m + R, m + R], outline=BLACK, width=2)
    for k in range(16):
        t = math.radians(k * 22.5 + 11)
        p.disc(m + (R - 5) * math.cos(t), m + (R - 5) * math.sin(t), 3, GOLD)
    p.disc(m, m, 15, (90, 130, 200)).disc(m, m, 9, GOLD)
    p.poly(star_points(m, m, 8, 3, 5), WHITE)
    return p


def carousel_floor(w, h):
    p = Pic(w, h)
    p.d.rounded_rectangle([1, 6, w - 2, h - 1], 26, fill=(96, 70, 90), outline=BLACK)
    p.d.rounded_rectangle([1, 1, w - 2, h - 7], 26, fill=(206, 150, 196), outline=BLACK)
    p.d.rounded_rectangle([8, 8, w - 9, h - 14], 20, outline=(240, 206, 234), width=3)
    p.d.ellipse([w / 2 - 74, h / 2 - 70, w / 2 + 74, h / 2 + 68], fill=(120, 84, 116))
    for x, y in ((18, 20), (w - 19, 20), (18, h - 26), (w - 19, h - 26)):
        p.disc(x, y, 9, (222, 168, 62)).disc(x, y, 5, (255, 244, 180))
    return p


# ---------------------------------------------------------------- the treasury

def piggy(i=0):
    """The state's savings."""
    p = Pic(220, 170)
    c, d = (244, 160, 170), (222, 126, 140)
    ground(p, 112, 158, 92, 10)
    for x in (54, 84, 134, 164):
        rbox(p, x - 13, 118, x + 13, 158, 6, d if x in (84, 134) else c)
    p.oval(22, 28, 196, 146, c)
    p.d.arc([60, 34, 150, 120], 220, 290, fill=(252, 200, 206), width=8)
    p.poly([(52, 46), (44, 16), (78, 34)], c).poly([(100, 32), (112, 6), (128, 34)], c)
    p.d.ellipse([6, 66, 58, 110], fill=d, outline=BLACK, width=2)
    p.oval(18, 80, 28, 97, (150, 70, 90)).oval(36, 80, 46, 97, (150, 70, 90))
    for x in (54, 88):
        p.d.ellipse([x - 5, 58, x + 5, 70], fill=BLACK)
        p.d.ellipse([x - 3, 60, x, 63], fill=WHITE)
    p.d.arc([46, 86, 92, 122], 30, 140, fill=BLACK, width=2)
    rope(p, curve((192, 78), (214, 62), (204, 90), 6) + curve((204, 90), (194, 92), (208, 72), 5), c, 5)
    p.box(116, 34, 158, 40, (96, 40, 56))
    y = (6, 14, 22, 30)[i % 4]              # a coin goes in
    if y < 30:
        p.d.ellipse([127, y - 6, 147, y + 14], fill=(236, 178, 66), outline=BLACK)
        p.d.rectangle([120, 35, 154, 39], fill=(96, 40, 56))
        p.d.rectangle([118, 41, 156, 44], fill=c)
    return p


def coins(w=120, h=50, seed=3):
    p = Pic(w, h)
    rng = np.random.default_rng(seed)
    p.d.chord([2, 4, w - 3, 2 * h - 8], 180, 360, fill=(222, 158, 60), outline=BLACK)
    for _ in range(int(w * h / 90)):
        t = rng.random()
        x = w / 2 + (rng.random() - 0.5) * w * 0.86
        top = h - 4 - (h - 10) * math.sqrt(max(0, 1 - ((x - w / 2) / (w / 2)) ** 2))
        y = top + (h - 6 - top) * t
        p.d.ellipse([x - 6, y - 4, x + 6, y + 4], fill=((236, 178, 66), (214, 146, 50), (246, 200, 96))[int(rng.integers(0, 3))], outline=(150, 92, 30))
    return p


def chest(c=(150, 86, 50), jewels=True):
    p = Pic(72, 62)
    p.poly([(8, 26), (4, 4), (68, 4), (64, 26)], shade(c, 0.7)).box(4, 1, 68, 6, (222, 168, 62))
    if jewels:
        for x, y, q in ((16, 24, RED), (28, 20, (90, 180, 240)), (40, 23, (120, 210, 130)), (52, 21, (240, 130, 200)), (22, 27, WHITE), (46, 27, (250, 160, 60)), (34, 27, (160, 120, 230))):
            p.poly(star_points(x, y, 7, 5, 3), q)
    p.box(4, 28, 68, 60, c)
    for x in (10, 60):
        p.box(x - 3, 28, x + 3, 60, (222, 168, 62))
    p.box(30, 26, 42, 40, (222, 168, 62)).disc(36, 33, 2, BLACK)
    return p


def mouse(i=0, load="coin", c=(170, 168, 180)):
    """Makes off with something bigger than itself."""
    p = Pic(56, 46)
    b = i % 2
    rope(p, curve((12, 36), (0, 38), (4, 22 + 4 * b), 6), (230, 160, 170), 2)
    for x in (18, 32):
        p.oval(x - 4 + (3 if b else -2), 38, x + 5 + (3 if b else -2), 43, (230, 160, 170))
    p.oval(8, 22, 42, 41, c)
    p.poly([(34, 24), (52, 34), (34, 40)], c).disc(52, 33, 2, (230, 110, 130))
    p.disc(34, 22, 7, c).disc(34, 22, 4, (240, 180, 190), None)
    p.disc(43, 30, 1, BLACK)
    if load == "coin":
        p.disc(20, 13, 12, (236, 178, 66)).disc(20, 13, 8, None, (170, 112, 40))
    elif load == "cheese":
        p.poly([(6, 20), (34, 20), (30, 4)], (250, 210, 90)).disc(24, 14, 3, (226, 178, 60))
    return p


def treasury(w, h):
    p = room(w, h, (120, 70, 120), tiled((w, h), (196, 136, 130), (184, 122, 118), 32, (164, 104, 102)), 60, stripes=(130, 80, 130))
    for x, y, a, b in ((430, 240, 220, 90), (640, 170, 150, 60), (352, 404, 150, 60), (610, 420, 200, 80)):
        put(p, coins(a, b, x), x, y)
    for x, y, c in ((250, 150, (150, 86, 50)), (560, 132, (90, 110, 150)), (340, 300, (150, 86, 50))):
        ground(p, x, y - 2, 38, 6)
        put(p, chest(c), x, y)
    for x in (40, 160, 330, 480, 640):      # crowns and cups on a shelf
        p.box(x - 26, 40, x + 26, 45, WOOD)
        p.poly([(x - 12, 39), (x - 14, 20), (x - 5, 29), (x, 16), (x + 5, 29), (x + 14, 20), (x + 12, 39)], (236, 178, 66)).disc(x, 34, 2, RED, None)
    return p


# ------------------------------------------- the waiting room: numbers and patience

def waiting(who, i=0, number="7"):
    """Somebody on the bench, a number in the hand."""
    p = Pic(64, 92)
    x = 32
    b = i % 2
    def ticket(u, v):
        p.box(u - 11, v - 8, u + 11, v + 8, (252, 246, 228))
        digits(p, u - 4 * len(number) + 1, v - 5, number, (150, 40, 60), 2)
    def legs(c, shoes=(90, 62, 48)):
        for k in (-1, 1):
            p.box(x + k * 7 - 5, 72, x + k * 7 + 5, 86, c)
            p.oval(x + k * 8 - 7, 82, x + k * 8 + 6, 91, shoes)
    if who == "farmer":                     # with a goose
        legs((120, 90, 60))
        body(p, x, 40, 76, 14, 17, (100, 150, 90), feet=None)
        head(p, x, 27, 12, TAN, "dots", (-2, 2)[b], "flat", hair=((214, 170, 90), "cap"))
        p.oval(x - 21, 13, x + 21, 22, STRAW).d.chord([x - 12, 5, x + 12, 26], 180, 360, fill=STRAW, outline=BLACK)
        p.oval(x - 16, 54, x + 14, 74, WHITE)
        p.poly([(x + 8, 60), (x + 12, 38 + b), (x + 20, 36 + b), (x + 21, 42 + b), (x + 16, 62)], WHITE)
        p.poly([(x + 20, 37 + b), (x + 29, 40 + b), (x + 20, 43 + b)], (240, 140, 50)).disc(x + 17, 39 + b, 1, BLACK)
        ticket(x - 14, 66)
    elif who == "knitter":                  # the scarf has reached the floor, and gone on
        legs((110, 80, 120))
        body(p, x, 40, 76, 14, 19, (150, 110, 170), feet=None)
        head(p, x, 27, 12, SKIN, "shut" if b else "glad", 0, "smile", hair=((226, 226, 222), "cap"), blush=True)
        p.disc(x, 12, 7, (226, 226, 222))
        k = (0, 3)[b]
        p.line([(x - 16, 50 + k), (x + 8, 62)], BLACK, 3).line([(x + 16, 50 + 3 - k), (x - 8, 62)], BLACK, 3)
        for r in range(4):
            p.d.rectangle([x - 8, 62 + r * 7, x + 8, 68 + r * 7], fill=((220, 80, 90), (250, 230, 200))[r % 2], outline=BLACK)
        for s in (-1, 1):
            arm(p, x + s * 13, 46, [(s * 4, 10), (-s * 4, 14)], (130, 92, 150))
        ticket(x + 20, 70)
    elif who == "beard":                    # was young when he sat down; a spider has moved in
        legs((96, 110, 130))
        body(p, x, 40, 76, 14, 18, (120, 140, 170), feet=None)
        head(p, x, 27, 12, SKIN, "shut", 0, "flat", hair=((232, 232, 228), "sides"))
        p.poly([(x - 11, 33), (x + 11, 33), (x + 13, 60), (x + 7, 90), (x - 6, 90), (x - 12, 60)], (240, 240, 236))
        for k in (-5, 0, 5):
            p.line([(x + k, 40), (x + k * 0.8, 86)], (206, 206, 202))
        for k in range(5):
            p.line([(63, 2), (30 + 6 * k, 2 + 5 * k * k // 3)], (235, 238, 244))
        for k in (14, 24):
            p.d.arc([63 - k, 2 - k, 63 + k, 2 + k], 90, 180, fill=(235, 238, 244))
        p.disc(47, 24 + 6 * b, 3, BLACK).line([(47, 4), (47, 22 + 6 * b)], (235, 238, 244))
        ticket(x + 14, 64)
    elif who == "bones":                    # nearly his turn
        w = (248, 246, 236)
        for k in (-1, 1):
            p.line([(x + k * 6, 70), (x + k * 8, 86)], BLACK, 6).line([(x + k * 6, 70), (x + k * 8, 86)], w, 4)
            p.oval(x + k * 9 - 6, 83, x + k * 9 + 6, 90, w)
        p.line([(x, 40), (x, 70)], BLACK, 6).line([(x, 40), (x, 70)], w, 4)
        for k in range(4):
            p.d.rounded_rectangle([x - 12 + k, 43 + 7 * k, x + 12 - k, 47 + 7 * k], 2, fill=w, outline=BLACK)
        p.box(x - 9, 68, x + 9, 73, w)
        p.oval(x - 12, 14, x + 12, 36, w).box(x - 7, 32, x + 7, 40, w)
        for k in (-1, 1):
            p.disc(x + k * 5, 25, 4, BLACK)
        for k in (-3, 0, 3):
            p.line([(x + k, 35), (x + k, 39)], BLACK)
        p.poly([(x - 1, 29), (x + 2, 29), (x, 32)], BLACK)
        hat(p, x, 25, 12, "feather", (150, 90, 160))
        rope(p, [(x - 12, 45), (x - 18, 56), (x - 13, 62)], w, 3)
        rope(p, [(x + 12, 45), (x + 20, 54), (x + 14, 60)], w, 3)
        ticket(x + 12, 64)
    elif who == "sleeper":
        legs((90, 90, 110))
        body(p, x, 42, 76, 16, 21, (206, 120, 70), feet=None)
        head(p, x - 5, 30 + b, 13, TAN, "shut", 0, "o" if b else "flat", hair=((60, 44, 40), "cap"), beard=((60, 44, 40), "tash"))
        ticket(x + 14, 64)
    elif who == "kid":
        for k in (-1, 1):
            s = (3, -3)[b] * k
            p.box(x + k * 6 - 4, 72, x + k * 6 + 4, 78 + s, SKIN).oval(x + k * 7 - 6, 75 + s, x + k * 7 + 5, 83 + s, RED)
        body(p, x, 52, 76, 11, 13, (90, 150, 210), feet=None)
        head(p, x, 40, 12, SKIN, "angry", 0, "flat", hair=((214, 120, 50), "mop"))
        p.disc(x - 18, 60, 7, (250, 120, 150)).line([(x - 18, 67), (x - 14, 76)], WHITE, 3)
        ticket(x + 16, 66)
    elif who == "cactus":                   # somebody has sent a plant to wait for him
        p.poly([(x - 13, 66), (x + 13, 66), (x + 10, 88), (x - 10, 88)], (206, 110, 70)).box(x - 15, 60, x + 15, 67, (226, 130, 84))
        rbox(p, x - 9, 22, x + 9, 60, 9, (110, 170, 100))
        rope(p, [(x - 9, 46), (x - 18, 44), (x - 18, 34)], (110, 170, 100), 7)
        rope(p, [(x + 9, 40), (x + 19, 38), (x + 19, 28)], (110, 170, 100), 7)
        for u, v in ((-4, 30), (3, 38), (-3, 47), (4, 54), (0, 26)):
            p.line([(x + u - 2, v), (x + u + 2, v)], (70, 120, 66))
        p.disc(x, 20, 5, (250, 130, 170))
        ticket(x + 2, 78)
    return p


def waiting_room(w, h, crowd):
    p = room(w, h, (232, 150, 132), tiled((w, h), (240, 214, 190), (230, 200, 176), 24, (212, 180, 156)), 58, stripes=(238, 160, 142))
    # the number that is up: 3, and two clocks (their hands run round, one pair of them backwards)
    p.box(24, 8, 98, 44, (80, 56, 70)).box(28, 12, 94, 40, (40, 30, 46))
    digits(p, 55, 16, "3", (255, 120, 90), 4)
    for x in (330, 560):
        p.disc(x, 27, 16, WHITE).disc(x, 27, 13, None, (180, 170, 170))
        for k in range(12):
            t = k * math.pi / 6
            p.dot(x + 10 * math.cos(t), 27 + 10 * math.sin(t), BLACK)
    x0, x1 = 118, w - 16                    # a bench as long as the wait
    p.box(x0, 62, x1, 70, (150, 96, 58))
    for x in range(x0 + 8, x1, 60):
        p.box(x, 92, x + 6, h - 8, (120, 76, 48))
    p.box(x0, 82, x1, 92, (176, 118, 68))
    n = len(crowd)
    for k, c in enumerate(crowd):
        if c:
            put(p, waiting(c[0], 0, c[1]), x0 + 32 + k * (x1 - x0 - 64) / (n - 1), h - 2)
    # the window: shut
    p.box(6, 52, 104, h - 2, (170, 100, 90)).box(14, 60, 96, 92, (110, 60, 70))
    for y in range(64, 92, 6):
        p.d.line([(15, y), (95, y)], fill=(140, 84, 88), width=2)
    p.box(0, 92, 110, 99, (206, 140, 116))
    return p


def clock_hand(long):
    """One hand of the clocks, from the middle of the picture up."""
    p = Pic(27, 27)
    p.line([(13, 13), (13, 3 if long else 7)], BLACK, 2 if long else 3).disc(13, 13, 2, (200, 60, 60), None)
    return p


# ----------------------------------------------- the map room: the way ahead

def journey_map(w, h):
    """On the floor, as big as a carpet: palace, gardens, desert, sea, sky."""
    p = Pic(w, h)
    p.box(0, 0, w - 1, h - 1, (240, 220, 168))
    x0, y0, x1, y1 = 8, 8, w - 9, h - 9
    b = [x0 + (x1 - x0) * k / 5 for k in range(6)]
    cols = [(214, 196, 190), (140, 194, 104), (240, 208, 130), (80, 156, 214), (46, 44, 96)]
    for k in range(5):
        wob = [(b[k] + (4 if k else 0) * math.sin(j * 1.7 + k), y0 + (y1 - y0) * j / 8) for j in range(9)]
        p.d.polygon(wob + [(x1, y1), (x1, y0)], fill=cols[k])
    p.d.rectangle([x0, y0, x1, y1], outline=BLACK, width=2)
    c = [(b[k] + b[k + 1]) / 2 for k in range(5)]
    m = (y0 + y1) / 2
    # the palace
    for u, t in ((-14, 24), (0, 34), (14, 24)):
        p.box(c[0] + u - 7, m - t - 12, c[0] + u + 7, m - 8, (176, 150, 150))
        p.poly([(c[0] + u - 9, m - t - 12), (c[0] + u, m - t - 24), (c[0] + u + 9, m - t - 12)], (206, 80, 80))
    # trees, a tent and a camel's humps, waves with a boat, stars and a moon
    for u, v in ((-12, -40), (10, -26), (-8, -14), (13, -52)):
        p.disc(c[1] + u, m + v, 9, (92, 150, 72)).box(c[1] + u - 1, m + v + 8, c[1] + u + 1, m + v + 14, DARKWOOD)
    p.poly([(c[2] - 20, m - 12), (c[2] - 4, m - 40), (c[2] + 12, m - 12)], (206, 120, 80)).poly([(c[2] - 8, m - 12), (c[2] - 4, m - 30), (c[2], m - 12)], (110, 60, 50))
    p.disc(c[2] + 12, m - 52, 7, (250, 180, 60))
    p.poly([(c[3] - 16, m - 24), (c[3] + 16, m - 24), (c[3] + 10, m - 13), (c[3] - 10, m - 13)], (176, 110, 64)).poly([(c[3] - 1, m - 27), (c[3] - 1, m - 54), (c[3] + 15, m - 30)], WHITE)
    for v in (-4, 22, 44):
        for u in (-15, 3):
            p.d.arc([c[3] + u, m + v, c[3] + u + 13, m + v + 8], 180, 360, fill=WHITE, width=2)
    for u, v in ((-14, -48), (10, -30), (-6, -20), (14, 30), (-12, 40)):
        p.poly(star_points(c[4] + u, m + v, 6, 2, 4), (255, 240, 150), None)
    p.disc(c[4] + 8, m - 54, 9, (255, 244, 200), None)
    p.d.ellipse([c[4] + 4, m - 66, c[4] + 20, m - 48], fill=cols[4])
    # the way: dots, up and down, to a crown
    for i in range(27):
        t = i / 26
        x = c[0] + (c[4] - c[0]) * t
        y = m + 24 + 16 * math.sin(t * 11)
        p.disc(x, y, 2, (200, 40, 50), None)
    p.poly([(c[4] - 10, m + 30), (c[4] - 12, m + 14), (c[4] - 5, m + 21), (c[4], m + 10), (c[4] + 5, m + 21), (c[4] + 12, m + 14), (c[4] + 10, m + 30)], GOLD)
    for x, y in ((2, 2), (w - 12, 2), (2, h - 12), (w - 12, h - 12)):
        p.box(x, y, x + 9, y + 9, (176, 118, 68))
    return p


def pawn():
    """David, as a piece on the map."""
    p = Pic(28, 38)
    ground(p, 14, 34, 11, 3)
    p.poly([(7, 32), (21, 32), (18, 18), (10, 18)], (206, 80, 60)).oval(5, 29, 23, 36, (176, 60, 50))
    p.disc(14, 13, 8, SKIN)
    p.d.chord([6, 4, 22, 20], 180, 360, fill=ORANGE, outline=BLACK)
    for u in (-3, 3):
        p.dot(14 + u, 14, BLACK)
    return p


def scout(i=0):
    """Pushes the piece about with a long stick, and has no idea."""
    p = Pic(118, 96)
    x = 86
    b = i % 2
    ground(p, x, 90, 22)
    body(p, x, 42, 84, 14, 18, (96, 120, 170), belt=GOLD)
    head(p, x, 29, 12, TAN, "dots", -2, "flat", beard=((70, 50, 44), "full"))
    hat(p, x, 29, 12, "helmet", BLUE)
    d = 5 * b
    p.line([(x - 6, 54), (12 + d, 84)], BLACK, 5).line([(x - 6, 54), (12 + d, 84)], WOOD, 3)
    p.line([(6 + d, 80), (16 + d, 90)], BLACK, 6).line([(6 + d, 80), (16 + d, 90)], WOOD, 4)
    arm(p, x - 13, 48, [(-10, 8), (-6, 10)], (82, 104, 150))
    arm(p, x + 13, 48, [(4, 10), (-16, 10)], (82, 104, 150))
    return p


def map_room(w, h):
    p = room(w, h, (92, 140, 130), planks((w, h), (186, 140, 96), seed=9), 62, stripes=(100, 150, 140))
    # rolled up maps in a barrel, a globe, a window
    p.box(26, 8, 86, 48, (170, 216, 250)).box(54, 8, 58, 48, CREAM).d.rectangle([26, 8, 86, 48], outline=BLACK, width=2)
    for x in (130, 176, 222):
        p.box(x - 18, 12, x + 18, 46, (240, 220, 168)).box(x - 21, 9, x + 21, 14, WOOD).box(x - 21, 44, x + 21, 49, WOOD)
        rope(p, curve((x - 12, 38), (x, 14), (x + 12, 26), 5), (110, 160, 200), 2)
    put(p, journey_map(284, 150), 172, 250)
    put(p, pawn(), 136, 226)
    put(p, globe(), 268, 326)
    for k, (x, y) in enumerate(((196, 316), (206, 324), (190, 328))):       # more maps, rolled up
        p.box(x - 26, y - 9, x + 26, y, (240, 220, 168)).oval(x + 21, y - 10, x + 30, y + 1, (222, 198, 140))
    return p


def globe():
    p = Pic(54, 70)
    ground(p, 27, 64, 20, 4)
    p.poly([(12, 64), (42, 64), (32, 50), (22, 50)], WOOD)
    p.disc(27, 28, 22, (90, 160, 214))
    for q in ([(14, 16), (28, 10), (32, 20), (20, 28), (12, 26)], [(30, 30), (42, 26), (44, 38), (34, 44)], [(12, 36), (22, 38), (20, 46)]):
        p.d.polygon(q, fill=(140, 194, 104), outline=BLACK)
    p.d.arc([1, 2, 53, 54], 300, 100, fill=BRASS, width=3)
    return p


# ----------------------------------------------------- the tailor: one more metre

def tailor(i=0):
    """On a ladder, a needle in his hand, pins between his lips."""
    p = Pic(80, 140)
    b = i % 2
    for u in (18, 56):
        p.line([(u, 60), (u + (-6 if u < 30 else 6), 136)], BLACK, 6).line([(u, 60), (u + (-6 if u < 30 else 6), 136)], WOOD, 4)
    for y in (84, 102, 120):
        p.box(14, y, 60, y + 4, WOOD)
    x = 38
    body(p, x, 40, 80, 13, 16, (110, 170, 150), belt=(240, 220, 120))
    head(p, x, 27, 12, SKIN, "wide" if b else "dots", -2, "flat", hair=((206, 206, 200), "sides"), beard=((206, 206, 200), "tash"))
    for k in range(3):
        p.line([(x - 4 + 3 * k, 36), (x - 7 + 3 * k, 43)], STEEL)
    hx, hy = arm(p, x - 12, 46, [(-10, 2), (-8, -8 + 14 * b)], (92, 150, 132))
    p.line([(hx, hy), (hx - 8, hy + 4)], STEEL, 2)
    p.line(curve((hx - 6, hy + 3), (hx - 14, 80), (4, 92), 6), RED)
    arm(p, x + 12, 46, [(8, 8), (0, 14)], (92, 150, 132))
    p.line([(x + 8, 42), (x + 14, 76)], (246, 210, 90), 4)      # the tape around his neck
    for k in range(5):
        p.line([(x + 8 + k, 46 + 6 * k), (x + 12 + k, 46 + 6 * k)], BLACK)
    return p


def dummy():
    """The king's measures: more across than up."""
    p = Pic(150, 150)
    ground(p, 75, 142, 60, 7)
    p.box(71, 110, 79, 138, DARKWOOD).poly([(48, 143), (102, 143), (86, 134), (64, 134)], DARKWOOD)
    c = (196, 44, 66)
    p.poly([(54, 34), (96, 34), (128, 60), (142, 124), (8, 124), (22, 60)], c)
    p.poly([(68, 34), (82, 34), (92, 124), (58, 124)], (120, 60, 130))
    for k in range(7):                      # ermine all around
        x = 12 + 21 * k
        p.oval(x - 11, 114, x + 11, 132, WHITE)
        p.line([(x, 119), (x - 1, 126)], BLACK, 2)
    for a, bb in (((54, 36), (44, 60)), ((96, 36), (106, 60))):
        p.line([a, bb], shade(c, 0.7), 2)
    p.oval(46, 26, 104, 46, WHITE)
    for x in (56, 68, 82, 94):
        p.line([(x, 33), (x - 1, 40)], BLACK, 2)
    p.disc(75, 18, 13, (226, 196, 150)).line([(75, 6), (75, 30)], (190, 158, 112)).line([(63, 18), (87, 18)], (190, 158, 112))
    p.poly([(64, 10), (62, -2 + 3), (70, 7), (75, 0), (80, 7), (88, 1), (86, 10)], GOLD)
    return p


def tailor_room(w, h):
    f = Pic(w, h)                           # a carpet with a pattern, darker than any way
    f.d.rectangle([0, 0, w, h], fill=(150, 116, 168))
    for y in range(0, h + 24, 24):
        for x in range((y // 24 % 2) * 24, w + 24, 48):
            f.d.polygon([(x - 8, y), (x, y - 8), (x + 8, y), (x, y + 8)], fill=(166, 132, 184))
    p = room(w, h, (214, 140, 176), f, 52, stripes=(222, 152, 186))
    for k, c in enumerate(((90, 150, 210), (240, 200, 90), (110, 180, 120), (200, 90, 90), (150, 110, 190), (240, 240, 236))):      # bolts of cloth
        p.box(14, 8 + 6 * k, 100, 13 + 6 * k, c)
    for k, c in enumerate((RED, GOLD, BLUE, GREEN, PURPLE, WHITE)):
        x = 130 + 26 * k
        p.box(x - 7, 14, x + 7, 34, c).box(x - 9, 11, x + 9, 15, WOOD).box(x - 9, 33, x + 9, 37, WOOD)
    # the train of the cloak goes all through the room
    c = (196, 44, 66)
    way = curve((150, 216), (40, 230), (60, 296), 10) + curve((60, 296), (90, 356), (236, 300), 10) + curve((236, 300), (340, 268), (380, 330), 8)
    for wd, q in ((66, BLACK), (64, WHITE), (50, BLACK), (48, c)):
        p.d.line(way, fill=q, width=wd, joint="curve")
        for x, y in (way[0], way[-1]):
            p.d.ellipse([x - wd / 2, y - wd / 2, x + wd / 2, y + wd / 2], fill=q)
    for i in range(0, len(way) - 1, 2):     # ermine tails
        (x0, y0), (x1, y1) = way[i], way[i + 1]
        n = math.hypot(x1 - x0, y1 - y0) or 1
        for s in (-1, 1):
            x, y = x0 - (y1 - y0) / n * 28 * s, y0 + (x1 - x0) / n * 28 * s
            p.d.line([(x - 1, y - 3), (x + 1, y + 3)], fill=BLACK, width=2)
        p.poly(star_points(x0, y0, 6, 3, 6), GOLD, None)
    put(p, dummy(), 170, 226)
    return p


# ------------------------------------------------------------------ the court

def horse_head(i=0, c=(166, 104, 62), mane=(70, 46, 40)):
    """Looks out of its stable and chews."""
    p = Pic(58, 66)
    b = i % 2
    p.poly([(14, 65), (16, 26), (24, 12), (38, 12), (46, 28), (47, 65)], c)
    for k in (-1, 1):
        p.poly([(31 + k * 9, 16), (31 + k * 13, 1), (31 + k * 4, 12)], c)
    p.poly([(26, 14), (31, 4), (37, 14), (34, 30), (31, 24), (28, 30)], mane)
    rbox(p, 17, 38, 45, 60, 10, shade(c, 1.35))
    for k in (-1, 1):
        p.disc(31 + k * 8, 28, 3, WHITE).disc(31 + k * 8, 28, 1, BLACK)
        p.oval(31 + k * 7 - 2, 43, 31 + k * 7 + 2, 48, BLACK)
    p.line([(24, 53 + b), (31, 55 - b), (38, 53 + b)], BLACK, 2)
    if b:
        p.line([(36, 54), (48, 50)], STRAW, 3)
    else:
        p.line([(36, 54), (49, 58)], STRAW, 3)
    return p


def stable(w, h, doors=2):
    p = Pic(w, h)
    p.box(0, 14, w - 1, h - 1, (176, 124, 82))
    for x in range(8, w, 12):
        p.d.line([(x, 15), (x, h - 2)], fill=(150, 102, 66))
    for y in range(0, 24, 8):               # thatch
        for x in range(-8 + (y // 8 % 2) * 8, w, 16):
            p.d.chord([x, y, x + 16, y + 16], 0, 180, fill=(222, 186, 96), outline=(170, 132, 60))
    p.d.rectangle([0, 0, w - 1, 6], fill=(222, 186, 96))
    p.d.line([(0, 0), (w - 1, 0)], fill=BLACK)
    n = w / doors
    for k in range(doors):
        x = n * (k + 0.5)
        p.box(x - 34, 34, x + 34, h - 1, (72, 48, 48))
        p.box(x - 36, h - 40, x + 36, h - 1, (150, 98, 58))
        p.line([(x - 35, h - 2), (x + 35, h - 39)], (110, 70, 44), 4)
        p.d.rectangle([x - 36, h - 40, x + 36, h - 1], outline=BLACK)
    return p


def chariot(i=0):
    """Broken down; somebody is working on it: his legs show."""
    p = Pic(190, 116)
    ground(p, 90, 106, 74, 8)
    b = i % 2
    for k, u in ((-1, 60), (1, 80)):        # legs, tapping
        p.line([(u, 84), (u + k * 4, 104 - 3 * b * (k > 0))], BLACK, 11).line([(u, 84), (u + k * 4, 104 - 3 * b * (k > 0))], SKIN, 9)
        p.oval(u + k * 4 - 8, 100 - 3 * b * (k > 0), u + k * 4 + 8, 111 - 3 * b * (k > 0), (120, 84, 60))
    p.line([(120, 70), (188, 84)], BLACK, 8).line([(120, 70), (188, 84)], WOOD, 6)
    p.poly([(18, 26), (30, 18), (120, 40), (126, 78), (24, 78)], (90, 120, 190)).poly([(18, 26), (30, 18), (120, 40), (118, 50)], GOLD)
    p.poly(star_points(66, 58, 14, 6, 6), GOLD)
    p.disc(34, 78, 26, (150, 98, 58)).disc(34, 78, 19, (214, 196, 160))
    for a in range(0, 180, 45):
        t = math.radians(a + 12)
        p.line([(34 - 20 * math.cos(t), 78 - 20 * math.sin(t)), (34 + 20 * math.cos(t), 78 + 20 * math.sin(t))], (150, 98, 58), 5)
    p.disc(34, 78, 6, GOLD)
    # the other wheel lies beside it, tools too
    p.oval(120, 88, 172, 110, (150, 98, 58)).oval(127, 92, 165, 106, (214, 196, 160)).oval(141, 96, 151, 102, GOLD)
    p.line([(100, 108), (114, 101)], STEEL, 4)
    return p


def well():
    p = Pic(84, 104)
    ground(p, 42, 96, 36, 6)
    p.box(8, 60, 76, 94, (170, 164, 156)).d.ellipse([8, 84, 76, 102], fill=(170, 164, 156), outline=BLACK)
    p.d.rectangle([9, 74, 75, 93], fill=(170, 164, 156))
    p.oval(8, 50, 76, 72, (196, 190, 180)).oval(16, 54, 68, 69, (60, 90, 130))
    for y in (76, 86):
        p.d.arc([8, y - 10, 76, y + 8], 10, 170, fill=(134, 128, 122))
    for x in (12, 70):
        p.box(x - 3, 16, x + 3, 62, DARKWOOD)
    p.poly([(0, 24), (42, 0), (84, 24), (78, 28), (6, 28)], (206, 90, 74))
    p.line([(42, 28), (42, 52)], BLACK, 2).box(34, 48, 50, 60, (176, 118, 68))
    return p


def fountain(i=0, w=150):
    """Small king, big jug."""
    p = Pic(w, 130)
    ground(p, w / 2, 116, w / 2 - 4, 12)
    p.oval(4, 70, w - 5, 126, (200, 192, 180)).oval(14, 74, w - 15, 116, (110, 184, 226))
    for k in range(3):
        r = 14 + (k * 16 + i * 5) % 48
        p.d.ellipse([w / 2 - r, 96 - r * 0.36, w / 2 + r, 96 + r * 0.36], outline=(206, 234, 246))
    p.box(w / 2 - 12, 56, w / 2 + 12, 96, (214, 206, 194)).oval(w / 2 - 30, 44, w / 2 + 30, 64, (214, 206, 194)).oval(w / 2 - 24, 46, w / 2 + 24, 58, (150, 206, 236))
    q = Pic(60, 60)
    body(q, 30, 24, 50, 10, 13, (214, 206, 194), feet=None)
    head(q, 30, 14, 9, (214, 206, 194), "shut", 0, "o")
    q.poly([(22, 8), (21, 0), (26, 4), (30, 0), (34, 4), (39, 0), (38, 8)], (214, 206, 194))
    p.im.alpha_composite(q.im, (int(w / 2 - 30), 2))
    for k in range(5):                      # water in a bow
        t = ((k + i / 4) / 5)
        x, y = w / 2 + 4 + 44 * t, 20 - 40 * t + 110 * t * t
        p.d.ellipse([x - 3, y - 2, x + 3, y + 4], fill=(150, 206, 236), outline=(70, 130, 180))
    return p


def fig_tree():
    p = Pic(170, 170)
    p.d.ellipse([30, 140, 150, 168], fill=(0, 0, 0, 60))
    p.poly([(74, 158), (80, 100), (66, 74), (76, 70), (88, 92), (100, 66), (110, 72), (98, 104), (104, 158)], (134, 92, 60))
    for x, y, r in ((46, 74, 34), (124, 70, 36), (84, 42, 40), (60, 40, 30), (112, 38, 32), (84, 78, 26)):
        p.disc(x, y, r, (92, 156, 84))
    for x, y, r in ((46, 74, 33), (124, 70, 35), (84, 42, 39), (60, 40, 29), (112, 38, 31)):
        p.disc(x, y, r, (92, 156, 84), None)
    for x, y, r in ((38, 62, 16), (78, 26, 18), (120, 54, 18), (60, 84, 10), (100, 60, 14)):
        p.disc(x, y, r, (116, 178, 100), None)
    for x, y in ((30, 84), (58, 58), (96, 34), (136, 82), (118, 92), (74, 66), (140, 54), (50, 98)):
        p.disc(x, y, 5, (130, 70, 130))
    return p


def peacock(i=0):
    p = Pic(120, 96)
    x = 60
    k = (0, 4)[i % 2]
    ground(p, x, 90, 20, 4)
    for a in range(-80, 81, 16):
        t = math.radians(a)
        u, v = x + (46 + k) * math.sin(t), 74 - (54 + k) * math.cos(t)
        p.line([(x, 74), (u, v)], BLACK, 13).line([(x, 74), (u, v)], (70, 160, 130), 11)
        p.disc(u, v, 8, (70, 160, 130)).disc(u, v, 5, (60, 90, 190)).disc(u, v, 2, GOLD, None)
    for u in (-5, 5):
        p.line([(x + u, 80), (x + u, 90)], BLACK, 3)
    p.oval(x - 14, 52, x + 14, 86, (50, 100, 200))
    p.poly([(x - 6, 62), (x - 5, 34), (x + 5, 34), (x + 6, 62)], (50, 100, 200)).disc(x, 32, 8, (50, 100, 200))
    p.d.rectangle([x - 4, 36, x + 4, 60], fill=(50, 100, 200))
    for u in (-3, 3):
        p.disc(x + u, 31, 2, WHITE).dot(x + u, 31, BLACK)
    p.poly([(x - 2, 34), (x + 2, 34), (x, 39)], GOLD)
    for u in (-4, 0, 4):
        p.line([(x, 25), (x + u, 17)], BLACK).disc(x + u, 16, 2, GOLD)
    return p


# --------------------------------------------- under the hall: the mice dine too

def mouse_guest(c, crown=False, i=0):
    p = Pic(34, 36)
    b = i % 2
    p.oval(6, 18, 28, 40, c)
    for k in (-1, 1):
        p.disc(17 + k * 9, 8 + b, 6, c).disc(17 + k * 9, 8 + b, 3, (240, 180, 190), None)
    p.oval(7, 8 + b, 27, 26 + b, c)
    for k in (-1, 1):
        p.disc(17 + k * 4, 15 + b, 1, BLACK)
        p.line([(17 + k * 3, 21 + b), (17 + k * 13, 19 + b)], (90, 90, 100))
    p.disc(17, 20 + b, 2, (230, 110, 130))
    if crown:
        p.poly([(11, 9 + b), (10, 1 + b), (14, 5 + b), (17, b), (20, 5 + b), (24, 1 + b), (23, 9 + b)], GOLD)
    return p


def mouse_hall(w, h):
    """Their table is a ruler, their lamp a ring with a candle end."""
    p = Pic(w, h)
    p.d.rectangle([0, 0, w, h], fill=(110, 78, 74))
    for y in range(0, h, 14):
        for x in range((y // 14 % 2) * 20 - 20, w, 40):
            p.d.rectangle([x, y, x + 39, y + 13], outline=(94, 64, 62))
    p.d.rectangle([0, h - 12, w, h], fill=(150, 108, 88))
    return p


# ---------------------------------------------------- the gallery, and the guards

def portrait(kind):
    """The king through the ages; every one by a different court painter."""
    p = frame(40, 40, {"baby": (190, 220, 240), "boy": (200, 230, 190), "king": (240, 210, 170), "spear": (226, 190, 210), "horse": (200, 220, 246), "back": (232, 220, 190)}[kind], (222, 168, 62))
    q = Pic(80, 80)
    if kind == "baby":
        head(q, 40, 44, 11, (222, 184, 135), "angry", 0, "sing", beard=((150, 150, 152), "tash"))
        hat(q, 40, 44, 11, "crown")
        q.disc(40, 60, 5, RED)
    elif kind == "boy":
        head(q, 40, 46, 10, (222, 184, 135), "dots", 0, "flat", hair=((90, 80, 70), "mop"))
        hat(q, 40, 45, 10, "crown")
    elif kind == "king":
        saul(q, 40, 46, 12, "glad", "smile")
    elif kind == "spear":
        saul(q, 36, 46, 11, "angry", "flat")
        spear(q, 54, 22, 70)
    elif kind == "horse":
        q.oval(24, 44, 58, 66, (150, 98, 58)).poly([(52, 50), (56, 34), (64, 34), (66, 44), (58, 56)], (150, 98, 58))
        head(q, 40, 36, 7, (222, 184, 135), "dots", 0, "flat", beard=(GREY, "full"))
        hat(q, 40, 36, 7, "crown")
    elif kind == "back":                    # he would not turn round
        q.disc(40, 44, 13, (130, 130, 132)).disc(40, 44, 10, None, GOLD)
        q.d.ellipse([29, 33, 51, 55], outline=GOLD, width=3)
    im = q.im.crop((24, 24, 56, 56)) if kind != "horse" else q.im.crop((26, 25, 66, 65)).resize((32, 32), Image.NEAREST)
    p.im.paste(im, (4, 4), im)
    p.d = ImageDraw.Draw(p.im)
    p.d.rectangle([4, 4, 35, 35], outline=BLACK)
    return p


def lying_guard(i=0):
    """Has slid down by and by, and snores on his back."""
    p = Pic(150, 52)
    b = (0, 1, 2, 1)[i % 4]
    c = (70, 110, 190)
    p.d.ellipse([4, 38, 146, 51], fill=(0, 0, 0, 60))
    p.poly([(38, 16 - b), (96, 12 - b), (112, 24), (112, 44), (40, 46)], c)
    p.oval(44, 9 - b, 92, 44, STEEL)
    p.line([(68, 12 - b), (68, 42)], shade(STEEL, 0.7))
    for y in (26, 42):
        p.oval(108, y - 7, 132, y + 5, shade(c, 0.8)).poly([(126, y - 9), (138, y - 11), (141, y + 4), (128, y + 5)], (90, 62, 48))
    head(p, 26, 30, 13, SKIN, "shut", 0, "o" if b else "flat", blush=True)
    p.d.pieslice([10, 14, 42, 46], 100, 260, fill=STEEL, outline=BLACK)
    rope(p, curve((12, 24), (0, 14), (3, 34), 5), BLUE, 4)
    rope(p, [(56, 42), (74, 46), (90, 40)], shade(c, 0.86), 7)
    p.disc(92, 39, 4, SKIN)
    return p


def card_player(who, i=0):
    p = Pic(80, 96)
    x = 40
    c = (RED, (90, 130, 90))[who]
    body(p, x, 42, 86, 14, 18, c, belt=GOLD)
    head(p, x, 29, 12, (SKIN, TAN)[who], "dots", ((2, -2), (-2, 2))[who][i % 2], "smile" if who else "flat", hair=((60, 44, 40), "cap"))
    s = 1 if who == 0 else -1
    arm(p, x + s * 13, 48, [(s * 8, 8), (s * 6, -4)], shade(c, 0.86))
    for k in range(3):
        q = Pic(14, 18)
        q.box(1, 1, 11, 16, WHITE).disc(6, 8, 2, RED, None)
        p.im.alpha_composite(q.im.rotate(-20 + 20 * k, Image.NEAREST, expand=True), (int(x + s * 27 - 14 + 5 * k), 34))
    if who:                                 # and the ace is behind him
        p.box(x + 14, 60, x + 25, 75, WHITE).poly(star_points(x + 20, 67, 4, 2, 4), BLACK, None)
        arm(p, x + 13, 48, [(9, 10), (6, 16)], shade(c, 0.86))
    else:
        arm(p, x - 13, 48, [(-4, 12), (6, 20)], shade(c, 0.86))
    return p


def barrel_table():
    p = Pic(66, 60)
    ground(p, 33, 54, 28, 5)
    p.poly([(10, 18), (56, 18), (60, 34), (55, 54), (11, 54), (6, 34)], (170, 112, 64))
    p.box(8, 30, 58, 34, IRON).box(9, 44, 57, 48, IRON)
    p.oval(6, 6, 60, 28, (206, 150, 96))
    for x, y in ((22, 14), (32, 18), (40, 13)):
        p.poly([(x - 5, y - 3), (x + 4, y - 5), (x + 6, y + 3), (x - 3, y + 5)], WHITE)
    return p


def sentry_box(i=0):
    """On the lawn; whoever is in it sleeps like the others."""
    p = Pic(72, 118)
    ground(p, 36, 110, 32, 6)
    p.box(8, 26, 64, 110, (250, 248, 240))
    for k in range(-1, 4):
        y = 30 + 22 * k
        p.d.polygon([(9, y + 11), (63, y), (63, y + 11), (9, y + 22)], fill=(206, 62, 70))
    p.d.rectangle([0, 111, 71, 117], fill=(0, 0, 0, 0))
    p.d.rectangle([0, 0, 71, 25], fill=(0, 0, 0, 0))
    p.d.rectangle([8, 26, 64, 110], outline=BLACK)
    p.poly([(2, 28), (36, 0), (70, 28)], (70, 100, 170)).disc(36, 3, 4, GOLD)
    p.d.pieslice([17, 38, 55, 80], 180, 360, fill=(60, 50, 70), outline=BLACK)
    p.d.rectangle([17, 58, 55, 109], fill=(60, 50, 70))
    p.d.line([(17, 58), (17, 109)], fill=BLACK)
    p.d.line([(55, 58), (55, 109)], fill=BLACK)
    q = Pic(72, 90)
    b = i % 2
    body(q, 36, 40, 80, 12, 14, RED, belt=GOLD)
    head(q, 38, 28 + b, 11, SKIN, "shut", 0, "o" if b else "flat")
    hat(q, 38, 28 + b, 11, "helmet", RED)
    im = q.im
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rectangle([18, 0, 54, 90], fill=255)
    p.im.paste(im, (0, 22), Image.composite(im.getchannel("A"), Image.new("L", im.size, 0), m))
    return p


def flag(i=0, c=RED):
    """On a tower, in the wind."""
    p = Pic(60, 54)
    k = i % 3
    y = [0, 3, 6]
    p.box(4, 2, 7, 53, DARKWOOD).disc(5, 3, 3, GOLD)
    top = [(8, 6)] + [(8 + 9 * j, 8 + 3 * math.sin((j + k * 1.3) * 1.5)) for j in range(1, 6)]
    bot = [(x, v + 20) for x, v in reversed(top)]
    p.poly(top + bot, c)
    mx, my = 28, 18 + 3 * math.sin((2 + k * 1.3) * 1.5)
    p.poly([(mx - 7, my + 5), (mx - 8, my - 5), (mx - 3, my), (mx, my - 7), (mx + 3, my), (mx + 8, my - 5), (mx + 7, my + 5)], GOLD)
    return p


def wall_torch():
    p = Pic(20, 34)
    p.box(7, 12, 12, 32, DARKWOOD).box(4, 9, 15, 14, IRON)
    return p


# ------------------------------------------------------- the chess room; and a small one

def chess_cat(i=0):
    """It is winning."""
    p = Pic(74, 90)
    c = (110, 112, 130)
    b = i % 4
    ground(p, 36, 85, 28, 4)
    p.box(8, 66, 64, 84, (200, 70, 90)).box(12, 56, 60, 68, (90, 130, 200))
    rope(p, curve((50, 54), (70, 52), (66, 30 - 3 * (b % 2)), 6), c, 6)
    p.oval(16, 28, 54, 62, c)
    p.oval(24, 38, 46, 60, (224, 226, 234), None)
    p.oval(12, 6, 50, 36, c)
    for k in (-1, 1):
        p.poly([(31 + k * 17, 16), (31 + k * 16, 0), (31 + k * 5, 8)], c)
        if b == 3:
            p.line([(31 + k * 8 - 4, 20), (31 + k * 8 + 4, 20)], BLACK, 2)
        else:
            p.oval(31 + k * 8 - 5, 14, 31 + k * 8 + 5, 25, (190, 220, 90)).box(31 + k * 8 - 2, 15, 31 + k * 8, 24, BLACK)
        for v in (26, 29):
            p.line([(31 + k * 6, v), (31 + k * 20, v - 2)], (230, 230, 236))
    p.poly([(28, 25), (34, 25), (31, 28)], PINK).line([(31, 28), (28, 31)], BLACK).line([(31, 28), (34, 31)], BLACK)
    if b == 2:
        rope(p, [(20, 46), (6, 42)], c, 7)
    return p


def thinker(i=0):
    """The general, whose move it has been since yesterday."""
    p = Pic(80, 100)
    x = 40
    b = i % 4
    ground(p, x, 94, 24, 4)
    p.box(x - 22, 40, x - 16, 92, WOOD).box(x - 22, 66, x + 16, 76, WOOD)
    body(p, x, 44, 78, 16, 19, (90, 110, 80), feet=None)
    for k in (-8, 10):
        p.box(x + k, 74, x + k + 10, 90, (70, 86, 64)).oval(x + k - 1, 86, x + k + 15, 96, (90, 62, 48))
    for k in (-1, 1):
        p.oval(x + k * 15 - 7, 42, x + k * 15 + 7, 50, GOLD)
    head(p, x + 3, 29, 13, TAN, "shut" if b == 3 else "dots", 2, "flat", beard=((150, 150, 152), "tash"), hair=((150, 150, 152), "sides"))
    for u, v in ((-15, 14), (18, 10), (-10, 4)):
        if (b + u) % 2:
            p.d.polygon([(x + u, v - 5), (x + u + 3, v + 2), (x + u - 3, v + 2)], fill=(150, 210, 250), outline=BLACK)
    arm(p, x + 14, 50, [(8, 10), (-8, -12)], (76, 94, 68))
    return p


def chess_table():
    p = Pic(118, 84)
    ground(p, 58, 78, 48, 5)
    for x in (22, 90):
        p.box(x, 44, x + 6, 78, DARKWOOD)
    p.poly([(16, 12), (102, 12), (114, 48), (4, 48)], (150, 98, 58)).poly([(4, 48), (114, 48), (114, 54), (4, 54)], (120, 76, 48))
    for r in range(4):
        for q in range(8):
            y0, y1 = 15 + 7.5 * r, 15 + 7.5 * (r + 1)
            l0, l1 = 20 - 3 * r * 0.9, 20 - 3 * (r + 1) * 0.9
            w0, w1 = (118 - 2 * l0) / 8, (118 - 2 * l1) / 8
            p.d.polygon([(l0 + q * w0, y0), (l0 + (q + 1) * w0, y0), (l1 + (q + 1) * w1, y1), (l1 + q * w1, y1)], fill=(250, 240, 214) if (q + r) % 2 else (110, 76, 70))
    def piece(x, y, c, big=False):
        p.oval(x - 5, y - 4, x + 5, y + 2, c)
        p.poly([(x - 3, y - 2), (x + 3, y - 2), (x + 2, y - 12 - 5 * big), (x - 2, y - 12 - 5 * big)], c).disc(x, y - 14 - 5 * big, 3, c)
        if big:
            p.line([(x, y - 27), (x, y - 21)], BLACK, 2).line([(x - 2, y - 25), (x + 2, y - 25)], BLACK, 2)
    piece(26, 34, WHITE, True)
    piece(38, 22, WHITE)
    for x, y, g in ((58, 26, False), (72, 38, True), (84, 24, True), (94, 36, False), (66, 18, False), (44, 42, False)):
        piece(x, y, (90, 60, 110), g)
    return p


def chess_room(w, h):
    p = room(w, h, (110, 130, 180), tiled((w, h), (232, 222, 206), (214, 200, 184), 32, (196, 182, 166)), 56, stripes=(120, 140, 190))
    for x in (60, 270, 470):
        p.box(x - 30, 6, x + 30, 42, (222, 168, 62)).box(x - 25, 11, x + 25, 37, (214, 232, 214))
    for k, (x, c) in enumerate(((60, GREY), (270, (110, 112, 130)), (470, (238, 150, 60)))):      # past champions: cats
        p.oval(x - 13, 17, x + 13, 37, c)
        for s in (-1, 1):
            p.poly([(x + s * 11, 24), (x + s * 11, 12), (x + s * 3, 19)], c).dot(x + s * 5, 26, BLACK)
        p.poly([(x - 6, 17), (x - 7, 9), (x, 13), (x + 7, 9), (x + 6, 17)], GOLD)
    rug(p, w // 2 - 170, 84, w // 2 + 170, h - 14, (190, 80, 96))
    put(p, chess_table(), w // 2, 166)
    for k in range(7):                      # what the cat has taken
        x, y = w // 2 + 142 + (k % 4) * 11, 160 - (k // 4) * 13
        p.oval(x - 5, y - 4, x + 5, y + 2, WHITE).poly([(x - 3, y - 2), (x + 3, y - 2), (x + 2, y - 12), (x - 2, y - 12)], WHITE).disc(x, y - 14, 3, WHITE)
    return p


def privy(w, h):
    p = room(w, h, (120, 180, 170), tiled((w, h), WHITE, (206, 226, 222), 16, (190, 210, 206)), 34, stripes=(130, 190, 180))
    x = w // 2 - 6
    p.box(x - 20, 40, x + 20, 72, (246, 240, 226)).box(x - 24, 34, x + 24, 42, (222, 168, 62))
    p.d.pieslice([x - 26, 66, x + 26, 132], 0, 180, fill=(246, 240, 226), outline=BLACK)
    p.oval(x - 28, 84, x + 28, 104, (222, 168, 62))
    for k in range(9):                      # the paper has got away
        p.box(w - 22 - 5 * k, h - 26 + 2 * (k % 3), w - 12 - 5 * k, h - 18 + 2 * (k % 3), WHITE, (190, 190, 190))
    p.disc(w - 14, h - 34, 9, WHITE).disc(w - 14, h - 34, 3, (170, 130, 90))
    return p


def reader(i=0):
    """Nobody is to disturb him."""
    p = Pic(78, 96)
    x = 39
    b = i % 2
    for k in (-1, 1):
        rope(p, [(x + k * 9, 64), (x + k * 13, 86)], SKIN, 9)
        p.box(x + k * 13 - 7, 72, x + k * 13 + 7, 80, RED)
        p.oval(x + k * 14 - 8, 82, x + k * 14 + 8, 93, (90, 62, 48))
    body(p, x, 38, 68, 14, 18, RED, feet=None)
    head(p, x, 25, 12, SKIN, "dots", (-1, 1)[b], "o", blush=True)
    hat(p, x, 25, 12, "helmet", BLUE)
    p.box(x - 25, 36, x + 25, 66, (250, 244, 226)).line([(x, 36), (x, 66)], (180, 170, 150))
    p.oval(x - 28, 33, x - 21, 69, (230, 218, 190)).oval(x + 21, 33, x + 28, 69, (230, 218, 190))
    for s in (-1, 1):
        for k in range(4):
            p.line([(x + s * 12 - 7, 43 + 5 * k), (x + s * 12 + 7, 43 + 5 * k)], (150, 140, 124))
        p.disc(x + s * 25, 52, 4, SKIN)
    return p


def card_room(w, h):
    p = room(w, h, (176, 104, 84), planks((w, h), (182, 138, 104), seed=12), 44, stripes=(186, 114, 92))
    for k in range(6):                      # hooks: a crown for every weather
        x = 40 + k * 44
        p.line([(x, 8), (x, 14)], BLACK, 3)
        if k % 2:
            p.d.chord([x - 13, 12, x + 13, 42], 180, 360, fill=STEEL, outline=BLACK)
            p.box(x - 14, 25, x + 14, 29, shade(STEEL, 0.8))
        else:
            spear(p, x, 2, 44)
    return p


def porter_room(w, h):
    """Where the keys hang; the porter hangs beside them."""
    p = room(w, h, (110, 140, 110), planks((w, h), (160, 128, 100), seed=14), 48, stripes=(120, 150, 118))
    for r in range(2):
        for k in range(int((w - 60) / 20)):
            x, y = 30 + 20 * k, 6 + 18 * r
            p.d.ellipse([x - 4, y, x + 4, y + 7], outline=(120, 84, 30), width=2)
            p.line([(x, y + 7), (x, y + 15)], (120, 84, 30), 2).line([(x, y + 13), (x + 3, y + 13)], (120, 84, 30), 2)
    return p


def porter(i=0):
    """With the biggest key of all, in a hammock."""
    p = Pic(220, 110)
    b = i % 4
    k = (0, 2, 3, 2)[b]
    for x in (24, 196):
        p.box(x - 4, 10, x + 4, 104, DARKWOOD)
        p.oval(x - 11, 98, x + 11, 108, DARKWOOD)
    y = 54 + k
    net = (236, 206, 150)
    l, r = 26, 194
    p.poly(curve((l, 24), (110, y + 40), (r, 24), 14) + list(reversed(curve((l, 24), (110, y - 14), (r, 24), 14))), shade(net, 0.84))
    p.oval(70, y - 14, 162, y + 24, (90, 130, 180))
    for u in (156, 170):
        p.oval(u - 7, y - 20, u + 7, y + 4, SKIN)
    p.poly(curve((l, 25), (110, y + 84), (r, 25), 14) + list(reversed(curve((l, 25), (110, y + 36), (r, 25), 14))), net)
    for t in range(1, 12):
        p.line([curve((l, 25), (110, y + 84), (r, 25), 12)[t], curve((l, 25), (110, y + 36), (r, 25), 12)[t]], shade(net, 0.8))
    head(p, 62, y - 10, 13, TAN, "shut", 0, "o" if b in (1, 2) else "flat", beard=((200, 200, 196), "full"), blush=True)
    hat(p, 62, y - 10, 13, "night", (200, 90, 110))
    p.d.ellipse([92, y - 26, 114, y - 4], outline=BLACK, width=7)
    p.d.ellipse([93, y - 25, 113, y - 5], outline=(222, 168, 62), width=5)
    p.box(112, y - 18, 150, y - 12, (222, 168, 62)).box(138, y - 12, 142, y - 3, (222, 168, 62)).box(145, y - 12, 149, y - 3, (222, 168, 62))
    return p


def apprentice(i=0):
    """Carries more spears than he can see over; walks to the right."""
    p = Pic(96, 88)
    x = 44
    b = i % 2
    ground(p, x, 82, 20, 4)
    for k, d in ((-1, (7, -5)[b]), (1, (-5, 7)[b])):
        p.line([(x + k * 5, 62), (x + d, 78)], BLACK, 9).line([(x + k * 5, 62), (x + d, 78)], (110, 84, 70), 7)
        p.oval(x + d - 4, 74, x + d + 9, 83, (90, 62, 48))
    body(p, x, 40, 68, 11, 13, (214, 176, 90), feet=None, belt=DARKWOOD)
    head(p, x, 28, 12, SKIN, "wide", 2, "o", hair=((150, 84, 48), "mop"))
    for k in range(5):
        y = 40 + 4 * k + b
        p.line([(4 + 3 * (k % 2), y + 6), (84 + 3 * (k % 2), y - 4)], BLACK, 5).line([(4 + 3 * (k % 2), y + 6), (84 + 3 * (k % 2), y - 4)], (192, 128, 64), 3)
        q = 84 + 3 * (k % 2)
        p.poly([(q + 8, y - 6), (q, y - 9), (q - 3, y - 4), (q, y)], STEEL)
    for u in (30, 58):
        p.disc(u, 60 + b, 4, SKIN)
    return p


def lookout(i=0):
    """Keeps watch, with one eye, the wrong way."""
    p = Pic(80, 92)
    x = 40
    b = i % 2
    ground(p, x, 86, 18, 4)
    body(p, x, 40, 80, 13, 15, (70, 110, 190), belt=GOLD)
    head(p, x, 27, 12, SKIN, "dots", 2, "smile")
    hat(p, x, 27, 12, "helmet", BLUE)
    y = 27 + 2 * b
    p.poly([(x + 5, y - 3), (x + 20, y - 5), (x + 20, y + 5), (x + 5, y + 3)], (222, 168, 62)).poly([(x + 20, y - 6), (x + 36, y - 8), (x + 36, y + 8), (x + 20, y + 6)], (150, 98, 58))
    arm(p, x + 12, 46, [(12, 4), (12, -13 + 2 * b)], (58, 94, 164))
    arm(p, x - 12, 46, [(-5, 10), (2, 18)], (58, 94, 164))
    return p


def crown_bush(k=1.0):
    """The gardener has been told to cut a crown."""
    p = Pic(96, 84)
    ground(p, 48, 76, 38, 6)
    c = (92, 156, 84)
    p.box(44, 60, 52, 78, DARKWOOD)
    p.poly([(12, 62), (6, 16), (28, 36), (48, 6), (68, 36), (90, 16), (84, 62)], c)
    for x, y in ((6, 15), (48, 7), (90, 15)):
        p.disc(x, y, 6, (232, 90, 104))
    for x, y in ((24, 48), (40, 32), (56, 44), (70, 52), (34, 54), (50, 22)):
        p.line([(x, y), (x + 5, y + 4)], (64, 124, 62), 2)
    p.d.line([(14, 54), (82, 54)], fill=(64, 124, 62), width=2)
    return p


def flower_bed(w=128, cols=((230, 80, 90), WHITE, (250, 200, 80)), seed=1):
    p = Pic(w, 46)
    p.d.rounded_rectangle([1, 8, w - 2, 44], 14, fill=(140, 96, 66), outline=BLACK)
    rng = np.random.default_rng(seed)
    for r in range(3):
        for k in range(int((w - 16) / 13)):
            x, y = 12 + 13 * k + (r % 2) * 6, 15 + 10 * r + int(rng.integers(-1, 2))
            if x > w - 9:
                continue
            p.line([(x, y + 3), (x, y + 8)], (70, 130, 62), 2)
            c = cols[(k + r) % len(cols)]
            p.disc(x, y, 4, c).disc(x, y, 1, GOLD if c != (250, 200, 80) else (200, 110, 40), None)
    return p


def seated(p):
    """What the rail in front of a listener leaves to be seen."""
    return dimmed(p).im.crop((0, 0, p.w, p.h - 18))


def sprites():
    s = {}

    def frames(name, make, n):
        for i in range(n):
            s[f"palace_{name}{i}"] = make(i)
    # the music room
    frames("flame", flame, 3)
    frames("cat", lambda i: dimmed(napping_cat(i), 0.86, STALLS), 4)
    frames("metronome", lambda i: dimmed(metronome(i), 0.72, STALLS), 4)
    frames("zzz", zzz, 4)
    frames("old", lambda i: seated(courtier("old", i)), 4)
    for n in ("glasses", "sheep", "eater", "lady"):
        frames(n, lambda i: seated(courtier(n, i)), 2)
    # around the gallery and the stairs
    frames("trainer", trainer, 2)
    for n in ("pots", "horn", "sing"):
        frames(n, lambda i: jail_man(n, i), 2)
    s["palace_bars"] = bars(148, 132)
    s["palace_minutes"], s["palace_hours"] = clock_hand(True), clock_hand(False)
    frames("white_note", white_note, 2)
    frames("deaf", deaf_guard, 2)
    frames("painter", painter_man, 2)
    frames("model", model, 2)
    frames("bather", bather, 2)
    s["palace_duck"], s["palace_duckling"], s["palace_bubble"] = duck(1.2, crown=True), duck(0.62), bubble(8)
    frames("chess_cat", chess_cat, 4)
    frames("thinker", thinker, 4)
    frames("guard", lambda i: guard((1, 2, 1)[i]), 3)
    frames("lying", lying_guard, 4)
    # the kitchen and its neighbours
    frames("cook_pot", pot_cook, 2)
    for n in ("toss", "taste", "chase"):
        frames("cook_" + n, lambda i: cook(n, i), 2)
    frames("pancake", pancake, 6)
    frames("smoke", smoke, 4)
    frames("fire", fire, 3)
    frames("chicken", chicken, 2)
    frames("piggy", piggy, 4)
    for n in ("coin", "cheese"):
        frames("mouse_" + n, lambda i: mouse(i, n), 2)
    for n, number in (("beard", "5"), ("knitter", "6"), ("farmer", "7"), ("sleeper", "9"), ("kid", "99")):
        frames("w_" + n, lambda i: waiting(n, i, number), 2)
    # the smithy and the library
    frames("smith", smith, 3)
    frames("grinder", grinder, 3)
    frames("apprentice", apprentice, 2)
    frames("reader", reader, 2)
    frames("librarian", lambda i: librarian(i).im.crop((0, 0, 76, 60)), 2)
    frames("hush", hush, 3)
    frames("bookworm", lambda i: flipped(bookworm(i)), 2)
    frames("scout", lambda i: flipped(scout(i)), 2)
    frames("tailor", tailor, 2)
    # the king's table, the court, the round hall
    for n in ("knight", "burp", "drinker"):
        frames("g_" + n, lambda i: guest(n, i).im.crop((0, 0, 70, 66)), 2)
    frames("g_soup", lambda i: guest("soup", i), 2)
    frames("jester", jester, 4)
    frames("dog", thief_dog, 4)
    frames("horse0_", horse_head, 2)
    frames("horse1_", lambda i: horse_head(i, (226, 220, 210), (120, 120, 134)), 2)
    frames("chariot", chariot, 2)
    frames("fountain", fountain, 4)
    frames("peacock", peacock, 2)
    s["palace_carousel"] = carousel()
    frames("card0_", lambda i: card_player(0, i), 2)
    frames("card1_", lambda i: card_player(1, i), 2)
    s["palace_barrel"] = barrel_table()
    frames("porter", porter, 4)
    frames("flag", flag, 3)
    frames("sentry", sentry_box, 2)
    frames("lookout", lookout, 2)
    return {k: v.im if isinstance(v, Pic) else v for k, v in s.items()}
