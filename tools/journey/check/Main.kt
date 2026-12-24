package com.davidsnake.game.journey.check

import com.davidsnake.game.journey.*
import java.io.File
import kotlin.math.abs
import kotlin.math.max
import kotlin.math.min

/** Checks of the journey's zones, run by tools/journey/check.sh:
 *
 *    rules                     the game's rules, on small worlds of their own
 *    map [v=1]                 the zones' things stand where they can (v=1: and how tight the countdowns are)
 *    walk [at=N] [until=N] [seeds=N] [seed=N] [react=MS] [spread=MS] [notes=N] [fuzz=S] [log=FILE]
 *                              the bot plays it (from lamp N, until lamp N): where it is hit, falls, gets stuck.
 *                              fuzz: it first runs about wildly for S seconds, to find dead ends.
 *                              Lamps are counted with the posts, from 0.
 *                              log: writes the run down, for film.js. trace=1: tells where the bot is heading
 *    camera                    how the view moves and what it shows on the way
 *    slides [all=1] [...]      every slide of the standing view: does it come at a bad moment? ([slidesCheck])
 *
 *  All take zones=a,b,... (else those of zones.txt), and set=camera=2,wall=1,...
 *  for other settings than the usual ones ([Settings]).
 */
fun main(args: Array<String>) {
    if (args[1] == "rules") { if (!rulesCheck()) System.exit(1); return }
    val dir = File(args[0])
    val opt = args.drop(2).mapNotNull { a -> a.indexOf('=').let { if (it > 0) a.substring(0, it) to a.substring(it + 1) else null } }.toMap()
    val zones = (opt["zones"]?.split(',') ?: File(dir, "zones.txt").readText().split(Regex("\\s+")).filter { it.isNotEmpty() })
    val files = zones.map { File(dir, "$it.txt").readText() }
    val ok = when (args[1]) {
        "map" -> mapCheck(files, "v" in opt)
        "walk" -> walk(files, opt)
        "camera" -> cameraCheck(files, opt)
        "slides" -> slidesCheck(files, opt)
        else -> { println("map | walk | camera | slides"); false }
    }
    if (!ok) System.exit(1)
}

fun game(files: List<String>, seed: Int, opt: Map<String, String> = emptyMap()): JourneyGame {
    val aspect = opt["aspect"]?.toDouble() ?: 2.2224
    return JourneyGame(JourneyMap.load(files), seed, JourneySession.VIEW_H * aspect, JourneySession.VIEW_H).also { g ->
        opt["set"]?.let { g.set(Settings.of(it)) }
    }
}

fun where(m: JourneyMap, x: Int, y: Int): String = m.zoneAt(x).let { "${it.name} ${x - it.x0},$y" }

// ------------------------------------------------------------------ the map

