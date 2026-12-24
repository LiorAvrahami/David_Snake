package com.davidsnake.game.journey.check

import com.davidsnake.game.journey.*

/** Small worlds, one rule each: "check.sh rules". */

private const val VW = 33.6
private const val VH = 15.125

/** A world drawn as text: '.' path, '~' gap, '@' the start (path). */
private class World(rows: String, things: String, dir: String = "R", notes: Int = 0, seed: Int = 1, first: Boolean = false, how: String = "camera=3 wall=3 lamps=1",
                    crown: String = "") {
    val g: JourneyGame
    val seen = ArrayList<Event>()

    init {
        val r = rows.trimIndent().split('\n')
        val w = ((r.maxOf { it.length } + 2 + 39) / 20) * 20
        val h = maxOf(r.size + 2, 18)
        // the crown lies out of the way, or reaching the path's end would win the game
        val grid = List(h) { y -> (" " + r.getOrElse(y - 1) { "" }).padEnd(w).let { if (y == h - 1) it.dropLast(1) + "." else it } }
        val sy = grid.indexOfFirst { '@' in it }; val sx = grid[sy].indexOf('@')
        val text = "name: test\ntitle: Test|Test\nsize: $w $h\ngrid:\n" +
            grid.joinToString("\n") { it.replace('@', '.') } + "\nthings:\nstart $sx $sy $dir\n" +
            "lamp $sx $sy $dir\ncrown ${crown.ifEmpty { "${w - 1} ${h - 1}" }}\n" + things.trimIndent() + "\n"
        g = JourneyGame(JourneyMap.load(listOf(text)), seed, VW, VH)
        g.set(Settings.of(how))
        if (first) { g.begin(-1, notes); g.turn(g.startDir) } else g.begin(0, notes)
    }

    fun run(ticks: Int) { repeat(ticks) { g.tick(); seen.addAll(g.events); g.events.clear() } }
    fun ms(ms: Int) = run(ms / JourneyGame.TICK_MS)
    fun cells(n: Double) = run((n * JourneyGame.STEP).toInt())
    fun turn(c: Char) = g.turn("URDL".indexOf(c))
    fun saw(kind: String) = seen.count { it.kind == kind }
    fun at() = "${g.ox - 1},${g.oy - 1}"
    fun throwAt(x: Int, y: Int, d: Char) {        // a spear along this row or column, thrown now
        g.testSpear(x + 1, y + 1, "URDL".indexOf(d))
    }
}

private var failed = 0
private var passed = 0

private fun expect(name: String, want: Any?, got: Any?) {
    if (want == got) passed++ else { failed++; println("FAIL $name: expected $want, got $got") }
}

fun rulesCheck(): Boolean {
    steps(); turns(); tail(); walls(); gates(); countdowns(); bridges(); plates(); sheep(); targets(); portals(); sea(); lamps(); stars(); spears(); zones(); views(); replays()
    println("rules: $passed passed, $failed failed")
    return failed == 0
}

private fun steps() {
    val w = World("@..........", "")
    w.cells(3.0)
    expect("three cells in three steps", 3.0, w.g.headX - 1)
    expect("he counts as in the nearest cell", "3,0", w.at())
    w.run(17); expect("before the border", "3,0", w.at())
    w.run(1); expect("past the border", "4,0", w.at())
    w.cells(20.0)
    expect("the wall stops him", 10.0, w.g.headX - 1)
    expect("and does not hurt", 0, w.saw("hurt") + w.saw("fall"))
    w.turn('L'); w.cells(2.0)
    expect("without a tail he can turn back", 8.0, w.g.headX - 1)
}

