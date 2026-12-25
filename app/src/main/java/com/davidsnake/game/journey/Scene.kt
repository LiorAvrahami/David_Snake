package com.davidsnake.game.journey

import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.floor
import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin
import kotlin.random.Random

/** Draws the journey ([JourneyGame]) through a [Gfx]. It only looks at the
 *  game, never changes it; sparks and the like are its own. */
class Scene(private val g: JourneyGame) {

    /** What was played of this journey before, in other sessions: ticks, falls, harps. Only the last cards tell of it. */
    class Earlier(val ticks: Int = 0, val falls: Int = 0, val harps: Int = 0)
    var earlier = Earlier()

    companion object {
        const val CELL = 48
        const val SLICE = 20                 // cells in a background slice
        /** The classic board's flat blue, the music room's floor. */
        const val BLUE = 0xFFA6CAF0.toInt()
        /** The dark house around the music room, before its door has opened. */
        const val DARK = 0xFF24131F.toInt()
        private const val INK = 0xFF283C5A.toInt()
        private const val TITLE = 4.0           // seconds a room's title stays after he has set off: it is a hint
        val COLORS = mapOf(
            "red" to 0xFFE03C31.toInt(), "blue" to 0xFF2F6BE0.toInt(), "green" to 0xFF2FA84F.toInt(),
            "yellow" to 0xFFF2C200.toInt(), "purple" to 0xFF9A4FD0.toInt(), "orange" to 0xFFF08020.toInt(),
            "teal" to 0xFF208080.toInt(), "white" to 0xFFF4F4F4.toInt(), "gold" to 0xFFFFD800.toInt()
        )
        fun colorOf(name: String): Int = COLORS[name] ?: COLORS["white"]!!
        fun withAlpha(c: Int, a: Double): Int = (c and 0xFFFFFF) or ((max(0.0, min(1.0, a)) * 255).toInt() shl 24)
        private val WAVE = intArrayOf(0, 1, 2, 1)
        /** David is drawn so much larger than he was painted, and his friend. */
        private const val BIG = 1.16
        private const val FRIEND = 1.1
        /** How dark a dark room is while the player looks at it. */
        private const val DUSK = 0.66
        /** Ticks in which a thing falls over. */
        private const val FALL = 110
        /** Where the score stands, in cells of the view. */
        private const val SCORE_X = 3.68
        private const val SCORE_Y = 0.83
        /** So long (ticks) the giant falls. */
        private const val TOPPLE = 110
        /** Pieces that make up a whole are drawn a hair larger, or the ground shines through between them. */
        private const val JOIN = 1.03
    }

    private class Bit(var x: Double, var y: Double, var vx: Double, var vy: Double, val born: Double,
                      val life: Double, val sprite: String?, val color: Int, val size: Double,
                      val grav: Double, val tx: Double = 0.0, val ty: Double = 0.0, val homing: Boolean = false)

    /** A ring that spreads from a place and fades. */
    private class Wave(val x: Double, val y: Double, val color: Int, val born: Double, val life: Double, val from: Double, val to: Double, val width: Double)
    /** A note on its way between his tail and the score in the corner (its places in cells of the view). */
    private class Flight(val x0: Double, val y0: Double, val x1: Double, val y1: Double, val born: Double, val life: Double, val home: Boolean)

    private class Wire(val ch: Channel, val pts: List<Pair<Double, Double>>)
    private class Decor(val sprite: String, val x: Double, val y: Double, val frames: Int, val ms: Int,
                        val sway: Double, val drift: Double, val spin: Double, val top: Boolean,
                        /** drawn looking right: mirrored while it drifts to the left */
                        val flip: Boolean, val phase: Int,
                        /** seen only while this channel is on, or only while that one is off */
                        val on: Channel?, val off: Channel?,
                        /** its pictures are played once, when [on] goes on; the last one stays */
                        val once: Boolean,
                        /** drawn over the king on his wall, too */
                        val over: Boolean,
                        /** when what [off] stands for goes on it falls over, instead of just being gone: where its foot stands, where it comes to lie, and by how
                         *  many degrees it turns. What is seen while that colour is on is seen when it lies there. */
                        val fall: List<Double>?,
                        /** its shadow: a picture of its own, so far to the right and below, whichever way it flies */
                        val shade: String?, val shadeX: Double, val shadeY: Double,
                        /** nearer than so many cells it isn't there: a fata morgana */
                        val shy: Double,
                        /** seen only while this sea is parted */
                        val sea: SeaPath?)

    /** A dark place seen from outside: its path ([cells], as boxes) lies in
     *  the dark, but for the light that falls in through its [mouths]. */
    private inner class Shade(val d: Region) {
        val cells: FloatArray
        val mouths = ArrayList<Pair<Double, Double>>()
        val x = (d.x0 + d.x1) / 2.0; val y = (d.y0 + d.y1) / 2.0
        val r = max(d.x1 - d.x0, d.y1 - d.y0) / 2.0 + 1

        init {
            fun inside(x: Int, y: Int) = x in d.x0..d.x1 && y in d.y0..d.y1 && g.isPath(x, y)
            val a = ArrayList<Float>()
            val edge = HashSet<Pair<Int, Int>>()
            for (y in d.y0..d.y1) {
                var x = d.x0
                while (x <= d.x1) {
                    val from = x
                    while (inside(x, y)) {
                        if ((0..3).any { g.isPath(x + dx(it), y + dy(it)) && !inside(x + dx(it), y + dy(it)) }) edge.add(Pair(x, y))
                        x++
                    }
                    if (x > from) {
                        // a little wider than the cells: the walls' corners are round
                        a.add((from * CELL - 12).toFloat()); a.add((y * CELL - 12).toFloat())
                        a.add(((x - from) * CELL + 24).toFloat()); a.add((CELL + 24).toFloat())
                    } else x++
                }
            }
            cells = a.toFloatArray()
            // cells side by side at the border are one mouth
            while (edge.isNotEmpty()) {
                val one = ArrayList<Pair<Int, Int>>()
                val q = arrayListOf(edge.first())
                while (q.isNotEmpty()) {
                    val c = q.removeAt(q.size - 1)
                    if (!edge.remove(c)) continue
                    one.add(c)
                    for (k in 0..3) q.add(Pair(c.first + dx(k), c.second + dy(k)))
                }
                mouths.add(Pair(one.map { it.first }.average(), one.map { it.second }.average()))
            }
        }
    }

    private val rng = Random(7)
    private val bits = ArrayList<Bit>()
    private val waves = ArrayList<Wave>()
    private val flights = ArrayList<Flight>()
    private val wires = ArrayList<Wire>()
    private val decor = ArrayList<Decor>()
    private val shades = ArrayList<Shade>()
    private var clock = 0.0                    // seconds, for the animations
    private val p = DoubleArray(3)
    private var nightNow = 0.0
    private var titleZone: Zone? = null
    private var titleAt = -99.0
    /** English or Hebrew titles. */
    var hebrew = false

    init {
        for (s in g.map.specs) when (s.kind) {
            "wire" -> wires.add(Wire(g.channelOf(s.zone, s.args[0]), s.args.drop(1).map {
                val c = it.split(',')
                Pair(c[0].toDouble() + s.zone.x0, c[1].toDouble())
            }))
            "decor" -> decor.add(Decor(s.args[0], s.args[1].toDouble() + s.zone.x0, s.args[2].toDouble(),
                s.num("frames", 1.0).toInt(), s.num("ms", 140.0).toInt(), s.num("sway", 0.0),
                s.num("drift", 0.0), s.num("spin", 0.0), s.has("top"), s.has("flip"), decor.size * 7,
                s.opts["on"]?.let { g.channelOf(s.zone, it) }, s.opts["off"]?.let { g.channelOf(s.zone, it) }, s.has("once"), s.has("over"),
                s.opts["fall"]?.split(',')?.mapIndexed { i, v -> v.toDouble() + (if (i % 2 == 0 && i < 4) s.zone.x0 else 0) },
                s.opts["shade"]?.substringBefore(','), s.opts["shade"]?.split(',')?.getOrNull(1)?.toDouble() ?: 0.4, s.opts["shade"]?.split(',')?.getOrNull(2)?.toDouble() ?: 0.7, s.num("shy", 0.0),
                s.opts["sea"]?.let { n -> g.channelOf(s.zone, n).let { ch -> g.seas.firstOrNull { it.ch === ch } } }))
        }
        for (d in g.darks) shades.add(Shade(d))
    }

    // ---------------------------------------------------------------- happenings

    /** [n] bits fly off: sprites ([size] times their own), or dots of [size] pixels. */
    private fun spray(x: Double, y: Double, n: Int, sprite: String?, color: Int, speed: Double, life: Double,
                      size: Double = if (sprite == null) 5.0 else 1.0, grav: Double = 0.0) {
        repeat(n) {
            val a = rng.nextDouble() * 2 * PI
            val v = speed * (0.4 + 0.6 * rng.nextDouble())
            bits.add(Bit(x, y, cos(a) * v, sin(a) * v, clock, life * (0.6 + 0.4 * rng.nextDouble()), sprite, color, size, grav))
        }
    }

