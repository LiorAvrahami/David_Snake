// The journey in a browser: the shared game (app/.../journey) drawn on a
// canvas. index.html loads the files, runs the clock and plays the sounds.
@file:OptIn(ExperimentalJsExport::class)

package com.davidsnake.game.web

import com.davidsnake.game.Fingers
import com.davidsnake.game.journey.Event
import com.davidsnake.game.journey.Gfx
import com.davidsnake.game.journey.JourneyGame
import com.davidsnake.game.journey.JourneySession
import com.davidsnake.game.journey.Replay
import com.davidsnake.game.journey.Scene
import com.davidsnake.game.journey.Settings
import com.davidsnake.game.journey.Sounds
import kotlin.math.PI

private fun css(c: Int): String {
    val a = (c ushr 24) / 255.0
    return "rgba(${(c ushr 16) and 255},${(c ushr 8) and 255},${c and 255},$a)"
}

/** Canvas and images come as plain JavaScript objects, so no DOM library is needed. */
private class CanvasGfx(val c: dynamic, /** the sheets of sprites, by their names: "" for the one that all worlds use */ sheets: dynamic, places: String,
                        /** A picture of the scenery: its address, or a promise of the file, a Blob; or a new copy of it. */
                        val picture: (String, Boolean) -> dynamic) : Gfx {
    private class Place(val sheet: dynamic, val x: Double, val y: Double, val w: Double, val h: Double)
    private val place = HashMap<String, Place>()
    private val slices = HashMap<Int, dynamic>()
    lateinit var sliceName: (Int) -> String?

    init {
        for (line in places.split('\n')) {
            val w = line.trim().split(' ')
            if (w.size < 5) continue
            val sheet = sheets[if (w.size > 5) w[5] else ""]
            if (sheet != null) place[w[0]] = Place(sheet, w[1].toDouble(), w[2].toDouble(), w[3].toDouble(), w[4].toDouble())
        }
    }

    override fun save() { c.save() }
    override fun restore() { c.restore() }
    override fun move(x: Float, y: Float) { c.translate(x, y) }
    override fun turn(degrees: Float) { c.rotate(degrees * PI / 180) }
    override fun scale(x: Float, y: Float) { c.scale(x, y) }
    override fun clip(x: Float, y: Float, w: Float, h: Float) {
        c.beginPath(); c.rect(x, y, w, h); c.clip()
    }
    override fun alpha(a: Float) { c.globalAlpha = a }

    /** What was to be drawn and isn't in the atlas. */
    val missing = HashSet<String>()

    override fun sprite(name: String, x: Float, y: Float) {
        val p = place[name]
        if (p == null) { missing.add(name); return }
        c.drawImage(p.sheet, p.x, p.y, p.w, p.h, x - p.w / 2, y - p.h / 2, p.w, p.h)
    }

    private val spoilt = HashSet<String>()

    private fun load(i: Int): dynamic {
        if (i in slices) return slices[i]
        val name = sliceName(i) ?: return null
        val from = picture(name, spoilt.remove(name))
        val im = js("new Image()")
        slices[i] = im
        val again = { js("setTimeout")({ if (slices[i] === im) slices.remove(i) }, 1000) }          // keep() asks for it once more
        // what came but cannot be unpacked came damaged: the browser's own copy of it is no good either
        val bad = { spoilt.add(name); again() }
        val put = { b: dynamic -> if (slices[i] === im) slices[i] = b else b.close() }
        if (from !is String && bitmaps) {
            // only a blob is unpacked beside the game: of an image, createImageBitmap would do it right here
            from.then({ b: dynamic -> js("createImageBitmap")(b).then(put, bad) }, again)
            return im
        }
        im.onerror = bad
        if (bitmaps) im.onload = { js("createImageBitmap")(im).then(put, bad) }
        if (from is String) im.src = from else from.then({ b: dynamic -> im.src = js("URL").createObjectURL(b); null }, again)
        return im
    }

    private val bitmaps: Boolean = js("typeof createImageBitmap === 'function'")
    /** With bitmaps: only once it is unpacked (that takes a frame or two, and happens beside the game). */
    private fun loaded(im: dynamic): Boolean =
        im != null && (if (bitmaps) im.src == undefined else im.complete == true && im.naturalWidth > 0)

    override fun slice(i: Int, x: Float): Boolean {
        val im = load(i)
        if (!loaded(im)) return false
        c.drawImage(im, x, 0)
        return true
    }

    /** Keeps the slices from [a] to [b] at hand and lets the far ones go. */
    fun keep(a: Int, b: Int) {
        for (i in a..b) load(i)
        for (i in slices.keys.toList()) if (i < a - 1 || i > b + 1) { val old = slices.remove(i); if (bitmaps && loaded(old)) old.close() }
    }

    fun ready(a: Int, b: Int): Boolean = (a..b).all { i -> sliceName(i) == null || loaded(slices[i]) }

    override fun box(x: Float, y: Float, w: Float, h: Float, color: Int) {
        c.fillStyle = css(color); c.fillRect(x, y, w, h)
    }
    override fun disc(x: Float, y: Float, r: Float, color: Int) {
        c.fillStyle = css(color); c.beginPath(); c.arc(x, y, r, 0, 2 * PI); c.fill()
    }
    override fun ring(x: Float, y: Float, r: Float, width: Float, color: Int) {
        c.strokeStyle = css(color); c.lineWidth = width
        c.beginPath(); c.arc(x, y, r, 0, 2 * PI); c.stroke()
    }
    override fun line(x0: Float, y0: Float, x1: Float, y1: Float, width: Float, color: Int) {
        c.strokeStyle = css(color); c.lineWidth = width
        c.lineCap = "round"
        c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke()
    }
    override fun arc(x: Float, y: Float, r: Float, width: Float, from: Float, sweep: Float, color: Int) {
        c.strokeStyle = css(color); c.lineWidth = width
        c.lineCap = "butt"
        c.beginPath(); c.arc(x, y, r, (from - 90) * PI / 180, (from - 90 + sweep) * PI / 180); c.stroke()
    }
    override fun text(s: String, x: Float, y: Float, size: Float, color: Int, align: Int) {
        c.fillStyle = css(color)
        c.font = "700 ${size}px \"Trebuchet MS\", \"Segoe UI\", system-ui, sans-serif"
        c.textAlign = if (align < 0) "left" else if (align > 0) "right" else "center"
        c.fillText(s, x, y)
    }
    /** The light round him in the dark, painted once: clear in the middle, black at the rim. (A gradient over the whole picture in every
     *  frame costs a weak phone half its frames.) */
    private val lantern: dynamic by lazy {
        val n = 512; val k = js("document.createElement('canvas')"); k.width = n; k.height = n
        val q = k.getContext("2d"); val g = q.createRadialGradient(n / 2, n / 2, n / 2 * 0.55, n / 2, n / 2, n / 2)
        g.addColorStop(0.0, "rgba(6,6,20,0)"); g.addColorStop(0.6, "rgba(6,6,20,0.55)"); g.addColorStop(1.0, "rgba(6,6,20,1)")
        q.fillStyle = g; q.fillRect(0, 0, n, n); k
    }

    /** The dark everywhere, or only in the boxes [at], out of the lantern's picture and four plain boxes about it: their edges lie on whole
     *  pixels, or one would see them. */
    private fun dark(x: Double, y: Double, r: Double, strength: Float, at: FloatArray?): Boolean {
        if (c.getTransform == undefined) return false
        val m = c.getTransform()
        val a = (m.a as Number).toDouble(); val d = (m.d as Number).toDouble(); val e = (m.e as Number).toDouble(); val f = (m.f as Number).toDouble()
        if (m.b != 0 || m.c != 0 || a * r < 8 || d * r < 8) return false
        fun sx(v: Double) = (kotlin.math.round(a * v + e) - e) / a
        fun sy(v: Double) = (kotlin.math.round(d * v + f) - f) / d
        val x0 = sx(x - r); val x1 = sx(x + r); val y0 = sy(y - r); val y1 = sy(y + r); val far = 4000.0
        c.save()
        if (at != null) { c.beginPath(); for (i in at.indices step 4) c.rect(at[i], at[i + 1], at[i + 2], at[i + 3]); c.clip() }
        c.globalAlpha = strength
        c.drawImage(lantern, x0, y0, x1 - x0, y1 - y0)
        c.fillStyle = "rgb(6,6,20)"
        c.fillRect(x0 - far, y0 - far, x1 - x0 + 2 * far, far); c.fillRect(x0 - far, y1, x1 - x0 + 2 * far, far)
        c.fillRect(x0 - far, y0, far, y1 - y0); c.fillRect(x1, y0, far, y1 - y0)
        c.restore()
        return true
    }

    override fun night(x: Float, y: Float, r: Float, strength: Float, at: FloatArray?) {
        if (dark(x.toDouble(), y.toDouble(), r.toDouble(), strength, at)) return
        val far = 4000.0
        val g = c.createRadialGradient(x, y, r * 0.55, x, y, maxOf(r.toDouble(), 0.01))
        g.addColorStop(0.0, "rgba(6,6,20,0)")
        g.addColorStop(0.6, "rgba(6,6,20,${strength * 0.55})")
        g.addColorStop(1.0, "rgba(6,6,20,$strength)")
        c.fillStyle = g
        if (at == null) {
            c.fillRect(x - far, y - far, 2 * far, 2 * far)
            return
        }
        c.beginPath()
        for (i in at.indices step 4) c.rect(at[i], at[i + 1], at[i + 2], at[i + 3])
        c.fill()
    }
}

