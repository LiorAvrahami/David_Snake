package com.davidsnake.game.journey

import kotlin.math.abs
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sqrt
import kotlin.random.Random

/**
 * David's escape: the rules, free of Android and of drawing, so the same
 * code runs in the app, in the browser demo and in the desktop checks.
 *
 * Time runs in ticks of [TICK_MS] ms. Everything is decided by the map, the
 * seed, the view size and the turns with their ticks, so a run can be
 * replayed exactly.
 *
 * David moves on the grid but glides: the cell he counts as being in is the
 * one whose centre is nearest. A turn acts at once, from that cell ([turn]).
 * His tail (the notes) is his health: a spear takes [HURT] notes, a wall, an
 * edge or a closed gate that he runs into takes them all, unless he turns
 * away at once, and with none left he falls and gets up at the last lamp.
 * What he has passed stays open; the world itself is never reset.
 * The player may change some of this, and the view ([Settings]).
 */
class JourneyGame(val map: JourneyMap, val seed: Int, val viewW: Double, val viewH: Double) {

    companion object {
        const val TICK_MS = 5
        const val STEP = 36           // David: ticks per cell (180 ms, as the classic)
        const val SPEAR = 9           // a spear: ticks per cell (45 ms, as the classic)
        const val AIM = 63            // Saul stands and aims (315 ms, as the classic)
        const val THROW = 90          // Saul holds the throw pose (450 ms, as the classic)
        const val LINGER = 170        // Saul stays a little after the throw
        const val WANT = 60           // a turn that can't be made yet is kept this long (300 ms)
        const val LATE = 31           // up to here (of STEP) a turn may still go back to the cell just passed
        const val HURT = 3            // notes a spear costs
        const val SAFE = 260          // untouchable after a hit
        const val FALL = 250          // from the fall to getting up
        const val RISE_NOTES = 3      // notes David gets up with
        const val STAR_HOLD = 2600    // a star stays lit this long
        const val REGROW = 1200       // a harp grows back after this
        private const val CAP = 2048  // trail memory (cells)
    }

    enum class State { WAIT, PLAY, FALLEN, WON }

    var how = Settings.STANDARD; private set
    /** The player wants it that way from now on. */
    fun set(s: Settings) {
        how = s
        camera.set(s)
    }

    private val rng = Random(seed)
    var state = State.WAIT; private set
    var now = 0; private set
    val events = ArrayList<Event>()
    private fun emit(kind: String, x: Double, y: Double, tag: String = "", n: Int = 0) {
        events.add(Event(kind, x, y, tag, n))
    }

    // -------------------------------------------------------- the world's things

    /** The channels, by their zone's name and their own ("palace/red1"). */
    val channels = LinkedHashMap<String, Channel>()
    val buttons = ArrayList<Button>()
    val plates = ArrayList<Plate>()
    val gates = ArrayList<Gate>()
    val bridges = ArrayList<Bridge>()
    val sheep = ArrayList<Sheep>()
    val harps = ArrayList<Harp>()
    val lamps = ArrayList<Lamp>()
    val portals = ArrayList<Portal>()
    val targets = ArrayList<Target>()
    /** Everything that may have a countdown. */
    val timed: List<Timed> get() = buttons + targets
    val stars = ArrayList<Star>()
    val towers = ArrayList<Tower>()
    val seas = ArrayList<SeaPath>()
    val attacks = ArrayList<Attack>()
    val frames = ArrayList<Frame>()
    val darks = ArrayList<Region>()
    private val gaps = ArrayList<Region>()
    var harpRoom: HarpRoom? = null; private set
    var crownX = -1; private set
    var crownY = -1; private set
    var startX = 0; private set
    var startY = 0; private set
    var startDir = UP; private set

    private val gateAt = HashMap<Int, Gate>()
    private val bridgeAt = HashMap<Int, Bridge>()
    private val buttonAt = HashMap<Int, Button>()
    private val portalAt = HashMap<Int, Portal>()
    private val targetAt = HashMap<Int, Target>()
    private val seaAt = HashMap<Int, SeaPath>()
    private val harpAt = HashMap<Int, Harp>()

    private fun id(x: Int, y: Int) = y * map.w + x
    private fun channel(s: Spec) = channels.getOrPut("${s.zone.name}/${s.args[0]}") { Channel(s.args[0]) }
    /** The channel that a thing of the zone file names. */
    fun channelOf(z: Zone, name: String): Channel = if (name == "crown") crowned else channels["${z.name}/$name"]!!

    /** On once he has the crown: for pictures (decor's on=crown). */
    val crowned = Channel("crown").also { it.sources.add(object : Source {
        override val on get() = state == State.WON
        override val onAt get() = wonAt
    }) }

    /** Steps to the crown from every cell (-1: no way), gates and bridges
     *  taken as open. The way forward is down this slope. */
    val toGoal: IntArray

    val camera: Camera

    init {
        val portalWaiting = HashMap<String, Portal>()
        // a zone tried out on its own has no start: it begins at its left end
        map.tile.indices.filter { map.tile[it] == FLOOR }.minByOrNull { it % map.w }?.let { first ->
            val column = (0 until map.h).filter { map.at(first % map.w, it) == FLOOR && it >= first / map.w }
            startX = first % map.w; startY = column[minOf(column.size - 1, 1)]; startDir = RIGHT
        }
        for (s in map.specs) when (s.kind) {
            "start" -> { startX = s.cx(0); startY = s.cy(1); startDir = "URDL".indexOf(s.args[2]) }
            "harproom" -> harpRoom = HarpRoom(s.cx(0), s.cy(1), s.cx(2), s.cy(3))
            "harp" -> addHarp(Harp(s.cx(0), s.cy(1), s.has("regrow")))
            "button" -> Button(s.cx(1), s.cy(2), channel(s), (s.num("hold", 0.0) * 200).toInt()).also {
                buttons.add(it); it.ch.sources.add(it); buttonAt[id(it.x, it.y)] = it
            }
            "plate" -> Plate(s.cx(1), s.cy(2), channel(s)).also {
                plates.add(it); it.ch.sources.add(it)
            }
            "gate" -> addGate(Gate(s.cx(1), s.cy(2), s.cx(3), s.cy(4), channel(s), 0,
                if (s.has("h")) false else if (s.has("v")) true else s.int(1) == s.int(3)))
            "sockets" -> addGate(Gate(s.cx(1), s.cy(2), s.cx(3), s.cy(4), null, s.int(0),
                if (s.has("h")) false else if (s.has("v")) true else s.int(1) == s.int(3)))
            "bridge" -> Bridge(s.cx(1), s.cy(2), s.cx(3), s.cy(4), "URDL".indexOf(s.args[5]), channel(s)).also {
                bridges.add(it)
                for (y in it.y0..it.y1) for (x in it.x0..it.x1) bridgeAt[id(x, y)] = it
            }
            "sheep" -> sheep.add(s.opts["plate"]?.split(',').let { p ->
                if (p == null || p[0] == "-") Sheep(s.cx(0), s.cy(1)) else Sheep(s.cx(0), s.cy(1), p[0].toInt() + s.zone.x0, p[1].toInt())
            })
            "gong", "rope" -> Target(s.cx(1), s.cy(2), channel(s), s.kind == "rope", s.has("v"), (s.num("hold", 0.0) * 200).toInt()).also {
                targets.add(it); it.ch.sources.add(it); targetAt[id(it.x, it.y)] = it
            }
            "star" -> Star(s.cx(1), s.cy(2), channel(s), stars.size).also {
                stars.add(it); it.ch.sources.add(it)
            }
            "tower" -> towers.add(Tower(s.cx(0), s.cy(1), s.cx(2), s.cy(3), "URDL".indexOf(s.args[4]),
                s.cx(5), s.cy(6), s.cx(7), s.cy(8)))
            "portal" -> Portal(s.cx(1), s.cy(2), s.args[0]).also {
                portals.add(it); portalAt[id(it.x, it.y)] = it
                val o = portalWaiting.remove(it.color)
                if (o == null) portalWaiting[it.color] = it else { it.other = o; o.other = it }
            }
            "sea" -> addSea(s)
            "lamp", "post" -> lamps.add(Lamp(s.cx(0), s.cy(1), "URDL".indexOf(s.args[2]), lamps.size, s.kind == "post"))
            "crown" -> { crownX = s.cx(0); crownY = s.cy(1) }
            "attack" -> {
                val lead = (s.opts["lead"] ?: "1-5").split('-')
                attacks.add(Attack(s.cx(0), s.cy(1), s.cx(2), s.cy(3), s.num("every", 3.0),
                    s.num("max", 1.0).toInt(), s.num("burst", 1.0).toInt(),
                    lead[0].toInt(), lead.last().toInt(), s.num("along", 0.3), s.num("first", 1.0)))
            }
            "frame" -> frames.add(Frame(s.cx(0), s.cy(1), s.cx(2), s.cy(3),
                s.args[4].toDouble() + s.zone.x0, s.args[5].toDouble()))
            "dark" -> darks.add(Region(s.cx(0), s.cy(1), s.cx(2), s.cy(3)))
            "gaps" -> gaps.add(Region(s.cx(1), s.cy(2), s.cx(3), s.cy(4), s.args[0]))
            else -> Unit      // things only the painter or the scene reads
        }
        require(portalWaiting.isEmpty()) { "a portal without its twin: ${portalWaiting.keys}" }
        if (crownX < 0) {
            // a zone tried out on its own: the way goes to its right end
            val end = map.tile.indices.filter { map.tile[it] == FLOOR }.maxByOrNull { it % map.w }!!
            crownX = end % map.w; crownY = end / map.w
        }
        toGoal = slope()
        camera = Camera(this)
    }

