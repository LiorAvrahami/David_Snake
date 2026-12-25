"""The palace. The music room is the classic's board; from its door the great
stairs go down to the kitchen, and from there one riddle leads to the next:
Jonathan's chamber, the dining hall, the royal family's rooms, across the
guards' yard, the armoury, the prison, and out of Michal's window.

    row 0                           [ Jonathan ]                                   [ the prison ]~~~~~
                      [ the kitchen ]            ~~      [ the royal rooms ][ the yard ] ~~          [ Michal ]
    row 18  [ music ]~~~~~~~~~~~~~~                ~~  [ the hall ]                [ the armoury ]            ~~~~~

What it teaches, one after the other: notes fill sockets; Saul throws; a
button opens the gate of its colour (nobody can get past it without treading
on it); a countdown; somebody else is there; what he has passed stays open.

The painter (paint_palace.py) takes the places, the bends and the furniture
from here; what moves is put into the rooms at the end of this file."""
import art_palace
from worldlib import Zone, SOLID

W = 240
# where the riddles stand: upper left corner, and how they are turned
PLACES = {
    "honey_cake": (35, 4, "h"), "not_a_mirror": (68, 0, "v"), "ice_cream_last": (90, 21, "v"), "doormats": (101, 6, ""),
    "after_you": (149, 20, ""), "samsons_mill": (168, 0, ""), "he_is_sick": (204, 5, ""),
}
# the lines from their buttons to their gates, where the one that rooms.py leads would run across a bed, the king's dinner,
# a doormat or a motto. (They keep its rules: through no other gate, across no other line.)
LINES = {
    "not_a_mirror": (("red1", (19, 7), (13, 7), (13, 13)), ("red2", (24, 4), (21, 4), (21, 12), (14, 12), (14, 13), (13, 13))),
    "ice_cream_last": (("red1", (2, 5), (2, 3), (14, 3), (14, 2)), ("red2", (5, 12), (6, 12), (6, 4), (14, 4), (14, 2)),
                       ("red3", (20, 12), (26, 12), (26, 4), (18, 4), (18, 2))),
    "doormats": (("red", (4, 2), (4, 5), (30, 5), (30, 4)),),
    "after_you": (("red", (18, 3), (15, 3), (15, 2)),),
}
# the ways between them. Two are bends: points along the middle, and how wide. The one out of the window has a loop,
# around the well: longer, and that is where the harp hangs
STAIRS = [(26, 18), (30.6, 18), (33.2, 18.4), (36.2, 20.6), (40, 21.6), (45, 21.7), (50, 21.2), (55, 21.4), (59, 20.9), (61.4, 19.6), (62, 17.6)]
OUT = [(218, 18.6), (218.4, 20.6), (221.6, 21.3), (226, 21.0), (230.4, 21.2), (233.6, 21.2), (236.2, 20.2), (238, 18.4), (241, 18)]
LOOP = [(219.6, 21), (220.6, 25), (224, 27.1), (229, 27.1), (232.4, 25), (233.4, 21)]
WIDE, WIDE_OUT, WIDE_LOOP = 3.6, 3.4, 3.2
# ... and three are corridors: rectangles, from the riddle before to the one behind
TO_HALL = [(78, 15, 80, 19), (78, 17, 95, 19), (93, 17, 95, 20)]
TO_PRISON = [(161, 11, 163, 19), (161, 11, 167, 12)]
TO_MICHAL = [(201, 1, 203, 9), (201, 1, 208, 3), (206, 1, 208, 4)]
# the guards' yard, and what stands about in it (cells, both corners included): the fountain, and four boxes of sand
YARD = (134, 8, 158, 18)
ISLES = [(143, 12, 146, 14), (138, 11, 139, 12), (138, 15, 139, 16), (151, 10, 152, 11), (150, 15, 151, 16)]

