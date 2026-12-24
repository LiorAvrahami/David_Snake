package com.davidsnake.game.journey

import kotlin.math.abs
import kotlin.math.floor
import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.min
import kotlin.math.round
import kotlin.math.sqrt

/**
 * What part of the world is on the screen. The player chooses how it moves
 * ([Settings]):
 *
 *  - SLIDE: it stands still. When too little of the way ahead is left in it,
 *    it slides on in one soft move, to where the longest piece of the coming
 *    way fits in, and stands still again.
 *  - SCREENS: the world lies in fixed screens, side by side. When he walks
 *    out of one, the view slides to the next.
 *  - BOX: it stands still while he is inside a box in its middle, and is
 *    pushed along when he walks against the box's side.
 *  - GLIDE: it follows not David but the path under him. Every path cell has
 *    a focus: the middle of the path there, moved ahead along the way and
 *    evened out. Stepping sideways hardly moves it; walking on glides it.
 *
 * SLIDE and GLIDE show a place with a [Frame] as a whole. The focus sits at
 * [ANCHOR] of the view's width: the right of the screen is under the steering
 * thumb, so what matters stays left of it.
 *
 * Positions are in cells, with a cell's centre on the whole number.
 */
class Camera(private val g: JourneyGame) {

    companion object {
        const val ANCHOR = 0.36
        const val PAST = 4.0                 // cells it may show beyond the end of the world
        private const val THUMB = 0.18       // of the width: what lies under the thumb
        private const val UPRIGHT = 0.6      // up and down there is less room than sideways: distances count this much
        private const val REACH = 9          // cells looked at around a cell
        private const val SMOOTH = 30        // passes that even the focus out along the path
        private const val SOFT = 20.0        // cells/s2: a gliding view takes 0.4 s to get fast
        private const val WAY = 70           // cells of the coming way looked at
        private const val ROOMS = 14         // cells ahead of which the frames count
        private const val SOON = 9           // cells: a room that near is slid to right away
        private const val PAUSE = 90         // ticks it rests at least, unless he is close to the edge
        private const val DT = JourneyGame.TICK_MS / 1000.0
    }

    private val w = g.map.w
    private val h = g.map.h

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

    private var how = Settings.STANDARD
    private var kind = how.word("camera")

    /** The player has chosen anew: the view is at once where it belongs. */
    fun set(s: Settings) {
        how = s
        kind = s.word("camera")
        jump()
    }

    // where it rests, or is on its way to (in BOX: where the box is)
    var goalX = 0.0; private set
    var goalY = 0.0; private set

    private fun clampX(v: Double) = max(ANCHOR * g.viewW - 0.5, min(w - 0.5 + PAST - (1 - ANCHOR) * g.viewW, v))
    private fun clampY(v: Double) = max(g.viewH / 2 - 0.5, min(h - 0.5 - g.viewH / 2, v))

    // --------------------------------------------------------------- one slide

    private var slideFor = 0                 // ticks it takes
    private var slideAt = 0                  // ticks done
    private var restAt = -999                // when it last came to rest
    private val cx = DoubleArray(6)
    private val cy = DoubleArray(6)

    /** It is on the move from one place of rest to the next. */
    val sliding: Boolean get() = slideAt < slideFor
    /** ... and the game is to stand still meanwhile. */
    val waits: Boolean get() = sliding && how.yes(if (kind == Settings.SLIDE) "wait" else "wait1")

    /** Sets off for (tx, ty), from whatever move it is in, and comes to rest there. */
    private fun slideTo(tx: Double, ty: Double, seconds: Double) {
        goalX = tx; goalY = ty
        val far = hypot(tx - x, ty - y)
        slideFor = max(1, (seconds * sqrt(far / 14).coerceIn(0.6, 1.4) / DT).toInt())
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
        if (sliding) { slideAt++; restAt = g.now }
        if (!sliding) { x = goalX; y = goalY; vx = 0.0; vy = 0.0; ax = 0.0; ay = 0.0; return }
        val t = slideAt * DT
        fun p(c: DoubleArray) = c[0] + t * (c[1] + t * (c[2] + t * (c[3] + t * (c[4] + t * c[5]))))
        fun v(c: DoubleArray) = c[1] + t * (2 * c[2] + t * (3 * c[3] + t * (4 * c[4] + t * 5 * c[5])))
        fun a(c: DoubleArray) = 2 * c[2] + t * (6 * c[3] + t * (12 * c[4] + t * 20 * c[5]))
        x = p(cx); y = p(cy); vx = v(cx); vy = v(cy); ax = a(cx); ay = a(cy)
    }

    // ----------------------------------------------------------- SLIDE: where to

