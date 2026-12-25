package com.davidsnake.game.journey.check

import com.davidsnake.game.journey.*
import java.util.Random
import kotlin.math.abs

/**
 * A stand-in for a player: it knows the solution of every riddle ([search]),
 * and plays it in the real game with a person's hands: it sees a spear
 * coming only after its [reaction], and its turns scatter ([spread], ticks).
 * When something goes otherwise than planned it thinks again. So its hits,
 * bumps and falls say how hard a place is for somebody who knows what to do.
 *
 * [greedy]: how many steps a harp may cost it at most.
 */
class Player(val g: JourneyGame, seed: Long, val reaction: Int, val spread: Double, val greedy: Int = 14) {

    private val rnd = Random(seed)
    val log = ArrayList<String>()
    /** the riddles it has come into, with the ticks (all of them, and the game's) */
    val doors = ArrayList<Triple<String, Int, Int>>()
    var plans = 0; private set
    /** tells about every plan */
    var debug = false
    /** why it is at a loss, or "" */
    var lost = ""; private set

    private val boards = HashMap<Any?, Board>()
    private var leg: Room? = null
    private var legFor = "?"                       // what the present plan is for
    private var cells = ArrayList<Int>()           // the plan: cells of the map, one after the other
    private var moves = ArrayList<Int>()           // and the way out of each
    private var i = 0
    private var lastCell = -1
    private var turnAt = -1
    private var turnTo = -1
    private var thinkAt = 0
    private var thoughtAt = 0
    private var luring = false
    private var skip = HashSet<Harp>()
    private var known = 0

    private fun board(r: Room?): Board = boards.getOrPut(if (r == null && dark) "dark" else r) {
        if (r != null) Board(g, r.x0, r.y0, r.x1, r.y1, tail = 1, homing = Board(g, r.x0, r.y0, r.x1, r.y1).clock, rests = false)
        else {
            // a road between two rooms: of what is in the rooms there is nothing
            val all = ArrayList<Any>()
            fun <T : Any> out(l: List<T>, f: (T) -> Pair<Int, Int>) = l.filterTo(all) { t -> f(t).let { (x, y) -> g.rooms.any { q -> q.has(x, y) } } }
            out(g.timed) { Pair(it.x, it.y) }; out(g.plates) { Pair(it.x, it.y) }; out(g.stars) { Pair(it.x, it.y) }; out(g.suns) { Pair(it.x, it.y) }
            out(g.sheep) { Pair(it.homeX, it.homeY) }; out(g.twins) { Pair(it.homeX, it.homeY) }; out(g.slings) { Pair(it.x, it.y) }; out(g.laps) { Pair(it.x0, it.y0) }
            out(g.portals) { Pair(it.x, it.y) }; out(g.bridges) { Pair(it.x0, it.y0) }; out(g.gates.filter { it.need == 0 }) { Pair(it.x0, it.y0) }
            out(g.seas) { q -> Pair(q.cells[0] % g.map.w, q.cells[0] / g.map.w) }
            if (dark) all.addAll(g.stars)
            Board(g, 0, 0, g.map.w - 1, g.map.h - 1, without = all.toSet())
        }
    }

    /** Stars between here and the next room that don't burn yet: he goes from one to the next around their ring, and his plans
     *  know nothing of their clocks (six of them are far too many states). */
    private val dark get() = field().any { !it.ch.on }
    private fun field(): List<Star> {
        if (g.stars.isEmpty()) return emptyList()
        val here = g.goalAt(g.ox, g.oy); val to = next()?.let { g.goalAt(it.px, it.py) } ?: 0
        val from = g.rooms.map { g.goalAt(it.ex, it.ey) }.filter { it >= here }.minOrNull() ?: Int.MAX_VALUE
        return g.stars.filter { s -> g.rooms.none { it.has(s.x, s.y) } && g.goalAt(s.x, s.y) in to..from }
    }
    private fun nextStar(x: Int, y: Int): Star {
        val f = field(); val n = f.size
        val off = f.indices.filter { !f[it].on }
        // beside one that burns; none does: the nearest
        val best = off.filter { f[(it + 1) % n].on || f[(it + n - 1) % n].on }.ifEmpty { off }
        return f[best.minByOrNull { abs(f[it].x - x) + abs(f[it].y - y) }!!]
    }

