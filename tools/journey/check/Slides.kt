package com.davidsnake.game.journey.check

import com.davidsnake.game.journey.*
import kotlin.math.abs
import kotlin.math.hypot

/**
 * "check.sh slides": every slide of the standing view, over many runs of the
 * bot. For each place it slides to: where he is when it sets off, how long
 * it had stood still before, how far he can still walk straight on, and what
 * went wrong within a second and a half. Then the cells where he walks
 * towards the edge of the picture without seeing how the path goes on.
 *
 * With all=1 it tells the good ones too, with list=1 every single slide.
 *
 * What to look for: a rest of less than a second before a slide (two in a
 * row, where one would do), less than 3 cells straight on (it slides just
 * when he has to turn), and what stands under "bad".
 */
fun slidesCheck(files: List<String>, opt: Map<String, String>): Boolean {
    class Slide(val seed: Int, val at: Int, val x: Int, val y: Int, val d: Int, val fx: Double, val fy: Double, val tx: Double, val ty: Double,
                val room: Int, /** ticks it had stood still, -1: it was still sliding */ val since: Int) { var bad = ""; var ticks = 0 }
    class Blind { var ticks = 0; var least = 99.0; var sliding = 0 }
    class Run(val slides: List<Slide>, val blind: Map<Int, Blind>, val m: JourneyMap)

    fun run(seed: Int): Run {
        val g = game(files, seed, opt)
        val at = opt["at"]?.toInt() ?: -1
        g.begin(at, opt["notes"]?.toInt() ?: -1)
        val bot = Bot(g, seed * 7919L, (opt["react"]?.toInt() ?: 320) / JourneyGame.TICK_MS, (opt["spread"]?.toDouble() ?: 85.0) / JourneyGame.TICK_MS)
        if (at >= 0) bot.from(g.lamps[at])
        val until = opt["until"]?.toInt()?.let { g.lamps[it] }
        val all = ArrayList<Slide>(); val blind = HashMap<Int, Blind>()
        var was = false; var restFrom = 0
        var gx = g.camera.goalX; var gy = g.camera.goalY
        while (g.state != JourneyGame.State.WON && g.now < 200 * 900) {
            if (until != null && abs(until.x - g.ox) <= 2 && abs(until.y - g.oy) <= 2) break
            bot.act()
            val x0 = g.camera.x; val y0 = g.camera.y
            g.tick()
            val c = g.camera
            // (that it takes in his progress on the way to a room is no new slide)
            if (c.sliding && (!was || abs(c.goalX - gx) + abs(c.goalY - gy) > 0.01 && !(abs(c.goalX - gx) + abs(c.goalY - gy) < 2.5))) {
                var room = 0; var x = g.ox; var y = g.oy
                while (room < 30 && g.open(x + dx(g.dir), y + dy(g.dir))) { x += dx(g.dir); y += dy(g.dir); room++ }
                all.add(Slide(seed, g.now, g.ox, g.oy, g.dir, x0, y0, c.goalX, c.goalY, room, if (was) -1 else g.now - restFrom))
            }
            if (!c.sliding && was) { restFrom = g.now; all.lastOrNull()?.let { it.ticks = g.now - it.at } }
            was = c.sliding; gx = c.goalX; gy = c.goalY
            for (e in g.events) if (e.kind in setOf("bump", "hurt", "swept", "fall")) all.lastOrNull()?.let {
                if (g.now - it.at <= 300) it.bad += " ${e.kind}@%.1f".format((g.now - it.at) / 200.0)
            }
            g.events.clear()
            if (g.state == JourneyGame.State.PLAY && g.now % 4 == 0) {
                val l = c.left(1.0); val t = c.top(1.0)
                val e = when (g.dir) { UP -> g.headY - t; RIGHT -> l + g.viewW - g.headX; DOWN -> t + g.viewH - g.headY; else -> g.headX - l } - 0.5
                if (e < 3.0) {
                    var x = g.ox; var y = g.oy; var k = 0
                    while (k <= e.toInt() + 1 && g.isPath(x + dx(g.dir), y + dy(g.dir))) { x += dx(g.dir); y += dy(g.dir); k++ }
                    if (k > e.toInt()) blind.getOrPut((g.oy * g.map.w + g.ox) * 4 + g.dir) { Blind() }.let { it.ticks += 4; it.least = minOf(it.least, e); if (c.sliding) it.sliding += 4 }
                }
            }
        }
        return Run(all, blind, g.map)
    }

    val n = opt["seeds"]?.toInt() ?: 12
    val first = opt["seed"]?.toInt() ?: 1
    val runs = (first until first + n).toList().parallelStream().map { run(it) }.toList()
    val m = runs[0].m
    val all = runs.flatMap { it.slides }
    println("${all.size / n} slides a run; %.1f a run while it was still sliding, %.1f after less than 1 s of rest, %.1f with less than 3 cells straight on".format(
        all.count { it.since < 0 } / n.toDouble(), all.count { it.since in 0..199 } / n.toDouble(), all.count { it.room < 3 } / n.toDouble()))
    // one line for each place it slides to, in the order of the way
    for (v in all.groupBy { Pair(it.tx.toInt(), it.ty.toInt()) }.values.sortedBy { it.map { s -> s.at }.average() }) {
        val rests = v.filter { it.since >= 0 }.map { it.since / 200.0 }.sorted()
        val soon = v.count { it.since in -1..199 }
        val bad = v.filter { it.bad != "" }
        val mark = (if (soon * 3 > v.size && v.size * 4 > n) "S" else " ") + (if (v.count { it.room < 3 } * 3 > v.size && v.size * 4 > n) "W" else " ") + (if (bad.size * 6 > n) "B" else " ")
        if ("all" !in opt && mark.isBlank()) continue
        println("$mark %-16s %3d x, %4.1f cells in %.2f s; rest before: half under %.1f s, least %.1f; straight on: half under %d, least %d; from %s%s".format(
            where(m, v[0].tx.toInt(), v[0].ty.toInt()), v.size, v.map { hypot(it.tx - it.fx, it.ty - it.fy) }.average(), v.map { it.ticks }.average() / 200,
            rests.getOrElse(rests.size / 2) { 0.0 }, rests.firstOrNull() ?: 0.0, v.map { it.room }.sorted()[v.size / 2], v.minOf { it.room },
            v.groupingBy { "${where(m, it.x, it.y).substringAfter(' ')}${"URDL"[it.d]}" }.eachCount().entries.sortedByDescending { it.value }.take(4).joinToString(" ") { "${it.key}:${it.value}" },
            if (bad.isEmpty()) "" else "; bad ${bad.size}: " + bad.take(4).joinToString(";") { "seed ${it.seed}${it.bad}" }))
    }
    if ("list" in opt) for (s in all) println("  seed %d %6.2f s at %s %s: %.1f,%.1f -> %.1f,%.1f after %.2f s, free %d%s".format(
        s.seed, s.at / 200.0, where(m, s.x, s.y), "URDL"[s.d], s.fx - m.zoneAt(s.x).x0, s.fy, s.tx - m.zoneAt(s.x).x0, s.ty, s.since / 200.0, s.room, s.bad))
    println("(S: often right after another one; W: often close before a wall; B: something often goes wrong after it; all=1 shows the others too)")
    val blind = HashMap<Int, Blind>()
    for (r in runs) for ((k, b) in r.blind) blind.getOrPut(k) { Blind() }.let { it.ticks += b.ticks; it.least = minOf(it.least, b.least); it.sliding += b.sliding }
    println("walking on with less than 3 cells of the picture before him: %.1f s a run".format(blind.values.sumOf { it.ticks } / 200.0 / n))
    for ((k, b) in blind.entries.filter { it.value.ticks / 200.0 / n > 0.08 }.sortedByDescending { it.value.ticks }.take(16))
        println("  %-18s %.2f s a run, least %.1f cells, %d%% of it while it slides".format(where(m, k / 4 % m.w, k / 4 / m.w) + "URDL"[k % 4], b.ticks / 200.0 / n, b.least, 100 * b.sliding / b.ticks))
    return true
}
