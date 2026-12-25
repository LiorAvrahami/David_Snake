# Building the journey

David's escape is one long strip of five worlds, left to right: palace,
gardens, desert, sea, sky. Each is 36 rows high and as wide as it needs to be
(a whole number of 20 columns).

The game itself is Kotlin without Android in it
(`app/src/main/java/com/davidsnake/game/journey/`), so the same code runs in
the app, in the browser (`web/`) and in the desktop checks (`check/`). A world
("zone") is data: a text file and background pictures in
`app/src/main/assets/journey/`, both written by Python scripts here.

| file | what |
|---|---|
| `rooms/X/NAME.txt` | the riddles of world X as text, one screen each (format: `rooms.py`) |
| `zone_X.py` | the world: where its rooms stand, the ways between them, views, harps → `X.txt` |
| `paint_X.py` | its scenery → `X_0.png`, `X_1.png`, … (20 columns each) |
| `art_X.py` | sprites only this world uses → into `atlas_X.png` (what all worlds use is in `atlas.png`) |
| `worldlib.py`, `rooms.py`, `paint.py`, `sprites.py` | shared tools |
| `room.sh`, `check.sh`, `film.js`, `views.js`, `build_web.py` | trying a room, checks, pictures, the browser build |
| `drive.sh` | steering with words and looking at pictures: for testers who don't know a room's solution |

After a change: `python3 zone_X.py` (prints a map with rulers), `python3
paint_X.py`, and `python3 sprites.py` when sprites changed. `zones.txt` lists
the worlds of the game in order.

## How the game plays

* **What is seen is 33 x 15 cells, on every screen.** The view stands still.
  Every place has its position of the view planned beforehand (`z.view`); when
  David walks out of the cells that belong to one, the view moves on to the
  next (0.6 s) and the game waits meanwhile. The count of notes and score is in
  the upper left corner (7 x 1.7 cells), two buttons in the upper right one
  (4 x 1.5), the right thumb on the lower right (from column 25 and row 10 on):
  nothing there that has to be read.
* **A riddle is a room of one screen.** When he comes into one for the first
  time, everything waits until the player's next swipe, and the room's title
  stands in the scenery above it (rows 0 and 1).
* David walks 5.5 cells a second and never stops by himself. He turns at once,
  from the cell he is in; a turn made up to 1.6 cells before an opening waits
  for it.
* **A wall hurts.** Whoever runs into a wall, an edge or a shut gate and does
  not turn away within a quarter of a second loses all his notes; without
  notes he falls. A sheep that can't move and the water of a shut sea only
  stop him. So nobody can stand and wait: whatever needs time needs room to
  walk in circles, and a dead end one cell wide is a trap.
* **A harp is a note is a hit.** Each harp is one note on his tail, a spear
  takes one. When he has 15, all but 2 turn into score. Harps never come back.
  After a fall he gets up at the world's lamp with ten notes out of his score,
  and **all riddles of the world are as they were**; if the score is empty the
  game is over. So notes are never needed for anything: a harp is a treat, for
  a little courage or one more thought, and there are few of them.
* **What David has passed stays open for good**: a gate he walked through, a
  bridge he set foot on. It is pegged down in gold at that moment, with a
  clack. Until then it is open only while its channel is on. The one exception
  are gates that shut *while* their colour is on (`not`): they have a no-entry
  sign on their posts and a coloured slot in the floor, and are never pegged.
* **Buttons run down.** Those that do have a dial like a kitchen clock. The
  wire burns like a fuse from the button to the gate, a clock with the seconds
  hangs in the gate; when the time is over the gate shuts and the button comes
  up again.
* **Jonathan** copies David's steps, at the same time, as long as David is in
  the room itself. A wall holds him. When David walks back out into the
  passage he came in by, Jonathan goes back to his place, so nothing can be
  gained by steps out there. One who mirrors David is seen in a golden hand
  mirror.
