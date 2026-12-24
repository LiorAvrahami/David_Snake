package com.davidsnake.game

import kotlin.math.abs
import kotlin.math.hypot

/**
 * The input path between the finger and the engine, free of Android so it
 * runs unchanged in desktop checks: feeds one finger's strokes (dp, ms)
 * to the arm's recognizer, applies the commands, runs the engine's ticks,
 * and writes the test-file lines ([lab]) for a recorded game.
 *
 * With an arm that is read every display frame ([Arm.perFrame], turn mode
 * STEP_NOW) the view calls [frame] once per frame, before the ticks due in
 * it. A turn is then made in the frame it is read in, with three exceptions:
 *  - it keeps [APART_MS] from David's step before it, so that every step
 *    is seen, but never past the next tick, and only one turn a tick: the
 *    game goes through the states it would if turns waited for the tick;
 *  - asked for one cell too early for a harp, it waits for the step into
 *    the harp's row or column ([early]);
 *  - and the other way round, a step about to leave the harp's row or
 *    column, or to kill David, and a spear about to hit him, wait a moment
 *    for a finger that is already on its way ([help]).
 * The last two are the game being forgiving, not the reading of the finger:
 * [Arm.forgiving] turns them off. Both are logged, and tools/framereader.py
 * does the same.
 */
