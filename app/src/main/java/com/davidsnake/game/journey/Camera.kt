package com.davidsnake.game.journey

import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sqrt

/**
 * What part of the world is on the screen: the same piece of it for
 * everybody, [JourneySession.VIEW_W] x [JourneySession.VIEW_H] cells.
 *
 * The view stands still. Every place of the world has been given a position
 * of the view beforehand ([View]); when David walks out of the cells that
 * belong to the present one, it slides to the next and stands still again.
 * (A small world of the checks has no such positions: there the view moves
 * on when he comes near its edge.)
 *
 * [x] and [y] are its left and top edge, in cells, with a cell's centre on
 * the whole number.
 */
class Camera(private val g: JourneyGame) {

    companion object {
        private const val DT = JourneyGame.TICK_MS / 1000.0
        private const val EDGE = 2.5          // cells: so near the edge a view without a plan moves on
    }

    var x = 0.0; private set
    var y = 0.0; private set
    var prevX = 0.0; private set
    var prevY = 0.0; private set
    private var vx = 0.0
    private var vy = 0.0
    private var ax = 0.0
    private var ay = 0.0
    /** A short shake, in cells. */
    var shake = 0.0

    /** The view he is in (its number), or -1. */
    var at = -1; private set
    /** Where it rests, or is on its way to. */
    var goalX = 0.0; private set
    var goalY = 0.0; private set

    // --------------------------------------------------------------- one slide

    private var slideFor = 0                 // ticks it takes
    private var slideAt = 0                  // ticks done
    private val cx = DoubleArray(6)
    private val cy = DoubleArray(6)

    /** It is on the move from one place of rest to the next. */
    val sliding: Boolean get() = slideAt < slideFor
    /** ... and the game is to stand still meanwhile. */
    val waits: Boolean get() = sliding && g.how.yes("wait")

    /** Sets off for (tx, ty), from whatever move it is in, and comes to rest there. */
    private fun slideTo(tx: Double, ty: Double) {
        goalX = tx; goalY = ty
        val far = hypot(tx - x, ty - y)
        if (far < 0.01) return
        slideFor = max(1, (g.how["time"] * sqrt(far / 20).coerceIn(0.5, 1.3) / DT).toInt())
        slideAt = 0
        curve(cx, x, vx, ax, tx, slideFor * DT)
        curve(cy, y, vy, ay, ty, slideFor * DT)
    }

    /** The smoothest curve from (place, speed, push) to rest at [p1] after [t] seconds. */
    private fun curve(c: DoubleArray, p0: Double, v0: Double, a0: Double, p1: Double, t: Double) {
        val d = p1 - p0
        c[0] = p0; c[1] = v0; c[2] = a0 / 2
        c[3] = (20 * d - 12 * v0 * t - 3 * a0 * t * t) / (2 * t * t * t)
        c[4] = (-30 * d + 16 * v0 * t + 3 * a0 * t * t) / (2 * t * t * t * t)
        c[5] = (12 * d - 6 * v0 * t - a0 * t * t) / (2 * t * t * t * t * t)
    }

    private fun slideTick() {
        if (sliding) slideAt++
        if (!sliding) { x = goalX; y = goalY; vx = 0.0; vy = 0.0; ax = 0.0; ay = 0.0; return }
        val t = slideAt * DT
        fun p(c: DoubleArray) = c[0] + t * (c[1] + t * (c[2] + t * (c[3] + t * (c[4] + t * c[5]))))
        fun v(c: DoubleArray) = c[1] + t * (2 * c[2] + t * (3 * c[3] + t * (4 * c[4] + t * 5 * c[5])))
        fun a(c: DoubleArray) = 2 * c[2] + t * (6 * c[3] + t * (12 * c[4] + t * 20 * c[5]))
        x = p(cx); y = p(cy); vx = v(cx); vy = v(cy); ax = a(cx); ay = a(cy)
    }

    // ---------------------------------------------------------------- where to

    /** The view for the cell he is in: the one it has, as long as he is in its cells;
     *  of several others the one that goes on longest the way he is going. */
    private fun choose(): Int {
        val v = g.views
        if (at in v.indices && v[at].has(g.ox, g.oy)) return at
        var best = -1; var most = -1
        for (i in v.indices) {
            if (!v[i].has(g.ox, g.oy)) continue
            var n = 0
            while (n < 12 && v[i].has(g.ox + dx(g.dir) * (n + 1), g.oy + dy(g.dir) * (n + 1))) n++
            if (n > most) { most = n; best = i }
        }
        return best
    }

    private var toX = 0.0
    private var toY = 0.0

    /** Works out where it belongs: [toX], [toY]. */
    private fun think() {
        val i = choose()
        if (i >= 0) {
            at = i
            toX = g.views[i].left; toY = g.views[i].top
            return
        }
        at = -1
        // no plan for this place: it stays while he is well inside, else he comes into its middle
        val inside = g.headX > goalX + EDGE && g.headX < goalX + g.viewW - EDGE && g.headY > goalY + EDGE && g.headY < goalY + g.viewH - EDGE
        if (inside) { toX = goalX; toY = goalY; return }
        fun clamp(v: Double, size: Double, all: Int) = if (all <= size) (all - size) / 2 - 0.5 else min(all - 0.5 - size, max(-0.5, v))
        toX = clamp(g.headX - g.viewW / 2, g.viewW, g.map.w)
        toY = clamp(g.headY - g.viewH / 2, g.viewH, g.map.h)
    }

    /** At once where it belongs. */
    fun jump() {
        slideFor = 0; slideAt = 0
        vx = 0.0; vy = 0.0; ax = 0.0; ay = 0.0
        at = -1
        goalX = -1e9; goalY = -1e9
        think()
        goalX = toX; goalY = toY
        x = goalX; y = goalY
        prevX = x; prevY = y
    }

    /** For pictures of the world: it stands at view [i], wherever he is. */
    fun stand(i: Int) {
        slideFor = 0; slideAt = 0
        x = g.views[i].left; y = g.views[i].top
        goalX = x; goalY = y; prevX = x; prevY = y
    }

    fun tick() {
        prevX = x; prevY = y
        shake = max(0.0, shake - DT * 1.2)
        if (!waits) {
            think()
            if (toX != goalX || toY != goalY) slideTo(toX, toY)
        }
        slideTick()
    }

    /** Left and top edge of the view, [f] of the way into the current tick. */
    fun left(f: Double) = prevX + (x - prevX) * f
    fun top(f: Double) = prevY + (y - prevY) * f

    private fun holds(cx: Double, cy: Double, l: Double, t: Double): Boolean =
        cx > l + 0.4 && cx < l + g.viewW - 0.4 && cy > t + 0.4 && cy < t + g.viewH - 0.4

    /** This cell is on the screen, also where the view is sliding to. */
    fun holds(cx: Double, cy: Double): Boolean = holds(cx, cy, x, y) && (!sliding || holds(cx, cy, goalX, goalY))

    /** Saul standing in this cell would be seen: on screen, not under the steering
     *  thumb (the lower right), nor under the count and the buttons in the upper corners. */
    fun shows(cx: Double, cy: Double): Boolean {
        val px = cx - goalX; val py = cy - goalY
        return holds(cx, cy) && (px < 0.76 * g.viewW || py < 0.6 * g.viewH) && (py > 1.6 || px > 6.5 && px < g.viewW - 4.5)
    }
}