    private fun addHarp(h: Harp) { harps.add(h); harpAt[id(h.x, h.y)] = h }

    private fun addGate(g: Gate) {
        gates.add(g)
        for (y in g.y0..g.y1) for (x in g.x0..g.x1) gateAt[id(x, y)] = g
    }

    private fun addSea(s: Spec) {
        val sea = SeaPath(channel(s), (s.num("hold", 3.0) * 200).toInt(), (s.num("close", 0.22) * 200).toInt())
        // the path is every gap cell of the rectangle marked with ',' neighbours: walk it from its start
        val x0 = s.cx(1); val y0 = s.cy(2); val x1 = s.cx(3); val y1 = s.cy(4)
        val sx = s.cx(5); val sy = s.cy(6)
        val seen = HashMap<Int, Int>()
        val q = ArrayDeque<Int>()
        q.addLast(id(sx, sy)); seen[id(sx, sy)] = 0
        while (q.isNotEmpty()) {
            val c = q.removeFirst()
            val cx = c % map.w; val cy = c / map.w
            sea.cells.add(c); sea.k[c] = seen[c]!!
            seaAt[c] = sea
            for (d in 0..3) {
                val nx = cx + dx(d); val ny = cy + dy(d)
                if (nx !in x0..x1 || ny !in y0..y1 || map.at(nx, ny) != FLOOR) continue
                val n = id(nx, ny)
                if (n in seen) continue
                seen[n] = seen[c]!! + 1
                q.addLast(n)
            }
        }
        sea.len = sea.k.values.max() + 1
        seas.add(sea)
    }

    /** A cell somebody can stand on at some time. */
    fun isPath(x: Int, y: Int): Boolean =
        map.at(x, y) == FLOOR || (map.at(x, y) == GAP && id(x, y) in bridgeAt)

    fun gateOn(x: Int, y: Int): Gate? = gateAt[id(x, y)]
    fun bridgeOn(x: Int, y: Int): Bridge? = bridgeAt[id(x, y)]
    fun seaOn(x: Int, y: Int): SeaPath? = seaAt[id(x, y)]

    private fun slope(): IntArray {
        val d = IntArray(map.w * map.h) { -1 }
        if (crownX < 0) return d
        val q = ArrayDeque<Int>()
        q.addLast(id(crownX, crownY)); d[id(crownX, crownY)] = 0
        while (q.isNotEmpty()) {
            val c = q.removeFirst()
            val cx = c % map.w; val cy = c / map.w
            for (k in 0..3) {
                val nx = cx + dx(k); val ny = cy + dy(k)
                if (!isPath(nx, ny)) continue
                val n = id(nx, ny)
                if (d[n] >= 0) continue
                d[n] = d[c] + 1
                q.addLast(n)
            }
            portalAt[c]?.let {
                val n = id(it.other.x, it.other.y)
                if (d[n] < 0) { d[n] = d[c] + 1; q.addLast(n) }
            }
        }
        return d
    }

    fun goalAt(x: Int, y: Int): Int = if (map.inside(x, y)) toGoal[id(x, y)] else -1

    /** The cell can be walked on right now (sheep and the own tail aside). */
    fun open(x: Int, y: Int): Boolean {
        if (!map.inside(x, y)) return false
        val i = id(x, y)
        return when (map.tile[i]) {
            FLOOR -> (gateAt[i]?.passable ?: true) && (seaAt[i]?.dry(i) ?: true)
            GAP -> bridgeAt[i]?.passable(x, y) ?: false
            else -> false
        }
    }

    private fun sheepOn(x: Int, y: Int): Sheep? = sheep.firstOrNull { it.x == x && it.y == y }

    private fun pushable(s: Sheep, d: Int): Boolean {
        val x = s.x + dx(d); val y = s.y + dy(d)
        return s.hop == 0 && open(x, y) && gateAt[id(x, y)] == null && sheepOn(x, y) == null &&
            noteOn(x, y) < 0 && portalAt[id(x, y)] == null && bridgeAt[id(x, y)] == null
    }

    private fun canEnter(x: Int, y: Int, d: Int): Boolean =
        open(x, y) && (sheepOn(x, y)?.let { pushable(it, d) } ?: true)

    // ------------------------------------------------------------------- David

    // The cells he has been in, in order (a ring): trX/trY, and the length of
    // the way up to each (a portal's jump adds none).
    private val trX = IntArray(CAP)
    private val trY = IntArray(CAP)
    private val trS = IntArray(CAP)
    private var last = 0                 // the cell he is in
    private var base = 0                 // the cell this step started from: last, or the one before it
    private var root = 0                 // the first cell since he got up
    private var prog = 0                 // ticks into the step, 0..STEP-1
    var dir = UP; private set
    private var turnedAt = -1            // the cell (trail index) of the last turn

    /** Notes behind him, and the most he ever had. */
    var notes = 0; private set
    var harpsTaken = 0; private set
    var falls = 0; private set
    var hits = 0; private set
    var playTicks = 0; private set
    private var safeUntil = 0
    var fellAt = -1; private set
    var wonAt = -1; private set
    var grewAt = -9999; private set
    /** ticks he has been standing against something */
    var still = 0; private set
    /** How often he ran into a wall. */
    var bumps = 0; private set

