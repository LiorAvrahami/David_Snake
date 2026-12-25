"""The sea: the pier, the lighthouse on its atoll, Moses and the first parted
sea, the shore of the exodus, Jaffa by day and its harbour by night, the ark
on its mountain, the harbour of Ezion-Geber, the ship of Tarshish, the bread
upon the waters, the Red Sea once more, and the great fish, from whose back
the rainbow rises at the end of the world.

Two rows of rooms, and between them the ways. Above, from left to right:
arise_go, ark, the field (the harbour), bread; below: which_way_in,
not_a_hoof, sleeper, ape_of_tarshish, nachshon. Straight from one screen into
the next one goes from Jonah's town down into the sleepers' harbour, from the
ark into the field, and from there down to the ape.

Colours of the ways' own things begin at 90."""
import math

import numpy as np

from art_sea import LEAP
from worldlib import Zone, FLOOR, SOLID, GAP

W = 240
# the lines from their buttons and plates to their gates, where the ones that rooms.py leads would mislead (in the cells of the room as it
# stands here): the button's ran across the gangway by which David comes in, like a tripwire. Now it goes along the walls to the one post,
# and the plate's round outside of the cabin to the other one.
LINES = {
    "ape_of_tarshish": (("yellow1", (2, 12), (16, 12), (16, 8.1), (24.25, 8.1), (24.25, 2), (24, 2)), ("yellow2", (11, 4), (13, 4), (13, 7), (20, 7), (20, 2)),
                        ("purple", (30, 12), (18, 12), (18, 11), (12.25, 11), (12.25, 8), (12, 8))),
}


# what stands on the quay of Ezion-Geber (cells, both corners included): crates from Ophir, the gold; and the customs' hut
GOODS = (151, 9, 153, 10), (155, 12, 156, 13)
CUSTOMS = (162, 12, 165, 13)


class Sea(Zone):
    """A zone that remembers what its ways are made of, for the painter."""

    def __init__(self):
        super().__init__("sea", "The sea", "הים", W, saul="plain boat")
        self.g[:] = GAP
        self.kind = np.full(self.g.shape, "", dtype="U16")
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w]

    def lay(self, kind, m):
        self.g[m] = FLOOR
        self.kind[m] = kind

    def box(self, x0, y0, x1, y1):
        return (self.xx >= x0) & (self.xx <= x1) & (self.yy >= y0) & (self.yy <= y1)

    def land(self, *shapes):
        """Beaches, rocks and quays beside the way: Saul stands there on his own feet, and the spears stick."""
        for m in shapes:
            self.g[m & (self.g == GAP)] = SOLID

    def riddle(self, name, x, y, flip=""):
        """A room, with something solid all around in its own screen (it may look like anything)."""
        self.g[y:y + 15, x:x + 33] = SOLID
        r = self.room(name, x, y, flip)
        for colour, *pts in LINES.get(name, ()):
            c = colour.rstrip("0123456789")
            c += str(len(self.rooms)) + (colour[len(c):] or "0")            # (as it is called in the world: yellow1 is yellow61 in the sixth room)
            assert any(t.startswith(f"wire {c} ") for t in self.things), c
            self.things = [t for t in self.things if not t.startswith(f"wire {c} ")]
            self.wire(c, *[(x + a, y + b) for a, b in pts])
        here = self.box(x, y, x + 32, y + 14)
        self.kind[here & (self.g == FLOOR)] = name
        for t in r.things:
            if t.kind == "sea":
                for a, b in t.cells:
                    self.kind[y + b, x + a] = "bed"
            if t.kind == "portal":              # out in the water, for stones only: no way
                a, b = x + t.at[0], y + t.at[1]
                if all(self.g[b + d, a + c] != FLOOR for c, d in ((0, 1), (1, 0), (0, -1), (-1, 0))):
                    self.kind[b, a] = "pad"
        return r

    def part(self, kind, x0, y0, x1, y1):
        """This piece of a room's floor is of another kind."""
        self.kind[self.box(x0, y0, x1, y1) & (self.g == FLOOR)] = kind


