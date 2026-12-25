package com.davidsnake.game.journey.check

import com.davidsnake.game.journey.*

/** Small worlds, one rule each: "check.sh rules". */

private const val VW = JourneySession.VIEW_W
private const val VH = JourneySession.VIEW_H

/** A world drawn as text: '.' path, '~' gap, '@' the start (path). */
private class World(rows: String, things: String, dir: String = "R", notes: Int = 0, seed: Int = 1, first: Boolean = false, how: String = "wall=3",
                    crown: String = "", score: Int = 0) {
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
        g.set(Settings.of("look=0 wait=0 $how"))
        if (first) { g.begin(-1, notes, score); g.turn(g.startDir) } else g.begin(0, notes, score)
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
    steps(); turns(); tail(); walls(); score(); falls(); gates(); countdowns(); bridges(); plates(); sheep(); targets(); portals(); sea(); lamps(); stars(); spears()
    slings(); twins(); suns(); jericho(); rooms(); zones(); views(); replays(); reviewed(); verified(); fingers()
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
        World(row, things, notes = notes, how = "wall=$wall").also { it.cells(row.length - 1.0); it.ms(ms) }.g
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
}

private fun score() {
    val row = "@" + ".".repeat(24)
    val w = World(row, (2..8).joinToString("\n") { "harp $it 1" }, how = "wall=3 bank=6 keep=2")
    w.cells(5.0); expect("one harp is one note", "5 0", "${w.g.notes} ${w.g.score}")
    w.cells(1.0); expect("six of them turn into score, two stay", "2 4 1", "${w.g.notes} ${w.g.score} ${w.saw("bank")}")
    expect("... each flies off by itself", 4, w.saw("noteBank"))
    w.cells(3.0); expect("and he gathers anew", "3 4", "${w.g.notes} ${w.g.score}")
    w.cells(20.0); w.ms(20000); expect("a harp never comes back", 0, w.g.harps.count { !it.taken })
    expect("the usual numbers", "15 2 10", listOf("bank", "keep", "rise").joinToString(" ") { Settings.short(Settings.STANDARD[it]) })
}

private fun falls() {
    val things = "harp 3 1\nbutton red1 4 1\ngate red1 7 1 7 1\nsheep 9 2"
    fun down(score: Int, how: String = "") = World("@..........\n        ...", things, notes = 0, score = score, how = "wall=2 $how").also { it.cells(10.0); it.ms(700) }
    val a = down(24)
    expect("a deadly wall", "FALLEN 24", "${a.g.state} ${a.g.score}")
    a.ms(1200)
    expect("up again at the lamp with ten notes from the score, and he waits", "WAIT 1 10 14", "${a.g.state} ${a.g.ox} ${a.g.notes} ${a.g.score}")
    expect("the harp stays taken, the riddle is as it was", "true false false", "${a.g.harps[0].taken} ${a.g.buttons[0].on} ${a.g.gates[0].latched}")
    a.ms(2000); a.g.turn(RIGHT); a.ms(400)
    expect("a swipe the way he faces sets him off", "PLAY true", "${a.g.state} ${a.g.ox > 1 && a.g.safe}")
    val b = down(6); b.ms(1200); expect("a small score is all he gets", "WAIT 6 0", "${b.g.state} ${b.g.notes} ${b.g.score}")
    val c = down(0); c.ms(1200); expect("with nothing left the game is over", "OVER 1", "${c.g.state} ${c.saw("over")}")
    c.ms(3000); expect("... and stays so", "OVER", "${c.g.state}")
    val d = down(24, "rise=4"); d.ms(1200); expect("as many as the player wants", "4 20", "${d.g.notes} ${d.g.score}")
    // back to the room's door, if the player wants it so
    val room = "room one 4 1 12 3 5 1 R 14 1\nbutton red1 6 1\ngate red1 8 1 8 1\nbutton blue1 2 1\ngate blue1 3 1 3 1\nbutton white1 15 1\ngate white1 11 1 11 1"
    fun inRoom(how: String) = World("@...............", room, notes = 0, score = 30, how = "wall=2 $how", crown = "16 1").also { it.cells(10.0); it.ms(1900) }.g
    expect("back to the world's beginning", "1 false false", inRoom("again=0").let { "${it.ox} ${it.buttons[0].on} ${it.buttons[1].on}" })
    expect("or to the door of the room, and only that is as it was", "5 false true", inRoom("again=1").let { "${it.ox} ${it.buttons[0].on} ${it.buttons[1].on}" })
    val solved = World("@................", "room one 4 1 11 3 5 1 R 11 1\nbutton red1 6 1\ngate red1 8 1 8 1\ngate white1 14 1 14 1\nbutton white1 16 1", notes = 0, score = 30, how = "wall=2 again=1", crown = "17 1").also { it.cells(13.0); it.ms(1900) }.g
    expect("a room he had solved stays solved", "5 true", "${solved.ox} ${solved.gates[0].latched}")
}

private fun countdowns() {
    val w = World("@...........", "button red1 2 1 hold=1\ngate red1 11 1 11 1")
    w.cells(2.0); w.ms(500); expect("a button with a countdown opens its gate", true, w.g.open(11, 1))
    w.cells(4.0); expect("and shuts it again when it has run down", "false false", "${w.g.gates[0].target} ${w.g.buttons[0].on}")
    val slow = World("@...........", "button red1 2 1 hold=1\ngate red1 11 1 11 1", how = "wall=3 clock=200")
    slow.cells(2.0); slow.ms(500); slow.cells(4.0); expect("a player who wants it slower gets it slower", true, slow.g.open(11, 1))
    val p = World("@...........", "button red1 2 1 hold=2\ngate red1 5 1 5 1")
    p.cells(8.0); p.ms(3000); expect("what he has passed stays open for good", "true true true", "${p.g.open(5, 1)} ${p.g.buttons[0].on} ${p.g.channels["test/red1"]!!.done}")
    fun two(hold: Double) = World("@...........", "button red1 2 1 hold=$hold\nbutton red1 7 1 hold=1\ngate red1 11 1 11 1").also { it.cells(7.0); it.ms(300) }.g.open(11, 1)
    expect("two buttons have to be down at the same time", "false true", "${two(0.8)} ${two(2.0)}")
    val both = World("@................", "button red1 2 1 hold=1\nbutton red2 4 1 hold=3\ngate red2 8 1 8 1\ngate red1+red2 15 1 15 1")
    both.cells(6.0); expect("a gate can need two signals, of which one opens another gate as well", "true true", "${both.g.open(8, 1)} ${both.g.open(15, 1)}")
    both.cells(2.0); both.ms(400); expect("... and shuts when the shorter one has run down", "true false", "${both.g.open(8, 1)} ${both.g.open(15, 1)}")
    both.ms(4000); expect("... the other one runs on, as he has not passed all that it opens", false, both.g.buttons[1].on)
    val gong = World("...............\n@..............\n...............", "gong red1 0 2 hold=1.5\ngate red1 12 1 12 3", notes = 2)
    gong.cells(3.0); gong.throwAt(10, 1, 'L'); gong.turn('D'); gong.ms(500)
    expect("a gong can run down as well", true, gong.g.gates[0].target)
    gong.ms(1600); expect("... and be rung again", "false false", "${gong.g.gates[0].target} ${gong.g.targets[0].on}")
    val b = World("@...~~~~......", "button blue1 2 1 hold=0.8\nbridge blue1 5 1 8 1 R")
    b.cells(6.0); b.ms(500); b.cells(9.0); expect("a bridge he has set foot on stays", "13,0 4.0", "${b.at()} ${b.g.bridges[0].out}")
}

private fun lamps() {
    val s = World("@...............\n         .......\n         .......", "room bay 5 1 15 3 6 1 R 15 1\nbutton teal1 8 1\nsea teal1 10 1 14 3 10 1 hold=1.0 close=0.15", notes = 6, crown = "16 1", score = 12)
    s.cells(11.0); s.turn('D'); s.cells(2.0); s.turn('L'); s.ms(4500)
    expect("the sea washes him back to the door of the room and takes one note, no more", "1 WAIT 6 5 12", "${s.saw("swept")} ${s.g.state} ${s.g.ox} ${s.g.notes} ${s.g.score}")
    expect("... and the button is up again", false, s.g.buttons[0].on)
    val names = JourneyGame(JourneyMap.load(listOf("a", "b").map { n -> "name: $n\ntitle: $n|$n\nsize: 40 18\nsaul: bush -\ngrid:\n" +
        List(18) { y -> if (y == 8) ".".repeat(40) else " ".repeat(40) }.joinToString("\n") + "\nthings:\nlamp 3 8 R\nlamp 9 8 R\n" + (if (n == "b") "crown 39 8\n" else "") }), 1, VW, VH)
    expect("a lamp is kept by its name", "a:0 a:1 b:0 b:1", names.lamps.joinToString(" ") { names.nameOf(it) })
    expect("... and found by it, or the world's first one", "2 3 2 -1", listOf("b:0", "b:1", "b:7", "sea:0").joinToString(" ") { "${names.lampNamed(it)}" })
    val zones = listOf("palace", "gardens", "desert", "sea", "sky").map { n -> "name: $n\ntitle: $n|$n\nsize: 40 18\nsaul: bush -\ngrid:\n" +
        List(18) { y -> if (y == 8) ".".repeat(40) else " ".repeat(40) }.joinToString("\n") + "\nthings:\nlamp 3 8 R\nlamp 9 8 R\nlamp 20 8 R\n" + (if (n == "sky") "crown 39 8\n" else "") }
    val old = JourneyGame(JourneyMap.load(zones), 1, VW, VH)
    expect("numbers from the first versions still lead to their world", "0 3 6 9 -1 -1 -1", listOf("3", "4", "10", "23", "24", "-1", "").joinToString(" ") { "${old.lampNamed(it)}" })
    val far = World("...............\n...............\n@..............\n...............", "lamp 6 1 R")
    far.cells(9.0); expect("nobody misses a world's lamp", true, far.g.lamps[1].lit)
}