class InputSession(
    val engine: GameEngine,
    private val lab: (String) -> Unit
) {

    companion object {
        /** A tap: the finger up within [TAP_MS] of landing, never [TAP_DP]
         *  from where it landed. A double tap, which marks the moment: a
         *  second tap landing within [DOUBLE_MS] of the first one's lift, on
         *  the same spot, within [DOUBLE_DP]. The spot is what tells it from
         *  a light drag whose contact flickers: that gives short touches too,
         *  but each lands further along (about 20 dp in a recording). */
        const val TAP_MS = 300L
        const val TAP_DP = 12f
        const val DOUBLE_MS = 300L
        const val DOUBLE_DP = 15f

        /** A turn's step comes at least this long after David's step before
         *  it: 3 frames at 60 Hz. Closer, two steps look like one diagonal
         *  jump. */
        const val APART_MS = 45L
        /** A turn toward the harp waits for the harp's row or column when
         *  the step into it is due within this many ticks. Of the recorded
         *  turns made one tick early three quarters were meant for it; of
         *  those made two ticks early not many more than half, and a turn
         *  that waits for nothing feels slow. */
        const val EARLY_TICKS = 1
        /** The step out of the harp's row or column waits up to this many
         *  ticks for a finger moving toward the harp's side. */
        const val LATE_TICKS = 2
        /** The step that would kill David in a wall or his tail waits up to
         *  this many ticks for a finger that has just landed or is moving
         *  another way. */
        const val SAVE_TICKS = 3
        /** When a spear is about to hit him, the whole game waits this many
         *  ticks for such a finger. In the recorded games one tick saves 10
         *  of 164, and more ticks save no more. */
        const val SPEAR_TICKS = 1
        /** "Moving": this far (0.1 dp) over the last [STIR_MS]. */
        const val STIR = 30
        const val STIR_MS = 40L
        private const val TRAIL = 32
    }

    var arm: Arm = Arms.DEFAULT
        private set
    /** App version, logged with every recorded game. */
    var appVersion = "?"
    private var recognizer: Recognizer = arm.make()
    private val info = object : GameInfo {
        override val heading get() = held?.dir ?: engine.intendedDir
        override val hasTail get() = engine.tail.isNotEmpty()
        override fun room(dir: Int) = engine.room(dir)
    }

    /** Game being recorded (0 = none). */
    var playNo = 0
        private set
    private var playStartT = 0L
    private var playStrokes = 0
    private var playCmds = 0

    // the current stroke
    private var inStroke = false
    private var t0 = 0L
    private var strokePlay = 0
    private var live = false
    private var downX = 0f
    private var downY = 0f
    private var lastT = 0L
    private var lastX = 0f
    private var lastY = 0f
    /** Farthest the finger got from where it landed (dp). */
    var maxDist = 0f
        private set
    /** Commands the current stroke produced. */
    var strokeCmds = 0
        private set
    private val pts = StringBuilder()
    private val heads = StringBuilder()
    private val ticks = StringBuilder()
    private var ptT = 0L
    private var ptX = 0
    private var ptY = 0
    private var tk0 = 0
    private var ptTick = 0
    private var fr0 = 0
    private var ptFrame = 0
    private val frs = StringBuilder()

    // STEP_NOW: the turn read and not made yet, and what it waits for
    private var held: Cmd? = null
    private var heldT = 0L                         // the finger sample it was read on
    private var heldTk = 0                         // game ticks done then
    private var heldForHarp = false                // until David's next step
    private var heldSteps = 0                      // his steps by then
    private var steps = 0                          // David's steps in this game
    private var stepAt = 0L                        // the frame time of the last one
    private var turnTk = -1                        // game ticks done when a turn last moved him
    private var waited = 0                         // ticks his next step has been held up
    private var rested = 0                         // ticks the whole game has waited since his last step
    private var frameT = 0L
    private var frameNo = 0                        // display frames since the game started
    private val frames = StringBuilder()           // ticks run in each of them
    private val frameDts = StringBuilder()         // and the time since the one before
    private var frameTicks = 0
    private var frameT0 = 0L
    private var frameLogT = 0L
    // the touch's latest samples, for the rules (0.1 dp, as logged)
    private val trailT = LongArray(TRAIL)
    private val trailX = IntArray(TRAIL)
    private val trailY = IntArray(TRAIL)
    private var trailN = 0
    private var newsTk = 0                         // game ticks done at the latest sample

    private var tickNo = 0                         // game ticks since the game started
    private val knownSpears = HashSet<GameEngine.Spear>()   // by identity

    // the last tap during a recorded game, waiting for a second one
    private var tapPlay = 0
    private var tapDownT = 0L
    private var tapUpT = 0L
    private var tapX = 0f
    private var tapY = 0f
    private var tapTk = 0
    /** The recorded game that just ended: a double tap on its lose screen
     *  still marks it (0: none). */
    private var endedPlayNo = 0
    /** Marks (double taps) in the current recorded game, lose screen included. */
    var marks = 0
        private set
    /** The stroke that just ended was the second tap of a mark. */
    var strokeMarked = false
        private set
    /** Called when a double tap marks the moment: its time and where the
     *  first tap landed (dp), for the screen's feedback. */
    var onMark: ((t: Long, x: Float, y: Float) -> Unit)? = null

    // ------------------------------------------------------------ games

    /** A game starts with [a]; [n] > 0 records it as test game n. */
    fun startPlay(a: Arm, n: Int, armN: Int, t: Long, wall: String) {
        arm = a
        engine.turnMode = a.mode
        recognizer = a.make()
        inStroke = false       // a finger already on the screen has to land anew
        playNo = n
        tickNo = 0
        held = null
        steps = 0
        waited = 0
        rested = 0
        turnTk = -1
        stepAt = Long.MIN_VALUE / 2
        frameNo = 0
        frameTicks = 0
        frames.setLength(0)
        frameDts.setLength(0)
        marks = 0
        tapPlay = 0
        endedPlayNo = 0
        knownSpears.clear()
        knownSpears.addAll(engine.spears)
        if (n > 0) {
            playStartT = t
            playStrokes = 0; playCmds = 0
            lab(LabLog.play(n, a, armN, t, wall, appVersion, LabLog.headStart(engine)))
            lab(LabLog.model(n, a, appVersion))
        }
    }

    /** The game was lost; returns true if it was a recorded one. */
    fun endPlay(t: Long): Boolean {
        if (playNo == 0) return false
        if (frameNo > 0) lab(LabLog.frames(playNo, frameT0, "$frames$frameTicks", frameDts.toString()))
        lab(LabLog.death(playNo, t, tickNo, engine))
        lab(LabLog.playEnd(playNo, arm, t, engine.score, t - playStartT,
            engine.lostReason, playStrokes, playCmds))
        endedPlayNo = playNo
        playNo = 0
        return true
    }

    fun abortPlay(t: Long, why: String) {
        if (playNo == 0) return
        lab(LabLog.abort(playNo, t, why))
        playNo = 0
        endedPlayNo = 0
    }

    /** One display frame, before the ticks due in it: reads the finger and
     *  makes the turn it asks for. [vsync] is the frame's own time (ms), by
     *  which steps are kept apart. For arms read every frame. */
    fun frame(vsync: Long) {
        if (!arm.perFrame || engine.phase != GameEngine.Phase.PLAYING) return
        if (playNo > 0) {
            if (frameNo > 0) {
                frames.append(minOf(frameTicks, 9))
            } else {
                frameT0 = vsync
                frameLogT = vsync
            }
            frameDts.append(LabLog.frameDt(vsync - frameLogT))
            frameLogT = vsync
        }
        frameNo++
        frameTicks = 0
        frameT = vsync
        if (held == null) {
            // a U-turn is two side turns read one after the other, so the
            // first command is all there is
            val c = recognizer.tick(info).firstOrNull() ?: return
            held = c
            heldT = recognizer.tickT
            heldTk = tickNo
            heldSteps = steps
            heldForHarp = arm.forgiving && early(c.dir)
            recognizer.ticked(info)          // the turn counts as made from here on
        }
        if (vsync - stepAt >= APART_MS) makeHeld()
    }

    /** Makes the held turn, unless it has to wait for more than the time
     *  since the last step. */
    private fun makeHeld() {
        val c = held ?: return
        if (turnTk == tickNo) return                       // one turn a tick
        if (heldForHarp && steps == heldSteps && tickNo - heldTk <= EARLY_TICKS) return
        held = null
        apply(listOf(c), heldT)
    }

    /** The turn to [d], just read, comes one cell too early for the harp: the
     *  harp lies on that side, its row or column crosses David's way in the
     *  next cell, and he is about to step there. It waits for that step,
     *  unless the way is blocked or a spear is about to come by. */
    private fun early(d: Int): Boolean {
        val n = engine.ticksToStep
        return n in 0 until EARLY_TICKS && engine.harpSide(1) == d &&
            engine.free(1) && engine.free(1, d, 1) &&
            !engine.spearReaches(engine.headX, engine.headY, 0, n + 1) &&
            !engine.spearReaches(engine.aheadX(1), engine.aheadY(1), n, n + 3)
    }

    /** Just before a tick: the step it would make waits one tick more if the
     *  finger is already on its way to a turn the step would spoil. */
    private fun help(t: Long) {
        if (held != null || !inStroke || tickNo - newsTk > 1) return
        // where the finger went lately
        var j = trailN - 1
        val k = j
        while (j > 0 && k - j < TRAIL - 1 && trailT[k % TRAIL] - trailT[(j - 1) % TRAIL] <= STIR_MS) j--
        val dx = trailX[k % TRAIL] - trailX[j % TRAIL]
        val dy = trailY[k % TRAIL] - trailY[j % TRAIL]
        val far = dx * dx + dy * dy >= STIR * STIR
        val way = if (abs(dx) > abs(dy)) {
            if (dx > 0) GameEngine.RIGHT else GameEngine.LEFT
        } else {
            if (dy > 0) GameEngine.DOWN else GameEngine.UP
        }
        val why = when {
            engine.doomed ->
                if (waited < SAVE_TICKS && (far && way != engine.headDir || tickNo - tk0 <= 1)) "save" else return
            engine.speared ->
                if (rested < SPEAR_TICKS && (far && way != engine.headDir || tickNo - tk0 <= 1)) "spear" else return
            engine.ticksToStep <= 0 && waited < LATE_TICKS && far && engine.harpSide(0) == way &&
                engine.free(1) && engine.free(0, way, 1) &&
                !engine.spearReaches(engine.headX, engine.headY, 0, 3) -> "harp"
            else -> return
        }
        if (why == "spear") {
            engine.rest()
            rested++
        } else {
            engine.delayStep()
            waited++
        }
        if (playNo > 0) lab(LabLog.wait(playNo, t, tickNo, why))
    }

    /** One engine tick at time [t], logging what it moved. A recognizer
     *  that decides per tick does so first. */
    fun tick(t: Long) {
        if (engine.phase == GameEngine.Phase.PLAYING) {
            if (arm.perFrame) {
                makeHeld()                   // a turn kept apart from a step waits no longer
                if (arm.forgiving && engine.phase == GameEngine.Phase.PLAYING) help(t)
                frameTicks++
            } else {
                val cmds = recognizer.tick(info)
                if (cmds.isNotEmpty()) apply(cmds, recognizer.tickT)
                recognizer.ticked(info)
            }
        }
        val hx = engine.headX
        val hy = engine.headY
        val sc = engine.score
        tickNo++               // first, so a death inside this tick carries it
        engine.tick()
        if (playNo > 0) {
            for (s in engine.spears) if (s !in knownSpears) lab(LabLog.spear(playNo, t, tickNo, s))
        }
        knownSpears.clear()
        knownSpears.addAll(engine.spears)
        logMoves(t, hx, hy, sc, false)
    }

    private fun logMoves(t: Long, hx: Int, hy: Int, sc: Int, flush: Boolean) {
        if (engine.headX != hx || engine.headY != hy) {
            steps++
            stepAt = frameT
            waited = 0
            rested = 0
            if (flush) turnTk = tickNo
        }
        if (playNo == 0) return
        if (engine.headX != hx || engine.headY != hy) lab(LabLog.step(playNo, t, tickNo, engine, flush))
        if (engine.score != sc) lab(LabLog.harp(playNo, t, engine.score, engine))
    }

    // ---------------------------------------------------------- strokes

    fun down(t: Long, x: Float, y: Float) {
        inStroke = true
        t0 = t
        strokePlay = playNo
        live = engine.phase == GameEngine.Phase.PLAYING
        downX = x; downY = y
        lastT = t; lastX = x; lastY = y
        maxDist = 0f
        strokeCmds = 0
        pts.setLength(0); heads.setLength(0); ticks.setLength(0)
        ptT = t; ptX = 0; ptY = 0
        tk0 = tickNo; ptTick = tickNo
        fr0 = frameNo; ptFrame = frameNo
        frs.setLength(0)
        trailN = 0
        point(t, x, y)
        recognizer.down(t, x, y)
    }

    fun move(tIn: Long, x: Float, y: Float) {
        if (!inStroke) return
        val t = maxOf(tIn, lastT)
        track(t, x, y)
        if (engine.phase == GameEngine.Phase.PLAYING) {
            live = true
            if (strokePlay == 0) strokePlay = playNo
        }
        apply(recognizer.move(t, x, y, info), t)
    }

    /** Ends the stroke: [how] is up (finger lifted at x, y), cancel, or
     *  steal (another finger took over). */
    fun end(tIn: Long, how: String, x: Float, y: Float) {
        if (!inStroke) return
        val t = maxOf(tIn, lastT)
        if (how == "up") {
            track(t, x, y)
            apply(recognizer.up(t, x, y, info), t)
        }
        inStroke = false
        if (strokePlay > 0 && live) {
            if (strokePlay == playNo) playStrokes++
            lab(LabLog.stroke(strokePlay, t0, how, pts.toString(), heads.toString(), tk0, ticks.toString(),
                fr0, if (arm.perFrame) frs.toString() else ""))
        }
        tap(t, how)
    }

    /** A double tap marks the moment, during a recorded game or on its
     *  lose screen (a "mark" line: the player points out something, usually
     *  the move just before, or the last one). During the game the taps
     *  themselves are strokes like any other, logged and read by the
     *  recognizer as usual. */
    private fun tap(t: Long, how: String) {
        strokeMarked = false
        val play = when {
            live && strokePlay > 0 && strokePlay == playNo -> playNo
            !live && strokePlay == 0 && engine.phase == GameEngine.Phase.LOST -> endedPlayNo
            else -> 0
        }
        val isTap = play > 0 && how == "up" && t - t0 <= TAP_MS && maxDist <= TAP_DP
        if (!isTap) {
            tapPlay = 0
            return
        }
        if (tapPlay == play && t0 - tapUpT <= DOUBLE_MS &&
            hypot(downX - tapX, downY - tapY) <= DOUBLE_DP
        ) {
            marks++
            strokeMarked = true
            lab(LabLog.mark(play, tapDownT, tapTk, t0, tk0, tapX, tapY, afterDeath = playNo == 0))
            onMark?.invoke(t, tapX, tapY)
            tapPlay = 0
        } else {
            tapPlay = play
            tapDownT = t0; tapUpT = t
            tapX = downX; tapY = downY
            tapTk = tk0
        }
    }

    private fun track(t: Long, x: Float, y: Float) {
        lastT = t; lastX = x; lastY = y
        val d = hypot(x - downX, y - downY)
        if (d > maxDist) maxDist = d
        point(t, x, y)
    }

    /** Compact sample log: dt,x,y (ms, 0.1dp), the heading the recognizer
     *  judged it against, and the game ticks done and the frames begun since
     *  the last sample (a digit each, or (n) from 10 on). */
    private fun point(t: Long, x: Float, y: Float) {
        val qx = Math.round(x * 10f)
        val qy = Math.round(y * 10f)
        if (pts.isNotEmpty()) pts.append(';')
        pts.append(t - ptT).append(',').append(qx).append(',').append(qy)
        heads.append(LabLog.dirLetter(info.heading))
        count(ticks, tickNo - ptTick)
        count(frs, frameNo - ptFrame)
        ptT = t; ptX = qx; ptY = qy; ptTick = tickNo; ptFrame = frameNo
        trailT[trailN % TRAIL] = t; trailX[trailN % TRAIL] = qx; trailY[trailN % TRAIL] = qy
        trailN++
        newsTk = tickNo
    }

    private fun count(to: StringBuilder, n: Int) {
        if (n < 10) to.append(n) else to.append('(').append(n).append(')')
    }

    private fun apply(cmds: List<Cmd>, t: Long) {
        for ((i, c) in cmds.withIndex()) {
            if (engine.phase != GameEngine.Phase.PLAYING) return
            val hd = engine.headDir
            val ihd = engine.intendedDir
            val hx = engine.headX
            val hy = engine.headY
            val sc = engine.score
            val p = playNo
            val board = if (p > 0) LabLog.board(engine) else ""
            if (p > 0) playCmds++
            val hold = arm.holdUTurn && c.kind == "uturn" && i == 1
            val r = engine.onSwipe(c.dir, hold)   // may end the game (and the play)
            strokeCmds++
            if (p > 0) {
                lab(LabLog.cmd(p, t, tickNo, c, r.tag, hd, ihd, engine.headDir, hx, hy, board,
                    if (arm.perFrame) frameNo else -1, if (heldForHarp && arm.perFrame) "harp" else ""))
            }
            if (p > 0 && playNo > 0 || arm.perFrame) logMoves(t, hx, hy, sc, true)
        }
    }
}
