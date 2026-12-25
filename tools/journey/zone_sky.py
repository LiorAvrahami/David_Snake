"""The sky: up a rainbow into the day over Gibeon, down through the sunset to
the scales, up to Jonathan's cloud, over to the sun's own bed, down to the
moon with its six stars, across to the space station, along the Milky Way to
the foot of Jacob's ladder, up through the airlock to the forecourt of
heaven, and through its gate to the crown.

The colours of the rooms carry their numbers (red10 and red11 are Gibeon's,
red20 the scales'); those between the rooms are numbered 90."""
import numpy as np

from worldlib import FLOOR, GAP, SOLID, Zone, spline

FINE = 8                        # so many points in a row in every cell: is there floor to be seen?
MOON = (96, 28, 11.6, 5.3)      # the plain: an ellipse of cells
RING = [(96, 24), (100, 26), (100, 30), (96, 32), (92, 30), (92, 26)]      # its stars, clockwise
CHOIR = [(88.3, 22.0), (104.2, 22.6), (107.3, 32.9), (101.2, 33.7), (90.4, 33.6)]      # holes in the moon's rim
ROCKS = [((88, 28, 89, 29), "lander"), ((103, 26, 104, 26), "rock"), ((103, 29, 103, 29), "rock")]      # what stands on the plain
CROWN = (224, 9)
THRONE = (224, 9.2, 5.5, 2.6)   # the place before the throne: an ellipse


def seen(z, x0, y0, x1, y1, f):
    """What looks like floor for more than half of its cell is floor, and nothing else is: whoever runs on must never meet a wall that he can't see.
    [f](x, y) says which points of this window (cells) are painted as floor. Rooms' cells stay as they are."""
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(z.w, x1), min(z.h, y1)
    all_ = z.notes.setdefault("seen", np.zeros((z.h * FINE, z.w * FINE), bool))
    yy, xx = np.mgrid[y0 * FINE:y1 * FINE, x0 * FINE:x1 * FINE]
    own = f((xx + 0.5) / FINE - 0.5, (yy + 0.5) / FINE - 0.5)
    w = np.s_[y0 * FINE:y1 * FINE, x0 * FINE:x1 * FINE]
    all_[w] |= own
    share = lambda m: m.reshape(y1 - y0, FINE, x1 - x0, FINE).mean((1, 3))
    g = z.g[y0:y1, x0:x1]
    g[(share(own) > 0) & (share(all_[w]) > 0.5) & (g == GAP) & ~z.inside[y0:y1, x0:x1]] = FLOOR


def road(z, name, pts, puffs=0.0):
    """A road along a smooth curve through [pts] (x, y, width): its cells become path, its curve goes to the painter.
    [puffs]: so far they stand out over its edge, if it is of clouds."""
    c = spline(pts, 0.05)

    def on(xx, yy):
        best = np.full(xx.shape, 1e9)
        half = np.zeros(xx.shape)
        for x, y, w in c[::2]:
            d = np.hypot(xx - x, yy - y)
            m = d < best
            best[m] = d[m]
            half[m] = w / 2
        # flat ends: nothing before its first point or behind its last one
        for (x, y, _), (x1, y1, _) in ((c[0], c[4]), (c[-1], c[-5])):
            behind = (xx - x) * (x1 - x) + (yy - y) * (y1 - y) < -0.5 * np.hypot(x1 - x, y1 - y)
            best[behind & (np.hypot(xx - x, yy - y) < 4)] = 1e9
        return best <= half + puffs

    seen(z, int(c[:, 0].min()) - 3, int(c[:, 1].min()) - 3, int(c[:, 0].max()) + 4, int(c[:, 1].max()) + 4, on)
    z.notes.setdefault("roads", []).append((name, c))


def bay(z, cx, cy, rx, ry, more=0.28):
    """A round place; it is painted [more] cells wider."""
    rx, ry = rx + more, ry + more
    seen(z, int(cx - rx) - 1, int(cy - ry) - 1, int(cx + rx) + 3, int(cy + ry) + 3, lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1)


