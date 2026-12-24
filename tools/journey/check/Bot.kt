package com.davidsnake.game.journey.check

import com.davidsnake.game.journey.*
import java.util.Random

/**
 * A stand-in for a player: walks the "way" points of the zone files, picks
 * up harps that lie near, and dodges what it has seen long enough. It has a
 * reaction time and misses its moment to turn as a person does, so its hits
 * and falls say something about how hard a place is.
 *
 *     way x y         be there
 *     stay x y ch     be there until the channel is on: in line with a gong
 *                     to be hit it walks up and down that line
 *     push D n        walk n cells in direction D, against a sheep
 *
 * When something it means to pass has shut again (a countdown ran out, its
 * tail left the plate), it goes back to what opens it.
 */
class Bot(val g: JourneyGame, seed: Long, val reaction: Int, val spread: Double, val greedy: Int = 6) {

    class Way(val kind: String, val x: Int, val y: Int, val arg: String, val zone: Zone, val line: String)

    private val rnd = Random(seed)
    val way = g.map.specs.filter { it.kind in KINDS }.map { s ->
        when (s.kind) {
            "way" -> Way("way", s.cx(0), s.cy(1), "", s.zone, s.args.joinToString(" "))
            "stay" -> Way("stay", s.cx(0), s.cy(1), s.args[2], s.zone, s.args.joinToString(" "))
            else -> Way("push", s.int(1), 0, s.args[0], s.zone, s.args.joinToString(" "))
        }
    }
    var step = 0
    var stepSince = 0
    val log = ArrayList<String>()

    private val w = g.map.w
    private val h = g.map.h
    /** A wall is nothing to rest at. */
    private val hard = g.how.word("wall") != Settings.STOP
    private var field = IntArray(0)
    private var fieldFor = -1
    private var fieldSheep = 0

    // the turn it means to make next
    private var turnCell = -1
    private var turnDir = -1
    private var turnAt = 0
    private var lastCell = -1
    private var thinkAt = 0
    private var cellSince = 0

    /** Steps to (tx, ty) from everywhere; closed gates count as open, sheep don't. */
    private fun fieldTo(tx: Int, ty: Int): IntArray {
        val sh = g.sheep.sumOf { (it.x * 31 + it.y) * 7 }
        val id = ty * w + tx
        if (id == fieldFor && sh == fieldSheep) return field
        val d = IntArray(w * h) { 99999 }
        val q = ArrayDeque<Int>()
        d[id] = 0; q.addLast(id)
        while (q.isNotEmpty()) {
            val c = q.removeFirst()
            val cx = c % w; val cy = c / w
            fun see(nx: Int, ny: Int) {
                if (!g.isPath(nx, ny) || g.sheep.any { it.x == nx && it.y == ny }) return
                val n = ny * w + nx
                if (d[n] > d[c] + 1) { d[n] = d[c] + 1; q.addLast(n) }
            }
            for (k in 0..3) see(cx + dx(k), cy + dy(k))
            for (p in g.portals) if (p.x == cx && p.y == cy) see(p.other.x, p.other.y)
        }
        field = d; fieldFor = id; fieldSheep = sh
        return d
    }