    /** What the game told since the last frame, as sparks. */
    fun happened(e: Event) {
        when (e.kind) {
            "harp" -> {
                spray(e.x, e.y, 8, null, colorOf("gold"), 4.0, 0.45)
                val gate = g.gates.firstOrNull { it.need > 0 && !it.latched }
                if (gate != null && g.distance((gate.x0 + gate.x1) / 2.0, (gate.y0 + gate.y1) / 2.0) < 30 && e.n <= gate.need) {
                    val (sx, sy) = socketAt(gate, e.n - 1)
                    bits.add(Bit(e.x, e.y, 0.0, 0.0, clock, 0.24, "spark", 0, 1.0, 0.0, sx, sy, true))
                }
            }
            // his notes fly up into the corner and turn to gold, one after the other
            "noteBank" -> flights.add(Flight(e.x - g.camera.x, e.y - g.camera.y, SCORE_X, SCORE_Y, clock + 0.25 + 0.05 * e.n, 0.55, true))
            "bank" -> { spray(e.x, e.y, 16, "spark", 0, 5.0, 0.8); wave(e.x, e.y, colorOf("gold"), 0.6, 0.4, 3.2, 9.0) }
            "over" -> Unit
            "socket" -> Unit
            "noteLost" -> spray(e.x, e.y, 1, "note_small", 0, 5.0, 0.9)
            "hurt" -> { spray(e.x, e.y, 7, null, 0xFFE03C31.toInt(), 5.0, 0.4); g.camera.shake = 0.35 }
            "fall" -> { spray(e.x, e.y, 14, null, 0xFFE03C31.toInt(), 6.0, 0.6); g.camera.shake = 0.5 }
            // ... and some come back out of it for a new start
            "up" -> {
                // the picture is still closed: nothing of the place where he fell comes along
                nightNow = if (g.darks.any { it.has(e.x, e.y) }) 1.0 else 0.0
                captionEnd = min(captionEnd, clock)
                for (i in 0 until e.n) flights.add(Flight(SCORE_X, SCORE_Y, e.x - g.camera.x, e.y - g.camera.y, clock + 0.45 + 0.05 * i, 0.5, false))
            }
            // snip: everybody has to see where his tail was cut
            "cut" -> { spray(e.x, e.y, 10, null, 0xFFE03C31.toInt(), 5.0, 0.4); wave(e.x, e.y, 0xE03C31, 0.5, 0.2, 1.7, 8.0); g.camera.shake = 0.4 }
            "bump" -> { spray(e.x, e.y, 11, "spark", 0, 6.5, 0.7, 1.5); spray(e.x, e.y, 12, null, 0xEEFFFFFF.toInt(), 5.0, 0.35, 8.0); g.camera.shake = 0.7 }
            "kept" -> for ((x, y) in pegsOf(e.x, e.y)) { spray(x, y, 7, "spark", 0, 3.2, 0.55); wave(x, y, colorOf("gold"), 0.45, 0.15, 0.9, 7.0) }
            "passed" -> spray(e.x, e.y, 12, "spark", colorOf(e.tag.trimEnd { it.isDigit() }), 4.0, 0.6)
            "buttonUp" -> spray(e.x, e.y, 5, null, 0x88FFFFFF.toInt(), 2.5, 0.3)
            "button" -> spray(e.x, e.y, 10, null, colorOf(e.tag.trimEnd { it.isDigit() }), 4.0, 0.4)
            "plateOn" -> spray(e.x, e.y, 5, null, colorOf(e.tag.trimEnd { it.isDigit() }), 3.0, 0.3)
            "lamp" -> spray(e.x, e.y, 12, "spark", 0, 3.0, 0.6)
            "stop" -> spray(e.x + 0.4 * dx(g.dir), e.y + 0.4 * dy(g.dir), 3, null, 0x66FFFFFF, 1.6, 0.25, 6.0)
            "stick" -> spray(e.x, e.y, 5, null, 0xFFC08040.toInt(), 3.0, 0.3, 4.0)
            "splash" -> if (e.tag == "boat") spray(e.x, e.y, 14, null, 0xCCFFFFFF.toInt(), 4.0, 0.5, 6.0)
            "swept" -> spray(e.x, e.y, 30, null, 0xCCFFFFFF.toInt(), 5.0, 0.7, 7.0)
            "gong" -> spray(e.x, e.y, 16, "spark", 0, 5.0, 0.6)
            "cutRope" -> {
                spray(e.x, e.y, 10, null, 0xFFC9A66B.toInt(), 4.0, 0.5, 4.0)
                for (d in decor) if (d.fall != null && d.off?.name == e.tag) d.fall.let { (x0, y0, x1, y1, deg) ->
                    val a = (deg - 90) * PI / 180; val far = 2 * hypot(d.x - x0, d.y - y0)
                    thuds.add(doubleArrayOf(clock + FALL * JourneyGame.TICK_MS / 1000.0, x1, y1, x1 + cos(a) * far, y1 + sin(a) * far))
                }
            }
            "star" -> spray(e.x, e.y, 14, "spark", 0, 4.0, 0.7)
            "portal" -> { spray(e.x, e.y, 14, null, colorOf(e.tag), 4.0, 0.5); wave(e.x, e.y, colorOf(e.tag), 0.35, 1.6, 0.2, 7.0) }
            // where he comes out it has to be seen at a glance: a burst, rings, and a jet the way he goes on
            "portalOut" -> {
                val c = colorOf(e.tag)
                spray(e.x, e.y, 34, null, c, 9.0, 0.8, 7.0)
                spray(e.x, e.y, 16, "spark", 0, 7.0, 0.8, 1.5)
                for (i in 0..2) wave(e.x, e.y, if (i == 1) 0xFFFFFF else c, 0.55 + 0.12 * i, 0.3, 2.4 + 1.1 * i, 13.0 - 3 * i, 0.09 * i)
                repeat(14) {
                    val v = 5 + 11 * rng.nextDouble(); val w = (rng.nextDouble() - 0.5) * 2.4
                    bits.add(Bit(e.x, e.y, dx(e.n) * v + dy(e.n) * w, dy(e.n) * v + dx(e.n) * w, clock, 0.4 + 0.3 * rng.nextDouble(), null, 0xFFFFFFFF.toInt(), 5.0, 0.0))
                }
            }
            "stoneOut" -> { spray(e.x, e.y, 8, null, colorOf(e.tag), 5.0, 0.4); wave(e.x, e.y, colorOf(e.tag), 0.35, 0.3, 1.6, 6.0) }
            "sling" -> { spray(e.x, e.y, 9, null, 0xFFE8D8B0.toInt(), 3.5, 0.35, 5.0); wave(e.x, e.y, 0xFFFFFF, 0.3, 0.3, 1.3, 6.0) }
            "clack" -> { spray(e.x, e.y, 9, null, 0xFFC8C8D0.toInt(), 4.5, 0.4, 5.0); g.camera.shake = 0.12 }
            "wool" -> {
                spray(e.x, e.y, 10, null, 0xFFF6F4EC.toInt(), 2.6, 0.8, 7.0)
                if (e.tag == "spear") g.sheep.firstOrNull { it.x == e.x.toInt() && it.y == e.y.toInt() }?.let { s -> pins.getOrPut(s) { ArrayList() }.let { l -> l.add(Pair(clock, e.n)); if (l.size > 6) l.removeAt(0) } }
            }
            "clang" -> { spray(e.x, e.y, 12, "spark", 0, 6.0, 0.5, 1.2); wave(e.x, e.y, 0xFFFFFF, 0.3, 0.2, 1.4, 6.0); g.camera.shake = 0.15 }
            "reels" -> { spray(e.x, e.y - 1, 22, "spark", 0, 7.0, 0.8, 1.6); wave(e.x, e.y - 1, 0xFFE890, 0.5, 0.3, 2.6, 10.0); g.camera.shake = 0.6 }
            "felled" -> { spray(e.x, e.y, 40, null, 0xFFE8D0A0.toInt(), 8.0, 1.2, 7.0, 6.0); spray(e.x, e.y, 24, "spark", 0, 7.0, 1.2, 1.5); g.camera.shake = 0.5
                // ... and there he lies
                for (a in g.towers) if (a.ch?.name == e.tag) decor.firstOrNull { it.sprite == a.skin + "_down" }?.let { d -> thuds.add(doubleArrayOf(clock + TOPPLE * JourneyGame.TICK_MS / 1000.0, d.x + 4, d.y, d.x - 4, d.y)) }
            }
            "dazed" -> spray(e.x, e.y, 14, "spark", 0, 5.0, 0.9, 1.3)
            "sun" -> { spray(e.x, e.y, 26, "spark", 0, 8.0, 1.0, 1.5); for (i in 0..2) wave(e.x, e.y, 0xFFD040, 0.8, 0.4, 5.0 + 5 * i, 12.0, 0.12 * i) }
            "lap" -> { g.camera.shake = 0.35 + 0.05 * e.n; for (l in g.laps) if (l.ch.name == e.tag) repeat(10) {
                spray(l.x0 - 0.5 + rng.nextDouble() * (l.x1 - l.x0 + 1), l.y0 - 0.5 + rng.nextDouble() * (l.y1 - l.y0 + 1), 2, null, 0xFFD6B076.toInt(), 3.0, 0.6, 6.0) } }
            "crown" -> spray(e.x, e.y, 60, "spark", 0, 8.0, 1.6)
            "gateOpen" -> spray(e.x, e.y, 8, null, 0x88FFFFFF.toInt(), 3.0, 0.4)
            "harpBack" -> spray(e.x, e.y, 5, "spark", 0, 2.0, 0.5)
            "look" -> { looks++; caption = captions[e.tag]; titlePlace = null; captionAt = clock; captionEnd = clock + TITLE }
        }
    }

    private fun wave(x: Double, y: Double, color: Int, life: Double, from: Double, to: Double, width: Double, late: Double = 0.0) {
        waves.add(Wave(x, y, color, clock + late, life, from, to, width))
    }

    /** Runs the scene's own things on by [dt] seconds. */
    fun step(dt: Double) {
        clock += dt
        waves.removeAll { clock - it.born > it.life }
        thuds.removeAll { q ->
            val due = clock >= q[0]
            if (due) {
                g.camera.shake = 0.9
                for (k in 0..4) spray(lerp(q[1], q[3], k / 4.0), lerp(q[2], q[4], k / 4.0), 9, null, if (k % 2 == 0) 0xFFE4F4FF.toInt() else 0xFFE8D0A0.toInt(), 6.5, 0.8, 5.0, 9.0)
                wave((q[1] + q[3]) / 2, (q[2] + q[4]) / 2, 0xFFFFFF, 0.5, 0.5, 4.2, 9.0)
            }
            due
        }
        flights.removeAll { f ->
            val done = clock - f.born > f.life
            if (done && f.home) goldAt = clock
            done
        }
        var i = 0
        while (i < bits.size) {
            val b = bits[i]
            val age = clock - b.born
            if (age > b.life) { bits.removeAt(i); continue }
            if (b.homing) {
                val k = min(1.0, dt / max(0.001, b.life - age + dt))
                b.x += (b.tx - b.x) * k; b.y += (b.ty - b.y) * k
            } else {
                b.x += b.vx * dt; b.y += b.vy * dt
                b.vx *= 1 - 3 * dt; b.vy = b.vy * (1 - 3 * dt) + b.grav * dt
            }
            i++
        }
        // the fuses spit sparks
        for (w in wires) {
            val d = burnt(w)
            if (d < 0 || rng.nextDouble() > dt * 40) continue
            val (x, y) = along(w, d) ?: continue
            if (seen(x, y)) spray(x, y, 1, null, if (rng.nextBoolean()) 0xFFFFD040.toInt() else 0xFFFF8A20.toInt(), 3.5, 0.35, 5.0, 5.0)
        }
        for (ch in brought) if (!shows(ch)) began.remove(ch) else if (ch !in began) began[ch] = if (ch.sources.any { it.onAt == JourneyGame.LONG_AGO }) clock - 1000 else clock
        val dark = g.darks.any { it.has(g.headX, g.headY) }
        // (while everything waits in the door it is only dusk: one is to see where one is going)
        nightNow += ((if (dark) (if (g.looking) DUSK else 1.0) else 0.0) - nightNow) * min(1.0, dt * 2.2)
        fun beneath(x: Double, y: Double) = x - g.camera.left(1.0) < 6.6 && y - g.camera.top(1.0) < 1.9
        val under = beneath(g.headX, g.headY) || g.towers.any { it.skin == "" && it.px > g.camera.left(1.0) - 1 && it.py > g.camera.top(1.0) - 1 && beneath(it.px, it.py) }
        countNow += ((if (under) 0.25 else 1.0) - countNow) * min(1.0, dt * 9)
        val z = g.map.zoneAt(g.ox)
        if (z !== titleZone && (g.revealAt >= 0 || g.revealAt < -1)) {
            // (begun in the middle of a world: no title over the way he has to look at)
            titleAt = if (titleZone == null && g.revealAt < -1 && g.ox - z.x0 > 15) -99.0 else clock + 0.6
            titleZone = z
        }
    }

    // ------------------------------------------------------------------ drawing

    private var l = 0.0; private var t = 0.0                 // the view's corner, cells
    private fun seen(x: Double, y: Double, r: Double = 1.0) =
        x > l - r && x < l + g.viewW + r && y > t - r && y < t + g.viewH + r

    private fun px(c: Double): Float = ((c + 0.5) * CELL).toFloat()

