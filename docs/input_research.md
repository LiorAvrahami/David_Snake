# Swipe input: what was studied, what changed in v1.26, what was left out

The question was whether the input can get better still, after MNW1. It was
studied on the 226 recorded games (every one replayed exactly by
`tools/enginesim.py`) and in outside sources: Android's touch code, research on
human timing, the source code of comparable games, and work on recognizing
gestures early. Three further reviews recomputed the findings with their own
code and tried to refute them; the numbers below are the corrected ones.

## In short

- **The model reads the finger about as well as it can be read.** Turns
  executed perfectly, from the whole stroke known afterwards, would reach the
  harp on 37.8% of strokes, today's on 37.7%. So no new model was trained:
  MNW1 plays with its weights unchanged.
- **It was asked too rarely.** Once per game tick (47 ms) it waited for the
  tick longer than for the finger. It is now asked on every display frame, and
  David steps in that same frame.
- **One movement was systematically missed**: a swipe along David's way that
  leans to one side, meant as a change of lane. MNW1 made no turn on 38 of 110
  of them. A small rule makes them.
- **What is left is timing, and there the game can help.** Of the turns aimed
  at the harp's row or column two thirds are made in the right cell, one in six
  a cell early, one in six a cell late, with every recognizer alike: a cell
  lasts 187 ms and the player's own timing varies by about 90 ms. No reader can
  repair that, so the game now waits a moment in a few narrow cases.

## What changed

| Change | Why | Cost |
|---|---|---|
| The model is asked on every display frame, and the turn's step is made in it (`TurnMode.STEP_NOW`) | the wait for the tick was half of the delay's variance | none: after every tick the game is the one it would have been (`tools/sim/Sim.kt` checks it) |
| Two steps stay at least 45 ms apart, but no turn waits past the next tick | closer, two quick turns look like one diagonal jump | a quick second turn shows up to 45 ms later |
| Side step: a touch that has turned nothing yet, 20 dp from its landing, 20 to 60 degrees off David's way, turns to that side | the one systematic miss | a sloppy straight swipe can now change lanes |
| A touch landing within 55 ms and 60 dp of the last lift goes on with it | light drags lose contact: 72 times in the recordings, most in one session | none seen |
| A palm or thumb that only comes to rest no longer breaks off the swipe under way | all 5 second contacts in the recordings lay still | none |
| A turn read in the last tick before the harp's row or column waits for the step into it | three quarters of those turns were meant for it | the turn comes up to 47 ms later |
| The step out of the harp's row or column waits up to 2 ticks for a finger already moving to the harp's side | 86% of those really were that turn | David stands up to 94 ms longer |
| The step into a wall or his tail waits up to 3 ticks for a finger that has just landed or is moving away | up to v1.25 one tick, and only at walls | none seen |
| When a spear is about to hit him, the whole game waits one tick for such a finger | saves 10 of the 164 speared deaths in the recordings; more ticks save no more | none seen |
| A turn into a wall right beside David is refused | 3 such turns in the recordings, all deadly | none |

The last five are the game being forgiving, not the reading. `forgiving =
false` in `Arms.ML_FRAME` (`LabLog.kt`) turns the waits off.

## Does it help?