/** Every place has its view, planned beforehand. */
private fun views() {
    val rows = List(16) { CharArray(118) { ' ' } }
    for (x in 0 until 60) rows[3][x] = '.'
    for (y in 3..13) rows[y][60] = '.'
    for (x in 60 until 118) rows[13][x] = '.'
    rows[3][0] = '@'
    val road = rows.joinToString("\n") { it.concatToString() }
    class Seen(val rests: Int, val still: Double, val off: Int, val waited: Int, val at: String)
    fun go(things: String, how: String = ""): Seen {
        val w = World(road, things, notes = 3, how = "wall=3 $how")
        var rests = 0; var still = 0; var off = 0; var before = 0.0; var n = 0; var stood = true
        val at = ArrayList<Int>()
        while (w.g.ox < 110 && n < 60000) {
            if (!w.g.open(w.g.ox + dx(w.g.dir), w.g.oy + dy(w.g.dir))) w.turn(if (w.g.dir == RIGHT) 'D' else 'R')
            w.g.tick(); w.g.events.clear(); n++
            val c = w.g.camera
            if (at.lastOrNull() != c.at) at.add(c.at)
            val v = kotlin.math.hypot(c.x - c.prevX, c.y - c.prevY)
            if (v < 1e-9) { still++; if (!stood) rests++; stood = true } else stood = false
            val sx = w.g.headX - c.left(1.0); val sy = w.g.headY - c.top(1.0)
            if (sx < 0 || sx > VW || sy < 0 || sy > VH) off++
            if (kotlin.math.abs(v - before) > 0.02) off += 1000                 // a jerk
            before = v
        }
        return Seen(rests, still / n.toDouble(), off, n - w.g.now, at.joinToString(" "))
    }
    val free = go("")
    expect("without a plan: a few rests, he is never off the screen, no jerk", "true true 0", "${free.rests in 3..9} ${free.still > 0.75} ${free.off}")
    val plan = "view 0 0 0 0 31 17\nview 29 0 30 0 59 6\nview 50 2 60 0 80 17\nview 79 3 79 0 119 17"
    val planned = go(plan)
    expect("with one: from view to view, each once", "0 1 2 3", planned.at)
    expect("... in one move, and it stands still most of the time", "3 true 0", "${planned.rests} ${planned.still > 0.85} ${planned.off}")
    expect("the game goes on meanwhile", 0, planned.waited)
    expect("... or waits, as is usual", true, go(plan, "wait=1").waited in 200..500)
    val w = World(road, plan); w.cells(3.0)
    expect("the view shows its columns from the first to the last", "0.5 33.5", "${w.g.camera.left(1.0) + 1} ${w.g.camera.left(1.0) + 1 + VW}")
    // cells that belong to two views: it changes only when he has left the first one's
    val both = World("@" + ".".repeat(60), "view 0 0 0 0 30 17\nview 25 0 26 0 60 17", notes = 0)
    both.cells(28.0); expect("no change as long as the present one will do", 0, both.g.camera.at)
    both.cells(3.0); expect("... then the next", 1, both.g.camera.at)
    both.turn('L'); both.cells(4.0); expect("... and none on the way back", 1, both.g.camera.at)
    expect("settings survive being written down", "time=0.4 wall=1 clock=150 bank=20",
        Settings.of(Settings.of("time=0.4 wall=1 clock=150 bank=20 nonsense=3 camera=2").toString()).let { s -> listOf("time", "wall", "clock", "bank").joinToString(" ") { "$it=${Settings.short(s[it])}" } })
}

/** A riddle seen for the first time. */
private fun rooms() {
    val w = World("@" + ".".repeat(30), "room hall 10 1 20 1 12 1 R 20 1", notes = 2, how = "wall=3 look=1")
    w.cells(14.0)
    expect("in the door of a new room everything waits", "true 12 1", "${w.g.looking} ${w.g.ox} ${w.saw("look")}")
    val t = w.g.now; w.ms(2000); expect("... for as long as he likes", t, w.g.now)
    val v = World("@" + ".".repeat(30), "room hall 10 1 20 1 12 1 R 20 1", notes = 2, how = "wall=3 look=1")
    v.cells(11.2); v.g.turn(RIGHT); expect("a swipe that came too late for the way there does not count", true, v.g.looking)
    v.ms(600); v.g.turn(RIGHT); v.cells(3.0); expect("the next one sets him off", "false true", "${v.g.looking} ${v.g.ox > 13}")
    // a turn that waited for the opening is forgotten while he looks
    val early = World("               ...............\n               ...............\n@..............................\n...............................", "room hall 16 1 30 4 16 3 R 30 3", notes = 0, how = "wall=3 look=1")
    early.cells(14.4); early.turn('U'); while (!early.g.looking) early.run(1); early.ms(1500); early.turn('R'); early.cells(3.0)
    expect("a turn meant for the way here is not made after the look", 3, early.g.oy)
    w.g.turn(RIGHT); w.cells(10.0); w.turn('L'); w.cells(16.0); w.turn('R'); w.cells(12.0)
    expect("a room he knows does not stop him", 1, w.saw("look"))
    val b = World("@..........", "room hall 4 1 11 1 5 1 R 11 1\nharp 3 1\nharp 7 1", how = "wall=3 look=1").g
    b.begin(JourneyGame.ROOMS, 4, 20, listOf(0))
    b.begin(JourneyGame.ROOMS, 4, 20, listOf(0), true)
    expect("... and the player looks at it first", true, b.looking)
    // who stands on his plate from the beginning has opened the gate before anybody looks
    val s = World("@..........\n\n..........", "room hall 4 1 11 3 5 1 R 11 1\ntwin 8 3 R same\nplate green1 8 3\ngate green1 10 1 10 1\nplate red1 8 3\ngate red1 11 1 11 1 not", how = "wall=3 look=1").g
    s.begin(JourneyGame.ROOMS, 4, 20, emptyList(), true)
    expect("while he looks for the first time the gates are as they are", "true 1.0 0.0 0", "${s.looking} ${s.gates[0].open} ${s.gates[1].open} ${s.events.count { it.kind == "plateOn" }}")
    // Saul lets him look round in a riddle's room
    fun peace(room: String) = World(List(7) { if (it == 3) "@" + ".".repeat(30) else ".".repeat(31) }.joinToString("\n"), "$room\nattack 1 1 31 7 rate=3", notes = 6, how = "wall=3").let { p ->
        for (i in 0 until 14) { p.cells(2.0); p.turn("RDLU"[(i + 1) % 4]) }
        p.saw("throw") }
    expect("Saul comes later into a riddle's room than elsewhere", "true 0", "${peace("") > 0} ${peace("room hall 1 1 31 7 1 4 R 31 4")}")
    val c = World("@..........", "", how = "wall=3").g
    c.begin(0, 4, 20, emptyList(), true); expect("at a world's beginning he waits for the first swipe", JourneyGame.State.WAIT, c.state)
    expect("a run can begin at a room, with a score, and without what he has", "5 4 20 true false 1", "${b.ox} ${b.notes} ${b.score} ${b.harps[0].taken} ${b.harps[1].taken} ${b.harpsTaken}")
}