/** Plays the [nth] run of a log again (film.js): the picture at any tick. */
@JsExport
class Show(private val canvas: dynamic, atlas: dynamic, places: String, private val zones: Array<String>, picture: (String, Boolean) -> dynamic,
           private val log: String, private val nth: Int) {
    private val replay = Replay(zones.toList(), log.split('\n'), nth)
    private val game = replay.game
    private val scene = Scene(game)
    private val gfx = CanvasGfx(canvas.getContext("2d"), atlas, places, picture).also { it.sliceName = { i -> game.map.sliceName(i) } }
    val end: Int = replay.end
    val strange: Boolean = replay.strange

    fun to(tick: Int) {
        while (game.ticks < tick) {
            replay.tick()
            for (e in game.events) scene.happened(e)
            game.events.clear()
            scene.step(JourneyGame.TICK_MS / 1000.0)
        }
    }

    fun ready(): Boolean {
        val a = game.camera.left(1.0)
        val i0 = kotlin.math.floor((a + 0.5) / Scene.SLICE).toInt().coerceAtLeast(0)
        val i1 = kotlin.math.floor((a + 0.5 + game.viewW) / Scene.SLICE).toInt()
        gfx.keep(i0, i1)
        return gfx.ready(i0, i1)
    }

    fun draw() = scene.draw(gfx, (canvas.width as Number).toFloat(), (canvas.height as Number).toFloat(), 1.0)
    /** Pictures that were to be drawn so far and don't exist. */
    fun missing(): Array<String> = gfx.missing.sorted().toTypedArray()
    /** When something happened (an [Event]'s kind), in seconds. */
    fun times(kind: String): Array<Double> {
        val r = Replay(zones.toList(), log.split('\n'), nth)
        val at = ArrayList<Double>()
        while (r.game.ticks < r.end) {
            r.tick()
            if (r.game.events.any { it.kind == kind }) at.add(r.game.ticks * JourneyGame.TICK_MS / 1000.0)
            r.game.events.clear()
        }
        return at.toTypedArray()
    }

    /** The planned views: how many, their names (the room, or the place), and the picture of one, whatever he does. */
    fun views(): Array<String> = game.views.mapIndexed { i, v ->
        val x = (v.left + 0.5).toInt(); val y = (v.top + 0.5).toInt()
        "$i ${game.rooms.firstOrNull { it.x0 == x && it.y0 == y }?.name ?: "${game.map.zoneAt(x + 1).name} ${x - game.map.zoneAt(x + 1).x0},$y"}"
    }.toTypedArray()
    fun stand(i: Int) = game.camera.stand(i)
    /** The upper left corner of a room, and of what is seen now. */
    fun corner(room: String): Array<Int> = game.rooms.first { it.name == room }.let { arrayOf(it.x0, it.y0) }
    fun edge(): Array<Double> = arrayOf(game.camera.left(1.0), game.camera.top(1.0))

    fun state(): String = "${game.state} ${game.ox},${game.oy} notes ${game.notes}"
}

