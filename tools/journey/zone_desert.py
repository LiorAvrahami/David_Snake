"""The desert: nine riddles, one open field, and Goliath at its end.

What it teaches: a spear can do something for David. It rings a gong, also
through a rock (the king on his wall throws at him wherever he is), and it
sticks in wool. A gong shuts a gate as well as it opens one. Then the sling
and the gong, walls that fall when one goes round them, the dark, and at last
the giant, whom three stones fell.

How it lies (every room 33 x 15, its upper left corner in the zone):

      few_sheep 10,0   under_the_bell 43,0      the dunes            endor 156,4   the_climb 189,4
    start, the calf         jericho 50,15          93,6                                               goliath 238,10  sea
                                 abner 86,21          valley 123,15       (bones)  red_canyon 201,19

few_sheep - under_the_bell - jericho, abner - the dunes and endor - the_climb
stand door to door; between the others lies a way with a view of its own."""
import art_desert as art
from worldlib import Zone, SOLID

W = 280


class Desert(Zone):
    def way(self, pts, width=3.4):
        """A winding way that leaves the rooms' screens alone."""
        was = self.g.copy()
        c = self.path(pts, width)
        for x, y, _ in self.rooms.values():
            self.g[y:y + 15, x:x + 33] = was[y:y + 15, x:x + 33]
        self.ways.append(c)
        return c

    def fill(self, x0, y0, x1, y1):
        self.rect(x0, y0, x1, y1, SOLID)


def build():
    z = Desert("desert", "The desert", "המדבר", W, saul="camel -")
    z.ways = []                                 # the middle lines of the ways, for footprints
    z.attack(0, 0, W - 1, 35, 1.1)
    for name, x, y, flip in (("few_sheep", 10, 0, ""), ("under_the_bell", 43, 0, ""), ("jericho", 50, 15, "v"), ("dont_wake_abner", 86, 21, ""),
                             ("valley", 123, 15, ""), ("endor", 156, 4, ""), ("the_climb", 189, 4, ""), ("red_canyon", 201, 19, ""), ("goliath", 238, 10, "")):
        z.room(name, x, y, flip)
    # the witch's house is dark up to its last door: there the day falls in
    dark = next(i for i, t in enumerate(z.things) if t.startswith("dark "))
    x0, y0, x1, y1 = map(int, z.things[dark].split()[1:])
    z.things[dark] = f"dark {x0} {y0} {x1 - 1} {y1}"

    # ------------------------------------ in from the gardens, past the calf
    z.way([(0, 18), (3.6, 18), (6.2, 16), (6.6, 12), (7.6, 8.8), (10, 8)])
    z.rect(0, 17, 3, 19)
    z.rect(8, 7, 9, 9)
    z.put("lamp", 2, 18, "R")
    z.view(0, 6, (0, 3, 9, 21))

    # ------------------------------------ out of Jericho, and into the night
    z.way([(76, 30), (76.4, 31.6), (79.5, 32.7), (83, 31.4), (84, 28.6), (86, 27.6)])
    z.rect(75, 30, 77, 31)
    z.rect(83, 27, 85, 28)
    z.view(68, 21, (74, 30, 85, 35), (83, 24, 85, 29))
    z.attack(74, 24, 85, 35, 1.1)

    # ------------------------------------------- the dunes with the caravan
    z.poly([(93.2, 9.2), (97, 7.6), (106, 7.4), (119, 7.6), (123.6, 8.6), (124.6, 10), (124.4, 13), (122.5, 14.6), (122.5, 20.5), (119.5, 20.5), (119.5, 18.4),
            (112, 18.6), (103, 18.6), (96, 18.4), (93.2, 16.6)])
    z.rect(108, 18, 110, 20)                    # out of Abner's camp
    z.rect(120, 14, 122, 20)
    z.fill(113, 11, 115, 20)                    # the camels lie in a line: around the first of them he has to go
    z.fill(112, 14, 112, 16)
    z.fill(101, 7, 106, 9)                      # the tent (not under the counter in the corner), the well, a palm
    z.fill(96, 13, 97, 14)
    z.fill(105, 13, 106, 14)
    z.view(93, 6, (93, 5, 125, 14), (93, 15, 123, 20))
    z.attack(91, 5, 125, 20, 1.7)
    z.harps((95, 16), (98, 8), (124, 11))       # behind the well, in the nook beside the tent, and out beyond the water that is not there

    # -------------------------- down into the valley of the shadow of death
    z.rect(120, 21, 122, 33)
    z.way([(121, 30), (122.8, 32), (126, 32), (128, 30)], 3.2)
    z.rect(120, 31, 129, 33)
    z.rect(127, 30, 129, 31)
    z.fill(123, 30, 126, 30)
    z.view(109, 21, (120, 21, 123, 35), (120, 30, 130, 35))
    z.attack(120, 21, 130, 35, 1.1)

    # ------------------------------------ and up again, to the witch's house
    z.way([(149, 14), (148.8, 11), (147.6, 7.6), (149.4, 3.8), (153.6, 2), (159.4, 2)])
    z.rect(148, 13, 150, 14)
    z.rect(157, 1, 161, 3)
    z.view(132, 0, (141, 0, 155, 14), (156, 0, 163, 3))
    z.attack(141, 0, 163, 14, 1.2)

    # ----------- from the foot of the cliff, past the very long snake's bones
    z.way([(198, 19), (197.6, 21.4), (194.8, 24), (194.4, 27.4), (197, 30), (201, 30)])
    z.rect(197, 19, 199, 20)
    z.rect(198, 29, 200, 31)
    z.view(174, 19, (189, 19, 200, 34))
    z.attack(189, 19, 200, 34, 1.2)

    # ------------------------------------------------- the giant's footprints
    z.way([(234, 27), (235.8, 25.4), (235.4, 20.8), (236, 18.4), (238, 17.6)])
    z.rect(234, 26, 235, 28)
    z.rect(236, 17, 237, 18)
    z.view(222, 15, (234, 15, 237, 30))
    z.attack(234, 15, 237, 30, 1.2)

    # ------------------------------------------------------ behind him, the sea
    z.rect(271, 17, W - 1, 19)
    z.view(W - 33, 10, (271, 15, W - 1, 21))
    z.attack(271, 10, W - 1, 25, 0)

    z.harps((80, 34), (120, 33), (146, 8), (193, 26), (234, 23))        # each at the outer rim of a bend: a few steps too many, and the wall hurts
    decor(z)
    return z