    private fun target(): Pair<Int, Int>? {
        g.harpRoom?.let { r ->
            val a = g.harps.firstOrNull { !it.taken && it.x in r.x0..r.x1 && it.y in r.y0..r.y1 }
            if (a != null) return Pair(a.x, a.y)
            if (step == 0) return null
        }
        val here = if (step < way.size) way[step] else return Pair(g.crownX, g.crownY)
        if (here.kind == "push") {
            val d = "URDL".indexOf(here.arg)
            return Pair(g.ox + dx(d), g.oy + dy(d))
        }
        val goal = Pair(here.x, here.y)
        if (here.kind == "stay") {
            val a = g.targets.firstOrNull { it.ch === g.channelOf(here.zone, here.arg) && !it.on } ?: return goal
            val d = when {
                a.x == here.x && a.x == g.ox -> if (a.y < g.oy) UP else DOWN
                a.y == here.y && a.y == g.oy -> if (a.x > g.ox) RIGHT else LEFT
                else -> return goal
            }
            var x = g.ox; var y = g.oy
            while (g.open(x + dx(d), y + dy(d))) { x += dx(d); y += dy(d) }
            if (!hard) return Pair(x, y)
            // up and down his line: to its end, and back
            var bx = g.ox; var by = g.oy
            while (g.open(bx - dx(d), by - dy(d))) { bx -= dx(d); by -= dy(d) }
            val near = Pair(x, y); val far = Pair(bx, by)
            if (lineEnd != near && lineEnd != far) lineEnd = near
            if (kotlin.math.abs(g.ox - lineEnd!!.first) + kotlin.math.abs(g.oy - lineEnd!!.second) <= 1) lineEnd = if (lineEnd == near) far else near
            return lineEnd!!
        }
        if (greedy > 0 && here.kind == "way" && g.timed.none { it.runs }) {
            val f = fieldTo(here.x, here.y).let { it[g.oy * w + g.ox] }
            val near = g.harps.filter { !it.taken && kotlin.math.abs(it.x - g.ox) + kotlin.math.abs(it.y - g.oy) <= greedy }
                .minByOrNull { kotlin.math.abs(it.x - g.ox) + kotlin.math.abs(it.y - g.oy) }
            if (near != null) {
                val dist = kotlin.math.abs(near.x - g.ox) + kotlin.math.abs(near.y - g.oy)
                val to = fieldTo(near.x, near.y)
                if (to[g.oy * w + g.ox] <= dist + 2 && to[here.y * w + here.x] + dist <= f + 6) return Pair(near.x, near.y)
            }
        }
        return goal
    }

    private var lineEnd: Pair<Int, Int>? = null

    /** The first way point after the last lamp or post that comes before way point [n]. */
    private fun postBefore(n: Int): Int {
        var first = 0; var at = 0
        for (s in g.map.specs) {
            if (at > n) break
            if (s.kind == "lamp" || s.kind == "post") first = at
            if (s.kind in KINDS) at++
        }
        return first
    }

    /** What opens the way to (tx, ty) has run out: the step to go back to, or -1 if nothing is in the way. */
    private fun shutOut(tx: Int, ty: Int): Int {
        // along the shortest way there: what is the first thing that is shut?
        val f = fieldTo(tx, ty)
        var x = g.ox; var y = g.oy
        var shut: Channel? = null
        while (shut == null && f[y * w + x] in 1..99998) {
            val here = f[y * w + x]
            val next = ((0..3).map { Pair(x + dx(it), y + dy(it)) } + g.portals.filter { it.x == x && it.y == y }.map { Pair(it.other.x, it.other.y) })
                .firstOrNull { (a, b) -> g.map.inside(a, b) && f[b * w + a] < here } ?: return -1
            x = next.first; y = next.second
            val gate = g.gateOn(x, y); val bridge = g.bridgeOn(x, y); val sea = g.seaOn(x, y)
            // open, or about to be
            if (g.open(x, y) || gate?.target == true || bridge != null && (bridge.latched || bridge.ch.on) || sea != null && sea.t >= 0 && sea.k[y * w + x]!! > sea.closedTo()) continue
            shut = gate?.ch ?: bridge?.ch ?: sea?.ch ?: return -1
        }
        if (shut == null) return -1
        fun opens(i: Int) = way[i].let { p -> when (p.kind) {
            "stay" -> g.channelOf(p.zone, p.arg) === shut
            "way" -> g.buttons.any { it.x == p.x && it.y == p.y && it.ch === shut } || g.plates.any { it.x == p.x && it.y == p.y && it.ch === shut }
            else -> false
        } }
        // the first of the points that open it, and if none is known, all from the last post on
        val last = (minOf(step, way.size) - 1 downTo 0).firstOrNull { opens(it) } ?: return postBefore(step).let { if (it < step) it else -1 }
        // (his tail was too short to hold a plate: the harps on the way to it come first)
        if (g.plates.any { it.x == way[last].x && it.y == way[last].y }) return postBefore(last)
        return (maxOf(0, last - 6)..last).first { opens(it) }
    }