    /** One frame on a [width] x [height] canvas, [part] of the way into the next tick. */
    fun draw(c: Gfx, width: Float, height: Float, part: Double) {
        val s = height / (g.viewH * CELL).toFloat()
        l = g.camera.left(part); t = g.camera.top(part)
        val f = if (g.held) 1.0 else part
        val sh = g.camera.shake
        // (at the world's edge only inwards: there is nothing to be seen beyond)
        val jx = if (sh > 0) max(-0.5 - l, min(g.map.w - 0.5 - g.viewW - l, sin(clock * 71) * sh * 0.25)) else 0.0
        val jy = if (sh > 0) max(-0.5 - t, min(g.map.h - 0.5 - g.viewH - t, cos(clock * 83) * sh * 0.25)) else 0.0
        c.save()
        c.scale(s, s)
        c.move((-(l + 0.5 + jx) * CELL).toFloat(), (-(t + 0.5 + jy) * CELL).toFloat())

        val i0 = max(0, floor((l + 0.5) / SLICE).toInt())
        val i1 = min((g.map.w - 1) / SLICE, floor((l + 0.5 + g.viewW) / SLICE).toInt())
        for (i in i0..i1) if (!c.slice(i, (i * SLICE * CELL).toFloat()))
            c.box((i * SLICE * CELL).toFloat(), 0f, (SLICE * CELL).toFloat(), (g.map.h * CELL).toFloat(), 0xFF6E6250.toInt())
        for (s1 in g.seas) drawSea(c, s1)
        for (d in decor) if (!d.top) drawDecor(c, d)
        // those that are alight over the others: some share their last stretch
        for (lit in 0..1) for (w in wires) if ((sourceOf(w)?.on ?: w.ch.on) == (lit == 1)) drawWire(c, w)
        for (b in g.bridges) drawBridge(c, b)
        for (b in g.buttons) if (seen(b.midX, b.midY, 3.0)) {
            // one that is longer than a cell lies in a frame of its own
            if (b.x1 > b.x || b.y1 > b.y) for (pass in 0..1)
                c.line(px(b.x.toDouble()), px(b.y.toDouble()), px(b.x1.toDouble()), px(b.y1.toDouble()), if (pass == 0) 44f else 38f, if (pass == 0) 0xFF101010.toInt() else 0xFFB4B8C4.toInt())
            each(b) { x, y ->
                val sea = seaOf[b]
                if (b.hold > 0 && !b.done || sea != null) dial(c, px(x), px(y), 27f)
                c.sprite("button_${b.ch.color}_${if (b.on) 1 else 0}", px(x), px(y))
                if (b.runs) bow(c, px(x), px(y), 27f, 5f, g.left(b), colorOf(b.ch.color))
                else if (sea != null && sea.t >= 0) bow(c, px(x), px(y), 27f, 5f, sea.left(), colorOf(b.ch.color))
            }
        }
        for (b in g.plates) if (seen(b.midX, b.midY, 3.0)) drawPlate(c, b)
        for (a in g.slings) if (seen(a.x.toDouble(), a.y.toDouble())) {
            c.sprite("sling_${if (a.empty == 0) 1 else 0}", px(a.x.toDouble()), px(a.y.toDouble()))
            if (a.empty > 0) c.arc(px(a.x.toDouble()), px(a.y.toDouble()), 23f, 4f, 0f, (360.0 * (1 - a.empty / JourneyGame.RELOAD.toDouble())).toFloat(), 0xFFAA6C36.toInt())
        }
        for (a in g.suns) drawSun(c, a)
        for (a in g.lamps) drawLamp(c, a)
        for (a in g.portals) drawPortal(c, a)
        drawStars(c)
        for (a in g.stuckSpears) if (seen(a.x.toDouble(), a.y.toDouble())) {
            val age = (g.now - a.at) * JourneyGame.TICK_MS / 1000.0
            c.alpha(max(0.0, min(1.0, 9.0 - age)).toFloat())
            turned(c, "spear_stuck", a.x.toDouble(), a.y.toDouble(), a.d * 90.0)
            c.alpha(1f)
        }
        if (g.crownX >= 0 && g.state != JourneyGame.State.WON) drawCrown(c)
        for (h in g.harps) if (!h.taken) drawHarp(c, h)
        for (a in g.targets) drawTarget(c, a)
        for (a in g.sheep) drawSheep(c, a)
        for (a in g.twins) drawTwin(c, a, f)
        for (a in shades) if (nightNow < 0.99 && seen(a.x, a.y, a.r)) {
            val m = a.mouths.minByOrNull { g.distance(it.first, it.second) } ?: Pair(-99.0, -99.0)
            c.night(px(m.first), px(m.second), (4.5 * CELL).toFloat(), (0.93 * (1 - nightNow)).toFloat(), a.cells)
            for (h in g.harps) if (!h.taken && a.d.has(h.x.toDouble(), h.y.toDouble())) drawHarp(c, h, 0.75 * (1 - nightNow))
        }
        drawCover(c)
        for (a in g.gates) drawGate(c, a)
        for (a in g.gates) if (!a.bare && !a.wall) drawPegs(c, pegs(a), a.keptAt)
        for (b in g.bridges) if (!b.bare) drawPegs(c, pegs(b), b.keptAt)
        for (a in g.sauls) drawAim(c, a)
        // the clocks hang behind those who go through
        for (a in g.gates) drawClock(c, a)
        for (a in g.bridges) if (!a.latched && a.out > 0) drawClock(c, a.ch, (a.x0 + a.x1) / 2.0, (a.y0 + a.y1) / 2.0)
        for (a in g.seas) if (a.t >= 0 && a.left() > 0) a.shore.let { (x, y) -> if (seen(x, y, 2.0)) clock(c, a.left(), a.hold, a.ch.color, px(x), px(y), 1.0) }
        for (a in g.twins) if (g.gates.any { it.open > 0.3 && abs(a.seenX - (it.x0 + it.x1) / 2.0) < 1.6 && abs(a.seenY - (it.y0 + it.y1) / 2.0) < 1.6 }) drawTwin(c, a, f)
        drawDavid(c, f)
        for (a in g.laps) drawLaps(c, a)
        for (d in decor) if (d.top && !d.over) drawDecor(c, d)
        if (nightNow > 0.01) {
            c.night(px(lerp(g.prevHeadX, g.headX, f)), px(lerp(g.prevHeadY, g.headY, f)), (3.9 * CELL).toFloat(), (nightNow * 0.94).toFloat())
            // a line that is alight shines in the dark, and so does the clock it burns down to; the others glimmer
            for (w in wires) if (sourceOf(w)?.on ?: w.ch.on) drawWire(c, w) else glimmer(c, w, nightNow)
            // two eyes look at him
            for (a in g.sheep) if (g.distance(a.x.toDouble(), a.y.toDouble()) > 3 && sin(clock * 0.9 + a.homeX) > -0.96) for (side in -1..1 step 2) {
                val x = px(a.x.toDouble()) + side * 7f; val y = px(a.y.toDouble()) - 3f
                c.disc(x, y, 5.5f, withAlpha(0xFFF6D8, 0.92 * nightNow)); c.disc(x + 1f, y + 1f, 2.4f, withAlpha(0x101010, nightNow))
            }
            for (b in g.buttons) if (!b.on) c.disc(px(b.midX), px(b.midY), 6f, withAlpha(colorOf(b.ch.color), 0.6 * nightNow))
            for (b in g.plates) if (!b.on) c.ring(px(b.midX), px(b.midY), 10f, 4f, withAlpha(colorOf(b.ch.color), 0.5 * nightNow))
            for (a in g.gates) if (!a.wall && !a.bare && a.need == 0 && a.ch != null && seen((a.x0 + a.x1) / 2.0, (a.y0 + a.y1) / 2.0, 5.0)) for (side in 0..1) {
                val x = px(if (a.vertical) a.x0.toDouble() else if (side == 0) a.x0 - 1.0 else a.x1 + 1.0); val y = px(if (!a.vertical) a.y0.toDouble() else if (side == 0) a.y0 - 1.0 else a.y1 + 1.0)
                c.ring(x, y, 11f, 4f, withAlpha(colorOf(a.ch.color), (if (a.ch.on) 0.85 else 0.5) * nightNow))
                if (a.not) c.line(x - 6f, y, x + 6f, y, 4f, withAlpha(0xFFFFFF, 0.6 * nightNow))
            }
            for (a in g.gates) drawClock(c, a)
            for (h in g.harps) if (!h.taken) drawHarp(c, h, 0.75 * nightNow)
            for (a in g.lamps) if (a.lit) drawLamp(c, a)
            // he and what is near him are over the lines, as by day
            for (a in g.sheep) if (g.distance(a.x.toDouble(), a.y.toDouble()) < 2) drawSheep(c, a)
            drawDavid(c, f, 2.2)
        }
        for (a in g.towers) drawTower(c, a)
        for (d in decor) if (d.over) drawDecor(c, d)
        for (a in g.sauls) drawSaul(c, a)
        for (a in g.spears) drawSpear(c, a, f)
        for (a in g.stones) drawStone(c, a, f)
        if (g.stopped) c.box(px(l - 1), px(t - 1), ((g.viewW + 2) * CELL).toFloat(), ((g.viewH + 2) * CELL).toFloat(), 0x20FFD860)
        for (w in waves) if (clock >= w.born && seen(w.x, w.y, 6.0)) {
            val k = (clock - w.born) / w.life
            c.ring(px(w.x), px(w.y), ((w.from + (w.to - w.from) * k * (2 - k)) * CELL).toFloat(), (w.width * (1 - 0.6 * k)).toFloat(), withAlpha(w.color, 0.95 * (1 - k)))
        }
        drawBits(c)
        drawFlights(c)
        c.restore()

        drawIris(c, width, height, s, f)
        drawTitle(c, width, height)
        drawCaption(c, width, height)
        when (g.state) {
            JourneyGame.State.WON -> drawEnd(c, width, height)
            JourneyGame.State.OVER -> drawOver(c, width, height)
            else -> drawCount(c, height)
        }
    }

    /** Runs over the cells that a thing takes. */
    private inline fun each(p: Placed, f: (Double, Double) -> Unit) { for (y in p.y..p.y1) for (x in p.x..p.x1) f(x.toDouble(), y.toDouble()) }

    // ---- a room's own title: while the game waits in its door, and a moment longer

    private class Caption(val en: String, val from: String, val he: String, val fromHe: String, /** its place, if the zone tells one (titles.py) */ val at: Pair<Double, Double>?)
    private val captions = HashMap<String, Caption>().also { m ->
        for (s in g.map.specs) if (s.kind == "caption") {
            fun word(i: Int, or: String) = s.args.getOrNull(i)?.replace('_', ' ')?.trim()?.ifEmpty { null } ?: or
            m["${s.zone.name}/${s.args[0]}"] = Caption(word(1, ""), word(2, ""), word(3, word(1, "")), word(4, word(2, "")),
                s.opts["at"]?.split(',')?.let { Pair(it[0].toDouble() / g.viewW, it[1].toDouble() / g.viewH) })
        }
    }
    private var caption: Caption? = null
    private var captionAt = -99.0
    private var captionEnd = -99.0
    /** How often the game has waited in a door: the first times it says what for. */
    private var looks = 0

    private var titlePlace: Pair<Double, Double>? = null

    /** Where a room's title hides least of it: its middle and its upper edge, as parts of the picture. Above in the middle if that is
     *  as good as any other place; never under the count or the buttons in the corner. */
    private fun placeFor(a: Caption): Pair<Double, Double> {
        val x0 = g.camera.goalX + 0.5; val y0 = g.camera.goalY + 0.5
        val half = max((if (hebrew) a.he else a.en).length * 0.27, (if (hebrew) a.fromHe else a.from).length * 0.15) + 0.4
        fun hidden(mx: Double, top: Double): Double {
            fun under(x: Double, y: Double, r: Double) = x > x0 + mx - half - r && x < x0 + mx + half + r && y > y0 + top - r && y < y0 + top + 1.9 + r
            var n = 0.0
            for (y in (y0 + top).toInt()..(y0 + top + 2).toInt()) for (x in (x0 + mx - half).toInt()..(x0 + mx + half).toInt())
                if (g.map.inside(x, y) && g.isPath(x, y) && under(x.toDouble(), y.toDouble(), 0.3)) n += if (g.goalAt(x, y) >= 0) 1.0 else 2.0       // (Jonathan's way, David's way)
            for (t in g.gates) if (under((t.x0 + t.x1) / 2.0, (t.y0 + t.y1) / 2.0, 1.5)) n += 4
            for (t in g.targets) if (under(t.midX, t.midY, 0.8)) n += 4
            for (t in g.towers) if (under(t.px, t.py, 1.0)) n += 4
            for (d in decor) if (under(d.x, d.y, 0.8)) n += 0.5
            return n
        }
        var best = Pair(0.5, 0.0); var least = 1e9
        val w = g.viewW
        for (low in 0..1) {
            // (below, only when it doesn't say there what to do)
            if (low == 1 && looks <= 2) continue
            var mx = half + (if (low == 0) 8.4 else 0.3)
            while (mx <= w - half - (if (low == 0) 4.4 else 0.3)) {
                val n = hidden(mx, if (low == 0) 0.0 else g.viewH - 2.1) + abs(mx - w / 2) * 0.12 + low * 2.0
                if (n < least - 1e-6) { least = n; best = Pair(mx / w, if (low == 0) 0.0 else 1 - 2.1 / g.viewH) }
                mx += 0.5
            }
        }
        return best
    }