**Accuracy.** The repo's own yardstick, `tools/compare_models.py
training_recordings/*.txt --models tools/models/mnw1.json --frames --holdout
0.3 --seed 1 --ref MNW1`, per 1000 windows of the 68 held-out games:

| | Final score (`--tolerance 4`) | minus MNW1 [90% range] | Plain score | minus MNW1 [90% range] |
|---|---|---|---|---|
| S2-FAST | 351.1 | -23.8 [-29.5, -18.0] | 280.9 | -17.0 [-24.0, -10.5] |
| the inputs as played | 360.9 | -13.5 [-19.1, -7.7] | 292.0 | -5.4 [-12.3, +1.8] |
| MNW1 (v1.25) | 375.1 | | 298.2 | |
| MNW1-f: read every frame | 381.5 | +6.3 [+3.1, +9.9] | 303.5 | +5.2 [+2.4, +8.5] |
| MNW1-F: with the waits (v1.26) | 387.7 | +12.5 [+8.9, +16.3] | 330.2 | +31.9 [+26.8, +37.0] |

Nearly all of MNW1-f's gain is the side-step rule. That rule came out of
looking at all 226 games, the held-out ones included, so its own number is a
little rosy; counted game by game it gains on 34 harps and loses 8.

**Delay.** From the finger's first movement to David's step, over the same
1,900 turns on the recorded boards: 49 ms (spread 21) with MNW1 at the ticks,
34 ms (spread 17) read every frame, and 36 ms with the waits, some of which
hold a turn back on purpose. Half of all turns show 8 ms or more sooner. This
is only what the game adds: the screen itself takes at least another 31 ms on
this phone, which no app can shorten.

**What this does not show.** Read every frame, David still turns in the same
cell in 99 of 100 turns, because an armed turn was always the first thing the
next tick did. The turn just appears sooner. No score, harp count or death
count can prove that this is better; only the player's hand can. Nor can the
number of harps judge an input change: it varies so much from game to game
(standard deviation 6.3) that a gain of 10% takes about 625 games per version
to see.

## What to look for when playing

- Does a turn feel immediate, and do two quick turns still read as two steps?
- Does David ever change lanes when you meant to go straight? (side-step rule)
- Does he ever seem to stick for a moment, next to the harp's row or column or
  at a wall? (the waits)

A double tap marks the moment, as before. The recordings log every display
frame, wait and turn (`frames`, `wait`, and `fr`/`for` in `cmd`), and
`tools/mlparity.py FILE` recomputes all of them from the finger alone.

## Deaths

214 recorded games ended in a death: 164 by a spear, 41 at a wall, 9 in the
tail. Counted against chance (a random extra turn "saves" half of all games),
faults of the input explain about 5 or 6 deaths per 100 games over all
versions, and about 3 with the newest models. The rest is the game itself, and
there one thing stands out: 76 of the 164 speared deaths walked into the
spear's line after it was thrown, though every thrower stands on that line for
0.84 s first. Making the threatened row or column easier to see would help
more than any input change.

## Looked at and left out

- **More training, larger or recurrent models, softer labels, more data**: no
  gain at this data size. A model that sees the whole stroke in advance scores
  no better on the window score than MNW1.
- **A second small net trained on labels made afterwards**: decides 4 to 5 ms
  sooner and misses no fewer turns, and it breaks the rule that nothing is
  learned from labels.
- **Taking back a step for every turn that comes just after it**, as arcade
  games do in corridors: on this open board it takes more turns off the harp's
  line than it puts on it (net -105 for one tick, -397 for two).
- **Holding a turn for two ticks before the harp's line**: hardly more than
  half of those were meant for it, and a turn that waits for nothing feels slow.
- **Correcting the tilt of the thumb's swipes**: up-swipes lean 16 degrees, but
  only late in the stroke, so correcting it makes early reading worse.
- **Reading the finger faster than the display** (`requestUnbufferedDispatch`),
  **predicting it, drawing past the display queue**: 0 to 5 ms.
- **Guessing from the board which turn is meant**: buys 1 ms and starts to
  overrule the player.
- **Speed or distance limits** on top of the model: slow and short movements
  are often meant.

## Open questions

- How long it takes on this phone from finger to light. Filming screen and
  finger at 240 frames per second would settle it.
- Whether the phone's "Touch sensitivity" setting reduces broken contacts.
- Whether steps two ticks apart after a quick double turn (S2-FAST's behaviour)
  look better than the quicker answer. It would delay 6% of turns.
- Short downward ends of a stroke often turn David though they were only the
  thumb leaving (13 of 49). No rule tried so far tells them apart in time.

## Sources

Touch and display on Android: [InputTransport.cpp](https://github.com/LineageOS/android_frameworks_native/blob/lineage-20.0/libs/input/InputTransport.cpp)
(one delivery per frame, plus a sample computed for 5 ms before it),
[View.requestUnbufferedDispatch](https://developer.android.com/reference/android/view/View#requestUnbufferedDispatch(int)),
[MotionPredictor.cpp](https://github.com/LineageOS/android_frameworks_native/blob/lineage-21.0/libs/input/MotionPredictor.cpp),
the [touch driver of this phone](https://github.com/LineageOS/android_kernel_samsung_a71),
Google's [WALT latency measurements](https://github.com/google/walt),
[Perfetto's frame timeline](https://github.com/google/perfetto/blob/main/docs/data-sources/frametimeline.md).

Broken contacts: libinput's touchpad code
([evdev-mt-touchpad.c](https://github.com/jiixyj/libinput/blob/master/src/evdev-mt-touchpad.c)),
[StepMania's hold notes](https://github.com/stepmania/stepmania/blob/5_1-new/src/Player.cpp).

Forgiving movement in games: Google's Pac-Man
([google-pacman](https://github.com/livingston/google-pacman)),
[masonicGIT/pacman](https://github.com/masonicGIT/pacman),
[Celeste's player code](https://github.com/NoelFB/Celeste/blob/master/Source/Player/Player.cs),
two phone snakes that step at the turn
([true-games](https://github.com/LukeSavefrogs/true-games/pull/231),
[serpent-snake](https://github.com/dodesvibecode/serpent-snake)).

Human timing and delay: [moving-target selection](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4033095/),
[a model of timing errors](https://arxiv.org/abs/1806.02973),
[adapting to delayed feedback](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3395050/),
[varying against constant delay](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12118507/)
and [touch latency](https://storage.googleapis.com/gweb-research2023-media/pubtools/5705.pdf).

Deciding early: [dataset aggregation](https://proceedings.mlr.press/v15/ross11a.html),
[calibration](https://proceedings.mlr.press/v70/guo17a.html),
[data that depends on the model in use](https://proceedings.mlr.press/v119/perdomo20a.html),
[early classification by evidence](https://proceedings.mlr.press/v139/miyagawa21a.html).

Several papers (ACM, some of arXiv) could not be opened from the machine this
was done on; nothing above rests on those.
