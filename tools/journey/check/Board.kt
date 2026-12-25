package com.davidsnake.game.journey.check

import com.davidsnake.game.journey.*
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.ceil
import kotlin.math.min

/**
 * A piece of the journey as a board game: one move is one cell of David's
 * way, and between two moves he stands in the middle of a cell. All that a
 * riddle is made of is there: gates and clocks, sheep and their way home,
 * stones in flight, portals, Jonathan, the sun, the sea, the king on his
 * wall. So a machine can search it for its shortest solution, for ways around
 * its idea, and for places where it becomes hopeless; and the checks' player
 * finds its way with it.
 *
 * Left out are the pain of walls and spears (a move into a wall is just no
 * move). Where Saul pops up nobody knows, but he may ring a gong for somebody
 * who has walked along its line for a while ([lure]); on his wall he throws
 * as regularly as he does in the game. Of David's tail only its first [tail]
 * notes count, and they only hold down plates.
 *
 * A state is an array of small numbers; [first] names the fields.
 */
class Board(val g: JourneyGame, x0: Int, y0: Int, x1: Int, y1: Int, private val tail: Int = 2, clock: Double = 1.0,
            /** things that are not there: to see whether a riddle needs them */ without: Set<Any> = emptySet(),
            private val lure: Boolean = true,
            /** sheep walk home; without that there are far fewer states */ private val homing: Boolean = true,
            /** he may stand still before a sheep that can't be pushed on */ private val rests: Boolean = true) {

    private val w = g.map.w
    val cells = ArrayList<Int>()                    // our number -> the map's
    private val num = IntArray(w * g.map.h) { -1 }  // and back
    val nb: IntArray                                // neighbour of cell c in direction d: nb[4 * c + d], or -1

    init {
        for (y in maxOf(0, y0)..min(g.map.h - 1, y1)) for (x in maxOf(0, x0)..min(w - 1, x1)) if (g.isPath(x, y)) { num[y * w + x] = cells.size; cells.add(y * w + x) }
        nb = IntArray(cells.size * 4) { i ->
            val c = cells[i / 4]; val d = i % 4
            val x = c % w + dx(d); val y = c / w + dy(d)
            if (g.map.inside(x, y)) num[y * w + x] else -1
        }
    }

    fun at(x: Int, y: Int): Int = if (g.map.inside(x, y)) num[y * w + x] else -1
    fun x(c: Int) = cells[c] % w
    fun y(c: Int) = cells[c] / w
    private fun inside(x: Int, y: Int) = at(x, y) >= 0

    // -------------------------------------------------------------- the things

    private fun <T : Any> List<T>.here(without: Set<Any>, f: (T) -> Pair<Int, Int>) = filter { it !in without && f(it).let { (x, y) -> inside(x, y) } }
    private fun each(p: Placed): List<Int> = (p.y..p.y1).flatMap { y -> (p.x..p.x1).map { x -> y * w + x } }

    val buttons = g.buttons.filter { it !in without && each(it).any { c -> num[c] >= 0 } }
    /** gongs and ropes in the walls around, or over the water */
    val targets = g.targets.filter { it !in without && it.x in x0..x1 && it.y in y0..y1 }
    val timed: List<Timed> = buttons + targets
    val plates = g.plates.filter { it !in without && each(it).any { c -> num[c] >= 0 } }
    val gates = g.gates.filter { it.need == 0 && it !in without && inside(it.x0, it.y0) }
    val bridges = g.bridges.filter { it !in without && inside(it.x0, it.y0) }
    val sheep = g.sheep.here(without) { Pair(it.homeX, it.homeY) }
    val twins = g.twins.here(without) { Pair(it.homeX, it.homeY) }
    val slings = g.slings.here(without) { Pair(it.x, it.y) }
    val suns = g.suns.here(without) { Pair(it.x, it.y) }
    val portals = g.portals.here(without) { Pair(it.x, it.y) }.filter { it.other !in without && inside(it.other.x, it.other.y) }
    val laps = g.laps.filter { it !in without && it.x0 in x0..x1 && it.y0 in y0..y1 }
    val stars = g.stars.here(without) { Pair(it.x, it.y) }
    val seas = g.seas.filter { s -> s !in without && s.cells.any { num[it] >= 0 } }
    val towers = g.towers.filter { it !in without && it.ax0 in x0..x1 && it.ay0 in y0..y1 }

    private val gateOf = IntArray(cells.size) { c -> gates.indexOfFirst { it.has(x(c), y(c)) } }
    private val bridgeOf = IntArray(cells.size) { c -> bridges.indexOfFirst { it.has(x(c), y(c)) } }
    private val rowOf = IntArray(cells.size) { c -> bridgeOf[c].let { if (it < 0) 0 else bridges[it].row(x(c), y(c)) } }
    private val buttonOf = IntArray(cells.size) { c -> buttons.indexOfFirst { it.has(x(c), y(c)) } }
    private val plateOf = IntArray(cells.size) { c -> plates.indexOfFirst { it.has(x(c), y(c)) } }
    private val slingOf = IntArray(cells.size) { c -> slings.indexOfFirst { it.x == x(c) && it.y == y(c) } }
    private val sunOf = IntArray(cells.size) { c -> suns.indexOfFirst { it.has(x(c), y(c)) } }
    private val starOf = IntArray(cells.size) { c -> stars.indexOfFirst { it.x == x(c) && it.y == y(c) } }
    private val seaOf = IntArray(cells.size) { c -> seas.indexOfFirst { cells[c] in it.k } }
    private val portalOf = IntArray(cells.size) { c -> portals.firstOrNull { it.x == x(c) && it.y == y(c) }?.let { at(it.other.x, it.other.y) } ?: -1 }
    /** A cell that is walled up in truth (its gate has been taken away here together with what opens it). */
    private val shut = BooleanArray(cells.size) { c -> g.gates.any { it.need == 0 && it in without && it.has(x(c), y(c)) } || g.bridges.any { it in without && it.has(x(c), y(c)) } }

    /** What has to be on for channel [ch], one of each: numbers of timed (0..), plates (100..), stars (200..), laps (300..); -1: never. */
    private fun needs(ch: Channel): Array<IntArray> = ch.groups.map { it.of }.ifEmpty { ch.sources.map { listOf(it) } }.map { one ->
        one.map { s ->
            when (s) {
                in timed -> timed.indexOf(s)
                in plates -> 100 + plates.indexOf(s)
                in stars -> 200 + stars.indexOf(s)
                in laps -> 300 + laps.indexOf(s)
                in towers -> 400 + towers.indexOf(s)
                else -> -1
            }
        }.toIntArray()
    }.toTypedArray()
    private val gateNeeds = gates.map { needs(it.ch!!) }
    private val bridgeNeeds = bridges.map { needs(it.ch) }
    private val seaNeeds = seas.map { needs(it.ch) }
    private val seaButtons = seaNeeds.map { n -> n.flatMap { it.toList() }.filter { it in buttons.indices }.toIntArray() }
    /** Once these gates and bridges have been passed, timed source i stays on. */
    private val opens: List<Pair<LongArray, Boolean>> = timed.map { t ->
        var a = 0L; var b = 0L; var never = false
        for ((i, x) in gates.withIndex()) if (t in x.ch!!.sources) { a = a or (1L shl i); if (x.not) never = true }
        for ((i, x) in bridges.withIndex()) if (t in x.ch.sources) b = b or (1L shl i)
        if (seas.any { t in it.ch.sources }) never = true
        Pair(longArrayOf(a, b), never)
    }
    private val hold = IntArray(timed.size) { ceil(timed[it].hold * clock).toInt() }

    // the stones' ways, from every sling in every direction: cells of the map one after the other
    private class Flight(val cell: IntArray, val gate: IntArray, val hit: IntArray, val king: IntArray, /** the map's cells */ val over: IntArray)
    private val flights = Array(slings.size * 4) { i ->
        val s = slings[i / 4]; val d = i % 4
        val cs = ArrayList<Int>(); val gs = ArrayList<Int>(); val hs = ArrayList<Int>(); val ks = ArrayList<Int>(); val ms = ArrayList<Int>()
        var x = s.x; var y = s.y
        for (n in 0 until 120) {
            x += dx(d); y += dy(d)
            if (!g.map.inside(x, y)) break
            val t = targets.indexOfFirst { it.has(x, y) }
            val k = towers.indexOfFirst { x in it.x0..it.x1 && y in it.y0..it.y1 }
            val solid = g.map.at(x, y) == SOLID
            if (solid && t < 0 && k < 0) break
            ms.add(y * w + x); cs.add(at(x, y)); gs.add(gates.indexOfFirst { it.has(x, y) }); hs.add(if (t < 0) -1 else if (targets[t].rope && !solid) 100 + t else t); ks.add(k)
            if (solid) break
            portals.firstOrNull { it.x == x && it.y == y }?.let { x = it.other.x; y = it.other.y }
        }
        Flight(cs.toIntArray(), gs.toIntArray(), hs.toIntArray(), ks.toIntArray(), ms.toIntArray())
    }

    // rows and columns where the spear of a Saul who pops up rings a gong: cell c, going in direction d
    private val lures = IntArray(cells.size * 4) { i ->
        if (!lure || targets.isEmpty() || towers.isNotEmpty()) return@IntArray -1
        val c = i / 4; val d = i % 4
        if ((g.attacks.lastOrNull { it.has(x(c), y(c)) }?.rate ?: 0.0) <= 0) return@IntArray -1
        targets.indexOfFirst { t ->
            fun sees(e: Int): Boolean {
                var x = x(c); var y = y(c)
                for (n in 0 until 32) {
                    x += dx(e); y += dy(e)
                    if (t.has(x, y)) return true
                    if (g.map.at(x, y) == SOLID) return false
                }
                return false
            }
            sees(d) || sees((d + 2) % 4)
        }
    }
    private val lured = lures.any { it >= 0 }

    // what the king on his wall hits, by where he stands on it: the gong, how many cells away, and the cells before it
    private class Line(val target: Int, val len: Int, val cells: IntArray, val gates: IntArray)
    private val lines: List<Array<Line>> = towers.map { t -> Array(t.along + 1) { k ->
        var x = if (dx(t.dir) != 0) t.x0 else t.x0 + k; var y = if (dx(t.dir) != 0) t.y0 + k else t.y0
        val cs = ArrayList<Int>(); val gs = ArrayList<Int>()
        var hit = -1; var n = 0
        while (n < 60) {
            x += dx(t.dir); y += dy(t.dir); n++
            hit = targets.indexOfFirst { it.has(x, y) }
            if (hit >= 0 || g.map.at(x, y) == SOLID) break
            cs.add(at(x, y)); gs.add(gates.indexOfFirst { it.has(x, y) })
        }
        Line(hit, n, cs.toIntArray(), gs.toIntArray())
    } }
    private val idle = BooleanArray(towers.size) { i -> lines[i].all { it.target < 0 } }      // his spears ring nothing
    private fun line(t: Tower, c: Int): Int = (if (dx(t.dir) != 0) y(c) - t.y0 else x(c) - t.x0).coerceIn(0, t.along)
    private fun arena(t: Tower, c: Int) = x(c) in t.ax0..t.ax1 && y(c) in t.ay0..t.ay1
    /** In state [q] nothing runs down any more, and he is out of the king's sight. */
    fun calm(q: IntArray) = timed.indices.none { q[T0 + it] > 0 } && towers.none { arena(it, q[POS]) }
    /** The king on his wall hits something that runs down. */
    val rung: Boolean get() = idle.any { !it }

    // how far it is home for a sheep: over the ground, not through gates nor onto plates; it can swim
    private val homes = sheep.map { s ->
        val f = IntArray(cells.size) { 9999 }
        val q = ArrayDeque<Int>()
        val h = at(s.homeX, s.homeY); f[h] = 0; q.addLast(h)
        while (q.isNotEmpty()) {
            val c = q.removeFirst()
            for (d in 0..3) {
                val n = nb[4 * c + d]
                if (n < 0 || f[n] < 9999 || g.map.at(x(n), y(n)) != FLOOR || gateOf[n] >= 0 || plateOf[n] >= 0) continue
                f[n] = f[c] + 1; q.addLast(n)
            }
        }
        f
    }

    // -------------------------------------------------------------- the fields

    private val names = ArrayList<String>()
    private val bits = ArrayList<Int>()
    private fun field(name: String, n: Int): Int { names.add(name); bits.add(n); return names.size - 1 }
    private val cellBits = 32 - Integer.numberOfLeadingZeros(cells.size + 1)
    val POS = field("cell", cellBits)
    val DIR = field("dir", 2)
    private val GATES = field("gates", gates.size)
    private val BRIDGES = field("bridges", bridges.size)
    private val T0 = names.size.also { for (t in timed) field("timed", if (t.hold == 0) 1 else 32 - Integer.numberOfLeadingZeros((t.hold * clock).toInt() / JourneyGame.STEP + 2)) }
    private val O0 = names.size.also { for (b in bridges) field("out", 6) }
    private val S0 = names.size.also { for (s in sheep) field("sheep", cellBits) }
    private val A0 = names.size.also { for (s in sheep) field("alone", if (homing) 5 else 0) }
    private val J0 = names.size.also { for (s in twins) field("twin", cellBits) }
    private val G0 = names.size.also { for (s in slings) field("sling", 5) }
    private val SUN = if (suns.isEmpty()) -1 else field("sun", 7)
    private val L0 = names.size.also { for (l in laps) { field("wind", 6); field("laps", 4) } }
    private val W0 = names.size.also { for (s in seas) field("sea", 8) }
    private val R0 = names.size.also { for (s in stars) field("star", 7) }
    private val F0 = names.size.also { for (s in slings) field("stone", 8) }          // 1 + direction + 4 * steps it has flown
    private val K0 = names.size.also { for (t in towers) { field("down", 4); field("line", 6); field("throw", 5) } }
    private val STRAIGHT = if (lured) field("straight", 3) else -1
    private val P0 = names.size.also { for (p in plates) field("plate", 32 - Integer.numberOfLeadingZeros(maxOf(1, tail))) }
    val size = names.size
    /** The first field of that name. */
    fun names(what: String) = names.indexOf(what)
    /** Longs that one packed state takes. */
    val words: Int
    private val shiftAt = IntArray(size)
    private val wordAt = IntArray(size)

    init {
        var word = 0; var bit = 0
        for (i in 0 until size) {
            if (bit + bits[i] > 63) { word++; bit = 0 }
            wordAt[i] = word; shiftAt[i] = bit
            bit += bits[i]
        }
        words = word + 1
    }

    fun pack(s: IntArray, o: LongArray, at: Int) {
        for (i in 0 until words) o[at + i] = 0
        for (i in 0 until size) o[at + wordAt[i]] = o[at + wordAt[i]] or (s[i].toLong() shl shiftAt[i])
    }

    fun unpack(o: LongArray, at: Int, s: IntArray) {
        for (i in 0 until size) s[i] = ((o[at + wordAt[i]] ushr shiftAt[i]) and ((1L shl bits[i]) - 1)).toInt()
    }

    // --------------------------------------------------------------- the rules

    private fun lit(k: Int, s: IntArray): Boolean = when {
        k < 0 -> false
        k < 100 -> s[T0 + k] > 0 || settled(k, s)
        k < 200 -> plateOn(k - 100, s)
        k < 300 -> s[R0 + k - 200] > 0
        k < 400 -> s[L0 + 2 * (k - 300) + 1] >= laps[k - 300].need
        else -> s[K0 + 3 * (k - 400)] == FELLED
    }

    private fun settled(k: Int, s: IntArray): Boolean {
        val (m, never) = opens[k]
        if (never || m[0] == 0L && m[1] == 0L) return false
        return (s[GATES].toLong() and m[0]) == m[0] && (s[BRIDGES].toLong() and m[1]) == m[1]
    }

    private fun plateOn(i: Int, s: IntArray): Boolean {
        if (plateOf[s[POS]] == i || s[P0 + i] > 0) return true
        for (k in sheep.indices) if (plateOf[s[S0 + k]] == i) return true
        for (k in twins.indices) if (plateOf[s[J0 + k]] == i) return true
        return false
    }

    private fun on(need: Array<IntArray>, s: IntArray): Boolean {
        for (one in need) { var any = false; for (k in one) if (lit(k, s)) { any = true; break }; if (!any) return false }
        return need.isNotEmpty()
    }

    fun gateOpen(i: Int, s: IntArray): Boolean = if (gates[i].not) !on(gateNeeds[i], s) else (s[GATES] shr i and 1) == 1 || on(gateNeeds[i], s)

    /** The cell can be walked on in this state (sheep and Jonathan aside). */
    fun open(c: Int, s: IntArray): Boolean {
        if (shut[c]) return false
        gateOf[c].let { if (it >= 0 && !gateOpen(it, s)) return false }
        bridgeOf[c].let { if (it >= 0 && s[O0 + it] < 4 * rowOf[c] + 3) return false }
        seaOf[c].let { if (it >= 0) {
            val t = s[W0 + it] - 1
            if (t < 0) return false
            val k = seas[it].k[cells[c]]!!; val ticks = t * JourneyGame.STEP
            if (k > ticks / 12.0 || k < (ticks - seas[it].holdTicks) / seas[it].closeTicks.toDouble()) return false
        } }
        return true
    }

    private fun sheepAt(c: Int, s: IntArray): Int { for (k in sheep.indices) if (s[S0 + k] == c) return k; return -1 }
    /** A stone that flies in direction [d] ends in cell [c]: there is a shield. */
    private fun shieldAt(c: Int, d: Int, s: IntArray): Boolean {
        for (k in twins.indices) {
            val r = twins[k].shield; val t = s[J0 + k]
            if (r < 0 || t >= cells.size) continue
            if (if (dx(d) != 0) x(c) == x(t) && abs(y(c) - y(t)) <= r else y(c) == y(t) && abs(x(c) - x(t)) <= r) return true
        }
        return false
    }
    private fun twinAt(c: Int, s: IntArray): Int { for (k in twins.indices) if (s[J0 + k] == c) return k; return -1 }

    private fun steps(ticks: Int): Int = ceil(ticks / JourneyGame.STEP.toDouble()).toInt()

    /** He leans on something soft, a sheep that can't be pushed on or the closed sea: he stays where he is, and time goes by. */
    private fun lean(s: IntArray, d: Int, o: IntArray): Boolean {
        if (d == (s[DIR] + 2) % 4) return false
        System.arraycopy(s, 0, o, 0, size)
        o[DIR] = d
        if (STRAIGHT >= 0) o[STRAIGHT] = 0
        pass(o)
        return true
    }

    /** One move from state [s] in direction [d], into [o]. False: there is no such move. */
    fun step(s: IntArray, d: Int, o: IntArray): Boolean {
        val from = s[POS]
        val n = nb[4 * from + d]
        if (n >= 0 && seaOf[n] >= 0 && !open(n, s)) return lean(s, d, o)
        if (n < 0 || !open(n, s) || twinAt(n, s) >= 0) return false
        System.arraycopy(s, 0, o, 0, size)
        val wool = sheepAt(n, s)
        if (wool >= 0) {
            val b = nb[4 * n + d]
            if (b < 0 || !open(b, s) || gateOf[b] >= 0 || bridgeOf[b] >= 0 || portalOf[b] >= 0 || sheepAt(b, s) >= 0 || twinAt(b, s) >= 0) return rests && lean(s, d, o)
            o[S0 + wool] = b
            o[A0 + wool] = 0
        }
        o[POS] = n; o[DIR] = d
        if (STRAIGHT >= 0) o[STRAIGHT] = if (d == s[DIR]) min(7, s[STRAIGHT] + 1) else 1
        gateOf[n].let { if (it >= 0 && !gates[it].not) o[GATES] = o[GATES] or (1 shl it) }
        bridgeOf[n].let { if (it >= 0) o[BRIDGES] = o[BRIDGES] or (1 shl it) }
        // his tail leaves the plates
        for (i in plates.indices) o[P0 + i] = if (plateOf[from] == i) tail else maxOf(0, s[P0 + i] - 1)
        pass(o)
        // what lies in the cell (he came over its edge half a step ago)
        buttonOf[n].let { if (it >= 0) press(it, o, JourneyGame.STEP / 2) }
        slingOf[n].let { if (it >= 0 && s[G0 + it] <= 1) { o[G0 + it] = steps(JourneyGame.RELOAD - JourneyGame.STEP / 2); o[F0 + it] = 1 + d; fly(it, 0, 3, o) } }
        sunOf[n].let { if (it >= 0) o[SUN] = min(127, steps(suns[it].hold - JourneyGame.STEP / 2)) }
        starOf[n].let { if (it >= 0 && o[R0 + it] < 127) o[R0 + it] = steps(JourneyGame.STAR_HOLD - JourneyGame.STEP / 2) }
        if (stars.isNotEmpty() && stars.indices.all { o[R0 + it] > 0 }) for (i in stars.indices) o[R0 + i] = 127
        for ((i, l) in laps.withIndex()) wind(i, l, from, n, o)
        portalOf[n].let { if (it >= 0) { o[POS] = it; pass(o); if (STRAIGHT >= 0) o[STRAIGHT] = 0 } }
        // Jonathan does the same, now that the step is done
        for (k in twins.indices) {
            if (o[J0 + k] >= cells.size) continue
            if (twins[k].room?.leaves(x(n), y(n), d) == true) o[J0 + k] = at(twins[k].homeX, twins[k].homeY)
            if (twins[k].glass && twins[k].room?.enters(x(n), y(n), d) == true) at(twins[k].startX(x(n)), twins[k].startY(y(n))).let { if (it >= 0) o[J0 + k] = it }
            if (twins[k].room?.copies(x(n), y(n), d) == false) continue
            val t = nb[4 * o[J0 + k] + twins[k].way(d)]
            if (t < 0 || !open(t, o) || portalOf[t] >= 0 || sheepAt(t, o) >= 0) continue
            o[J0 + k] = t
            buttonOf[t].let { if (it >= 0) press(it, o, 0) }
            sunOf[t].let { if (it >= 0) o[SUN] = min(127, steps(suns[it].hold)) }
        }
        return true
    }

    /** Time goes by: one step. */
    private fun pass(o: IntArray) {
        val still = SUN >= 0 && o[SUN] > 0
        if (still) o[SUN]--
        else {
            for (i in timed.indices) if (timed[i].hold > 0 && o[T0 + i] > 0) o[T0 + i]--
            for (i in stars.indices) if (o[R0 + i] in 1..126) o[R0 + i]--
            for (i in seas.indices) if (o[W0 + i] > 0) {
                val out = seaOf[o[POS]] != i && (o[W0 + i] - 1) * JourneyGame.STEP > seas[i].holdTicks
                o[W0 + i] = min(255, o[W0 + i] + if (out) 3 else 1)
                val past = (o[W0 + i] - 1) * JourneyGame.STEP - seas[i].holdTicks
                if (past > (seas[i].len + 1) * seas[i].closeTicks) {
                    o[W0 + i] = 0
                    for (k in seaButtons[i]) if (buttonOf[o[POS]] != k) o[T0 + k] = 0
                }
            }
            for (i in towers.indices) king(i, o)
        }
        for (i in slings.indices) if (o[G0 + i] > 0) o[G0 + i]--
        for (i in slings.indices) if (o[F0 + i] > 0) {
            val p = (o[F0 + i] - 1) / 4
            o[F0 + i] += 4
            fly(i, 3 + 4 * p, 7 + 4 * p, o)
        }
        for (i in bridges.indices) o[O0 + i] = if ((o[BRIDGES] shr i and 1) == 1) 4 * bridges[i].len else if (on(bridgeNeeds[i], o)) min(4 * bridges[i].len, o[O0 + i] + 9) else maxOf(0, o[O0 + i] - 9)
        for (i in sheep.indices) trot(i, o)
        for (i in seas.indices) if (o[W0 + i] == 0) {
            if (on(seaNeeds[i], o)) o[W0 + i] = 1
            else for (k in seaButtons[i]) if (timed[k].hold == 0 && buttonOf[o[POS]] != k) o[T0 + k] = 0
        }
    }

    /** A sheep left alone waits, then walks home. */
    private fun trot(i: Int, o: IntArray) {
        val c = o[S0 + i]
        val far = homes[i][c]
        if (!homing || far == 0 || plateOf[c] >= 0 || abs(x(o[POS]) - x(c)) + abs(y(o[POS]) - y(c)) < 4) { o[A0 + i] = 0; return }
        if (++o[A0 + i] < sheep[i].patience / JourneyGame.STEP) return
        o[A0 + i] -= Sheep.TROT / JourneyGame.STEP
        for (d in 0..3) {
            val n = nb[4 * c + d]
            if (n < 0 || homes[i][n] >= far || !open(n, o) && seaOf[n] < 0 || n == o[POS] || sheepAt(n, o) >= 0 || twinAt(n, o) >= 0) continue
            o[S0 + i] = n
            return
        }
    }

    /** The king on his wall: he waits, aims where David is, throws, and what hangs in the line of the spear rings when it gets there. */
    private fun king(i: Int, o: IntArray) {
        val t = towers[i]; val k = K0 + 3 * i
        if (o[k] > 0) { if (t.ch == null) o[k]--; if (t.ch == null || o[k] == FELLED) return }
        if (idle[i]) return
        if (o[k + 1] == 0) {
            if (!arena(t, o[POS])) return
            if (o[k + 2] > 0) { o[k + 2]--; return }
            val a = line(t, o[POS])
            o[k + 1] = 1 + a
            o[k + 2] = min(31, steps(AIMED + lines[i][a].len * JourneyGame.SPEAR))
            return
        }
        if (--o[k + 2] > 0) return
        val l = lines[i][o[k + 1] - 1]
        o[k + 1] = 0; o[k + 2] = 3
        if (l.target < 0 || l.cells.any { it >= 0 && sheepAt(it, o) >= 0 } || l.gates.any { it >= 0 && !gateOpen(it, o) }) return
        ring(l.target, o)
    }

    /** Button (or gong) [i] goes on; that was [ago] ticks ago. */
    private fun press(i: Int, o: IntArray, ago: Int) {
        o[T0 + i] = if (timed[i].hold == 0) 1 else maxOf(o[T0 + i], steps(hold[i] - ago))
        for (k in bridges.indices) if (o[O0 + k] == 0 && on(bridgeNeeds[k], o)) o[O0 + k] = ago / 4
        for (k in seas.indices) if (o[W0 + k] == 0 && on(seaNeeds[k], o)) o[W0 + k] = 1
        // trodden on once more while the sea is parted: its time runs anew
        else if (o[W0 + k] > 0 && i in seaButtons[k]) o[W0 + k] = min(o[W0 + k], 1 + (12 * seas[k].len + ago) / JourneyGame.STEP)
    }

    private fun ring(target: Int, o: IntArray) = press(buttons.size + target, o, 0)

    /** The stone from sling [i] flies on, from its cell [a] to the one before [b]: four cells a step. */
    private fun fly(i: Int, a: Int, b: Int, o: IntArray) {
        val d = (o[F0 + i] - 1) % 4
        val f = flights[4 * i + d]
        for (n in a until b) {
            if (n >= f.cell.size || f.cell[n] >= 0 && shieldAt(f.cell[n], d, o)) { o[F0 + i] = 0; return }
            val king = f.king[n]
            if (king >= 0 && (if (towers[king].ch != null) o[K0 + 3 * king] != FELLED else o[K0 + 3 * king] == 0) && (abs(line(towers[king], at(slings[i].x, slings[i].y)) - line(towers[king], o[POS])) <= 2)) {
                o[K0 + 3 * king] = if (towers[king].ch == null) min(14, Tower.DOWN / JourneyGame.STEP) else if (o[K0 + 3 * king] + 1 >= towers[king].hits) FELLED else o[K0 + 3 * king] + 1
                if (o[K0 + 3 * king] == FELLED) for (k in twins.indices) if (twins[k].shield >= 0) o[J0 + k] = cells.size         // he runs for his life
                o[K0 + 3 * king + 1] = 0; o[K0 + 3 * king + 2] = 3
                o[F0 + i] = 0; return
            }
            val gate = f.gate[n]
            if (gate >= 0 && !gateOpen(gate, o) || f.cell[n] >= 0 && sheepAt(f.cell[n], o) >= 0) { o[F0 + i] = 0; return }
            val h = f.hit[n]
            if (h < 0) continue
            ring(h % 100, o)
            if (h < 100) { o[F0 + i] = 0; return }
        }
    }

    private fun angle(l: Laps, c: Int) = atan2(y(c) - l.y, x(c) - l.x)

    private fun wind(i: Int, l: Laps, a: Int, b: Int, o: IntArray) {
        if (l.line >= 0) {
            // (the field holds the way in which he crossed the line last, + 1)
            val way = l.crosses(x(a), y(a), x(b), y(b))
            if (way != 0) { if (way == o[L0 + 2 * i] - 1) o[L0 + 2 * i + 1] = min(l.need, o[L0 + 2 * i + 1] + 1); o[L0 + 2 * i] = way + 1 }
            return
        }
        // whole turns are counted when he crosses the ray to the right of the block; that is 32 + n
        val p = angle(l, a); val q = angle(l, b)
        if (abs(p - q) > PI) o[L0 + 2 * i] = (o[L0 + 2 * i] + if (q < p) 1 else -1).coerceIn(1, 63)
        val start = angle(l, at(g.rooms.lastOrNull { it.has(l.x0, l.y0) }?.px ?: g.startX, g.rooms.lastOrNull { it.has(l.x0, l.y0) }?.py ?: g.startY).let { if (it < 0) 0 else it })
        val turns = abs(o[L0 + 2 * i] - 32 + (q - start) / (2 * PI))
        val n = (turns + 0.02).toInt()
        if (n > o[L0 + 2 * i + 1]) o[L0 + 2 * i + 1] = min(n, l.need)
    }

    /** Saul throws along his row or column, and what he hits is the gong. True if that can happen here. */
    fun lureHit(s: IntArray, o: IntArray): Boolean {
        if (STRAIGHT < 0 || s[STRAIGHT] < 6) return false
        val t = lures[4 * s[POS] + s[DIR]]
        if (t < 0 || s[T0 + buttons.size + t] > 0 && targets[t].hold == 0) return false
        System.arraycopy(s, 0, o, 0, size)
        ring(t, o)
        o[STRAIGHT] = 0
        return true
    }

    // --------------------------------------------------------------- beginnings

    private fun entered(l: Laps): Int = g.rooms.lastOrNull { it.has(l.x0, l.y0) }.let { l.before(it?.px ?: g.startX, it?.py ?: g.startY) }

    /** Everything as it is at first, with him in cell (x, y) going [d]. */
    fun fresh(x: Int, y: Int, d: Int): IntArray {
        val s = IntArray(size)
        s[POS] = at(x, y); s[DIR] = d
        for ((i, a) in sheep.withIndex()) s[S0 + i] = at(a.homeX, a.homeY)
        for ((i, a) in twins.withIndex()) s[J0 + i] = at(a.homeX, a.homeY)
        for ((i, l) in laps.withIndex()) s[L0 + 2 * i] = if (l.line >= 0) entered(l) + 1 else 32
        return s
    }

    /** As it is in the game right now; [ticks]: until he is in the middle of the cell that he is coming to, (x, y). */
    fun now(x: Int, y: Int, d: Int, ticks: Int): IntArray? {
        val s = IntArray(size)
        s[POS] = at(x, y); s[DIR] = d
        if (s[POS] < 0) return null
        for ((i, a) in sheep.withIndex()) { s[S0 + i] = at(a.x, a.y); if (s[S0 + i] < 0) return null }
        for ((i, a) in twins.withIndex()) s[J0 + i] = if (a.gone) cells.size else at(a.x, a.y)
        for ((i, a) in gates.withIndex()) if (a.latched) s[GATES] = s[GATES] or (1 shl i)
        for ((i, a) in bridges.withIndex()) { if (a.latched) s[BRIDGES] = s[BRIDGES] or (1 shl i); s[O0 + i] = min(4 * a.len, (a.out * 4).toInt()) }
        for ((i, a) in timed.withIndex()) if (a.on) s[T0 + i] = if (a.hold == 0) 1 else steps(maxOf(0, g.holdOf(a) - (g.now - a.onAt) - ticks))
        for ((i, a) in slings.withIndex()) s[G0 + i] = steps(maxOf(0, a.empty - ticks))
        if (homing) for ((i, a) in sheep.withIndex()) s[A0 + i] = min(31, a.alone / JourneyGame.STEP).let { if (it < 25) it else 22 + (it - 25) % 3 }
        for ((i, a) in slings.withIndex()) if (a.usedAt >= 0) for (d in 0..3) {
            // a stone of its is still on its way?
            val at = (g.now - a.usedAt + ticks - JourneyGame.STEP / 2) / JourneyGame.STEP
            val way = flights[4 * i + d].over
            if (at in 0..60 && way.size > 3 + 4 * at && g.stones.any { q -> q.d == d && (q.y * w + q.x).let { c -> (maxOf(0, 4 * at - 4)..minOf(way.size - 1, 4 * at + 6)).any { way[it] == c } || at == 0 && q.x == a.x && q.y == a.y } }) s[F0 + i] = 1 + d + 4 * at
        }
        for ((i, t) in towers.withIndex()) {
            s[K0 + 3 * i] = if (t.on) FELLED else if (t.ch != null) t.hit else min(14, steps(maxOf(0, t.downUntil - g.now - ticks)))
            val a = t.saul
            if (a != null && !a.thrown) {
                val k = (if (dx(t.dir) != 0) a.lane.sy - t.y0 else a.lane.sx - t.x0).coerceIn(0, t.along)
                s[K0 + 3 * i + 1] = 1 + k
                s[K0 + 3 * i + 2] = min(31, maxOf(1, steps(a.born + a.aim + JourneyGame.THROW - g.now - ticks + lines[i][k].len * JourneyGame.SPEAR)))
            } else {
                val f = g.spears.firstOrNull { q -> !q.done && q.lane.d == t.dir && q.lane.sx in t.x0..t.x1 && q.lane.sy in t.y0..t.y1 && !q.struck }
                if (f != null) {
                    val k = (if (dx(t.dir) != 0) f.lane.sy - t.y0 else f.lane.sx - t.x0).coerceIn(0, t.along)
                    s[K0 + 3 * i + 1] = 1 + k
                    s[K0 + 3 * i + 2] = maxOf(1, steps(f.born - g.now - ticks + lines[i][k].len * JourneyGame.SPEAR))
                } else s[K0 + 3 * i + 2] = min(31, steps(maxOf(0, t.wait - ticks)))
            }
        }
        if (SUN >= 0) s[SUN] = min(127, steps(maxOf(0, g.sunUntil - g.now - ticks)))
        for ((i, a) in seas.withIndex()) s[W0 + i] = if (a.t < 0) 0 else 1 + (a.t + ticks) / JourneyGame.STEP
        for ((i, a) in stars.withIndex()) s[R0 + i] = if (!a.on) 0 else if (a.ch.on) 127 else steps(maxOf(0, JourneyGame.STAR_HOLD - (g.now - a.onAt) - ticks))
        for ((i, a) in laps.withIndex()) {
            s[L0 + 2 * i + 1] = a.done
            if (a.line >= 0) { s[L0 + 2 * i] = (if (a.last != 0) a.last else entered(a)) + 1; continue }
            val r = g.rooms.lastOrNull { it.has(a.x0, a.y0) }
            val start = angle(a, at(r?.px ?: g.startX, r?.py ?: g.startY).let { if (it < 0) 0 else it })
            s[L0 + 2 * i] = (32 + kotlin.math.round(a.turns - (angle(a, s[POS]) - start) / (2 * PI)).toInt()).coerceIn(1, 63)
        }
        // Jonathan has yet to make the step that is under way
        if (ticks > 0) for (k in twins.indices) if (s[J0 + k] < cells.size) {
            if (twins[k].room?.leaves(g.ox, g.oy, d) == true) s[J0 + k] = at(twins[k].homeX, twins[k].homeY)
            if (twins[k].glass && twins[k].room?.enters(g.ox, g.oy, d) == true) at(twins[k].startX(g.ox), twins[k].startY(g.oy)).let { if (it >= 0) s[J0 + k] = it }
            if (twins[k].room?.copies(g.ox, g.oy, d) == false) continue
            val t = nb[4 * s[J0 + k] + twins[k].way(d)]
            if (t < 0 || !open(t, s) || portalOf[t] >= 0 || sheepAt(t, s) >= 0) continue
            s[J0 + k] = t
            buttonOf[t].let { if (it >= 0) press(it, s, 0) }
            sunOf[t].let { if (it >= 0) s[SUN] = min(127, steps(suns[it].hold)) }
        }
        for ((i, a) in plates.withIndex()) each(a).map { g.noteOn(it % w, it / w) }.filter { it >= 0 }.minOrNull()?.let { s[P0 + i] = min((1 shl bits[P0 + i]) - 1, maxOf(0, g.notes - it - 1)) }
        return s
    }

    /** What has changed from [a] to [b], in words. */
    fun tell(a: IntArray, b: IntArray): List<String> {
        val out = ArrayList<String>()
        for ((i, t) in timed.withIndex()) if (b[T0 + i] > a[T0 + i]) out.add((if (t is Button) "button " else "gong or rope ") + t.ch.name + (if (t.hold > 0) " (%.1f s)".format(t.hold / 200.0) else ""))
        for ((i, x) in gates.withIndex()) if ((b[GATES] shr i and 1) > (a[GATES] shr i and 1)) out.add("through gate ${x.ch!!.name}" + spare(gateNeeds[i], a))
        for ((i, x) in bridges.withIndex()) if ((b[BRIDGES] shr i and 1) > (a[BRIDGES] shr i and 1)) out.add("onto bridge ${x.ch.name}" + spare(bridgeNeeds[i], a))
        for (i in sheep.indices) if (b[S0 + i] != a[S0 + i]) out.add(if (b[POS] == a[S0 + i]) "pushes the sheep to ${name(b[S0 + i])}" else "(the sheep trots to ${name(b[S0 + i])})")
        for ((i, p) in plates.withIndex()) if (plateOn(i, b) && !plateOn(i, a) && plateOf[b[POS]] != i) out.add("plate ${p.ch.name} is held")
        for (i in slings.indices) if (b[G0 + i] > a[G0 + i]) out.add("sling, " + "URDL"[b[DIR]])
        if (SUN >= 0 && b[SUN] > a[SUN]) out.add("the sun stands still")
        for (i in towers.indices) if (b[K0 + 3 * i] > a[K0 + 3 * i]) out.add(if (b[K0 + 3 * i] == FELLED) "Goliath falls" else if (towers[i].ch != null) "Goliath is hit" else "the king is knocked out")
        for (i in laps.indices) if (b[L0 + 2 * i + 1] > a[L0 + 2 * i + 1]) out.add("${b[L0 + 2 * i + 1]} times around")
        for (i in stars.indices) if (b[R0 + i] > a[R0 + i]) out.add("star ${i + 1}")
        for (i in seas.indices) if (b[W0 + i] > 0 && a[W0 + i] == 0) out.add("the sea parts")
        val n = nb[4 * a[POS] + b[DIR]]
        if (n >= 0 && portalOf[n] >= 0 && b[POS] == portalOf[n]) out.add("through the portal to ${name(b[POS])}")
        return out
    }

    private fun spare(need: Array<IntArray>, s: IntArray): String {
        val t = need.flatMap { it.toList() }.filter { it in timed.indices && timed[it].hold > 0 && !settled(it, s) }.minOfOrNull { s[T0 + it] } ?: return ""
        return " with %.1f s to spare".format(t * JourneyGame.STEP / 200.0)
    }

    /** Where state [b] (of the game) is another than [a] (which was foretold), in words; "" if it is the same. */
    fun differs(a: IntArray, b: IntArray): String {
        val out = ArrayList<String>()
        for (i in 0 until size) if (a[i] != b[i]) {
            val n = names[i]
            when (n) {
                "timed", "sling", "sun", "star", "sea" -> if (kotlin.math.abs(a[i] - b[i]) > (if (n == "sea") 3 else 1) && !(n == "timed" && settled(i - T0, a) || n == "timed" && settled(i - T0, b))) out.add("$n ${i - names.indexOf(n)}: ${a[i]} foretold, ${b[i]} in the game")
                "out" -> if (kotlin.math.abs(a[i] - b[i]) > 10) out.add("bridge ${i - O0}: ${a[i]} foretold, ${b[i]} in the game")
                "stone", "straight", "plate", "alone", "down", "line", "throw" -> {}
                "wind" -> if (b[i + 1] < laps[(i - L0) / 2].need && kotlin.math.abs(a[i] - b[i]) > 1) out.add("$n: ${a[i]} foretold, ${b[i]} in the game")
                // one that trots home may set off a step sooner or later
                "sheep" -> if (abs(x(a[i]) - x(b[i])) + abs(y(a[i]) - y(b[i])) > 1) out.add("$n ${name(a[i])} foretold, ${name(b[i])} in the game")
                "cell", "twin" -> out.add("$n ${if (a[i] < cells.size) name(a[i]) else "none"} foretold, ${if (b[i] < cells.size) name(b[i]) else "none"} in the game")
                else -> out.add("$n: ${a[i]} foretold, ${b[i]} in the game")
            }
        }
        return out.joinToString(", ")
    }

    /** Room coordinates of a cell, or the zone's. */
    fun name(c: Int): String {
        val x = x(c); val y = y(c)
        val r = g.rooms.firstOrNull { it.has(x, y) } ?: return where(g.map, x, y)
        return "${x - r.x0},${y - r.y0}"
    }

    private companion object {
        const val AIMED = 150        // the king: from taking aim to the throw, ticks
        const val FELLED = 15        // Goliath, once hit, does not get up
    }

    /** Some sheep's home is a plate: then its way back is a part of the riddle. */
    val clock: Boolean get() = sheep.any { a -> plates.any { it.has(a.homeX, a.homeY) } }

    fun twinCell(k: Int, s: IntArray) = s[J0 + k]
    fun sheepCell(k: Int, s: IntArray) = s[S0 + k]
}