fun mapCheck(files: List<String>, verbose: Boolean = false): Boolean {
    val g = game(files, 1)
    val m = g.map
    val bad = ArrayList<String>()
    fun floor(x: Int, y: Int, what: String) { if (m.at(x, y) != FLOOR) bad.add("$what not on the path at ${where(m, x, y)}") }
    for (b in g.buttons) floor(b.x, b.y, "button ${b.ch.name}")
    for (b in g.plates) floor(b.x, b.y, "plate ${b.ch.name}")
    for (b in g.sheep) floor(b.x, b.y, "sheep")
    for (s in m.specs) if (s.kind == "sheep" && s.opts["plate"] != "-" && g.sheep.first { it.homeX == s.cx(0) && it.homeY == s.cy(1) }.let { b -> g.plates.none { it.x == b.plateX && it.y == b.plateY } })
        bad.add("a sheep without a plate at ${where(m, s.cx(0), s.cy(1))} (plate=x,y, or plate=- if it is only in the way)")
    // out of a portal he goes on the way he went in: not over an edge
    for (p in g.portals) for (d in 0..3) if (g.isPath(p.x - dx(d), p.y - dy(d)) && !g.isPath(p.other.x + dx(d), p.other.y + dy(d)))
        bad.add("whoever goes into the ${p.color} portal at ${where(m, p.x, p.y)} by ${"URDL"[d]} comes out before an edge")
    for (b in g.lamps) floor(b.x, b.y, "lamp ${b.order}")
    for (b in g.stars) floor(b.x, b.y, "star")
    for (b in g.portals) floor(b.x, b.y, "portal ${b.color}")
    for (b in g.harps) floor(b.x, b.y, "harp")
    for (b in g.gates) for (y in b.y0..b.y1) for (x in b.x0..b.x1) floor(x, y, "gate ${b.ch?.name ?: "sockets"}")
    for (b in g.gates) {
        // it must close the whole width of the path
        val ends = if (b.vertical) listOf(b.x0 to b.y0 - 1, b.x0 to b.y1 + 1) else listOf(b.x0 - 1 to b.y0, b.x1 + 1 to b.y0)
        for ((x, y) in ends) if (g.isPath(x, y)) bad.add("a way around gate ${b.ch?.name ?: "sockets"} at ${where(m, x, y)}")
    }
    for (b in g.bridges) for (y in b.y0..b.y1) for (x in b.x0..b.x1) if (m.at(x, y) != GAP) bad.add("bridge ${b.ch.name} not over a gap at ${where(m, x, y)}")
    for ((n, c) in g.channels) if (c.sources.isEmpty()) bad.add("nothing drives $n")
    for ((n, c) in g.channels) if (g.gates.none { it.ch === c } && g.bridges.none { it.ch === c } && g.seas.none { it.ch === c }) bad.add("$n moves nothing")
    for (c in g.channels.values) if (c.color !in Scene.COLORS) bad.add("no colour ${c.color}")
    for (l in g.lamps) if (g.goalAt(l.x, l.y) < 0) bad.add("no way on from lamp ${l.order} at ${where(m, l.x, l.y)}")
    for (l in g.lamps) if (!g.open(l.x + dx(l.dir), l.y + dy(l.dir)) && g.gateOn(l.x + dx(l.dir), l.y + dy(l.dir)) == null) bad.add("lamp ${l.order} faces a wall")
    // every path cell belongs to the way
    var lost = 0
    for (y in 0 until m.h) for (x in 0 until m.w) if (g.isPath(x, y) && g.goalAt(x, y) < 0) { if (lost++ < 5) bad.add("cut off: ${where(m, x, y)}") }
    for (w in m.specs.filter { it.kind in Bot.KINDS && it.kind != "push" }) floor(w.cx(0), w.cy(1), "way point")
    // the countdowns: how long, and what the shortest way from the button through what it opens takes
    for (b in g.timed) if (b.hold > 0) {
        val dist = HashMap<Int, Int>()
        val q = ArrayDeque<Int>()
        // a gong's from where he makes Saul hit it
        val from = if (b is Button) listOf(b.y * m.w + b.x)
            else m.specs.filter { it.kind == "stay" && it.zone === m.zoneAt(b.x) && it.args[2] == b.ch.name }.map { it.cy(1) * m.w + it.cx(0) }
        for (i in from) { q.addLast(i); dist[i] = 0 }
        // through all that it opens, one after the other
        val left = HashSet<Any>(g.gates.filter { it.ch === b.ch } + g.bridges.filter { it.ch === b.ch })
        var far = -1
        while (q.isNotEmpty() && left.isNotEmpty()) {
            val c = q.removeFirst(); val x = c % m.w; val y = c / m.w
            for (o in listOf(g.gateOn(x, y), g.bridgeOn(x, y))) if (o != null && left.remove(o)) far = dist[c]!!
            val next = (0..3).map { Pair(x + dx(it), y + dy(it)) } + g.portals.filter { it.x == x && it.y == y }.map { Pair(it.other.x, it.other.y) }
            for ((nx, ny) in next) if (g.isPath(nx, ny) && ny * m.w + nx !in dist) { dist[ny * m.w + nx] = dist[c]!! + 1; q.addLast(ny * m.w + nx) }
        }
        val need = far * JourneyGame.STEP / 200.0
        if (verbose) println("  countdown ${m.zoneAt(b.x).name}/${b.ch.name} at ${b.x - m.zoneAt(b.x).x0},${b.y}: %.1f s, the shortest way takes %.1f s".format(b.hold / 200.0, need))
        if (far < 0 || left.isNotEmpty()) bad.add("the countdown of ${b.ch.name} leads nowhere") else if (need * 1.15 > b.hold / 200.0) bad.add("nobody makes the countdown of ${b.ch.name}: %.1f s for %.1f s of way".format(b.hold / 200.0, need))
    }
    // blind ends one cell wide: whoever turns in there by mistake loses his notes (what lies there, and a sheep in it, make it one's own choice)
    val used = (g.buttons.map { Pair(it.x, it.y) } + g.plates.map { Pair(it.x, it.y) } + g.portals.map { Pair(it.x, it.y) } + g.sheep.map { Pair(it.homeX, it.homeY) }).toSet()
    for (y in 0 until m.h) for (x in 0 until m.w) if (g.isPath(x, y) && (0..3).count { g.isPath(x + dx(it), y + dy(it)) } == 1 && Pair(x, y) !in used && x != g.crownX)
        println("  a blind end at ${where(m, x, y)}")
    println("${m.w} x ${m.h}, ${m.zones.joinToString { "${it.name} ${it.w}" }}; way ${g.goalAt(g.startX, g.startY)} cells; " +
        "${g.lamps.count { !it.post }} lamps, ${g.lamps.count { it.post }} posts, ${g.harps.size} harps, ${g.buttons.size} buttons, ${g.gates.size} gates")
    bad.forEach { println("BAD  $it") }
    return bad.isEmpty()
}

