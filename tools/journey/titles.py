"""titles.py   finds every room's title a place in the picture where it hides least.

    python3 tools/journey/titles.py [zone ...]

While the game waits in the door of a new room its title stands over the picture. Where nothing is told the game puts it above in the
middle, out of the way of floor and working things; but it knows nothing of what is painted. This looks at the painted slices: a place is
the better the less there is to be seen in it. It writes "at=X,Y" (the title's middle and its upper edge, in cells of the room's view) into
the caption lines of the assets' zone files. Run it last, after the zone and paint scripts (those write the zone files anew, without it)."""
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../app/src/main/assets/journey")
C, W, H = 48, 33, 15
LEFT, RIGHT = 8.4, 4.4                  # kept free in the upper corners: the count, and the buttons
BLANK = Image.new("RGBA", (1, 1))


def atlas():
    """The sheets by name, and where every sprite is: (x, y, w, h, sheet)."""
    a = {f[5:-4].lstrip("_"): Image.open(os.path.join(ASSETS, f)).convert("RGBA") for f in os.listdir(ASSETS) if re.fullmatch(r"atlas(_\w+)?\.png", f)}
    place = {}
    for l in open(os.path.join(ASSETS, "atlas.txt"), encoding="utf-8"):
        w = l.split()
        if len(w) >= 5:
            place[w[0]] = tuple(map(int, w[1:5])) + (w[5] if len(w) > 5 else "",)
    return a, place


def busy(im):
    """How much there is to be seen, cell quarter by cell quarter: how far the colours in it differ from each other."""
    a = np.asarray(im.convert("RGB"), np.float32)
    q = C // 4
    h, w = a.shape[0] // q, a.shape[1] // q
    b = a[:h * q, :w * q].reshape(h, q, w, q, 3).transpose(0, 2, 1, 3, 4).reshape(h, w, q * q, 3)
    return np.minimum(1, b.std(2).max(-1) / 45)


def zone(name, sheet, place):
    path = os.path.join(ASSETS, name + ".txt")
    text = open(path, encoding="utf-8").read()
    lines = text.split("\n")
    grid = text[text.index("\ngrid:\n") + 7:text.index("\nthings:")].split("\n")
    slices = sorted((f for f in os.listdir(ASSETS) if re.fullmatch(name + r"_\d+\.png", f)), key=lambda f: int(re.findall(r"\d+", f)[-1]))
    world = Image.new("RGB", (len(slices) * 20 * C, 36 * C))
    for i, f in enumerate(slices):
        world.paste(Image.open(os.path.join(ASSETS, f)).convert("RGB"), (i * 20 * C, 0))
    # what stands in it at first
    things = []
    for l in lines:
        w = l.split()
        if not w:
            continue
        if w[0] == "decor" and " on=" not in l and " sea=" not in l:
            p = place.get(w[1]) or place.get(w[1] + "0")
            if p:
                im = sheet[p[4]].crop((p[0], p[1], p[0] + p[2], p[1] + p[3]))
                world.paste(im, (int((float(w[2]) + 0.5) * C - p[2] / 2), int((float(w[3]) + 0.5) * C - p[3] / 2)), im)
        elif w[0] in ("gate", "button", "plate", "gong", "rope", "portal", "sling", "twin", "sheep", "sun", "star", "harp"):
            n = [int(float(v)) for v in re.findall(r"(?<=\s)-?\d+(?:\.\d+)?(?=\s|$)", l)]
            if len(n) >= 2:
                x0, y0 = n[:2]
                x1, y1 = n[2:4] if w[0] == "gate" and len(n) >= 4 else (x0, y0)
                things.append((x0 - (w[0] == "gate"), y0 - (w[0] == "gate"), x1 + (w[0] == "gate"), y1 + (w[0] == "gate")))
    views = [tuple(map(float, l.split()[1:3])) for l in lines if l.startswith("view ")]
    kings = [tuple(map(float, l.split()[1:5])) for l in lines if l.startswith("tower ")]
    rooms = {l.split()[1]: list(map(int, l.split()[2:6])) for l in lines if l.startswith("room ")}
    for i, l in enumerate(lines):
        w = l.split()
        if not w or w[0] != "caption" or w[1] not in rooms:
            continue
        x0, y0, x1, y1 = rooms[w[1]]
        # the view that shows the whole room
        vx, vy = min(views, key=lambda v: abs(v[0] + 0.5 - x0) + abs(v[1] + 0.5 - y0)) if views else (x0 - 0.5, y0 - 0.5)
        px, py = round((vx + 0.5) * C), round((vy + 0.5) * C)
        b = busy(world.crop((px, py, px + W * C, py + H * C)))
        cost = np.zeros((H * 4, W * 4))
        cost[:b.shape[0], :b.shape[1]] = b
        for y in range(H):
            for x in range(W):
                gx, gy = x + round(vx + 0.5), y + round(vy + 0.5)
                if 0 <= gy < 36 and 0 <= gx < len(grid[0]) and grid[gy][gx] == ".":
                    cost[y * 4:y * 4 + 4, x * 4:x * 4 + 4] += 0.35                # David's way, or a friend's
        for a in things:
            u0, v0, u1, v1 = a[0] - vx - 0.5, a[1] - vy - 0.5, a[2] - vx + 0.5, a[3] - vy + 0.5
            u0, v0, u1, v1 = [max(0, round(q * 4)) for q in (u0, v0, u1, v1)]
            cost[v0:v1, u0:u1] += 1.5
        for k in kings:
            u0, v0, u1, v1 = [round((q - o) * 4) for q, o in zip((k[0], k[1] - 1, k[2] + 1, k[3] + 1.5), (vx + 0.5, vy + 0.5) * 2)]
            cost[max(0, v0):max(0, v1), max(0, u0):max(0, u1)] += 1
        en, src = w[2].replace("_", " "), (w[3] if len(w) > 3 else "").replace("_", " ")
        he, hsrc = (w[4] if len(w) > 4 and "=" not in w[4] else ""), (w[5] if len(w) > 5 and "=" not in w[5] else "")
        half, less = max(len(en) * 0.27, len(he) * 0.24) + 0.35, max(len(src) * 0.15, len(hsrc) * 0.14) + 0.3
        best = None
        for top in (0, 0.25, 0.5, H - 2.25):                                     # along the upper edge, or the lower one
            edge = top < 1.6
            lo, hi = (LEFT if edge else 0.4) + max(half, less), W - (RIGHT if edge else 0.4) - max(half, less)
            for m in np.arange(lo, hi + 1e-6, 0.25):
                r = int(round(top * 4))
                a = cost[r:r + 5, max(0, int((m - half) * 4)):int((m + half) * 4) + 1].sum()
                a += cost[r + 5:r + 8, max(0, int((m - less) * 4)):int((m + less) * 4) + 1].sum()
                # above and in the middle, where one looks for it, unless another place is clearly better; below not where the thumbs lie
                a = a * (1 if edge else 1.5) + 0.6 * abs(m - W / 2) + top * 2 + (12 if not edge else 0) + (9 if not edge and abs(m - W / 2) > 7 else 0)
                if best is None or a < best[0] - 1e-6:
                    best = (a, m, top)
        lines[i] = re.sub(r" at=\S+", "", l) + f" at={best[1]:g},{best[2]:g}"
        print(f"  {name}/{w[1]:18s} {en:34s} at {best[1]:5.2f},{best[2]:5.2f}   hides {best[0]:.1f}")
    open(path, "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    sheet, place = atlas()
    for n in sys.argv[1:] or open(os.path.join(ASSETS, "zones.txt"), encoding="utf-8").read().split():
        zone(n, sheet, place)