    // the cells he will most likely walk next, from the one he is in
    private val wx = IntArray(WAY)
    private val wy = IntArray(WAY)
    private var uphill = 0                   // cells in a row that he has been walking back
    private var lastCell = -1

    /** Fills [wx], [wy]: forward along the way, or straight on when he walks back. Returns how many. */
    private fun coming(): Int {
        var cx = g.ox; var cy = g.oy; var d = g.dir
        wx[0] = cx; wy[0] = cy
        var n = 1
        val back = uphill >= 4
        while (n < (if (back) 10 else WAY)) {
            if (n > 1) {
                val gate = g.gateOn(cx, cy)
                if (gate != null && !gate.target) break               // shut: what is behind it can wait
                if (g.portals.any { it.x == cx && it.y == cy }) break
            }
            val here = g.goalAt(cx, cy)
            fun nearer(k: Int) = g.goalAt(cx + dx(k), cy + dy(k)) in 0 until here
            val k = when {
                (back || n <= 2) && g.isPath(cx + dx(d), cy + dy(d)) -> d
                back -> break
                nearer(d) -> d
                else -> (0..3).firstOrNull { nearer(it) } ?: break
            }
            cx += dx(k); cy += dy(k); d = k
            wx[n] = cx; wy[n] = cy
            n++
        }
        return n
    }

    // With the view resting at focus (fx, fy), a place has at least [m] cells of it on either side.
    private fun across(px: Double, fx: Double, m: Double, right: Double): Boolean {
        val l = fx - ANCHOR * g.viewW
        return px - l >= m && l + g.viewW - right - px >= m
    }
    private fun upDown(py: Double, fy: Double, m: Double): Boolean {
        val t = fy - g.viewH / 2
        return py - t >= m && t + g.viewH - py >= m
    }
    private fun within(px: Double, py: Double, fx: Double, fy: Double, m: Double) = across(px, fx, m, 0.0) && upDown(py, fy, m)

    // the focus of the places with a frame, as they are meant (NaN: no frame)
    private val roomX = DoubleArray(w * h) { Double.NaN }
    private val roomY = DoubleArray(w * h) { Double.NaN }

    init {
        for (f in g.frames) for (y in f.y0..f.y1) for (x in f.x0..f.x1) if (g.isPath(x, y)) {
            // they are made for a phone's wide view: a narrower one keeps the room's left wall in sight
            roomX[y * w + x] = clampX(min(f.fx, f.x0 - 1.5 + ANCHOR * g.viewW)); roomY[y * w + x] = clampY(f.fy)
        }
    }

    private fun cell(i: Int) = wy[i] * w + wx[i]

    /** Cell [i] of the coming way has a frame, and he is in the picture too. */
    private fun room(i: Int): Boolean {
        val c = cell(i)
        return !roomX[c].isNaN() && within(g.headX, g.headY, roomX[c], roomY[c], 1.2) && inRoom(i, c)
    }
    /** Cell [i] of the way is in the picture of the frame that cell [c] has. */
    private fun inRoom(i: Int, c: Int) = within(wx[i].toDouble(), wy[i].toDouble(), roomX[c], roomY[c], 1.2)

    private var restX = 0.0
    private var restY = 0.0

    /** Finds the best place to stand still at from now on: [restX], [restY]. */
    private fun rest() {
        val n = coming()
        val first = (0 until min(n, SOON)).firstOrNull { j -> room(j) && (0..j).all { inRoom(it, cell(j)) } }
        if (first != null) {
            // of the frames he will soon be in, the last one that has all of the way up to it in the picture
            var at: Int = first
            for (j in first + 1 until min(n, ROOMS)) {
                if (!room(j)) break
                if ((0..j).all { inRoom(it, cell(j)) }) at = j
            }
            restX = roomX[cell(at)]; restY = roomY[cell(at)]
            return
        }
        val wide = g.viewW * (1 - THUMB); val high = g.viewH
        val bx = min(how["back"], wide * 0.42); val by = min(how["back"] * UPRIGHT, high * 0.4)
        // where the left and the top edge of the view may be, to show him and the way up to the k-th cell
        var l0 = g.headX + bx - wide; var l1 = g.headX - bx
        var t0 = g.headY + by - high; var t1 = g.headY - by
        var mx = 0.0; var my = 0.0; var k = 0
        for (j in 0 until n) {
            val a0 = max(l0, wx[j] + 1.5 - wide); val a1 = min(l1, wx[j] - 1.5)
            val b0 = max(t0, wy[j] + 1.5 - high); val b1 = min(t1, wy[j] - 1.5)
            if (a0 > a1 || b0 > b1) break
            l0 = a0; l1 = a1; t0 = b0; t1 = b1
            mx += wx[j]; my += wy[j]; k++
        }
        if (k == 0) { mx = g.headX; my = g.headY; k = 1 }
        restX = clampX(edge(goalX - ANCHOR * g.viewW, l0, l1, mx / k - wide / 2) + ANCHOR * g.viewW)
        restY = clampY(edge(goalY - high / 2, t0, t1, my / k - high / 2) + high / 2)
    }