private fun turns() {
    val open = List(9) { "............" }.joinToString("\n")
    val w = World("............\n............\n............\n............\n@...........\n............\n............\n............\n............", "")
    w.cells(2.0); w.turn('U'); w.run(1)
    expect("a turn acts at once", UP, w.g.dir)
    w.cells(1.0)
    expect("from the cell he is in", "2,3", w.at())

    // a turn asked for too early waits, and longer when it is asked for again
    fun early(vararg at: Double): Int {
        val e = World("@...............\n          .\n          .", "")
        var t = 0.0
        for (a in at) { e.cells(a - t); t = a; e.turn('D') }
        e.cells(12.0 - t)
        return e.g.dir
    }
    expect("a turn a little early is made at the opening", DOWN, early(8.5))
    expect("one much too early is not", RIGHT, early(7.0))
    expect("unless he asks again on the way", DOWN, early(7.0, 8.0, 8.6))

    // a turn that cannot be made does not hold up the one he asks for after it
    fun after(first: Char, second: Char, every: Int): Int {
        val e = World("     ................\n@....................", "", notes = 4)
        e.cells(7.0); e.turn(first)
        repeat(30) { if (it % every == 0) e.turn(second); e.run(4) }      // for 0.6 s
        return e.g.dir
    }
    expect("he thinks better of a turn that waits", UP, after('D', 'U', 100))
    expect("... also when he asks on and on", UP, after('D', 'U', 1))
    expect("a turn back along his tail holds nothing up", UP, after('L', 'U', 1))
    val h = World("@....\n    .\n    .", "", notes = 3)
    h.cells(6.0); h.turn('L'); h.turn('D'); h.run(1)
    expect("... not at a wall either, not for a moment", DOWN, h.g.dir)

    // two quick turns make a corner one cell wide
    val q = World(open.replaceFirst("............", "............").let { it.substring(0, 13 * 4) + "@" + it.substring(13 * 4 + 1) }, "", notes = 4)
    q.cells(3.0); q.turn('D'); q.run(4); q.turn('L')
    q.cells(2.6)
    expect("a quick U-turn comes back one row over", LEFT, q.g.dir)
    expect("... in the next row", 5, q.g.oy - 1)
    expect("... and cuts nothing", 0, q.saw("cut"))

    // early: kept until the opening
    val e = World("@.........\n     .    \n     .    \n     .    ", "")
    e.cells(4.0); e.turn('D'); e.cells(2.8)
    expect("a turn a cell early waits for the opening", "5,2", e.at())
    val f = World("@.........\n     .    \n     .    \n     .    ", "")
    f.cells(2.0); f.turn('D'); f.cells(5.0)
    expect("a turn far too early is forgotten", "7,0", f.at())
    // late: goes back to the opening just passed
    val l = World("@.........\n     .    \n     .    \n     .    ", "")
    l.run(JourneyGame.STEP * 5 + 26); expect("(he is past it)", "6,0", l.at())
    l.turn('D'); l.cells(2.0)
    expect("a turn a little late still takes it", 5, l.g.ox - 1)
    val m = World("@.........\n     .    \n     .    \n     .    ", "")
    m.run(JourneyGame.STEP * 5 + 34); m.turn('D'); m.cells(2.0)
    expect("a turn too late does not", 0, m.g.oy - 1)

    // a U-turn along a wall takes the free side
    val u = World("@..........\n...........", "", notes = 3)
    u.cells(4.0); u.turn('U'); u.turn('L'); u.cells(2.6)
    expect("a U-turn towards the wall flips to the free side", LEFT, u.g.dir)
    expect("... in the lower row", 1, u.g.oy - 1)
}

private fun tail() {
    val w = World("...........\n@..........\n...........\n...........", "harp 3 2\nharp 4 2", notes = 0)
    w.cells(3.6)
    expect("harps make notes", 2, w.g.notes)
    expect("note 0 lies right behind him", 0, w.g.noteOn(w.g.ox - 1, w.g.oy))
    val c = World("............\n............\n@...........\n............\n............", "", notes = 8)
    c.cells(6.0); c.turn('D'); c.cells(1.0); c.turn('L'); c.cells(1.0); c.turn('U'); c.cells(1.2)
    // up from (5,3): (5,2) holds his tail
    expect("turning into his own tail is refused", 8, c.g.notes)
    val x = World("............\n............\n@...........\n............\n............", "", notes = 8)
    x.cells(6.0); x.turn('D'); x.cells(2.0); x.turn('L'); x.cells(1.0); x.turn('U'); x.cells(2.0)
    expect("walking on into it cuts it there", true, x.g.notes in 1..5 && x.saw("cut") == 1)

    // at the end of a lane one cell wide he turns on the spot, and his tail comes after him
    val b = World("@.......", "", notes = 4)
    b.cells(9.0); b.turn('L'); b.cells(3.0)
    expect("back from a blind lane, tail and all", "4,0 4", "${b.at()} ${b.g.notes}")
    b.cells(6.0)
    expect("... to its other end", "0,0 4", "${b.at()} ${b.g.notes}")
    expect("... with the tail in line again", 0, b.g.noteOn(b.g.ox + 1, b.g.oy))
    val r = World("@.....\n     .\n     .", "", notes = 8)
    r.cells(5.0); r.turn('D'); r.cells(3.0); r.turn('R'); r.turn('U'); r.cells(1.5)       // as a swipe back is told: aside, and back
    expect("a swipe back does it", UP, r.g.dir)
    r.turn('L'); r.cells(3.0)
    expect("around the lane's corner too", "8 ${LEFT}", "${r.g.notes} ${r.g.dir}")
    val o = World("@.......\n........", "", notes = 4)
    o.cells(9.0); o.turn('L'); o.cells(1.0)
    expect("but not where there is room beside him", RIGHT, o.g.dir)
}

