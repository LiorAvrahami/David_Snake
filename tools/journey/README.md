# Building the journey

David's escape is one long strip of five zones, left to right:

    palace 120 | gardens 120 | desert 120 | sea 100 | sky 120        (columns; all are 36 rows high)

The game itself is Kotlin without Android in it
(`app/src/main/java/com/davidsnake/game/journey/`), so the same code runs in
the app, in the browser demo (`web/`) and in the desktop checks (`check/`).
A zone is data: a text file and background pictures in
`app/src/main/assets/journey/`, both written by Python scripts here.

| file | what |
|---|---|
| `zone_X.py` | the zone's shape and things → `X.txt` |
| `paint_X.py` | its scenery → `X_0.png`, `X_1.png`, … (20 columns each) |
| `art_X.py` | sprites only this zone uses (optional) → into `atlas.png` |
| `worldlib.py`, `paint.py`, `sprites.py` | shared tools |
| `check.sh`, `film.js`, `build_web.py` | checks, pictures of a run, the browser build |

After a change: `python3 zone_X.py` (prints a map with rulers), `python3
paint_X.py`, and `python3 sprites.py` when sprites changed. `zones.txt` lists
the zones of the game in order.

## How the game plays

* The view is 33.6 x 15.1 cells. It **stands still, slides on in one move, and
  stands still again** ("slide and stick"; the player can choose three other
  ways, see `Settings.kt` and `Camera.kt`). It slides when less than 5 cells of
  the way ahead are left in it, to where the longest piece of the coming way
  fits in, and a place with a `frame` is shown exactly as the frame says. The
  right thumb covers the lower right of the screen, so nothing that matters
  should lie there. **Anything the player must see has to be seen before he
  needs it**: a riddle with all its parts on one screen.
* David walks 5.5 cells a second and never stops by himself. He turns at once,
  from the cell he is in; a turn made up to 1.6 cells before an opening waits
  for it.
* **A wall hurts.** Whoever runs into a wall, an edge or a shut gate and does
  not turn away within a quarter of a second loses all his notes; without
  notes he falls. (The player can soften or harden this.) A sheep that can't
  move and the water of a shut sea only stop him. So nobody can stand and
  wait: whatever needs time needs room to walk in circles, and a dead end one
  cell wide is a trap.
* Harps make his tail longer. The tail is his health (a spear takes 3 notes;
  a hit with none left throws him back to the lamp, with 3 notes) and his
  tool: it holds down plates and fills sockets.
* Each world has one lamp, at its beginning: the checkpoint. After a fall the
  harps are there again.
* **What David has passed stays open for good**: a gate he walked through, a
  bridge he set foot on. Until then it is open only while its channel is on.
* **Buttons run down.** The wire burns like a fuse from the button to the
  gate, a clock with the seconds hangs in the gate, it ticks; when the time is
  over the gate shuts and the button comes up again. So a button is a dash:
  what is the short way, what costs time, what should be done *before* the
  clock starts?
* The world is never reset when he falls. **There must be no way to get stuck
  for good.**
* Saul pops up at the edge of the path, on the scenery (or on a gap, if the
  zone gives him something to stand on), aims for 0.3 s, shows the throw pose
  for 0.45 s, while dashes show the way the spear will take, and throws. The
  spear flies over the path (4 cells in 0.18 s) and sticks in the far edge.
  The game only makes a throw that can still be dodged.
* Nothing is explained in words. A new thing is met first where it can't go
  wrong and can't be missed, then once more where the player has to want it,
  then together with older things.

## The grid

`z.g[y, x]` is `SOLID` (scenery: nobody walks there, spears stop at it),
`FLOOR` (path) or `GAP` (water, chasm, sky: spears fly over it; David can only
cross on a bridge). Carve with `z.rect(x0, y0, x1, y1, t=FLOOR)` (both corners
included), `z.path(points, width)` (a smooth winding path), `z.ellipse(cx, cy,
rx, ry)`, `z.poly(points)`. Columns are the zone's own, from 0.

A person misses a one cell wide opening about one time in three, two cells one
in ten, three cells one in twenty-five. So: main path 3 to 5 wide, especially
where spears fly; one-wide lanes only where nothing hurries him.

## The things (`z.put(kind, ...)`)

Channels tie things together: every source with the same channel name must be
on for it to be on. The name is a colour and a number (`red1`), and the
colour is what the player sees: red, blue, green, yellow, purple, orange,
teal, white.

