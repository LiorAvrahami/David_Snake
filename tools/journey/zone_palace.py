"""The palace. The music room is the classic's board; from its door the way
goes along the gallery and up the great stairs, between two guards, through
the kitchen, past the library, around the king's dinner table and through
the round hall out into the open.

What it teaches, one after the other: notes fill sockets; Saul throws; a
button opens the gate of its colour (nobody can get past it without treading
on it); a button may lie off the way; a gate with two gems wants two buttons;
the great door counts the notes he brings.

The painter takes the furniture, the bends and the rooms from here."""
import art_palace
from worldlib import Zone, SOLID

# furniture he walks around (cells, both corners included)
ISLES = [(50, 5, 52, 5), (50, 7, 52, 7), (62, 6, 66, 9), (70, 6, 72, 8), (81, 15, 84, 15), (81, 19, 84, 19),
         (71, 28, 81, 30), (101, 16, 104, 18), (108, 14, 108, 15), (108, 19, 108, 20)]
# the bends: the stairs, and the terrace above the court
STAIRS = [(33.8, 18), (36.2, 18), (39.6, 17.1), (42.3, 14.6), (43.4, 11.0), (45.0, 7.6), (47.4, 6.1), (50, 6)]
TERRACE = [(89, 26), (92.4, 26.6), (95.4, 29.4), (99.4, 30.6), (102.6, 28.2), (102.5, 23)]
WIDE = 4.5
HALL = (102.5, 17, 6.49)        # the round hall: its middle and radius
DOOR = 8                        # sockets of the great door (12 were a chore since a wall costs all notes)


def shape(z):
    # the music room: the classic 21 x 13 board, and its door
    z.rect(6, 12, 26, 24)
    z.rect(27, 17, 27, 19)
    # the gallery, and the stairs, which climb in a bend
    z.rect(28, 17, 36, 19)
    z.path(STAIRS, WIDE)
    z.rect(33, 16, 33, 16, SOLID)
    z.rect(33, 20, 33, 20, SOLID)
    # the guards' post: one can pass between them only
    z.rect(47, 1, 60, 4, SOLID)
    z.rect(47, 8, 56, 10, SOLID)
    z.rect(47, 5, 57, 7)
    z.rect(50, 4, 52, 5, SOLID)
    z.rect(50, 7, 52, 8, SOLID)
    # the kitchen, with a place in its middle where the way goes round
    z.rect(58, 3, 75, 12)
    z.rect(62, 6, 66, 9, SOLID)
    z.rect(70, 6, 72, 8, SOLID)
    z.rect(76, 5, 76, 7)
    z.rect(77, 4, 80, 8)        # the pantry
    # down past the library
    z.rect(72, 13, 74, 24)
    z.rect(75, 16, 77, 18)
    z.rect(78, 13, 88, 21)
    z.rect(81, 15, 84, 15, SOLID)
    z.rect(81, 19, 84, 19, SOLID)
    # the dinner table
    z.rect(66, 25, 87, 33)
    z.rect(71, 28, 81, 30, SOLID)
    z.rect(88, 25, 88, 27)
    # along the terrace above the court, and into the round hall from below
    z.rect(89, 25, 91, 27)
    z.path(TERRACE, WIDE)
    z.rect(88, 22, 91, 24, SOLID)
    z.rect(88, 28, 88, 28, SOLID)
    z.ellipse(HALL[0], HALL[1], HALL[2], HALL[2])
    z.rect(101, 16, 104, 18, SOLID)
    z.rect(108, 16, 119, 18)
    z.rect(108, 14, 108, 15, SOLID)     # palms beside the great door: in these nooks
    z.rect(108, 19, 108, 20, SOLID)     # a long tail would wall him in


# the rooms around the way: from edge to edge (cell c lies between c and c + 1)
ROOMS = {
    "range": (32.9, 9.7, 42.5, 15.4), "bedroom": (30.9, -0.2, 46.6, 9.43), "bath": (41, 15.37, 58.1, 25.9),
    "dungeon": (32.9, 21.05, 46.03, 26.6),
    "posters": (45, 8.27, 57.73, 15.1), "smithy": (58.37, 13.27, 71.73, 24.7),
    "chess": (46.3, -0.2, 57.73, 4), "kitchen": (58, 0, 76, 3), "treasury": (76.27, -0.2, 97.3, 9.03),
    "waiting": (76.27, 9.3, 89.1, 11.7), "maps": (89.37, 9.3, 99.5, 16.4), "tailor": (89.37, 16.67, 99, 24.6),
    "privy": (75.27, 19.27, 77.73, 22), "cards": (104.5, 9.3, 112, 15.2), "porter": (105.3, 19.2, 112, 23.73),
    "desk": (75.27, 13.27, 77.73, 14.69), "court": (88, 24, 112, 36), "mice": (65, 34.27, 88, 36),
}
# at the king's table; those named "" move, and come from the decor
GUESTS = ("general", "", "", "queen", "", "baby", "", "gossip")

