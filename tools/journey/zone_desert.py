"""The desert: a canyon, an oasis, the fortress where Saul throws from the
wall, the drawbridge, the dark cave of Ein Gedi, the pale cliffs of Qumran
and the beach.

What it teaches: a spear can do something for David. It rings a gong (first
one that hangs in line with the way in, then one that runs down, with the
king's bath between it and the gate: there he has to think where to have it
rung from), and it cuts the rope of a drawbridge. And a clock can be beaten
beforehand: what lies off the way is fetched before the button is pressed.

Channels are numbered from 31 on: their names hold for the whole world."""
import math

from worldlib import Zone, FLOOR, SOLID, GAP


# the cave, from (80, 0) on: ways two and three cells wide; b: the king's bed
CAVE = """
........................
.wwwwwww................
.wwwwwww................
.ww..wwwwwwwwwwwwwwwwwww
.ww..wwwwwwwwwwwwwwwwwww
.wwwwwww...wwbbbbwwwwwww
.wwwwwww...wwbbbbwww....
.ww........wwbbbbwww....
.ww........wwwwwwwww....
.ww..www...wwwwwwwww....
.wwwwwww................
.wwwwwww................
.....www................
.....www................
"""


class Desert(Zone):
    def draw(self, x0, y0, plan):
        """Carves a way drawn with letters."""
        for y, row in enumerate(plan.strip("\n").split("\n")):
            for x, c in enumerate(row):
                if c == "w":
                    self.g[y0 + y, x0 + x] = FLOOR


def tidy(z, x0, y0, x1, y1):
    """Takes the single cells away that a winding path's round brush leaves
    at its edges: spikes one cell wide, and dents one cell wide."""
    for _ in range(3):
        for y in range(max(1, y0), min(z.h - 1, y1 + 1)):
            for x in range(max(1, x0), min(z.w - 1, x1 + 1)):
                around = [z.g[y - 1, x], z.g[y, x + 1], z.g[y + 1, x], z.g[y, x - 1]]
                n = around.count(FLOOR)
                if z.g[y, x] == FLOOR and n == 1:
                    z.g[y, x] = SOLID
                elif z.g[y, x] == SOLID and n >= 3:
                    z.g[y, x] = FLOOR