private fun slings() {
    // the gong stands at the end of the row; the sling lies on his way
    fun go(rows: String, things: String, notes: Int = 3) = World(rows, "sling 4 1\n$things", notes = notes)
    val w = go("@...........", "gong red1 13 1\ngate red1 11 1 11 1".replace("gate red1 11 1 11 1", "gate red1 2 2 2 2"))
    w.cells(4.0); expect("over the sling: the stone flies", 1, w.saw("sling"))
    w.cells(3.0); expect("the way he goes, four times as fast, and rings the gong", "1 true", "${w.saw("gong")} ${w.g.targets[0].on}")
    expect("the sling is empty for a while", true, w.g.slings[0].empty > 0)
    w.ms(3200); expect("then there is a new stone", 0, w.g.slings[0].empty)
    val up = World("...\n...\n...\n...\n@..", "sling 1 3\ngong red1 1 0\ngate red1 3 5 3 5", dir = "U")
    up.cells(4.0); expect("upwards too", true, up.g.targets[0].on)
    val shut = go("@...........", "gate blue1 8 1 8 1\nbutton blue1 2 1 hold=0.3\ngong red1 13 1\ngate red1 2 2 2 2")
    shut.cells(6.0); expect("a shut gate stops it", "0 1", "${shut.saw("gong")} ${shut.saw("clack")}")
    val open = go("@...........", "gate blue1 8 1 8 1\nbutton blue1 2 1 hold=2\ngong red1 13 1\ngate red1 2 2 2 2")
    open.cells(6.0); expect("an open one does not", 1, open.saw("gong"))
    val wool = go("@...........", "sheep 9 1\ngong red1 13 1\ngate red1 2 2 2 2")
    wool.cells(6.0); expect("a sheep's wool does", "0 1", "${wool.saw("gong")} ${wool.saw("wool")}")
    val gap = go("@....~~~~...", "rope red1 7 1 v\ngong blue1 13 1\nbridge red1 6 1 9 1 R\ngate blue1 2 2 2 2")
    gap.cells(6.0); expect("it flies over water, cuts the rope on its way, and goes on", "1 1", "${gap.saw("cutRope")} ${gap.saw("gong")}")
    val hole = go("@......   .......\n                ", "portal teal 7 1\nportal teal 11 1\ngong red1 18 1\ngate red1 2 2 2 2")
    hole.cells(6.0); expect("through a portal, and on the same way", "1 1", "${hole.saw("stoneOut")} ${hole.saw("gong")}")
    val king = World(List(7) { if (it == 3) "@.........." else "..........." }.joinToString("\n"), "sling 5 4\ntower 12 1 12 7 L 1 1 11 7", notes = 6)
    king.ms(300); king.cells(5.0)
    expect("Saul gets it on the helmet", 1, king.saw("dazed"))
    king.ms(900); expect("... and lies on his wall for a while", 0, king.g.sauls.size)
    // the king stands before the gong that hangs on his wall: first he has to lie down
    val rim = World(List(8) { if (it == 7) "@.........." else "..........." }.joinToString("\n"), "sling 5 5\nsling 9 5\ntower 1 0 12 0 D 1 1 12 8\ngong red1 9 0\ngate red1 2 9 2 9", notes = 9, how = "wall=3 bank=40")
    rim.cells(7.6); rim.turn('U'); rim.cells(4.0)
    expect("the king is in the way of the stone", "1 0", "${rim.saw("dazed")} ${rim.saw("gong")}")
    val rim2 = World(List(8) { if (it == 7) "@.........." else "..........." }.joinToString("\n"), "sling 5 5\nsling 9 5\ntower 1 0 12 0 D 1 1 12 8\ngong red1 9 0\ngate red1 2 9 2 9", notes = 9, how = "wall=3 bank=40")
    rim2.ms(300); rim2.cells(2.0); rim2.turn('U'); rim2.cells(4.0); rim2.turn('R'); rim2.cells(3.0); rim2.turn('D'); rim2.cells(3.0); rim2.turn('R'); rim2.cells(1.0); rim2.turn('U'); rim2.cells(4.0)
    expect("... twice hit, once the gong, if he is quick", "1 1", "${rim2.saw("dazed")} ${rim2.saw("gong")}")
    // great gongs, and gongs that are hit again
    val calf = World("...........\n...........\n...........\n@..........", "gong red1 12 1 to=12,3 hold=2\ngate red1 5 5 5 5\nsling 4 2", notes = 3)
    calf.throwAt(0, 1, 'R'); calf.ms(900); expect("a great gong is hit anywhere", "1 true", "${calf.saw("gong")} ${calf.g.targets[0].on}")
    calf.ms(900); calf.throwAt(0, 2, 'R'); calf.ms(1200); expect("... and rings on when it is hit again", "2 true", "${calf.saw("gong")} ${calf.g.targets[0].on}")
    calf.ms(2000); expect("... and then not", false, calf.g.targets[0].on)
    val broad = World("...\n...\n@..", "button red1 2 1 to=2,3 hold=9\nplate blue1 3 1 to=3,3\ngate red1 9 9 9 9\ngate blue1 8 9 8 9")
    broad.cells(2.0); expect("a broad button, and a broad plate", "true true", "${broad.g.buttons[0].on} ${broad.g.plates[0].on}")
    // a spear, too, gets stuck in the wool
    val shield = World("...........\n@..........", "sheep 6 1", notes = 3)
    shield.throwAt(11, 0, 'L'); shield.ms(1200)
    expect("a spear gets stuck in the wool", "1 0", "${shield.saw("wool")} ${shield.saw("stick")}")
}

private fun twins() {
    // two lanes side by side: David in the upper one, Jonathan in the lower
    fun go(kind: String, lower: String, x: Int, things: String = "", dir: Char = 'R') =
        World("@..........\n          \n$lower", "twin $x 3 $dir $kind\n$things", notes = 0)
    val w = go("same", "...........", 1); w.cells(4.2)
    expect("he does what David does", "5 5", "${w.g.ox} ${w.g.twins[0].x}")
    // ... and is seen doing it at the same time, whatever turns David makes: never a jump
    run {
        val o = World(List(5) { if (it == 1) "@" + ".".repeat(20) else ".".repeat(21) }.joinToString("\n") + "\n\n" + List(5) { ".".repeat(21) }.joinToString("\n"), "twin 1 8 R same", notes = 0, how = "wall=0")
        val dice = kotlin.random.Random(4); var most = 0.0; var apart = 0.0; var lx = o.g.twins[0].seenX; var ly = o.g.twins[0].seenY; val t = o.g.twins[0]
        for (n in 0 until 9000) {
            if (dice.nextInt(40) == 0) o.turn("URDL"[dice.nextInt(4)])
            o.run(1)
            most = maxOf(most, kotlin.math.abs(t.seenX - lx) + kotlin.math.abs(t.seenY - ly)); lx = t.seenX; ly = t.seenY
            if (o.g.oy + 6 == t.y && o.g.ox == t.x) apart = maxOf(apart, kotlin.math.abs(o.g.headX - t.seenX) + kotlin.math.abs(o.g.headY + 6 - t.seenY))
        }
        expect("... and is seen doing it with him, without a jump (${"%.2f".format(most)} cells a tick, ${"%.2f".format(apart)} apart)", true, most < 0.12 && apart < 0.1)
    }
    // his reflection stands level with him, in whichever row he comes in, also the second time
    for (row in 1..3) run {
        val rows = List(3) { y -> (if (y == row - 1) "@" else ".") + ".".repeat(10) + "     " + ".".repeat(9) }.joinToString("\n")
        val q = World(rows, "room hall 6 1 25 3 6 2 R 11 2\ntwin 25 2 L mirror", notes = 0, how = "wall=0"); q.cells(7.0)
        val first = "${q.g.twins[0].x} ${q.g.twins[0].y - q.g.oy}"
        q.turn(if (row == 1) 'D' else 'U'); q.cells(1.0); q.turn('L'); q.cells(6.0); q.turn('U'); q.cells(2.0); q.turn('R'); q.cells(8.0)
        expect("David's reflection is level with him (row $row), and again when he comes back", "23 0 true", "$first ${q.g.ox - 6 == 25 - q.g.twins[0].x && q.g.oy == q.g.twins[0].y}")
    }
    val m = go("mirror", "...........", 11); m.cells(4.2)
    expect("in a mirror left and right are swapped", 7, m.g.twins[0].x)
    val wall = go("same", "...        ", 1); wall.cells(6.2)
    expect("a wall holds him", 3, wall.g.twins[0].x)
    wall.turn('L'); wall.cells(2.2); expect("... until David goes the other way", 1, wall.g.twins[0].x)
    val p = go("same", "...        ", 1, "plate red1 3 3\ngate red1 9 1 9 1"); p.cells(9.5)
    expect("he holds a plate down as long as he stands there", "11 true".split(' ')[1], "${p.g.ox >= 9}")
    val b = go("same", ".....      ", 1, "button red1 4 3 hold=1\ngate red1 9 1 9 1"); b.cells(3.3)
    expect("he presses buttons", "1 true", "${b.saw("button")} ${b.g.buttons[0].on}")
    // between the rooms the sea washes him back over the button
    val road = World("@....................\n.....................", "button teal1 8 1\nsea teal1 11 1 17 2 11 1 hold=0.6 close=0.1", notes = 4, how = "wall=3")
    road.cells(12.4); road.turn('D'); road.cells(1.0); road.turn('L'); road.cells(1.0); road.turn('U'); road.cells(1.0); road.turn('R'); road.ms(1700)
    expect("without a room the sea takes him back over the button, for one note", "1 WAIT 3 true", "${road.saw("swept")} ${road.g.state} ${road.g.notes} ${road.g.ox in 1..6}")
    road.g.turn(RIGHT); road.cells(6.0); expect("... which parts it once more", true, road.g.seas[0].t >= 0)
    val late = World("@....\n     .\n     .\n     \n......", "twin 1 5 R same", notes = 0)
    late.run(JourneyGame.STEP * 4 + 26); late.turn('D'); late.cells(1.0)      // David is just past the corner, and goes back to take it
    expect("a step that David takes back is none", 5, late.g.twins[0].x)
    val r = World("@" + ".".repeat(24) + "\n\n" + ".".repeat(24), "room a 6 1 14 3 7 1 R 14 1\ntwin 8 3 R same", notes = 0)
    r.cells(6.0); expect("he stands still until David has come into his room", "7 8", "${r.g.ox} ${r.g.twins[0].x}")
    r.cells(1.0); expect("... and begins with his first step there", "8 9", "${r.g.ox} ${r.g.twins[0].x}")
    r.cells(14.0); expect("... and when he has gone", 15, r.g.twins[0].x)
    // whoever walks out of the door again and back in finds him where he was at first: nothing is gained out there
    val e = World("@..............\n...............\n\n      ....", "room a 6 1 15 4 7 1 R 15 1\ntwin 9 4 R same", notes = 0)
    e.cells(9.0); val on = e.g.twins[0].x; e.turn('D'); e.cells(1.0); e.turn('L'); e.cells(3.0); val off = e.g.twins[0].x; e.cells(3.0)
    expect("walking back out of the door sends Jonathan to his place", "10 7 9 1", "$on $off ${e.g.twins[0].x} ${e.saw("home")}")
    e.turn('U'); e.cells(1.0); e.turn('R'); e.cells(2.0); expect("... and steps out there move nobody", 9, e.g.twins[0].x)
    // the giant takes as many stones as he is told to
    fun giant(hits: Int) = World(List(7) { if (it == 3) "@.........." else "..........." }.joinToString("\n"),
        "sling 4 4\nsling 6 4\nsling 8 4\ngate white1 11 1 11 1\ntower 12 1 12 7 L 1 1 11 7 skin=goliath hits=$hits felled=white1", notes = 6)
    // in a ring of two portals his tail runs round with him; across it, it is cut as ever
    val ring = World(".........\n...@.....\n.........", "portal purple 2 2\nportal purple 8 2", notes = 9, how = "wall=0"); ring.ms(9000)
    expect("round and round between two portals he keeps his notes", "9 0 true", "${ring.g.notes} ${ring.saw("cut")} ${ring.saw("portal") > 6}")
    val joined = World("..@......\n.........\n.........\n.........", "portal purple 2 2\nportal purple 8 2", notes = 14, how = "wall=0 bank=40"); joined.cells(2.0); joined.turn('D'); joined.cells(1.0); joined.turn('R'); joined.ms(6000)
    expect("... also when he came into their row from the side", "14 0 true", "${joined.g.notes} ${joined.saw("cut")} ${joined.saw("portal") > 4}")
    while (joined.g.ox != 4) joined.run(1)
    joined.turn('D'); joined.cells(2.0); joined.turn('R'); joined.cells(1.0); joined.turn('U'); joined.cells(2.5)
    expect("... but not when he goes across", "5,1 1", "${joined.g.ox},${joined.g.oy} ${joined.saw("cut")}")
    // the way out may lie on the same side as the way in: whoever takes it does not send Jonathan home
    val same = World("@..............\n...............\n...............\n\n      ....", "room a 6 1 15 5 7 1 R 6 3\ntwin 9 5 R same", notes = 0)
    same.cells(9.0); same.turn('D'); same.cells(2.0); same.turn('L'); same.cells(8.0)
    expect("Jonathan stays where he is when David leaves by the way out", "true 0", "${same.g.ox < 5} ${same.saw("home")}")
    // he is hit where one sees him: in three rows; and what strikes his armour above or below rings
    fun struck(row: Int): String {
        val q = World(List(9) { if (it == 0) "@.........." else "..........." }.joinToString("\n"), "sling 4 $row\ngate white1 11 1 11 1\ntower 12 5 12 5 L 1 1 11 9 skin=goliath hits=3 felled=white1", notes = 0, how = "wall=0")
        if (row > 1) { q.turn('D'); while (q.g.oy < row) q.run(1) }; q.turn('R'); q.cells(4.0); q.ms(900)
        return "${q.g.towers[0].hit}${if (q.saw("clang") > 0) "c" else ""}"
    }
    expect("the giant is hit in three rows, and rings beside them", "0 0c 1 1 1 0c 0", (2..8).joinToString(" ") { struck(it) })
    // a spear from a wall flies over a wide water when there is a path beyond, and sticks there
    val wide = World(List(5) { "@......~~~~~~~~~~..".replace("@", if (it == 2) "@" else ".") }.joinToString("\n"), "tower 20 1 20 5 L 1 1 7 5", notes = 5)
    wide.ms(3500); expect("the king's spear comes over the valley", true, wide.saw("throw") > 0 && wide.saw("splash") == 0 && (wide.saw("stick") > 0 || wide.saw("hurt") > 0))
    val one = giant(1); one.cells(4.2); one.ms(300); expect("one stone fells him if that is enough", "1 true", "${one.saw("felled")} ${one.g.gates[0].target}")
    val three = giant(3); three.cells(4.9); expect("else he reels", "1 0 false", "${three.saw("reels")} ${three.saw("felled")} ${three.g.gates[0].target}")
    three.cells(4.5); three.ms(400); expect("... until the last one", "2 1 true", "${three.saw("reels")} ${three.saw("felled")} ${three.g.towers[0].on}")
    r.g.set(Settings.of("wall=2 look=0 wait=0"))
}

