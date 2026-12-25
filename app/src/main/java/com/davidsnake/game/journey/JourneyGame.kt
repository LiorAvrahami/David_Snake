package com.davidsnake.game.journey

import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.atan2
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
 * Every harp he picks up is a note of his tail, once and for all. The notes
 * are his health: a spear takes one, a wall, an edge or a closed gate that he
 * runs into takes them all, unless he turns away at once, and with none left
 * he falls. When there are many they turn into his score ([bank]). From the
 * score come the notes he gets up with after a fall, at the beginning of the
 * world, all of whose riddles are as they were; when there is nothing left
 * of it, the game is over.
 * The player may change some of this ([Settings]).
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
        const val HURT = 1            // notes a spear costs
        const val THINK = 1600        // so long he can look round in a riddle's room before Saul comes (8 s)
        const val SAFE = 260          // untouchable after a hit
        const val FALL = 250          // from the fall to getting up
        const val STAR_HOLD = 2600    // a star stays lit this long
        const val STONE = 9           // a stone from the sling: ticks per cell
        const val RELOAD = 600        // until there is a new stone in it
        const val LONG_AGO = -9999    // when what was opened on another day was opened
        const val DAZED = 1600        // Saul, hit by a stone, stays away this long
        const val EMERGE = 36         // he stays inside a portal's other end this long
        private const val CAP = 2048  // trail memory (cells)
        const val ROOMS = 1000        // [begin]: from here on the numbers mean rooms, not lamps
        const val PAST = 2000         // ... and from here on the ways out of rooms
        private const val DEAF = 90   // ticks for which a new room hears no swipe: it was meant for what came before
    }

    enum class State { WAIT, PLAY, FALLEN, WON, OVER }

    /** How the player wants it to be, from now on. */
    var how = Settings.STANDARD; private set
    fun set(s: Settings) { how = s; for (a in seas) a.hold = max(1, (a.holdTicks * how["clock"] / 100).toInt()) }

    private val rng = Random(seed)
    var state = State.WAIT; private set
    /** The game's time. It stands still while the player looks at a new room, and while the view changes ([held]). */
    var now = 0; private set
    /** All ticks, those too: by them a run is written down and played again. */
    var ticks = 0; private set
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
    val rooms = ArrayList<Room>()
    val views = ArrayList<View>()
    val slings = ArrayList<Sling>()
    val stones = ArrayList<Stone>()
    val twins = ArrayList<Twin>()
    val suns = ArrayList<Sun>()
    val laps = ArrayList<Laps>()
    val darks = ArrayList<Region>()
    private val gaps = ArrayList<Region>()
    var harpRoom: HarpRoom? = null; private set
    /** The throne: with the crown on his head he sits down there. (Then the crown lies on a disc three cells wide.) */
    var seat: Pair<Double, Double>? = null; private set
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
    fun channelOf(z: Zone, name: String): Channel = when {
        name == "crown" -> crowned
        name == "sun" -> sunny
        // a single thing of a colour that has several: the one on this cell
        name[0] == '@' -> name.drop(1).split(',').let { (x, y) -> Channel(name).also { c -> c.sources.add((buttons + plates + targets).first { it.has(x.toInt() + z.x0, y.toInt()) } as Source) } }
        else -> channels["${z.name}/$name"]!!
    }

    /** On once he has the crown: for pictures (decor's on=crown). */
    val crowned = Channel("crown").also { it.sources.add(object : Source {
        override val on get() = state == State.WON
        override val onAt get() = wonAt
    }) }

    /** ... and as long as the sun stands still (on=sun). */
    val sunny = Channel("sun").also { it.sources.add(object : Source {
        override val on get() = stopped
        override val onAt get() = suns.maxOfOrNull { it.onAt } ?: -9999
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
            "harp" -> addHarp(Harp(s.cx(0), s.cy(1)))
            "button" -> Button(s.cx(1), s.cy(2), channel(s), (s.num("hold", 0.0) * 200).toInt(), s.toX(1), s.toY(2)).also {
                buttons.add(it); it.ch.sources.add(it); each(it) { c -> buttonAt[c] = it }
            }
            "plate" -> Plate(s.cx(1), s.cy(2), channel(s), s.toX(1), s.toY(2)).also {
                plates.add(it); it.ch.sources.add(it)
            }
            "gate" -> addGate(Gate(s.cx(1), s.cy(2), s.cx(3), s.cy(4), channel(s), 0,
                if (s.has("h")) false else if (s.has("v")) true else s.int(1) == s.int(3), s.has("not"), s.has("wall"), s.has("bare")))
            "sockets" -> addGate(Gate(s.cx(1), s.cy(2), s.cx(3), s.cy(4), null, s.int(0),
                if (s.has("h")) false else if (s.has("v")) true else s.int(1) == s.int(3)))
            "bridge" -> Bridge(s.cx(1), s.cy(2), s.cx(3), s.cy(4), "URDL".indexOf(s.args[5]), channel(s), s.has("bare")).also {
                bridges.add(it)
                for (y in it.y0..it.y1) for (x in it.x0..it.x1) bridgeAt[id(x, y)] = it
            }
            "sheep" -> sheep.add(Sheep(s.cx(0), s.cy(1), (s.num("patience", Sheep.PATIENCE / 200.0) * 200).toInt()))
            "gong", "rope" -> Target(s.cx(1), s.cy(2), channel(s), s.kind == "rope", s.has("v"), (s.num("hold", 0.0) * 200).toInt(), s.toX(1), s.toY(2)).also {
                targets.add(it); it.ch.sources.add(it); each(it) { c -> targetAt[c] = it }
            }
            "star" -> Star(s.cx(1), s.cy(2), channel(s), stars.size).also {
                stars.add(it); it.ch.sources.add(it)
            }
            "tower" -> towers.add(Tower(s.cx(0), s.cy(1), s.cx(2), s.cy(3), "URDL".indexOf(s.args[4]),
                s.cx(5), s.cy(6), s.cx(7), s.cy(8), s.opts["felled"]?.let { c -> channels.getOrPut("${s.zone.name}/$c") { Channel(c) } }, s.opts["skin"] ?: "", s.num("hits", 1.0).toInt(), s.num("calm", 0.0) > 0).also { it.ch?.sources?.add(it) })
            "portal" -> Portal(s.cx(1), s.cy(2), s.args[0]).also {
                portals.add(it); portalAt[id(it.x, it.y)] = it
                val o = portalWaiting.remove(it.color)
                if (o == null) portalWaiting[it.color] = it else { it.other = o; o.other = it }
            }
            "sea" -> addSea(s)
            "lamp" -> lamps.add(Lamp(s.cx(0), s.cy(1), "URDL".indexOf(s.args[2]), lamps.size))
            "room" -> rooms.add(Room("${s.zone.name}/${s.args[0]}", s.cx(1), s.cy(2), s.cx(3), s.cy(4), s.cx(5), s.cy(6), "URDL".indexOf(s.args[7]),
                s.cx(8), s.cy(9), rooms.size))
            "view" -> views.add(View(s.args[0].toDouble() + s.zone.x0 - 0.5, s.args[1].toDouble() - 0.5,
                (2 until s.args.size step 4).map { intArrayOf(s.cx(it), s.cy(it + 1), s.cx(it + 2), s.cy(it + 3)) }))
            "sling" -> slings.add(Sling(s.cx(0), s.cy(1)))
            "twin" -> twins.add(Twin(s.cx(0), s.cy(1), "URDL".indexOf(s.args[2]), s.has("mirror"), s.opts["skin"] ?: "jonathan", s.num("shield", -1.0).toInt()))
            "sun" -> suns.add(Sun(s.cx(0), s.cy(1), (s.num("hold", 5.0) * 200).toInt(), s.toX(0), s.toY(1)))
            "laps" -> Laps(s.cx(1), s.cy(2), s.cx(3), s.cy(4), channel(s), s.num("n", 7.0).toInt(),
                s.opts["line"]?.let { it.substringBefore(',').toInt() + s.zone.x0 } ?: -1, s.opts["line"]?.let { it.substringAfter(',').toInt() < s.cy(2) } ?: true).also { laps.add(it); it.ch.sources.add(it) }
            "crown" -> { crownX = s.cx(0); crownY = s.cy(1); seat = s.opts["seat"]?.split(',')?.let { Pair(it[0].toDouble() + s.zone.x0, it[1].toDouble()) } }
            "attack" -> attacks.add(Attack(s.cx(0), s.cy(1), s.cx(2), s.cy(3), s.num("rate", 1.0), s.num("along", -1.0)))
            "dark" -> darks.add(Region(s.cx(0), s.cy(1), s.cx(2), s.cy(3)))
            "gaps" -> gaps.add(Region(s.cx(1), s.cy(2), s.cx(3), s.cy(4), s.args[0]))
            else -> Unit      // things only the painter or the scene reads
        }
        require(portalWaiting.isEmpty()) { "a portal without its twin: ${portalWaiting.keys}" }
        // what needs several signals at once
        val any = map.specs.filter { it.kind == "gate" && it.has("any") }.map { "${it.zone.name}/${it.args[0]}" }
        for ((name, c) in channels) {
            val parts = name.substringAfter('/').split('+')
            if (parts.size == 1 && name !in any) continue
            val gems = ArrayList<Gem>()
            for (part in parts) {
                val p = channels["${name.substringBefore('/')}/$part"] ?: continue
                if (p !== c) c.sources.addAll(p.sources)
                if (name in any) gems.add(Gem(p.color, p.sources.toList())) else for (s in p.sources) gems.add(Gem(p.color, listOf(s)))
            }
            c.groups = gems
        }
        if (crownX < 0) {
            // a zone tried out on its own: the way goes to its right end
            val end = map.tile.indices.filter { map.tile[it] == FLOOR }.maxByOrNull { it % map.w }!!
            crownX = end % map.w; crownY = end / map.w
        }
        for (t in twins) t.room = rooms.lastOrNull { it.has(t.x, t.y) }
        toGoal = slope()
        camera = Camera(this)
    }

    /** Runs over the cells that a thing takes. */
    private inline fun each(p: Placed, f: (Int) -> Unit) { for (y in p.y..p.y1) for (x in p.x..p.x1) f(id(x, y)) }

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
    private fun twinOn(x: Int, y: Int): Twin? = twins.firstOrNull { it.x == x && it.y == y && !it.gone }

    private fun pushable(s: Sheep, d: Int): Boolean {
        val x = s.x + dx(d); val y = s.y + dy(d)
        return s.hop == 0 && open(x, y) && gateAt[id(x, y)] == null && sheepOn(x, y) == null && twinOn(x, y) == null &&
            noteOn(x, y) < 0 && portalAt[id(x, y)] == null && bridgeAt[id(x, y)] == null
    }

    private fun canEnter(x: Int, y: Int, d: Int): Boolean =
        open(x, y) && twinOn(x, y) == null && (sheepOn(x, y)?.let { pushable(it, d) } ?: true)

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

    /** Notes behind him. */
    var notes = 0; private set
    /** What he has brought home of them: out of it come the notes for a new start. */
    var score = 0; private set
    var bankedAt = -9999; private set
    var harpsTaken = 0; private set
    var falls = 0; private set
    var hits = 0; private set
    var playTicks = 0; private set
    private var safeUntil = 0
    var fellAt = -1; private set
    var wonAt = -1; private set
    var overAt = -1; private set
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
        lastBefore = last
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
        if (looking) {
            if (deaf) return                       // that was meant for where he was before
            looking = false
        }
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
        if (now < emergeAt) { wantUntil = max(wantUntil, emergeAt + WANT); return }
        steer()
        if (want.firstOrNull() == d && d != (dir + 2) % 4 && canEnter(ox + dx(d), oy + dy(d), d)) {
            // the note that is in the way says so
            knotted(ox + dx(d), oy + dy(d))
        }
    }

    /** One of his own notes in this cell is in the way: it shows itself. */
    private fun knotted(x: Int, y: Int) {
        val n = noteOn(x, y)
        if (n >= 0 && now - knotAt > 40) { knot = n; knotAt = now; emit("knot", x.toDouble(), y.toDouble(), n = n) }
    }

    /** Which note was last in the way of a turn, and when. */
    var knot = -1; private set
    var knotAt = -9999; private set

    /** He stands in the door of a room he has not seen before, and everything waits for the player's next swipe. */
    var looking = false; private set
    /** ticks since then */
    var lookFor = 0; private set
    /** The first moments in the door of a new room: what the player does now was meant for the way here. */
    val deaf: Boolean get() = looking && lookFor < DEAF
    /** The room he is in, or was in last. */
    var room: Room? = null; private set
    private var emergeAt = 0
    /** He is still inside the portal he comes out of. */
    val emerging: Boolean get() = now < emergeAt

    /** Another cell: is it another room? */
    private fun enter(x: Int, y: Int) {
        val r = rooms.firstOrNull { it.has(x, y) && (x - it.px) * dx(it.dir) + (y - it.py) * dy(it.dir) >= 0 } ?: return
        if (r === room) return
        room = r
        for (t in twins) if (t.room === r && !t.gone) { home(t); level(t); t.stand() }
        if (r.seen) return
        r.seen = true
        if (how.yes("look") && state == State.PLAY) {
            looking = true
            lookFor = 0
            want.clear()                                // a turn that still waited was meant for the way here
            emit("look", x.toDouble(), y.toDouble(), r.name)
        }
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
            // the sea only stops him: from its shore he can turn towards it, and waits there until it parts
            val beside = id(x + dx(t), y + dy(t))
            if (t != (dir + 2) % 4 && seaAt[id(x, y)] == null && seaAt[beside]?.dry(beside) == false) { bend(last, t); continue }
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
        if (at == last && base != last) stepped(dir)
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

    /** He has gone one cell in direction [d], and will not take it back: Jonathan does the same. */
    private fun stepped(d: Int) {
        for (t in twins) if (!t.gone && t.room != null && t.room === room && t.room!!.leaves(ox, oy, d) && (t.x != t.homeX || t.y != t.homeY)) {
            home(t)
            emit("home", t.x.toDouble(), t.y.toDouble())
        }
        for (t in twins) if (!t.gone && t.room != null && t.room === room && t.room!!.enters(ox, oy, d)) level(t)
        for (t in twins) if (goesAlong(t, ox, oy, d)) {
            t.dir = t.way(d)
            if (!canGo(t, t.dir)) continue
            t.x += dx(t.dir); t.y += dy(t.dir)
            press(t.x, t.y)
            shine(t.x, t.y)
        }
    }

    /** He makes David's step to (x, y) in direction [d] too, if nothing is in his way. */
    private fun goesAlong(t: Twin, x: Int, y: Int, d: Int) = !t.gone && (t.room == null || t.room === room && t.room!!.copies(x, y, d))
    private fun canGo(t: Twin, d: Int): Boolean {
        val x = t.x + dx(d); val y = t.y + dy(d)
        return open(x, y) && sheepOn(x, y) == null && portalAt[id(x, y)] == null
    }
    /** David comes in: his reflection comes in level with him. */
    private fun level(t: Twin) { val x = t.startX(ox); val y = t.startY(oy); if (t.glass && isPath(x, y)) { t.x = x; t.y = y } }

    /** Where they are seen: they go together with him, though a step counts only when he has finished it (until then he can take it back). */
    private fun along() {
        val k = base and (CAP - 1)
        val going = state == State.PLAY && prog > 0
        for (t in twins) {
            val d = t.way(dir)
            if (!going || !goesAlong(t, trX[k] + dx(dir), trY[k] + dy(dir), dir)) { t.glide(d, 0.0, true); continue }
            t.dir = d
            t.glide(d, prog / STEP.toDouble(), canGo(t, d))
        }
    }

    /** Somebody steps on what may be the sun: it stands still. */
    private fun shine(x: Int, y: Int) {
        for (a in suns) if (a.has(x, y)) {
            a.onAt = now
            emit("sun", x.toDouble(), y.toDouble(), n = a.hold)
            sunUntil = now + a.hold
        }
    }

    /** Somebody steps on what may be a button. */
    private fun press(x: Int, y: Int) {
        val b = buttonAt[id(x, y)] ?: return
        val fx = x.toDouble(); val fy = y.toDouble()
        if (!b.on) { b.on = true; b.onAt = now; emit("button", fx, fy, b.ch.name) }
        else if (b.runs && now - b.onAt > STEP) { b.onAt = now; emit("button", fx, fy, b.ch.name) }      // once more from the top
        else if (seas.any { b in it.ch.sources && it.again() }) emit("button", fx, fy, b.ch.name)
    }

    private fun walk() {
        if (now < emergeAt) return
        steer()
        val nx = trX[base and (CAP - 1)] + dx(dir)
        val ny = trY[base and (CAP - 1)] + dy(dir)
        if (prog == 0) {
            if (!canEnter(nx, ny, dir)) {
                if (still++ == 0) {
                    emit("stop", headX, headY)
                    sheepOn(nx, ny)?.let {
                        it.noAt = now
                        if (now - it.bleatAt > 100) { it.bleatAt = now; emit("bleat", it.x.toDouble(), it.y.toDouble()) }
                        knotted(it.x + dx(dir), it.y + dy(dir))
                    }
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
            if (base != last) stepped(dir)
            base = last
            val p = portalAt[id(ox, oy)]
            if (p != null && (last - 1 < root || trS[(last - 1) and (CAP - 1)] != trS[last and (CAP - 1)])) {
                emit("portal", p.x.toDouble(), p.y.toDouble(), p.color)
                push(p.other.x, p.other.y, true)
                base = last
                offX = 0.0; offY = 0.0
                headX = p.other.x.toDouble(); headY = p.other.y.toDouble()
                prevHeadX = headX; prevHeadY = headY
                emit("portalOut", headX, headY, p.color, dir)
                emergeAt = now + EMERGE
                safeUntil = max(safeUntil, emergeAt + STEP)
                enter(ox, oy)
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

    /** In a ring of portals his tail runs round with him: he comes up behind his note [n] at (x, y), which goes the same way, and does it no harm. */
    private fun runsRound(x: Int, y: Int, n: Int): Boolean {
        val s0 = trS[last and (CAP - 1)]
        var i = last - 1; var jumped = false
        while (i >= root) {
            val k = i and (CAP - 1); val before = (i - 1) and (CAP - 1); val after = (i + 1) and (CAP - 1)
            if (trX[k] == x && trY[k] == y && s0 - trS[k] - 1 == n) {
                // the way he went there: as he came into that cell, or as he left it (out of a portal, or where he turned into the ring)
                fun his(a: Int, b: Int) = trS[a] != trS[b] && trX[b] - trX[a] == dx(dir) && trY[b] - trY[a] == dy(dir)
                return jumped && (i > root && his(before, k) || his(k, after))
            }
            if (i > root && trS[before] == trS[k]) jumped = true
            i--
        }
        return false
    }

    /** He is in a new cell. */
    private fun arrive(x: Int, y: Int) {
        val fx = x.toDouble(); val fy = y.toDouble()
        // over his own tail: it is cut there, except on the way back out of a blind lane
        val n = noteOn(x, y)
        if (fold >= 0 && n != 2 * (trS[last and (CAP - 1)] - fold) - 1) fold = -1
        if (n >= 0 && fold < 0 && !runsRound(x, y, n)) {
            scatter(n)
            emit("cut", fx, fy, n = n)
        }
        val h = harpAt[id(x, y)]
        if (h != null && !h.taken) {
            h.taken = true; h.takenAt = now
            notes++
            harpsTaken++
            grewAt = now
            emit("harp", fx, fy, n = harpsTaken)
            if (h.loose) { harps.remove(h); harpAt.remove(id(x, y)) }
            if (notes >= how["bank"]) bank()
        }
        press(x, y)
        for (a in slings) if (a.x == x && a.y == y && a.empty == 0) {
            a.empty = RELOAD; a.usedAt = now
            stones.add(Stone(x, y, dir))
            emit("sling", fx, fy, n = dir)
        }
        shine(x, y)
        circle(x, y)
        enter(x, y)
        val g0 = goalAt(startX, startY)
        if (g0 > 0) goalAt(x, y).let { if (it >= 0) far = max(far, 1 - it / g0.toDouble()) }
        val gate = gateAt[id(x, y)]; val bridge = bridgeAt[id(x, y)]
        // what he has passed stays open: that moment is to be seen and heard
        if (gate?.ch != null && !gate.latched && !gate.not) {
            gate.latched = true; gate.keptAt = now; settle(gate.ch)
            if (!gate.wall) emit("kept", (gate.x0 + gate.x1) / 2.0, (gate.y0 + gate.y1) / 2.0, gate.ch.name)
        }
        if (bridge != null && !bridge.latched) {
            bridge.latched = true; bridge.keptAt = now; settle(bridge.ch)
            emit("kept", (bridge.x0 + bridge.x1) / 2.0, (bridge.y0 + bridge.y1) / 2.0, bridge.ch.name)
        }
        // a world's lamp is lit by whoever comes near it, or past it; that of a later world as soon as he sets foot in that world, or
        // a fall in its first steps would throw him back to the beginning of the one he has just left
        for (l in lamps) if (!l.lit && map.zoneAt(x) === map.zoneAt(l.x) && (map.zoneAt(x).x0 > 0 || abs(l.x - x) <= 2 && abs(l.y - y) <= 2 || goalAt(x, y) in 0 until goalAt(l.x, l.y))) {
            l.lit = true; l.litAt = now
            emit("lamp", l.x.toDouble(), l.y.toDouble())
        }
        for (s in stars) if (s.x == x && s.y == y && !(s.on && s.ch.on)) {
            if (!s.on) emit("star", fx, fy, n = s.ch.lit + 1)
            s.on = true; s.onAt = now
        }
        if (if (seat != null) abs(x - crownX) <= 1 && abs(y - crownY) <= 1 else x == crownX && y == crownY) {
            state = State.WON
            wonAt = now
            emit("crown", fx, fy)
        }
    }

    /** He has passed one of the things that [ch] opens: buttons that have nothing left to open stay down for good. */
    private fun settle(ch: Channel) {
        var passed = false
        for (b in ch.sources) if (b is Timed && !b.done) {
            if (gates.any { it.ch != null && b in it.ch.sources && (it.not || !it.latched) } ||
                bridges.any { b in it.ch.sources && !it.latched } || seas.any { b in it.ch.sources }) continue
            b.done = true
            b.on = true
            if (b.hold > 0) passed = true
        }
        if (passed && state == State.PLAY) emit("passed", headX, headY, ch.name)
    }

    /** How long a countdown is, in ticks: as the zone has it, or as the player wants it. */
    fun holdOf(b: Timed): Int = (b.hold * how["clock"] / 100).toInt()
    /** What is left of a countdown, 1..0. */
    fun left(b: Timed): Double = if (!b.runs) 1.0 else max(0.0, 1 - (now - b.onAt) / holdOf(b).toDouble())

    /** So many notes are a burden: all but a few of them become his score. */
    private fun bank() {
        val left = min(notes, how["keep"].toInt())
        val n = notes - left
        if (n <= 0) return
        val p = DoubleArray(3)
        for (i in notes - 1 downTo left) {
            wayPoint(bodyS - (i + 1), p)
            emit("noteBank", p[0], p[1], n = notes - 1 - i)
        }
        notes = left
        score += n
        bankedAt = now
        emit("bank", headX, headY, n = n)
    }

    /** Around the walls of Jericho: a round is a round, wherever he begins it and whichever way he walks it. */
    private fun circle(x: Int, y: Int) {
        for (l in laps) if (!l.on) {
            if (l.line >= 0) {
                val r = rooms.lastOrNull { it.has(l.x0, l.y0) }
                if (r?.has(x, y) == false) { l.last = 0; continue }
                if (l.last == 0) l.last = l.before(r?.px ?: x, r?.py ?: y)
                val k = last - 1
                val way = if (k < root) 0 else l.crosses(trX[k and (CAP - 1)], trY[k and (CAP - 1)], x, y)
                if (way != 0) {
                    if (way == l.last) blow(l)
                    l.last = way
                }
                continue
            }
            // the next round is counted from where the last horn blew
            val from = if (l.turns < 0) -l.done else l.done
            // out of the walls' own room: the round he had begun is lost, those he has done are not
            if (rooms.lastOrNull { it.has(l.x0, l.y0) }?.has(x, y) == false) { l.turns = from.toDouble(); continue }
            val k = last - 1
            if (k < root) continue
            val was = atan2(trY[k and (CAP - 1)] - l.y, trX[k and (CAP - 1)] - l.x)
            var a = atan2(y - l.y, x - l.x) - was
            if (a > PI) a -= 2 * PI
            if (a < -PI) a += 2 * PI
            l.turns += a / (2 * PI)
            val part = l.turns - from
            if (abs(part) + 0.02 >= 1) {
                blow(l)
                l.turns = if (part > 0) part - 1 + l.done else part + 1 - l.done
            }
        }
    }

    /** One more round: a horn, and after the last one the walls fall. */
    private fun blow(l: Laps) {
        l.done++
        emit("lap", l.x, l.y, l.ch.name, l.done)
        if (l.done >= l.need) { l.on = true; l.onAt = now }
    }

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
        if (notes == 0) return fall(from)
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
            return fall(dir)
        }
        scatter(if (wall == Settings.HALF) notes / 2 else 0)
        safeUntil = now + SAFE
    }

    /** No note was left. He gets up with some from his score; without any it was the last fall
     *  (but in the first room, where he has not had a chance to win any). */
    private fun fall(from: Int) {
        falls++
        riseNotes = min(score, how["rise"].toInt())
        lost = score == 0 && harpRoom == null
        down()
        emit("fall", headX, headY, n = from)
    }

    private fun down() {
        state = State.FALLEN
        fellAt = now
        ashore = null
        if (looking) { looking = false; room?.seen = false }      // (he fell in its very door: another time)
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
    val lamp: Lamp? get() = lamps.lastOrNull { it.lit }
    /** ... but the sea only washes him back to the door of the room (between the rooms: to where he was a little before). */
    private class Shore(val x: Int, val y: Int, val dir: Int)
    private var ashore: Shore? = null

    private fun shore(s: SeaPath): Shore {
        room?.takeIf { it.has(ox, oy) }?.let { return Shore(it.px, it.py, it.dir) }
        var i = last
        while (i > root && id(trX[i and (CAP - 1)], trY[i and (CAP - 1)]) in s.k) i--
        // so far back that he comes over the button again
        val far = max(root, i - 8)
        val a = far and (CAP - 1); val b = (far + 1) and (CAP - 1)
        val d = (0..3).firstOrNull { trX[a] + dx(it) == trX[b] && trY[a] + dy(it) == trY[b] } ?: dir
        return Shore(trX[a], trY[a], d)
    }

    /** The notes he will get up with. */
    var riseNotes = 0; private set
    /** He is not down for good: the sea has only washed him ashore. */
    val washed: Boolean get() = ashore != null
    private var lost = false
    /** When he last got up. */
    var upAt = -1; private set

    private fun getUp() {
        val back = ashore
        if (back == null && lost) {
            state = State.OVER
            overAt = now
            emit("over", headX, headY, n = score)
            return
        }
        if (back != null) putDavid(back.x, back.y, back.dir, riseNotes)
        else {
            score -= riseNotes
            val l = lamp
            val r = room.takeIf { how.word("again") == 1 && it != null && map.zoneAt(it.px) === map.zoneAt(ox) }
            if (r != null) {
                putDavid(r.px, r.py, r.dir, riseNotes)
                if (goalAt(fellX, fellY) > goalAt(r.ex, r.ey)) reset { x, y -> r.has(x, y) }          // (he had not solved it yet)
            } else {
                if (l != null) putDavid(l.x, l.y, l.dir, riseNotes) else putDavid(startX, startY, startDir, riseNotes)
                val z = map.zoneAt(ox)
                room = null
                reset { x, _ -> x in z.x0 until z.x0 + z.w }
            }
            val g0 = goalAt(startX, startY)
            if (g0 > 0) far = max(0.0, 1 - goalAt(ox, oy) / g0.toDouble())
        }
        camera.jump()
        upAt = now
        sauls.clear(); spears.clear(); stones.clear()
        for (t in towers) { t.saul = null; t.wait = 200; t.downUntil = -1 }
        for (s in seas) if (s.t >= 0) resetSea(s)
        attackWait = 300
        safeUntil = 0; emergeAt = 0; sunUntil = 0
        state = State.WAIT             // until the player is ready again
        emit("up", headX, headY, n = if (back == null) riseNotes else 0)
    }

    private val fellX: Int get() = trX[lastBefore and (CAP - 1)]
    private val fellY: Int get() = trY[lastBefore and (CAP - 1)]
    private var lastBefore = 0

    private fun home(t: Twin) { t.x = t.homeX; t.y = t.homeY; t.dir = t.homeDir; t.gone = false }

    /** The riddles in these cells are as they were in the beginning. Harps that he has taken stay taken. */
    private fun reset(there: (Int, Int) -> Boolean) {
        for (b in timed) if (there(b.x, b.y)) { b.on = false; b.onAt = -1; b.done = false }
        for (b in plates) if (there(b.x, b.y)) b.on = false
        for (b in stars) if (there(b.x, b.y)) { b.on = false; b.onAt = -1 }
        for (l in laps) if (there(l.x0, l.y0)) { l.on = false; l.onAt = -1; l.turns = 0.0; l.done = 0; l.last = 0 }
        for (g in gates) if (g.ch != null && there(g.x0, g.y0)) { g.latched = false; g.keptAt = -1; g.target = g.not; g.open = if (g.not) 1.0 else 0.0 }
        for (b in bridges) if (there(b.x0, b.y0)) { b.latched = false; b.keptAt = -1; b.out = 0.0 }
        for (s in sheep) if (there(s.homeX, s.homeY)) { s.x = s.homeX; s.y = s.homeY; s.px = s.x; s.py = s.y; s.hop = 0; s.alone = 0 }
        for (t in twins) if (there(t.homeX, t.homeY)) { home(t); t.stand() }
        for (a in slings) if (there(a.x, a.y)) a.empty = 0
        for (a in towers) if (there(a.ax0, a.ay0)) { a.on = false; a.onAt = -1; a.hit = 0; a.hitAt = -9999 }
        asTheyStand()
    }

    /** Somebody stands on it: David, a note of his, a sheep, a friend. */
    private fun pressed(p: Plate): Boolean {
        if (p.has(ox, oy) || sheep.any { p.has(it.x, it.y) } || twins.any { p.has(it.x, it.y) }) return true
        var on = false
        each(p) { c -> if (noteOn(c % map.w, c / map.w) >= 0) on = true }
        return on
    }

    /** Who stands on a plate from the beginning has opened its gate before David
     *  looks at the room for the first time: nothing clicks then, it is so. */
    private fun asTheyStand() {
        for (p in plates) if (!p.on && pressed(p)) { p.on = true; p.onAt = -1 }
        for (g in gates) if (g.need == 0 && !g.latched) { g.target = if (g.not) !g.ch!!.on else g.ch!!.on; g.open = if (g.target) 1.0 else 0.0 }
        for (b in bridges) if (!b.latched && b.ch.on) b.out = b.len.toDouble()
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
        return noteOn(x, y) >= 0 || sheepOn(x, y) != null || twinOn(x, y) != null
    }

    /** Until then the sun stands still, and with it all clocks, Saul and his spears. */
    var sunUntil = 0; private set
    val stopped: Boolean get() = now < sunUntil

    private fun thingsTick() {
        for (p in plates) {
            val on = pressed(p)
            if (on != p.on) {
                p.on = on
                if (on) p.onAt = now
                emit(if (on) "plateOn" else "plateOff", p.midX, p.midY, p.ch.name)
            }
        }
        for (s in stars) if (s.on && !s.ch.on) {
            if (stopped) s.onAt++
            else if (now - s.onAt > STAR_HOLD) {
                s.on = false
                emit("starOff", s.x.toDouble(), s.y.toDouble())
            }
        }
        for (b in timed) if (b.runs) {
            if (stopped) { b.onAt++; continue }
            val left = holdOf(b) - (now - b.onAt)
            if (left <= 0) { b.on = false; emit("buttonUp", b.midX, b.midY, b.ch.name) }
            // the clock ticks, and faster towards the end
            else if (if (left <= 600) left % 100 == 0 else left % 200 == 100) emit("clock", b.midX, b.midY, b.ch.name, left / 100)
        }
        for (g in gates) gateTick(g)
        for (b in bridges) bridgeTick(b)
        for (s in sheep) sheepTick(s)
        along()
        for (a in slings) if (a.empty > 0) a.empty--
        harpRoom?.let { harpRoomTick(it) }
        if (!stopped) for (s in seas) seaTick(s)
    }

    private fun gateTick(g: Gate) {
        val gx = (g.x0 + g.x1) / 2.0; val gy = (g.y0 + g.y1) / 2.0
        if (g.need > 0) {
            if (g.latched) g.target = true
            else {
                val near = harpRoom != null && g === gates[0] || abs(ox - gx) + abs(oy - gy) < 9
                val f = if (near) min(harpsTaken, g.need) else g.filled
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
            val on = if (g.not) !g.ch!!.on else g.ch!!.on || g.latched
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
        val onPlate = plates.any { it.has(s.x, s.y) }
        val near = abs(ox - s.x) + abs(oy - s.y) < 4
        if (onPlate || near || (s.x == s.homeX && s.y == s.homeY)) { s.alone = 0; return }
        s.alone++
        if (s.alone == s.patience - Sheep.BLEAT) emit("bleat", s.x.toDouble(), s.y.toDouble())
        if (s.alone < s.patience || (s.alone - s.patience) % Sheep.TROT != 0) return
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
                if (map.at(nx, ny) != FLOOR || gateAt[id(nx, ny)] != null || plates.any { it.has(nx, ny) }) continue
                val n = id(nx, ny)
                if (n !in dist) { dist[n] = dist[c]!! + 1; q.addLast(n) }
            }
        }
        val here = dist[id(s.x, s.y)] ?: return -1
        for (d in 0..3) {
            val nx = s.x + dx(d); val ny = s.y + dy(d)
            val k = dist[id(nx, ny)] ?: continue
            if (k < here && (open(nx, ny) || seaAt[id(nx, ny)] != null) && !busy(nx, ny)) return d        // (through the sea it swims)
        }
        return -1
    }

    private var nextHarpAt = 0

    private fun harpRoomTick(r: HarpRoom) {
        if (harps.any { it.x in r.x0..r.x1 && it.y in r.y0..r.y1 }) { nextHarpAt = 0; return }
        if (gates[0].need <= harpsTaken) return
        if (nextHarpAt == 0) { nextHarpAt = now + 40; return }
        if (now < nextHarpAt) return
        for (k in 0 until 400) {
            val x = if (harpsTaken == 0) ox - 5 else rng.nextInt(r.x0, r.x1 + 1)
            val y = if (harpsTaken == 0) oy - 3 else rng.nextInt(r.y0, r.y1 + 1)
            val far = (x - ox) * (x - ox) + (y - oy) * (y - oy)
            if (map.at(x, y) == FLOOR && !busy(x, y) && far > 16 && gateAt[id(x, y)] == null) {
                addHarp(Harp(x, y, true))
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
            } else for (b in s.ch.sources) if (b is Button && b.on && b.hold == 0) { var free = true; each(b) { c -> if (busy(c % map.w, c / map.w)) free = false }; if (free) b.on = false }     // it was not enough: once more, please
            return
        }
        val i = id(ox, oy)
        val here = s.k[i]
        s.t += if (here == null && s.t > s.hold) 3 else 1             // once he is out, it falls together
        if (here != null && state == State.PLAY && here < s.closedTo() - 0.4) {
            // the wave carries him back to the shore, and takes a note
            emit("swept", headX, headY)
            if (notes == 0) return fall(dir)
            scatter(max(0, notes - HURT))
            riseNotes = notes
            down()
            ashore = shore(s)
            return
        }
        if (s.closedTo() > s.len + 0.5) resetSea(s)
    }

    private fun resetSea(s: SeaPath) {
        s.t = -1
        for (src in s.ch.sources) if (src is Button) src.on = state == State.PLAY && src.has(ox, oy)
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
            if (++n > 26 || !map.inside(x, y) || !flies(x, y) && gateAt[id(x, y)] != null) return null
        }
        return laneFrom(x, y, d)
    }

    /** [far]: thrown from a wall it flies over any water that has a path beyond; else it is lost in it after some cells. */
    fun laneFrom(sx: Int, sy: Int, d: Int, far: Boolean = false): Lane {
        var len = 0
        var x = sx; var y = sy
        var away = 0                 // cells since the path ended
        var seen = false
        while (len < 60) {
            val nx = x + dx(d); val ny = y + dy(d)
            val t = targetAt[id(nx, ny)]
            if (t != null && t.rings && (!t.rope || map.at(nx, ny) == SOLID)) return Lane(sx, sy, d, len + 1, false, t, len + 1)
            if (!flies(nx, ny)) return Lane(sx, sy, d, len, false, ropeOn(sx, sy, d, len), ropeAt(sx, sy, d, len))
            x = nx; y = ny
            len++
            if (isPath(x, y)) { away = 0; seen = true } else if (seen && ++away >= 4 && !(far && (1..16).map { Pair(x + dx(d) * it, y + dy(d) * it) }.takeWhile { flies(it.first, it.second) }.any { isPath(it.first, it.second) })) {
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

    /** How far he has come since he set out or got up: 0 (the start) .. 1 (the crown). */
    var far = 0.0; private set
    private fun lerp(a: Double, b: Double) = a + (b - a) * far

    // How hard Saul is depends on [far] alone, and grows all the way: he comes
    // more often, aims less long, and more and more often two come together.
    private val pause: Double get() = pauseAt(far)
    /** Seconds between two attacks for somebody who has come so far (0..1), where the rate is 1. */
    fun pauseAt(f: Double) = 4.2 + (1.9 - 4.2) * f
    private val aim: Int get() = aimAt(far)
    private fun aimAt(f: Double) = (AIM + 45 * (1 - f)).toInt()
    private val pair: Double get() = pairAt(far)
    /** How often two throw together. */
    fun pairAt(f: Double) = max(0.0, 0.9 * (f - 0.35))
    private val along: Double get() = lerp(0.12, 0.32)

    private fun attackTick() {
        val a = if (state == State.PLAY) attacks.lastOrNull { it.has(ox, oy) } else attackNow
        if (a !== attackNow) {
            if (a != null && a.rate > 0) {
                if (a.along < 0 && rooms.any { it.x0 == a.x0 && it.y0 == a.y0 && it.x1 == a.x1 }) attackWait = max(attackWait, THINK)
                else if ((attackNow?.rate ?: 0.0) <= 0) attackWait = max(attackWait, 240)                       // out of a peaceful place
            }
            attackNow = a
        }
        if (attackWait > 0) { attackWait--; return }
        if (a == null || a.rate <= 0 || state == State.WAIT || state == State.WON || how["spears"] <= 0) return
        if (camera.sliding) return                    // nobody aims while the world is on the move
        if (sauls.any { !it.thrown && it.tower == null }) return
        var made = if (attack(a)) 1 else 0
        if (made == 1 && rng.nextDouble() < pair && attack(a)) made++
        attackWait = if (made == 0) 20 else (pause / a.rate * 200 * (0.7 + 0.6 * rng.nextDouble()) * 100 / how["spears"]).toInt()
    }

    private fun attack(a: Attack): Boolean {
        val part = if (a.along >= 0) a.along else along
        for (k in 0 until 24) {
            predict(rng.nextInt(2, 7))
            val d = if (rng.nextDouble() < part) {
                if (rng.nextDouble() < 0.75) (ahead[2] + 2) % 4 else ahead[2]
            } else (ahead[2] + (if (rng.nextBoolean()) 1 else 3)) % 4
            val px = ahead[0]; val py = ahead[1]
            if (!isPath(px, py)) continue
            val l = lane(px, py, d) ?: continue
            if (l.len < 2 || !good(l)) continue
            // the classic's rule: from the far side rather than the near one
            val near = abs(l.sx - ox) + abs(l.sy - oy)
            val back = lane(px, py, (d + 2) % 4)
            val from = if (back != null && good(back) && abs(back.sx - ox) + abs(back.sy - oy) > near && rng.nextDouble() < 0.7 && fair(back, aim + THROW)) back
                       else if (fair(l, aim + THROW)) l else continue
            sauls.add(Saul(from, now, aim, null))
            emit("saul", from.sx.toDouble(), from.sy.toDouble())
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
        // a spear that sticks in a plate would look as if it held it down
        val ex = l.sx + dx(l.d) * l.len; val ey = l.sy + dy(l.d) * l.len
        if (plates.any { it.has(ex, ey) } || buttons.any { it.has(ex, ey) }) return false
        // his spears don't know the ways through a portal
        for (i in 1..l.len) if (portalAt[id(l.sx + dx(l.d) * i, l.sy + dy(l.d) * i)] != null) return false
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
        if (now < t.downUntil || t.on || now - t.hitAt < Tower.REEL) return
        // the more stones have hit the giant, the faster he throws
        val hot = 1 - 0.22 * t.hit
        val f = if (t.calm) 0.0 else far
        if (s != null) {
            // (an even rhythm could miss somebody who walks even rounds for minutes)
            if (s.thrown && now - s.born > s.aim + THROW + 60) { t.saul = null; t.wait = ((110 - 60 * f + rng.nextInt(60)) * hot).toInt() }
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
        t.saul = Saul(laneFrom(sx, sy, t.dir, true), now, ((aimAt(f) - 23) * hot).toInt(), t).also { sauls.add(it) }
        emit("saul", sx.toDouble(), sy.toDouble())
    }

    private fun spearTick() {
        for (t in towers) towerTick(t)
        attackTick()
        for (s in sauls) {
            val age = now - s.born
            if (s.hitAt >= 0) { if (now - s.hitAt > 130) s.gone = true; continue }
            if (age == s.aim) emit("aim", s.lane.sx.toDouble(), s.lane.sy.toDouble())
            if (!s.thrown && age >= s.aim + THROW) {
                s.thrown = true
                // gates may have moved since he took aim
                val l = laneFrom(s.lane.sx, s.lane.sy, s.lane.d, s.tower != null)
                spears.add(Spear(l, now))
                emit("throw", l.sx.toDouble(), l.sy.toDouble())
            }
            if (age > s.aim + THROW + LINGER || s.hitAt >= 0 && now - s.hitAt > 130) s.gone = true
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
            val n = (at + 0.5).toInt()
            val wool = if (n in 1..l.len) sheepOn(l.sx + dx(l.d) * n, l.sy + dy(l.d) * n) else null
            if (wool != null) { s.done = true; inWool(wool, "spear", s.lane.d); continue }
            if (l.target != null && at >= l.targetAt && !s.struck) { s.struck = true; if (l.target.rings) strike(l.target) }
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

    /** A spear or a stone hits a gong or a rope. */
    private fun strike(t: Target) {
        t.on = true
        t.onAt = now
        emit(if (t.rope) "cutRope" else "gong", t.midX, t.midY, t.ch.name)
    }

    /** A stone ends at a shield. (The giant's spears fly over it: its bearer ducks.) */
    private fun clang(t: Twin, dir: Int) {
        t.clangAt = now
        emit("clang", t.x - 0.4 * dx(dir), t.y - 0.4 * dy(dir), n = dir)
    }

    /** What flies gets stuck in a sheep's wool. */
    private fun inWool(s: Sheep, what: String, dir: Int) {
        s.noAt = now
        emit("wool", s.x.toDouble(), s.y.toDouble(), what, dir)
        if (now - s.bleatAt > 100) { s.bleatAt = now; emit("bleat", s.x.toDouble(), s.y.toDouble()) }
    }

    /** The stones from the slings fly on, cell by cell: through open gates and portals, until something stops them. */
    private fun stoneTick() {
        for (s in stones) {
            if (s.k == 0) {
                val nx = s.x + dx(s.d); val ny = s.y + dy(s.d)
                val i = if (map.inside(nx, ny)) id(nx, ny) else -1
                val t = targetAt[i]
                // (a giant is hit where one sees him: his head is as large as three rows)
                val wall = towers.firstOrNull { now >= it.downUntil && !it.on && (if (it.skin == "") 0.9 else 1.6).let { r -> abs(it.px - nx) < (if (dx(it.dir) != 0) 0.9 else r) && abs(it.py - ny) < (if (dx(it.dir) != 0) r else 0.9) } }
                val shield = twins.firstOrNull { it.covers(nx, ny, s.d) }
                if (shield != null) { clang(shield, dir = s.d); s.done = true; continue }
                val saul = sauls.firstOrNull { it.hitAt < 0 && it.tower == null && it.lane.sx == nx && it.lane.sy == ny }
                val wool = sheepOn(nx, ny)
                if (wall != null) {
                    // the king on his wall stands before whatever hangs there
                    if (wall.ch != null) {
                        wall.hit++; wall.hitAt = now
                        if (wall.hit >= wall.hits) {
                            wall.on = true; wall.onAt = now
                            for (t in twins) if (t.shield >= 0) t.gone = true
                            emit("felled", wall.px, wall.py, wall.ch.name)
                        } else emit("reels", wall.px, wall.py, wall.ch.name, wall.hit)
                    } else wall.downUntil = now + Tower.DOWN
                    wall.saul?.let { it.gone = true }
                    wall.saul = null
                    emit("dazed", wall.px, wall.py)
                    s.done = true; continue
                }
                if (t != null && t.rings) { strike(t); if (!t.rope || map.at(nx, ny) == SOLID) { s.done = true; continue } }
                if (saul != null) {
                    saul.hitAt = now
                    attackWait = max(attackWait, DAZED)
                    emit("dazed", nx.toDouble(), ny.toDouble())
                    s.done = true; continue
                }
                if (wool != null) { inWool(wool, "stone", s.d); s.done = true; continue }
                if (towers.any { !it.on && it.skin != "" && abs(it.px - nx) < 0.9 && abs(it.py - ny) < 2.7 }) { emit("clang", s.x + 0.45 * dx(s.d), s.y + 0.45 * dy(s.d), "armour", s.d); s.done = true; continue }
                if (i < 0 || !flies(nx, ny)) { emit("clack", s.x + 0.45 * dx(s.d), s.y + 0.45 * dy(s.d)); s.done = true; continue }
            }
            if (++s.k < STONE) continue
            s.k = 0
            s.x += dx(s.d); s.y += dy(s.d)
            portalAt[id(s.x, s.y)]?.let { s.x = it.other.x; s.y = it.other.y; emit("stoneOut", s.x.toDouble(), s.y.toDouble(), it.color) }
        }
        stones.removeAll { it.done }
    }

    // ------------------------------------------------------------------- ticks

    /** Puts David at the start of the world, at lamp [at], or at the door of
     *  room [at] - [ROOMS], with some notes and a score, and without the harps
     *  he has [taken] already (their numbers). He sets off at once, or [rests] until the first swipe. */
    fun begin(at: Int = -1, withNotes: Int = -1, withScore: Int = 0, taken: Collection<Int> = emptyList(), rests: Boolean = false) {
        score = withScore
        for (i in taken) harps.getOrNull(i)?.taken = true
        harpsTaken = taken.size
        if (at < 0) {
            putDavid(startX, startY, startDir, if (withNotes >= 0) withNotes else if (harpRoom != null) 0 else 5)
            if (harpRoom == null) revealAt = -100000
            else attackWait = THINK                     // in the first room of all a beginner finds out how to steer
        } else {
            val past = rooms.getOrNull(at - PAST)
            if (past != null) return beginBehind(past, withNotes, rests)
            val r = rooms.getOrNull(at - ROOMS)
            val l = lamps.lastOrNull { if (r != null) goalAt(it.x, it.y) >= goalAt(r.px, r.py) else it.order <= at }
            for (o in lamps) if (l != null && o.order <= l.order) { o.lit = true; o.litAt = -9999 }
            if (r != null) putDavid(r.px, r.py, r.dir, if (withNotes >= 0) withNotes else 5)
            else putDavid(l!!.x, l.y, l.dir, if (withNotes >= 0) withNotes else 5)
            room = r; r?.seen = true
            opened()
            for (q in rooms) if (goalAt(q.px, q.py) > goalAt(ox, oy)) q.seen = true        // those behind him are not new
            // (somebody who doesn't want rooms to wait for him has to swipe for the first step all the same)
            val look = r != null && how.yes("look")
            state = if (rests && !look) State.WAIT else State.PLAY
            if (rests && look) { room = null; r!!.seen = false; enter(ox, oy) }
            val g0 = goalAt(startX, startY)
            if (g0 > 0) far = max(0.0, 1 - goalAt(ox, oy) / g0.toDouble())
        }
        asTheyStand()
        camera.jump()
    }

    /** ... at the way out of a room he has solved. */
    private fun beginBehind(r: Room, withNotes: Int, rests: Boolean) {
        for (o in lamps) if (goalAt(o.x, o.y) >= goalAt(r.ex, r.ey)) { o.lit = true; o.litAt = -9999 }
        val on = (0..3).firstOrNull { goalAt(r.ex + dx(it), r.ey + dy(it)) in 0 until goalAt(r.ex, r.ey) } ?: r.dir
        putDavid(r.ex, r.ey, on, if (withNotes >= 0) withNotes else 5)
        room = null
        opened()
        room = r; r.seen = true
        state = if (rests) State.WAIT else State.PLAY
        val g0 = goalAt(startX, startY)
        if (g0 > 0) far = max(0.0, 1 - goalAt(ox, oy) / g0.toDouble())
        asTheyStand()
        camera.jump()
    }

    /** What he has passed on the way to where he is, is open. */
    private fun opened() {
        revealAt = -100000
        if (harpRoom != null) {
            harpRoom = null
            gates[0].let { it.latched = true; it.target = true; it.open = 1.0; it.filled = it.need }
        }
        for (g in gates) if (!g.not && passed(g.x0, g.y0, g.x1, g.y1)) { g.latched = true; g.target = true; g.open = 1.0; if (g.need > 0) g.filled = g.need }
        for (b in bridges) if (passed(b.x0, b.y0, b.x1, b.y1)) { b.latched = true; b.out = b.len.toDouble() }
        // ... and what opened it is as he left it: the buttons are down, the giant lies there, the walls have fallen
        for (c in (gates.filter { it.latched && it.ch != null }.map { it.ch!! } + bridges.filter { it.latched }.map { it.ch }).distinct()) {
            settle(c)
            for (q in c.sources) {
                // (long ago: nothing falls over once more)
                if (q is Tower) { q.on = true; q.hit = q.hits; q.onAt = LONG_AGO } else if (q is Laps) { q.on = true; q.done = q.need; q.onAt = LONG_AGO }
                else if (q is Timed && q.on) q.onAt = LONG_AGO
            }
        }
        for (t in twins) if (t.shield >= 0 && towers.any { it.on && t.room?.has(it.ax0, it.ay0) == true }) t.gone = true
    }

    /** The way to where he is led through these cells. */
    private fun passed(x0: Int, y0: Int, x1: Int, y1: Int): Boolean =
        rooms.none { it === room && it.has(x0, y0) } && (y0..y1).any { y -> (x0..x1).any { x -> goalAt(x, y) > goalAt(ox, oy) } }

    /** For the checks: a spear from cell (x, y) in direction [d], flying now. */
    fun testSpear(x: Int, y: Int, d: Int) { spears.add(Spear(laneFrom(x, y, d), now)) }

    /** Everything but the view stands still for the moment. */
    val held: Boolean get() = (looking || camera.waits) && state != State.FALLEN

    fun tick() {
        ticks++
        if (held) {
            prevHeadX = headX; prevHeadY = headY; prevHeadAng = headAng; prevBodyS = bodyS
            if (looking) lookFor++
            camera.tick()
            return
        }
        now++
        if (state == State.PLAY) playTicks++
        glide()
        if (state == State.FALLEN && now - fellAt >= FALL) getUp()
        if (stopped) { for (s in sauls) if (s.hitAt < 0) s.born++; for (s in spears) s.born++ }
        else if (state != State.WAIT && state != State.OVER) spearTick()
        stoneTick()
        thingsTick()
        camera.tick()
    }

    /** Straight-line distance from David. */
    fun distance(x: Double, y: Double): Double = sqrt((x - headX) * (x - headX) + (y - headY) * (y - headY))
}