/** All states that have been seen, with the way back to the first one. */
class Seen(private val words: Int, start: Int = 1 shl 16) {
    var n = 0; private set
    private var keys = LongArray(start * words)
    var parent = IntArray(start); private set
    var move = ByteArray(start); private set
    private var table = IntArray(start * 2) { -1 }

    private fun hash(a: LongArray, at: Int): Int {
        var h = 1469598103934665603L
        for (i in 0 until words) { h = h xor a[at + i]; h *= 1099511628211L; h = h xor (h ushr 29) }
        return (h xor (h ushr 32)).toInt()
    }

    /** Adds a state; false if it was there. */
    fun add(k: LongArray, from: Int, m: Int): Boolean {
        var i = hash(k, 0) and (table.size - 1)
        while (table[i] >= 0) {
            val e = table[i] * words
            var same = true
            for (j in 0 until words) if (keys[e + j] != k[j]) { same = false; break }
            if (same) return false
            i = (i + 1) and (table.size - 1)
        }
        if (n == parent.size) {
            keys = keys.copyOf(keys.size * 2); parent = parent.copyOf(n * 2); move = move.copyOf(n * 2)
            table = IntArray(table.size * 2) { -1 }
            for (e in 0 until n) {
                var t = hash(keys, e * words) and (table.size - 1)
                while (table[t] >= 0) t = (t + 1) and (table.size - 1)
                table[t] = e
            }
            i = hash(k, 0) and (table.size - 1)
            while (table[i] >= 0) i = (i + 1) and (table.size - 1)
        }
        System.arraycopy(k, 0, keys, n * words, words)
        parent[n] = from; move[n] = m.toByte()
        table[i] = n++
        return true
    }

