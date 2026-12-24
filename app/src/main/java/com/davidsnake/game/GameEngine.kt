package com.davidsnake.game

import kotlin.math.sqrt
import kotlin.random.Random

/**
 * Faithful port of the original 2012 "david_snake" WinForms game logic
 * (Form1.cs / figure.cs / attaker.cs / math.cs), with the original's
 * timing structure preserved:
 *
 *  - one base tick ~= one WinForms timer tick (~16 ms at the original's
 *    default "speed molt" of 0.1, which floored both game timers to the
 *    ~15.6 ms system timer resolution)
 *  - the snake steps every 4th base tick (the "counter" cycle)
 *  - spears move 1 cell every base tick (5x snake speed)
 *  - attackers wind up 7 ticks, hold the throw pose for 10 ticks, then
 *    linger for `attackerCountGoal` ticks before vanishing
 *  - a new wave spawns every `attackerCountGoal` ticks; the goal ramps
 *    from 60 down to 19 and the wave size is (200 / goal - 2)
 *
 * How a turn is executed depends on [turnMode] (A/B tested, see InputLab):
 *  - SCHED: a turn intent only rotates the head instantly, movement
 *    happens strictly on the step schedule, turns queue at depth two (one
 *    instant rotation per movement plus one queued turn applied at the
 *    step), and a turn can never aim at a wall or into the tail
 *  - STEP: the original's step-on-keypress, exactly as first ported: a
 *    turn arms an immediate step on the next tick, and a second turn
 *    before that flushes the armed step at once
 *  - STEP_SAFE: STEP, except a turn into the tail (certain death) is
 *    ignored and a flush never steps into a wall or the tail
 *  - STEP_WAIT: STEP_SAFE, but only one turn per step moves David at
 *    once: a turn arriving while a turn's step is still to come waits for
 *    that step (queued), and a turn after a turn's step, before the next
 *    regular one, only turns the head (David moves on the beat). Quick
 *    double turns then show every step instead of a diagonal jump.
 *  - STEP_NOW: STEP_SAFE without the wait: a turn's step is made the
 *    moment the turn comes, between two ticks. An armed step is the first
 *    thing the next tick does anyway, so the game goes through the very
 *    same states (steps, spears, the beat after the turn: 4 ticks); only
 *    the wait for that tick, up to 45 ms and never twice the same, is
 *    gone. A turn into a wall right beside David is refused too, like one
 *    into the tail. [InputSession] keeps a turn's step apart from the step
 *    before it, so that every step is seen.
 *  STEP and STEP_SAFE can also hold a single turn this way ([onSwipe]
 *  hold), used for the second half of a U-turn.
 *
 * Deliberately preserved quirks of the original:
 *  - at a wall the snake presses against it for a small, difficulty-based
 *    grace window (easy 3 / medium 2 / hard 1 extra ticks) before dying
 *  - attackers aim one cell ahead of you with +/-1 jitter, and always
 *    reflect to the wall on your far side
 *  - wall room claims ("bool2") are never released during a run
 *  - after you die, attackers keep spawning and hurling spears at the
 *    spot where you fell; spears that reach the corpse freeze in it
 */
class GameEngine(private val rng: Random = Random.Default) {

    companion object {
        const val COLS = 21
        const val ROWS = 13

        const val EMPTY = 0
        const val HEAD = 1
        const val TAIL = 2
        const val HARP = 3

        const val UP = 0
        const val RIGHT = 1
        const val DOWN = 2
        const val LEFT = 3

        const val MAX_WALL_SPEARS = 6
        /** Spears a fallen David holds; up to eight more may be on their way. */
        const val MAX_SPINES = 60
        const val MAX_ATTACKERS = 69
        const val ANIM_INTERVAL_MS = 110L   // original timer1.Interval
        const val TICK_MS = 45L             // mobile pace: 1.5x slower than the old Chill preset
        /** The same tick as it came out on the phone up to v1.25, whose frame
         *  loop counted a 60 Hz frame as 16 ms: 45 * (50 / 3) / 16 ms. Kept
         *  as it is, now exactly and on any screen, because every recorded
         *  game was played at this pace. */
        const val TICK_NS = 46_875_000L
    }

