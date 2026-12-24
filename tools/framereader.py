"""How arms read on every display frame (MNW1-F, v1.26 on) read the finger and
make their turns: the Python twin of LearnedRecognizer with a Reading
(Recognizers.kt) and of the per-frame half of InputSession (frame, early,
help). README, "Reading the finger every frame", says why.

  Reader        the trained model asked on every frame, with the rules around
                its answers
  Hand          the reader, the turn it holds, and the game's forgiveness
  FrameInputs   a Hand reading the recorded finger in a scoring window
                (tools/windowsim.py), for tools/compare_models.py
  check_play    a game recorded with such an arm, recomputed frame by frame
                from its finger samples alone (tools/mlparity.py)

Recordings up to v1.25 don't say when a display frame came, but the finger
samples do: on every frame Android hands over the samples that are 5 ms old or
more and adds one of its own, interpolated to exactly 5 ms before the frame.
frame_times finds those."""
import bisect, math, os, sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enginesim as E
import recognizers as R
import simlearn as L
import windowsim as WS

# Reading's defaults (Recognizers.kt)
READING = {"settle": 8.0, "settle_ms": 100, "lean_dp": 20.0, "blink_ms": 55, "blink_dp": 60.0,
           "stub_ms": 120, "stub_near_dp": 45.0, "stub_dp": 40.0}
LEAN_FROM, LEAN_TO = 0.36397023426620234, 1.7320508075688772        # tan 20, tan 60 degrees
# InputSession's constants
APART_MS = 45
FORGIVING = {"early_ticks": 1, "late_ticks": 2, "save_ticks": 3, "spear_ticks": 1, "stir_dp": 3.0, "stir_ms": 40}
FRAME_MS = 50 / 3.0


class Touch:
    """A touch as the reader sees it (one that goes on with a broken one is the same)."""
    __slots__ = ("ts", "xs", "ys", "lt", "fresh")

    def __init__(self, t, x, y):
        self.ts, self.xs, self.ys, self.lt, self.fresh = [t], [x], [y], 0, True

    def add(self, t, x, y):
        self.ts.append(t)
        self.xs.append(x)
        self.ys.append(y)
        self.fresh = True


class Reader:
    """LearnedRecognizer with a Reading."""

    def __init__(self, pol, reading=None):
        self.pol, self.r = pol, dict(READING, **(reading or {}))
        self.cur = self.lifted = None
        self.ended = deque()
        self.asked = None               # (touch, sample, heading) of the last answer that turned

    def down(self, t, x, y):
        if self.cur and self.cur.fresh:
            self.ended.append(self.cur)
        s, self.lifted = self.lifted, None
        if s and self.goes_on(s, t, x, y):
            if s in self.ended:
                self.ended.remove(s)
            s.add(t, x, y)
            self.cur = s
        else:
            self.cur = Touch(t, x, y)

    def goes_on(self, s, t, x, y):
        r = self.r
        gap, dx, dy = t - s.ts[-1], x - s.xs[-1], y - s.ys[-1]
        away = dx * dx + dy * dy
        if gap < 0:
            return False
        if gap <= r["blink_ms"] and away <= r["blink_dp"] * r["blink_dp"]:
            return True
        if gap > r["stub_ms"] or away > r["stub_near_dp"] * r["stub_near_dp"] or s.lt > 0:
            return False
        sx, sy = s.xs[-1] - s.xs[0], s.ys[-1] - s.ys[0]
        return sx * sx + sy * sy < r["stub_dp"] * r["stub_dp"]

    def move(self, t, x, y):
        if self.cur:
            self.cur.add(t, x, y)

    def up(self, t, x, y):
        if self.cur:
            self.cur.add(t, x, y)
            self.ended.append(self.cur)
        self.lifted, self.cur = self.cur, None

    def ask(self, h, room):
        """One frame: the direction to turn to, or None. room(d): free cells ahead in d."""
        s = self.ended.popleft() if self.ended else self.cur
        if s is None or not s.fresh:
            return None
        s.fresh = False
        r, k = self.r, len(s.ts) - 1
        since = s.ts[k] - s.ts[s.lt]
        margin = r["settle"] * (1.0 - since / r["settle_ms"]) if s.lt > 0 and since < r["settle_ms"] else 0.0
        sc = self.pol.scores(L.features(s.ts, s.xs, s.ys, k, s.lt, h, self.pol.layout.speed))
        a, best = 0, margin
        for i in (1, 2):
            if sc[i] > best:
                a, best = i, sc[i]
        fx, fy = R.VEC[h]
        right, left = (h + 1) % 4, (h + 3) % 4
        if a == 0 and s.lt == 0:                                    # the side step
            dx, dy = s.xs[k] - s.xs[0], s.ys[k] - s.ys[0]
            fwd, side = dx * fx + dy * fy, dy * fx - dx * fy
            if dx * dx + dy * dy >= r["lean_dp"] * r["lean_dp"] and LEAN_FROM * fwd <= abs(side) <= LEAN_TO * fwd \
                    and room(right if side > 0 else left) > 0:
                a = 1 if side > 0 else 2
        if a == 1 and room(right) == 0 or a == 2 and room(left) == 0:
            j = bisect.bisect_left(s.ts, s.ts[k] - 160)             # no way there: a U-turn the other way round, or nothing
            dx, dy = s.xs[k] - s.xs[j], s.ys[k] - s.ys[j]
            back, side = -(dx * fx + dy * fy), dy * fx - dx * fy
            a = 3 - a if back > 0 and abs(side) <= LEAN_TO * back and room(left if a == 1 else right) > 0 else 0
        if a == 0:
            return None
        self.asked = (s, k, h)
        return right if a == 1 else left

    @property
    def t(self):
        """The sample the last turn was read on."""
        return self.asked[0].ts[self.asked[1]]

    def taken(self, heading):
        """The turn counts as made, David's heading being `heading` now."""
        s, k, h = self.asked
        if heading != h:
            s.lt = k


