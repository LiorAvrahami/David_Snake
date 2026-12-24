"""The sea: a ship at the pier, sandbanks, the sea that parts, Saul's own
galley, a sheep on a raft, an atoll with Noah's ark in it, the whale, and the
edge of the world with the rainbow.

What it teaches: the sea parts (a short way with all the time in the world,
then a long one with harps to be greedy for, then one that asks for two
things at once: a sheep on the plate and David at the button; at last, on the
atoll, it is the short cut to a gate that nobody reaches on foot before its
clock has run down), and portals (in at the whale's mouth, out at her
blowhole). The gong between them is an old acquaintance: here the king rings
it from the deck of his ship.

Every riddle has one frame: the view stands still over all of it, from the
moment he has to understand it until he is through. Between them it slides
where he runs straight on: a frame begins as soon as he is a cell and a bit
inside its picture, some cells before the next turn.

Channels are numbered from 41 on: their names hold for the whole world."""
import numpy as np

from worldlib import Zone, FLOOR, SOLID, GAP, spline

W = 100
ARK = 66.75, 4.6                # the left upper corner of its picture


class Sea(Zone):
    """A zone that remembers what its path is made of, for the painter."""

    def __init__(self):
        super().__init__("sea", "The sea", "הים", W, saul="rug boat")
        self.g[:] = GAP
        self.kind = np.full(self.g.shape, "", dtype="U8")
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w]

    def lay(self, kind, m):
        self.g[m] = FLOOR
        self.kind[m] = kind

    def box(self, x0, y0, x1, y1):
        return (self.xx >= x0) & (self.xx <= x1) & (self.yy >= y0) & (self.yy <= y1)

    def oval(self, cx, cy, rx, ry):
        return ((self.xx - cx) / rx) ** 2 + ((self.yy - cy) / ry) ** 2 <= 1

    def trail(self, pts, width):
        m = np.zeros(self.g.shape, bool)
        for x, y in spline(pts)[::2]:
            m |= (self.xx - x) ** 2 + (self.yy - y) ** 2 <= (width / 2) ** 2 + 1e-6
        return m

    def tidy(self, m):
        """Without nooks: only cells that lie in a 3 x 3 block of the shape."""
        p = np.pad(m, 2)
        core = np.ones(p.shape, bool)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                core &= np.roll(p, (dy, dx), (0, 1))
        out = np.zeros(p.shape, bool)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                out |= np.roll(core, (dy, dx), (0, 1))
        return out[2:-2, 2:-2]

    def land(self, *shapes):
        """Beaches and bushes beside the way: scenery, where Saul stands on
        his own feet and the spears stick."""
        for m in shapes:
            m = m & (self.g == GAP)
            self.g[m] = SOLID
            self.kind[m] = "land"

    def rock(self, *cells):
        for x, y in cells:
            self.g[y, x] = SOLID
            self.kind[y, x] = "rock"


