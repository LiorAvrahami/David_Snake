package com.davidsnake.game.journey.check

import com.davidsnake.game.journey.*
import java.io.File
import kotlin.math.abs

/** Checks of the journey, run by tools/journey/check.sh:
 *
 *    rules                     the game's rules, on small worlds of their own
 *    map [v=1]                 the zones' things stand where they can, every place has its view (v=1: tells about each view)
 *    solve [room=NAME] [quick=1]
 *                              the riddles, searched by a machine: their shortest solution, what they could do without,
 *                              ways around, hopeless states ([Riddle])
 *    walk [at=N|room=NAME] [until=NAME] [seeds=N] [seed=N] [react=MS] [spread=MS] [notes=N] [score=N] [greedy=N] [log=FILE]
 *                              a player that knows the solutions walks it with a person's hands ([Player]), from lamp N or a
 *                              room on, until it comes to another room: where it is hit, bumps, falls, how long it takes.
 *                              log: writes the run down, for film.js
 *
 *    pace                       how hard Saul is all along the way
 *    drive room=NAME file=FILE  somebody steers with words and looks at pictures ([drive]; drive.sh)
 *
 *  All take zones=a,b,... (else those of zones.txt), and set=wall=1,spears=50,...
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
        "solve" -> solveCheck(files, opt)
        "walk" -> walk(files, opt)
        "drive" -> drive(files, opt)
        "pace" -> pace(files)
        else -> { println("rules | map | solve | walk"); false }
    }
    if (!ok) System.exit(1)
}

fun game(files: List<String>, seed: Int, opt: Map<String, String> = emptyMap()): JourneyGame =
    JourneyGame(JourneyMap.load(files), seed, JourneySession.VIEW_W, JourneySession.VIEW_H).also { g -> opt["set"]?.let { g.set(Settings.of(it)) } }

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
    for (b in g.slings) floor(b.x, b.y, "sling")
    for (b in g.twins) floor(b.x, b.y, "Jonathan")
    for (b in g.suns) floor(b.x, b.y, "sun")
    for (b in g.lamps) floor(b.x, b.y, "lamp ${b.order}")
    for (b in g.stars) floor(b.x, b.y, "star")
    for (b in g.portals) floor(b.x, b.y, "portal ${b.color}")
    for (b in g.harps) floor(b.x, b.y, "harp")
    for (b in g.gates) for (y in b.y0..b.y1) for (x in b.x0..b.x1) floor(x, y, "gate ${b.ch?.name ?: "sockets"}")
    // out of a portal he goes on the way he went in: not over an edge
    for (p in g.portals) for (d in 0..3) if (g.isPath(p.x - dx(d), p.y - dy(d)) && !g.isPath(p.other.x + dx(d), p.other.y + dy(d)))
        println("  whoever goes into the ${p.color} portal at ${where(m, p.x, p.y)} by ${"URDL"[d]} comes out before an edge")
    for (b in g.gates) if (!b.wall) {
        // it must close the whole width of the path
        val ends = if (b.vertical) listOf(b.x0 to b.y0 - 1, b.x0 to b.y1 + 1) else listOf(b.x0 - 1 to b.y0, b.x1 + 1 to b.y0)
        for ((x, y) in ends) if (g.isPath(x, y)) bad.add("a way around gate ${b.ch?.name ?: "sockets"} at ${where(m, x, y)}")
    }
    for (b in g.bridges) for (y in b.y0..b.y1) for (x in b.x0..b.x1) if (m.at(x, y) != GAP) bad.add("bridge ${b.ch.name} not over a gap at ${where(m, x, y)}")
    for ((n, c) in g.channels) if (c.sources.isEmpty()) bad.add("nothing drives $n")
    for (s in g.timed + g.plates + g.stars + g.laps) if (g.gates.none { it.ch != null && s in it.ch!!.sources } && g.bridges.none { s in it.ch.sources } && g.seas.none { s in it.ch.sources })
        bad.add("something of ${g.channels.values.first { s in it.sources }.name} moves nothing")
    for (c in g.channels.values) if (c.color !in Scene.COLORS) bad.add("no colour ${c.color}")
    for (l in g.lamps) if (g.goalAt(l.x, l.y) < 0) bad.add("no way on from lamp ${l.order} at ${where(m, l.x, l.y)}")
    for (l in g.lamps) if (!g.open(l.x + dx(l.dir), l.y + dy(l.dir)) && g.gateOn(l.x + dx(l.dir), l.y + dy(l.dir)) == null) bad.add("lamp ${l.order} faces a wall")
    for (r in g.rooms) {
        if (g.goalAt(r.px, r.py) < 0 || g.goalAt(r.ex, r.ey) < 0) bad.add("${r.name}: its way in or out lies on no way")
        else if (g.goalAt(r.px, r.py) <= g.goalAt(r.ex, r.ey)) bad.add("${r.name}: its way out is farther from the end than its way in")
        for (q in g.rooms) if (q !== r && q.has(r.px, r.py)) bad.add("${r.name} begins inside ${q.name}")
    }
    // every path cell belongs to the way
    var lost = 0
    for (y in 0 until m.h) for (x in 0 until m.w) if (g.isPath(x, y) && g.goalAt(x, y) < 0 && g.twins.none { t -> t.room?.has(x, y) == true } &&
        !(g.portals.any { it.x == x && it.y == y } && (0..3).none { g.isPath(x + dx(it), y + dy(it)) }))                 // (a whirlpool in the water, for stones)
        { if (lost++ < 5) bad.add("cut off: ${where(m, x, y)}") }
    // blind ends one cell wide: whoever turns in there by mistake loses his notes (what lies there makes it one's own choice)
    val used = (g.buttons.map { Pair(it.x, it.y) } + g.plates.map { Pair(it.x, it.y) } + g.portals.map { Pair(it.x, it.y) } + g.sheep.map { Pair(it.homeX, it.homeY) } +
        g.harps.map { Pair(it.x, it.y) } + g.slings.map { Pair(it.x, it.y) }).toSet()
    for (y in 0 until m.h) for (x in 0 until m.w) if (g.isPath(x, y) && g.goalAt(x, y) >= 0 && (0..3).count { g.isPath(x + dx(it), y + dy(it)) } == 1 && Pair(x, y) !in used && x != g.crownX)
        println("  a blind end at ${where(m, x, y)}")
    if (g.views.isNotEmpty()) viewCheck(g, bad, verbose)
    println("${m.w} x ${m.h}, ${m.zones.joinToString { "${it.name} ${it.w}" }}; way ${g.goalAt(g.startX, g.startY)} cells; " +
        "${g.rooms.size} rooms, ${g.views.size} views, ${g.lamps.size} lamps, ${g.harps.size} harps, ${g.buttons.size} buttons, ${g.gates.size} gates")
    for (z in m.zones) println("  ${z.name}: ${g.rooms.count { it.x0 in z.x0 until z.x0 + z.w }} rooms, ${g.views.count { it.left > z.x0 - 1 && it.left < z.x0 + z.w - 1 }} views, ${g.harps.count { it.x in z.x0 until z.x0 + z.w }} harps, " +
        "${(0 until m.w * m.h).count { val x = it % m.w; x in z.x0 until z.x0 + z.w && g.isPath(x, it / m.w) }} path cells, of them ${(0 until m.w * m.h).count { val x = it % m.w; x in z.x0 until z.x0 + z.w && g.isPath(x, it / m.w) && g.rooms.any { r -> r.has(x, it / m.w) } }} in rooms")
    bad.forEach { println("BAD  $it") }
    return bad.isEmpty()
}

/** Is he always well in the picture, and sees what comes? */
private fun viewCheck(g: JourneyGame, bad: ArrayList<String>, verbose: Boolean) {
    val m = g.map
    fun name(v: View) = "the view at ${where(m, (v.left + 0.5).toInt(), (v.top + 0.5).toInt())}"
    var none = 0
    for (y in 0 until m.h) for (x in 0 until m.w) if (g.isPath(x, y)) {
        val v = g.views.filter { it.has(x, y) }
        if (v.isEmpty()) { if (none++ < 8) bad.add("no view for ${where(m, x, y)}") }
        for (a in v) {
            fun out(x: Int, y: Int, by: Double) = x < a.left + by || x > a.left + g.viewW - by || y < a.top + by || y > a.top + g.viewH - by
            // at its very edge only where the way leads out of it
            if (out(x, y, 0.4) || out(x, y, 1.4) && (0..3).none { d -> out(x + dx(d), y + dy(d), 0.4) && g.isPath(x + dx(d), y + dy(d)) } && (0..3).none { d -> out(x + dx(d), y + dy(d), 0.4) && x + dx(d) in listOf(-1, m.w) })
                { if (none++ < 30) bad.add("${name(a)} holds ${where(m, x, y)}, which is at its edge or outside") }
        }
    }
    if (none > 0) println("  $none cells without a good view")
    for (v in g.views) {
        val z = m.zoneAt((v.left + 0.6).toInt())
        if (v.top < -0.6 || v.top + g.viewH > m.h - 0.4 || v.left < -0.6 || v.left + g.viewW > m.w - 0.4) bad.add("${name(v)} looks over the world's edge")
        if (v.areas.all { a -> (a[1]..a[3]).none { y -> (a[0]..a[2]).any { x -> g.isPath(x, y) } } }) bad.add("${name(v)} (${z.name}) is never used")
    }
    for (r in g.rooms) for (v in g.views) if (v.has(r.px, r.py) && (kotlin.math.abs(v.left + 0.5 - r.x0) > 3 || kotlin.math.abs(v.top + 0.5 - r.y0) > 3))
        bad.add("${name(v)} holds the first cell of ${r.name}, too: he would come in and not see it")
    // along the shortest way: how often it changes, and what he sees of the way then
    var x = g.startX; var y = g.startY; var d = g.startDir; var at = -1; var since = 0
    val changes = ArrayList<String>(); val short = ArrayList<String>()
    while (g.goalAt(x, y) > 0) {
        val i = if (at >= 0 && g.views[at].has(x, y)) at else g.views.indices.filter { g.views[it].has(x, y) }.maxByOrNull { i ->
            (1..12).takeWhile { n -> g.views[i].has(x + dx(d) * n, y + dy(d) * n) }.size } ?: at
        if (i != at) {
            if (at >= 0) {
                changes.add("${where(m, x, y)} after $since cells")
                if (since < 14) short.add("${where(m, x, y)} after $since cells")
                // how many cells of the coming way does the new one show?
                var a = x; var b = y; var n = 0
                while (n < 12) {
                    val k = (0..3).firstOrNull { g.goalAt(a + dx(it), b + dy(it)) in 0 until g.goalAt(a, b) } ?: break
                    a += dx(k); b += dy(k)
                    val v = g.views[i]
                    if (a < v.left + 1 || a > v.left + g.viewW - 1 || b < v.top + 1 || b > v.top + g.viewH - 1) break
                    n++
                }
                if (n < 6) bad.add("at ${where(m, x, y)} the view changes to ${name(g.views[i])}, and shows only $n cells of the way on")
            }
            at = i; since = 0
        }
        since++
        val k = (0..3).firstOrNull { val e = g.goalAt(x + dx(it), y + dy(it)); e in 0 until g.goalAt(x, y) }
        if (k != null) { d = k; x += dx(k); y += dy(k) }
        else { val p = g.portals.first { it.x == x && it.y == y }; x = p.other.x; y = p.other.y }
    }
    println("  along the shortest way the view changes ${changes.size} times" + if (short.isEmpty()) "" else "; soon after the last time at " + short.joinToString("; "))
    if (verbose) changes.forEach { println("    $it") }
}