    fun load(b: Board, i: Int, s: IntArray) = b.unpack(keys, i * words, s)
}

/** A way through a board: its states, one after the other. [seen]: how many had to be looked at. */
class Solution(val states: List<IntArray>, val moves: List<Int>, val seen: Int, val full: Boolean)

/** For rooms with some sheep, whose states are too many to see them all: how far a state is from having every plate held
 *  and him at his goal, roughly. A search that follows it finds a way, though not the shortest. */
class Sense(private val b: Board, goals: List<Int>) {
    private val n = b.cells.size
    private fun from(cs: List<Int>): IntArray {
        val f = IntArray(n) { 500 }
        val q = ArrayDeque<Int>()
        for (c in cs) { f[c] = 0; q.addLast(c) }
        while (q.isNotEmpty()) { val c = q.removeFirst(); for (d in 0..3) { val m = b.nb[4 * c + d]; if (m >= 0 && f[m] == 500) { f[m] = f[c] + 1; q.addLast(m) } } }
        return f
    }
    private val all = Array(n) { from(listOf(it)) }
    private val plate = b.plates.map { p -> from((0 until n).filter { p.has(b.x(it), b.y(it)) }) }
    private val goal = from(goals)

    fun rank(s: IntArray): Int {
        val he = s[b.POS]
        val used = HashSet<Int>()
        var r = 0
        for (f in plate) {
            if (b.sheep.indices.any { f[b.sheepCell(it, s)] == 0 }) continue
            var best = 400; var with = -1
            for (k in b.sheep.indices) {
                if (k in used || plate.any { it[b.sheepCell(k, s)] == 0 }) continue
                val c = b.sheepCell(k, s)
                // behind the sheep, as seen from the plate
                for (d in 0..3) {
                    val to = b.nb[4 * c + d]; val back = b.nb[4 * c + (d + 2) % 4]
                    if (to < 0 || back < 0 || f[to] >= f[c]) continue
                    val v = 3 * f[c] + all[back][he]
                    if (v < best) { best = v; with = k }
                }
            }
            if (with >= 0) used.add(with)
            r += 60 + best
        }
        return if (r > 0) r else goal[he]
    }
}