    /** One edge of the view, between [lo] and [hi]: where it is, if that is nearly as good, else near [best]. */
    private fun edge(now: Double, lo: Double, hi: Double, best: Double): Double {
        val v = best.coerceIn(lo, max(lo, hi))
        return if (now in lo..hi && abs(now - v) < 3) now else v
    }

    private fun slideThink() {
        val cell = g.oy * w + g.ox
        if (cell != lastCell) {
            if (lastCell >= 0) {
                if (g.toGoal[cell] > g.toGoal[lastCell]) uphill++ else if (g.toGoal[cell] < g.toGoal[lastCell]) uphill = 0
            }
            lastCell = cell
        } else if (g.now % 8 != 0) return
        if (!sliding && g.now - restAt < PAUSE && within(g.headX, g.headY, goalX, goalY, 3.0)) return
        val n = coming()
        val move = if (room(0)) !within(g.headX, g.headY, goalX, goalY, 1.2) || (0 until min(n, ROOMS)).none {
            val c = cell(it)
            !roomX[c].isNaN() && hypot(roomX[c] - goalX, roomY[c] - goalY) < 2.5
        }
        else {
            val near = how["near"]
            !within(g.headX, g.headY, goalX, goalY, 1.5) || (1..min(n - 1, near.toInt())).any {
                !across(wx[it].toDouble(), goalX, 1.0, THUMB * g.viewW) || it <= near * UPRIGHT && !upDown(wy[it].toDouble(), goalY, 1.0)
            }
        }
        if (!move) return
        rest()
        if (hypot(restX - goalX, restY - goalY) > 1.2) slideTo(restX, restY, how["time"])
    }

    // ----------------------------------------------------------------- SCREENS

    private var pageX = 0
    private var pageY = 0
    private var baseX = 0.0                  // the first screen's left and top edge
    private var baseY = 0.0

    /** Turns to the screen he is on ([anew]: whichever fits best). True if it is another one. */
    private fun page(anew: Boolean): Boolean {
        val sw = g.viewW * (1 - THUMB / 2); val sh = g.viewH
        val part = 1 - how["over"] / 100
        fun one(at: Double, base: Double, size: Double, now: Int): Int {
            val v = at - base - now * size * part
            return if (!anew && v > 0.6 && v < size - 0.6) now else round((at - base - size / 2) / (size * part)).toInt()
        }
        val px = one(g.headX, baseX, sw, pageX); val py = one(g.headY, baseY, sh, pageY)
        val turned = px != pageX || py != pageY
        pageX = px; pageY = py
        restX = clampX(baseX + px * sw * part + ANCHOR * g.viewW)
        restY = clampY(baseY + py * sh * part + g.viewH / 2)
        return turned
    }

    // --------------------------------------------------------------------- BOX

    private fun box() {
        val mid = (0.42 - ANCHOR) * g.viewW           // the box's middle, from the focus
        val bx = how["wide"] / 200 * g.viewW; val by = how["high"] / 200 * g.viewH
        goalX = clampX(goalX.coerceIn(g.headX - mid - bx, g.headX - mid + bx))
        goalY = clampY(goalY.coerceIn(g.headY - by, g.headY + by))
    }

    // ------------------------------------------------------------------- GLIDE

    private val fx = DoubleArray(w * h)
    private val fy = DoubleArray(w * h)
    private var fieldFor = -1.0

