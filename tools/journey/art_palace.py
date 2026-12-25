"""The palace's own sprites (what moves in its rooms), and the ways of drawing
people, beasts and furniture that its painter shares with them.

People are seen from the front, a little from above: about 75 pixels high,
with a face one can read. King Saul has grey hair under a yellow crown and
David orange hair, as on the original sprites."""
import math

import numpy as np
from PIL import Image, ImageDraw

from sprites import BLACK, COLORS, Pic, shade, star_points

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


# ------------------------------------------------------------------- writing

# Capitals five pixels wide and seven high; drawn twice as large they can just be read on a phone.
LETTERS = {
    "A": ".###.#...##...#######...##...##...#", "B": "####.#...##...#####.#...##...#####.", "C": ".###.#...##....#....#....#...#.###.",
    "D": "####.#...##...##...##...##...#####.", "E": "######....#....####.#....#....#####", "F": "######....#....####.#....#....#....",
    "G": ".###.#...##....#.####...##...#.###.", "H": "#...##...##...#######...##...##...#", "I": "###.#..#..#..#..#.###", "J": "..###...#....#....#.#..#.#..#..##..",
    "K": "#...##..#.#.#..##...#.#..#..#.#...#", "L": "#....#....#....#....#....#....#####", "M": "#...###.###.#.##.#.##...##...##...#",
    "N": "#...###..##.#.##..###...##...##...#", "O": ".###.#...##...##...##...##...#.###.", "P": "####.#...##...#####.#....#....#....",
    "Q": ".###.#...##...##...##.#.##..#..##.#", "R": "####.#...##...#####.#.#..#..#.#...#", "S": ".#####....#.....###.....#....#####.",
    "T": "#####..#....#....#....#....#....#..", "U": "#...##...##...##...##...##...#.###.", "V": "#...##...##...##...##...#.#.#...#..",
    "W": "#...##...##...##.#.##.#.###.###...#", "X": "#...##...#.#.#...#...#.#.#...##...#", "Y": "#...##...#.#.#...#....#....#....#..",
    "Z": "#####....#...#...#...#...#....#####",
    "0": ".###.#...##..###.#.###..##...#.###.", "1": ".#.##..#..#..#..#.###", "2": ".###.#...#....#...#...#...#...#####", "3": "####.....#....#.###.....#....#####.",
    "4": "...#...##..#.#.#..#.#####...#....#.", "5": "######....####.....#....##...#.###.", "6": ".###.#....#....####.#...##...#.###.", "7": "#####....#...#...#...#....#....#...",
    "8": ".###.#...##...#.###.#...##...#.###.", "9": ".###.#...##...#.####....#....#.###.",
    ".": "......#", ",": ".........#.##.", "!": "#####.#", "?": ".###.#...#....#...#...#.........#..", "'": "##.....", ":": "..#...#", "-": ".........###.........", "&": ".#...#.#..#.#...#...#.#.##..#..##.#",
    "+": ".......#....#..#####..#....#.......", ">": "...#.......#.......#.#######.....#.....#.....#...", "/": "....#....#...#...#...#...#....#....",
}


assert all(len(g) % 7 == 0 for g in LETTERS.values())


