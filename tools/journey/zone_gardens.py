"""The king's gardens: hedges and a brook, the pond with its islet, the walled
rose garden, the sheep, and the meadow where the grass gives way to the sand.

What it teaches: a button may let a bridge grow; a plate stays down only
while something lies on it (the tail, if it is long enough: one note for each
step from the plate to the gate, less one); a sheep can be pushed, and can
hold a plate down too.

Channels are numbered from 21 on, to tell them from those of the other zones."""
from worldlib import Zone, FLOOR, GAP, SOLID


def shape(z):
    """The ground: water, then the winding way, then the walls that make its narrow places."""
    # the pond, and the brook that leaves it and runs down to the south
    z.ellipse(46.5, 17, 10.6, 12.4, GAP)
    z.path([(42, 7), (36, 4.5), (30.5, 5.5), (29, 10), (29.5, 16), (28.6, 22), (29, 28), (29, 32), (28, 37)], 3.2, GAP)
    z.path([(51, 8), (54, 4), (54, -2)], 3.4, GAP)

    # the hedge garden, with a pocket for who looks around
    z.rect(0, 16, 4, 18)
    z.path([(3, 17), (7.5, 16.8), (11, 14.4), (11.5, 9), (13.6, 5.6), (17.6, 4.4), (21, 6.4), (22, 11)], 4.4)
    z.rect(0, 14, 3, 15, SOLID)
    z.rect(0, 19, 3, 20, SOLID)
    z.ellipse(22, 16, 4.6, 4.6)
    z.path([(22, 19), (20.6, 23.5), (21.5, 28)], 4.4)
    z.rect(21, 15, 23, 17, SOLID)
    z.rect(10, 25, 16, 30)
    z.rect(12, 27, 14, 28, SOLID)
    z.rect(17, 28, 18, 30)
    z.rect(19, 27, 24, 30)
    z.rect(17, 31, 24, 33, SOLID)

    # over the brook, and up to the pond
    z.path([(31, 30), (33.5, 28.6), (34, 24.5), (33, 21), (34.4, 18)], 4.4)
    z.rect(25, 30, 25, 30)
    z.rect(26, 29, 27, 31)
    z.rect(28, 29, 30, 32, GAP)
    z.rect(31, 29, 32, 31)
    z.rect(31, 32, 32, 32, SOLID)
    z.rect(35, 24, 40, 25)          # a jetty

    # the island and its islet
    z.rect(33, 17, 39, 19)
    z.rect(40, 15, 51, 21)
    z.rect(41, 14, 50, 22)
    z.rect(44, 17, 47, 19, SOLID)
    z.rect(41, 9, 49, 11)
    z.rect(41, 12, 42, 13)
    z.rect(48, 12, 49, 13)
    z.rect(45, 9, 45, 9, SOLID)
    z.rect(45, 11, 45, 11, SOLID)
    z.path([(57.5, 17.5), (60, 15.5), (59.6, 10.5), (61.6, 6.6), (66, 5.6)], 4.4)
    z.rect(52, 17, 55, 19, GAP)
    z.rect(56, 17, 60, 19)
    z.rect(56, 20, 62, 22, SOLID)

    # the walled garden: in through a door one cell wide
    z.path([(69, 14), (68.7, 18), (69.5, 23.6), (72.6, 28.4), (78, 29.6), (83, 27.4), (84.6, 23.6), (81.5, 20.2), (77, 18.8), (75, 15)], 4.4)
    z.rect(63, 4, 69, 7)
    z.rect(63, 8, 72, 12, SOLID)
    z.rect(71, 13, 73, 16, SOLID)
    z.rect(69, 8, 69, 8)
    z.rect(68, 9, 70, 12)
    # up past the rose beds, with a walk around them, to the long lane above
    z.rect(77, 5, 90, 17, SOLID)
    z.rect(74, 3, 76, 17)
    z.rect(74, 6, 88, 16)
    z.rect(77, 9, 85, 13, SOLID)
    z.path([(91, 3), (94, 4.5), (95, 9), (93.5, 14), (95, 19.5), (94, 25), (94.5, 29)], 4.4)
    z.rect(77, 1, 91, 5, SOLID)
    z.rect(77, 3, 77, 3)
    z.rect(78, 2, 91, 4)

    z.ellipse(95.4, 16, 4.0, 4.4)       # around a well
    z.rect(95, 15, 96, 17, SOLID)

    # the sheep: a lane one cell wide, and a lawn with a way out on its right
    z.rect(92, 28, 96, 31)
    z.rect(90, 32, 98, 34, SOLID)
    z.rect(97, 31, 105, 31)
    z.rect(104, 30, 104, 30)
    z.rect(99, 21, 108, 29)
    z.rect(109, 27, 112, 29)
    z.rect(110, 15, 112, 26)

    # the meadow, and the sand
    z.ellipse(106, 9.5, 7.4, 6.4)
    z.rect(102, 10, 107, 12, SOLID)
    z.rect(99, 10, 100, 14, SOLID)
    z.rect(100, 15, 109, 19, SOLID)
    z.path([(110, 8), (113, 8.6), (115.4, 11)], 4.4)
    z.rect(108, 11, 117, 12)
    z.rect(101, 13, 112, 14)
    z.rect(113, 13, 114, 19, SOLID)
    z.rect(118, 9, 119, 19, SOLID)
    z.rect(115, 13, 117, 20)
    z.rect(115, 20, 119, 23)


