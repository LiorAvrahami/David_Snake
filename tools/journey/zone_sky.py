"""Over the rainbow: a rainbow road up into the evening, islands joined by
portals, a plate on the far side of one, the moon with its six stars, Saul's
own ship, and the crown in the middle of a galaxy."""
import math

import numpy as np

from worldlib import FLOOR, GAP, SOLID, Zone, spline

EDGE = 0.28                     # how far inside a road's painted edge its outermost cells' centres lie
MOON = (84, 26.5, 7.9, 6.2)     # its plain: an ellipse of cells
THRONE = (97, 9, 3.7, 2.4)
PLAZA = (57, 27, 4.8, 3.3)      # a round place to gather notes before the plate
DECK = 110                      # Saul's own ship: the column he walks up and down in
CHOIR = [(81.6, 19.65), (86.4, 19.65), (89.6, 32.2), (86.3, 33.35), (81.7, 33.35)]     # holes in the moon's rim
SHIP = (114.5, 25.4, 4.4, 6.9)  # the ship behind it: an ellipse; and the lamps around its rim
BULBS = [(round(SHIP[0] + (SHIP[2] - 0.52) * math.cos(math.radians(a)), 2), round(SHIP[1] + (SHIP[3] - 0.52) * math.sin(math.radians(a)), 2))
         for a in (0, 20, 38, 72, 90, 108, 252, 270, 288, 322, 340)]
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