/** How hard Saul is all along the way: it has to grow steadily, without jumps. */
fun pace(files: List<String>): Boolean {
    val g = game(files, 1); val m = g.map
    val whole = g.goalAt(g.startX, g.startY).toDouble()
    class Leg(val a: Attack, val name: String, val from: Double) { var cells = 0; var harps = 0 }
    val legs = ArrayList<Leg>()
    var x = g.startX; var y = g.startY
    while (g.goalAt(x, y) > 0) {
        val a = g.attacks.lastOrNull { it.has(x, y) }
        if (a != null) {
            if (legs.lastOrNull()?.a !== a) legs.add(Leg(a, g.rooms.firstOrNull { it.x0 == a.x0 && it.y0 == a.y0 && it.x1 == a.x1 }?.name ?: "at ${where(m, x, y)}", 1 - g.goalAt(x, y) / whole))
            legs.last().cells++
        }
        val k = (0..3).firstOrNull { g.goalAt(x + dx(it), y + dy(it)) in 0 until g.goalAt(x, y) }
        if (k != null) { x += dx(k); y += dy(k) } else { val p = g.portals.first { it.x == x && it.y == y }; x = p.other.x; y = p.other.y }
    }
    println("Saul along the way: how far one has come, seconds between two attacks, how often two come together")
    for (l in legs) if (l.a.rate > 0) println("  %3.0f %%  %-26s rate %.1f  every %4.1f s, %2.0f %% in pairs, %d cells".format(l.from * 100, l.name, l.a.rate, g.pauseAt(l.from) / l.a.rate, g.pairAt(l.from) * 100, l.cells))
    // outside of the riddles' rooms it has to become harder and harder, but for the open fields that stand out
    var ok = true
    val open = legs.filter { l -> l.a.rate > 0 && g.rooms.none { it.name == l.name } }
    for (kind in listOf(open.filter { it.a.rate < 1.5 }, open.filter { it.a.rate >= 1.5 })) for ((p, q) in kind.zip(kind.drop(1))) {
        val a = g.pauseAt(p.from) / p.a.rate; val b = g.pauseAt(q.from) / q.a.rate
        if (b > a * 1.12 || b < a * 0.6) { ok = false; println("  A JUMP from ${p.name} (every %.1f s) to ${q.name} (every %.1f s)".format(a, b)) }
    }
    return ok
}