def build():
    z = Zone("gardens", "The king's gardens", "גני המלך", 120, saul="bush boat")
    shape(z)

    # ---- the hedge garden: easy bends, Saul in the bushes
    z.put("lamp", 6, 17, "R")
    z.way((11, 10), (18, 4), (22, 10), (25, 16), (21, 22), (21, 28), (25, 30))
    z.harps((12, 10), (22, 9))
    z.harps((10, 26), (13, 25))
    z.put("attack", 7, 1, 17, 20, every=2.6, max=1, lead="2-6", along=0.15, first=1.5)
    z.put("attack", 18, 1, 28, 25, every=2.3, max=1, lead="2-6", along=0.2, first=1)

    # the first bridge: its button cannot be missed
    z.put("button", "red21", 25, 30)
    z.put("bridge", "red21", 28, 29, 30, 31, "R")
    z.wire("red21", (25, 30), (28, 30))
    z.put("attack", 9, 26, 31, 32, every=0)

    # the pond: an island, and an islet with the button of the bridge that leads on
    z.put("lamp", 33, 27, "U")
    z.way((34, 20), (42, 18), (42, 14), (45, 10), (49, 13), (50, 17), (57, 18))
    z.harps((40, 24), (46, 21))
    z.put("button", "yellow22", 45, 10)
    z.put("bridge", "yellow22", 52, 17, 55, 19, "R")
    z.wire("yellow22", (45, 10), (53.5, 10), (53.5, 17))
    z.put("attack", 32, 16, 39, 32, every=2.3, max=1, lead="2-6", along=0.2, first=1)
    z.put("attack", 40, 8, 51, 22, every=3.2, max=1, lead="2-6", along=0.2, first=3)
    z.put("frame", 40, 9, 51, 22, 45, 15.5)

    # ---- the walled garden: a plate under the tail
    z.put("lamp", 60, 13, "U")
    z.way((60, 9), (64, 6), (68, 6), (69, 8), (69, 13))
    z.harps((64, 6), (66, 6), (68, 6), regrow=True)
    z.put("plate", "purple23", 69, 8)
    z.put("gate", "purple23", 68, 12, 70, 12)
    z.wire("purple23", (69, 8), (67.05, 8), (67.05, 12), (68, 12))
    z.put("attack", 56, 1, 62, 20, every=2.2, max=1, lead="2-6", along=0.2, first=1)
    z.put("attack", 63, 1, 72, 14, every=0)

    z.way((69, 22), (76, 29), (84, 25), (80, 19))
    z.harps((75, 29), (84, 23))
    z.put("attack", 65, 15, 87, 34, every=1.9, max=2, lead="2-6", along=0.25, first=1.2)

    # the ring of roses: harps that grow back, and the plate far from its gate
    z.put("lamp", 80, 19, "L")
    z.way((75, 16), (79, 15), (85, 15), (87, 11), (83, 7), (79, 7), (75, 4), (77, 3), (89, 3))
    z.harps((79, 15), (81, 15), (83, 15), (85, 15), (87, 11), (83, 7), (81, 7), (79, 7), regrow=True)
    z.put("plate", "orange24", 77, 3)
    z.put("gate", "orange24", 88, 2, 88, 4)
    z.wire("orange24", (77, 3), (77, 4.85), (88, 4.85), (88, 4))
    z.put("attack", 74, 5, 90, 22, every=4.2, max=1, lead="2-6", along=0.2, first=3)
    z.put("attack", 74, 1, 90, 4, every=0)
    z.put("frame", 74, 2, 88, 16, 80, 9)

    # ---- the sheep: one in the way
    z.put("lamp", 92, 3, "R")
    z.way((94, 10), (93, 16), (94, 24), (98, 31))
    z.put("push", "R", 6)
    z.harps((93, 16), (98, 16))
    z.put("sheep", 99, 31)
    z.put("plate", "blue25", 105, 31)
    z.put("gate", "blue25", 104, 30, 104, 30, "h")
    z.wire("blue25", (105, 31), (105, 30), (104, 30))
    z.put("attack", 91, 1, 99, 25, every=2.1, max=2, burst=2, lead="2-6", along=0.3, first=1)
    z.put("attack", 90, 26, 108, 32, every=0)

    # and one to be led to its place: no tail is long enough for that gate
    z.put("sheep", 104, 25)
    z.put("plate", "red26", 99, 21)
    z.put("gate", "red26", 110, 20, 112, 20)
    z.wire("red26", (99, 21), (99, 20), (110, 20))
    z.way((104, 28), (104, 26))
    z.put("push", "U", 5)
    z.way((106, 22), (106, 21), (105, 21))
    z.put("push", "L", 6)
    z.way((106, 27), (111, 27), (111, 19))
    z.harps((112, 24))
    z.put("attack", 99, 20, 109, 29, every=0)
    z.put("attack", 110, 20, 112, 29, every=2.6, max=1, lead="2-6", along=0.5, first=0.6)
    z.put("frame", 99, 21, 112, 29, 104, 25.5)

    # ---- the meadow: a gate with two gems, one for the sheep and one for the tail
    z.put("lamp", 111, 17, "U")
    z.way((111, 14), (104, 14), (101, 13))
    z.put("push", "U", 8)
    z.way((103, 6), (108, 6), (112, 8), (116, 11), (116, 14))
    z.harps((105, 6), (108, 6), regrow=True)
    z.put("sheep", 101, 10)
    z.put("plate", "green27", 101, 5)
    z.put("plate", "green27", 116, 11)
    z.put("gate", "green27", 115, 15, 117, 15)
    z.wire("green27", (101, 5), (101, 2.95), (118.4, 2.95), (118.4, 15), (117, 15))
    z.wire("green27", (116, 11), (116, 15))
    z.put("attack", 105, 3, 117, 14, every=2.6, max=1, lead="2-6", along=0.3, first=2.2)
    z.put("attack", 98, 3, 104, 14, every=0)
    z.put("attack", 100, 13, 112, 19, every=0)
    z.put("frame", 110, 15, 112, 19, 108, 13)
    z.put("frame", 98, 3, 117, 14, 108, 10)

    z.put("lamp", 116, 17, "D")
    z.way((116, 21), (118, 21))
    z.put("attack", 113, 16, 119, 24, every=2.3, max=1, lead="1-4", along=0.2, first=1)
    alive(z)
    return z


