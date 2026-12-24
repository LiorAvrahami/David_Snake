package com.davidsnake.game

import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.hypot
import kotlin.math.sin

/** What a recognizer may ask about the game while reading a stroke. */
interface GameInfo {
    /** Heading new input is judged against (a queued turn counts). */
    val heading: Int
    val hasTail: Boolean
    /** Free cells straight ahead of the head in a direction. */
    fun room(dir: Int): Int
    /** The game keeps a turn that can't be made yet until it can be (the
     *  journey's corridors); else a turn toward a blocked side is no turn. */
    val keepsTurns: Boolean get() = false
}

/** One command for the engine: a screen direction plus why it fired. */
data class Cmd(val dir: Int, val kind: String)

/**
 * Turns one finger's samples (positions in dp, times in ms) into turn
 * commands. One instance per arm; [down] starts a stroke, [move] feeds
 * every sample (historical ones included), [up] ends it.
 */
interface Recognizer {
    fun down(t: Long, x: Float, y: Float)
    fun move(t: Long, x: Float, y: Float, g: GameInfo): List<Cmd>
    fun up(t: Long, x: Float, y: Float, g: GameInfo): List<Cmd>

    /** For recognizers that decide when asked, once per game tick or once
     *  per display frame ([Arm.perFrame]): the commands to run just before
     *  the next tick, decided on the finger sample at [tickT]. */
    fun tick(g: GameInfo): List<Cmd> = NONE
    val tickT: Long get() = 0L
    /** Called once [tick]'s commands have run. */
    fun ticked(g: GameInfo) {}

    /** Everything needed to rebuild this recognizer, as a JSON object. */
    fun describe(): String
}

private val NONE = emptyList<Cmd>()

/** Direction vectors in screen space (y grows downward). */
private fun dirX(d: Int) = when (d) { GameEngine.RIGHT -> 1f; GameEngine.LEFT -> -1f; else -> 0f }
private fun dirY(d: Int) = when (d) { GameEngine.DOWN -> 1f; GameEngine.UP -> -1f; else -> 0f }

/** Signed angle (degrees) of (vx, vy) from (fx, fy); positive is clockwise
 *  on screen, i.e. to the right of the reference direction. */
private fun angleDeg(fx: Float, fy: Float, vx: Float, vy: Float): Double =
    Math.toDegrees(atan2((fx * vy - fy * vx).toDouble(), (fx * vx + fy * vy).toDouble()))

/**
 * A U-turn for a backward swipe while there is a tail (a plain reversal
 * would be blocked): turn to the side the swipe leans to by at least
 * [leanDp], else to the roomier side, never into a wall/tail when the
 * other side is open; then reverse.
 */
private fun uTurn(h: Int, vx: Float, vy: Float, g: GameInfo, leanDp: Float): List<Cmd> {
    val cross = dirX(h) * vy - dirY(h) * vx      // > 0: leans to David's right
    val right = (h + 1) % 4
    val left = (h + 3) % 4
    var side = if (cross > 0) right else left
    val other = if (cross > 0) left else right
    if (abs(cross) < leanDp && g.room(other) > g.room(side)) side = other
    if (g.room(side) == 0 && g.room(other) > 0) side = if (side == right) left else right
    return listOf(Cmd(side, "uturn"), Cmd((h + 2) % 4, "uturn"))
}

/**
 * The first commit's recognizer: once the finger is 42dp from the anchor
 * on either axis, the dominant axis is the command and the anchor jumps
 * to the finger. With [plus] (O-PLUS; the first commit had it off):
 *  - a clearly backward command while there is a tail becomes a U-turn
 *    instead of being blocked;
 *  - a flick, a stroke of at most [flickMs] that fired nothing, counts on
 *    lift once it moved [flickDp] (taps move under 10dp).
 */