private fun suns() {
    val things = "button red1 2 1 hold=1\nsun 3 1 hold=1.5\ngate red1 11 1 11 1"
    val w = World("@...........", things); w.cells(10.6)
    expect("while the sun stands still no clock runs", "true 12".split(' ')[0], "${w.g.open(11, 1)}")
    val n = World("@...........", things.replace("sun 3 1 hold=1.5\n", "")); n.cells(10.6)
    expect("(without it the time was too short)", false, n.g.open(11, 1))
    val s = World(List(7) { if (it == 3) "@..........." else "............" }.joinToString("\n"), "sun 3 4 hold=2", notes = 5)
    s.cells(1.6); s.throwAt(6, 0, 'D'); s.cells(3.0)
    expect("a spear hangs in the air and hurts nobody", "5 true", "${s.g.notes} ${s.g.stopped}")
    s.cells(5.0); s.ms(1500); expect("... and flies on after", "5 0", "${s.g.notes} ${s.g.spears.size}")
}

private fun jericho() {
    val rows = "..........\n..........\n..       .\n..       .\n..       .\n@.........\n..........".split('\n').joinToString("\n") { it.replace("       ", "   ....") .take(10) }
    val g = World("..........\n@.........\n..    ....\n..    ....\n..    ....\n..........\n..........", "laps red1 3 3 6 5 n=3\ngate red1 9 7 9 7 wall", notes = 0)
    fun round(w: World, back: Boolean = false) {
        // around the block: right along row 2, down column 8, left along row 6, up column 2
        for ((d, until) in if (!back) listOf('R' to { w.g.ox >= 8 }, 'D' to { w.g.oy >= 6 }, 'L' to { w.g.ox <= 2 }, 'U' to { w.g.oy <= 2 })
                           else listOf('L' to { w.g.ox <= 2 }, 'D' to { w.g.oy >= 6 }, 'R' to { w.g.ox >= 8 }, 'U' to { w.g.oy <= 2 })) {
            w.turn(d); var n = 0; while (!until() && n++ < 3000) w.run(1)
        }
    }
    g.cells(1.0)
    round(g); round(g); expect("twice around the walls: two horns", "2 false", "${g.saw("lap")} ${g.g.laps[0].on}")
    round(g); g.turn('R'); g.cells(1.0); g.ms(400); expect("the third time they fall", "3 true true", "${g.saw("lap")} ${g.g.laps[0].on} ${g.g.open(9, 7)}")
    expect("(the drawing)", 10, rows.split('\n')[0].length)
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
    fun door(harps: Int) = World("@............", (2 until 2 + harps).joinToString("\n") { "harp $it 1" } + "\nsockets 5 9 1 9 1", first = true, how = "wall=3 bank=4")
    val k = door(5); k.cells(8.0); k.ms(1700)
    expect("five harps fill five sockets, whatever has become of the notes", "true 3", "${k.g.open(9, 1)} ${k.g.notes}")
    val n = door(4); n.cells(8.0); n.ms(3000)
    expect("four harps don't open it", false, n.g.open(9, 1))
    // the other way round
    val o = World("@...........", "button red1 4 1 hold=1\ngate red1 9 1 9 1 not\ngate red1 11 1 11 1", notes = 0)
    o.cells(2.0); expect("a gate the other way round stands open", true, o.g.open(9, 1))
    o.cells(3.0); o.ms(300); expect("... and shuts while its colour is on", "false true", "${o.g.open(9, 1)} ${o.g.open(11, 1)}")
    o.ms(1500); expect("... no longer", "true false", "${o.g.open(9, 1)} ${o.g.open(11, 1)}")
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
    expect("... and that is told once, as he walks through", "1 true", "${w.saw("kept")} ${w.g.gates[0].keptAt >= 0}")
    val ruin = World("@..............", "button red1 3 1\ngate red1 6 1 6 1 wall\ngate red1 9 1 9 1", notes = 0)
    ruin.cells(11.0); expect("... but not of a wall that has fallen", "1 true true", "${ruin.saw("kept")} ${ruin.g.gates[0].latched} ${ruin.g.gates[1].latched}")
    // one that is open but while its colour is on never stays open
    val not = World("@..............\n.........      ", "button red1 6 2 hold=2\ngate red1 4 1 4 1 not", notes = 0)
    not.cells(5.2); not.turn('D'); not.cells(1.0); not.turn('R'); not.cells(2.0)
    expect("a gate that a colour shuts is not kept open by who has walked through it", "false false 0", "${not.g.gates[0].latched} ${not.g.gates[0].target} ${not.saw("kept")}")
    val bri = World("@....~~~....", "button blue1 3 1 hold=2\nbridge blue1 6 1 8 1 R", notes = 0)
    bri.cells(6.0); expect("a bridge he has set foot on is told, too", "1 true", "${bri.saw("kept")} ${bri.g.bridges[0].latched}")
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
    fun left(patience: String): Int {
        val v = World("......\n@.....\n......\n......\n......\n......\n......\n......\n......\n......\n......", "sheep 4 2 $patience", notes = 0)
        v.cells(4.0); v.turn('D'); v.cells(9.0); v.ms(5000)
        return v.g.sheep[0].x
    }
    expect("a patient sheep stays longer where he left it", "4 6", "${left("")} ${left("patience=12")}")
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
    // one whose home is the plate that shuts a gate
    val ram = World("...............\n@..............\n...............", "sheep 6 2\nplate red1 6 2\ngate red1 9 5 9 5 not", notes = 0)
    ram.ms(200); expect("a sheep that lies at home on a plate holds it down", "true false", "${ram.g.plates[0].on} ${ram.g.gates[0].target}")
    ram.cells(8.0); expect("... until he pushes it off", "false true", "${ram.g.plates[0].on} ${ram.g.gates[0].target}")
    ram.turn('U'); ram.cells(1.0); ram.turn('L'); ram.cells(8.0); ram.ms(4500); ram.ms(3500)
    expect("... and it walks home and lies down again", "6 true false", "${ram.g.sheep[0].x} ${ram.g.plates[0].on} ${ram.g.gates[0].target}")
    // it swims home when the sea has come back
    val swim = World("..........\n@.........", "sheep 3 2\nbutton teal1 2 2\nsea teal1 5 1 8 2 5 1 hold=4 close=0.1", notes = 0, crown = "10 1")
    swim.cells(8.0); expect("it can be pushed through the parted sea", 10, swim.g.sheep[0].x)
    swim.turn('U'); swim.cells(1.0); swim.turn('L'); swim.cells(9.0); swim.ms(12000)
    expect("... and gets home over the water", 3, swim.g.sheep[0].x)
    // the player's countdowns hold for the sea, too
    fun parted(clock: Int): Int {
        val q = World("@.....\n\n......", "button teal1 3 1\nsea teal1 1 3 6 3 1 3 hold=2 close=0.1", notes = 0, how = "wall=3 clock=$clock"); var n = 0
        while (q.saw("seaOpen") == 0 && n++ < 2000) q.run(1)
        n = 0; while (q.saw("seaShut") == 0 && n++ < 5000) q.run(1)
        return n
    }
    expect("countdowns three times as long hold for the sea, too", 800, parted(300) - parted(100))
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
    // his rhythm grows quicker the further David has come, unless he is a calm one
    fun aims(more: String): Int {
        val w = World("@" + ".".repeat(58), "tower 60 1 60 1 L 50 1 59 1$more", notes = 6, crown = "59 1"); var n = 0
        while (w.saw("saul") == 0 && n++ < 3000) w.run(1)
        n = 0; while (w.saw("throw") == 0 && n++ < 1000) w.run(1)
        return n
    }
    expect("a king far on the way aims quickly, a calm one as at the start", "true 175", "${aims("") < 150} ${aims(" calm=1")}")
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
    expect("a spear costs one note", 4, w.g.notes)
    w.throwAt(w.g.ox, 0, 'D'); w.run(40)
    expect("he is safe for a while after", 4, w.g.notes)
    val c = World(rows, "", notes = 5)
    c.cells(3.0); c.throwAt(1, 0, 'D'); c.run(80)
    expect("his tail is not hurt", 5, c.g.notes)
    val f = World(rows, "", notes = 0)
    f.cells(4.0); f.throwAt(5, 0, 'D'); f.run(60)
    expect("without notes he falls", JourneyGame.State.FALLEN, f.g.state)
    // Saul attacks from around the path, never from a table in the middle of a room
    val t = World(List(9) { if (it == 1) "@..................." else if (it in 4..5) "........   ........." else "...................." }.joinToString("\n"),
        "attack 1 1 20 9 rate=9 along=0.4\nharp 3 2\nharp 9 8", notes = 40, how = "wall=3 bank=40")
    val way = "DRURDLURDDLURULDRDLU"
    repeat(12) { for (k in way) { t.turn(k); t.run(61) } }
    val from = t.seen.filter { it.kind == "saul" }
    expect("Saul attacks", true, from.size > 20)
    expect("... from outside only", 0, from.count { it.x in 1.0..20.0 && it.y in 1.0..9.0 })
    // he grows harder all the way, and never goes easy again
    fun pace(at: Int): Double {
        val road = World("@" + ".".repeat(400) + "\n" + ".".repeat(401) + "\n" + ".".repeat(401) + "\n" + ".".repeat(401) + "\n" + ".".repeat(401), "attack 1 1 401 5\nlamp $at 3 R\ncrown 401 5",
            notes = 40, how = "wall=3 bank=40", seed = 3)
        road.g.begin(1, 40)
        var n = 0; val t0 = road.g.now
        while (road.g.now - t0 < 200 * 60) { road.turn("URDL"[n++ % 4]); road.run(if (n % 2 == 0) 110 else 70) }
        return road.saw("saul") / 60.0
    }
    val paces = listOf(20, 200, 360).map { pace(it) }
    if (paces.sorted() != paces) println("  (attacks a second: $paces)")
    expect("Saul comes more and more often", true, paces[0] < paces[1] && paces[1] < paces[2] && paces[0] > 0.1)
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
        "gong blue1 7 7\nbridge blue1 9 9 11 9 R\nlamp 20 8 R\nbutton red2 30 8\ngate red2 25 8 25 8\ncrown 39 8"))), 1, VW, VH)
    mid.begin(1, 0)
    repeat(60) { mid.tick() }
    expect("from a lamp: what lay on the way to it is open, the rest is still to do", "true false", mid.gates.joinToString(" ") { "${it.target}" })
}