    /** Where there are sheep, there are too many states to look at them all. */
    private val senses = HashMap<Board, Sense>()
    private fun sense(b: Board, r: Room?): Sense? = if (r == null || b.sheep.isEmpty()) null else senses.getOrPut(b) { Riddle(g, r).sense(b) }

    private fun next(): Room? = g.rooms.filter { g.goalAt(it.px, it.py) in 0 until g.goalAt(g.ox, g.oy) }.maxByOrNull { g.goalAt(it.px, it.py) }

    fun act() {
        if (g.looking) { if (g.lookFor == 260) turn(g.dir); return }
        if (g.state == JourneyGame.State.WAIT) {
            if (g.upAt < 0) { if (g.now > 60) turn(if (g.startDir == UP) RIGHT else UP) } else if (g.now - g.upAt > 60) turn(g.dir)
            lastCell = -1; cells.clear()
            return
        }
        if (g.held) return
        if (g.state != JourneyGame.State.PLAY) { lastCell = -1; cells.clear(); return }
        if (turnAt >= 0 && g.now >= turnAt) { turn(turnTo); turnAt = -1 }
        val here = g.oy * g.map.w + g.ox
        val fresh = here != lastCell
        if (fresh) lastCell = here
        else if (g.now < thinkAt) return
        thinkAt = g.now + 6
        // the harps of the first room, one after the other
        g.harpRoom?.let { room(it); return }
        val r = g.rooms.lastOrNull { it.has(g.ox, g.oy) && g.goalAt(g.ox, g.oy) > g.goalAt(it.ex, it.ey) }
        if (r !== leg) { leg = r; cells.clear(); if (r != null) doors.add(Triple(r.name, g.ticks, g.now)) }
        if (fresh && cells.isNotEmpty()) {
            if (i + 1 < cells.size && cells[i + 1] == here) i++
            else if (cells.getOrNull(i) != here) cells.clear()
        }
        val seen = danger()
        if (cells.isNotEmpty() && (fresh || seen != known) && !holds()) cells.clear()
        known = seen
        // he stands somewhere, and not for long, as he had thought
        if (g.still > 100 && g.now - thoughtAt > 70) cells.clear()
        if (g.still > 200) {
            // a note of his own lies behind the sheep, which no plan knows: he steps aside
            // (and if they lie all around him: over them)
            val both = listOf((g.dir + 1) % 4, (g.dir + 3) % 4).filter { g.open(g.ox + dx(it), g.oy + dy(it)) }
            val sides = both.filter { g.noteOn(g.ox + dx(it), g.oy + dy(it)) < 0 }.ifEmpty { both }
            // ... or, with his own notes all around, over them, as the game lets him
            val any = sides.ifEmpty { (1..3).map { (g.dir + it) % 4 }.filter { g.open(g.ox + dx(it), g.oy + dy(it)) } }
            if (any.isNotEmpty()) { turn(any[rnd.nextInt(any.size)]); cells.clear(); return }
        }
        if (cells.isEmpty() || i >= moves.size) { plan(); thoughtAt = g.now }
        if (cells.isEmpty() || i >= moves.size) return
        steer()
    }

    /** The turn out of the cell he is in, at its middle, more or less. */
    private fun steer() {
        val d = moves[i]
        if (d == g.dir || d > 3) {
            // the next cell's turn is made ready early enough
            if (i + 1 < moves.size && moves[i + 1] < 4 && moves[i + 1] != g.dir && turnAt < 0 && g.sinceBorder > 8) set(moves[i + 1], JourneyGame.STEP + JourneyGame.STEP / 2 - g.sinceBorder)
            return
        }
        if (turnAt >= 0 && turnTo == d) return
        set(d, JourneyGame.STEP / 2 - g.sinceBorder)
    }