    enum class Phase { READY, PLAYING, LOST }

    enum class TurnMode { SCHED, STEP, STEP_SAFE, STEP_WAIT, STEP_NOW }

    /** idx matches the original get_dificolty() mapping (200/320/400 -> 0/1/2). */
    enum class Difficulty(val idx: Int) { EASY(0), MEDIUM(1), HARD(2) }

    /** Shared 0->1->2->1->0 sparkle animation state (original toggle_fig_pics). */
    open class Anim {
        var frame = 0
        var frameUp = true

        fun toggleFrame() {
            when (frame) {
                2 -> { frame = 1; frameUp = false }
                0 -> { frame = 1; frameUp = true }
                1 -> frame += if (frameUp) 1 else -1
            }
        }
    }

    class Segment(var x: Int, var y: Int) : Anim()

    class Spear(var x: Int, var y: Int, var dir: Int) {
        var stuck = false
    }

    class Attacker(var wall: Int, var pos: Int) {
        var throwing = false
        var vanishing = false
        var count = 7               // original attaker.count initial value
    }

    // ------------------------------------------------------------------ state

    val blocks = Array(COLS) { IntArray(ROWS) }

    var headX = 10; private set
    var headY = 6; private set
    var headDir = UP; private set

    /** tail[0] is the segment right behind the head. */
    val tail = ArrayList<Segment>()

    var harpX = 3; private set
    var harpY = 5; private set
    val harpAnim = Anim()

    /** Flying spears (plus any frozen in the corpse after a loss). */
    val spears = ArrayList<Spear>()

    /** Spears stuck in the walls, oldest first, capped at [MAX_WALL_SPEARS]. */
    val wallSpears = ArrayList<Spear>()

    val attackers = ArrayList<Attacker>()

    // "bool2" wall room claims -- intentionally never cleared during a run.
    private val roomTop = BooleanArray(COLS)
    private val roomBottom = BooleanArray(COLS)
    private val roomLeft = BooleanArray(ROWS)
    private val roomRight = BooleanArray(ROWS)

    var difficulty = Difficulty.HARD
    var turnMode = TurnMode.SCHED

    var phase = Phase.READY; private set
    var score = 0; private set

    /** Notified on every phase change (READY / PLAYING / LOST). */
    var listener: ((Phase) -> Unit)? = null

    private var stepCounter = 4         // original 'counter'
    private var rotatedSinceStep = false // the instant turn of this window is used
    private var pendingDir = -1         // one queued turn, applied after the step
    private var rotPrevDir = 0          // heading to restore if it is canceled
    private var keyCommand = false      // STEP modes: original 'key_commad'
    private var lastMoveDir = UP        // direction of the last actual step
    private var turnStepped = false     // the last step was a turn's (not the beat's)
    private var attackerCount = 60      // ticks until the next wave
    private var attackerCountGoal = 60  // ramps 60 -> 19
    private var cont3 = 0               // original 'timer_2_cont_to_3'

    /** Ticks the wave timer was run ahead by [headStart] (0: a normal start). */
    var headStartTicks = 0
        private set

    init {
        reset()
    }

    // ------------------------------------------------------------- lifecycle