    private fun drawCaption(c: Gfx, width: Float, height: Float) {
        // where a king walks on the upper wall, right behind the title, it is gone after three seconds, or as soon as David sets off
        val king = g.towers.any { it.dir == DOWN && it.py < t + 2 && it.px > l && it.px < l + g.viewW }
        if (g.looking && !(king && clock - captionAt > 2.5)) captionEnd = clock + (if (king) 0.5 else TITLE)
        val left = captionEnd - clock
        if (left <= 0 && !g.looking) return
        val here = min(1.0, (clock - captionAt) / 0.3)
        val k = min(here, left / 0.5)
        val a = caption
        if (a != null && k > 0) {
            val cell = height / g.viewH.toFloat()
            val half = max((if (hebrew) a.he else a.en).length * 0.27, (if (hebrew) a.fromHe else a.from).length * 0.15).toFloat() * cell
            val (x, y) = titlePlace ?: (a.at ?: placeFor(a)).also { titlePlace = it }
            c.line((width * x).toFloat() - half + 0.6f * cell, (height * (y + 0.067)).toFloat(), (width * x).toFloat() + half - 0.6f * cell, (height * (y + 0.067)).toFloat(), 1.84f * cell, withAlpha(0x101828, 0.36 * k))
            outlined(c, if (hebrew) a.he else a.en, (width * x).toFloat(), (height * (y + 0.066)).toFloat(), height * 0.066f, 0xFFFFFFFF.toInt(), k, 0)
            outlined(c, if (hebrew) a.fromHe else a.from, (width * x).toFloat(), (height * (y + 0.112)).toFloat(), height * 0.036f, 0xFFFFE27A.toInt(), k, 0)
        }
        if (!g.looking) return
        // everything waits: marks run ahead of him, the way he will go
        val u = height / (g.viewH * CELL).toFloat()
        val x = ((g.headX - l) * CELL * u).toFloat(); val y = ((g.headY - t) * CELL * u).toFloat()
        for (i in 0..2) {
            val on = 0.35 + 0.65 * max(0.0, sin(clock * 5 - i * 0.9))
            val s = (1.25f + 0.62f * i) * CELL * u; val r = 0.26f * CELL * u
            c.save()
            c.move(x, y)
            c.turn(g.dir * 90f)
            for (pass in 0..1) for (side in intArrayOf(-1, 1))
                c.line(side * r, -s + r, 0f, -s, (if (pass == 0) 11f else 6f) * u, withAlpha(if (pass == 0) INK else 0xFFFFFF, on * here))
            c.restore()
        }
        if (looks <= 2 && g.lookFor > 250) {
            val s = if (hebrew) "הכול מחכה לך: החליקו כדי להמשיך" else "Everything waits for you. Swipe to go on"
            val y = height * (if ((titlePlace?.second ?: 0.0) <= 0.5) 0.955f else if (king) 0.83f else 0.075f); val k = min(1.0, (g.lookFor - 250) / 80.0); val half = s.length * 0.0108f * height
            c.line(width / 2 - half, y - 0.016f * height, width / 2 + half, y - 0.016f * height, 0.07f * height, withAlpha(0x101828, 0.4 * k))
            outlined(c, s, width / 2, y, height * 0.045f, 0xFFFFFFFF.toInt(), k, 0)
        }
    }

    private var goldAt = -99.0
    private val harpsInAll = g.harps.size + (g.gates.firstOrNull { it.need > 0 }?.need ?: 0) * (if (g.harpRoom != null || g.map.specs.any { it.kind == "harproom" }) 1 else 0)

    private var countNow = 1.0

    /** The notes that follow him, with a ring that fills until they turn into score; and the score, in gold. When David is under them they
     *  are hardly there. */
    private fun drawCount(c: Gfx, height: Float) {
        val u = height / 726f
        val v = countNow
        val since = (g.now - g.grewAt) * JourneyGame.TICK_MS / 1000.0
        val pop = 1 + 0.35 * max(0.0, 1 - since / 0.25)
        fun icon(name: String, x: Float, size: Double) {
            c.save()
            c.move(x * u, 40 * u)
            c.scale((0.95 * u * size).toFloat(), (0.95 * u * size).toFloat())
            c.alpha(v.toFloat())
            c.sprite(name, 0f, 0f)
            c.alpha(1f)
            c.restore()
        }
        // (a dark ground, so that they are read over snow and sand as well)
        val wide = 214 + 21 * "${max(0, g.score)}".length
        c.line(44 * u, 40 * u, (wide - 22) * u, 40 * u, 72 * u, withAlpha(0x101828, 0.42 * v))
        val full = min(1.0, g.notes / max(1.0, g.how["bank"]))
        c.ring(44 * u, 40 * u, 33 * u, 7 * u, withAlpha(0x101828, 0.31 * v))
        if (full > 0) c.arc(44 * u, 40 * u, 33 * u, 5 * u, 0f, (360 * full).toFloat(), withAlpha(0xFFD020, v))
        icon("note_count", 44f, 0.84 * pop)
        outlined(c, "${g.notes}", 86 * u, 53 * u, 38 * u, 0xFFFFFFFF.toInt(), v, -1)
        val coming = flights.count { it.home }
        icon("score_count", 178f, 0.84 * (1 + 0.45 * max(0.0, 1 - (clock - goldAt) / 0.2)))
        outlined(c, "${max(0, g.score - coming)}", 206 * u, 53 * u, 38 * u, 0xFFFFE27A.toInt(), v, -1)
    }

    private fun drawFlights(c: Gfx) {
        for (f in flights) {
            val k = (clock - f.born) / f.life
            if (k !in 0.0..1.0) { if (k < 0 && f.home) turned(c, "note0", l + f.x0, t + f.y0, 0.0); continue }
            val e = k * k * (3 - 2 * k)
            val x = l + f.x0 + (f.x1 - f.x0) * e; val y = t + f.y0 + (f.y1 - f.y0) * e - sin(k * PI) * 1.6
            val gold = if (f.home) k > 0.45 else k < 0.55
            turned(c, if (gold) "note_gold" else "note0", x, y, 360 * k, 1.0 - 0.25 * (if (f.home) k else 1 - k))
        }
    }

    private fun outlined(c: Gfx, s: String, x: Float, y: Float, size: Float, color: Int, a: Double, align: Int) {
        val o = max(1.5f, size * 0.055f)
        // eight dark copies lie on each other, so each fades faster than the white
        for (k in 0 until 8) c.text(s, x + o * cos(k * PI / 4).toFloat(), y + o * sin(k * PI / 4).toFloat(), size, withAlpha(0x101828, a * a * a), align)
        c.text(s, x, y, size, withAlpha(color, a), align)
    }

    private fun drawEnd(c: Gfx, width: Float, height: Float) {
        val a = (g.now - g.wonAt) * JourneyGame.TICK_MS / 1000.0 - 1.6
        if (a < 0) return
        val k = min(1.0, a / 0.6)
        val size = height * 0.1f
        // in the free sky below the last bend, wherever the view stands
        val x = (width * ((g.crownX + 8.3 - g.camera.left(1.0)) / g.viewW).coerceIn(0.2, 0.8)).toFloat()
        val y = (height * ((g.crownY + 4.6 - g.camera.top(1.0)) / g.viewH).coerceIn(0.2, 0.86)).toFloat()
        val s = (earlier.ticks + g.playTicks) * JourneyGame.TICK_MS / 1000
        val time = "${s / 60}:${(s % 60).toString().padStart(2, '0')}"
        outlined(c, if (hebrew) "דוד המלך!" else "King David!", x, y, size, 0xFFFFD800.toInt(), k, 0)
        val n = g.score + g.notes
        outlined(c, if (hebrew) "$n מתוך $harpsInAll תווים   $time   נפילות: ${earlier.falls + g.falls}" else "$n of $harpsInAll notes   $time   falls: ${earlier.falls + g.falls}",
            x, y + height * 0.09f, size * 0.5f, 0xFFFFFFFF.toInt(), k, 0)
    }

    /** Nothing was left of the score. */
    private fun drawOver(c: Gfx, width: Float, height: Float) {
        val a = (g.now - g.overAt) * JourneyGame.TICK_MS / 1000.0
        val k = min(1.0, a / 0.4)
        val x = ((g.headX - l) / g.viewW * width).toFloat(); val y = ((g.headY - t) / g.viewH * height).toFloat()
        c.night(x, y, (height * 0.17 * k).toFloat(), 1f)
        val ty = if (y > height * 0.55f) height * 0.3f else height * 0.72f
        outlined(c, if (hebrew) "המשחק נגמר" else "Game over", width / 2, ty, height * 0.12f, 0xFFFFFFFF.toInt(), k, 0)
        val s = (earlier.ticks + g.playTicks) * JourneyGame.TICK_MS / 1000
        val time = "${s / 60}:${(s % 60).toString().padStart(2, '0')}"
        // (the furthest world, also when he lies some steps back in the one before)
        val far = g.map.zoneAt(g.lamp?.x ?: g.ox).let { if (hebrew) it.titleHe else it.titleEn }
        outlined(c, if (hebrew) "$far   נבלים: ${earlier.harps + g.harpsTaken}   $time" else "$far   harps: ${earlier.harps + g.harpsTaken}   $time", width / 2, ty + height * 0.09f, height * 0.05f, 0xFFFFE27A.toInt(), k, 0)
        val b = max(0.0, min(1.0, (a - 1.2) / 0.4)) * (0.75 + 0.25 * sin(clock * 4))
        outlined(c, if (hebrew) "נגיעה: מהתחלה" else "Tap to start again", width / 2, ty + height * 0.18f, height * 0.045f, 0xFFFFFFFF.toInt(), b, 0)
    }

    private fun lerp(a: Double, b: Double, f: Double) = a + (b - a) * f

    private fun turned(c: Gfx, sprite: String, x: Double, y: Double, deg: Double, size: Double = 1.0) {
        c.save()
        c.move(px(x), px(y))
        if (deg != 0.0) c.turn(deg.toFloat())
        if (size != 1.0) c.scale(size.toFloat(), size.toFloat())
        c.sprite(sprite, 0f, 0f)
        c.restore()
    }

    private fun frame(ms: Int, shift: Int): Int = WAVE[((clock * 1000 / ms).toInt() + shift) and 3]

    /** David and his notes ([near]: only those so near to him, in cells). */
    private fun drawDavid(c: Gfx, f: Double, near: Double = 99.0) {
        val s = lerp(g.prevBodyS, g.bodyS, f)
        val sinceHarp = (g.now - g.grewAt) * JourneyGame.TICK_MS / 1000.0
        for (i in g.notes - 1 downTo 0) {
            g.wayPoint(s - (i + 1), p)
            if (p[2] <= 0 || !seen(p[0], p[1]) || g.distance(p[0], p[1]) > near) continue
            // a harp's joy runs down the tail
            val wave = 1 + 0.35 * max(0.0, 1 - abs(sinceHarp * 22 - i) / 1.6)
            // it is in the way of the turn he wants to make: no, not over me
            val no = if (i == g.knot && g.now - g.knotAt in 0..90) 1 - (g.now - g.knotAt) / 90.0 else 0.0
            if (no > 0) c.ring(px(p[0]), px(p[1]), (24 + 9 * (1 - no)).toFloat(), 5f, withAlpha(0xE03C31, no))
            turned(c, "note${frame(110, i)}", p[0], p[1], sin(clock * 5 + i * 0.7) * 5 + sin((g.now - g.knotAt) * 0.45) * 24 * no, p[2] * wave * (1 + 0.3 * no))
        }
        var x = lerp(g.prevHeadX, g.headX, f); var y = lerp(g.prevHeadY, g.headY, f)
        // crowned, he takes his seat
        g.seat?.let { (sx, sy) -> if (g.state == JourneyGame.State.WON) (((g.now - g.wonAt) * JourneyGame.TICK_MS / 1000.0 - 1.5) / 1.1).coerceIn(0.0, 1.0).let { k -> val e = k * k * (3 - 2 * k); x += (sx - x) * e; y += (sy - y) * e - 0.5 * sin(k * PI) } }
        // he waits for a swipe
        val waits = if (g.looking) (g.lookFor - 130) * JourneyGame.TICK_MS / 1000.0 else (g.now - max(0, g.upAt)) * JourneyGame.TICK_MS / 1000.0 - 0.9
        if ((g.state == JourneyGame.State.WAIT || g.looking) && waits > 0) (waits / 1.5 % 1.0).let { k ->
            c.ring(px(x), px(y), (30 + 46 * k).toFloat(), (7 - 4 * k).toFloat(), withAlpha(INK, 0.45 * (1 - k)))
            c.ring(px(x), px(y), (30 + 46 * k).toFloat(), (4 - 2.5 * k).toFloat(), withAlpha(0xFFFFFF, 0.95 * (1 - k)))
        }
        val wear = g.map.zoneAt(g.ox).wear
        // (a light edge, and a little larger than life: he is the one to be looked at)
        fun him(deg: Double, size: Double) { turned(c, "david_edge", x, y, deg, size * BIG); turned(c, "david", x, y, deg, size * BIG) }
        fun lies(deg: Double, size: Double) { if (wear != "") turned(c, wear, x, y, deg, size * BIG); him(deg, size) }
        when (g.state) {
            JourneyGame.State.OVER -> lies(g.headAng + 180, 0.65)
            JourneyGame.State.FALLEN -> {
                val a = (g.now - g.fellAt) * JourneyGame.TICK_MS / 1000.0
                val k = min(1.0, a / 0.5)
                lies(g.headAng + 540 * k * (2 - k), 1 - 0.35 * k)
            }
            else -> {
                // (while everything waits he has to be found at a glance)
                if (g.safe && !g.held && ((g.now / 14) and 1) == 0) c.alpha(0.35f)
                var a = g.prevHeadAng
                a += (g.headAng - a) * f
                val won = if (g.state == JourneyGame.State.WON) (g.now - g.wonAt) * JourneyGame.TICK_MS / 1000.0 else 0.0
                // crowned, he is great
                val great = max(0.0, min(1.0, (won - 0.7) / 0.35)).let { 1 + 0.9 * sin(it * 2.2) / sin(2.2) }
                // he turns to face us while the crown flies onto his head
                val w = min(1.0, won / 0.7)
                if (won > 0) a += (((180 - a) % 360 + 540) % 360 - 180) * w
                if (wear != "" && won <= 0) turned(c, wear, x, y, a, g.portalSize(x, y) * BIG)
                him(a, g.portalSize(x, y) * great)
                c.alpha(1f)
                if (won > 0) turned(c, "crown", x, y - 0.44 * great * w - 1.6 * sin(w * PI), (1 - w) * 360, (1.25 - 0.85 * w) * great)
            }
        }
    }