    private fun set(d: Int, ticks: Int) {
        turnTo = d
        turnAt = g.now + maxOf(0, (ticks + rnd.nextGaussian() * spread).toInt())
    }

    // ------------------------------------------------------------- Saul's spears

    private val lanes = ArrayList<Lane>()
    private val at = ArrayList<Int>()

    /** Collects the spears it has seen; how many. */
    private fun danger(): Int {
        lanes.clear(); at.clear()
        for (s in g.spears) if (!s.done) { lanes.add(s.lane); at.add(s.born - g.now) }
        for (s in g.sauls) if (!s.thrown && s.hitAt < 0 && g.now - s.born > reaction) { lanes.add(s.lane); at.add(s.born + s.aim + JourneyGame.THROW - g.now) }
        return lanes.sumOf { it.sx * 31 + it.sy * 17 + it.d + 1 } * 8 + lanes.size
    }

    /** In cell c (of the map) at step j of a plan that begins [t0] ticks from now he would be hit. */
    private fun hit(j: Int, c: Int, t0: Int): Boolean {
        val x = c % g.map.w; val y = c / g.map.w
        val from = t0 + j * JourneyGame.STEP - JourneyGame.STEP / 2
        for (k in lanes.indices) {
            val l = lanes[k]
            val n = if (dx(l.d) != 0) { if (y != l.sy) continue; (x - l.sx) * dx(l.d) } else { if (x != l.sx) continue; (y - l.sy) * dy(l.d) }
            if (n < 1 || n > l.len) continue
            val a = at[k] + n * JourneyGame.SPEAR
            if (a + 13 > from && a - 13 < from + JourneyGame.STEP) return true
        }
        return false
    }

    /** Ticks until he is in the middle of the cell from which a plan goes on, and that cell. */
    private fun ahead(): Triple<Int, Int, Int> {
        if (g.sinceBorder <= JourneyGame.STEP / 2) return Triple(g.ox, g.oy, JourneyGame.STEP / 2 - g.sinceBorder)
        val x = g.ox + dx(g.dir); val y = g.oy + dy(g.dir)
        return if (g.open(x, y)) Triple(x, y, JourneyGame.STEP + JourneyGame.STEP / 2 - g.sinceBorder) else Triple(g.ox, g.oy, 0)
    }

    /** The rest of the plan still leads there, and past the spears. */
    private fun holds(): Boolean {
        if (lanes.isNotEmpty()) for (k in i + 1 until minOf(cells.size, i + 14)) if (hit(k - i, cells[k], JourneyGame.STEP / 2 - g.sinceBorder)) return false
        val b = board(leg)
        var s = b.now(g.ox, g.oy, g.dir, maxOf(0, JourneyGame.STEP / 2 - g.sinceBorder)) ?: return false
        var o = IntArray(b.size)
        for (k in i until minOf(moves.size, i + 60)) {
            if (moves[k] > 3) return true
            // (at the water's edge, or behind a sheep, he waits by himself)
            var n = 0
            do { if (!b.step(s, moves[k], o)) { if (debug) println("   no step ${"URDL"[moves[k]]} at ${b.name(s[b.POS])}"); return false }; val t = s; s = o; o = t } while (s[b.POS] == o[b.POS] && n++ < 40)
            if (k + 1 < cells.size && b.cells[s[b.POS]] != cells[k + 1]) { if (debug) println("   at ${b.name(s[b.POS])} instead"); return false }
        }
        return true
    }

    // ---------------------------------------------------------------- planning

    private var trying: Room? = null
    private var tryingSince = 0

