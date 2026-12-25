"""The king's gardens: eight riddles and an orchard, from their gate with its board of rules (somebody has just found
the sheets that Michal let down) to the first sand of the desert.

    start  1 still waters (top)  |  2 his pasture (below)  |  3 straw giant = 4 ewe lamb = 5 Abram and Lot (top)
    = the orchard (below) = 6 the race (below) = 7 the lion's mouth (above it)  |  8 the doorkeeper  |  the sand

("=": the view goes straight from one to the next, "|": there is a way between them.) The painter
(paint_gardens.py) takes the places of everything from here."""
from worldlib import SOLID, Zone

W = 240
# the rooms' upper left corners, and how they are turned
ROOMS = [("still_waters", 14, 5, "v"), ("his_pasture", 35, 20, ""), ("straw_giant", 66, 2, ""), ("ewe_lamb", 99, 0, ""),
         ("abram_and_lot", 132, 4, "v"), ("race", 155, 21, ""), ("lions_mouth", 165, 6, "h"), ("doorkeeper", 202, 12, "")]


# the flock in the pen looks on: where they stand (the painter's, and their eyes)
FLOCK = [(14.0, 8.72), (15.35, 8.6), (16.75, 8.75), (18.1, 8.62), (13.95, 9.75), (15.3, 9.6), (16.75, 9.78), (18.1, 9.66)]
# what stands in the orchard
THINGS = dict(knowledge=(128, 24, 130, 26), barrow=(132, 28, 134, 29), king=(139, 25, 140, 26), hives=(143, 24, 145, 24),
              oranges=(147, 27, 148, 28))


def ways(z):
    """What lies between the rooms."""
    # the first way: from the palace's foot up to the pond
    z.rect(0, 17, 3, 19)
    z.path([(3, 18), (6.6, 17.9), (9.4, 15.6), (10, 12), (11, 9), (13, 8)], 3.4)
    z.rect(11, 11, 12, 13)                            # a nook in the hedge
    # from the pond around a corner down to the sheep
    z.path([(30, 20), (29.4, 21.6), (26.4, 23), (26.6, 26), (30, 26.8), (34, 26.5)], 3.2)
    z.rect(33, 25, 34, 25, SOLID)                   # (narrower before the door)
    z.rect(33, 28, 34, 28, SOLID)
    # and up to the brook
    z.path([(68, 26.5), (73, 26.6), (76, 24), (74.4, 20.8), (71.4, 19.6), (71, 17)], 3.2)
    z.rect(69, 24, 70, 25)                          # to the well
    z.rect(68, 25, 68, 25, SOLID)
    z.rect(68, 28, 68, 28, SOLID)
    # over the lion's back, and down to the doorkeeper
    z.path([(192, 5), (192.6, 3.4), (196, 3), (199.6, 4.4), (200, 8), (199, 12), (199.6, 17), (201, 20.4)], 3.3)
    # the last one, into the sand
    z.path([(228, 11), (229.4, 8.8), (233, 8.4), (236.4, 11), (236, 15), (237, 17.6), (239, 18)], 3.4)
    z.rect(238, 17, 239, 19)


def wire(z, ch, *pts):
    """Another way for the lines of a colour than the one that rooms.py has found (no points: no line at all). It has
    to begin at a source of that colour: if the room has changed since, the line of rooms.py stays."""
    if pts:
        found = False
        for t in z.things:
            w = t.split()
            if w[0] in ("button", "plate", "gong", "rope") and w[1] == ch:
                x0, y0 = int(w[2]), int(w[3])
                x1, y1 = next((tuple(map(int, o[3:].split(","))) for o in w if o.startswith("to=")), (x0, y0))
                found |= x0 <= pts[0][0] <= x1 and y0 <= pts[0][1] <= y1
        if not found:
            print(f"  {ch} does not begin at {pts[0]} any more: its line is laid by rooms.py")
            return
    z.things = [t for t in z.things if not t.startswith(f"wire {ch} ")]
    if pts:
        z.wire(ch, *pts)


def raised(z, room, *areas):
    """The room's view begins a row higher, and is the one for these areas."""
    x, y, _ = z.rooms[room]
    z.things = [t for t in z.things if not t.startswith(f"view {x} {y} ")]
    z.view(x, y - 1, *areas)


def lines(z):
    """Where a line says more when it goes another way than the shortest."""
    # along the bridge, not over the islet
    wire(z, "red10", (30, 8), (28, 8), (28, 18))
    # the giant falls: that is clear without
    wire(z, "red30")
    # round the podium, as he runs
    wire(z, "red60", (164, 27), (159, 27), (159, 30), (179, 30), (179, 27))
    # one over the lion's back, not through his teeth, and one round him: that takes as long as the clock runs
    x, y = 165, 6
    wire(z, "yellow70", (x + 2, y + 2), (x + 10, y + 2), (x + 10, y - 1.25), (x + 24.4, y - 1.25), (x + 24.4, y + 1), (x + 25, y + 1))
    wire(z, "blue70", (x + 9, y + 4), (x + 8, y + 4), (x + 8, y + 11), (x + 24, y + 11), (x + 24, y + 3), (x + 29, y + 3), (x + 29, y + 1))
    # around the pond, as he goes
    wire(z, "red80", (213, 17), (213, 22), (224, 22), (224, 19))