// ---------------------------------------------------------------- the bot

class Result(val seed: Int, val ok: Boolean, val ticks: Int, val hits: List<Pair<Int, Int>>, val falls: List<Pair<Int, Int>>,
             val stuckAt: String, val notes: Int, val lamps: List<Pair<Int, Int>>, val turns: Int, val bumps: List<Pair<Int, Int>>,
             /** what ran out before he had passed: the button's channel */ val late: List<String>)

fun play(files: List<String>, seed: Int, opt: Map<String, String>): Result {
    val g = game(files, seed, opt)
    val at = opt["at"]?.toInt() ?: -1
    g.begin(at, opt["notes"]?.toInt() ?: -1)
    // as this player: he sees a spear coming after 320 ms, and his turns scatter by 85 ms
    val bot = Bot(g, seed * 7919L, (opt["react"]?.toInt() ?: 320) / JourneyGame.TICK_MS, (opt["spread"]?.toDouble() ?: 85.0) / JourneyGame.TICK_MS)
    if (at >= 0) bot.from(g.lamps[at])
    val hits = ArrayList<Pair<Int, Int>>(); val falls = ArrayList<Pair<Int, Int>>(); val lamps = ArrayList<Pair<Int, Int>>()
    val bumps = ArrayList<Pair<Int, Int>>(); val late = ArrayList<String>()
    var stuck = ""
    var turns = 0
    val wild = (opt["fuzz"]?.toDouble() ?: 0.0) * 200
    if (wild > 0) {
        val r = java.util.Random(seed * 31L + 7)
        var next = 60
        while (g.now < wild) {
            if (g.now >= next) { bot.press(r.nextInt(4)); next = g.now + 20 + r.nextInt(220) }
            g.tick()
            g.events.clear()
        }
        bot.fromHere()
        bot.stepSince = g.now
    }
    val limit = (opt["limit"]?.toInt() ?: 900) * 200
    val until = opt["until"]?.toInt() ?: 9999
    var told = -1
    while (g.state != JourneyGame.State.WON && g.now < limit) {
        bot.act()
        if ("trace" in opt && bot.step != told) {
            told = bot.step
            println("%7.1f s at %s, %d notes -> %d: %s".format(g.now / 200.0, where(g.map, g.ox, g.oy), g.notes, told, bot.way.getOrNull(told)?.let { "${it.zone.name} ${it.kind} ${it.line}" } ?: "the crown"))
        }
        g.tick()
        for (e in g.events) when (e.kind) {
            "hurt" -> hits.add(Pair(g.ox, g.oy))
            "fall", "swept" -> falls.add(Pair(g.ox, g.oy))
            "bump" -> bumps.add(Pair(g.ox, g.oy))
            "buttonUp" -> late.add("${g.map.zoneAt(g.ox).name}/${e.tag}")
            "turn" -> turns++
        }
        g.events.clear()
        if (g.state == JourneyGame.State.PLAY) for (l in g.lamps)
            if (abs(l.x - g.ox) <= 2 && abs(l.y - g.oy) <= 2 && lamps.none { it.first == l.order }) lamps.add(Pair(l.order, g.now))
        if (lamps.any { it.first >= until }) break
        if (g.now - bot.stepSince > 18000 && g.now > 18000) {
            val w = bot.way.getOrNull(bot.step)
            stuck = "stuck at ${where(g.map, g.ox, g.oy)} on the way to ${w?.zone?.name} ${w?.kind} ${w?.line} (${bot.step})"
            break
        }
    }
    val ok = g.state == JourneyGame.State.WON || lamps.any { it.first >= until }
    if (!ok && stuck == "") stuck = "out of time at ${where(g.map, g.ox, g.oy)}, way point ${bot.step}: ${bot.way.getOrNull(bot.step)?.line}"
    opt["log"]?.let { f ->
        File(if (opt["seeds"] == null || opt["seeds"] == "1") f else "$f.$seed").writeText(
            """{"k":"run","v":1,"app":"bot","wall":"","seed":$seed,"view":[${g.viewW},${g.viewH}],"at":$at,"notes":${opt["notes"] ?: -1},"zones":"${JourneyMap.sum(files)}","set":"${g.how}"}""" + "\n" +
                bot.log.joinToString("\n") + "\n" + """{"k":"end","n":${g.now}}""" + "\n")
    }
    return Result(seed, ok, g.playTicks, hits, falls, stuck, g.notes, lamps, turns, bumps, late)
}