def build():
    z = Sea()
    box = z.box

    # ------------------------------------------------- the pier, and the atoll
    z.lay("pier", box(0, 17, 7, 19) | box(5, 20, 7, 25) | box(8, 24, 8, 25))
    z.land(box(3, 20, 4, 21), box(6, 16, 7, 16))
    z.put("gaps", "-", 3, 22, 4, 24)                        # (where somebody fishes)
    z.put("lamp", 2, 18, "R")
    z.view(0, 14, (0, 14, 8, 28))
    z.attack(0, 0, 8, 35, 1.2)
    z.riddle("which_way_in", 9, 14)
    z.part("mole", 9, 14, 41, 20)

    # ------------------------------------------------- the first parted sea
    z.lay("landing", box(42, 17, 46, 19))
    z.lay("shore", box(43, 27, 47, 29))
    z.lay("bed", box(43, 20, 46, 26))
    z.land(box(47, 15, 50, 19), box(42, 27, 42, 31), box(43, 30, 47, 31), box(47, 24, 47, 26))
    z.put("button", "teal90", 43, 19, to="46,19")
    z.put("sea", "teal90", 43, 20, 46, 26, 44, 20, hold=6)
    z.view(28, 16, (42, 16, 47, 30))
    z.attack(42, 0, 47, 35, 0)
    z.harps((43, 24))                                       # on the bottom of the sea: it can be seen before anybody knows how to get there
    z.riddle("not_a_hoof", 48, 21)

    # ------------------------------------------------- up to Jaffa: by day, and by night
    z.lay("sand", box(81, 23, 85, 25) | box(82, 19, 85, 22) | box(83, 15, 85, 18))
    z.land(box(80, 15, 82, 22), box(81, 26, 85, 28))
    z.view(66, 13, (81, 15, 85, 26))
    z.attack(81, 15, 85, 26, 1.2)
    z.riddle("arise_go", 71, 0)
    z.riddle("sleeper", 86, 15)

    # ------------------------------------------------- it dawns; the mountain
    z.lay("ridge", box(110, 9, 112, 14) | box(110, 6, 114, 8))
    z.land(box(109, 5, 109, 14), box(110, 5, 114, 5), box(113, 9, 114, 9))
    z.put("gaps", "-", 113, 10, 114, 14)                    # (there are only clouds)
    z.view(105, 3, (110, 5, 114, 14))
    z.attack(110, 5, 114, 14, 1.1)
    z.riddle("ark", 115, 0)

    # ------------------------------------------------- the harbour: the field
    # (a dock in it, with a ship, and beside her the place where she is unloaded: the crane, and what there is to be seen)
    z.lay("quay", box(148, 5, 159, 16) | box(160, 12, 168, 16) | box(167, 17, 168, 17))
    for x0, y0, x1, y1 in GOODS + (CUSTOMS,):
        z.g[y0:y1 + 1, x0:x1 + 1] = SOLID
        z.kind[y0:y1 + 1, x0:x1 + 1] = ""
    z.land(box(160, 5, 168, 8), box(148, 17, 172, 17), box(169, 15, 172, 16))
    z.put("gaps", "-", 158, 9, 169, 11)
    z.put("gaps", "-", 161, 5, 169, 8)                      # (where the crane stands, and where two play chess)
    z.put("gaps", "-", 169, 15, 172, 16)
    z.view(147, 3, (148, 4, 168, 17))
    z.attack(148, 0, 168, 17, 1.7)
    z.harps((157, 8), (150, 13), (158, 15))                 # they draw a large S: over the rose, round what came from Ophir, round the gold
    z.riddle("ape_of_tarshish", 152, 18, "v")

    # ------------------------------------------------- from the ship to the baker
    z.lay("jetty", box(173, 15, 191, 17))
    z.view(169, 12, (173, 15, 191, 17))
    z.attack(173, 15, 191, 17, 1.2)
    z.harps((190, 17))                                      # at the jetty's end, past the way on
    z.riddle("bread", 170, 0)
    z.g[14, 173:188] = GAP                                  # (water, between the baker's rock and the jetty)
    z.land(box(185, 18, 191, 19))
    z.lay("sand", box(203, 2, 207, 4) | box(205, 5, 207, 7) | box(203, 8, 207, 10) | box(203, 11, 205, 14))
    z.land(box(203, 0, 208, 1), box(203, 5, 204, 7), box(208, 2, 208, 11), box(206, 11, 207, 14))
    z.view(190, 1, (203, 2, 207, 14))
    z.attack(203, 0, 207, 14, 1.2)
    z.harps((206, 9))                                       # off his line, and two throw at once here
    z.riddle("nachshon", 196, 15)

    # ------------------------------------------------- the great fish, and the end of the world
    z.lay("back", box(229, 24, 233, 26) | box(231, 17, 233, 23) | box(231, 17, 239, 19))
    z.land(box(229, 15, 235, 16), box(229, 17, 230, 23), box(229, 27, 235, 28), box(234, 20, 235, 27))
    z.put("gaps", "-", 236, 13, 239, 23)                    # (there the world falls over its edge)
    z.view(207, 13, (229, 16, 239, 27))
    z.attack(229, 15, 239, 27, 1.2)
    z.harps((231, 18))                                      # right under her eye
    moving(z)
    return z