def orchard(z):
    """The field: open, with a few things to run around (THINGS: their cells, for the painter)."""
    z.rect(135, 19, 137, 21)
    z.rect(125, 22, 150, 31)
    z.rect(151, 30, 152, 32)
    z.rect(153, 31, 154, 32)
    for x0, y0, x1, y1 in THINGS.values():
        z.rect(x0, y0, x1, y1, SOLID)


def build():
    z = Zone("gardens", "The king's gardens", "גני המלך", W, saul="bush boat")
    z.attack(0, 0, W - 1, 35, 1.1)
    z.attack(0, 0, 6, 35, 0)
    ways(z)
    orchard(z)
    for name, x, y, flip in ROOMS:
        z.g[y:y + 15, x:x + 33] = SOLID                 # (a room's screen is its own)
        z.room(name, x, y, flip)
    # his title would lie over the lion's face: this view begins a row higher than the room, and so does that of the race
    raised(z, "lions_mouth", (165, 6, 197, 19))
    raised(z, "race", (155, 21, 187, 35), (182, 20, 184, 20))
    z.put("lamp", 4, 18, "R")
    lines(z)
    # few, and none that simply lies on the way: at the well, where he has to turn round, at the top of the two bows while the
    # king throws, and in the corners of the orchard that are farthest from the way through it
    z.harps((70, 24), (196, 2), (233, 7), (127, 30), (149, 23))

    z.view(0, 6, (0, 5, 13, 20))
    z.view(17, 15, (22, 20, 34, 30))
    z.view(54, 15, (68, 17, 80, 30))
    z.view(122, 19, (122, 19, 154, 35))
    z.view(176, 0, (189, 0, 203, 5), (198, 6, 203, 10))
    z.view(188, 10, (198, 11, 201, 24))
    z.view(207, 6, (225, 5, 239, 11), (235, 12, 239, 20))
    z.attack(122, 19, 154, 35, 1.7)
    alive(z)
    return z