# the rooms beside the ways: left, top (edges, in cells), width, height
BESIDE = {
    "range": (33.27, 24.16, 9.5, 8), "posters": (43.05, 24.27, 11.2, 7), "bath": (54.55, 22.2, 13.4, 9),
    "cards": (72.15, 15.3, 5.4, 4.6), "privy": (96.4, 15.3, 4.2, 4.9), "waiting": (72.15, 20.5, 17.5, 3.2),
    "treasury": (160.98, 6.0, 7, 3.7), "nap": (164.45, 13.27, 3.3, 1.75), "chess": (164.75, 15.42, 11.4, 4.2), "library": (176.5, 15.42, 4.4, 4.2),
    "maps": (209.4, 0.1, 8.3, 4.62), "tailor": (217.98, 0.1, 5.4, 4.62), "closet": (201.28, 10.4, 2.44, 4.4),
}
# on the bench of the waiting room, with their numbers; those with a star move
WAITING = (("bones", "4"), ("*beard", "5"), ("*knitter", "6"), ("*farmer", "7"), ("cactus", "8"), ("*sleeper", "9"), ("*kid", "99"))
SQUAD = 8, (1, 2, 4, 6)                         # in the yard: how many stand there, and which of them nod (the others are painted)
STABLE = (210.7, 25.3)                          # in the garden: the middle of its lower side (edges, in cells)
TORCHES = (36.34, 42.62, 45.6, 51.8, 57.0)      # on the wall along the stairs
CANDLES = (297, 711)                            # candelabra along the music room's far wall (pixels from the board's left edge)


def shape(z):
    # the music room: the classic 21 x 13 board, and its door
    z.rect(6, 12, 26, 24)
    z.rect(27, 17, 27, 19)
    # the gallery, and the stairs, which go down in a bend
    z.rect(28, 17, 33, 19)
    z.path(STAIRS, WIDE)
    z.path(OUT, WIDE_OUT)
    z.path(LOOP, WIDE_LOOP)
    for i in TO_HALL + TO_PRISON + TO_MICHAL + [YARD, (156, 19, 158, 19), (217, 20, 219, 21), (223, 25, 223, 25), (230, 25, 230, 25), (237, 17, 239, 19)]:
        z.rect(*i)
    for i in ISLES:
        z.rect(*i, SOLID)
    z.rect(237, 0, 239, 16, SOLID)              # the next world goes on in rows 17 to 19, and in no other
    z.rect(239, 20, 239, 35, SOLID)
    # nothing of all this lies in a riddle's own screen
    for x, y, _ in PLACES.values():
        z.rect(x, y, x + 32, y + 14, SOLID)


def own(place, colour):
    """A riddle's colour, as it is called in the world: red1 is red31 in the third one."""
    c = colour.rstrip("0123456789")
    return c + str(list(PLACES).index(place) + 1) + (colour[len(c):] or "0")


def build():
    z = Zone("palace", "The palace", "הארמון", W, saul="plain -")
    shape(z)
    z.attack(0, 0, W - 1, 35, 1)

    # ---- the music room
    z.put("start", 16, 20, "U")
    z.put("sockets", 5, 27, 17, 27, 19)
    z.put("harproom", 7, 13, 25, 23)
    z.put("lit", 5, 11, 27, 25)
    z.view(0, 11, (0, 11, 32, 25))
    z.attack(5, 11, 27, 25, 1, along=0.5)

    # ---- the stairs: the lamp, the first spear on the way, and the very first button: nobody can get past it
    z.view(32, 15, (33, 17, 34, 24), (35, 19, 64, 24))
    z.put("lamp", 36, 20, "R")
    z.put("button", "red90", 46, 20, to="46,23")
    z.put("gate", "red90", 53, 20, 53, 23)
    z.wire("red90", (46, 21), (52, 21), (52, 19), (53, 19))

    # ---- the riddles
    for name, (x, y, flip) in PLACES.items():
        z.room(name, x, y, flip)
        for colour, *pts in LINES.get(name, ()):
            c = own(name, colour)
            z.things = [t for t in z.things if not t.startswith(f"wire {c} ")]
            z.wire(c, *[(x + a, y + b) for a, b in pts])

    # ---- the corridors between them
    z.view(72, 9, (77, 15, 96, 20))
    z.view(148, 6, (160, 11, 167, 19))
    z.view(190, 0, (201, 1, 208, 4), (201, 1, 203, 9))

    # ---- the guards' yard: open, and Saul has learned a thing or two
    # (the door to the armoury must not lie under the right thumb)
    z.view(133, 6, (134, 8, 158, 19))
    z.attack(*YARD, 1.7)
    z.harps((136, 16), (156, 9))                # one lies on every way, whoever wants both runs across once more

    # ---- down from Michal's window, and out
    z.view(207, 15, (217, 20, 238, 28), (236, 17, 239, 19))
    z.harps((226, 27))
    decorate(z)
    return z


# ---------------------------------------------------------- what moves in it