def moving(z):
    """What stirs in the scenery (the pictures are in art_sea.py)."""
    def d(name, x, y, *words, shade=None, **opts):
        if shade:                                           # its shadow: which picture, and how far off it lies
            opts["shade"] = ",".join(map(str, ("sea_" + shade[0],) + shade[1:]))
        z.put("decor", "sea_" + name, round(x, 3), round(y, 3), *words, **opts)

    def bird(what, x, y, ms, drift):
        d(what, x, y, "top", "flip", frames=4, ms=ms, drift=drift, shade=("bird_shade", 0.5, 0.95))

    def room(name):
        x0, y0, _ = z.rooms[name]
        return lambda what, x, y, *words, **opts: d(what, x + x0, y + y0, *words, **opts)

    def waves(x0, y0, x1, y1, **when):
        """The water stands on both sides of a parted way (its cells' edges), as long as it is open."""
        if y1 - y0 > x1 - x0:
            n = math.ceil((y1 - y0) / 2)
            for i in range(n):
                y = y0 + 0.5 + i * (y1 - y0 - 2) / (n - 1)
                d("crest_l", x0 - 0.5 - 0.36, y, frames=3, ms=150, **when)
                d("crest_r", x1 - 0.5 + 0.36, y, frames=3, ms=150, **when)
        else:
            n = math.ceil((x1 - x0) / 2)
            for i in range(n):
                x = x0 + 0.5 + i * (x1 - x0 - 2) / (n - 1)
                d("crest_u", x, y0 - 0.5 - 0.36, frames=3, ms=150, **when)
                d("crest_d", x, y1 - 0.5 + 0.36, frames=3, ms=150, **when)

    # the pier
    d("fisher", 1.95, 22.9, frames=3, ms=800, drift=0.12)
    d("cat", 3.05, 20.55, frames=4, ms=420)
    d("sit", 2.15, 16.0, frames=4, ms=1300)
    d("noharps", 0.4, 26.1, sway=5)
    d("shark", 2.95, 26.75, spin=38)
    d("duck", 2.95, 26.75, sway=9)
    bird("gull", 8.2, 15.2, 190, 1.6)

    # the lighthouse
    r = room("which_way_in")
    r("beam", 13, 1.34, "top", spin=30)
    r("keeper", 9.2, 2.62, frames=4, ms=700)
    r("dolphin", 29.6, 9.4, frames=6, ms=270)
    r("snout_r", 11.0, 5.58, frames=4, ms=900)
    r("snout_l", 15.95, 5.58, frames=4, ms=900)
    r("palm_a", 0.55, 12.1, sway=3)
    r("palm_b", 9.4, 12.9, sway=3)
    r("palm_c", 25.2, 12.2, sway=3)
    r("crab", 18.6, 12.9, frames=2, ms=240, drift=0.6)
    r("bottle", 31.0, 12.4, sway=12, drift=0.2)

    # the first parted sea
    d("fire", 50.3, 16.35, frames=3, ms=130)
    d("basket", 54.9, 18.0, frames=4, ms=1300, drift=0.25, sway=3)
    d("moses", 48.9, 17.6, frames=2, ms=900, off="teal90")
    d("parting", 48.9, 17.6, frames=2, ms=200, on="teal90")
    waves(43, 20, 47, 27, on="teal90")
    for i, (x, y) in enumerate(((42.3, 21.4), (46.75, 22.5), (42.3, 24.6), (46.75, 24.9))):
        d(("orange", "yellow")[i % 2], x, y, frames=6, ms=420, on="teal90")
    d("school", 37.0, 26.7, frames=2, ms=260, drift=0.5)

    # the shore of the exodus
    r = room("not_a_hoof")
    waves(60, 27, 69, 30, on="blue20")
    r("orange", 13.6, 5.35, frames=6, ms=420, on="blue20")
    r("snorkel", 16.4, 5.3, frames=6, ms=500, on="blue20")
    r("yellow", 19.2, 5.35, frames=6, ms=420, on="blue20")
    r("yellow", 14.6, 9.55, frames=6, ms=470, on="blue20")
    r("orange", 18.4, 9.55, frames=6, ms=380, on="blue20")
    r("jump", 19.0, 5.0, frames=5, ms=240, off="blue20")
    r("turtle", 15.9, 2.9, frames=2, ms=900, drift=0.4, sway=2)
    r("octopus", 16.6, 12.2, frames=3, ms=260, drift=0.1)
    r("warden", 7.35, 13.05, frames=4, ms=330)
    r("frog", 0.75, 10.9, frames=4, ms=640)
    r("frog", 0.95, 4.72, frames=4, ms=810)
    for i, (x, y) in enumerate(((30.9, 6.35), (31.9, 8.4), (30.9, 10.5))):
        r(f"bored{i}_", x, y, frames=2, ms=1300, off="yellow20")
        r(f"timbrel{i}_", x, y, frames=2, ms=240, on="yellow20")
    r("palm_a", 0.95, 2.5, sway=3)
    r("palm_b", 11.3, 14.2, sway=3)
    r("palm_c", 32.2, 0.9, sway=3)

    # what comes from Lebanon
    d("beaver", 73.2, 19.3, frames=4, ms=420, drift=0.2)

    # Jaffa
    r = room("arise_go")
    r("captain", 3.55, 2.05, frames=4, ms=260)
    r("lurk", 26.0, 1.35, frames=4, ms=900)
    r("seller", 0.86, 6.55, frames=4, ms=1100)
    r("sit", 9.0, 2.0, frames=4, ms=1300)
    r("sit", 20.3, 2.0, frames=4, ms=1500)
    r("cat", 2.35, 11.9, frames=4, ms=420)

    # the sleepers
    r = room("sleeper")
    r("spear", 17.75, 5.55, off="red40")                        # at his bolster; but when he wakes they are gone (1 Samuel 26:12)
    r("jug", 17.5, 7.15, off="red40")
    r("spear_gone", 17.75, 5.55, on="red40")
    r("jug_gone", 17.5, 7.15, on="red40")
    r("king", 19.9, 5.75, frames=4, ms=520, off="red40")
    r("woken", 19.9, 5.75, frames=16, ms=230, on="red40")
    r("abner", 20.3, 7.55, frames=4, ms=560)
    r("snore", 20.0, 5.15, "top", frames=4, ms=520, off="red40")
    r("snore", 19.1, 6.7, "top", frames=4, ms=460)
    r("jonah_sleeps", 20.2, 11.1, frames=4, ms=640)
    r("snore", 20.0, 9.95, "top", frames=4, ms=640)
    r("guard", 22.15, 3.15, frames=4, ms=700, off="red40")
    r("alert", 22.15, 3.15, on="red40")
    r("owl", 13.0, 1.5, frames=6, ms=700)
    r("lurk_n", 12.6, 12.9, frames=4, ms=900)                  # she has come along, too

    # between the night and the day
    d("rooster", 107.1, 12.1, frames=6, ms=420)
    bird("gull", 107.0, 5.2, 190, 1.4)

    # the ark
    r = room("ark")
    r("giraffe_a", 9.15, 5.9, sway=4)
    r("giraffe_b", 9.65, 5.75, sway=4)
    for x, y in ((9.2, 7.25), (10.33, 5.0)):
        r("peek", x, y, frames=6, ms=650)
    bird("raven", 133.0, 13.3, 150, 3.4)
    r("noah", 15.6, 4.6, frames=2, ms=1700)
    r("snail", 17.6, 8.05, frames=4, ms=620)
    r("snail", 18.7, 8.15, frames=4, ms=830)
    r("unicorns", 6.3, 13.66, frames=2, ms=600, drift=0.15, sway=2)
    r("coo", 30.15, 3.75, frames=4, ms=700, off="green50")
    r("dove", 30.6, 2.7, "flip", frames=2, ms=210, drift=1.2, on="green50")
    r("gates_open", 12.9, 6.0, off="orange50")
    r("gates_shut", 12.0, 6.0, on="orange50")

    # the harbour of Ezion-Geber
    d("lookout", 162.93, 9.86, sway=50)
    d("officer", 165.55, 12.2, frames=4, ms=520)
    d("peek", 151.23, 8.88, frames=6, ms=650)                  # something is in one of the crates
    d("glint", 155.4, 12.1, frames=4, ms=300)
    d("glint", 165.3, 9.6, frames=4, ms=370)
    d("sit", 162.6, 3.45, frames=4, ms=1300)
    # a cat between two barrels, and the fish that leaps from one into the other over her head (their order counts: art_sea.sprites())
    x, y = 161.75, 7.0
    d("fishing", x, y, frames=14, ms=150)
    for n, (dx, dy) in LEAP.items():
        d(f"leap{n}_", x - 0.1 + dx / 48, y - 0.15 + dy / 48, frames=14, ms=150)
    for i, side in enumerate((-1, 1)):
        d(f"plop{i}_", x - 0.1 + side * 64 / 48, y - 0.35, frames=14, ms=150)
    d("wheel", 167.65, 7.25, spin=50)
    d("mouse", 167.65, 7.6, frames=4, ms=90)
    d("load", 165.2, 4.65, sway=7, shade=("load_shade", 0.3, 4.2))
    d("parrot", 167.32, 3.32, frames=12, ms=430)
    d("chess", 170.5, 15.4, frames=12, ms=700)
    bird("gull", 158.0, 4.0, 190, 3.0)
    bird("gull", 156.0, 15.4, 170, 2.6)

    # the ape of Tarshish
    r = room("ape_of_tarshish")
    r("peacock", 21.3, 9.6, frames=4, ms=900)
    r("glint", 27.8, 0.2, frames=4, ms=330)
    bird("gull", 155.6, 25.0, 190, 1.6)
    r("jump", 2.4, 9.8, frames=5, ms=250)
    d("bather", 193.9, 20.9, sway=7, drift=0.3)
    for i, (x, y) in enumerate(((190.6, 21.0), (188.6, 21.9), (186.7, 21.1))):
        d(f"navy{i}", x, y, sway=8, drift=0.3)
    d("periscope", 183.3, 22.4, frames=6, ms=800)              # (her shadow under it: paint_sea.Stalker)

    # bread upon the waters. The loaf goes from the baker into the one whirlpool and comes out of the other: each place on its
    # way is a thing of its own, seen in one step out of fourteen (each thing's clock is seven steps ahead of the one's before,
    # so their order counts: art_sea.sprites() reckons with it).
    r = room("bread")
    way = {2: (28.0, 8.2), 3: (27.6, 7.5), 4: (28.4, 6.8), 5: (28.5, 5.7), 6: (27.7, 5.7), 7: (28.0, 6.2), 8: (2.0, 6.1), 9: (1.5, 6.6), 10: (1.1, 7.4), 11: (1.0, 8.2)}
    for step, (x, y) in way.items():
        r(f"loaf{step}_", x, y, frames=14, ms=170)
    r("baker", 28.75, 9.0, frames=14, ms=170)
    r("eater", 0.45, 8.85, frames=14, ms=170)
    r("mallard", 0.95, 10.15, frames=3, ms=900, drift=0.12)
    r("mallard", 0.75, 3.7, frames=3, ms=1100, drift=0.15)
    r("sit", 17.4, 2.9, frames=4, ms=1500)
    r("gleaner", 10.6, 8.5, frames=4, ms=620)
    bird("gull", 195.5, 8.6, 190, 2.2)

    # Leviathan, whom he made to play therein (Psalm 104:26); and somebody has been here before
    d("serpent", 214.4, 5.6, frames=2, ms=700, drift=0.2)
    d("palm_a", 218.3, 11.7, sway=3)
    d("palm_b", 211.6, 11.5, sway=3)
    d("crab", 219.4, 12.9, frames=2, ms=240, drift=0.4)

    # Nachshon jumps first
    r = room("nachshon")
    waves(218, 24, 225, 27, sea="blue80")
    r("orange", 24.7, 8.35, frames=6, ms=420, sea="blue80")
    r("snorkel", 26.3, 8.3, frames=6, ms=500, sea="blue80")
    r("yellow", 27.9, 8.35, frames=6, ms=420, sea="blue80")
    r("yellow", 23.3, 12.55, frames=6, ms=470, sea="blue80")
    r("orange", 26.9, 12.55, frames=6, ms=380, sea="blue80")
    r("nachshon", 23.2, 7.75, frames=4, ms=800)
    for i, (x, y) in enumerate(((3.55, 3.7), (3.6, 5.95), (3.5, 7.95), (3.6, 10.3))):
        r("ducker", x, y, frames=8, ms=520)
    for i, (x, y) in enumerate(((0.8, 13.0), (3.9, 13.15), (9.0, 13.05), (10.2, 13.2), (11.4, 13.0), (13.9, 13.15), (15.0, 12.95))):
        r(f"pilgrim{i % 6}_", x, y, frames=4, ms=1100)
    r("guide", 21.05, 12.6, frames=4, ms=420)
    for x, y in ((1.6, 11.9), (9.6, 11.7), (14.4, 11.9)):
        r("hats", x, y, frames=4, ms=170, sea="blue80")
    r("jump", 26.4, 4.4, frames=5, ms=260)

    # the great fish at the end of the world
    d("eye", 229.75, 15.55, frames=6, ms=700)
    d("eye", 234.25, 15.55, frames=6, ms=700)
    for y in (14.2, 22.6, 26.6):
        d("brink", 237.5, y, frames=3, ms=120)
    d("list", 235.0, 22.6, frames=4, ms=900)
    for x, y in ((236.0, 17.3), (237.6, 18.7), (238.7, 17.1)):
        d("glint", x, y, frames=4, ms=160)


if __name__ == "__main__":
    z = build()
    z.save()
    print(z.preview())