def decor(z):
    """What moves in the scenery (art_desert.py)."""
    def at(room, name, x, y, *a, **k):
        """In a room, in its own cells; on=/off= name the room's colours as its file does."""
        x0, y0, _ = z.rooms[room]
        n = list(z.rooms).index(room) + 1
        k = {q: f"{v}{n}0" if q in ("on", "off") else v for q, v in k.items()}
        z.put("decor", "desert_" + name, round(x0 + x, 2), round(y0 + y, 2), *a, **k)

    def put(name, x, y, *a, **k):
        z.put("decor", "desert_" + name, x, y, *a, **k)

    # Sinai in smoke; somebody comes down from it and hears the music, for there is a feast below
    put("lightning", 2.55, 9.85, frames=9, ms=230)
    put("moses", 2.62, 11.38, frames=4, ms=620)
    put("bush", 3.85, 13.95, frames=3, ms=150)
    put("aaron", 16.6, 18.7, frames=2, ms=760)
    put("conga", 28.9, 18.9, frames=2, ms=330)
    put("steam", 13.2, 16.9, frames=4, ms=280)
    put("twinkle", 18.9, 16.6, frames=4, ms=190)
    put("twinkle", 22.7, 17.5, frames=4, ms=230)

    # evening, and after Abner's camp morning again: the dunes with the caravan
    put("sleepy_sun", 73.4, 34.35, frames=2, ms=1500)
    put("camel", 114, 11.6, frames=3, ms=520)
    put("joseph", 114.0, 14.5, frames=2, ms=1200)
    put("ishmaelite", 112.05, 14.95, frames=2, ms=1600)
    put("fire", 108.35, 6.45, frames=3, ms=130)
    put("pot", 108.4, 5.85, frames=4, ms=220)
    put("mirage", 119.4, 10.6, frames=3, ms=210, shy=5)                         # (whoever comes near finds sand)
    put("scorpion", 101.0, 19.6, frames=2, ms=300)
    put("lizard", 117.2, 6.4, frames=2, ms=380)
    # the way down into the valley of the shadow: a beast on the rock, and before the fire who casts it
    put("fire", 131.25, 34.02, frames=3, ms=130)
    put("shadow_play", 135.6, 32.35, frames=4, ms=300)
    # the witch's garden, the bones, what the giant left lying about, the beach
    put("bat", 150.6, 8.6, "top", frames=3, ms=120, drift=1.6)
    put("toad", 152.6, 4.55, frames=2, ms=700)
    put("wizard", 134.6, 9.2, frames=4, ms=900)
    put("wizardb", 141.9, 6.3, frames=4, ms=1100)
    for x, y in ((139.0, 7.0), (145.2, 3.6)):
        put("moth", x, y, frames=2, ms=110, drift=0.9)
    put("digger", 180.05, 27.0, frames=2, ms=420)
    put("scorpion", 176.3, 32.2, frames=2, ms=320)
    put("lizard", 187.6, 21.2, frames=2, ms=360)
    put("dog", 249.55, 27.55, frames=2, ms=900)
    put("crab", 273.6, 12.9, frames=2, ms=260)
    for x, y in ((278.0, 12.4), (277.9, 23.0)):
        put("floater", x, y, drift=0.3, sway=6)
    put("surf0", 276.1, 13.2, drift=0.2)
    put("surf1", 276.2, 23.0, drift=0.2)

    at("few_sheep", "eliab", 15, 6.55, frames=4, ms=170, on="red")
    at("few_sheep", "eliab", 15, 6.55, off="red")
    at("few_sheep", "wolf", 8.6, 13.35, frames=2, ms=1300)
    at("few_sheep", "twinkle", 30.0, 8.7, "top", frames=4, ms=260)

    # Masada: the guide explains, and pictures are taken
    at("under_the_bell", "guide", 15.6, 13.0, frames=2, ms=520)
    at("under_the_bell", "flash", 17.05, 12.67, frames=9, ms=260)
    at("under_the_bell", "offer", 7.75, 12.45, frames=2, ms=1700)
    at("under_the_bell", "gondola", 31.5, 10.2, sway=3)

    # Jericho: who lives there laughs, until it falls
    at("jericho", "city", 16, 6.85, "top", frames=2, ms=420, off="white")
    at("jericho", "rahab", 22.6, 13.2, frames=2, ms=380, on="white")
    for i in range(4):
        at("jericho", "priest", round(1.0 + 2.6 * i, 2), 13.4, frames=2, ms=700 + 90 * i)
    at("jericho", "marshal", 1.0, 3.6, frames=2, ms=460)

    # the king's camp at night: all sleep, Abner under the gong
    at("dont_wake_abner", "abner", 31.35, 8.95, frames=2, ms=900, off="red")
    at("dont_wake_abner", "halt", 23, 4, "top", frames=2, ms=420, on="red")
    at("dont_wake_abner", "zzzl", 29.75, 7.55, "top", frames=4, ms=520, off="red")
    at("dont_wake_abner", "saul", 20.35, 12.35, frames=2, ms=1100)
    at("dont_wake_abner", "zzz", 19.0, 10.9, frames=4, ms=560)
    at("dont_wake_abner", "owl", 21.1, 1.05, frames=2, ms=2300)
    for x, y in ((4.4, 10.6), (13.8, 1.0), (14.9, 9.4), (27.6, 7.4)):
        at("dont_wake_abner", "firefly", x, y, "top", frames=4, ms=330, drift=0.8)

    # the valley of the shadow of death: a table is laid, and the enemies may watch
    at("valley", "cup", 19.05, 11.0, frames=3, ms=260)
    at("valley", "flame", 16.0, 10.25, frames=3, ms=130)
    at("valley", "flame", 18.62, 10.25, frames=3, ms=130)
    at("valley", "enemy", 21.4, 11.0, frames=2, ms=700)
    at("valley", "vulture_sits", 29.6, 12.4, frames=2, ms=1500)
    at("valley", "vulture_shadow", 17.0, 3.7, spin=-38)
    at("valley", "vulture", 16.4, 2.7, "top", spin=-38)

    # the witch's house: Samuel comes up into the doorway as long as the sheep lies in the circle
    at("endor", "samuel", 20.05, 3.55, "top", frames=4, ms=260, on="purple")
    at("endor", "brew", 10.5, 5.95, frames=3, ms=240)
    at("endor", "witch", 18.35, 13.62, frames=2, ms=480)
    at("endor", "cat", 11.55, 13.55, frames=2, ms=1700)
    at("endor", "flame", 20.0, 0.2, frames=3, ms=140)
    at("endor", "flame", 20.0, 7.5, frames=3, ms=150)
    at("endor", "bat", 25.0, 6.9, frames=3, ms=120, drift=1.2)

    # the pass of Michmash
    at("the_climb", "philistine_up", 23.9, 0.45, frames=2, ms=620)
    at("the_climb", "bees", 20.7, 1.5, "top", frames=2, ms=90, drift=0.35)
    at("the_climb", "mattress", 24.0, 13.45, frames=2, ms=540)
    at("the_climb", "ibex", 1.5, 5.75, frames=4, ms=700)
    at("the_climb", "lids", 30.0, 4.67, frames=14, ms=170)
    at("the_climb", "lid", 31.2, 12.07, frames=14, ms=210)

    # the red canyon: on the heights they cook for the king
    at("red_canyon", "cook", 30.3, 3.85, frames=2, ms=430)
    at("red_canyon", "steam", 31.2, 2.6, frames=4, ms=300)
    at("red_canyon", "hyrax", 15.6, 13.75, frames=2, ms=1100)
    at("red_canyon", "partridge", 0.45, 5.6, frames=4, ms=520)
    at("red_canyon", "lizard", 30.4, 11.2, frames=2, ms=420)

    # Goliath: two armies watch. He falls into the brook (his picture lies where the last moment of his fall has it), and with him the wall behind him
    x0, y0, _ = z.rooms["goliath"]
    ch = f"white{list(z.rooms).index('goliath') + 1}0"
    z.put("decor", "goliath_down", x0 + 18.375, y0 + 7.5, on=ch)                # he is the bridge, and the door behind him one, too
    for x, y in ((15.3, 5.0), (17.4, 4.6), (19.6, 5.2), (21.8, 5.5), (15.2, 9.6), (17.0, 10.1), (19.3, 10.0), (21.6, 9.8)):
        at("goliath", "splash", x, y, "top", "once", frames=7, ms=140, on="white")
    for i, (_, (x, y), (x1, y1), deg) in enumerate(art.wall_pieces()):
        a, b, c, d = x0 + 26 + x - 0.5, y0 + 7 + y - 0.5, x0 + 26 + x1 - 0.5, y0 + 7 + y1 - 0.5
        at("goliath", f"brick{i}", a - x0, b - y0, "top", off="white", fall=f"{a:.3f},{b:.3f},{c:.3f},{d:.3f},{deg}")
    at("goliath", "rubble", 28.0, 7.5, on="white")
    at("goliath", "dust", 28.2, 7.6, "top", "once", frames=6, ms=140, on="white")
    at("goliath", "little_bird", 18.95, 7.12, frames=2, ms=600, on="white")
    at("goliath", "dizzy", 17.0, 6.2, frames=4, ms=110, on="white")
    at("goliath", "door_down", 25.2, 7.5, frames=4, ms=700, on="white")
    for i, k in ((1, 0), (4, 1), (7, 2)):
        at("goliath", f"shieldman{k}_", 2.4 + i * 1.1, 13.6, frames=2, ms=900 + 170 * k, off="white")
    at("goliath", "joysa", 4.6, 13.5, frames=2, ms=230, on="white")
    at("goliath", "joysb", 10.1, 13.5, frames=2, ms=270, on="white")
    at("goliath", "picnic", 30.05, 5.05, frames=2, ms=640, off="white")
    at("goliath", "picnic_oh", 30.05, 5.05, frames=2, ms=260, on="white")
    at("goliath", "score", 30.9, 2.55, on="white")


if __name__ == "__main__":
    z = build()
    z.save()
    print(z.preview())