    /** The cell he is in. */
    val ox: Int get() = trX[last and (CAP - 1)]
    val oy: Int get() = trY[last and (CAP - 1)]
    val safe: Boolean get() = now < safeUntil
    /** Ticks since he crossed into the cell he is in. */
    val sinceBorder: Int get() = if (base == last) prog + STEP / 2 else prog - STEP / 2

    // what is seen: the head glides after the rules' position, the body after the head
    var headX = 0.0; private set
    var headY = 0.0; private set
    var headAng = 0.0; private set
    var bodyS = 0.0; private set
    private var offX = 0.0
    private var offY = 0.0
    var prevHeadX = 0.0; private set
    var prevHeadY = 0.0; private set
    var prevHeadAng = 0.0; private set
    var prevBodyS = 0.0; private set

    private val want = ArrayList<Int>()
    private var wantUntil = 0
    private var fold = -1               // where on his way he turned back in a blind lane, while his tail still comes towards him

    /** The heading the next swipe is judged against: the last turn waiting,
     *  or the way he goes. */
    val intendedDir: Int get() = if (want.isNotEmpty()) want.last() else dir
    val hasTail: Boolean get() = notes > 0

    /** Free cells ahead in [d], up to 6 (0: something right there). */
    fun room(d: Int): Int {
        var n = 0
        var x = ox; var y = oy
        while (n < 6) {
            x += dx(d); y += dy(d)
            if (!open(x, y) || noteOn(x, y) >= 0) break
            n++
        }
        return n
    }

    private fun push(x: Int, y: Int, jump: Boolean) {
        val s = trS[last and (CAP - 1)]
        last++
        val i = last and (CAP - 1)
        trX[i] = x; trY[i] = y; trS[i] = if (jump) s else s + 1
    }

    private fun putDavid(x: Int, y: Int, d: Int, n: Int) {
        last++
        val i = last and (CAP - 1)
        trX[i] = x; trY[i] = y; trS[i] = trS[(last - 1) and (CAP - 1)] + 100
        base = last; root = last
        prog = 0; dir = d; turnedAt = -1
        notes = n
        want.clear()
        fold = -1
        offX = 0.0; offY = 0.0
        headX = x.toDouble(); headY = y.toDouble(); headAng = d * 90.0
        bodyS = trS[i].toDouble()
        prevHeadX = headX; prevHeadY = headY; prevHeadAng = headAng; prevBodyS = bodyS
        still = 0
    }

    /** Which note lies in a cell (0 right behind him), or -1. */
    fun noteOn(x: Int, y: Int): Int {
        val s0 = trS[last and (CAP - 1)]
        var i = last - 1
        while (i >= root) {
            val k = i and (CAP - 1)
            val n = s0 - trS[k] - 1
            if (n >= notes) return -1
            if (n >= 0 && trX[k] == x && trY[k] == y) return n
            i--
        }
        return -1
    }

    /** Runs over the cells his notes lie in. */
    private inline fun eachNoteCell(f: (Int, Int) -> Unit) {
        val s0 = trS[last and (CAP - 1)]
        var i = last - 1
        while (i >= root) {
            val k = i and (CAP - 1)
            if (s0 - trS[k] - 1 >= notes) return
            f(trX[k], trY[k])
            i--
        }
    }

    /** Where the point [s] of his way lies: x, y and size (0 while inside a
     *  portal, or not yet unrolled after getting up). */
    fun wayPoint(s: Double, out: DoubleArray) {
        var i = min(last, base + 1)
        while (i > root && trS[i and (CAP - 1)] > s) i--
        // i: the last cell of the way at or before s
        while (i + 1 <= last && trS[(i + 1) and (CAP - 1)] <= s) i++
        val k = i and (CAP - 1)
        val f = s - trS[k]
        if (f < 0) {                       // before the lamp he got up at
            out[0] = trX[k].toDouble(); out[1] = trY[k].toDouble(); out[2] = 0.0
            return
        }
        val x: Double
        val y: Double
        if (i < last) {
            val j = (i + 1) and (CAP - 1)
            x = trX[k] + (trX[j] - trX[k]) * f
            y = trY[k] + (trY[j] - trY[k]) * f
        } else {
            x = trX[k] + dx(dir) * f
            y = trY[k] + dy(dir) * f
        }
        out[0] = x; out[1] = y
        out[2] = if (portals.isEmpty()) 1.0 else portalSize(x, y)
    }

    /** Things shrink into a portal's centre and grow out of it. */
    fun portalSize(x: Double, y: Double): Double {
        for (p in portals) {
            val d = abs(x - p.x) + abs(y - p.y)
            if (d < 1.0) return max(0.3, d)
        }
        return 1.0
    }

    /** A turn from the player (a screen direction). It is made at once if
     *  it can be, else kept a moment for the next chance (and a moment
     *  longer when he asks for it again). */
    fun turn(d: Int) {
        if (state == State.WAIT) {
            state = State.PLAY
            if (upAt >= 0) safeUntil = now + SAFE
        }
        if (state != State.PLAY) return
        if (d == intendedDir) {
            if (want.size == 1) wantUntil = now + WANT
            return
        }
        if (want.size == 2) want.removeAt(1)
        // the turn that waits is not wanted any more: he asks for the opposite
        // one, or it was one back along his own tail
        if (want.size == 1 && (want[0] == (d + 2) % 4 || want[0] == (dir + 2) % 4)) want.clear()
        if (want.isEmpty() || want[0] == d) wantUntil = now + WANT
        if (want.isEmpty() || want[0] != d) want.add(d)
        steer()
    }

    /** Makes the waiting turns that can be made now. */
    private fun steer() {
        while (want.isNotEmpty()) {
            val d = want[0]
            if (d == dir && turnedAt != last || now > wantUntil) {
                want.removeAt(0)
                wantUntil = now + WANT
                continue
            }
            val x = ox; val y = oy
            val aheadOpen = prog > 0 || canEnter(x + dx(dir), y + dy(dir), dir)
            // one turn per cell, so that two quick ones make a corner, not a knot
            if (turnedAt == last && aheadOpen) return
            // back along his own tail is no turn; a swipe back comes as two
            // turns, and if the first runs into a wall the other side will do
            var t = d
            if (want.size == 2 && want[1] == (dir + 2) % 4 && !free(x, y, t)) {
                val o = (t + 2) % 4
                if (free(x, y, o)) { t = o; want[0] = o }
            }
            if (free(x, y, t)) { bend(last, t); continue }
            if (base == last - 1) {
                // just past an opening: take it, going back to its cell
                val k = base and (CAP - 1)
                if (prog <= LATE && turnedAt != base && trS[last and (CAP - 1)] != trS[k] &&
                    free(trX[k], trY[k], t)) {
                    last = base
                    bend(last, t)
                    continue
                }
            }
            val back = (dir + 2) % 4
            if (!aheadOpen && stuck(x, y)) {
                // nowhere else to go: over his own notes
                if (t != back && canEnter(x + dx(t), y + dy(t), t)) { bend(last, t); continue }
                if (want.last() == back && canEnter(x + dx(back), y + dy(back), back) &&
                    (1..3 step 2).none { val o = (dir + it) % 4; canEnter(x + dx(o), y + dy(o), o) }) {
                    // the end of a lane one cell wide: he turns on the spot, and
                    // his tail comes after him, past itself
                    while (want.size > 1) want.removeAt(0)
                    fold = trS[last and (CAP - 1)]
                    bend(last, back)
                    continue
                }
            }
            return
        }
    }