def wide(s, k=2):
    """How wide a line of writing is, in pixels."""
    return sum((len(LETTERS[c]) // 7 + 1 if c != " " else 4) * k for c in s) - k


def write(p, x, y, s, c=BLACK, k=2, middle=False, edge=None, rng=None):
    """A line of capitals from (x, y) on (its upper left corner, or with [middle] the middle of its upper edge). [k]: their
    size; [edge]: the colour of a line around them; [rng]: by an unsteady hand."""
    if middle:
        x -= wide(s, k) / 2
    x = int(round(x))
    for q in ((edge, 1), (c, 0)):
        if q[0] is None:
            continue
        u = x
        shaky = np.random.default_rng(rng) if rng is not None else None
        for ch in s:
            if ch == " ":
                u += 4 * k
                continue
            g = LETTERS[ch]
            n = len(g) // 7
            o = int(shaky.integers(-k // 2, k // 2 + 1)) if shaky is not None else 0
            for i, b in enumerate(g):
                if b == "#":
                    a, v = u + (i % n) * k, int(y) + o + (i // n) * k
                    p.d.rectangle([a - q[1], v - q[1], a + k - 1 + q[1], v + k - 1 + q[1]], fill=q[0])
            u += (n + 1) * k
    return p


def board(lines, c=BLACK, back=CREAM, frame=(150, 98, 58), k=2, pad=7, gap=5, post=0, edge=4, least=0):
    """A sign: some lines of writing on a board ([post]: on a post so high; [least]: at least so wide)."""
    w = max(max(wide(s, k) for s in lines) + 2 * (pad + edge), least)
    h = len(lines) * 7 * k + (len(lines) - 1) * gap + 2 * (pad + edge) - 2
    p = Pic(int(w), int(h + post))
    if post:
        p.box(w / 2 - 4, h - 2, w / 2 + 4, h + post - 1, shade(frame, 0.8))
    p.box(0, 0, w - 1, h - 1, frame).box(edge, edge, w - 1 - edge, h - 1 - edge, back)
    p.d.line([(1, 1), (w - 2, 1)], fill=shade(frame, 1.3))
    for i, s in enumerate(lines):
        write(p, w / 2, edge + pad - 1 + i * (7 * k + gap), s, c, k, True)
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


def candles(i):
    """The three flames of a candelabrum, each with a mind of its own."""
    p = Pic(64, 22)
    for k in range(3):
        p.im.alpha_composite(flame((i + 2 * k) % 3).im, (24 * k, 0))
    return p


def low_window(w=74, h=36, sky=(176, 220, 250), frame=(226, 208, 186)):
    """Broad and low: for a wall of which only a strip is seen."""
    p = Pic(w, h)
    p.box(3, 0, w - 4, h - 6, frame)
    m = w // 2
    for x0, x1 in ((8, m - 3), (m + 2, w - 9)):
        p.d.rectangle([x0, 4, x1, h - 10], fill=sky, outline=BLACK)
    for x, y, r in ((17, 13, 6), (24, 11, 7), (50, 16, 6), (57, 14, 6)):
        p.d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=WHITE)
    p.box(m - 2, 1, m + 1, h - 7, frame)
    p.box(0, h - 7, w - 1, h - 1, frame)
    return p


def low_curtain(side, c=(62, 90, 176), tie=GOLD):
    """One of a pair beside such a window, tied back on its [side]."""
    p = Pic(28, 43)
    p.poly([(0, 0), (27, 0), (22, 12), (12, 23), (16, 42), (0, 42)], c)
    for l in ([(9, 1), (4, 22)], [(17, 1), (9, 19)], [(5, 28), (5, 40)], [(10, 28), (11, 40)]):
        p.line(l, shade(c, 0.7))
    p.d.polygon([(0, 21), (13, 20), (13, 26), (0, 26)], fill=tie, outline=BLACK)
    return p if side < 0 else flipped(p)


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


def low_throne():
    """The king's chair, and so broad that a cat can lie on it (it is put there by the game)."""
    p = Pic(118, 46)
    g, d = (222, 168, 62), (190, 138, 48)
    p.poly([(18, 34), (18, 12), (34, 3), (59, 0), (84, 3), (100, 12), (100, 34)], g)
    p.poly([(25, 34), (25, 15), (38, 8), (59, 5), (80, 8), (93, 15), (93, 34)], (176, 44, 74))
    p.box(20, 30, 98, 38, (206, 60, 92)).box(20, 37, 98, 45, d)
    for x in (1, 99):
        p.box(x + 2, 22, x + 15, 45, g).box(x, 15, x + 17, 24, (206, 60, 92))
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


def chimney():
    p = Pic(64, 84)
    c = (176, 96, 78)
    p.poly([(8, 20), (56, 20), (58, 80), (32, 83), (6, 80)], c)
    for y in range(30, 80, 11):
        p.d.line([(8, y), (57, y)], fill=shade(c, 0.76))
        for x in range(12 + (y // 11 % 2) * 8, 56, 16):
            p.d.line([(x, y), (x, min(80, y + 11))], fill=shade(c, 0.76))
    p.box(3, 10, 61, 21, shade(c, 1.2)).oval(16, 4, 48, 15, (60, 44, 48))
    return p


def pigeon(c=(150, 156, 176), left=False):
    """Listens for free."""
    p = Pic(46, 40)
    p.line([(20, 30), (19, 38)], (230, 120, 90), 2).line([(27, 30), (27, 38)], (230, 120, 90), 2)
    p.poly([(4, 22), (0, 30), (16, 30)], shade(c, 0.8))
    p.oval(6, 14, 36, 33, c)
    p.d.chord([10, 14, 30, 34], 20, 200, fill=shade(c, 0.82), outline=BLACK)
    p.d.rectangle([28, 12, 34, 22], fill=(110, 170, 150))
    p.disc(33, 9, 7, c)
    p.poly([(39, 8), (45, 11), (39, 12)], (240, 190, 90)).disc(35, 8, 1, BLACK)
    return flipped(p) if left else p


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


# The cells over the gallery of "Samson's mill": left edge and width, in the stage's pixels; and all from this row on, so high.
CELLS, CELL_TOP, CELL_H = ((630, 183), (867, 186), (1107, 186), (1315, 120)), 6, 83
# Who sits in which, where in it his picture's upper left corner lies, and how large that is.
INMATES = {"cupbearer": (1, 50, 0, 86, 90), "horn": (2, 12, -4, 84, 92), "pots": (2, 94, -4, 84, 92), "sing": (3, 20, -6, 84, 92)}


def caged(who, p):
    """Somebody in his cell, as he is seen from outside: with the bars before him (they are painted there already)."""
    k, x, y = INMATES[who][:3]
    w, h = CELLS[k][1], CELL_H
    b = np.asarray(bars(w, h).im)
    a = np.array(p.im)
    for v in range(a.shape[0]):
        for u in range(a.shape[1]):
            if a[v, u, 3] and 0 <= v + y < h and 0 <= u + x < w and b[v + y, u + x, 3]:
                a[v, u] = b[v + y, u + x]
            elif not (0 <= v + y < h and 0 <= u + x < w):
                a[v, u] = 0
    return pic_of(Image.fromarray(a))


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
    for i in range(w // 54 - 1):                 # (the last place is taken by a gate's post)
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


# ---------------------------------------------------------------- the kitchen

def cook_chase(i=0):
    """Behind the bench, with a net, and in despair; the bench hides what is below the belt."""
    p = Pic(92, 78)
    x = 46
    b = i % 2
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


def work_bench(w, h):
    """In the middle of the kitchen, seen from the front: the cook runs up and down behind it, the chicken on it."""
    p = Pic(w, h)
    a, b = 46, h - 42
    p.d.rounded_rectangle([1, 2, w - 2, h - 3], 6, fill=(84, 130, 140), outline=BLACK)
    for x, cols in ((6, ((236, 220, 170),) * 5), (w - 60, ((224, 70, 60), (110, 170, 80), (240, 150, 50), (224, 70, 60), (150, 90, 170)))):
        for k, (u, v) in enumerate(((10, 17), (24, 13), (38, 17), (17, 7), (31, 6))):
            p.disc(x + 3 + u, v + 4, 8, cols[k])
        p.poly([(x + 2, 24), (x + 52, 24), (x + 47, a + 4), (x + 7, a + 4)], (176, 118, 68)).box(x, 21, x + 54, 27, (196, 138, 84))
    p.box(1, b, w - 2, h - 3, (150, 98, 58))
    n = 4
    for k in range(n):
        x = 9 + k * (w - 16) / n
        p.box(x, b + 7, x + (w - 16) / n - 9, h - 9, (170, 114, 70)).disc(x + (w - 16) / n / 2 - 4, (b + h) / 2, 3, GOLD)
    p.box(0, a, w - 1, b, (232, 186, 126))
    p.line([(2, a + 2), (w - 3, a + 2)], (248, 212, 160), 2)
    for x, y in ((30, 12), (150, 20), (92, 44), (190, 46)):
        p.line([(x, a + y), (x + 30, a + y)], (210, 160, 100))
    for x, y, r in ((40, 40, 6), (62, 14, 4), (204, 14, 4), (128, 42, 5), (166, 24, 3)):      # spilt flour, and feathers
        p.disc(x, a + y, r, WHITE, None)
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


# ------------------------------------------------- the kitchen of "Honey cake"

BRICK = (204, 108, 84)


def bricked(p, x0, y0, x1, y1, c=BRICK, bw=24, bh=12, line=0.78):
    """Brickwork in a rectangle, with an outline."""
    p.box(x0, y0, x1, y1, c)
    for r, y in enumerate(range(int(y0), int(y1), bh)):
        if r:
            p.d.line([(x0 + 1, y), (x1 - 1, y)], fill=shade(c, line))
        for x in range(int(x0) + (bw // 2 if r % 2 else bw), int(x1), bw):
            p.d.line([(x, y + 1), (x, min(y + bh, y1 - 1))], fill=shade(c, line))
    return p


def boiling_pot(w=92, c=IRON):
    """It boils over, and nobody minds."""
    p = Pic(w, 92)
    x = w / 2
    for k in (-1, 1):
        p.d.arc([x + k * (x - 9) - 9, 38, x + k * (x - 9) + 9, 60], 0, 360, fill=BLACK, width=5)
        p.d.arc([x + k * (x - 9) - 8, 39, x + k * (x - 9) + 8, 59], 0, 360, fill=shade(c, 1.2), width=3)
    p.poly([(9, 30), (w - 10, 30), (w - 13, 82), (w - 24, 89), (23, 89), (12, 82)], c)
    p.line([(18, 40), (20, 78)], shade(c, 1.45), 4)
    p.oval(6, 20, w - 7, 42, shade(c, 1.25))
    foam = (252, 238, 206)
    q = Pic(w, 92)
    for u, v, r in ((22, 24, 11), (38, 18, 13), (56, 19, 13), (71, 25, 11), (30, 30, 10), (48, 30, 12), (64, 31, 10)):
        q.d.ellipse([u - r, v - r * 0.8, u + r, v + r * 0.8], fill=foam)
    for u, l in ((19, 52), (31, 66), (60, 74), (72, 48)):
        q.d.rounded_rectangle([u - 5, 26, u + 5, l], 5, fill=foam)
    p.paste(q.outline(), 0, 0)
    for u, v in ((34, 17), (52, 24), (66, 20), (31, 58), (60, 64)):
        p.d.arc([u - 4, v - 4, u + 4, v + 4], 180, 300, fill=(222, 196, 150), width=2)
    return p


def stove(w, h):
    """The king's great range, as big as a guard room: seen from above and from the front."""
    p = Pic(w, h)
    top = 118
    bricked(p, 0, top - 6, w - 1, h - 1, BRICK, 28, 14)
    p.d.rectangle([1, h - 16, w - 2, h - 2], fill=shade(BRICK, 0.72))
    p.box(0, 0, w - 1, top, (112, 118, 136))                              # the hot plate
    p.d.rectangle([4, 4, w - 5, top - 5], outline=(140, 148, 168), width=2)
    p.box(0, top - 4, w - 1, top + 8, (150, 158, 176))
    p.line([(2, top - 2), (w - 3, top - 2)], (196, 204, 218), 2)
    for x, y, r in ((62, 74, 40),):
        p.d.ellipse([x - r, y - r * 0.62, x + r, y + r * 0.62], fill=(240, 120, 60), outline=BLACK)
        p.d.ellipse([x - r + 6, y - r * 0.62 + 4, x + r - 6, y + r * 0.62 - 4], fill=(84, 88, 104), outline=BLACK)
    for x0, x1 in ((26, 126), (210, 310)):                                 # two mouths; the fire is put in by the game
        a = (x0 + x1) / 2
        p.d.pieslice([x0 - 12, top + 18, x1 + 12, top + 174], 180, 360, fill=shade(BRICK, 1.22), outline=BLACK)
        p.d.rectangle([x0 - 12, top + 96, x1 + 12, h - 20], fill=shade(BRICK, 1.22))
        p.line([(x0 - 12, top + 96), (x0 - 12, h - 20)], BLACK).line([(x1 + 12, top + 96), (x1 + 12, h - 20)], BLACK)
        for k in range(9):                                                 # the arch's stones
            t = math.pi * k / 8
            p.line([(a - 50 * math.cos(t), top + 96 - 66 * math.sin(t)), (a - 61 * math.cos(t), top + 96 - 77 * math.sin(t))], shade(BRICK, 0.7))
        p.d.pieslice([x0, top + 30, x1, top + 162], 180, 360, fill=(58, 30, 40), outline=BLACK)
        p.d.rectangle([x0 + 1, top + 94, x1 - 1, h - 21], fill=(58, 30, 40))
        p.line([(x0, top + 94), (x0, h - 20)], BLACK).line([(x1, top + 94), (x1, h - 20)], BLACK)
        p.box(x0 - 14, h - 24, x1 + 14, h - 12, (170, 174, 184))
    p.box(148, top + 30, 188, top + 72, (150, 158, 176)).box(153, top + 35, 183, top + 67, (112, 118, 136)).disc(178, top + 51, 3, BRASS)
    put(p, boiling_pot(), 62, 98)
    return p


def cook_asleep(i=0):
    """The chef, on the warm plate behind his soup; he has not let go of the ladle."""
    p = Pic(176, 92)
    b = (0, 1, 2, 1)[i % 4]
    p.d.ellipse([10, 72, 170, 90], fill=(0, 0, 0, 60))
    w = (246, 246, 240)
    for y in (58, 76):                      # legs, shoes
        p.oval(120, y - 9, 150, y + 5, (96, 112, 150)).poly([(144, y - 12), (160, y - 15), (166, y + 4), (148, y + 6)], (90, 62, 48))
    p.oval(44, 30 - b, 134, 82, (96, 112, 150)).oval(42, 30 - b, 124, 82, w)
    p.d.arc([54, 34 - b, 104, 80], 285, 80, fill=(206, 204, 198), width=2)
    for u, v in ((90, 46), (92, 58), (90, 70)):
        p.disc(u, v - b, 2, (120, 120, 126))
    # an arm hangs down, the other holds the ladle up
    rope(p, [(62, 66), (78, 76), (96, 74)], (232, 232, 226), 8)
    p.disc(98, 74, 5, TAN)
    p.line([(70, 44), (92, 6 + b)], BLACK, 6).line([(70, 44), (92, 6 + b)], STEEL, 4)
    p.d.chord([80, -4 + b, 104, 16 + b], 20, 200, fill=STEEL, outline=BLACK)
    rope(p, [(58, 44), (64, 34), (76, 30 + b)], (232, 232, 226), 8)
    p.disc(78, 29 + b, 5, TAN)
    head(p, 34, 56, 15, TAN, "shut", 0, "o" if b else "flat", beard=((60, 44, 40), "tash"), blush=True)
    for u, v, r in ((10, 46, 10), (8, 62, 9), (15, 34, 9)):                # his hat has slipped back
        p.disc(u, v, r, WHITE)
    p.d.ellipse([6, 38, 24, 66], fill=WHITE)
    p.poly([(16, 36), (26, 40), (24, 70), (14, 68)], WHITE)
    return p


def cheese_tower(w=96, h=144):
    """Nobody has got to the lowest one for years. But for one."""
    p = Pic(w, h)
    p.box(0, 0, w - 1, h - 1, (166, 112, 68))                              # a pallet to keep the damp off
    for x in range(12, w - 6, 24):
        p.d.line([(x, 1), (x, h - 2)], fill=(132, 86, 52), width=2)
    p.d.ellipse([4, h - 20, w - 5, h - 3], fill=(120, 78, 48))
    c, r = (246, 206, 90), (214, 92, 74)
    y = h - 44
    for k, (d, a) in enumerate(((0, c), (5, r), (1, c), (7, c))):
        x0, x1 = 3 + d, w - 4 - d + (3 if k == 1 else 0)
        p.d.rounded_rectangle([x0, y, x1, y + 36], 8, fill=shade(a, 0.86), outline=BLACK)
        p.d.ellipse([x0, y - 9, x1, y + 13], fill=a, outline=BLACK)
        for u, v, q in ((0.24, 24, 4), (0.62, 20, 5), (0.82, 27, 3), (0.42, 29, 3)):
            if a == c:
                p.disc(x0 + (x1 - x0) * u, y + v, q, shade(c, 0.76))
        y -= 27
    # a door in the lowest wheel, and somebody at home
    p.d.pieslice([34, h - 42, 62, h], 180, 360, fill=(80, 56, 40), outline=BLACK)
    p.d.rectangle([35, h - 22, 61, h - 9], fill=(80, 56, 40))
    p.disc(43, h - 27, 4, (170, 168, 180)).disc(54, h - 27, 4, (170, 168, 180)).disc(48, h - 19, 6, (170, 168, 180))
    p.dot(46, h - 21, BLACK).dot(51, h - 21, BLACK).disc(48, h - 17, 1, (230, 110, 130))
    # a wedge is out of the uppermost
    p.poly([(50, 24), (w - 10, 14), (w - 12, 30)], (252, 226, 140)).poly([(50, 24), (w - 12, 30), (w - 12, 46), (50, 40)], (240, 190, 70))
    return p


def honey_pot(k=1.0):
    """Somebody has had a finger in it (1 Samuel 14:27)."""
    p = Pic(78, 84)
    c, g = (222, 140, 72), (250, 186, 40)
    p.d.ellipse([6, 70, 72, 83], fill=(0, 0, 0, 60))
    p.poly([(12, 22), (66, 22), (72, 48), (62, 78), (16, 78), (6, 48)], c)
    p.oval(9, 10, 69, 32, shade(c, 1.2)).oval(15, 13, 63, 29, g)
    q = Pic(78, 84)
    for u, l in ((18, 40), (29, 52), (52, 36), (61, 62)):
        q.d.rounded_rectangle([u - 5, 22, u + 5, l], 5, fill=g)
    q.d.ellipse([14, 14, 64, 30], fill=g)
    p.paste(q.outline(), 0, 0)
    p.d.ellipse([17, 15, 61, 27], fill=(255, 206, 80))
    p.d.ellipse([33, 15, 45, 27], fill=(206, 130, 20))                    # the finger's mark
    p.line([(45, 20), (58, 14)], (206, 130, 20), 5)
    return p


def rack(w, h, rows):
    """Shelves one above the other, seen from the front: [rows] says what stands on each, and how high it is (in parts)."""
    p = Pic(w, h)
    p.box(0, 0, w - 1, h - 1, (150, 98, 58))
    whole = sum(r[1] for r in rows)
    y = 4
    for things, part in rows:
        y1 = y + (h - 8) * part / whole
        p.box(5, y, w - 6, y1 - 6, (112, 70, 46))
        p.d.rectangle([6, y + 1, w - 7, y + 7], fill=(92, 56, 38))
        n = len(things)
        for i, t in enumerate(things):
            im = t.im if isinstance(t, Pic) else t
            put(p, im, 5 + (w - 11) * (i + 0.5) / n, y1 - 7)
        p.box(1, y1 - 7, w - 2, y1 - 1, (188, 130, 78))
        y = y1
    return p


def jar(c, w=22, h=30):
    p = Pic(w, h)
    p.box(1, 7, w - 2, h - 1, c).box(3, 1, w - 4, 7, CREAM)
    p.d.rectangle([4, 14, w - 5, 21], fill=CREAM)
    p.line([(4, 10), (4, h - 4)], shade(c, 1.4))
    return p


def sack(c=(222, 196, 150), w=46, h=52):
    p = Pic(w, h)
    p.poly([(6, 16), (18, 11), (28, 11), (40, 16), (45, 40), (40, 51), (6, 51), (1, 40)], c)
    p.poly([(16, 12), (12, 2), (22, 6), (34, 1), (30, 12)], c).line([(15, 12), (31, 12)], (150, 60, 50), 3)
    p.line([(10, 24), (13, 40)], shade(c, 0.8), 2).line([(32, 22), (34, 44)], shade(c, 0.8), 2)
    return p


def dishes(n=9, w=96):
    """Washing up, since the new moon."""
    p = Pic(w, 24 + n * 13)
    rng = np.random.default_rng(7)
    y = p.h - 12
    cols = (WHITE, (190, 216, 236), (250, 224, 170), WHITE, (236, 190, 190))
    x = w / 2
    for k in range(n):
        r = 38 - k * 1.2 + int(rng.integers(-3, 4))
        x = w / 2 + (k % 3 - 1) * 3 + (k * 0.9)
        c = cols[k % 5]
        if k % 4 == 3:                      # a cup in between
            p.poly([(x - 13, y - 12), (x + 13, y - 12), (x + 9, y + 6), (x - 9, y + 6)], c)
            p.d.arc([x + 8, y - 10, x + 22, y + 4], 270, 90, fill=BLACK, width=3)
            y -= 14
        else:
            p.oval(x - r, y - 8, x + r, y + 8, shade(c, 0.86)).oval(x - r, y - 11, x + r, y + 4, c)
            y -= 9
    p.poly([(x - 10, y - 2), (x + 10, y - 2), (x + 6, y + 8), (x - 6, y + 8)], (120, 160, 210))
    return p


def kitchen_boy(i=0, holds=True):
    """He keeps the back door open with one foot, for as long as he can stand on the other."""
    p = Pic(112, 118)
    b = i % 2
    x = 66
    ground(p, x, 111, 20, 4)
    c, h = (236, 236, 228), (206, 112, 50)
    if holds:
        d = (0, 3)[b]
        rope(p, [(x + 4, 80), (x + 7, 94), (x + 5, 107)], (110, 130, 170), 8)                   # the leg he stands on
        p.oval(x - 4, 102, x + 14, 112, (90, 62, 48))
        rope(p, [(x - 6, 80), (x - 26, 70), (x - 44, 48 + d)], (110, 130, 170), 8)              # and the other
        p.d.polygon([(x - 54, 42 + d), (x - 40, 38 + d), (x - 36, 52 + d), (x - 46, 58 + d)], fill=(90, 62, 48), outline=BLACK)
        body(p, x + b, 46, 84, 11, 13, c, belt=(90, 150, 90), feet=None)
        head(p, x + 2 * b, 32, 12, SKIN, "wide" if b else "cross", -2, "grin" if b else "flat", hair=(h, "mop"))
        for s in (-1, 1):                   # his arms go round like a windmill's
            rope(p, [(x + s * 11, 52), (x + s * 24, 50 - s * (10 if b else -8)), (x + s * 32, 40 + s * (14 if b else -14))], shade(c, 0.9), 6)
            p.disc(x + s * 32, 40 + s * (14 if b else -14), 4, SKIN)
        for u, v in ((-20, 14), (22, 10), (0, 6)):
            if (u + b) % 2 == 0:
                p.d.polygon([(x + u, v - 5), (x + u + 3, v + 2), (x + u - 3, v + 2)], fill=(150, 210, 250), outline=BLACK)
    else:                                   # washes up; it does not get less
        for k in (-1, 1):
            p.box(x + k * 6 - 4, 84, x + k * 6 + 4, 106, (110, 130, 170)).oval(x + k * 7 - 7, 102, x + k * 7 + 6, 112, (90, 62, 48))
        body(p, x, 46, 88, 11, 14, c, belt=(90, 150, 90), feet=None)
        head(p, x, 32, 12, SKIN, "shut" if b else "dots", 1, "sad", hair=(h, "mop"))
        rope(p, [(x - 11, 52), (x - 16, 64), (x - 6, 70)], shade(c, 0.9), 6)
        rope(p, [(x + 11, 52), (x + 18, 62), (x + 10, 66 + 3 * b)], shade(c, 0.9), 6)
        p.oval(x - 10, 58, x + 12, 78, WHITE).oval(x - 5, 62, x + 7, 74, (214, 226, 236), None)
        p.disc(x + 9, 67 + 3 * b, 4, SKIN)
    return p


def honey(points, w, h, seed=3):
    """Honey dripped on the floor along these points: blots of all sizes, with a thread between some of them. (Round drops of one size
    were taken for coins.)"""
    big = Image.new("RGBA", (w * 3, h * 3))
    d = ImageDraw.Draw(big)
    rng = np.random.default_rng(seed)
    dark, c, light = (176, 104, 10), (238, 158, 24), (255, 226, 130)
    blots = []
    for k, (x, y) in enumerate(points):
        r = (6.5, 3.4, 4.6, 2.6)[k % 4]
        blots.append((x, y, r * 1.25, r * 0.8))
        a = rng.uniform(0, 2 * math.pi)
        blots.append((x + r * 1.2 * math.cos(a), y + r * 0.8 * math.sin(a), r * 0.75, r * 0.5))          # (no blot is an ellipse)
        if k % 3 == 1:
            blots.append((x + rng.uniform(9, 15) * (1 if k % 2 else -1), y + rng.uniform(-8, 8), 2.0, 1.5))
    threads = [(points[k], points[k + 1], rng.uniform(-9, 9)) for k in range(len(points) - 1) if k % 5 != 3]
    for wide, col in ((1.4, dark), (0, c)):
        for (x0, y0), (x1, y1), b in threads:
            q = []
            for i in range(13):
                t = i / 12
                q.append(((x0 + (x1 - x0) * t - (y1 - y0) / 60 * b * math.sin(t * math.pi)) * 3, (y0 + (y1 - y0) * t + (x1 - x0) / 60 * b * math.sin(t * math.pi)) * 3))
            for i in range(12):
                v = 2.6 - 1.5 * math.sin((i + 0.5) / 12 * math.pi)                                        # thinner in the middle
                d.line([q[i], q[i + 1]], fill=col, width=int((v + 2 * wide) * 3 * 0.62) + 1)
        for x, y, a, b in blots:
            d.ellipse([(x - a - wide) * 3, (y - b - wide) * 3, (x + a + wide) * 3, (y + b + wide) * 3], fill=col)
    for x, y, a, b in blots:
        if a > 4:
            d.ellipse([(x - a * 0.55) * 3, (y - b * 0.6) * 3, (x - a * 0.02) * 3, (y - b * 0.05) * 3], fill=light)
    p = Pic(w, h)
    p.im.alpha_composite(big.resize((w, h), Image.LANCZOS))
    return p


def cake_in_tin():
    """A honey cake: what is in the oven."""
    p = Pic(78, 46)
    p.d.line([(0, 43), (77, 43)], fill=(120, 124, 136), width=3)
    p.poly([(12, 24), (66, 24), (61, 42), (17, 42)], (150, 154, 166))
    p.d.pieslice([10, 6, 68, 44], 180, 360, fill=(196, 122, 54), outline=BLACK)
    p.d.pieslice([13, 8, 65, 36], 180, 360, fill=(250, 186, 40))
    for x, n in ((17, 6), (27, 11), (38, 5), (48, 10), (58, 6)):
        p.d.rounded_rectangle([x, 20, x + 6, 24 + n], 3, fill=(250, 186, 40))
    for x, y in ((28, 14), (39, 11), (50, 15)):
        p.disc(x, y, 3, (255, 240, 206), (176, 118, 68))
    p.d = ImageDraw.Draw(p.im)
    return p


# ------------------------------------ Jonathan's chamber: "Spot the difference"

def bed(w=192, h=96, c=(70, 110, 200)):
    """Seen from above, the pillow at the left."""
    p = Pic(w, h)
    p.d.rounded_rectangle([0, 0, w - 1, h - 1], 7, fill=(150, 98, 58), outline=BLACK)
    p.box(0, 3, 15, h - 4, (176, 118, 68)).box(w - 11, 3, w - 1, h - 4, (176, 118, 68))
    p.box(15, 8, w - 11, h - 9, WHITE)
    p.d.rounded_rectangle([20, 14, 58, h - 15], 9, fill=(250, 244, 232), outline=BLACK)
    p.d.arc([26, 22, 50, h - 24], 100, 260, fill=(214, 206, 192), width=2)
    p.box(66, 6, w - 9, h - 7, c)
    p.box(66, 6, 80, h - 7, (238, 242, 250))
    for x in range(96, w - 30, 26):
        for k, y in enumerate((22, h // 2, h - 23)):
            p.poly(star_points(x + (0 if k % 2 else 13), y, 7, 3, 6), GOLD, None)
    p.line([(92, h - 16), (w - 16, h - 16)], shade(c, 0.8), 2).line([(110, 13), (w - 30, 13)], shade(c, 0.8), 2)
    return p


def saul_portrait(tongue=False, w=84, h=84):
    """He looks to the right. In a mirror he should look to the left."""
    p = frame(w, h, (240, 210, 170), (222, 168, 62))
    q = Pic(w, h)
    x, y = w / 2, h / 2 + 8
    q.poly([(x - 30, h), (x - 24, y + 14), (x, y + 8), (x + 24, y + 14), (x + 30, h)], (176, 44, 74))
    head(q, x, y, 17, (222, 184, 135), "wide" if tongue else "angry", 3, "flat", hair=(GREY, "sides"), beard=(GREY, "full"))
    if tongue:
        q.d.rounded_rectangle([x - 4, y + 8, x + 6, y + 22], 4, fill=(236, 90, 110), outline=BLACK)
        q.line([(x + 1, y + 10), (x + 1, y + 18)], (180, 50, 70))
    hat(q, x, y, 17, "crown")
    spear(q, x + 27, 8, h)
    im = q.im.crop((5, 5, w - 5, h - 5))
    p.im.alpha_composite(im, (5, 5))
    p.d = ImageDraw.Draw(p.im)
    p.d.rectangle([4, 4, w - 5, h - 5], outline=BLACK)
    return p


def wall_clock(hour, minute, r=28):
    p = Pic(2 * r + 4, 2 * r + 14)
    m = r + 1
    p.poly([(m - 7, m + r - 6), (m + 7, m + r - 6), (m + 4, m + r + 11), (m - 4, m + r + 11)], (222, 168, 62))
    p.disc(m, m, r, (222, 168, 62)).disc(m, m, r - 5, WHITE)
    for k in range(12):
        t = k * math.pi / 6
        l = 5 if k % 3 == 0 else 2
        p.line([(m + (r - 7) * math.sin(t), m - (r - 7) * math.cos(t)), (m + (r - 7 - l) * math.sin(t), m - (r - 7 - l) * math.cos(t))], BLACK, 2)
    for a, l, w in ((2 * math.pi * (hour + minute / 60) / 12, r - 17, 4), (2 * math.pi * minute / 60, r - 10, 3)):
        p.line([(m, m), (m + l * math.sin(a), m - l * math.cos(a))], BLACK, w)
    p.disc(m, m, 3, RED)
    return p


def vase(whole=True):
    """Blue and white, with flowers. In the mirror it has already happened."""
    p = Pic(74, 92)
    c = (236, 242, 250)
    if whole:
        for a, col in ((-34, (236, 90, 104)), (-12, GOLD), (14, (240, 130, 160)), (36, (236, 90, 104)), (0, (170, 110, 210))):
            t = math.radians(a)
            x, y = 37 + 42 * math.sin(t), 48 - 38 * math.cos(t)
            p.line([(37, 50), (x, y)], (70, 130, 62), 3)
            for k in range(5):
                u = k * 2 * math.pi / 5
                p.disc(x + 5 * math.cos(u), y + 5 * math.sin(u), 4, col)
            p.disc(x, y, 3, GOLD if col != GOLD else (200, 110, 40))
        ground(p, 37, 87, 22, 4)
        p.poly([(29, 44), (45, 44), (43, 52), (56, 66), (50, 86), (24, 86), (18, 66), (31, 52)], c).box(27, 41, 47, 46, c)
        for x in (26, 37, 48):
            p.d.arc([x - 5, 62, x + 5, 74], 0, 360, fill=(70, 110, 200), width=2)
        p.line([(22, 79), (52, 79)], (70, 110, 200), 2)
    else:
        ground(p, 37, 87, 34, 4)
        p.d.ellipse([6, 76, 62, 91], fill=(150, 200, 236), outline=(90, 150, 200))
        p.poly([(18, 70), (30, 62), (38, 72), (48, 66), (54, 86), (22, 86)], c)
        p.poly([(58, 74), (70, 80), (60, 88)], c).poly([(4, 80), (14, 74), (16, 86)], c).poly([(40, 56), (50, 52), (48, 62)], c)
        p.d.arc([30, 70, 42, 82], 0, 360, fill=(70, 110, 200), width=2)
        for x, y, x1, y1, col in ((30, 84, 8, 64, (236, 90, 104)), (44, 84, 66, 60, GOLD), (36, 88, 60, 90, (240, 130, 160))):
            p.line([(x, y), (x1, y1)], (70, 130, 62), 3)
            for k in range(5):
                u = k * 2 * math.pi / 5
                p.disc(x1 + 5 * math.cos(u), y1 + 5 * math.sin(u), 4, col)
            p.disc(x1, y1, 3, WHITE)
    return p


def gift_chest():
    """1 Samuel 18:4: his robe, his armour, even his sword, his bow and his belt."""
    p = Pic(134, 98)
    c = (150, 86, 50)
    ground(p, 67, 91, 60, 6)
    p.poly([(14, 40), (8, 6), (126, 6), (120, 40)], shade(c, 0.66)).box(8, 2, 126, 9, (222, 168, 62))
    p.poly([(20, 42), (30, 22), (52, 16), (74, 24), (80, 42)], (70, 110, 200))             # the robe
    for x, y in ((34, 32), (48, 26), (62, 32)):
        p.poly(star_points(x, y, 5, 2, 6), GOLD, None)
    p.poly([(86, 42), (92, 20), (112, 20), (116, 42)], STEEL).line([(102, 22), (102, 40)], shade(STEEL, 0.7), 2)      # the armour
    p.line([(76, 42), (88, 2)], BLACK, 7).line([(76, 42), (88, 2)], (222, 226, 236), 5).line([(78, 26), (92, 30)], BLACK, 6).line([(78, 26), (92, 30)], GOLD, 4)
    p.box(8, 40, 126, 90, c)
    for x in (16, 118):
        p.box(x - 5, 40, x + 5, 90, (222, 168, 62))
    q = board(["FOR D.", "YOURS J."], (120, 40, 50), CREAM, (206, 158, 66), 2, 3, 4, 0, 2)
    p.im.alpha_composite(q.im, (int(67 - q.w / 2), 45))
    return p


def armour_tree():
    """What a king's son has hung up when he comes home: a helmet, a bow and arrows, a belt."""
    p = Pic(86, 176)
    p.d.ellipse([8, 162, 78, 175], fill=(0, 0, 0, 60))
    p.box(39, 26, 46, 160, DARKWOOD).poly([(18, 170), (68, 170), (52, 156), (34, 156)], DARKWOOD)
    p.line([(20, 52), (66, 52)], BLACK, 7).line([(20, 52), (66, 52)], DARKWOOD, 5)
    p.d.chord([26, 4, 60, 44], 180, 360, fill=STEEL, outline=BLACK)
    p.box(24, 22, 62, 28, shade(STEEL, 0.8))
    rope(p, curve((43, 4), (46, -4), (62, 10), 6), (70, 110, 200), 5)
    p.poly([(27, 56), (59, 56), (66, 104), (60, 128), (26, 128), (20, 104)], (70, 110, 200))
    p.poly([(38, 56), (48, 56), (50, 128), (36, 128)], (238, 242, 250))
    p.box(21, 98, 65, 105, (206, 158, 66)).box(37, 95, 49, 108, GOLD)
    p.d.arc([50, 46, 96, 152], 110, 250, fill=BLACK, width=6)
    p.d.arc([51, 47, 95, 151], 111, 249, fill=(150, 92, 44), width=4)
    p.line([(64, 52), (64, 146)], WHITE)
    p.poly([(4, 60), (20, 56), (24, 112), (8, 116)], (170, 108, 62))
    for x in (6, 12, 18):
        p.line([(x, 62), (x - 2, 42)], (192, 128, 64), 2).poly([(x - 5, 46), (x - 2, 38), (x + 1, 46)], WHITE)
    return p


def small_target():
    """Jonathan never misses (1 Samuel 20:20)."""
    p = Pic(92, 132)
    p.d.ellipse([10, 120, 82, 131], fill=(0, 0, 0, 60))
    p.line([(28, 78), (18, 124)], BLACK, 7).line([(28, 78), (18, 124)], WOOD, 5).line([(62, 78), (72, 124)], BLACK, 7).line([(62, 78), (72, 124)], WOOD, 5)
    for r, c in ((43, STRAW), (39, WHITE), (30, (70, 110, 200)), (21, WHITE), (12, (70, 110, 200)), (5, GOLD)):
        p.disc(45, 45, r, c)
    for x, y, a in ((45, 44, (30, -18)), (42, 48, (26, 10)), (49, 48, (36, -2))):
        p.line([(x, y), (x + a[0], y + a[1])], BLACK, 5).line([(x, y), (x + a[0], y + a[1])], (192, 128, 64), 3)
        u, v = x + a[0], y + a[1]
        p.poly([(u - 4, v - 5), (u + 8, v - 5 + a[1] * 0.2), (u + 8, v + 5 + a[1] * 0.2), (u - 4, v + 5)], WHITE)
    return p


def ledge(w, h, c=(150, 100, 66), seed=3):
    """A step of dark boards beside a floor: things stand on it, David can't."""
    p = planks((w, h), c, 24, 0.05, seed)
    p.d.rectangle([0, 0, w, 7], fill=shade(c, 0.78))
    p.d.line([(0, 8), (w, 8)], fill=shade(c, 0.5))
    return p


def carpet(w, h, c=(206, 222, 244), line=(168, 192, 228)):
    """Woven in pale colours: what lies on it must be seen."""
    p = Pic(w, h)
    for y in range(4, h - 3, 7):
        p.d.line([(0, y), (w, y)], fill=line, width=2)
    p.d.rectangle([9, 0, w - 10, h - 1], fill=c, outline=shade(line, 0.8))
    p.d.rectangle([17, 8, w - 18, h - 9], outline=line, width=3)
    for x in range(34, w - 30, 28):
        for y in (22, h - 23):
            p.d.polygon([(x - 5, y), (x, y - 5), (x + 5, y), (x, y + 5)], fill=line)
    m, n = w / 2, h / 2
    for k in (0, 1):
        q = [(m + 52 * math.sin(math.radians(120 * i + 60 * k)), n - 52 * math.cos(math.radians(120 * i + 60 * k))) for i in range(3)]
        p.d.line(q + [q[0], q[1]], fill=line, width=5, joint="curve")
    return p


def shut_gate(n, c=None):
    """A gate as the game draws them, shut for good: [n] cells of it across a way that goes up and down, with its posts."""
    import sprites as shared
    c = c or COLORS["red"]
    p = Pic((n + 2) * 48, 48)
    g = shared.gate(c).rotate(90, expand=True)
    for k in range(n):
        p.im.alpha_composite(g, (48 * (k + 1), 0))
    q = shared.post(c, 0)
    for x in (24, (n + 2) * 48 - 24):
        p.im.alpha_composite(q, (int(x - q.width / 2), int(24 - q.height / 2)))
    for u in (-0.4, 0.4):
        im = shared.gem(c, 0)
        p.im.alpha_composite(im, (int((n + 2) * 24 + 48 * u - im.width / 2), int(24 - im.height / 2)))
    p.d = ImageDraw.Draw(p.im)
    return p


def great_mirror(w, h):
    """The mirror between the rooms, both sides of it at once: a golden frame, and its glass. (Of the right half only the left one's
    reflection is seen.)"""
    p = Pic(w, h)
    g, d, l = (232, 184, 66), (190, 138, 48), (252, 222, 120)
    p.box(0, 0, w - 1, h - 1, g)
    p.d.rectangle([5, 5, w - 6, h - 6], outline=l, width=2)
    m = w // 2
    for x0, x1 in ((15, m - 17), (m + 16, w - 16)):
        n, k = x1 - x0, h - 30
        a = np.linspace(0, 1, k)[:, None, None]
        glass = np.broadcast_to((1 - a) * np.array((214, 240, 252)) + a * np.array((150, 200, 232)), (k, n, 3)).astype(np.uint8)
        q = Pic(n, k)
        q.im.paste(Image.fromarray(glass.copy()), (0, 0))
        for y, t, c in ((44, 46, 150), (104, 12, 190), (214, 70, 130), (300, 16, 180), (404, 34, 140), (452, 9, 190)):      # light on it, slanting
            e = Pic(n, k)
            e.d.polygon([(0, y + 58), (n, y - 30), (n, y - 30 + t), (0, y + 58 + t)], fill=(255, 255, 255, c))
            q.im.alpha_composite(e.im)
        p.im.paste(q.im.convert("RGB"), (x0, 15))
        p.d = ImageDraw.Draw(p.im)
        p.d.rectangle([x0 - 1, 14, x1, 15 + k], outline=BLACK)
        p.d.rectangle([x0 - 3, 12, x1 + 2, 17 + k], outline=d, width=2)
    p.box(m - 15, 12, m + 14, h - 13, g, None)
    p.d.line([(m - 13, 12), (m - 13, h - 13)], fill=l, width=2)
    p.d.line([(m + 12, 12), (m + 12, h - 13)], fill=l, width=2)
    for y in range(34, h - 20, 34):                                       # beads along the middle
        p.disc(m - 0.5, y, 4, l, d)
    return p


def mirror_crest(w=262, h=62):
    """What stands on top of it: a crown between two scrolls."""
    p = Pic(w, h)
    g, d, l = (232, 184, 66), (190, 138, 48), (252, 222, 120)
    m = w / 2
    p.box(2, h - 15, w - 3, h - 1, g)
    p.d.line([(5, h - 12), (w - 6, h - 12)], fill=l, width=2)
    for s in (-1, 1):
        p.d.arc([m + s * 78 - 26, h - 48, m + s * 78 + 26, h + 6], 180, 360, fill=BLACK, width=13)
        p.d.arc([m + s * 78 - 24, h - 46, m + s * 78 + 24, h + 4], 180, 360, fill=g, width=9)
        p.disc(m + s * 78, h - 21, 8, g).disc(m + s * 78, h - 21, 3, d, None)
        p.disc(m + s * 118, h - 19, 6, l)
    p.poly([(m - 30, h - 12), (m - 37, h - 48), (m - 15, h - 31), (m, h - 58), (m + 15, h - 31), (m + 37, h - 48), (m + 30, h - 12)], l)
    for u, v in ((-37, 48), (0, 58), (37, 48)):
        p.disc(m + u, h - v + (3 if u == 0 else 0), 4, RED)
    p.disc(m, h - 22, 5, RED)
    p.d = ImageDraw.Draw(p.im)
    return p


def glints(p, x0, y0, x1, y1, s=1):
    """Light on glass: slanting streaks inside a rectangle."""
    q = Pic(p.w, p.h)
    for k, (y, h) in enumerate(((y0 + 40, 46), (y0 + 96, 16), (y0 + 270, 60), (y0 + 340, 18), (y1 - 60, 26))):
        a, b = (x0, x1) if s > 0 else (x1, x0)
        q.d.polygon([(a, y + 12), (b, y), (b, y + h), (a, y + h + 12)], fill=WHITE)
    m = Image.new("L", q.im.size, 0)
    ImageDraw.Draw(m).rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=255)
    p.im.paste(q.im, (0, 0), Image.composite(q.im.getchannel("A"), Image.new("L", q.im.size, 0), m))
    p.d = ImageDraw.Draw(p.im)
    return p


def bed_cat(i=0, awake=False):
    """Asleep on the blanket. In the mirror it sits up and looks at you."""
    c = (126, 126, 142)
    if not awake:
        return napping_cat(i, c)
    p = Pic(62, 58)
    b = i % 4
    p.d.ellipse([4, 36, 57, 56], fill=(92, 120, 200), outline=BLACK)
    rope(p, curve((44, 44), (60, 42), (56, 24 - 4 * (b % 2)), 6), c, 5)
    p.oval(18, 24, 44, 50, c).oval(24, 32, 38, 49, (224, 226, 234), None)
    p.oval(13, 5, 49, 33, c)
    for k in (-1, 1):
        p.poly([(31 + k * 17, 14), (31 + k * 15, 0), (31 + k * 5, 7)], c)
        if b == 3:
            p.line([(31 + k * 8 - 4, 18), (31 + k * 8 + 4, 18)], BLACK, 2)
        else:
            p.oval(31 + k * 8 - 6, 12, 31 + k * 8 + 6, 24, (236, 226, 100)).box(31 + k * 8 - 1, 13, 31 + k * 8 + 1, 23, BLACK)
        p.line([(31 + k * 6, 27), (31 + k * 20, 25)], (230, 230, 236))
    p.poly([(28, 24), (34, 24), (31, 27)], PINK)
    return p


# ------------------------------------------- the feast: "Ice cream last"

def jonathan_front(p, x, y, r=12, eye="dots", lips="flat", look=0):
    """The king's son: brown hair, a circlet, blue."""
    head(p, x, y, r, (222, 184, 135), eye, look, lips, hair=((92, 56, 32), "mop"))
    p.d.arc([x - r - 1, y - r + 1, x + r + 1, y + r - 2], 200, 340, fill=GOLD, width=3)
    p.disc(x, y - r + 1, 3, (80, 170, 240))
    return p


def king_at_table(i=0):
    """On his seat by the wall, his spear at hand; he keeps looking at an empty chair (1 Samuel 20:25)."""
    p = Pic(120, 96)
    x = 60
    b = i % 4
    g = (222, 168, 62)
    p.poly([(16, 95), (16, 26), (28, 8), (60, 1), (92, 8), (104, 26), (104, 95)], g)
    p.poly([(24, 95), (24, 30), (34, 14), (60, 8), (86, 14), (96, 30), (96, 95)], (176, 44, 74))
    for u in range(34, 92, 13):
        p.disc(u, 24, 2, GOLD, None)
    body(p, x, 60, 96, 18, 24, (120, 60, 130), feet=None, trim=None)
    p.poly([(x - 16, 60), (x + 16, 60), (x + 10, 70), (x - 10, 70)], WHITE)
    for u in (-8, 0, 8):
        p.line([(x + u, 62), (x + u - 1, 67)], BLACK, 2)
    saul(p, x, 44, 15, "angry", "flat", (3, 3, 0, 3)[b])
    spear(p, x - 38, 6, 96)
    rope(p, [(x - 16, 68), (x - 30, 72), (x - 37, 62)], (100, 48, 110), 7)
    p.disc(x - 37, 60, 5, (222, 184, 135))
    rope(p, [(x + 16, 68), (x + 28, 78), (x + 20, 88 - 3 * (b % 2))], (100, 48, 110), 7)
    p.disc(x + 18, 89 - 3 * (b % 2), 5, (222, 184, 135))
    return p


def empty_chair():
    """David's place was empty."""
    p = Pic(84, 74)
    p.box(10, 4, 73, 73, (176, 118, 68)).box(16, 10, 67, 73, (142, 92, 58))
    for x in (28, 41, 54):
        p.box(x - 3, 32, x + 3, 73, (176, 118, 68))
    p.d.ellipse([5, -4, 17, 9], fill=GOLD, outline=BLACK)
    p.d.ellipse([66, -4, 78, 9], fill=GOLD, outline=BLACK)
    q = board(["DAVID"], (150, 40, 40), CREAM, (222, 168, 62), 2, 4, 5, 0, 3)
    p.im.alpha_composite(q.im, (int(42 - q.w / 2), 9))
    return p


def king_cake():
    p = Pic(88, 60)
    p.oval(4, 44, 84, 59, (210, 214, 224))
    for x0, x1, y0, y1, c in ((12, 76, 34, 52, (250, 200, 210)), (22, 66, 18, 35, WHITE), (32, 56, 6, 19, (250, 200, 210))):
        p.box(x0, y0, x1, y1, c)
        for x in range(x0 + 4, x1 - 2, 9):
            p.d.chord([x - 4, y0 - 5, x + 6, y0 + 8], 0, 180, fill=(240, 110, 130) if c == WHITE else WHITE)
        p.d.line([(x0, y0), (x1, y0)], fill=BLACK)
    p.poly([(36, 6), (34, -1), (40, 3), (44, -2), (48, 3), (54, -1), (52, 6)], GOLD)
    return p


def feast(w, h, bay):
    """The long table: guests along the far side, a bay cut out of the near one ([bay]: from, to, and its upper edge)."""
    p = Pic(w, h)
    x0, x1, yb = bay
    edge, front = 58, 120
    wood = (120, 74, 48)
    p.box(0, 0, w - 1, edge + 8, wood)                                     # the bench's back
    for x in range(8, w - 20, 44):
        p.box(x, 7, x + 34, edge + 4, (146, 92, 58))
    p.d.line([(1, 3), (w - 2, 3)], fill=(176, 118, 68), width=3)
    seats = {48: None, 136: None, 224: "queen", 312: None, 580: "general", 756: "jonathan", 844: None}
    for x, who in seats.items():
        if who == "jonathan":
            q = Pic(70, 74)
            body(q, 35, 46, 78, 14, 20, (70, 110, 200), feet=None)
            jonathan_front(q, 35, 32, 12, "dots", "sad", -3)
            rope(q, [(22, 54), (14, 66), (24, 72)], (56, 92, 176), 6)
            put(p, q, x, edge + 10)
        elif who:
            put(p, guest(who), x, edge + 10)
    put(p, empty_chair(), 668, edge + 12)
    cloth, fold = (252, 248, 240), (232, 226, 214)
    for a, b in ((0, x0), (x1, w)):                                        # the two wings, with the cloth down to the floor
        p.box(a, edge, b - 1, front, cloth)
        p.box(a, front, b - 1, h - 6, fold)
        for x in range(int(a) - 2, int(b), 28):
            p.d.chord([x, h - 20, x + 28, h - 2], 0, 180, fill=fold, outline=BLACK)
            p.d.line([(x + 14, front + 8), (x + 14, h - 16)], fill=(206, 198, 184))
        p.d.rectangle([a + 1, h - 24, b - 2, h - 12], fill=fold)
        p.d.rectangle([a + 1, front + 5, b - 2, front + 10], fill=(206, 70, 80))
        p.d.line([(a, front), (b - 1, front)], fill=BLACK)
        p.im.paste((0, 0, 0, 0), (int(b), h - 24, int(b) + 30, h)) if b < w else None
        p.d.line([(b - 1, edge), (b - 1, h - 10)], fill=BLACK)
        p.d.line([(a, edge), (a, h - 10)], fill=BLACK)
    p.im.paste((0, 0, 0, 0), (int(x0), yb, int(x1), h))
    p.d.rectangle([x0, edge, x1, yb - 12], fill=cloth)
    p.d.line([(0, edge), (w - 1, edge)], fill=BLACK)
    p.box(x0, yb - 13, x1 - 1, yb - 1, fold)
    p.d.rectangle([x0, yb - 10, x1 - 1, yb - 7], fill=(206, 70, 80))
    p.line([(x0 - 1, yb - 12), (x0 - 1, h - 12)], BLACK, 2).line([(x1, yb - 12), (x1, h - 12)], BLACK, 2)
    dishes = ((40, "pie"), (100, "veg"), (166, "fish"), (230, "loaf"), (292, "ham"), (348, "jug"),
              (566, "ham"), (624, "veg"), (748, "loaf"), (806, "cheese"), (866, "pie"))
    for k, (x, d) in enumerate(dishes):
        put(p, food(d), x, front - 6 - (k % 2) * 12)
    p.oval(668 - 24, 84, 668 + 24, 102, (210, 214, 224)).oval(668 - 16, 87, 668 + 16, 98, (236, 238, 244))      # nobody has eaten from this plate
    return p


def dish(kind, serving=False, i=0):
    """What the cook's boys hold out. As long as its clock runs, one sees it: the ice drips, the soup steams, the cover is off."""
    b = i % 2
    p = Pic(84, 66)
    if kind == "ice":                       # snow from the Lebanon (Proverbs 25:13)
        for x, y, c in ((29, 24, (250, 190, 206)), (53, 24, (252, 244, 214)), (41, 12, (190, 226, 246))):
            p.disc(x, y + 3 * serving, 13, c)
            p.d.arc([x - 8, y - 8, x + 4, y + 4], 180, 280, fill=WHITE, width=3)
        q = Pic(84, 66)
        if serving:
            for u, l, c in ((20, 46 + 8 * b, (250, 190, 206)), (62, 54 - 8 * b, (252, 244, 214)), (42, 40 + 5 * b, (190, 226, 246))):
                q.d.rounded_rectangle([u - 4, 24, u + 4, l], 4, fill=c)
                q.d.ellipse([u - 3, l + 4 + 5 * b, u + 3, l + 11 + 5 * b], fill=c)
        p.paste(q.outline(), 0, 0)
        p.poly([(12, 32), (70, 32), (56, 50), (26, 50)], (170, 206, 232)).box(37, 50, 45, 60, (170, 206, 232)).oval(26, 57, 56, 65, (170, 206, 232))
        p.line([(20, 36), (30, 47)], WHITE, 2)
    elif kind == "soup":                    # red lentils (Genesis 25:34)
        p.d.chord([12, 14, 72, 62], 0, 180, fill=(206, 130, 80), outline=BLACK)
        p.oval(12, 30, 72, 46, shade((206, 130, 80), 1.25)).oval(18, 33, 66, 44, (214, 74, 48))
        for x, y in ((28, 38), (40, 41), (52, 37), (46, 36)):
            p.disc(x, y, 2, (246, 160, 90), None)
        if serving:
            for k, x in enumerate((26, 42, 58)):
                s = (1 if (k + b) % 2 else -1) * 5
                l = curve((x, 28), (x + s, 18), (x, 10), 6) + curve((x, 10), (x - s, 4), (x + s * 0.4, 0), 6)
                p.line(l, (150, 130, 150), 5).line(l, WHITE, 3)
    else:                                   # the roast, kept for him under a cover (1 Samuel 9:24)
        p.oval(4, 44, 80, 62, (210, 214, 224))
        if serving:
            p.oval(16, 22, 60, 54, (186, 96, 50)).oval(24, 28, 46, 42, (222, 140, 84), None)
            p.line([(56, 34), (72, 24)], BLACK, 8).line([(56, 34), (72, 24)], WHITE, 6).disc(73, 21, 4, WHITE).disc(76, 26, 4, WHITE)
            for k, x in enumerate((24, 40)):
                s = (1 if (k + b) % 2 else -1) * 4
                l = curve((x, 20), (x + s, 12), (x, 2), 6)
                p.line(l, (150, 130, 150), 5).line(l, WHITE, 3)
        else:
            p.d.chord([10, 14, 74, 90], 180, 360, fill=STEEL, outline=BLACK)
            p.d.arc([18, 21, 50, 70], 190, 250, fill=WHITE, width=3)
            p.disc(42, 11, 5, STEEL)
    return p


def server(kind, serving=False, i=0):
    """A cook's boy who holds it up."""
    p = Pic(96, 142)
    b = i % 2
    x, o = 48, 24
    n = ("ice", "soup", "roast").index(kind)
    c = ((110, 170, 220), (214, 120, 70), (110, 160, 100))[n]
    skin = (SKIN, TAN, BROWN)[n]
    ground(p, x, 112 + o, 24, 4)
    for k in (-1, 1):
        p.box(x + k * 7 - 4, 92 + o, x + k * 7 + 4, 106 + o, (90, 90, 110)).oval(x + k * 8 - 7, 103 + o, x + k * 8 + 6, 113 + o, (60, 50, 50))
    body(p, x, 62 + o, 98 + o, 13, 16, WHITE, belt=c, feet=None)
    p.poly([(x - 7, 62 + o), (x + 7, 62 + o), (x, 72 + o)], c)
    eye = "wide" if serving else "shut" if b else "dots"
    head(p, x, 50 + o, 12, skin, eye, (0, 2)[b] if serving else 0, "grin" if serving else "smile", hair=(((90, 54, 34), (40, 34, 34), (214, 160, 80))[n], "mop"))
    for s in (-1, 1):
        rope(p, [(x + s * 13, 68 + o), (x + s * 26, 60 + o), (x + s * 27, 44 + o)], (232, 230, 222), 7)
        p.disc(x + s * 27, 42 + o, 5, skin)
    put(p, dish(kind, serving, i), x, 44 + o)
    return p


def butler(i=0):
    """Three empty plates on a tray, and an eyebrow."""
    p = Pic(112, 128)
    x = 50
    b = i % 2
    ground(p, x, 122, 22, 4)
    for k in (-1, 1):
        p.box(x + k * 7 - 5, 96, x + k * 7 + 5, 116, (60, 58, 72)).oval(x + k * 8 - 8, 112, x + k * 8 + 7, 122, (40, 36, 40))
    body(p, x, 46, 100, 14, 17, (60, 58, 72), feet=None)
    p.poly([(x - 7, 46), (x + 7, 46), (x + 3, 78), (x - 3, 78)], WHITE).poly([(x, 50), (x - 8, 46), (x - 8, 55)], BLACK).poly([(x, 50), (x + 8, 46), (x + 8, 55)], BLACK)
    head(p, x, 32, 13, SKIN, "shut" if b else "dots", 2, "flat", hair=((150, 150, 152), "sides"), nose=True)
    p.line([(x + 2, 22), (x + 10, 19)], BLACK, 2).line([(x - 10, 25), (x - 3, 26)], BLACK, 2)
    rope(p, [(x - 13, 54), (x - 20, 70), (x - 10, 84)], (74, 72, 88), 7)
    p.disc(x - 9, 85, 4, WHITE)
    rope(p, [(x + 13, 54), (x + 26, 62), (x + 34, 50)], (74, 72, 88), 7)
    p.disc(x + 35, 48, 4, WHITE)
    p.oval(x + 10, 38, x + 60, 50, (190, 198, 212))
    for u in (20, 35, 50):
        p.oval(x + u - 10, 30, x + u + 10, 40, WHITE).oval(x + u - 5, 32, x + u + 5, 37, (222, 226, 234), None)
    return p


def night_window(w=72, h=112):
    """The new moon, thin as a nail."""
    p = window(w, h, (44, 52, 108), False, (226, 208, 186))
    p.d.rectangle([9, 1, w - 2, h - 5], fill=(44, 52, 108))
    for x, y, r in ((20, 20, 2), (52, 46, 2), (30, 70, 2), (58, 84, 1), (18, 92, 1)):
        p.poly(star_points(x, y, r + 3, r, 4), (255, 240, 160), None)
    p.d.ellipse([36, 14, 62, 40], fill=(255, 246, 206))
    p.d.ellipse([31, 11, 58, 38], fill=(44, 52, 108))
    p.d.rectangle([w // 2 + 1, 0, w // 2 + 5, h - 1], fill=(226, 208, 186), outline=BLACK)
    p.d.rectangle([8, h - 40, w - 1, h - 36], fill=(226, 208, 186), outline=BLACK)
    p.d.rectangle([w - 1, 0, w + 4, h - 1], fill=(226, 208, 186), outline=BLACK)
    p.box(0, 0, w + 7, 6, (226, 208, 186))
    return p


# --------------------------------------------- the royal family's rooms: "Doormats"

def family_portrait(w=250, h=80):
    """The king, the queen, Jonathan, Merab, Michal; and somebody has been cut out."""
    p = frame(w, h, (206, 224, 206), (222, 168, 62))
    q = Pic(w, h)
    y = 40
    for k, x in enumerate((38, 80, 122, 196, 226)):
        c = ((120, 60, 130), (80, 150, 130), (70, 110, 200), (240, 170, 190), (170, 140, 220))[k]
        q.poly([(x - 20, h), (x - 14, y + 13), (x + 14, y + 13), (x + 20, h)], c)
        if k == 0:
            saul(q, x, y - 2, 13, "angry", "flat")
        elif k == 1:
            head(q, x, y, 12, SKIN, "shut", 0, "smile", hair=((90, 54, 40), "long"))
            hat(q, x, y, 12, "crown")
        elif k == 2:
            jonathan_front(q, x, y, 12, "dots", "smile", 2)
        else:
            head(q, x, y + 2, 11, SKIN, ("cross", "glad")[k - 3], (0, -3)[k - 3], ("sad", "smile")[k - 3], hair=(((150, 74, 40), (60, 40, 36))[k - 3], "long"), blush=k == 4)
    # there was a sixth
    q.poly([(142, 20), (150, 12), (168, 11), (177, 22), (178, 48), (182, h - 4), (138, h - 4), (142, 50)], (246, 240, 226), (150, 110, 70))
    p.im.alpha_composite(q.im.crop((5, 5, w - 5, h - 5)), (5, 5))
    p.d = ImageDraw.Draw(p.im)
    p.d.rectangle([4, 4, w - 5, h - 5], outline=BLACK)
    return p


def heart(p, x, y, r, c=(236, 90, 120), line=BLACK):
    pts = []
    for k in range(24):
        t = 2 * math.pi * k / 24
        pts.append((x + r * 0.062 * 16 * math.sin(t) ** 3, y - r * 0.062 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
    p.d.polygon(pts, fill=c, outline=line)
    return p


def doormat(left=True):
    """SHALOM. [left]: the plate lies on its left half's right cell, before a door to the right."""
    p = Pic(94, 92)
    c, d = (190, 132, 78), (150, 98, 58)
    for x in range(4, 90, 6):
        p.d.line([(x, 0), (x, 91)], fill=d, width=2)
    p.box(0, 4, 93, 87, c)
    p.d.rectangle([4, 8, 89, 83], outline=(236, 206, 150), width=2)
    for y in range(13, 80, 5):
        for x in range(8 + (y // 5 % 2) * 3, 86, 6):
            p.dot(x, y, d)
    write(p, 47, 61, "SHALOM", (252, 240, 206), 2, True)
    return p


def wedding_dress(k=1.0):
    """Merab's, on its stand (1 Samuel 18:19)."""
    p = Pic(int(104 * k) + 1, int(134 * k) + 1)
    x = 52
    f = lambda *l: [(u * k, v * k) for u, v in l]
    p.d.ellipse(sum(f((14, 118), (90, 133)), ()), fill=(0, 0, 0, 60))
    p.box((x - 3) * k, 10 * k, (x + 3) * k, 34 * k, DARKWOOD).disc(x * k, 9 * k, 6 * k, (226, 196, 150))
    w, s = (255, 253, 250), (222, 226, 238)
    p.poly(f((x - 13, 34), (x + 13, 34), (x + 10, 60), (x + 44, 122), (x - 44, 122), (x - 10, 60)), w)
    for q in (-1, 1):
        p.poly(f((x + q * 12, 34), (x + q * 26, 42), (x + q * 24, 56), (x + q * 11, 50)), w)
        p.line(f((x + q * 5, 62), (x + q * 16, 118)), s, 2).line(f((x + q * 8, 62), (x + q * 29, 118)), s, 2)
    p.box((x - 11) * k, 56 * k, (x + 11) * k, 62 * k, (240, 150, 176))
    for u in range(-44, 45, 11):
        p.d.chord([(x + u - 6) * k, 114 * k, (x + u + 6) * k, 128 * k], 0, 180, fill=w, outline=BLACK)
    p.d.rectangle([(x - 42) * k, 112 * k, (x + 42) * k, 120 * k], fill=w)
    for u, v in ((-5, 41), (0, 44), (5, 41)):
        p.disc((x + u) * k, v * k, 1, (240, 200, 90), None)
    p.poly(f((x - 8, 6), (x + 8, 6), (x + 22, 62), (x + 14, 30), (x - 14, 30), (x - 22, 62)), (240, 244, 252))
    for u in (-7, 0, 7):
        p.disc((x + u) * k, 5 * k, 4 * k, (250, 200, 210))
    return p


def invitation(w=134, h=72):
    """Merab and David; and then the king thought better of it."""
    p = Pic(w, h)
    m = w / 2
    p.box(0, 0, w - 1, h - 1, (222, 168, 62)).box(3, 3, w - 4, h - 4, (255, 250, 238))
    p.d.rectangle([7, 7, w - 8, h - 8], outline=(240, 170, 190), width=2)
    write(p, m, 11, "MERAB &", (150, 60, 90), 2, True)
    write(p, m, 29, "DAVID", (150, 60, 90), 2, True)
    p.line([(m - 38, 39), (m + 38, 33)], RED, 4).line([(m - 38, 32), (m + 38, 39)], RED, 4)
    write(p, m, 48, "ADRIEL", (40, 40, 60), 2, True, rng=5)
    return p


def over_door(text, arrow=0):
    """A small board over a door, or beside one. [arrow]: pointing to the right (1), or down (2)."""
    n = wide(text)
    p = Pic(int(n + 14 + 20 * bool(arrow)), 24)
    c = (120, 40, 50)
    p.box(0, 0, p.w - 1, 23, (150, 98, 58)).box(2, 2, p.w - 3, 21, CREAM)
    write(p, 7, 5, text, c, 2)
    x = p.w - 21
    if arrow == 1:
        p.line([(x, 11), (x + 10, 11)], c, 2)
        p.d.polygon([(x + 8, 5), (x + 16, 11), (x + 8, 17)], fill=c)
    elif arrow:
        p.line([(x + 8, 4), (x + 8, 12)], c, 2)
        p.d.polygon([(x + 2, 11), (x + 14, 11), (x + 8, 19)], fill=c)
    return p


def shoes(kind, c=(120, 78, 52)):
    """A pair, for the rack at the door."""
    p = Pic(72, 40)
    if kind == "bunny":
        return bunny_slippers()
    for x in (4, 36):
        if kind == "boots":
            p.poly([(x + 3, 2), (x + 17, 2), (x + 17, 24), (x + 28, 28), (x + 28, 38), (x + 3, 38)], c).box(x + 1, 1, x + 19, 7, shade(c, 1.3))
        elif kind == "gold":
            p.poly([(x + 2, 20), (x + 14, 18), (x + 30, 14), (x + 26, 36), (x + 2, 37)], GOLD).disc(x + 30, 13, 3, RED)
        elif kind == "sandals":
            p.oval(x + 2, 26, x + 30, 38, (206, 150, 96)).line([(x + 9, 27), (x + 18, 22), (x + 24, 30)], (120, 70, 50), 3)
        else:                                   # these are not from here: Gath, size 61
            p.d.rounded_rectangle([x - 2, 4, x + 31, 39], 9, fill=c, outline=BLACK)
            p.line([(x + 4, 12), (x + 25, 12)], shade(c, 0.6), 3).line([(x + 4, 20), (x + 25, 20)], shade(c, 0.6), 3)
    return p


def servants_bells(names=(RED, BLUE, GREEN, GOLD, WHITE)):
    """One for every door, in its colour: they ring (see ding)."""
    n = len(names)
    p = Pic(n * 34 + 6, 34)
    p.box(0, 0, p.w - 1, 6, (206, 150, 100))
    for k, c in enumerate(names):
        x = 20 + 34 * k
        p.d.arc([x - 6, 2, x + 6, 16], 180, 360, fill=IRON, width=3)
        p.poly([(x - 9, 27), (x - 6, 14), (x + 6, 14), (x + 9, 27)], BRASS).disc(x, 29, 3, shade(BRASS, 0.7)).box(x - 4, 7, x + 4, 11, c)
    return p


def love_notes(w=228, h=90):
    """Michal's wall: David, David and David, as she sees him (1 Samuel 18:20). On rose paper: the room's title stands before it."""
    p = Pic(w, h)
    for k, (x, y, a) in enumerate(((34, 44, -6), (92, 40, 4), (150, 46, -3))):
        q = Pic(52, 62)
        q.box(0, 0, 51, 61, (212, 138, 178))
        if k == 0:
            david(q, 26, 30, 13, "glad", "smile")
        elif k == 1:                        # with the harp
            david(q, 22, 24, 11, "shut", "sing")
            q.poly([(26, 52), (30, 30), (44, 34), (40, 54)], None, (200, 150, 40)).line([(33, 34), (31, 52)], (120, 120, 130)).line([(37, 35), (35, 53)], (120, 120, 130))
        else:                               # and with a crown: she has got it right
            david(q, 26, 34, 13, "dots", "smile")
            hat(q, 26, 34, 12, "crown")
        heart(q, 44, 52, 6)
        q.box(20, -1, 32, 5, (250, 214, 90))
        put(p, turned(q, a), x, y + 34)
    write(p, 204, 16, "D+M", (214, 60, 100), 2, True)
    heart(p, 204, 52, 20)
    for x, y, r in ((8, 14, 5), (62, 82, 5), (122, 12, 5), (182, 78, 6), (224, 82, 5)):
        heart(p, x, y, r, (250, 170, 190))
    return p


def cupboard(w, h, kind):
    """Taller than he can look over: linen, or crockery."""
    p = Pic(w, h)
    p.box(0, 0, w - 1, h - 1, (176, 122, 80)).box(0, 0, w - 1, 12, (206, 150, 100))
    p.d.rectangle([6, 18, w - 7, h - 12], fill=(122, 80, 56), outline=BLACK)
    n = max(2, int((h - 30) / 38))
    for k in range(n):
        y = 18 + (h - 30) * (k + 1) / n
        if kind == "linen":
            for j in range(2):
                x0 = 11 + j * (w - 20) / 2
                for i, c in enumerate(((WHITE, (190, 216, 240), (250, 214, 220)), ((214, 236, 214), WHITE, (252, 236, 190)))[(k + j) % 2]):
                    p.d.rounded_rectangle([x0, y - 13 - 8 * i, x0 + (w - 20) / 2 - 5, y - 5 - 8 * i], 3, fill=c, outline=BLACK)
        else:
            for j in range(3):
                x = 11 + (w - 22) * (j + 0.5) / 3
                c = (WHITE, (190, 216, 240), (250, 224, 170))[(j + k) % 3]
                p.oval(x - 11, y - 28, x + 11, y - 6, c).oval(x - 6, y - 23, x + 6, y - 11, shade(c, 0.93), None)
        p.box(5, y - 5, w - 6, y, (206, 150, 100))
    p.box(0, h - 10, w - 1, h - 1, (140, 92, 58))
    return p


def ironing(w, h):
    """The laundry's table, from above. Somebody looked out of the window while the king's robe lay under the iron."""
    p = Pic(w, h)
    q, r = (196, 214, 238), (200, 46, 68)
    p.d.rounded_rectangle([0, 4, w - 1, h - 1], 4, fill=(150, 98, 58), outline=BLACK)
    p.d.rounded_rectangle([0, 0, w - 1, h - 13], 4, fill=q, outline=BLACK)
    p.d.rounded_rectangle([4, 4, w - 5, h - 17], 3, outline=(226, 120, 130), width=2)
    for x in range(16, w - 8, 16):
        p.d.line([(x, 3), (x, h - 16)], fill=shade(q, 0.93))
    for y in range(16, h - 18, 16):
        p.d.line([(3, y), (w - 4, y)], fill=shade(q, 0.93))
    # the robe, spread out: ermine at the neck and at the hem
    m = w / 2
    p.poly([(m - 18, 20), (m + 18, 20), (m + 30, 34), (m + 41, 128), (m - 41, 128), (m - 30, 34)], r)
    for k in (-1, 1):
        p.line([(m + k * 13, 38), (m + k * 19, 122)], shade(r, 0.72), 2).line([(m + k * 25, 46), (m + k * 32, 122)], shade(r, 0.72), 2)
    for k in range(6):
        x = m - 40 + 16 * k
        p.oval(x - 9, 118, x + 9, 137, WHITE).line([(x, 124), (x - 1, 131)], BLACK, 2)
    p.oval(m - 25, 9, m + 25, 36, WHITE).oval(m - 13, 9, m + 13, 25, shade(r, 0.62))
    for x, y in ((-19, 20), (-11, 29), (0, 31), (11, 29), (19, 20)):
        p.line([(m + x, y - 2), (m + x - 1, y + 3)], BLACK, 2)
    # and right in the middle of it
    def sole(x, y, k):
        l = [(0, -30), (9, -20), (16, -4), (17, 12), (15, 24), (-15, 24), (-17, 12), (-16, -4), (-9, -20)]
        return [(x + a * k, y + b * k) for a, b in l]
    p.poly(sole(m, 82, 1.22), (150, 78, 44), None).poly(sole(m, 82, 1.0), (58, 34, 34), None)
    for x, y, k in ((-4, 74, 5), (6, 88, 6), (-7, 96, 4), (3, 64, 3)):
        p.disc(m + x, y, k, q, (40, 26, 26))
    # the iron, on its heel beside it
    a = math.radians(66)
    def lying(l, x=m + 2, y=157):
        return [(x + (u - m) * math.cos(a) - (v - 82) * math.sin(a), y + (u - m) * math.sin(a) + (v - 82) * math.cos(a)) for u, v in l]
    p.d.ellipse([m - 30, 148, m + 34, 176], fill=shade(q, 0.82))
    p.poly(lying(sole(m, 82, 0.98)), STEEL).poly(lying(sole(m, 82, 0.74)), IRON)
    rope(p, lying([(m, 72), (m, 94)]), (150, 92, 52), 11)
    p.line(lying([(m - 3, 72), (m - 3, 92)]), (206, 148, 98), 2)
    return p


def ding(i=0, c=RED):
    """One of the servants' bells while it rings (it hides the one that is painted there, with the wall and its skirting)."""
    p = Pic(34, 34)
    k = (-1, 1)[i % 2]
    p.d.rectangle([3, 7, 30, 25], fill=(212, 146, 118))
    p.d.rectangle([3, 26, 30, 30], fill=(150, 98, 58))
    x = 17
    p.d.arc([x - 6, 2, x + 6, 16], 180, 360, fill=IRON, width=3)
    p.poly([(x - 9 - 5 * k, 25 + 2 * k), (x - 6, 14 + k), (x + 6, 14 - k), (x + 9 - 5 * k, 25 - 2 * k)], BRASS)
    p.disc(x + 6 * k, 27, 3, shade(BRASS, 0.7)).box(x - 4, 7, x + 4, 11, c)
    for s in (-1, 1):
        p.line([(x + 14 * s, 14), (x + 16 * s, 10)], WHITE, 2).line([(x + 14 * s, 20), (x + 17 * s, 20)], WHITE, 2)
    return p


def stowaway(i=0):
    """The kitchen's chicken has got as far as the laundry basket."""
    p = Pic(54, 44)
    y = (20, 8, 8, 6)[i % 4]
    k = (0, 0, 1, 1)[i % 4]
    q = Pic(54, 44)
    q.poly([(18, 44), (20, y + 8), (32, y + 8), (36, 44)], WHITE)
    q.disc(26, y + 8, 9, WHITE)
    q.d.rectangle([19, y + 10, 32, 43], fill=WHITE)
    q.poly([(19, y + 1), (18, y - 7), (23, y - 3), (26, y - 9), (29, y - 3), (34, y - 6), (33, y + 2)], RED)
    s = 1 if k else -1
    q.poly([(26 + s * 8, y + 5), (26 + s * 18, y + 9), (26 + s * 8, y + 12)], (246, 180, 60))
    q.oval(26 + s * 6 - 3, y + 12, 26 + s * 6 + 3, y + 20, RED)
    for u in (-4, 4):
        q.oval(26 + u + s - 3, y + 2, 26 + u + s + 3, y + 9, WHITE).d.rectangle([26 + u + 2 * s, y + 5, 27 + u + 2 * s, y + 7], fill=BLACK)
    p.paste(q, 0, 0)
    p.d.rounded_rectangle([3, 30, 30, 50], 8, fill=(250, 200, 206), outline=BLACK)          # it sits between the sheets
    p.d.rounded_rectangle([22, 32, 51, 52], 8, fill=(190, 216, 240), outline=BLACK)
    return p


def maid(i=0):
    """Carries a pile of plates higher than her head, and cannot see a thing."""
    p = Pic(86, 172)
    b = i % 2
    x = 36
    ground(p, x, 165, 22, 4)
    for k in (-1, 1):
        p.oval(x + k * 8 - 7, 156 + (2 * b if k > 0 else 0), x + k * 8 + 7, 166, (70, 60, 70))
    body(p, x, 98, 158, 13, 21, (96, 128, 176), apron=WHITE, feet=None)
    head(p, x - 2, 84, 12, SKIN, "wide", 2, "o", hair=((150, 84, 48), "cap"))
    p.d.chord([x - 16, 64, x + 12, 86], 180, 360, fill=WHITE, outline=BLACK)
    for k in range(6):
        p.disc(x - 14 + 5.4 * k, 75, 3, WHITE)
    y = 116
    rng = np.random.default_rng(2)
    for k in range(13):
        s = (1 if b else -1) * (k / 13) ** 2 * 4
        c = (WHITE, (190, 216, 236), WHITE, (250, 224, 170))[k % 4]
        u = x + 27 + s + int(rng.integers(-2, 3))
        p.oval(u - 18, y - 5, u + 18, y + 4, shade(c, 0.88)).oval(u - 18, y - 8, u + 18, y + 1, c)
        y -= 7.6
    p.poly([(x + 20, y - 8), (x + 36, y - 8), (x + 32, y + 3), (x + 24, y + 3)], (236, 120, 110))
    rope(p, [(x - 12, 106), (x - 2, 122), (x + 18, 122)], (80, 108, 152), 7)
    p.disc(x + 20, 122, 4, SKIN)
    rope(p, [(x + 13, 106), (x + 22, 118), (x + 32, 121)], (80, 108, 152), 7)
    p.disc(x + 34, 121, 4, SKIN)
    return p


def broom():
    p = Pic(40, 92)
    p.line([(28, 2), (18, 62)], BLACK, 6).line([(28, 2), (18, 62)], WOOD, 4)
    p.poly([(10, 58), (27, 62), (32, 90), (2, 86)], STRAW).line([(10, 64), (25, 68)], RED, 3)
    for k in range(4):
        p.line([(12 + 4 * k, 68), (7 + 6 * k, 86)], (190, 156, 76), 2)
    return p


def basket(c=(196, 146, 92), full=True):
    p = Pic(84, 62)
    ground(p, 42, 57, 34, 4)
    if full:
        for x0, y0, x1, y1, q in ((12, 12, 46, 32, WHITE), (34, 6, 70, 30, (190, 216, 240)), (22, 4, 50, 22, (250, 200, 206))):
            p.d.rounded_rectangle([x0, y0, x1, y1], 8, fill=q, outline=BLACK)
    p.poly([(4, 24), (80, 24), (72, 58), (12, 58)], c)
    for y in (32, 41, 50):
        p.d.line([(8, y), (76, y)], fill=shade(c, 0.76), width=2)
    for x in range(14, 74, 10):
        p.d.line([(x, 26), (x + 1, 57)], fill=shade(c, 0.76))
    p.box(2, 20, 82, 26, shade(c, 1.15))
    return p


def washing_line(w=300):
    """Shirts, a sheet, and the general's drawers."""
    p = Pic(w, 84)
    l = curve((0, 8), (w / 2, 26), (w, 8), 30)
    p.line(l, BLACK, 2)
    y = lambda x: 8 + 36 * (x / w) * (1 - x / w)
    x = 14
    for k, c in enumerate((WHITE, (240, 130, 130), (190, 216, 240), WHITE, (250, 220, 140), (150, 196, 150))):
        v = y(x + 20)
        if x > w - 46:
            break
        if k % 3 == 0:                      # a shirt
            p.poly([(x + 8, v), (x + 30, v), (x + 42, v + 12), (x + 34, v + 20), (x + 30, v + 15), (x + 30, v + 44), (x + 8, v + 44), (x + 8, v + 15), (x + 4, v + 20), (x - 4, v + 12)], c)
        elif k % 3 == 1:                    # drawers with hearts
            p.poly([(x, v), (x + 34, v), (x + 38, v + 34), (x + 21, v + 34), (x + 17, v + 14), (x + 13, v + 34), (x - 4, v + 34)], WHITE)
            for u, r in ((6, 20), (27, 20), (17, 6)):
                heart(p, x + u, v + r, 4, (236, 90, 120), None)
        else:
            p.box(x, v, x + 40, v + 50, c).line([(x + 12, v + 4), (x + 12, v + 46)], shade(c, 0.86), 2).line([(x + 28, v + 4), (x + 28, v + 46)], shade(c, 0.86), 2)
        for u in (6, 32):
            p.box(x + u - 2, v - 5, x + u + 2, v + 6, (206, 150, 100))
        x += 54
    return p


# --------------------------------------------------- the armoury: "After you"

def suit(c=STEEL, plume=RED, k=1.0, visor="slit"):
    """A suit of armour on its stand, [k] times as big as a man."""
    p = Pic(int(74 * k) + 2, int(134 * k) + 2)
    f = lambda *l: [(u * k + 1, v * k + 1) for u, v in l]
    x = 37
    d, l = shade(c, 0.74), shade(c, 1.35)
    p.d.ellipse(sum(f((10, 122), (64, 133)), ()), fill=(0, 0, 0, 60))
    for s in (-1, 1):                       # greaves and shoes
        p.poly(f((x + s * 3, 80), (x + s * 15, 80), (x + s * 14, 120), (x + s * 4, 120)), d)
        p.poly(f((x + s * 2, 118), (x + s * 15, 118), (x + s * 20, 128), (x + s * 1, 128)), c)
        p.disc((x + s * 9) * k + 1, 98 * k + 1, 6 * k, c)
    p.poly(f((x - 19, 42), (x + 19, 42), (x + 15, 74), (x + 18, 88), (x - 18, 88), (x - 15, 74)), c)
    p.line(f((x, 45), (x, 72)), d, max(1, int(2 * k)))
    p.line(f((x - 10, 48), (x - 9, 66)), l, max(1, int(3 * k)))
    p.poly(f((x - 17, 73), (x + 17, 73), (x + 17, 79), (x - 17, 79)), GOLD)
    for s in (-1, 1):                       # shoulders, arms, gauntlets
        p.poly(f((x + s * 18, 44), (x + s * 29, 52), (x + s * 29, 76), (x + s * 20, 76), (x + s * 17, 56)), d)
        q = f((x + s * 24 - 6, 74), (x + s * 24 + 6, 86))
        p.oval(q[0][0], q[0][1], q[1][0], q[1][1], c)
        q = f((x + s * 21 - 10, 38), (x + s * 21 + 10, 56))
        p.oval(q[0][0], q[0][1], q[1][0], q[1][1], c)
    a = f((x - 13, 10), (x + 13, 40))
    p.d.rounded_rectangle([a[0][0], a[0][1], a[1][0], a[1][1]], 9 * k, fill=c, outline=BLACK)
    if visor == "slit":
        p.poly(f((x - 12, 21), (x + 12, 21), (x + 12, 25), (x - 12, 25)), (40, 42, 56))
        for u in (-6, 0, 6):
            p.line(f((x + u, 30), (x + u, 36)), d, max(1, int(2 * k)))
    else:                                   # open, and quite empty
        p.poly(f((x - 9, 18), (x + 9, 18), (x + 9, 36), (x - 9, 36)), (40, 42, 56))
        p.poly(f((x - 14, 10), (x + 14, 10), (x + 14, 18), (x - 14, 18)), l)
    if plume:
        rope(p, curve(*f((x, 10), (x + 4, -6), (x + 18, 6)), 8), plume, max(3, int(5 * k)))
    return p


def giant_armour():
    """The king's own (1 Samuel 17:38-39)."""
    k = 1.8
    q = suit((226, 190, 96), None, k, "open")
    p = Pic(q.w, q.h + 22)
    p.im.alpha_composite(q.im, (0, 22))
    x = 37 * k + 1
    p.poly([(x - 24, 46), (x - 29, 14), (x - 12, 29), (x, 5), (x + 12, 29), (x + 29, 14), (x + 24, 46)], GOLD)
    for u, v in ((-29, 13), (0, 5), (29, 13)):
        p.disc(x + u, v, 4, (255, 240, 150))
    p.disc(x, 38, 5, RED)
    p.poly(star_points(x, 127, 14, 7, 6), RED)
    return p


def helmets(w, h):
    """A bench with helmets, from a boy's to one from Gath."""
    p = Pic(w, h)
    p.box(0, 0, w - 1, 22, (150, 104, 70))
    p.box(0, h - 26, w - 1, h - 1, (122, 82, 56))
    for x in range(8, w - 30, 46):
        p.box(x, h - 20, x + 36, h - 7, (146, 100, 70))
    p.box(0, 20, w - 1, h - 26, (190, 140, 92))
    p.line([(2, 22), (w - 3, 22)], (222, 176, 126), 2)
    x = 26
    for k, (r, c, q) in enumerate(((10, STEEL, RED), (14, STEEL, BLUE), (18, (206, 158, 66), GREEN), (22, STEEL, PURPLE), (30, (190, 138, 48), RED))):
        y = h - 34
        p.d.ellipse([x - r - 4, y - 5, x + r + 4, y + 5], fill=(158, 112, 70))
        p.d.chord([x - r, y - r * 1.7, x + r, y + r * 0.7], 180, 360, fill=c, outline=BLACK)
        p.box(x - r - 2, y - r * 0.55, x + r + 2, y - r * 0.55 + max(4, r // 4), shade(c, 0.8))
        p.poly([(x - 2, y - r * 0.5), (x + 2, y - r * 0.5), (x + 2, y), (x - 2, y)], shade(c, 0.8))
        p.d.arc([x - r + 4, y - r * 1.5, x + 2, y], 190, 260, fill=shade(c, 1.5), width=max(2, r // 7))
        rope(p, curve((x, y - r * 1.65), (x + r * 0.2, y - r * 1.65 - r * 0.5), (x + r * 0.9, y - r * 1.65 + 2), 6), q, max(3, r // 4))
        x += r + (18, 24, 32, 44, 0)[k] + (14, 18, 23, 33, 0)[k] // 2
    return p


def helmet_upturned():
    """Goliath's other helmet makes a good bed."""
    p = Pic(108, 82)
    c = (190, 138, 48)
    ground(p, 54, 76, 44, 5)
    p.d.chord([6, -22, 102, 78], 0, 180, fill=c, outline=BLACK)
    p.box(2, 26, 105, 36, shade(c, 0.8))
    p.d.arc([16, -10, 80, 68], 110, 160, fill=shade(c, 1.5), width=4)
    p.poly([(50, 36), (58, 36), (58, 58), (50, 58)], shade(c, 0.8))
    return p


def small_smithy(w, h):
    """Where all the spears come from. He throws them faster than they can make them."""
    f = Pic(w, h)
    for y in range(0, h, 24):
        for x in range(-24, w, 48):
            o = 24 if (y // 24) % 2 else 0
            f.d.rectangle([x + o, y, x + o + 47, y + 23], fill=(134, 138, 156) if (x // 48 + y // 24) % 3 else (124, 128, 146), outline=(106, 110, 128))
    p = room(w, h, (104, 100, 122), f, 64)
    for y in range(4, 56, 12):
        for x in range((y // 12 % 2) * 16, w, 32):
            p.d.rectangle([x, y, x + 31, y + 11], outline=(90, 86, 108))
    for x0, n in ((14, 7), (300, 9)):       # rack upon rack
        p.box(x0, 14, x0 + 16 * n + 10, 19, WOOD).box(x0, 42, x0 + 16 * n + 10, 47, WOOD)
        for k in range(n):
            spear(p, x0 + 12 + 16 * k, 2, 60)
    bricked(p, 152, 0, 276, 150, (182, 92, 74), 24, 12)                     # the forge
    p.poly([(140, 62), (288, 62), (276, 40), (152, 40)], (160, 78, 64))
    p.d.pieslice([172, 74, 256, 178], 180, 360, fill=(70, 34, 40), outline=BLACK)
    p.d.rectangle([173, 124, 255, 144], fill=(70, 34, 40))
    p.box(142, 142, 286, 153, (150, 150, 160))
    for x, y in ((40, 170), (84, 196), (36, 262), (96, 288)):
        put(p, barrel_of_spears(5 + (x * 7) % 3), x, y)
    return p


def emblem(r=104, floor=(228, 233, 243)):
    """The king's arms, let into the floor and hardly darker than it: a crown over two crossed spears."""
    n = 2 * r + 4
    p = Pic(n, n)
    m = n / 2
    a, b, c = shade(floor, 0.94), shade(floor, 0.885), shade(floor, 1.45)
    p.d.ellipse([2, 2, n - 3, n - 3], fill=a, outline=b, width=3)
    p.d.ellipse([12, 12, n - 13, n - 13], fill=floor, outline=b, width=2)
    p.d.ellipse([20, 20, n - 21, n - 21], fill=a)
    for k in range(24):                     # beads in the ring
        t = k * math.pi / 12
        x, y = m + (r - 14) * math.cos(t), m + (r - 14) * math.sin(t)
        p.d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=b)
    for s in (-1, 1):
        x0, y0, x1, y1 = m - s * r * 0.56, m + r * 0.62, m + s * r * 0.5, m - r * 0.3
        p.d.line([(x0, y0), (x1, y1)], fill=b, width=7)
        d = math.hypot(x1 - x0, y1 - y0)
        u, v = (x1 - x0) / d, (y1 - y0) / d
        p.d.polygon([(x1 + 26 * u, y1 + 26 * v), (x1 - 9 * v, y1 + 9 * u), (x1 - 10 * u, y1 - 10 * v), (x1 + 9 * v, y1 - 9 * u)], fill=b)
    y = m - r * 0.36
    p.d.polygon([(m - 26, y + 16), (m - 31, y - 14), (m - 14, y), (m, y - 22), (m + 14, y), (m + 31, y - 14), (m + 26, y + 16)], fill=c, outline=b)
    p.d.line([(m - 24, y + 9), (m + 24, y + 9)], fill=b, width=3)
    for u, v in ((-31, -16), (0, -25), (31, -16)):
        p.d.ellipse([m + u - 4, y + v - 4, m + u + 4, y + v + 4], fill=c, outline=b)
    p.d.polygon(star_points(m, m + r * 0.52, 15, 8, 6), fill=c, outline=b)
    return p


def footprints(p, pts, c=(160, 172, 200)):
    """Small bare feet, one after the other, along a line of points."""
    for i, (x, y) in enumerate(pts[:-1]):
        u, v = pts[i + 1][0] - x, pts[i + 1][1] - y
        n = math.hypot(u, v) or 1
        s = 1 if i % 2 else -1
        q = Pic(24, 32)
        q.d.ellipse([6, 9, 17, 22], fill=c)
        q.d.ellipse([7, 18, 16, 31], fill=c)
        for a, (tx, ty, r) in enumerate(((5, 7, 2.6), (9, 4, 2.1), (13, 4, 2), (16, 5, 1.8), (19, 8, 1.6))):
            tx = tx if s > 0 else 24 - tx
            q.d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=c)
        im = turned(q, math.degrees(math.atan2(u, -v)))
        a, b = x - v / n * 9 * s, y + u / n * 9 * s
        p.im.alpha_composite(im, (int(a - im.width / 2), int(b - im.height / 2)))
    return p


def shield(c=(70, 110, 200), sign="crown", w=62):
    p = Pic(w, int(w * 1.24))
    h = p.h
    p.poly([(2, 4), (w / 2, 0), (w - 3, 4), (w - 3, h * 0.5), (w * 0.82, h * 0.8), (w / 2, h - 2), (w * 0.18, h * 0.8), (2, h * 0.5)], c)
    p.d.line([(7, 9), (7, h * 0.5), (w * 0.24, h * 0.75), (w / 2, h - 9)], fill=shade(c, 1.4), width=3)
    if sign:
        x, y = w / 2, h * 0.46
        p.poly([(x - 16, y + 12), (x - 18, y - 8), (x - 8, y + 1), (x, y - 13), (x + 8, y + 1), (x + 18, y - 8), (x + 16, y + 12)], GOLD)
    return p


TRIBES = {                                  # what their father said of them (Genesis 49), or Moses (Deuteronomy 33)
    "reuben": (70, 118, 206), "simeon": (110, 160, 84), "levi": (244, 234, 210), "judah": (62, 84, 150), "dan": (150, 96, 180), "naphtali": (84, 170, 160),
    "gad": (206, 92, 74), "asher": (240, 224, 170), "issachar": (222, 168, 62), "zebulun": (130, 190, 232), "joseph": (120, 74, 60), "benjamin": (190, 60, 74),
}


def tribe(name, w=62):
    """The shield of one of the twelve tribes."""
    p = shield(TRIBES[name], None, w)
    x, y = w / 2, p.h * 0.44
    if name == "reuben":                    # unstable as water
        for v in (-12, 0, 12):
            l = [(x - 21 + 3 * k, y + v + 4 * math.sin(k * 0.9)) for k in range(15)]
            p.line(l, BLACK, 6).line(l, WHITE, 4)
    elif name == "simeon":                  # they broke through a wall
        p.poly([(x - 18, y + 18), (x - 18, y - 12), (x - 12, y - 12), (x - 12, y - 6), (x - 6, y - 6), (x - 6, y - 12), (x + 6, y - 12), (x + 6, y - 6), (x + 12, y - 6),
                (x + 12, y - 12), (x + 18, y - 12), (x + 18, y + 18)], (226, 212, 186))
        p.d.pieslice([x - 9, y - 2, x + 9, y + 20], 180, 360, fill=(74, 56, 60), outline=BLACK)
        p.d.rectangle([x - 8, y + 9, x + 8, y + 17], fill=(74, 56, 60))
    elif name == "levi":                    # the priest's breastplate: twelve stones
        p.d.rounded_rectangle([x - 18, y - 19, x + 18, y + 20], 4, fill=GOLD, outline=BLACK)
        cols = (RED, GREEN, (250, 150, 60), BLUE, (90, 200, 220), PURPLE, (240, 120, 160), WHITE, (110, 60, 50), (120, 200, 90), (60, 60, 70), (150, 200, 250))
        for k, c in enumerate(cols):
            u, v = x - 11 + 11 * (k % 3), y - 13 + 9 * (k // 3)
            p.box(u - 4, v - 3, u + 4, v + 3, c)
    elif name == "judah":                   # a lion's cub; and whose would he be?
        for a in range(0, 360, 36):
            p.disc(x + 14 * math.cos(math.radians(a)), y + 14 * math.sin(math.radians(a)), 6, (222, 130, 40), None)
        p.disc(x, y, 13, (250, 212, 110))
        eyes(p, x, y - 2, "dots", 0, 5)
        p.poly([(x - 3, y + 2), (x + 3, y + 2), (x, y + 6)], BLACK).d.arc([x - 6, y + 3, x + 6, y + 11], 20, 160, fill=BLACK)
    elif name == "dan":                     # a snake by the way
        l = [(x + 13 * math.sin(k * 0.62), y + 20 - 3.1 * k) for k in range(12)]
        rope(p, l, (170, 214, 90), 8)
        h = l[-1]
        p.oval(h[0] - 7, h[1] - 7, h[0] + 7, h[1] + 5, (170, 214, 90)).dot(h[0] - 3, h[1] - 2, BLACK).dot(h[0] + 3, h[1] - 2, BLACK)
        p.line([(h[0], h[1] - 7), (h[0], h[1] - 13)], RED, 2)
    elif name == "naphtali":                # a hind let loose
        for k in (-1, 1):
            for l in ([(x + k * 5, y - 6), (x + k * 12, y - 22)], [(x + k * 9, y - 14), (x + k * 18, y - 18)]):
                p.line(l, BLACK, 5).line(l, (244, 224, 180), 3)
            p.poly([(x + k * 8, y - 3), (x + k * 20, y - 7), (x + k * 17, y + 3)], (196, 130, 80))
        p.poly([(x - 10, y - 8), (x + 10, y - 8), (x + 6, y + 16), (x - 6, y + 16)], (196, 130, 80))
        eyes(p, x, y - 1, "dots", 0, 5)
        p.oval(x - 4, y + 9, x + 4, y + 16, BLACK)
    elif name == "gad":                     # a troop, in its tents
        for u, v, k in ((-9, 0, 0.8), (6, 8, 1.1)):
            p.poly([(x + u - 14 * k, y + v + 10 * k), (x + u, y + v - 16 * k), (x + u + 14 * k, y + v + 10 * k)], CREAM)
            p.poly([(x + u - 5 * k, y + v + 10 * k), (x + u, y + v - 6 * k), (x + u + 5 * k, y + v + 10 * k)], (110, 60, 50))
        p.line([(x + 6, y - 10), (x + 6, y - 20)], BLACK, 2).poly([(x + 6, y - 20), (x + 16, y - 17), (x + 6, y - 13)], GOLD)
    elif name == "asher":                   # his foot in oil: an olive tree
        p.poly([(x - 4, y + 20), (x - 2, y), (x + 3, y), (x + 5, y + 20)], (150, 100, 62))
        for u, v, r in ((-11, 0, 9), (11, 0, 9), (0, -11, 11), (0, 1, 9)):
            p.disc(x + u, y + v, r, (120, 160, 90))
        for u, v, r in ((-11, 0, 8), (11, 0, 8), (0, -11, 10), (0, 1, 8)):
            p.disc(x + u, y + v, r, (120, 160, 90), None)
        for u, v in ((-12, -2), (-5, -13), (6, -10), (12, 2), (0, 0), (-4, 6)):
            p.d.ellipse([x + u - 2, y + v - 2, x + u + 2, y + v + 3], fill=(60, 80, 50))
    elif name == "issachar":                # a strong donkey
        im = donkey().im.resize((46, 45), Image.NEAREST)
        p.im.alpha_composite(im, (int(x - 23), int(y - 24)))
        p.d = ImageDraw.Draw(p.im)
    elif name == "zebulun":                 # a haven of ships
        p.poly([(x - 1, y + 6), (x - 1, y - 22), (x + 17, y + 4)], WHITE).poly([(x - 4, y + 5), (x - 4, y - 14), (x - 16, y + 4)], (240, 130, 120))
        p.poly([(x - 20, y + 7), (x + 20, y + 7), (x + 13, y + 18), (x - 13, y + 18)], (170, 108, 62))
    elif name == "joseph":                  # and all the others bowed down before it (Genesis 37:7)
        for u in (-15, -9, -3, 3, 9, 15):
            p.line([(x, y + 6), (x + u, y - 16)], BLACK, 5).line([(x, y + 6), (x + u, y - 16)], (246, 206, 90), 3)
            p.d.ellipse([x + u - 3, y - 23, x + u + 3, y - 12], fill=(246, 206, 90), outline=BLACK)
        p.poly([(x - 5, y + 2), (x + 5, y + 2), (x + 13, y + 20), (x - 13, y + 20)], (246, 206, 90)).box(x - 7, y, x + 7, y + 5, RED)
    else:                                   # a wolf; it is Saul's own tribe, so it wears a crown for now
        c = (150, 152, 164)
        for k in (-1, 1):
            p.poly([(x + k * 4, y - 6), (x + k * 14, y - 16), (x + k * 14, y + 2)], c)
        p.poly([(x - 14, y - 2), (x - 6, y - 9), (x + 6, y - 9), (x + 14, y - 2), (x + 6, y + 10), (x + 4, y + 20), (x - 4, y + 20), (x - 6, y + 10)], c)
        eyes(p, x, y + 2, "angry", 0, 6)
        p.oval(x - 4, y + 14, x + 4, y + 20, BLACK)
        p.poly([(x - 9, y - 9), (x - 11, y - 20), (x - 4, y - 14), (x, y - 23), (x + 4, y - 14), (x + 11, y - 20), (x + 9, y - 9)], GOLD)
    return p


# ------------------------------------------------ the prison: "Samson's mill"

def mill_base(w, h):
    """The lower stone in its stone bed; the upper one is put on in the game, and turns."""
    p = Pic(w, h)
    c = (170, 164, 156)
    p.d.rounded_rectangle([0, 0, w - 1, h - 1], 16, fill=shade(c, 0.72), outline=BLACK)
    p.d.rounded_rectangle([0, 0, w - 1, h - 11], 16, fill=c, outline=BLACK)
    for x, y in ((20, 18), (w - 21, 18), (20, h - 30), (w - 21, h - 30)):
        p.disc(x, y, 6, shade(c, 0.8))
    m, n = w / 2, (h - 10) / 2
    p.d.ellipse([m - 78, n - 62, m + 78, n + 62], fill=(250, 244, 228), outline=BLACK)        # flour, all around
    rng = np.random.default_rng(3)
    for _ in range(40):
        a, r = rng.random() * 6.28, 70 + rng.random() * 12
        p.disc(m + r * math.cos(a), n + r * 0.8 * math.sin(a), int(rng.integers(1, 4)), (250, 244, 228), None)
    p.d.ellipse([m - 66, n - 60, m + 66, n + 60], fill=shade(c, 0.6), outline=BLACK)
    # a sack that fills
    q = sack((236, 220, 186), 40, 44)
    p.im.alpha_composite(q.im, (w - 42, h - 48))
    return p


def millstone(r=56):
    """The upper stone, from above, with the beam that Samson pushed."""
    n = 2 * r + 60
    p = Pic(n, n)
    m = n / 2
    c = (196, 190, 180)
    p.line([(m, m), (n - 3, m)], BLACK, 15).line([(m, m), (n - 4, m)], WOOD, 13)
    p.box(n - 14, m - 13, n - 5, m + 13, DARKWOOD)
    p.disc(m, m, r, c)
    p.d.ellipse([m - r + 5, m - r + 5, m + r - 5, m + r - 5], outline=shade(c, 0.82), width=2)
    for k in range(12):
        a = k * math.pi / 6
        p.line([(m + 20 * math.cos(a), m + 20 * math.sin(a)), (m + (r - 8) * math.cos(a + 0.35), m + (r - 8) * math.sin(a + 0.35))], shade(c, 0.76), 3)
    p.line([(m - 26, m), (m + 30, m)], BLACK, 15).line([(m - 25, m), (m + 30, m)], WOOD, 13)
    p.disc(m, m, 15, shade(c, 0.86)).disc(m, m, 8, (74, 62, 60))
    return p


def hair_heap():
    """Seven locks of it, and the scissors (Judges 16:19)."""
    p = Pic(90, 74)
    ground(p, 44, 66, 38, 5)
    c = (110, 66, 38)
    p.d.chord([8, 26, 78, 104], 180, 360, fill=c, outline=BLACK)
    for k, (x, y) in enumerate(((18, 58), (26, 44), (36, 34), (48, 32), (58, 40), (68, 54), (42, 52))):
        rope(p, curve((x, y), (x + 8 * (1 if k % 2 else -1), y + 6), (x + 2, y + 13), 6), shade(c, (1.25, 0.8)[k % 2]), 4)
        p.poly([(x - 5, y - 2), (x + 5, y - 2), (x + 2, y + 3), (x - 2, y + 3)], (222, 80, 90))
    for a, b in (((60, 4), (82, 34)), ((82, 6), (62, 34))):
        p.line([a, b], BLACK, 6).line([a, b], STEEL, 4)
    for x in (58, 85):
        p.d.ellipse([x - 7, 30, x + 7, 46], outline=BLACK, width=6)
        p.d.ellipse([x - 6, 31, x + 6, 45], outline=(206, 70, 70), width=4)
    return p


def baker():
    """Pharaoh's, with three baskets on his head, and birds (Genesis 40:16-17)."""
    p = Pic(120, 84)
    x = 60
    body(p, x, 66, 92, 13, 18, WHITE, feet=None)
    head(p, x, 55, 10, BROWN, "wide", -2, "o", hair=((40, 34, 34), "cap"))
    y = 45
    for k in range(3):
        c = ((206, 156, 96), (190, 140, 84), (214, 168, 108))[k]
        for u in (-10, 0, 10):
            p.oval(x + u - 7, y - 12, x + u + 7, y - 4, (236, 176, 96))
        p.poly([(x - 20, y - 8), (x + 20, y - 8), (x + 15, y + 2), (x - 15, y + 2)], c)
        for u in (-10, 0, 10):
            p.d.line([(x + u, y - 7), (x + u, y + 1)], fill=shade(c, 0.72))
        y -= 13
    for s, (u, v), c in ((1, (87, 15), (90, 130, 210)), (-1, (31, 30), (110, 110, 126))):
        p.oval(u - 10, v - 5, u + 10, v + 7, c).disc(u - 9 * s, v - 5, 6, c)
        p.poly([(u - 14 * s, v - 7), (u - 21 * s, v - 4), (u - 14 * s, v - 2)], (240, 170, 60)).disc(u - 10 * s, v - 6, 1, WHITE, None)
        p.poly([(u + 7 * s, v), (u + 20 * s, v - 5), (u + 10 * s, v + 5)], shade(c, 0.8))
    for s in (-1, 1):
        rope(p, [(x + s * 12, 72), (x + s * 24, 62), (x + s * 20, 46)], (232, 230, 222), 6)
        p.disc(x + s * 20, 44, 4, BROWN)
    return p


def cupbearer(i=0):
    """He at least dreamt well (Genesis 40:9-11)."""
    p = Pic(86, 90)
    x = 38
    b = i % 2
    body(p, x, 46, 92, 14, 19, (236, 232, 214), feet=None)
    p.poly([(x - 13, 46), (x + 13, 46), (x + 9, 58), (x, 62), (x - 9, 58)], (60, 140, 170))
    for u in (-6, 0, 6):
        p.line([(x + u, 47), (x + u, 57)], GOLD, 2)
    head(p, x, 32, 12, BROWN, "glad", 1, "smile", hair=((40, 34, 34), "long"))
    p.d.arc([x - 13, 20, x + 13, 42], 190, 350, fill=GOLD, width=3)
    p.poly([(x - 3, 42), (x + 3, 42), (x + 2, 53), (x - 2, 53)], (40, 34, 34))
    rope(p, [(x + 13, 52), (x + 25, 56), (x + 30, 40 - 3 * b)], (222, 216, 196), 6)
    p.disc(x + 30, 38 - 3 * b, 4, BROWN)
    p.poly([(x + 21, 20 - 3 * b), (x + 41, 20 - 3 * b), (x + 37, 33 - 3 * b), (x + 25, 33 - 3 * b)], GOLD).box(x + 29, 33 - 3 * b, x + 33, 40 - 3 * b, GOLD)
    p.oval(x + 21, 16 - 3 * b, x + 41, 23 - 3 * b, (142, 40, 90))
    for u, v in ((x + 24, 12), (x + 32, 9), (x + 38, 13)):
        p.disc(u, v - 3 * b, 4, (142, 60, 120))
    rope(p, [(x - 13, 52), (x - 17, 66), (x - 6, 74)], (222, 216, 196), 6)
    return p


def dice_players(w, h):
    """The guard, on duty."""
    p = Pic(w, h)
    p.box(8, 4, w - 9, 34, (110, 74, 52))                                  # a bench behind the table
    for x in range(14, w - 30, 44):
        p.box(x, 8, x + 34, 32, (132, 92, 64))
    for x, c, skin in ((46, RED, SKIN), (w - 48, (70, 110, 190), TAN)):
        p.poly([(x - 28, 48), (x - 20, 24), (x + 20, 24), (x + 28, 48)], c)
    p.box(0, 40, w - 1, h - 20, (190, 140, 92))
    p.line([(2, 42), (w - 3, 42)], (222, 176, 126), 2)
    p.box(0, h - 20, w - 1, h - 1, (128, 86, 58))
    for x, c, skin in ((46, RED, SKIN), (w - 48, (70, 110, 190), TAN)):    # heads on their arms
        for s in (-1, 1):
            rope(p, curve((x + s * 24, 44), (x + s * 34, 60), (x + s * 8, 58), 6), shade(c, 0.86), 9)
        p.disc(x, 42, 14, skin)
        p.d.chord([x - 16, 22, x + 16, 58], 180, 360, fill=STEEL, outline=BLACK)
        p.box(x - 17, 38, x + 17, 43, shade(STEEL, 0.8))
        p.d.arc([x - 9, 44, x - 2, 50], 10, 170, fill=BLACK)
        p.d.arc([x + 2, 44, x + 9, 50], 10, 170, fill=BLACK)
    m = w / 2
    for x, y, n in ((m - 16, 50, 1), (m + 6, 58, 6)):                      # a one, and a six
        p.box(x, y, x + 13, y + 13, WHITE)
        for u, v in (((6, 6),) if n == 1 else ((3, 3), (3, 6), (3, 10), (10, 3), (10, 6), (10, 10))):
            p.d.rectangle([x + u, y + v, x + u + 1, y + v + 1], fill=RED if n == 1 else BLACK)
    for x in (m - 34, m + 30):
        p.poly([(x - 6, 46), (x + 6, 46), (x + 5, 60), (x - 5, 60)], (206, 158, 66)).d.arc([x + 3, 48, x + 11, 58], 270, 90, fill=BLACK, width=2)
    return p


def tally(p, x, y, n, c, seed=5, per_row=8, k=1.0):
    """Fives, scratched into a wall."""
    rng = np.random.default_rng(seed)
    for j in range(n):
        u, v = x + (j % per_row) * 44 * k, y + (j // per_row) * 30 * k
        for q in range(4):
            a = int(rng.integers(-2, 3))
            p.line([(u + q * 8 * k + a, v), (u + q * 8 * k, v + 20 * k)], c, 3)
        p.line([(u - 5 * k, v + 15 * k), (u + 31 * k, v + 4 * k)], c, 3)
    return p


def pillar(h=76, c=(206, 200, 190)):
    """Somebody could hide behind it."""
    p = Pic(48, h)
    p.box(9, 10, 38, h - 11, c)
    for x in (15, 21, 27, 33):
        p.d.line([(x, 14), (x, h - 14)], fill=shade(c, 0.84), width=2)
    p.box(3, 0, 44, 10, shade(c, 1.2)).box(3, h - 11, 44, h - 1, shade(c, 0.86))
    return p


# ------------------------------------------ Michal's bedroom: "He is sick"

MICHAL = (60, 40, 36)                       # her hair


def starry(w, h, c=(84, 78, 140), seed=9):
    """Wallpaper for the night."""
    p = Pic(w, h)
    p.d.rectangle([0, 0, w, h], fill=c)
    for y in range(0, h, 40):
        for x in range((y // 40 % 2) * 32, w, 64):
            p.poly(star_points(x + 16, y + 18, 4, 2, 4), (126, 118, 186), None)
    return p


def facade(w, h):
    """The palace from outside: cut stones, some windows still lit."""
    c = (208, 194, 176)
    p = Pic(w, h)
    rng = np.random.default_rng(6)
    for r in range(h // 24 + 1):
        for q in range(-1, w // 48 + 1):
            x = q * 48 + (24 if r % 2 else 0)
            p.d.rectangle([x, r * 24, x + 47, r * 24 + 23], fill=shade(c, 1 + 0.05 * (2 * rng.random() - 1)), outline=shade(c, 0.84))
    return p


def lit_window(w=56, h=78, on=True, shadow=None):
    p = Pic(w, h)
    f = (238, 228, 208)
    p.d.pieslice([0, 0, w - 1, w - 1], 180, 360, fill=f, outline=BLACK)
    p.box(0, w / 2, w - 1, h - 8, f)
    p.d.rectangle([1, w / 2 - 2, w - 2, w / 2 + 3], fill=f)
    c = (255, 226, 130) if on else (92, 96, 150)
    p.d.pieslice([6, 6, w - 7, w - 7], 180, 360, fill=c, outline=BLACK)
    p.box(6, w / 2, w - 7, h - 8, c)
    p.d.rectangle([7, w / 2 - 2, w - 8, w / 2 + 3], fill=c)
    if shadow:                              # somebody is up
        x = w / 2
        p.d.ellipse([x - 8, h - 50, x + 8, h - 34], fill=shade(c, 0.45))
        p.d.polygon([(x - 13, h - 9), (x - 9, h - 34), (x + 9, h - 34), (x + 13, h - 9)], fill=shade(c, 0.45))
        if shadow == "crown":
            p.d.polygon([(x - 8, h - 46), (x - 9, h - 56), (x - 3, h - 50), (x, h - 58), (x + 3, h - 50), (x + 9, h - 56), (x + 8, h - 46)], fill=shade(c, 0.45))
    p.box(w / 2 - 2, 6, w / 2 + 1, h - 8, f).box(6, h * 0.56, w - 7, h * 0.56 + 3, f)
    p.box(-1, h - 9, w, h - 1, shade(f, 0.86))
    return p


def ivy(w, h, seed=6, n=30):
    p = Pic(w, h)
    rng = np.random.default_rng(seed)
    for _ in range(n):
        u = w / 2 + (rng.random() - 0.5) * w * 0.84
        v = rng.random() * (h - 8 - abs(u - w / 2) * 1.1)
        p.disc(u, max(4, v), 4, ((84, 146, 84), (104, 168, 96), (70, 128, 76))[int(rng.integers(0, 3))], (50, 92, 58))
    return p


def michal(i=0, pulls=True):
    """She holds the curtain's cord, up to the left; her arm gets tired."""
    p = Pic(118, 142)
    b = i % 2
    x = 74
    ground(p, x, 135, 24, 4)
    c = (170, 140, 220)
    body(p, x, 74, 130, 13, 22, c, belt=GOLD, feet=(120, 80, 150))
    p.poly([(x - 7, 74), (x + 7, 74), (x, 84)], WHITE)
    for u in range(-16, 20, 11):
        p.poly(star_points(x + u, 120, 4, 2, 5), GOLD, None)
    if pulls:
        head(p, x - 1, 60 + b, 12, SKIN, "wide" if b else "cross", -2, "grin" if b else "flat", hair=(MICHAL, "long"), blush=True)
        for s, o in ((-1, 0), (1, 6)):
            rope(p, [(x + s * 12, 80), (x - 22 + s * 4, 72 + b + o), (x - 34, 56 + 2 * b + o)], shade(c, 0.86), 6)
        p.line([(x - 34, 60 + 2 * b), (6, 6)], BLACK, 5).line([(x - 34, 60 + 2 * b), (6, 6)], GOLD, 3)
        p.disc(x - 34, 55 + 2 * b, 4, SKIN).disc(x - 34, 62 + 2 * b, 4, SKIN)
        p.line([(x - 34, 64 + 2 * b), (x - 36, 84)], GOLD, 3).disc(x - 36, 86, 4, (206, 60, 90))
        for u, v in ((17, 48), (22, 60), (12, 42)):
            if (u + b) % 2:
                p.d.polygon([(x + u, v - 5), (x + u + 3, v + 2), (x + u - 3, v + 2)], fill=(150, 210, 250), outline=BLACK)
    else:
        head(p, x, 60, 12, SKIN, "shut" if b else "dots", -2, "smile", hair=(MICHAL, "long"), blush=True)
        l = curve((6, 6), (20, 60), (28, 84), 10)
        p.line(l, BLACK, 5).line(l, GOLD, 3).disc(28, 87, 4, (206, 60, 90))
        rope(p, [(x - 12, 80), (x - 18, 96), (x - 4, 100)], shade(c, 0.86), 6)
        rope(p, [(x + 12, 80), (x + 18, 94), (x + 2, 98 - 3 * b)], shade(c, 0.86), 6)
        p.disc(x + 1, 97 - 3 * b, 4, SKIN)
    p.d.arc([x - 13, 48, x + 12, 70], 200, 340, fill=GOLD, width=3)
    return p


def teraphim():
    """The household god that she really put into the bed (1 Samuel 19:13). Nobody asked him this time."""
    p = Pic(78, 92)
    c = (206, 176, 122)
    x = 39
    ground(p, x, 87, 30, 4)
    p.poly([(12, 88), (66, 88), (60, 76), (18, 76)], shade(c, 0.72))
    p.poly([(20, 77), (58, 77), (62, 46), (16, 46)], c)
    for s in (-1, 1):                       # his arms are folded
        rope(p, [(x + s * 22, 52), (x + s * 24, 64), (x - s * 6, 62)], shade(c, 0.88), 8)
    p.d.rounded_rectangle([x - 21, 8, x + 21, 50], 10, fill=c, outline=BLACK)
    p.poly([(x - 21, 14), (x - 12, 2), (x + 12, 2), (x + 21, 14)], shade(c, 0.78))
    for s in (-1, 1):
        p.oval(x + s * 10 - 7, 20, x + s * 10 + 7, 33, WHITE)
        p.d.ellipse([x + s * 10 - 4, 23, x + s * 10 + 2, 30], fill=BLACK)
        p.line([(x + s * 3, 21), (x + s * 18, 15)], BLACK, 4)
        p.disc(x + s * 23, 28, 5, shade(c, 0.86))
    p.poly([(x - 4, 28), (x + 4, 28), (x + 6, 38), (x - 6, 38)], shade(c, 0.82))
    p.d.arc([x - 10, 41, x + 10, 52], 200, 340, fill=BLACK, width=3)
    return p


def guarded_door(w=76, h=92):
    """Michal's door. In the keyhole: an eye (put in by the game)."""
    p = Pic(w, h)
    c = (150, 98, 58)
    p.d.rounded_rectangle([0, 0, w - 1, h + 20], 26, fill=(206, 190, 170), outline=BLACK)
    p.d.rounded_rectangle([7, 8, w - 8, h + 20], 21, fill=c, outline=BLACK)
    for x in range(20, w - 10, 12):
        p.d.line([(x, 12), (x, h)], fill=shade(c, 0.76), width=2)
    for y in (26, h - 16):
        p.box(7, y, w - 8, y + 6, IRON)
    m = w / 2
    p.d.rounded_rectangle([m - 21, 32, m + 21, 74], 8, fill=(222, 168, 62), outline=BLACK)
    p.d.ellipse([m - 14, 36, m + 14, 62], fill=BLACK)
    p.poly([(m - 6, 58), (m + 6, 58), (m + 9, 71), (m - 9, 71)], BLACK)
    return p


def where_is_he():
    """What the guard at the door wants to know. (Once somebody lies in the bed, another sign hangs over this one.)"""
    return board(["WHERE IS HE?"], (150, 40, 40), k=2, pad=5)


def spying_eye(i=0, content=False):
    """He sees somebody lying there: good. He sees nobody: not so good."""
    p = Pic(30, 28)
    b = i % 4
    if b == 3:
        p.d.arc([4, 6, 25, 22], 10, 170, fill=(236, 200, 160), width=3)
        return p
    p.d.ellipse([3, 4, 26, 23], fill=WHITE)
    k = (-4, 0, 4)[b] if not content else 0
    c = (90, 170, 90) if content else (170, 90, 60)
    p.d.ellipse([9 + k, 7, 21 + k, 20], fill=c)
    p.d.ellipse([12 + k, 10, 18 + k, 17], fill=BLACK)
    if content:
        p.d.pieslice([2, 1, 27, 22], 180, 360, fill=(236, 200, 160))
    return p


def stretcher_men(i=0):
    """Bring him to me in the bed, that I may kill him (1 Samuel 19:15)."""
    p = Pic(190, 92)
    b = i % 2
    for x, c in ((30, RED), (158, (70, 110, 190))):
        d = b if x < 90 else 1 - b
        ground(p, x, 87, 18, 4)
        for k in (-1, 1):
            p.oval(x + k * 7 - 6, 78 - 2 * (d if k > 0 else 0), x + k * 7 + 6, 87 - 2 * (d if k > 0 else 0), (90, 62, 48))
        body(p, x, 44, 80, 12, 14, c, belt=GOLD, feet=None)
        head(p, x, 32 + d, 11, SKIN, "dots", 2 if x < 90 else -2, "flat")
        hat(p, x, 32 + d, 11, "helmet", c)
    p.line([(18, 64), (172, 64)], BLACK, 7).line([(18, 64), (172, 64)], WOOD, 5)
    p.poly([(52, 58), (138, 58), (134, 70), (56, 70)], (240, 236, 226))
    p.d.rounded_rectangle([56, 46, 84, 60], 6, fill=WHITE, outline=BLACK)
    for x, s, c in ((30, 1, RED), (158, -1, (70, 110, 190))):
        for u in (-10, 10):
            rope(p, [(x + u, 50), (x + u + 3 * s, 62)], shade(c, 0.86), 6)
            p.disc(x + u + 3 * s, 64, 4, SKIN)
    return p


def goat(i=0):
    """The wig had to come from somewhere (goats' hair: 1 Samuel 19:13)."""
    p = Pic(112, 96)
    b = i % 2
    c, d = (150, 104, 70), (240, 206, 186)
    ground(p, 56, 90, 40, 5)
    for x in (32, 44, 72, 84):
        p.box(x - 4, 62, x + 4, 88, shade(c, 0.8)).box(x - 5, 84, x + 5, 90, (60, 50, 50))
    p.oval(18, 34, 96, 74, d)                                             # shorn
    for u, v, r in ((26, 40, 9), (24, 52, 9), (34, 34, 8), (30, 64, 8)):    # but for the front
        p.disc(u, v, r, c)
    p.d.ellipse([20, 34, 42, 68], fill=c)
    p.poly([(94, 42), (106, 34), (102, 50)], c)
    for u, v in ((58, 46), (72, 54), (62, 62), (82, 48)):
        p.line([(u, v), (u + 3, v + 4)], (200, 160, 140), 2)
    p.box(62, 40, 74, 46, (250, 244, 230)).line([(66, 40), (66, 46)], (220, 200, 190)).line([(70, 40), (70, 46)], (220, 200, 190))      # a plaster
    for k in (-1, 1):
        rope(p, curve((26 + k * 7, 16), (26 + k * 9, 2), (26 + k * 18, 6), 6), (226, 214, 190), 5)
    p.poly([(12, 26), (17, 14), (36, 14), (41, 26), (33, 50), (20, 50)], c)
    for k in (-1, 1):
        p.poly([(26 + k * 13, 20), (26 + k * 26, 22), (26 + k * 24, 30), (26 + k * 13, 28)], shade(c, 0.86))
    p.oval(17, 36 + b, 36, 52 + b, shade(c, 1.4))
    eyes(p, 26, 26, "angry", 0, 7)
    for k in (-3, 4):
        p.dot(26 + k, 42 + b, BLACK)
    p.d.arc([20, 46 + b, 33, 54 + b], 200, 340, fill=BLACK)
    p.poly([(22, 52 + b), (31, 52 + b), (27, 64 + b)], WHITE)
    p.line([(33, 48 + b), (44, 45 - b)], STRAW, 3)
    return p


def wig(k=1.0):
    """Goats' hair, as David wears it. From above, facing up."""
    p = Pic(44, 44)
    c = (160, 108, 66)
    q = Pic(44, 44)
    for a in range(0, 360, 36):
        t = math.radians(a)
        q.d.ellipse([22 + 11 * math.cos(t) - 8, 23 + 11 * math.sin(t) - 8, 22 + 11 * math.cos(t) + 8, 23 + 11 * math.sin(t) + 8], fill=c)
    q.d.ellipse([10, 11, 34, 35], fill=c)
    p.paste(q.outline(), 0, 0)
    for a in range(0, 360, 45):
        t = math.radians(a)
        p.d.arc([22 + 9 * math.cos(t) - 6, 23 + 9 * math.sin(t) - 6, 22 + 9 * math.cos(t) + 6, 23 + 9 * math.sin(t) + 6], a, a + 150, fill=shade(c, 0.7), width=2)
    return p


def medicines(w, h):
    """For the sick man: oil, honey, and something that is green."""
    p = Pic(w, h)
    p.box(0, h - 30, w - 1, h - 1, (110, 84, 140))
    for x in range(-2, w, 26):
        p.d.chord([x, h - 24, x + 26, h - 2], 0, 180, fill=(128, 100, 160), outline=(90, 66, 118))
    p.box(0, 0, w - 1, 16, (150, 122, 184)).box(0, 14, w - 1, h - 26, (246, 242, 252))
    p.d.rectangle([4, 18, w - 5, h - 30], outline=(214, 204, 234), width=2)
    y = h - 34
    for x, c, k, hh in ((26, (120, 190, 110), 9, 34), (52, (222, 140, 72), 11, 26), (80, (110, 160, 220), 8, 40), (w - 34, (214, 90, 100), 10, 30)):
        p.d.ellipse([x - k - 2, y - 4, x + k + 2, y + 4], fill=(222, 214, 236))
        p.d.rounded_rectangle([x - k, y - hh, x + k, y], 5, fill=c, outline=BLACK)
        p.box(x - k * 0.5, y - hh - 8, x + k * 0.5, y - hh, shade(c, 0.8)).box(x - k * 0.7, y - hh - 12, x + k * 0.7, y - hh - 7, WOOD)
        p.d.rectangle([x - k + 3, y - hh * 0.62, x + k - 3, y - hh * 0.24], fill=WHITE)
        p.line([(x - k + 3, y - hh + 5), (x - k + 3, y - hh * 0.7)], shade(c, 1.5), 2)
    p.oval(108, y - 22, 156, y + 4, (206, 214, 232)).oval(114, y - 19, 150, y - 4, (236, 190, 110))                       # chicken soup
    p.line([(140, y - 12), (162, y - 32)], BLACK, 6).line([(140, y - 12), (162, y - 32)], STEEL, 4)
    p.oval(168, y - 26, 192, y + 2, (150, 200, 236)).box(174, y - 32, 186, y - 24, (206, 158, 66))                          # an ice bag
    return p


def dear_david():
    p = frame(70, 70, (222, 206, 246), (222, 168, 62))
    q = Pic(70, 70)
    david(q, 35, 40, 15, "glad", "smile")
    p.im.alpha_composite(q.im.crop((4, 4, 66, 66)), (4, 4))
    p.d = ImageDraw.Draw(p.im)
    heart(p, 57, 14, 8)
    heart(p, 14, 56, 6)
    return p


def quilt(w, h, c=(176, 198, 244)):
    p = Pic(w, h)
    for y in range(0, h, 24):
        for x in range(0, w, 24):
            p.d.rectangle([x, y, x + 23, y + 23], fill=c if (x + y) // 24 % 2 else shade(c, 1.35))
            p.poly(star_points(x + 12, y + 12, 5, 2, 6), shade(c, 0.86), None)
    return p


def curtain_post():
    """One of the posts of that gate, dark (the game puts the lit one over it)."""
    import sprites as shared
    return shared.post(COLORS["blue"], 0)


def bed_curtain(down=True):
    """The gate at the foot of the bed: a curtain as blue as its button. While Michal pulls the cord it hangs in folds under
    its rod; when she lets go it falls."""
    p = Pic(58, 78)
    c = COLORS["blue"]
    if down:
        p.d.rectangle([5, 6, 52, 66], fill=c)
        for k in range(6):                  # folds
            x = 5 + 8 * k
            p.d.rectangle([x, 6, x + 3, 66], fill=shade(c, 0.74))
            p.d.line([(x + 5, 10), (x + 5, 60)], fill=shade(c, 1.4))
        for k in range(6):                  # the hem swings
            p.d.pieslice([4 + 8 * k, 60, 13 + 8 * k, 73], 0, 180, fill=GOLD, outline=BLACK)
        p.d.rectangle([5, 60, 52, 66], fill=GOLD)
        p.line([(5, 59), (52, 59)], BLACK).line([(4, 6), (4, 66)], BLACK).line([(53, 6), (53, 66)], BLACK)
        p.poly(star_points(29, 34, 10, 5, 6), GOLD)
    else:
        for k in range(3):
            x = 4 + 17 * k
            p.d.pieslice([x, -12, x + 16, 25], 0, 180, fill=GOLD, outline=BLACK)
            p.d.pieslice([x, -12, x + 16, 20], 0, 180, fill=c, outline=BLACK)
            p.d.arc([x + 4, -8, x + 12, 13], 20, 160, fill=shade(c, 0.7), width=2)
        p.d.rectangle([0, 0, 57, 5], fill=(0, 0, 0, 0))
    p.box(1, 2, 56, 7, GOLD).disc(2, 4, 4, (255, 236, 150)).disc(55, 4, 4, (255, 236, 150))
    return p


def bed_from_above(w, h):
    """Four posts and a canopy pushed back: the lane in the middle is where somebody lies."""
    p = Pic(w, h)
    wood = (150, 98, 58)
    p.box(0, 0, w - 1, h - 1, (196, 54, 92))
    for x in range(10, w - 8, 22):
        for y in (9, h - 10):
            p.poly(star_points(x, y, 6, 3, 6), GOLD, None)
    p.box(0, 0, 17, h - 1, wood).box(3, 6, 13, h - 7, shade(wood, 1.25))
    for x, y in ((8, 7), (w - 9, 7), (8, h - 8), (w - 9, h - 8)):
        p.disc(x, y, 8, (222, 168, 62)).disc(x, y, 4, (255, 236, 150))
    return p


def sheet_end():
    """The last corner lies in the grass."""
    p = Pic(156, 44)
    c = (250, 214, 222)
    p.poly([(14, 0), (142, 0), (150, 20), (128, 34), (104, 26), (84, 42), (58, 28), (36, 38), (6, 22)], c)
    for l in (((40, 4), (44, 30)), ((78, 4), (82, 34)), ((112, 4), (112, 26))):
        p.line(l, shade(c, 0.88), 2)
    return p


def sheets(w, h, n):
    """All she had, knotted together: down from the window."""
    p = Pic(w, h)
    cols = (WHITE, (190, 216, 244), (250, 214, 222), (252, 240, 196))
    s = h / n
    for k in range(n):
        y0, y1 = k * s, (k + 1) * s
        c = cols[k % 4]
        a, b = 12 + 4 * (k % 2), w - 12 - 5 * ((k + 1) % 2)
        p.poly([(a + 16, y0 - 4), (b - 16, y0 - 4), (b, (y0 + y1) / 2), (b - 14, y1 + 4), (a + 14, y1 + 4), (a, (y0 + y1) / 2)], c)
        for u in (0.25, 0.5, 0.75):
            x = a + (b - a) * u
            p.line(curve((x + 4, y0 + 6), (x - 6 + 12 * u, (y0 + y1) / 2), (x, y1 - 6), 6), shade(c, 0.88), 2)
        if k % 2:
            for u in range(int(a) + 22, int(b) - 18, 24):
                p.d.ellipse([u - 3, (y0 + y1) / 2 - 3, u + 3, (y0 + y1) / 2 + 3], fill=shade(c, 0.86))
        if k:
            for x in (a + 12, w / 2, b - 12):
                p.oval(x - 12, y0 - 8, x + 12, y0 + 8, shade(c, 0.96)).line([(x - 6, y0 - 4), (x + 6, y0 + 4)], shade(c, 0.72), 2)
    return p


# -------------------------------------------------- on the walls along the ways

def donkey(i=None):
    """As on the poster; found again ([i]: a moment of it) it chews, and one ear always listens."""
    p = Pic(82, 80)
    c = (150, 140, 138)
    x = 41
    b = 0 if i is None else i % 2
    for s in (-1, 1):
        o = 10 if b and s > 0 else 0
        p.poly([(x + s * 8, 26), (x + s * 22 + o, 2 + o), (x + s * 20 + o // 3, 28)], c).poly([(x + s * 11, 24), (x + s * 19 + o, 9 + o * 0.9), (x + s * 17, 26)], (226, 180, 180), None)
    p.poly([(x - 17, 24), (x + 17, 24), (x + 13, 54), (x + 11, 74), (x - 11, 74), (x - 13, 54)], c)
    p.d.rounded_rectangle([x - 17, 52, x + 17, 79], 12, fill=(226, 220, 212), outline=BLACK)
    p.poly([(x - 7, 24), (x, 10), (x + 7, 24), (x + 3, 36), (x - 3, 36)], (90, 80, 82))
    eyes(p, x, 40, "wide", 2 if i is None else (-2, 2)[b], 9)
    for s in (-1, 1):
        p.oval(x + s * 7 - 2, 62, x + s * 7 + 2, 67, BLACK)
    if i is None:
        p.d.arc([x - 8, 64, x + 8, 75], 20, 160, fill=BLACK, width=2)
    else:
        p.line([(x - 8, 71 + b), (x, 74 - b), (x + 8, 71 + b)], BLACK, 2)
        p.line([(x + 5, 72), (x + 21, 68 + 5 * b)], BLACK, 5).line([(x + 5, 72), (x + 21, 68 + 5 * b)], STRAW, 3)
    return p


def lost_donkeys():
    """How it all began (1 Samuel 9:3)."""
    p = Pic(150, 118)
    p.box(0, 0, 149, 117, (250, 236, 200))
    for u, v in ((8, 8), (141, 8)):
        p.disc(u, v, 4, (190, 60, 60))
    write(p, 75, 8, "LOST", (150, 40, 40), 3, True)
    for k, x in enumerate((30, 75, 120)):
        q = donkey().im.resize((49, 48), Image.NEAREST)
        p.im.alpha_composite(q, (x - 24, 32 + (k % 2) * 3))
    p.d = ImageDraw.Draw(p.im)
    write(p, 75, 88, "CALL KISH", (60, 50, 50), 2, True)
    for k in range(6):                      # strips to tear off; one is gone
        x = 10 + k * 22
        if k != 2:
            p.d.rectangle([x, 106, x + 20, 116], fill=(240, 224, 184), outline=(190, 170, 130))
    return p


def hit_song():
    """What the women sang (1 Samuel 18:7), and what the king has to say to the second line."""
    p = Pic(238, 84)
    p.box(0, 0, 237, 83, (222, 168, 62)).box(5, 5, 232, 78, (52, 74, 66))
    write(p, 16, 14, "SAUL", WHITE, 3)
    write(p, 108, 14, "1000", WHITE, 3)
    write(p, 16, 47, "DAVID", (250, 220, 120), 3)
    write(p, 108, 47, "10000", (250, 220, 120), 3)
    write(p, 196, 30, "NO!", (255, 110, 90), 2, rng=2)
    p.line(curve((190, 50), (206, 58), (228, 46), 6), (255, 110, 90), 3)
    return p


def big_portrait(kind, w=74, h=88):
    """The court painter has grown up with the king."""
    p = frame(w, h, {"harp": (214, 226, 206), "bath": (190, 226, 236), "hero": (246, 214, 170), "cat": (226, 206, 236)}[kind], (222, 168, 62))
    q = Pic(w, h)
    x = w / 2
    if kind == "hero":                      # standing on a very small lion
        q.poly([(x - 26, h - 26), (x - 14, 46), (x + 14, 46), (x + 26, h - 26)], (176, 44, 74))
        saul(q, x, 34, 13, "glad", "grin")
        q.oval(x - 24, h - 28, x + 24, h - 8, (226, 170, 80))
        for a in range(0, 360, 45):
            q.disc(x + 18 + 9 * math.cos(math.radians(a)), h - 20 + 9 * math.sin(math.radians(a)), 5, (190, 110, 50), None)
        q.disc(x + 18, h - 20, 8, (240, 200, 110))
        eyes(q, x + 18, h - 21, "cross", 0, 3)
    elif kind == "harp":                    # he can't play, and everybody has to say he can
        saul(q, x - 8, 34, 13, "shut", "sing")
        q.poly([(x - 30, h), (x - 24, 50), (x + 6, 50), (x + 14, h)], (120, 60, 130))
        q.poly([(x + 6, 74), (x + 10, 36), (x + 30, 44), (x + 24, 78)], None, (150, 100, 40))
        for k in range(4):
            q.line([(x + 13 + 4 * k, 40 + k), (x + 9 + 4 * k, 74 + k)], (120, 120, 130))
    elif kind == "bath":
        q.oval(x - 32, 48, x + 32, h - 2, WHITE)
        q.poly([(x - 32, 60), (x + 32, 60), (x + 26, h), (x - 26, h)], (240, 240, 246))
        saul(q, x, 38, 13, "glad", "smile")
        for u, r in ((-22, 8), (-10, 7), (4, 8), (16, 7), (25, 6)):
            q.disc(x + u, 60, r, WHITE, (150, 200, 220))
    else:
        q.poly([(x - 28, h), (x - 20, 54), (x + 20, 54), (x + 28, h)], (70, 110, 190))
        saul(q, x, 38, 13, "wide", "flat", -3)
        put(q, bed_cat(0, True), x + 14, h - 4)
    p.im.alpha_composite(q.im.crop((5, 5, w - 5, h - 5)), (5, 5))
    p.d = ImageDraw.Draw(p.im)
    p.d.rectangle([4, 4, w - 5, h - 5], outline=BLACK)
    return p


def prophets(w=92, h=66):
    """The annual picture of the company of the prophets. Is Saul also among them?"""
    p = frame(w, h, (214, 226, 206), (222, 168, 62))
    q = Pic(w, h)
    q.d.rectangle([0, h - 20, w, h], fill=(150, 190, 120))
    cols = ((190, 110, 70), (110, 130, 180), (170, 150, 90), (120, 150, 110))
    hairs = ((110, 70, 40), (226, 226, 222), (60, 44, 40), (170, 110, 60))
    def singer(x, y, c, hair, crown=False):
        q.poly([(x - 11, h), (x - 9, y + 8), (x + 9, y + 8), (x + 11, h)], c)
        head(q, x, y, 9, (222, 184, 135), "shut", 0, "sing", hair=(hair, "sides" if crown else "cap"), beard=(hair, "full"), nose=False)
        if crown:
            hat(q, x, y + 1, 9, "crown")
    for x, k in ((24, 0), (46, None), (68, 1)):
        singer(x, 24, (128, 66, 160) if k is None else cols[k], GREY if k is None else hairs[k], k is None)
    for x, k in ((14, 2), (36, 3), (57, 0), (78, 2)):
        singer(x, 42, cols[k], hairs[(k + 1) % 4])
    p.im.alpha_composite(q.im.crop((5, 5, w - 5, h - 5)), (5, 5))
    p.d = ImageDraw.Draw(p.im)
    p.d.rectangle([4, 4, w - 5, h - 5], outline=BLACK)
    return p


def banner(c=(206, 60, 74), h=88, w=44):
    p = Pic(w, h)
    p.box(0, 0, w - 1, 6, (222, 168, 62))
    p.poly([(3, 6), (w - 4, 6), (w - 4, h - 2), (w / 2, h - 16), (3, h - 2)], c)
    x, y = w / 2, h * 0.42
    p.poly([(x - 12, y + 11), (x - 14, y - 7), (x - 6, y + 1), (x, y - 11), (x + 6, y + 1), (x + 14, y - 7), (x + 12, y + 11)], GOLD)
    p.line([(8, 12), (8, h - 14)], shade(c, 1.3), 2)
    return p


# ------------------------------------------------------------- the guards' yard

def straw_david(kind=0, w=96, h=116):
    """What the guards practise on. Not one spear is in it."""
    p = Pic(w, h)
    b = h - 96
    p.d.rounded_rectangle([0, b + 2, w - 1, h - 1], 8, fill=(176, 134, 86), outline=BLACK)            # a sand box to stand in
    p.d.rounded_rectangle([0, b + 2, w - 1, h - 9], 8, fill=(222, 186, 130), outline=BLACK)
    for x, y in ((16, 24), (74, 30), (22, 70), (80, 66), (48, 78)):
        p.d.ellipse([x - 6, b + y - 2, x + 6, b + y + 2], fill=(200, 160, 106))
    if kind < 2:
        x = w / 2
        p.d.ellipse([x - 22, h - 26, x + 22, h - 14], fill=(190, 150, 98))
        p.box(x - 4, 52, x + 4, h - 20, DARKWOOD)
        p.box(x - 36, 50, x + 36, 57, DARKWOOD)
        s = (236, 206, 116)
        p.poly([(x - 14, 46), (x + 14, 46), (x + 17, 84), (x - 17, 84)], s if kind else (110, 160, 210))
        for u in (-34, 34):                 # straw hands
            for a in (-6, 0, 6):
                p.line([(x + u, 53), (x + u * 1.18, 53 + a)], (206, 166, 80), 3)
        for u in (-12, -4, 4, 12):
            p.line([(x + u, 84), (x + u * 1.2, 92)], (206, 166, 80), 3)
        if kind:                            # points for a hit: nobody has needed the numbers yet
            for r, c in ((14, WHITE), (9, RED), (4, WHITE)):
                p.disc(x, 66, r, c)
        else:
            p.box(x - 16, 72, x + 16, 77, (240, 220, 120))
        p.disc(x, 30, 16, s)
        for k in range(9):                  # hair of orange wool
            a = math.pi + k * math.pi / 8
            p.disc(x + 15 * math.cos(a), 28 + 15 * math.sin(a), 6, ORANGE)
        p.d.chord([x - 14, 14, x + 14, 44], 195, 345, fill=ORANGE)
        for u in (-6, 6):
            p.line([(x + u - 3, 27), (x + u + 3, 33)], BLACK, 2).line([(x + u - 3, 33), (x + u + 3, 27)], BLACK, 2)
        p.d.arc([x - 8, 31, x + 8, 42], 10, 170, fill=BLACK, width=2)
        for u, v, a in ((12, b + 34, 24), (84, b + 40, -20), (18, b + 80, 160), (78, b + 84, 200)):
            put(p, stuck(180 + a, 46), u, v + 12)
    elif kind == 2:                         # bales, and who thinks nobody will look behind them
        for x, y, ww in ((4, b + 40, 58), (40, b + 48, 52), (16, b + 14, 60)):
            p.box(x, y, x + ww, y + 34, STRAW)
            for u in range(int(x) + 6, int(x + ww) - 4, 7):
                p.line([(u, y + 5), (u + 3, y + 29)], (206, 166, 80))
            for q in (0.28, 0.72):
                p.box(x + ww * q - 2, y, x + ww * q + 2, y + 34, (150, 98, 58))
        head(p, 48, b + 6, 11, SKIN, "wide", 2, "o", ears=False)
        hat(p, 48, b + 6, 11, "helmet", GREEN)
        p.box(17, b + 14, 75, b + 24, STRAW)
        for u in range(22, 72, 7):
            p.line([(u, b + 16), (u + 2, b + 23)], (206, 166, 80))
        put(p, stuck(196, 46), 70, b + 90)
    else:                                   # the next hundred
        put(p, barrel_of_spears(9), 34, h - 14)
        put(p, barrel_of_spears(7), 66, h - 8)
    return p


def recruit():
    """The kitchen's chicken again: the only one in the squad who is wide awake. It hopes that nobody counts."""
    p = Pic(64, 96)
    x = 30
    ground(p, x, 90, 20)
    for k in (-1, 1):
        p.line([(x + k * 6, 74), (x + k * 7, 88), (x + k * 12, 89)], BLACK, 5).line([(x + k * 6, 74), (x + k * 7, 88), (x + k * 12, 89)], (240, 150, 50), 3)
    p.poly([(x - 14, 60), (x - 27, 44), (x - 18, 46), (x - 20, 36), (x - 8, 50)], WHITE)
    p.oval(x - 18, 44, x + 17, 80, WHITE)
    p.poly([(x - 9, 56), (x - 7, 28), (x + 9, 28), (x + 11, 56)], WHITE)
    p.d.rectangle([x - 8, 46, x + 10, 60], fill=WHITE)
    p.d.chord([x - 17, 50, x + 5, 74], 10, 190, fill=(236, 236, 230), outline=BLACK)
    p.disc(x + 1, 32, 11, WHITE)
    hat(p, x + 1, 27, 11, "helmet", RED)
    for u in (-5, 5):
        p.oval(x + u - 3, 27, x + u + 4, 36, WHITE).d.rectangle([x + u, 31, x + u + 1, 34], fill=BLACK)
    p.poly([(x - 4, 37), (x + 6, 37), (x + 1, 44)], (246, 180, 60))
    p.oval(x - 2, 43, x + 4, 52, RED)
    spear(p, x + 22, 6, 90)
    p.poly([(x + 14, 56), (x + 26, 52), (x + 26, 60), (x + 15, 66)], WHITE)               # a wing holds it
    return p


def pecking(i=0):
    """And once more, among the crumbs of the mill."""
    p = Pic(66, 52)
    b = i % 2
    ground(p, 30, 47, 22, 4)
    for x in (26, 34):
        p.line([(x, 36), (x, 46), (x + 6, 47)], BLACK, 5).line([(x, 36), (x, 46), (x + 6, 47)], (240, 150, 50), 3)
    p.poly([(14, 26), (2, 8), (12, 11), (11, 1), (24, 16)], WHITE)
    p.oval(9, 12, 46, 40, WHITE)
    hx, hy = (56, 38) if b else (54, 12)
    p.poly([(34, 18), (hx - 6, hy - 6), (hx + 4, hy + 4), (44, 34)], WHITE).disc(hx - 1, hy, 8, WHITE)
    p.d.polygon([(33, 20), (hx - 6, hy - 3), (hx, hy + 5), (42, 33)], fill=WHITE)
    p.poly([(hx - 7, hy - 6), (hx - 6, hy - 14), (hx - 1, hy - 10), (hx + 2, hy - 14), (hx + 5, hy - 6)], RED)
    if b:
        p.poly([(hx + 2, hy + 5), (hx + 8, hy + 2), (hx + 7, hy + 11)], (246, 180, 60))
    else:
        p.poly([(hx + 6, hy - 2), (hx + 12, hy + 1), (hx + 6, hy + 4)], (246, 180, 60))
    p.disc(hx + 2, hy - 2, 2, BLACK, None)
    p.d.chord([12, 14, 36, 36], 10, 190, fill=(236, 236, 230), outline=BLACK)
    return p


def fountain_bed(w=192, h=144):
    p = Pic(w, h)
    c = (206, 196, 182)
    p.d.rounded_rectangle([0, 6, w - 1, h - 1], 22, fill=shade(c, 0.72), outline=BLACK)
    p.d.rounded_rectangle([0, 0, w - 1, h - 11], 22, fill=c, outline=BLACK)
    p.d.rounded_rectangle([12, 11, w - 13, h - 23], 15, fill=(110, 184, 226), outline=BLACK)
    p.d.arc([13, 13, 60, 60], 180, 270, fill=(70, 146, 196), width=5)
    p.line([(34, 15), (w - 36, 15)], (70, 146, 196), 5)
    for x in range(20, w - 16, 24):
        p.d.line([(x, h - 21), (x, h - 12)], fill=shade(c, 0.8))
    rng = np.random.default_rng(3)
    for _ in range(10):                     # wishes: most of them the same one
        x, y = int(rng.integers(28, w - 28)), int(rng.integers(74, h - 34))
        p.d.ellipse([x - 4, y - 2, x + 4, y + 3], fill=GOLD, outline=(150, 110, 30))
    return p


def onlooker(who, w=78, h=78):
    """At a window over the yard."""
    p = Pic(w, h)
    f = (238, 228, 208)
    p.d.pieslice([0, 0, w - 1, w - 1], 180, 360, fill=f, outline=BLACK)
    p.box(0, w / 2, w - 1, h - 1, f)
    p.d.rectangle([1, w / 2 - 2, w - 2, w / 2 + 3], fill=f)
    dark = (96, 78, 106)
    p.d.pieslice([7, 7, w - 8, w - 8], 180, 360, fill=dark, outline=BLACK)
    p.box(7, w / 2, w - 8, h - 9, dark)
    p.d.rectangle([8, w / 2 - 2, w - 9, w / 2 + 3], fill=dark)
    q = Pic(w, h)
    x = w / 2
    if who == "tailor":                     # the king's trousers, let out once more
        head(q, x, 30, 11, SKIN, "wide", 0, "flat", hair=((206, 206, 200), "sides"), beard=((206, 206, 200), "tash"))
        q.poly([(10, 44), (w - 11, 44), (w - 13, h), (x + 7, h), (x, 58), (x - 7, h), (13, h)], (120, 60, 130)).box(9, 40, w - 10, 48, GOLD)
        q.disc(12, 44, 4, SKIN).disc(w - 13, 44, 4, SKIN)
    elif who == "general":
        q.im.alpha_composite(guest("general").im, (int(x - 35), 4))
    elif who == "queen":
        q.im.alpha_composite(guest("queen", 1).im, (int(x - 35), 4))
    elif who == "baby":
        q.im.alpha_composite(guest("baby", 1).im, (int(x - 35), 2))
    elif who == "money":                    # the treasurer, counting
        q.d.chord([2, h - 40, w - 3, h + 40], 180, 360, fill=(222, 158, 60), outline=BLACK)
        head(q, x, 32, 11, SKIN, "glad", 0, "grin", hair=((90, 80, 70), "sides"))
        for u, v in ((14, 56), (26, 50), (40, 47), (52, 50), (64, 57), (20, 64), (34, 60), (48, 60), (60, 66)):
            q.d.ellipse([u - 6, v - 4, u + 6, v + 4], fill=(246, 200, 96), outline=(150, 92, 30))
    elif who == "maid":                     # a carpet has to be beaten somewhere
        head(q, x, 30, 11, TAN, "glad", 0, "smile", hair=((60, 40, 36), "cap"))
        hat(q, x, 30, 11, "scarf", (210, 90, 100))
        q.box(12, 44, w - 13, h, (190, 60, 70)).box(17, 49, w - 18, h, None, GOLD)
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.pieslice([8, 8, w - 9, w - 9], 180, 360, fill=255)
    d.rectangle([8, w / 2, w - 9, h - 10], fill=255)
    p.im.paste(q.im, (0, 0), Image.composite(q.im.getchannel("A"), Image.new("L", (w, h), 0), m))
    p.d = ImageDraw.Draw(p.im)
    p.box(-1, h - 9, w, h - 1, shade(f, 0.86))
    return p


def sergeant(i=0):
    """He is the only one awake, and not to be overheard."""
    p = Pic(120, 104)
    b = i % 2
    x = 44
    ground(p, x, 98, 24, 4)
    body(p, x, 46, 92, 18, 21, (190, 50, 56), belt=GOLD)
    for k in (-1, 1):
        p.oval(x + k * 18 - 8, 44, x + k * 18 + 8, 54, GOLD)
    for k in range(4):
        p.disc(x - 9 + 6 * k, 60, 2, (GOLD, BLUE, WHITE, GREEN)[k])
    head(p, x, 31, 13, (240, 170, 140), "angry", 2, "sing" if b else "flat", beard=((70, 46, 36), "tash"))
    hat(p, x, 31, 13, "helmet", GOLD)
    rope(p, [(x - 17, 54), (x - 26, 66), (x - 14, 74)], (160, 40, 46), 7)
    rope(p, [(x + 17, 54), (x + 30, 50), (x + 38, 40)], (160, 40, 46), 7)
    p.disc(x + 39, 38, 4, (240, 170, 140))
    p.line([(x + 32, 48), (x + 48, 20)], BLACK, 5).line([(x + 32, 48), (x + 48, 20)], WOOD, 3)
    if b:
        p.d.rounded_rectangle([66, 1, 118, 24], 8, fill=WHITE, outline=BLACK)
        p.poly([(72, 22), (62, 32), (82, 23)], WHITE)
        p.d.line([(73, 23), (81, 23)], fill=WHITE, width=2)
        write(p, 92, 6, "HUP!", (150, 40, 40), 2, True)
    return p


def pennants(w, c1=RED, c2=GOLD, c3=BLUE):
    """On a string from wall to wall."""
    p = Pic(w, 34)
    l = curve((0, 4), (w / 2, 22), (w, 4), 40)
    p.line(l, BLACK, 2)
    n = max(3, int(w / 26))
    for k in range(n):
        t = (k + 0.5) / n
        x, y = w * t, 4 + 36 * t * (1 - t)
        p.poly([(x - 9, y), (x + 9, y), (x, y + 17)], (c1, c2, c3, WHITE)[k % 4])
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


def library_nook(w, h):
    """Books up to the ceiling, and somebody who sees to it that nobody enjoys them aloud."""
    p = Pic(w, h)
    p.im.paste(planks((w, h), (206, 170, 122), seed=4).im, (0, 0))
    p.d = ImageDraw.Draw(p.im)
    p.im.alpha_composite(shelf_wall(w, 104).im, (0, 0))
    p.d.line([(0, 104), (w, 104)], fill=BLACK, width=2)
    p.d.rectangle([0, 106, w, 113], fill=(168, 138, 98))
    p.box(18, 142, 126, 158, (196, 136, 84)).box(22, 158, 122, h - 8, (150, 96, 58))
    p.d.rectangle([32, 166, 112, h - 16], outline=(122, 78, 48), width=2)
    for k, (x, c) in enumerate(((158, 0), (162, 1), (157, 3), (161, 4), (158, 2))):          # what has come back
        p.box(x - 20, h - 22 - 9 * k, x + 20, h - 14 - 9 * k, BOOKS[c])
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


def tapestry(w=592, h=100):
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
        if u > w - 16:
            break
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


# ---------------------------------------------------------------- the treasury

def coin(i=0):
    """It goes into the pig."""
    p = Pic(24, 44)
    y = (2, 10, 18, 99)[i % 4]
    if y < 40:
        p.d.ellipse([2, y, 22, y + 20], fill=(236, 178, 66), outline=BLACK)
        p.d.rectangle([0, 37, 24, 44], fill=(0, 0, 0, 0))
    return p


def piggy():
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


def small_treasury(w, h):
    """What a king keeps for a rainy day."""
    p = room(w, h, (120, 70, 120), tiled((w, h), (196, 136, 130), (184, 122, 118), 32, (164, 104, 102)), 54, stripes=(130, 80, 130))
    for x in (34, w - 100, w - 40):
        p.box(x - 24, 34, x + 24, 39, WOOD)
        p.poly([(x - 12, 33), (x - 14, 14), (x - 5, 23), (x, 10), (x + 5, 23), (x + 14, 14), (x + 12, 33)], (236, 178, 66)).disc(x, 28, 2, RED, None)
    put(p, coins(150, 56, 5), w - 78, h - 12)
    put(p, coins(110, 40, 9), 40, h - 6)
    ground(p, w - 138, h - 14, 36, 5)
    put(p, chest((90, 110, 150)), w - 140, h - 12)
    put(p, piggy(), 124, 172)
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
    o = h - 115                             # so much more wall over their heads
    p = room(w, h, (232, 150, 132), tiled((w, h), (240, 214, 190), (230, 200, 176), 24, (212, 180, 156)), 58 + o, stripes=(238, 160, 142))
    # the number that is up: 3, and a clock (its hands run round)
    p.box(24, 8 + o // 2, 98, 44 + o // 2, (80, 56, 70)).box(28, 12 + o // 2, 94, 40 + o // 2, (40, 30, 46))
    digits(p, 55, 16 + o // 2, "3", (255, 120, 90), 4)
    for x in (445,):
        y = 27 + o // 2
        p.disc(x, y, 16, WHITE).disc(x, y, 13, None, (180, 170, 170))
        for k in range(12):
            t = k * math.pi / 6
            p.dot(x + 10 * math.cos(t), y + 10 * math.sin(t), BLACK)
    x0, x1 = 118, w - 16                    # a bench as long as the wait
    p.box(x0, 62 + o, x1, 70 + o, (150, 96, 58))
    for x in range(x0 + 8, x1, 60):
        p.box(x, 92 + o, x + 6, h - 8, (120, 76, 48))
    p.box(x0, 82 + o, x1, 92 + o, (176, 118, 68))
    n = len(crowd)
    for k, c in enumerate(crowd):
        if c:
            put(p, waiting(c[0], 0, c[1]), x0 + 32 + k * (x1 - x0 - 64) / (n - 1), h - 2)
    # the window: shut
    p.box(6, 52 + o, 104, h - 2, (170, 100, 90)).box(14, 60 + o, 96, 92 + o, (110, 60, 70))
    for y in range(64 + o, 92 + o, 6):
        p.d.line([(15, y), (95, y)], fill=(140, 84, 88), width=2)
    p.box(0, 92 + o, 110, 99 + o, (206, 140, 116))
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
    put(p, journey_map(284, 150), 162, 216)
    put(p, pawn(), 126, 192)
    put(p, globe(), 350, 150)
    for k, (x, y) in enumerate(((344, 200), (354, 208), (340, 214))):       # more maps, rolled up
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


def small_tailor(w, h):
    """One more metre, and the king fits into his cloak."""
    f = Pic(w, h)                           # a carpet with a pattern, darker than any way
    f.d.rectangle([0, 0, w, h], fill=(150, 116, 168))
    for y in range(0, h + 24, 24):
        for x in range((y // 24 % 2) * 24, w + 24, 48):
            f.d.polygon([(x - 8, y), (x, y - 8), (x + 8, y), (x, y + 8)], fill=(166, 132, 184))
    p = room(w, h, (214, 140, 176), f, 52, stripes=(222, 152, 186))
    for k, c in enumerate(((90, 150, 210), (240, 200, 90), (110, 180, 120), (200, 90, 90), (150, 110, 190))):      # bolts of cloth
        p.box(10, 8 + 7 * k, 74, 14 + 7 * k, c)
    for k, c in enumerate((RED, GOLD, BLUE, GREEN, PURPLE)):
        x = 100 + 26 * k
        p.box(x - 7, 14, x + 7, 34, c).box(x - 9, 11, x + 9, 15, WOOD).box(x - 9, 33, x + 9, 37, WOOD)
    put(p, dummy(), w - 82, h - 4)
    return p


# ------------------------------------------------------------------ the court

def baggage(w, h):
    """The box room. He has hidden here before: on the day they made him king (1 Samuel 10:22)."""
    p = room(w, h, (150, 122, 186), tiled((w, h), (222, 186, 160), (214, 176, 150), 24, (196, 156, 130)), 60, stripes=(160, 132, 196))
    q = board(["BAGGAGE"], (90, 60, 110), k=2, pad=5, edge=3)
    p.im.alpha_composite(q.im, (int((w - q.w) / 2), 12))
    p.d = ImageDraw.Draw(p.im)
    def trunk(x, y, tw, th, c, straps=True):
        p.d.rounded_rectangle([x, y - th, x + tw, y], 5, fill=c, outline=BLACK)
        p.line([(x + 2, y - th * 0.62), (x + tw - 2, y - th * 0.62)], BLACK).line([(x + 4, y - th + 3), (x + tw - 5, y - th + 3)], shade(c, 1.35), 2)
        if straps:
            for u in (0.22, 0.78):
                p.box(x + tw * u - 3, y - th, x + tw * u + 3, y, shade(c, 0.66))
        p.box(x + tw / 2 - 5, y - th * 0.62 - 3, x + tw / 2 + 5, y - th * 0.62 + 6, GOLD)
    trunk(5, 158, 62, 34, (110, 150, 190))
    trunk(62, 160, 48, 26, (190, 90, 90))
    put(p, sack((206, 180, 140)), 92, 136)
    trunk(3, h - 6, 74, 44, (176, 118, 68))
    put(p, sack(), 94, h - 4)
    for x, y in ((40, 176), (58, 138)):     # labels: Gibeah, Gibeah, Gibeah
        p.box(x - 9, y, x + 9, y + 9, CREAM).line([(x - 6, y + 4), (x + 5, y + 4)], (150, 60, 60))
    return p


def hiding(i=0):
    """Nobody can see him, he thinks. Cut off where the trunk in front of him begins."""
    p = Pic(54, 44)
    k = i % 4
    q = Pic(54, 80)
    y = (44, 26, 26, 26)[k]
    head(q, 27, y, 13, (222, 184, 135), "wide", (0, -2, 2, 0)[k], "flat", hair=(GREY, "sides"), beard=(GREY, "full"))
    hat(q, 27, y, 13, "crown")
    p.im.paste(q.im.crop((0, 0, 54, 34)), (0, 0))
    if k:
        for x in (13, 41):                  # and holds on to the edge
            p.oval(x - 5, 28, x + 5, 38, (222, 184, 135))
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


def newel(n=44):
    """The post at the turn of a staircase, from above, with a golden ball."""
    p = Pic(n, n)
    m = n / 2 - 0.5
    p.box(0, 0, n - 1, n - 1, (226, 210, 180)).box(5, 5, n - 6, n - 6, (240, 228, 204))
    p.disc(m, m, n * 0.3, (222, 168, 62)).disc(m - 4, m - 4, 4, (255, 236, 150), None)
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
    p = room(w, h, (110, 130, 180), tiled((w, h), (208, 194, 176), (192, 176, 158), 32, (172, 156, 140)), 56, stripes=(120, 140, 190))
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
    p = room(w, h, (120, 180, 170), tiled((w, h), (218, 230, 228), (184, 208, 204), 16, (168, 192, 188)), 60, stripes=(130, 190, 180))
    x, o = w // 2 - 6, 34
    p.d.pieslice([24, 8, 60, 44], 0, 360, fill=(170, 216, 250), outline=BLACK)             # a round window
    p.line([(42, 8), (42, 44)], BLACK, 3).line([(24, 26), (60, 26)], BLACK, 3)
    p.box(x - 20, 40 + o, x + 20, 72 + o, (246, 240, 226)).box(x - 24, 34 + o, x + 24, 42 + o, (222, 168, 62))
    p.d.pieslice([x - 26, 66 + o, x + 26, 132 + o], 0, 180, fill=(246, 240, 226), outline=BLACK)
    p.oval(x - 28, 84 + o, x + 28, 104 + o, (222, 168, 62))
    for k in range(9):                      # the paper has got away
        p.box(w - 34 - 8 * k, h - 46 + 5 * math.sin(k * 1.1), w - 24 - 8 * k, h - 36 + 5 * math.sin(k * 1.1), WHITE, (190, 190, 190))
    p.disc(w - 24, h - 52, 11, WHITE).disc(w - 24, h - 52, 4, (170, 130, 90))
    for k, c in enumerate(((250, 244, 226), (240, 226, 200), (250, 244, 226), (236, 220, 190))):      # and what he has read already
        p.box(12 + k % 2 * 3, h - 26 - 8 * k, 52 + k % 2 * 3, h - 19 - 8 * k, c)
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
    put(p, barrel_table(), 130, 216)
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
    """What moves (zone_palace.decorate puts it into the world), and what comes and goes with a riddle's colours."""
    s = {}

    def frames(name, make, n):
        for i in range(n):
            s[f"palace_{name}{i}"] = make(i)
    # the music room
    frames("flame", flame, 3)
    frames("candles", candles, 3)
    frames("cat", lambda i: dimmed(napping_cat(i), 0.86, STALLS), 4)
    frames("metronome", lambda i: dimmed(metronome(i), 0.72, STALLS), 4)
    frames("zzz", zzz, 4)
    frames("old", lambda i: seated(courtier("old", i)), 4)
    for n in ("glasses", "sheep", "eater", "lady"):
        frames(n, lambda i: seated(courtier(n, i)), 2)
    # along the stairs
    frames("trainer", trainer, 2)
    frames("painter", painter_man, 2)
    frames("model", model, 2)
    frames("bather", bather, 2)
    s["palace_duck"], s["palace_duckling"], s["palace_bubble"] = duck(1.2, crown=True), duck(0.62), bubble(8)
    # the kitchen
    frames("cook", cook_asleep, 4)
    frames("cook_chase", cook_chase, 2)
    frames("chicken", chicken, 2)
    frames("smoke", smoke, 4)
    frames("fire", fire, 3)
    frames("boy_washes", lambda i: kitchen_boy(i, False), 2)
    frames("boy_holds", kitchen_boy, 2)
    # Jonathan's chamber
    frames("bed_cat", bed_cat, 4)
    frames("mirror_cat", lambda i: bed_cat(i, True), 4)
    # the corridor to the hall
    for n, number in (("beard", "5"), ("knitter", "6"), ("farmer", "7"), ("sleeper", "9"), ("kid", "99")):
        frames("w_" + n, lambda i: waiting(n, i, number), 2)
    s["palace_minutes"], s["palace_hours"] = clock_hand(True), clock_hand(False)
    frames("card0_", lambda i: card_player(0, i), 2)
    frames("card1_", lambda i: card_player(1, i), 2)
    frames("reader", reader, 2)
    # the feast
    frames("saul_eats", king_at_table, 4)
    s["palace_cake"] = king_cake()
    for n in ("knight", "burp", "drinker"):
        frames("g_" + n, lambda i: guest(n, i).im.crop((0, 0, 70, 66)), 2)
    frames("g_soup", lambda i: guest("soup", i), 2)
    frames("jester", jester, 4)
    frames("dog", thief_dog, 4)
    frames("butler", butler, 2)
    for n in ("ice", "soup", "roast"):
        frames(f"server_{n}_", lambda i: server(n, False, i), 2)
        frames(f"serves_{n}_", lambda i: server(n, True, i), 2)
    frames("mouse_cheese", lambda i: mouse(i, "cheese"), 2)
    # the royal rooms, the yard, the armoury
    frames("maid", maid, 2)
    frames("stowaway", stowaway, 4)
    for n, c in (("red", RED), ("blue", BLUE), ("green", GREEN), ("yellow", GOLD)):
        frames(f"ding_{n}", lambda i: ding(i, c), 2)
    frames("fountain", fountain, 4)
    frames("sergeant", sergeant, 2)
    frames("guard", lambda i: guard((1, 2, 1)[i]), 3)
    frames("flag", flag, 3)
    frames("smith", smith, 3)
    frames("grinder", grinder, 3)
    frames("apprentice", apprentice, 2)
    # up to the prison
    frames("coin", coin, 4)
    frames("mouse_coin", lambda i: mouse(i, "coin"), 2)
    frames("chess_cat", chess_cat, 4)
    frames("thinker", thinker, 4)
    frames("lying", lying_guard, 4)
    frames("librarian", lambda i: librarian(i).im.crop((0, 0, 76, 60)), 2)
    frames("hush", hush, 3)
    frames("bookworm", bookworm, 2)
    # the prison
    s["palace_millstone"] = millstone()
    frames("pecking", pecking, 2)
    for n in INMATES:
        frames(n, lambda i: caged(n, cupbearer(i) if n == "cupbearer" else jail_man(n, i)), 2)
    frames("white_note", white_note, 2)
    frames("deaf", deaf_guard, 2)
    frames("porter", porter, 4)
    # Michal's bedroom, and the way there
    frames("scout", lambda i: flipped(scout(i)), 2)
    frames("tailor", tailor, 2)
    frames("hiding", hiding, 4)
    s["palace_curtain"], s["palace_curtain_up"] = bed_curtain(), bed_curtain(False)
    frames("michal_pulls", michal, 2)
    frames("michal_waits", lambda i: michal(i, False), 2)
    frames("eye", spying_eye, 4)
    frames("eye_sees", lambda i: spying_eye(i, True), 4)
    frames("stretcher", stretcher_men, 2)
    frames("goat", goat, 2)
    s["palace_wig"] = wig()
    s["palace_sick"] = board(["HE IS SICK"], (40, 120, 60), k=2, pad=5, least=where_is_he().w)
    # the garden
    frames("donkey", donkey, 2)
    frames("chariot", chariot, 2)
    frames("peacock", peacock, 2)
    s["palace_carousel"] = carousel()
    frames("lookout", lambda i: flipped(lookout(i)), 2)
    return {k: v.im if isinstance(v, Pic) else v for k, v in s.items()}
