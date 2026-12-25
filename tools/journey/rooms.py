"""The riddles of the journey as text: one room, one screen, 33 x 15 cells.

A room file (tools/journey/rooms/<world>/<name>.txt):

    room: mill
    title: Samson's mill     (what the player reads at its door; "from:" where that is told,
    from: Judges 16:21        "he:" and "he-from:" the same in Hebrew)
    spears: 0.6              (how often Saul attacks here, 1 is the usual; may be left out)
    along: 1                 (the share of his throws along David's way, not across it: where
                              a spear is to ring something; may be left out)
    grid:
    <15 rows of 33 characters: # scenery, . path, ~ gap, and letters>
    legend:
    I in R                   (all cells of the way in; which way he comes)
    O out R                  (all cells of the way out)
    A button red1 hold=4
    g gate red1+red2         (as many equal letters as it is long; "not": the other way round;
                              "any": one source of every colour will do)
    S sheep + plate blue     (two things in one place)
    tower top                (the king walks all along the upper wall and throws down; also bottom, left, right,
                              or his own track: tower 23,2,23,12 L)
    dark                     (the whole room is dark)
    harp 27,10               (one more harp, on something else: the bed of the sea)
    ...
    idea: ...                (and any other text: for people)

What a letter can be: button C [hold=S], plate C, gate C [not] [any] [bare],
bridge C D [bare], sheep [patience=S] (how long it stays where he left it, 4.5 s if
not told), gong C [hold=S], rope C, sling, portal C, twin same|mirror
[D] [skin=NAME] [shield=1] (stones end at his shield, one cell to either side of him), sun hold=S, laps C n=N [line=x,y]
(line: the painted start line, the left edge of that column, on row y's side of the block; a walled block, which falls and is
floor then), wall C (path that is walled up until C is on), sea C hold=S
[close=S] (path under water; the first cell is the one next to the way in, or
first=x,y), star C, harp (always "h" as well), tower D [area=x0,y0,x1,y1] (the
king's track in the scenery; he throws in direction D at whoever is in the
area; with calm=1 always as calmly as at the start of the journey; with
skin=goliath felled=C it is the giant, whom a stone fells for good: then C is on), dark (path in the dark), floor (just path, to mark a place).
Buttons, plates, gongs and suns of one letter side by side are one big one.

    python3 rooms.py FILE...            tells what is wrong with it
    python3 rooms.py FILE --zone DIR    writes it as a little world of its own
                                        (DIR/room.txt and its pictures) for the checks and films
"""
import heapq
import math
import os
import sys

from worldlib import ASSETS, FLOOR, GAP, ROOT, SOLID, Zone

W, H = 33, 15
HERE = os.path.dirname(os.path.abspath(__file__))
COLORS = "red blue green yellow purple orange teal white".split()
DIRS = {"U": (0, -1), "R": (1, 0), "D": (0, 1), "L": (-1, 0)}
FLOORS = "button plate gate sheep sling portal twin sun wall laps sea star harp dark floor in out".split()
RECT = ("gate", "bridge", "laps", "wall", "tower", "button", "plate", "gong", "sun")
SIDES = {"top": ((2, 1, 30, 1), "D"), "bottom": ((2, 13, 30, 13), "U"), "left": ((1, 2, 1, 12), "R"), "right": ((31, 2, 31, 12), "L")}
SPEARS = 0.6


class Bad(Exception):
    pass


class Thing:
    def __init__(self, kind, args, opts, cells):
        self.kind, self.args, self.opts, self.cells = kind, args, opts, cells

    @property
    def rect(self):
        xs, ys = [c[0] for c in self.cells], [c[1] for c in self.cells]
        return min(xs), min(ys), max(xs), max(ys)

    @property
    def at(self):
        return self.cells[0]