def build():
    z = Sea()
    box, oval, trail, tidy = z.box, z.oval, z.trail, z.tidy

    # All lamps lie where nobody can pass them by.
    # ---------------------------------------- the pier and the ship moored at it
    z.lay("pier", box(0, 14, 9, 17))
    z.lay("deck", box(10, 11, 16, 19) | box(11, 20, 15, 20) | box(12, 21, 14, 21))
    z.rock((5, 17), (13, 13))                            # a crate of fish; the mast
    z.put("lamp", 5, 15, "R")
    z.put("button", "red41", 13, 12, hold=5)             # (not in the bow's last row: he looks at the bridge, not at the wall)
    z.put("bridge", "red41", 12, 22, 14, 25, "D")
    z.wire("red41", (13, 12), (11, 12), (11, 20), (13, 20), (13, 21.4))
    z.way((13, 12))
    z.harps((15, 12), (11, 18))
    z.put("frame", 0, 11, 16, 21, 6.2, 17.3)           # the button and the planks it lets out, on one screen, so far left that it is slid to from the desert's last cells already (and the world's title hangs over the pier, not over the button)
    z.put("attack", 0, 0, 18, 21, every=1.3, max=2, lead="1-5", along=0.3, first=2.2)

    # the island with the palms: a button at its far end, behind a grove
    z.lay("sand", tidy(oval(13.8, 30, 4.4, 4.4) | box(10, 28, 19, 31) | box(7, 31, 10, 33) | oval(4.5, 30, 2.9, 3.5)))
    z.rock((14, 30), (15, 30), (4, 30), (5, 30))
    z.put("button", "blue42", 3, 30, hold=6)
    z.put("bridge", "blue42", 20, 29, 22, 31, "R")
    z.wire("blue42", (3, 30), (3, 31), (7, 31), (7, 32), (17, 32), (17, 30), (19.4, 30))
    z.way((3, 30))
    z.put("frame", 0, 22, 20, 34, 11.6, 27.8)            # (from the planks that lead to it, on: one slide, not two)
    z.harps((5, 28), (10, 33), (18, 30))
    z.put("attack", 0, 22, 22, 35, every=1.5, max=2, burst=2, lead="1-5", along=0.3, first=1)

    # up the sandbank; a plate lets a bridge out as long as his tail holds it
    # down. It lies a little before the bridge: a bridge stays once he has set
    # foot on it, so on its threshold the plate would do without any tail.
    z.lay("sand", tidy(box(23, 28, 27, 32) | trail([(25, 28.4), (25.6, 25), (23.5, 21.6)], 5.2) & (z.yy >= 20) & (z.xx <= 27)))
    z.put("post", 24, 30, "R")
    z.lay("sand", box(22, 18, 24, 19) | box(22, 20, 25, 20))
    z.put("plate", "purple43", 23, 20)
    z.put("bridge", "purple43", 22, 16, 24, 17, "U")
    z.lay("sand", tidy(box(22, 10, 24, 15) | box(19, 8, 21, 11) | (oval(23, 6, 5.6, 3.2) & (z.xx <= 27) & (z.yy <= 8))))
    z.way((23, 20))
    z.rock((25, 26), (26, 26), (27, 26), (22, 23), (23, 23), (24, 23))      # a boat on the sand, a boulder: around them, or behind them
    z.harps((26, 28), (20, 5))
    z.harps((23, 21), (25, 21), regrow=True)             # who has no tail finds one next to the plate
    z.put("attack", 19, 3, 27, 33, every=1.1, max=3, lead="1-5", along=0.25, first=0.8)
    z.put("attack", 21, 16, 27, 21, every=2.6, max=1, lead="1-4")
    # Two frames, for it is too high for one: the view slides while he runs
    # straight on (over the planks, up from the boat), not at the turns.
    z.put("frame", 21, 25, 27, 33, 20.5, 25.7)           # the sandbank, and at its end the plate
    z.put("frame", 22, 14, 27, 24, 22.5, 17.8)           # the plate, the harps to hold it down with, the way on

    # ------------------------------------------------------- the sea parts
    z.rock((28, 5), (28, 6), (28, 8), (28, 9))
    z.lay("sand", box(28, 7, 28, 7) | box(29, 5, 32, 9))
    z.put("post", 26, 7, "R")
    z.put("button", "yellow44", 28, 7)
    z.wire("yellow44", (28, 7), (32.5, 7))
    z.lay("bed", box(33, 6, 42, 8))
    z.put("sea", "yellow44", 33, 6, 42, 8, 33, 7, hold=4.5, close=0.3)
    z.way((28, 7))
    z.harps((30, 7), regrow=True)
    z.put("frame", 18, 3, 32, 9, 27.2, 7)
    z.put("frame", 18, 10, 24, 13, 27.2, 7.2)            # (the neck that leads up to it: or he would run against the screen's upper edge)
    z.put("attack", 25, 4, 43, 9, every=0)

    # around the lighthouse
    ring = tidy(oval(48.6, 6, 6.2, 5.4) | box(43, 6, 45, 8) | box(46, 10, 50, 11))
    z.lay("sand", ring & ~box(47, 4, 50, 7) & ~box(43, 9, 47, 9) & ~box(47, 8, 47, 8) & ~box(40, 10, 45, 11))
    for x, y in [(x, y) for x in range(47, 51) for y in range(4, 8)] + [(x, 9) for x in range(43, 48)] + [(47, 8)]:
        z.rock((x, y))
    z.harps((45, 4), (50, 2), (53, 8))
    z.put("attack", 43, 0, 55, 11, every=1.2, max=2, burst=2, lead="1-5", along=0.3, first=0.8)
    z.put("attack", 43, 8, 52, 12, every=0)              # calm at the lamp and at the button
    z.put("frame", 36, 0, 55, 11, 45, 7)                 # all of it, down to the button, and from the sea's bed on: nothing moves while he is under fire

    # ------------------------------------------- the long way, that winds
    # (the wall at the beach's end stops him right above the gap with the
    # button: whoever turns down there walks through it)
    z.put("post", 49, 10, "L")
    z.rock((45, 10), (45, 11), (44, 12), (45, 12), (47, 12), (48, 12))
    z.lay("sand", box(46, 12, 46, 12) | box(44, 13, 48, 16))
    z.put("button", "green45", 46, 12)
    z.wire("green45", (46, 12), (46, 16.5))
    z.lay("bed", box(45, 17, 56, 19) | box(53, 20, 56, 20) | box(53, 21, 55, 21))
    z.lay("bed", box(39, 22, 55, 22) | box(39, 23, 54, 23) | box(40, 24, 53, 24) | box(39, 20, 41, 21))
    z.lay("bed", box(34, 17, 43, 17) | box(33, 18, 43, 19) | box(33, 20, 35, 25))
    z.put("sea", "green45", 33, 17, 56, 25, 46, 17, hold=4.2, close=0.2)
    z.way((46, 12))
    z.put("frame", 33, 12, 44, 25, 43.1, 18.7)           # all its windings, and the water that comes after him, on one screen
    z.put("frame", 45, 12, 56, 25, 43.1, 18.7)           # (in two halves for narrow windows)
    z.harps((46, 15), regrow=True)
    z.harps((55, 17), (56, 18), (43, 17), (43, 19), (34, 21))
    z.put("attack", 32, 12, 58, 25, every=1.7, max=2, lead="1-5", along=0.25, first=1.5)
    z.put("attack", 32, 21, 36, 25, every=0)             # (or his rowing boat would lie on his own galley)

    # ---------------- Saul's galley, alongside the round island: he runs up
    # and down its deck beside David, and his spear must ring the gong on the
    # buoy, or no bridge comes to the raft. The deck ends one row below the
    # bridge's, so the lamp and the way in are out of his reach.
    z.lay("sand", box(33, 26, 36, 26) | box(33, 27, 37, 27) | box(33, 28, 39, 31) | box(33, 32, 38, 32) | box(34, 33, 38, 33) | box(34, 34, 37, 34))
    z.put("post", 34, 27, "D")
    z.g[box(29, 26, 30, 35)] = SOLID
    z.kind[box(29, 26, 30, 35)] = "galley"
    z.put("tower", 30, 30, 30, 34, "R", 33, 30, 39, 34)
    z.put("gong", "orange46", 40, 32)
    z.put("bridge", "orange46", 40, 29, 41, 29, "R")
    z.wire("orange46", (40, 32), (40, 29.4))
    z.put("stay", 37, 32, "orange46")
    z.harps((35, 31))
    z.harps((36, 29), regrow=True)
    z.put("attack", 31, 26, 41, 35, every=0)
    z.put("frame", 33, 26, 39, 34, 36.4, 28)
    z.put("frame", 33, 22, 35, 25, 36.4, 28)             # (from the sea's last stretch on, so that he sees where he comes ashore)
    z.put("gaps", "-", 28, 26, 32, 35)                 # no rowing boats between the galley and the beaches
    # -------------------------------------------- the sheep on the raft
    # The narrow bridge leads right up to the sheep, which hops along before
    # him to the raft's edge; from above it goes down into the corner, onto
    # the plate. Along the lower and the right edge it always ends up there.
    # The sea wants the plate and the button on the shore together, 17 cells
    # apart: too far for him to hold the one and run to the other before the
    # way closes. With the sheep on the plate the button works as he knows it:
    # up between the walls of water, past the whale's mouth, to the atoll.
    z.lay("raft", box(42, 27, 50, 33))
    z.put("sheep", 45, 29, plate="50,33")
    z.put("plate", "purple47", 50, 33)
    z.lay("plank", box(51, 30, 53, 32))
    z.lay("sand", box(54, 29, 62, 32) | box(55, 28, 59, 28) | box(56, 27, 59, 27) | box(59, 26, 59, 26))
    z.rock((58, 26), (60, 26), (60, 27), (60, 28))
    z.way((42, 29))
    z.put("push", "R", 8)
    z.way((49, 27), (50, 27), (50, 28))
    z.put("push", "D", 5)
    z.put("post", 59, 29, "U")
    z.put("button", "purple47", 59, 26)
    z.lay("bed", box(58, 6, 60, 25))
    z.put("sea", "purple47", 58, 6, 60, 25, 59, 25, hold=1.8, close=0.2)
    z.wire("purple47", (50, 33), (50, 31), (57, 31), (57, 27), (59, 27), (59, 26))
    z.wire("purple47", (59, 26), (59, 25.4))
    z.put("frame", 58, 14, 60, 25, 62.1, 19)            # on the way up he passes the shut gate, the tongue, the mouth
    z.way((59, 26))
    z.harps((55, 31), (61, 30))
    z.put("frame", 42, 27, 62, 33, 50, 26.6)             # sheep, plate, button and the sea they part, on one screen
    z.put("attack", 35, 26, 53, 34, every=0)
    z.put("attack", 54, 26, 62, 32, every=1.1, max=2, lead="0-4", along=0.3, first=0.8)
    z.put("attack", 56, 26, 60, 30, every=0)              # calm at the lamp and at the button

    # ------------------------------------ the atoll, the ark in its lagoon
    # The blue button opens the gate to the whale's tongue, right below across
    # the water. But its clock is short, and on foot it is all the way around
    # the lagoon, where his way leads him the first time. When he comes back
    # from there, the short way lies straight before him: the yellow button in
    # the bay is what he knows from Moses, and parts the sea as far as the
    # gate. First the blue one, then the yellow one: the sea does not wait for
    # long either.
    ring = (box(58, 1, 74, 12) & ~box(58, 1, 58, 1) | oval(74, 6.5, 6.9, 6.0)) & ~(box(61, 4, 74, 9) | oval(74, 6.5, 3.7, 2.7))
    z.lay("sand", ring & ~box(58, 6, 61, 12) | box(62, 4, 64, 4) | box(62, 13, 63, 13))
    z.rock((61, 4), (65, 4), (61, 13), (64, 13))
    z.put("post", 60, 2, "R")
    z.put("button", "blue48", 67, 2, hold=4.4)
    z.put("gate", "blue48", 62, 13, 63, 13)
    z.wire("blue48", (67, 2), (77, 2), (79, 4), (79, 9), (77, 11), (62.5, 11), (62.5, 12.6))
    z.put("button", "yellow49", 63, 4)
    z.lay("bed", box(62, 5, 64, 9))
    z.put("sea", "yellow49", 62, 5, 64, 9, 63, 5, hold=2.4, close=0.2)
    z.wire("yellow49", (63, 4), (63, 4.6))
    z.way((67, 2), (63, 4), (63, 13))
    z.harps((63, 7), (75, 2), (80, 6))
    z.harps((59, 3), (66, 11), regrow=True)              # (the second one lies three steps beside the way to the gate: who is quick has time for it)
    z.put("frame", 57, 0, 81, 12, 68, 7.2)               # (as far left as the notes' number allows: the lagoon's far end shall not lie under the thumb. The gate's own cells have the whale's frame: whoever stands in it is through)
    z.g[box(67, 5, 75, 8)] = SOLID                       # the ark: a spear sticks in it
    z.kind[box(67, 5, 75, 8)] = "ark"

    # ---------------------------------------------------------- the whale
    # Her tongue reaches up to the gate. Its last cells are in line with her
    # throat: whoever walks down to the edge and turns walks straight in. The
    # view shows her back already then: he comes up out of the blowhole.
    z.g[box(65, 16, 77, 24)] = SOLID
    z.lay("tongue", box(62, 14, 63, 20) | box(64, 19, 64, 20) | box(65, 19, 67, 21) | box(68, 20, 68, 20))
    z.harps((66, 20))                                    # (in her mouth, on his way: beside it, on two cells' width, it was a trap)
    z.put("frame", 61, 13, 68, 21, 74.6, 18.8)           # (from the gate on: the turn into her mouth comes soon)
    z.put("frame", 77, 17, 86, 22, 74.6, 18.8)           # until he is past the barnacles
    z.put("portal", "teal", 68, 20)
    z.lay("whale", box(77, 20, 77, 20) | tidy(box(78, 18, 86, 22) | trail([(84, 20), (87.5, 20), (91, 18.6)], 5.2) & (z.yy <= 22) & (z.yy >= 17) & (z.xx < 92)) | box(90, 17, 91, 20))
    z.put("portal", "teal", 77, 20)
    z.way((68, 20))
    z.put("post", 79, 20, "R")
    z.rock((82, 18), (82, 19), (82, 20), (86, 20), (86, 21), (86, 22))       # barnacles, to wind between and to hide behind
    z.harps((84, 21), (88, 21), (91, 18))
    z.put("attack", 57, 0, 81, 25, every=0)              # peace while he has to understand;
    z.put("attack", 74, 0, 81, 13, every=3.4, max=1, lead="2-5", along=0.2, first=0.6)       # only at the lagoon's far end the king looks in now and then
    z.put("attack", 78, 14, 91, 26, every=1.0, max=2, burst=2, lead="1-5", along=0.25, first=1.4)

    # its flanks
    p = np.pad(z.kind == "whale", 1)
    rim = np.zeros(p.shape, bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            rim |= np.roll(p, (dy, dx), (0, 1))
    z.land(rim[1:-1, 1:-1] & (z.xx < 92), box(92, 16, 93, 16), box(92, 21, 93, 21))
    z.kind[(z.kind == "land") & (z.xx > 74) & (z.xx < 94)] = "flank"

    # ------------------------------------- over the edge, onto the rainbow
    z.lay("rainbow", box(92, 17, 99, 20))
    z.way((98, 18))
    z.harps((95, 19))
    z.put("attack", 92, 10, 99, 26, every=1.1, max=3, lead="1-5", along=0.3, first=0.6)
    z.put("gaps", "cloud", 93, 0, 99, 35)

    # ------------------------------------------------- land beside the way
    bridges = box(12, 22, 14, 25) | box(20, 29, 22, 31) | box(22, 16, 24, 17) | box(40, 28, 41, 33)
    z.g[bridges] = SOLID                                 # (not there)
    z.land(oval(8.6, 27.6, 2.6, 2.9), oval(7.6, 34.6, 3.4, 1.2), box(22, 9, 28, 9) | box(25, 10, 27, 11), oval(17.6, 26.4, 2.2, 1.7), oval(13.5, 35, 5.2, 1.4), oval(4.2, 26.4, 1.7, 1.2), oval(4.2, 34.2, 1.9, 1.2),
           oval(23.4, 2.2, 4.8, 1.8), oval(18.3, 5.4, 1.7, 2.8), oval(27.6, 11.4, 2.4, 1.9), oval(31, 10.4, 2.4, 1.2), oval(30.6, 3.2, 2.9, 1.7),
           oval(54.6, 3.2, 1.5, 2.6), oval(43, 2.9, 1.5, 1.9), oval(52.6, 12.2, 2.8, 1.5), oval(42.6, 13.6, 1.5, 2.2), box(43, 10, 44, 11), oval(49.6, 14.2, 1.5, 1.9),
           oval(38.0, 34.4, 1.6, 1.0),
           box(59, 0, 77, 0), oval(77.6, 6.6, 5.9, 6.3) & (z.xx > 76), box(65, 13, 76, 13), oval(64.8, 29.4, 2.3, 3.8), oval(61.6, 27.4, 1.6, 1.6), oval(58, 34, 5.6, 1.6), oval(55.0, 26.6, 2.2, 1.9))
    z.g[bridges] = GAP
    # The beaches the painter draws around the sand, and the ship's bow, stern
    # and barrels: Saul stands there, too; a boat would lie on dry land.
    for x, y in ((10, 8), (16, 8), (10, 9), (16, 9), (11, 7), (12, 7), (13, 7), (14, 7), (15, 7), *((x, y) for y in (8, 9) for x in range(11, 16)), *((x, 10) for x in range(10, 17)), (10, 20), (16, 20), (11, 21), (15, 21),
                 (5, 13), (6, 13), (7, 13), (11, 26), (6, 26), (6, 27), (4, 33), (5, 33), (6, 33), (28, 4), (25, 12), (53, 2), (53, 10), (49, 12), (49, 16),
                 (29, 32), (37, 34), (63, 26), (63, 27), (63, 32)):
        if z.g[y, x] == GAP:
            z.g[y, x] = SOLID
    for x, y in ((89, 23), (93, 16), (93, 21)):          # open water beside the whale: there he needs his boat, or his cloud
        z.g[y, x] = GAP

    moving(z)
    return z


def moving(z):
    """What stirs in the scenery (the pictures are in art_sea.py)."""
    d = lambda name, x, y, *words, **opts: z.put("decor", "sea_" + name, x, y, *words, **opts)
    # the pier and the ship
    d("fisher", 3.5, 10.3, frames=3, ms=800, drift=0.12)
    d("cat", 7.95, 12.35, frames=4, ms=420)
    d("sit", 3.2, 12.75, frames=4, ms=1300)
    d("noharps", 8.2, 20.7, sway=5)
    d("shark", 4.6, 21.8, spin=38)
    d("duck", 4.6, 21.8, sway=9)
    d("flag", 16.5, 20.8, frames=4, ms=170)
    d("lookout", 13, 13, sway=50)
    d("turtle", 4.6, 4.2, frames=2, ms=900, drift=0.4, sway=2)
    # the island with the palms
    d("palm_b", 14.6, 29.75, sway=3)
    d("palm_b", 4.6, 29.75, sway=3)
    d("palm_c", 8.9, 26.4, sway=3)
    d("palm_a", 17.9, 26.2, sway=3)
    d("crab", 13.4, 35.0, frames=2, ms=240, drift=1.3)
    # the isle before the sea parts
    d("palm_a", 21.2, 1.6, sway=3)
    d("palm_a", 25.7, 1.6, sway=3)
    d("palm_a", 17.95, 5.2, sway=3)
    d("palm_b", 28.0, 12.0, sway=3)
    d("moses", 31.05, 2.5, frames=2, ms=900, off="yellow44")
    d("parting", 31.05, 2.5, frames=2, ms=200, on="yellow44")
    d("fire", 29.35, 3.05, frames=3, ms=130)
    d("dolphin", 30.0, 20.6, frames=6, ms=270)
    d("school", 37.4, 2.2, frames=2, ms=260, drift=0.5)
    d("scope", 86.4, 3.0, frames=6, ms=700)
    d("yellow", 37.2, 5.83, frames=6, ms=420)
    d("bottle", 40.6, 13.2, sway=12, drift=0.2)
    # the lighthouse
    d("beam", 48.5, 4.28, "top", spin=42)
    d("seal", 55.0, 2.3, frames=4, ms=240)
    for x, y in ((51.9, 12.1), (53.1, 12.55), (54.2, 11.9)):
        d("sit", x, y, frames=4, ms=1300)
    d("palm_b", 42.9, 13.6, sway=3)
    d("octopus", 37.6, 12.6, frames=3, ms=260, drift=0.1)
    d("buoy", 54.6, 15.4, sway=8)
    # Noah's ark, and two who missed it
    on = lambda px, py: (round(ARK[0] + px / 48 - 0.5, 3), round(ARK[1] + py / 48 - 0.5, 3))
    d("giraffe_a", *on(366, 92), sway=4)
    d("giraffe_b", *on(400, 86), sway=4)
    for px in (148, 189, 271, 312):
        d("peek", *on(px, 129), frames=6, ms=650)
    d("noah", *on(230, 118), frames=2, ms=1700)
    d("snail", 76.95, 5.55, frames=4, ms=620)
    d("snail", 76.95, 6.75, frames=4, ms=830)
    d("palm_b", 82.8, 8.5, sway=3)
    d("palm_a", 81.6, 1.7, sway=3)
    d("dove", 86.4, 5.6, "flip", frames=2, ms=210, drift=1.4)
    d("unicorns", 85.6, 8.6, frames=2, ms=600, drift=0.15, sway=2)
    # the long way
    for x, y, c in ((49.4, 16.83, "orange"), (52.3, 16.83, "yellow"), (47.6, 21.83, "yellow"), (37.3, 16.83, "orange"), (34.6, 16.83, "yellow")):
        d(c, x, y, frames=6, ms=420)
    d("jump", 34.0, 14.2, frames=5, ms=240)
    d("jump", 45.6, 25.75, frames=5, ms=260)
    # Saul's galley
    d("royal", 31.38, 35.1, frames=4, ms=170)
    d("parrot", 28.8, 31.9, frames=4, ms=600)
    d("palm_b", 55.0, 26.2, sway=3)
    d("palm_a", 65.9, 26.6, sway=3)
    d("serpent", 71.6, 31.0, frames=2, ms=700, drift=0.2)
    # the whale
    d("tip", 62.5, 13.775, frames=4, ms=420)
    d("flipper_a", 74.6, 14.3, sway=2)
    d("flipper_b", 75.2, 26.2, sway=3.5)
    d("eye", 71.2, 16.2, frames=6, ms=700)
    d("eye", 71.2, 23.8, frames=6, ms=700)
    d("jonah", 73.4, 20.0, frames=4, ms=500)
    d("spout", 77, 18.75, "top", frames=3, ms=110)
    d("calf", 81.0, 13.4, frames=3, ms=330, drift=0.45)
    d("bather", 82.0, 26.4, sway=7, drift=0.3)
    d("rower", 88.2, 12.6, frames=4, ms=170)
    d("brim", 88.6, 26.0, sway=5)
    # the edge of the world
    for y in (1.5, 5.5, 9.5, 27.3, 31.3, 34.5):
        d("brink", 93.9, y, frames=3, ms=120)
    for x, y in ((94.6, 17.4), (96.5, 20.1), (97.9, 17.9)):
        d("glint", x, y, frames=4, ms=160)
    # gulls over everything
    for x, y, k in ((17.6, 5.5, 2.5), (9.0, 24.0, 3.0), (34.0, 11.6, 3.0), (86.2, 11.4, 2.0), (49.5, 26.2, 3.0), (72.0, 29.4, 2.6), (85.6, 25.6, 2.0)):
        d("gull", x, y, "top", "flip", frames=4, ms=190, drift=k)


if __name__ == "__main__":
    z = build()
    z.save()
    print(z.preview())
