"""The music room (the classic board) and the palace around it."""
from worldlib import Zone, FLOOR, SOLID


def build():
    z = Zone("palace", "The palace", "הארמון", 120)

    # the music room: the classic 21 x 13 board; its door has five sockets
    z.rect(6, 12, 26, 24)
    # what is seen before the door opens: the room with its walls, and the throne
    for y, x in ((0, 14), (1, 11), (2, 8.5), (4, 6), (6, 4), (9, 2), (12, 1), (16, 0)):      # its corners are round (pixels)
        z.put("room", *(round(v, 2) for v in (4.81 + x / 48, 10.81 + y / 48, 27.19 - x / 48, 25.19 - y / 48)))
    z.put("room", 14.4, 10.2, 17.6, 11)
    z.put("start", 16, 18, "U")
    z.put("sockets", 5, 27, 17, 27, 19)
    z.rect(27, 17, 27, 19)
    z.put("harproom", 7, 13, 25, 23)
    z.put("attack", 5, 11, 27, 25, every=2.6, max=1, lead="1-1", along=0.5, first=7)
    z.put("frame", 6, 12, 26, 24, 16.6, 18)

    # the first corridor: out, up, along
    z.rect(28, 17, 44, 19)
    z.rect(42, 5, 44, 19)
    z.rect(42, 5, 62, 7)
    z.put("lamp", 31, 18, "R")
    z.way((37, 18), (43, 12), (50, 6))
    z.harps((37, 18), (43, 13), (43, 9))
    z.put("attack", 36, 5, 49, 19, every=3.2, max=1, lead="2-6", along=0.15, first=1.5)

    # a button nobody can miss, and the gate it opens
    z.rect(49, 5, 51, 7, SOLID)
    z.rect(49, 6, 51, 6)
    z.put("button", "red1", 50, 6)
    z.put("gate", "red1", 56, 5, 56, 7)
    z.wire("red1", (50, 6), (56, 6))
    z.harps((59, 6))

    # down a long corridor; its gate is opened from the library on the right
    z.rect(60, 5, 62, 24)
    z.put("lamp", 61, 9, "D")
    z.way((61, 14), (72, 12), (61, 14))
    z.put("gate", "blue1", 60, 20, 62, 20)
    z.rect(63, 13, 65, 15)
    z.rect(66, 10, 74, 17)
    z.rect(70, 13, 70, 14, SOLID)
    z.put("button", "blue1", 72, 12)
    z.wire("blue1", (72, 12), (72, 16), (65, 16), (65, 14), (61, 14), (61, 20))
    z.harps((68, 11), (68, 16), (73, 16))
    z.put("attack", 60, 8, 62, 24, every=3.0, max=1, lead="2-6", along=0.2, first=2)

    # the hall of columns: two buttons, one gate with two gems
    z.rect(57, 24, 83, 33)
    for x in range(61, 82, 5):
        for y in (27, 30):
            z.rect(x, y, x, y, SOLID)
    z.put("lamp", 61, 23, "D")
    z.way((58, 32), (81, 25), (88, 29), (96, 24))
    z.put("button", "green1", 58, 32)
    z.put("button", "green1", 81, 25)
    z.rect(84, 28, 84, 30)
    z.put("gate", "green1", 84, 28, 84, 30)
    z.wire("green1", (58, 32), (58, 33), (83, 33), (83, 30))
    z.wire("green1", (81, 25), (83, 25), (83, 28))
    z.harps((63, 32), (69, 28), (74, 32), (78, 28))
    z.put("frame", 57, 25, 83, 33, 69.5, 28)
    z.put("attack", 57, 25, 83, 33, every=2.3, max=2, lead="1-5", along=0.4, first=1.5)

    # up to the main gate, which counts the notes he brings
    z.rect(85, 28, 97, 30)
    z.rect(95, 15, 97, 30)
    z.harps((91, 29), (96, 24))
    z.put("attack", 86, 16, 97, 30, every=2.8, max=1, lead="2-6", along=0.2, first=1)
    z.ellipse(102.5, 17, 6.4, 6.4)
    z.rect(102, 16, 103, 18, SOLID)         # the statue in the middle
    z.put("lamp", 98, 17, "R")
    z.way((103, 12), (107, 17), (103, 22), (99, 17), (103, 12), (107, 17), (103, 22), (99, 17), (118, 17))
    z.harps((103, 12), (103, 22), (107, 17), regrow=True)
    z.put("attack", 97, 10, 109, 24, every=0)
    z.rect(108, 16, 119, 18)
    z.put("sockets", 10, 111, 16, 111, 18)
    z.put("frame", 97, 11, 109, 23, 102.5, 17)

    return z


if __name__ == "__main__":
    z = build()
    z.save()
    print(z.preview())