class Room:
    def __init__(self, text, name="?"):
        self.name, self.spears, self.things, self.text = name, SPEARS, [], text
        self.head = {}
        lines = text.split("\n")
        part, rows, legend = None, [], []
        self.whole = []                 # what belongs to the whole room
        for line in lines:
            low = line.strip().lower()
            if low in ("grid:", "legend:"):
                part = low[:-1]
                continue
            if part == "grid":
                if len(rows) < H:
                    if line.strip() or rows:
                        rows.append(line.rstrip("\n"))
                    continue
                part = None
            if part == "legend":
                w = line.split()
                if w and len(w[0]) == 1 and len(w) > 1:
                    legend.append(w)
                    continue
                if w and (w[0] in ("dark", "harp") or w[0] == "tower" and len(w) > 1 and (w[1] in SIDES or w[1].count(",") == 3)):
                    self.whole.append(w)
                    continue
                if not w:
                    continue
                part = "text"
            if part is None and ":" in line and not rows:
                k, v = line.split(":", 1)
                self.head[k.strip().lower()] = v.strip()
        self.name = self.head.get("room", name)
        self.spears = float(self.head.get("spears", SPEARS))
        self.along = self.head.get("along")
        self.problems = []
        if len(rows) != H:
            raise Bad(f"{len(rows)} rows instead of {H}")
        for y, r in enumerate(rows):
            if len(r) != W:
                raise Bad(f"row {y} has {len(r)} characters instead of {W}: {r!r}")
        self.rows = rows
        kinds = {}
        for w in legend:
            if w[0] in kinds:
                raise Bad(f"the letter {w[0]} is there twice in the legend")
            both, one = [], []
            for a in w[1:] + ["+"]:
                if a != "+":
                    one.append(a)
                elif one:
                    both.append((one[0].lower(), [a for a in one[1:] if "=" not in a], dict(a.split("=", 1) for a in one[1:] if "=" in a)))
                    one = []
            kinds[w[0]] = both
        kinds.setdefault("h", [("harp", [], {})])
        self.kinds = kinds
        self._read()

    # ---------------------------------------------------------------- reading

    def _read(self):
        g = [[None] * W for _ in range(H)]
        cells = {}
        for y, r in enumerate(self.rows):
            for x, c in enumerate(r):
                if c in "#.~":
                    g[y][x] = {"#": SOLID, ".": FLOOR, "~": GAP}[c]
                    continue
                if c == " ":
                    g[y][x] = SOLID
                    continue
                if c not in self.kinds:
                    raise Bad(f"the letter {c} at {x},{y} is not in the legend")
                kind = self.kinds[c][0][0]
                g[y][x] = FLOOR if kind in FLOORS else GAP if kind == "bridge" else SOLID
                cells.setdefault(c, []).append((x, y))
        for w in self.whole:
            if w[0] == "dark":
                self.things.append(Thing("dark", [], {}, [(0, 0), (W - 1, H - 1)]))
            elif w[0] == "harp":
                self.things.append(Thing("harp", [], {}, [tuple(map(int, w[1].split(",")))]))
            else:
                (x0, y0, x1, y1), d = SIDES[w[1]] if w[1] in SIDES else (tuple(map(int, w[1].split(","))), w[2])
                self.things.append(Thing("tower", [d], dict(a.split("=", 1) for a in w[2:] if "=" in a), [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]))
        for c, kind, args, opts in [(c, *one) for c, both in self.kinds.items() for one in both]:
            if c not in cells:
                if c != "h":
                    self.problems.append(f"the letter {c} ({kind}) is not in the grid")
                continue
            if kind not in FLOORS + ["bridge", "gong", "rope", "laps", "tower"]:
                raise Bad(f"nobody knows what '{kind}' is ({c})")
            if kind in ("button", "plate", "gate", "bridge", "gong", "rope", "portal", "laps", "wall", "sea", "star"):
                if not args:
                    raise Bad(f"{kind} {c} has no colour")
                for a in args[0].split("+"):
                    if a.rstrip("0123456789") not in COLORS:
                        raise Bad(f"{a} is no colour ({c})")
            groups = self._groups(cells[c]) if kind in RECT else [cells[c]] if kind in ("in", "out", "sea", "dark", "floor") else [[q] for q in cells[c]]
            for q in groups:
                t = Thing(kind, args, opts, sorted(q, key=lambda p: (p[1], p[0])))
                if kind in RECT:
                    x0, y0, x1, y1 = t.rect
                    if (x1 - x0 + 1) * (y1 - y0 + 1) != len(q):
                        raise Bad(f"{kind} {c} is no rectangle")
                    if kind == "gate" and min(x1 - x0, y1 - y0) > 0:
                        raise Bad(f"gate {c} is more than one cell thick")
                if kind == "gong":
                    # what it hangs over may be water
                    around = [g[y + dy][x + dx] for x, y in t.cells for dx, dy in DIRS.values() if 0 <= x + dx < W and 0 <= y + dy < H]
                    if GAP in around and FLOOR not in around:
                        for x, y in t.cells:
                            g[y][x] = GAP
                self.things.append(t)
        self.g = g
        for k in ("in", "out"):
            if sum(t.kind == k for t in self.things) != 1:
                raise Bad(f"there has to be one way {k}")
        self.entry, self.exit = self._door("in"), self._door("out")

    @staticmethod
    def _groups(cells):
        left, out = set(cells), []
        while left:
            q = [left.pop()]
            one = list(q)
            while q:
                x, y = q.pop()
                for dx, dy in DIRS.values():
                    p = (x + dx, y + dy)
                    if p in left:
                        left.remove(p)
                        q.append(p)
                        one.append(p)
            out.append(one)
        return out

    def _door(self, which):
        """(x, y, direction) in the middle of the way in or out: inside the room, two cells from its edge, or at the edge."""
        t = next(t for t in self.things if t.kind == which)
        d = t.args[0].upper() if t.args else "R"
        dx, dy = DIRS[d]
        edge = [c for c in t.cells if (dx and c[0] == (0 if (dx > 0) == (which == "in") else W - 1)) or (dy and c[1] == (0 if (dy > 0) == (which == "in") else H - 1))]
        if not edge:
            raise Bad(f"the way {which} ({d}) does not touch the edge it has to cross")
        x, y = edge[(len(edge) - 1) // 2]
        if which == "in":
            for k in (2, 1):
                p = (x + k * dx, y + k * dy)
                if self.walkable(*p):
                    return p[0], p[1], d
        return x, y, d

    def walkable(self, x, y):
        return 0 <= x < W and 0 <= y < H and self.g[y][x] == FLOOR

    # ---------------------------------------------------------------- turning

    def flipped(self, how):
        """The room seen in a mirror: "h" left and right swapped, "v" up and down."""
        r = object.__new__(Room)
        r.__dict__.update(self.__dict__)
        fx = (lambda x: W - 1 - x) if "h" in how else (lambda x: x)
        fy = (lambda y: H - 1 - y) if "v" in how else (lambda y: y)
        turn = {"U": "D" if "v" in how else "U", "D": "U" if "v" in how else "D", "L": "R" if "h" in how else "L", "R": "L" if "h" in how else "R"}
        r.g = [[self.g[fy(y)][fx(x)] for x in range(W)] for y in range(H)]
        r.things = []
        for t in self.things:
            args = [turn[a.upper()] if a.upper() in turn and len(a) == 1 else a for a in t.args]
            opts = dict(t.opts)
            for k in ("first", "line", "area"):
                if k in opts:
                    n = list(map(int, opts[k].split(",")))
                    ps = [(fx(n[i]), fy(n[i + 1])) for i in range(0, len(n), 2)]
                    if k == "line" and "h" in how:
                        ps = [(ps[0][0] + 1, ps[0][1])]             # (it lies on the left edge of its column)
                    opts[k] = ",".join(map(str, ps[0] if k != "area" else
                                           (min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps))))
            r.things.append(Thing(t.kind, args, opts, sorted([(fx(x), fy(y)) for x, y in t.cells], key=lambda p: (p[1], p[0]))))
        r.entry = (fx(self.entry[0]), fy(self.entry[1]), turn[self.entry[2]])
        r.exit = (fx(self.exit[0]), fy(self.exit[1]), turn[self.exit[2]])
        return r

    # ------------------------------------------------------------------ wires

    def wires(self):
        """A line on the floor from every source to every thing it moves: along the walls, not across other things."""
        src, dst = {}, []
        for t in self.things:
            if t.kind in ("button", "plate", "gong", "rope", "star"):
                src.setdefault(t.args[0], []).append(t)
            if t.kind in ("gate", "bridge", "sea"):     # (everybody sees what falls)
                dst.append(t)
        full = {c for t in self.things if t.kind not in ("in", "out", "floor", "dark", "sea", "gate", "bridge") for c in t.cells}
        out = []
        used = {}
        for t in dst:
            names = t.args[0].split("+")
            gems = [n.rstrip("0123456789") for n in names]
            gems = [g for i, g in enumerate(gems) if g not in gems[:i]]
            for name in names:
                for s in src.get(name, []):
                    if s.kind == "star":
                        continue
                    ends = self._ends(t)
                    if t.kind == "gate" and len(gems) > 1:
                        # the post on either side shows the first and the last of its colours
                        post = sorted(ends)
                        g = gems.index(name.rstrip("0123456789"))
                        ends = {post[0]} if g == 0 else {post[-1]} if g == len(gems) - 1 else ends
                    # not through another gate: it would look as if the line switched that one
                    others = {c for o in dst if o is not t and o.kind != "sea" for c in list(o.cells) + (list(self._ends(o)) if o.kind == "gate" else [])} - ends
                    way = self._route(s.cells[len(s.cells) // 2], ends, full - set(s.cells) | others, used, name)
                    if way:
                        for c in way:
                            used.setdefault(c, set()).add(name)
                        pts = self._corners(way)
                        if t.kind == "sea":                 # up to the water's edge
                            x, y = way[-1]
                            pts += [(x + dx / 2, y + dy / 2) for dx, dy in DIRS.values() if (x + dx, y + dy) in t.cells][:1]
                        out.append((name, pts))
        return out

    def _ends(self, t):
        x0, y0, x1, y1 = t.rect
        if t.kind == "gate":
            # to the post on either side of it
            return {(x0, y0 - 1), (x0, y1 + 1)} if self._upright(t) else {(x0 - 1, y0), (x1 + 1, y0)}
        if t.kind == "bridge":
            dx, dy = DIRS[t.args[1].upper()]
            return {(x - dx, y - dy) for x, y in t.cells if (x - dx, y - dy) not in t.cells}
        # the sea: to the shore, on the side where it begins to part if that is told
        shore = {(x + dx, y + dy): (x, y) for x, y in t.cells for dx, dy in DIRS.values()
                 if (x + dx, y + dy) not in t.cells and 0 <= x + dx < W and 0 <= y + dy < H and self.g[y + dy][x + dx] == FLOOR}
        if "first" in t.opts:
            x, y = map(int, t.opts["first"].split(","))
            near = {c for c, s in shore.items() if s[0] == x or s[1] == y}
            return near or set(shore) or {(x, y)}
        return set(shore) or set(t.cells[:1])

    def _route(self, a, ends, full, used, name):
        def cost(x, y):
            if (x, y) in full and (x, y) != a:
                return 9
            k = self.g[y][x]
            wall = any(0 <= x + dx < W and 0 <= y + dy < H and self.g[y + dy][x + dx] == SOLID for dx, dy in DIRS.values())
            c = (1.0 if wall else 1.7) if k == FLOOR else 1.5 if k == SOLID else 3.0
            return c + (2.6 if used.get((x, y), set()) - {name} else -0.3 if (x, y) in used else 0)
        q, best, back = [(0, a, None)], {(a, None): 0}, {}
        while q:
            c, p, d = heapq.heappop(q)
            if best.get((p, d), 1e9) < c:
                continue
            if p in ends:
                way, k = [p], (p, d)
                while k in back:
                    k = back[k]
                    way.append(k[0])
                return way[::-1]
            for e, (dx, dy) in DIRS.items():
                x, y = p[0] + dx, p[1] + dy
                if not (0 <= x < W and 0 <= y < H):
                    continue
                n = c + cost(x, y) + (0.9 if d is not None and e != d else 0)
                if n < best.get(((x, y), e), 1e9):
                    best[((x, y), e)] = n
                    back[((x, y), e)] = (p, d)
                    heapq.heappush(q, (n, (x, y), e))
        return None

    @staticmethod
    def _corners(way):
        out = [way[0]]
        for a, b, c in zip(way, way[1:], way[2:]):
            if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1]):
                out.append(b)
        return out + [way[-1]]

    # -------------------------------------------------------------- into a zone

    def way(self, which, ox=0, oy=0):
        """The cells of the way "in" or "out" that lie at the room's edge, moved by (ox, oy)."""
        t = next(t for t in self.things if t.kind == which)
        d = DIRS[t.args[0].upper() if t.args else "R"]
        s = 1 if which == "out" else -1
        return [(x + ox, y + oy) for x, y in t.cells if not (0 <= x + s * d[0] < W and 0 <= y + s * d[1] < H)]

    def put(self, z, ox, oy, wires=True, carve=True, number=0):
        """Stamps the room into zone [z] with its upper left corner at (ox, oy): the ground and all things. With a
        [number] its colours get names of their own there (red1 is red31 in room 3)."""
        X, Y = (lambda x: x + ox), (lambda y: y + oy)
        words = lambda s: s.strip().replace(" ", "_").replace("=", "-")
        if carve:
            for y in range(H):
                for x in range(W):
                    if self.g[y][x] != SOLID:
                        z.g[Y(y), X(x)] = self.g[y][x]
        one = lambda a: a if not number else a.rstrip("0123456789") + str(number) + (a[len(a.rstrip("0123456789")):] or "0")
        name = lambda c: "+".join(one(a) for a in c.split("+"))
        for t in self.things:
            k, a, o = t.kind, t.args, dict(t.opts)
            x, y = t.at
            x0, y0, x1, y1 = t.rect
            r = (X(x0), Y(y0), X(x1), Y(y1))
            if k in ("button", "plate", "gong", "star"):
                z.put(k, name(a[0]), X(x), Y(y), **o, **({"to": f"{X(x1)},{Y(y1)}"} if len(t.cells) > 1 else {}))
            elif k == "rope":
                upright = self._hangs_upright(x, y)
                z.put(k, name(a[0]), X(x), Y(y), *(["v"] if upright else []))
            elif k in ("gate", "wall"):
                more = [w for w in a[1:] if w in ("not", "bare", "any")] + (["wall"] if k == "wall" else []) + (["v"] if self._upright(t) else ["h"])
                z.put("gate", name(a[0]), *r, *more)
            elif k == "bridge":
                z.put(k, name(a[0]), *r, a[1].upper(), *(["bare"] if "bare" in a else []))
            elif k in ("sling", "harp", "sheep"):
                z.put(k, X(x), Y(y), **o)
            elif k == "portal":
                z.put(k, a[0], X(x), Y(y))
            elif k == "twin":
                d = next((w.upper() for w in a if w.upper() in DIRS), "U")
                z.put(k, X(x), Y(y), d, "mirror" if "mirror" in a else "same", **o)
            elif k == "sun":
                z.put(k, X(x), Y(y), **o, **({"to": f"{X(x1)},{Y(y1)}"} if len(t.cells) > 1 else {}))
            elif k == "laps":
                if "line" in o:                     # the left edge of that column, seen in a mirror the right one of another
                    lx, ly = map(int, o["line"].split(","))
                    o["line"] = f"{X(lx) if X(1) > X(0) else X(lx) + 1},{Y(ly)}"
                z.put(k, name(a[0]), *r, **o)
                z.put("gate", name(a[0]), *r, "wall")
            elif k == "sea":
                first = tuple(map(int, o.pop("first").split(","))) if "first" in o else self._shore(t)
                z.put(k, name(a[0]), *r, X(first[0]), Y(first[1]), **o)
            elif k == "tower":
                ax0, ay0, ax1, ay1 = map(int, o["area"].split(",")) if "area" in o else (2, 2, W - 3, H - 3)
                z.put(k, *r, a[0].upper(), X(ax0), Y(ay0), X(ax1), Y(ay1), **{n: name(v) if n == "felled" else v for n, v in o.items() if n != "area"})
            elif k == "dark":
                z.put(k, *r)
        ex, ey, _ = self.exit
        px, py, d = self.entry
        z.put("room", self.name, X(0), Y(0), X(W - 1), Y(H - 1), X(px), Y(py), d, X(ex), Y(ey))
        z.put("attack", X(0), Y(0), X(W - 1), Y(H - 1), rate=self.spears, **({"along": self.along} if self.along else {}))
        if "title" in self.head:
            z.put("caption", self.name, *[words(self.head.get(h, "")) or "_" for h in ("title", "from", "he", "he-from")])
        if wires:
            for c, pts in self.wires():
                z.wire(name(c), *[(X(x), Y(y)) for x, y in pts])

    def _upright(self, t):
        """The gate stands across a way that goes left and right."""
        x0, y0, x1, y1 = t.rect
        if "v" in t.args or "h" in t.args:
            return "v" in t.args
        if (x0, y0) != (x1, y1):
            return y1 > y0
        solid = lambda x, y: not (0 <= x < W and 0 <= y < H) or self.g[y][x] == SOLID
        along = not solid(x0 - 1, y0) and not solid(x0 + 1, y0)
        up = not solid(x0, y0 - 1) and not solid(x0, y0 + 1)
        if along != up:
            return along
        return self.walkable(x0 - 1, y0) or self.walkable(x0 + 1, y0)

    def _hangs_upright(self, x, y):
        # a rope is seen across the way of what cuts it
        return any(self.walkable(x + s * k, y) for s in (-1, 1) for k in range(1, 12))

    def _shore(self, t):
        """The end of the path under water that is nearer to the way in."""
        dist = {self.entry[:2]: 0}
        q = [self.entry[:2]]
        gap = set(t.cells)
        while q:
            x, y = q.pop(0)
            for dx, dy in DIRS.values():
                p = (x + dx, y + dy)
                if p in gap:
                    return p
                if self.walkable(*p) and p not in dist:
                    dist[p] = 1
                    q.append(p)
        return t.cells[0]

    # ----------------------------------------------------------- what is wrong

    def check(self):
        bad = list(self.problems)
        doors = {c for t in self.things if t.kind in ("in", "out") for c in t.cells}
        for y in range(H):
            for x in range(W):
                if self.g[y][x] == FLOOR and self._reached(x, y) and not (2 <= x <= W - 3 and 2 <= y <= H - 3) and (x, y) not in doors:
                    # what continues a door straight on is all right
                    if not any(self._behind(x, y, t) for t in self.things if t.kind in ("in", "out")):
                        bad.append(f"path at {x},{y} lies in the rim (columns 2 to 30, rows 2 to 12 are the room's)")
        src = {}
        for t in self.things:
            if t.kind in ("button", "plate", "gong", "rope", "star", "laps"):
                src.setdefault(t.args[0], []).append(t)
            if "felled" in t.opts:
                src.setdefault(t.opts["felled"], []).append(t)
        need = set()
        for t in self.things:
            if t.kind in ("gate", "bridge", "sea", "wall"):
                for c in t.args[0].split("+"):
                    need.add(c)
                    if c not in src:
                        bad.append(f"nothing makes {c} go on")
            if t.kind == "bridge" and (len(t.args) < 2 or t.args[1].upper() not in DIRS):
                bad.append("a bridge needs a direction")
        for c in src:
            if c not in need and not any(t.kind == "laps" and t.args[0] == c for t in self.things):
                bad.append(f"{c} moves nothing")
        if self.spears > 0 and any(t.kind == "gong" for t in self.things) and any(t.kind == "sling" for t in self.things):
            bad.append("where a gong is meant for stones Saul must not throw (spears: 0), or he rings it")
        n = {}
        for t in self.things:
            if t.kind == "portal":
                n[t.args[0]] = n.get(t.args[0], 0) + 1
        for c, k in n.items():
            if k != 2:
                bad.append(f"{k} portals of the colour {c}")
        for t in self.things:
            if t.kind == "gate":
                x0, y0, x1, y1 = t.rect
                ends = [(x0, y0 - 1), (x0, y1 + 1)] if self._upright(t) else [(x0 - 1, y0), (x1 + 1, y0)]
                for x, y in ends:
                    if self.walkable(x, y) and self._reached(x, y):
                        bad.append(f"there is a way around the gate {t.args[0]} at {x},{y}")
        return bad

    def _reached(self, x, y):
        """David can come there (and not only a stone, or Jonathan)."""
        if not hasattr(self, "seen"):
            self.seen, q = {self.entry[:2]}, [self.entry[:2]]
            other = {}
            for t in self.things:
                if t.kind == "portal":
                    other.setdefault(t.args[0], []).append(t.at)
            while q:
                a, b = q.pop()
                near = [(a + dx, b + dy) for dx, dy in DIRS.values()] + [p for two in other.values() if (a, b) in two for p in two]
                for p in near:
                    if p not in self.seen and 0 <= p[0] < W and 0 <= p[1] < H and (self.g[p[1]][p[0]] == FLOOR or any(t.kind == "bridge" and p in t.cells for t in self.things)):
                        self.seen.add(p)
                        q.append(p)
        return (x, y) in self.seen

    def _behind(self, x, y, t):
        d = DIRS[t.args[0].upper() if t.args else "R"]
        return any((d[0] and cy == y and abs(cx - x) <= 2) or (d[1] and cx == x and abs(cy - y) <= 2) for cx, cy in t.cells)