# on the bench of the waiting room, with their numbers; those with a star move
WAITING = (("bones", "4"), ("*beard", "5"), ("*knitter", "6"), ("*farmer", "7"), ("cactus", "8"), ("*sleeper", "9"), ("*kid", "99"))
TORCHES = ((35.3, 16.31), (38.6, 15.81), (43.9, 6.52), (48.6, 5), (54.6, 5))      # on the wall above the gallery: x, the wall's foot


def waiting_x(k):
    """Where number k of WAITING sits, in the room's pixels."""
    w = round(ROOMS["waiting"][2] * 48) - round(ROOMS["waiting"][0] * 48)
    return 150 + k * (w - 198) / (len(WAITING) - 1)


# candelabra along the music room's far wall (pixels from the board's left edge)
CANDLES = (297, 711)


def seat(last, row, i):
    """The middle of a seated listener in a box (paint_palace.box_of_courtiers)."""
    return 27.5 + (30 + i * 53 + (row % 2) * 4) / 48, last - 0.5 - (82 * (1 - row) + 20 + 33) / 48


def decorate(z):
    """What moves in the rooms (the pictures come from art_palace.py)."""
    size = {k: v.size for k, v in art_palace.sprites().items()}

    def put(name, x, y, frames=0, **o):
        if frames:
            o["frames"] = frames
        z.put("decor", "palace_" + name, *(f"{v:.3f}".rstrip("0").rstrip(".") for v in (x, y)), **o)

    def stand(name, room, x, y, frames=0, **o):
        """On the floor of a room: (x, y) is the middle of its lower side, in the room's pixels."""
        x0, y0 = ROOMS[room][:2] if isinstance(room, str) else room
        h = size["palace_" + name + ("0" if frames else "")][1]
        put(name, x0 + x / 48 - 0.5, y0 + (y - h / 2) / 48 - 0.5, frames, **o)

    # ---- the music room: candles, the cat on the throne, the listeners
    for x in CANDLES:
        for i in (-1, 0, 1):
            put("flame", 5.5 + (x + 24 * i) / 48, 11.5 - (2 + 36 + 8) / 48, frames=3, ms=210 + 20 * i)
    put("cat", 16, 11.5 - 40 / 48, frames=4, ms=700)
    put("metronome", 4.94, 19.35, frames=4, ms=450)
    for last, who in ((15.6, (("glasses", 0, 1, 2, 1300), ("sheep", 0, 3, 2, 900), ("old", 1, 2, 4, 900))),
                      (25.72, (("eater", 0, 2, 2, 1100), ("lady", 1, 0, 2, 800), ("sheep", 1, 3, 2, 1000)))):
        for name, row, i, n, ms in who:
            put(name, *seat(last, row, i), frames=n, ms=ms)
    x, y = seat(15.6, 1, 2)
    put("zzz", x + 0.62, y - 0.95, frames=4, ms=800)

    # ---- along the gallery and the stairs
    for x, y in TORCHES:
        put("flame", x - 0.5, y - 0.5 - 45 / 48, frames=3, ms=160)
    stand("trainer", "range", 222, 236, frames=2, ms=240)
    stand("pots", "dungeon", 90, 200, frames=2, ms=260)
    stand("horn", "dungeon", 196, 200, frames=2, ms=700)
    stand("sing", "dungeon", 296, 200, frames=2, ms=640)
    for x in (92, 246):
        stand("bars", "dungeon", x, 212)
    for x, y in ((140, 96), (240, 86), (330, 100)):
        stand("white_note", "dungeon", x, y, frames=2, ms=900, drift=0.22, sway=8)
    stand("deaf", "dungeon", 420, 204, frames=2, ms=500)
    stand("painter", "posters", 262, 262, frames=2, ms=520)
    stand("model", "posters", 366, 276, frames=2, ms=1300)
    stand("bather", "bath", 430, 210, frames=2, ms=900)
    for x, y, n in ((570, 232, "duck"), (640, 246, "duckling"), (692, 258, "duckling"), (540, 330, "duckling")):
        stand(n, "bath", x, y, drift=0.45, sway=5)
    for x, y in ((390, 150), (660, 190), (500, 160)):
        stand("bubble", "bath", x, y, drift=0.35)
    stand("chess_cat", "chess", 376, 158, frames=4, ms=900)
    stand("thinker", "chess", 176, 160, frames=4, ms=700)
    # two guards, and nobody awake
    put("guard", 51, 5.85 - 0.5 - 1, frames=3, ms=900)
    put("zzz", 52.2, 3.25, frames=4, ms=700)
    put("lying", 51, 6.96, frames=4, ms=650)

    # ---- the kitchen
    stand("cook_pot", (58, 0), 108, 111, frames=2, ms=420)
    stand("smoke", (58, 0), 108, 62, frames=4, ms=300)
    stand("cook_toss", (58, 0), 320, 94, frames=2, ms=420)
    stand("pancake", (58, 0), 356, 76, frames=6, ms=140)
    stand("fire", (58, 0), 490, 97, frames=3, ms=170)
    stand("cook_taste", (58, 0), 650, 94, frames=2, ms=800)
    stand("cook_chase", (62, 6), 120, 66, frames=2, ms=300)
    stand("chicken", (62, 6), 120, 134, frames=2, ms=130, drift=1.05, flip=1)
    stand("fire", (70, 6), 72, 121, frames=3, ms=180)
    stand("piggy", "treasury", 400, 330, frames=4, ms=420)
    stand("mouse_coin", "treasury", 560, 400, frames=2, ms=160, drift=1.2, flip=1)
    for k, (who, number) in enumerate(WAITING):
        if who.startswith("*"):
            stand("w_" + who[1:], "waiting", waiting_x(k), 113, frames=2, ms=600 + 170 * k)

    for x, k in ((330, 1), (560, -1)):          # how long one waits
        cx, cy = ROOMS["waiting"][0] + x / 48 - 0.5, ROOMS["waiting"][1] + 27 / 48 - 0.5
        put("hours", cx, cy, spin=14 * k)
        put("minutes", cx, cy, spin=168 * k)

    # ---- the smithy, the library
    stand("fire", "smithy", 260, 128, frames=3, ms=160)
    stand("smith", "smithy", 420, 250, frames=3, ms=300)
    stand("grinder", "smithy", 566, 320, frames=3, ms=90)
    stand("apprentice", "smithy", 440, 390, frames=2, ms=190, drift=1.3, flip=1)
    stand("reader", "privy", 53, 122, frames=2, ms=1400)
    stand("librarian", "desk", 50, 56, frames=2, ms=1200)
    stand("hush", "desk", 104, 20, frames=3, ms=700)
    stand("bookworm", (81, 15), 80, 36, frames=2, ms=520)
    stand("zzz", (81, 19), 122, 8, frames=4, ms=700)
    stand("scout", "maps", 70, 262, frames=2, ms=900)
    stand("tailor", "tailor", 268, 244, frames=2, ms=600)

    # ---- the king's table, and the one below
    for k, name in enumerate(("", "knight", "soup", "", "burp", "", "drinker")):
        if name:
            x, y = 36 + k * (528 - 72) / 7, 72
            stand("g_" + name, (71, 28), x, y + (8 if name == "soup" else 0), frames=2, ms=520 + 130 * k)
    stand("jester", (71, 28), 486, 104, frames=4, ms=210)
    stand("dog", (71, 28), 300, 142, frames=4, ms=380)
    stand("mouse_cheese", "mice", 640, 82, frames=2, ms=150, drift=1.6, flip=1)

    # ---- the court, the round hall, the wall
    for x, k in ((65, 0), (171, 1)):
        stand(f"horse{k}_", "court", x, 380, frames=2, ms=700 + 160 * k)
    stand("chariot", "court", 214, 556, frames=2, ms=420)
    stand("fountain", "court", 512, 152, frames=4, ms=160)
    stand("peacock", "court", 960, 330, frames=2, ms=1000)
    put("carousel", 102.5, 17, spin=26)
    stand("card0_", "cards", 200, 198, frames=2, ms=1100)
    stand("card1_", "cards", 312, 198, frames=2, ms=900)
    stand("barrel", "cards", 256, 214)
    stand("porter", "porter", 222, 212, frames=4, ms=650)
    for y in (14.75, 20.25):
        put("flag", 113.1 - 0.5 + 25 / 48, y - 0.5 - 27 / 48, frames=3, ms=190)
    put("lookout", 112.6, 26.2, frames=2, ms=1100)
    put("sentry", 116.2, 14.1, frames=2, ms=900)