private fun walls() {
    fun into(wall: Int, notes: Int, ms: Int, row: String = "@.....", things: String = "") =
        World(row, things, notes = notes, how = "camera=3 lamps=1 wall=$wall").also { it.cells(row.length - 1.0); it.ms(ms) }.g
    expect("a wall takes all his notes", "0 1 0", into(Settings.ALL, 5, 500).let { "${it.notes} ${it.bumps} ${it.falls}" })
    expect("but not at once", "5 0", into(Settings.ALL, 5, 150).let { "${it.notes} ${it.bumps}" })
    expect("or half of them", 2, into(Settings.HALF, 5, 500).notes)
    expect("without notes he falls", 1, into(Settings.ALL, 0, 500).falls)
    expect("a deadly wall is deadly", 1, into(Settings.DEAD, 5, 500).falls)
    expect("one that only stops him does no more", "5 0", into(Settings.STOP, 5, 2500).let { "${it.notes} ${it.bumps}" })
    expect("a sheep is soft", 4, into(Settings.DEAD, 4, 900, "@......", "sheep 5 1").notes)
    expect("a shut gate is a wall", 0, into(Settings.ALL, 3, 500, "@.....", "gate red1 5 1 5 1\nbutton red1 0 1").notes)
    expect("nor does the shut sea hurt him", 4, into(Settings.DEAD, 4, 900, "@.........", "button teal1 0 1\nsea teal1 6 1 9 1 6 1").notes)
    val t = World("@.....\n......\n......\n......\n......", "", notes = 4, how = "wall=0")
    t.cells(5.0); t.ms(150); t.turn('D'); t.cells(3.0)
    expect("who turns away in time keeps them", 4, t.g.notes)
    val h = World("@.....", "harp 3 1", notes = 0, how = "wall=2")
    h.cells(5.0); h.ms(500); expect("he took the harp and ran into the wall", "FALLEN 0", "${h.g.state} ${h.g.harps.count { !it.taken }}")
    h.ms(1100); expect("up again, the harp is there again, and he waits", "WAIT 1", "${h.g.state} ${h.g.harps.count { !it.taken }}")
    h.ms(3000); val x = h.g.ox; h.g.turn(RIGHT); h.ms(400)
    expect("a swipe the way he faces sets him off", "PLAY 1 2 true", "${h.g.state} $x ${h.g.ox - x} ${h.g.safe}")
}

private fun countdowns() {
    val w = World("@...........", "button red1 2 1 hold=1\ngate red1 11 1 11 1")
    w.cells(2.0); w.ms(500); expect("a button with a countdown opens its gate", true, w.g.open(11, 1))
    w.cells(4.0); expect("and shuts it again when it has run down", "false false", "${w.g.gates[0].target} ${w.g.buttons[0].on}")
    val slow = World("@...........", "button red1 2 1 hold=1\ngate red1 11 1 11 1", how = "camera=3 wall=3 clock=200")
    slow.cells(2.0); slow.ms(500); slow.cells(4.0); expect("a player who wants it slower gets it slower", true, slow.g.open(11, 1))
    val p = World("@...........", "button red1 2 1 hold=2\ngate red1 5 1 5 1")
    p.cells(8.0); p.ms(3000); expect("what he has passed stays open for good", "true true true", "${p.g.open(5, 1)} ${p.g.buttons[0].on} ${p.g.channels["test/red1"]!!.done}")
    fun two(hold: Double) = World("@...........", "button red1 2 1 hold=$hold\nbutton red1 7 1 hold=1\ngate red1 11 1 11 1").also { it.cells(7.0); it.ms(300) }.g.open(11, 1)
    expect("two buttons have to be down at the same time", "false true", "${two(0.8)} ${two(2.0)}")
    val gong = World("...............\n@..............\n...............", "gong red1 0 2 hold=1.5\ngate red1 12 1 12 3", notes = 2)
    gong.cells(3.0); gong.throwAt(10, 1, 'L'); gong.turn('D'); gong.ms(500)
    expect("a gong can run down as well", true, gong.g.gates[0].target)
    gong.ms(1600); expect("... and be rung again", "false false", "${gong.g.gates[0].target} ${gong.g.targets[0].on}")
    val b = World("@...~~~~......", "button blue1 2 1 hold=0.8\nbridge blue1 5 1 8 1 R")
    b.cells(6.0); b.ms(500); b.cells(9.0); expect("a bridge he has set foot on stays", "13,0 4.0", "${b.at()} ${b.g.bridges[0].out}")
}