class OriginalRecognizer(
    private val plus: Boolean = false,
    private val threshold: Float = 42f
) : Recognizer {
    private val flickDp = 12f
    private val flickMs = 250L
    private var ax = 0f
    private var ay = 0f
    private var x0 = 0f
    private var y0 = 0f
    private var t0 = 0L
    private var fired = false

    override fun down(t: Long, x: Float, y: Float) {
        ax = x; ay = y
        x0 = x; y0 = y; t0 = t
        fired = false
    }

    override fun describe(): String = Json().s("recognizer", "OriginalRecognizer")
        .s("source", "app/src/main/java/com/davidsnake/game/Recognizers.kt")
        .raw("plus", plus.toString()).f("threshold_dp", threshold)
        .f("flick_dp", flickDp).n("flick_ms", flickMs).toString()

    override fun move(t: Long, x: Float, y: Float, g: GameInfo): List<Cmd> {
        val dx = x - ax
        val dy = y - ay
        if (abs(dx) < threshold && abs(dy) < threshold) return NONE
        ax = x; ay = y
        fired = true
        return command(dx, dy, g, "orig")
    }

    override fun up(t: Long, x: Float, y: Float, g: GameInfo): List<Cmd> {
        if (!plus) return NONE
        val cmds = move(t, x, y, g)
        if (cmds.isNotEmpty() || fired || t - t0 > flickMs) return cmds
        val dx = x - x0
        val dy = y - y0
        if (abs(dx) < flickDp && abs(dy) < flickDp) return NONE
        return command(dx, dy, g, "flick")
    }

    /** The dominant axis of (dx, dy) as a command (or a U-turn, see above). */
    private fun command(dx: Float, dy: Float, g: GameInfo, kind: String): List<Cmd> {
        val dir = if (abs(dx) > abs(dy)) {
            if (dx > 0) GameEngine.RIGHT else GameEngine.LEFT
        } else {
            if (dy > 0) GameEngine.DOWN else GameEngine.UP
        }
        val h = g.heading
        if (plus && g.hasTail && dir == (h + 2) % 4) {
            // only a clearly backward swipe (within 35 degrees): a diagonal
            // half-backward one stays blocked, as in the original
            val back = -(dirX(h) * dx + dirY(h) * dy)
            if (abs(dirX(h) * dy - dirY(h) * dx) <= 0.7f * back) return uTurn(h, dx, dy, g, 8f)
        }
        return listOf(Cmd(dir, kind))
    }
}

/**
 * Reads swipes relative to David's heading, since only turns mean
 * anything: forward is a no-op and a reversal is impossible with a tail.
 *
 *  - Distance threshold scales with finger speed: [fastDp] for a flick
 *    (>= [fastSpeed] dp/s over the last [speedWinMs]), [slowDp] for a slow
 *    drag, linear in between. Displacement only counts from an anchor at
 *    most [anchorAgeMs] old, so resting jitter and slow drift never add up.
 *  - Within [forwardDeg] of the heading is "still forward"; past
 *    [backDeg] is "backward"; anything between turns to that side, once
 *    the sideways part alone reaches the threshold.
 *  - Backward with a tail is a U-turn (turn to the side the swipe leans
 *    to, or the roomier side, then reverse); without a tail, a reversal.
 *  - After a command, the next [cooldownMs] of motion is follow-through
 *    and ignored. A further command in the same stroke needs a real
 *    corner: at least [chainDp], bent [cornerDeg] from the last command.
 *    With [v2] (S2, after test 1 showed slow-drift fires and missed bends
 *    after a diagonal) it instead needs the finger moving at least
 *    [chainSpeed] and at least [chainSectorDeg] off the current heading.
 *  - On lift, a short stroke ([liftMaxMs]) that fired nothing is read
 *    whole at [liftDp], so quick flicks still count.
 */