    /** Original Form1.Reset(): fresh board, harp at (3,5), head at (10,6)
     *  facing up, and the opening attacker on the right wall at row 6. */
    fun reset() {
        for (col in blocks) col.fill(EMPTY)
        tail.clear()
        spears.clear()
        wallSpears.clear()
        attackers.clear()
        roomTop.fill(false); roomBottom.fill(false)
        roomLeft.fill(false); roomRight.fill(false)

        attackerCountGoal = 60
        attackerCount = attackerCountGoal
        stepCounter = 4
        resting = false
        rotatedSinceStep = false
        pendingDir = -1
        keyCommand = false
        lastMoveDir = UP
        turnStepped = false
        cont3 = 0
        score = 0
        headStartTicks = 0

        harpX = 3; harpY = 5
        harpAnim.frame = 0; harpAnim.frameUp = true
        blocks[harpX][harpY] = HARP

        headX = 10; headY = 6
        headDir = UP
        blocks[headX][headY] = HEAD

        attackers.add(Attacker(RIGHT, 6))

        setPhase(Phase.READY)
    }

    /** A game that begins as if it had been going on for a while (debug
     *  recording): right after [reset], before the first tick, David gets
     *  a tail of [tailLength] cells laid behind him (down from the head,
     *  then along the bottom row to the right), and the attackers' wave
     *  timer runs ahead by [ticks] ticks without spawning anyone, so the
     *  waves come as they do that late in a game. The score stays 0 (it
     *  counts the harps eaten), the wall room claims stay clear, and the
     *  opening attacker stays. */
    fun headStart(tailLength: Int, ticks: Int) {
        check(tail.isEmpty() && score == 0 && stepCounter == 4 && headDir == UP) { "not a fresh game" }
        var x = headX
        var y = headY
        repeat(tailLength) {
            if (y + 1 < ROWS) y++ else x++
            check(inBounds(x, y) && blocks[x][y] == EMPTY) { "no room for the tail" }
            tail.add(Segment(x, y))
            blocks[x][y] = TAIL
        }
        repeat(ticks) {
            // attackerTick's wave schedule, with the waves themselves left out
            cont3 = if (cont3 < 3) cont3 + 1 else 0
            if (attackerCount == 0) {
                if (attackerCountGoal >= 20 && cont3 % (3 - difficulty.idx) == 0) attackerCountGoal--
                attackerCount = attackerCountGoal
            } else {
                attackerCount--
            }
        }
        headStartTicks = ticks
    }

    /** The play button: start on the title screen, play again after a loss. */
    fun play() {
        if (phase == Phase.LOST) reset()
        if (phase == Phase.READY) setPhase(Phase.PLAYING)
    }

    /** Start on the title screen, back to it after a loss (the desktop checks). */
    fun tapAction() {
        when (phase) {
            Phase.LOST -> reset()
            Phase.READY -> setPhase(Phase.PLAYING)
            Phase.PLAYING -> Unit  // no pause on mobile
        }
    }

    private fun setPhase(p: Phase) {
        phase = p
        listener?.invoke(p)
    }

    // ----------------------------------------------------------------- input

    /**
     * HARD RULE: the head physically rotates at most once per movement,
     * with no exceptions. The first turn intent of an inter-step window
     * rotates the head at once; every further intent before David moves
     * goes to the single queue slot (last one wins) and becomes the
     * heading right after the next step lands. A turn that would face a
     * wall or any cell of the snake's own tail is disregarded, so a
     * rotation can never aim at certain death; the same
     * checks run again when a queued turn is promoted. Same-direction
     * input is ignored and reversals are blocked while there is a tail
     * (original rule). Returns a tag for the debug log.
     */
    fun onSwipe(dir: Int, hold: Boolean = false): SwipeResult {
        if (phase != Phase.PLAYING) return SwipeResult("off")
        if (turnMode == TurnMode.STEP_NOW) return swipeNow(dir)
        if (turnMode != TurnMode.SCHED) return swipeStep(dir, hold)
        if (!rotatedSinceStep) {
            if (dir == headDir) return SwipeResult("same")
            if (tail.isNotEmpty() && dir == (headDir + 2) % 4) return SwipeResult("rev-block")
            val nx = nextX(headX, dir)
            val ny = nextY(headY, dir)
            if (!inBounds(nx, ny)) return SwipeResult("wall-block")
            if (isTailBlock(nx, ny)) return SwipeResult("tail-block")
            rotPrevDir = headDir
            headDir = dir
            rotatedSinceStep = true
            return SwipeResult("turn")
        }
        if (dir != headDir) {
            pendingDir = dir
            return SwipeResult("queued")
        }
        return SwipeResult("same")
    }