private fun lamps() {
    fun past(how: String) = World("@............", "post 6 1 R", how = "camera=3 wall=3 $how").also { it.cells(9.0) }.g
    expect("a post is no checkpoint", 0, past("lamps=0").lamp?.order)
    expect("unless he wants many", 1, past("lamps=1").lamp?.order)
    val s = World("@...............\n         .......\n         .......", "post 6 1 R\nbutton teal1 8 1\nsea teal1 10 1 14 3 10 1 hold=1.0 close=0.15", notes = 6,
        how = "camera=3 wall=3 lamps=0", crown = "16 1")
    s.cells(11.0); s.turn('D'); s.cells(2.0); s.turn('L'); s.ms(4500)
    expect("the sea washes him back to its shore, not to the lamp", "1 WAIT 6", "${s.saw("swept")} ${s.g.state} ${s.g.ox}")
    expect("... and the button is up again", false, s.g.buttons[0].on)
    val names = JourneyGame(JourneyMap.load(listOf("a", "b").map { n -> "name: $n\ntitle: $n|$n\nsize: 40 18\nsaul: bush -\ngrid:\n" +
        List(18) { y -> if (y == 8) ".".repeat(40) else " ".repeat(40) }.joinToString("\n") + "\nthings:\nlamp 3 8 R\npost 9 8 R\n" + (if (n == "b") "crown 39 8\n" else "") }), 1, VW, VH)
    expect("a lamp is kept by its name", "a:0 a:1 b:0 b:1", names.lamps.joinToString(" ") { names.nameOf(it) })
    expect("... and found by it, or the world's first one", "2 3 2 -1", listOf("b:0", "b:1", "b:7", "sea:0").joinToString(" ") { "${names.lampNamed(it)}" })
    val zones = listOf("palace", "gardens", "desert", "sea", "sky").map { n -> "name: $n\ntitle: $n|$n\nsize: 40 18\nsaul: bush -\ngrid:\n" +
        List(18) { y -> if (y == 8) ".".repeat(40) else " ".repeat(40) }.joinToString("\n") + "\nthings:\nlamp 3 8 R\npost 9 8 R\npost 20 8 R\n" + (if (n == "sky") "crown 39 8\n" else "") }
    val old = JourneyGame(JourneyMap.load(zones), 1, VW, VH)
    expect("numbers from the first versions still lead to their world", "0 3 6 9 -1 -1 -1", listOf("3", "4", "10", "23", "24", "-1", "").joinToString(" ") { "${old.lampNamed(it)}" })
    val far = World("...............\n...............\n@..............\n...............", "lamp 6 1 R", how = "camera=3 wall=3 lamps=0")
    far.cells(9.0); expect("nobody misses a world's lamp", true, far.g.lamps[1].lit)
}

/** The ways to show the world, on a long winding road. */
private fun views() {
    val rows = List(16) { CharArray(118) { ' ' } }
    for (x in 0 until 60) rows[3][x] = '.'
    for (y in 3..13) rows[y][60] = '.'
    for (x in 60 until 118) rows[13][x] = '.'
    rows[3][0] = '@'
    val road = rows.joinToString("\n") { it.concatToString() }
    class Seen(val rests: Int, val still: Double, val off: Int, val waited: Int)
    fun go(how: String): Seen {
        val w = World(road, "", notes = 3, how = "wall=3 $how")
        var rests = 0; var still = 0; var off = 0; var before = 0.0; var n = 0; var stood = true
        while (w.g.ox < 110 && n < 60000) {
            if (!w.g.open(w.g.ox + dx(w.g.dir), w.g.oy + dy(w.g.dir))) w.turn(if (w.g.dir == RIGHT) 'D' else 'R')
            w.g.tick(); w.g.events.clear(); n++
            val c = w.g.camera
            val v = kotlin.math.hypot(c.x - c.prevX, c.y - c.prevY)
            if (v < 1e-9) { still++; if (!stood) rests++; stood = true } else stood = false
            val sx = w.g.headX - c.left(1.0); val sy = w.g.headY - c.top(1.0)
            if (sx < 1 || sx > VW - 1 || sy < 0.6 || sy > VH - 0.6) off++
            if (kotlin.math.abs(v - before) > 0.02) off += 1000                 // a jerk
            before = v
        }
        return Seen(rests, still / n.toDouble(), off, n - w.g.now)
    }
    val slide = go("camera=0")
    expect("slide and stick: it stands still most of the time", true, slide.still > 0.6)
    expect("... comes to rest again and again", true, slide.rests in 5..14)
    expect("... and never loses him, nor jerks", 0, slide.off)
    expect("the game goes on meanwhile", 0, slide.waited)
    expect("... or waits, if the player wants it so", true, go("camera=0 wait=1").waited > 600)
    val screens = go("camera=1")
    expect("screen by screen: a few rests, he is always on it, the game waits", "true 0 true", "${screens.rests in 3..9} ${screens.off} ${screens.waited > 300}")
    expect("the box: nothing moves while he is inside, and he is never off", "true 0", go("camera=2 wide=60 soft=0.3").let { "${it.still < 0.9} ${it.off}" })
    expect("the glide: he is never off", 0, go("camera=3").off)
    expect("settings survive being written down", "camera=2 wide=55 soft=0.3 wall=1 clock=150",
        Settings.of(Settings.of("camera=2 wide=55 wall=1 clock=150 nonsense=3").toString()).let { s -> listOf("camera", "wide", "soft", "wall", "clock").joinToString(" ") { "$it=${Settings.short(s[it])}" } })
}