class SmartRecognizer(
    private val v2: Boolean = false,
    val cooldownMs: Long = 150L
) : Recognizer {
    val fastDp = 8f
    val slowDp = 16f
    val fastSpeed = 400f
    val slowSpeed = 100f
    val speedWinMs = 50L
    val anchorAgeMs = 300L
    val forwardDeg = 30.0
    val backDeg = 160.0
    val backFactor = 1.5f
    val chainDp = 14f
    val cornerDeg = 50.0
    val chainSpeed = 200f
    val chainSectorDeg = 60.0
    val liftDp = 10f
    val liftMaxMs = 300L

    private var n = 0
    private var ts = LongArray(256)
    private var xs = FloatArray(256)
    private var ys = FloatArray(256)
    private var anchor = 0
    private var fired = 0
    private var fireT = 0L
    private var mx = 0f            // unit motion direction of the last command
    private var my = 0f

    override fun down(t: Long, x: Float, y: Float) {
        n = 0
        anchor = 0
        fired = 0
        add(t, x, y)
    }

    override fun describe(): String = Json().s("recognizer", "SmartRecognizer")
        .s("source", "app/src/main/java/com/davidsnake/game/Recognizers.kt")
        .raw("v2", v2.toString()).n("cooldown_ms", cooldownMs)
        .f("fast_dp", fastDp).f("slow_dp", slowDp).f("fast_speed", fastSpeed).f("slow_speed", slowSpeed)
        .n("speed_win_ms", speedWinMs).n("anchor_age_ms", anchorAgeMs)
        .f("forward_deg", forwardDeg.toFloat()).f("back_deg", backDeg.toFloat()).f("back_factor", backFactor)
        .f("chain_dp", chainDp).f("corner_deg", cornerDeg.toFloat()).f("chain_speed", chainSpeed)
        .f("chain_sector_deg", chainSectorDeg.toFloat()).f("lift_dp", liftDp).n("lift_max_ms", liftMaxMs)
        .toString()

    private fun add(t: Long, x: Float, y: Float) {
        if (n == ts.size) {
            ts = ts.copyOf(n * 2); xs = xs.copyOf(n * 2); ys = ys.copyOf(n * 2)
        }
        ts[n] = t; xs[n] = x; ys[n] = y
        n++
    }

    override fun move(t: Long, x: Float, y: Float, g: GameInfo): List<Cmd> {
        if (n == 0) { add(t, x, y); return NONE }
        add(t, x, y)
        val j = n - 1
        if (fired > 0 && t - fireT < cooldownMs) {
            anchor = j          // follow-through: the anchor rides along
            return NONE
        }
        while (anchor < j && t - ts[anchor] > anchorAgeMs) anchor++
        val vx = x - xs[anchor]
        val vy = y - ys[anchor]
        var thr = threshold(j)
        if (fired > 0) {
            thr = maxOf(thr, chainDp)
            if (v2) {
                if (speed(j) < chainSpeed) return NONE
                val h = g.heading
                if (abs(angleDeg(dirX(h), dirY(h), vx, vy)) < chainSectorDeg) return NONE
            } else if (abs(angleDeg(mx, my, vx, vy)) < cornerDeg) {
                return NONE
            }
        }
        val cmds = classify(vx, vy, thr, g, if (fired > 0) "chain" else "swipe")
        if (cmds.isEmpty()) return NONE
        val len = hypot(vx, vy)
        mx = vx / len; my = vy / len
        fired++
        fireT = t
        anchor = j
        return cmds
    }

    override fun up(t: Long, x: Float, y: Float, g: GameInfo): List<Cmd> {
        val cmds = move(t, x, y, g)
        if (cmds.isNotEmpty() || fired > 0 || n < 2 || t - ts[0] > liftMaxMs) return cmds
        return classify(xs[n - 1] - xs[0], ys[n - 1] - ys[0], liftDp, g, "lift")
    }

    /** Finger speed (dp/s) over the last [speedWinMs] at sample [j]. */
    private fun speed(j: Int): Float {
        var i = j
        while (i > 0 && ts[j] - ts[i - 1] <= speedWinMs) i--
        val dt = ts[j] - ts[i]
        return if (dt > 0) hypot(xs[j] - xs[i], ys[j] - ys[i]) * 1000f / dt else 0f
    }

    /** Speed-scaled distance threshold at sample [j]. */
    private fun threshold(j: Int): Float {
        val sp = speed(j)
        val k = ((sp - slowSpeed) / (fastSpeed - slowSpeed)).coerceIn(0f, 1f)
        return slowDp + (fastDp - slowDp) * k
    }

    private fun classify(vx: Float, vy: Float, thr: Float, g: GameInfo, kind: String): List<Cmd> {
        val len = hypot(vx, vy)
        if (len < thr) return NONE
        val h = g.heading
        val a = angleDeg(dirX(h), dirY(h), vx, vy)
        val absA = abs(a)
        if (absA <= forwardDeg) return NONE
        val right = (h + 1) % 4
        val left = (h + 3) % 4
        if (absA < backDeg) {
            if (len * sin(Math.toRadians(absA)) < thr) return NONE
            return listOf(Cmd(if (a > 0) right else left, kind))
        }
        if (len < thr * backFactor) return NONE
        val back = (h + 2) % 4
        if (!g.hasTail) return listOf(Cmd(back, "reverse"))
        return uTurn(h, vx, vy, g, 3f)
    }
}