    /**
     * STEP modes (original Form1_KeyDown): ignore the current direction,
     * block a reversal while there is a tail, flush any armed step as an
     * immediate step, then arm a step for the very next tick. STEP_SAFE
     * also ignores a turn straight into the tail and never flushes into a
     * wall or the tail (it just re-aims the armed step instead).
     */
    private fun swipeStep(dir: Int, holdIn: Boolean): SwipeResult {
        if (dir == headDir) return SwipeResult("same")
        val hold = holdIn || (turnMode == TurnMode.STEP_WAIT && (keyCommand || turnStepped))
        if (hold) return swipeHold(dir)
        val safe = turnMode != TurnMode.STEP
        // STEP_SAFE: an armed step pinned at a wall/tail is re-aimed, not
        // flushed, so a reversal is judged against the way David last moved
        val pinned = keyCommand && safe && room(headDir, 1) == 0
        val ref = if (pinned) lastMoveDir else headDir
        if (tail.isNotEmpty() && dir == (ref + 2) % 4) return SwipeResult("rev-block")
        if (safe) {
            val nx = nextX(headX, dir)
            val ny = nextY(headY, dir)
            if (inBounds(nx, ny) && isTailBlock(nx, ny) && !(keyCommand && !pinned)) {
                return SwipeResult("tail-block")
            }
        }
        var tag = "step"
        if (keyCommand) {
            if (pinned) {
                tag = "re-aim"
            } else {
                val c = stepCounter
                step(true)
                stepCounter = c  // the original's flush leaves the counter alone
                turnStepped = true
                if (phase == Phase.LOST) return SwipeResult("flush-died")
                tag = "flush"
                if (safe && room(dir, 1) == 0) {
                    val nx = nextX(headX, dir)
                    val ny = nextY(headY, dir)
                    if (inBounds(nx, ny)) {
                        headDir = lastMoveDir
                        return SwipeResult("flush-tail-block")
                    }
                }
            }
        }
        headDir = dir
        keyCommand = true
        return SwipeResult(tag)
    }

    /** A held turn: after the pending turn's step if one is still to
     *  come, else a turn of the head only, David moving on the beat. */
    private fun swipeHold(dir: Int): SwipeResult {
        if (keyCommand) {
            pendingDir = dir     // applied right after that step, if legal then
            return SwipeResult("queued")
        }
        if (tail.isNotEmpty() && dir == (lastMoveDir + 2) % 4) return SwipeResult("rev-block")
        val nx = nextX(headX, dir)
        val ny = nextY(headY, dir)
        if (inBounds(nx, ny) && isTailBlock(nx, ny)) return SwipeResult("tail-block")
        headDir = dir
        return SwipeResult("rotate")
    }

    /** STEP_NOW: the turn and its step, at once. */
    private fun swipeNow(dir: Int): SwipeResult {
        if (dir == headDir) return SwipeResult("same")
        if (tail.isNotEmpty() && dir == (headDir + 2) % 4) return SwipeResult("rev-block")
        val nx = nextX(headX, dir)
        val ny = nextY(headY, dir)
        if (!inBounds(nx, ny)) return SwipeResult("wall-block")
        if (isTailBlock(nx, ny)) return SwipeResult("tail-block")
        headDir = dir
        step(true)
        turnStepped = true
        return SwipeResult("now")
    }

    data class SwipeResult(val tag: String)

    /** Ticks still to come before the one that makes David's next regular
     *  step (0 or less: the next tick makes it; at a wall it is withheld a
     *  little longer, see [movementTick]). */
    val ticksToStep: Int get() = stepCounter