def decorate(z):
    """The pictures come from art_palace.py. A place is a riddle's screen, a room beside the way, or a corner (x, y);
    on it (x, y) is the middle of a figure's lower side, in pixels."""
    size = {k: v.size for k, v in art_palace.sprites().items()}

    def put(name, x, y, frames=0, **o):
        if frames:
            o["frames"] = frames
        words = [w for w in ("top", "flip") if o.pop(w, 0)]
        z.put("decor", name, *(f"{v:.3f}".rstrip("0").rstrip(".") for v in (x, y)), *words, **o)

    def stand(name, place, x, y, frames=0, **o):
        x0, y0 = PLACES[place][:2] if place in PLACES else BESIDE[place][:2] if place in BESIDE else place
        for k in ("on", "off"):
            if k in o:
                o[k] = own(place, o[k])
        h = size["palace_" + name + ("0" if frames else "")][1]
        put("palace_" + name, x0 + x / 48 - 0.5, y0 + (y - h / 2) / 48 - 0.5, frames, **o)

    for f in (music_room, stairs, kitchen, chamber, corridor, hall, royal_rooms, yard, armoury, upwards, prison, over, bedroom, garden):
        f(put, stand)


def seat(last, row, i):
    """The middle of a seated listener in a box (paint_palace.box_of_courtiers)."""
    return 27.5 + (30 + i * 53 + (row % 2) * 4) / 48, last - 0.5 - (82 * (1 - row) + 20 + 33) / 48


def music_room(put, stand):
    """Candles, the cat on the throne, the listeners."""
    for k, x in enumerate(CANDLES):
        put("palace_candles", 5.5 + x / 48, 11.5 - (2 + 24 + 8) / 48, frames=3, ms=200 + 30 * k)
    put("palace_cat", 16, 11.5 - (2 + 11 + 17) / 48, frames=4, ms=700)
    put("palace_metronome", 4.94, 19.35, frames=4, ms=450)
    for last, who in ((15.6, (("glasses", 0, 1, 2, 1300), ("sheep", 0, 3, 2, 900), ("old", 1, 2, 4, 900))),
                      (25.72, (("eater", 0, 2, 2, 1100), ("lady", 1, 0, 2, 800), ("sheep", 1, 3, 2, 1000)))):
        for name, row, i, n, ms in who:
            put("palace_" + name, *seat(last, row, i), frames=n, ms=ms)
    x, y = seat(15.6, 1, 2)
    put("palace_zzz", x + 0.62, y - 0.95, frames=4, ms=800)
    stand("smoke", (0, 0), 98, 760, frames=4, ms=420)           # on the roof beside it


def stairs(put, stand):
    """Torches; below them who aims, who paints, who bathes."""
    for x in TORCHES:
        put("palace_flame", x - 0.5, 17.0, frames=3, ms=160)
    stand("trainer", "range", 222, 236, frames=2, ms=240)
    stand("painter", "posters", 262, 262, frames=2, ms=520)
    stand("model", "posters", 366, 276, frames=2, ms=1300)
    stand("bather", "bath", 440, 300, frames=2, ms=900)
    for x, y, n in ((250, 270, "duck"), (320, 290, "duckling"), (372, 262, "duckling"), (560, 268, "duckling")):
        stand(n, "bath", x, y, drift=0.45, sway=5)
    stand("bubble", "bath", 330, 205, drift=0.35)


def kitchen(put, stand):
    n = "honey_cake"
    for x in (556, 740):
        stand("fire", n, x, 406, frames=3, ms=170)
    stand("cook", n, 706, 250, frames=4, ms=650)
    stand("zzz", n, 662, 204, frames=4, ms=700)
    stand("smoke", n, 548, 172, frames=4, ms=320)
    stand("cook_chase", n, 1128, 340, frames=2, ms=300)
    stand("chicken", n, 1128, 366, frames=2, ms=130, drift=0.85, flip=1)       # (it stays on the bench)
    stand("boy_washes", n, 1500, 384, frames=2, ms=700, off="red")
    stand("boy_holds", n, 1500, 384, frames=2, ms=230, on="red")


def chamber(put, stand):
    """One of the differences moves: the cat."""
    n = "not_a_mirror"
    stand("bed_cat", n, 7.0 * 48, 10.7 * 48, frames=4, ms=900)
    stand("mirror_cat", n, (33 - 7.0) * 48, 10.8 * 48, frames=4, ms=900)
    x, y, _ = PLACES[n]


