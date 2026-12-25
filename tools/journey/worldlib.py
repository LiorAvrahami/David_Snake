"""Building blocks for the journey's zones: carve a path, put things on it,
write the zone file the game reads (app/src/main/assets/journey/*.txt).

A zone is a grid of cells: scenery (solid), path (floor) and gap (water,
chasm, sky: spears fly over it, David cannot walk on it unless a bridge
spans it). The meaning of the things is in JourneyGame.kt."""
import math
import os

import numpy as np

SOLID, FLOOR, GAP = 0, 1, 2
H = 36                          # every zone is this high, they stand side by side
VIEW = (33, 15)                 # what is seen of the world at any time, on every screen (JourneySession.VIEW_W, VIEW_H)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(ROOT, "app", "src", "main", "assets", "journey")


def spline(pts, step=0.1):
    """Points along a smooth curve through [pts] (Catmull-Rom)."""
    p = [np.array(q, float) for q in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        n = max(2, int(np.linalg.norm(c - b) / step))
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                              + (3 * b - 3 * c + d - a) * t ** 3))
    out.append(p[-2])
    return np.array(out)


class Zone:
    def __init__(self, name, title_en, title_he, w, saul="plain -", wear=""):
        assert w % 20 == 0, "a zone is a whole number of 20 cell slices wide"
        self.name, self.title, self.w, self.h = name, f"{title_en}|{title_he}", w, H
        self.saul, self.wear = saul, wear
        self.g = np.zeros((H, w), dtype=np.uint8)
        self.things = []
        self.rooms = {}         # name -> (x, y, the Room as it stands there), see room()
        self.notes = {}         # anything the painter wants to know

    # ------------------------------------------------------------- carving

    def rect(self, x0, y0, x1, y1, t=FLOOR):
        self.g[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = t

    def ellipse(self, cx, cy, rx, ry, t=FLOOR):
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        self.g[((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1] = t

    def path(self, pts, width, t=FLOOR, over=None):
        """A winding path [width] cells wide through the points. With
        [over] only cells of that kind are changed."""
        c = spline(pts)
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        d = np.full((self.h, self.w), 1e9)
        for x, y in c[::2]:
            np.minimum(d, (xx - x) ** 2 + (yy - y) ** 2, out=d)
        m = d <= (width / 2) ** 2 + 1e-6
        if over is not None:
            m &= self.g == over
        self.g[m] = t
        return c

    def poly(self, pts, t=FLOOR):
        """A filled polygon (cell centres inside it)."""
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        inside = np.zeros((self.h, self.w), bool)
        n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            if y0 == y1:
                continue
            c = ((yy < y1) != (yy < y0)) & (xx < (x1 - x0) * (yy - y0) / (y1 - y0) + x0)
            inside ^= c
        self.g[inside] = t

    # -------------------------------------------------------------- things

    def put(self, kind, *args, **opts):
        words = [kind] + [str(a) for a in args] + [f"{k}={v}" for k, v in opts.items()]
        self.things.append(" ".join(words))

    def harps(self, *cells):
        for x, y in cells:
            assert self.g[y, x] == FLOOR, f"harp off the path at {x},{y}"
            self.put("harp", x, y)

    def wire(self, ch, *pts):
        self.put("wire", ch, *[f"{x},{y}" for x, y in pts])

    def view(self, left, top, *areas):
        """A place of the view: columns [left] .. left + 32 and rows [top] .. top + 14 are seen while David is in one of
        the areas (x0, y0, x1, y1). Where two views' areas overlap, it stays as it is until he leaves the first one's."""
        self.put("view", left, top, *[v for a in areas for v in a])

    def attack(self, x0, y0, x1, y1, rate, **opts):
        """How often Saul comes there, times the usual for this point of the journey. The last region put counts."""
        self.put("attack", x0, y0, x1, y1, rate=rate, **opts)

    def room(self, name, x, y, flip="", more=()):
        """Puts a riddle (rooms/<zone>/<name>.txt) with its upper left corner at (x, y): the ground, all things, its
        view, and the wires. [flip]: "h" left and right swapped, "v" up and down, or both. [more]: areas outside of it
        from which it is seen as well (the last cells of the way to it). Its colours get a number of their own, so
        that every room can use all of them. Returns the room as it stands there: r.entry and r.exit are (x, y,
        direction) in its own cells, r.way(which) the cells of the way in or out in the zone's."""
        import rooms as riddles
        r = riddles.load(f"{self.name}/{name}")
        bad = r.check()
        assert not bad, f"{name}: {bad}"
        r = r.flipped(flip) if flip else r
        r.put(self, x, y, number=len(self.rooms) + 1)
        self.rooms[name] = (x, y, r)
        self.view(x, y, (x, y, x + VIEW[0] - 1, y + VIEW[1] - 1), *more)
        return r

    # -------------------------------------------------------------- output

    def text(self):
        ch = {SOLID: " ", FLOOR: ".", GAP: "~"}
        rows = ["".join(ch[int(v)] for v in row) for row in self.g]
        return "\n".join([f"name: {self.name}", f"title: {self.title}", f"size: {self.w} {self.h}",
                          f"saul: {self.saul}", f"wear: {self.wear}", "grid:"]
                         + rows + ["things:"] + self.things) + "\n"

    def save(self):
        os.makedirs(ASSETS, exist_ok=True)
        with open(os.path.join(ASSETS, self.name + ".txt"), "w", encoding="utf-8") as f:
            f.write(self.text())

    def preview(self):
        """The grid with the things' letters on it, with rulers."""
        rows = [list(r) for r in self.text().split("grid:\n")[1].split("\nthings:")[0].split("\n")]
        mark = dict(button="B", plate="P", gate="|", sockets="#", bridge="=", sheep="S", gong="G", rope="R",
                    portal="O", star="*", lamp="L", harp="h", crown="K", start="@", sling="s", twin="J", sun="Q")
        for line in self.things:
            w = [a for a in line.split() if "=" not in a]
            if w[0] not in mark:
                continue
            n = [int(a) for a in w[1:] if a.lstrip("-").isdigit()]
            if w[0] == "sockets":
                n = n[1:]
            if w[0] in ("gate", "sockets", "bridge"):
                for y in range(n[1], n[3] + 1):
                    for x in range(n[0], n[2] + 1):
                        rows[y][x] = mark[w[0]]
            else:
                rows[n[1]][n[0]] = mark[w[0]]
        ruler = "   " + "".join(str(i // 10 % 10) if i % 10 == 0 else ("." if i % 5 else "5") for i in range(self.w))
        return "\n".join([ruler] + [f"{i:2d} " + "".join(r) for i, r in enumerate(rows)] + [ruler])
