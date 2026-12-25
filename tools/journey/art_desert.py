"""The desert's own sprites (what moves in the scenery, and the figures of its
riddles: Goliath and his bearer, Abner, the ghost of Endor), and the ways of
drawing people, beasts and signs that its painter shares with them.

People are seen from the front, a little from above, about 75 pixels high, as
in the palace. King Saul has grey hair under a yellow crown."""
import math

import numpy as np
from PIL import Image, ImageDraw

import sprites as base
from sprites import BLACK, Pic, shade, star_points

SKIN, TAN, BROWN, DARK = (244, 204, 160), (222, 172, 124), (176, 122, 84), (120, 78, 54)
GOLD, BRASS, BRONZE = (250, 208, 60), (206, 158, 66), (204, 140, 66)
WOOD, DARKWOOD = (176, 118, 68), (122, 78, 46)
WHITE, CREAM = (252, 250, 244), (246, 236, 212)
RED, WINE = (208, 52, 58), (142, 32, 50)
PURPLE = (128, 66, 160)
BLUE, NAVY = (70, 118, 206), (48, 66, 128)
GREEN, OLIVE, TEAL = (96, 168, 92), (128, 140, 70), (70, 160, 160)
STEEL, IRON = (190, 198, 212), (108, 116, 134)
GREY, PINK, STRAW = (150, 150, 152), (246, 160, 176), (232, 200, 110)
FUR = (206, 156, 92)            # camels, as the one Saul rides
CLOAK, HEM = (120, 60, 150), (206, 170, 226)
CLEAR = (0, 0, 0, 0)


def pic_of(im):
    p = Pic(2, 2)
    p.im = im
    p.w, p.h = im.size
    p.d = ImageDraw.Draw(p.im)
    return p


def turned(pic, deg):
    """The picture turned by [deg] clockwise, without blurring its lines."""
    im = pic.im if isinstance(pic, Pic) else pic
    return im.rotate(-deg, Image.NEAREST, expand=True)


def mirrored(pic):
    im = pic.im if isinstance(pic, Pic) else pic
    return im.transpose(Image.FLIP_LEFT_RIGHT)


def grown(pic, k):
    """Bigger, or smaller, with hard edges."""
    im = pic.im if isinstance(pic, Pic) else pic
    return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.NEAREST)


def curve(p0, p1, p2, n=10):
    """Points on a bent line from p0 to p2, pulled towards p1."""
    return [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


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


def rope(p, pts, c, w=5):
    """A line with an outline and round ends: arms, tails, ribbons."""
    for k, col in ((w + 2, BLACK), (w, c)):
        p.d.line(pts, fill=col, width=k, joint="curve")
        for x, y in (pts[0], pts[-1]):
            p.d.ellipse([x - k / 2, y - k / 2, x + k / 2, y + k / 2], fill=col)
    return p


def rbox(p, x0, y0, x1, y1, r, fill, line=BLACK):
    p.d.rounded_rectangle([x0, y0, x1, y1], r, fill=fill, outline=line)
    return p


def ground(p, x, y, rx, ry=None, k=58):
    """The shadow somebody stands on."""
    ry = ry or max(3, rx * 0.28)
    p.d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=(0, 0, 0, k))
    return p


def shadow(im, a=60):
    im = im.im if isinstance(im, Pic) else im
    q = np.array(im)
    q[..., :3] = 0
    q[..., 3] = np.where(q[..., 3] > 0, a, 0)
    return Image.fromarray(q)


# ---------------------------------------------------------------- letters

LETTERS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?.,'-:/&<>+=\"()", (
    "7E1111117E 7F49494936 3E41414122 7F4141221C 7F49494941 7F09090901 3E4149497A 7F0808087F 417F41 2040413F01 7F08142241 7F40404040 7F020C027F "
    "7F0408107F 3E4141413E 7F09090906 3E4151215E 7F09192946 4649494931 01017F0101 3F4040403F 1F2040201F 3F4038403F 6314081463 0708700807 6151494543 "
    "3E5149453E 427F40 4261514946 2141454B31 1814127F10 2745454539 3C4A494930 0171090503 3649494936 064949291E 5F 0201510906 6060 5030 0503 080808 "
    "3636 2010080402 3649552250 08142241 41221408 08083E0808 1414141414 070007 1C2241 41221C").split()))