    /** He can turn from cell (x, y) to [d]: open there, and none of his notes. */
    private fun free(x: Int, y: Int, d: Int): Boolean {
        val nx = x + dx(d); val ny = y + dy(d)
        if (!canEnter(nx, ny, d)) return false
        val n = noteOn(nx, ny)
        return n < 0 || (n == notes - 1 && n > 0)
    }

    private fun stuck(x: Int, y: Int): Boolean = (0..3).none { free(x, y, it) }

    private fun bend(at: Int, d: Int) {
        val k = at and (CAP - 1)
        base = at; last = at
        prog = 0
        dir = d
        turnedAt = at
        offX = headX - trX[k]
        offY = headY - trY[k]
        want.removeAt(0)
        wantUntil = now + WANT
        emit("turn", headX, headY, n = d)
    }

    private fun walk() {
        steer()
        val nx = trX[base and (CAP - 1)] + dx(dir)
        val ny = trY[base and (CAP - 1)] + dy(dir)
        if (prog == 0) {
            if (!canEnter(nx, ny, dir)) {
                if (still++ == 0) {
                    emit("stop", headX, headY)
                    sheepOn(nx, ny)?.let { it.noAt = now; if (now - it.bleatAt > 100) { it.bleatAt = now; emit("bleat", it.x.toDouble(), it.y.toDouble()) } }
                }
                // a sheep is soft, and so is the water he waits at; anything else hurts when he does not turn away at once
                if (sheepOn(nx, ny) == null && seaAt[id(nx, ny)] == null && still > how["grace"] * 200) bump()
                return
            }
            sheepOn(nx, ny)?.let { shove(it, dir) }
            still = 0
        }
        prog++
        if (base == last && prog * 2 >= STEP) {
            push(nx, ny, false)
            arrive(nx, ny)
            if (state != State.PLAY) return
        }
        if (prog >= STEP) {
            prog = 0
            base = last
            val p = portalAt[id(ox, oy)]
            if (p != null && (last - 1 < root || trS[(last - 1) and (CAP - 1)] != trS[last and (CAP - 1)])) {
                emit("portal", p.x.toDouble(), p.y.toDouble(), p.color)
                push(p.other.x, p.other.y, true)
                base = last
                offX = 0.0; offY = 0.0
                headX = p.other.x.toDouble(); headY = p.other.y.toDouble()
                prevHeadX = headX; prevHeadY = headY
                emit("portalOut", headX, headY, p.color)
            }
        }
    }

    private fun shove(s: Sheep, d: Int) {
        s.px = s.x; s.py = s.y
        s.x += dx(d); s.y += dy(d)
        s.hop = STEP
        s.face = d
        s.alone = 0
        if (now - s.bleatAt > 300) { s.bleatAt = now; emit("bleat", s.x.toDouble(), s.y.toDouble()) }
    }

    /** He is in a new cell. */
    private fun arrive(x: Int, y: Int) {
        val fx = x.toDouble(); val fy = y.toDouble()
        // over his own tail: it is cut there, except on the way back out of a blind lane
        val n = noteOn(x, y)
        if (fold >= 0 && n != 2 * (trS[last and (CAP - 1)] - fold) - 1) fold = -1
        if (n >= 0 && fold < 0) {
            scatter(n)
            emit("cut", fx, fy, n = n)
        }
        val h = harpAt[id(x, y)]
        if (h != null && !h.taken) {
            h.taken = true; h.takenAt = now
            notes++
            harpsTaken++
            grewAt = now
            emit("harp", fx, fy, n = notes)
            if (h.bornAt < 0) { harps.remove(h); harpAt.remove(id(x, y)) }
        }
        buttonAt[id(x, y)]?.let {
            if (!it.on) { it.on = true; it.onAt = now; emit("button", fx, fy, it.ch.name) }
            else if (it.runs && now - it.onAt > STEP) { it.onAt = now; emit("button", fx, fy, it.ch.name) }      // once more from the top
        }
        val gate = gateAt[id(x, y)]; val bridge = bridgeAt[id(x, y)]
        if (gate?.ch != null && !gate.latched) { gate.latched = true; settle(gate.ch) }
        if (bridge != null && !bridge.latched) { bridge.latched = true; settle(bridge.ch) }
        // a world's lamp is lit by whoever comes past it; any other by whoever comes near
        for (l in lamps) if (!l.lit && burns(l) && (abs(l.x - x) <= 2 && abs(l.y - y) <= 2 || !l.post && x >= l.x && map.zoneAt(x) === map.zoneAt(l.x))) {
            l.lit = true; l.litAt = now
            emit("lamp", l.x.toDouble(), l.y.toDouble())
        }
        for (s in stars) if (s.x == x && s.y == y && !(s.on && s.ch.on)) {
            if (!s.on) emit("star", fx, fy, n = s.ch.lit + 1)
            s.on = true; s.onAt = now
        }
        if (x == crownX && y == crownY) {
            state = State.WON
            wonAt = now
            emit("crown", fx, fy)
        }
    }

    /** He has passed one of the things that [ch] opens: if that was the last, its buttons stay down for good. */
    private fun settle(ch: Channel) {
        if (ch.done || gates.any { it.ch === ch && !it.latched } || bridges.any { it.ch === ch && !it.latched } || seas.any { it.ch === ch }) return
        ch.done = true
        for (b in timed) if (b.ch === ch) b.on = true
        if (timed.any { it.ch === ch && it.hold > 0 } && state == State.PLAY) emit("passed", headX, headY, ch.name)
    }

    /** How long a countdown is, in ticks: as the zone has it, or as the player wants it. */
    fun holdOf(b: Timed): Int = (b.hold * how["clock"] / 100).toInt()
    /** What is left of a countdown, 1..0. */
    fun left(b: Timed): Double = if (!b.runs) 1.0 else max(0.0, 1 - (now - b.onAt) / holdOf(b).toDouble())

    /** This checkpoint is there: one in every world, or all of them. */
    fun burns(l: Lamp): Boolean = !l.post || how.yes("lamps")

    /** The notes from [n] on fly off. */
    private fun scatter(n: Int) {
        val p = DoubleArray(3)
        for (i in n until notes) {
            wayPoint(bodyS - (i + 1), p)
            if (p[2] > 0) emit("noteLost", p[0], p[1])
        }
        notes = n
    }

    private fun glide() {
        prevHeadX = headX; prevHeadY = headY; prevHeadAng = headAng; prevBodyS = bodyS
        if (state != State.PLAY) return
        walk()
        val k = base and (CAP - 1)
        offX *= 0.89; offY *= 0.89
        headX = trX[k] + dx(dir) * prog / STEP.toDouble() + offX
        headY = trY[k] + dy(dir) * prog / STEP.toDouble() + offY
        val s = trS[k] + prog / STEP.toDouble()
        if (bodyS < s) bodyS += min(s - bodyS, 1.0 / STEP + (s - bodyS) * 0.08)
        var da = (dir * 90.0 - headAng) % 360.0
        if (da > 180) da -= 360.0
        if (da < -180) da += 360.0
        headAng += da * 0.13
    }

