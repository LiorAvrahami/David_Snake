package com.davidsnake.game.journey.check

import com.davidsnake.game.journey.*
import java.util.Random

/**
 * What a riddle is worth, told by searching it ([Board]):
 *
 *  - its shortest solution, step by step, and how much time the clocks leave;
 *  - which of its things it could do without;
 *  - whether a long tail lying on the plates is a way around it;
 *  - how often somebody gets through who only tries one thing after the other;
 *  - whether there are states from which there is no way out any more.
 */
class Riddle(val g: JourneyGame, val r: Room, private val files: List<String> = emptyList(), /** notes he has: two are always left when they turn into score, but none after a wall */ private val notes: Int = 2) {
    val x1 = r.x1; val y1 = r.y1
    private var most = 5_000_000
    /** With two sheep that may walk home there are too many states: then they stay where he leaves them. */
    private var homing = g.sheep.count { r.has(it.homeX, it.homeY) } < 2

    fun board(tail: Int = notes, clock: Double = 1.0, without: Set<Any> = emptySet(), lure: Boolean = true) =
        Board(g, r.x0, r.y0, r.x1, r.y1, tail, clock, without, lure, homing)

    fun start(b: Board): IntArray = b.fresh(r.px, r.py, r.dir)
    /** The way out: as near to the crown as its middle, at the room's edge. */
    fun done(b: Board): (IntArray) -> Boolean {
        val out = BooleanArray(b.cells.size) { c ->
            val x = b.x(c); val y = b.y(c)
            g.goalAt(x, y) >= 0 && kotlin.math.abs(g.goalAt(x, y) - g.goalAt(r.ex, r.ey)) <= 3 && (x == r.ex && (r.ex == r.x0 || r.ex == r.x1) || y == r.ey && (r.ey == r.y0 || r.ey == r.y1))
        }
        val p = b.POS
        return { s -> out[s[p]] }
    }

    fun solve(b: Board, bad: ((Int, Int) -> Boolean)? = null) = search(b, start(b), most, bad, null, done(b))
    /** Not every state is looked at, but the way is found where there are too many of them. */
    private fun quick(b: Board): Solution? { val end = done(b); return search(b, start(b), most, null, sense(b), end) }
    fun sense(b: Board): Sense { val end = done(b); return Sense(b, b.cells.indices.filter { c -> val q = start(b); q[b.POS] = c; end(q) }) }

    fun story(b: Board, s: Solution): List<String> {
        val out = ArrayList<String>()
        for (i in 1 until s.states.size) {
            val t = b.tell(s.states[i - 1], s.states[i])
            if (t.isNotEmpty()) out.add("  %5.1f s  at %-6s %s".format(i * JourneyGame.STEP / 200.0, b.name(s.states[i][b.POS]), t.joinToString(", ")))
        }
        return out
    }

    /** Where he turns: the way in short. */
    fun way(b: Board, s: Solution): String {
        val out = ArrayList<String>()
        var d = -1
        for (i in s.moves.indices) if (s.moves[i] != d && s.moves[i] < 4) { d = s.moves[i]; out.add("${b.name(s.states[i][b.POS])} ${"URDL"[d]}") }
        out.add(b.name(s.states.last()[b.POS]))
        return out.joinToString("  ")
    }

    // ------------------------------------------------- somebody who only tries