private fun gates() {
    val w = World("@...........", "button red1 4 1\ngate red1 8 1 8 1")
    w.cells(2.0); expect("a gate stands shut", false, w.g.open(8, 1))
    w.cells(2.0); w.ms(300)
    expect("the button opens it", true, w.g.open(8, 1))
    w.cells(9.0); expect("he walks through", "11,0", w.at())
    val s = World("@...........", "gate red1 8 1 8 1\nbutton red1 12 1")
    s.cells(12.0); expect("a shut gate stops him", "6,0", s.at())
    val two = World("...\n@..\n...", "button red1 2 1\nbutton red1 2 3\ngate red1 3 1 3 3", dir = "U")
    two.cells(2.0); two.ms(400)
    expect("a gate with two buttons waits for both", false, two.g.open(3, 2))
    val k = World("@............", "sockets 5 8 1 8 1", notes = 5, first = true)
    k.cells(7.0); k.ms(1700)
    expect("five notes fill five sockets", true, k.g.open(8, 1))
    val n = World("@............", "sockets 5 8 1 8 1", notes = 4, first = true)
    n.cells(7.0); n.ms(3000)
    expect("four notes don't open it", false, n.g.open(8, 1))
    // the harp room: one harp at a time, five are enough
    val r = World(List(8) { if (it == 4) "@..........." else "............" }.joinToString("\n"), "sockets 5 12 3 12 5\nharproom 1 1 11 8", first = true)
    r.ms(900)
    expect("the room puts out its first harp", 1, r.g.harps.count { !it.taken })
    expect("the room keeps its door shut at first", false, r.g.open(12, 4))
}

private fun bridges() {
    val w = World("@....~~~~....", "button blue1 4 1\nbridge blue1 6 1 9 1 R")
    expect("a gap is no path", false, w.g.open(6, 1))
    w.cells(4.0); w.ms(200); w.cells(12.0)
    expect("the bridge carries him over", "12,0", w.at())
    val n = World("@....~~~~....", "button blue1 13 1\nbridge blue1 6 1 9 1 R")
    n.cells(9.0); expect("without it he stops at the edge", "4,0", n.at())
}

private fun plates() {
    // the plate lies 5 cells before the gate
    fun go(notes: Int): World = World("@..............", "plate green1 4 1\ngate green1 9 1 9 1", notes = notes).also { it.cells(16.0) }
    expect("a tail long enough holds the plate", "14,0", go(5).at())
    expect("a short one does not", "7,0", go(2).at())
    val w = go(5)
    expect("the gate he has passed stays open", true, w.g.open(9, 1))
    expect("and never cut him", 5, w.g.notes)
    val b = World("@..............\n    .\n    .\n    .\n    .\n    .", "plate green1 4 1\ngate green1 9 1 9 1", notes = 1)
    b.cells(4.0); expect("a plate opens a gate", true, b.g.gates[0].target); b.turn('D')
    b.cells(3.0); expect("which shuts when nothing lies on it any more", false, b.g.gates[0].target)
}

private fun sheep() {
    val w = World("@.......\n      .", "sheep 5 1\nplate yellow1 8 1\ngate yellow1 7 2 7 2")
    w.cells(6.0); w.ms(300)
    expect("he pushes the sheep onto the plate", 8, w.g.sheep[0].x)
    expect("which opens the gate", true, w.g.channels["test/yellow1"]!!.on)
    val b = World("@......", "sheep 5 1", notes = 2)
    b.cells(12.0)
    expect("a sheep against the wall stops him", "5,0", b.at())
    // left alone it goes home
    val h = World("......\n@.....\n......\n......\n......\n......\n......\n......\n......\n......\n......", "sheep 4 2", notes = 0)
    h.cells(4.0); val x = h.g.sheep[0].x
    h.turn('D'); h.cells(9.0); h.ms(9000)
    expect("pushed away", true, x > 4)
    expect("a lonely sheep walks home", 4, h.g.sheep[0].x)
    // also when he only waits a little way off, but not while he is beside it
    fun waits(turn: Boolean): Int {
        val v = World("......\n@.....\n......\n......\n......\n......\n......", "sheep 4 2", notes = 0)
        v.cells(4.0); if (turn) v.turn('D'); v.cells(4.0); v.ms(9000)
        return v.g.sheep[0].x
    }
    expect("one he waits for walks home", 4, waits(true))
    expect("one he stands beside stays", 6, waits(false))
}