def pan(z, lo, hi, *stops, down=False):
    """The view slides instead of jumping from one frame to the next: over
    the columns between the [stops] (column, focus x, focus y), on the rows
    [lo]..[hi], the focus goes evenly from each stop to the next. With [down]
    the stops are rows, and [lo]..[hi] columns."""
    for (a, fxa, fya), (b, fxb, fyb) in zip(stops, stops[1:]):
        for k in range(a, b + 1):
            t = (k - a) / (b - a)
            z.put("frame", *((lo, k, hi, k) if down else (k, lo, k, hi)), round(fxa + (fxb - fxa) * t, 1), round(fya + (fyb - fya) * t, 1))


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
    isle(z, "bay", ("o", 17, 16, 2.6, 2.6))
    isle(z, "bay", ("o", 34.2, 21, 2.6, 3.2))
    z.put("lamp", 5, 18, "R")
    z.harps((14, 4), (18, 5), (16, 16), (23, 30), (29, 31), (35, 21))
    z.put("attack", 0, 0, 38, 35, every=1.4, max=2, lead="1-5", along=0.2, first=2)
    z.put("attack", 9, 1, 20, 8, every=2, max=1, burst=2, lead="1-5", along=0.2, first=1)            # on the clouds two at a time
    z.put("attack", 20, 27, 32, 33, every=2, max=1, burst=2, lead="1-5", along=0.2, first=1)

    # ------------------------------------------------- 2. islands and portals
    z.put("post", 31, 14, "U")
    # the road breaks off: a portal, and its twin across the gap
    isle(z, "isle", (42, 4, 47, 9))
    portals(z, "purple", (37, 8), (41, 8))
    # three islands, three pairs, in a ring: one way leads to the gate, one to its button
    isle(z, "isle", (53, 2, 58, 5))
    isle(z, "isle", (54, 10, 60, 13))
    portals(z, "red", (48, 4), (52, 2))
    portals(z, "blue", (48, 9), (53, 10))
    portals(z, "yellow", (58, 6), (60, 9))
    z.put("button", "green1", 56, 2, hold=5)
    z.rect(61, 11, 61, 13)
    z.put("gate", "green1", 61, 11, 61, 13)
    z.wire("green1", (56, 2), (62, 2), (62, 10), (61, 10))
    z.harps((32, 10), (33, 8), (35, 8), (44, 6), (54, 2), (54, 12), regrow=True)      # the first three lead into the portal
    z.way((37, 8), (48, 4), (56, 2), (58, 6))
    z.put("attack", 28, 0, 41, 16, every=0)
    z.put("attack", 42, 0, 61, 16, every=3.8, max=1, lead="1-4", along=0.3, first=5)
    pan(z, 28, 35, (6, 40, 8.6), (18, 32.4, 15.6), down=True)       # before he jumps he sees all the islands
    pan(z, 4, 9, (34, 41, 8.5), (37, 43.5, 8))
    z.put("frame", 41, 1, 48, 10, 46, 8)
    z.put("frame", 52, 1, 58, 7, 50, 8)
    pan(z, 9, 14, (53, 51, 8), (61, 55.5, 8.3))
    pan(z, 4, 14, (62, 57, 8.3), (76, 76, 8.6))

    # ------------------------------------------------- 3. the tail holds the plate
    # a road of stars around the lion, and back underneath, around the place it leads to
    road(z, "stars", [(60, 12, 3), (64, 11.4, 3.4), (68, 8.4, 3.8), (73, 6.2, 4), (78.4, 6.8, 4), (81.4, 10.4, 4), (79.6, 14.4, 4), (74.6, 16.4, 4),
                      (69, 17.6, 4), (63, 18.4, 4), (57, 18.5, 4), (52.6, 19.6, 4), (50.4, 22.7, 4), (51.6, 25.8, 4), (54.6, 27, 4)])
    isle(z, "plaza", ("o", *PLAZA), (58, 23, 61, 25), (54, 29, 58, 30))
    z.put("post", 71, 17, "L")
    # the plate that opens this place's gate lies out there on a lane, between
    # two portals: his tail has to reach from there back to the gate
    portals(z, "orange", (53, 30), (71, 23))
    portals(z, "green", (62, 23), (65, 23))
    isle(z, "lane", (65, 23, 71, 23))
    z.put("plate", "blue1", 67, 23)
    z.rect(62, 26, 62, 28)
    z.put("gate", "blue1", 62, 26, 62, 28)
    z.wire("blue1", (67, 23), (67, 24.6), (62, 24.6))
    z.harps((74, 6), (81, 10))
    z.harps((66, 18), (60, 19), (53, 19), (50, 23), (54, 26), (55, 28), (55, 30), regrow=True)
    z.way((53, 30), (65, 23))
    z.put("attack", 46, 4, 87, 24, every=1.3, max=2, lead="1-5", along=0.2, first=1.5)
    z.put("attack", 53, 24, 61, 30, every=3.6, max=1, lead="1-4", along=0.2, first=2.5)
    z.put("attack", 62, 21, 72, 24, every=0)
    z.put("frame", 77, 5, 83, 14, 79, 10.5)                 # from the bend he sees the crown, and the void before it
    z.put("frame", 49, 22, 62, 31, 60.5, 24.4)              # the whole riddle at once: portals, plate and gate
    z.put("frame", 65, 23, 71, 23, 60.5, 24.4)

    # ------------------------------------------------- 4. the moon and the six stars
    road(z, "moonway", [(61.4, 27, 3), (66, 27.2, 3.4), (70.4, 28, 4), (74.6, 27.7, 4), (77.4, 27, 4), (80, 26.5, 4)])
    isle(z, "moon", ("o", *MOON))
    z.rect(83, 26, 85, 27, GAP)                   # a crater, and somebody is at home:
    z.put("gaps", "-", 83, 26, 85, 27)            # no saucer over it, they all stay outside
    z.put("post", 66, 27, "R")
    for x, y in RING:
        z.put("star", "white1", x, y)
    z.rect(91, 24, 92, 28)
    z.put("gate", "white1", 92, 24, 92, 28)
    z.harps((81, 26), (90, 26))
    z.way(*RING)
    z.put("stay", *RING[-1], "white1")
    z.put("attack", 77, 19, 92, 34, every=2, max=1, burst=2, lead="1-5", along=0.3, first=3)
    z.put("frame", 78, 20, 89, 33, 81, 26.5)                # all six stars, and the gate
    pan(z, 25, 29, (63, 62, 24.5), (80, 81, 26.5))          # and up to there it slides

    # ------------------------------------------------- 5. Saul's ship, and the crown
    road(z, "galaxy", [(91.4, 26, 5), (95, 26.3, 4.4), (99.4, 27.4, 4.2), (103.4, 27.1, 4.2), (105.6, 24.6, 4.2), (105.6, 21.4, 4.2), (104.4, 19, 4.2),
                       (101.2, 17.8, 4.2), (96.6, 17.1, 4.2), (92.2, 15.6, 4.2), (89.4, 12.8, 4.2), (88.4, 9.2, 4), (89.6, 5.7, 4), (93, 3.7, 4), (97.2, 3.3, 4),
                       (100.9, 4.2, 4), (102.7, 6.7, 4), (101.6, 8.9, 3.6), (99.2, 9.4, 2.8)])
    isle(z, "throne", ("o", *THRONE))
    z.rect(96, 7, 98, 7, SOLID)                   # the throne
    z.put("post", 95, 26, "R")
    # he stands on its deck himself; the gate is his, and only his own spear opens it
    z.rect(DECK, 20, DECK, 31, SOLID)
    z.put("tower", DECK, 20, DECK, 31, "L", 98, 22, 108, 30)
    z.put("gong", "red1", 103, 23)
    z.put("gate", "red1", 104, 21, 107, 21)
    z.wire("red1", (103, 23), (103, 21))
    z.harps((100, 28), regrow=True)               # for whoever starts again at the lamp with three notes
    z.harps((98, 3), regrow=True)
    z.put("crown", 97, 9)
    z.way((105, 23))
    z.put("stay", 105, 23, "red1")
    z.put("attack", 93, 21, 108, 35, every=0)
    z.put("attack", 84, 0, 108, 20, every=1.4, max=1, burst=3, lead="1-6", along=0.2, first=0.5)
    z.put("gaps", "-", 92, 5, 102, 7)             # nobody hovers over the throne
    pan(z, 21, 30, (90, 82, 26.2), (104, 98, 24), (107, 98, 23.6))
    pan(z, 15, 20, (90, 96, 11), (107, 98, 22))
    z.put("frame", 85, 1, 105, 14, 96, 9)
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
    for i, (x, y) in enumerate(((36.6, 26.9), (38.6, 28.6), (34.9, 30.6), (37.0, 31.6), (39.3, 24.4))):
        decor("lantern", x, y, frames=2, ms=300 + 40 * i, sway=3, drift=0.3)
    for x, y in ((41.6, 29.6), (41.3, 25.4), (43.9, 22.0)):
        decor("angel", x, y, frames=2, ms=240, drift=0.35)
    # the night
    decor("sheep", 50.0, 13.4, frames=2, ms=500, sway=14, drift=0.3)
    decor("rocket", 46.4, 24.9, frames=3, ms=90, sway=3, drift=0.35)
    decor("satellite", 65.6, 14.6, sway=5, drift=0.2)
    decor("rock0", 58.6, 33.4, spin=14, drift=0.15)
    decor("rock1", 70.8, 32.2, spin=-10, drift=0.2)
    decor("alien", 84, 26.35, frames=4, ms=640)
    for i, (x, y) in enumerate(CHOIR):          # the others come out when the great star burns
        decor("hail", x, y, frames=2, ms=210 + 20 * i, on="white1")
    # Saul's ship: its lights, a radar, and what a spear in the wrong place does to it
    for i, (x, y) in enumerate(BULBS):
        decor("bulb", x, y, frames=4, ms=300 + i % 3 * 40)
    decor("radar", 113.5, 20.95, spin=70)
    for i, (x, y) in enumerate(((112.35, 22.7), (112.35, 28.1), (116.65, 22.7))):
        decor("siren", x, y, frames=2, ms=170 + 30 * i, on="red1")
        decor("smoke", x + 0.5, y - 0.9, frames=4, ms=150 + 20 * i, on="red1")
    decor("zzz", 115.3, 24.3, frames=3, ms=820, drift=0.08, off="red1")        # the cat, until the alarm
    decor("chariot", 95.4, 21.8, "flip", frames=3, ms=110, drift=0.4)
    decor("comet", 94.6, 32.0, frames=3, ms=120, drift=0.4)
    decor("rock2", 104.6, 31.6, spin=9, drift=0.2)
    # who has come to see the crown: they wait, and once he has it they wave and there are fireworks
    for k, x, y in (("a", 111.0, 3.6), ("b", 112.5, 3.3), ("c", 114.0, 3.3), ("a", 115.4, 3.7), ("b", 107.6, 8.2), ("c", 109.0, 8.0), ("a", 110.3, 8.3)):
        decor(f"fan_{k}0", x, y, off="crown")
        decor("fan_" + k, x, y, frames=2, ms=260 + int(x * 10) % 7 * 26, on="crown")
    for k, x, y in (("r", 107.0, 4.2), ("y", 91.8, 9.0), ("b", 113.6, 8.0), ("g", 117.0, 6.2), ("y", 109.6, 11.4), ("r", 85.0, 4.6),
                    ("g", 94.4, 13.4), ("b", 87.0, 14.4), ("r", 114.6, 13.2), ("y", 116.4, 2.2)):
        decor("fw" + k, x, y, frames=12, ms=105, on="crown")
    # shooting stars, now and then, and stars that twinkle
    for x, y in ((44.6, 13.0), (57.6, 15.0), (85.0, 9.0), (100.6, 21.0), (106.4, 32.6), (74.4, 23.0)):
        decor("meteor", x, y, frames=41, ms=80)
    for i, (x, y) in enumerate(((38.6, 3.0), (45.0, 1.8), (50.2, 7.6), (62.0, 1.6), (66.2, 1.8), (57.4, 7.8), (47.0, 20.6), (54.6, 22.4), (47.6, 16.0), (71.4, 14.8),
                                (74.6, 12.2), (59.2, 21.4), (62.8, 31.9), (66.2, 21.6), (76.0, 20.4), (94.0, 30.6), (100.6, 31.2), (101.4, 24.2),
                                (94.6, 23.9), (106.6, 13.0), (92.4, 6.4), (92.3, 11.9), (106.4, 7.0), (112.6, 13.4), (91.0, 0.8), (105.6, 1.8), (118.4, 1.8), (46.6, 11.4))):
        decor("twa" if i % 3 else "twb", x, y, frames=4, ms=230 + i % 5 * 45)
    return z


if __name__ == "__main__":
    z = build()
    z.save()
    print(z.preview())
