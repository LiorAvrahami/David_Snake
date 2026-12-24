#!/usr/bin/env python3
"""Reads an input-test file written by the game in debug mode
(Downloads/DavidSnake_InputLab_v*.txt) and reports, per arm:

  games      score, survival, death causes
  input      strokes, commands and their engine results per minute
  failures   flags (double taps) and what preceded them, silent strokes
             (a real swipe that fired nothing), blocked commands, deaths
             right after a silent or blocked input
  latency    finger down to first command
  replay     every recorded stroke through every recognizer (O, S, A):
             the active one must reproduce its own logged commands
             (parity), the others show what they would have done

Usage: python3 tools/lab_report.py FILE [--strokes] [--play N]"""
import json, math, os, re, statistics, sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recognizers as R

FLAG_WINDOW_MS = 1500     # a flag blames inputs this far back
SILENT_DP = 15.0          # a stroke this long that fired nothing is "silent"
DEATH_WINDOW_MS = 1000    # input this close before a death may have caused it
TURNED = {"turn", "queued", "step", "flush", "re-aim", "rotate", "now"}
BLOCKED = {"rev-block", "wall-block", "tail-block", "flush-tail-block"}
ARM_REC = {"O-ORIGINAL": "O", "O-PLUS": "P", "O-PLUS-28": "P28", "S-STEP": "S", "S-SCHED": "S", "S2-STEP": "S2", "O-HOLD-UTURN": "P", "O-HOLD-ALL": "P", "S2-FAST": "S2F"}
DIR = {c: i for i, c in enumerate(R.LETTER)}


def load(path):
    recs = []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                recs.append(json.loads(line))
            except json.JSONDecodeError as e:
                print(f"line {n}: unreadable ({e}); skipped", file=sys.stderr)
    return recs


def counts(k, deltas):
    """A logged count per sample, from the first one and the increases (a digit, or (n))."""
    out = []
    for m in re.finditer(r"\((\d+)\)|(\d)", deltas):
        k += int(m.group(1) or m.group(2))
        out.append(k)
    return out


class Stroke:
    def __init__(self, r):
        self.play = r["play"]
        self.t0 = r["t0"]
        self.end = r["end"]
        self.samples = []
        t = r["t0"]
        for p in r["pts"].split(";"):
            dt, x, y = p.split(",")
            t += int(dt)
            self.samples.append((t, int(x) / 10.0, int(y) / 10.0))
        self.ih = r.get("ih", "")
        # game ticks done when each sample was handled (v1.15+ recordings)
        self.tks = None
        if "tk0" in r and "tkd" in r:
            self.tks = counts(r["tk0"], r["tkd"])
            if len(self.tks) != len(self.samples):
                self.tks = None
        # display frames begun when each sample was handled (arms read every frame, v1.26+)
        self.frs = counts(r["fr0"], r["frd"]) if "frd" in r else None
        self.cmds = []          # logged cmd records within this stroke

    @property
    def t1(self):
        return self.samples[-1][0]

    @property
    def dur(self):
        return self.t1 - self.t0

    def length(self):
        (_, x0, y0), (_, x1, y1) = self.samples[0], self.samples[-1]
        return math.hypot(x1 - x0, y1 - y0)

    def path(self):
        s = self.samples
        return sum(math.hypot(s[i][1] - s[i - 1][1], s[i][2] - s[i - 1][2]) for i in range(1, len(s)))


class Play:
    def __init__(self, r):
        self.n = r["n"]
        self.arm = r["arm"]
        self.mode = r.get("mode")
        self.arm_n = r.get("arm_n")
        self.t = r["t"]
        self.wall = r.get("wall")
        self.end = None
        self.death = None
        self.aborted = False
        self.strokes, self.cmds, self.steps, self.flags, self.harps = [], [], [], [], []
        self.spears = []        # throws (v1.6+ recordings)
        self.model = None       # the input in full (v1.15+ recordings)
        self.marks = []         # the player's double taps (v1.20+ recordings)
        self.waits = []         # steps held up for a finger on its way (v1.26+)
        self.frames = None      # the display frames: {"ticks": a digit each, "t": first, "dt": ...} (v1.26+)
        self.start = r.get("start")   # debug head start: {"tail": "x,y;...", "ticks": n} (v1.21+)

    @property
    def rec(self):
        return ARM_REC.get(self.arm, "S")

    @property
    def trained(self):
        """Played with a trained model, which decides per tick or per display frame: tools/mlparity.py checks those."""
        r = self.model["spec"].get("recognizer", {}) if self.model else {}
        return "w_side" in r or "w1" in r

    def frame_at(self):
        """The time of every display frame (ms), or None."""
        if not self.frames:
            return None
        t, out = self.frames["t"], []
        for m in re.finditer(r"\((-?\d+)\)|(.)", self.frames["dt"]):
            t += int(m.group(1)) if m.group(1) else ord(m.group(2)) - 48
            out.append(t)
        return out

    @property
    def dur(self):
        return (self.end["dur_ms"] if self.end else
                (max([s.t1 for s in self.strokes] + [self.t]) - self.t))