def corridor(put, stand):
    """Who waits, who plays, who reads."""
    x, y, w, h = BESIDE["waiting"]
    w, h = round((x + w) * 48) - round(x * 48), round(h * 48)
    for k, (who, _) in enumerate(WAITING):
        if who.startswith("*"):
            stand("w_" + who[1:], "waiting", 150 + k * (w - 198) / (len(WAITING) - 1), h - 2, frames=2, ms=600 + 170 * k)
    for hand, v in (("hours", 14), ("minutes", 168)):           # how long one waits
        put("palace_" + hand, x + 445 / 48 - 0.5, y + (27 + (h - 115) // 2) / 48 - 0.5, spin=v)
    stand("card0_", "cards", 66, 200, frames=2, ms=1100)
    stand("card1_", "cards", 194, 200, frames=2, ms=900)
    stand("reader", "privy", 95, 156, frames=2, ms=1400)


def hall(put, stand):
    """The feast; and as long as a dish's clock runs, it is served."""
    n = "ice_cream_last"
    x, y = 7 * 48, 6 * 48                       # the table's corner
    stand("g_burp", n, x + 48, y + 62, frames=2, ms=1040)
    stand("g_knight", n, x + 136, y + 62, frames=2, ms=650)
    stand("g_soup", n, x + 312, y + 70, frames=2, ms=780)
    stand("g_drinker", n, x + 844, y + 62, frames=2, ms=900)
    stand("saul_eats", n, x + 456, y + 62, frames=4, ms=900)
    stand("cake", n, x + 456, y + 94)
    stand("dog", n, x + 180, y + 188, frames=4, ms=380)
    stand("jester", n, x + 700, y + 172, frames=4, ms=210)
    stand("butler", n, 12.35 * 48, 2.86 * 48, frames=2, ms=1300)
    for k, (who, a, b) in enumerate((("ice", 48, 6.7 * 48), ("soup", 5.5 * 48, 15.75 * 48), ("roast", 20.5 * 48, 15.75 * 48))):
        c = f"red{k + 1}"
        stand(f"server_{who}_", n, a, b, frames=2, ms=1100 + 130 * k, off=c)
        stand(f"serves_{who}_", n, a, b, frames=2, ms=(210, 420, 420)[k], on=c)
    stand("mouse_cheese", n, 14.6 * 48, 14.9 * 48, frames=2, ms=150, drift=1.4, flip=1)


def royal_rooms(put, stand):
    """Below stairs: too many plates, a robe that smokes, a guest in the laundry; and a bell for every door."""
    n = "doormats"
    stand("maid", n, 31.05 * 48, 12.5 * 48, frames=2, ms=420)
    stand("smoke", n, 17.0 * 48, 10.75 * 48, frames=4, ms=360)
    stand("stowaway", n, 20.2 * 48, 14.9 * 48 - 40, frames=4, ms=1300)
    for k, c in enumerate(("red", "blue", "green", "yellow")):
        stand(f"ding_{c}", n, 12.5 * 48 + 20 + 34 * k, round(6.3 * 48) + 34, frames=2, ms=110, on=c)


def yard(put, stand):
    """The squad sleeps standing, and in good order."""
    stand("fountain", (143, 12), 96, 128, frames=4, ms=160)
    for y in (9.2, 15.2):
        put("palace_flag", 159.45, y, frames=3, ms=190)
    stand("sergeant", (134, 19), 58, 98, frames=2, ms=900)
    for k in SQUAD[1]:
        stand("guard", (134, 19), 158 + 74 * k, 96, frames=3, ms=900 + 60 * (k % 3))
    stand("zzz", (134, 19), 158 + 74 * 2 + 34, 26, frames=4, ms=800)


def armoury(put, stand):
    """In the smithy behind it they make spears as fast as they can."""
    n = "after_you"
    x, y = 22.75 * 48, 0.2 * 48                 # the smithy's corner
    stand("fire", n, x + 214, y + 142, frames=3, ms=160)
    stand("apprentice", n, x + 214, y + 262, frames=2, ms=190, drift=1.0, flip=1)
    stand("smith", n, x + 336, y + 284, frames=3, ms=300)
    stand("grinder", n, x + 432, y + 196, frames=3, ms=90)
    stand("bed_cat", n, 14.6 * 48, 13.85 * 48, frames=4, ms=900)
    stand("zzz", n, 15.4 * 48, 13.2 * 48, frames=4, ms=800)


def upwards(put, stand):
    """Beside the stairs to the prison: savings, chess, books, sleep."""
    stand("coin", "treasury", 151, 44, frames=4, ms=420)
    stand("mouse_coin", "treasury", 262, 168, frames=2, ms=160, drift=0.9, flip=1)
    stand("chess_cat", "chess", 376, 158, frames=4, ms=900)
    stand("thinker", "chess", 176, 160, frames=4, ms=700)
    stand("librarian", "library", 72, 142, frames=2, ms=1200)
    stand("hush", "library", 126, 100, frames=3, ms=700)
    stand("bookworm", "library", 162, 139, frames=2, ms=520)
    stand("lying", "nap", 80, 80, frames=4, ms=650)
    stand("zzz", "nap", 38, 44, frames=4, ms=700)


def prison(put, stand):
    """The mill turns; in the cells: baker, cupbearer, and the king's old band."""
    n = "samsons_mill"
    x, y, _ = PLACES[n]
    put("palace_millstone", x + 5.5, y + 8.9, spin=30)
    for who, ms in (("cupbearer", 700), ("horn", 700), ("pots", 260), ("sing", 640)):
        k, u, v, w, h = art_palace.INMATES[who]
        stand(who, n, art_palace.CELLS[k][0] + u + w / 2, art_palace.CELL_TOP + v + h, frames=2, ms=ms)
    for u, v in ((25.1, 0.4), (28.2, 0.4)):
        stand("white_note", n, u * 48, v * 48 + 20, frames=2, ms=900, drift=0.22, sway=8)
    stand("deaf", n, 32.0 * 48, 12.7 * 48, frames=2, ms=500)
    stand("pecking", n, 15.0 * 48, 14.86 * 48, frames=2, ms=420)
    for u in (18.6, 21.5):
        stand("zzz", n, u * 48, 10.1 * 48, frames=4, ms=750)
    stand("porter", n, 26.2 * 48, 15.25 * 48, frames=4, ms=650)


def over(put, stand):
    """On the way to Michal: the map of the way ahead, one more metre of cloak, and who hides in the box room."""
    stand("scout", "maps", 60, 220, frames=2, ms=900)
    stand("tailor", "tailor", 92, 216, frames=2, ms=600)
    stand("hiding", "closet", 36, 134, frames=4, ms=900)


def bedroom(put, stand):
    """Michal holds the cord while the curtain's clock runs; the eye in the keyhole looks for somebody in the bed."""
    n = "he_is_sick"
    x, y, _ = PLACES[n]
    # the blue gate is "bare" (the game does not draw it): instead of it there is the bed's curtain, between a gate's posts
    blue = own(n, "blue")
    put("palace_curtain_up", x + 12, y + 2.94, on=blue)
    put("palace_curtain", x + 12, y + 2.94, off=blue)
    for v in (2, 4):
        put("post_blue_1", x + 12, y + v, on=blue)
    stand("michal_waits", n, 13.85 * 48, 284, frames=2, ms=1100, off="blue")
    stand("michal_pulls", n, 13.85 * 48, 284, frames=2, ms=180, on="blue")
    stand("eye", n, 16.5 * 48, 5.24 * 48, frames=4, ms=800, off="red")
    stand("eye_sees", n, 16.5 * 48, 5.24 * 48, frames=4, ms=900, on="red")
    stand("sick", n, 19.0 * 48, 5.1 * 48, on="red")
    stand("stretcher", n, 23.35 * 48, 5.86 * 48, frames=2, ms=600)
    stand("goat", n, 28.9 * 48, 5.84 * 48, frames=2, ms=520)
    # the wig hangs on the bedpost, or lies on the pillow with Jonathan under it
    put("palace_wig", x + 6.95, y + 2.55, off=own(n, "red"))
    put("palace_wig", x + 7.98, y + 3.02, on=own(n, "red"), top=1)
    stand("zzz", n, 9.0 * 48, 3.1 * 48, frames=4, ms=700, on="red")


def garden(put, stand):
    """Three donkeys that somebody has looked for, a merry-go-round, a peacock, a chariot with legs, a lookout who looks the wrong
    way, and the kitchen's chicken: it has made it."""
    for k in range(3):
        stand("donkey", (0, 0), (STABLE[0] - 2.08 + 2.08 * k) * 48, (STABLE[1] - 0.78) * 48, frames=2, ms=760 + 170 * k)
    put("palace_carousel", 211.6, 27.0, spin=26)
    stand("peacock", (0, 0), 215.6 * 48, 29.3 * 48, frames=2, ms=1000)
    stand("chariot", (0, 0), 236.8 * 48, 29.5 * 48, frames=2, ms=420)
    stand("lookout", (0, 0), 215.7 * 48, 23.0 * 48, frames=2, ms=1100)
    stand("chicken", (0, 0), 237.4 * 48, 26.4 * 48, frames=2, ms=150, drift=1.0, flip=1)


if __name__ == "__main__":
    z = build()
    z.save()
    print(z.preview())