def load(name):
    """A room by its path, or as world/name."""
    path = name if os.path.exists(name) else os.path.join(HERE, "rooms", name + ".txt")
    try:
        return Room(open(path, encoding="utf-8").read(), os.path.basename(path)[:-4])
    except Bad as e:
        raise Bad(f"{path}: {e}")


# ------------------------------------------------------- a world of its own

OX, OY = 4, 1


def alone(room):
    """The room as a small zone, with a few cells of path before it and after it."""
    z = Zone("room", room.name, room.name, 40, saul="bush boat")
    z.g = z.g[:17].copy()
    z.h = 17
    room.put(z, OX, OY)
    px, py, d = room.entry
    dx, dy = DIRS[d]
    t = next(t for t in room.things if t.kind == "in")
    for x, y in t.cells:
        for k in range(1, 6):
            a, b = x + OX - dx * k, y + OY - dy * k
            if 0 <= a < 40 and 0 <= b < 17 and not (OX <= a < OX + W and OY <= b < OY + H):
                z.g[b, a] = FLOOR
    ex, ey, d = room.exit
    dx, dy = DIRS[d]
    t = next(t for t in room.things if t.kind == "out")
    crown = (ex + OX, ey + OY)
    for x, y in t.cells:
        for k in range(1, 6):
            a, b = x + OX + dx * k, y + OY + dy * k
            if 0 <= a < 40 and 0 <= b < 17 and not (OX <= a < OX + W and OY <= b < OY + H):
                z.g[b, a] = FLOOR
                if (x, y) == (ex, ey):
                    crown = (a, b)
    z.put("lamp", px + OX, py + OY, room.entry[2])
    z.put("start", px + OX, py + OY, room.entry[2])
    z.put("crown", *crown)
    z.put("view", OX, OY, 0, 0, 39, 16)
    return z


