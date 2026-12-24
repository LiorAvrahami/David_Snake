package com.davidsnake.game.journey.ui

import android.app.Activity
import android.content.Context
import android.content.SharedPreferences
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.media.AudioManager
import android.os.Build
import android.os.Bundle
import android.os.SystemClock
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView
import com.davidsnake.game.InputLab
import com.davidsnake.game.Json
import com.davidsnake.game.Panels
import com.davidsnake.game.R
import com.davidsnake.game.journey.JourneyGame

/** David's escape: the journey, full screen, with its menu over it. All UI
 *  is built in code, as on the classic's screen. Every run is recorded for
 *  the player to export, as the classic's test games are, in files of
 *  their own. */
class JourneyActivity : Activity() {
    private lateinit var view: JourneyView
    private lateinit var speaker: Speaker
    private lateinit var lab: InputLab
    private lateinit var prefs: SharedPreferences
    private lateinit var panel: LinearLayout
    private lateinit var bar: LinearLayout
    private lateinit var message: TextView
    private var best = -1                   // the furthest lamp ever lit
    private var running = false             // there is a run to go on with
    private var version = "?"

    private fun dp(v: Int): Int = Panels.dp(this, v)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        prefs = getSharedPreferences("journey", Context.MODE_PRIVATE)
        best = prefs.getInt("lamp", -1)
        version = try { packageManager.getPackageInfo(packageName, 0).versionName ?: "?" } catch (e: Exception) { "?" }
        volumeControlStream = AudioManager.STREAM_MUSIC
        Panels.fullScreen(this)

        speaker = Speaker(this).also { it.muted = prefs.getBoolean("muted", false) }
        lab = InputLab(this, InputLab.RUNS)
        view = JourneyView(this, version, speaker) { write(it) }
        view.onReady = { menu() }
        view.onLamp = { n ->
            best = n
            prefs.edit().putInt("lamp", n).apply()
            lab.flush()
        }
        view.onWon = {
            running = false
            best = -1                               // the next journey is a new one
            prefs.edit().putInt("lamp", best).apply()
            lab.flush()
            menu()
        }