def harp_side(sim, ahead):
    """GameEngine.harpSide: where the harp lies once David is `ahead` cells further on, or -1."""
    if not sim.harp:
        return -1
    fx, fy = E.DX[sim.hd], E.DY[sim.hd]
    dx, dy = sim.harp[0] - sim.hx, sim.harp[1] - sim.hy
    side = dy * fx - dx * fy
    if dx * fx + dy * fy != ahead or side == 0:
        return -1
    return (sim.hd + (1 if side > 0 else 3)) % 4


def spear_reaches(sim, x, y, t0, t1):
    for sx, sy, d in sim.spears:
        n = (sy - y, x - sx, y - sy, sx - x)[d]
        if t0 <= n <= t1 and (sx == x if d in (E.UP, E.DOWN) else sy == y):
            return True
    return False


def free(sim, n, d=0, side=0):
    x = sim.hx + E.DX[sim.hd] * n + E.DX[d] * side
    y = sim.hy + E.DY[sim.hd] * n + E.DY[d] * side
    return E.inb(x, y) and (x, y) not in sim.tails


def doomed(sim):
    if sim.lost or sim.key or sim.counter > 0:
        return False
    x, y = sim.hx + E.DX[sim.hd], sim.hy + E.DY[sim.hd]
    return (x, y) in sim.tails if E.inb(x, y) else sim.counter <= E.GRACE


def speared(sim):
    """GameEngine.speared: the next tick brings David and a spear together if nothing changes."""
    x, y = sim.hx, sim.hy
    if (sim.key or sim.counter <= 0) and E.inb(x + E.DX[sim.hd], y + E.DY[sim.hd]):
        x, y = x + E.DX[sim.hd], y + E.DY[sim.hd]
    return any((sx, sy) == (x, y) or (sx + E.DX[d], sy + E.DY[d]) == (x, y) for sx, sy, d in sim.spears)


