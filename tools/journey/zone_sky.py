"""Over the rainbow: a rainbow road up into the evening, islands joined by
portals, the moon with its six stars, and the crown in the middle of a
galaxy."""
import numpy as np

from worldlib import FLOOR, GAP, SOLID, Zone, spline

EDGE = 0.28                     # how far inside a road's painted edge its outermost cells' centres lie
MOON = (84, 26.5, 7.9, 6.2)     # its plain: an ellipse of cells
THRONE = (101, 9, 3.7, 2.4)
PLAZA = (58.4, 25.3, 4.5, 3.6)     # a round place to gather notes before the plate
BALCONY = (84.4, 10.5, 2.3, 1.9)     # from here one sees the crown for the first time
CHOIR = [(81.6, 19.65), (86.4, 19.65), (89.6, 32.2), (86.3, 33.35), (81.7, 33.35)]     # holes in its rim
RING = [(84, 22), (88, 24), (88, 29), (84, 31), (80, 29), (80, 24)]     # the moon's stars, clockwise


def road(z, name, pts):
    """A road along a smooth curve through [pts] (x, y, width): its cells
    become path, its curve goes to the painter."""
    c = spline(pts, 0.05)
    yy, xx = np.mgrid[0:z.h, 0:z.w]
    best = np.full(xx.shape, 1e9)
    half = np.zeros(xx.shape)
    for x, y, w in c[::2]:
        d = np.hypot(xx - x, yy - y)
        m = d < best
        best[m] = d[m]
        half[m] = w / 2
    # flat ends: nothing before its first point or behind its last one
    for (x, y, _), (x1, y1, _), k in ((c[0], c[4], 1), (c[-1], c[-5], 1)):
        behind = (xx - x) * (x1 - x) + (yy - y) * (y1 - y) < -0.5 * np.hypot(x1 - x, y1 - y)
        best[behind & (np.hypot(xx - x, yy - y) < 4)] = 1e9
    z.g[best <= half - EDGE] = FLOOR
    z.notes.setdefault("roads", []).append((name, c))


def isle(z, name, *parts):
    """An island (a cloud, a platform): rectangles (x0, y0, x1, y1) and
    ellipses ("o", cx, cy, rx, ry) of cells."""
    m = np.zeros((z.h, z.w), bool)
    yy, xx = np.mgrid[0:z.h, 0:z.w]
    for r in parts:
        if r[0] == "o":
            _, cx, cy, rx, ry = r
            m |= ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
        else:
            x0, y0, x1, y1 = r
            m[y0:y1 + 1, x0:x1 + 1] = True
    z.g[m] = FLOOR
    z.notes.setdefault("isles", []).append((name, m))


def portals(z, color, a, b):
    """Two portals, each on a cell of its own that sticks out of an island in
    line with one of its edges: who runs along that edge runs into it."""
    for x, y in (a, b):
        z.g[y, x] = FLOOR
        z.put("portal", color, x, y)
        z.notes.setdefault("pads", []).append((x, y))


def trim(z):
    """Takes away path cells with a single path neighbour, but for the
    portals' own: with a tail he could never turn around in them."""
    keep = set(z.notes["pads"])
    while True:
        f = np.pad(z.g == FLOOR, 1)
        n = f[:-2, 1:-1].astype(int) + f[2:, 1:-1] + f[1:-1, :-2] + f[1:-1, 2:]
        bad = [(x, y) for y, x in zip(*np.nonzero((z.g == FLOOR) & (n < 2))) if (x, y) not in keep]
        if not bad:
            return
        for x, y in bad:
            z.g[y, x] = GAP