/** One run, as index.html sees it. */
@JsExport
class Run(private val canvas: dynamic, atlas: dynamic, places: String, zones: Array<String>,
          picture: (String, Boolean) -> dynamic, seed: Int, /** see JourneySession.Start.of */ from: String, how: String, version: String, wall: String, hebrew: Boolean) {
    private val lines = ArrayList<String>()
    private val run = JourneySession(zones.toList(), seed, JourneySession.Start.of(from), Settings.of(how), version, wall) { lines.add(it) }
    private val gfx = CanvasGfx(canvas.getContext("2d"), atlas, places, picture).also {
        it.sliceName = { i -> run.game.map.sliceName(i) }
    }
    private val heard = ArrayList<Sounds.Play>()

    init { run.scene.hebrew = hebrew }

    /** Runs [ms] of the game; what is to be heard, as name, volume, rate, delay. */
    fun frame(ms: Double): Array<Array<Any>> {
        heard.clear()
        run.frame(ms) { e: Event -> heard.addAll(Sounds.of(e, run.game.distance(e.x, e.y))) }
        return heard.map { arrayOf<Any>(it.name, it.volume, it.rate, it.delay) }.toTypedArray()
    }

    fun draw() {
        val a = run.game.camera.left(1.0)
        val i0 = kotlin.math.floor((a + 0.5) / Scene.SLICE).toInt()
        val i1 = kotlin.math.floor((a + 0.5 + run.game.viewW) / Scene.SLICE).toInt()
        gfx.keep(maxOf(0, i0 - 1), i1 + 1)
        val w = (canvas.width as Number).toFloat(); val h = (canvas.height as Number).toFloat()
        // no things on bare ground while the first pictures of the world are on their way
        if (run.game.ticks == 0 && !gfx.ready(maxOf(0, i0), i1)) return gfx.box(0f, 0f, w, h, Scene.BLUE)
        run.scene.draw(gfx, w, h, run.part)
    }

    /** The names of all the pictures of the scenery, in the order of the way. */
    fun scenery(): Array<String> = generateSequence(0) { it + 1 }.map { run.game.map.sliceName(it) }.takeWhile { it != null }.map { it!! }.toList().toTypedArray()

    /** The scenery in view has been loaded. */
    fun ready(): Boolean {
        val a = run.game.camera.left(1.0)
        return gfx.ready(kotlin.math.floor((a + 0.5) / Scene.SLICE).toInt().coerceAtLeast(0),
            kotlin.math.floor((a + 0.5 + run.game.viewW) / Scene.SLICE).toInt())
    }

    private val fingers = Fingers(
        { t, x, y -> run.down(t, x, y) },
        { t, x, y -> run.move(t, x, y) },
        { t, how, x, y -> run.up(t, x, y, how != "up") }
    )
    fun down(id: Int, t: Double, x: Double, y: Double) = fingers.down(id, t.toLong(), x.toFloat(), y.toFloat())
    fun move(id: Int, t: Double, x: Double, y: Double) = fingers.move(id, t.toLong(), x.toFloat(), y.toFloat())
    fun up(id: Int, t: Double, x: Double, y: Double) = fingers.up(id, t.toLong(), x.toFloat(), y.toFloat())
    /** Every finger is gone (the game is paused, or the browser took over). */
    fun cancel(t: Double) { fingers.cancel(t.toLong()); run.forget() }
    fun key(d: Int) = run.turn(d, "key")
    fun end(why: String) = run.end(why)
    /** Another view, or other rules: "time=0.4 wall=1 ..." ([Settings]). */
    fun set(how: String) = run.set(Settings.of(how))

    val marks: Int get() = run.marks
    /** Seconds since he won, or -1. */
    val won: Double get() = if (run.game.state == JourneyGame.State.WON) (run.game.now - run.game.wonAt) * JourneyGame.TICK_MS / 1000.0 else -1.0
    /** Seconds since the game was over, or -1. */
    val over: Double get() = if (run.game.state == JourneyGame.State.OVER) (run.game.now - run.game.overAt) * JourneyGame.TICK_MS / 1000.0 else -1.0
    /** Where a later run can go on, or "". */
    fun kept(): String = run.kept()
    /** The number of the world he has come to, or -1. */
    val world: Int get() = run.world
    /** The worlds: where each begins, its titles, and where its rooms begin. */
    fun chapters(): Array<Array<Any>> =
        run.chapters.map { (at, z, rooms) -> arrayOf<Any>(at, z.titleEn, z.titleHe, rooms.toTypedArray()) }.toTypedArray()

    fun log(): String = lines.joinToString("\n")

    /** For the checks: where things are. */
    fun peek(): Array<Double> = arrayOf(run.game.headX, run.game.headY, run.game.notes.toDouble(), run.game.now.toDouble(),
        run.game.camera.left(1.0), run.game.camera.top(1.0), run.game.viewW, run.game.viewH, run.game.score.toDouble(), run.game.ticks.toDouble())

    /** For the checks: runs [n] ticks at once. */
    fun skip(n: Int) { repeat(n) { run.frame(JourneyGame.TICK_MS.toDouble()) {} } }
}

/** What the player can change: id, group, label, standard, least, most, step, unit, and the words to choose from. */
@JsExport fun knobs(): Array<Array<Any>> = Settings.KNOBS.map {
    arrayOf<Any>(it.id, it.group, it.en, it.std, it.min, it.max, it.step, it.unit, it.words.toTypedArray())
}.toTypedArray()
@JsExport fun soundNames(): Array<String> = Sounds.NAMES.toTypedArray()
@JsExport fun soundRate(): Int = Sounds.RATE
@JsExport fun soundSamples(name: String): FloatArray = Sounds.samples(name)      // a Float32Array there