def build():
    z = Zone("palace", "The palace", "הארמון", 120, saul="rug -")
    shape(z)

    # ---- the music room
    z.put("room", 3, 8.5, 27.5, 26.5)
    z.put("room", 27.5, 8.5, 32.42, 15.21)      # two boxes full of courtiers
    z.put("room", 27.5, 19.86, 32.42, 26.5)
    z.put("start", 16, 18, "U")
    z.put("sockets", 5, 27, 17, 27, 19)
    z.put("harproom", 7, 13, 25, 23)
    z.put("attack", 5, 11, 27, 25, every=2.6, max=1, lead="1-1", along=0.5, first=7)
    z.put("frame", 6, 12, 26, 24, 16.6, 17.86)

    # ---- the gallery and the stairs
    z.put("lamp", 31, 18, "R")
    z.way((37, 18), (43, 12), (51, 6))
    z.harps((36, 18), (43, 13))
    z.put("attack", 35, 12, 48, 20, every=2.8, max=1, lead="2-5", along=0.15, first=0.8)

    # ---- the guards' post: a button nobody can miss, and the gate it opens
    z.put("button", "red1", 51, 6, hold=5)
    z.put("gate", "red1", 57, 5, 57, 7)
    z.wire("red1", (51, 6), (57, 6))

    # ---- the kitchen, and what one finds in a pantry
    z.way((60, 6), (61, 11), (68, 11), (73, 12))
    z.harps((60, 6), (64, 4), (64, 11))
    z.harps((79, 5), (79, 7))
    z.put("attack", 58, 3, 80, 12, every=3.0, max=1, lead="2-6", along=0.2, first=1.6)

    # ---- the gate further down is opened from the library
    z.put("post", 73, 14, "D")
    z.way((73, 17), (87, 17), (73, 17), (73, 22))
    z.put("gate", "blue1", 72, 22, 74, 22)
    z.put("button", "blue1", 87, 17, hold=6)
    z.wire("blue1", (87, 17), (73, 17), (73, 22))
    z.harps((82, 13), (83, 21))
    z.put("attack", 72, 13, 88, 24, every=3.4, max=1, lead="2-6", along=0.2, first=2)
    z.put("frame", 72, 15, 88, 21, 80, 17.5)

    # ---- the king's table: two buttons, one gate with two gems
    z.put("post", 73, 24, "D")
    z.way((68, 26), (67, 32), (86, 32), (86, 26), (91, 26))
    z.put("button", "green1", 67, 32, hold=8)
    z.put("button", "green1", 86, 32, hold=3.5)
    z.put("gate", "green1", 88, 25, 88, 27)
    z.wire("green1", (67, 32), (67, 25), (88, 25))
    z.wire("green1", (86, 32), (87, 32), (87, 27), (88, 27))
    z.harps((68, 28), (72, 32), (80, 32), (84, 29))
    z.put("frame", 66, 25, 87, 33, 75.7, 28)
    z.put("attack", 66, 25, 87, 33, every=2.3, max=2, lead="1-5", along=0.4, first=1.5)

    # ---- the round hall: the great door counts his notes
    z.put("post", 91, 26, "R")
    z.way((98, 17), (102, 12), (107, 13), (107, 21), (118, 17))
    z.harps((96, 30), (102, 28))
    z.put("attack", 91, 24, 105, 34, every=2.6, max=1, lead="2-6", along=0.2, first=1)
    z.put("frame", 89, 25, 105, 33, 99.5, 26)
    z.harps((102, 13), (99, 17), (103, 20), (106, 17), regrow=True)      # on one easy round about the wheel
    z.put("attack", 97, 10, 109, 24, every=0)
    z.put("sockets", DOOR, 111, 16, 111, 18)
    z.put("frame", 97, 11, 109, 23, 102.5, 17)
    decorate(z)
    return z


if __name__ == "__main__":
    z = build()
    z.save()
    print(z.preview())