def picture(z):
    """Plain grounds, to see a room before it is painted: two slices of 20 columns."""
    import numpy as np
    from PIL import Image
    c = 48
    up = lambda m: np.repeat(np.repeat(m, c, 0), c, 1)
    g = up(z.g)
    a = np.empty((*g.shape, 3), np.uint8)
    a[:] = (112, 152, 96)
    a[g == GAP] = (84, 150, 214)
    a[g == FLOOR] = (240, 228, 198)
    yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]]
    line = ((yy % c == 0) | (xx % c == 0)) & (g == FLOOR)
    a[line] = (226, 212, 178)
    for ax in (0, 1):
        for s in (1, -1):
            for k in range(1, 4):
                m = np.roll(g, s * k, ax)
                a[(g != FLOOR) & (m == FLOOR)] = (30, 30, 30)
    return [Image.fromarray(a[:, i * 20 * c:(i + 1) * 20 * c]) for i in range(z.w // 20)]


def write(room, folder):
    os.makedirs(folder, exist_ok=True)
    z = alone(room)
    with open(os.path.join(folder, "room.txt"), "w", encoding="utf-8") as f:
        f.write(z.text())
    for i, im in enumerate(picture(z)):
        im.save(os.path.join(folder, f"room_{i}.png"))
    with open(os.path.join(folder, "zones.txt"), "w") as f:
        f.write("room\n")
    for n in ("atlas.png", "atlas.txt"):
        p = os.path.join(folder, n)
        if not os.path.exists(p):
            os.symlink(os.path.join(ASSETS, n), p)


def main(argv):
    zone = argv[argv.index("--zone") + 1] if "--zone" in argv else None
    files = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] != "--zone")]
    ok = True
    for f in files:
        try:
            r = load(f)
        except Bad as e:
            print("BAD ", e)
            ok = False
            continue
        for b in r.check():
            print(f"BAD  {r.name}: {b}")
            ok = False
        if zone:
            write(r, zone)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