/** The shortest way from [start] to where [goal] is true; null if there is none (or none was found among [most] states).
 *  [bad]: he must not be in cell c at step j (from 1 on). [sense]: follow that, instead of looking at all states. */
fun search(b: Board, start: IntArray, most: Int = 6_000_000, bad: ((Int, Int) -> Boolean)? = null, sense: Sense? = null, goal: (IntArray) -> Boolean): Solution? {
    val seen = Seen(b.words)
    val key = LongArray(b.words)
    b.pack(start, key, 0)
    seen.add(key, -1, 0)
    if (goal(start)) return Solution(listOf(start), emptyList(), 1, true)
    val s = IntArray(b.size); val o = IntArray(b.size)
    var head = 0; var level = 0; var end = 1
    // with a sense: the states by their rank, the best first; steps[i]: how far from the start
    val ranks = if (sense != null) java.util.PriorityQueue<Long>() else null
    var steps = IntArray(if (sense != null) 1 shl 16 else 0)
    ranks?.add(0L)
    while (if (ranks != null) ranks.isNotEmpty() else head < seen.n) {
        if (ranks != null) { head = (ranks.poll() and 0xFFFFFFFFL).toInt(); level = steps[head] }
        else if (head == end) { level++; end = seen.n }
        seen.load(b, head, s)
        val d0 = s[b.DIR]
        var any = false
        for (turn in 0..4) {
            val m: Int
            if (turn < 3) { m = (d0 + intArrayOf(0, 1, 3)[turn]) % 4; if (!b.step(s, m, o)) continue; any = true }
            else if (turn == 3) { if (any) continue; m = (d0 + 2) % 4; if (!b.step(s, m, o)) continue }       // the end of a blind lane: on the spot
            else { m = 4; if (!b.lureHit(s, o)) continue }
            if (bad != null && level < 16 && bad(level + 1, o[b.POS])) continue
            b.pack(o, key, 0)
            if (!seen.add(key, head, m)) continue
            if (ranks != null) {
                if (seen.n > steps.size) steps = steps.copyOf(steps.size * 2)
                steps[seen.n - 1] = level + 1
                ranks.add(((level + 1) + 2L * sense!!.rank(o) shl 32) or (seen.n - 1).toLong())
            }
            if (goal(o)) {
                val way = ArrayList<IntArray>(); val moves = ArrayList<Int>()
                var i = seen.n - 1
                while (i >= 0) {
                    way.add(IntArray(b.size).also { seen.load(b, i, it) })
                    if (seen.parent[i] >= 0) moves.add(seen.move[i].toInt())
                    i = seen.parent[i]
                }
                return Solution(way.reversed(), moves.reversed(), seen.n, true)
            }
        }
        if (ranks == null) head++
        if (seen.n > most) return Solution(emptyList(), emptyList(), seen.n, false)
    }
    return null
}