class Hand:
    """The per-frame half of InputSession. Feed it the finger (sample), call
    frame at every display frame and due just before every game tick, make the
    turns they return (sim.swipe, then made), and call ticked after the tick.
    k counts the game ticks done."""

    def __init__(self, pol, reading=None, forgiving=True, rules=None):
        self.reader = Reader(pol, reading)
        self.rules = dict(FORGIVING, **(rules or {})) if forgiving is True else forgiving or None
        self.held = None                # (direction, sample time, ticks done, his steps then, waits for the harp's line)
        self.steps, self.step_at, self.turn_k, self.waited, self.rested = 0, -1e18, -1, 0, 0
        self.vsync = 0
        self.trail, self.is_down, self.k0, self.news = [], False, 0, 0

    def sample(self, k, t, x, y, first, up, gone=False):
        """A finger sample, handled when k ticks were done; gone: the touch was canceled after it."""
        if first:
            self.trail, self.is_down, self.k0 = [(t, x, y)], True, k
            self.reader.down(t, x, y)
        else:
            self.trail.append((t, x, y))
            (self.reader.up if up else self.reader.move)(t, x, y)
        self.news = k
        if up or gone:
            self.is_down = False

    def heading(self, sim):
        return self.held[0] if self.held else sim.heading

    def frame(self, k, sim, vsync):
        """A display frame: (direction, sample time, for the harp) of a turn to make now, or None."""
        self.vsync = vsync
        if self.held is None:
            d = self.reader.ask(sim.heading, sim.room)
            if d is None:
                return None
            self.held = (d, self.reader.t, k, self.steps, bool(self.rules) and self.early(sim, d))
            self.reader.taken(d)
        return self.release(k) if vsync - self.step_at >= APART_MS else None

    def release(self, k):
        if self.held is None or self.turn_k == k:
            return None
        d, t, k0, steps, harp = self.held
        if harp and self.steps == steps and k - k0 <= self.rules["early_ticks"]:
            return None
        self.held = None
        return d, t, harp

    def early(self, sim, d):
        n = sim.counter
        return 0 <= n < self.rules["early_ticks"] and harp_side(sim, 1) == d and free(sim, 1) and free(sim, 1, d, 1) \
            and not spear_reaches(sim, sim.hx, sim.hy, 0, n + 1) \
            and not spear_reaches(sim, sim.hx + E.DX[sim.hd], sim.hy + E.DY[sim.hd], n, n + 3)

    def due(self, k):
        """Just before a tick: a held turn that only kept its distance from a step."""
        return self.release(k)

    def help(self, k, sim):
        """Just before a tick, after due: why the step in it, or the whole tick, waits, or None (the caller sees to it,
        see enginesim.HELP)."""
        ru = self.rules
        if not ru or self.held or not self.is_down or k - self.news > 1:
            return None
        ts = self.trail
        j = len(ts) - 1
        while j > 0 and ts[-1][0] - ts[j - 1][0] <= ru["stir_ms"]:
            j -= 1
        dx, dy = round(10 * ts[-1][1]) - round(10 * ts[j][1]), round(10 * ts[-1][2]) - round(10 * ts[j][2])
        stir = round(10 * ru["stir_dp"])
        far = dx * dx + dy * dy >= stir * stir
        way = (E.RIGHT if dx > 0 else E.LEFT) if abs(dx) > abs(dy) else (E.DOWN if dy > 0 else E.UP)
        if doomed(sim):
            why = "save" if self.waited < ru["save_ticks"] and (far and way != sim.hd or k - self.k0 <= 1) else None
        elif speared(sim):
            why = "spear" if self.rested < ru["spear_ticks"] and (far and way != sim.hd or k - self.k0 <= 1) else None
        else:
            why = "harp" if sim.counter <= 0 and self.waited < ru["late_ticks"] and far and harp_side(sim, 0) == way \
                and free(sim, 1) and free(sim, 0, way, 1) and not spear_reaches(sim, sim.hx, sim.hy, 0, 3) else None
        if why == "spear":
            self.rested += 1
        elif why:
            self.waited += 1
        return why

    def stepped(self, k, by_turn):
        """David moved: by a turn between two ticks, or in tick k."""
        self.steps += 1
        self.step_at = self.vsync
        self.waited = self.rested = 0
        if by_turn:
            self.turn_k = k


# ---------------------------------------------------------------- frames of recordings before v1.26

SCAN_MS = 25 / 3.0              # the touch sensor's scan interval
GRID_DP = 1 / 4.48              # its x grid (4096 steps over 2400 px at 2.625 px a dp)