// ---------------------------------------------------------------- the player

class Result(val seed: Int, val how: String, val ticks: Int, val hits: List<Pair<Int, Int>>, val falls: List<Pair<Int, Int>>, val bumps: List<Pair<Int, Int>>,
             val why: String, val notes: Int, val score: Int, val doors: List<Triple<String, Int, Int>>, val turns: Int, val late: List<String>, val harps: Int,
             /** at the first door of every world: notes and score */ val purse: List<String>)

fun play(files: List<String>, seed: Int, opt: Map<String, String>): Result {
    val g = game(files, seed, opt)
    val room = opt["room"]
    val at = if (room != null) JourneyGame.ROOMS + g.rooms.indexOfFirst { it.name == room || it.name.substringAfter('/') == room }.also { require(it >= 0) { "no room $room" } } else opt["at"]?.toInt() ?: -1
    val notes = opt["notes"]?.toInt() ?: -1; val score = opt["score"]?.toInt() ?: if (at >= 0) 30 else 0
    g.begin(at, notes, score)
    // as this player: he sees a spear coming after 320 ms, and his turns scatter by 85 ms
    val bot = Player(g, seed * 7919L, (opt["react"]?.toInt() ?: 320) / JourneyGame.TICK_MS, (opt["spread"]?.toDouble() ?: 85.0) / JourneyGame.TICK_MS, opt["greedy"]?.toInt() ?: 14)
    bot.debug = "debug" in opt
    val hits = ArrayList<Pair<Int, Int>>(); val falls = ArrayList<Pair<Int, Int>>(); val bumps = ArrayList<Pair<Int, Int>>()
    val late = ArrayList<String>(); val purse = ArrayList<String>()
    var turns = 0; var how = ""; var why = ""
    val limit = (opt["limit"]?.toInt() ?: if (room != null) 240 else 2400) * 200
    val until = opt["until"]
    var moved = 0; var best = Int.MAX_VALUE
    while (true) {
        bot.act()
        g.tick()
        for (e in g.events) when (e.kind) {
            "hurt" -> hits.add(Pair(g.ox, g.oy))
            "fall", "swept" -> falls.add(Pair(g.ox, g.oy))
            "bump" -> bumps.add(Pair(g.ox, g.oy))
            "buttonUp" -> late.add("${g.map.zoneAt(g.ox).name}/${e.tag}")
            "turn" -> turns++
            "lamp" -> purse.add("${g.map.zoneAt(g.ox).name} ${g.notes}+${g.score}")
        }
        g.events.clear()
        g.goalAt(g.ox, g.oy).let { if (it in 0 until best || g.state == JourneyGame.State.FALLEN) { best = if (g.state == JourneyGame.State.FALLEN) Int.MAX_VALUE else it; moved = g.now } }
        if (g.state == JourneyGame.State.WON) { how = "done"; break }
        if (g.state == JourneyGame.State.OVER) { how = "over"; why = "game over at ${where(g.map, g.ox, g.oy)}"; break }
        val r = g.room
        if (room != null && until == null && g.rooms.none { it.has(g.ox, g.oy) } && g.goalAt(g.ox, g.oy) < g.goalAt(g.rooms[at - JourneyGame.ROOMS].ex, g.rooms[at - JourneyGame.ROOMS].ey)) { how = "done"; break }
        if (until != null && r != null && (r.name == until || r.name.substringAfter('/') == until)) { how = "done"; break }
        if (g.now - moved > 200 * 90) { how = "STUCK"; why = "at ${where(g.map, g.ox, g.oy)}, ${bot.lost}"; break }
        if (g.now > limit) { how = "LATE"; why = "at ${where(g.map, g.ox, g.oy)}, ${bot.lost}"; break }
    }
    opt["log"]?.let { f ->
        File(if ((opt["seeds"] ?: "1") == "1") f else "$f.$seed").writeText(
            """{"k":"run","v":2,"app":"bot","wall":"","seed":$seed,"at":$at,"notes":$notes,"score":$score,"taken":"","zones":"${JourneyMap.sum(files)}","set":"${g.how}"}""" + "\n" +
                bot.log.joinToString("\n") + "\n" + """{"k":"end","n":${g.ticks}}""" + "\n")
    }
    return Result(seed, how, g.playTicks, hits, falls, bumps, why, g.notes, g.score, bot.doors + Triple("end", g.ticks, g.now), turns, late, g.harpsTaken, purse)
}