    /** The way it would take from here: for each cell to come its (cell, heading out of it). */
    private fun route(tx: Int, ty: Int, sincePush: Boolean): List<IntArray> {
        val f = fieldTo(tx, ty)
        val lanes = ArrayList<Lane>(); val at = ArrayList<Int>()
        for (s in g.spears) if (!s.done && g.now - s.born + 0 >= 0) { lanes.add(s.lane); at.add(s.born - g.now) }
        for (s in g.sauls) if (!s.thrown && g.now - s.born > reaction) {
            lanes.add(s.lane); at.add(s.born + s.aim + JourneyGame.THROW - g.now)
        }
        // time 0: he has just come into the cell (the border), so the next border is a STEP away
        val inCell = g.sinceBorder
        class Node(val x: Int, val y: Int, val d: Int, val cost: Double, val from: Node?, val alive: Int)
        var now = listOf(Node(g.ox, g.oy, g.dir, 0.0, null, 0))
        var best: Node = now[0]
        var bestScore = 1e18
        val steps = 18
        fun blocked(x: Int, y: Int, d: Int) = g.sheep.any { it.x == x && it.y == y } && run {
            val nx = x + dx(d); val ny = y + dy(d)
            !g.open(nx, ny) || g.gateOn(nx, ny) != null || g.sheep.any { it.x == nx && it.y == ny } || g.noteOn(nx, ny) >= 0
        }
        val boxed = (0..3).none { g.open(g.ox + dx(it), g.oy + dy(it)) && g.noteOn(g.ox + dx(it), g.oy + dy(it)) < 0 && !blocked(g.ox + dx(it), g.oy + dy(it), it) }
        // nobody stands before a wall for long: then rather over his own notes
        val tired = g.now - cellSince > 800 && !(step < way.size && way[step].kind == "stay")
        // the end of a lane one cell wide: there he can turn on the spot
        val blind = boxed && (0..2).none { val d = (g.dir + intArrayOf(0, 1, 3)[it]) % 4; g.open(g.ox + dx(d), g.oy + dy(d)) && !blocked(g.ox + dx(d), g.oy + dy(d), d) }
        for (j in 1..steps) {
            val t0 = j * JourneyGame.STEP - inCell
            val next = HashMap<Int, Node>()
            for (n in now) for (turn in 0..3) {
                val d = when (turn) { 0 -> n.d; 1 -> (n.d + 1) % 4; 2 -> (n.d + 3) % 4; else -> (n.d + 2) % 4 }
                if (turn == 3 && g.notes > 0 && !(j == 1 && blind)) continue
                var nx = n.x + dx(d); var ny = n.y + dy(d)
                var stand = 0.0
                val sheep = g.sheep.any { it.x == nx && it.y == ny }
                if (!g.open(nx, ny) || sheep && !(sincePush && j == 1)) {
                    if (turn != 0 || tired && j == 1) continue
                    nx = n.x; ny = n.y; stand = if (hard && !sheep) 7.0 else 0.6
                } else {
                    val note = g.noteOn(nx, ny)
                    if (note >= 0 && note + j < g.notes) {
                        // over his own notes: straight on, or when there is nowhere else; it costs them
                        if (turn != 0 && !(j == 1 && boxed)) continue
                        stand = 5.0
                    }
                }
                var hit = false
                for (i in lanes.indices) {
                    val la = lanes[i]
                    val k = if (dx(la.d) != 0) { if (ny != la.sy) continue; (nx - la.sx) * dx(la.d) }
                            else { if (nx != la.sx) continue; (ny - la.sy) * dy(la.d) }
                    if (k < 1 || k > la.len) continue
                    val a = at[i] + k * JourneyGame.SPEAR
                    if (a + 12 > t0 && a - 12 < t0 + JourneyGame.STEP) { hit = true; break }
                }
                if (hit) continue
                val cost = n.cost + stand + (if (turn == 0) 0.0 else 0.15)
                val key = (ny * w + nx) * 4 + d
                val o = next[key]
                if (o == null || o.cost > cost) next[key] = Node(nx, ny, d, cost, n, j)
            }
            if (next.isEmpty()) break
            now = next.values.toList()
            for (n in now) {
                val s = f[n.y * w + n.x] + n.cost + j * 0.35 - n.alive * 1000.0
                if (s < bestScore) { bestScore = s; best = n }
            }
            // there, or at a portal that leads on from here
            val there = now.filter { n -> n.x == tx && n.y == ty || g.portals.any { p ->
                p.x == n.x && p.y == n.y && f[p.other.y * w + p.other.x] < f[n.y * w + n.x] && f[n.y * w + n.x] < f[g.oy * w + g.ox] } }
            if (there.isNotEmpty()) { best = there.minByOrNull { it.cost }!!; break }
        }
        val out = ArrayList<IntArray>()
        var n: Node? = best
        while (n != null && n.from != null) { out.add(intArrayOf(n.from!!.x, n.from!!.y, n.d)); n = n.from }
        out.reverse()
        return out
    }