    private fun drawHarp(c: Gfx, h: Harp, alpha: Double = 1.0) {
        if (!seen(h.x.toDouble(), h.y.toDouble())) return
        c.alpha(alpha.toFloat())
        c.sprite("harp${frame(110, h.x + h.y)}", px(h.x.toDouble()), px(h.y.toDouble()) + (sin(clock * 3 + h.x) * 2).toFloat())
        c.alpha(1f)
    }

    private fun drawSun(c: Gfx, a: Sun) {
        val x = a.midX; val y = a.midY
        if (!seen(x, y, 3.0)) return
        val on = g.stopped && g.now - a.onAt < a.hold
        val big = 1 + 0.75 * max(a.x1 - a.x, a.y1 - a.y)
        // its rays: long and short ones by turns, and they breathe
        if (on) for (pass in 0..1) for (i in 0 until 16) {
            val a = (i * PI / 8 + clock * 0.5); val r0 = 24 * big; val r1 = (if (i % 2 == 0) 47 else 38) * big * (1 + 0.06 * sin(clock * 5 + i * PI))
            c.line(px(x) + (cos(a) * r0).toFloat(), px(y) + (sin(a) * r0).toFloat(), px(x) + (cos(a) * r1).toFloat(), px(y) + (sin(a) * r1).toFloat(), ((if (pass == 0) 9.0 else 5.5) * (0.6 + 0.4 * big)).toFloat(), if (pass == 0) INK else 0xFFFFD83C.toInt())
        }
        turned(c, "sun_${if (on) 1 else 0}", x, y, 0.0, big / 3)
        if (on) bow(c, px(x), px(y), (33 * big).toFloat(), 6f, (g.sunUntil - g.now) / a.hold.toDouble(), 0xFFFFD020.toInt())
    }

    /** Jonathan, on his way from cell to cell; he starts back a little where a wall holds him. */
    private fun drawTwin(c: Gfx, a: Twin, f: Double) {
        val x = lerp(a.wasX, a.seenX, f); val y = lerp(a.wasY, a.seenY, f)
        if (a.gone || !seen(x, y)) return
        c.disc(px(x), px(y) + 6f, 17f, 0x30000000)
        if (a.glass) {
            // who does everything the other way round is seen in a hand mirror that goes along with him
            c.save()
            c.move(px(x), px(y))
            for (pass in 0..1) c.line(0f, 24f, 0f, 43f, if (pass == 0) 12f else 7f, if (pass == 0) INK else 0xFFE8B030.toInt())
            c.scale(0.92f, 1.06f)
            c.disc(0f, 0f, 31f, INK); c.disc(0f, 0f, 29f, 0xFFE8B030.toInt()); c.disc(0f, 0f, 24.5f, 0xFF9A6A14.toInt()); c.disc(0f, 0f, 23f, 0xFFD4F1FF.toInt())
            c.line(-15f, 4f, 4f, -16f, 4f, 0xE0FFFFFF.toInt()); c.line(-7f, 12f, 13f, -9f, 2.5f, 0xE0FFFFFF.toInt())
            c.restore()
        }
        val hit = (g.now - a.clangAt) / 40.0
        if (a.shield < 0) turned(c, a.skin + "_edge", x, y, a.dir * 90.0, FRIEND * (1 + 0.06 * sin(a.step * PI)))
        turned(c, a.skin, x, y, if (a.shield >= 0) 0.0 + (if (hit in 0.0..1.0) sin(hit * 12) * 12 * (1 - hit) else 0.0) else a.dir * 90.0, (if (a.shield < 0) FRIEND else 1.0) * (1 + 0.06 * sin(a.step * PI)))
    }

    private fun drawStone(c: Gfx, a: Stone, f: Double) {
        val k = min(1.0, (a.k + f) / JourneyGame.STONE)
        val x = a.x + dx(a.d) * k; val y = a.y + dy(a.d) * k
        if (!seen(x, y)) return
        c.line(px(x - dx(a.d) * 0.3), px(y - dy(a.d) * 0.3), px(x - dx(a.d) * 1.6), px(y - dy(a.d) * 1.6), 7f, 0x66FFFFFF)
        turned(c, "stone", x, y, clock * 900 % 360, 1.25)
    }

    /** What tells how far the walls of Jericho are gone: a horn for every time around them. */
    private fun drawLaps(c: Gfx, a: Laps) {
        if (a.on && g.now - a.onAt > 200 || !seen(a.x, a.y, 6.0)) return
        for (i in 0 until a.need) c.sprite("horn_${if (i < a.done) 1 else 0}", px(a.x + (i - (a.need - 1) / 2.0) * 0.62), px(a.y))
    }

    private fun drawLamp(c: Gfx, a: Lamp) {
        if (!seen(a.x.toDouble(), a.y.toDouble())) return
        c.sprite(if (a.lit) "lamp_on${frame(90, 0)}" else "lamp_off", px(a.x.toDouble()), px(a.y.toDouble()))
    }

    private fun drawPortal(c: Gfx, a: Portal) {
        if (!seen(a.x.toDouble(), a.y.toDouble(), 2.0)) return
        turned(c, "portal_${a.color}", a.x.toDouble(), a.y.toDouble(), clock * 120 % 360, 1 + 0.05 * sin(clock * 4))
    }

    private fun drawCrown(c: Gfx) {
        val x = g.crownX.toDouble(); val y = g.crownY.toDouble()
        if (!seen(x, y)) return
        turned(c, "crown", x, y + sin(clock * 2.4) * 0.08, sin(clock * 1.7) * 6, 1.25)
    }

    private fun drawSheep(c: Gfx, a: Sheep) {
        val k = if (a.hop > 0) min(1.0, a.hop / JourneyGame.STEP.toDouble()) else 0.0
        val x = a.x + (a.px - a.x) * k; val y = a.y + (a.py - a.y) * k
        if (!seen(x, y)) return
        if (g.seaOn(a.x, a.y)?.dry(a.y * g.map.w + a.x) == false) for (i in 0 until 8)            // it swims, with a rubber ring
            c.arc(px(x), px(y), 25f, 13f, i * 45f + (sin(clock * 3) * 6).toFloat(), 45.5f, if (i % 2 == 0) 0xFFE8483C.toInt() else 0xFFFFFFFF.toInt())
        turned(c, if (a.hop > 0 && (a.hop / 6 and 1) == 0) "sheep1" else "sheep0", x, y, a.face * 90.0 + when {
                (g.now - a.noAt) in 0..130 -> sin((g.now - a.noAt) * 0.16) * 16 * (1 - (g.now - a.noAt) / 130.0)           // no, that way it can't
                a.restless && a.hop == 0 -> sin(clock * 16) * 9
                else -> 0.0
            },
            1 + 0.08 * sin(k * PI))
        // what has stuck in its wool stays there for a while: a pincushion
        pins[a]?.let { l ->
            l.removeAll { clock - it.first > 9 }
            for ((i, p) in l.withIndex()) {
                val side = ((i * 7) % 5 - 2) * 0.13; val d = p.second
                c.alpha(min(1.0, (9 - (clock - p.first)) / 1.5).toFloat())
                turned(c, "spear_stuck", x - dx(d) * 0.55 + dy(d) * side, y - dy(d) * 0.55 + dx(d) * side, d * 90.0 + side * 60)
            }
            c.alpha(1f)
        }
    }
    private val pins = HashMap<Sheep, ArrayList<Pair<Double, Int>>>()

    private fun drawTarget(c: Gfx, a: Target) {
        val x = a.midX; val y = a.midY
        if (!seen(x, y, 3.0)) return
        val since = if (a.onAt < 0) 99.0 else (g.now - a.onAt) * JourneyGame.TICK_MS / 1000.0
        if (a.rope) {
            turned(c, if (a.on) "rope_cut" else "rope", x, y, if (a.upright) 90.0 else 0.0)
        } else {
            val shake = if (since < 1.2) sin(since * 60) * 0.09 * (1.2 - since) else 0.0
            val big = 1.0 + 0.62 * (max(a.x1 - a.x, a.y1 - a.y))                  // a great one hangs over some cells
            turned(c, "gong_${a.ch.color}_${if (a.on) 1 else 0}", x + shake, y, 0.0, big)
            if (a.hold > 0 && !a.done) dial(c, px(x), px(y), (27 * big).toFloat())
            if (a.runs) bow(c, px(x), px(y), (27 * big).toFloat(), 5f, g.left(a), colorOf(a.ch.color))
            if (since < 0.8) c.ring(px(x), px(y), (30 + since * 190).toFloat(), 4f, withAlpha(0xFFD800, 0.7 - since * 0.85))
        }
    }

    private val sixes = g.stars.groupBy { it.ch }.values.filter { it.size == 6 }

    private fun drawStars(c: Gfx) {
        for (a in g.stars) if (seen(a.x.toDouble(), a.y.toDouble(), 2.0)) {
            val on = a.ch.on
            val left = if (a.on && !on) 1 - (g.now - a.onAt) / JourneyGame.STAR_HOLD.toDouble() else 1.0
            val blink = a.on && !on && left < 0.25 && ((clock * 8).toInt() and 1) == 0
            turned(c, if (a.on && !blink) "star_on" else "star_off", a.x.toDouble(), a.y.toDouble(),
                if (a.on) clock * 40 % 360 else 0.0, if (a.on) 1.15 + 0.1 * sin(clock * 6) else 1.0)
            if (a.on && !on) c.ring(px(a.x.toDouble()), px(a.y.toDouble()), (34 * left + 6).toFloat(), 3f, withAlpha(0xFFF4B0, 0.8))
        }
        for (six in sixes) if (six[0].ch.on) {
            // the six points join into two triangles
            val k = min(1.0, (g.now - six.maxOf { it.onAt }) / 320.0)
            for (tri in 0..1) for (e in 0..2) {
                val a = six[tri + 2 * e]; val b = six[tri + 2 * ((e + 1) % 3)]
                val x1 = a.x + (b.x - a.x) * k; val y1 = a.y + (b.y - a.y) * k
                c.line(px(a.x.toDouble()), px(a.y.toDouble()), px(x1), px(y1), 16f, withAlpha(0x6FB7FF, 0.35))
                c.line(px(a.x.toDouble()), px(a.y.toDouble()), px(x1), px(y1), 6f, withAlpha(0xEAF6FF, 0.95))
            }
        }
    }

    /** For the scenery what the giant's fall turns on is on once he lies: else there would be two of him. */
    private fun shows(ch: Channel): Boolean = ch.on && ch.sources.none { it is Tower && it.on && g.now - it.onAt < TOPPLE } && !falls(ch) || curtains[ch]?.target == true
    /** Something falls over just now because this colour has gone on. */
    private fun falls(ch: Channel): Boolean = ch in falling && ch.sources.any { it.on && g.now - it.onAt in 0 until FALL }
    private val falling = decor.filter { it.fall != null }.mapNotNull { it.off }.toSet()
    /** What has yet to hit the ground: when, and from where to where (its foot, its head). */
    private val thuds = ArrayList<DoubleArray>()
    /** Gates that the scenery draws: they stay open while somebody stands in them, whatever their colour does. */
    private val curtains = g.gates.filter { it.bare && !it.not && it.ch != null }.associateBy { it.ch!! }