def alive(z):
    """What moves in the scenery, or changes in it. Places are the cells' middles, as in the game."""
    at = {name: (x, y) for name, x, y, _ in ROOMS}
    d = lambda name, x, y, *more, **opts: z.put("decor", "gardens_" + name, round(x, 2), round(y, 2), *more, **opts)

    def of(room):
        X, Y = at[room]
        return lambda name, x, y, *more, **opts: d(name, X + x, Y + y, *more, **opts)

    # the gate of the gardens
    d("wonders", 7.133, 10.371, frames=4, ms=760)
    d("arch", 5.25, 18.0, "top")
    d("moth", 12.6, 12.2, frames=3, ms=110, drift=0.5)

    g = of("still_waters")
    g("ducks", 10.8, 6.9, spin=26)
    g("brood", 21.42, 6.5, frames=4, ms=900)
    g("frog", 23.35, 8.3, frames=6, ms=330)
    g("fly", 29.8, 1.2, frames=3, ms=100, drift=0.8)

    # out through the roses; washing day
    d("arbour", 30.0, 20.4, "top")
    d("shirt", 18.95, 21.98, sway=5)
    d("pants", 20.33, 22.06, sway=5)
    d("socks", 21.5, 21.98, sway=6)
    d("lost", 21.68, 26.6, frames=4, ms=380)
    d("snail", 30.75, 24.2, frames=4, ms=640)
    d("wolf", 47.92, 17.85, frames=4, ms=900)

    g = of("his_pasture")
    for i, (x, y) in enumerate(FLOCK):
        g("looks", x - 0.53, y - 0.65, frames=4, ms=(1100, 1300, 900)[i % 3])
    g("goat", 0.62, 9.5, frames=4, ms=600)
    g("grazing", 15.0, 13.72, frames=4, ms=640)
    g("dog", 31.05, 13.05, frames=2, ms=950)
    g("ding", 30.9, 8.1, "top", on="yellow22")

    # the mill
    d("wheel", 78.95, 19.4, spin=-50)
    d("splash", 78.95, 20.27, frames=4, ms=170)
    d("donkey", 72.55, 23.1, frames=6, ms=700)
    d("fish", 82.8, 18.6, frames=10, ms=230)
    d("basket", 82.75, 24.55, frames=4, ms=420, sway=4)
    d("hen", 76.7, 27.9, frames=4, ms=480)
    d("rust", 74.6, 28.4, frames=4, ms=560)

    g = of("straw_giant")
    # (over the rope that is his forehead; when it is cut he falls to the left, the bridge at his back, from his foot in the grass to the shore)
    g("giant", 20.92, 4.12, "top", off="red30", fall=f"{ROOMS[2][1] + 21.0},{ROOMS[2][2] + 7.5},{ROOMS[2][1] + 19.5},{ROOMS[2][2] + 9.0},-90")
    # he lies across the brook, and the planks are his belly: his pieces' middles, from the bridge's upper left corner
    for piece, x, y in (("arm", 2.87, -0.77), ("helm", 3.92, 3.79), ("head", -0.98, 1.52), ("boots", 6.5, 1.5)):
        g("giant_" + piece, 14 + x - 0.5, 8 + y - 0.5, on="red30")
    g("stars", 12.95, 9.05, "top", spin=110, on="red30")
    g("crow", 26.75, 4.9, frames=4, ms=520)
    g("fish", 16.6, 12.1, frames=10, ms=240)

    g = of("ewe_lamb")
    g("nathan", 22.0, 0.42, frames=4, ms=620)
    g("smoke", 7.0, 4.75, frames=4, ms=260)
    g("fish", 22.6, 10.7, frames=10, ms=250)
    g("spit", 21.43, 8.18, frames=4, ms=130)
    g("traveller", 28.3, 13.55, frames=4, ms=560)
    g("fly", 18.0, 8.0, frames=3, ms=100, drift=0.9)

    g = of("abram_and_lot")
    g("lick", 31.82, 7.22, frames=4, ms=380)
    g("fish", 16.1, 10.6, frames=10, ms=260)
    g("herdsman", 11.95, 13.42, frames=4, ms=330)
    g("lotsman", 20.6, 13.42, frames=4, ms=370)
    g("smoke", 0.45, 4.75, frames=4, ms=240)

    # the orchard
    t = {k: ((x0 + x1) / 2, (y0 + y1) / 2) for k, (x0, y0, x1, y1) in THINGS.items()}
    d("serpent", t["knowledge"][0] + 0.48, t["knowledge"][1] + 0.05, frames=4, ms=640)
    d("psst", t["knowledge"][0] + 1.6, t["knowledge"][1] - 0.75, "top", frames=8, ms=700)
    d("hidden", 122.95, 25.27, frames=6, ms=800)
    d("sword", 153.0, 28.25, spin=70)                     # (at the east of the garden)
    d("fox", 133.0, 32.2, frames=8, ms=430)
    d("fox", 138.2, 32.2, frames=8, ms=510)
    d("glad", 139.8, 20.0, frames=4, ms=300)
    d("glad", 152.4, 25.2, frames=4, ms=340)
    d("scare", t["king"][0], t["king"][1] - 0.35, sway=2)
    d("crow", t["king"][0] - 0.75, t["king"][1] - 0.92, frames=4, ms=450)
    d("zzz", t["barrow"][0] - 1.0, t["barrow"][1] - 1.15, frames=4, ms=620)
    d("mole", 151.95, 22.4, frames=8, ms=420)
    d("bees", t["hives"][0] + 0.2, t["hives"][1] - 0.3, spin=170)

    g = of("race")
    g("ducks", 13.5, 7.0, spin=26)
    g("flag", 23.95, 0.35, sway=5)
    g("flag", 31.0, 0.35, sway=5)
    for x, y in ((26.3, 8.0), (29.8, 8.3)):
        g("cheer", x, y, frames=4, ms=230, on="blue60")

    g = of("lions_mouth")
    g("lioneye", 13.7, 0.55, frames=4, ms=900, off="yellow70")
    g("lionhuff", 13.7, 0.55, frames=2, ms=700, on="yellow70")
    g("tuft", 20.47, 6.0, sway=11)
    g("bees", 19.4, 3.9, spin=160)
    g("bees", 17.7, 4.3, spin=-130)
    g("gardener", 28.75, 5.4, frames=2, ms=330)
    g("snip", 29.75, 5.75, frames=4, ms=180)

    # over the lion
    d("shade", 205.21, 7.64, spin=-14)                   # (the shadow goes backward)
    d("cat", 206.6, 4.6, frames=4, ms=420)

    g = of("doorkeeper")
    g("keeper", 20.12, 1.06, frames=4, ms=520)
    g("zzz", 21.2, 0.2, frames=4, ms=620)
    g("chicks", 12.0, 0.5, frames=6, ms=520)
    g("koi", 14.9, 4.9, spin=30)
    g("frog", 14.2, 7.7, frames=6, ms=330)

    # the last way
    d("tumble", 233.6, 13.4, drift=0.7, spin=50)


if __name__ == "__main__":
    z = build()
    z.save()
    print(z.preview())
