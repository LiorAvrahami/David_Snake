"""The king's gardens: hedges and a brook, the pond with its islet, the walled
rose garden, the sheep, the mill pond, and the meadow where the grass gives
way to the sand.

What it teaches: a button may let a bridge grow; a plate stays down only
while something lies on it (the tail, if it is long enough: one note for each
step from the plate to the gate, less one); a sheep can be pushed, and can
hold a plate down too; and before a clock is started, all the rest has to be ready.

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
    z.rect(19, 20, 19, 20)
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
    z.rect(52, 17, 55, 19, GAP)

    # the gatehouse: a neck one cell wide, and its gate four steps further
    z.path([(61, 7.2), (62.6, 5.4), (66, 5.2), (68.6, 6.2), (69, 9)], 4.4)
    z.rect(56, 17, 61, 19)
    z.rect(56, 10, 66, 16, SOLID)
    z.rect(61, 14, 61, 16)
    z.rect(59, 7, 59, 8, SOLID)
    z.rect(60, 8, 62, 13)

    # the rose garden: in under an arch, around the lawn, and up again
    z.path([(69, 9), (69, 14), (68.7, 18), (69.5, 23.6), (72.6, 28.4), (78, 29.6), (83, 27.4), (84.6, 23.6), (81.2, 20.4), (77.6, 19.4)], 4.4)
    z.rect(63, 8, 73, 8, SOLID)
    z.rect(71, 7, 71, 7, SOLID)
    z.rect(68, 8, 70, 8)
    z.rect(72, 9, 73, 16, SOLID)
    # a walk around the sundial, one cell wide above it and below it, so that nobody
    # misses the harps in there; over it the long lane, its neck in the corner. All these
    # narrow places are next to a wall: who runs against it is where he wants to be
    z.rect(77, 1, 90, 17, SOLID)
    z.rect(74, 6, 88, 16)
    z.rect(77, 17, 79, 18)          # (not under the walk's left side: who comes down there turns)
    z.rect(77, 9, 85, 13, SOLID)
    z.rect(80, 7, 82, 15, SOLID)
    z.rect(79, 8, 83, 14, SOLID)
    z.path([(91, 3), (94, 4.6), (95, 9), (93.6, 13), (94, 17), (94, 21), (94, 25.4), (94.5, 29)], 4.4)
    z.rect(73, 0, 91, 5, SOLID)
    z.rect(74, 5, 74, 5)
    z.rect(74, 2, 91, 4)

    # the sheep: a lane one cell wide, and a lawn with a way out on its left
    z.rect(92, 28, 96, 33)
    z.rect(90, 34, 98, 35, SOLID)
    z.rect(97, 33, 105, 33)
    z.rect(104, 32, 104, 32)
    z.rect(99, 26, 112, 31)
    z.rect(102, 26, 102, 28, SOLID)

    # the meadow, and the sand
    z.ellipse(106, 9.5, 7.4, 6.4)
    z.rect(102, 10, 107, 12, SOLID)
    z.rect(99, 10, 100, 14, SOLID)
    z.path([(110, 8), (113, 8.6), (115.4, 11)], 4.4)
    z.rect(108, 11, 117, 12)
    z.rect(101, 13, 112, 14)
    z.rect(113, 13, 114, 15)
    z.rect(118, 9, 119, 19, SOLID)
    z.rect(115, 13, 117, 20)
    z.rect(115, 20, 119, 23)

    # between the two the miller's yard, with room to walk in circles, and his pond: a
    # footbridge one cell wide is the short way over it, the long way goes all around it.
    # Both come to the last cell before the gate, and below it is a place for a sheep
    z.rect(99, 15, 110, 24, SOLID)
    z.rect(99, 16, 104, 25)
    z.rect(102, 25, 104, 25, SOLID)
    z.rect(105, 16, 109, 17)
    z.rect(105, 18, 108, 24, GAP)
    z.rect(109, 18, 109, 23)
    z.rect(105, 22, 110, 22)
    z.rect(111, 15, 113, 23)
    # the mill's brook goes under the yard, the planks and the garden's wall
    z.path([(91, 17), (98, 17)], 2.3, GAP, over=SOLID)


def still(z, x0, y0, x1, y1, fx, fy):
    """While he is in there the view rests at (fx, fy): all of a riddle in one picture.
    On the roads between them such pictures make few slides out of many, and let them
    begin where he goes straight on, so that none of them hides a turn."""
    z.put("frame", x0, y0, x1, y1, fx, fy)


def build():
    z = Zone("gardens", "The king's gardens", "גני המלך", 120, saul="bush boat")
    shape(z)

    # (the way holds only what he has to touch: for a point in the open the checks'
    # bot turns round, and cuts its own tail)

    # ---- the hedge garden: easy bends, Saul in the bushes
    z.put("lamp", 6, 17, "R")
    z.way((25, 30))
    z.harps((12, 10), (22, 9))
    z.harps((10, 26), (13, 25))
    z.put("attack", 7, 1, 17, 20, every=2.6, max=1, lead="2-6", along=0.15, first=1.5)
    z.put("attack", 18, 1, 28, 25, every=2.3, max=1, lead="2-6", along=0.2, first=1)
    still(z, 0, 15, 13, 19, 15.4, 12.8)           # from the lamp, and from the palace: the slide is over before the first bend
    still(z, 9, 1, 27, 14, 16, 10)

    # the first bridge: its button cannot be missed
    z.put("button", "red21", 25, 30, hold=4)
    z.put("bridge", "red21", 28, 29, 30, 31, "R")
    z.wire("red21", (25, 30), (27.45, 30))
    z.put("attack", 9, 26, 31, 32, every=0)
    still(z, 19, 22, 27, 31, 27, 27.9)            # (from the way down on: one slide, not two)

    # the pond: an island, and an islet with the button of the bridge that leads on
    z.put("post", 33, 27, "U")
    z.way((45, 10))
    z.harps((40, 24), (48, 21))                   # the second a little off the way of who has pressed the button
    z.put("button", "yellow22", 45, 10, hold=4)
    z.put("bridge", "yellow22", 52, 17, 55, 19, "R")
    z.wire("yellow22", (45, 10), (48.5, 10), (48.5, 18), (51.4, 18))
    z.put("attack", 32, 16, 39, 32, every=2.3, max=1, lead="2-6", along=0.2, first=1)
    z.put("attack", 40, 8, 51, 22, every=3.2, max=1, lead="2-6", along=0.2, first=3)
    still(z, 31, 16, 40, 28, 38, 21.7)
    still(z, 37, 9, 52, 21, 43, 15.3)
    still(z, 41, 22, 50, 22, 43, 16)              # (no move: it is the same place, nearly)

    # ---- the gatehouse: a plate under the tail. The way goes on in sight of it,
    # so that he sees the gate shut behind him
    z.put("post", 57, 18, "R")
    z.way((61, 14))
    z.harps((61, 17), (61, 16), (61, 15), regrow=True)
    z.put("plate", "purple23", 61, 14)
    z.put("gate", "purple23", 60, 10, 62, 10)
    z.wire("purple23", (61, 14), (63, 14), (63, 10), (62, 10))
    z.put("attack", 57, 1, 71, 8, every=2.2, max=1, lead="2-6", along=0.2, first=1)
    z.put("attack", 52, 9, 64, 20, every=0)
    still(z, 53, 8, 63, 19, 60, 12.7)
    still(z, 59, 3, 71, 7, 66, 9.9)
    still(z, 67, 8, 71, 15, 66, 9.9)

    # ---- the rose garden
    z.harps((75, 29), (84, 23))
    z.put("attack", 65, 9, 87, 34, every=1.9, max=2, lead="2-6", along=0.25, first=1.2)
    still(z, 66, 18, 88, 31, 76.5, 24.1)
    still(z, 74, 17, 82, 21, 80, 14.7)            # up to the walk: he sees where its neck leads

    # the walk around the sundial: harps that grow back, and the plate far from its gate
    z.put("post", 77, 17, "U")
    z.way((81, 16), (81, 6), (81, 16), (81, 6), (74, 5))
    z.harps((80, 16), (81, 16), (82, 16), (82, 6), (81, 6), (80, 6), regrow=True)
    z.put("plate", "orange24", 74, 5)
    z.put("gate", "orange24", 86, 2, 86, 4)
    z.wire("orange24", (74, 5), (86, 5), (86, 4))
    z.put("attack", 74, 9, 88, 17, every=4.6, max=1, lead="2-6", along=0.2, first=4)      # up there he has enough to look at
    z.put("attack", 74, 1, 90, 8, every=0)
    # plate and gate and all, a little lower for who is down there; it comes when he has
    # turned into the walk
    still(z, 74, 5, 88, 16, 80, 9.7)
    still(z, 77, 16, 79, 16, 80, 14.7)
    still(z, 74, 2, 86, 4, 80, 8.3)

    # ---- the sheep: one in the way
    z.put("post", 92, 3, "R")
    z.way((98, 33))
    z.put("push", "R", 7)
    z.harps((93, 16))
    z.put("sheep", 99, 33, plate="105,33")
    z.put("plate", "blue25", 105, 33)
    z.put("gate", "blue25", 104, 32, 104, 32, "h")
    z.wire("blue25", (105, 33), (105, 32), (104, 32))
    z.put("attack", 91, 1, 97, 27, every=2.1, max=2, burst=2, lead="2-6", along=0.3, first=1)
    z.put("attack", 91, 28, 112, 35, every=0)
    still(z, 87, 1, 98, 13, 93, 8.3)
    still(z, 91, 14, 98, 23, 93.5, 19.8)

    # and one to be led to its place: the gate is 17 steps from the plate, far for a tail
    z.put("sheep", 104, 28, plate="112,26")
    z.put("plate", "red26", 112, 26)
    z.put("gate", "red26", 99, 26, 101, 26)
    z.wire("red26", (112, 26), (112, 25), (102, 25), (102, 26), (101.46, 26))
    z.way((104, 29))
    z.put("push", "U", 3)
    z.way((103, 27), (103, 26))
    z.put("push", "R", 8)

    # ---- the mill pond: the button's gate is just over the footbridge, but before it stands a
    # sheep, on the wrong side of its plate. Who presses the button and runs comes up against it,
    # and the clock runs out. The long way around the pond leads to the other side of the sheep,
    # but takes longer than the clock runs. So first the sheep, and then the button. (On its plate
    # it stays for good, and there is no other place it could be pushed to: nothing to spoil)
    z.put("post", 100, 24, "U")
    z.way((109, 19))
    z.put("push", "D", 3)
    z.way((99, 17), (101, 22), (112, 20))         # (a wide turn, so that his tail is off the bridge)
    z.harps((100, 19), regrow=True)               # for who has lost all; not on the long way, or it would lead him there
    z.put("button", "purple28", 101, 22, hold=2.8)
    z.put("sheep", 109, 22, plate="109,23")
    z.put("plate", "purple28", 109, 23)
    z.put("gate", "purple28", 110, 22, 110, 22)
    z.wire("purple28", (101, 22), (110, 22))
    z.wire("purple28", (109, 23), (110, 23), (110, 22.46))
    z.put("attack", 98, 15, 113, 25, every=0)
    z.put("attack", 111, 17, 113, 23, every=2.4, max=1, lead="2-5", along=0.4, first=0.7)       # ... until he is through
    still(z, 92, 24, 97, 33, 102, 27.9)
    still(z, 98, 26, 112, 33, 102, 27.9)
    still(z, 99, 16, 113, 25, 104, 20.3)
    still(z, 99, 26, 101, 26, 104, 20.3)           # (from the gate on: he is through)

    # ---- the meadow: a gate with two gems, one for the sheep and one for the tail
    z.put("post", 112, 18, "U")
    z.way((101, 12))
    z.put("push", "U", 7)
    z.way((117, 12), (117, 15))
    z.harps((105, 6), (108, 6), (111, 7), regrow=True)
    z.put("sheep", 101, 10, plate="101,5")
    z.put("plate", "green27", 101, 5)
    z.put("plate", "green27", 117, 12)
    z.put("gate", "green27", 115, 16, 117, 16)
    z.wire("green27", (101, 5), (101, 2.95), (118.4, 2.95), (118.4, 16), (117, 16))
    z.wire("green27", (117, 12), (117, 16))
    # Saul only while he is among the harps: at the gate he has to think, and who steps
    # aside there with a long tail bars his own way
    z.put("attack", 102, 3, 110, 9, every=2.6, max=1, lead="2-6", first=0.6)
    z.put("attack", 111, 3, 117, 15, every=0)
    z.put("attack", 98, 3, 101, 14, every=0)
    z.put("attack", 100, 13, 114, 15, every=0)
    still(z, 98, 3, 117, 14, 108, 10)
    still(z, 111, 15, 117, 16, 108, 10)
    z.put("attack", 113, 16, 119, 24, every=2.3, max=1, lead="1-4", along=0.2, first=1)
    still(z, 115, 17, 119, 23, 116, 17.2)         # the way out, seen while he is still in the gate's neck
    z.way((117, 18))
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
    d("arbour", 69.42, 8.0, "top")
    d("wheel", 97.38, 15.2, spin=-50)
    d("splash", 97.38, 16.05, frames=4, ms=170)
    d("ducks", 106.5, 19.65, spin=26)
    d("donkey", 97.4, 22.3, frames=6, ms=700)
    for i, (x, y) in enumerate(((97.35, 24.4), (97.55, 25.6), (97.3, 26.9), (97.6, 28.4), (97.4, 30.6))):
        d("rust" if i % 3 == 1 else "hen", x, y, frames=4, ms=460 + 70 * i)
    d("dog", 110.5, 34.0, frames=2, ms=950)
    d("goat", 115.4, 29.7, frames=4, ms=600)
    d("tumble", 118.0, 25.4, drift=1.0, spin=50)
    for i, (x, y) in enumerate(((16.6, 7.6), (8.2, 32.0), (16.0, 33.0), (25.2, 12.6), (36.2, 12.0), (63.0, 16.4), (76.0, 22.2), (72.6, 19.4), (81.0, 9.4), (87.4, 28.4),
                                (98.2, 8.6), (90.6, 23.4), (104.8, 10.4), (108.8, 19.6))):
        d("fly" if i % 2 else "moth", x, y, frames=3, ms=100 + 10 * (i % 3), drift=0.9)


if __name__ == "__main__":
    z = build()
    z.save()
    print(z.preview())