* **A sheep** is pushed, a cell at a time; stones and spears stick in its
  wool. On a plate it stays, elsewhere it walks home after 4.5 s
  (`patience=S`).
* **Saul** pops up at the edge of the path, on the scenery (or on a gap, if the
  zone gives him something to stand on), aims, shows the throw pose while
  dashes show the way the spear will take, and throws. The spear flies over the
  path (4 cells in 0.18 s) and sticks in the far edge. The game only makes a
  throw that can still be dodged. How often he comes depends on how far David
  has come in the whole journey, and grows all the way; a place only says how
  often as against that (`z.attack(..., rate)`). In a riddle's room he lets
  David look round for 8 s first.
* Nothing is explained in words. A new thing is met first where it can't go
  wrong and can't be missed, then once more where the player has to want it,
  then together with older things.
* A title may hint at the solution, never tell it.
* The worlds are bright and full of small jokes, most of them out of David's
  story and the rest of the Bible. The rooms' titles say where from.

## The rooms

`rooms/X/NAME.txt` holds the riddle: its title and where that is told, 15 rows
of 33 characters, a legend that says what the letters are, and after `about:`
what it is about, for people: the idea, the solution, the scene to be painted.
`rooms.py` describes the format and all things there are. Try one with

    tools/journey/room.sh solve FILE        # its shortest solution, what it could do without, ways around, hopeless states
    tools/journey/room.sh play FILE         # the test player, with a person's hands, twelve times
    WEB=… tools/journey/room.sh look FILE OUT.png

A room is only changed together with a new look at what the solver says: its
whole idea may hang on one cell.

## A world

    from worldlib import Zone, FLOOR, GAP, SOLID
    z = Zone("gardens", "The king's gardens", "גני המלך", 200, saul="bush boat")
    z.rect(0, 17, 5, 19)                            # the way comes in from the world before
    z.path([(5, 18), (12, 16), (18, 19)], 3.4)      # a winding way 3.4 cells wide (a smooth curve through the points)
    r = z.room("still_waters", 24, 2, "v")          # a room, its upper left corner at (24, 2), upside down
    r.way("in", 24, 2)                              # the cells of its way in, to lead the path to
    z.view(0, 12, (0, 12, 23, 26))                  # left and top of the view, and the cells from which the world is seen so
    z.attack(0, 0, 199, 35, 1)                      # Saul, as often as is usual at this point of the journey
    z.harps((14, 17))
    z.put("lamp", 4, 18, "R")

* `z.g[y, x]` is `SOLID` (scenery: nobody walks there, spears stop at it),
  `FLOOR` (path) or `GAP` (water, chasm, sky: spears fly over it; David can
  only cross on a bridge). Carve with `z.rect(x0, y0, x1, y1, t=FLOOR)` (both
  corners included), `z.path(points, width)`, `z.ellipse(cx, cy, rx, ry)`,
  `z.poly(points)`. Columns are the zone's own, from 0.