private fun targets() {
    // Saul's walk on the left, the gong on the right wall
    val rows = List(7) { if (it == 3) "@.........." else "..........." }.joinToString("\n")
    val w = World(rows, "gong orange1 12 4\ngate orange1 6 9 6 9\ntower 0 1 0 7 R 1 1 11 7", dir = "R", notes = 6)
    w.cells(1.0); w.turn('D'); w.ms(400); w.turn('U'); w.cells(2.0)
    w.ms(2500)
    expect("Saul throws along David's row", true, w.saw("throw") >= 1)
    val m = World("@..........", "gong orange1 12 1\ngate orange1 3 5 3 5\ntower 0 1 0 1 R 1 1 11 1", notes = 6)
    m.ms(2600)
    expect("a throw along the gong's row rings it", true, m.g.channels["test/orange1"]!!.on)
    // a king nobody sees yet does not aim
    fun wall(x: Int) = World("@" + ".".repeat(x - 2), "tower $x 1 $x 1 L 1 1 ${x - 1} 1", notes = 6).also { it.ms(1000) }
    expect("Saul on a wall aims at once when he is seen", 1, wall(19).saw("saul"))
    expect("but not from beyond the screen", 0, wall(60).saw("saul"))
    // a rope over the gap, and one tied to the scenery behind it
    val r = World("@....~~~~....", "rope red1 8 1 v\nbridge red1 6 1 9 1 R", notes = 6)
    r.throwAt(-1, 0, 'R'); r.ms(1500)
    expect("a spear cuts the rope", 1, r.saw("cutRope"))
    expect("which lets the bridge down", true, r.g.open(7, 1))
    val b = World("@....~~~~....", "rope red1 14 1\nbridge red1 6 1 9 1 R", notes = 6)
    b.throwAt(-1, 0, 'R'); b.ms(1500)
    expect("also one that hangs on the scenery", 1, b.saw("cutRope"))
    b.g.stuckSpears.clear(); b.throwAt(-1, 0, 'R'); b.ms(1500)
    expect("once it is cut, spears stop before it", 13, b.g.stuckSpears.last().x)
}

private fun portals() {
    val w = World("@....   .....", "portal purple 5 1\nportal purple 9 1", notes = 3)
    w.cells(6.0)
    expect("out of the other end, same way", RIGHT, w.g.dir)
    expect("he goes on behind it", true, w.g.ox in 10..11)
    expect("with his tail", 3, w.g.notes)
    w.cells(4.0)
    expect("the tail comes through", 0, w.g.noteOn(w.g.ox - 1, 1))
}

private fun sea() {
    val w = World("@...........", "button teal1 3 1\nsea teal1 5 1 9 1 5 1 hold=1.2 close=0.2")
    expect("the way through the sea is under water", false, w.g.open(6, 1))
    w.cells(5.0); w.cells(6.0)
    expect("it parts in time and he gets across", true, w.g.ox >= 11)
    val open = w.seen.first { it.kind == "seaOpen" }
    expect("it is heard from its near end", "5.0 1.0", "${open.x} ${open.y}")
    expect("... and not from another world", 0.0, Sounds.of(open, 40.0).maxOf { it.volume })
    w.ms(4000)
    expect("then it closes", false, w.g.open(6, 1))
    val s = World("@..........\n    .......\n    .......", "button teal1 3 1\nsea teal1 5 1 9 3 5 1 hold=1.0 close=0.15", notes = 6)
    s.cells(6.0); s.turn('D'); s.cells(2.0); s.turn('L'); s.ms(3000)
    expect("who dawdles is swept back", 1, s.saw("swept"))
    s.ms(2000)
    expect("to the lamp", "WAIT 1", "${s.g.state} ${s.g.ox}")
}

private fun stars() {
    val things = (0 until 6).joinToString("\n") { "star white1 ${3 + 2 * it} 1" } + "\ngate white1 16 1 16 1"
    val w = World("@..................", things)
    w.cells(14.0); w.ms(300)
    expect("six stars in time light up for good", true, w.g.channels["test/white1"]!!.on)
    val far = World("@..................", "star white1 3 1\nstar white1 5 1\nstar white1 18 1\ngate white1 16 1 16 1")
    far.cells(14.0); far.ms(16000)
    expect("a star left alone goes out", 0, far.g.stars.count { it.on })
}