    /** The next tick kills David if nothing changes: it takes him into his
     *  tail, or into a wall with the grace there used up. */
    val doomed: Boolean
        get() {
            if (phase != Phase.PLAYING || keyCommand || stepCounter > 0) return false
            val nx = nextX(headX, headDir)
            val ny = nextY(headY, headDir)
            return if (inBounds(nx, ny)) isTailBlock(nx, ny) else stepCounter <= -(3 - difficulty.idx)
        }

    /** The next tick brings David and a spear together if nothing changes. */
    val speared: Boolean
        get() {
            if (phase != Phase.PLAYING) return false
            var x = headX
            var y = headY
            if ((keyCommand || stepCounter <= 0) && inBounds(nextX(x, headDir), nextY(y, headDir))) {
                x = nextX(x, headDir)
                y = nextY(y, headDir)
            }
            return spears.any { it.x == x && it.y == y || nextX(it.x, it.dir) == x && nextY(it.y, it.dir) == y }
        }

    /** The regular step the next tick would make waits one tick more
     *  ([InputSession]'s help at the last moment). */
    fun delayStep() {
        stepCounter++
    }

    /** Nothing at all moves in the next tick (the same help, for a spear
     *  that is about to hit him). */
    fun rest() {
        resting = true
    }
    private var resting = false

    /** The side (a direction) on which the harp lies once David is [ahead]
     *  cells further on: its row or column crosses his way there. -1 if
     *  that is not where it crosses. */
    fun harpSide(ahead: Int): Int {
        if (harpX < 0) return -1
        val fx = nextX(0, headDir)
        val fy = nextY(0, headDir)
        val dx = harpX - headX
        val dy = harpY - headY
        val side = dy * fx - dx * fy             // > 0: to David's right
        if (dx * fx + dy * fy != ahead || side == 0) return -1
        return (headDir + (if (side > 0) 1 else 3)) % 4
    }

    /** A spear now in the air is in cell ([x], [y]) at the end of one of
     *  the ticks [from]..[to] from now (0: it is there already). */
    fun spearReaches(x: Int, y: Int, from: Int, to: Int): Boolean = spears.any { s ->
        val n = when (s.dir) {
            UP -> s.y - y
            DOWN -> y - s.y
            LEFT -> s.x - x
            else -> x - s.x
        }
        n in from..to && (if (s.dir == UP || s.dir == DOWN) s.x == x else s.y == y)
    }

    /** The cell [n] cells ahead of David. */
    fun aheadX(n: Int): Int = headX + nextX(0, headDir) * n
    fun aheadY(n: Int): Int = headY + nextY(0, headDir) * n

    /** The cell [n] cells ahead of David, or the one [side] cells from
     *  there in direction [d], is on the board and free of his tail. */
    fun free(n: Int, d: Int = headDir, side: Int = 0): Boolean {
        val x = aheadX(n) + nextX(0, d) * side
        val y = aheadY(n) + nextY(0, d) * side
        return inBounds(x, y) && !isTailBlock(x, y)
    }

    /** Direction of David's last actual step. */
    val movedDir: Int get() = lastMoveDir

    /** The heading the next input should be judged against: the queued
     *  turn if there is one, else the current heading. */
    val intendedDir: Int get() = if (pendingDir >= 0) pendingDir else headDir

    /** Free cells straight ahead of the head in [dir] (0 = wall or tail
     *  right there), counted up to [cap]. */
    fun room(dir: Int, cap: Int = 6): Int {
        var x = headX
        var y = headY
        var n = 0
        while (n < cap) {
            x = nextX(x, dir); y = nextY(y, dir)
            if (!inBounds(x, y) || blocks[x][y] == TAIL) break
            n++
        }
        return n
    }

    /** A cell blocks a turn if it holds any tail segment. The step checks
     *  the head's landing cell before the tail's last bit is removed
     *  (original order), so even the tail's end cell is lethal to enter
     *  and must block the turn. */
    private fun isTailBlock(nx: Int, ny: Int): Boolean = blocks[nx][ny] == TAIL

