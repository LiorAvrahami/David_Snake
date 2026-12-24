// Plays whole games through the app's own input path (Fingers, InputSession,
// the recognizers, the engine), display frame by display frame, and writes
// them as the app records its test games. A made-up thumb steers: it swipes
// for the harp, too early or too late now and then, loses contact, rests on
// the screen, and is joined by a palm or a second finger. The Python twins
// must find the same turns and steps in the file. From the repo root:
//   cd app/src/main/java/com/davidsnake/game
//   kotlinc {GameEngine,Recognizers,MlModel,LabLog,InputSession,Fingers}.kt ../../../../../../../tools/sim/Play.kt -include-runtime -d play.jar
//   java -cp play.jar com.davidsnake.game.PlayKt OUT.txt [games=60] [seed=1] [hz=60] [arm=MNW1-F] [sd=70] [strokes=RECORDING.txt]
//   python3 tools/mlparity.py OUT.txt
// strokes: the finger movements of a recording instead of the thumb (David
// soon dies of them, but they are real).

package com.davidsnake.game

import java.io.File
import java.util.PriorityQueue
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin
import kotlin.random.Random

/** One touch event, ms and dp. what: d(own) | m(ove) | u(p) */
class Touch(val t: Long, val id: Int, val what: Char, val x: Float, val y: Float, val no: Int)

/** The touch screen: events in time order, handed over as Android does. */
class Screen(private val fingers: Fingers) {
    private val queue = PriorityQueue<Touch>(compareBy({ it.t }, { it.no }))
    private var made = 0
    private val on = HashSet<Int>()
    private val last = HashMap<Int, Touch>()

    fun add(t: Double, id: Int, what: Char, x: Double, y: Double) {
        queue.add(Touch(Math.round(t), id, what, x.toFloat(), y.toFloat(), made++))
    }

    val idle get() = queue.isEmpty()

    /** All that has reached the app by the frame at [v]: landings and lifts at
     *  once, with everything before them; else samples 5 ms old, and one
     *  more, added at exactly 5 ms where the finger was then ([add5]). */
    fun deliver(v: Double, add5: Boolean) {
        val held = ArrayList<Touch>()
        while (queue.isNotEmpty() && queue.peek().t < v - 1) {
            val e = queue.poll()
            if (e.what == 'm' && e.t > v - 5) held.add(e) else {
                held.forEach { hand(it) }
                held.clear()
                hand(e)
            }
        }
        for (e in held) {
            val b = last[e.id]
            val t5 = Math.round(v - 5)
            if (add5 && b != null && e.id in on && b.t < t5 && e.t > t5) {
                val k = (t5 - b.t).toFloat() / (e.t - b.t)
                hand(Touch(t5, e.id, 'm', b.x + (e.x - b.x) * k, b.y + (e.y - b.y) * k, 0))
            }
            queue.add(e)
        }
    }

    private fun hand(e: Touch) {
        when (e.what) {
            'd' -> {
                if (on.isEmpty()) fingers.cancel(e.t)
                on.add(e.id)
                fingers.down(e.id, e.t, e.x, e.y)
            }
            'm' -> if (e.id in on) fingers.move(e.id, e.t, e.x, e.y)
            else -> if (on.remove(e.id)) fingers.up(e.id, e.t, e.x, e.y)
        }
        last[e.id] = e
    }
}

/** A thumb that goes for the harp. */
class Thumb(private val e: GameEngine, private val screen: Screen, private val r: Random, private val sd: Double) {
    private val scan = 25.0 / 3.0
    private var busy = 0.0
    private var id = -1                 // the finger resting on the screen
    private var nextId = 0
    private var x = 0.0
    private var y = 0.0

    private fun gauss(): Double {
        var s = 0.0
        repeat(12) { s += r.nextDouble() }
        return s - 6
    }

    /** [toTick]: ms to the next tick. */
    fun think(now: Double, toTick: Double) {
        if (now < busy) return
        val h = e.headDir
        val fx = dx(h); val fy = dy(h)
        val hx = e.harpX - e.headX; val hy = e.harpY - e.headY
        val fwd = hx * fx + hy * fy
        val side = hy * fx - hx * fy
        val right = (h + 1) % 4; val left = (h + 3) % 4
        fun step(n: Int) = toTick + (max(e.ticksToStep, 0) + 4 * (n - 1)) * 46.875
        fun open(d: Int) = e.room(d) > 0
        val ahead = e.room(h)
        var want = if (side > 0) right else if (side < 0) left else -1
        var at = if (fwd > 0) step(fwd) else 0.0
        if (want < 0 && fwd < 0) want = if (e.room(right) >= e.room(left)) right else left
        if (ahead < min(6, max(fwd, 1))) {                      // something in the way first
            if (want < 0 || !open(want)) want = if (e.room(right) >= e.room(left)) right else left
            at = step(ahead + 1)
        }
        if (r.nextInt(1500) == 0) { want = r.nextInt(4); at = 0.0 }
        if (want < 0 || at > 330) return
        swipe(max(now + 2, now + at - 55 + sd * gauss()), want)
    }