def build():
    z = Zone("sky", "Over the rainbow", "מעל הקשת", 120, saul="ufo ufo", wear="helmet")
    z.g[:] = GAP

    # ------------------------------------------------- 1. the rainbow road
    # in on rows 17..20, up to the first cloud, down to the second, up into the evening
    road(z, "rainbow", [(-3, 18.5, 4), (-1, 18.5, 4), (2, 18.5, 4), (5.5, 18.4, 4), (8.5, 16.6, 4), (9.5, 13, 4), (9.5, 9.5, 4), (10.5, 6, 4)])
    isle(z, "cloud", ("o", 14.5, 5, 6.4, 3.2))
    road(z, "rainbow", [(18.4, 5, 4), (19.4, 9, 4), (20, 13, 4), (19.3, 17.5, 4), (18.4, 21.5, 4), (19.6, 25.5, 4), (22, 29, 4)])
    isle(z, "cloud", ("o", 26, 30, 6.3, 3.45))
    road(z, "rainbow", [(29.8, 29, 4), (32, 25.5, 4), (32.5, 21.5, 4), (31.5, 17, 4), (31.5, 12.8, 4), (31.5, 10, 4), (32.6, 7.6, 4),
                        (34.6, 6.5, 4), (36.45, 6.5, 4)])
    isle(z, "bay", (15, 14, 18, 18), (16, 14, 18, 19))
    isle(z, "bay", (34, 19, 36, 23), (34, 18, 35, 24))
    z.put("lamp", 5, 18, "R")
    z.harps((14, 4), (18, 5), (16, 16), (23, 30), (29, 31), (35, 21))
    z.put("attack", 0, 0, 38, 35, every=1.6, max=2, lead="1-5", along=0.2, first=2)
    z.put("attack", 9, 1, 20, 8, every=2.4, max=1, burst=2, lead="1-5", along=0.2, first=1)          # on the clouds two at a time
    z.put("attack", 20, 27, 32, 33, every=2.4, max=1, burst=2, lead="1-5", along=0.2, first=1)

    # ------------------------------------------------- 2. islands and portals
    z.put("lamp", 31, 14, "U")
    # the road breaks off: a portal, and its twin across the gap
    isle(z, "isle", (42, 4, 47, 9))
    portals(z, "purple", (37, 8), (41, 8))
    # three islands, three pairs, in a ring: one way leads to the gate, one to its button
    isle(z, "isle", (53, 2, 58, 5))
    isle(z, "isle", (54, 10, 60, 14))
    portals(z, "red", (48, 4), (52, 2))
    portals(z, "blue", (48, 9), (53, 10))
    portals(z, "yellow", (58, 6), (60, 9))
    z.put("button", "green1", 56, 2)
    z.rect(61, 11, 61, 13)
    z.put("gate", "green1", 61, 11, 61, 13)
    z.wire("green1", (56, 2), (62, 2), (62, 10), (61, 10))
    z.harps((44, 6), (54, 2), (54, 12))
    z.way((37, 8), (48, 4), (56, 2), (58, 6))
    z.put("attack", 28, 0, 41, 16, every=0)
    z.put("attack", 42, 0, 61, 16, every=3.8, max=1, lead="1-4", along=0.3, first=5)
    z.put("frame", 35, 1, 38, 15, 44, 8)
    z.put("frame", 41, 1, 61, 15, 47.5, 8)

    # ------------------------------------------------- 3. the tail holds the plate
    # a road of stars around the lion, and down to the space station
    road(z, "stars", [(60, 12, 3), (64, 11.4, 3.4), (68, 8.4, 3.8), (73, 6.2, 4), (78.4, 6.8, 4), (81.4, 10.4, 4), (79.6, 14.4, 4), (74.6, 16, 4),
                      (69, 17, 4), (64.6, 18.6, 4), (61.4, 20.4, 4), (59.6, 22.8, 4)])
    isle(z, "balcony", ("o", *BALCONY))
    isle(z, "plaza", ("o", *PLAZA), (62, 23, 62, 23))
    road(z, "gangway", [(61, 28, 1.5), (62.6, 28, 1.5), (64.5, 28, 1.5)])     # one cell wide: nobody misses the plate on it
    z.put("lamp", 71, 17, "L")
    isle(z, "deck", (69, 26, 70, 28))
    portals(z, "orange", (65, 28), (68, 28))
    z.rect(71, 26, 71, 28)
    z.put("plate", "blue1", 63, 28)
    z.put("gate", "blue1", 71, 26, 71, 28)
    z.wire("blue1", (63, 28), (63, 31), (71, 31), (71, 29))
    z.harps((74, 6), (84, 10))
    z.harps((61, 22), (61, 24), (61, 26), (62, 28), (57, 25), regrow=True)
    z.way((63, 28), (65, 28))
    z.put("attack", 62, 4, 87, 19, every=1.5, max=2, lead="1-5", along=0.2, first=1.5)
    z.put("attack", 55, 19, 66, 30, every=0)
    z.put("attack", 67, 22, 72, 30, every=0)
    z.put("frame", 83, 8, 87, 13, 88, 9)          # on the balcony one looks at the crown
    z.put("frame", 55, 20, 64, 30, 63, 25)
    z.put("frame", 65, 22, 72, 30, 63, 25)

    # ------------------------------------------------- 4. the moon and the six stars
    road(z, "moonway", [(70.6, 27, 3), (74, 27, 3), (77, 27, 3.4), (80, 26.5, 4)])
    isle(z, "moon", ("o", *MOON))
    z.rect(83, 26, 85, 27, GAP)                   # a crater, and somebody is at home:
    z.put("gaps", "-", 83, 26, 85, 27)            # no saucer over it, they all stay outside
    z.put("lamp", 75, 27, "R")
    for x, y in RING:
        z.put("star", "white1", x, y)
    z.rect(91, 24, 92, 28)
    z.put("gate", "white1", 92, 24, 92, 28)
    z.harps((81, 26), (90, 26))
    z.way(*RING, *RING)
    z.put("attack", 77, 19, 92, 34, every=2.2, max=1, burst=2, lead="1-5", along=0.3, first=3)
    z.put("frame", 77, 20, 92, 33, 84, 26.5)

    # ------------------------------------------------- 5. round and round to the crown
    road(z, "galaxy", [(91.4, 26, 5), (94.5, 26.2, 4.4), (98.5, 26.8, 4), (102.8, 26, 4), (105.5, 23.2, 4.2), (105.2, 19.6, 4.4), (102.2, 16.8, 4.6),
                       (98.2, 14.8, 4.6), (94.7, 12.4, 4.4), (92.5, 9, 4), (93.8, 5.8, 4), (97.4, 3.8, 4), (102, 3.5, 4), (106.2, 4, 4),
                       (109.3, 6, 4.2), (109.3, 8.7, 4.2), (106.4, 10, 3.8), (103.6, 9.6, 3.4)])
    isle(z, "throne", ("o", *THRONE))
    z.rect(100, 7, 102, 7, SOLID)
    z.put("lamp", 95, 26, "R")
    z.harps((105, 21), (102, 3), regrow=True)     # for whoever starts again at the lamp with three notes
    z.put("crown", 101, 9)
    z.put("attack", 93, 17, 118, 35, every=1.4, max=2, lead="1-5", along=0.2, first=1.5)
    z.put("attack", 90, 0, 118, 16, every=1.4, max=1, burst=3, lead="1-6", along=0.2, first=0.5)
    z.put("frame", 89, 1, 113, 16, 98, 9)
    trim(z)

    # ------------------------------------------------- what moves around it
    def decor(name, x, y, *words, **o):
        z.put("decor", "sky_" + name, x, y, *words, **o)

    # the day: balloons, geese, a kite, the dove on its way back to the ark
    decor("balloon_a", 3.4, 12.7, sway=2, drift=0.3)
    decor("balloon_b", 4.6, 5.8, sway=2, drift=0.35)
    decor("geese", 14.2, 10.3, "flip", frames=4, ms=130, drift=0.4)
    decor("kite", 13.0, 18.0, frames=2, ms=260, sway=7, drift=0.2)
    decor("dove", 14.7, 22.6, "flip", frames=4, ms=110, drift=0.5)
    decor("balloon_c", 24.4, 4.9, sway=2, drift=0.3)
    decor("balloon_d", 28.4, 6.4, sway=2, drift=0.35)
    # the evening: the sun snores, lanterns go up, angels go up and down
    decor("snore", 25.4, 17.5, frames=4, ms=520)
    decor("zzz", 28.0, 12.6, frames=3, ms=700, drift=0.1)
    for i, (x, y) in enumerate(((36.6, 27.2), (39.4, 28.9), (35.2, 31.0), (37.9, 32.8), (41.2, 25.4))):
        decor("lantern", x, y, frames=2, ms=300 + 40 * i, sway=3, drift=0.3)
    for x, y in ((44.9, 29.4), (44.4, 25.2), (47.0, 21.9)):
        decor("angel", x, y, frames=2, ms=240, drift=0.35)
    # the night
    decor("sheep", 50.4, 13.0, frames=2, ms=500, sway=14, drift=0.3)
    decor("satellite", 65.6, 14.7, sway=5, drift=0.2)
    decor("rocket", 51.2, 24.4, frames=3, ms=90, sway=3, drift=0.35)
    decor("rock0", 66.9, 24.3, spin=14, drift=0.15)
    decor("rock1", 75.0, 21.4, spin=-10, drift=0.2)
    decor("alien", 84, 26.35, frames=4, ms=640)
    for i, (x, y) in enumerate(CHOIR):          # the others come out when the great star burns
        decor("hail", x, y, frames=2, ms=210 + 20 * i, on="white1")
    decor("comet", 97.6, 31.4, frames=3, ms=120, drift=0.5)
    decor("rock2", 103.4, 32.8, spin=9, drift=0.2)
    decor("chariot", 112.8, 20.4, "flip", frames=3, ms=110, drift=0.6)
    # who has come to see the crown
    for k, x, y in (("a", 87.4, 4.0), ("b", 88.8, 3.9), ("c", 90.1, 4.2), ("b", 113.4, 4.2), ("a", 114.9, 3.9), ("c", 116.4, 3.9), ("a", 117.8, 4.3)):
        decor("fan_" + k, x, y, frames=2, ms=260 + int(x * 10) % 7 * 26)
    for k, x, y in (("r", 107.6, 13.8), ("y", 89.2, 10.6), ("b", 111.8, 2.2), ("g", 116.0, 9.6), ("y", 118.0, 13.6), ("r", 93.4, 1.6)):
        decor("fw" + k, x, y, frames=19, ms=105)
    decor("comet", 115.6, 25.2, frames=3, ms=120, drift=0.6)
    # shooting stars, now and then, and stars that twinkle
    for x, y in ((44.4, 12.9), (69.6, 13.6), (76.0, 17.4), (98.2, 23.4), (112.0, 31.5), (57.0, 17.4)):
        decor("meteor", x, y, frames=41, ms=80)
    for i, (x, y) in enumerate(((38.6, 3.0), (45.0, 1.8), (50.2, 7.6), (62.0, 1.6), (66.2, 1.8), (57.4, 7.8), (49.2, 20.4), (53.6, 19.4), (62.6, 17.0), (71.4, 15.4),
                                (74.6, 12.2), (61.8, 24.9), (66.6, 32.2), (66.2, 23.0), (76.2, 19.4), (94.0, 30.4), (100.6, 30.2), (99.4, 19.6), (101.6, 22.6),
                                (108.4, 17.0), (113.8, 24.0), (91.0, 11.8), (95.9, 9.4), (106.4, 7.0), (110.6, 12.0), (96.4, 1.6), (105.6, 1.8), (118.4, 1.8), (47.4, 11.4))):
        decor("twa" if i % 3 else "twb", x, y, frames=4, ms=230 + i % 5 * 45)
    return z


if __name__ == "__main__":
    z = build()
    z.save()
    print(z.preview())
