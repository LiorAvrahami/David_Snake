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
import kotlin.math.abs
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
                speaker.hush()
            }
        }
    /** A lamp further on than any before was lit. */
    var onLamp: (Int) -> Unit = {}
    /** The picture was tapped while the game rests; when the finger came down (uptime). */
    var onTap: (Long) -> Unit = {}
    private var downX = 0f
    private var downY = 0f
    private var tap = false
    /** The run was won, and its end card has been up for a while. */
    var onWon: () -> Unit = {}
    private var best = -1
    private var won = 0.0

    private val hebrew = resources.configuration.locales[0].language in listOf("iw", "he")

    /** The run asked for before the view had a size is there. */
    var onReady: () -> Unit = {}
    private var wanted: (() -> Unit)? = null

    /** A new run from lamp [at] (-1: the beginning). [bestLamp]: the furthest lit so far. */
    fun start(at: Int, bestLamp: Int) {
        if (width == 0 || height == 0) {
            wanted = { start(at, bestLamp); onReady() }
            return
        }
        val wall = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss", Locale.US).format(Date())
        run = JourneySession(zones, Random.nextInt(), shape(), at, how, version, wall, lab).also {
            it.scene.hebrew = hebrew
            it.onMark = { buzz() }
        }
        best = bestLamp
        won = 0.0
    }

    /** The shape of a new run, which it keeps: the window's, within limits
     *  for windows that are no lying phone. */
    private fun shape() = (width.toDouble() / height).coerceIn(1.5, 2.4)

    /** [r] has the shape that a run started now would have. */
    fun fits(r: JourneySession) = abs(r.game.viewW / r.game.viewH - shape()) < 0.01

    override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) {
        super.onSizeChanged(w, h, oldw, oldh)
        val go = wanted ?: return
        wanted = null
        post(go)                                    // not from within the layout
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
                val lamp = r.game.lamp?.order ?: -1
                if (lamp > best) { best = lamp; onLamp(lamp) }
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
        if (r.game.now == 0 && !gfx.ready(maxOf(0, first(r)), last(r))) return canvas.drawColor(Scene.BLUE)
        gfx.c = canvas
        val shape = (r.game.viewW / r.game.viewH).toFloat()
        if (abs(height * shape - width) < 1) return r.scene.draw(gfx, width.toFloat(), height.toFloat(), r.part)
        // the window has another shape than the run: the whole picture, as large as it fits
        val w = minOf(width.toFloat(), height * shape)
        val h = w / shape
        canvas.drawColor(Color.BLACK)
        canvas.save()
        canvas.translate((width - w) / 2, (height - h) / 2)
        canvas.clipRect(0f, 0f, w, h)
        r.scene.draw(gfx, w, h, r.part)
        canvas.restore()
    }

    fun close() = gfx.close()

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
            MotionEvent.ACTION_CANCEL -> fingers.cancel(t)
        }
        return true
    }
}