fun walk(files: List<String>, opt: Map<String, String>): Boolean {
    val n = opt["seeds"]?.toInt() ?: 1
    val first = opt["seed"]?.toInt() ?: 1
    val rs = (first until first + n).toList().parallelStream().map { play(files, it, opt) }.toList()
    val m = JourneyMap.load(files)
    for (r in rs) if (!r.ok || n <= 8) println("seed ${r.seed}: ${if (r.ok) "done" else "FAILED"} in ${r.ticks / 200} s, " +
        "${r.hits.size} hits, ${r.bumps.size} bumps, ${r.falls.size} falls, ${r.turns} turns, ${r.notes} notes at the end ${r.stuckAt}")
    val ok = rs.count { it.ok }
    println("$ok of $n done; median ${rs.map { it.ticks / 200 }.sorted()[n / 2]} s; per run: " +
        "%.1f hits, %.1f bumps, %.1f falls".format(rs.sumOf { it.hits.size } / n.toDouble(), rs.sumOf { it.bumps.size } / n.toDouble(), rs.sumOf { it.falls.size } / n.toDouble()))
    // where it hurts, by 12 x 12 blocks
    val spots = HashMap<String, IntArray>()
    for (r in rs) for ((i, l) in listOf(r.hits, r.bumps, r.falls).withIndex()) for ((x, y) in l) spots.getOrPut(block(m, x, y)) { IntArray(3) }[i]++
    for ((k, v) in spots.entries.sortedByDescending { it.value[0] + it.value[1] + 2 * it.value[2] }.take(14))
        println("  %-22s %.2f hits, %.2f bumps, %.2f falls a run".format(k, v[0] / n.toDouble(), v[1] / n.toDouble(), v[2] / n.toDouble()))
    // and the very cells where more than one run in fourteen runs into a wall
    val walls = rs.flatMap { it.bumps }.groupingBy { it }.eachCount().entries.filter { it.value * 14 > n && it.value > 1 }.sortedByDescending { it.value }
    if (walls.isNotEmpty()) println("  walls, a run: " + walls.take(12).joinToString { (c, k) -> "%s %.2f".format(where(m, c.first, c.second), k / n.toDouble()) })
    val late = rs.flatMap { it.late }.groupingBy { it }.eachCount()
    if (late.isNotEmpty()) println("  countdowns that ran out, a run: " + late.entries.sortedByDescending { it.value }.joinToString { "%s %.2f".format(it.key, it.value / n.toDouble()) })
    // how long from lamp to lamp
    val by = HashMap<Int, ArrayList<Int>>()
    for (r in rs) for (i in 1 until r.lamps.size) if (r.lamps[i].first == r.lamps[i - 1].first + 1)
        by.getOrPut(r.lamps[i].first) { ArrayList() }.add(r.lamps[i].second - r.lamps[i - 1].second)
    if (by.isNotEmpty()) println("  seconds from the lamp or post before (and what the slowest tenth takes): " +
        by.keys.sorted().joinToString { k -> by[k]!!.sorted().let { "$k: ${it[it.size / 2] / 200} (${it[it.size * 9 / 10] / 200})" } })
    return ok == n
}