def text_width(s, k=2):
    return sum((len(LETTERS[c]) // 2 + 1) * k if c != " " else 3 * k for c in s) - k


def text(p, x, y, s, c=(40, 32, 36), k=2, align=0):
    """Writes [s] with its upper edge at y (letters 7 k high); x is its left end (align -1), its middle (0) or its right end (1)."""
    s = s.upper()
    x = int(round(x - (0 if align < 0 else text_width(s, k) / 2 if align == 0 else text_width(s, k))))
    for ch in s:
        if ch == " ":
            x += 3 * k
            continue
        h = LETTERS[ch]
        for i in range(0, len(h), 2):
            v = int(h[i:i + 2], 16)
            for r in range(7):
                if v >> r & 1:
                    p.d.rectangle([x, y + r * k, x + k - 1, y + r * k + k - 1], fill=c)
            x += k
        x += k
    return p


def board(lines, c=(214, 168, 108), ink=(60, 36, 24), k=2, posts=26, pad=8, frame=None, w=0):
    """A wooden board with writing on two posts."""
    w = max([w] + [text_width(s.upper(), k) for s in lines]) + 2 * pad + 4
    h = len(lines) * 9 * k + 2 * pad - 2 * k
    p = Pic(w + 8, h + posts + 8)
    p.d.ellipse([6, h + posts - 4, w + 2, h + posts + 6], fill=(0, 0, 0, 46))
    for x in (12, w - 16) if w > 60 else (w // 2 - 2,):
        p.box(x, h - 4, x + 6, h + posts, DARKWOOD)
    rbox(p, 1, 1, w, h, 3, c)
    p.line([(4, 3), (w - 3, 3)], shade(c, 1.35))
    if frame:
        p.d.rounded_rectangle([4, 4, w - 3, h - 3], 2, outline=frame, width=2)
    for x in (5, w - 5):
        p.dot(x, 5, BLACK).dot(x, h - 5, BLACK)
    for i, s in enumerate(lines):
        text(p, w / 2 + 1, pad + 1 + i * 9 * k, s, ink, k)
    return p


# ------------------------------------------------------------------- people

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
            p.line([(u - 3 * k, y - 3), (u + 3 * k, y - 6)], BLACK, 2)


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
    """A face. [hair]: (colour, how: cap, long, sides, mop); [beard]: (colour, how: full, long, tash)."""
    if hair and hair[1] == "long":
        p.d.rounded_rectangle([x - r - 3, y - r, x + r + 3, y + r + 8], 6, fill=hair[0], outline=BLACK)
    if ears:
        for k in (-1, 1):
            p.disc(x + k * r, y + 1, 3, skin)
    p.oval(x - r, y - r, x + r, y + r, skin)
    if beard and beard[1] in ("full", "long"):
        e = 5 if beard[1] == "full" else 20
        p.d.chord([x - r, y - r + 1 - (e - 5), x + r, y + r + e], 8 if e == 5 else 20, 172 if e == 5 else 160, fill=beard[0], outline=BLACK)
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
        p.d.ellipse([x - 2 + look, y + 1, x + 2 + look, y + 5], fill=shade(skin, 0.86))
    if beard and beard[1] == "tash":
        for k in (-1, 1):
            p.d.polygon([(x, y + 4), (x + k * 9, y + 8), (x + k * 5, y + 3)], fill=beard[0], outline=BLACK)
        if lips != "smile":
            mouth(p, x, y + 9, lips)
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
    elif kind == "crest":                                                   # a Philistine's crown of feathers
        for i in range(7):
            a = math.radians(205 + i * 130 / 6)
            q = (x + (r + 11) * math.cos(a), y + (r + 11) * math.sin(a))
            p.line([(x + (r - 2) * math.cos(a), y - 2 + (r - 2) * math.sin(a)), q], BLACK, 6).line([(x + (r - 2) * math.cos(a), y - 2 + (r - 2) * math.sin(a)), q], c, 4)
        p.box(x - r - 2, y - 8, x + r + 2, y - 3, BRONZE)
    elif kind == "crown":
        p.poly([(x - r + 1, t + 6), (x - r - 1, t - 8), (x - 5, t - 1), (x, t - 11), (x + 5, t - 1), (x + r + 1, t - 8), (x + r - 1, t + 6)], GOLD)
        p.disc(x, t + 2, 2, RED, None)
    elif kind == "turban":
        p.oval(x - r - 3, t - 6, x + r + 3, t + 9, c)
        p.d.arc([x - r - 3, t - 10, x + r + 3, t + 5], 20, 150, fill=shade(c, 0.7))
        p.disc(x, t, 3, GOLD)
    elif kind == "scarf":                                                   # as one wears it in the desert, with its ring
        p.poly([(x - r - 3, y + r + 4), (x - r - 4, y - 4), (x - r + 3, t - 2), (x, t - 5), (x + r - 3, t - 2), (x + r + 4, y - 4), (x + r + 3, y + r + 4), (x + r - 2, y - 1),
                (x + r - 5, y - 6), (x - r + 5, y - 6), (x - r + 2, y - 1)], c)
        p.line([(x - r + 1, y - 8), (x + r - 1, y - 8)], BLACK, 3)
    elif kind == "sun":
        p.oval(x - r - 9, t + 1, x + r + 9, t + 12, c).d.chord([x - r + 1, t - 9, x + r - 1, t + 14], 180, 360, fill=c, outline=BLACK)
        p.line([(x - r + 2, t + 3), (x + r - 2, t + 3)], RED, 3)
    elif kind == "chef":
        for u, v, q in ((-9, -9, 8), (9, -9, 8), (0, -13, 9)):
            p.disc(x + u, t + v + 2, q, WHITE)
        p.d.rectangle([x - 11, t - 8, x + 11, t + 2], fill=WHITE)
        p.box(x - r + 1, t - 2, x + r - 1, t + 6, WHITE)
        p.line([(x - 4, t - 9), (x - 4, t - 3)], (214, 212, 206)).line([(x + 4, t - 9), (x + 4, t - 3)], (214, 212, 206))
    elif kind == "night":
        p.poly([(x - r, t + 6), (x - 4, t - 7), (x + r + 5, t - 4), (x + r + 9, t + 8), (x + r + 3, t + 3), (x + r - 1, t + 6)], c)
        p.disc(x + r + 9, t + 9, 4, WHITE)
        p.box(x - r - 1, t + 3, x + r + 1, t + 8, WHITE)
    elif kind == "mitre":                                                   # a priest's
        p.poly([(x - r, t + 6), (x - r - 1, t - 5), (x, t - 15), (x + r + 1, t - 5), (x + r, t + 6)], c)
        p.box(x - r, t + 2, x + r, t + 6, GOLD)
    elif kind == "witch":
        p.poly([(x - 9, t + 4), (x - 4, t - 14), (x + 6, t - 24), (x + 3, t - 13), (x + 9, t + 4)], c)
        p.oval(x - r - 9, t, x + r + 9, t + 8, c).box(x - 9, t - 2, x + 8, t + 2, PURPLE)
    return p


def body(p, x, y0, y1, w0, w1, c, belt=None, apron=None, trim=None, feet=(120, 82, 54), open_front=None, stripes=None):
    """A gown from the shoulders (y0, half as wide as w0) to the hem (y1)."""
    if feet:
        for k in (-1, 1):
            p.oval(x + k * 7 - 6, y1 - 3, x + k * 7 + 5, y1 + 6, feet)
    p.poly([(x - w0 + 3, y0), (x + w0 - 3, y0), (x + w0, y0 + 5), (x + w1, y1), (x - w1, y1), (x - w0, y0 + 5)], c)
    if stripes:
        n = 5
        for i in range(1, n):
            u = -1 + 2 * i / n
            p.line([(x + u * (w0 - 1), y0 + 3), (x + u * (w1 - 1), y1 - 1)], stripes[i % len(stripes)], 3)
        p.poly([(x - w0 + 3, y0), (x + w0 - 3, y0), (x + w0, y0 + 5), (x + w1, y1), (x - w1, y1), (x - w0, y0 + 5)], None)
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


def spear(p, x, y0, y1):
    p.box(x - 1, y0 + 10, x + 1, y1, (192, 128, 64))
    p.poly([(x, y0), (x + 4, y0 + 8), (x, y0 + 13), (x - 4, y0 + 8)], STEEL)
    return p


def bubble(lines, k=2, tail=-1, c=WHITE):
    """What somebody says; its tail at the lower left (-1), in the middle (0) or at the right (1)."""
    w = max(text_width(s.upper(), k) for s in lines) + 14
    h = len(lines) * 9 * k + 10
    p = Pic(w + 4, h + 14)
    x = {-1: 14, 0: w // 2, 1: w - 14}[tail]
    rbox(p, 1, 1, w, h, 7, c)
    p.poly([(x - 5, h - 1), (x + 6, h - 1), (x + (tail or 0) * 7, h + 11)], c)
    p.d.rectangle([x - 4, h - 3, x + 5, h - 1], fill=c)
    for i, s in enumerate(lines):
        text(p, w / 2 + 1, 7 + i * 9 * k, s, (40, 32, 36), k)
    return p


def flame(i=0, c=((255, 176, 40), (255, 246, 170))):
    """The flame of a candle."""
    p = Pic(16, 22)
    k = (0, 2, -2)[i]
    p.poly([(8 + k, 1), (13, 11), (12, 17), (8, 20), (4, 17), (3, 11)], c[0])
    p.d.polygon([(8 + k // 2, 8), (10, 13), (9, 17), (7, 17), (6, 13)], fill=c[1])
    return p


# ------------------------------------------------------------ the sheepfold

def eliab(i=0, calm=False):
    """David's eldest brother sits on the wall in his helmet, his arms crossed, and shakes his head (1 Samuel 17:28)."""
    p = Pic(76, 96)
    x, c = 38, (170, 60, 56)
    for k in (-1, 1):                                                       # his legs hang over the edge
        rope(p, [(x + k * 9, 62), (x + k * 10, 80)], TAN, 8)
        p.oval(x + k * 10 - 8 + (k > 0) * 2, 78, x + k * 10 + 6 + (k > 0) * 2, 88, (120, 82, 54))
        p.line([(x + k * 10 - 4, 72), (x + k * 10 + 4, 74)], (120, 82, 54), 2)
    p.poly([(x - 14, 38), (x + 14, 38), (x + 18, 45), (x + 20, 66), (x - 20, 66), (x - 18, 45)], c)
    p.box(x - 19, 56, x + 19, 60, GOLD)
    p.poly([(x - 9, 38), (x + 9, 38), (x + 7, 52), (x, 55), (x - 7, 52)], STEEL)
    look = 0 if calm else (-5, 0, 5, 0)[i]
    head(p, x + look * 0.8, 24, 13, TAN, "dots" if calm else "shut", look * 0.6, "smile" if calm else "sad", beard=((92, 62, 42), "full"))
    hat(p, x + look * 0.8, 24, 13, "helmet", RED)
    if calm:                                                                # he has something to eat meanwhile
        arm(p, x - 15, 44, [(-6, 9), (8, 14)], shade(c, 0.85), TAN)
        arm(p, x + 15, 44, [(8, 6), (1, -8)], shade(c, 0.85), TAN)
        p.d.pieslice([x + 4, 24, x + 24, 44], 200, 340, fill=(226, 180, 110), outline=BLACK)
    else:
        rope(p, [(x - 17, 45), (x - 14, 53), (x + 9, 51)], shade(c, 0.85), 7)
        rope(p, [(x + 17, 45), (x + 14, 50), (x - 9, 55)], shade(c, 0.95), 7)
        p.disc(x - 10, 55, 4, TAN).disc(x + 10, 51, 4, TAN)
        if i != 1 and i != 3:
            k = 1 if look > 0 else -1
            for r in (19, 24):
                p.d.arc([x - r - 4 * k, 24 - r, x + r - 4 * k, 24 + r], *((150, 200) if k > 0 else (-20, 30)), fill=(90, 70, 60), width=2)
    return p


def wolf(i=0):
    """... in sheep's clothing (Matthew 7:15): he looks over the wall, and has seen nothing."""
    p = Pic(84, 66)
    fur, wool = (126, 128, 140), (246, 244, 236)
    x = 42
    for u, v, r in ((-26, 40, 13), (26, 40, 13), (-20, 26, 12), (20, 26, 12), (-9, 18, 12), (9, 18, 12), (0, 16, 11), (-14, 48, 14), (14, 48, 14)):
        p.d.ellipse([x + u - r, v - r, x + u + r, v + r], fill=wool)
    p.outline()
    for u, v in ((-24, 36), (24, 38), (-16, 22), (14, 21), (0, 14)):
        p.d.arc([x + u - 5, v - 4, x + u + 5, v + 5], 200, 340, fill=(190, 186, 176), width=1)
    for k in (-1, 1):
        p.poly([(x + k * 8, 24), (x + k * 21, 6), (x + k * 22, 28)], fur).poly([(x + k * 12, 23), (x + k * 19, 13), (x + k * 19, 26)], (230, 180, 180), None)
    p.oval(x - 18, 20, x + 18, 50, fur)
    p.poly([(x - 9, 38), (x + 9, 38), (x + 7, 54), (x, 58), (x - 7, 54)], (206, 206, 212))
    p.oval(x - 5, 47, x + 5, 54, (40, 36, 44))
    look = (-2, 2)[i]
    for k in (-1, 1):
        p.d.ellipse([x + k * 8 - 5, 28, x + k * 8 + 5, 37], fill=(252, 226, 110), outline=BLACK)
        p.d.ellipse([x + k * 8 - 1 + look, 31, x + k * 8 + 1 + look, 36], fill=BLACK)
        p.line([(x + k * 3, 27), (x + k * 14, 25)], BLACK, 2)
    for k in (-1, 1):                                                       # teeth he forgot to hide
        p.poly([(x + k * 4 - 2, 56), (x + k * 4 + 2, 56), (x + k * 4, 61)], WHITE)
    for k in (-1, 1):
        rbox(p, x + k * 27 - 8, 52, x + k * 27 + 8, 63, 5, fur)
        for u in (-3, 2):
            p.line([(x + k * 27 + u, 57), (x + k * 27 + u, 62)], BLACK)
    return p


def crook():
    """What David left here: his staff, his bag, and his sling."""
    p = Pic(58, 96)
    p.d.ellipse([8, 84, 52, 95], fill=(0, 0, 0, 46))
    w = [(20, 90), (22, 30), (24, 12), (34, 5), (43, 12), (40, 24)]
    p.d.line(w, fill=BLACK, width=8, joint="curve")
    p.d.line(w, fill=(176, 122, 70), width=5, joint="curve")
    rbox(p, 24, 50, 52, 82, 8, (190, 128, 74)).d.chord([24, 44, 52, 74], 0, 180, fill=(170, 108, 60), outline=BLACK)
    p.line([(26, 52), (22, 32), (50, 54)], (120, 78, 44), 3)
    p.disc(38, 73, 3, GOLD)
    return p


# ------------------------------------------------- Masada and its visitors

def tourist(kind, i=0):
    """They have come a long way to see the king throw spears."""
    p = Pic(64, 92)
    x = 32
    ground(p, x, 86, 18)
    if kind == "guide":
        body(p, x, 40, 80, 13, 15, (60, 130, 90), belt=(40, 80, 60))
        head(p, x, 27, 12, TAN, "glad", lips="sing" if i else "grin", hair=((60, 40, 32), "cap"))
        hat(p, x, 27, 12, "sun", CREAM)
        arm(p, x + 13, 46, [(6, -8), (8, -20)], shade((60, 130, 90), 0.85), TAN)
        p.box(x + 20, 4, x + 23, 40, DARKWOOD)
        p.poly([(x + 21, 4), (x + 5, 9), (x + 21, 16)], (250, 214, 60))
        arm(p, x - 13, 46, [(-7, 6), (-10, 14)], shade((60, 130, 90), 0.85), TAN)
    elif kind == "photo":
        body(p, x, 40, 80, 14, 16, (240, 130, 70), belt=None, feet=(240, 240, 240), stripes=((250, 220, 90), (240, 130, 70), (90, 190, 200)))
        head(p, x, 27, 13, SKIN, "shut", hair=((230, 200, 120), "cap"), blush=True)
        hat(p, x, 27, 13, "sun", STRAW)
        arm(p, x - 13, 46, [(-3, 8), (7, -8)], (250, 150, 90))
        arm(p, x + 13, 46, [(3, 8), (-6, -8)], (250, 150, 90))
        p.box(x - 10, 31, x + 11, 45, (60, 60, 70)).disc(x, 38, 6, (150, 190, 220)).disc(x, 38, 2, BLACK).box(x - 8, 27, x - 2, 31, (60, 60, 70))
    elif kind == "lady":
        body(p, x, 42, 80, 12, 18, (220, 90, 150), belt=WHITE, feet=(220, 60, 90))
        head(p, x, 28, 12, SKIN, "wide", look=-2, lips="o", hair=((150, 80, 50), "long"))
        p.oval(x - 24, 12, x + 24, 25, WHITE).d.chord([x - 12, 4, x + 12, 27], 180, 360, fill=WHITE, outline=BLACK)
        p.line([(x - 12, 16), (x + 12, 16)], (220, 90, 150), 3)
        arm(p, x - 12, 48, [(-8, -4), (-14, -16)], (220, 90, 150))
        arm(p, x + 12, 48, [(6, 8), (0, 16)], (220, 90, 150))
        p.d.rounded_rectangle([x + 2, 62, x + 20, 76], 4, fill=(250, 214, 90), outline=BLACK)
    elif kind == "child":
        body(p, x, 54, 82, 9, 12, (80, 150, 220), feet=(230, 80, 60))
        head(p, x, 42, 11, SKIN, "wide", look=2, lips="grin", hair=((236, 134, 30), "mop"))
        arm(p, x + 9, 58, [(9, -6), (14, -16)], (80, 150, 220))
        for a, b in ((-3, -2), (3, -4), (0, -9)):                             # an ice cream
            p.disc(x + 24 + a, 34 + b, 5, [(250, 180, 200), (250, 244, 220), (150, 220, 170)][(a + 3) // 3])
        p.poly([(x + 18, 36), (x + 30, 36), (x + 24, 48)], (222, 166, 96))
    else:                                                                   # with a map
        body(p, x, 40, 80, 14, 17, (110, 120, 200), belt=DARKWOOD, feet=(110, 80, 60))
        head(p, x, 26, 13, BROWN, "dots", 1, "flat", beard=((240, 240, 240), "full"), hair=((240, 240, 240), "sides"))
        p.poly([(x - 21, 50), (x - 7, 46), (x + 7, 50), (x + 21, 46), (x + 21, 66), (x + 7, 70), (x - 7, 66), (x - 21, 70)], CREAM)
        p.line([(x - 7, 46), (x - 7, 66)], (190, 170, 130)).line([(x + 7, 50), (x + 7, 70)], (190, 170, 130))
        p.line([(x - 17, 62), (x - 10, 55), (x + 2, 62), (x + 14, 53)], RED, 2)
        p.disc(x - 20, 58, 4, BROWN).disc(x + 20, 56, 4, BROWN)
    return p


def gondola():
    """Up to Masada one goes by cable car these days."""
    p = Pic(92, 118)
    for w, c in ((9, BLACK), (6, IRON)):
        p.d.line([(46, 10), (46, 34)], fill=c, width=w)
    p.box(30, 4, 62, 13, IRON).disc(37, 8, 4, GREY).disc(55, 8, 4, GREY)
    c = (214, 60, 52)
    p.d.rounded_rectangle([5, 34, 87, 112], 12, fill=c, outline=BLACK)
    p.d.rounded_rectangle([11, 44, 81, 76], 7, fill=(176, 220, 238), outline=BLACK)
    q = Pic(92, 118)                                                        # who is in it
    head(q, 27, 62, 10, SKIN, "wide", -1, "o", hair=((150, 80, 50), "cap"))
    head(q, 47, 60, 10, BROWN, "glad", 0, "grin", hair=((40, 32, 30), "cap"), beard=((50, 38, 34), "full"))
    head(q, 67, 62, 10, TAN, "shut", 0, "sad", hair=((230, 226, 220), "sides"))
    hat(q, 47, 60, 10, "turban", (250, 190, 60))
    m = Image.new("L", p.im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([12, 45, 80, 75], 6, fill=255)
    p.im.paste(q.im, (0, 0), Image.composite(q.im.getchannel("A"), Image.new("L", p.im.size, 0), m))
    p.d = ImageDraw.Draw(p.im)
    p.d.rounded_rectangle([11, 44, 81, 76], 7, outline=BLACK)
    p.box(6, 84, 86, 92, WHITE)
    p.line([(46, 77), (46, 111)], BLACK)
    p.d.arc([14, 38, 40, 60], 190, 260, fill=WHITE, width=2)
    return p


def flash(i=0):
    """Somebody takes a picture."""
    p = Pic(40, 40)
    if i == 1:
        p.poly(star_points(20, 20, 19, 7, 8), (255, 255, 255), None)
        p.disc(20, 20, 8, (255, 252, 200), None)
    return p


# ---------------------------------------------------- Jericho, a short race

def priest(i=0):
    """One of the seven with a ram's horn (Joshua 6:4)."""
    p = Pic(74, 92)
    x = 32
    ground(p, x, 86, 18)
    body(p, x, 42, 80, 13, 16, WHITE, belt=BLUE, trim=(120, 160, 230))
    q = 2 if i else 0
    head(p, x, 28, 12, TAN, "shut" if i else "dots", 1, "flat", beard=((90, 70, 60), "full"), blush=bool(i))
    hat(p, x, 28, 12, "mitre", (240, 240, 236))
    horn = curve((x + 7, 36), (x + 22, 40 - q), (x + 33, 14 - q), 9)
    p.poly(ribbon(horn, [3, 4, 5, 7, 8, 10, 11, 13, 14, 15]), (226, 196, 140))
    p.d.ellipse([x + 25, 8 - q, x + 41, 18 - q], fill=(110, 78, 50), outline=BLACK)
    arm(p, x + 12, 48, [(8, 2), (8, -10)], (226, 226, 220), TAN)
    arm(p, x - 12, 48, [(-3, 6), (16, -9)], (226, 226, 220), TAN)
    if i:
        for a in (-0.4, -1.0, -1.6):
            p.line([(x + 34 + 11 * math.cos(a), 10 + 11 * math.sin(a)), (x + 34 + 17 * math.cos(a), 10 + 17 * math.sin(a))], (255, 250, 220), 2)
    return p


def marshal(i=0):
    """He waves them through, lap by lap."""
    p = Pic(96, 100)
    x = 38
    ground(p, x, 92, 18)
    body(p, x, 46, 86, 13, 16, (240, 140, 40), belt=BLACK)
    p.d.polygon([(x - 12, 48), (x - 6, 48), (x + 8, 84), (x + 1, 84)], fill=(250, 240, 120))
    head(p, x, 32, 12, BROWN, "glad", lips="grin", hair=((40, 32, 30), "cap"))
    hat(p, x, 32, 12, "sun", WHITE)
    up = 0 if i else 14
    hx, hy = arm(p, x + 13, 52, [(8, 0), (20, -8 - up)], (240, 140, 40), BROWN)
    p.line([(hx, hy + 8), (hx + 4, hy - 34)], BLACK, 5).line([(hx, hy + 7), (hx + 4, hy - 33)], WOOD, 3)
    w = 3 if i else -3
    for a in range(5):
        for b in range(4):
            u, v = hx + 5 + a * 6, hy - 33 + b * 6 + w * math.sin(a * 1.1)
            p.d.rectangle([u, v, u + 6, v + 6], fill=BLACK if (a + b) % 2 else WHITE)
    p.d.line([(hx + 5 + a * 6, hy - 34 + w * math.sin(a * 1.1)) for a in range(6)], fill=BLACK)
    p.d.line([(hx + 5 + a * 6, hy - 9 + w * math.sin(a * 1.1)) for a in range(6)], fill=BLACK)
    arm(p, x - 13, 52, [(-8, 6), (-4, 16)], (240, 140, 40), BROWN)
    return p


def city(i=0):
    """The city behind its walls, seen from the south: 7 x 3 cells. The walls themselves (and their cracks) are drawn by the
    game, so the middle of this picture is free where nobody lives."""
    w, h = 7 * 48, 3 * 48
    p = Pic(w + 20, h + 34)
    ox, oy = 10, 24
    # the battlements all around
    for x in range(0, w, 24):
        for y in (oy - 8, oy + h - 8):
            p.box(ox + x, y, ox + x + 13, y + 14, (236, 204, 150))
    for y in range(0, h, 24):
        for x in (ox - 6, ox + w - 8):
            p.box(x, oy + y, x + 13, oy + y + 13, (236, 204, 150))
    # houses: white cubes with flat roofs, an awning, the washing
    def house(x, y, a, b, c, door=True):
        p.box(x, y, x + a, y + b, c).box(x - 2, y - 5, x + a + 2, y + 3, shade(c, 1.2))
        if door:
            rbox(p, x + a * 0.55, y + b - 17, x + a * 0.55 + 10, y + b, 3, (120, 74, 48))
        p.box(x + 6, y + 9, x + 14, y + 18, (70, 60, 80))

    house(ox + 28, oy + 22, 40, 34, (244, 226, 190))
    house(ox + 74, oy + 34, 34, 28, (236, 200, 170))
    house(ox + 214, oy + 20, 38, 32, (246, 232, 204))
    house(ox + 262, oy + 30, 44, 36, (232, 206, 176))
    house(ox + 96, oy + 84, 42, 34, (240, 222, 196))
    house(ox + 200, oy + 86, 36, 30, (244, 214, 180))
    l = curve((ox + 70, oy + 26), (ox + 92, oy + 38), (ox + 108, oy + 30), 6)
    p.line(l, BLACK)
    for x, y, c in ((ox + 78, oy + 30, RED), (ox + 90, oy + 33, WHITE), (ox + 98, oy + 31, BLUE)):
        p.box(x, y, x + 7, y + 11, c)
    # the inn upon the wall (Joshua 2:15), with a scarlet cord in the window
    p.box(ox + 276, oy + 86, ox + 330, oy + 136, (250, 226, 190)).box(ox + 272, oy + 80, ox + 334, oy + 90, (226, 120, 90))
    rbox(p, ox + 290, oy + 98, ox + 316, oy + 122, 6, (92, 60, 70))
    head(p, ox + 303, oy + 108, 9, TAN, "glad", lips="smile", hair=((70, 44, 36), "long"))
    p.line(curve((ox + 312, oy + 120), (ox + 322, oy + 132), (ox + 314, oy + 148), 8), BLACK, 6).line(curve((ox + 312, oy + 120), (ox + 322, oy + 132), (ox + 314, oy + 148), 8), (222, 30, 50), 4)
    # who finds it funny
    for k, (x, y, c, how) in enumerate(((ox + 20, oy + 2, BLUE, "grin"), (ox + 50, oy + 1, OLIVE, "sing"), (ox + 128, oy + 2, WINE, "grin"), (ox + 160, oy + 1, TEAL, "grin"), (ox + 196, oy + 2, PURPLE, "sing"), (ox + 246, oy + 1, (220, 120, 60), "grin"),
                                       (ox + 40, oy + 128, RED, "grin"), (ox + 160, oy + 129, BLUE, "sing"), (ox + 232, oy + 128, GREEN, "grin"))):
        b = -2 if (k + i) % 2 else 0
        p.poly([(x - 11, y + 16), (x - 8, y + 8 + b), (x + 8, y + 8 + b), (x + 11, y + 16)], c)
        head(p, x, y - 2 + b, 9, [TAN, BROWN, SKIN][k % 3], "glad", lips=how, hair=([(50, 36, 30), (110, 70, 40)][k % 2], "cap"))
        if (k + i) % 3 == 0:                                                # he points down at the runner
            arm(p, x + 9, y + 11 + b, [(9, -4)], c, [TAN, BROWN, SKIN][k % 3], 5)
    return p


def rahab(i=0):
    """After the fall one house is left standing, the one with the scarlet cord (Joshua 6:25)."""
    p = Pic(150, 104)
    p.d.ellipse([14, 88, 140, 103], fill=(0, 0, 0, 46))
    p.box(22, 26, 126, 96, (250, 226, 190)).box(14, 18, 134, 32, (226, 120, 90))
    for x in range(14, 134, 20):
        p.box(x, 8, x + 11, 19, (236, 150, 116))
    rbox(p, 96, 58, 116, 96, 5, (120, 74, 48)).disc(111, 78, 2, GOLD)
    rbox(p, 34, 40, 82, 78, 6, (92, 60, 70))
    head(p, 54, 58, 12, TAN, "glad", lips="grin", hair=((70, 44, 36), "long"), blush=True)
    p.poly([(38, 78), (42, 70), (66, 70), (70, 78)], (220, 90, 120))
    a = [(12, -8), (18, -22)] if i else [(13, -4), (24, -14)]
    arm(p, 66, 74, a, (220, 90, 120), TAN)
    p.box(32, 76, 84, 82, (226, 190, 150))
    l = curve((44, 80), (36, 92), (46, 102), 8)
    p.line(l, BLACK, 7).line(l, (222, 30, 50), 5)
    return p


# ------------------------------------------------- the king's camp at night

def night(pic, k=(0.60, 0.62, 0.84), add=(6, 8, 26)):
    """As it looks by moonlight."""
    im = pic.im if isinstance(pic, Pic) else pic
    a = np.array(im.convert("RGBA")).astype(np.float32)
    a[..., :3] = a[..., :3] * np.array(k) + np.array(add) * (a[..., :3].sum(axis=2, keepdims=True) > 30)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


ABNER = (120, 50, 60)


def chair():
    """Abner's folding chair, from the side; one sits in it facing left."""
    p = Pic(112, 104)
    p.d.ellipse([20, 90, 100, 103], fill=(0, 0, 0, 60))
    for a, b in (((36, 60), (86, 98)), ((86, 60), (40, 98)), ((80, 14), (92, 66))):
        p.line([a, b], BLACK, 8).line([a, b], WOOD, 5)
    p.poly([(34, 56), (88, 60), (87, 68), (36, 64)], (206, 80, 70))
    p.poly([(76, 14), (86, 12), (94, 56), (86, 60)], (206, 80, 70))
    return p


def abner(i=0):
    """The king's bodyguard, fast asleep under the gong (1 Samuel 26:14)."""
    p = chair()
    b = (0, 1)[i % 2]
    c = ABNER
    rope(p, [(62, 58), (30, 60), (22, 90)], TAN, 9)                         # his legs, stretched out
    rope(p, [(66, 60), (38, 64), (32, 93)], shade(TAN, 0.9), 9)
    p.oval(8, 86, 26, 97, DARKWOOD).oval(18, 90, 37, 101, DARKWOOD)
    p.poly([(56 - b, 32), (80, 28), (88, 60), (50, 66)], c)
    p.poly([(58 - b, 34), (74, 31), (78, 50), (58 - b, 54)], STEEL)
    p.box(52, 56, 86, 61, GOLD)
    head(p, 66, 20 + b, 12, TAN, "shut", -2, "o" if i % 2 else "flat", beard=((50, 38, 34), "full"))
    hat(p, 66, 20 + b, 12, "helmet", (240, 190, 60))
    rope(p, [(80, 36), (88, 54), (92, 78)], shade(c, 0.85), 7)              # an arm hangs down
    p.disc(92, 80, 4, TAN)
    rope(p, [(58, 40), (52, 54), (66, 57)], shade(c, 0.9), 7)
    p.disc(68, 57, 4, TAN)
    return p


def halt(i=0):
    """... and wide awake: "Who are you that calls to the king?" The disc of his sign is the clock that hangs in the gate, so
    its middle is the middle of this picture."""
    p = Pic(176, 176)
    m, x = 88, 40
    ground(p, x, 152, 22)
    c = ABNER
    p.box(m - 3, m + 30, m + 3, 156, WOOD)
    for r, col in ((40, BLACK), (39, (224, 52, 48)), (33, BLACK)):
        p.disc(m, m, r, col, None)
    p.d.ellipse([m - 32, m - 32, m + 32, m + 32], fill=(0, 0, 0, 0))
    body(p, x, 98, 146, 17, 20, c, belt=GOLD)
    p.poly([(x - 12, 99), (x + 12, 99), (x + 9, 120), (x, 125), (x - 9, 120)], STEEL)
    look = (-3, 3)[i % 2]
    head(p, x + look * 0.6, 80, 15, TAN, "wide", look * 0.6, "sing", beard=((50, 38, 34), "full"))
    hat(p, x + look * 0.6, 80, 15, "helmet", (240, 190, 60))
    arm(p, x + 16, 104, [(16, 12), (43, 18)], shade(c, 0.85), TAN, 8)
    arm(p, x - 16, 104, [(-14, -4), (-20, -26)], shade(c, 0.85), TAN, 8)
    p.disc(x - 36, 76, 7, TAN)
    for u in (-6, -2, 2):
        p.line([(x - 36 + u, 72), (x - 37 + u * 1.3, 63)], BLACK, 5).line([(x - 36 + u, 72), (x - 37 + u * 1.3, 64)], TAN, 3)
    return p


def firefly(i=0):
    p = Pic(18, 18)
    if i < 3:
        r = (3, 6, 4)[i]
        p.disc(8.5, 8.5, r + 2, (240, 255, 140, 70), None).disc(8.5, 8.5, 2.2, (250, 255, 190), None)
    return p


def owl(i=0):
    """It is the only one on watch."""
    p = Pic(44, 54)
    c = (150, 118, 92)
    p.oval(6, 12, 37, 50, c).poly([(8, 18), (8, 4), (18, 13)], c).poly([(35, 18), (35, 4), (25, 13)], c)
    p.oval(13, 26, 30, 48, shade(c, 1.4))
    for y in (32, 38, 44):
        for x in (17, 22, 27):
            p.d.arc([x - 3, y - 4, x + 3, y + 2], 20, 160, fill=shade(c, 0.7))
    for k in (-1, 1):
        u = 21.5 + 8 * k
        if i == 0:
            p.disc(u, 20, 7, (250, 226, 90)).disc(u, 20, 3, BLACK)
        else:
            p.disc(u, 20, 7, shade(c, 1.2)).line([(u - 5, 21), (u + 5, 21)], BLACK, 2)
    p.poly([(19, 23), (24, 23), (21, 29)], (240, 160, 50))
    return p


# ------------------------------------------- the valley of the shadow (Psalm 23)

def vulture():
    return bird((104, 78, 58), (138, 106, 78), (62, 48, 42))


def sitting_vulture(i=0):
    """It has time."""
    p = Pic(64, 78)
    d, m = (62, 48, 46), (104, 78, 62)
    p.d.ellipse([8, 68, 58, 77], fill=(0, 0, 0, 60))
    for x in (26, 36):
        p.line([(x, 62), (x, 72)], (190, 170, 120), 3)
    p.poly([(14, 34), (32, 22), (50, 34), (52, 58), (32, 70), (12, 58)], m)
    p.poly([(14, 34), (24, 30), (28, 62), (12, 58)], d).poly([(50, 34), (40, 30), (36, 62), (52, 58)], d)
    for k in (-1, 1):                                                       # a collar of down
        for j in range(3):
            p.disc(32 + k * (4 + 6 * j), 28 + 1.5 * j, 5, WHITE, None)
    y = 0 if i else 3
    p.poly([(28, 26), (36, 26), (35, 14 + y), (29, 14 + y)], (226, 150, 140))
    p.oval(22, 4 + y, 42, 20 + y, (236, 166, 154))
    p.poly([(28, 14 + y), (36, 14 + y), (33, 24 + y), (30, 24 + y)], (90, 80, 76))
    for k in (-1, 1):
        p.disc(32 + 5 * k, 11 + y, 3, (252, 236, 120)).dot(32 + 5 * k + (1 if i else -1), 11 + y, BLACK)
        p.line([(32 + 2 * k, 8 + y), (32 + 9 * k, 6 + y)], BLACK, 2)
    return p


def cup(i=0):
    """My cup runneth over."""
    p = Pic(52, 74)
    g = GOLD
    p.poly([(12, 8), (38, 8), (35, 28), (27, 36), (23, 36), (15, 28)], g)
    p.box(22, 36, 28, 50, shade(g, 0.86)).oval(14, 48, 36, 56, g)
    p.oval(12, 3, 38, 13, (150, 34, 66))
    p.line([(17, 14), (19, 26)], (255, 250, 200), 2)
    red = (170, 40, 74)
    for k, o in ((-1, 0), (1, 1)):
        x = 25 + 13 * k
        n = (i + o) % 3
        p.poly(ribbon([(x - 2 * k, 8), (x + 3 * k, 16), (x + 2 * k, 34 + 6 * n)], [4, 5, 3]), red, None)
        p.disc(x + 2 * k, 46 + 7 * n, 3, red, None)
    p.d.ellipse([6, 58, 46, 70], fill=(150, 34, 66, 150))
    return p


def enemy(k=0, i=0):
    """Thou preparest a table before me in the presence of mine enemies: they may only watch."""
    p = Pic(60, 92)
    x = 30
    ground(p, x, 86, 18)
    c = [(150, 60, 60), (90, 80, 120), (110, 110, 70), (160, 90, 50)][k % 4]
    body(p, x, 42, 80, 14, 17, c, belt=DARKWOOD)
    look = [2, 2, -2, -2][k % 4]
    head(p, x, 28, 13, [TAN, BROWN, SKIN, TAN][k % 4], "wide", look, "sing" if i else "o", beard=((60, 44, 38), "full") if k % 2 else None, hair=((50, 40, 36), "cap"))
    hat(p, x, 28, 13, "crest" if k % 2 else "helmet", WINE)
    p.line([(x + 3 * (1 if look > 0 else -1), 40), (x + 3 * (1 if look > 0 else -1), 47 + 3 * i)], (170, 214, 240), 3)       # his mouth waters
    arm(p, x - 13, 48, [(-3, 10), (10, 14)], shade(c, 0.85), [TAN, BROWN, SKIN, TAN][k % 4])
    arm(p, x + 13, 48, [(3, 10), (-6, 15)], shade(c, 0.85), [TAN, BROWN, SKIN, TAN][k % 4])
    return p


def shadow_play(i=0):
    """The valley of the shadow: a horned beast with claws and fangs, as high as a house. And, before the fire, who casts it: one of the
    conies, which are but a feeble folk (Proverbs 30:26). It is having the time of its life."""
    p = Pic(420, 256)
    q = (0.0, 0.5, 1.0, 0.5)[i % 4]                                         # its arms go up and down, and its jaws open and close
    dark = (78, 30, 46, 255)
    ox, oy = 128, 10

    def poly(pts):
        p.d.polygon([(ox + x, oy + y) for x, y in pts], fill=dark)

    def limb(pts, w):
        p.d.line([(ox + x, oy + y) for x, y in pts], fill=dark, width=w, joint="curve")
        for x, y in pts:
            p.d.ellipse([ox + x - w / 2, oy + y - w / 2, ox + x + w / 2, oy + y + w / 2], fill=dark)

    # its back with a row of spikes, its belly, its feet
    poly([(112, 238), (104, 200), (112, 160), (128, 128), (140, 104), (176, 66), (204, 88), (232, 128), (246, 176), (248, 238)])
    for k in range(6):
        a = k / 5
        x, y = 196 + 54 * a ** 0.7, 76 + 130 * a
        poly([(x - 8, y - 10), (x + 24, y - 8 + 4 * k), (x - 2, y + 18)])
    for x in (118, 190):
        poly([(x - 12, 243), (x - 32, 241), (x - 22, 231), (x - 30, 224), (x - 6, 212), (x + 34, 212), (x + 46, 243)])
    tail = [(236, 218), (262, 236), (280, 226), (279, 206 + 8 * q), (268, 194 + 8 * q)]
    for k, w in enumerate((22, 16, 11, 7)):
        limb(tail[k:k + 2], w)
    poly([(260, 200 + 8 * q), (264, 178 + 8 * q), (281, 196 + 8 * q)])
    # the head, seen from the side: two horns, a snout, teeth above and below
    j = 16 - 12 * q
    poly([(196, 92), (190, 56), (178, 44), (150, 38), (126, 46), (98, 56), (76, 62), (72, 72), (78, 80), (86, 94), (94, 81), (102, 97), (110, 83), (118, 98), (126, 85), (138, 92), (150, 120)])
    poly([(140, 88), (130, 92 + j), (122, 80 + j), (114, 96 + j), (106, 84 + j), (98, 99 + j), (88, 92 + j), (84, 104 + j), (100, 116 + j), (128, 122 + j), (160, 124)])
    poly([(184, 58), (166, 42), (180, 20), (206, 4), (198, 28)])
    poly([(158, 46), (142, 42), (146, 18), (164, -4), (164, 24)])
    p.d.polygon([(ox + 134, oy + 60), (ox + 146, oy + 52), (ox + 150, oy + 62)], fill=(240, 176, 120, 255))
    # arms, claws
    y = 34 * q
    for shoulder, elbow, hand, s in (((134, 136), (84, 146 + y * 0.5), (44, 104 + y), -1), ((222, 132), (262, 122 + y * 0.5), (272, 66 + y), 1)):
        limb([shoulder, elbow, hand], 24)
        for a in (-118, -92, -66, -40):
            a = math.radians(a if s > 0 else -180 - a)
            x0, y0 = hand[0] + 8 * math.cos(a), hand[1] + 8 * math.sin(a)
            u, v = -math.sin(a) * 6, math.cos(a) * 6
            poly([(x0 + u, y0 + v), (x0 - u, y0 - v), (hand[0] + 40 * math.cos(a), hand[1] + 40 * math.sin(a))])
    # ... and here it stands, on its hind legs
    x, b = 62, 238
    c = (166, 122, 84)
    p.d.ellipse([x - 20, b - 5, x + 22, b + 7], fill=(0, 0, 0, 70))
    for k in (-1, 1):
        p.oval(x + 8 * k - 8, b - 7, x + 8 * k + 6, b + 1, shade(c, 0.75))
    for k in (-1, 1):                                                       # paws as terrible as it can
        h = (x + 23 * k, b - 47 + 12 * q)
        rope(p, [(x + 10 * k, b - 27), (x + 18 * k, b - 31 + 5 * q), h], shade(c, 0.9), 6)
        for a in (-5, 0, 5):
            p.line([(h[0] + a * 0.5, h[1]), (h[0] + a, h[1] - 6)], BLACK, 3)
    p.oval(x - 15, b - 38, x + 15, b - 2, c).oval(x - 9, b - 30, x + 9, b - 5, shade(c, 1.4), None)
    for k in (-1, 1):
        p.disc(x - 2 + 10 * k, b - 55, 4, shade(c, 0.8))
    p.oval(x - 18, b - 57, x + 13, b - 32, shade(c, 1.12))
    p.oval(x - 20, b - 46, x - 6, b - 35, shade(c, 1.4))
    p.disc(x - 18, b - 43, 2, BLACK)
    for u in (-9, 3):
        p.disc(x + u, b - 48, 2, BLACK)
        p.line([(x + u - 3, b - 54 + (2 if u < 0 else 0)), (x + u + 3, b - 54 + (0 if u < 0 else 2))], BLACK, 2)
    p.d.chord([x - 15, b - 42, x - 3, b - 33 + int(3 * (1 - q))], 0, 180, fill=(140, 40, 50), outline=BLACK)
    for u in (-12, -7):
        p.d.polygon([(x + u - 1, b - 38), (x + u + 2, b - 38), (x + u, b - 35)], fill=WHITE)
    return p


# ------------------------------------------------- the witch of Endor's house

def samuel(i=0):
    """An old man comes up out of the earth, wrapped in a robe (1 Samuel 28:14), in slippers, with a candle: "Why have you
    disturbed me?\""""
    p = Pic(112, 142)
    x, y = 52, (0, -2, -3, -1)[i % 4]
    veil = (226, 238, 250, 232)
    k = (0, 3, 0, -3)[i % 4]
    hem = [(x - 30 + k, 128), (x - 22 + k, 118), (x - 14 + k, 130), (x - 5 + k, 119), (x + 4 + k, 131), (x + 13 + k, 119), (x + 22 + k, 129), (x + 30 + k, 120)]
    p.poly([(x - 18, 56 + y), (x + 18, 56 + y), (x + 28, 74 + y)] + hem[::-1] + [(x - 28, 74 + y)], veil)
    for a in (-12, 0, 12):
        p.line([(x + a * 0.6, 66 + y), (x + a * 1.5 + k, 116)], (176, 196, 222), 2)
    for s in (-1, 1):                                                       # the slippers
        p.oval(x + s * 12 - 9 + k, 124, x + s * 12 + 9 + k, 137, (226, 110, 120)).disc(x + s * 12 + k, 126, 4, WHITE)
    head(p, x, 38 + y, 16, (214, 226, 240), "angry" if i % 4 else "wide", 0, "sad", beard=((250, 252, 255), "long"))
    p.d.chord([x - 16, 22 + y, x + 16, 54 + y], 200, 340, fill=(250, 252, 255), outline=BLACK)
    hat(p, x, 38 + y, 16, "night", (150, 176, 224))
    rope(p, [(x - 20, 64 + y), (x - 30, 78 + y), (x - 16, 84 + y)], (206, 220, 240), 8)
    hx, hy = x + 36, 70 + y                                                 # a candle on its saucer
    rope(p, [(x + 20, 64 + y), (x + 32, 80 + y), (hx, hy + 10)], (206, 220, 240), 8)
    p.oval(hx - 11, hy + 6, hx + 11, hy + 14, BRASS).box(hx - 3, hy - 10, hx + 3, hy + 9, WHITE)
    q = flame(i % 3)
    p.paste(q, int(hx - 8), int(hy - 31))
    return p


def witch(i=0):
    """She stirs, and is as frightened as he is (28:12)."""
    p = Pic(96, 112)
    x = 42
    ground(p, x, 104, 20)
    c = (74, 60, 96)
    body(p, x, 54, 98, 14, 20, c, belt=(120, 200, 110))
    head(p, x, 38, 13, (190, 214, 150), "wide", 2, "o", hair=((230, 226, 236), "long"))
    p.poly([(x + 1, 38), (x + 9, 44), (x + 1, 45)], (170, 196, 130))
    hat(p, x, 38, 13, "witch", (58, 46, 78))
    s = (-5, 5)[i % 2]
    p.line([(x + 20 + s, 106), (x + 34 - s, 44)], BLACK, 7).line([(x + 20 + s, 105), (x + 34 - s, 45)], WOOD, 4)
    arm(p, x + 13, 60, [(8, 8), (16 - s * 0.4, 10)], c, (190, 214, 150))
    arm(p, x - 13, 60, [(4, 14), (32 + s * 0.3, 20)], c, (190, 214, 150))
    return pic_of(p.im.crop((0, 0, 96, 84)))                                # (one sees no more of her: there her room ends)


def cat(i=0):
    """Black. One sees its eyes first."""
    p = Pic(58, 66)
    c = (38, 34, 46)
    rope(p, curve((40, 54), (56, 50), (50, 26 + 4 * i), 8), c, 5)
    p.poly([(12, 60), (16, 34), (28, 28), (40, 34), (44, 60)], c)
    p.oval(12, 10, 42, 38, c).poly([(13, 20), (13, 3), (24, 12)], c).poly([(41, 20), (41, 3), (30, 12)], c)
    for k in (-1, 1):
        u = 27 + 7 * k
        p.oval(u - 5, 17, u + 5, 28, (150, 250, 120))
        p.d.ellipse([u - 1 + 2 * i - 1, 18, u + 1 + 2 * i - 1, 27], fill=BLACK)
    p.poly([(25, 28), (29, 28), (27, 31)], PINK)
    for k in (-1, 1):
        p.line([(27 + 6 * k, 30), (27 + 18 * k, 28)], (220, 220, 230)).line([(27 + 6 * k, 32), (27 + 17 * k, 34)], (220, 220, 230))
        p.oval(27 + 8 * k - 6, 55, 27 + 8 * k + 5, 63, c)
    return p


def brew(i=0):
    """It seethes in the great cauldron."""
    p = Pic(236, 100)
    rng = np.random.default_rng(3)
    for j in range(16):
        a, r = rng.uniform(0, 6.28), rng.uniform(0.1, 0.92)
        x, y = 118 + 100 * r * math.cos(a), 52 + 34 * r * math.sin(a)
        k = (int(rng.integers(0, 3)) + i) % 3
        q = (3, 6, 9)[k] * rng.uniform(0.8, 1.2)
        if k < 2:
            p.d.ellipse([x - q, y - q, x + q, y + q], fill=(176, 244, 120), outline=(60, 130, 50))
            p.d.ellipse([x - q * 0.5, y - q * 0.6, x, y - q * 0.1], fill=(240, 255, 220))
        else:
            p.d.ellipse([x - q, y - q * 0.6, x + q, y + q * 0.6], outline=(190, 250, 140), width=2)
    bone = [(70, 46), (104, 58)]
    if i != 1:
        p.line(bone, BLACK, 8).line(bone, CREAM, 6)
        for x, y in bone:
            for s in (-3, 3):
                p.disc(x, y + s, 4, CREAM)
    p.d.arc([150, 34, 172, 52], 180, 360, fill=(226, 60, 60), width=4)       # a rubber duck's cousin
    return p


def false_nose():
    """Saul disguised himself (28:8): with spectacles, a nose and a moustache. The crown he forgot."""
    p = Pic(150, 100)
    x = 70
    p.poly([(x - 24, 56), (x + 24, 56), (x + 34, 98), (x - 34, 98)], (120, 100, 76))
    head(p, x, 40, 16, (222, 200, 170), "wide", -1, "sad", hair=(GREY, "sides"), beard=(GREY, "full"))
    for k in (-1, 1):
        p.d.ellipse([x + k * 7 - 7, 32, x + k * 7 + 7, 46], outline=BLACK, width=3)
    p.line([(x - 2, 38), (x + 2, 38)], BLACK, 3)
    p.oval(x - 5, 40, x + 6, 52, (246, 150, 130))
    for k in (-1, 1):
        p.poly([(x, 50), (x + k * 15, 52), (x + k * 9, 58), (x, 55)], (60, 40, 34))
    p.poly([(x - 21, 30), (x - 17, 16), (x, 8), (x + 17, 16), (x + 21, 30), (x, 25)], (126, 116, 96))     # a hood, and what looks out of it
    p.poly([(x - 11, 13), (x - 13, 0), (x - 5, 6), (x, -2), (x + 5, 6), (x + 13, 0), (x + 11, 13)], GOLD)
    for k in (-1, 1):
        rope(p, [(x + k * 24, 62), (x + k * 28, 80), (x + k * 12, 84)], (120, 100, 76), 8)
        p.disc(x + k * 10, 84, 5, (222, 200, 170))
    p.poly([(x - 7, 78), (x + 7, 78), (x + 5, 92), (x - 5, 92)], WHITE)
    return p


# ------------------------------------------------ on his hands and feet

def philistine_up(i=0):
    """Two of them lie on the edge and look down: "Look, the Hebrews are crawling out of the holes!" (1 Samuel 14:11)"""
    p = Pic(150, 84)
    for k, (x, c, how) in enumerate(((42, WINE, "grin"), (104, (90, 80, 140), "sing"))):
        y = 34 + (3 if (k + i) % 2 else 0)
        p.poly([(x - 20, 4), (x + 20, 4), (x + 16, y + 8), (x - 16, y + 8)], c)
        head(p, x, y + 6, 14, [TAN, BROWN][k], "glad" if k == 0 else "wide", (2, -2)[k], how, beard=((60, 44, 38), "full") if k else None)
        hat(p, x, y + 6, 14, "crest", [(226, 90, 60), (240, 190, 60)][k])
        rope(p, [(x - 18, 16), (x - 24, 36), (x - 20, 52)], shade(c, 0.85), 8)
        p.disc(x - 20, 54, 5, [TAN, BROWN][k])
        if k == 0:
            rope(p, [(x + 18, 16), (x + 25, 36), (x + 24, 60 + 3 * i)], shade(c, 0.85), 8)
            p.disc(x + 24, 63 + 3 * i, 5, TAN)
        else:
            rope(p, [(x + 18, 16), (x + 24, 36), (x + 18, 50)], shade(c, 0.85), 8)
            p.disc(x + 18, 53, 5, BROWN)
    return p


def bees(i=0):
    p = Pic(64, 44)
    for k, (x, y) in enumerate(((12, 14), (34, 30), (50, 10))):
        y += (2, -2)[(i + k) % 2]
        for s in (-1, 1):
            p.d.ellipse([x + 3 * s - 4, y - 9 + (2 if i else 0), x + 3 * s + 4, y - 1], fill=(236, 246, 255, 210), outline=(120, 130, 150))
        p.oval(x - 7, y - 4, x + 7, y + 5, (250, 206, 50))
        for u in (-2, 2):
            p.line([(x + u, y - 4), (x + u, y + 4)], BLACK, 2)
        p.dot(x + 5, y - 1, BLACK)
    return p


def mattress(i=0):
    """His armour-bearer and a friend are ready for everything."""
    p = Pic(210, 112)
    ground(p, 105, 104, 92, 7)
    for x, c, s in ((30, (80, 130, 90), 1), (180, (190, 120, 60), -1)):
        body(p, x, 46, 98, 13, 16, c, belt=DARKWOOD)
        head(p, x, 32, 12, [TAN, SKIN][s < 0], "wide", 0, "o", hair=([(60, 44, 36), (150, 90, 50)][s < 0], "cap"))
        p.d.ellipse([x - 6, 27, x - 4, 29], fill=BLACK)
        rope(p, [(x + s * 12, 52), (x + s * 24, 62 - 2 * i), (x + s * 30, 58 - 2 * i)], shade(c, 0.85), 8)
        p.disc(x + s * 31, 57 - 2 * i, 5, [TAN, SKIN][s < 0])
    y = 50 - 2 * i
    top = [(56 + 98 * k / 10, y + 9 * math.sin(math.pi * k / 10)) for k in range(11)]
    low = [(x, v + 24) for x, v in top]
    p.poly(top + low[::-1], (250, 246, 236))
    for k in range(1, 10, 2):
        x, v = top[k]
        p.d.polygon([(x - 5, v + 1), (x + 5, v + 1), (x + 5, v + 23), (x - 5, v + 23)], fill=(90, 140, 210))
    p.line(top, BLACK).line(low, BLACK)
    for x, v in (top[0], top[-1]):
        p.line([(x, v), (x, v + 24)], BLACK)
    return p


# --------------------------------------------------- the red canyon

def cook(i=0):
    """Lunch is ready as soon as somebody rings."""
    p = Pic(120, 122)
    x = 38
    ground(p, 58, 114, 50, 7)
    body(p, x, 50, 104, 15, 18, WHITE, apron=(236, 240, 246), belt=RED)
    head(p, x, 34, 14, TAN, "glad", 1, "grin", beard=((70, 50, 40), "tash"), blush=True)
    hat(p, x, 34, 14, "chef")
    # the pot on its fire
    p.poly([(60, 106), (72, 88), (78, 98), (86, 84), (94, 98), (102, 88), (110, 106)], (244, 130, 40), None)
    p.poly([(70, 106), (78, 96), (86, 92), (94, 98), (101, 106)], (255, 220, 90), None)
    p.poly([(58, 62), (112, 62), (108, 94), (62, 94)], (74, 76, 92)).oval(56, 54, 114, 70, (104, 106, 124)).oval(62, 57, 108, 67, (196, 120, 60))
    s = (-7, 6)[i % 2]
    for a, b in ((74, 62), (90, 60), (99, 64)):
        p.disc(a, b, 2, [(240, 90, 70), (120, 190, 90), (250, 230, 160)][(a + i) % 3], None)
    p.line([(82 + s, 64), (68, 34)], BLACK, 6).line([(82 + s, 64), (68, 34)], WOOD, 4)
    arm(p, x + 14, 56, [(9, -4), (29, -20)], (226, 230, 238), TAN, 7)
    arm(p, x - 14, 56, [(-7, 10), (2, 20)], (226, 230, 238), TAN, 7)
    return p


def steam(i=0):
    p = Pic(50, 52)
    for k, (x, r) in enumerate(((16, 6), (30, 8), (22, 5))):
        y = 44 - ((i * 13 + k * 17) % 40)
        p.d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 60 + 3 * y))
    return p


# -------------------------------------------------- Goliath of Gath

def scales(p, x0, y0, x1, y1, c=BRONZE, s=13):
    """A coat of mail (1 Samuel 17:5)."""
    p.d.rectangle([x0, y0, x1, y1], fill=shade(c, 0.8))
    for j, y in enumerate(range(int(y0) - s // 2, int(y1) + 1, s * 2 // 3)):
        for x in range(int(x0) - (s // 2 if j % 2 else 0), int(x1) + 1, s):
            q = [max(x0, x), max(y0, y), min(x1, x + s), min(y1, y + s)]
            if q[2] - q[0] > 3 and q[3] - q[1] > 3:
                p.d.chord([x, y - s * 0.4, x + s, y + s], 0, 180, fill=shade(c, 1.12 if j % 2 else 1.0), outline=shade(c, 0.6))


HAIRS, PLUME = (74, 42, 34), (190, 44, 40)


def giant_head(p, at, how="calm"):
    """Goliath's head. [at]: (steps from the middle of his picture as he stands, in pixels) -> where that is here. His helmet is too
    small, as they always are for him: below it lies his forehead, bare and as broad as a barn door."""
    (kx, ky) = at(1, 1)[0] - at(0, 0)[0], at(1, 1)[1] - at(0, 0)[1]
    k = (kx + ky) / 2

    def oval(u0, v0, u1, v1, c, line=BLACK):
        (a, b), (x, y) = at(u0, v0), at(u1, v1)
        p.d.ellipse([a, b, x, y], fill=c, outline=line)

    def poly(pts, c, line=BLACK):
        p.poly([at(*q) for q in pts], c, line)

    w = lambda v: max(1, int(round(v * k)))
    for i in range(9):                                                      # the crest on his helmet
        a = math.radians(202 + i * 17)
        poly([(-3 + 18 * math.cos(a - 0.14), -52 + 14 * math.sin(a - 0.14)), (-3 + 37 * math.cos(a), -52 + 34 * math.sin(a)), (-3 + 18 * math.cos(a + 0.14), -52 + 14 * math.sin(a + 0.14))],
             PLUME if i % 2 else (232, 80, 60))
    oval(22, -9, 36, 7, TAN)                                                # an ear
    oval(-34, -48, 28, 21, TAN)
    (a, b), (x, y) = at(-35, -32), at(29, 37)                               # his beard, all around the chin
    p.d.chord([a, b, x, y], 6, 174, fill=HAIRS, outline=BLACK)
    for i in range(7):
        u = -29 + i * 7.6
        v = 28 + 8 * math.sin(math.pi * (i + 0.8) / 7.6)
        poly([(u, v - 6), (u + 7.6, v - 6), (u + 3, v + 7)], HAIRS, None)
    # the forehead shines
    p.line([at(*q) for q in curve((-25, -23), (-23, -35), (-10, -38), 8)], shade(TAN, 1.55), w(3))
    if how != "ko":
        for v in (-19, -13):                                                # what makes him so angry
            p.line([at(*q) for q in curve((-19, v), (-5, v - 5), (12, v), 8)], shade(TAN, 0.78), w(1.6))
    (a, b), (x, y) = at(-29, -74), at(23, -22)                              # the helmet: a little pot on top of it all, tied on
    for s, u in ((-1, -29), (1, 23)):
        p.line([at(u, -42), at(u + 3 * s + (2 if s > 0 else 0), -12), at(u + 1.5 * s + (1 if s > 0 else 0), 8)], BLACK, w(5)).line([at(u, -42), at(u + 3 * s + (2 if s > 0 else 0), -12), at(u + 1.5 * s + (1 if s > 0 else 0), 8)], (140, 86, 50), w(3))
    p.d.chord([a, b, x, y], 180, 360, fill=BRONZE, outline=BLACK)
    (a, b), (x, y) = at(-24, -70), at(4, -40)
    p.d.arc([a, b, x, y], 195, 265, fill=shade(BRONZE, 1.7), width=w(4))
    (a, b), (x, y) = at(-32, -48), at(26, -41)
    p.box(a, b, x, y, shade(BRONZE, 0.8))
    for u in (-26, -14, -3, 8, 20):
        q = at(u, -44.5)
        p.disc(q[0], q[1], 1.5 * k, shade(BRONZE, 1.45), None)
    # brows, eyes, a nose
    if how == "ko":
        for u in (-18, 6):
            oval(u - 8, -6, u + 8, 9, WHITE)
            for e in (-1, 1):
                p.line([at(u - 4.5, 1.5 - 4.5 * e), at(u + 4.5, 1.5 + 4.5 * e)], BLACK, w(2.4))
    else:
        for u0, u1 in ((-24, -11), (-1, 12)):
            oval(u0, -4, u1, 8, WHITE)
            q = at(u0 + 4, 3)
            p.disc(q[0], q[1], 2.4 * k, BLACK)
        poly([(-30, -9), (-7, -1), (-6, -1), (18, -9), (18, -3), (-5, 4), (-8, 4), (-30, -3)], HAIRS)
    oval(-21, 4, -3, 19, shade(TAN, 0.86))
    if how == "calm":                                                       # one tooth is enough
        p.line([at(-22, 25), at(1, 24)], BLACK, w(3))
        poly([(-13, 24), (-8, 24), (-10, 19)], WHITE)
    elif how == "roar":
        (a, b), (x, y) = at(-22, 18), at(4, 36)
        p.d.ellipse([a, b, x, y], fill=(120, 36, 40), outline=BLACK)
        for u in (-15, -9, -3):
            (a, b), (x, y) = at(u - 3, 18), at(u + 3, 23)
            p.box(a, b, x, y, WHITE)
    else:
        (a, b), (x, y) = at(-22, 16), at(4, 36)
        p.d.chord([a, b, x, y], 0, 180, fill=(120, 36, 40), outline=BLACK)
        (a, b), (x, y) = at(-9, 21), at(6, 41)
        p.d.pieslice([a, b, x, y], 0, 180, fill=(240, 130, 130), outline=BLACK)
        for u, v in ((-15, -31), (10, -32), (-3, -18)):                     # (smaller than the game's on him who stands: they may not hide his face)
            for c, t in ((BLACK, 6.4), ((250, 226, 190), 4.4)):
                for e in (-1, 1):
                    p.line([at(u - 5, v - 5 * e), at(u + 5, v + 5 * e)], c, w(t))


def beam(p, x0, y0, x1, y1, k=1.0):
    """His spear, whose shaft is like a weaver's beam (17:7), from its lower end to its point."""
    ux, uy = (x1 - x0), (y1 - y0)
    n = math.hypot(ux, uy)
    ux, uy = ux / n, uy / n
    for w, c in ((11 * k + 2, BLACK), (11 * k, (170, 110, 62))):
        p.line([(x0, y0), (x1 - ux * 20 * k, y1 - uy * 20 * k)], c, int(round(w)))
    a, b = x0 + ux * 0.5, y0 + uy * 0.5
    p.line([(a - uy * 5.5 * k, b + ux * 5.5 * k), (a + uy * 5.5 * k, b - ux * 5.5 * k)], BLACK)
    for i in range(int((n - 32 * k) / (14 * k))):
        a, b = x0 + ux * (8 + 14 * i) * k, y0 + uy * (8 + 14 * i) * k
        p.line([(a - uy * 5 * k - ux * 3 * k, b + ux * 5 * k - uy * 3 * k), (a + uy * 5 * k + ux * 3 * k, b - ux * 5 * k + uy * 3 * k)], (232, 196, 130), int(round(3 * k)))
    a, b = x1 - ux * 26 * k, y1 - uy * 26 * k
    p.poly([(x1, y1), (a - uy * 12 * k, b + ux * 12 * k), (a + ux * 6 * k, b + uy * 6 * k), (a + uy * 12 * k, b - ux * 12 * k)], STEEL)


def coat(p, x0, y0, x1, y1, r, s=13):
    """His coat of mail, with round shoulders."""
    rbox(p, x0, y0, x1, y1, r, BRONZE)
    q = Pic(p.w, p.h)
    scales(q, x0, y0, x1, y1, BRONZE, s)
    m = Image.new("L", p.im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], r, fill=255)
    p.im.paste(q.im, (0, 0), Image.composite(q.im.getchannel("A"), Image.new("L", p.im.size, 0), m))
    p.d = ImageDraw.Draw(p.im)


def goliath(throws=False):
    """Four cells tall, all in bronze; he stands and looks to the left. A stone counts in the row of the picture's middle and in the two
    beside it: that is his head. The game puts plasters on it, there where the stones have hit him, and counts them above it."""
    p = Pic(178, 240)
    cx, cy = 89, 120
    at = lambda u, v: (cx + u, cy + v)
    p.d.ellipse([cx - 58, cy + 97, cx + 62, cy + 119], fill=(0, 0, 0, 70))
    # his far arm
    if not throws:
        rope(p, [at(35, 36), at(50, 55), at(45, 76)], shade(TAN, 0.9), 19)
        p.disc(cx + 44, cy + 80, 12, shade(TAN, 0.9))
        p.box(cx + 35, cy + 60, cx + 59, cy + 69, BRONZE)
    # legs in greaves of brass, sandals as big as boats
    for x in (cx - 24, cx + 14):
        rope(p, [(x + 6, cy + 78), (x + 6, cy + 96)], TAN, 18)
        rbox(p, x - 5, cy + 84, x + 17, cy + 104, 6, BRONZE)
        p.line([(x + 2, cy + 88), (x + 2, cy + 100)], shade(BRONZE, 1.5), 3)
        p.poly([(x - 17, cy + 112), (x - 8, cy + 101), (x + 17, cy + 101), (x + 19, cy + 112)], DARKWOOD)
        for t in range(3):
            p.disc(x - 12 + 5 * t, cy + 109, 3.4, TAN)
    coat(p, cx - 40, cy + 15, cx + 42, cy + 66, 13)
    p.box(cx - 39, cy + 58, cx + 41, cy + 67, DARKWOOD).box(cx - 8, cy + 56, cx + 8, cy + 69, GOLD)
    for i in range(7):                                                      # his kilt
        x = cx - 37 + i * 11
        p.poly([(x, cy + 67), (x + 11, cy + 67), (x + 10, cy + 84), (x + 5, cy + 88), (x + 1, cy + 84)], PLUME if i % 2 else shade(PLUME, 0.8))
    giant_head(p, at, "roar" if throws else "calm")

    # his spear, with the arm that holds it
    if throws:
        beam(p, cx + 87, cy - 58, cx - 86, cy - 58)                          # (over his helmet: his forehead is to be seen)
        rope(p, [(cx + 36, cy + 30), (cx + 60, cy - 6), (cx + 48, cy - 54)], TAN, 19)
        p.disc(cx + 47, cy - 58, 12, TAN).box(cx + 47, cy - 32, cx + 68, cy - 23, BRONZE)
        rope(p, [(cx - 35, cy + 32), (cx - 60, cy + 40), (cx - 74, cy + 22)], TAN, 18)
        p.disc(cx - 75, cy + 18, 11, TAN)
    else:
        beam(p, cx - 57, cy + 110, cx - 57, cy - 84)
        rope(p, [(cx - 33, cy + 32), (cx - 48, cy + 50), (cx - 56, cy + 42)], TAN, 18)
        p.disc(cx - 57, cy + 40, 12, TAN).box(cx - 54, cy + 44, cx - 35, cy + 53, BRONZE)
    return p


def bearer():
    """The man who carries Goliath's shield before him (17:7): it is his front door. It faces left; he peeps past it."""
    p = Pic(78, 158)
    p.d.ellipse([6, 144, 74, 157], fill=(0, 0, 0, 70))
    c = (226, 178, 60)
    for x in (48, 60):
        rope(p, [(x, 124), (x, 146)], TAN, 8)
        p.oval(x - 8, 142, x + 6, 152, DARKWOOD)
    p.poly([(38, 54), (62, 54), (68, 64), (70, 130), (36, 130)], c)
    p.box(38, 100, 70, 106, DARKWOOD)
    head(p, 50, 38, 15, TAN, "wide", -3, "o", beard=((110, 70, 40), "full"))
    hat(p, 50, 38, 15, "crest", (240, 100, 60))
    d = (182, 52, 52)
    p.poly([(6, 12), (40, 4), (40, 146), (6, 154)], shade(d, 0.62))         # the frame, and the door in it
    p.poly([(9, 15), (37, 8), (37, 142), (9, 149)], d)
    def panel(y0, y1, k=1.0):
        s = lambda x, y: (x, y - (x - 9) * 0.25)
        p.poly([s(14, y0), s(32, y0), s(32, y1), s(14, y1)], shade(d, 0.78 * k))
        p.poly([s(16, y0 + 3), s(30, y0 + 3), s(30, y1 - 3), s(16, y1 - 3)], shade(d, 1.16 * k), None)
    panel(20, 48)
    panel(94, 140)
    text(p, 23, 26, "1", GOLD, 2)
    p.poly([(12, 72), (34, 66), (34, 77), (12, 83)], GOLD)                 # letter box, bell, knob
    p.poly([(15, 75), (31, 71), (31, 74), (15, 78)], (60, 40, 30), None)
    p.disc(31, 88, 4, GOLD)
    p.disc(14, 60, 5, GOLD).disc(14, 60, 2, (250, 250, 250), None)
    p.line([(10, 18), (10, 146)], shade(d, 1.5), 2)
    for y in (62, 108):                                                     # his hands
        rbox(p, 34, y, 48, y + 12, 5, TAN)
        for k in (4, 8):
            p.line([(35, y + k), (41, y + k)], shade(TAN, 0.6))
    return p


def goliath_down():
    """He lies across the brook: his hands hold on to David's bank, his boots lie on his own. A bridge, ten cells long and two wide. (Drawn
    with his head up and laid down at the end. While he falls the game makes his standing picture 2.2 times as large, and brings its middle to
    the middle of this one: so his head, his belt and his soles lie here where they are at that moment.)"""
    W_, H_ = 316, 516
    p = Pic(W_, H_)
    cx, cy = W_ // 2, H_ // 2
    kx, ky = 2.0, 2.2
    at = lambda u, v: (cx + u * kx, cy + v * ky)
    beam(p, cx - 134, cy + 240, cx - 134, cy - 184, 2.1)                    # it floats beside him
    for k in (-1, 1):                                                       # legs, greaves, sandals
        rope(p, [(cx + k * 32, cy + 160), (cx + k * 32, cy + 205)], TAN, 40)
        rbox(p, cx + k * 32 - 22, cy + 176, cx + k * 32 + 22, cy + 216, 10, BRONZE)
        p.line([(cx + k * 32 - 10, cy + 184), (cx + k * 32 - 10, cy + 208)], shade(BRONZE, 1.5), 5)
        rbox(p, cx + k * 34 - 24, cy + 208, cx + k * 34 + 24, cy + 246, 14, DARKWOOD)
        for t in range(4):
            p.disc(cx + k * 34 - 15 + 10 * t, cy + 242, 5.5, TAN)
        p.line([(cx + k * 34 - 22, cy + 222), (cx + k * 34 + 22, cy + 222)], (206, 158, 96), 5)
    coat(p, cx - 66, cy + 34, cx + 66, cy + 146, 26, 22)
    for i in range(9):                                                      # the kilt, and the belt over it
        u = cx - 63 + i * 14
        p.poly([(u, cy + 146), (u + 14, cy + 146), (u + 12, cy + 184), (u + 7, cy + 193), (u + 2, cy + 184)], PLUME if i % 2 else shade(PLUME, 0.8))
    p.box(cx - 66, cy + 129, cx + 66, cy + 148, DARKWOOD).box(cx - 16, cy + 125, cx + 16, cy + 152, GOLD)
    for k in (-1, 1):                                                       # he wanted to catch himself: his hands hold on to the bank
        shoulder, elbow, hand = (cx + k * 57, cy + 60), (cx + k * 94, cy - 74), (cx + k * 27, cy - 216)
        rope(p, [shoulder, elbow, hand], TAN, 33)
        n = math.hypot(elbow[0] - hand[0], elbow[1] - hand[1])
        ux, uy = (elbow[0] - hand[0]) / n, (elbow[1] - hand[1]) / n         # a ring of brass around each wrist
        a, b = (hand[0] + 44 * ux, hand[1] + 44 * uy), (hand[0] + 66 * ux, hand[1] + 66 * uy)
        p.poly([(a[0] - 21 * uy, a[1] + 21 * ux), (a[0] + 21 * uy, a[1] - 21 * ux), (b[0] + 21 * uy, b[1] - 21 * ux), (b[0] - 21 * uy, b[1] + 21 * ux)], BRONZE)
        for u in (-15, -5, 5, 15):
            rope(p, [(hand[0] + u, cy - 224), (hand[0] + u * 1.15, cy - 243)], TAN, 9)
        p.disc(hand[0], cy - 214, 22, TAN)
    giant_head(p, at, "ko")
    im = p.im.transpose(Image.ROTATE_90)                                    # his head to the left
    # the water foams around him, but for his hands and his boots, which lie on dry land
    out = Image.new("RGBA", (im.width + 16, im.height + 16), CLEAR)
    a = np.zeros((out.height, out.width), bool)
    a[8:-8, 8:-8] = np.asarray(im)[..., 3] > 0
    f = np.array(out)
    for r, col in ((8, (206, 236, 248, 255)), (5, (255, 255, 255, 255))):
        g = a.copy()
        for _ in range(r):
            n = g.copy()
            n[1:] |= g[:-1]; n[:-1] |= g[1:]; n[:, 1:] |= g[:, :-1]; n[:, :-1] |= g[:, 1:]
            g = n
        g[:, :36] = g[:, -22:] = False
        f[g & ~a] = col
    out = Image.fromarray(f)
    out.alpha_composite(im, (8, 8))
    return out


def splash(i=0):
    """The brook where he falls into it: a crown of water, its ripples, and nothing."""
    p = Pic(104, 104)
    white, blue = (255, 255, 255, 255), (176, 222, 240, 255)
    if i < 3:
        rng = np.random.default_rng(5)
        h, r = (34, 44, 22)[i], (26, 34, 40)[i]
        p.d.ellipse([52 - r - 8, 70, 52 + r + 8, 92], fill=blue)
        p.d.ellipse([52 - r, 73, 52 + r, 89], fill=white)
        for k in range(9):                                                  # a crown of water
            a = (k - 4) / 4.0
            x, y = 52 + a * r, 80 - 6 * (1 - a * a)
            u, v = 52 + a * (r + 12), y - h * (0.55 + 0.45 * rng.random()) * (1 - 0.35 * a * a)
            if i < 2:
                p.d.polygon([(x - 6, y), (u, v), (x + 6, y)], fill=blue)
                p.d.polygon([(x - 3, y), ((x + u) / 2, (y + v) / 2), (x + 3, y)], fill=white)
            q = 2 + 3 * rng.random()
            p.d.ellipse([u - q, v - 9 * i - q, u + q, v - 9 * i + q], fill=white if k % 2 else blue)
    elif i < 6:
        r = 30 + 7 * (i - 3)
        for q, c in ((0, blue), (3, white)):
            p.d.arc([52 - r + q, 80 - r * 0.32 + q, 52 + r - q, 80 + r * 0.32 - q], 20, 160, fill=c, width=2)
    return p


# The wall behind the giant (5 x 2 cells) comes down with him. It breaks along its joints: around these places (cells, from its upper left
# corner), and each piece goes so far, turning by so many degrees.
BREAKS = ((0.4, 0.4, 0.25, -1.75, -70), (0.6, 1.5, -0.1, 1.55, 95), (1.5, 0.5, -0.05, -1.55, 150), (1.6, 1.6, 0.05, 1.45, -40), (2.5, 0.4, -0.15, 2.85, 200),
          (2.6, 1.5, 0.35, 1.50, 65), (3.5, 0.5, 0.15, 2.15, -120), (3.6, 1.6, 0.1, 1.45, 130), (4.5, 0.4, 0.25, 2.55, 80), (4.6, 1.5, 0.35, 1.45, -160))


def wall_pieces():
    """[(picture, its middle, where that goes, by how many degrees)], in cells from the wall's upper left corner."""
    whole = Image.new("RGBA", (240, 96))
    for x in range(5):
        for y in range(2):
            whole.paste(base.jericho(0), (48 * x, 48 * y))
    yy, xx = np.mgrid[0:96, 0:240]
    row = yy // 16
    mid = (xx + 12 * (row % 2)) // 24 * 24 + 12 - 12 * (row % 2)            # every brick goes to the nearest of these places
    near = np.argmin([(mid / 48 - x) ** 2 + 1.4 * ((row * 16 + 8) / 48 - y) ** 2 for x, y, *_ in BREAKS], axis=0)
    out = []
    for i, (_, _, dx, dy, deg) in enumerate(BREAKS):
        m = near == i
        ys, xs = np.nonzero(m)
        x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        a = np.array(whole)
        a[~m] = 0
        q = Image.new("RGBA", (x1 - x0 + 2, y1 - y0 + 2))
        q.paste(Image.fromarray(a).crop((x0, y0, x1, y1)), (1, 1))
        x, y = (x0 + x1) / 96, (y0 + y1) / 96
        q = pic_of(q).outline((104, 78, 46, 255))                           # (as long as it stands they are but joints)
        for here, u in ((x0 == 0, 2), (x1 == 240, x1 - x0 - 1)):            # its two ends are thick and black, as with all that is solid
            if here:
                q.box(u - 1, 1, u + 1, y1 - y0, BLACK, None)
        out.append((q, (x, y), (x + dx, y + dy), deg))
    return out


def rubble():
    """The wall as it lies there afterwards. (Its middle is the wall's middle.)"""
    p = Pic(480, 360)
    for q, _, (x, y), deg in wall_pieces():
        im = turned(q, deg)
        X, Y = 120 + x * 48, 132 + y * 48
        p.im.alpha_composite(shadow(im, 50), (int(round(X - im.width / 2)) + 4, int(round(Y - im.height / 2)) + 6))
        p.im.alpha_composite(im, (int(round(X - im.width / 2)), int(round(Y - im.height / 2))))
    p.d = ImageDraw.Draw(p.im)
    return p


def dust(i=0):
    """What a wall leaves in the air."""
    p = Pic(330, 190)
    if i < 5:
        rng = np.random.default_rng(11)
        for k in range(26):
            a = rng.uniform(0, 6.28)
            x, y = 165 + (60 + 16 * i) * math.cos(a) * rng.uniform(0.4, 1.3), 95 + (30 + 9 * i) * math.sin(a) * rng.uniform(0.4, 1.3)
            r = rng.uniform(13, 24) * (1 - 0.13 * i)
            p.d.ellipse([x - r, y - r, x + r, y + r], fill=(236, 214, 170, 215 - 38 * i))
    return p


def little_bird(i=0):
    """It has found a place to sit: his nose."""
    p = Pic(44, 42)
    c = (90, 160, 220)
    y = (0, 2)[i % 2]
    p.line([(18, 30), (18, 37)], (240, 160, 50), 2).line([(24, 30), (24, 37)], (240, 160, 50), 2)
    p.poly([(30, 22), (43, 16), (40, 26)], shade(c, 0.8))
    p.oval(10, 12 + y, 34, 32, c).oval(13, 20 + y, 26, 31, (250, 240, 220), None)
    p.disc(14, 11 + y, 8, c).dot(12, 9 + y, BLACK).dot(12, 10 + y, BLACK).dot(11, 10 + y, BLACK)
    p.poly([(7, 10 + y), (0, 13 + y), (7, 15 + y)], (240, 160, 50))
    p.d.arc([17, 14 + y, 32, 28], 200, 20, fill=shade(c, 0.6), width=2)
    return p


def dizzy(i=0):
    """He sees stars."""
    p = Pic(120, 62)
    for k in range(5):
        a = 2 * math.pi * (k / 5 + i / 20)
        x, y = 60 + 48 * math.cos(a), 31 + 20 * math.sin(a)
        r = 8 + 3 * math.sin(a)
        p.poly(star_points(x, y, r, r * 0.45, 5), (255, 224, 70))
    return p


def door_down(i=0):
    """The shield as big as a front door: its bearer has run away, and it lies over the ditch now, a plank for whoever wants
    to go on. Now and then its bell still rings. (The door is the middle of this picture.)"""
    p = Pic(188, 212)
    d = (182, 52, 52)
    x0, y0, x1, y1 = 14, 54, 174, 158                                       # it lies with its lower end to the left
    p.box(x0 + 5, y0 + 9, x1 + 5, y1 + 8, (0, 0, 0, 60), None)
    p.box(x0, y0, x1, y1, shade(d, 0.62)).box(x0 + 5, y0 + 5, x1 - 5, y1 - 5, d)
    p.line([(x0 + 7, y0 + 7), (x1 - 7, y0 + 7)], shade(d, 1.45), 2)
    for a, b, c, e in ((24, 66, 78, 100), (24, 112, 78, 146), (112, 66, 164, 100), (112, 112, 164, 146)):
        p.box(a, b, c, e, shade(d, 0.80)).box(a + 4, b + 4, c - 4, e - 4, shade(d, 1.18))
    p.box(88, 88, 102, 124, GOLD).box(93, 93, 97, 119, (60, 40, 30))         # letter box, knob, bell, number
    p.disc(95, 142, 6, GOLD).disc(95, 71, 6, GOLD).disc(95, 71, 2.4, WHITE, None)
    q = Pic(24, 24)
    text(q, 11, 3, "1", GOLD, 2)
    p.paste(q.im.transpose(Image.ROTATE_90), 128, 72)
    if i % 4 < 2:
        q = bubble(["ding dong"], tail=-1)
        p.paste(q, 78, 6 if i % 4 else 9)
    return p


def shieldman(i=0, joy=False, k=0):
    """Israel's bravest, behind his shield: one sees no more than his eyes. When the giant has fallen, he always knew it."""
    p = Pic(62, 92)
    x = 31
    c = [BLUE, GREEN, WINE, TEAL][k % 4]
    y = 0 if joy else (6, 0)[i % 2]
    if joy:
        j = (0, -5)[i % 2]
        body(p, x, 48 + j, 84, 13, 16, c, belt=GOLD)
        head(p, x, 34 + j, 13, [SKIN, TAN, BROWN][k % 3], "glad", lips="sing" if (i + k) % 2 else "grin", beard=((70, 50, 40), "full") if k % 2 else None)
        hat(p, x, 34 + j, 13, "helmet", c)
        for s in (-1, 1):
            arm(p, x + s * 12, 54 + j, [(s * 9, -10), (s * 7, -32)], shade(c, 0.85), [SKIN, TAN, BROWN][k % 3])
        return p
    head(p, x, 34 + y, 13, [SKIN, TAN, BROWN][k % 3], "wide", 3 if i % 2 else -2, "flat")
    hat(p, x, 34 + y, 13, "helmet", c)
    p.d.ellipse([3, 42, 59, 90], fill=(226, 186, 70), outline=BLACK)
    p.d.ellipse([8, 47, 54, 85], fill=c, outline=BLACK)
    for a in (0, math.pi / 3):                                              # David will be known by this star one day
        t = [(x + 15 * math.cos(-math.pi / 2 + a + q * 2 * math.pi / 3), 66 + 15 * math.sin(-math.pi / 2 + a + q * 2 * math.pi / 3)) for q in range(4)]
        p.d.line(t, fill=(250, 226, 120), width=3)
    return p


def joys(i=0, first=0):
    """Five of them in a row, beside themselves with joy."""
    p = Pic(int(4 * 52.8) + 62, 92)
    for k in range(5):
        p.paste(shieldman(i, True, first + k), int(k * 52.8), 0)
    return p


def picnic(i=0, oh=False):
    """The Philistines have come for the show, with sandwiches."""
    p = Pic(236, 150)
    p.poly([(16, 92), (218, 84), (232, 136), (6, 144)], (250, 246, 236))
    for a in range(1, 8):                                                   # a chequered cloth
        x0, x1 = 16 + 202 * a / 8, 6 + 226 * a / 8
        p.line([(x0, 92 - a), (x1, 144 - a)], (226, 90, 80), 4)
    for b in (0.25, 0.5, 0.75):
        p.line([(16 - 10 * b, 92 + 52 * b), (218 + 14 * b, 84 + 52 * b)], (226, 90, 80), 4)
    p.poly([(16, 92), (218, 84), (232, 136), (6, 144)], None)
    p.box(98, 100, 138, 126, (196, 144, 84)).box(94, 95, 142, 103, (216, 166, 104))
    p.d.arc([98, 74, 138, 118], 180, 360, fill=BLACK, width=5)
    p.d.arc([99, 75, 137, 117], 180, 360, fill=(196, 144, 84), width=3)
    for k, (x, y, c, s) in enumerate(((46, 34, WINE, TAN), (118, 26, (90, 80, 140), BROWN), (190, 32, (200, 120, 50), TAN))):
        j = (0, 2)[(i + k) % 2]
        p.poly([(x - 18, y + 24), (x + 18, y + 24), (x + 26, y + 64), (x - 26, y + 64)], c)
        for q in (-1, 1):
            p.oval(x + q * 15 - 11, y + 57, x + q * 15 + 11, y + 71, shade(c, 0.8))
        if oh:
            head(p, x, y + 10, 14, s, "wide", -3, "sing", beard=((60, 44, 38), "full") if k == 1 else None)
            for q in (-1, 1):
                arm(p, x + q * 16, y + 32, [(q * 8, -4), (q * 2 - q * 6, -22 + j)], shade(c, 0.85), s, 7)
        else:
            head(p, x, y + 10 + j, 14, s, "glad" if k != 1 else "dots", -3 if k == 1 else 0, "grin", beard=((60, 44, 38), "full") if k == 1 else None, blush=True)
            hx, hy = x - 12 + 4 * k, y + 36 - 9 * ((i + k) % 2)
            rope(p, [(x - 16, y + 32), (x - 24, y + 46), (hx - 6, hy + 4)], shade(c, 0.85), 7)
            rope(p, [(x + 16, y + 32), (x + 22, y + 46), (hx + 12, hy + 4)], shade(c, 0.85), 7)
            p.poly([(hx - 10, hy + 2), (hx + 14, hy + 2), (hx + 12, hy - 5), (hx - 8, hy - 5)], (230, 180, 110)).poly([(hx - 11, hy + 5), (hx + 15, hy + 5), (hx + 14, hy + 1), (hx - 10, hy + 1)], (120, 180, 80))
            p.poly([(hx - 10, hy + 10), (hx + 14, hy + 10), (hx + 14, hy + 5), (hx - 10, hy + 5)], (230, 180, 110))
            p.disc(hx - 9, hy + 5, 4, s).disc(hx + 14, hy + 5, 4, s)
        hat(p, x, y + 10 + (0 if oh else j), 14, "crest", [(240, 100, 60), (250, 200, 70), (120, 180, 210)][k])
    if oh:                                                                  # the sandwiches
        for x, y in ((66, 104), (160, 112), (206, 102)):
            p.poly([(x - 12, y), (x + 10, y - 4), (x + 12, y + 3), (x - 10, y + 8)], (230, 180, 110))
    return p


def score(a, b):
    """How it stands."""
    p = Pic(156, 74)
    rbox(p, 1, 1, 152, 58, 4, (54, 48, 66))
    text(p, 46, 9, "gath", (250, 206, 80), 2)
    text(p, 112, 9, "israel", (150, 200, 250), 2)
    text(p, 46, 31, str(a), WHITE, 3)
    text(p, 79, 31, ":", WHITE, 3)
    text(p, 112, 31, str(b), WHITE, 3)
    for x in (22, 126):
        p.box(x, 58, x + 6, 72, DARKWOOD)
    return p


# -------------------------------------------- the golden calf (Exodus 32)

def conga(i=0, n=4):
    """They dance around it, one behind the other."""
    p = Pic(52 * n + 40, 104)
    cs = [(230, 90, 80), (250, 190, 60), (90, 170, 200), (150, 100, 200), (110, 180, 100)]
    ss = [TAN, BROWN, SKIN, TAN, BROWN]
    for k in range(n - 1, -1, -1):
        x = 34 + 52 * k
        up = (i + k) % 2
        y = -5 if up else 0
        c = cs[(k + n) % 5]
        ground(p, x, 98, 17)
        for s in (-1, 1):                                                   # one leg flies out
            if (s > 0) == bool(up):
                rope(p, [(x + s * 6, 78 + y), (x + s * 18, 86 + y)], ss[k % 5], 7)
                p.oval(x + s * 21 - 6, 82 + y, x + s * 21 + 6, 92 + y, DARKWOOD)
            else:
                rope(p, [(x + s * 6, 78 + y), (x + s * 7, 92)], ss[k % 5], 7)
                p.oval(x + s * 7 - 7, 90, x + s * 7 + 5, 99, DARKWOOD)
        p.poly([(x - 11, 50 + y), (x + 11, 50 + y), (x + 17, 80 + y), (x - 17, 80 + y)], c)
        for q in (-9, 0, 9):
            p.d.ellipse([x + q - 2, 70 + y, x + q + 2, 74 + y], fill=shade(c, 1.6))
        head(p, x, 36 + y, 13, ss[k % 5], "glad", lips="sing" if up else "grin", hair=([(60, 40, 34), (110, 66, 40), (40, 34, 36)][k % 3], "long" if k % 2 else "cap"), beard=((70, 48, 40), "full") if k % 4 == 2 else None, blush=True)
        for a in range(5):                                                  # flowers in the hair
            p.disc(x - 11 + a * 5.5, 25 + y - 3 * math.sin(math.pi * a / 4), 3, [(250, 120, 140), (255, 255, 250), (250, 210, 80)][a % 3])
        if k:                                                               # hands on the one in front
            rope(p, [(x - 11, 55 + y), (x - 26, 54 + y), (x - 38, 57)], shade(c, 0.85), 6)
            p.disc(x - 39, 57, 4, ss[k % 5])
        else:
            for s in (-1, 1):
                rope(p, [(x + s * 11, 55 + y), (x + s * 18, 44 + y), (x + s * 17, 28 - y)], shade(c, 0.85), 6)
                p.disc(x + s * 17, 26 - y, 4, ss[0])
    return p


def twinkle(i=0):
    """Gold in the sun."""
    p = Pic(34, 34)
    r = (0, 6, 15, 9)[i % 4]
    if r:
        p.poly(star_points(17, 17, r, r * 0.22, 4), (255, 255, 240), None)
    return p


def aaron(i=0):
    """"I cast it into the fire, and there came out this calf" (32:24)."""
    p = Pic(96, 118)
    x = 48
    ground(p, x, 110, 20)
    body(p, x, 54, 104, 14, 19, (246, 244, 236), belt=(80, 120, 190), trim=GOLD)
    p.box(x - 10, 58, x + 10, 74, GOLD)                                     # the breastplate with its twelve stones
    for a in range(3):
        for b in range(3):
            p.d.rectangle([x - 8 + a * 6, 60 + b * 5, x - 5 + a * 6, 62 + b * 5], fill=[(220, 50, 50), (60, 120, 220), (50, 170, 90)][(a + b) % 3])
    head(p, x, 38, 14, TAN, "wide", (2, -2)[i % 2], "sad", beard=((240, 240, 240), "long"))
    hat(p, x, 38, 14, "mitre", (240, 240, 236))
    j = (0, 3)[i % 2]
    for s in (-1, 1):
        arm(p, x + s * 13, 62, [(s * 12, 6), (s * 26, -6 - j)], (226, 224, 216), TAN, 7)
        for u in (-4, 0, 4):
            p.line([(x + s * 39 + u, 54 - j), (x + s * 40 + u * 1.3, 47 - j)], BLACK, 4).line([(x + s * 39 + u, 54 - j), (x + s * 40 + u * 1.3, 48 - j)], TAN, 2)
    return p


def lightning(i=0):
    """The mountain is altogether on a smoke (Exodus 19:18)."""
    p = Pic(120, 110)
    if i in (0, 2):
        for l in ([(58, 0), (44, 34), (62, 38), (40, 82)], [(84, 6), (94, 34), (82, 40), (96, 66)])[:2 if i else 1]:
            p.d.line(l, fill=(255, 250, 200), width=7, joint="curve")
            p.d.line(l, fill=(255, 226, 80), width=3, joint="curve")
    return p


def moses(i=0):
    """He comes down with the two tables in his arms, and hears music (Exodus 32:19)."""
    p = Pic(64, 78)
    x = 32
    up = i % 4 > 1
    step = (2, -2, 0, 0)[i % 4]
    ground(p, x, 73, 15)
    skin, robe = (232, 150, 112) if up else TAN, (150, 104, 74)
    for k in (-1, 1):
        p.oval(x + k * 6 - 5, 66 + k * step, x + k * 6 + 5, 73 + k * step, DARKWOOD)
    p.poly([(x - 10, 38), (x + 10, 38), (x + 15, 69), (x - 15, 69)], robe)
    p.poly([(x - 4, 38), (x + 4, 38), (x + 6, 69), (x - 6, 69)], (236, 226, 204))
    for k in (-1, 1):                                                       # his face shines (34:29)
        p.poly([(x + k * 5, 14), (x + k * 10, 14), (x + k * 13, 2)], (255, 236, 130))
    head(p, x, 26, 12, skin, "angry" if up else "glad", 0, "smile", hair=((246, 246, 244), "cap"), ears=False)
    p.d.chord([x - 12, 14, x + 12, 60], -9, 189, fill=(246, 246, 244), outline=BLACK)
    p.d.ellipse([x - 2, 28, x + 2, 33], fill=shade(skin, 0.86))
    mouth(p, x, 38, "sing" if up else "smile")
    y = 34 if up else 46
    for k in (-1, 1):                                                       # the tables of stone
        a = x + k * 17
        p.d.chord([a - 9, y - 8, a + 9, y + 10], 180, 360, fill=(204, 202, 208), outline=BLACK)
        p.d.rectangle([a - 9, y + 1, a + 9, y + 18], fill=(204, 202, 208), outline=BLACK)
        p.d.rectangle([a - 8, y, a + 8, y + 4], fill=(204, 202, 208))
        for v in (0, 5, 10, 14):
            p.line([(a - 5, y + v), (a + 5, y + v)], (120, 118, 130), 2)
        p.disc(a + k * -2, y + 19, 4, skin)
    if up:
        p.d.polygon([(x - 3, -1), (x + 3, -1), (x + 2, 8), (x - 2, 8)], fill=(226, 40, 40), outline=BLACK)
        p.d.rectangle([x - 2, 10, x + 1, 13], fill=(226, 40, 40), outline=BLACK)
    return p


def burning_bush(i=0):
    """It burned with fire, and was not consumed (Exodus 3:2)."""
    p = Pic(66, 74)
    ground(p, 33, 66, 24, 6)
    rng = np.random.default_rng(7)
    for k in range(9):                                                      # flames all around it
        a = math.pi * (0.94 + 1.12 * k / 8)
        x, y = 33 + 19 * math.cos(a), 44 + 17 * math.sin(a)
        h = rng.uniform(13, 21) * (0.8 + 0.35 * ((k + i) % 3) / 2)
        u = (1, 0, -1)[(k + i) % 3] * 3
        p.poly([(x - 7, y + 6), (x - 5, y - h * 0.4), (x + 5 * math.cos(a) + u, y - h), (x + 6, y - h * 0.3), (x + 7, y + 6)], (246, 130, 36))
    for k in range(7):
        a = math.pi * (0.98 + 1.04 * k / 6)
        x, y = 33 + 15 * math.cos(a), 46 + 14 * math.sin(a)
        p.poly([(x - 5, y + 5), (x + (1, -1, 0)[(k + i) % 3] * 2, y - 13 - 3 * ((k + i) % 2)), (x + 5, y + 5)], (255, 216, 80), None)
    q = Pic(66, 74)
    g = (92, 156, 74)
    for u, v, r in ((-13, 50, 9), (13, 50, 9), (-7, 41, 9), (7, 41, 9), (0, 36, 9), (0, 52, 12)):
        q.d.ellipse([33 + u - r, v - r, 33 + u + r, v + r], fill=g)
    q.outline()
    for u, v in ((-12, 48), (-3, 38), (8, 42), (0, 50), (12, 53), (-7, 57)):
        q.d.arc([33 + u - 4, v - 3, 33 + u + 4, v + 4], 180, 330, fill=shade(g, 1.5 if u % 2 else 0.65), width=2)
    p.paste(q, 0, 0)
    for k, x in enumerate((22, 33, 45)):                                    # and some in front
        h = 13 + 4 * ((k + i) % 3)
        p.poly([(x - 5, 62), (x - 1 + (k + i) % 2 * 2, 62 - h), (x + 5, 62)], (246, 130, 36)).poly([(x - 2, 62), (x, 62 - h * 0.55), (x + 3, 62)], (255, 226, 110), None)
    return p


def digger(i=0):
    """She has brushed for nine years, and is halfway along it."""
    p = Pic(118, 96)
    x = 74
    ground(p, x - 4, 88, 32, 6)
    c = (190, 160, 104)
    p.oval(x - 4, 70, x + 28, 90, (120, 92, 66)).oval(x + 18, 78, x + 38, 90, DARKWOOD)          # she kneels
    p.oval(x - 26, 72, x + 4, 90, shade((120, 92, 66), 1.15))
    p.poly([(x - 14, 44), (x + 12, 44), (x + 20, 76), (x - 14, 78)], c)
    p.box(x - 15, 66, x + 18, 71, (120, 82, 54))
    p.poly([(x - 8, 44), (x + 4, 44), (x - 2, 54)], (220, 70, 70))
    rope(p, curve((x + 6, 30), (x + 22, 34), (x + 17, 56), 6), (206, 110, 50), 8)               # a plait
    head(p, x - 4, 32, 13, SKIN, "glad" if i else "dots", -3, "smile", hair=((206, 110, 50), "cap"), blush=True)
    p.oval(x - 27, 15, x + 19, 25, (240, 228, 190)).d.chord([x - 16, 3, x + 8, 32], 180, 360, fill=(240, 228, 190), outline=BLACK)
    p.line([(x - 15, 17), (x + 7, 17)], RED, 3)
    s = (0, 9)[i % 2]                                                       # to and fro goes the brush
    hx, hy = arm(p, x - 12, 52, [(-14, 12), (-26 - s, 20)], shade(c, 0.88))
    p.line([(hx + 5, hy - 5), (hx - 9, hy + 6)], BLACK, 6).line([(hx + 5, hy - 5), (hx - 9, hy + 6)], (226, 180, 100), 4)
    p.poly([(hx - 7, hy + 3), (hx - 19, hy + 11), (hx - 14, hy + 16), (hx - 4, hy + 8)], (250, 240, 214))
    for u, v, r in ((-24, 4, 4), (-30, 10, 3), (-20, 14, 3))[:3 if i else 1]:
        p.d.ellipse([hx + u - r, hy + v - r, hx + u + r, hy + v + r], fill=(246, 226, 180, 190))
    return p


def partridge(i=0):
    """As when one doth hunt a partridge in the mountains (1 Samuel 26:20)."""
    p = Pic(56, 50)
    c = (184, 150, 118)
    y = (0, 0, -3, 0)[i % 4]
    look = (0, 0, 0, 1)[i % 4]
    ground(p, 28, 44, 17, 4)
    for x in (24, 32):
        p.line([(x, 36 + y), (x, 44)], (226, 70, 50), 2).line([(x - 4, 44), (x + 3, 44)], (226, 70, 50), 2)
    p.poly([(40, 24 + y), (54, 18 + y), (50, 30 + y)], shade(c, 0.76))
    p.oval(12, 14 + y, 46, 40 + y, c)
    p.d.chord([14, 18 + y, 38, 40 + y], 20, 160, fill=(236, 200, 160))
    for k in range(4):                                                      # the striped flank
        p.line([(24 + 5 * k, 24 + y), (22 + 5 * k, 33 + y)], (110, 60, 44), 2)
    if look:
        p.oval(12, 2, 32, 21, c).oval(17, 7, 25, 14, (246, 240, 226), None).disc(22, 10, 2, BLACK).poly([(28, 9), (38, 12), (28, 15)], (226, 60, 46))
        p.line([(14, 10), (28, 10)], (70, 50, 46), 1)
    else:
        p.oval(8, 2 + y, 28, 21 + y, c).oval(13, 7 + y, 23, 14 + y, (246, 240, 226), None).disc(16, 10 + y, 2, BLACK).poly([(11, 9 + y), (1, 12 + y), (11, 15 + y)], (226, 60, 46))
        p.d.arc([10, 6 + y, 27, 24 + y], 0, 150, fill=(70, 50, 46), width=2)
    return p


def lids(i=0, n=2):
    """Who sits in his hole and watches has to blink now and then."""
    p = Pic(48, 14)
    if i == 0:
        for k in range(n):
            x = 24 + (k - (n - 1) / 2) * 24
            for s in (-1, 1):
                p.d.ellipse([x + 5 * s - 5, 2, x + 5 * s + 5, 12], fill=(52, 34, 40))
                p.line([(x + 5 * s - 3, 7), (x + 5 * s + 3, 7)], (150, 120, 120))
    return p


def offer(i=0):
    """What they have picked up under the king's wall."""
    p = bubble(["2 for 1!"], tail=-1)
    return p if i else Pic(p.im.width, p.im.height)


# ------------------------------------------------------ on the ways

def sleepy_sun(i=0):
    """The sun knoweth his going down (Psalm 104:19)."""
    p = Pic(150, 90)
    x, y = 72, 84
    for k in range(9):
        a = math.pi + k * math.pi / 8
        r = 66 if (k + i) % 2 else 60
        p.poly([(x + 46 * math.cos(a - 0.13), y + 46 * math.sin(a - 0.13)), (x + r * math.cos(a), y + r * math.sin(a)), (x + 46 * math.cos(a + 0.13), y + 46 * math.sin(a + 0.13))], (250, 160, 60))
    p.d.ellipse([x - 44, y - 44, x + 44, y + 44], fill=(255, 206, 80), outline=BLACK)
    for k in (-1, 1):
        p.d.arc([x + k * 16 - 9, y - 24, x + k * 16 + 9, y - 10], 10, 170, fill=BLACK, width=3)
        p.d.ellipse([x + k * 28 - 6, y - 14, x + k * 28 + 6, y - 6], fill=(250, 150, 90))
    p.d.ellipse([x - 5, y - 11 - 2 * i, x + 6, y - 2], fill=(150, 60, 50), outline=BLACK)
    p.poly([(x - 34, y - 28), (x - 6, y - 70), (x + 30, y - 66), (x + 58, y - 36), (x + 40, y - 46), (x + 33, y - 29)], (90, 120, 210))
    p.disc(x + 59, y - 32, 8, WHITE)
    rbox(p, x - 38, y - 36, x + 38, y - 24, 6, WHITE)
    return p


def ishmaelite(i=0):
    """The leader of the caravan has come down to look at his map."""
    p = Pic(84, 104)
    x = 40
    ground(p, x, 97, 20)
    body(p, x, 48, 92, 14, 19, (236, 230, 214), belt=RED, open_front=(150, 90, 60))
    look = (-3, 3)[i % 2]
    head(p, x, 34, 13, BROWN, "wide", look, "flat", beard=((50, 38, 34), "full"))
    hat(p, x, 34, 13, "scarf", (250, 248, 240))
    p.poly([(x - 26, 62), (x - 9, 57), (x + 9, 62), (x + 27, 57), (x + 27, 80), (x + 9, 85), (x - 9, 80), (x - 26, 85)], (244, 226, 180))
    p.line([(x - 9, 57), (x - 9, 80)], (190, 160, 110)).line([(x + 9, 62), (x + 9, 85)], (190, 160, 110))
    p.line(curve((x - 20, 76), (x - 4, 60), (x + 20, 72), 8), (200, 60, 50), 2)
    p.disc(x - 25, 72, 4, BROWN).disc(x + 26, 70, 4, BROWN)
    return p


def mirage(i=0):
    """Water! Palms! Something cold to drink! Nobody has ever been there: now and then it is gone for a moment."""
    p = Pic(216, 168)
    there = (1, 1, 1, 1, 1, 1, 1, 1, 0.5, 0, 0, 0.5)[i % 12]
    if not there:
        return p
    i = i % 3 if there == 1 else 0
    a = Pic(216, 168)
    a.oval(24, 96, 192, 158, (110, 190, 226)).oval(38, 102, 176, 148, (150, 216, 240), None)
    for x, y, r, s in ((60, 60, 44, 4), (160, 66, 40, 9)):
        a.line(curve((x + 8, 128), (x - 4, 100), (x, y), 8), (150, 108, 70), 9)
        q = palm(r, 8, 0.3 * s, s)
        a.paste(q, int(x - q.w / 2), int(y - q.h / 2))
    a.poly([(98, 72), (128, 72), (124, 112), (102, 112)], (250, 170, 90)).box(110, 112, 116, 124, (240, 240, 250)).oval(100, 122, 126, 130, (240, 240, 250))
    a.line([(118, 74), (128, 50)], (230, 70, 80), 4).disc(98, 72, 10, (250, 210, 80)).disc(98, 72, 4, (255, 240, 160), None)
    src = np.array(a.im)
    out = np.zeros_like(src)
    for y in range(168):                                                    # the air trembles
        d = int(round(5 * math.sin(y / 9 + i * 2 * math.pi / 3) + 2 * math.sin(y / 4 + i * 4)))
        out[y] = np.roll(src[y], d, axis=0)
    out[..., 3] = np.where(out[..., 3] > 0, int(118 * there), 0)
    out[(np.arange(168) + 3 * i) % 9 < 2] = 0
    p.im = Image.fromarray(out)
    return p


def joseph(i=0):
    """Somebody is on his way to Egypt in a sack; his coat has many colours (Genesis 37)."""
    p = Pic(70, 74)
    c = (196, 156, 104)
    p.poly([(10, 26), (60, 26), (68, 56), (58, 72), (12, 72), (2, 56)], c)
    p.line(curve((8, 58), (30, 66), (62, 56), 8), shade(c, 0.7), 2)
    j = (0, 2)[i % 2]
    head(p, 35, 24 + j, 13, TAN, "wide", (-2, 2)[i % 2], "o", hair=((70, 44, 34), "mop"))
    p.poly([(8, 32), (62, 32), (60, 42), (10, 42)], shade(c, 1.15))
    cols = [(226, 70, 70), (250, 206, 70), (80, 150, 220), (110, 180, 100), (150, 90, 190)]
    for k in range(5):                                                      # a sleeve hangs out
        p.d.polygon([(50 + k * 1.2, 40 + k * 5), (62 + k * 0.8, 38 + k * 5), (63 + k * 0.8, 43 + k * 5), (51 + k * 1.2, 45 + k * 5)], fill=cols[k], outline=BLACK)
    p.disc(61, 68, 5, TAN)
    return p


def moth(i=0):
    p = Pic(26, 20)
    k = (9, 5)[i % 2]
    for s in (-1, 1):
        p.poly([(13, 9), (13 + s * k, 2), (13 + s * (k + 2), 9), (13 + s * k * 0.7, 16)], (232, 224, 246), (120, 104, 150, 255))
    p.line([(13, 5), (13, 15)], (90, 70, 110), 2)
    return p


def wizard(i=0, c=(96, 70, 150)):
    """Saul had put away the wizards out of the land (1 Samuel 28:3). Or so he thinks."""
    p = Pic(76, 92)
    ground(p, 38, 82, 30, 6)
    p.poly([(26, 42), (32, 22), (44, 6), (42, 22), (50, 42)], c)
    p.poly([(28, 36), (30, 29), (46, 29), (49, 36)], GOLD)
    p.oval(16, 37, 60, 48, c)
    q = Pic(76, 92)
    g = (92, 116, 92)
    for u, v, r in ((-20, 66, 14), (20, 66, 14), (-10, 56, 13), (10, 56, 13), (0, 68, 16)):
        q.d.ellipse([38 + u - r, v - r, 38 + u + r, v + r], fill=g)
    q.outline()
    for u, v in ((-22, 62), (-8, 74), (6, 78), (20, 74), (24, 60)):
        q.d.arc([38 + u - 5, v - 4, 38 + u + 5, v + 4], 180, 330, fill=shade(g, 1.35 if u % 4 else 0.68), width=2)
    p.paste(q, 0, 0)
    q = Pic(76, 92)                                                         # a hole among the leaves, and who looks out of it
    p.oval(20, 50, 56, 66, (40, 34, 52))
    if i != 3:
        for k in (-1, 1):
            p.oval(38 + 8 * k - 6, 52, 38 + 8 * k + 6, 64, WHITE).disc(38 + 8 * k + (-2, 0, 2, 0)[i % 4], 58, 2.4, BLACK)
    return p


def toad(i=0):
    """It sits before the door and says nothing good."""
    p = Pic(56, 46)
    c = (112, 160, 90)
    p.d.ellipse([3, 34, 53, 45], fill=(0, 0, 0, 56))
    p.oval(6, 14, 50, 42, c)
    r = (6, 11)[i % 2]
    p.oval(28 - r - 4, 27, 28 + r + 4, 27 + r + 3, (206, 226, 150))
    for k in (-1, 1):
        p.disc(28 + 13 * k, 13, 8, c).disc(28 + 13 * k, 12, 5, (252, 226, 90)).line([(28 + 13 * k - 3, 12), (28 + 13 * k + 3, 12)], BLACK, 2)
        p.oval(28 + 18 * k - 7, 35, 28 + 18 * k + 7, 43, shade(c, 0.85))
    p.d.arc([14, 14, 42, 28], 10, 170, fill=BLACK, width=2)
    for x, y in ((14, 24), (40, 22), (24, 18), (34, 19)):
        p.disc(x, y, 2, shade(c, 0.7), None)
    return p


def dog_asleep(i=0):
    """The giant's sandal makes a good bed."""
    p = Pic(70, 48)
    c = (196, 140, 84)
    b = (0, 2)[i % 2]
    p.oval(16, 10 - b, 62, 44, c)
    rope(p, curve((58, 30), (68, 40), (46, 43), 6), c, 6)
    p.oval(4, 16, 32, 42, shade(c, 1.12)).oval(2, 28, 14, 38, shade(c, 1.35)).disc(4, 31, 3, BLACK)
    p.d.arc([12, 22, 22, 30], 10, 170, fill=BLACK, width=2)
    p.poly([(22, 16), (34, 20), (32, 36), (24, 32)], shade(c, 0.66))
    return p


# ------------------------------------------------- beasts and plants, as ever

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
        m = len(edge) // 2                                                  # teeth along both edges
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
    for x, y, r in ((23, 43, 5), (26 + s, 48, 4), (32 + s, 49, 4), (37 + s, 45, 4), (38 + s, 39, 4)):       # the tail, curled over the back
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


def circling(pic, r):
    """The picture off the middle of a clear square, [r] pixels out and
    flying along the ring: spin turns it into a bird in circles."""
    im = pic.im if isinstance(pic, Pic) else pic
    q = max(2 * r + im.size[1] + 8, im.size[0] + 4)
    out = Image.new("RGBA", (q, q), CLEAR)
    side = im.rotate(-90, Image.NEAREST, expand=True)       # now it flies to the right, along the top of the ring
    out.alpha_composite(side, (q // 2 - side.size[0] // 2, max(0, q // 2 - r - side.size[1] // 2)))
    return out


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


def fire(step=0):
    """A camp fire with stones around it."""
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


def floater():
    """A man on his back in the salt sea, reading the paper."""
    p = Pic(76, 100)
    skin = (238, 190, 146)
    for k in (-1, 1):
        p.poly(ribbon([(37 + 6 * k, 58), (37 + 9 * k, 76), (37 + 8 * k, 92)], [11, 10, 8]), skin)
        p.oval(37 + 8 * k - 5, 88, 37 + 8 * k + 5, 98, skin)
    p.oval(23, 26, 51, 62, skin)
    p.box(24, 50, 50, 68, (47, 150, 200))
    for x in range(28, 50, 7):
        p.line([(x, 51), (x, 67)], (255, 255, 255), 2)
    p.disc(37, 17, 14, (246, 226, 150)).disc(37, 18, 9, (232, 206, 120))
    p.line([(29, 20), (45, 20)], (200, 60, 50), 2)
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


def wave(h=92):
    """The crest of a small wave on its way to the beach (the beach is left)."""
    p = Pic(26, h + 4)
    for dx, c, w in ((7, (170, 222, 236, 255), 5), (0, (250, 254, 255, 255), 6)):
        pts = [(13 + dx - 9 * math.sin(math.pi * t / 16), 2 + t * h / 16) for t in range(17)]
        p.d.polygon([tuple(q) for q in ribbon(pts, [max(0.6, w * math.sin(math.pi * t / 16)) for t in range(17)])], fill=c)
    return p


def surf(ys, far):
    """The crests of small waves along a stretch of the beach ([ys]: where, in cells; [far]: how far out each of them is)."""
    p = Pic(74, int(max(ys) * 48) + 100)
    for k, (y, x) in enumerate(zip(ys, far)):
        p.paste(wave((92, 56, 74)[k % 3]), int(x), int(y * 48))
    return p


def zzz(step=0, side=1):
    """The snoring: it rises to the right, or to the left (-1)."""
    p = Pic(64, 84)
    for k, (x, y, s) in enumerate(((6, 60, 10), (20, 38, 14), (36, 8, 19))):
        if step > k:
            x = x if side > 0 else 62 - x - s
            l = [(x, y), (x + s, y), (x, y + s), (x + s, y + s)]
            p.line(l, BLACK, 5 if s > 12 else 4)
            p.line(l, (255, 255, 255, 255), 3 if s > 12 else 2)
    return p


def bed():
    """The rug, the mattress, the pillow; he sleeps with his head at the left."""
    p = Pic(196, 148)
    p.box(8, 14, 187, 139, (150, 34, 44))
    p.box(14, 20, 181, 133, (222, 178, 74)).box(18, 24, 177, 129, (166, 42, 52))
    for x in range(26, 176, 14):
        p.poly([(x, 27), (x + 4, 31), (x, 35), (x - 4, 31)], (236, 200, 110), None)
        p.poly([(x, 118), (x + 4, 122), (x, 126), (x - 4, 122)], (236, 200, 110), None)
    for y in range(16, 139, 6):
        p.line([(3, y), (8, y)], (222, 178, 74), 2).line([(187, y), (192, y)], (222, 178, 74), 2)
    p.box(34, 44, 160, 109, (232, 222, 200))
    p.oval(24, 46, 70, 107, (250, 246, 236))
    p.line([(33, 60), (40, 66)], (206, 198, 184)).line([(33, 92), (40, 87)], (206, 198, 184))
    return p


def asleep(step=0):
    """King Saul in his camp, seen from above: his own crown and arms, a rug and the royal blanket."""
    p = bed()
    q = base.originals()["saul_steady"].rotate(90, Image.NEAREST)
    b = [0, 3][step % 2]
    k = 1.55
    q = q.resize((int(48 * k), int(48 * k)), Image.NEAREST)
    p.paste(q, 14, 76 - int(24 * k))
    x0, y0, x1, y1 = 70, 38 - b, 170 + b // 2, 115 + b                      # the blanket: it rises and falls
    c = CLOAK
    p.box(x0, y0, x1, y1, c)
    p.box(x0, y0, x0 + 12, y1, HEM)
    for i, y in enumerate(range(y0 + 12, y1 - 6, 17)):
        for x in range(x0 + 24 + (i % 2) * 9, 164, 19):
            p.poly(star_points(x, y, 5, 2), (240, 200, 50), None)
    p.line([(x0 + 20, 70), (x0 + 44, 74)], shade(c, 0.72), 2)
    return p


# ------------------------------------------------------------------ the list

def sprites():
    s = {}

    def some(name, f, n, *a, **k):
        for i in range(n):
            s[f"desert_{name}{i}"] = f(i, *a, **k)

    some("lightning", lightning, 9)
    some("moses", moses, 4)
    some("bush", burning_bush, 3)
    some("digger", digger, 2)
    some("partridge", partridge, 4)
    some("lids", lids, 14)
    some("lid", lids, 14, 1)
    some("offer", offer, 2)
    some("aaron", aaron, 2)
    some("conga", conga, 2)
    some("twinkle", twinkle, 4)
    some("sleepy_sun", sleepy_sun, 2)
    some("camel", camel, 3)
    some("joseph", joseph, 2)
    some("ishmaelite", ishmaelite, 2)
    some("fire", fire, 3)
    some("pot", pot, 4)
    some("mirage", mirage, 12)
    some("scorpion", scorpion, 2)
    some("toad", toad, 2)
    some("wizard", wizard, 4)
    some("wizardb", wizard, 4, (60, 110, 130))
    some("moth", moth, 2)
    some("dog", dog_asleep, 2)
    some("crab", crab, 2)
    s["desert_floater"] = floater()
    s["desert_surf0"], s["desert_surf1"] = surf((0, 2.7, 5.0), (30, 4, 16)), surf((0, 2.4, 4.6), (4, 26, 40))
    some("eliab", eliab, 4)
    s["desert_eliab"] = eliab(0, True)
    some("wolf", wolf, 2)
    some("guide", lambda i: tourist("guide", i), 2)
    some("flash", flash, 9)
    s["desert_gondola"] = gondola()
    some("priest", priest, 2)
    some("marshal", marshal, 2)
    some("city", city, 2)
    some("rahab", rahab, 2)
    some("abner", lambda i: night(abner(i), (0.92, 0.90, 1.0), (4, 4, 10)), 2)
    some("halt", halt, 2)
    some("firefly", firefly, 4)
    some("owl", owl, 2)
    some("cup", cup, 3)
    some("flame", flame, 3)
    some("enemy", lambda i: enemy(1, i), 2)
    some("vulture_sits", sitting_vulture, 2)
    some("shadow_play", shadow_play, 4)
    some("samuel", samuel, 4)
    some("brew", brew, 3)
    some("witch", witch, 2)
    some("cat", cat, 2)
    some("bat", bat, 3)
    some("philistine_up", philistine_up, 2)
    some("bees", bees, 2)
    some("mattress", mattress, 2)
    some("ibex", ibex, 4)
    some("cook", cook, 2)
    some("steam", steam, 4)
    some("hyrax", hyrax, 2)
    some("lizard", lizard, 2)
    s["goliath_0"], s["goliath_1"], s["bearer"], s["goliath_down"] = goliath(), goliath(True), bearer(), goliath_down()
    for i, q in enumerate(wall_pieces()):
        s[f"desert_brick{i}"] = q[0]
    s["desert_rubble"] = rubble()
    some("dust", dust, 6)
    some("splash", splash, 7)
    some("little_bird", little_bird, 2)
    some("dizzy", dizzy, 4)
    some("door_down", door_down, 4)
    for k in range(3):
        some(f"shieldman{k}_", shieldman, 2, False, k + 1)
    some("joysa", joys, 2, 0)
    some("joysb", joys, 2, 5)
    some("picnic", picnic, 2)
    some("picnic_oh", picnic, 2, True)
    s["desert_score"] = score(0, 1)
    s["desert_vulture"] = circling(vulture(), 62)
    s["desert_vulture_shadow"] = shadow(circling(vulture(), 62), 46)
    some("zzz", zzz, 4)
    some("zzzl", zzz, 4, -1)
    some("saul", lambda i: night(asleep(i)), 2)
    return {k: v if isinstance(v, Image.Image) else v.im for k, v in s.items()}