    fun act() {
        if (g.state == JourneyGame.State.WAIT) {
            if (g.upAt < 0) { if (g.now > 60) turn(if (g.startDir == UP) RIGHT else UP) } else if (g.now - g.upAt > 60) turn(g.dir)
            return
        }
        if (g.state != JourneyGame.State.PLAY) { turnCell = -1; lastCell = -1; return }
        // where it is on its way
        while (step < way.size) {
            val p = way[step]
            val done = when (p.kind) {
                "way" -> g.ox == p.x && g.oy == p.y
                "stay" -> g.channelOf(p.zone, p.arg).on
                else -> pushed >= p.x
            }
            if (!done) break
            step++; stepSince = g.now; pushed = 0
            if (step > far) { far = step; again = 0 }
        }
        // shut out: back to what opens it
        if (g.now % 100 == 0 && step < way.size && way[step].kind != "push" && g.timed.none { it.runs }) {
            val i = shutOut(way[step].x, way[step].y)
            if (i >= 0) { step = i; stepSince = g.now; pushed = 0; back++ }
        }
        // nothing moves for half a minute (too few notes, say): the round from the last post once more
        if (g.now - stepSince > 6000 && again < 5) { step = postBefore(minOf(step, way.size - 1)); stepSince = g.now; pushed = 0; again++ }
        val here = g.oy * w + g.ox
        if (turnCell >= 0 && g.now >= turnAt) {
            turn(turnDir)
            turnCell = -1
            thinkAt = g.now + 4
        }
        if (here == lastCell && g.now < thinkAt) return
        if (here != lastCell && lastCell >= 0 && step < way.size && way[step].kind == "push" && g.dir == "URDL".indexOf(way[step].arg)) pushed++
        thinkAt = g.now + 12
        val fresh = here != lastCell
        if (fresh) cellSince = g.now
        lastCell = here
        val t = target() ?: return
        val r = route(t.first, t.second, step < way.size && way[step].kind == "push")
        var d = g.dir
        for ((i, c) in r.withIndex()) {
            if (c[2] != d) {
                val cell = c[1] * w + c[0]
                if (turnCell == cell && turnDir == c[2]) return
                if (i > 2) return
                // the moment he passes the middle of that cell, more or less
                val mid = i * JourneyGame.STEP + JourneyGame.STEP / 2 - g.sinceBorder
                turnCell = cell; turnDir = c[2]
                turnAt = g.now + maxOf(0, (mid + rnd.nextGaussian() * spread).toInt())
                if (!fresh && i == 0) turnAt = g.now + minOf(8, maxOf(0, mid))
                return
            }
            d = c[2]
        }
        turnCell = -1
    }

    private var pushed = 0
    private var far = 0
    private var again = 0
    /** How often it had to go back because something had shut again. */
    var back = 0; private set

    /** Goes on from this lamp: the way points before it are done. A lamp
     *  belongs before the first way point that follows it in the zone file's
     *  order, which is told by the order of the "lamp" and "way" lines. */
    fun from(l: Lamp) {
        step = way.size
        var lamps = -1
        var n = 0
        for (s in g.map.specs) {
            if (s.kind == "lamp" || s.kind == "post") lamps++
            if (s.kind in KINDS) { if (lamps >= l.order && step == way.size) step = n; n++ }
        }
        pushed = 0
        stepSince = g.now
    }

    /** Goes on from where he is: from the last lamp or post on the way to this cell. */
    fun fromHere() {
        val at = g.goalAt(g.ox, g.oy)
        from(g.lamps.filter { g.goalAt(it.x, it.y) >= at }.minByOrNull { g.goalAt(it.x, it.y) } ?: return)
    }

    fun press(d: Int) = turn(d)

    private fun turn(d: Int) {
        log.add("""{"k":"turn","n":${g.now},"d":$d,"by":"bot"}""")
        g.turn(d)
    }

    companion object { val KINDS = setOf("way", "stay", "push") }
}