    /** Goes to one thing after the other, as they come to his mind, and to the way out when it is open. Steps he took, or -1. */
    private fun trier(b: Board, seed: Int, limit: Int, visit: ((IntArray, Int) -> Unit)? = null): Int {
        val rnd = Random(seed * 7919L + 11)
        val end = done(b)
        var s = start(b); var o = IntArray(b.size)
        val spots = ArrayList<Int>()
        for (t in b.buttons) spots.add(b.at(t.x, t.y))
        for (t in b.plates) spots.add(b.at(t.x, t.y))
        for (t in b.slings) spots.add(b.at(t.x, t.y))
        for (t in b.suns) spots.add(b.at(t.x, t.y))
        for (t in b.portals) spots.add(b.at(t.x, t.y))
        for (t in b.stars) spots.add(b.at(t.x, t.y))
        for (t in b.sheep) for (d in 0..3) b.at(t.homeX + dx(d), t.homeY + dy(d)).let { if (it >= 0) spots.add(it) }
        val exit = (b.cells.indices).filter { c -> val q = s.copyOf(); q[b.POS] = c; end(q) }
        var target = -1; var until = 0; var straight = 0
        for (n in 1..limit) {
            visit?.invoke(s, n)
            if (target < 0 || s[b.POS] == target || n > until) {
                // the way out, if he can see that it is free; else something to try
                val free = field(b, s, exit)
                target = if (free[s[b.POS]] < 999 && rnd.nextInt(4) > 0) exit[0] else if (spots.isEmpty()) rnd.nextInt(b.cells.size) else spots[rnd.nextInt(spots.size)]
                until = n + 60
                if (straight > 0) straight--
                if (rnd.nextInt(5) == 0) straight = 4                 // sometimes he just goes on for a while, pushing what is there
            }
            val f = field(b, s, if (target in exit) exit else listOf(target))
            var best = -1; var bestF = 1e9
            for (k in 0..2) {
                val d = (s[b.DIR] + intArrayOf(0, 1, 3)[k]) % 4
                val c = b.nb[4 * s[b.POS] + d]
                if (c < 0 || !b.step(s, d, o)) continue
                val v = f[c] + 0.3 * k + rnd.nextDouble() * 1.4 - (if (k == 0 && straight > 0) 3 else 0)
                if (v < bestF) { bestF = v; best = d }
            }
            if (best < 0) best = (s[b.DIR] + 2) % 4
            if (!b.step(s, best, o)) return -1
            val t = s; s = o; o = t
            if (end(s)) return n
            if (rnd.nextInt(12) == 0 && b.lureHit(s, o)) { val u = s; s = o; o = u }
        }
        return -1
    }

    /** Steps to the nearest of [to], as things stand now. */
    private fun field(b: Board, s: IntArray, to: List<Int>): IntArray {
        val f = IntArray(b.cells.size) { 999 }
        val q = ArrayDeque<Int>()
        for (c in to) { f[c] = 0; q.addLast(c) }
        while (q.isNotEmpty()) {
            val c = q.removeFirst()
            for (d in 0..3) {
                val n = b.nb[4 * c + d]
                if (n >= 0 && f[n] > f[c] + 1 && b.open(n, s)) { f[n] = f[c] + 1; q.addLast(n) }
            }
            for (p in b.portals) if (b.at(p.other.x, p.other.y) == c) { val n = b.at(p.x, p.y); if (n >= 0 && f[n] > f[c] + 1) { f[n] = f[c] + 1; q.addLast(n) } }
        }
        return f
    }

    // ------------------------------------------------ the same in the real game

    /** Plays the solution in the game itself, turn by turn, without spears, and looks whether everything goes as the
     *  board says. "" if so, else what went otherwise. ([files]: the zones, as there has to be a new game.) */
    fun exact(b: Board, s: Solution, files: List<String>): String {
        val g2 = game(files, 1)
        g2.set(Settings.of("look=0 wait=0 spears=0 wall=3"))
        val at = g2.rooms.indexOfFirst { it.name == r.name }
        g2.begin(JourneyGame.ROOMS + at, notes, 30)
        val c = Riddle(g2, g2.rooms[at], notes = notes).board()
        val seen = ArrayList<String>()
        var now = c.now(g2.ox, g2.oy, g2.dir, 0) ?: return "he starts off the board"
        for (k in s.moves.indices) {
            if (s.moves[k] > 3) return "(from ${b.name(s.states[k][b.POS])} on it needs Saul's spear, not tried)"
            if (s.states[k][b.POS] == s.states[k + 1][b.POS] && s.moves[k] < 4) {
                // he leans on something, and waits
                if (s.moves[k] != g2.dir) g2.turn(s.moves[k])
                repeat(JourneyGame.STEP) { g2.tick(); g2.events.clear() }
                continue
            }
            if (s.moves[k] != g2.dir) {
                if (s.moves[k] == (g2.dir + 2) % 4) { var n = 0; while (g2.open(g2.ox + dx(g2.dir), g2.oy + dy(g2.dir)) && n++ < 20) g2.tick(); g2.tick() }
                g2.turn(s.moves[k])
            }
            var n = 0
            do { g2.tick(); g2.events.clear() } while ((g2.sinceBorder != JourneyGame.STEP / 2 || g2.still > 0 || g2.emerging) && n++ < 80)
            now = c.now(g2.ox, g2.oy, g2.dir, 0) ?: return "off the board after step ${k + 1}"
            val bad = b.differs(s.states[k + 1], now)
            if (bad.isNotEmpty()) seen.add("step ${k + 1} (${b.name(s.states[k + 1][b.POS])}): $bad")
            if (n > 70 || seen.size > 2) break
        }
        return seen.joinToString("; ")
    }