| line | meaning |
|---|---|
| `button ch x y hold=S` | a floor button: on for S seconds, or until he has passed all that its channel opens. Stepping on it again starts the time anew. Give the way it asks for 1.3 to 2 times as long as the shortest way takes (`check.sh map v=1` tells); 5 s for something that can't be missed. Without `hold` it stays down |
| `plate ch x y` | on only while David, a note of his tail or a sheep is on it |
| `gong ch x y hold=S` | rung by a spear (the spear stops at it). Stands on scenery, in the line of flight: David has to walk along its row or column until Saul throws, then step aside. With `hold` it runs down as a button does, else it stays on. The row he has to walk in should be 6 or 7 cells long at least: he can't stand and wait |
| `rope ch x y [v]` | cut by a spear that flies through its cell (scenery at the path's edge, or a gap). Drawn as a horizontal piece of rope, with `v` a vertical one; the painter paints what it is tied to |
| `star ch x y` | lit when David passes, for 13 s; when all of a group are lit they stay on. Six stars put clockwise around a hexagon join into a Star of David |
| `gate ch x0 y0 x1 y1` | a gate over these path cells, one cell thick, wall to wall. Shows a gem for each source, each with its own countdown around it |
| `sockets n x0 y0 x1 y1` | a great door that opens for good when he brings n notes near it |
| `bridge ch x0 y0 x1 y1 D` | over gap cells; grows in direction D (U R D L) |
| `sea ch x0 y0 x1 y1 sx sy hold=S close=S` | the path cells in the rectangle connected to (sx, sy) lie under water until the channel (a button) goes on. Then the water parts from (sx, sy) onwards, 12 ticks a cell, waits `hold` seconds, and closes from the start at `close` seconds a cell (David walks one in 0.18 s). Who is caught is washed back to the lamp. Afterwards the button comes up again |
| `sheep x y plate=x,y` | pushed one cell at a time; walks home when David keeps four cells away from it for 4.5 s (it gets restless and bleats a second before), unless it stands on a plate. Never through gates or bridges. `plate`: the one it is there for (`plate=-`: none, it is only in the way); a run that begins at a later lamp finds it there |
| `harp x y [regrow]` | `z.harps((x, y), …, regrow=True)`: `regrow` ones come back after 6 s. Never one cell before an edge or a hole, nor right before something shut: who reaches for it runs into the wall |
| `lamp x y D` | the checkpoint, one in every world, near its beginning; he gets up facing D. In the middle of the path, at least 3 free cells ahead |
| `post x y D` | what is seen of it: nothing (unless the player wants many checkpoints: then it is one). The sea washes him ashore at the last post before it, the checks can begin at it (`at=N` counts lamps and posts together), and the bot goes back to it. Put one before every riddle |
| `portal colour x y` | two with the same colour are joined; he keeps his direction, so the cell behind each, in that direction, must be free |
| `tower x0 y0 x1 y1 D ax0 ay0 ax1 ay1` | Saul on a track of scenery cells one cell wide: he follows David along it and throws in direction D whenever David is in the rectangle ax0…ay1 (once the track is on the screen). If there is something to be hit, let the track end in its line, or he misses it by a cell again and again, and keep the rectangle under 8 cells long, or he throws a second time at somebody who only walks past |
| `attack x0 y0 x1 y1 every=S max=N burst=N lead=a-b along=P first=S` | how he attacks while David is in this rectangle; the last one that holds him counts, `every=0` is peace. `max` Sauls at once, `burst` thrown together, aimed `lead` cells ahead of David, `along` = share of throws along his way instead of across it. A throw already begun still comes when he walks into a peaceful place: begin it a few cells early |
| `frame x0 y0 x1 y1 fx fy` | while David is in here the view rests with this point at 36% of its width and in the middle of its height: for rooms, arenas and riddles to be seen as a whole. The view slides there as soon as the frame comes up on his way (up to 18 cells ahead) and can be shown with him and the way up to it in the picture, takes in his progress while it slides, and lets go when his way leads out of the picture with nothing shut before him. So one frame for one place is enough, no stepping stones; let the region begin where he comes in sight of the place |
| `dark x0 y0 x1 y1` | night, but for a circle around David (4 cells); harps and lit lamps shine through. From outside its path is dark but for the first cells. Saul never stands there |
| `gaps costume x0 y0 x1 y1` | what Saul stands on over the gaps there, if not the zone's own costume: `gaps boat` where a dry zone comes to the water (spears splash there), `gaps cloud` for the sky. `gaps -`: he never comes there, on scenery neither |
| `crown x y` | the end |
| `z.wire(ch, (x, y), …)` | an inlaid line from a source to what it moves; from its first point to the last a light runs when it goes on |
| `decor sprite x y frames=N ms=N sway=deg drift=cells spin=deg/s [top]` | a moving picture; x, y may be fractions. `frames=3` shows sprite0, sprite1, sprite2. `top`: drawn over David. `flip`: it is drawn looking right, and mirrored while it drifts to the left. `on=ch` / `off=ch`: seen only while that channel is on / off (`on=crown`: once he has the crown) |
| `z.way((x, y), …)` | the way through, for the checks' bot: put after each lamp the points that lead on from it. `put("stay", x, y, ch)`: be there until the channel is on (in line with a gong: go on to the wall and stand); `put("push", D, n)`: walk n cells in direction D |

Saul's costume and what David wears: `Zone(..., saul="bush boat", wear="")` –
on scenery he stands in `under_bush`/`over_bush`, on gaps in `under_boat`/
`over_boat` (`-`: never on gaps; `plain`: as he is). Existing costumes: rug
(a piece of the king's carpet, for places where he would be lost in the
scenery), bush, camel, boat, cloud, ufo. Sprites that don't exist are simply not drawn.

## The scenery

48 pixels to a cell, in the original's style: **flat colours, black one pixel
outlines on things, seen from straight above** (a little of the front may
show), cheerful, a few details that make one smile. No gradients, no soft
airbrush, no realism. `sprites.Pic` draws such pictures; `paint.Scenery` is the
canvas (`fill, tint, ring, rim, drop, grass, bricks, checker, cell, paste,
shadow, scatter, free, take`). `paint_palace.py` shows how it all goes
together, and how it should look.

* The path must be told from the scenery at a glance, everywhere: its own
  surface, lighter or clearly different, with a dark outline (`s.ring(way, 3)`).
* Props stand only on scenery (`s.free`), never where they look walkable, and
  not so thick that Saul's place at the path's edge is lost.
* `smooth(cells, r)` rounds the corners of a mask; `wobble` makes natural edges.
* Each slice of 20 columns is saved with 256 colours of its own (large areas
  keep theirs exactly), so keep to a palette.
* Zones join without a seam: a zone starts with its own ground, and over its
  last 8 columns or so its ground turns into the next one's, with nothing
  standing across the edge. `GRASS`, `SAND`, `SEA`, `SKY`, `NIGHT` in paint.py.

## Checks

    tools/journey/check.sh rules                      # the game's rules
    tools/journey/check.sh map    zones=X v=1         # things stand where they can, gates have no way around, countdowns can be made
    tools/journey/check.sh walk   zones=X seeds=16    # a bot with a person's reactions plays it
    tools/journey/check.sh walk   zones=X seeds=16 fuzz=40    # after 40 s of wild running: any dead ends?
    tools/journey/check.sh walk   zones=X at=2 until=4 log=run.log
    tools/journey/check.sh walk   zones=X seed=3 trace=1      # what the bot is after, step by step
    tools/journey/check.sh camera zones=X             # where David is on the screen, how long the view rests, whether what a button opens is in view
    WEB=… node tools/journey/film.js run.log sheet.png 0:30:2 4 0.5    (ZONES=X as with zones=X)
    WEB=… node tools/journey/film.js run.log sheet.png hurt@-0.4:1.2:0.2    (around everything of a kind: hurt, fall, gong, button, aim, …)
    WEB=… node tools/journey/pagetest.js              # the browser page, with real touches and keys (ONLY=lying,standing: parts of it)

`walk` without `at` starts at the zone's left end with 5 notes; `at=N` at lamp
N with 5, `notes=N` changes that. `react=MS spread=MS` make the bot slower or
less sure than a person usually is (320 and 85). `WEB` is a folder that
`python3 tools/journey/build_web.py FOLDER` has filled.

Last of all, `python3 tools/journey/build_web.py --pages` builds the page into
`docs/play`; committed and pushed, it is what GitHub Pages serves. The files
of a build lie in a folder named after its mark (the same source has the same
mark; the menu shows it), and the folder of the last commit stays beside it,
for the pages that browsers still have. A page that stands in its first menu
takes a newer version by itself.

A log is a seed and the turns that were made, so it can only be filmed on the
zones it was played on; `film.js` warns when they are others (`ASSETS=` takes
them from another folder).

`walk` counts hits (spears), bumps (walls) and falls, and the countdowns that
ran out before the bot had passed. `set=camera=3,wall=1` plays with other
settings than the usual ones (`Settings.kt` has them all).

Three things to know about the bot. It walks from one point of `z.way` to the
next, so give it only what must be touched, next to a wall where possible: at
a point in the open it turns round and bites its own tail. When something it
wants to pass has shut again, it goes back to the button (or for a plate to
the last post, to pick up harps first). And it pushes a sheep as written,
wherever the sheep is by then. A run that hangs for one of these reasons is
no fault of the zone.