    /** Promote the queued turn to the heading, if legal right now. */
    private fun promotePendingDir() {
        val d = pendingDir
        if (d < 0) return
        pendingDir = -1
        if (d != headDir &&
            !(tail.isNotEmpty() && d == (headDir + 2) % 4) &&
            inBounds(nextX(headX, d), nextY(headY, d)) &&
            !isTailBlock(nextX(headX, d), nextY(headY, d))
        ) {
            rotPrevDir = headDir
            headDir = d
            rotatedSinceStep = true
        }
    }

    // ----------------------------------------------------------------- ticks

    /** One base tick. Runs while PLAYING, and keeps running after a loss
     *  (spears keep flying and attackers keep pelting the corpse). */
    fun tick() {
        if (phase != Phase.PLAYING && phase != Phase.LOST) return
        if (resting) {
            resting = false
            return
        }
        movementTick()
        attackerTick()
    }

    /** Original timer1 (110 ms): sparkle animation for the notes and harp. */
    fun animTick() {
        for (seg in tail) seg.toggleFrame()
        harpAnim.toggleFrame()
    }

    /** Original movment_Tick(sender, e). */
    private fun movementTick() {
        val byTurn = stepCounter > 0
        val due = stepCounter <= 0 || (keyCommand && turnMode != TurnMode.SCHED)
        if (due && phase == Phase.PLAYING) {
            val nx = nextX(headX, headDir)
            val ny = nextY(headY, headDir)
            // Wall grace: past the wall, the step is withheld until the
            // counter sinks to -(3 - difficulty), giving a last-moment out.
            // In SCHED, facing a wall by rotation is impossible, so this
            // state only arises from travel and the instant rotation is
            // always free to steer out of it.
            if (inBounds(nx, ny) || stepCounter <= -(3 - difficulty.idx)) {
                step(true)
                turnStepped = byTurn
            }
        }
        stepCounter--
        moveSpears()
    }

    /** Original movment_Tick(bool delet_last): one snake step. */
    private fun step(deleteLastIn: Boolean) {
        keyCommand = false
        if (phase == Phase.LOST) return
        stepCounter = 4
        lastMoveDir = headDir
        var deleteLast = deleteLastIn

        val lastX = headX
        val lastY = headY
        blocks[headX][headY] = if (tail.isNotEmpty()) TAIL else EMPTY

        headX = nextX(headX, headDir)
        headY = nextY(headY, headDir)
        if (!inBounds(headX, headY)) {
            lose("hit the wall")
            return
        }
        if (blocks[headX][headY] == HARP) {
            deleteLast = false
            score++
            respawnHarp()
        }
        if (blocks[headX][headY] == TAIL) {
            lose("ran into the tail")
            return
        }
        blocks[headX][headY] = HEAD

        if (deleteLast) {
            if (tail.isNotEmpty()) {
                val last = tail.removeAt(tail.size - 1)
                blocks[last.x][last.y] = EMPTY
                val seg = Segment(lastX, lastY)
                tail.add(0, seg)
                if (tail.size > 1) {
                    // The new neck segment inherits its neighbor's animation
                    // frame, advanced once (original snake_tail[0] copy).
                    seg.frame = tail[1].frame
                    seg.frameUp = tail[1].frameUp
                    seg.toggleFrame()
                }
            }
        } else {
            tail.add(0, Segment(lastX, lastY))
            // The original leaves this cell marked EMPTY when the very first
            // segment grows (it tests the tail length before inserting),
            // briefly letting the harp respawn under the tail tip. Marking it
            // TAIL here fixes that without changing anything else.
            blocks[lastX][lastY] = TAIL
        }

        // A fresh inter-step window begins; the queued turn (if any) becomes
        // the new heading now, one step after the instant turn.
        rotatedSinceStep = false
        promotePendingDir()
    }