    /** Since when what a colour brings is to be seen. */
    private val began = HashMap<Channel, Double>()
    private val brought = decor.filter { it.frames > 1 }.mapNotNull { it.on }.distinct()

    private fun drawDecor(c: Gfx, d: Decor) {
        val x = d.x + (if (d.drift != 0.0) sin(clock * 0.7 + d.phase) * d.drift else 0.0)
        val y = d.y + (if (d.drift != 0.0) sin(clock * 1.1 + d.phase * 2) * d.drift * 0.6 else 0.0)
        if (!seen(x, y, 4.0) || d.sea != null && d.sea.t < 0 || d.on?.let { shows(it) } == false || d.off?.let { shows(it) } == true) return
        if (d.fall != null && d.off != null && falls(d.off)) {
            // it begins slowly, and turns about its foot
            val k = d.off.sources.filter { it.on }.maxOf { g.now - it.onAt }.let { (it / FALL.toDouble()).coerceIn(0.0, 1.0) }
            val (x0, y0, x1, y1, deg) = d.fall
            c.save()
            c.move(px(x0 + (x1 - x0) * k * k), px(y0 + (y1 - y0) * k * k))
            c.turn((deg * k * k * k).toFloat())
            c.sprite(d.sprite, ((d.x - x0) * CELL).toFloat(), ((d.y - y0) * CELL).toFloat())
            c.restore()
            return
        }
        // (what a colour brings begins at its beginning)
        val step = d.on?.let { began[it] }?.let { ((clock - it) * 1000 / d.ms).toInt() } ?: ((clock * 1000 / d.ms).toInt() + d.phase)
        val name = if (d.frames > 1) d.sprite + (if (d.once) min(step, d.frames - 1) else step % d.frames) else d.sprite
        val a = sin(clock * 1.6 + d.phase) * d.sway + clock * d.spin
        val way = if (d.flip) cos(clock * 0.7 + d.phase) * 6 else 1.0          // below 1 it is turning round
        fun one(name: String, x: Double, y: Double) {
            if (a == 0.0 && way >= 1) { c.sprite(name, px(x), px(y)); return }
            c.save()
            c.move(px(x), px(y))
            if (way < 1) c.scale((if (way < 0) min(-0.15, max(-1.0, way)) else max(0.15, way)).toFloat(), 1f)
            c.turn((a % 360).toFloat())
            c.sprite(name, 0f, 0f)
            c.restore()
        }
        val there = if (d.shy <= 0) 1.0 else ((g.distance(x, y) - d.shy) / 1.6).coerceIn(0.0, 1.0)
        if (there <= 0) return
        if (there < 1) c.alpha(there.toFloat())
        if (d.shade != null) one(d.shade, x + d.shadeX, y + d.shadeY)
        one(name, x, y)
        if (there < 1) c.alpha(1f)
    }

    /** The source a wire begins at, if it begins at one. */
    private fun sourceOf(w: Wire) = w.ch.sources.firstOrNull { it is Placed && it.has(w.pts[0].first.toInt(), w.pts[0].second.toInt()) }

    private fun lengthOf(w: Wire): Double = (1 until w.pts.size).sumOf { abs(w.pts[it].first - w.pts[it - 1].first) + abs(w.pts[it].second - w.pts[it - 1].second) }

    /** The point [d] cells along a wire, or null past its end. */
    private fun along(w: Wire, d: Double): Pair<Double, Double>? {
        var left = d
        for (i in 1 until w.pts.size) {
            val a = w.pts[i - 1]; val b = w.pts[i]
            val len = abs(a.first - b.first) + abs(a.second - b.second)
            if (left <= len) {
                val k = if (len > 0) left / len else 0.0
                return Pair(a.first + (b.first - a.first) * k, a.second + (b.second - a.second) * k)
            }
            left -= len
        }
        return null
    }

    /** How far (cells) the fuse from a button has burnt, or -1 if none burns there. */
    private fun burnt(w: Wire): Double {
        val b = sourceOf(w) as? Timed ?: return -1.0
        return if (b.runs) (1 - g.left(b)) * lengthOf(w) else -1.0
    }

    /** The inlaid line from a button to what it moves: dull, then alight,
     *  with a pulse running along it when it is switched on. While the
     *  button's countdown runs, it burns down like a fuse: when the spark
     *  reaches the gate, the gate shuts. */
    private fun drawWire(c: Gfx, w: Wire) {
        if (w.pts.none { seen(it.first, it.second, 20.0) }) return
        val col = colorOf(w.ch.color)
        val src = sourceOf(w)
        val on = src?.on ?: w.ch.on
        val gone = burnt(w)
        // a light edge to see it by in the dark, a dark one for light ground, and the wire
        for (pass in 0..2) {
            var d = 0.0
            for (i in 0 until w.pts.size - 1) {
                val a = w.pts[i]; val b = w.pts[i + 1]
                val len = abs(a.first - b.first) + abs(a.second - b.second)
                fun piece(k0: Double, k1: Double, color: Int) {
                    if (k1 <= k0) return
                    c.line(px(a.first + (b.first - a.first) * k0), px(a.second + (b.second - a.second) * k0),
                        px(a.first + (b.first - a.first) * k1), px(a.second + (b.second - a.second) * k1),
                        when (pass) { 0 -> 14f; 1 -> 10f; else -> 5f }, color)
                }
                when (pass) {
                    0 -> piece(0.0, 1.0, 0x38FFFFFF)
                    1 -> piece(0.0, 1.0, 0x78000000)
                    else -> {
                        val k = if (len > 0) ((gone - d) / len).coerceIn(0.0, 1.0) else 0.0
                        piece(0.0, k, 0x90241A14.toInt())                       // burnt
                        piece(k, 1.0, if (on) col else withAlpha(col, 0.5))
                    }
                }
                d += len
            }
        }
        val at = src?.onAt ?: -1
        if (on && at >= 0) along(w, (g.now - at) * JourneyGame.TICK_MS / 1000.0 * 26)?.let { (x, y) ->
            c.disc(px(x), px(y), 13f, withAlpha(col, 0.5)); c.disc(px(x), px(y), 7f, 0xFFFFFFFF.toInt())
        }
        if (gone >= 0) along(w, gone)?.let { (x, y) ->
            val glow = (3 * sin(clock * 47) + 2 * sin(clock * 31)).toFloat()
            c.disc(px(x), px(y), 17f + glow, 0x66FF9A20); c.disc(px(x), px(y), 9f + glow * 0.4f, 0xFFFFD040.toInt()); c.disc(px(x), px(y), 4.5f, 0xFFFFFFFF.toInt())
        }
    }

    /** The marks around a button that runs down, like those of a kitchen clock: who sees it knows that he will have to hurry. */
    private fun dial(c: Gfx, x: Float, y: Float, r: Float) {
        c.ring(x, y, r, 9f, 0xB0101828.toInt())
        for (i in 0 until 12) {
            val a = i * PI / 6; val long = i % 3 == 0
            val u = sin(a).toFloat(); val v = -cos(a).toFloat()
            c.line(x + u * (r - (if (long) 4f else 2.5f)), y + v * (r - (if (long) 4f else 2.5f)), x + u * (r + (if (long) 4f else 2.5f)), y + v * (r + (if (long) 4f else 2.5f)),
                if (long) 3.4f else 2.4f, 0xFFFFFFFF.toInt())
        }
    }

    /** A plate; one that is longer than a cell is one slab. */
    private fun drawPlate(c: Gfx, b: Plate) {
        if (b.x1 > b.x || b.y1 > b.y) {
            val x = px(b.x.toDouble()) - 20.5f; val y = px(b.y.toDouble()) - 22f + (if (b.on) 2f else 0f)
            val w = (b.x1 - b.x) * CELL.toFloat() + 41f; val h = (b.y1 - b.y) * CELL.toFloat() + (if (b.on) 41f else 44f)
            c.box(x - 1.5f, y - 1.5f, w + 3f, h + 3f, INK)
            c.box(x, y, w, h, if (b.on) 0xFF605C56.toInt() else 0xFFCEC8B8.toInt())
        }
        each(b) { x, y -> c.sprite("plate_${b.ch.color}_${if (b.on) 1 else 0}", px(x), px(y)) }
        // the slabs' inner edges go
        val col = colorOf(b.ch.color)
        for (y in b.y..b.y1) for (x in b.x..b.x1) {
            if (x < b.x1) c.box(px(x + 0.5) - 14f, px(y.toDouble()) - (if (b.on) 8f else 10f), 28f, if (b.on) 16f else 19f, if (b.on) col else withAlpha(col, 0.85))
            if (y < b.y1) c.box(px(x.toDouble()) - (if (b.on) 8f else 10f), px(y + 0.5) - 14f, if (b.on) 16f else 20f, 28f, if (b.on) col else withAlpha(col, 0.85))
        }
    }

    /** A line in the dark that is not alight. */
    private fun glimmer(c: Gfx, w: Wire, k: Double) {
        if (w.pts.none { seen(it.first, it.second, 20.0) }) return
        for (i in 1 until w.pts.size) c.line(px(w.pts[i - 1].first), px(w.pts[i - 1].second), px(w.pts[i].first), px(w.pts[i].second), 4f, withAlpha(colorOf(w.ch.color), 0.28 * k))
    }

    /** What is left of a countdown, as a bow that shrinks towards the top. */
    private fun bow(c: Gfx, x: Float, y: Float, r: Float, width: Float, left: Double, color: Int) {
        c.ring(x, y, r, width + 3f, 0x78000000)
        c.arc(x, y, r, width, (360 * (1 - left)).toFloat(), (360 * left).toFloat(), color)
    }

    /** The clock in a gate: how long it stays open, or shut, if it is one that [Gate.not] stays open. */
    private fun drawClock(c: Gfx, a: Gate) {
        if (a.latched || a.ch == null || (if (a.not) a.open > 0.7 else a.open <= 0.3)) return
        drawClock(c, a.ch, (a.x0 + a.x1) / 2.0, (a.y0 + a.y1) / 2.0, a.not)
    }

    /** The countdown of what [ch] holds open: a clock hangs in the middle of it, with the seconds that are left.
     *  Nobody has to hurry when it holds something [shut]. */
    private fun drawClock(c: Gfx, ch: Channel, x: Double, y: Double, shut: Boolean = false) {
        val b = ch.sources.mapNotNull { it as? Timed }.filter { it.runs }.minByOrNull { g.left(it) * g.holdOf(it) } ?: return
        if (seen(x, y, 2.0)) clock(c, b, px(x), px(y), 1.0, shut)
    }

    private fun clock(c: Gfx, b: Timed, x: Float, y: Float, scale: Double, calm: Boolean = false) = clock(c, g.left(b), g.holdOf(b), b.ch.color, x, y, scale, calm)

    /** [left] (1..0) of so many ticks [of]. */
    private fun clock(c: Gfx, left: Double, of: Int, color: String, x: Float, y: Float, scale: Double, calm: Boolean = false) {
        val s = left * of * JourneyGame.TICK_MS / 1000.0
        val urgent = s < 3 && !calm
        val beat = if (g.stopped) 1.0 else 1 - (if (urgent) (s * 2) % 1.0 else (s + 0.5) % 1.0)       // 0 just as it ticks
        val size = (scale * (1.0 + (if (urgent) 0.28 else 0.10) * max(0.0, 1 - beat * 3))).toFloat()
        c.save()
        c.move(x, y)
        c.scale(size, size)
        c.disc(0f, 0f, 27f, 0xFF101828.toInt())
        c.disc(0f, 0f, 23.5f, if (g.stopped) 0xFFFFF2B0.toInt() else if (urgent) 0xFFFFE9E2.toInt() else 0xFFFFFFFF.toInt())
        c.arc(0f, 0f, 11.75f, 23.5f, (360 * (1 - left)).toFloat(), (360 * left).toFloat(), if (urgent) COLORS["red"]!! else colorOf(color))
        if (g.stopped) for (side in intArrayOf(-1, 1)) c.box(side * 7f - 3.5f, -10f, 7f, 20f, 0xFF101828.toInt())           // it stands still
        // (the nearest whole second: 4.1 are four, not five)
        else outlined(c, "${max(1, (s + 0.5).toInt())}", 0f, 10f, 29f, 0xFFFFFFFF.toInt(), 1.0, 0)
        c.restore()
    }