def build(recs):
    session, plays = None, {}
    for r in recs:
        k = r.get("k")
        if k == "session":
            session = r
        elif k == "play":
            plays[r["n"]] = Play(r)
        elif k in ("play_end", "play_abort"):
            p = plays.get(r.get("n", r.get("play")))
            if p:
                if k == "play_end":
                    p.end = r
                else:
                    p.aborted = True
        else:
            p = plays.get(r.get("play"))
            if p is None:
                continue
            if k == "stroke":
                s = Stroke(r)
                s.no = len(p.strokes)       # the order they ended in
                p.strokes.append(s)
            elif k == "cmd":
                p.cmds.append(r)
            elif k == "step":
                p.steps.append(r)
            elif k == "flag":
                p.flags.append(r)
            elif k == "wait":
                p.waits.append(r)
            elif k == "frames":
                p.frames = r
            elif k == "harp":
                p.harps.append(r)
            elif k == "spear":
                p.spears.append(r)
            elif k == "model":
                p.model = r
            elif k == "death":
                p.death = r
            elif k == "mark":
                p.marks.append(r)
    # attach commands to strokes by time
    for p in plays.values():
        p.strokes.sort(key=lambda s: s.t0)
        for c in p.cmds:
            for s in p.strokes:
                if s.t0 <= c["t"] <= s.t1:
                    s.cmds.append(c)
                    break
    return session, [plays[k] for k in sorted(plays)]


def score_at(p, t):
    return sum(1 for h in p.harps if h["t"] <= t)


def replay_stroke(rec_name, p, s, use_logged_heading):
    """Replay one stroke. With use_logged_heading (parity), every sample is
    judged against the heading the game logged for it; otherwise the
    stroke's starting heading is used and each command is assumed taken."""
    rec = R.ALL[rec_name]()
    tail = score_at(p, s.t0) > 0
    if use_logged_heading and len(s.ih) == len(s.samples):
        g = R.Game(DIR.get(s.ih[0], 0), tail)
        out = []
        for k, (t, x, y) in enumerate(s.samples):
            g.heading = DIR.get(s.ih[k], g.heading)
            if k == 0:
                rec.down(t, x, y)
                continue
            last = k == len(s.samples) - 1 and s.end == "up"
            cmds = rec.up(t, x, y, g) if last else rec.move(t, x, y, g)
            for c in cmds:
                out.append((t, c[0], c[1]))
                g.heading = c[0]    # until the next sample's logged heading
        return out
    g = R.Game(DIR.get(s.ih[:1] or "U", 0), tail)
    samples = s.samples if s.end == "up" else s.samples + [s.samples[-1]]
    return R.replay(rec, samples, g)


def pct(a, b):
    return f"{100.0 * a / b:.0f}%" if b else "-"


def med(xs):
    return f"{statistics.median(xs):.0f}" if xs else "-"