* **`z.room(name, x, y, flip)`** puts a room there with everything in it, its
  wires and its view. `flip`: `"h"` swaps left and right, `"v"` up and down
  (Jonathan's rooms work all the same). It overwrites the ground of its 33 x 15
  cells where it has path or gap, so carve what is around it afterwards only
  outside of it. Its colours get numbers of their own (`red` in the third room
  is `red30`), so every room can use all of them; ways between the rooms use
  names from `red90` on.
* **Views.** Every cell of the path belongs to one or more views. As few
  changes as possible, never one in the middle of something, each showing as
  much of the way as there is; after a change he must see 6 cells of his way
  on at the least. Rooms bring theirs. Two rooms can stand door to door (one's
  way out against the other's way in, the view goes straight from one to the
  other); a way between two rooms is at least a dozen cells long or not there
  at all, and one view shows all of it, if it isn't very long. A view lies
  within its world: columns 0 to w - 33, rows 0 to 21.
* **Seams.** Every world begins at its left end in rows 17 to 19 and ends at its
  right end in rows 17 to 19.
* A person misses a one cell wide opening about one time in three, two cells
  one in ten, three cells one in twenty-five. So ways are 3 or 4 wide.
* `z.preview()` prints the map with letters; `z.save()` writes the file.

What else can be put into a zone (`z.put(kind, ...)`), besides what the rooms
bring (see `JourneyGame.kt`; in the zone file all of a room's things are such
lines, too):

| line | meaning |
|---|---|
| `button ch x y [hold=S] [to=x,y]` | a floor button, on for S seconds or for good. `to`: it is as long as that (nobody can walk past one that is as wide as the way) |
| `gate ch x0 y0 x1 y1` | a gate over these path cells, one cell thick, wall to wall |
| `lamp x y D` | the checkpoint: one in every world, before its first room; he gets up facing D, in the middle of the path, with free cells ahead |
| `harp x y` | `z.harps((x, y), …)`. Never one cell before an edge or a hole, nor right before something shut |
| `star ch x y` | lit when David passes, for 13 s; when all of a group are lit they stay on. Six stars put clockwise around a hexagon join into a Star of David |
| `sea ch x0 y0 x1 y1 sx sy hold=S close=S` | the path cells in the rectangle connected to (sx, sy) lie under water until the channel goes on. Then the water parts from (sx, sy) onwards, waits, and closes from the start. Who is caught is washed back to the door of the last room, with a note less |
| `attack x0 y0 x1 y1 rate=R` | `z.attack`: how often Saul comes there, times the usual; the last one that holds David counts, 0 is peace |
| `dark x0 y0 x1 y1` | night, but for a circle around David (4 cells); lines that are alight, harps and lit lamps shine through |
| `gaps costume x0 y0 x1 y1` | what Saul stands on over the gaps there, if not the zone's own costume; `gaps -`: he never comes there |
| `tower x0 y0 x1 y1 D ax0 ay0 ax1 ay1 [calm=1]` | the king on his wall: his track, the way he throws, and the area where David has to be for it. He throws faster the further David has come; `calm=1`: always as at the start, for a room where his rhythm is part of the riddle |
| `crown x y [seat=X,Y]` | the end; with a seat its disc counts three cells wide, and with the crown on his head David sits down there |
| `z.wire(ch, (x, y), …)` | an inlaid line from a source to what it moves |
| `decor sprite x y frames=N ms=N sway=deg drift=cells spin=deg/s [top]` | a moving picture; x, y may be fractions. `frames=3` shows sprite0, sprite1, sprite2. `top`: drawn over David; `over`: over the king on his wall, too. `flip`: it is drawn looking right, and mirrored while it drifts to the left. `on=ch` / `off=ch`: seen only while that channel is on / off (`on=crown`: once he has the crown; `on=sun`: as long as the sun stands still; `on=@x,y`: as long as the one button, plate or gong on that cell is on). `once` (with `on=`): its pictures are played one time, and the last one stays. `sea=ch`: seen only while the sea of that colour is parted, however short its gong rings. `fall=x0,y0,x1,y1,deg` (with `off=ch`): when that colour goes on it falls over within half a second, from its foot at x0,y0 (cells of the world) to where the foot lies then, x1,y1, turned by so many degrees; what is seen `on=ch`, and a bridge of that colour, appear when it lies. `shade=SPRITE,dx,dy`: its shadow, a picture of its own that stays so many cells to the right and below, whichever way it flies (paint no shadow into what drifts with `flip`). `shy=R`: it dissolves when David is nearer than R cells (a fata morgana) |

The last step for a world is `python3 tools/journey/titles.py`: it looks for the place in the painted
picture where a room's title hides least, and writes it (`at=X,Y`) into the caption lines. After every new
run of a zone script it has to be run again.

A room's gate or bridge with the word `bare` is not drawn: there the scenery
shows something else, as `decor` with `on=`/`off=` (Abner who stands in the way, a
ghost). Jonathan's `skin=NAME` is the sprite that plays him.

Saul's costume and what David wears: `Zone(..., saul="bush boat", wear="")` –
on scenery he stands in `under_bush`/`over_bush`, on gaps in `under_boat`/
`over_boat` (`-`: never on gaps; `plain`: in his own purple). Existing costumes: rug,
bush, camel, boat, cloud, ufo. Sprites that don't exist are simply not drawn.

## The scenery

48 pixels to a cell, in the original's style: **flat colours, black one pixel
outlines on things, seen from straight above** (a little of the front may
show), cheerful, a few details that make one smile. No gradients, no soft
airbrush, no realism. `sprites.Pic` draws such pictures; `paint.Scenery` is the
canvas (`fill, tint, ring, rim, drop, grass, bricks, checker, cell, paste,
shadow, scatter, free, take`).

* The path must be told from the scenery at a glance, everywhere: its own
  surface, lighter or clearly different, with a dark outline (`s.ring(way, 3)`).
  The floor of a room is calm: what matters lies on it, and the wires have to
  be seen. Blocks in the middle of a room are clearly things one can't walk on.
* Every room has a scene (`about:` in its file). What the riddle turns on has
  to be the clearest thing in the picture.
* Props stand only on scenery (`s.free`), never where they look walkable, and
  not so thick that Saul's place at the path's edge is lost.
* `smooth(cells, r)` rounds the corners of a mask; `wobble` makes natural edges.
* Each slice of 20 columns is saved with 256 colours of its own (large areas
  keep theirs exactly), so keep to a palette.
* Worlds join without a seam: a zone starts with its own ground, and over its
  last 8 columns or so its ground turns into the next one's, with nothing
  standing across the edge. `GRASS`, `SAND`, `SEA`, `SKY`, `NIGHT` in paint.py.

## Checks

    tools/journey/check.sh rules                          # the game's rules
    tools/journey/check.sh map    zones=X v=1             # things stand where they can, every place has its view, when the view changes
    tools/journey/check.sh solve  zones=X [room=N] [quick=1]     # the rooms as they stand in the world
    tools/journey/check.sh solve  zones=X quick=1 notes=0        # ... without a tail: after a wall he has none, and must still get out
    tools/journey/check.sh pace                           # how often Saul comes, all along the way: it must grow without jumps
    tools/journey/check.sh walk   zones=X seeds=16        # the test player walks it all
    tools/journey/check.sh walk   zones=X room=N until=M log=run.log
    WEB=… node tools/journey/film.js run.log sheet.png 0:30:2 4 0.5      (ZONES=X as with zones=X)
    WEB=… node tools/journey/film.js run.log sheet.png hurt@-0.4:1.2:0.2    (around everything of a kind: hurt, fall, gong, button, aim, …)
    WEB=… node tools/journey/views.js sheet.png zones=X 3 0.8 [only=NAME]     # every planned view, as he first sees it
    WEB=… node tools/journey/pagetest.js                  # the browser page, with real touches and keys

`WEB` is a folder that `python3 tools/journey/build_web.py FOLDER` has filled.
A log is a seed and the turns that were made, so it can only be filmed on the
zones it was played on; `film.js` warns when they are others.

The test player (`check/Player.kt`) knows the solution of every room, from the
solver (`check/Board.kt`: the game as a board game, one cell a move), and plays
it with a person's hands: it sees a spear after 320 ms (`react=MS`), and its
turns scatter by 85 ms (`spread=MS`). `walk` tells how often it is hit, bumps,
falls, how long each room takes it, and the countdowns that ran out. It is
clumsy where a sheep has to be steered: a run that hangs there says little
about the room.

Last of all, `python3 tools/journey/build_web.py --pages` builds the page into
`docs/play`; committed and pushed, it is what GitHub Pages serves. The files
of a build lie in a folder named after its mark (the same source has the same
mark; the menu shows it), and the folder of the last commit stays beside it,
for the pages that browsers still have. A page that stands in its first menu
takes a newer version by itself.