def build():
    z = Desert("desert", "The desert", "המדבר", 120, saul="camel -")

    # ------------------------------------------------------------ the canyon
    # in from the gardens, down around a rock, up between the walls, over the top
    z.path([(10, 21.5), (11, 25), (13.5, 28.5), (17, 30.5), (20, 28), (20.5, 22.5), (17.5, 17), (13.5, 12), (13.5, 7),
            (18, 4.5), (24, 5), (27.5, 8), (27.5, 12)], 4.4)
    z.ellipse(15, 29.5, 4.8, 3.8)
    z.rect(14, 29, 16, 30, SOLID)               # the rock in the middle
    z.ellipse(8, 29, 2.9, 2.4)                  # a pocket
    z.ellipse(22, 8.5, 2.3, 2.3)                # and another
    z.rect(0, 20, 5, 23)
    z.rect(6, 19, 8, 24, SOLID)
    z.rect(6, 20, 8, 22)
    z.rect(17, 6, 19, 8, SOLID)
    z.rect(17, 3, 19, 5)
    z.put("lamp", 4, 21, "R")                   # (a good way ahead: he walks on as soon as he is up)
    z.way((12, 26), (17, 31), (20, 25), (14, 13))
    z.harps((7, 29), (15, 32), (20, 23), (13, 10))
    z.put("attack", 8, 0, 30, 35, every=1.8, max=1, lead="3-5", along=0.3, first=1)
    # around the rock: all of it, in one slide. (The view slides to a frame that lies up to 9 cells ahead; so a region
    # is kept smaller than its picture: a step back on the way out does not call it back)
    z.put("frame", 6, 27, 23, 34, 15.4, 26.6)

    # the chasm: a button in a pocket, a bridge, and a harp in the other
    # pocket: who fetches it while the clock runs comes too late
    z.put("post", 18, 4, "R")
    z.path([(36, -1), (35.5, 5), (34.8, 10), (31, 14.5), (25, 14.6), (21, 16.2)], 3.2, GAP, over=SOLID)
    z.rect(26, 9, 29, 12)
    z.rect(29, 7, 32, 10)
    z.put("button", "red31", 21, 9, hold=3)
    z.put("bridge", "red31", 26, 13, 29, 16, "D")
    z.wire("red31", (21, 9), (28, 9), (28, 13))
    z.way((21, 9), (28, 12), (28, 20))
    z.path([(27.8, 18), (28, 22), (30.5, 26)], 4.2)
    z.rect(25, 13, 30, 16, GAP)
    z.rect(26, 17, 29, 18)
    z.rect(25, 19, 30, 21, SOLID)
    z.rect(27, 19, 29, 21)
    z.harps((31, 8), (28, 18))
    z.put("frame", 10, 3, 32, 12, 22.5, 9.2)   # button, bridge and harp, all the while

    # ------------------------------------------------------------- the oasis
    z.ellipse(34, 28.3, 7.8, 5.2)
    z.rect(32, 27, 35, 29, GAP)                 # the pool
    z.path([(38, 28.5), (41.4, 26.4), (42.3, 21), (42.3, 14)], 4.2)
    z.rect(40, 15, 45, 17, SOLID)
    z.rect(41, 15, 43, 17)
    z.way((34, 24), (40, 27), (42, 20))
    z.harps((30, 30), (37, 32), (42, 22))
    z.put("attack", 26, 22, 45, 34, every=2.0, max=1, burst=2, lead="4-5", along=0.3, first=1.2)
    z.put("frame", 26, 24, 39, 34, 35, 26.6)        # with the pool, the harps and Saul all around
    z.put("frame", 26, 15, 30, 23, 35, 26.6)        # (from the bridge on: one slide, not two)

    # ------------------------------------- the first court: the gong in line
    z.rect(41, 8, 44, 14)
    z.rect(41, 8, 46, 12)
    z.rect(47, 9, 47, 11)
    z.rect(48, 7, 58, 13)
    z.put("post", 42, 16, "U")
    z.way((51, 10))
    z.put("stay", 51, 10, "orange32")
    z.way((53, 12))
    z.harps((45, 10), (50, 10))
    z.put("gong", "orange32", 40, 10)
    z.put("tower", 59, 7, 59, 13, "L", 44, 7, 58, 13)
    z.rect(52, 14, 54, 20)
    z.put("gate", "orange32", 52, 14, 54, 14)
    z.wire("orange32", (40, 10), (53, 10), (53, 14))
    z.put("attack", 40, 5, 60, 20, every=0)
    z.put("frame", 41, 7, 58, 13, 49.2, 12.6)
    z.put("frame", 41, 14, 45, 23, 49.2, 12.6)      # (from the oasis up, without a stop on the way)

    # ------------------------------- the second court: ring, then run
    # this gong runs down, and the king's bath lies between it and the gate. Who
    # stands before it, as he has learnt, is too late: the wire takes the short
    # way through the water, he has to go around. But spears fly over water: the
    # same line begins on the near side, a few steps from the gate.
    # Saul's carpet ends at that line, so whoever walks his rounds there has the
    # gong hit soon (his rhythm is as long as a small round: on a longer carpet
    # he may miss it by a column for half a minute). And he cares for these few
    # columns only: a walk straight past, or home around the bath with the clock
    # running, draws one spear up the first of them, which rings nothing
    z.rect(47, 21, 62, 31)
    z.rect(51, 25, 62, 27, GAP)
    z.rect(63, 28, 67, 31)
    z.put("post", 53, 18, "D")
    z.put("stay", 57, 30, "purple33")
    z.harps((49, 23), (60, 22), (61, 28), regrow=True)
    z.put("gong", "purple33", 57, 20, hold=2.8)
    z.put("tower", 55, 32, 57, 32, "U", 55, 21, 59, 31)
    z.put("gate", "purple33", 66, 28, 66, 31)
    z.wire("purple33", (57, 20), (57, 30), (66, 30))
    z.put("attack", 46, 20, 67, 32, every=0)
    z.put("frame", 47, 16, 65, 31, 58, 25.3)        # all of it, from the gong to Saul's carpet, and already on the way down: the water must be seen in time

    # ---------------------------------------- the drawbridge and its rope
    # until the rope is cut it stands upright at the edge (decor, "drawbridge").
    # Here too Saul's carpet ends in the line, and above it he lets him be
    z.rect(68, 21, 74, 31)
    z.rect(74, 28, 74, 28, SOLID)
    z.path([(77, 18), (76, 11), (77.5, 5), (76.5, -1)], 4.6, GAP, over=SOLID)
    z.rect(75, 16, 79, 35, GAP)
    z.put("post", 68, 30, "R")
    z.way((71, 25))
    z.put("rope", "white34", 67, 24, "v")       # (its chain runs on under the flags of the way, to the bridge)
    z.put("tower", 80, 24, 80, 27, "L", 68, 24, 74, 28)
    z.put("stay", 71, 24, "white34")
    z.way((73, 30), (82, 30))
    z.put("bridge", "white34", 75, 29, 79, 31, "R")
    z.harps((72, 26), regrow=True)
    z.put("attack", 65, 20, 79, 32, every=0)
    z.put("frame", 66, 21, 74, 31, 70, 25.5)
    z.rect(80, 29, 83, 31)
    z.path([(82, 30), (86, 28), (87, 23), (86, 18)], 4.0)

    # ------------------------------------------------ the cave of Ein Gedi
    # all of it on one screen, dark but for the light around him: in from
    # below, around to the king's bed, along it to the gate; the button is
    # on his cloak, whose corner lies on the way
    z.rect(80, 0, 103, 13, SOLID)
    z.draw(80, 0, CAVE)
    z.rect(84, 13, 88, 17, SOLID)
    z.rect(85, 13, 87, 17)
    z.put("post", 86, 16, "U")
    # (the first harp is seen across the chasm: that is where the way goes on)
    z.harps((82, 30), (86, 24), (82, 9), (84, 6), (85, 1), (95, 3), (92, 9))
    z.way((87, 5), (90, 4), (98, 7), (102, 4))
    z.put("button", "blue35", 98, 7, hold=3)
    z.put("gate", "blue35", 100, 3, 100, 5)
    z.wire("blue35", (98, 7), (98, 4), (100, 4))
    z.put("attack", 80, 0, 119, 17, every=0)
    z.put("attack", 80, 18, 90, 32, every=1.7, max=1, lead="4-5", along=0.3, first=1)
    z.put("dark", 80, 0, 102, 12)
    z.put("frame", 81, 1, 103, 18, 89.1, 7)         # from the way up on: the first chamber is seen before he is in it, for there he has to turn at once

    # ----------------------------------------------- the cliffs of Qumran
    z.path([(107, 5), (108.5, 7), (108, 11), (105, 15), (104.4, 18), (106.2, 21.4), (109.5, 22.8)], 5.4)
    z.rect(104, 1, 105, 7, SOLID)
    z.rect(103, 3, 105, 5)
    z.put("post", 105, 4, "R")
    z.way((108, 9))
    z.harps((109, 9), (104, 16))
    z.put("attack", 104, 6, 119, 35, every=1.6, max=2, burst=2, lead="3-5", along=0.3, first=0.4)

    # ---------------------------------------- the beach: one dash, two gates
    # the button opens both, the way through the second is long, and harps lie
    # off it. The first one stays open behind him, so whoever comes too late
    # for the second runs back, and once more without the harps
    z.path([(110, 24), (112.3, 21), (112.3, 16)], 4.2)
    z.rect(102, 25, 114, 33, SOLID)
    z.rect(108, 18, 110, 20, SOLID)             # the tongue between the ways: Saul stands there
    z.rect(102, 18, 107, 23)
    z.rect(103, 21, 113, 24)                    # the first gate's passage
    z.rect(111, 25, 113, 26)                    # a bay with a harp
    z.rect(111, 14, 119, 17)
    z.rect(116, 0, 119, 13, GAP)
    z.rect(116, 18, 119, 35, GAP)
    z.put("post", 107, 12, "D")
    z.way((103, 19))
    z.put("button", "green36", 103, 19, hold=5.5)
    z.put("gate", "green36", 109, 21, 109, 24)
    z.put("gate", "green36", 115, 14, 115, 17)
    z.wire("green36", (103, 19), (103, 22.5), (112.5, 22.5), (112.5, 15.5), (115, 15.5))
    z.harps((112, 26), (114, 19), (111, 14))
    z.put("attack", 101, 14, 115, 30, every=2.0, max=1, burst=2, lead="3-5", along=0.3, first=0.8)
    z.put("frame", 101, 14, 114, 26, 106, 20)   # rows 14 to 26 just fit
    z.put("gaps", "boat", 115, 0, 119, 35)      # at the pier he comes by water
    z.way((111, 22), (112, 16), (117, 15))

    for part in ((9, 0, 25, 35), (26, 22, 45, 35), (80, 18, 91, 34), (100, 6, 114, 35)):
        tidy(z, *part)
    decor(z)
    return z


