"""The palace: the music room on the classic's light blue, corridors with a
red carpet, and the rooms around them, seen from above."""
import math

import numpy as np

import zone_palace
from paint import C, GRASS, Scenery, dilate, shift, smooth, up
from sprites import BLACK, Pic, shade, star_points
from worldlib import FLOOR, SOLID

BLUE = (166, 202, 240)
WALL = (168, 150, 128)
WOOD = (150, 96, 50)
GOLD = (240, 200, 50)


# ------------------------------------------------------------------- props

def column(r=20):
    p = Pic(56, 56)
    p.disc(29, 31, r + 2, (0, 0, 0, 70), None)
    p.disc(26, 26, r + 2, (176, 168, 150))
    p.disc(26, 26, r - 1, (236, 230, 214))
    p.disc(24, 24, r - 8, (250, 247, 238), None)
    return p


def table(w, h, rng):
    p = Pic(w * C, h * C)
    p.box(4, 6, w * C - 5, h * C - 4, shade(WOOD, 0.6))
    p.box(4, 3, w * C - 5, h * C - 9, shade(WOOD, 1.15))
    for x in range(14, w * C - 14, 11):
        p.line([(x, 5), (x, h * C - 11)], shade(WOOD, 0.95))
    for x in range(26, w * C - 20, 44):
        for y in ([h * C // 2 - 3] if h == 1 else [22, h * C - 28]):
            kind = rng.integers(0, 4)
            if kind == 0:
                p.disc(x, y, 9, (240, 240, 244)).disc(x, y, 5, (214, 90, 60))
            elif kind == 1:
                p.disc(x, y, 9, (240, 240, 244)).disc(x - 3, y, 3, (90, 160, 60)).disc(x + 3, y + 1, 3, (150, 60, 140))
            elif kind == 2:
                p.disc(x, y, 6, GOLD).disc(x, y, 3, (140, 30, 50))
            else:
                p.oval(x - 11, y - 6, x + 11, y + 6, (222, 170, 90)).line([(x - 4, y - 3), (x - 1, y + 3)], (170, 120, 50))
    return p


def chair(rot):
    p = Pic(34, 34)
    p.box(6, 8, 27, 28, shade(WOOD, 0.9)).box(6, 3, 27, 9, shade(WOOD, 1.2)).box(10, 13, 23, 24, (178, 50, 50))
    im = p.im.rotate(-90 * rot)
    return im


def shelf(w, rng):
    p = Pic(w * C, 40)
    p.box(1, 4, w * C - 2, 36, shade(WOOD, 0.7))
    x = 5
    cols = [(180, 60, 50), (60, 90, 170), (70, 140, 80), (200, 160, 60), (130, 70, 150), (220, 214, 196)]
    while x < w * C - 12:
        t = int(rng.integers(5, 10))
        h = int(rng.integers(18, 25))
        c = cols[int(rng.integers(0, len(cols)))]
        p.box(x, 33 - h, x + t, 33, c)
        p.line([(x + 1, 33 - h + 5), (x + t - 1, 33 - h + 5)], shade(c, 1.5))
        x += t + 1
    return p


def bed():
    p = Pic(96, 128)
    p.box(6, 4, 89, 123, shade(WOOD, 0.8))
    p.box(10, 8, 85, 119, (236, 232, 222))
    p.box(10, 44, 85, 119, (120, 60, 150))
    p.box(10, 44, 85, 54, (206, 170, 226))
    p.oval(14, 12, 45, 36, (252, 250, 244)).oval(50, 12, 81, 36, (252, 250, 244))
    for y in range(66, 116, 16):
        for x in range(22, 84, 18):
            p.poly(star_points(x, y, 4, 2), GOLD, None)
    return p


def jar(rng):
    p = Pic(40, 40)
    c = [(196, 108, 60), (180, 140, 90), (90, 120, 160)][int(rng.integers(0, 3))]
    p.disc(20, 20, 15, c).disc(20, 20, 9, shade(c, 0.7)).disc(20, 20, 6, (40, 28, 22))
    p.d.arc([8, 8, 32, 32], 190, 260, fill=shade(c, 1.5), width=2)
    return p


def plant(rng):
    p = Pic(52, 52)
    p.disc(26, 26, 14, (186, 98, 58))
    g = (64, 148, 70)
    for i in range(7):
        a = i * 2 * math.pi / 7 + rng.random()
        x, y = 26 + 14 * math.cos(a), 26 + 14 * math.sin(a)
        p.oval(x - 8, y - 8, x + 8, y + 8, shade(g, 0.85 + 0.35 * rng.random()))
    p.disc(26, 26, 7, shade(g, 1.3))
    return p


def rack():
    """Saul's spears, waiting."""
    p = Pic(144, 44)
    p.box(4, 14, 139, 22, shade(WOOD, 0.8))
    for x in range(16, 136, 17):
        p.box(x, 8, x + 3, 41, (192, 128, 64))
        p.poly([(x - 2, 9), (x + 1, 1), (x + 5, 9)], (192, 192, 192))
    return p


def throne():
    p = Pic(144, 62)
    p.box(4, 2, 139, 60, (150, 30, 44)).box(8, 6, 135, 60, (178, 40, 54))
    p.box(40, 12, 103, 58, GOLD).box(50, 24, 93, 58, (150, 30, 44))
    p.box(34, 26, 45, 60, shade(GOLD, 0.85)).box(98, 26, 109, 60, shade(GOLD, 0.85))
    p.poly([(40, 13), (46, 3), (55, 11), (71, 0), (88, 11), (97, 3), (103, 13)], GOLD)
    p.disc(71, 8, 3, (224, 60, 49))
    return p


def window():
    p = Pic(104, 40)
    p.box(4, 6, 99, 33, (120, 110, 96))
    for i in range(4):
        p.box(9 + i * 22, 10, 9 + i * 22 + 19, 29, (150, 214, 246))
        p.line([(12 + i * 22, 26), (24 + i * 22, 13)], (226, 246, 255))
    return p


def banner(c):
    p = Pic(40, 60)
    p.poly([(4, 2), (35, 2), (35, 50), (19, 57), (4, 50)], c)
    p.line([(8, 6), (8, 48)], GOLD).line([(31, 6), (31, 48)], GOLD)
    # a small harp
    p.line([(14, 34), (14, 14), (26, 18), (14, 34)], GOLD, 2)
    p.line([(18, 16), (18, 28)], GOLD).line([(22, 17), (22, 23)], GOLD)
    return p


def torch():
    p = Pic(32, 32)
    p.disc(16, 16, 13, (255, 190, 60, 70), None).disc(16, 16, 9, (90, 70, 60))
    p.disc(16, 16, 6, (255, 150, 30)).disc(16, 15, 3, (255, 240, 140), None)
    return p


def statue():
    """King Saul in marble, twice his size."""
    p = Pic(120, 150)
    p.box(8, 14, 111, 143, (150, 142, 126)).box(14, 18, 105, 134, (206, 200, 186))
    m, d = (236, 232, 222), (190, 184, 172)
    p.oval(34, 44, 85, 104, m)
    p.oval(20, 50, 42, 78, m).oval(77, 50, 99, 78, m)
    p.disc(60, 72, 23, d).disc(60, 72, 16, m)
    for i in range(8):
        a = i * math.pi / 4
        p.poly(star_points(60 + 20 * math.cos(a), 72 + 20 * math.sin(a), 6, 3, 4, a), (250, 248, 240))
    p.line([(98, 26), (98, 128)], BLACK, 5).line([(98, 27), (98, 127)], m, 3)
    p.poly([(98, 14), (92, 32), (104, 32)], m)
    return p


def barrel():
    p = Pic(44, 44)
    p.disc(22, 22, 19, (150, 96, 50)).disc(22, 22, 14, (182, 124, 70))
    for x in (14, 19, 24, 29):
        p.line([(x, 11), (x, 33)], (130, 84, 44))
    return p


def tower():
    """A round tower of the great wall, from above."""
    p = Pic(120, 120)
    p.disc(62, 64, 54, (0, 0, 0, 60), None)
    p.disc(59, 59, 54, (196, 182, 156)).disc(59, 59, 42, (168, 154, 130))
    for i in range(12):
        a = i * math.pi / 6
        x, y = 59 + 47 * math.cos(a), 59 + 47 * math.sin(a)
        p.poly([(x + 9 * math.cos(a + q), y + 9 * math.sin(a + q)) for q in (0.8, 2.35, 3.95, 5.5)], (220, 208, 184))
    p.poly([(59, 24), (92, 38), (59, 52)], (52, 90, 170)).line([(59, 22), (59, 76)], BLACK, 3)
    return p


def cypress():
    p = Pic(56, 56)
    p.disc(30, 32, 22, (0, 0, 0, 60), None)
    p.disc(27, 27, 22, (44, 112, 60)).disc(25, 24, 14, (62, 138, 76), None).disc(24, 22, 6, (90, 166, 98), None)
    return p


def fountain():
    p = Pic(150, 150)
    p.disc(74, 74, 70, (176, 168, 152)).disc(74, 74, 58, (74, 158, 216))
    for r in (48, 36):
        p.d.arc([74 - r, 74 - r, 74 + r, 74 + r], 20, 120, fill=(170, 220, 246), width=2)
        p.d.arc([74 - r, 74 - r, 74 + r, 74 + r], 200, 300, fill=(170, 220, 246), width=2)
    p.disc(74, 74, 20, (206, 200, 184)).disc(74, 74, 11, (196, 232, 250))
    return p


# ------------------------------------------------------------------- rooms

FLOORS = [((128, 104, 92), (118, 95, 84)), ((104, 112, 124), (96, 103, 115)), ((132, 116, 86), (122, 107, 79)),
          ((116, 96, 118), (106, 88, 109)), ((98, 114, 102), (90, 105, 94))]


OUT = 114                       # from this column on it is outdoors


def split(rng, x0, y0, x1, y1, out):
    """Cuts a rectangle into rooms."""
    w, h = x1 - x0 + 1, y1 - y0 + 1
    if w > 15 or (w >= h and w > 11):
        c = int(rng.integers(x0 + 5, x1 - 4))
        split(rng, x0, y0, c, y1, out)
        split(rng, c + 1, y0, x1, y1, out)
    elif h > 10:
        c = int(rng.integers(y0 + 4, y1 - 3))
        split(rng, x0, y0, x1, c, out)
        split(rng, x0, c + 1, x1, y1, out)
    else:
        out.append((x0, y0, x1, y1))


def furnish(s, room, rng):
    x0, y0, x1, y1 = room
    kind = int(rng.integers(0, 6))

    def tryput(im, x, y, w, h, sh=0.0):
        if s.free(x, y, x + w - 1, y + h - 1, 1):
            s.take(x, y, x + w - 1, y + h - 1)
            if sh:
                s.shadow(x + (w - 1) / 2 + 0.1, y + (h - 1) / 2 + 0.15, w * sh, h * sh)
            s.cell(im, x + (w - 1) / 2, y + (h - 1) / 2)
            return True
        return False

    mx, my = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == 0:
        w = min(5, x1 - x0 - 2)
        if w >= 2 and tryput(table(w, 2, rng), mx - w // 2, my, w, 2):
            for i in range(w):
                tryput(chair(0), mx - w // 2 + i, my - 1, 1, 1)
                tryput(chair(2), mx - w // 2 + i, my + 2, 1, 1)
    elif kind == 1:
        for y in range(y0 + 1, y1, 3):
            w = min(4, x1 - x0 - 1)
            if w >= 2:
                tryput(shelf(w, rng), x0 + 1, y, w, 1)
    elif kind == 2:
        tryput(bed(), mx, my - 1, 2, 3)
        tryput(jar(rng), mx - 1, my - 1, 1, 1, 0.42)
    elif kind == 3:
        tryput(rack(), x0 + 1, y0 + 1, 3, 1)
        tryput(rack(), x0 + 1, y1 - 1, 3, 1)
    elif kind == 4:
        for i in range(8):
            tryput(barrel() if i % 2 else jar(rng), int(rng.integers(x0 + 1, x1 + 1)), int(rng.integers(y0 + 1, y1 + 1)), 1, 1, 0.42)
    else:
        tryput(plant(rng), x0 + 1, y0 + 1, 1, 1, 0.4)
        tryput(plant(rng), x1 - 1, y1 - 1, 1, 1, 0.4)
        tryput(fountain(), mx - 1, my - 1, 3, 3)
    for _ in range(3):
        x, y = int(rng.integers(x0 + 1, x1 + 1)), int(rng.integers(y0 + 1, y1 + 1))
        tryput([plant(rng), jar(rng), barrel()][int(rng.integers(0, 3))], x, y, 1, 1, 0.4)


# ------------------------------------------------------------------- paint

def paint():
    z = zone_palace.build()
    s = Scenery(z, (120, 100, 90))
    rng = s.rng
    g = z.g
    floor = g == FLOOR

    # the rooms nobody can enter, darker than the way
    rooms = []
    split(rng, 0, 0, OUT - 2, z.h - 1, rooms)
    xx, yy = s.grid()
    for r in rooms:
        x0, y0, x1, y1 = r
        a, b = FLOORS[int(rng.integers(0, len(FLOORS)))]
        part = np.s_[y0 * C:(y1 + 1) * C, x0 * C:(x1 + 1) * C]
        k = ((xx[part] // 24 + yy[part] // 24) % 2 == 0)
        s.a[part] = np.where(k[..., None], np.array(a, np.float32), np.array(b, np.float32))
    # thin inner walls
    for x0, y0, x1, y1 in rooms:
        for (ax, ay, bx, by) in ((x0 * C - 7, y0 * C, x0 * C + 7, (y1 + 1) * C), (x0 * C, y0 * C - 7, (x1 + 1) * C, y0 * C + 7)):
            ax, ay, bx, by = max(0, ax), max(0, ay), min(s.w, bx), min(s.h, by)
            s.a[max(0, ay - 1):by + 1, max(0, ax - 1):bx + 1] = 0
            s.a[ay:by, ax:bx] = (112, 98, 84)
    keep = z.g.copy()
    s.taken[:] = False
    s.take(3, 9, 29, 27)                      # the music room's own walls and what stands at them
    for r in rooms:
        furnish(s, r, rng)
    z.g = keep

    # the way: walls around it, marble, a carpet
    way = smooth(floor, 9)
    wall = dilate(way, 30)
    s.ring(wall, 3)
    s.fill(wall & ~way, s.bricks(WALL, 32, 16, 0.84))
    s.rim(wall, 4, shade(WALL, 1.45), 0.7)
    s.ring(way, 3)
    s.fill(way, s.checker((236, 226, 206), (222, 208, 184), 48))
    corridor = floor.copy()
    corridor[12:25, 6:28] = False             # not in the music room
    corridor[24:34, 57:84] = False            # nor in the hall of columns
    corridor[10:18, 66:75] = False            # nor the library
    corridor[11:24, 97:109] = False           # nor the round hall
    mid = np.zeros_like(corridor)             # cells with path on all sides
    mid[1:-1, 1:-1] = corridor[1:-1, 1:-1] & floor[:-2, 1:-1] & floor[2:, 1:-1] & floor[1:-1, :-2] & floor[1:-1, 2:]
    carpet = smooth(mid, 9, grow=6)
    s.fill(carpet, (186, 38, 46))
    s.rim(carpet, 9, GOLD)
    s.rim(carpet, 5, (150, 24, 34))
    s.ring(carpet, 1)

    # the hall of columns: a mosaic
    hall = np.zeros_like(floor); hall[24:34, 57:84] = floor[24:34, 57:84] | True
    hall &= floor | (g == SOLID)
    hm = up(hall) & way
    s.fill(hm, s.checker((214, 222, 228), (182, 196, 208), 48, (150, 164, 176)))
    # the library: planks
    lib = np.zeros_like(floor); lib[10:18, 66:75] = True
    s.fill(up(lib) & way, s.bricks((186, 138, 88), 96, 16, 0.82, 0.08))
    # the round hall: rings of colour
    cx, cy = (102.5 + 0.5) * C, (17 + 0.5) * C
    r = np.hypot(xx - cx, yy - cy)
    rh = np.zeros_like(floor); rh[10:25, 96:110] = True
    rm = up(rh) & way & (r < 7.0 * C)
    s.fill(rm, (228, 216, 190))
    for i, c in enumerate(((198, 176, 134), (170, 60, 56), (232, 220, 194), (60, 96, 150))):
        q = 6.3 * C - i * 26
        s.a[rm & (r < q) & (r > q - (12 if i % 2 else 22))] = c
    spoke = np.abs(np.sin(6 * np.arctan2(yy - cy, xx - cx))) < 0.035
    s.a[rm & spoke & (r > 90)] = (150, 128, 90)

    # the music room, on the classic's own blue
    room = np.zeros_like(floor); room[12:25, 6:27] = True
    m = up(room) & way
    s.fill(m, BLUE)
    line = ((xx % C == 0) | (yy % C == 0))
    s.a[m & line] = (154, 191, 231)
    rug = ((xx / C - 17) / 6.2) ** 2 + ((yy / C - 18.5) / 3.7) ** 2
    s.a[m & (rug < 1)] = (143, 183, 228)
    s.a[m & (rug < 1) & (rug > 0.90)] = (104, 150, 206)
    s.a[m & (rug < 0.80) & (rug > 0.74)] = (104, 150, 206)

    # out of the palace: its great wall, the lawn, a paved walk
    out = xx >= OUT * C
    s.grass(out, 0.10)
    walk = up(floor) & out
    s.ring(walk, 3)
    s.fill(walk, s.bricks((214, 200, 170), 48, 24, 0.80, 0.05))
    great = (xx >= int((OUT - 1.55) * C)) & (xx < OUT * C) & ~up(floor)
    s.ring(great, 3)
    s.fill(great & ~way, s.bricks((190, 176, 150), 24, 24, 0.80))
    teeth = (xx >= int((OUT - 0.42) * C)) & (xx < OUT * C) & (yy % 48 < 26) & ~up(floor)
    s.fill(teeth, (214, 202, 178))
    s.ring(teeth, 2)
    s.tint(out & ~walk & (xx < (OUT + 0.45) * C), (0, 0, 0), 0.22)

    # walls throw a shadow on the floor
    s.drop(wall & ~way, way, 0, 11, 0.20)
    s.drop(wall & ~way, way, 7, 0, 0.12)

    # columns that stand in the hall
    for x in range(61, 82, 5):
        for y in (27, 30):
            s.cell(column(), x, y)
    s.cell(statue(), 102.5, 17)
    s.cell(shelf(4, rng), 70, 9.35)
    s.cell(shelf(2, rng), 66.6, 9.35)
    s.cell(table(1, 2, rng), 70, 13.5)

    # around the music room
    s.cell(throne(), 16, 10.85)
    for x in (9, 23):
        s.cell(window(), x, 11.35)
    for x in (12.6, 19.4):
        s.cell(banner((52, 90, 170)), x, 11.2)
    for x, y in ((5.35, 14), (5.35, 22), (27.6, 14), (27.6, 22)):
        s.cell(torch(), x, y)
    # torches along the corridors
    for x, y in ((35, 16.35), (35, 19.65), (41.35, 12), (44.65, 12), (53, 4.35), (59, 10), (59.35, 17), (62.65, 22),
                 (90, 27.35), (94.35, 22), (97.65, 26), (66, 23.35), (76, 23.35), (70, 33.75), (61, 33.75)):
        s.cell(torch(), x, y)
    for y in (14.2, 19.8):
        s.cell(tower(), OUT - 0.9, y)
    for y in (14.6, 19.4):
        s.cell(cypress(), OUT + 1.8, y)
        s.cell(cypress(), OUT + 4.2, y)
    for x, y in ((47, 4.3), (57.5, 4.3), (88, 27.3), (93, 30.7)):
        s.cell(banner((150, 30, 44)), x, y)
    return s


if __name__ == "__main__":
    paint().save()