/** A trained turn model's rule ([MlModel]): which inputs it reads and the
 *  best action for them. */
interface TurnModel {
    /** Reads the finger-speed input (18 inputs) or not (17). */
    val speed: Boolean

    /** 0 none, 1 right, 2 left, 3 back: the highest score, ties to the
     *  first; none unless that score is above [margin]. */
    fun best(f: DoubleArray, margin: Double = 0.0): Int
}

/** The linear model (ML-1 to ML-4): none = 0, right = wSide . f, left =
 *  wSide . mirror(f), back = wBack . sym(f); mirror negates the sideways
 *  inputs, sym zeroes them. */
class LinearTurnModel(private val wSide: DoubleArray, private val wBack: DoubleArray) : TurnModel {
    override val speed = true
    private val isSide = LearnedRecognizer.sideMask(speed)

    override fun best(f: DoubleArray, margin: Double): Int {
        var r = 0.0
        var l = 0.0
        var b = 0.0
        for (i in f.indices) {
            val side = isSide[i]
            r += wSide[i] * f[i]
            l += wSide[i] * (if (side) -f[i] else f[i])
            b += wBack[i] * (if (side) 0.0 else f[i])
        }
        var a = 0
        var v = margin
        if (r > v) { a = 1; v = r }
        if (l > v) { a = 2; v = l }
        if (b > v) a = 3
        return a
    }
}

/** The one-hidden-layer model (MNL1): h(x) = relu(w1 x + b1), none = 0,
 *  right = v . h(f), left = v . h(mirror(f)), never back. The same sums in
 *  the same order as the Python twin (tools/simlearn.py MlpPolicy), so the
 *  decisions match it exactly. */
class MlpTurnModel(
    private val w1: Array<DoubleArray>,
    private val b1: DoubleArray,
    private val v: DoubleArray,
    override val speed: Boolean = false
) : TurnModel {
    private val isSide = LearnedRecognizer.sideMask(speed)

    private fun score(f: DoubleArray): Double {
        var s = 0.0
        for (u in b1.indices) {
            val row = w1[u]
            var z = 0.0
            for (i in f.indices) z += row[i] * f[i]
            z += b1[u]
            s += v[u] * (if (z > 0.0) z else 0.0)
        }
        return s
    }

    override fun best(f: DoubleArray, margin: Double): Int {
        val r = score(f)
        val m = f.copyOf()
        for (i in m.indices) if (isSide[i]) m[i] = -m[i]
        val l = score(m)
        var a = 0
        var best = margin
        if (r > best) { a = 1; best = r }
        if (l > best) a = 2
        return a
    }
}

/**
 * How a [LearnedRecognizer] is read when it is asked on every display frame
 * (3 times as often as the game ticks it was trained to be asked at), with
 * its weights unchanged. Every number was chosen on recorded games; see
 * README, "Reading the finger every frame". Python twin:
 * tools/framereader.py.
 */