def added(samples, lifted):
    """Which samples Android added ('S') and which the sensor saw ('R'): the seen ones keep to the sensor's beat and its x
    grid, and an added one follows a seen one (the likeliest labels, by dynamic programming)."""
    n = len(samples)
    t = [s[0] for s in samples]
    off = [abs(s[1] / GRID_DP - round(s[1] / GRID_DP)) * GRID_DP > 0.051 for s in samples]
    hist = [{("-", "R"): (0.0, None)}]
    for i in range(1, n):
        cur = {}
        end = i == n - 1 and lifted
        for (a, b), (c, _) in hist[-1].items():
            for z in "RS":
                if z == "S" and (b == "S" or end):
                    continue
                d = t[i] - t[i - 1]
                if z == "R":
                    dr = t[i] - t[i - 1 if b == "R" else i - 2]
                    e = abs(dr - max(1, round(dr / SCAN_MS)) * SCAN_MS)
                    cost = (0.0 if e <= 1.0 else 2.0 * (e - 1.0)) + (20.0 if dr < 6 else 0.0) + (6.0 if off[i] and not end else 0.0)
                else:
                    cost = 0.5 + (20.0 if d > 9 else 0.0) + (4.0 if d >= 8 else 0.0) + (0.0 if off[i] else 0.8)
                if (b, z) not in cur or c + cost < cur[(b, z)][0]:
                    cur[(b, z)] = (c + cost, (a, b))
        hist.append(cur)
    s = min(hist[-1], key=lambda q: hist[-1][q][0])
    out = ["R"] * n
    for i in range(n - 1, 0, -1):
        out[i] = s[1]
        s = hist[i][s][1]
    return out


def frame_times(stroke):
    """The time of the display frame that read each sample of a stroke."""
    sm, lifted = stroke.samples, stroke.end == "up"
    z = added(sm, lifted)
    ix = [i for i, c in enumerate(z) if c == "S"]
    ft = [sm[i][0] + 5.0 for i in ix]

    def after(t):                       # the first frame at or after t, counted from the nearest one known
        if not ft:
            return t
        k = bisect.bisect_left(ft, t)
        c = min((ft[a] for a in (k - 1, k) if 0 <= a < len(ft)), key=lambda a: abs(a - t))
        return c + math.ceil((t - c) / FRAME_MS - 0.06) * FRAME_MS
    out = []
    for i, (t, _, _) in enumerate(sm):
        k = bisect.bisect_left(ix, i)
        if i == 0 or i == len(sm) - 1 and lifted:
            out.append(after(t))        # landing and lift are handed over at once: the next frame reads them
        elif k < len(ix) and ft[k] - t < 23:
            out.append(ft[k])
        else:
            out.append(after(t + 4.4))
    for i in range(1, len(out)):
        out[i] = max(out[i], out[i - 1])
    return out


def frames_of(p, samples):
    """Per sample of WS.samples_of(p), the time of the frame that read it (recorded from v1.26 on, else rebuilt)."""
    at = p.frame_at()
    by = {}
    for s in p.strokes:
        if at and s.frs is not None:
            fs = [at[f] if f < len(at) else at[-1] + (f - len(at) + 1) * FRAME_MS for f in s.frs]
        else:
            fs = frame_times(s)
        for i, f in enumerate(fs):
            by[(s.t0, i)] = f
    out, t0, i = [], None, 0
    for t, _, _, first, _, _ in samples:
        if first:
            t0, i = t, 0
        out.append(by.get((t0, i), t + 5.0))
        i += 1
    return out


# ---------------------------------------------------------------- in scoring windows

class FrameInputs(WS.Inputs):
    """A Hand reading the recorded finger in a window. frames: per sample, the time of the frame that read it."""
    now = True                          # run the window with STEP_NOW: a turn's step at once

    def __init__(self, t0, pol, samples, slots, i0, stroke, frames, reading=None, forgiving=True, rules=None):
        super().__init__(t0)
        self.hand = Hand(pol, reading, forgiving, rules)
        self.samples, self.slots, self.i, self.frames = samples, slots, i0, frames
        self.pos = None
        if stroke:
            s = Touch(stroke[0][0], stroke[1][0], stroke[2][0])
            s.ts, s.xs, s.ys, s.lt, s.fresh = list(stroke[0]), list(stroke[1]), list(stroke[2]), stroke[3], False
            self.hand.reader.cur = s
            self.hand.trail = list(zip(s.ts, s.xs, s.ys))
            self.hand.is_down = True
            self.hand.k0 = -99

    def turn(self, k, sim, c):
        """Makes the turn c, as the window's loop does with what slot yields."""
        d, t, _ = c
        if self.finishing(t):
            self.done = True
        pos = (sim.hx, sim.hy)
        yield t, [(d, False)]
        if (sim.hx, sim.hy) != pos:
            self.hand.stepped(k, True)
            self.pos = (sim.hx, sim.hy)

    def slot(self, k, sim):
        hd, sm = self.hand, self.samples
        if self.pos is not None and (sim.hx, sim.hy) != self.pos:
            hd.stepped(k, False)                                    # the tick before took him on
        self.pos = (sim.hx, sim.hy)
        hd.vsync = max(hd.vsync, sm[self.i - 1][0] if self.i else 0)
        while self.i < len(sm) and self.slots[self.i] <= k and not self.done:
            f = self.frames[self.i]
            n = self.i
            while self.i < len(sm) and self.slots[self.i] <= k and self.frames[self.i] <= f + 1:
                t, x, y, first, last, up = sm[self.i][:6]
                if not self.allow(t):
                    break
                hd.sample(k, t, x, y, first, up, last and not up)
                self.i += 1
            if self.i == n:                                         # the window's input is over (or may go on after a step)
                break
            c = hd.frame(k, sim, f)
            if c:
                yield from self.turn(k, sim, c)
        if self.i < len(sm) and self.slots[self.i] <= k and not self.allow(sm[self.i][0]):
            self.done = self.done or hd.held is None and not (hd.reader.ended or hd.reader.cur and hd.reader.cur.fresh)
        c = hd.due(k)
        if c:
            yield from self.turn(k, sim, c)
        why = hd.help(k, sim) if not self.done and not sim.lost else None
        if why:
            yield sm[self.i - 1][0] if self.i else 0, [(E.HELP[why], False)]