    private fun drawBridge(c: Gfx, b: Bridge) {
        if (b.bare || b.out <= 0 || falls(b.ch) || !seen((b.x0 + b.x1) / 2.0, (b.y0 + b.y1) / 2.0, 14.0)) return
        val across = dx(b.dir) != 0
        for (y in b.y0..b.y1) for (x in b.x0..b.x1) {
            val k = b.out - b.row(x, y)
            if (k <= 0) continue
            val edge = if (across) (if (y == b.y0) 1 else 0) + (if (y == b.y1) 2 else 0)
                       else (if (x == b.x0) 1 else 0) + (if (x == b.x1) 2 else 0)
            val pop = if (k < 1) k else 1.0
            c.alpha(min(1.0, k * 1.5).toFloat())
            c.save()
            c.move(px(x.toDouble()), px(y.toDouble()))
            if (!across) c.turn(90f)
            val size = (JOIN * (0.6 + 0.4 * pop)).toFloat()
            c.scale(size, size)
            c.sprite("plank", 0f, 0f)
            if (edge and (if (across) 1 else 2) != 0) c.sprite("rail", 0f, -22f)
            if (edge and (if (across) 2 else 1) != 0) c.sprite("rail", 0f, 22f)
            c.restore()
        }
        c.alpha(1f)
    }

    /** Where socket [i] of a gate sits (cells). */
    private fun socketAt(a: Gate, i: Int): Pair<Double, Double> {
        val n = a.need
        val cols = if (n > 6) 2 else 1
        val rows = (n + cols - 1) / cols
        val r = i % rows; val col = i / rows
        val u = ((r + 0.5) / rows - 0.5) * (if (a.vertical) a.y1 - a.y0 + 0.9 else a.x1 - a.x0 + 0.9)
        val v = if (cols == 1) 0.0 else (col - 0.5) * 0.44
        val mx = (a.x0 + a.x1) / 2.0; val my = (a.y0 + a.y1) / 2.0
        return if (a.vertical) Pair(mx + v, my + u) else Pair(mx + u, my + v)
    }

    /** The posts of the gate, or the corners of the bridge, whose middle is (x, y). */
    private fun pegsOf(x: Double, y: Double): List<Pair<Double, Double>> {
        g.gates.firstOrNull { (it.x0 + it.x1) / 2.0 == x && (it.y0 + it.y1) / 2.0 == y }?.let { return pegs(it) }
        return g.bridges.firstOrNull { (it.x0 + it.x1) / 2.0 == x && (it.y0 + it.y1) / 2.0 == y }?.let { if (it.bare) null else pegs(it) } ?: emptyList()
    }

    private fun pegs(a: Gate) = if (a.vertical) listOf(Pair(a.x0.toDouble(), a.y0 - 1.0), Pair(a.x0.toDouble(), a.y1 + 1.0))
                                else listOf(Pair(a.x0 - 1.0, a.y0.toDouble()), Pair(a.x1 + 1.0, a.y0.toDouble()))

    private fun pegs(b: Bridge): List<Pair<Double, Double>> {
        val x0 = b.x0 - 0.5; val x1 = b.x1 + 0.5; val y0 = b.y0 - 0.5; val y1 = b.y1 + 0.5
        return listOf(Pair(x0, y0), Pair(x1, y0), Pair(x0, y1), Pair(x1, y1))
    }

    /** What stays open for good because David has passed it is pegged down in gold. */
    private fun drawPegs(c: Gfx, at: List<Pair<Double, Double>>, keptAt: Int) {
        if (keptAt < 0) return
        val k = min(1.0, (g.now - keptAt) / 24.0)
        val r = (if (k < 1) 9.5 + 9 * (1 - k) else 9.5).toFloat()
        for ((x, y) in at) if (seen(x, y)) {
            c.disc(px(x), px(y), r + 2.5f, INK)
            c.disc(px(x), px(y), r, 0xFFFFC21C.toInt())
            c.disc(px(x) - r * 0.28f, px(y) - r * 0.32f, r * 0.36f, 0xFFFFF6C8.toInt())
        }
    }

    private fun drawGate(c: Gfx, a: Gate) {
        val mx = (a.x0 + a.x1) / 2.0; val my = (a.y0 + a.y1) / 2.0
        if (!seen(mx, my, 5.0)) return
        if (a.wall) return drawWall(c, a)
        if (a.bare) return
        val gems = a.ch?.groups ?: emptyList()
        // what needs several colours shows them all
        fun colorAt(k: Double) = if (gems.isEmpty()) a.ch!!.color else gems[(k * gems.size).toInt().coerceIn(0, gems.size - 1)].color
        if (a.need == 0) for (side in 0..1) {
            val x = if (a.vertical) mx else if (side == 0) a.x0 - 1.0 else a.x1 + 1.0
            val y = if (!a.vertical) my else if (side == 0) a.y0 - 1.0 else a.y1 + 1.0
            c.sprite("post_${colorAt(side.toDouble())}_${if (a.ch!!.on) 1 else 0}", px(x), px(y))
            if (a.not) turned(c, "gemnot_${a.ch.color}_1", x, y, 0.0, 0.8)
        }
        if (a.not && a.open > 0.05) {
            // the slot in the floor out of which it will come
            val n = if (a.vertical) a.y1 - a.y0 + 1 else a.x1 - a.x0 + 1
            if (a.vertical) c.line(px(mx), px(a.y0 - 0.4), px(mx), px(a.y1 + 0.4), 7f, withAlpha(INK, 0.3)) else c.line(px(a.x0 - 0.4), px(my), px(a.x1 + 0.4), px(my), 7f, withAlpha(INK, 0.3))
            for (pass in 0..1) for (i in listOf(0, n * 2 - 1)) {
                val u = (i + 0.5) / 2 - n / 2.0
                val x = if (a.vertical) mx else mx + u; val y = if (a.vertical) my + u else my
                val w = if (a.vertical) 0.0 else 0.17; val h = if (a.vertical) 0.17 else 0.0
                c.line(px(x - w), px(y - h), px(x + w), px(y + h), if (pass == 0) 9f else 5f, if (pass == 0) withAlpha(INK, 0.75) else colorOf(a.ch!!.color))
            }
        }
        val n = if (a.vertical) a.y1 - a.y0 + 1 else a.x1 - a.x0 + 1
        val k = a.open * a.open * (3 - 2 * a.open)
        c.save()
        c.move(px(mx), px(my))
        if (!a.vertical) c.turn(-90f)
        // two halves slide into the walls; along the gate is y here
        val half = n * CELL / 2f
        c.save()
        c.clip(-CELL * 0.6f, -half, CELL * 1.2f, 2 * half)
        val shift = (k * (half - 5)).toFloat()
        for (side in 0..1) {
            val sgn = if (side == 0) -1f else 1f
            c.save()
            c.clip(-CELL * 0.6f, if (side == 0) -half - 200f else shift, CELL * 1.2f, if (side == 0) half + 201f - shift else 400f)
            for (i in 0 until n) {
                val y = (i - (n - 1) / 2f) * CELL
                if (y * sgn < -CELL / 2f - 1) continue
                c.save()
                c.move(0f, y + sgn * shift)
                c.scale(if (a.need > 6) 1.4f else 1f, JOIN.toFloat())       // two rows of notes need a wide door
                // (turned, the row runs the other way)
                c.sprite(if (a.need > 0) "door" else "gate_${colorAt((i + 0.5) / n)}", 0f, 0f)
                c.restore()
            }
            c.restore()
        }
        c.restore()
        c.restore()
        if (a.need > 0) {
            if (a.open < 0.05) for (i in 0 until a.need) {
                val (x, y) = socketAt(a, i)
                val on = i < a.filled
                val fresh = on && i == a.filled - 1 && g.now - a.filledAt < 40
                turned(c, if (on) "socket_on" else "socket_off", x, y, 0.0, (if (fresh) 1.5 - (g.now - a.filledAt) / 80.0 else 1.0) * (if (a.need > 6) 0.86 else 1.0))
            }
        } else if (a.not) {
            if (a.open < 0.05) c.sprite("gemnot_${a.ch!!.color}_1", px(mx), px(my))
        } else if ((gems.size > 1 || a.ch!!.sources.size > 1) && a.open < 0.05) {
            // one gem for each thing it needs, each lit by its own
            val all = gems.ifEmpty { a.ch!!.sources.map { Gem(a.ch.color, listOf(it)) } }
            for ((i, gem) in all.withIndex()) {
                val u = (i - (all.size - 1) / 2.0) * min(0.8, (n + 0.3) / all.size)
                val x = px(if (a.vertical) mx else mx + u); val y = px(if (a.vertical) my + u else my)
                val src = gem.of.firstOrNull { it is Timed && it.runs } as? Timed
                if (src != null && g.stopped) { clock(c, src, x, y, 0.74); continue }
                c.sprite("gem_${gem.color}_${if (gem.on) 1 else 0}", x, y)
                // lit for the moment: no number, on a shut gate that would read like "opens in 2"
                if (src != null) bow(c, x, y, 16.5f, 5f, g.left(src), 0xFFFFFFFF.toInt())
            }
        } else if (a.open < 0.05) c.sprite("gem_${a.ch!!.color}_0", px(mx), px(my))
    }

    /** Walls that crack, and fall when their time has come. */
    private fun drawWall(c: Gfx, a: Gate) {
        val l = g.laps.firstOrNull { it.ch === a.ch }
        val crack = if (l == null) 0 else min(3, l.done * 4 / max(1, l.need))
        val gone = a.open
        if (gone >= 1) return
        for (y in a.y0..a.y1) for (x in a.x0..a.x1) {
            if (!seen(x.toDouble(), y.toDouble())) continue
            val late = ((x * 7 + y * 13) % 5) * 0.08
            val k = max(0.0, min(1.0, (gone - late) / 0.6))
            c.alpha((1 - k).toFloat())
            turned(c, "jericho$crack", x.toDouble(), y + 0.7 * k * k, ((x + y) % 3 - 1) * 24 * k, JOIN * (1 - 0.35 * k))
            c.alpha(1f)
        }
    }

    /** The buttons that part a sea: how long it stays so is told on them, too. */
    private val seaOf: Map<Button, SeaPath> = g.seas.flatMap { s -> s.ch.sources.filterIsInstance<Button>().map { it to s } }.toMap()
    /** Where the sea begins to part: the middle of its first cells. */
    private val SeaPath.shore: Pair<Double, Double> get() = cells.filter { k[it] == 0 }.let { q -> Pair(q.sumOf { it % g.map.w } / q.size.toDouble(), q.sumOf { it / g.map.w } / q.size.toDouble()) }

    private fun drawSea(c: Gfx, s: SeaPath) {
        // the way through the sea: water lies over it until it parts, and comes back behind him
        val open = s.openTo(); val shut = s.closedTo()
        for (pass in 0..1) for (cell in s.cells) {
            val x = cell % g.map.w; val y = cell / g.map.w
            if (!seen(x.toDouble(), y.toDouble())) continue
            val k = s.k[cell]!!
            val wet = when {
                s.t < 0 -> 1.0
                k > open -> min(1.0, k - open)
                k < shut -> min(1.0, shut - k)
                else -> 0.0
            }
            // the water, then one wave of foam over its edge
            if (pass == 0) { if (wet >= 0.5) turned(c, "water${((clock * 3).toInt() + x * 2 + y * 5) % 3}", x.toDouble(), y.toDouble(), 0.0, JOIN) }
            else if (s.t >= 0 && (abs(k - open) < 1.0 || abs(k - shut) < 1.0))
                turned(c, "foam${((clock * 9).toInt() + x + y) % 3}", x.toDouble(), y.toDouble(), 0.0, 1.6)
        }
    }

    private fun costume(x: Int, y: Int): String =
        if (g.map.at(x, y) == GAP) g.onGap(x.toDouble(), y.toDouble()) else g.map.zoneAt(x).onGround