    private fun hurt(from: Int) {
        if (now < safeUntil || state != State.PLAY) return
        hits++
        if (notes == 0) {
            riseNotes = RISE_NOTES
            falls++
            fall()
            emit("fall", headX, headY, n = from)
            return
        }
        scatter(max(0, notes - HURT))
        safeUntil = now + SAFE
        emit("hurt", headX, headY, n = from)
    }

    /** He ran into a wall, and did not turn away in time. */
    private fun bump() {
        val wall = how.word("wall")
        if (wall == Settings.STOP || now < safeUntil || state != State.PLAY) return
        bumps++
        emit("bump", headX + 0.45 * dx(dir), headY + 0.45 * dy(dir), n = notes)
        if (notes == 0 || wall == Settings.DEAD) {
            scatter(0)
            riseNotes = RISE_NOTES
            falls++
            fall()
            emit("fall", headX, headY, n = dir)
            return
        }
        scatter(if (wall == Settings.HALF) notes / 2 else 0)
        safeUntil = now + SAFE
    }

    private fun fall() {
        state = State.FALLEN
        fellAt = now
        ashore = null
        want.clear()
    }

    /** A lamp's name, to keep a place by: its number changes whenever a world gets another one. */
    fun nameOf(l: Lamp): String = map.zoneAt(l.x).let { z -> "${z.name}:${lamps.filter { it.x in z.x0 until z.x0 + z.w }.indexOf(l)}" }

    /** The number of the lamp with this name (or of the world's first one), or -1.
     *  A mere number was kept by the first versions, which had more of them;
     *  the last world's was mostly from jumping there to try it, so it doesn't count. */
    fun lampNamed(name: String): Int {
        name.toIntOrNull()?.let { n ->
            return if (n !in 0..23) -1 else lampNamed(if (n < 4) "palace" else if (n < 10) "gardens" else if (n < 17) "desert" else "sea")
        }
        val z = map.zones.firstOrNull { it.name == name.substringBefore(':') } ?: return -1
        val there = lamps.filter { it.x in z.x0 until z.x0 + z.w }
        return (there.getOrNull(name.substringAfter(':', "0").toIntOrNull() ?: 0) ?: there.firstOrNull())?.order ?: -1
    }

    /** The lamp he gets up at: the furthest one lit. */
    val lamp: Lamp? get() = lamps.lastOrNull { it.lit && burns(it) }
    /** ... but the sea washes him back to where he set out. */
    private var ashore: Lamp? = null

    private var riseNotes = RISE_NOTES
    /** When he last got up at a lamp. */
    var upAt = -1; private set

    private fun getUp() {
        val l = ashore ?: lamp
        if (l != null) putDavid(l.x, l.y, l.dir, riseNotes) else putDavid(startX, startY, startDir, 0)
        // the way lies before him again, and so do its harps
        if (ashore == null) for (h in harps) if (h.taken && noteOn(h.x, h.y) < 0) { h.taken = false; h.bornAt = now }
        camera.jump()
        upAt = now
        sauls.clear(); spears.clear()
        for (t in towers) { t.saul = null; t.wait = 200 }
        for (s in seas) if (s.t >= 0) resetSea(s)
        attackWait = 300
        safeUntil = 0
        state = State.WAIT             // until the player is ready again
        emit("up", headX, headY)
    }

    // ------------------------------------------------------------------ things

    /** Somebody or something is in the cell (David, the cell he is
     *  entering, his notes, a sheep). */
    private fun busy(x: Int, y: Int): Boolean {
        if (ox == x && oy == y) return true
        if (prog > 0) {
            val k = base and (CAP - 1)
            if (trX[k] == x && trY[k] == y) return true
            if (trX[k] + dx(dir) == x && trY[k] + dy(dir) == y) return true
        }
        return noteOn(x, y) >= 0 || sheepOn(x, y) != null
    }

    private fun thingsTick() {
        for (p in plates) {
            val on = (ox == p.x && oy == p.y) || noteOn(p.x, p.y) >= 0 || sheepOn(p.x, p.y) != null
            if (on != p.on) {
                p.on = on
                if (on) p.onAt = now
                emit(if (on) "plateOn" else "plateOff", p.x.toDouble(), p.y.toDouble(), p.ch.name)
            }
        }
        for (s in stars) if (s.on && !s.ch.on && now - s.onAt > STAR_HOLD) {
            s.on = false
            emit("starOff", s.x.toDouble(), s.y.toDouble())
        }
        for (b in timed) if (b.runs) {
            val left = holdOf(b) - (now - b.onAt)
            if (left <= 0) { b.on = false; emit("buttonUp", b.x.toDouble(), b.y.toDouble(), b.ch.name) }
            // the clock ticks, and faster towards the end
            else if (left % (if (left <= 600) 100 else 200) == 0) emit("clock", b.x.toDouble(), b.y.toDouble(), b.ch.name, left / 100)
        }
        for (g in gates) gateTick(g)
        for (b in bridges) bridgeTick(b)
        for (s in sheep) sheepTick(s)
        for (h in harps) if (h.taken && h.regrow && now - h.takenAt > REGROW &&
            (abs(ox - h.x) > 1 || abs(oy - h.y) > 1) && noteOn(h.x, h.y) < 0) {
            h.taken = false; h.bornAt = now
            emit("harpBack", h.x.toDouble(), h.y.toDouble())
        }
        harpRoom?.let { harpRoomTick(it) }
        for (s in seas) seaTick(s)
    }

    private fun gateTick(g: Gate) {
        val gx = (g.x0 + g.x1) / 2.0; val gy = (g.y0 + g.y1) / 2.0
        if (g.need > 0) {
            if (g.latched) g.target = true
            else {
                val near = harpRoom != null && g === gates[0] || abs(ox - gx) + abs(oy - gy) < 9
                val f = if (near) min(notes, g.need) else 0
                // one socket at a time, so that they are seen filling
                // (the great door in time for somebody who walks straight up to it)
                if (f != g.filled && now - g.filledAt > (if (f <= g.filled) 6 else if (g.need > 6) 13 else 22) && (f < g.filled || now - grewAt > 46)) {
                    g.filled += if (f > g.filled) 1 else -1
                    g.filledAt = now
                    if (f >= g.filled && f > 0) emit("socket", gx, gy, n = g.filled)
                }
                if (g.filled >= g.need && now - g.filledAt > 60) {
                    g.latched = true
                    g.target = true
                    emit("gateOpen", gx, gy, "gold")
                    if (g === gates[0]) harpRoom?.let { r ->
                        for (h in harps.filter { it.x in r.x0..r.x1 && it.y in r.y0..r.y1 && !it.taken }) {
                            harps.remove(h); harpAt.remove(id(h.x, h.y))
                        }
                        harpRoom = null
                        revealAt = now
                    }
                }
            }
        } else {
            val on = g.ch!!.on || g.latched
            if (on && !g.target) { g.target = true; emit("gateOpen", gx, gy, g.ch.name) }
            if (!on && g.target) {
                var free = true
                for (y in g.y0..g.y1) for (x in g.x0..g.x1) if (busy(x, y)) free = false
                if (free) { g.target = false; emit("gateShut", gx, gy, g.ch.name) }
            }
        }
        g.open = if (g.target) min(1.0, g.open + 1 / 55.0) else max(0.0, g.open - 1 / 30.0)
    }

