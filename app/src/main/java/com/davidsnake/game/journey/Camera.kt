package com.davidsnake.game.journey

import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.min

/**
 * The view slides along with David without pinning him to a point: what it
 * follows is not David but the path under him. Every path cell has a focus,
 * worked out once: the middle of the path there, moved ahead along the way
 * and smoothed over the neighbouring cells. Stepping sideways across the
 * path to dodge a spear hardly moves the focus, so the world stays still;
 * walking on glides it. Rooms with a [Frame] are shown as a whole.
 *
 * The focus sits at [ANCHOR] of the view's width: the right of the screen
 * is under the steering thumb, so what matters stays left of it.
 *
 * Positions are in cells, with a cell's centre on the whole number.
 */
class Camera(private val g: JourneyGame) {

    companion object {
        const val ANCHOR = 0.36
        private const val PULL = 4.6         // spring rate, 1/s (critically damped)
        private const val REACH = 9          // cells looked at around a cell
        private const val SMOOTH = 30        // passes that even the focus out along the path
        private const val FAST = 8.0         // cells/s: the view never glides much faster than this
        private const val SOFT = 20.0        // cells/s2: and it takes 0.4 s to get that fast
    }

    private val w = g.map.w
    private val h = g.map.h
    private val fx = DoubleArray(w * h)
    private val fy = DoubleArray(w * h)

    var x = 0.0; private set
    var y = 0.0; private set
    var prevX = 0.0; private set
    var prevY = 0.0; private set
    private var vx = 0.0
    private var vy = 0.0
    /** A short shake, in cells. */
    var shake = 0.0

    init { field() }

    private fun field() {
        val cells = ArrayList<Int>()
        for (y in 0 until h) for (x in 0 until w) if (g.isPath(x, y)) cells.add(y * w + x)
        val stamp = IntArray(w * h) { -1 }
        val dist = IntArray(w * h)
        val q = IntArray(4 * REACH * REACH + 8)
        for (c in cells) {
            val cx = c % w; val cy = c / w
            var head = 0; var tail = 0
            q[tail++] = c; stamp[c] = c; dist[c] = 0
            var mx = 0.0; var my = 0.0; var mn = 0
            var ax = 0.0; var ay = 0.0; var an = 0
            val here = g.toGoal[c]
            while (head < tail) {
                val i = q[head++]
                val ix = i % w; val iy = i / w
                val d = dist[i]
                if (d <= 5) { mx += ix; my += iy; mn++ }
                if (g.toGoal[i] in 0 until here) { ax += ix - cx; ay += iy - cy; an++ }
                if (d == REACH) continue
                for (k in 0..3) {
                    val nx = ix + dx(k); val ny = iy + dy(k)
                    if (!g.isPath(nx, ny)) continue
                    val n = ny * w + nx
                    if (stamp[n] == c || tail == q.size) continue
                    stamp[n] = c; dist[n] = d + 1
                    q[tail++] = n
                }
            }
            val lx = if (an > 0) ax / an else 0.0
            val ly = if (an > 0) ay / an else 0.0
            fx[c] = mx / mn + (if (lx > 0) 0.35 * lx else 1.1 * lx)
            fy[c] = my / mn + 0.55 * ly
        }
        for (f in g.frames) for (y in f.y0..f.y1) for (x in f.x0..f.x1) if (g.isPath(x, y)) {
            // they are made for a phone's wide view: a narrower one keeps the room's
            // left wall in sight, and moves along where the room is wider than itself
            val still = min(f.fx, f.x0 - 1.5 + ANCHOR * g.viewW)
            fx[y * w + x] = max(still, x + 2.5 - (1 - ANCHOR) * g.viewW); fy[y * w + x] = f.fy
        }
        // smooth along the path, so that crossing from one cell to the next never jerks
        val nx = DoubleArray(w * h); val ny = DoubleArray(w * h)
        repeat(SMOOTH) {
            for (c in cells) {
                var sx = 0.0; var sy = 0.0; var n = 0
                val cx = c % w; val cy = c / w
                for (k in 0..3) {
                    val ax = cx + dx(k); val ay = cy + dy(k)
                    if (!g.isPath(ax, ay)) continue
                    val i = ay * w + ax
                    sx += fx[i]; sy += fy[i]; n++
                }
                nx[c] = if (n == 0) fx[c] else 0.4 * fx[c] + 0.6 * sx / n
                ny[c] = if (n == 0) fy[c] else 0.4 * fy[c] + 0.6 * sy / n
            }
            for (c in cells) { fx[c] = nx[c]; fy[c] = ny[c] }
        }
    }