def build():
    z = Zone("sky", "The sky", "השמיים", 240, saul="cloud ufo", wear="helmet")
    z.attack(0, 0, 239, 35, 1.2)
    z.put("gaps", "cloud", 0, 0, 44, 35)          # by day he comes on a cloud; the saucer is for the night

    # --------------------------------------------------------------- the rooms
    rooms = [("gibeon", 6, 14, "v"), ("scales", 37, 21, ""), ("arrow", 48, 4, "v"), ("the_hop", 79, 6, ""),
             ("wheel", 110, 14, ""), ("ladder", 141, 16, ""), ("airlock", 144, 3, "h"), ("throne", 175, 0, "")]
    for r in rooms:
        z.room(*r)
    z.inside = np.zeros((z.h, z.w), bool)
    for _, x, y, _ in rooms:
        z.inside[y:y + 15, x:x + 33] = True
    # around the ways and the moon there is nothing but sky: what flies there is lost
    z.g[(z.g == SOLID) & ~z.inside] = GAP

    # ------------------------------------------------- 1. up the rainbow, and down to Gibeon
    road(z, "rainbow", [(-3, 18, 3), (-1, 18, 3), (0.8, 18, 3), (1.95, 17.74, 3.15), (2.85, 17.0, 3.3), (3.4, 15.9, 3.4), (3.72, 14.6, 3.4), (4.2, 13.3, 3.4), (5.2, 12.1, 3.4), (7.1, 11.3, 3.4), (10, 11.0, 3.4), (14, 10.9, 3.4),
                       (17.2, 11.05, 3.4), (19.9, 11.65, 3.4), (21.5, 12.7, 3.4), (22, 14.1, 3.3), (22, 15.4, 3.3)])
    z.rect(16, 7, 18, 9)                          # a little cloud that has settled on it (beside the world's title)
    z.notes["puff"] = (16, 7, 18, 9)
    z.put("lamp", 9, 11, "R")
    z.view(0, 6, (0, 0, 25, 13), (0, 14, 5, 22))
    # ------------------------------------------------- 2. at sunset to the scales
    road(z, "sunset", [(22, 27.9, 3.3), (22, 30.2, 3.4), (24, 31.7, 3.4), (28, 32.0, 3.4), (32, 31.1, 3.4), (34.6, 30.2, 3.4), (37, 30, 3.4)], 0.12)
    z.view(12, 21, (6, 29, 36, 35))
    # ------------------------------------------------- 3. up to Jonathan's cloud
    road(z, "stars", [(69.4, 29, 3.08), (70.4, 29, 3.08), (72.2, 28.2, 3.4), (73.3, 25.8, 3.4), (73.4, 22.4, 3.4), (73, 19.6, 3.1), (73, 18.4, 3.08)])
    z.rect(75, 23, 77, 25)                        # a place to look at the stars from
    z.notes["balcony"] = (75, 23, 77, 25)
    z.view(56, 17, (70, 19, 78, 35))
    # ------------------------------------------------- 4. over to the sun's bed
    road(z, "clouds", [(75, 3.6, 3.3), (75.25, 2.55, 3.4), (76.4, 1.95, 3.4), (78.4, 1.9, 3.4), (80.6, 2.0, 3.4), (83.4, 2.6, 3.4), (85.6, 3.15, 3.4), (87.4, 4.25, 3.4), (88, 5.6, 3.3)], 0.12)
    z.view(65, 0, (70, 0, 95, 5))

    # ------------------------------------------------- 5. the moon and the six stars
    bay(z, *MOON)
    road(z, "moonway", [(82, 20.6, 3.4), (82.1, 22.4, 3.4), (83.4, 24.4, 3.4), (86, 25.8, 3.4), (89, 26.4, 3.4)])
    z.rect(95, 28, 97, 28, GAP)                   # a crater, and somebody is at home:
    for r, _ in ROCKS:
        z.rect(*r, SOLID)
    z.put("gaps", "-", 94, 27, 98, 29)            # no saucer over it, they all stay outside
    for x, y in RING:
        z.put("star", "yellow90", x, y)
    # (its gate stands in rows 29 to 31: row 28 is the station's screen from column 110 on, there the way could not go on, and nobody saw why)
    road(z, "moonway", [(105.4, 29.5, 3), (107, 30, 3), (110, 30.02, 3.1), (114, 30.1, 3.2), (118, 30.12, 3.2), (123, 30.12, 3.2), (125.9, 30.1, 3.2), (127.5, 29.4, 3.2), (128, 28.2, 3.08)])
    z.put("gate", "yellow90", 108, 29, 108, 31)
    z.view(80, 21, (80, 21, 109, 35), (110, 29, 111, 35))
    z.attack(80, 21, 109, 35, 1.7)
    z.view(104, 20, (112, 29, 131, 35))

    # ------------------------------------------------- 6. along the Milky Way
    road(z, "milk", [(138, 28.2, 3.1), (138.2, 30.3, 3.3), (141, 31.95, 3.4), (145, 32.15, 3.3), (150, 32.1, 3.3), (155.4, 32.16, 3.3), (157.4, 31.5, 3.3), (158, 30.0, 3.1)])
    z.view(132, 21, (134, 29, 162, 35))

    # harps are rare: each a step aside, on a little cloud, on a star, at the rim, or at the far ends of the moon
    z.harps((17, 8), (76, 24), (79, 1), (89, 31), (105, 26), (148, 33))

    # ------------------------------------------------- 7. the crown
    # (nobody shall stumble now: it is the broadest road of the journey)
    road(z, "carpet", [(206.4, 4, 3.05), (208.6, 4, 3.05), (211.2, 4.35, 4.0), (213.8, 5.35, 4.8), (216.2, 7.0, 5.0), (218.6, 8.45, 5.0), (221, 9.1, 5.0), (223, 9.2, 5.0)])
    bay(z, *THRONE)
    z.rect(222, 5, 226, 7, SOLID)                 # the throne itself, and a lion on either side of it
    z.rect(221, 7, 227, 7, SOLID)
    z.put("crown", *CROWN, seat="224,6.4")        # (and there he sits down)
    z.view(207, 0, (208, 0, 239, 14))
    z.attack(208, 0, 239, 14, 0)

    # ------------------------------------------------- what moves around it
    def decor(name, x, y, *words, **o):
        z.put("decor", "sky_" + name, round(x, 2), round(y, 2), *words, **o)

    # the day: balloons, storks, a kite, the dove on its way back to the ark; over Gibeon the hail hangs in the air
    decor("balloon_a", 1.2, 10.2, sway=2, drift=0.3)
    decor("balloon_b", 28.6, 10.4, sway=2, drift=0.35)
    decor("storks", 21.6, 7.9, "flip", frames=4, ms=130, drift=0.4)
    decor("dove", 17.4, 13.6, "flip", frames=4, ms=110, drift=0.5)
    decor("kite", 24.9, 9.6, frames=2, ms=260, sway=7, drift=0.2)
    # hail falls on Gibeon's enemies, and beside it (Joshua 10:11): but while the sun stands still it hangs in the air and wonders
    for i, (k, x, y) in enumerate((("a", 10.8, 26.5), ("c", 13.75, 26.5), ("b", 7.6, 26.5), ("b", 16.75, 26.5), ("a", 35.6, 16.3), ("b", 30.2, 15.9), ("a", 34.0, 28.35), ("b", 31.4, 27.6))):
        decor("fall", x, y, frames=13, ms=(78, 91, 84, 97, 88, 80, 94, 86)[i], off="sun")
        decor("ice_" + k, x, y - (0.45, 0.7, 0.2, 0.5, 0.4, 0.6, 0.3, 0.8)[i], on="sun")
    # weighed: the pans swing, a hand writes on the wall, and the king's knees knock together
    x0, y0 = 37, 21
    for k, x, d, c in (("blue", 5.95, 1, 14), ("red", 24.05, -1, 16)):
        at = f"@{x0 + c},{y0 + 3}"                  # Jonathan stands on this side of the beam: it goes down
        decor(f"pan_{k}_up", x0 + x, y0 + 2.9, sway=3 * d, off=at)
        decor(f"pan_{k}_down", x0 + x, y0 + 2.9, sway=2 * d, on=at)
    # and when red and blue are both on, whoever stands there, they hang level and both gems shine: that is it. (These pictures cover the pans above: a
    # colour with several plates can't be asked for by its name, only the gate's own can)
    for k, x in (("blue", 5.95), ("red", 24.05)):
        decor(f"pan_{k}_just", x0 + x, y0 + 2.9, frames=2, ms=230, on="red20+blue20")
    decor("ding", x0 + 15.0, y0 + 0.02, frames=2, ms=230, on="red20+blue20")
    decor("tekel", x0 + 27.6, y0 + 2.75, off="red20+blue20")
    decor("just", x0 + 28.35, y0 + 2.75, on="red20+blue20")
    decor("hand", x0 + 31.0, y0 + 2.7, frames=2, ms=260, drift=0.12)
    decor("king", x0 + 1.9, y0 + 13.2, frames=2, ms=110)
    for i, (x, y) in enumerate(((19.4, 31.6), (34.6, 33.6))):
        decor("lantern", x, y, frames=2, ms=300 + 40 * i, sway=3, drift=0.3)
    # Elijah on his way up; he is a bit early
    decor("chariot", 65.2, 19.48, "flip", frames=3, ms=110, drift=0.3)       # (between the scales' screen and the field's)
    # the lad runs for the arrows; the sun snores, and sheep jump over a hurdle, but there are only 99
    decor("lad", 70.9, 9.7, "flip", frames=2, ms=130, drift=0.8)
    decor("owl", 48.42, 8.62, frames=8, ms=620)
    for i, (x, y) in enumerate(((62.4, 6.6), (56.6, 10.35), (72.6, 6.3), (79.0, 10.9))):
        decor("fly", x, y, frames=4, ms=330 + 50 * i, drift=0.55)
    decor("zzz", 98.75, 11.95, frames=3, ms=700, drift=0.08, off="sun")
    decor("wake", 95.0, 12.23, on="sun")            # Jonathan on his nose: he holds his breath
    decor("hop", 102.8, 13.6, frames=5, ms=210)
    decor("twa", 94.06, 1.65, frames=4, ms=170)            # the star that is being changed: it flickers already
    # the moon: somebody is at home, and the others come out when the great star burns
    decor("alien", 96, 27.95, frames=4, ms=640)
    for i, (x, y) in enumerate(CHOIR):
        decor("hail", x, y, frames=2, ms=210 + 20 * i, on="yellow90")
    # the station: a hamster, and a sheep on a line
    decor("hamster", 116.45, 21.2, frames=3, ms=110)
    decor("coach", 139.95, 15.6, frames=4, ms=900)
    decor("go", 138.55, 14.5, on="green50")            # Jonathan is where he shall be
    decor("sheep", 120.4, 27.3, frames=2, ms=500, sway=14, drift=0.25)
    decor("km0", 127.0, 17.64, off="green50")          # so far they have run, and now it is a whole kilometre less
    decor("km1", 127.0, 17.64, on="green50")
    # the airlock: the crew bangs on the table until the gong rings, and then there is something. On the king's crown sits a dove when time stands still
    x0, y0 = 144 + 1.3 - 0.5, 3 + 10.25 - 0.5
    for i, x in enumerate((3.65, 5.4, 7.15, 8.9)):
        decor("arms", x0 + x, y0 + 1.22, frames=2, ms=(190, 230, 170, 210)[i], off="sun")
        decor("arms0", x0 + x, y0 + 1.22, on="sun")
        decor("quail" if i == 2 else "manna", x0 + x, y0 + 1.72, on="orange70")
    decor("perched", 174.22, 5.33, "over", frames=4, ms=700, on="sun")
    # milk and honey
    for i, (x, y) in enumerate(((160.6, 32.2), (163.0, 31.7), (164.4, 33.2))):
        decor("bee", x, y, "flip", frames=2, ms=60 + 10 * i, drift=0.45 + 0.1 * i)
    decor("rocket", 171.4, 28.2, frames=3, ms=90, sway=3, drift=0.35)
    # angels ascending and descending, and one who keeps the gate
    decor("sorry", 141.7, 26.4, frames=2, ms=240, drift=0.2)
    decor("after", 146.5, 24.9, frames=2, ms=260, drift=0.2)
    decor("no", 163.7, 19.1, frames=2, ms=420, off="red60")
    decor("yes", 163.7, 19.1, frames=2, ms=330, on="red60")
    # the forecourt
    decor("angel", 178.9, 3.4, frames=2, ms=260, drift=0.3)
    for k, x, y in (("ya", 201.6, 0.7), ("rb", 195.2, 0.6), ("bc", 189.2, 0.9)):
        decor("fw" + k, x, y, frames=12, ms=95, on="red81+red82+red83")         # all three have helped: now
    decor("rock0", 187.0, 7.4, spin=14, drift=0.35)
    decor("rock1", 189.0, 6.9, spin=-10, drift=0.3)
    # who has come to see the crown: once he has it they shout for joy, and there are fireworks
    decor("banner", 220.2, 12.9, frames=2, ms=330)
    decor("herald", 220.4, 1.5, frames=2, ms=230)
    decor("heralr", 229.4, 3.2, frames=2, ms=260)
    decor("next", 219.3, 4.55, off="crown")             # and Jonathan, who has done all that David did
    decor("next_glad", 219.3, 4.55, frames=2, ms=240, on="crown")
    for k, x, y in (("a", 229.7, 6.5), ("c", 231.5, 5.75)):
        decor("fan_" + k + "0", x, y, off="crown")
        decor("fan_" + k, x, y, frames=2, ms=260 + int(x * 10) % 7 * 26, on="crown")
    for i, (k, x, y) in enumerate((("ra", 214.6, 1.9), ("yb", 210.4, 7.4), ("bc", 233.0, 4.4), ("gb", 238.0, 6.6), ("yc", 226.8, 1.6), ("ga", 221.6, 1.4), ("ra", 236.8, 10.8), ("bb", 216.0, 12.9))):
        decor("fw" + k, x, y, frames=12, ms=98 + 7 * (i * 3 % 5), on="crown")
    # and paper in all colours, all over the place: three pictures one below the other, as high as the view, and each such strip as fast as it likes
    for i, x in enumerate((208.4, 211.9, 215.6, 219.0, 222.6, 226.2, 229.7, 233.3, 237.0)):
        for y in (2, 7, 12):
            decor("confetti", x, y, "top", frames=10, ms=(88, 101, 94, 108, 84, 97, 90, 105, 92)[i], on="crown")
    # shooting stars, now and then, and stars that twinkle
    for x, y in ((67.0, 18.8), (69.2, 2.3), (128.0, 13.2), (147.2, 27.4), (171.8, 25.6), (225.6, 1.3)):      # (never over a floor: they look like spears)
        decor("meteor", x, y, frames=41, ms=80)
    for i, (x, y) in enumerate(((58.6, 34.3), (66.0, 34.4), (65.8, 21.6), (77.6, 21.0), (90.6, 3.2), (97.0, 2.9), (72.0, 0.6), (81.0, 33.6), (110.9, 24.6), (113.2, 16.2), (126.0, 14.8),
                                (136.6, 14.7), (146.4, 28.6), (155.0, 25.0), (161.0, 25.0), (172.6, 28.4), (154.4, 3.6), (146.4, 3.6), (172.4, 3.7), (184.2, 12.6), (186.0, 13.2), (196.6, 8.4), (194.0, 0.6),
                                (223.4, 13.6), (238.6, 12.4), (239.0, 0.6), (212.0, 1.4), (228.0, 1.2))):
        decor("twa" if i % 3 else "twb", x, y, frames=4, ms=230 + i % 5 * 45)
    return z


if __name__ == "__main__":
    z = build()
    z.save()
    print(z.preview())