    // --------------------------------------------------------------- the report

    fun report(deep: Boolean): Boolean {
        var b = board()
        val t0 = System.nanoTime()
        var s = if (b.sheep.size < 2) solve(b) else Solution(emptyList(), emptyList(), 0, false)
        if (s?.full == false && homing) { homing = false; b = board(); s = solve(b) }
        if (s?.full == false) { s = quick(b); println("(too many states to see them all: this is a way, perhaps not the shortest, and nothing is said about others)") }
        val sure = s != null && s.seen > 0 && (b.sheep.size < 2)
        println("=== ${r.name}: ${b.cells.size} cells; ${b.buttons.size} buttons, ${b.plates.size} plates, ${b.targets.size} gongs and ropes, ${b.gates.size} gates, ${b.bridges.size} bridges, " +
            "${b.sheep.size} sheep, ${b.slings.size} slings, ${b.portals.size} portals, ${b.twins.size} Jonathan")
        if (s == null) { println("  UNSOLVABLE (all states seen)"); return false }
        if (!s.full) { println("  gave up after ${s.seen} states"); return false }
        if (!homing) println("  (reckoned with sheep that stay where he leaves them)")
        println("  solved in ${s.moves.size} steps, %.1f s (${s.seen} states, %.1f s of searching)".format(s.moves.size * JourneyGame.STEP / 200.0, (System.nanoTime() - t0) / 1e9))
        story(b, s).forEach { println(it) }
        println("  way: " + way(b, s))
        exact(b, s, files).let { if (it.isNotEmpty()) println((if (it.startsWith("(")) "  " else "  IN THE GAME IT GOES OTHERWISE: ") + it) }
        if (!deep || !sure) return true
        // for all the variants below, so many states would take too long
        if (homing && s.seen > 1_000_000) { homing = false; println("  (from here on reckoned with sheep that stay where he leaves them)") }
        most = 2_500_000
        var ok = true
        // how tight are the clocks?
        if (b.timed.any { it.hold > 0 } || b.seas.isNotEmpty()) {
            var lo = 1.0
            for (k in listOf(0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3)) { val c = board(clock = k); val v = solve(c); if (v != null && v.full) lo = k else break }
            println("  the clocks: still solvable at %.0f%% of their time, so they leave about %.1f times what is needed".format(100 * lo, 1 / lo))
            if (lo > 0.85) { println("  TIGHT: a person needs at least 1.25 times"); ok = false }
        }
        // what could it do without?
        val things = ArrayList<Pair<String, Set<Any>>>()
        for (t in b.buttons) things.add("button ${t.ch.name} at ${b.name(b.at(t.x, t.y))}" to setOf(t))
        for (t in b.targets) things.add("${if (t.rope) "rope" else "gong"} ${t.ch.name}" to setOf(t))
        for (t in b.plates) things.add("plate ${t.ch.name} at ${b.name(b.at(t.x, t.y))}" to setOf(t))
        for (t in b.sheep) things.add("sheep at ${b.name(b.at(t.homeX, t.homeY))}" to setOf(t))
        for (t in b.slings) things.add("sling at ${b.name(b.at(t.x, t.y))}" to setOf(t))
        for (t in b.twins) things.add("Jonathan" to setOf(t))
        for (t in b.suns) things.add("sun at ${b.name(b.at(t.x, t.y))}" to setOf(t))
        for (t in b.bridges) things.add("bridge ${t.ch.name}" to setOf(t))
        for (t in b.towers) things.add("the king on his wall" to setOf(t))
        for (t in b.portals.map { it.color }.distinct()) things.add("$t portals" to b.portals.filter { it.color == t }.toSet())
        val tried = things.parallelStream().map { (n, w) -> Triple(n, w, solve(board(without = w))) }.toList()
        tried.filter { it.third?.full == false }.let { if (it.isNotEmpty()) println("  too many states to say whether it needs: " + it.joinToString { t -> t.first }) }
        val idle = tried.filter { it.third?.full == true }
        println("  could do without: " + if (idle.isEmpty()) "nothing" else idle.joinToString { "${it.first} (${it.third!!.moves.size} steps then)" })
        // a sheep that he need not have pushed is a plug, or decoration
        if (b.targets.isNotEmpty() && b.slings.isNotEmpty()) solve(board(lure = false)).let { println("  without any help of Saul's spears: " + if (it == null) "unsolvable" else "${it.moves.size} steps") }
        // the tail as a way around
        if (b.plates.isNotEmpty()) {
            val c = board(tail = 13); val v = solve(c)
            if (v != null && v.full && v.moves.size < s.moves.size - 2) {
                println("  A LONG TAIL FINDS A SHORTER WAY: ${v.moves.size} steps instead of ${s.moves.size}")
                story(c, v).forEach { println("  $it") }
            }
        }
        // who only tries
        val n = 400; val limit = (120 * 200) / JourneyGame.STEP
        val got = (1..n).toList().parallelStream().map { trier(b, it, limit) }.toList().filter { it > 0 }
        println("  who only tries one thing after the other gets out within half a minute in %d%% of cases, within a minute in %d%%, within two in %d%%".format(
            got.count { it * JourneyGame.STEP <= 6000 } * 100 / n, got.count { it * JourneyGame.STEP <= 12000 } * 100 / n, got.size * 100 / n))
        // places from which there is no way out
        val some = ArrayList<IntArray>()
        val rnd = Random(5)
        for (k in 1..60) { val at = 20 + rnd.nextInt(220); trier(b, 1000 + k, at + 1) { q, i -> if (i == at) some.add(q.copyOf()) } }
        val end = done(b)
        val lost = some.parallelStream().filter { q ->
            val v = search(b, q, 1_500_000, null, null, end)
            v == null && run {
                // the sheep walk home when he keeps away: from there?
                val h = q.copyOf(); val f = start(b)
                for (i in b.sheep.indices) h[b.names("sheep") + i] = f[b.names("sheep") + i]
                search(b, h, 1_500_000, null, null, end) == null
            }
        }.toList()
        if (lost.isEmpty()) println("  no hopeless states among ${some.size} that such people get into")
        else {
            ok = false
            println("  HOPELESS: ${lost.size} of ${some.size} states that such people get into have no way out, for example:")
            for (q in lost.take(2)) println("    he at ${b.name(q[b.POS])} going ${"URDL"[q[b.DIR]]}" + b.sheep.indices.joinToString("") { ", sheep at ${b.name(b.sheepCell(it, q))}" } + b.twins.indices.joinToString("") { ", Jonathan at ${b.name(b.twinCell(it, q))}" })
        }
        return ok
    }
}

fun solveCheck(files: List<String>, opt: Map<String, String>): Boolean {
    val g = game(files, 1, opt)
    val which = opt["room"]
    val rooms = g.rooms.filter { which == null || it.name.substringAfter('/') in which.split(',') }
    if (rooms.isEmpty()) println("no such room; there are: " + g.rooms.joinToString { it.name })
    var ok = rooms.isNotEmpty()
    for (r in rooms) if (!Riddle(g, r, files, opt["notes"]?.toInt() ?: 2).report("quick" !in opt)) ok = false
    return ok
}