def alive(z):
    """What moves in the scenery, just for the eye."""
    d = lambda name, x, y, *more, **opts: z.put("decor", "gardens_" + name, x, y, *more, **opts)
    d("arch", 3.4, 17, "top")
    d("lost", 6.11, 7.86, frames=4, ms=380)
    d("jet", 21.96, 15.95, frames=4, ms=170)
    d("zzz", 13.0, 26.5, frames=4, ms=620)
    d("sprinkler", 6.45, 23.6, spin=100)
    d("shirt", 5.6, 28.46, sway=5)
    d("pants", 6.85, 28.5, sway=5)
    d("socks", 7.9, 28.46, sway=6)
    d("peacock", 25.9, 5.4, frames=6, ms=800)
    d("mole", 25.0, 24.7, frames=8, ms=420)
    d("cat", 34.0, 7.5, frames=4, ms=420)
    d("koi", 33.9, 4.7, spin=34)
    d("koi", 42.3, 25.3, spin=30)
    d("frog", 44.7, 12.5, frames=6, ms=330)
    d("ducks", 48.6, 25.8, spin=26)
    d("fish", 53.2, 24.6, frames=10, ms=230)
    d("fish", 46.2, 6.6, frames=10, ms=260)
    d("flag", 45.8, 17.12, sway=5)
    d("scare", 61.05, 27.5, sway=2)
    d("crow", 60.3, 26.92, frames=4, ms=450)
    d("pinwheel", 61.1, 22.4, spin=150)
    d("pinwheel", 61.1, 32.9, spin=190)
    d("bees", 63.5, 10.8, spin=170)
    d("bees", 64.1, 13.0, spin=140)
    d("dog", 102.62, 18.82, frames=2, ms=950)
    d("goat", 115.4, 29.4, frames=4, ms=600)
    d("tumble", 118.0, 25.4, drift=1.0, spin=50)
    for i, (x, y) in enumerate(((16.6, 7.6), (8.2, 32.0), (16.0, 33.0), (25.2, 12.6), (36.2, 12.0), (63.0, 16.4), (76.0, 22.2), (72.6, 19.4), (81.0, 9.4), (87.4, 28.4),
                                (98.2, 8.6), (101.0, 16.4), (110.0, 19.4), (99.0, 26.0))):
        d("fly" if i % 2 else "moth", x, y, frames=3, ms=100 + 10 * (i % 3), drift=0.9)


if __name__ == "__main__":
    z = build()
    z.save()
    print(z.preview())