private fun block(m: JourneyMap, x: Int, y: Int) = m.zoneAt(x).let { "${it.name} ${(x - it.x0) / 12 * 12}-${(x - it.x0) / 12 * 12 + 11},${y / 12 * 12}-${y / 12 * 12 + 11}" }

// -------------------------------------------------------------- the camera

fun cameraCheck(files: List<String>, opt: Map<String, String>): Boolean {
    val g = game(files, 3, opt)
    val bot = Bot(g, 5, 60, 8.0)
    g.begin(opt["at"]?.toInt() ?: -1)
    var topV = 0.0; var topA = 0.0; var worst = ""
    var pvx = 0.0; var pvy = 0.0
    val xs = ArrayList<Double>(); val ys = ArrayList<Double>(); val vs = ArrayList<Double>()
    var off = 0
    val ahead = ArrayList<Int>()
    var hurt = ""
    var fast = 0; var fastFrom = ""
    val rushes = ArrayList<Pair<Int, String>>()
    val rests = ArrayList<Int>(); val slides = ArrayList<Double>(); val short = ArrayList<String>()
    var stood = 0; var fromX = 0.0; var fromY = 0.0
    val unseen = LinkedHashSet<String>(); val soon = ArrayList<Pair<Int, Channel>>()
    while (g.state != JourneyGame.State.WON && g.now < 200 * 900) {
        bot.act(); g.tick()
        val up = g.events.any { it.kind == "up" }
        val c = g.camera
        // whoever steps on a button should see what it opens
        for (e in g.events) if (e.kind == "button") soon.add(Pair(g.now + 100, g.channels["${g.map.zoneAt(e.x.toInt()).name}/${e.tag}"]!!))
        for ((_, ch) in soon.filter { it.first == g.now }) {
            fun out(x0: Int, y0: Int, x1: Int, y1: Int) = !c.holds((x0 + x1) / 2.0, (y0 + y1) / 2.0)
            if (g.gates.any { it.ch === ch && !it.latched && out(it.x0, it.y0, it.x1, it.y1) } || g.bridges.any { it.ch === ch && !it.latched && out(it.x0, it.y0, it.x1, it.y1) })
                unseen.add("${where(g.map, g.ox, g.oy)} ${ch.name}")
        }
        g.events.clear()
        val vx = (c.x - c.prevX) * 200; val vy = (c.y - c.prevY) * 200
        if (!up && g.now > 5) {
            val v = kotlin.math.hypot(vx, vy); val a = kotlin.math.hypot(vx - pvx, vy - pvy) * 200
            vs.add(v)
            if (v > topV) { topV = v; worst = where(g.map, g.ox, g.oy) }
            if (v > 7) { if (fast++ == 0) fastFrom = where(g.map, g.ox, g.oy) }
            else { if (fast > 100) rushes.add(Pair(fast, "$fastFrom to ${where(g.map, g.ox, g.oy)}")); fast = 0 }
            topA = max(topA, a)
        }
        if (vx == 0.0 && vy == 0.0) { if (stood++ == 0 && g.now > 1) { slides.add(kotlin.math.hypot(c.x - fromX, c.y - fromY)) } }
        else {
            if (stood > 0) { rests.add(stood); if (stood < 120) short.add(where(g.map, g.ox, g.oy) + " %.1f".format(stood / 200.0)); fromX = c.prevX; fromY = c.prevY }
            stood = 0
        }
        pvx = vx; pvy = vy
        val sx = (g.headX - c.left(1.0)) / g.viewW; val sy = (g.headY - c.top(1.0)) / g.viewH
        xs.add(sx); ys.add(sy)
        if (sx < 0.06 || sx > 0.72 || sy < 0.1 || sy > 0.9) { off++; hurt = where(g.map, g.ox, g.oy) }
        if (g.now % 36 == 0) {
            // how many cells of the way ahead are in view
            var x = g.ox; var y = g.oy; var n = 0
            while (n < 30) {
                val k = (0..3).firstOrNull { g.goalAt(x + dx(it), y + dy(it)) in 0 until g.goalAt(x, y) } ?: break
                x += dx(k); y += dy(k)
                if (x < c.left(1.0) || x > c.left(1.0) + g.viewW || y < c.top(1.0) || y > c.top(1.0) + g.viewH) break
                n++
            }
            ahead.add(n)
        }
    }
    fun q(l: List<Double>, p: Double) = l.sorted()[(p * (l.size - 1)).toInt()]
    println("David on the screen: x %.2f..%.2f (5..95%%: %.2f..%.2f), y %.2f..%.2f (5..95%%: %.2f..%.2f); out of the good part %.1f%% of the time, last $hurt".format(
        xs.min(), xs.max(), q(xs, .05), q(xs, .95), ys.min(), ys.max(), q(ys, .05), q(ys, .95), 100.0 * off / xs.size))
    println("view speed: median %.1f, 95%% %.1f, top %.1f cells/s at $worst; top acceleration %.0f cells/s2".format(q(vs, .5), q(vs, .95), topV, topA))
    for ((n, s) in rushes.sortedByDescending { it.first }.take(12)) println("  faster than 7 cells/s for %.1f s: $s".format(n / 200.0))
    if (rests.size > 3) println("it stands still %.0f%% of the time: %d rests, half of them longer than %.1f s; a slide goes %.1f cells (the longest %.1f)%s".format(
        100.0 * rests.sum() / xs.size, rests.size, rests.sorted()[rests.size / 2] / 200.0, slides.average(), slides.max(),
        if (short.isEmpty()) "" else "; rests under 0.6 s: " + short.take(12).joinToString("; ")))
    if (unseen.isNotEmpty()) println("half a second after the button what it opens is not in view: " + unseen.joinToString("; "))
    for (l in g.lamps) if (!l.post) {
        val v = game(files, 1, opt); v.begin(l.order)
        println("getting up at the lamp of ${where(v.map, l.x, l.y)}: at %.0f%% of the width, %.0f%% of the height, facing ${"URDL"[l.dir]}".format(
            100 * (l.x - v.camera.left(1.0)) / v.viewW, 100 * (l.y - v.camera.top(1.0)) / v.viewH))
    }
    val a = ahead.sorted()
    println("cells of the way in view ahead: least ${a[0]}, 5% ${a[a.size / 20]}, median ${a[a.size / 2]}")
    // where the resting view would cut him off, in windows of every shape a run can have
    var ok = true
    for (aspect in listOf(1.5, 1.6, 1.778, 2.0, 2.2224, 2.4)) {
        val v = game(files, 1, mapOf("aspect" to "$aspect"))
        val cut = ArrayList<String>()
        for (y in 0 until v.map.h) for (x in 0 until v.map.w) if (v.isPath(x, y)) {
            val l = v.camera.focusX(x, y) - Camera.ANCHOR * v.viewW; val t = v.camera.focusY(x, y) - v.viewH / 2
            if (x - l < 0.4 || x - l > v.viewW - 0.4 || y - t < 0.4 || y - t > v.viewH - 0.4) cut.add(where(v.map, x, y))
        }
        if (cut.isNotEmpty()) println("a window of $aspect : 1 cuts him off at ${cut.size} cells: ${cut.take(6).joinToString("; ")}")
        if (cut.isNotEmpty()) ok = false
    }
    return ok
}
