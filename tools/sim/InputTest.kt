// Checks what the finger does to David in arms read every display frame,
// through the app's own input path. Compiled together with Play.kt (its
// header has the command); run with:
//   java -cp play.jar com.davidsnake.game.InputTestKt

package com.davidsnake.game

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.min
import kotlin.math.sin
import kotlin.random.Random

/** A game on a made-up phone, driven frame by frame. */
private class Rig(tail: Int = 0, seed: Int = 1, val ms: Double = 1000 / 60.0) {
    val e = GameEngine(Random(seed))
    val lines = ArrayList<String>()
    val session = InputSession(e) { lines.add(it) }
    val fingers = Fingers(session::down, session::move, session::end)
    val screen = Screen(fingers)
    var now = 1000.0
    var acc = 0.0
    var frames = 0
    /** Every move of David: when, by a turn between two ticks, where to. */
    class Move(val t: Double, val turn: Boolean, val x: Int, val y: Int)
    val moves = ArrayList<Move>()

    init {
        e.listener = { if (it == GameEngine.Phase.LOST) session.endPlay(now.toLong()) }
        e.play()
        if (tail > 0) e.headStart(tail, 0)
        session.startPlay(Arms.ML_FRAME, 1, 1, now.toLong(), "test")
    }

    fun frame() {
        now += ms
        frames++
        screen.deliver(now, true)
        noting(true) { session.frame(now.toLong()) }
        acc += min(ms, 100.0)
        while (acc >= 46.875) {
            acc -= 46.875
            val n = lines.size
            noting(false) { session.tick(now.toLong()) }
            // a turn that waited for the tick is made just before it
            if (moves.isNotEmpty() && lines.drop(n).any { "\"flush\":1" in it }) {
                val m = moves.removeAt(moves.size - 1)
                moves.add(Move(m.t, true, m.x, m.y))
            }
        }
    }

    private fun noting(turn: Boolean, what: () -> Unit) {
        val x = e.headX; val y = e.headY
        what()
        if (e.headX != x || e.headY != y) moves.add(Move(now, turn, e.headX, e.headY))
    }

    fun until(limit: Int = 400, cond: () -> Boolean) {
        var n = 0
        while (!cond()) { frame(); check(++n < limit) { "never happened" } }
    }

    /** A straight swipe from [at] on: down, [len] dp in [dur] ms towards
     *  [deg] (0 = right, 90 = down), and up unless [stay]. */
    fun swipe(at: Double, deg: Double, len: Double = 90.0, dur: Double = 100.0, id: Int = 0, stay: Boolean = false,
              x: Double = 650.0, y: Double = 200.0, land: Boolean = true) {
        if (land) screen.add(at, id, 'd', x, y)
        val n = (dur / 8.333).toInt()
        for (i in 1..n) screen.add(at + i * 8.333, id, 'm', x + cos(deg * PI / 180) * len * i / n, y + sin(deg * PI / 180) * len * i / n)
        if (!stay) screen.add(at + dur + 4, id, 'u', x + cos(deg * PI / 180) * len, y + sin(deg * PI / 180) * len)
    }

    fun has(what: String) = lines.count { what in it }
}

private var done = 0
private fun test(name: String, body: () -> Unit) {
    try { body() } catch (x: Throwable) { throw AssertionError("$name: ${x.message}", x) }
    done++
    println("ok  $name")
}
private fun <T> same(got: T, want: T, what: String) = check(got == want) { "$what: $got, not $want" }