fun walk(files: List<String>, opt: Map<String, String>): Boolean {
    val n = opt["seeds"]?.toInt() ?: 1
    val first = opt["seed"]?.toInt() ?: 1
    val rs = (first until first + n).toList().parallelStream().map { play(files, it, opt) }.toList()
    val m = JourneyMap.load(files)
    for (r in rs) if (r.how != "done" && r.how != "over" || n <= 6) println("seed ${r.seed}: ${r.how} in ${r.ticks / 200} s, ${r.hits.size} hits, ${r.bumps.size} bumps, ${r.falls.size} falls, ${r.turns} turns, " +
        "${r.harps} harps, ${r.notes} notes and ${r.score} score at the end ${r.why}")
    val ok = rs.count { it.how == "done" }
    println("$ok of $n done, ${rs.count { it.how == "over" }} game over; median ${rs.map { it.ticks / 200 }.sorted()[n / 2]} s; a run: " +
        "%.1f hits, %.1f bumps, %.1f falls, %.1f harps".format(rs.sumOf { it.hits.size } / n.toDouble(), rs.sumOf { it.bumps.size } / n.toDouble(), rs.sumOf { it.falls.size } / n.toDouble(), rs.sumOf { it.harps } / n.toDouble()))
    // room by room
    val by = LinkedHashMap<String, ArrayList<Int>>()
    for (r in rs) for (i in 0 until r.doors.size - 1) by.getOrPut(r.doors[i].first) { ArrayList() }.add(r.doors[i + 1].third - r.doors[i].third)
    val g = game(files, 1)
    fun inRoom(l: List<Pair<Int, Int>>, name: String) = g.rooms.firstOrNull { it.name == name }?.let { q -> l.count { (x, y) -> q.has(x, y) } } ?: 0
    for ((k, v) in by) { val s = v.sorted(); println("  %-28s %5.1f s to the next door (slowest tenth %.0f), a run: %.2f hits, %.2f bumps, %.2f falls".format(k, s[s.size / 2] / 200.0, s[s.size * 9 / 10] / 200.0,
        rs.sumOf { inRoom(it.hits, k) } / n.toDouble(), rs.sumOf { inRoom(it.bumps, k) } / n.toDouble(), rs.sumOf { inRoom(it.falls, k) } / n.toDouble())) }
    val road = rs.sumOf { r -> r.hits.count { (x, y) -> g.rooms.none { it.has(x, y) } } } / n.toDouble()
    val roadB = rs.sumOf { r -> r.bumps.count { (x, y) -> g.rooms.none { it.has(x, y) } } } / n.toDouble()
    println("  on the roads between them, a run: %.2f hits, %.2f bumps".format(road, roadB))
    val walls = rs.flatMap { it.bumps }.groupingBy { it }.eachCount().entries.filter { it.value * 14 > n && it.value > 1 }.sortedByDescending { it.value }
    if (walls.isNotEmpty()) println("  walls, a run: " + walls.take(12).joinToString { (c, k) -> "%s %.2f".format(where(m, c.first, c.second), k / n.toDouble()) })
    val late = rs.flatMap { it.late }.groupingBy { it }.eachCount()
    if (late.isNotEmpty()) println("  countdowns that ran out, a run: " + late.entries.sortedByDescending { it.value }.joinToString { "%s %.2f".format(it.key, it.value / n.toDouble()) })
    if (rs.any { it.purse.size > 1 }) println("  notes + score at the lamps: " + rs.take(6).joinToString(" | ") { it.purse.joinToString(", ") })
    if (rs.any { it.how == "over" }) println("  game over: " + rs.filter { it.how == "over" }.groupingBy { it.why.substringAfter("at ").substringBefore(' ') }.eachCount().entries.joinToString { "${it.key} ${it.value}" })
    return rs.none { it.how == "STUCK" || it.how == "LATE" }
}