private var fingerX = 600f

private fun replays() {
    fun once(): String {
        val rows = List(9) { if (it == 4) "@....................." else "......................" }.joinToString("\n")
        val w = World(rows, "attack 1 1 22 9 rate=4 along=0.3\nharp 9 5\nharp 14 3", notes = 6, seed = 77)
        val turns = "DRURDLURDDLURULDRDLU"
        for (c in turns) { w.turn(c); w.run(97) }
        return "${w.at()} ${w.g.notes} ${w.g.hits} ${w.g.falls} ${w.seen.size} ${w.g.headX} ${w.g.camera.x}"
    }
    expect("the same turns give the same run", once(), once())

    // whole runs, with a finger: a swipe the way he faces sets him off, and
    // each of two runs in one file can be played again
    val zone = "name: a\ntitle: a|a\nsize: 40 18\nsaul: bush -\ngrid:\n" + List(18) { y -> if (y in 4..14) ".".repeat(40) else " ".repeat(40) }.joinToString("\n") +
        "\nthings:\nstart 5 12 U\nlamp 5 12 U\nharp 5 9\nharp 9 8\nroom r 3 4 39 14 9 8 R 39 4\nattack 0 0 39 17 rate=3 along=0.3\ncrown 39 4\n"
    val file = ArrayList<String>()
    fun play(seed: Int, vararg swipes: Int): String {
        val s = JourneySession(listOf(zone), seed, JourneySession.Start(), Settings.of("spears=150"), "test", "now") { file.add(it) }
        var t = 1000L
        fun frames(n: Int) = repeat(n) { t += 16; s.frame(16.0) {} }
        frames(20)
        expect("he waits for the first swipe", JourneyGame.State.WAIT, s.game.state)
        for ((nth, d) in swipes.withIndex()) {
            if (nth == 1) s.set(Settings.of("time=0.${3 + seed % 4} spears=300 grace=0.1"))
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
        val s = JourneySession(listOf(lane), 1, JourneySession.Start(), Settings.of("wall=3"), "test", "now") {}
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
    val d = JourneySession(listOf(lane), 1, JourneySession.Start(0, 0, 20), Settings.of("wall=2 spears=0"), "test", "now") {}
    expect("what a later run could go on from", "a:0 n=0 s=20 t=", d.kept().substringBefore(" z="))
    val e = JourneySession(listOf(lane), 1, JourneySession.Start.of("a:0 n=3 s=8 t=0"), Settings.of("wall=2 spears=0"), "test", "now") {}
    expect("... and goes on from", "3 8 a:0 n=3 s=8 t=", "${e.game.notes} ${e.game.score} ${e.kept().substringBefore(" z=").trimEnd('0')}")
    // closing the game is no fall: he goes on in the room where he was, or behind the one he had solved
    val hall = "name: a\ntitle: a|a\nsize: 40 18\nsaul: bush -\ngrid:\n" + List(18) { y -> if (y == 8) ".".repeat(40) else " ".repeat(40) }.joinToString("\n") +
        "\nthings:\nstart 1 8 R\nlamp 2 8 R\nharp 5 8\nroom r 10 1 20 15 11 8 R 20 8\nbutton red1 13 8\ngate red1 16 8 16 8\ncrown 39 8\n"
    fun until(from: String, x: Int, how: String = "look=0 spears=0"): JourneySession {
        val s = JourneySession(listOf(hall), 1, JourneySession.Start.of(from), Settings.of(how), "test", "now") {}
        s.turn(RIGHT, "key"); var k = 0
        while (s.game.ox < x && k++ < 9000) s.frame(16.0) {}
        return s
    }
    fun place(s: JourneySession) = s.kept().substringBefore(" z=")
    expect("before the first room a run is kept at the lamp", "a:0 n=6 s=0 t=0", place(until("a:0 n=5 s=0 t=", 8)))
    expect("in a room it is kept there", "room:a/r n=6 s=0 t=0", place(until("a:0 n=5 s=0 t=", 14)))
    val solved = place(until("a:0 n=5 s=7 t=", 24)); expect("behind a room he has solved, there", "past:a/r n=6 s=7 t=0", solved)
    val again = JourneySession(listOf(hall), 1, JourneySession.Start.of(solved), Settings.of("look=0 spears=0"), "test", "now") {}
    expect("... from where it goes on when he likes", "20 WAIT 6 7 true true", again.game.run { "$ox $state $notes $score ${gates[0].latched} ${harps[0].taken}" })
    expect("... on his way", "past:a/r n=6 s=7 t=0", place(until(solved, 30)))
    val gath = JourneySession(listOf(hall.replace("button red1 13 8", "sling 13 8\ntower 18 3 18 3 L 11 3 17 3 skin=goliath hits=2 felled=red1")), 1, JourneySession.Start.of(solved), Settings.of("look=0 spears=0"), "test", "now") {}.game
    expect("... and the giant he has felled there does not fall once more", "true 2 true true", gath.run { "${towers[0].on} ${towers[0].hit} ${now - towers[0].onAt > 1000} ${gates[0].latched}" })
    // in the door of a new room: a finger that was still steering does not send him off by itself
    fun door(late: Int, more: Boolean): String {
        val s = JourneySession(listOf(hall), 1, JourneySession.Start.of("a:0 n=5 s=0 t="), Settings.of("spears=0"), "test", "now") {}
        s.turn(RIGHT, "key"); var t = 0L
        while (!s.game.looking) { t += 16; s.frame(16.0) {} }
        fun rest(ms: Int) = repeat(ms / 16) { t += 16; s.frame(16.0) {} }
        rest(late); s.down(t, 600f, 200f)
        repeat(12) { i -> t += 8; s.move(t, 600f, 200f - 6f * (i + 1)); if (i % 2 == 1) s.frame(16.0) {} }
        s.up(t, 600f, 128f); rest(2000)
        val still = s.game.looking
        if (more) { s.down(t, 600f, 200f); repeat(8) { i -> t += 16; s.move(t, 600f + 8f * (i + 1), 200f); s.frame(16.0) {} }; s.up(t, 664f, 200f); rest(300) }
        return "$still ${s.game.looking}"
    }
    expect("a swipe from the way here does not end the look at a room", "true true true true", listOf(0, 100, 250).map { door(it, false).substringBefore(' ') }.joinToString(" ") + " " + door(100, false).substringAfter(' '))
    expect("... the next one does", "true false", door(100, true))
    val quick = JourneySession(listOf(hall), 1, JourneySession.Start.of("a:0 n=5 s=0 t="), Settings.of("spears=0"), "test", "now") {}.also { s ->
        s.turn(RIGHT, "key"); var t = 0L
        while (!s.game.looking) { t += 16; s.frame(16.0) {} }
        for (n in 0..1) { t += 40; s.down(t, 600f, 200f); repeat(5) { i -> t += 8; s.move(t, 600f, 200f - 12f * (i + 1)); s.frame(8.0) {} }; s.up(t, 600f, 140f); t += 70; s.frame(16.0) {} }
    }
    expect("... and two quick ones in the door are no double tap", 0, quick.marks)
    // hours of play over several sittings are told together at the end
    val long = JourneySession(listOf(hall), 1, JourneySession.Start.of("a:0 n=5 s=0 t=0 z= p=30 f=4 h=9"), Settings.of("look=0 spears=0"), "test", "now") {}
    expect("time, falls and harps of earlier sessions are kept on", "p=30 f=4 h=9", long.kept().substringAfter("z=").substringAfter(' '))
    val fell = until("a:0 n=0 s=20 t=0", 12, "look=0 spears=0 wall=2 grace=0"); fell.turn(LEFT, "key"); var f = 0; while (fell.game.state == JourneyGame.State.PLAY && f++ < 2000) fell.frame(16.0) {}
    expect("after a fall it is the lamp again", "FALLEN a:0 n=10 s=10 t=0", "${fell.game.state} ${place(fell)}")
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
        while (r.game.ticks < r.end) r.tick()
        expect("run ${i + 1} of a file, played again", want, "${r.game.now} ${r.game.headX} ${r.game.headY} ${r.game.notes} ${r.game.harpsTaken} ${r.game.hits}")
    }
}

// ---------------------------------------------- what a reviewer of the third version found
private fun reviewed() {
    // 1. Jericho: whoever walks wide rounds, or the other way round
    run {
        val rows = List(11) { y -> if (y in 4..6) ".".repeat(13) + "   " + ".".repeat(14) else if (y == 9) "@" + ".".repeat(29) else ".".repeat(30) }.joinToString("\n")
        fun rounds(left: Int, right: Int, back: Boolean, n: Int, wide: Int = -1): String {
            val w = World(rows, "laps red1 14 5 16 7 n=3\ngate red1 9 13 9 13 wall", notes = 0); val g = w.g
            fun go(d: Char, until: () -> Boolean) { w.turn(d); var k = 0; while (!until() && k++ < 3000) w.run(1) }
            go('R') { g.ox >= left }
            var k = 0
            while (k < n && !g.laps[0].on) {
                k++; val r = if (k == wide) 26 else right
                if (!back) { go('U') { g.oy <= 2 }; go('R') { g.ox >= r }; go('D') { g.oy >= 10 }; go('L') { g.ox <= left } }
                else { go('R') { g.ox >= r }; go('U') { g.oy <= 2 }; go('L') { g.ox <= left }; go('D') { g.oy >= 10 } }
            }
            return if (g.laps[0].on) "fall after $k rounds" else "stand after $k rounds, ${g.laps[0].done} horns"
        }
        expect("three rounds (and the rest of the first) and the walls fall", "fall after 4 rounds", rounds(10, 20, false, 9))
        expect("... or four at the most, the other way round", true, rounds(10, 20, true, 9) in listOf("fall after 3 rounds", "fall after 4 rounds"))
        expect("... in wide rounds, too (ten cells from the walls)", "fall after 4 rounds", rounds(10, 26, false, 9))
        expect("... and one wide round among them costs no more than itself", true, rounds(10, 20, true, 12, wide = 3).let { it in listOf("fall after 3 rounds", "fall after 4 rounds", "fall after 5 rounds") || run { println("     ($it)"); false } })
    }
    // 2. a new world is reached, its lamp not yet: a fall there
    run {
        fun zone(name: String, things: String) = "name: $name\ntitle: $name|$name\nsize: 40 18\nsaul: bush -\ngrid:\n" + List(18) { y -> if (y in 7..9) ".".repeat(40) else " ".repeat(40) }.joinToString("\n") + "\nthings:\n$things\n"
        val g = JourneyGame(JourneyMap.load(listOf(zone("a", "start 1 8 R\nlamp 3 8 R\nbutton red1 6 7 to=6,9\ngate red1 12 7 12 9"), zone("b", "lamp 9 8 R\ncrown 39 8"))), 1, VW, VH)
        g.set(Settings.of("look=0 wait=0 wall=0 spears=0")); g.begin(0, 0, 30)
        while (g.ox < 44) g.tick()
        g.turn(UP); repeat(500) { g.tick() }
        expect("who falls in a new world gets up in it, and what he has done in the old one is done", "b true", "${g.map.zoneAt(g.ox).name} ${g.gates[0].latched}")
    }
    // 3. and 4. the giant who has fallen
    run {
        val rows = List(7) { if (it == 3) "@" + ".".repeat(39) else ".".repeat(40) }.joinToString("\n")
        val things = "room one 1 1 8 7 2 4 R 8 4\nroom two 14 1 30 7 15 4 R 30 4\nsling 17 4\ngate white1 30 1 30 7\ntower 30 1 30 7 L 14 1 29 7 skin=goliath hits=1 felled=white1\ntwin 28 2 L same shield=0\nlamp 34 4 R"
        val w = World(rows, things, notes = 5, crown = "40 4"); val t = w.g.twins[0]
        w.cells(20.0); expect("one stone fells the giant, and his bearer runs", "true true", "${w.g.towers[0].on} ${t.gone}")
        w.turn('U'); w.cells(1.0); w.turn('L'); w.cells(16.0); expect("(he goes back to the room before)", "test/one", w.g.room?.name)
        w.turn('D'); w.cells(1.0); w.turn('R'); w.cells(14.0); expect("(... and comes again)", "test/two", w.g.room?.name); expect("... and is not there again when David comes back", true, t.gone)
        val b = World(rows, things, notes = 0, crown = "40 4").g; b.begin(1, 5, 20)
        expect("from a lamp behind him: his gate is open, so he lies there", "true true true", "${b.gates[0].latched} ${b.towers[0].on} ${b.twins[0].gone}")
    }
    // 5. a run that begins at a room, for somebody who does not want rooms to wait
    run {
        val g = World("@..........", "room hall 4 1 11 1 5 1 R 11 1", how = "wall=0 look=0").g
        g.begin(JourneyGame.ROOMS, 5, 20, emptyList(), true); val x = g.ox; repeat(600) { g.tick() }
        expect("begin(rests): he waits for the first swipe, whatever is set", "$x 0", "${g.ox} ${g.bumps}")
    }
    // 6. a swipe that was meant for the way there
    run {
        val w = World(List(9) { y -> if (y == 4) "@" + ".".repeat(30) else " ".repeat(11) + ".".repeat(16) }.joinToString("\n"), "room hall 10 1 27 9 12 5 R 27 5", notes = 2, how = "wall=3 look=1")
        while (!(w.g.ox == 11 && w.g.sinceBorder >= 16)) w.run(1)
        w.turn('U'); while (!w.g.looking) w.run(1)
        w.ms(4000); w.g.turn(RIGHT); w.cells(2.0)
        expect("a swipe from before the door is forgotten when he has looked round", 5, w.g.oy)
    }
    // 8. the shut sea is soft
    run {
        val rows = List(7) { if (it == 0) ".....@...." else ".........." }.joinToString("\n")
        val things = "button teal1 1 1\nsea teal1 7 1 10 7 7 4"
        val w = World(rows, things, dir = "D", notes = 5, how = "wall=0"); w.cells(3.0); w.turn('R'); w.ms(2500)
        expect("who turns towards the shut sea stands at its edge and keeps his notes", "6 4 5", "${w.g.ox} ${w.g.oy} ${w.g.notes}")
    }
    // 9. a spear in the very moment in which he looks at a new room for the first time
    run {
        var hit = ""
        for (k in 300 until 420) {
            val w = World(List(9) { y -> if (y == 4) "@" + ".".repeat(30) else ".".repeat(31) }.joinToString("\n"), "room hall 10 1 27 9 12 5 R 27 5", notes = 0, how = "wall=3 look=1")
            w.run(k); w.throwAt(11, -1, 'D')
            var n = 0; while (w.g.state == JourneyGame.State.PLAY && n++ < 600 && !(w.g.looking && w.g.state == JourneyGame.State.PLAY)) w.run(1)
            if (w.g.state != JourneyGame.State.FALLEN || !w.g.looking) continue
            w.ms(20000); hit = "${w.g.state}, since then ${w.g.now - w.g.overAt} ticks of 3700"; break
        }
        expect("game over is told, whatever he was doing", "", hit)
    }
}

/** What a finger does at the door of a new room, while he lies there after a fall, and before a pause, is not meant for what comes after. */
private fun fingers() {
    val zone = "name: a\ntitle: a|a\nsize: 60 18\nsaul: bush -\ngrid:\n" + List(18) { y -> if (y in 1..16) ".".repeat(60) else " ".repeat(60) }.joinToString("\n") +
        "\nthings:\nstart 2 8 R\nlamp 2 8 R\nroom r 12 1 44 15 12 8 R 44 8\ncrown 59 16\n"
    class Hand(how: String = "spears=0 wall=3") {
        val lines = ArrayList<String>()
        val s = JourneySession(listOf(zone), 1, JourneySession.Start(0, 3, 20), Settings.of(how), "test", "now") { lines.add(it) }
        val g get() = s.game
        private var t = 1000L; private var x = 600f; private var y = 200f
        init { s.turn(RIGHT, "key") }
        fun wait(ms: Int): Hand { repeat(ms / 16) { t += 16; s.frame(16.0) {} }; return this }
        fun door(): Hand { while (!g.looking) wait(16); return this }
        fun down(): Hand { x = 600f; y = 200f; s.down(t, x, y); return this }
        fun drag(d: Int, frames: Boolean = true): Hand {           // 70 dp in 96 ms
            val x0 = x; val y0 = y
            for (i in 1..12) { t += 8; x = x0 + dx(d) * 70f * i / 12; y = y0 + dy(d) * 70f * i / 12; s.move(t, x, y); if (frames && i % 2 == 0) s.frame(16.0) {} }
            return this
        }
        fun up(): Hand { s.up(t, x, y); return this }
        fun turns() = lines.count { "\"turn\"" in it }
    }
    expect("a swipe right behind the door of a new room is not heard, and sets him off no later either", "true true true true",
        (0..3).joinToString(" ") { d -> Hand().door().wait(80).down().drag(d).up().wait(2500).g.let { "${it.looking && it.ox == 12}" } })
    expect("... and two of them are no double tap", 0, Hand().door().down().drag(UP).up().wait(96).down().drag(UP).up().wait(300).s.marks)
    expect("... nor when the finger is lifted much later", "true true true true",
        (0..3).joinToString(" ") { d -> Hand().door().wait(80).down().drag(d).wait(1000).up().wait(1000).g.let { "${it.looking}" } })
    expect("... and a finger that is never lifted steers him with its next swipe, not with that one", "false 8 ${RIGHT}",
        Hand().door().wait(80).down().drag(UP).wait(1000).drag(RIGHT).wait(700).g.let { "${it.looking} ${it.oy} ${it.dir}" })
    // one row leads to the door: a turn asked for just before it could not be made there
    val row = zone.replace(".".repeat(60) + "\n", " ".repeat(13) + ".".repeat(47) + "\n").split('\n').mapIndexed { i, l -> if (i == 5 + 8) ".".repeat(60) else l }.joinToString("\n")
    val w = JourneySession(listOf(row), 1, JourneySession.Start(0, 3, 20), Settings.of("spears=0 wall=3"), "test", "now") {}
    w.turn(RIGHT, "key"); while (w.game.ticks < 10 * JourneyGame.STEP - 30) w.frame(16.0) {}
    w.turn(DOWN, "key"); while (!w.game.looking) w.frame(16.0) {}
    repeat(60) { w.frame(16.0) {} }; w.turn(RIGHT, "key"); repeat(60) { w.frame(16.0) {} }
    expect("a turn that still waited at the door is forgotten there", "8 true", "${w.game.oy} ${w.game.ox > 14}")
    expect("a swipe half a second behind it is heard", "${UP} ${RIGHT} ${DOWN}", listOf(UP, RIGHT, DOWN).joinToString(" ") { d -> Hand().door().wait(560).down().drag(d).up().wait(100).g.let { "${if (it.looking) -1 else it.dir}" } })
    val f = Hand("spears=0 wall=2 grace=0"); f.s.turn(UP, "key")
    while (f.g.state != JourneyGame.State.FALLEN) f.wait(16)
    f.wait(300).down().drag(UP).wait(1500)
    expect("what the finger did while he lay there does not steer him when he is up again", "WAIT 2,8 true 8", "${f.g.state} ${f.g.ox},${f.g.oy} " + f.drag(RIGHT).wait(300).g.let { "${it.ox > 2} ${it.oy}" })
    val p = Hand("spears=0 wall=3 look=0").wait(300); val n = p.turns()
    for (d in listOf(DOWN, UP, LEFT)) p.down().drag(d, false).up()        // the picture stands still: scenery is on its way
    p.down().drag(DOWN, false); p.s.up(0, 0f, 0f, true); p.s.forget()     // ... and then the game is paused
    expect("swipes from before a pause are not made after it", 0, p.wait(500).turns() - n)
    expect("... the next one is", DOWN, p.down().drag(DOWN).up().wait(100).g.dir)
}

// ------------------------------------------------------------------ what the reviewer of that reviewer found
private fun verified() {
    // Jericho, in a room of its own with ways of eleven cells on either side of the walls
    val rows = List(11) { y -> if (y in 4..6) ".".repeat(12) + "   " + ".".repeat(15) else if (y == 9) "@" + ".".repeat(29) else ".".repeat(30) }.joinToString("\n")
    fun walls(room: String = "room jericho 1 1 30 11 1 10 R 30 1\n") = World(rows, room + "laps red1 13 5 15 7 n=3\ngate red1 9 13 9 13 wall", notes = 0)
    fun to(w: World, d: Char, until: (JourneyGame) -> Boolean) { w.turn(d); var n = 0; while (!until(w.g) && n++ < 3000) w.run(1) }
    /** Rounds, each along these columns; [back]: down on the left, up on the right. */
    fun round(w: World, left: Int, right: Int, back: Boolean) {
        if (!back) { to(w, 'U') { it.oy <= 2 }; to(w, 'R') { it.ox >= right }; to(w, 'D') { it.oy >= 10 }; to(w, 'L') { it.ox <= left } }
        else { to(w, 'R') { it.ox >= right }; to(w, 'U') { it.oy <= 2 }; to(w, 'L') { it.ox <= left }; to(w, 'D') { it.oy >= 10 } }
    }
    fun horns(left: Int, right: Int, back: Boolean, n: Int = 4): String { val w = walls(); to(w, 'R') { it.ox >= left }; repeat(n) { if (!w.g.laps[0].on) round(w, left, right, back) }; return "${w.saw("lap")} ${w.g.laps[0].on}" }
    expect("around the walls: close to them, or along the room's outer walls, either way round", "3 true 3 true 3 true 3 true",
        "${horns(10, 18, false)} ${horns(10, 18, true)} ${horns(2, 30, false)} ${horns(2, 30, true)}")
    val about = walls(); to(about, 'R') { it.ox >= 10 }
    var n = 0; while (about.saw("lap") < 2 && n++ < 4) round(about, 10, 18, false)
    round(about, 10, 18, true); round(about, 10, 18, true)
    expect("... and whoever turns about after two of them has done the third within two more", "3 true", "${about.saw("lap")} ${about.g.laps[0].on}")
    val swing = walls(); to(swing, 'R') { it.ox >= 10 }
    repeat(6) { to(swing, 'R') { it.ox >= 18 }; to(swing, 'U') { it.oy <= 2 }; to(swing, 'R') { it.ox >= 20 }; to(swing, 'D') { it.oy >= 10 }; to(swing, 'L') { it.ox <= 10 }; to(swing, 'D') { it.oy >= 11 } }
    expect("... but to and fro is no round", "0 0", "${swing.saw("lap")} ${swing.g.laps[0].done}")
    val out = World(rows.split('\n').mapIndexed { y, r -> if (y == 9) r + "....." else r + "     " }.joinToString("\n"), "room jericho 1 1 30 11 1 10 R 30 1\nlaps red1 13 5 15 7 n=3\ngate red1 9 13 9 13 wall", notes = 0)
    to(out, 'R') { it.ox >= 10 }; round(out, 10, 18, true); round(out, 10, 18, true)
    val before = out.g.laps[0].done; to(out, 'R') { it.ox >= 33 }; val off = out.g.laps[0].let { "${it.done} ${kotlin.math.abs(it.turns)}" }
    expect("... and who goes out of the room keeps the rounds he has done", "$before $before.0", off)

    // with a painted start line the horn sounds when he crosses it, in whatever lane and whichever way he goes round
    fun lined(left: Int, right: Int, back: Boolean): String {
        val q = World(rows, "room jericho 1 1 30 11 1 10 R 30 1\nlaps red1 13 5 15 7 n=3 line=14,1\ngate red1 9 13 9 13 wall", notes = 0); to(q, 'R') { it.ox >= left }
        val at = ArrayList<String>(); var seen = 0
        for (n in 0 until 5) { if (q.g.laps[0].on) break
            for ((d, until) in (if (!back) listOf<Pair<Char, (JourneyGame) -> Boolean>>('U' to { it.oy <= 2 }, 'R' to { it.ox >= right }, 'D' to { it.oy >= 10 }, 'L' to { it.ox <= left })
                                else listOf<Pair<Char, (JourneyGame) -> Boolean>>('R' to { it.ox >= right }, 'U' to { it.oy <= 2 }, 'L' to { it.ox <= left }, 'D' to { it.oy >= 10 }))) {
                q.turn(d); var k = 0; while (!until(q.g) && k++ < 3000) { q.run(1); if (q.saw("lap") > seen) { seen = q.saw("lap"); at.add("${q.g.ox},${q.g.oy}") } } } }
        return at.joinToString(" ")
    }
    expect("the horn sounds at the painted line", "14,2 14,2 14,2 | 14,2 14,2 14,2 | 13,2 13,2 13,2 | 13,2 13,2 13,2", "${lined(10, 18, false)} | ${lined(2, 30, false)} | ${lined(10, 18, true)} | ${lined(2, 30, true)}")

    // a new world is reached, its lamp not yet: a fall there
    fun zone(name: String, things: String) = "name: $name\ntitle: $name|$name\nsize: 40 18\nsaul: bush -\ngrid:\n" + List(18) { y -> if (y in 7..9) ".".repeat(40) else " ".repeat(40) }.joinToString("\n") + "\nthings:\n$things\n"
    fun border(at: Int): JourneyGame {
        val g = JourneyGame(JourneyMap.load(listOf(zone("a", "start 1 8 R\nlamp 3 8 R\nbutton red1 6 7 to=6,9\ngate red1 12 7 12 9"), zone("b", "lamp 9 8 R\ncrown 39 8"))), 1, VW, VH)
        g.set(Settings.of("look=0 wait=0 wall=0 spears=0")); g.begin(0, 0, 30)
        while (g.ox < at) g.tick()
        g.turn(UP); repeat(500) { g.tick() }
        return g
    }
    expect("who falls in the first steps of a new world gets up at its lamp, and the old one's riddles stay solved", "b 49 true", border(41).let { "${it.map.zoneAt(it.ox).name} ${it.ox} ${it.gates[0].latched}" })
    expect("... and one step before it in the old one, where all is as it was", "a 3 false", border(38).let { "${it.map.zoneAt(it.ox).name} ${it.ox} ${it.gates[0].latched}" })

    // the giant who has fallen, and his bearer
    val field = List(7) { if (it == 3) "@" + ".".repeat(39) else ".".repeat(40) }.joinToString("\n")
    val things = "room one 1 1 8 7 2 4 R 8 4\nroom two 14 1 30 7 15 4 R 30 4\nsling 17 4\ngate white1 30 1 30 7\ngate white1 33 1 33 1 not\ntower 30 1 30 7 L 14 1 29 7 skin=goliath hits=1 felled=white1\ntwin 28 2 L same shield=0\nlamp 34 4 R\n" +
        "button red1 10 1 to=10,7 hold=1\ngate red1 12 1 12 7"
    val w = World(field, things, notes = 5, crown = "40 4"); val t = w.g.twins[0]
    w.cells(20.0); expect("one stone fells the giant, and his bearer runs", "true true", "${w.g.towers[0].on} ${t.gone}")
    w.turn('U'); w.cells(1.0); w.turn('L'); w.cells(16.0); w.turn('D'); w.cells(1.0); w.turn('R'); w.cells(14.0)
    expect("... and is not there again when David comes back from the room before", "test/two true true", "${w.g.room?.name} ${t.gone} ${w.saw("home") == 0}")
    val b = World(field, things, notes = 0, crown = "40 4").g; b.begin(1, 5, 20); b.events.clear()
    expect("from a lamp behind him: his gate is open, so he lies there, and his bearer has run", "true true true 0", "${b.gates[0].latched} ${b.towers[0].on} ${b.twins[0].gone} ${b.events.size}")
    expect("... a gate that his colour shuts is shut, and the button of a gate he has passed is down for good", "false true true", "${b.open(33, 1)} ${b.buttons[0].on} ${b.buttons[0].done}")
    val c = World(field, things, notes = 0, crown = "40 4").g; c.begin(JourneyGame.ROOMS + 1, 5, 20)
    expect("... but from the door of his room he stands", "false false false", "${c.gates[0].latched} ${c.towers[0].on} ${c.twins[0].gone}")
    val j = World(rows.replace("   ", "..."), "room jericho 1 1 20 11 1 10 R 20 1\nlaps red1 13 5 15 7 n=3\ngate red1 13 5 15 7 wall\nlamp 25 9 R", notes = 0, crown = "30 1").g; j.begin(1, 5, 20)
    expect("... and the walls of Jericho have fallen for whoever begins behind them", "true true 3", "${j.gates[0].latched} ${j.laps[0].on} ${j.laps[0].done}")

    // a run that begins at a room, for somebody who does not want rooms to wait
    fun start(look: Int): World = World("@..........", "room hall 4 1 11 1 5 1 R 11 1", how = "wall=0 look=$look").also { it.g.begin(JourneyGame.ROOMS, 5, 20, emptyList(), true); it.seen.clear() }
    expect("a run that begins at a room waits for the first swipe, whatever is set", "5 0 WAIT false 5 0 PLAY true",
        listOf(0, 1).joinToString(" ") { l -> start(l).let { s -> s.ms(3000); "${s.g.ox} ${s.g.bumps} ${s.g.state} ${s.g.looking}" } })
    expect("... and that sets him off", "true true", listOf(0, 1).joinToString(" ") { l -> start(l).let { s -> s.ms(1000); s.g.turn(RIGHT); s.cells(3.0); "${s.g.ox >= 7}" } })

    // a swipe that was meant for the way there
    val hall = List(9) { y -> if (y == 4) "@" + ".".repeat(30) else " ".repeat(11) + ".".repeat(16) }.joinToString("\n")
    fun door(first: Char?, then: Char, look: Int = 1): Int {
        val h = World(hall, "room hall 10 1 27 9 12 5 R 27 5", notes = 2, how = "wall=3 look=$look")
        while (!(h.g.ox == 11 && h.g.sinceBorder >= 16)) h.run(1)
        first?.let { h.turn(it) }; if (look == 1) { while (!h.g.looking) h.run(1); h.ms(4000); h.turn(then) }
        h.cells(2.0); return h.g.oy
    }
    expect("a swipe from before the door is forgotten when he has looked round; the next one counts; without a look it does, too", "5 5 3 4",
        "${door('U', 'R')} ${door(null, 'R')} ${door(null, 'U')} ${door('U', 'R', 0)}")

    // the shut sea is soft, also for whoever turns towards it
    val shore = List(7) { if (it == 0) ".....@...." else ".........." }.joinToString("\n")
    fun sea(how: String = "wall=0") = World(shore, "button teal1 1 1\nsea teal1 7 1 10 7 7 4 hold=2 close=0.2", dir = "D", notes = 5, how = how)
    val s = sea(); s.cells(3.0); s.turn('R'); s.ms(2500)
    expect("who turns towards the shut sea stands at its edge and keeps his notes", "6 4 5 0", "${s.g.ox} ${s.g.oy} ${s.g.notes} ${s.g.bumps}")
    s.turn('D'); s.cells(1.0); expect("... and goes on when he turns away", "6 5", "${s.g.ox} ${s.g.oy}")
    val p = sea(); p.cells(3.0); p.turn('R'); p.ms(1000); p.g.buttons[0].on = true; p.cells(2.0)
    expect("... or into it, as soon as it parts", true, p.g.ox >= 7 && p.g.notes == 5)

    // its button trodden on once more while it is parted: its time runs anew
    fun parted(again: Boolean): Int {
        val q = World(List(7) { if (it == 0) "@........." else ".........." }.joinToString("\n"), "button teal1 3 1\nsea teal1 7 1 10 7 7 4 hold=2 close=0.2", notes = 0, how = "wall=0")
        q.cells(4.0); q.turn('D'); q.cells(1.0); q.turn('L'); q.cells(2.0)
        if (again) { q.turn('U'); q.cells(1.0); q.turn('L') }           // over the button
        var n = 0; while (q.g.seas[0].t >= 0 && n++ < 4000) q.run(1)
        return q.g.now
    }
    val once = parted(false); val twice = parted(true)
    expect("a step on the sea's button while it is parted begins its time anew (it shut after ${once / 200.0} s, and after ${twice / 200.0} s)", true, twice - once in 60..260)
    // a spear in the very moment in which he looks at a new room for the first time
    fun hit(score: Int): World? {
        for (k in 300 until 420) {
            val h = World(List(9) { y -> if (y == 4) "@" + ".".repeat(30) else ".".repeat(31) }.joinToString("\n"), "room hall 10 1 27 9 12 5 R 27 5", notes = 0, score = score, how = "wall=3 look=1")
            h.run(k); h.throwAt(11, -1, 'D')
            var n = 0; while (h.g.state == JourneyGame.State.PLAY && n++ < 600 && !h.g.looking) h.run(1)
            if (h.g.state == JourneyGame.State.FALLEN && h.saw("look") == 1) return h
        }
        return null
    }
    val over = hit(0)!!; over.ms(20000); expect("game over is told, also when the last spear hits him in the door of a new room", "OVER true false", "${over.g.state} ${over.g.now - over.g.overAt > 3000} ${over.g.looking}")
    val up = hit(20)!!; up.ms(3000); expect("... with some score left he gets up at the lamp", "WAIT 1 false", "${up.g.state} ${up.g.ox} ${up.g.looking}")
    up.g.turn(RIGHT); up.cells(14.0); expect("... and looks at that room when he comes to it again", "true 2", "${up.g.looking} ${up.saw("look")}")

    // two more: "the room's door" for somebody who has gone back into the world before, and rooms he has left behind
    fun wide(name: String, things: String) = "name: $name\ntitle: $name|$name\nsize: 40 18\nsaul: bush -\ngrid:\n" + List(18) { y -> if (y in 7..9) ".".repeat(40) else " ".repeat(40) }.joinToString("\n") + "\nthings:\n$things\n"
    fun back(again: Int): String {
        val g = JourneyGame(JourneyMap.load(listOf(wide("a", "start 1 8 R\nlamp 3 8 R\nroom one 10 7 20 9 11 8 R 20 8"), wide("b", "lamp 3 8 R\nroom two 10 7 20 9 11 8 R 20 8\ncrown 39 8"))), 1, VW, VH)
        g.set(Settings.of("look=0 wait=0 wall=0 spears=0 again=$again")); g.begin(1, 0, 30, emptyList(), true)
        g.turn(UP); repeat(18) { g.tick() }; g.turn(LEFT); while (g.ox > 15) g.tick()
        g.turn(DOWN); repeat(600) { g.tick() }
        return "${g.map.zoneAt(g.ox).name} ${g.ox % 40} ${g.state}"
    }
    expect("who has gone back into the world before and falls there: at the furthest lamp, or at the door of that room if he wants it so", "b 3 WAIT, a 11 WAIT", "${back(0)}, ${back(1)}")
    val k = JourneyGame(JourneyMap.load(listOf(wide("a", "start 1 8 R\nlamp 3 8 R\nroom one 10 7 20 9 11 8 R 20 8"), wide("b", "lamp 3 8 R\nroom two 10 7 20 9 11 8 R 20 8\ncrown 39 8"))), 1, VW, VH)
    k.set(Settings.of("look=1 wait=0 spears=0")); k.begin(1, 0, 30, emptyList(), true)
    expect("rooms behind the lamp at which a run goes on are not new, those ahead are", "true false", k.rooms.joinToString(" ") { "${it.seen}" })
}
