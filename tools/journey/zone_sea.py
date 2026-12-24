"""The sea: a ship at the pier, sandbanks, the sea that parts, a sheep on a
raft that holds it open, the whale, and the edge of the world with the
rainbow.

What it teaches: the sea parts (a short way with all the time in the world,
then a long one with harps to be greedy for, then one that opens and closes
by itself as long as a sheep sits on the plate), and portals (in at the
whale's mouth, out at its blowhole).

Channels are numbered from 41 on: their names hold for the whole world."""
import numpy as np

from worldlib import Zone, FLOOR, SOLID, GAP, spline

W = 100
ARK = 71.6, 5.2                 # the left upper corner of its picture


class Sea(Zone):
    """A zone that remembers what its path is made of, for the painter."""

    def __init__(self):
        super().__init__("sea", "The sea", "הים", W, saul="plain boat")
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
    z.lay("deck", box(10, 10, 16, 19) | box(11, 8, 15, 21) | box(12, 22, 14, 22))
    z.rock((5, 17), (13, 13))                            # a barrel of fish; the mast
    z.put("lamp", 5, 15, "R")
    z.put("button", "red41", 13, 8)
    z.put("bridge", "red41", 12, 23, 14, 25, "D")
    z.wire("red41", (13, 8), (11, 8), (11, 21), (13, 21), (13, 22.4))
    z.way((13, 8))
    z.harps((15, 11), (11, 18))
    z.put("attack", 0, 0, 18, 22, every=1.7, max=2, lead="1-5", along=0.3, first=2.2)

    # the island with the palms: a button at its far end, behind a grove
    z.lay("sand", tidy(oval(13.8, 30, 4.4, 4.4) | box(10, 28, 19, 31) | box(7, 31, 10, 33) | oval(4.5, 30, 2.9, 3.5)))
    z.rock((14, 30), (15, 30), (4, 30), (5, 30))
    z.put("button", "blue42", 2, 30)
    z.put("bridge", "blue42", 20, 29, 22, 31, "R")
    z.wire("blue42", (2, 30), (2, 31), (7, 31), (7, 32), (17, 32), (17, 30), (19.4, 30))
    z.way((2, 30))
    z.harps((5, 28), (10, 33), (18, 30))
    z.put("attack", 0, 23, 22, 35, every=1.8, max=2, burst=2, lead="1-5", along=0.3, first=1)

    # up the sandbank; a plate lets a bridge out as long as his tail holds it
    # down. (One cell wide, or he could step aside on it with a single note,
    # and stand on its last plank for good.)
    z.lay("sand", tidy(box(23, 28, 27, 32) | trail([(25, 28.4), (25.6, 25), (23.5, 21.6)], 5.2) & (z.yy >= 20) & (z.xx <= 27)))
    z.put("lamp", 24, 30, "R")
    z.lay("sand", box(23, 18, 23, 18) | box(22, 19, 24, 19) | box(22, 20, 25, 20))
    z.put("plate", "purple43", 23, 18)
    z.put("bridge", "purple43", 23, 16, 23, 17, "U")
    z.lay("sand", tidy(box(22, 10, 24, 15) | box(19, 8, 21, 11) | (oval(23, 6, 5.6, 3.2) & (z.xx <= 27) & (z.yy <= 8))))
    z.way((23, 18))
    z.harps((25, 23), (20, 5))
    z.harps((24, 28), (26, 28), regrow=True)
    z.put("attack", 19, 3, 27, 33, every=1.5, max=2, lead="1-5", along=0.25, first=1)
    z.put("attack", 21, 16, 27, 21, every=2.6, max=1, lead="1-4")

    # ------------------------------------------------------- the sea parts
    z.rock((28, 5), (28, 6), (28, 8), (28, 9))
    z.lay("sand", box(28, 7, 28, 7) | box(29, 5, 32, 9))
    z.put("lamp", 26, 7, "R")
    z.put("button", "yellow44", 28, 7)
    z.wire("yellow44", (28, 7), (32.5, 7))
    z.lay("bed", box(33, 6, 42, 8))
    z.put("sea", "yellow44", 33, 6, 42, 8, 33, 7, hold=4.5, close=0.3)
    z.way((28, 7))
    z.harps((30, 7), regrow=True)
    z.put("attack", 25, 4, 43, 9, every=0)

    # around the lighthouse
    ring = tidy(oval(48.6, 6, 6.2, 5.4) | box(43, 6, 45, 8) | box(44, 10, 50, 11))
    z.lay("sand", ring & ~box(47, 4, 50, 7) & ~box(43, 9, 47, 9) & ~box(47, 8, 47, 8))
    for x, y in [(x, y) for x in range(47, 51) for y in range(4, 8)] + [(x, 9) for x in range(43, 48)] + [(47, 8)]:
        z.rock((x, y))
    z.harps((45, 4), (50, 2), (53, 8))
    z.put("attack", 43, 0, 55, 11, every=1.6, max=2, burst=2, lead="1-5", along=0.3, first=1)

    # ------------------------------------------- the long way, that winds
    z.put("lamp", 49, 10, "L")
    z.rock((44, 12), (45, 12), (47, 12), (48, 12))
    z.lay("sand", box(46, 12, 46, 12) | box(44, 13, 48, 16))
    z.put("button", "green45", 46, 12)
    z.wire("green45", (46, 12), (46, 16.5))
    z.lay("bed", trail([(46, 18), (48, 18.2), (51, 18), (53.4, 18.4), (54.4, 20.4), (52, 22.8), (47, 22.4), (42, 22.8), (37.5, 22.3), (34.6, 23.2), (33.5, 25)], 3.2) & (z.yy >= 17) & (z.yy <= 25))
    z.lay("bed", box(55, 17, 57, 19) | box(39, 18, 41, 20))
    z.put("sea", "green45", 32, 17, 57, 25, 46, 17, hold=3.8, close=0.22)
    z.way((46, 12))
    z.harps((46, 15), regrow=True)
    z.harps((55, 17), (57, 18), (41, 19), (39, 18), (36, 23))
    z.put("attack", 32, 12, 58, 25, every=2.3, max=1, lead="1-5", along=0.25, first=1.5)

    # ------------------- the sheep on the raft: it holds the third way open
    z.lay("sand", tidy(oval(34, 30, 4.6, 4.5) | box(32, 26, 35, 28)))
    z.put("lamp", 33, 28, "D")
    z.put("button", "orange46", 31, 29)
    z.put("bridge", "orange46", 39, 29, 41, 29, "R")
    z.wire("orange46", (31, 29), (38.4, 29))
    z.way((31, 29))
    z.harps((35, 32))
    z.put("attack", 29, 26, 34, 34, every=1.6, max=2, lead="1-5", along=0.3, first=1)
    # The narrow bridge leads right up to the sheep, which hops along before
    # him to the raft's edge; from above it goes down into the corner, onto
    # the plate. Along the lower and the right edge it always ends up there.
    # The plate is too far from the sea for him to hold it and run (19 cells;
    # the way closes after 3 s). With the sheep on it the way opens again and
    # again: he waits on the shore for his moment, then runs up, around the
    # corner and down into the whale's mouth.
    z.lay("raft", box(42, 27, 50, 33))
    z.put("sheep", 45, 29)
    z.put("plate", "purple47", 50, 33)
    z.lay("plank", box(51, 30, 53, 32))
    z.lay("sand", box(54, 26, 62, 32))
    z.way((42, 29))
    z.put("push", "R", 8)
    z.way((49, 27), (50, 27), (50, 28))
    z.put("push", "D", 5)
    z.put("lamp", 60, 27, "U")
    z.lay("bed", box(59, 8, 61, 25) | box(62, 8, 62, 10) | box(63, 8, 64, 20))
    z.put("sea", "purple47", 59, 8, 64, 25, 60, 25, hold=3.8, close=0.22)
    z.wire("purple47", (50, 33), (50, 31), (58, 31), (58, 26), (60, 26), (60, 25.5))
    z.harps((55, 31), (57, 28), (59, 8))
    z.put("frame", 42, 27, 53, 33, 47, 26.4)
    z.put("frame", 54, 26, 62, 32, 53, 25.8)
    z.put("attack", 35, 26, 53, 34, every=0)
    z.put("attack", 54, 26, 62, 32, every=1.6, max=2, lead="0-4", along=0.3, first=1)

    # ---------------------------------------------------------- the whale
    # the way's last cells are in line with its throat: whoever walks down to
    # the edge and turns walks straight in
    z.g[box(65, 16, 77, 24)] = SOLID
    z.lay("tongue", box(65, 19, 67, 21) | box(68, 20, 68, 20))
    z.put("portal", "teal", 68, 20)
    z.lay("whale", box(77, 20, 77, 20) | tidy(box(78, 18, 86, 22) | trail([(84, 20), (87.5, 20), (91, 18.6)], 5.2) & (z.yy <= 22) & (z.yy >= 17) & (z.xx < 92)) | box(90, 17, 91, 20))
    z.put("portal", "teal", 77, 20)
    z.way((68, 20))
    z.put("lamp", 79, 20, "R")
    z.harps((85, 20), (88, 21), (91, 18))
    z.put("attack", 58, 6, 77, 25, every=0)
    z.put("attack", 78, 10, 91, 26, every=1.3, max=2, burst=2, lead="1-5", along=0.25, first=0.6)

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
    z.put("attack", 92, 10, 99, 26, every=1.3, max=2, lead="1-5", along=0.3, first=0.6)
    z.put("gaps", "cloud", 94, 0, 99, 35)

    # ------------------------------------------------- land beside the way
    bridges = box(12, 23, 14, 25) | box(20, 29, 22, 31) | box(23, 16, 23, 17) | box(39, 29, 41, 29)
    z.g[bridges] = SOLID                                 # (not there)
    z.land(oval(8.6, 27.6, 2.6, 2.9), oval(7.6, 34.6, 3.4, 1.2), box(22, 9, 28, 9) | box(25, 10, 27, 11), oval(17.6, 26.4, 2.2, 1.7), oval(13.5, 35, 5.2, 1.4), oval(4.2, 26.4, 1.7, 1.2), oval(4.2, 34.2, 1.9, 1.2),
           oval(23.4, 2.2, 4.8, 1.8), oval(18.3, 5.4, 1.7, 2.8), oval(27.6, 11.4, 2.4, 1.9), oval(31, 10.4, 2.4, 1.2), oval(30.6, 3.2, 2.9, 1.7),
           oval(55.2, 3.2, 1.7, 2.6), oval(43, 2.9, 1.5, 1.9), oval(52.6, 12.2, 2.8, 1.5), oval(42.6, 13.8, 1.5, 2.2), oval(49.6, 14.2, 1.5, 1.9),
           oval(29.2, 28.8, 1.5, 2.7), oval(30.4, 33.6, 2.8, 1.8), oval(38.8, 33.2, 1.7, 2.0),
           oval(64.8, 29.4, 2.3, 3.8), oval(58, 34, 5.6, 1.6), oval(55.4, 24.8, 2.5, 1.2))
    z.g[bridges] = GAP
    # The beaches the painter draws around the sand, and the ship's bow, stern
    # and barrels: Saul stands there, too; a boat would lie on dry land.
    for x, y in ((10, 8), (16, 8), (10, 9), (16, 9), (11, 7), (12, 7), (13, 7), (14, 7), (15, 7), (10, 20), (16, 20), (10, 21), (16, 21), (11, 22), (15, 22),
                 (5, 13), (6, 13), (7, 13), (11, 26), (6, 26), (6, 27), (4, 33), (5, 33), (6, 33), (28, 4), (25, 12), (53, 2), (53, 10), (49, 12), (49, 16),
                 (28, 27), (28, 31), (29, 32), (37, 34), (63, 26), (63, 27), (63, 32)):
        assert z.g[y, x] == GAP, (x, y)
        z.g[y, x] = SOLID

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
    d("flag", 16.5, 21.8, frames=4, ms=170)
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
    d("scope", 37.3, 11.6, frames=6, ms=700)
    d("yellow", 37.2, 5.83, frames=6, ms=420)
    d("bottle", 40.6, 13.2, sway=12, drift=0.2)
    # the lighthouse
    d("beam", 48.5, 4.28, "top", spin=42)
    d("seal", 55.3, 2.3, frames=4, ms=240)
    for x, y in ((51.9, 12.1), (53.1, 12.55), (54.2, 11.9)):
        d("sit", x, y, frames=4, ms=1300)
    d("palm_b", 42.9, 13.6, sway=3)
    d("octopus", 61.8, 4.2, frames=3, ms=260, drift=0.1)
    d("buoy", 54.6, 15.4, sway=8)
    # Noah's ark, and two who missed it
    on = lambda px, py: (round(ARK[0] + px / 48 - 0.5, 3), round(ARK[1] + py / 48 - 0.5, 3))
    d("giraffe_a", *on(366, 92), sway=4)
    d("giraffe_b", *on(400, 86), sway=4)
    for px in (148, 189, 271, 312):
        d("peek", *on(px, 129), frames=6, ms=650)
    d("noah", *on(230, 118), frames=2, ms=1700)
    d("dove", 81.2, 5.2, "flip", frames=2, ms=210, drift=1.6)
    d("unicorns", 69.2, 11.4, frames=2, ms=600, drift=0.15, sway=2)
    # the long way
    for x, y, c in ((48.6, 16.83, "orange"), (52.3, 16.83, "yellow"), (50.6, 21.83, "yellow"), (40.1, 17.83, "orange"), (35.5, 21.83, "yellow"), (60.6, 7.83, "orange"), (63.4, 7.83, "yellow")):
        d(c, x, y, frames=6, ms=420)
    d("jump", 37.4, 14.9, frames=5, ms=240)
    d("jump", 45.6, 25.75, frames=5, ms=260)
    d("palm_a", 29.0, 28.9, sway=3)
    d("parrot", 31.3, 34.2, frames=4, ms=600)
    d("palm_b", 39.0, 33.4, sway=3)
    d("palm_b", 55.2, 24.6, sway=3)
    d("palm_a", 65.9, 26.6, sway=3)
    d("serpent", 71.6, 31.0, frames=2, ms=700, drift=0.2)
    # the whale
    d("flipper_a", 75.2, 13.6, sway=3.5)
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
    for x, y, k in ((17.6, 5.5, 2.5), (9.0, 24.0, 3.0), (34.0, 11.6, 3.0), (57.6, 9.0, 2.5), (49.5, 26.2, 3.0), (66.8, 13.5, 2.2), (85.6, 25.6, 2.0)):
        d("gull", x, y, "top", "flip", frames=4, ms=190, drift=k)


if __name__ == "__main__":
    z = build()
    z.save()
    print(z.preview())
