package com.davidsnake.game.journey.check

import com.davidsnake.game.journey.*
import java.io.File

/**
 * Plays by words: "R5 U3 L*" is five cells to the right, three up, and left
 * until there is no going on. Between two calls the game stands still. For a
 * tester who looks at pictures and thinks: does he understand the riddle?
 *
 * room=ZONE/ROOM plays one room, and tells places by its columns and rows;
 * room=ZONE goes through a whole world from its lamp, places as in the view.
 * A call ends early when the view moves on or a room begins.
 *
 * FILE holds the words said so far, one call a line; the last line is what is
 * told about. FILE.log is the run, for film.js; FILE.times the ticks at which
 * the last call began and ended.
 */
fun drive(files: List<String>, opt: Map<String, String>): Boolean {
    val f = File(opt.getValue("file"))
    val calls = f.readText().trim().split('\n')
    val g = game(files, opt["seed"]?.toInt() ?: 1, opt)
    val world = g.map.zones.firstOrNull { it.name == opt["room"] }
    val at = if (world != null) g.lampNamed(world.name + ":0")
        else JourneyGame.ROOMS + g.rooms.indexOfFirst { it.name == opt["room"] || it.name.substringAfter('/') == opt["room"] }
    require(world != null || at >= JourneyGame.ROOMS) { "no such room; there are " + g.rooms.joinToString { it.name } }
    val notes = opt["notes"]?.toInt() ?: 5; val score = opt["score"]?.toInt() ?: 30
    g.begin(at, notes, score, emptyList(), true)
    val room = if (world != null) null else g.rooms[at - JourneyGame.ROOMS]
    // the cell in the upper left corner of the picture
    fun cx() = room?.x0 ?: kotlin.math.round(g.camera.left(1.0) + 0.5).toInt()
    fun cy() = room?.y0 ?: kotlin.math.round(g.camera.top(1.0) + 0.5).toInt()
    val log = StringBuilder("""{"k":"run","v":2,"app":"drive","wall":"","seed":${opt["seed"] ?: 1},"at":$at,"notes":$notes,"score":$score,"taken":"","rests":1,"zones":"${JourneyMap.sum(files)}","set":"${g.how}"}""" + "\n")
    fun turn(d: Int) { log.append("""{"k":"turn","n":${g.ticks},"d":$d,"by":"words"}""").append('\n'); g.turn(d) }
    val told = ArrayList<String>()
    var began = 0; var done = false
    fun here() = "${g.ox - cx()},${g.oy - cy()}"
    fun hear(last: Boolean) {
        for (e in g.events) {
            val c = "%.0f,%.0f".format(e.x - cx(), e.y - cy())
            val col = e.tag.substringBefore('+').trimEnd { it.isDigit() }
            val s = when (e.kind) {
                "button" -> "he steps on the $col button at $c"
                "buttonUp" -> "the time of something $col at $c has run out"
                "plateOn" -> "the $col plate at $c goes down"; "plateOff" -> "the $col plate at $c comes up"
                "gateOpen" -> "the $col gate at $c opens"; "gateShut" -> "the $col gate at $c shuts"
                "sling" -> "a stone flies off from the sling at $c, ${listOf("up", "right", "down", "left")[e.n]}"
                "stoneOut" -> "the stone comes out of the $col portal at $c"
                "clack" -> "the stone hits something hard at $c"
                "wool" -> "a ${e.tag} gets stuck in the sheep's wool at $c"
                "clang" -> "the stone hits a shield at $c"
                "gong" -> "the $col gong at $c rings"
                "cutRope" -> "the rope at $c is cut"
                "dazed" -> "the king at $c is knocked out"
                "felled" -> "the giant falls"
                "reels" -> "the giant is hit, and reels (${e.n})"
                "kept" -> "it hooks in at $c: that stays open"
                "knot" -> "his own tail is in the way of that turn"
                "home" -> "the friend is back in his place"
                "harp" -> "he takes a harp at $c"
                "bank" -> "his tail is full: the notes turn to gold and fly up to the score, all but ${g.notes}"
                "lamp" -> "a lamp is lit at $c: from here he will begin again"
                "bleat" -> "a sheep bleats at $c"
                "portal" -> "he goes into the $col portal at $c"; "portalOut" -> "... and comes out at $c"
                "hurt" -> "a spear hits him: a note is lost"
                "bump" -> "he runs into a wall at $c: all his notes are gone"
                "cut" -> "he has crossed his own tail at $c, and it is cut there"
                "fall" -> "he falls. (back to the beginning, all is as it was)"
                "swept" -> "the water carries him off"
                "seaOpen" -> "the sea parts"; "seaShut" -> "the sea is closed again"
                "sun" -> "the sun stands still"
                "star" -> "a star lights up at $c"; "starOff" -> "the star at $c goes out"
                "lap" -> "a horn: once more around (${e.n})"
                "throw" -> "a spear is thrown from $c"
                "over" -> "the game is over"
                else -> null
            }
            if (last && s != null && e.x > cx() - 2 && e.x < cx() + 34 && e.y > cy() - 2 && e.y < cy() + 16) told.add("  %6.1f s  %s".format(g.now / 200.0, s))
        }
        g.events.clear()
    }
    for ((i, call) in calls.withIndex()) {
        val last = i == calls.size - 1
        if (last) began = g.ticks
        var moved = false
        for (word in call.trim().split(Regex("\\s+"))) {
            if (word.isEmpty() || word == "look" || done || moved) continue
            val d = "URDL".indexOf(word[0].uppercaseChar())
            if (d < 0) { println("what is '$word'? Say for example: R5 U3 L* D1"); return false }
            val all = word.endsWith("*")
            val n = if (all) 99 else word.drop(1).toIntOrNull() ?: 1
            // the turn is made in the middle of the cell he is in
            if (g.looking) { while (g.lookFor < 95 || g.camera.sliding) { g.tick(); hear(last) }; turn(g.dir) }
            if (g.state == JourneyGame.State.WAIT) turn(g.dir)
            if (d != g.dir) {
                if (d == (g.dir + 2) % 4) {
                    if (last) told.add("  (he can't turn on the spot: '$word' is left out. To go back he makes two turns, with a cell between them)")
                    continue
                }
                turn(d); hear(last)
            }
            var gone = 0; var stood = 0; var x = g.ox; var y = g.oy
            val before = if (g.room === room || world != null) null else g.room
            val view = Pair(cx(), cy())
            while (gone < n && stood < 40) {
                // in the middle of a cell with nothing before him: that is as far as "*" goes
                val mid = g.sinceBorder == JourneyGame.STEP / 2 && !g.emerging
                if (mid && all && gone > 0 && !g.open(g.ox + dx(g.dir), g.oy + dy(g.dir))) break
                g.tick(); hear(last)
                if (g.state != JourneyGame.State.PLAY) break
                if (g.looking) break
                if (g.ox != x || g.oy != y) { x = g.ox; y = g.oy; gone++; stood = 0 }
                else if (g.still > 0) stood++
                if (room != null && !room.has(g.ox, g.oy) && g.goalAt(g.ox, g.oy) < g.goalAt(room.ex, room.ey)) { done = true; break }
                if (world != null && view != Pair(cx(), cy()) && !g.camera.sliding) { moved = true; if (last) told.add("  (THE VIEW HAS MOVED ON; the rest of the call is left out)"); break }
            }
            if (g.state == JourneyGame.State.WON) done = true
            if (world != null && g.looking) moved = true
            if (done) break
            if (stood >= 40 && last) told.add("  (he stands at ${here()}: there is no going on ${listOf("up", "to the right", "down", "to the left")[g.dir]})")
            // on to the middle of the cell he has come to
            var k = 0
            while (g.state == JourneyGame.State.PLAY && !g.looking && (g.sinceBorder != JourneyGame.STEP / 2 || g.emerging) && g.still == 0 && k++ < 80) { g.tick(); hear(last) }
            if (g.state == JourneyGame.State.FALLEN || g.state == JourneyGame.State.OVER) { while (g.state == JourneyGame.State.FALLEN) { g.tick(); hear(last) }; break }
            if (before != null && g.room !== before) break
        }
    }
    // (the room's title comes up while everything waits)
    if (g.looking) while (g.lookFor < 95 || g.camera.sliding) { g.tick(); hear(true) }
    log.append("""{"k":"end","n":${g.ticks}}""").append('\n')
    File(f.path + ".log").writeText(log.toString())
    File(f.path + ".times").writeText("$began ${g.ticks}")
    told.forEach { println(it) }
    println(if (done) (if (world != null) "HE HAS COME THROUGH THE WHOLE WORLD, %.1f s of play" else "HE IS OUT OF THE ROOM: solved, %.1f s of play").format(g.now / 200.0)
        else "%.1f s: he is at ${here()} going ${listOf("up", "right", "down", "left")[g.dir]}, ${g.notes} notes, score ${g.score}".format(g.now / 200.0) +
            (if (g.looking) "; everything waits, he looks at the room" else if (g.state != JourneyGame.State.PLAY) ", ${g.state}" else "") + "; the game stands still until you say more")
    return true
}