    private fun drawSaul(c: Gfx, a: Saul) {
        if (a.tower != null) return
        val age = g.now - a.born
        val end = a.aim + JourneyGame.THROW + JourneyGame.LINGER
        val pop = min(1.0, age / 22.0)
        val gone = max(0.0, (age - end + 24) / 24.0)
        val size = (if (pop < 1) pop * (1.6 - 0.6 * pop) else 1.0) * (1 - gone)
        val x = a.lane.sx.toDouble(); val y = a.lane.sy.toDouble()
        if (a.hitAt >= 0) return dazed(c, x, y, a.lane.d, 1.0, costume(a.lane.sx, a.lane.sy), a.hitAt)
        king(c, x, y, a.lane.d, age in a.aim until a.aim + JourneyGame.THROW, size, costume(a.lane.sx, a.lane.sy))
    }

    /** He spins round, with stars about his head, and is gone. */
    private fun dazed(c: Gfx, x: Double, y: Double, d: Int, size: Double, wear: String, at: Int) {
        val k = (g.now - at) / 130.0
        if (k > 1) return
        c.save()
        c.move(px(x), px(y))
        c.turn((720 * k * (2 - k)).toFloat())
        c.move(-px(x), -px(y))
        king(c, x, y, d, false, size * (if (k > 0.75) (1 - k) * 4 else 1.0), wear)
        c.restore()
        for (i in 0..4) (clock * 5 + i * 2 * PI / 5).let { a -> turned(c, "spark", x + cos(a) * 0.75 * size, y + sin(a) * 0.45 * size, 0.0, 1.5) }
    }

    /** Where the coming spear will fly: faint dashes run ahead along its
     *  line on the path while Saul winds up. */
    private fun drawAim(c: Gfx, a: Saul) {
        val age = g.now - a.born - a.aim
        if (a.thrown || age < 0 || a.hitAt >= 0) return
        val front = age / (0.45 * JourneyGame.THROW) * a.lane.len
        val ux = dx(a.lane.d) * 0.17; val uy = dy(a.lane.d) * 0.17
        for (i in 1 until a.lane.len) {
            if (i > front) break
            val x = a.lane.sx + dx(a.lane.d) * i; val y = a.lane.sy + dy(a.lane.d) * i
            if (!g.isPath(x, y) || !seen(x.toDouble(), y.toDouble())) continue
            val k = min(1.0, (front - i) / 3)
            // dark around white: it has to be seen on the moon and in the night
            for (pass in 0..1) c.line(px(x - ux), px(y - uy), px(x + ux), px(y + uy), if (pass == 0) 7f else 3.5f,
                if (pass == 0) withAlpha(INK, 0.6 * k) else withAlpha(0xFFFFFF, 0.95 * k))
        }
    }

    private fun drawTower(c: Gfx, a: Tower) {
        if (!seen(a.px, a.py, 2.0)) return
        val s = a.saul
        val age = if (s == null) -1 else g.now - s.born
        val aiming = s != null && age in s.aim until s.aim + JourneyGame.THROW
        if (a.skin != "") {
            // Goliath, from his own pictures: he stands, he throws, and he falls the way he looks
            val k = if (a.on) min(1.0, (g.now - a.onAt) / TOPPLE.toDouble()) else 0.0
            val e = k * k
            if (k >= 1) return                              // from here on the scenery shows him (decor's on=)
            // (to where he will lie, and larger and larger: he falls towards us)
            val lies = decor.firstOrNull { it.sprite == a.skin + "_down" }
            c.save()
            c.move(px(a.px + ((lies?.x ?: a.px) - a.px) * e), px(a.py + ((lies?.y ?: a.py) - a.py) * e - 0.7 * sin(k * PI)))
            if (lies != null) (1 + 1.2 * e).toFloat().let { c.scale(it, it) }
            val r = (g.now - a.hitAt) / Tower.REEL.toDouble()
            val reel = if (a.reels && r < 1) sin(r * 22) * 13 * (1 - r) else 0.0
            c.turn((dx(a.dir) * 88 * e + reel).toFloat())
            c.sprite("${a.skin}_${if (aiming) 1 else 0}", 0f, 0f)
            // a plaster for every hit
            for (i in 0 until a.hit) if (a.hits > 1) for (side in -1..1 step 2) for (pass in 0..1) {
                val px = (if (i % 2 == 0) -9f else 11f); val py = -30f + 13f * i
                c.line(px - 7f, py - 7f * side, px + 7f, py + 7f * side, if (pass == 0) 9f else 6f, if (pass == 0) INK else 0xFFF6D9B0.toInt())
            }
            c.restore()
            if (a.reels && r < 1) for (i in 0..4) (clock * 6 + i * 2 * PI / 5).let { w -> turned(c, "spark", a.px + cos(w) * 1.2, a.py - 1.2 + sin(w) * 0.45, 0.0, 1.7) }
            // how many stones he takes, over his head
            if (a.hits > 1 && !a.on) for (i in 0 until a.hits) {
                val x = a.px + (i - (a.hits - 1) / 2.0) * 0.62; val y = max(g.camera.top(1.0) + 0.6, a.py - 2.1)
                c.disc(px(x), px(y), 13f, INK); c.disc(px(x), px(y), 10.5f, if (i < a.hit) 0xFFFFC21C.toInt() else 0xFF8A8F9C.toInt())
                turned(c, "stone", x, y, 0.0, if (i < a.hit) 1.1 else 0.75)
            }
            return
        }
        if (g.now < a.downUntil) {
            // he lies on his back, and stars go round his head
            val since = Tower.DOWN - (a.downUntil - g.now)
            val k = min(1.0, since / 40.0); val up = min(1.0, (a.downUntil - g.now) / 40.0)
            c.save()
            c.move(px(a.px), px(a.py))
            c.turn((360 * k * (2 - k) + 90 * k * up).toFloat())
            c.move(-px(a.px), -px(a.py))
            king(c, a.px, a.py, a.dir, false, 1.5 * (0.8 + 0.2 * (1 - k * up)), "plain")
            c.restore()
            for (i in 0..4) (clock * 5 + i * 2 * PI / 5).let { w -> turned(c, "spark", a.px + cos(w) * 1.0, a.py - 0.3 + sin(w) * 0.5, 0.0, 1.7) }
            return
        }
        king(c, a.px, a.py, a.dir, aiming, 1.5, "plain")          // he is the danger there: big
    }

    private fun king(c: Gfx, x: Double, y: Double, d: Int, aiming: Boolean, size: Double, wear: String) {
        if (size <= 0.02 || !seen(x, y, 2.0)) return
        c.save()
        c.move(px(x), px(y))
        c.turn(d * 90f)
        c.scale(size.toFloat(), size.toFloat())
        c.sprite("under_$wear", 0f, 0f)
        if (aiming) c.sprite("saul_throw", 0f, (sin(clock * 26) * 0.8).toFloat()) else c.sprite("saul_steady", 0f, 0f)
        c.sprite("over_$wear", 0f, 0f)
        c.restore()
    }

    private fun drawSpear(c: Gfx, a: Spear, f: Double) {
        val la = a.lane
        val at = (g.now + (if (g.stopped) 0.0 else f) - a.born) / JourneyGame.SPEAR
        val x = la.sx + dx(la.d) * at; val y = la.sy + dy(la.d) * at
        if (!seen(x, y)) return
        c.line(px(x - dx(la.d) * 0.5), px(y - dy(la.d) * 0.5), px(x - dx(la.d) * 1.9), px(y - dy(la.d) * 1.9), 3f, 0x55FFFFFF)
        turned(c, "spear", x, y, la.d * 90.0)
    }

    private fun drawBits(c: Gfx) {
        for (b in bits) {
            if (!seen(b.x, b.y)) continue
            val k = 1 - (clock - b.born) / b.life
            if (b.sprite != null) {
                c.alpha(min(1.0, k * 2).toFloat())
                turned(c, b.sprite, b.x, b.y, if (b.homing) 0.0 else (clock - b.born) * 300, b.size * if (b.homing) 1.4 else 1.0)
                c.alpha(1f)
            } else c.disc(px(b.x), px(b.y), (b.size * (0.4 + 0.6 * k)).toFloat(), withAlpha(b.color, k * ((b.color ushr 24) / 255.0)))
        }
    }

    // what stays uncovered at the start: the "lit" rectangles (cells, exact edges)
    private class Area(val x0: Double, val y0: Double, val x1: Double, val y1: Double) {
        /** The parts of this area outside [o]. */
        fun minus(o: Area): List<Area> {
            if (o.x0 >= x1 || o.x1 <= x0 || o.y0 >= y1 || o.y1 <= y0) return listOf(this)
            val r = ArrayList<Area>()
            if (o.y0 > y0) r.add(Area(x0, y0, x1, o.y0))
            if (o.y1 < y1) r.add(Area(x0, o.y1, x1, y1))
            val a = max(y0, o.y0); val b = min(y1, o.y1)
            if (o.x0 > x0) r.add(Area(x0, a, o.x0, b))
            if (o.x1 < x1) r.add(Area(o.x1, a, x1, b))
            return r
        }
    }

    private val rooms = g.map.specs.filter { it.kind == "lit" }.map { s ->
        Area(s.args[0].toDouble() + s.zone.x0, s.args[1].toDouble(), s.args[2].toDouble() + s.zone.x0, s.args[3].toDouble())
    }

    private fun cover(c: Gfx, a: Area, color: Int) {
        var parts = listOf(a)
        for (r in rooms) parts = parts.flatMap { it.minus(r) }
        // a little over the edges, so that no seams show
        val o = if (color ushr 24 == 255) 1.5f else 0.4f
        for (p in parts) c.box(px(p.x0) - o, px(p.y0) - o, ((p.x1 - p.x0) * CELL).toFloat() + 2 * o, ((p.y1 - p.y0) * CELL).toFloat() + 2 * o, color)
    }

    /** Until the first door opens only the first room is lit; then the
     *  light goes on in the world, from the door outwards. */
    private fun drawCover(c: Gfx) {
        val at = g.revealAt
        if (at < -1 || rooms.isEmpty()) return            // (the "room" areas of this class are what is lit at first)
        if (at < 0) {
            cover(c, Area(l - 1, t - 1, l + g.viewW + 1, t + g.viewH + 1), DARK)
            return
        }
        val r = (g.now - at) * JourneyGame.TICK_MS / 1000.0 * 26 - 4
        if (r > 60) return
        val gate = g.gates.firstOrNull() ?: return
        val x0 = floor(l).toInt(); val y0 = floor(t).toInt()
        for (y in y0..(y0 + g.viewH.toInt() + 2)) for (x in x0..(x0 + g.viewW.toInt() + 2)) {
            val dx = (x - gate.x0).toDouble(); val dy = (y - gate.y0 - 1).toDouble()
            val k = min(1.0, (kotlin.math.sqrt(dx * dx + dy * dy) - r) / 3)
            if (k <= 0) continue
            cover(c, Area(x - 0.5, y - 0.5, x + 0.5, y + 0.5), withAlpha(DARK, k))
        }
    }

    /** A fall closes the view around David, and opens it where he gets up. */
    private fun drawIris(c: Gfx, width: Float, height: Float, s: Float, f: Double) {
        val ms = JourneyGame.TICK_MS / 1000.0
        val x = ((lerp(g.prevHeadX, g.headX, f) - l) * CELL * s).toFloat()
        val y = ((lerp(g.prevHeadY, g.headY, f) - t) * CELL * s).toFloat()
        // as far as the farthest corner (the night is clear up to 0.55 of its radius only)
        val big = hypot(max(x, width - x), max(y, height - y)) / 0.55
        val r = if (g.state == JourneyGame.State.FALLEN) {
            val left = (JourneyGame.FALL - (g.now - g.fellAt)) * ms
            if (left > 0.5) return
            big * max(0.0, (left - 0.08) / 0.42)
        } else {
            val since = (g.now - g.upAt) * ms
            if (g.upAt < 0 || since > 0.5) return
            big * since / 0.5
        }
        c.night(x, y, r.toFloat(), 1f)
    }

    private fun drawTitle(c: Gfx, width: Float, height: Float) {
        val z = titleZone ?: return
        val a = clock - titleAt
        if (a < 0 || a > 3.6 || caption != null && (g.looking || clock < captionEnd)) return
        val k = min(1.0, min(a / 0.5, (3.6 - a) / 0.8))
        val size = height * 0.075f
        val text = if (hebrew) z.titleHe else z.titleEn
        outlined(c, text, width * 0.36f, height * 0.2f, size, 0xFFFFFFFF.toInt(), k, 0)
    }
}