        val root = FrameLayout(this)
        root.addView(view, FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT))
        buildBar(root)
        message = Panels.label(this, "", 15f, false)
        panel = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            setPadding(dp(28), dp(16), dp(28), dp(16))
            background = Panels.card(this@JourneyActivity)
            visibility = View.GONE
        }
        root.addView(panel, FrameLayout.LayoutParams(WRAP, WRAP, Gravity.CENTER))
        setContentView(root)
        fresh(-1)
    }

    // ---------------------------------------------------------------- the runs

    /** The run's lines so far; and whether they are in its file. They go
     *  there once it is played, and into a new file, from the beginning,
     *  when it goes on after an export. */
    private val log = StringBuilder()
    private var inFile = false
    private var savedAt = 0L

    private fun write(line: String) {
        log.append(line).append('\n')
        if (!inFile) return
        lab.line(line)
        // should the app crash, seconds are lost and not the run
        val now = SystemClock.uptimeMillis()
        if (now - savedAt > 5000 || "\"k\":\"mark\"" in line) { savedAt = now; lab.flush() }
    }

    /** A new run, standing still until [go]. */
    private fun fresh(at: Int) {
        if (running) view.run?.end("left")
        running = false
        lab.flush()
        inFile = false
        log.setLength(0)
        view.start(at, maxOf(best, at))
    }

    private fun go() {
        if (!inFile) {
            lab.beginGame(lab.nextGameNo())
            lab.line(log.trimEnd().toString())
            inFile = true
        }
        running = true
        panel.visibility = View.GONE
        bar.visibility = View.VISIBLE
        view.playing = true
    }

    /** The menu over the resting game: to begin with, on pause, and at the end. */
    private fun menu() {
        view.playing = false
        bar.visibility = View.GONE
        panel.visibility = View.VISIBLE
        panel.removeAllViews()
        val run = view.run ?: return
        val paused = running
        panel.addView(Panels.label(this, getString(if (paused) R.string.paused else R.string.journey), 26f, true), wrap())
        message.text = if (paused) "" else getString(R.string.swipe_hint)
        panel.addView(message, wrap())
        panel.addView(Panels.playButton(this, getString(if (paused) R.string.go_on else R.string.play)) {
            if (!paused && (run.game.now > 0 || !view.fits(run))) fresh(-1)
            go()
        }, wrap(top = 10))

        val others = LinearLayout(this)
        if (paused) others.addView(Panels.button(this, getString(R.string.from_the_start), 15f) { fresh(-1); go() }, wrap(side = 4))
        else if (best >= 0) others.addView(Panels.button(this, getString(R.string.from_last_lamp), 15f) { fresh(best); go() }, wrap(side = 4))
        others.addView(Panels.button(this, getString(R.string.export_runs), 15f) { export() }, wrap(side = 4))
        panel.addView(others, wrap(top = 10))

        // for playtests: straight to any part
        panel.addView(Panels.label(this, getString(R.string.jump_to), 13f, false), wrap(top = 8))
        val parts = LinearLayout(this)
        for ((lamp, zone) in run.chapters) {
            val title = if (run.scene.hebrew) zone.titleHe else zone.titleEn
            parts.addView(Panels.button(this, title, 14f) { fresh(lamp); go() }, wrap(side = 4))
        }
        panel.addView(parts, wrap(top = 4))
    }

    private var exporting = false

    private fun export() {
        if (exporting) return
        exporting = true
        message.text = getString(R.string.exporting)
        val m = resources.displayMetrics
        val header = Json().s("k", "journey").s("app", "david-snake").s("ver", version)
            .s("device", "${Build.MANUFACTURER} ${Build.MODEL}").n("sdk", Build.VERSION.SDK_INT)
            .f("density", m.density).raw("screen_dp", "[${view.width / m.density},${view.height / m.density}]")
            .n("tick_ms", JourneyGame.TICK_MS).n("t", SystemClock.uptimeMillis()).toString()
        lab.export(header, version) { msg -> runOnUiThread { exporting = false; message.text = msg } }
        inFile = false
    }

    // ------------------------------------------------------------ the activity

    override fun onPause() {
        super.onPause()
        if (view.playing) menu()
        lab.flush()
    }

    override fun onDestroy() {
        if (running) view.run?.end("left")
        lab.flush()
        view.close()
        speaker.close()
        super.onDestroy()
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        @Suppress("DEPRECATION")
        if (view.playing) menu() else super.onBackPressed()
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus) Panels.hideSystemBars(this)
        else if (view.playing) menu()               // something lies over the game
    }

    // -------------------------------------------------------------- the layout

    private val WRAP = ViewGroup.LayoutParams.WRAP_CONTENT

    private fun wrap(top: Int = 0, side: Int = 0) = LinearLayout.LayoutParams(WRAP, WRAP).apply {
        topMargin = dp(top); leftMargin = dp(side); rightMargin = dp(side)
    }

    /** Sound and pause, in the right corner while playing, in every
     *  language: the notes are counted in the left one. */
    private fun buildBar(root: FrameLayout) {
        fun corner(name: Int, sign: () -> String, click: () -> Unit) = Panels.label(this, sign(), 18f, true).apply {
            contentDescription = getString(name)
            background = GradientDrawable().apply {
                shape = GradientDrawable.OVAL
                setColor(Color.argb(150, 255, 255, 255))
            }
            setOnClickListener { click(); text = sign() }
        }
        bar = LinearLayout(this).apply {
            visibility = View.GONE
            layoutDirection = View.LAYOUT_DIRECTION_LTR
        }
        val size = { LinearLayout.LayoutParams(dp(44), dp(44)).apply { leftMargin = dp(8) } }
        bar.addView(corner(R.string.sound, { if (speaker.muted) "\u2715\u266A" else "\u266A" }) {
            speaker.muted = !speaker.muted
            if (speaker.muted) speaker.hush()
            prefs.edit().putBoolean("muted", speaker.muted).apply()
        }, size())
        bar.addView(corner(R.string.paused, { "II" }) { menu() }, size())
        root.addView(bar, FrameLayout.LayoutParams(WRAP, WRAP, Gravity.TOP or Gravity.RIGHT).apply {
            topMargin = dp(8); rightMargin = dp(10)
        })
    }
}