    private fun plan() {
        plans++
        val b = board(leg)
        val (x, y, t) = ahead()
        val s = b.now(x, y, g.dir, t) ?: run { lost = "off the board at ${where(g.map, x, y)}"; return }
        val r = leg
        // his notes are in the way for as many steps as they need to get away
        val tail = HashMap<Int, Int>()
        for (c in b.cells.indices) { val n = g.noteOn(b.x(c), b.y(c)); if (n in 0..g.notes - 2) tail[c] = g.notes - 1 - n }
        val bad: ((Int, Int) -> Boolean)? = if (lanes.isEmpty() && tail.isEmpty()) null else { j, c -> j <= (tail[c] ?: 0) || lanes.isNotEmpty() && hit(j, b.cells[c], t) }
        fun go(goal: (IntArray) -> Boolean, most: Int): Solution? {
            fun one(bad: ((Int, Int) -> Boolean)?, f: Sense?, most: Int) = search(b, s, most, bad, f, goal)?.takeIf { it.full }
            val f = sense(b, r)
            if (f != null) (one(bad, f, 400_000) ?: one(null, f, 400_000))?.let { return it }
            return one(bad, null, most) ?: if (bad != null) one(null, null, most) else null
        }
        // a harp that is worth it
        var sol: Solution? = null
        if (greedy > 0 && lanes.isEmpty() && (r == null || quiet(b, s))) {
            val h = g.harps.filter { !it.taken && it !in skip && b.at(it.x, it.y) >= 0 && abs(it.x - x) + abs(it.y - y) <= greedy && (r != null || g.goalAt(it.x, it.y) > g.goalAt(x, y) - 30 && g.rooms.none { q -> q.has(it.x, it.y) }) }
                .minByOrNull { abs(it.x - x) + abs(it.y - y) }
            if (h != null) {
                val c = b.at(h.x, h.y)
                sol = search(b, s, 60_000, bad, null) { q -> q[b.POS] == c }?.takeIf { it.full }
                if (sol == null || sol.moves.size > greedy + 4) { skip.add(h); sol = null }
            }
        }
        // forty seconds in the same room with a sheep: it is his own tail that keeps the sheep from going where it should, round and round
        // (no plan knows his notes well enough). He walks away from it once, as anybody would, and begins again
        fun away(k: Int): Solution? {
            fun far(q: IntArray, k: Int) = b.sheep.indices.minOf { abs(b.x(q[b.POS]) - b.x(b.sheepCell(it, q))) + abs(b.y(q[b.POS]) - b.y(b.sheepCell(it, q))) } >= k
            return search(b, s, 100_000, bad, null) { q -> q[b.POS] != s[b.POS] && (far(q, k) || far(q, 7) && far(s, 7)) }?.takeIf { it.full }
        }
        if (r !== trying) { trying = r; tryingSince = g.now }
        if (sol == null && r != null && b.sheep.isNotEmpty() && g.now - tryingSince > 8000) { tryingSince = g.now; sol = away(12) }
        // the king on his wall has rung the gong too early: out of his sight until it has run down (his rhythm can't be foretold)
        if (sol == null && r != null && b.rung && g.now > g.sunUntil && b.timed.any { it.runs } && !b.calm(s) && g.gates.any { it.not && !it.passable && r.has(it.x0, it.y0) } && !beyond(b, r, s))
            sol = search(b, s, 400_000, bad, null) { q -> b.calm(q) }?.takeIf { it.full }
        if (sol == null) {
            if (r != null) sol = go(Riddle(g, r).done(b), 4_000_000)
            else if (dark) { val q0 = nextStar(x, y).let { b.at(it.x, it.y) }; sol = go({ q -> q[b.POS] == q0 && q0 != s[b.POS] }, 400_000) }
            else {
                val n = next()
                sol = if (n != null) { val c = b.at(n.px, n.py); go({ q -> q[b.POS] == c || n.has(b.x(q[b.POS]), b.y(q[b.POS])) && g.goalAt(b.x(q[b.POS]), b.y(q[b.POS])) <= g.goalAt(n.px, n.py) + 1 }, 2_000_000) }
                      else { val c = b.at(g.crownX, g.crownY); go({ q -> q[b.POS] == c }, 2_000_000) }
            }
        }
        // a sheep in a corner: he keeps away until it has walked home
        if (sol == null && b.sheep.isNotEmpty()) sol = away(12)
        cells.clear(); moves.clear(); i = 0
        if (sol == null) {
            lost = "no way on from ${where(g.map, x, y)}" + (if (r != null) " in ${r.name}" else "")
            // round and round until something changes (a sheep that walks home)
            val o = IntArray(b.size)
            for (d in intArrayOf(1, 0, 3).map { (g.dir + it) % 4 }) if (b.step(s, d, o)) { cells.add(b.cells[s[b.POS]]); moves.add(d); cells.add(b.cells[o[b.POS]]); break }
            if (g.oy * g.map.w + g.ox != cells.firstOrNull() && cells.isNotEmpty()) { cells.add(0, g.oy * g.map.w + g.ox); moves.add(0, g.dir) }
            return
        }
        lost = ""
        if (debug) println("%.1f s at ${b.name(s[b.POS])} ${"URDL"[g.dir]}, $t ticks ahead: ${sol.moves.size} steps, ${sol.seen} states: ".format(g.now / 200.0) + (if (r != null) Riddle(g, r).way(b, sol) else ""))
        // standing somewhere is no step of his
        val all: Solution = sol
        val ks = all.moves.indices.filter { all.moves[it] > 3 || all.states[it][b.POS] != all.states[it + 1][b.POS] }
        if (ks.size < all.moves.size) sol = Solution(ks.map { all.states[it] } + all.states.last(), ks.map { all.moves[it] }, all.seen, true)
        // from the cell he is in now
        if (y * g.map.w + x != g.oy * g.map.w + g.ox) { cells.add(g.oy * g.map.w + g.ox); moves.add(g.dir) }
        for (k in sol.states.indices) cells.add(b.cells[sol.states[k][b.POS]])
        moves.addAll(sol.moves)
        val k = sol.moves.indexOf(4)                      // here Saul is to hit the gong: on along the line until he does
        if (k >= 0) {
            val m = if (y * g.map.w + x != g.oy * g.map.w + g.ox) k + 1 else k
            while (moves.size > m) moves.removeAt(moves.size - 1)
            while (cells.size > m + 1) cells.removeAt(cells.size - 1)
        }
    }