    /** Original harp respawn: a free cell strictly farther than 4 from the
     *  head. Guarded against the (near-impossible) full-board case. */
    private fun respawnHarp() {
        var attempts = 0
        while (attempts < 5000) {
            val x = rng.nextInt(COLS)
            val y = rng.nextInt(ROWS)
            val dx = (x - headX).toDouble()
            val dy = (y - headY).toDouble()
            if (blocks[x][y] == EMPTY && sqrt(dx * dx + dy * dy) > 4.0) {
                harpX = x; harpY = y
                blocks[x][y] = HARP
                return
            }
            attempts++
        }
        // Fallback: any free cell at all.
        for (x in 0 until COLS) {
            for (y in 0 until ROWS) {
                if (blocks[x][y] == EMPTY) {
                    harpX = x; harpY = y
                    blocks[x][y] = HARP
                    return
                }
            }
        }
        harpX = -1; harpY = -1  // board is full -- nothing left to place
    }

    /** Original move_progectiles / figure.move_progectil. */
    private fun moveSpears() {
        var i = 0
        while (i < spears.size) {
            val s = spears[i]
            var removed = false
            if (blocks[s.x][s.y] != HEAD) {
                s.x = nextX(s.x, s.dir)
                s.y = nextY(s.y, s.dir)
                if (blocks[s.x][s.y] == HEAD && phase != Phase.LOST) lose("speared")
                if (!inBounds(nextX(s.x, s.dir), nextY(s.y, s.dir))) {
                    stickSpear(s)
                    spears.removeAt(i)
                    removed = true
                }
            } else if (phase != Phase.LOST) {
                lose("speared")
            }
            // else: the spear sits frozen in the corpse cell, as in the
            // original -- the fallen player slowly becomes a porcupine.
            if (!removed) i++
        }
        // ... with this many spines, however long the lose screen stays up
        while (phase == Phase.LOST && spears.size > MAX_SPINES) spears.removeAt(0)
    }

    private fun stickSpear(s: Spear) {
        s.stuck = true
        if (wallSpears.size >= MAX_WALL_SPEARS) {
            wallSpears.removeAt(0)
        }
        wallSpears.add(s)
    }

    /** Original timer2_Tick: wave scheduling + per-attacker state machine. */
    private fun attackerTick() {
        cont3 = if (cont3 < 3) cont3 + 1 else 0
        if (attackerCount == 0) {
            if (attackerCountGoal >= 20 && cont3 % (3 - difficulty.idx) == 0) {
                attackerCountGoal--
            }
            attackerCount = attackerCountGoal
            spawnWave(200 / attackerCountGoal - 2)
        } else {
            attackerCount--
        }

        var i = 0
        while (i < attackers.size) {
            val a = attackers[i]
            var removed = false
            if (a.count > 0) {
                a.count--
            } else {
                if (!a.vanishing && !a.throwing) {
                    a.throwing = true
                    a.count = 10
                } else if (!a.vanishing) {
                    a.throwing = false
                    a.vanishing = true
                    a.count = attackerCountGoal
                    spears.add(spearFrom(a))
                } else {
                    attackers.removeAt(i)
                    removed = true
                }
            }
            if (!removed) i++
        }
    }

    /** Original attaker.To_fig(): the spear starts on the attacker's edge
     *  cell, flying into the board. */
    private fun spearFrom(a: Attacker): Spear = when (a.wall) {
        UP -> Spear(a.pos, 0, DOWN)
        RIGHT -> Spear(COLS - 1, a.pos, LEFT)
        DOWN -> Spear(a.pos, ROWS - 1, UP)
        else -> Spear(0, a.pos, RIGHT)
    }

