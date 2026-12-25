package com.davidsnake.game.journey.ui

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.os.SystemClock
import android.os.VibrationEffect
import android.os.Vibrator
import android.view.Choreographer
import android.view.MotionEvent
import android.view.View
import com.davidsnake.game.Fingers
import com.davidsnake.game.Panels
import com.davidsnake.game.journey.JourneyGame
import com.davidsnake.game.journey.JourneySession
import com.davidsnake.game.journey.Scene
import com.davidsnake.game.journey.Settings
import com.davidsnake.game.journey.Sounds
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.math.floor
import kotlin.math.hypot
import kotlin.random.Random

/** The journey on the screen: runs one [JourneySession] on the display's
 *  frames, hands it the fingers, draws it and plays its sounds. */
class JourneyView(context: Context, private val version: String, private val speaker: Speaker,
                  /** The run's log, a line at a time. */
                  private val lab: (String) -> Unit) : View(context), Choreographer.FrameCallback {

    private val density = resources.displayMetrics.density
    private val zones: List<String> = text("zones.txt").trim().split(' ', '\n').map { text("${it.trim()}.txt") }
    private fun text(name: String) = context.assets.open("journey/$name").bufferedReader().use { it.readText() }

    var run: JourneySession? = null; private set

    /** How the player wants it: the run follows at once. */
    var how: Settings = Settings.STANDARD
        set(v) { field = v; run?.set(v) }
    private val gfx = AndroidGfx(context.assets) { i -> run?.game?.map?.sliceName(i) }

    /** The clock runs. */
    var playing = false
        set(v) {
            field = v
            Panels.keepEdges(this, v)
            if (!v) {
                fingers.cancel(SystemClock.uptimeMillis())
                run?.forget()
                speaker.hush()
            }
        }
    /** Once a second of play: where a later run could go on now ([JourneySession.kept]). */
    var onKept: (String) -> Unit = {}
    /** The game is over, that has been read, and the player has touched the screen: a new one. */
    var onAnew: () -> Unit = {}
    /** The picture was tapped while the game rests; when the finger came down (uptime). */
    var onTap: (Long) -> Unit = {}
    private var downX = 0f
    private var downY = 0f
    private var tap = false
    /** The run was won, and its end card has been up for a while. */
    var onWon: () -> Unit = {}
    private var keptAt = 0.0
    private var won = 0.0

    private val hebrew = resources.configuration.locales[0].language in listOf("iw", "he")

    /** A new run from the place [from] ([JourneySession.Start.of]; "": the beginning). */
    fun start(from: String) {
        val wall = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss", Locale.US).format(Date())
        run = JourneySession(zones, Random.nextInt(), JourneySession.Start.of(from), how, version, wall, lab).also {
            it.scene.hebrew = hebrew
            it.onMark = { buzz() }
        }
        won = 0.0
    }

    private fun buzz() {
        try {
            @Suppress("DEPRECATION")
            val v = context.getSystemService(Context.VIBRATOR_SERVICE) as? Vibrator
            v?.vibrate(VibrationEffect.createOneShot(40L, VibrationEffect.DEFAULT_AMPLITUDE))
        } catch (e: Exception) {
            // no vibrator: the log has the mark all the same
        }
    }

    // ------------------------------------------------------------ the frames

    private var last = 0L

    override fun onWindowVisibilityChanged(visibility: Int) {
        super.onWindowVisibilityChanged(visibility)
        Choreographer.getInstance().removeFrameCallback(this)
        last = 0L
        if (visibility == VISIBLE) Choreographer.getInstance().postFrameCallback(this)
    }

    private fun first(r: JourneySession) = floor((r.game.camera.left(1.0) + 0.5) / Scene.SLICE).toInt()
    private fun last(r: JourneySession) = floor((r.game.camera.left(1.0) + 0.5 + r.game.viewW) / Scene.SLICE).toInt()

    override fun doFrame(t: Long) {
        val r = run
        val now = t / 1e9
        if (r != null) {
            gfx.keep(maxOf(0, first(r) - 1), last(r) + 1)
            if (playing && last != 0L && gfx.ready(maxOf(0, first(r)), last(r))) {
                r.frame((t - last) / 1e6) { e -> speaker.hear(Sounds.of(e, r.game.distance(e.x, e.y)), now) }
                if (now - keptAt > 1) { keptAt = now; onKept(r.kept()) }
                if (r.game.state == JourneyGame.State.WON) {
                    won += (t - last) / 1e9
                    if (won > 9) { won = -1e9; onWon() }
                }
            }
        }
        speaker.frame(now)
        last = t
        invalidate()
        Choreographer.getInstance().postFrameCallback(this)
    }

    override fun onDraw(canvas: Canvas) {
        val r = run ?: return canvas.drawColor(Scene.BLUE)
        // no things on bare ground while the first pictures of the world are being read
        if (r.game.ticks == 0 && !gfx.ready(maxOf(0, first(r)), last(r))) return canvas.drawColor(Scene.BLUE)
        gfx.c = canvas
        // everybody sees the same piece of the world: as large as it fits, and what is left of the screen stays dark
        val shape = (r.game.viewW / r.game.viewH).toFloat()
        val w = minOf(width.toFloat(), height * shape)
        val h = w / shape
        canvas.drawColor(DARK)
        canvas.save()
        canvas.translate((width - w) / 2, (height - h) / 2)
        canvas.clipRect(0f, 0f, w, h)
        r.scene.draw(gfx, w, h, r.part)
        canvas.restore()
    }

    fun close() = gfx.close()

    companion object { val DARK = Color.rgb(14, 22, 38) }

    // ------------------------------------------------------------- the touch

    private val fingers = Fingers(
        { t, x, y -> run?.down(t, x, y) },
        { t, x, y -> run?.move(t, x, y) },
        { t, how, x, y -> run?.up(t, x, y, how != "up") }
    )

    override fun onTouchEvent(e: MotionEvent): Boolean {
        if (!playing) {
            when (e.actionMasked) {
                MotionEvent.ACTION_DOWN -> { tap = true; downX = e.x; downY = e.y }
                MotionEvent.ACTION_MOVE -> if (hypot(e.x - downX, e.y - downY) > 12 * density) tap = false
                MotionEvent.ACTION_UP -> if (tap) { tap = false; onTap(e.downTime) }
                else -> tap = false
            }
            return true
        }
        tap = false
        val g = run?.game
        if (g != null && g.state == JourneyGame.State.OVER) {
            if ((e.actionMasked == MotionEvent.ACTION_DOWN || e.actionMasked == MotionEvent.ACTION_POINTER_DOWN) && (g.now - g.overAt) * JourneyGame.TICK_MS > 1200) {
                onAnew()
                // a thumb that rested on the glass meanwhile steers the new game as well (the one that tapped would mark the moment)
                fingers.cancel(e.eventTime)
                if (playing) for (i in 0 until e.pointerCount) if (i != e.actionIndex) fingers.down(e.getPointerId(i), e.eventTime, e.getX(i) / density, e.getY(i) / density)
            }
            return true
        }
        val t = e.eventTime
        when (e.actionMasked) {
            MotionEvent.ACTION_DOWN, MotionEvent.ACTION_POINTER_DOWN -> {
                if (e.actionMasked == MotionEvent.ACTION_DOWN) fingers.cancel(t)
                val i = e.actionIndex
                fingers.down(e.getPointerId(i), t, e.getX(i) / density, e.getY(i) / density)
            }
            MotionEvent.ACTION_MOVE -> {
                for (h in 0 until e.historySize) for (i in 0 until e.pointerCount) {
                    fingers.move(e.getPointerId(i), e.getHistoricalEventTime(h), e.getHistoricalX(i, h) / density, e.getHistoricalY(i, h) / density)
                }
                for (i in 0 until e.pointerCount) fingers.move(e.getPointerId(i), t, e.getX(i) / density, e.getY(i) / density)
            }
            MotionEvent.ACTION_UP, MotionEvent.ACTION_POINTER_UP -> {
                val i = e.actionIndex
                fingers.up(e.getPointerId(i), t, e.getX(i) / density, e.getY(i) / density)
            }
            MotionEvent.ACTION_CANCEL -> { fingers.cancel(t); run?.forget() }
        }
        return true
    }
}