    private fun bridgeTick(b: Bridge) {
        if (b.ch.on || b.latched) {
            if (b.out < b.len) {
                val o = b.out
                b.out = min(b.len.toDouble(), b.out + 1 / 16.0)
                if (o.toInt() != b.out.toInt()) emit("plank", (b.x0 + b.x1) / 2.0, (b.y0 + b.y1) / 2.0, b.ch.name, b.out.toInt())
            }
        } else if (b.out > 0) {
            val next = max(0.0, b.out - 1 / 16.0)
            for (y in b.y0..b.y1) for (x in b.x0..b.x1) if (b.row(x, y) + 1 > next && b.row(x, y) < b.out && busy(x, y)) return
            b.out = next
        }
    }

    private fun sheepTick(s: Sheep) {
        if (s.hop > 0) { s.hop--; if (s.hop == 0) { s.px = s.x; s.py = s.y } ; return }
        val onPlate = plates.any { it.x == s.x && it.y == s.y }
        val near = abs(ox - s.x) + abs(oy - s.y) < 4
        if (onPlate || near || (s.x == s.homeX && s.y == s.homeY)) { s.alone = 0; return }
        s.alone++
        if (s.alone == Sheep.RESTLESS) emit("bleat", s.x.toDouble(), s.y.toDouble())
        if (s.alone < 900 || s.alone % 90 != 0) return
        // one hop on the shortest way home
        val d = homeStep(s)
        if (d >= 0) {
            s.px = s.x; s.py = s.y
            s.x += dx(d); s.y += dy(d); s.face = d; s.hop = 50
        }
    }

    private fun homeStep(s: Sheep): Int {
        val seen = HashSet<Int>()
        val q = ArrayDeque<Int>()
        val dist = HashMap<Int, Int>()
        q.addLast(id(s.homeX, s.homeY)); dist[id(s.homeX, s.homeY)] = 0
        while (q.isNotEmpty() && dist.size < 600) {
            val c = q.removeFirst()
            if (!seen.add(c)) continue
            for (d in 0..3) {
                val nx = c % map.w + dx(d); val ny = c / map.w + dy(d)
                if (map.at(nx, ny) != FLOOR || gateAt[id(nx, ny)] != null || plates.any { it.x == nx && it.y == ny }) continue
                val n = id(nx, ny)
                if (n !in dist) { dist[n] = dist[c]!! + 1; q.addLast(n) }
            }
        }
        val here = dist[id(s.x, s.y)] ?: return -1
        for (d in 0..3) {
            val nx = s.x + dx(d); val ny = s.y + dy(d)
            val k = dist[id(nx, ny)] ?: continue
            if (k < here && open(nx, ny) && !busy(nx, ny)) return d
        }
        return -1
    }

    private var nextHarpAt = 0

    private fun harpRoomTick(r: HarpRoom) {
        if (harps.any { it.x in r.x0..r.x1 && it.y in r.y0..r.y1 }) { nextHarpAt = 0; return }
        if (gates[0].need <= notes) return
        if (nextHarpAt == 0) { nextHarpAt = now + 40; return }
        if (now < nextHarpAt) return
        for (k in 0 until 400) {
            val x = if (harpsTaken == 0) ox - 5 else rng.nextInt(r.x0, r.x1 + 1)
            val y = if (harpsTaken == 0) oy - 3 else rng.nextInt(r.y0, r.y1 + 1)
            val far = (x - ox) * (x - ox) + (y - oy) * (y - oy)
            if (map.at(x, y) == FLOOR && !busy(x, y) && far > 16 && gateAt[id(x, y)] == null) {
                addHarp(Harp(x, y, false).also { it.bornAt = -1 - now })
                emit("harpBack", x.toDouble(), y.toDouble())
                return
            }
        }
    }

    /** The door of the first room opened: the world around it appears. */
    var revealAt = -1; private set

    private fun seaTick(s: SeaPath) {
        if (s.t < 0) {
            if (s.ch.on) {
                s.t = 0
                emitAt(s, "seaOpen")
            } else for (b in s.ch.sources) if (b is Button && b.on && !busy(b.x, b.y)) b.on = false     // it was not enough: once more, please
            return
        }
        val i = id(ox, oy)
        val here = s.k[i]
        s.t += if (here == null && s.t > s.holdTicks) 3 else 1             // once he is out, it falls together
        if (here != null && state == State.PLAY && here < s.closedTo() - 0.4) {
            // the wave carries him back to the shore, and takes some notes
            emit("swept", headX, headY)
            scatter(max(0, notes - HURT))
            riseNotes = max(notes, RISE_NOTES)
            falls++
            fall()
            val from = goalAt(s.cells[0] % map.w, s.cells[0] / map.w)
            ashore = lamps.filter { goalAt(it.x, it.y) > from }.minByOrNull { goalAt(it.x, it.y) }
            return
        }
        if (s.closedTo() > s.len + 0.5) resetSea(s)
    }

    private fun resetSea(s: SeaPath) {
        s.t = -1
        for (src in s.ch.sources) if (src is Button) src.on = state == State.PLAY && src.x == ox && src.y == oy
        emitAt(s, "seaShut")
    }

    /** It is heard from the path's cell nearest to David. */
    private fun emitAt(s: SeaPath, kind: String) {
        val c = s.cells.minByOrNull { abs(it % map.w - ox) + abs(it / map.w - oy) } ?: return
        emit(kind, (c % map.w).toDouble(), (c / map.w).toDouble())
    }

    // ------------------------------------------------------------ Saul's spears

    val sauls = ArrayList<Saul>()
    val spears = ArrayList<Spear>()
    val stuckSpears = ArrayList<StuckSpear>()
    private var attackWait = 400
    private var attackNow: Attack? = null

    /** A spear can fly over the cell. */
    private fun flies(x: Int, y: Int): Boolean =
        map.at(x, y) != SOLID && (gateAt[id(x, y)]?.let { it.open > 0.8 } ?: true)

    /** The line through a path cell in direction [d]: Saul stands just off
     *  the path behind it, the spear ends at the far edge. */
    fun lane(px: Int, py: Int, d: Int): Lane? {
        var x = px; var y = py
        var n = 0
        while (isPath(x, y)) {
            x -= dx(d); y -= dy(d)
            if (++n > 26 || !flies(x, y) && gateAt[id(x, y)] != null) return null
        }
        return laneFrom(x, y, d)
    }

    fun laneFrom(sx: Int, sy: Int, d: Int): Lane {
        var len = 0
        var x = sx; var y = sy
        var away = 0                 // cells since the path ended
        var seen = false
        while (len < 60) {
            val nx = x + dx(d); val ny = y + dy(d)
            val t = targetAt[id(nx, ny)]
            if (t != null && !t.on && (!t.rope || map.at(nx, ny) == SOLID)) return Lane(sx, sy, d, len + 1, false, t, len + 1)
            if (!flies(nx, ny)) return Lane(sx, sy, d, len, false, ropeOn(sx, sy, d, len), ropeAt(sx, sy, d, len))
            x = nx; y = ny
            len++
            if (isPath(x, y)) { away = 0; seen = true } else if (seen && ++away >= 4) {
                return Lane(sx, sy, d, len, true, ropeOn(sx, sy, d, len), ropeAt(sx, sy, d, len))
            }
        }
        return Lane(sx, sy, d, len, true, null, -1)
    }

    private fun ropeAt(sx: Int, sy: Int, d: Int, len: Int): Int {
        for (i in 1..len) {
            val t = targetAt[id(sx + dx(d) * i, sy + dy(d) * i)]
            if (t != null && t.rope && !t.on) return i
        }
        return -1
    }