fun main() {
    test("a turn is on the screen in the frame it is read in, his step with it") {
        val r = Rig()
        r.until { r.moves.size == 1 }                       // his first own step
        r.until { r.now - r.moves[0].t > 60 }
        r.swipe(r.now + 3, 0.0)
        r.until { r.e.headDir == GameEngine.RIGHT }
        val m = r.moves.last()
        check(m.turn && m.x == 11) { "no step with the turn" }
        same(m.t, r.now, "time of the step")
        check(r.e.ticksToStep in 3..4) { "the next step is not a whole beat away (${r.e.ticksToStep})" }
    }

    // a beat is 4 ticks; his own steps stay on the ticks, as if the turn had waited for the next one
    test("the step after a turn comes a beat later, or up to a tick more, whatever the frame rate") {
        for (hz in listOf(60, 90, 120)) for (k in 0..12) {
            val r = Rig(ms = 1000.0 / hz)
            r.swipe(1100.0 + 7 * k, 0.0)
            r.until { r.moves.size >= 4 }
            val i = r.moves.indexOfFirst { it.turn }
            val gap = r.moves[i + 1].t - r.moves[i].t
            check(gap > 4 * 46.875 - r.ms && gap < 5 * 46.875 + r.ms) { "$hz Hz: $gap ms" }
        }
    }

    test("two steps are never seen closer than 45 ms, but in one tick's time") {
        var close = 0
        for (hz in listOf(60, 90, 120)) for (k in 0..200) {
            val r = Rig(ms = 1000.0 / hz)
            r.swipe(1080.0 + 3 * k, 0.0, stay = true, dur = 60.0)
            r.swipe(1150.0 + 3 * k, 90.0, dur = 60.0, x = 740.0, land = false)
            r.until { r.now > 2200 }
            for ((a, b) in r.moves.zipWithNext()) {
                if (b.t - a.t < 45 - 1) close++
                check(b.t - a.t > 1) { "two steps in one frame" }
            }
            same(r.moves.count { it.turn }, 2, "turns")
        }
        println("    (closer, at a tick that could not wait: $close of 603 double turns)")
    }

    test("a U-turn is two side turns, one after the other") {
        val r = Rig(tail = 6)
        r.until { r.moves.size == 1 }
        r.swipe(r.now + 20, 100.0, len = 110.0, dur = 110.0)
        r.until { r.e.headDir == GameEngine.DOWN }
        same(r.moves.count { it.turn }, 2, "turns")
        same(r.e.phase, GameEngine.Phase.PLAYING, "alive")
    }

    test("a swipe along his way that leans to one side takes him over one column") {
        for (deg in listOf(-66.0, -60.0, -50.0)) for ((mirror, x) in listOf(false to 11, true to 9)) {
            val r = Rig()                                   // he goes up from column 10
            r.swipe(1120.0, if (mirror) 180 - deg else deg)
            r.until { r.now > 1400 }
            same(r.e.headX, x, "column after a swipe at $deg degrees")
            same(r.e.headDir, GameEngine.UP, "heading after a swipe at $deg degrees")
        }
        val r = Rig()
        r.swipe(1120.0, -80.0)
        r.until { r.now > 1400 }
        same(r.e.headX, 10, "column after a swipe straight ahead")
    }

    test("a touch that breaks off for a moment goes on") {
        fun half(r: Rig, at: Double, x: Double) = r.swipe(at, 0.0, len = 5.0, dur = 34.0, x = x)
        val r = Rig()
        half(r, 1130.0, 650.0)
        half(r, 1200.0, 662.0)
        r.until { r.now > 1400 }
        same(r.e.headDir, GameEngine.RIGHT, "heading after both halves")
        for ((at, x) in listOf(1130.0 to 650.0, 1200.0 to 662.0)) {
            val q = Rig()
            half(q, at, x)
            q.until { q.now > 1400 }
            same(q.e.headDir, GameEngine.UP, "heading after one half alone")
        }
    }

    test("a palm that comes to rest does not break a swipe off") {
        val r = Rig()
        r.swipe(1150.0, 0.0, len = 60.0, dur = 90.0)
        r.screen.add(1155.0, 5, 'd', 850.0, 380.0)
        r.screen.add(1190.0, 5, 'm', 850.6, 380.4)
        r.until { r.now > 1300 }
        same(r.e.headDir, GameEngine.RIGHT, "heading")
        same(r.has("steal"), 0, "strokes taken over")
        r.screen.add(r.now + 5, 5, 'u', 850.6, 380.4)
    }

    test("another finger's swipe takes over, with everything it did") {
        val r = Rig()
        r.screen.add(1100.0, 0, 'd', 500.0, 200.0)          // rests all the time
        r.swipe(1170.0, 0.0, id = 1)
        r.until { r.now > 1400 }
        same(r.e.headDir, GameEngine.RIGHT, "heading")
        same(r.has("steal"), 1, "strokes taken over")
        val s = r.lines.last { "\"k\":\"stroke\"" in it }
        check("\"pts\":\"0,6500,2000;" in s) { "its landing is lost: $s" }
    }

    // the first harp is always at (3, 5): one row up and to the left of the start
    test("a turn a little early for the harp waits for its row") {
        var waited = 0
        for (k in 0..40) {
            val r = Rig()
            same(r.e.harpY, 5, "the first harp's row")
            r.swipe(1040.0 + 5 * k, 180.0)
            r.until { r.now > 1500 }
            val i = r.lines.indexOfFirst { "\"k\":\"cmd\"" in it }
            if (i >= 0 && "\"for\":\"harp\"" in r.lines[i]) {
                waited++
                same(r.e.headY, 5, "row after waiting")
            }
        }
        check(waited in 5..14) { "waited $waited times of 41" }
    }

    test("a step out of the harp's row waits for a finger on its way") {
        var waited = 0; var rows = 0; var late = 0
        for (k in 0..60) {
            val r = Rig()
            r.swipe(1300.0 + 5 * k, 180.0, len = 40.0, dur = 160.0)
            r.until { r.now > 1900 }
            if (r.has("\"why\":\"harp\"") > 0) { waited++; if (r.e.headY == 5) rows++ }
            if (r.e.headY == 4) late++
        }
        println("    (waited in $waited of 61, $rows of them made his row)")
        check(waited in 2..20 && rows >= waited * 2 / 3) { "waited $waited, made it $rows" }
        check(late > 5) { "a turn a whole row late should stay late" }
    }

    test("a step into the wall waits a moment for a finger that has landed") {
        fun swiped(at: Double): Rig {
            val r = Rig()
            r.swipe(at, 0.0)
            r.until { r.now > at + 500 || r.e.phase == GameEngine.Phase.LOST }
            return r
        }
        val r = Rig()
        r.until { r.e.phase == GameEngine.Phase.LOST }
        val end = r.now                                     // he hits the wall now if nothing is done
        var waited = 0
        for (d in 3..120 step 3) {
            val s = swiped(end - d)
            same(s.e.phase, GameEngine.Phase.PLAYING, "a finger landing $d ms before the end")
            if (s.has("\"why\":\"save\"") > 0) waited++
        }
        check(waited in 2..12) { "waited in $waited of 40" }
        same(swiped(end + 5).e.phase, GameEngine.Phase.LOST, "a finger landing after the end")
        val q = Rig()                                       // a finger that only rests doesn't hold him
        q.screen.add(1200.0, 0, 'd', 600.0, 200.0)
        q.until { q.e.phase == GameEngine.Phase.LOST }
        same(q.now, end, "time of death with a resting finger")
    }

    test("a spear waits one tick for a finger that is turning him away") {
        // it comes down his column and meets him at row 3; [at]: when the swipe to the right starts
        class End(val lost: Boolean, val t: Double, val rests: Int, val x: Int)
        fun meet(at: Double?, deg: Double = 0.0): End {
            val r = Rig()
            r.until { r.e.headY == 4 }
            r.e.spears.add(GameEngine.Spear(10, 0, GameEngine.DOWN))
            if (at != null) r.swipe(at, deg, len = 40.0, dur = 160.0)
            r.until { r.e.phase == GameEngine.Phase.LOST || r.now > 1900 }
            return End(r.e.phase == GameEngine.Phase.LOST, r.now, r.has("\"why\":\"spear\""), r.e.headX)
        }
        val hit = meet(null)
        check(hit.lost && hit.rests == 0) { "the spear should hit him if nothing is done" }
        var saved = 0
        for (d in 0..150 step 3) {
            val s = meet(hit.t - d)
            if (s.rests > 0 && !s.lost) saved++
            check(s.rests <= 1) { "the spear waited ${s.rests} ticks" }
            if (d >= 105) check(!s.lost && s.rests == 0) { "a swipe $d ms before needs no help, rests ${s.rests}, lost ${s.lost}" }
        }
        check(saved in 8..16) { "saved by the wait: $saved of 51" }     // a tick is 15.6 of them
        check(meet(hit.t + 5).lost) { "a finger landing after the hit" }
        println("    (the wait saved him in $saved of 51)")
    }

    test("frames, waits and turns are in the log") {
        val r = Rig()
        r.swipe(1120.0, 0.0)
        r.until { r.e.phase == GameEngine.Phase.LOST }
        val f = r.lines.first { "\"k\":\"frames\"" in it }
        val n = f.substringAfter("\"ticks\":\"").substringBefore('"')
        same(n.length, r.frames, "frames")
        same(n.sumOf { it - '0' }, r.lines.first { "\"k\":\"death\"" in it }.substringAfter("\"tk\":").substringBefore(',').toInt(), "ticks")
    }
    println("$done input checks passed")
}