    private fun swipe(t0: Double, dir: Int) {
        var t = t0
        if (id >= 0 && (x !in 480.0..900.0 || y !in 40.0..370.0 || r.nextInt(3) == 0)) {
            screen.add(t, id, 'u', x, y)
            id = -1
            t += 25 + r.nextInt(60)
        }
        if (id >= 0 && r.nextInt(12) == 0) id = -2 - id         // another finger swipes, this one stays
        if (id < 0) {
            val resting = -2 - id
            id = nextId; nextId = (nextId + 1) % 10
            if (id == resting) { id = nextId; nextId = (nextId + 1) % 10 }
            x = 560 + 260 * r.nextDouble(); y = 90 + 230 * r.nextDouble()
            screen.add(t, id, 'd', x, y)
            if (resting >= 0) screen.add(t + 60 + r.nextInt(400), resting, 'u', x, y)
            t += 4 + r.nextInt(40)
        }
        if (r.nextInt(25) == 0) palm(t)
        t = leg(t, dir)
        if (r.nextInt(5) == 0) t = leg(t + r.nextInt(50), (dir + (if (r.nextBoolean()) 1 else 3)) % 4)
        if (r.nextInt(100) < 60) {
            screen.add(t + r.nextInt(30), id, 'u', x, y)
            id = -1
            if (r.nextInt(40) == 0) for (k in 0..1) {           // a double tap: a mark
                screen.add(t + 100 + 200 * k, 20 + k, 'd', 600.0 + k, 200.0)
                screen.add(t + 170 + 200 * k, 20 + k, 'u', 601.0, 201.0)
            }
        }
        busy = t + 20 + r.nextInt(160)
    }

    /** One straight stretch of a swipe; returns when it ends. */
    private fun leg(t0: Double, dir: Int): Double {
        val len = 14 + 110 * r.nextDouble()
        val ms = if (r.nextInt(5) == 0) 200 + 200 * r.nextDouble() else 45 + 110 * r.nextDouble()
        val a = (dir - 1) * PI / 2 + 0.24 * gauss()
        val x0 = x; val y0 = y
        val n = (ms / scan).toInt()
        val cut = if (n > 5 && r.nextInt(14) == 0) 2 + r.nextInt(n - 4) else -1
        val gone = 1 + r.nextInt(6)
        for (i in 1..n) {
            val k = i.toDouble() / n
            val s = len * k * k * k * (10 - 15 * k + 6 * k * k)
            x = x0 + cos(a) * s + 0.12 * gauss(); y = y0 + sin(a) * s + 0.12 * gauss()
            val t = t0 + i * scan
            when {
                i == cut -> {                                   // contact lost for a moment
                    screen.add(t, id, 'u', x, y)
                    id = nextId; nextId = (nextId + 1) % 10
                }
                cut in 0 until i && i < min(cut + gone, n) -> Unit
                cut in 0 until i && i == min(cut + gone, n) -> screen.add(t, id, 'd', x, y)
                else -> screen.add(t, id, 'm', x, y)
            }
        }
        return t0 + n * scan
    }

    private fun palm(t: Double) {
        val px = 820 + 40 * r.nextDouble(); val py = 330.0
        screen.add(t, 30, 'd', px, py)
        repeat(6) { screen.add(t + 20 + 60 * it, 30, 'm', px + 0.3 * gauss(), py + 0.3 * gauss()) }
        screen.add(t + 400, 30, 'u', px, py)
    }

    fun start(now: Double) { busy = now + 150; id = -1 }

    /** The game is over: the thumb leaves the screen. */
    fun leave(now: Double) {
        if (id >= 0) screen.add(max(busy, now) + 100, id, 'u', x, y)
        id = -1
    }

    private fun dx(d: Int) = when (d) { GameEngine.RIGHT -> 1; GameEngine.LEFT -> -1; else -> 0 }
    private fun dy(d: Int) = when (d) { GameEngine.DOWN -> 1; GameEngine.UP -> -1; else -> 0 }
}