    /** Original ceat_random_attakers: aim ahead of the player with jitter,
     *  reflect to the far wall, claim a wall slot, avoid facing the wave's
     *  first attacker head-on -- with the original's retry relaxations. */
    private fun spawnWave(n: Int) {
        var waveFirstWall = 10  // original dir_1 sentinel
        for (round in 1..n) {
            var wall = 0
            var point = 0
            if (attackers.size < MAX_ATTACKERS) {
                var trys = 0
                while (true) {
                    wall = rng.nextInt(4)
                    var aimX = nextX(headX, headDir)
                    var aimY = nextY(headY, headDir)
                    if (phase == Phase.LOST) {
                        var inB = true
                        if (headX <= -1) { aimX = 0; inB = false }
                        if (headX >= COLS) { aimX = COLS - 1; inB = false }
                        if (headY <= -1) { aimY = 0; inB = false }
                        if (headY >= ROWS) { aimY = ROWS - 1; inB = false }
                        if (inB) { aimX = headX; aimY = headY }
                    }
                    point = if (wall == UP || wall == DOWN) {
                        if (headX != aimX) aimX + rng.nextInt(-1, 2) else aimX
                    } else {
                        if (headY != aimY) aimY + rng.nextInt(-1, 2) else aimY
                    }
                    if (trys >= 600) {
                        point = 5
                        wall = DOWN
                    }
                    if (isPointLegal(point, wall)) {
                        if (phase != Phase.LOST) wall = reflectIfNeeded(wall)
                        if ((!claimRoom(point, wall) && (wall + 2) % 4 != waveFirstWall) ||
                            trys >= 30
                        ) {
                            if (round == 1) waveFirstWall = wall
                            break
                        }
                    }
                    trys++
                }
            }
            attackers.add(Attacker(wall, point))
        }
    }

    /** Original math.Reflect_dir_if_needed: if the player is in this wall's
     *  half of the board, attack from the opposite wall instead. */
    private fun reflectIfNeeded(wall: Int): Int = when (wall) {
        UP -> {
            var py = headY
            if (headDir == UP) py--
            if (py < ROWS / 2) DOWN else UP
        }
        RIGHT -> {
            var px = headX
            if (headDir == RIGHT) px++
            if (px > COLS / 2) LEFT else RIGHT
        }
        DOWN -> {
            var py = headY
            if (headDir == DOWN) py++
            if (py > ROWS / 2) UP else DOWN
        }
        LEFT -> {
            var px = headX
            if (headDir == LEFT) px--
            if (px < COLS / 2) RIGHT else LEFT
        }
        else -> UP
    }

    /** Original is_attacker_room_tacken: claim-on-check, never released. */
    private fun claimRoom(point: Int, wall: Int): Boolean {
        val arr = when (wall) {
            UP -> roomTop
            RIGHT -> roomRight
            DOWN -> roomBottom
            else -> roomLeft
        }
        return if (arr[point]) {
            true
        } else {
            arr[point] = true
            false
        }
    }

    private fun isPointLegal(point: Int, wall: Int): Boolean =
        if (wall == UP || wall == DOWN) point in 0 until COLS
        else point in 0 until ROWS

    /** Why the last game ended ("hit the wall" / "ran into the tail" /
     *  "speared"); empty while no game has been lost. */
    var lostReason = ""
        private set

    private fun lose(reason: String) {
        if (phase == Phase.LOST) return
        lostReason = reason
        // The original wipes the board bitmap on death; pre-death wall spears
        // are never redrawn, so they vanish with the player.
        wallSpears.clear()
        setPhase(Phase.LOST)
    }

    // --------------------------------------------------------------- helpers

    private fun nextX(x: Int, dir: Int): Int = when (dir) {
        RIGHT -> x + 1
        LEFT -> x - 1
        else -> x
    }

    private fun nextY(y: Int, dir: Int): Int = when (dir) {
        DOWN -> y + 1
        UP -> y - 1
        else -> y
    }

    private fun inBounds(x: Int, y: Int): Boolean =
        x in 0 until COLS && y in 0 until ROWS
}