private fun spears() {
    val rows = List(7) { if (it == 3) "@..........." else "............" }.joinToString("\n")
    val w = World(rows, "", notes = 5)
    w.cells(4.0); w.throwAt(5, 0, 'D'); w.run(60)
    expect("a spear costs three notes", 2, w.g.notes)
    w.throwAt(w.g.ox, 0, 'D'); w.run(40)
    expect("he is safe for a while after", 2, w.g.notes)
    val c = World(rows, "", notes = 5)
    c.cells(3.0); c.throwAt(1, 0, 'D'); c.run(80)
    expect("his tail is not hurt", 5, c.g.notes)
    val f = World(rows, "", notes = 0)
    f.cells(4.0); f.throwAt(5, 0, 'D'); f.run(60)
    expect("without notes he falls", JourneyGame.State.FALLEN, f.g.state)
    f.ms(1400)
    expect("gets up at the lamp", "WAIT 1", "${f.g.state} ${f.g.ox}")
    expect("with three notes", 3, f.g.notes)
    // Saul attacks from around the path, never from a table in the middle of a room
    val t = World(List(9) { if (it == 1) "@..................." else if (it in 4..5) "........   ........." else "...................." }.joinToString("\n"),
        "attack 1 1 20 9 every=0.3 max=2 burst=1 lead=0-3 along=0.4 first=0\nharp 3 2 regrow\nharp 9 8 regrow", notes = 9)
    val way = "DRURDLURDDLURULDRDLU"
    repeat(12) { for (k in way) { t.turn(k); t.run(61) } }
    val from = t.seen.filter { it.kind == "saul" }
    expect("Saul attacks", true, from.size > 20)
    expect("... from outside only", 0, from.count { it.x in 1.0..20.0 && it.y in 1.0..9.0 })
}

/** Two worlds side by side. */
private fun zones() {
    fun zone(name: String, things: String) = "name: $name\ntitle: $name|$name\nsize: 40 18\nsaul: bush -\ngrid:\n" +
        List(18) { y -> when (y) { 8 -> ".".repeat(40); 9 -> "~".repeat(40); else -> " ".repeat(40) } }.joinToString("\n") + "\nthings:\n$things\n"
    val g = JourneyGame(JourneyMap.load(listOf(
        zone("a", "start 1 8 R\nlamp 1 8 R\nbutton red1 4 8\ngate red1 9 8 9 8"),
        zone("b", "button red1 4 8\ngate red1 9 8 9 8\ngaps boat 20 0 39 17\ncrown 39 8"))), 1, VW, VH)
    g.begin(0, 0)
    repeat(JourneyGame.STEP * 6) { g.tick() }
    expect("a button opens its own world's gate", "true false", g.gates.joinToString(" ") { "${it.target}" })
    expect("nothing carries Saul over a chasm", "-", g.onGap(45.0, 9.0))
    expect("but a boat does where there is water", "boat", g.onGap(65.0, 9.0))
    val old = JourneyGame(JourneyMap.load(listOf(zone("a", "start 1 8 R\nlamp 1 8 R\nlamp 20 8 R\ncrown 39 8"))), 1, VW, VH)
    old.begin(7)
    expect("a lamp from a version that had more is the last one", "20 1", "${old.ox} ${old.lamp?.order}")
    val mid = JourneyGame(JourneyMap.load(listOf(zone("a", "start 1 8 R\nlamp 1 8 R\nbutton red1 3 8\ngate red1 5 8 5 8\n" +
        "gong blue1 7 8\nbridge blue1 9 8 11 8 R\nplate teal1 13 8\ngate teal1 14 8 14 8\n" +
        "sheep 15 8 plate=17,8\nplate white1 17 8\ngate white1 18 8 18 8\nlamp 20 8 R\nbutton red2 30 8\ngate red2 25 8 25 8\ncrown 39 8"))), 1, VW, VH)
    mid.begin(1, 0)
    repeat(60) { mid.tick() }
    expect("from a lamp: what lay on the way to it is open, the rest is still to do", "true true true false 3.0",
        mid.gates.joinToString(" ") { "${it.target}" } + " ${mid.bridges[0].out}")
    expect("... and the sheep is where he led it", 17, mid.sheep[0].x)
}

private var fingerX = 600f

