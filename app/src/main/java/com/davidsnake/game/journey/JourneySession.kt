package com.davidsnake.game.journey

import com.davidsnake.game.GameInfo
import com.davidsnake.game.LearnedRecognizer
import com.davidsnake.game.Reading
import com.davidsnake.game.Recognizer
import kotlin.math.abs
import kotlin.math.hypot

/**
 * One run of the journey: takes the finger (or keys) and the clock, runs
 * the game and its scene, and writes everything down ([lab], one JSON line
 * each) so that the run can be replayed exactly: seed, view, settings and
 * turns with their ticks, and the finger's strokes. Free of Android and of
 * the browser.
 *
 * Swipes are read as in the classic game (README, "Reading the finger every
 * frame"); the game itself keeps a turn that comes a little early.
 */
class JourneySession(files: List<String>, private val seed: Int, private val from: Start, how: Settings,
                     version: String, wall: String, private val lab: (String) -> Unit) {

    /** Where a run begins: at the start (-1), a lamp or a room ([JourneyGame.begin]), or the [place]
     *  of that name, with so many notes (-1: the usual), a score, and without the harps already taken
     *  (of the zones with the sum [zones]: in others they have other numbers). */
    class Start(val at: Int = -1, val notes: Int = -1, val score: Int = 0, val taken: List<Int> = emptyList(),
                val place: String = "", val zones: String = "", /** what was played before this session */ val earlier: Scene.Earlier = Scene.Earlier()) {
        companion object {
            /** Reads what [JourneySession.kept] wrote ("ZONE:0", "room:NAME", "past:NAME", each with notes and score), or "" (the start). */
            fun of(text: String): Start {
                val w = text.trim().split(' ')
                if (w[0].isEmpty()) return Start()
                val n = w.drop(1).associate { it.substringBefore('=') to it.substringAfter('=', "") }
                return Start(-1, n["n"]?.toIntOrNull() ?: 5, n["s"]?.toIntOrNull() ?: 20,
                    (n["t"] ?: "").split('.').mapNotNull { it.toIntOrNull() }, w[0], n["z"] ?: "",
                    Scene.Earlier((n["p"]?.toIntOrNull() ?: 0) * TEN, n["f"]?.toIntOrNull() ?: 0, n["h"]?.toIntOrNull() ?: 0))
            }
        }
    }

    companion object {
        /** What is seen of the world, on every screen: a phone's shape. */
        const val VIEW_W = 33.0
        const val VIEW_H = 15.0
        /** This far is a swipe, not a tap. */
        private const val SET_OFF_DP = 20f
        private const val TEN = 10000 / JourneyGame.TICK_MS         // ten seconds of play, in ticks: so exactly is the time kept
        // a double tap marks the moment, as in the classic's test mode
        private const val TAP_MS = 300L
        private const val TAP_DP = 12f
        private const val DOUBLE_MIN_MS = 70L     // sooner is a contact that broke, not a second tap
        private const val DOUBLE_MS = 300L
        private const val DOUBLE_DP = 15f
    }

    val game = JourneyGame(JourneyMap.load(files), seed, VIEW_W, VIEW_H)
    val scene = Scene(game)
    private var recognizer: Recognizer = LearnedRecognizer(reading = Reading())
    private val info = object : GameInfo {
        override val heading get() = game.intendedDir
        override val hasTail get() = game.hasTail
        override fun room(dir: Int) = game.room(dir)
        override val keepsTurns get() = true
    }

    /** The worlds that one can begin at: the name of their first lamp, the zone, and their rooms' names. */
    val chapters: List<Triple<String, Zone, List<String>>> = game.map.zones.mapNotNull { z ->
        game.lamps.firstOrNull { it.x in z.x0 until z.x0 + z.w }?.let { l ->
            Triple(game.nameOf(l), z, game.rooms.filter { it.x0 in z.x0 until z.x0 + z.w }.sortedByDescending { game.goalAt(it.px, it.py) }.map { "room:" + it.name }) }
    }

    /** Called when a double tap marks the moment. */
    var onMark: (() -> Unit)? = null
    var marks = 0; private set
    private var over = false
    private val sum = JourneyMap.sum(files)
    /** Where it began: -1, a lamp or a room. */
    val at: Int = if (from.place.isEmpty()) from.at
        else if (from.place.startsWith("room:")) roomNamed(from.place.substring(5), JourneyGame.ROOMS)
        else if (from.place.startsWith("past:")) roomNamed(from.place.substring(5), JourneyGame.PAST)
        else game.lampNamed(from.place)

    private fun roomNamed(name: String, first: Int) = game.rooms.indexOfFirst { it.name == name }.let { if (it < 0) -1 else first + it }

    init {
        val fresh = at < 0 && from.place.isNotEmpty()                 // a place that is no more
        val taken = if (fresh || from.zones.isNotEmpty() && from.zones != sum) emptyList() else from.taken
        val notes = if (fresh) -1 else from.notes; val score = if (at < 0) how["first"].toInt() else from.score
        lab("""{"k":"run","v":2,"app":"$version","wall":"$wall","seed":$seed,"at":$at,"notes":$notes,"score":$score,"taken":"${taken.joinToString(".")}","rests":1,"zones":"$sum","set":"$how"}""")
        game.set(how)
        game.begin(at, notes, score, taken, true)
        // the end card tells of the whole journey, not of what was played since the last "Continue"
        if (!fresh) scene.earlier = Scene.Earlier(from.earlier.ticks, from.earlier.falls, maxOf(0, from.earlier.harps - game.harpsTaken))
    }

    /** Where a later run can go on, with what he has now: in the room where he is, behind the last one he has solved, or, after
     *  a fall, at the world's lamp. "" while there is no lamp yet, or when all is over. */
    fun kept(): String {
        val l = game.lamp ?: return ""
        if (game.state == JourneyGame.State.OVER || game.state == JourneyGame.State.WON || game.harpRoom != null) return ""
        val notes = if (game.state == JourneyGame.State.FALLEN) game.riseNotes else game.notes
        val score = if (game.state == JourneyGame.State.FALLEN && !game.washed) game.score - game.riseNotes else game.score
        if (notes + score == 0 && game.state == JourneyGame.State.FALLEN) return ""
        // (leaving the game is no fall: nobody has to do again what he had done)
        val r = game.room?.takeIf { (game.state != JourneyGame.State.FALLEN || game.washed) && game.goalAt(it.px, it.py) < game.goalAt(l.x, l.y) }
        val place = if (r == null) game.nameOf(l) else if (game.goalAt(game.ox, game.oy) in 0..game.goalAt(r.ex, r.ey)) "past:${r.name}" else "room:${r.name}"
        return "$place n=$notes s=$score t=${game.harps.indices.filter { game.harps[it].taken }.joinToString(".")} z=$sum" +
            " p=${(scene.earlier.ticks + game.playTicks) / TEN} f=${scene.earlier.falls + game.falls} h=${scene.earlier.harps + game.harpsTaken}"
    }

    /** The number of the world he has come to (of [chapters]), or -1 before the first lamp. */
    val world: Int get() = game.lamp?.let { l -> chapters.indexOfLast { it.first == game.nameOf(l) || game.map.zoneAt(l.x) === it.second } } ?: -1

    /** The player wants another view, or other rules. */
    fun set(how: Settings) {
        if (how.toString() == game.how.toString()) return
        lab("""{"k":"set","n":${game.ticks},"set":"$how"}""")
        game.set(how)
    }

    // ------------------------------------------------------------- the clock

    private var rest = 0.0

    /** How far into the next tick the picture is, 0..1. */
    val part: Double get() = rest / JourneyGame.TICK_MS

    /** Runs [dtMs] of play and hands what happened to [hear]. */
    fun frame(dtMs: Double, hear: (Event) -> Unit) {
        val dt = if (dtMs > 100) 100.0 else dtMs
        val swiped = recognizer.tick(info)
        // (in the first moments in the door of a new room the finger is still steering on the way here)
        if (game.deaf) afresh() else if (game.state != JourneyGame.State.FALLEN) for (c in swiped) turn(c.dir, "swipe")
        // a first swipe the way he faces already is no turn, but it sets him off
        if ((game.state == JourneyGame.State.WAIT || game.looking) && far > SET_OFF_DP) turn(game.dir, "swipe")
        recognizer.ticked(info)
        rest += dt
        while (rest >= JourneyGame.TICK_MS) {
            rest -= JourneyGame.TICK_MS
            game.tick()
        }
        for (e in game.events) {
            scene.happened(e)
            hear(e)
            // up again, or in a new room, he waits for the next swipe, not for the end of the last one
            if (e.kind == "up" || e.kind == "look") afresh()
            when (e.kind) {
                "fall", "swept", "lamp", "crown", "gateOpen", "bump", "button", "buttonUp", "passed", "hurt", "bank", "over", "sling", "gong", "cutRope", "sun", "lap", "felled" ->
                    lab("""{"k":"${e.kind}","n":${game.ticks},"x":${game.ox},"y":${game.oy},"notes":${game.notes},"score":${game.score}}""")
                "look" -> lab("""{"k":"look","n":${game.ticks},"room":"${e.tag}"}""")
            }
        }
        game.events.clear()
        scene.step(dt / 1000)
        if (game.state == JourneyGame.State.WON) end("won")
        if (game.state == JourneyGame.State.OVER) end("over")
    }

    /** A turn from a key, or from a recognized swipe. */
    fun turn(d: Int, by: String) {
        told = true
        lab("""{"k":"turn","n":${game.ticks},"d":$d,"by":"$by"}""")
        game.turn(d)
    }

    /** The run is won or left: its last line. */
    fun end(why: String) {
        if (over) return
        over = true
        lab("""{"k":"end","why":"$why","n":${game.ticks},"x":${game.ox},"y":${game.oy},"notes":${game.notes},"score":${game.score},"harps":${game.harpsTaken},"hits":${game.hits},"bumps":${game.bumps},"falls":${game.falls},"ms":${game.playTicks * JourneyGame.TICK_MS}}""")
    }

    // ------------------------------------------------------------ the finger

    private var inStroke = false
    private var told = false                 // this finger has made a turn
    private var t0 = 0L
    private var n0 = 0
    private var x0 = 0f
    private var y0 = 0f
    private var span = 0f                    // how far this finger, or the last one, got from where it landed: a tap or a swipe
    private var fx = 0f                      // ... and how far from here, where it was when the game began to wait for a swipe:
    private var fy = 0f
    private var far = 0f                     // that sets him off
    private var lastT = 0L
    private var qx = 0
    private var qy = 0
    private var ptT = 0L
    private val pts = StringBuilder()
    private var tapUp = -9999L
    private var tapX = 0f
    private var tapY = 0f

    /** The game waits for a new swipe: what this finger has done so far is none, nor does the reader keep any of it. A finger that
     *  still lies on the glass begins anew from where it is. */
    private fun afresh() {
        far = 0f
        recognizer = LearnedRecognizer(reading = Reading())
        if (inStroke) { fx = qx / 10f; fy = qy / 10f; told = false; recognizer.down(lastT, fx, fy) }
    }

    private fun q(v: Float) = kotlin.math.floor(v * 10 + 0.5f).toInt()

    private fun point(t: Long, x: Float, y: Float) {
        if (pts.isNotEmpty()) pts.append(';')
        qx = q(x); qy = q(y)
        pts.append(t - ptT).append(',').append(qx).append(',').append(qy)
        ptT = t
        span = maxOf(span, hypot(x - x0, y - y0)); far = maxOf(far, hypot(x - fx, y - fy))
    }

    /** The game rests, or the phone has taken the touch away: what the fingers had begun is forgotten, or he would do it later. */
    fun forget() {
        recognizer = LearnedRecognizer(reading = Reading())
        inStroke = false; span = 0f; far = 0f; tapUp = -9999
    }

    /** Positions in dp, times in ms. */
    fun down(t: Long, x: Float, y: Float) {
        inStroke = true
        told = false
        t0 = t; n0 = game.ticks; x0 = x; y0 = y; span = 0f; fx = x; fy = y; far = 0f; lastT = t; ptT = t
        pts.setLength(0)
        point(t, x, y)
        recognizer.down(t, x, y)
    }

    fun move(tIn: Long, x: Float, y: Float) {
        if (!inStroke) return
        val t = maxOf(tIn, lastT)
        lastT = t
        point(t, x, y)
        for (c in recognizer.move(t, x, y, info)) turn(c.dir, "swipe")
        // the same swipe again while its turn still waits is nothing new to
        // the reader, but the turn waits on
        val d = game.intendedDir
        if (!told && d != game.dir && (x - fx) * dx(d) + (y - fy) * dy(d) > SET_OFF_DP) turn(d, "swipe")
    }

    fun up(tIn: Long, x: Float, y: Float, cancelled: Boolean = false) {
        if (!inStroke) return
        val t = maxOf(tIn, lastT)
        inStroke = false
        if (!cancelled) {
            point(t, x, y)
            for (c in recognizer.up(t, x, y, info)) turn(c.dir, "swipe")
        }
        lab("""{"k":"stroke","t":$t0,"n":$n0,"n1":${game.ticks},"pts":"$pts"}""")
        if (cancelled || t - t0 > TAP_MS || span > TAP_DP) { tapUp = -9999; return }
        if (t0 - tapUp in DOUBLE_MIN_MS..DOUBLE_MS && abs(x0 - tapX) + abs(y0 - tapY) <= DOUBLE_DP) {
            marks++
            lab("""{"k":"mark","n":$n0,"x":${game.ox},"y":${game.oy}}""")
            onMark?.invoke()
            tapUp = -9999
        } else { tapUp = t; tapX = x0; tapY = y0 }
    }
}