def report(path, show_strokes=False, only_play=None):
    session, plays = build(load(path))
    if session:
        print(f"file: {os.path.basename(path)}  app {session.get('ver')}  "
              f"{session.get('device')}  sdk {session.get('sdk')}  started {session.get('wall')}")
    plays = [p for p in plays if only_play is None or p.n == only_play]
    by_arm = defaultdict(list)
    for p in plays:
        by_arm[p.arm].append(p)
    print(f"games: {len(plays)} ({sum(1 for p in plays if p.end)} finished, "
          f"{sum(1 for p in plays if p.aborted)} aborted)\n")

    parity_bad = 0
    parity_n = 0
    for arm in sorted(by_arm):
        ps = by_arm[arm]
        mins = sum(p.dur for p in ps) / 60000.0 or 1e-9
        strokes = [s for p in ps for s in p.strokes]
        cmds = [c for p in ps for c in p.cmds]
        res = Counter(c["res"] for c in cmds)
        kinds = Counter(c["kind"] for c in cmds)
        flags = [f for p in ps for f in p.flags]
        silent = [s for s in strokes if not s.cmds and s.length() >= SILENT_DP]
        lat = [s.cmds[0]["t"] - s.t0 for s in strokes if s.cmds]
        print(f"== {arm}  ({len(ps)} games, {mins:.1f} min)")
        print("  scores " + " ".join(str(p.end['score']) if p.end else '?' for p in ps) +
              "   survival s " + " ".join(f"{p.dur / 1000:.0f}" for p in ps) +
              "   deaths " + ", ".join(Counter(p.end["reason"] for p in ps if p.end).elements()))
        print(f"  strokes {len(strokes)} ({len(strokes) / mins:.0f}/min)  cmds {len(cmds)} "
              f"({len(cmds) / mins:.0f}/min)  kinds {dict(kinds)}")
        print(f"  results {dict(res)}  blocked {pct(sum(res[b] for b in BLOCKED), len(cmds))}")
        print(f"  first command after touch-down: median {med(lat)} ms")
        print(f"  silent strokes (>= {SILENT_DP:.0f}dp, no command) {len(silent)} "
              f"({pct(len(silent), len(strokes))} of strokes)   multi-command strokes "
              f"{sum(1 for s in strokes if len(s.cmds) > 1)}")
        if any(p.frames for p in ps):
            waits = Counter(w["why"] for p in ps for w in p.waits)
            early = sum(1 for c in cmds if c.get("for") == "harp")
            gaps = [b - a for p in ps for t in [p.frame_at() or []] for a, b in zip(t, t[1:])]
            print(f"  the game waited for the finger {sum(waits.values())} times {dict(waits)}, and {early} turns for the "
                  f"harp's line   display frames: median {med(gaps)} ms, over 40 ms {sum(g > 40 for g in gaps)} of {len(gaps)}")
        types = Counter(f.get("type", "?") for f in flags)
        print(f"  flags {len(flags)} ({len(flags) / mins:.1f}/min) {dict(types)}")
        for p in ps:
            for f in p.flags:
                lo = f["t"] - FLAG_WINDOW_MS
                near = [s for s in p.strokes if s.t1 >= lo and s.t0 <= f["t"]]
                desc = "; ".join(
                    f"{s.t0 - f['t']:+d}ms {s.length():.0f}dp/{s.dur}ms -> " +
                    (",".join(f"{c['kind']}:{c['dir']}:{c['res']}" for c in s.cmds) or "nothing")
                    for s in near) or "no stroke in window"
                pick = f.get("type", "?")
                if "turn_t" in f:
                    pick += f" turn {f['turn_from']}->{f['turn_dir']} {f['turn_t'] - f['t']:+d}ms"
                if "want" in f:
                    pick += f" wanted {f['want']}"
                print(f"    flag g{p.n} {f['phase']} [{pick}]: {desc}")
        for p in ps:
            if not p.end or not p.death:
                continue
            td = p.death["t"]
            near = [s for s in p.strokes if td - DEATH_WINDOW_MS <= s.t1 <= td + 50]
            bad = [s for s in near if not s.cmds or all(c["res"] not in TURNED for c in s.cmds)]
            if bad:
                print(f"    death g{p.n} ({p.end['reason']}) after silent/blocked input: " +
                      "; ".join(f"{s.t1 - td:+d}ms {s.length():.0f}dp -> " +
                                (",".join(c['res'] for c in s.cmds) or "nothing") for s in bad))
        # replay: parity of the active recognizer, and what the others do
        alt = Counter()
        for p in ps:
            for s in p.strokes if not p.trained else ():
                logged = [(c["t"], DIR[c["dir"]], c["kind"]) for c in s.cmds]
                dead = p.death["t"] if p.death else float("inf")
                mine = [m for m in replay_stroke(p.rec, p, s, True) if m[0] < dead]
                parity_n += 1
                # directions must match; times may shift a sample, since
                # positions are logged rounded to 0.1dp
                # a U-turn's side may differ: the replay does not know the
                # board's free room the game used to pick it
                def norm(cs):
                    return [("u" if k == "uturn" and i + 1 < len(cs) and cs[i + 1][2] == "uturn"
                             and cs[i + 1][0] == t else d) for i, (t, d, k) in enumerate(cs)]
                if norm(mine) != norm(logged):
                    parity_bad += 1
                    if parity_bad <= 5:
                        print(f"    PARITY g{p.n} stroke@{s.t0}: logged {logged} replay {mine}")
                for name in ("O", "P", "P28", "S", "S2", "A"):
                    n = len(replay_stroke(name, p, s, False))
                    alt[(name, "fires")] += n
                    alt[(name, "silent-fires")] += 1 if (s in silent and n) else 0
        if alt:
            print("  replay over these strokes (commands / silent strokes it would have fired on): " +
                  "  ".join(f"{n} {alt[(n, 'fires')]}/{alt[(n, 'silent-fires')]}" for n in ("O", "P", "P28", "S", "S2", "A")))
        if show_strokes:
            for p in ps:
                for s in p.strokes:
                    print(f"    g{p.n} {s.t0 - p.t:>7}ms {s.length():5.0f}dp {s.dur:4}ms "
                          f"{s.end:6} ih={s.ih[:1]} -> " +
                          (",".join(f"{c['kind']}:{c['dir']}:{c['res']}" for c in s.cmds) or "-"))
        print()
    if parity_n:
        print(f"parity (active recognizer re-run on its own strokes): {parity_n - parity_bad}/{parity_n} identical")
    if any(p.trained for p in plays):
        print("games played with a trained model: check them with python3 tools/mlparity.py FILE")
    return parity_bad


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    play = None
    if "--play" in sys.argv:
        play = int(sys.argv[sys.argv.index("--play") + 1])
        args = [a for a in args if a != str(play)]
    if not args:
        print(__doc__)
        sys.exit(2)
    sys.exit(1 if report(args[0], "--strokes" in sys.argv, play) else 0)