class Reading(
    /** After a turn, the next one in the same touch needs a score above
     *  this much, falling to 0 over [settleMs]: asked this often, a model
     *  would otherwise answer the end of the same bend twice. */
    val settle: Double = 8.0,
    val settleMs: Long = 100L,
    /** The side step. A swipe along David's heading that leans to one side
     *  asks to change lanes, and the model alone misses a third of them:
     *  a touch that has turned nothing yet and got [leanDp] from where it
     *  landed, [LEAN_FROM] to [LEAN_TO] (20 to 60 degrees) off the heading,
     *  turns to that side. */
    val leanDp: Double = 20.0,
    /** A light drag can lose contact and land again. A touch landing this
     *  soon after the last one lifted, this near, goes on with it: any
     *  touch within [blinkMs] and [blinkDp] (no real second swipe comes
     *  that soon), and one that had turned nothing and got nowhere (under
     *  [stubDp] from its landing) within [stubMs] and [stubNearDp]. */
    val blinkMs: Long = 55L,
    val blinkDp: Double = 60.0,
    val stubMs: Long = 120L,
    val stubNearDp: Double = 45.0,
    val stubDp: Double = 40.0
) {
    fun describe(): String = Json().s("asked", "every display frame, on the touch's latest sample")
        .f("settle", settle.toFloat()).n("settle_ms", settleMs)
        .f("lean_dp", leanDp.toFloat()).n("lean_from_deg", 20).n("lean_to_deg", 60)
        .n("blink_ms", blinkMs).f("blink_dp", blinkDp.toFloat())
        .n("stub_ms", stubMs).f("stub_near_dp", stubNearDp.toFloat()).f("stub_dp", stubDp.toFloat())
        .toString()

    companion object {
        /** Tangents of the side step's 20 and 60 degrees. */
        const val LEAN_FROM = 0.36397023426620234
        const val LEAN_TO = 1.7320508075688772
    }
}

/**
 * A trained model ([MlModel]: the linear formula of ML-1 to ML-4, or the
 * one-hidden-layer model of MNL1) over finger movement only, relative to
 * David's heading: none, right, left or (the linear models only) back, on
 * the latest finger sample. Without a [reading] it is asked once per game
 * tick, just before it, as it was trained; with one, on every display
 * frame, with that reading's rules around it. Positions are rounded to
 * 0.1 dp as the test file logs them, and all math is in doubles as in the
 * Python twin, so a recorded game replays exactly (tools/mlparity.py). The
 * full rule is in [MlModel.SPEC].
 */