# ---------------------------------------------------------------- parity with a recorded game

def check_play(p, pol, spec):
    """Recomputes a game of an arm read every frame from its finger samples, frames and board alone, and compares every
    turn (direction, sample, tick, frame, what it waited for) and every wait with the logged ones.
    Returns (turns and waits, identical, [mismatches])."""
    rules = {k: spec["arm_spec"][k] for k in FORGIVING} if spec["arm_spec"].get("forgiving") else None
    hand = Hand(pol, spec.get("reading"), rules or False)
    todo = []
    for s in sorted(p.strokes, key=lambda s: s.no):
        n = len(s.samples)
        if s.t0 < p.t:
            continue                        # landed before the game started
        if s.frs is None or s.tks is None:
            raise ValueError("a stroke without frame counts")
        for i, (t, x, y) in enumerate(s.samples):
            todo.append((s.frs[i], s.tks[i], t, x, y, i == 0, i == n - 1 and s.end == "up",
                         i == n - 1 and s.end == "cancel"))
    at, ticks = p.frame_at(), [int(c) for c in p.frames["ticks"]]
    sim = E.start_sim(p)
    sim.waits, sim.rests = {}, ()
    mine, i, k = [], 0, 0

    def make(c, f):
        if c is None:
            return
        d, t, harp = c
        pos = (sim.hx, sim.hy)
        res = sim.swipe(d)
        mine.append(("turn", E.LET[d], t, k, f + 1, "harp" if harp else None, res))
        if (sim.hx, sim.hy) != pos:
            hand.stepped(k, True)
    for f, n in enumerate(ticks):
        while i < len(todo) and todo[i][0] <= f:
            _, tk, t, x, y, first, up, gone = todo[i]
            hand.sample(tk, t, x, y, first, up, gone)
            i += 1
        make(hand.frame(k, sim, at[f]), f)
        for _ in range(n):
            make(hand.due(k), f)
            why = hand.help(k, sim)
            if why:
                mine.append(("wait", why, k))
                sim.swipe(E.HELP[why])
            pos = (sim.hx, sim.hy)
            sim.tick()
            k += 1
            if sim.lost:
                break
            if (sim.hx, sim.hy) != pos:
                hand.stepped(k, False)
        if sim.lost:
            break
    logged = [(c["tk"], 0, ("turn", c["dir"], c["t"], c["tk"], c["fr"], c.get("for"), c["res"])) for c in p.cmds]
    logged += [(w["tk"], 1, ("wait", w["why"], w["tk"])) for w in p.waits]
    logged = [a for _, _, a in sorted(logged, key=lambda a: a[:2])]
    same = 0
    bad = []
    for a, b in zip(mine, logged):
        if a != b:
            bad.append(f"g{p.n}: twin {a}, game logged {b}")
            break
        same += 1
    if not bad and len(mine) != len(logged):
        bad.append(f"g{p.n}: twin has {len(mine)} turns and waits, the game {len(logged)}: "
                   f"{(mine + logged)[same] if len(mine) > len(logged) else logged[same]}")
    return max(len(mine), len(logged)), same, bad