    private fun ropeOn(sx: Int, sy: Int, d: Int, len: Int): Target? {
        val i = ropeAt(sx, sy, d, len)
        return if (i < 0) null else targetAt[id(sx + dx(d) * i, sy + dy(d) * i)]
    }

    private val ahead = IntArray(3)

    /** Where David will be after [n] cells if he keeps going, and follows
     *  the path where it bends: into [ahead] as x, y, direction. */
    private fun predict(n: Int) {
        var x = ox; var y = oy; var d = dir
        for (i in 0 until n) {
            if (!open(x + dx(d), y + dy(d))) {
                var best = -1
                var g = goalAt(x, y)
                for (k in 0..3) {
                    val e = goalAt(x + dx(k), y + dy(k))
                    if (e in 0 until g && open(x + dx(k), y + dy(k))) { best = k; g = e }
                }
                if (best < 0) break
                d = best
            }
            x += dx(d); y += dy(d)
        }
        ahead[0] = x; ahead[1] = y; ahead[2] = d
    }

    private fun attackTick() {
        val a = if (state == State.PLAY) attacks.lastOrNull { it.has(ox, oy) } else attackNow
        if (a !== attackNow) {
            attackNow = a
            if (a != null) attackWait = max(attackWait, (a.first * 200).toInt())
        }
        if (attackWait > 0) { attackWait--; return }
        if (a == null || a.every <= 0 || state == State.WAIT || state == State.WON || how["spears"] <= 0) return
        if (camera.sliding) return                    // nobody aims while the world is on the move
        if (sauls.count { !it.thrown && it.tower == null } + a.burst > a.max * a.burst) return
        var made = 0
        for (k in 0 until a.burst) if (attack(a)) made++
        attackWait = if (made == 0) 20 else (a.every * 200 * (0.7 + 0.6 * rng.nextDouble()) * 100 / how["spears"]).toInt()
    }

    private fun attack(a: Attack): Boolean {
        for (k in 0 until 24) {
            val lead = rng.nextInt(a.lead0, a.lead1 + 1)
            predict(lead)
            val d = if (rng.nextDouble() < a.along) {
                if (rng.nextDouble() < 0.75) (ahead[2] + 2) % 4 else ahead[2]
            } else (ahead[2] + (if (rng.nextBoolean()) 1 else 3)) % 4
            // a cell to the side sometimes, as the classic's attackers
            val j = if (a.lead1 <= 1) rng.nextInt(-1, 2) else 0
            val px = ahead[0] + (if (dx(d) == 0) j else 0)
            val py = ahead[1] + (if (dy(d) == 0) j else 0)
            if (!isPath(px, py)) continue
            val l = lane(px, py, d) ?: continue
            if (l.len < 2 || !good(l)) continue
            // the classic's rule: from the far side rather than the near one
            val near = abs(l.sx - ox) + abs(l.sy - oy)
            val back = lane(px, py, (d + 2) % 4)
            if (back != null && good(back) && abs(back.sx - ox) + abs(back.sy - oy) > near && rng.nextDouble() < 0.7) {
                if (fair(back, AIM + THROW)) { sauls.add(Saul(back, now, AIM, null)); emit("saul", back.sx.toDouble(), back.sy.toDouble()); return true }
            }
            if (!fair(l, AIM + THROW)) continue
            sauls.add(Saul(l, now, AIM, null))
            emit("saul", l.sx.toDouble(), l.sy.toDouble())
            return true
        }
        return false
    }

    /** What Saul stands on there, over a gap ("-": he never comes there). */
    fun onGap(x: Double, y: Double): String = gaps.lastOrNull { it.has(x, y) }?.what ?: map.zoneAt(x.toInt()).onGap

    /** What lies around the path, not in the middle of it as a table or a
     *  fountain does: from there Saul attacks. */
    private val outside: BooleanArray = BooleanArray(map.w * map.h).also { out ->
        val q = ArrayDeque<Int>()
        fun see(x: Int, y: Int) {
            if (!map.inside(x, y) || map.at(x, y) == FLOOR || out[id(x, y)]) return
            out[id(x, y)] = true
            q.addLast(id(x, y))
        }
        for (x in 0 until map.w) { see(x, 0); see(x, map.h - 1) }
        for (y in 0 until map.h) { see(0, y); see(map.w - 1, y) }
        while (q.isNotEmpty()) {
            val c = q.removeFirst()
            for (k in 0..3) see(c % map.w + dx(k), c / map.w + dy(k))
        }
    }

    /** Saul would be seen there, around the path, not on top of David, of
     *  another Saul, or of something that hangs there. */
    private fun good(l: Lane): Boolean {
        val x = l.sx.toDouble(); val y = l.sy.toDouble()
        if (abs(l.sx - ox) + abs(l.sy - oy) < 3) return false
        if (!outside[id(l.sx, l.sy)] || !camera.shows(x, y) || darks.any { it.has(x, y) }) return false
        if (map.at(l.sx, l.sy) == GAP && onGap(x, y) == "-" || gaps.lastOrNull { it.has(x, y) }?.what == "-") return false
        if (id(l.sx, l.sy) in targetAt) return false
        if (map.at(l.sx, l.sy) == SOLID && towers.any { it.saul != null && abs(it.px - l.sx) < 1.5 && abs(it.py - l.sy) < 1.5 }) return false
        return sauls.none { abs(it.lane.sx - l.sx) + abs(it.lane.sy - l.sy) < 3 }
    }

    /** With this throw added, a player who goes straight on for the first
     *  third of a second and then steers still has a way to stay clear. */
    private fun fair(l: Lane, wait: Int): Boolean {
        val lanes = ArrayList<Lane>()
        val at = ArrayList<Int>()
        for (s in spears) if (!s.done) { lanes.add(s.lane); at.add(s.born - now) }
        for (s in sauls) if (!s.thrown) { lanes.add(s.lane); at.add(s.born + s.aim + THROW - now) }
        lanes.add(l); at.add(wait)
        var end = 0
        for (i in lanes.indices) end = max(end, at[i] + lanes[i].len * SPEAR)
        val steps = min(14, end / STEP + 2)
        var cells = HashSet<Int>()
        cells.add(id(ox, oy) * 4 + dir)
        val t0 = STEP / 2 - sinceBorder             // half a step before he leaves his cell
        for (j in 1..steps) {
            val from = t0 + j * STEP - STEP / 2
            val to = from + STEP
            val next = HashSet<Int>()
            for (c in cells) {
                val cd = c % 4
                val cx = (c / 4) % map.w; val cy = (c / 4) / map.w
                for (turn in 0..2) {
                    if (turn > 0 && t0 + j * STEP < 70) continue
                    val nd = when (turn) { 0 -> cd; 1 -> (cd + 1) % 4; else -> (cd + 3) % 4 }
                    var nx = cx + dx(nd); var ny = cy + dy(nd)
                    if (!open(nx, ny)) { if (turn > 0) continue; nx = cx; ny = cy }
                    fun hit(): Boolean {
                        for (i in lanes.indices) {
                            val la = lanes[i]
                            val k = if (dx(la.d) != 0) { if (ny != la.sy) continue; (nx - la.sx) * dx(la.d) }
                                    else { if (nx != la.sx) continue; (ny - la.sy) * dy(la.d) }
                            if (k < 1 || k > la.len) continue
                            val a0 = at[i] + k * SPEAR - 10
                            if (a0 < to && a0 + 20 > from) return true
                        }
                        return false
                    }
                    if (hit()) continue
                    // through a portal he is at the other end in the same step
                    val p = if (nx != cx || ny != cy) portalAt[id(nx, ny)] else null
                    if (p != null) { nx = p.other.x; ny = p.other.y; if (hit()) continue }
                    next.add(id(nx, ny) * 4 + nd)
                }
            }
            if (next.isEmpty()) return false
            cells = next
        }
        return true
    }