/** The finger movements of a recording, one after the other. */
class Recording(path: String, private val screen: Screen) {
    private class Stroke(val t0: Long, val up: Boolean, val pts: List<LongArray>)
    private val all = File(path).readLines().filter { "\"k\":\"stroke\"" in it }.map { l ->
        fun f(k: String) = Regex("\"$k\":\"?([^\"}]*)").find(l)!!.groupValues[1].removeSuffix(",")
        Stroke(f("t0").toLong(), f("end") == "up", f("pts").split(";").map { p -> LongArray(3) { p.split(",")[it].toLong() } })
    }.sortedBy { it.t0 }
    private var i = 0
    private var shift = 0.0
    val over get() = i >= all.size

    fun start(now: Double) { if (!over) shift = now + 200 - all[i].t0 }

    fun think(now: Double) {
        while (!over && all[i].t0 + shift < now + 100) {
            val s = all[i++]
            var t = s.t0 + shift
            for ((k, p) in s.pts.withIndex()) {
                t += p[0]
                screen.add(t, i % 8, if (k == 0) 'd' else if (k == s.pts.size - 1) 'u' else 'm', p[1] / 10.0, p[2] / 10.0)
            }
        }
    }
}

fun main(args: Array<String>) {
    val opt = args.drop(1).associate { it.substringBefore('=') to it.substringAfter('=') }
    val games = opt["games"]?.toInt() ?: 60
    val r = Random(opt["seed"]?.toInt() ?: 1)
    val frame = 1000.0 / (opt["hz"]?.toDouble() ?: 60.0)
    val arm = listOf(Arms.ML_FRAME, Arms.ML, Arms.SMART2_FAST).first { it.name == (opt["arm"] ?: Arms.DEFAULT.name) }
    val out = File(args[0]).bufferedWriter()
    val seen = HashMap<String, Int>()
    fun count(k: String) { seen[k] = (seen[k] ?: 0) + 1 }
    val e = GameEngine(Random(r.nextInt()))
    val session = InputSession(e) { line ->
        out.write(line); out.newLine()
        val k = line.substring(6, line.indexOf('"', 6))
        count(k)
        if (k == "wait") count("wait " + line.substringAfter("why\":\"").dropLast(2))
        if (k == "stroke") count("stroke " + line.substringAfter("end\":\"").substringBefore('"'))
        if (k == "cmd") count("cmd " + line.substringAfter("res\":\"").substringBefore('"'))
        if ("\"for\":\"harp\"" in line) count("cmd for harp")
    }
    session.appVersion = "test"
    val screen = Screen(Fingers(session::down, session::move, session::end))
    val thumb = Thumb(e, screen, Random(r.nextInt()), opt["sd"]?.toDouble() ?: 70.0)
    val rec = opt["strokes"]?.let { Recording(it, screen) }
    var no = 0
    var now = 5_000_000.0
    out.write(LabLog.session("test", "desktop", 0, 1f, 914f, 411f, 20f, 20f, 600f, 370f, "test", now.toLong())); out.newLine()
    e.listener = { p ->
        if (p == GameEngine.Phase.PLAYING) {
            if (no % 2 == 0) e.headStart(10, 580)
            session.startPlay(arm, ++no, 1, now.toLong(), "test")
        } else if (p == GameEngine.Phase.LOST) session.endPlay(now.toLong())
    }
    var acc: Double
    var score = 0
    while (no < games && rec?.over != true) {
        e.play()
        thumb.start(now); rec?.start(now)
        acc = 0.0
        var died = 0.0
        while (died == 0.0 || now < died + 700 || !screen.idle) {
            var dt = frame
            if (r.nextInt(120) == 0) dt = 2 * frame              // a frame missed
            if (r.nextInt(2500) == 0) dt = 60.0 + r.nextInt(200) // a stall
            now += dt
            if (e.phase == GameEngine.Phase.PLAYING) {
                if (rec != null) rec.think(now) else thumb.think(now, 46.875 - acc)
            } else if (died == 0.0) {
                died = now
                thumb.leave(now)
            }
            screen.deliver(now, rec == null)
            session.frame(now.toLong())
            acc += min(dt, 100.0)
            while (acc >= 46.875) {
                session.tick(now.toLong() + 1)
                acc -= 46.875
            }
        }
        score += e.score
    }
    out.close()
    println("$no games, $score harps; " + seen.toSortedMap().entries.joinToString(", ") { "${it.key} ${it.value}" })
}