    /** He is past the gates that shut behind him: no waiting now. */
    private fun beyond(b: Board, r: Room, s: IntArray): Boolean {
        val here = g.goalAt(b.x(s[b.POS]), b.y(s[b.POS]))
        return g.gates.any { it.not && r.has(it.x0, it.y0) && here < g.goalAt(it.x0, it.y0) }
    }

    /** No clock runs that would run out meanwhile. */
    private fun quiet(b: Board, s: IntArray) = b.timed.none { it.runs } && g.seas.none { it.t >= 0 }

    // --------------------------------------------------------- the first room

    private fun room(r: HarpRoom) {
        val h = g.harps.firstOrNull { !it.taken && it.x in r.x0..r.x1 && it.y in r.y0..r.y1 }
        val b = board(null)
        if (cells.isNotEmpty()) {
            val here = g.oy * g.map.w + g.ox
            if (cells.getOrNull(i) != here) { if (i + 1 < cells.size && cells[i + 1] == here) i++ else cells.clear() }
        }
        if (cells.isEmpty() || i >= moves.size) {
            val (x, y, t) = ahead()
            val s = b.now(x, y, g.dir, t) ?: return
            val c = if (h != null) b.at(h.x, h.y) else b.at((r.x0 + r.x1) / 2 + rnd.nextInt(9) - 4, (r.y0 + r.y1) / 2 + rnd.nextInt(5) - 2)
            val sol = search(b, s, 400_000, { _, q -> b.x(q) !in r.x0..r.x1 || g.noteOn(b.x(q), b.y(q)) in 0..g.notes - 3 }) { q -> q[b.POS] == c } ?: return
            cells.clear(); moves.clear(); i = 0
            if (y * g.map.w + x != g.oy * g.map.w + g.ox) { cells.add(g.oy * g.map.w + g.ox); moves.add(g.dir) }
            for (q in sol.states) cells.add(b.cells[q[b.POS]])
            moves.addAll(sol.moves)
        }
        if (i < moves.size) steer()
    }

    fun press(d: Int) = turn(d)

    private fun turn(d: Int) {
        log.add("""{"k":"turn","n":${g.ticks},"d":$d,"by":"bot"}""")
        g.turn(d)
    }
}