private fun replays() {
    fun once(): String {
        val rows = List(9) { if (it == 4) "@....................." else "......................" }.joinToString("\n")
        val w = World(rows, "attack 1 1 22 9 every=0.8 max=2 burst=2 lead=1-4 along=0.3 first=0\nharp 9 5\nharp 14 3", notes = 6, seed = 77)
        val turns = "DRURDLURDDLURULDRDLU"
        for (c in turns) { w.turn(c); w.run(97) }
        return "${w.at()} ${w.g.notes} ${w.g.hits} ${w.g.falls} ${w.seen.size} ${w.g.headX} ${w.g.camera.x}"
    }
    expect("the same turns give the same run", once(), once())

    // whole runs, with a finger: a swipe the way he faces sets him off, and
    // each of two runs in one file can be played again
    val zone = "name: a\ntitle: a|a\nsize: 40 18\nsaul: bush -\ngrid:\n" + List(18) { y -> if (y in 4..14) ".".repeat(40) else " ".repeat(40) }.joinToString("\n") +
        "\nthings:\nstart 5 12 U\nlamp 5 12 U\nharp 5 9\nharp 9 8\nattack 0 0 39 17 every=1 max=1 burst=1 lead=1-3 along=0.3 first=0\ncrown 39 4\n"
    val file = ArrayList<String>()
    fun play(seed: Int, vararg swipes: Int): String {
        val s = JourneySession(listOf(zone), seed, 2.2, -1, Settings.of("spears=150"), "test", "now") { file.add(it) }
        var t = 1000L
        fun frames(n: Int) = repeat(n) { t += 16; s.frame(16.0) {} }
        frames(20)
        expect("he waits for the first swipe", JourneyGame.State.WAIT, s.game.state)
        for ((nth, d) in swipes.withIndex()) {
            if (nth == 1) s.set(Settings.of("camera=${seed % 4} wait1=1 spears=300 grace=0.1"))
            s.down(t, 600f, 200f)
            for (i in 1..8) { t += 8; s.move(t, 600f + dx(d) * 8f * i, 200f + dy(d) * 8f * i); if (i % 2 == 0) s.frame(16.0) {} }
            s.up(t, 600f + dx(d) * 64f, 200f + dy(d) * 64f)
            frames(30)
        }
        s.end("left")
        return "${s.game.now} ${s.game.headX} ${s.game.headY} ${s.game.notes} ${s.game.harpsTaken} ${s.game.hits}"
    }
    // a swipe much too early, and the same one again while it still waits
    val lane = "name: a\ntitle: a|a\nsize: 40 18\nsaul: bush -\ngrid:\n" + List(18) { y -> if (y == 8) ".".repeat(40) else if (y in 9..12) " ".repeat(16) + "." + " ".repeat(23) else " ".repeat(40) }.joinToString("\n") +
        "\nthings:\nstart 2 8 R\nlamp 2 8 R\ncrown 39 8\n"
    fun early(vararg before: Int): Int {                 // swipes down begun so many ms before he is at the opening
        val s = JourneySession(listOf(lane), 1, 2.2, -1, Settings.of("wall=3"), "test", "now") {}
        s.turn(RIGHT, "key")
        val there = 14 * JourneyGame.STEP * JourneyGame.TICK_MS
        var t = 0L
        while (t < there + 400) {
            t += 8
            for (b in before) {
                val k = (t - (there - b)) / 8            // 70 dp in 90 ms
                if (k == 0L) s.down(t, 600f, 200f)
                else if (k in 1..11) s.move(t, 600f, 200f + 6.4f * k)
                else if (k == 12L) s.up(t, 600f, 270f)
            }
            if (t % 16 == 0L) s.frame(16.0) {}
        }
        return s.game.dir
    }
    // a deadly wall, with the finger still on the glass: up again he waits for the next swipe
    val d = JourneySession(listOf(lane), 1, 2.2, -1, Settings.of("wall=2 spears=0"), "test", "now") {}
    var now = 0L
    fun go(ms: Int, move: Float = 0f): JourneyGame.State {
        val from = fingerX
        repeat(ms / 16) { now += 16; if (move != 0f) { fingerX = from + move * (it + 1) / (ms / 16); d.move(now, fingerX, 200f) }; d.frame(16.0) {} }
        return d.game.state
    }
    d.down(now, fingerX, 200f)
    expect("a swipe sets him off", JourneyGame.State.PLAY, go(96, 60f))
    d.turn(LEFT, "key"); d.turn(DOWN, "key")
    while (d.game.state == JourneyGame.State.PLAY && now < 20000) go(16)
    expect("a deadly wall", JourneyGame.State.FALLEN, d.game.state)
    go(1500); expect("up again he waits, though the finger still lies there", JourneyGame.State.WAIT, go(500, 6f))
    expect("... for the next swipe", JourneyGame.State.PLAY, go(96, 50f))
    expect("a swipe a little early waits for the opening", DOWN, early(250))
    expect("one half a second early does not", RIGHT, early(470))
    expect("unless he swipes once more on the way", DOWN, early(470, 250))

    val runs = listOf(play(5, UP, RIGHT, DOWN, RIGHT), play(6, RIGHT, UP, LEFT))
    expect("a swipe the way he faces sets him off", 7, file.count { "\"k\":\"turn\"" in it })
    for ((i, want) in runs.withIndex()) {
        val r = Replay(listOf(zone), file, i)
        while (r.game.now < r.end) r.tick()
        expect("run ${i + 1} of a file, played again", want, "${r.game.now} ${r.game.headX} ${r.game.headY} ${r.game.notes} ${r.game.harpsTaken} ${r.game.hits}")
    }
}