    /** Works out the focus of every path cell, unless that is done. */
    private fun field() {
        val look = how["look"] / 100
        if (look == fieldFor) return
        fieldFor = look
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
            val lx = if (an > 0) look * ax / an else 0.0
            val ly = if (an > 0) look * ay / an else 0.0
            fx[c] = mx / mn + (if (lx > 0) 0.35 * lx else 1.1 * lx)
            fy[c] = my / mn + 0.55 * ly
        }
        for (f in g.frames) for (y in f.y0..f.y1) for (x in f.x0..f.x1) if (g.isPath(x, y)) {
            // (a narrower view moves along where the room is wider than itself)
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

    /** Where a gliding view rests with him in a path cell (for the checks). */
    fun focusX(cx: Int, cy: Int): Double { field(); return clampX(fx[cy * w + cx]) }
    fun focusY(cx: Int, cy: Int): Double { field(); return clampY(fy[cy * w + cx]) }

    private fun targetX(): Double = clampX(at(fx, g.headX, g.headY, g.headX))
    private fun targetY(): Double = clampY(at(fy, g.headX, g.headY, g.headY))

    /** The field at a point between cells: the path cells around it, by nearness. */
    private fun at(f: DoubleArray, px: Double, py: Double, def: Double): Double {
        val x0 = floor(px).toInt(); val y0 = floor(py).toInt()
        var s = 0.0; var n = 0.0
        for (yy in y0..y0 + 1) for (xx in x0..x0 + 1) {
            if (!g.isPath(xx, yy)) continue
            val k = (1 - abs(px - xx)) * (1 - abs(py - yy))
            if (k <= 0) continue
            s += k * f[yy * w + xx]; n += k
        }
        return if (n > 0) s / n else def
    }

    private fun glideTick() {
        val pull = how["pull"]
        // far behind (out of a room, around a corner) it is pulled no harder than makes it glide at its top speed
        val gx = targetX() - x; val gy = targetY() - y
        val far = hypot(gx, gy) * pull / (2 * how["fast"])
        val k = if (far > 1) 1 / far else 1.0
        var ax = pull * pull * gx * k - 2 * pull * vx
        var ay = pull * pull * gy * k - 2 * pull * vy
        // and it sets off softly
        val hard = hypot(ax, ay) / SOFT
        if (hard > 1) { ax /= hard; ay /= hard }
        vx += ax * DT; vy += ay * DT
        x += vx * DT; y += vy * DT
    }

    // ------------------------------------------------------------- all of them

    /** At once where it belongs. */
    fun jump() {
        slideFor = 0; slideAt = 0; restAt = -999
        vx = 0.0; vy = 0.0; ax = 0.0; ay = 0.0
        uphill = 0; lastCell = -1
        when (kind) {
            Settings.SLIDE -> {
                goalX = -1e9; goalY = -1e9
                rest()
                goalX = restX; goalY = restY
            }
            Settings.SCREENS -> {
                // the first room is the first screen
                val c = g.startY * w + g.startX
                baseX = (if (roomX[c].isNaN()) clampX(g.startX.toDouble()) else roomX[c]) - ANCHOR * g.viewW
                baseY = (if (roomY[c].isNaN()) clampY(g.startY.toDouble()) else roomY[c]) - g.viewH / 2
                page(true)
                goalX = restX; goalY = restY
            }
            Settings.BOX -> {
                goalX = g.headX; goalY = g.headY
                box()
            }
            else -> { field(); goalX = targetX(); goalY = targetY() }
        }
        x = goalX; y = goalY
        prevX = x; prevY = y
    }

    fun tick() {
        prevX = x; prevY = y
        shake = max(0.0, shake - DT * 1.2)
        when (kind) {
            Settings.SLIDE -> { if (!waits) slideThink(); slideTick() }
            Settings.SCREENS -> {
                if (!waits && page(false)) slideTo(restX, restY, how["time1"])
                slideTick()
            }
            Settings.BOX -> {
                box()
                val soft = how["soft"]
                if (soft < 0.05) { x = goalX; y = goalY; return }
                val p = 2 / soft                          // critically damped
                vx += (p * p * (goalX - x) - 2 * p * vx) * DT; vy += (p * p * (goalY - y) - 2 * p * vy) * DT
                x += vx * DT; y += vy * DT
            }
            else -> glideTick()
        }
    }

    /** Left and top edge of the view, [f] of the way into the current tick. */
    fun left(f: Double) = prevX + (x - prevX) * f - ANCHOR * g.viewW
    fun top(f: Double) = prevY + (y - prevY) * f - g.viewH / 2

    private fun holds(cx: Double, cy: Double, fx: Double, fy: Double): Boolean {
        val l = fx - ANCHOR * g.viewW
        val t = fy - g.viewH / 2
        return cx > l + 0.4 && cx < l + g.viewW - 1.0 && cy > t + 0.4 && cy < t + g.viewH - 0.4
    }

    /** This cell is on the screen, also where the view is sliding to. */
    fun holds(cx: Double, cy: Double): Boolean = holds(cx, cy, x, y) && (!sliding || holds(cx, cy, goalX, goalY))

    /** Saul standing in this cell would be seen: on screen and not under the
     *  steering thumb (the lower right). */
    fun shows(cx: Double, cy: Double): Boolean = holds(cx, cy) &&
        (cx < x + (0.72 - ANCHOR) * g.viewW || cy < y - 0.15 * g.viewH)
}