class LearnedRecognizer(
    private val model: TurnModel = MlModel.MODEL,
    private val spec: String = MlModel.SPEC,
    private val reading: Reading? = null
) : Recognizer {
    private val nf = if (model.speed) NF else NF - 1

    private class Stroke {
        var n = 0
        var ts = LongArray(256)
        var xs = DoubleArray(256)
        var ys = DoubleArray(256)
        var lt = 0              // sample of the last turn (or touch-down)
        var fresh = false       // samples arrived since the last decision

        fun add(t: Long, x: Float, y: Float) {
            if (n == ts.size) {
                ts = ts.copyOf(n * 2); xs = xs.copyOf(n * 2); ys = ys.copyOf(n * 2)
            }
            ts[n] = t
            xs[n] = Math.round(x * 10f) / 10.0
            ys[n] = Math.round(y * 10f) / 10.0
            n++
            fresh = true
        }

        /** First sample in [0, end) at or after time [t]. */
        fun firstAtOrAfter(t: Long, end: Int): Int {
            var lo = 0
            var hi = end
            while (lo < hi) {
                val mid = (lo + hi) ushr 1
                if (ts[mid] < t) lo = mid + 1 else hi = mid
            }
            return lo
        }
    }

    private var cur: Stroke? = null         // the finger on the screen
    private val ended = ArrayDeque<Stroke>() // lifted or replaced, last samples undecided
    private var lifted: Stroke? = null      // the touch before, if it ended by lifting
    private var decided: Stroke? = null     // stroke of this tick's commands
    private var decidedH = 0
    private var decidedK = 0
    override var tickT = 0L
        private set

    override fun down(t: Long, x: Float, y: Float) {
        cur?.let { if (it.fresh) ended.addLast(it) }
        val before = lifted
        lifted = null
        cur = if (before != null && continues(before, t, x, y)) {
            ended.remove(before)
            before
        } else {
            Stroke()
        }.also { it.add(t, x, y) }
    }

    /** A touch landing at (x, y) goes on with [s], the one that just lifted
     *  ([Reading.blinkMs]). */
    private fun continues(s: Stroke, t: Long, x: Float, y: Float): Boolean {
        val r = reading ?: return false
        val k = s.n - 1
        val gap = t - s.ts[k]
        val dx = Math.round(x * 10f) / 10.0 - s.xs[k]
        val dy = Math.round(y * 10f) / 10.0 - s.ys[k]
        val away = dx * dx + dy * dy
        if (gap < 0) return false               // it was there before that one lifted
        if (gap <= r.blinkMs && away <= r.blinkDp * r.blinkDp) return true
        if (gap > r.stubMs || away > r.stubNearDp * r.stubNearDp || s.lt > 0) return false
        val sx = s.xs[k] - s.xs[0]
        val sy = s.ys[k] - s.ys[0]
        return sx * sx + sy * sy < r.stubDp * r.stubDp
    }

    override fun move(t: Long, x: Float, y: Float, g: GameInfo): List<Cmd> {
        cur?.add(t, x, y)
        return NONE
    }

    override fun up(t: Long, x: Float, y: Float, g: GameInfo): List<Cmd> {
        cur?.let {
            it.add(t, x, y)
            ended.addLast(it)
        }
        lifted = cur
        cur = null
        return NONE
    }

    override fun tick(g: GameInfo): List<Cmd> {
        decided = null
        // a lifted stroke's last samples first, one stroke per tick (or
        // frame); the finger now on the screen waits for the next one
        val s = ended.removeFirstOrNull() ?: cur ?: return NONE
        if (!s.fresh) return NONE
        s.fresh = false
        val k = s.n - 1
        val h = g.heading
        val f = features(s, k, h)
        val a = if (reading == null) model.best(f) else read(reading, s, k, h, f, g)
        if (a == 0) return NONE
        tickT = s.ts[k]
        decided = s
        decidedH = h
        decidedK = k
        return when (a) {
            1 -> listOf(Cmd((h + 1) % 4, "ml"))
            2 -> listOf(Cmd((h + 3) % 4, "ml"))
            else -> if (g.hasTail) {
                val j = s.firstAtOrAfter(s.ts[k] - 160, s.n)
                uTurnD(h, s.xs[k] - s.xs[j], s.ys[k] - s.ys[j], g)
            } else {
                listOf(Cmd((h + 2) % 4, "reverse"))
            }
        }
    }

    /** The model's answer with the [reading]'s rules around it. */
    private fun read(r: Reading, s: Stroke, k: Int, h: Int, f: DoubleArray, g: GameInfo): Int {
        val since = s.ts[k] - s.ts[s.lt]
        val margin = if (s.lt > 0 && since < r.settleMs) r.settle * (1.0 - since.toDouble() / r.settleMs) else 0.0
        var a = model.best(f, margin)
        val right = (h + 1) % 4
        val left = (h + 3) % 4
        if (a == 0 && s.lt == 0) {
            // the side step: a first swipe forward that leans to one side
            val dx = s.xs[k] - s.xs[0]
            val dy = s.ys[k] - s.ys[0]
            val fwd = dx * dirXd(h) + dy * dirYd(h)
            val side = dy * dirXd(h) - dx * dirYd(h)
            if (dx * dx + dy * dy >= r.leanDp * r.leanDp &&
                abs(side) >= Reading.LEAN_FROM * fwd && abs(side) <= Reading.LEAN_TO * fwd &&
                g.room(if (side > 0) right else left) > 0
            ) {
                a = if (side > 0) 1 else 2
            }
        }
        if (!g.keepsTurns && (a == 1 && g.room(right) == 0 || a == 2 && g.room(left) == 0)) {
            // no way there: a swipe back that begins at a wall (or along his
            // tail) starts its U-turn on the other side; else nothing is
            // turned, and the question stays open for the next sample
            val j = s.firstAtOrAfter(s.ts[k] - 160, s.n)
            val dx = s.xs[k] - s.xs[j]
            val dy = s.ys[k] - s.ys[j]
            val back = -(dx * dirXd(h) + dy * dirYd(h))
            val side = dy * dirXd(h) - dx * dirYd(h)
            val other = if (a == 1) left else right
            a = if (back > 0 && abs(side) <= Reading.LEAN_TO * back && g.room(other) > 0) 3 - a else 0
        }
        return a
    }

    override fun ticked(g: GameInfo) {
        val s = decided ?: return
        if (g.heading != decidedH) s.lt = decidedK
        decided = null
    }

    override fun describe(): String =
        if (reading == null) spec else spec.dropLast(1) + ",\"reading\":" + reading.describe() + "}"

    private fun features(s: Stroke, k: Int, h: Int): DoubleArray {
        val f = DoubleArray(nf)
        val fx = dirXd(h)
        val fy = dirYd(h)
        val rx = -fy
        val ry = fx
        val t = s.ts[k]
        val x = s.xs[k]
        val y = s.ys[k]
        var i = 0
        var j40 = k
        for (w in WIN_MS) {
            val j = s.firstAtOrAfter(t - w, k + 1)
            if (w == 40L) j40 = j
            val dx = x - s.xs[j]
            val dy = y - s.ys[j]
            val side = (dx * rx + dy * ry) / 20.0
            f[i++] = (dx * fx + dy * fy) / 20.0
            f[i++] = side
            f[i++] = abs(side)
        }
        if (model.speed) {
            val dt = t - s.ts[j40]
            f[i++] = if (dt > 0) hypot(x - s.xs[j40], y - s.ys[j40]) * 2.0 / dt else 0.0
        }
        val lt = s.lt
        val dx = x - s.xs[lt]
        val dy = y - s.ys[lt]
        val side = (dx * rx + dy * ry) / 40.0
        f[i++] = minOf(t - s.ts[lt], 400L) / 400.0
        f[i++] = (dx * fx + dy * fy) / 40.0
        f[i++] = side
        f[i++] = abs(side)
        f[i] = 1.0
        return f
    }

    /** [uTurn] in doubles, as tools/recognizers.py u_turn (lean 3 dp). */
    private fun uTurnD(h: Int, vx: Double, vy: Double, g: GameInfo): List<Cmd> {
        val cross = dirXd(h) * vy - dirYd(h) * vx
        val right = (h + 1) % 4
        val left = (h + 3) % 4
        var side = if (cross > 0) right else left
        val other = if (cross > 0) left else right
        if (abs(cross) < 3.0 && g.room(other) > g.room(side)) side = other
        if (g.room(side) == 0 && g.room(other) > 0) side = if (side == right) left else right
        return listOf(Cmd(side, "uturn"), Cmd((h + 2) % 4, "uturn"))
    }

    companion object {
        private val WIN_MS = longArrayOf(40L, 80L, 160L, 300L)
        /** Inputs with the finger-speed one (3 per window, speed, 4 since the last turn, bias). */
        const val NF = 18

        /** Which of a model's inputs are sideways (negated for the left-turn score). */
        fun sideMask(speed: Boolean): BooleanArray {
            val n = if (speed) NF else NF - 1
            return BooleanArray(n).also { for (i in intArrayOf(1, 4, 7, 10, n - 3)) it[i] = true }
        }

        private fun dirXd(d: Int) = when (d) { GameEngine.RIGHT -> 1.0; GameEngine.LEFT -> -1.0; else -> 0.0 }
        private fun dirYd(d: Int) = when (d) { GameEngine.DOWN -> 1.0; GameEngine.UP -> -1.0; else -> 0.0 }
    }
}