    /** The focus of a path cell (for the checks). */
    fun focusX(cx: Int, cy: Int) = clampX(fx[cy * w + cx])
    fun focusY(cx: Int, cy: Int) = clampY(fy[cy * w + cx])

    private fun clampX(v: Double) = max(ANCHOR * g.viewW - 0.5, min(w - 0.5 - (1 - ANCHOR) * g.viewW, v))
    private fun clampY(v: Double) = max(g.viewH / 2 - 0.5, min(h - 0.5 - g.viewH / 2, v))

    private fun targetX(): Double = clampX(at(fx, g.headX, g.headY, g.headX))
    private fun targetY(): Double = clampY(at(fy, g.headX, g.headY, g.headY))

    /** The field at a point between cells: the path cells around it, by nearness. */
    private fun at(f: DoubleArray, px: Double, py: Double, def: Double): Double {
        val x0 = kotlin.math.floor(px).toInt(); val y0 = kotlin.math.floor(py).toInt()
        var s = 0.0; var n = 0.0
        for (yy in y0..y0 + 1) for (xx in x0..x0 + 1) {
            if (!g.isPath(xx, yy)) continue
            val k = (1 - kotlin.math.abs(px - xx)) * (1 - kotlin.math.abs(py - yy))
            if (k <= 0) continue
            s += k * f[yy * w + xx]; n += k
        }
        return if (n > 0) s / n else def
    }

    fun jump() {
        x = targetX(); y = targetY()
        prevX = x; prevY = y
        vx = 0.0; vy = 0.0
    }

    fun tick() {
        prevX = x; prevY = y
        val dt = JourneyGame.TICK_MS / 1000.0
        // far behind (out of a room, around a corner) it is pulled no harder than makes it glide at FAST
        val gx = targetX() - x; val gy = targetY() - y
        val far = hypot(gx, gy) * PULL / (2 * FAST)
        val k = if (far > 1) 1 / far else 1.0
        var ax = PULL * PULL * gx * k - 2 * PULL * vx
        var ay = PULL * PULL * gy * k - 2 * PULL * vy
        // and it sets off softly
        val hard = hypot(ax, ay) / SOFT
        if (hard > 1) { ax /= hard; ay /= hard }
        vx += ax * dt; vy += ay * dt
        x += vx * dt; y += vy * dt
        shake = max(0.0, shake - dt * 1.2)
    }

    /** Left and top edge of the view, [f] of the way into the current tick. */
    fun left(f: Double) = prevX + (x - prevX) * f - ANCHOR * g.viewW
    fun top(f: Double) = prevY + (y - prevY) * f - g.viewH / 2

    /** This cell is on the screen. */
    fun holds(cx: Double, cy: Double): Boolean {
        val l = x - ANCHOR * g.viewW
        val t = y - g.viewH / 2
        return cx > l + 0.4 && cx < l + g.viewW - 1.0 && cy > t + 0.4 && cy < t + g.viewH - 0.4
    }

    /** Saul standing in this cell would be seen: on screen and not under the
     *  steering thumb (the lower right). */
    fun shows(cx: Double, cy: Double): Boolean = holds(cx, cy) &&
        (cx < x + (0.72 - ANCHOR) * g.viewW || cy < y - 0.15 * g.viewH)
}