def decor(z):
    """What moves in the scenery (art_desert.py)."""
    def put(name, x, y, *a, **k):
        z.put("decor", "desert_" + name, x, y, *a, **k)

    # the canyon
    put("weed", 3.2, 15.0, drift=1.3, spin=70)
    put("weed", 5.2, 2.2, drift=1.6, spin=-60)
    put("camel", 2.9, 28.9, frames=3, ms=520)
    put("mare", 1.0, 29.6, frames=3, ms=610)
    put("ibex", 18.4, 11.3, frames=4, ms=700)
    put("ibex", 32.4, 5.0, frames=4, ms=820)
    put("ibexr", 37.6, 11.0, frames=4, ms=760)
    put("lizard", 15.0, 28.9, frames=2, ms=340)
    put("scorpion", 24.2, 24.2, frames=2, ms=300)
    put("hyrax", 22.7, 18.9, frames=2, ms=900)
    put("hyrax", 23.9, 19.4, frames=2, ms=1300)
    put("vulture_shadow", 24.8, 33.2, spin=-48)
    put("vulture", 24.1, 32.2, "top", spin=-48)

    # the oasis
    put("palm", 26.0, 33.9, sway=2.5)
    put("palm", 44.4, 32.0, sway=2.5)
    put("palm_small", 40.6, 35.0, sway=3)
    put("palm_small", 30.0, 35.4, sway=3)
    put("palm_small", 45.0, 34.4, sway=3)
    put("mare", 33.0, 20.4, frames=3, ms=560)
    put("fire", 33.9, 21.2, frames=3, ms=130)
    put("pot", 34.5, 20.6, frames=4, ms=220)
    put("goat", 38.0, 15.5, frames=2, ms=1400)
    put("goatr", 39.8, 13.0, frames=2, ms=1700)
    put("goat", 39.4, 14.6, frames=2, ms=1250)
    put("camel", 42.0, 34.0, frames=3, ms=610)
    put("duck", 34.1, 27.9, drift=0.45)
    put("duckling", 33.3, 28.0, drift=0.4)

    # the fortress
    for x, y in ((47.0, 5.9), (59.2, 5.9), (54.1, 32.3), (58.1, 32.3), (80.1, 23.0), (74.0, 2.9)):
        put("flag", x + 0.54, y - 0.46, frames=4, ms=170)
    put("laundry", 48.6, 16.9, frames=4, ms=420)
    put("glint", 70.6, 11.8, frames=4, ms=500)

    # what the king has in his bath
    put("bathduck", 60.3, 26.0, drift=0.9, sway=14)
    put("toyboat", 53.9, 26.2, drift=0.5, sway=7)

    # the drawbridge, as long as its rope holds
    put("drawbridge", 74.96, 30.0, off="white34")

    # the gorge
    put("fall", 77.03, 19.36, frames=3, ms=110)
    put("spray", 77.03, 20.25, frames=3, ms=130)
    put("ibexr", 82.1, 23.2, frames=4, ms=780)
    put("hyrax", 82.6, 19.4, frames=2, ms=1000)

    # the cave: the king sleeps, and snores; his cloak lies on the way. Once
    # its corner is cut he is up and gone, and outside he comes riding
    put("bed", 94.5, 6.0, on="blue35")
    put("saul", 94.5, 6.0, frames=4, ms=520, off="blue35")
    put("cloak", 97.12, 6.5, off="blue35")
    put("cloak_cut", 97.12, 6.5, on="blue35")
    put("zzz", 92.8, 3.9, "top", frames=4, ms=520, off="blue35")
    put("bat", 84.6, 5.4, "top", frames=3, ms=110, drift=2.0)
    put("bat", 96.2, 8.4, "top", frames=3, ms=130, drift=1.8)
    put("bat", 88.4, 2.6, "top", frames=3, ms=120, drift=1.5)

    # the very long snake
    put("lizard", 96.0, 23.4, frames=2, ms=360)
    put("scorpion", 98.8, 28.4, frames=2, ms=320)
    put("weed", 95.6, 29.0, drift=1.4, spin=65)
    put("vulture_shadow", 92.2, 32.8, spin=42)
    put("vulture", 91.5, 31.8, "top", spin=42)

    # Qumran
    put("goatr", 105.2, 0.5, frames=2, ms=1300)

    # the beach
    put("crab", 114.4, 7.6, frames=2, ms=260)
    put("crab", 110.7, 33.3, frames=2, ms=300)
    put("floater", 117.7, 5.6, drift=0.35, sway=6)
    put("floater", 117.7, 26.0, drift=0.35, sway=6)
    for i, y in enumerate((1.0, 4.0, 7.4, 10.0, 12.0, 19.6, 22.0, 24.6, 28.0, 31.0, 34.2)):
        put(("wave", "wave_small")[i % 2], round(116.6 + 0.55 * math.sin(y * 0.8) + 0.35 * math.sin(y * 1.9 + 1), 2), y, drift=0.22)
    for i, (x, y) in enumerate(((118.4, 1.6), (118.4, 10.6), (118.2, 21.2), (118.5, 30.6), (118.2, 33.6))):
        put("glint", x, y, frames=4, ms=430 + 40 * i)


if __name__ == "__main__":
    z = build()
    z.save()
    print(z.preview())