    private fun towerTick(t: Tower) {
        val s = t.saul
        if (s != null) {
            // (an even rhythm could miss somebody who walks even rounds for minutes)
            if (s.thrown && now - s.born > s.aim + THROW + 60) { t.saul = null; t.wait = 60 + rng.nextInt(60) }
            return
        }
        if (t.wait > 0) { t.wait--; }
        if (state != State.PLAY || ox !in t.ax0..t.ax1 || oy !in t.ay0..t.ay1) return
        val want = (if (dx(t.dir) != 0) oy - t.y0 else ox - t.x0).toDouble().coerceIn(0.0, t.along.toDouble())
        val step = 1 / 26.0
        if (abs(want - t.pos) > step) { t.pos += if (want > t.pos) step else -step; return }
        t.pos = want
        if (t.wait > 0) return
        // he is to be seen before he aims (but on a very narrow screen he may never be)
        if (!camera.holds(t.px, t.py) && t.unseen < 240) { t.unseen++; return }
        t.unseen = 0
        val sx = if (dx(t.dir) != 0) t.x0 else t.x0 + t.pos.toInt()
        val sy = if (dx(t.dir) != 0) t.y0 + t.pos.toInt() else t.y0
        t.saul = Saul(laneFrom(sx, sy, t.dir), now, AIM - 23, t).also { sauls.add(it) }
        emit("saul", sx.toDouble(), sy.toDouble())
    }

    private fun spearTick() {
        for (t in towers) towerTick(t)
        attackTick()
        for (s in sauls) {
            val age = now - s.born
            if (age == s.aim) emit("aim", s.lane.sx.toDouble(), s.lane.sy.toDouble())
            if (!s.thrown && age >= s.aim + THROW) {
                s.thrown = true
                // gates may have moved since he took aim
                val l = laneFrom(s.lane.sx, s.lane.sy, s.lane.d)
                spears.add(Spear(l, now))
                emit("throw", l.sx.toDouble(), l.sy.toDouble())
            }
            if (age > s.aim + THROW + LINGER) s.gone = true
        }
        sauls.removeAll { it.gone }
        for (s in spears) {
            val l = s.lane
            val at = (now - s.born) / SPEAR.toDouble()
            val x = l.sx + dx(l.d) * at; val y = l.sy + dy(l.d) * at
            if (state == State.PLAY && !safe) {
                val along = (headX - x) * dx(l.d) + (headY - y) * dy(l.d)
                val side = abs((headX - x) * dy(l.d)) + abs((headY - y) * dx(l.d))
                if (side < 0.55 && abs(along) < 0.55) hurt(l.d)
            }
            if (l.target != null && !l.target.on && at >= l.targetAt) {
                l.target.on = true
                l.target.onAt = now
                emit(if (l.target.rope) "cutRope" else "gong", l.target.x.toDouble(), l.target.y.toDouble(), l.target.ch.name)
            }
            if (at >= l.len) {
                s.done = true
                if (l.splash) emit("splash", x, y, onGap(x, y))
                else if (l.target == null || l.target.rope) {
                    stuckSpears.add(StuckSpear(l.sx + dx(l.d) * l.len, l.sy + dy(l.d) * l.len, l.d, now))
                    if (stuckSpears.size > 14) stuckSpears.removeAt(0)
                    emit("stick", x, y)
                }
            }
        }
        spears.removeAll { it.done }
    }

    // ------------------------------------------------------------------- ticks

    /** Puts David at the start of the world (or at lamp [at]: every lamp
     *  before it is lit, the first room's door is open). */
    fun begin(at: Int = -1, withNotes: Int = -1) {
        if (at < 0) {
            putDavid(startX, startY, startDir, if (withNotes >= 0) withNotes else if (harpRoom != null) 0 else 5)
            if (harpRoom == null) revealAt = -100000
        } else {
            for (l in lamps) if (l.order <= at && burns(l)) { l.lit = true; l.litAt = -9999 }
            val l = lamps.last { it.order <= at }        // a kept number may be from a version with more lamps
            putDavid(l.x, l.y, l.dir, if (withNotes >= 0) withNotes else 5)
            revealAt = -100000
            if (harpRoom != null) {
                harpRoom = null
                gates[0].let { it.latched = true; it.target = true; it.open = 1.0; it.filled = it.need }
            }
            // what he had to do on the way to it is as he left it
            for (s in sheep) if (s.plateX >= 0 && passed(s.plateX, s.plateY, s.plateX, s.plateY, l)) {
                val plate = plates.first { it.x == s.plateX && it.y == s.plateY }
                if (gates.any { it.ch === plate.ch && !passed(it.x0, it.y0, it.x1, it.y1, l) }) continue      // that riddle still lies before him
                s.x = s.plateX; s.y = s.plateY; s.px = s.x; s.py = s.y
                plate.on = true; plate.onAt = -9999
            }
            for (g in gates) if (g.ch != null && passed(g.x0, g.y0, g.x1, g.y1, l)) { done(g.ch); g.latched = true; g.target = true; g.open = 1.0; settle(g.ch) }
            for (b in bridges) if (passed(b.x0, b.y0, b.x1, b.y1, l)) { done(b.ch); b.latched = true; b.out = b.len.toDouble(); settle(b.ch) }
            state = State.PLAY
        }
        camera.jump()
    }

    /** The way to lamp [l] led through these cells. */
    private fun passed(x0: Int, y0: Int, x1: Int, y1: Int, l: Lamp): Boolean =
        (y0..y1).any { y -> (x0..x1).any { x -> goalAt(x, y) > goalAt(l.x, l.y) } }

    /** Sets off whatever stays on (a plate needs somebody on it). */
    private fun done(ch: Channel) {
        for (s in ch.sources) when (s) {
            is Button -> { s.on = true; s.onAt = -9999 }
            is Target -> { s.on = true; s.onAt = -9999 }
            is Star -> { s.on = true; s.onAt = -9999 }
        }
    }

    /** For the checks: a spear from cell (x, y) in direction [d], flying now. */
    fun testSpear(x: Int, y: Int, d: Int) { spears.add(Spear(laneFrom(x, y, d), now)) }

    /** Everything but the view stands still for the moment. */
    val held: Boolean get() = camera.waits && state != State.FALLEN

    fun tick() {
        if (held) {
            prevHeadX = headX; prevHeadY = headY; prevHeadAng = headAng; prevBodyS = bodyS
            camera.tick()
            return
        }
        now++
        if (state == State.PLAY) playTicks++
        glide()
        if (state == State.FALLEN && now - fellAt >= FALL) getUp()
        if (state != State.WAIT) spearTick()
        thingsTick()
        camera.tick()
    }

    /** Straight-line distance from David. */
    fun distance(x: Double, y: Double): Double = sqrt((x - headX) * (x - headX) + (y - headY) * (y - headY))
}
