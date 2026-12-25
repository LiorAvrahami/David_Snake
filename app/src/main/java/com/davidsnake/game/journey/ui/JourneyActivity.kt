package com.davidsnake.game.journey.ui

import android.app.Activity
import android.content.Context
import android.content.SharedPreferences
import android.content.res.ColorStateList
import android.graphics.Color
import android.graphics.Rect
import android.graphics.drawable.GradientDrawable
import android.media.AudioManager
import android.os.Build
import android.os.Bundle
import android.os.SystemClock
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.SeekBar
import android.widget.TextView
import com.davidsnake.game.InputLab
import com.davidsnake.game.Json
import com.davidsnake.game.Panels
import com.davidsnake.game.R
import com.davidsnake.game.journey.JourneyGame
import com.davidsnake.game.journey.Knob
import com.davidsnake.game.journey.Settings
import kotlin.math.hypot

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
    private lateinit var tuning: LinearLayout   // a panel beside the picture: the way out stays in sight above,
    private lateinit var knobs: ScrollView      // and the rest scrolls under it
    private lateinit var message: TextView
    private var kept = ""                   // where "Continue" goes on: the last lamp, the notes, the score (JourneySession.kept)
    private var ours = false                // this run is the one that is kept
    private var reached = 0                 // the furthest world he has ever come to: a new game may begin there
    private var running = false             // there is a run to go on with
    private var version = "?"
    private var trying = false              // begun with "jump to": such a run is not remembered

    private fun dp(v: Int): Int = Panels.dp(this, v)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        prefs = getSharedPreferences("journey", Context.MODE_PRIVATE)
        version = try { packageManager.getPackageInfo(packageName, 0).versionName ?: "?" } catch (e: Exception) { "?" }
        volumeControlStream = AudioManager.STREAM_MUSIC
        Panels.fullScreen(this)

        speaker = Speaker(this).also { it.muted = prefs.getBoolean("muted", false) }
        lab = InputLab(this, InputLab.RUNS)
        view = JourneyView(this, version, speaker) { write(it) }
        view.how = Settings.of(prefs.getString("set3", "") ?: "")
        kept = prefs.getString("kept", "") ?: ""
        reached = prefs.getInt("reached", 0)
        view.onKept = { keep(it) }
        view.onAnew = {
            keep("")
            trying = false
            lab.flush()
            fresh("")
            // (in the first menu he can go on with the game he has kept, or begin at the furthest world)
            if (reached > 0 || kept.isNotEmpty()) { running = false; menu() } else go()
        }
        view.onWon = {
            running = false
            keep("")
            trying = false
            lab.flush()
            fresh("")
            menu()
        }

        val root = FrameLayout(this)
        root.addView(view, FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT))
        buildBar(root)
        message = Panels.label(this, "", 15f, false).apply { maxWidth = dp(300) }
        panel = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            setPadding(dp(28), dp(16), dp(28), dp(16))
            background = Panels.card(this@JourneyActivity)
            visibility = View.GONE
        }
        root.addView(ScrollView(this).apply { addView(panel) }, FrameLayout.LayoutParams(WRAP, WRAP, Gravity.CENTER))
        knobs = ScrollView(this)
        tuning = object : LinearLayout(this) {
            // beside the picture; in a narrow window over all of it
            override fun onMeasure(w: Int, h: Int) = super.onMeasure(MeasureSpec.makeMeasureSpec(minOf(dp(430), MeasureSpec.getSize(w)), MeasureSpec.EXACTLY), h)
        }.apply {
            orientation = LinearLayout.VERTICAL
            background = Panels.card(this@JourneyActivity)
            isClickable = true                      // a tap between its buttons is none on the picture
            visibility = View.GONE
        }
        view.onTap = { down -> if (tuning.visibility == View.VISIBLE && down > came) menu() }     // not a thumb that has rested there since before
        root.addView(tuning, FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT, Gravity.RIGHT).apply { setMargins(dp(8), dp(8), dp(8), dp(8)) })
        setContentView(root)
        fresh("")
        menu()
    }

    /** Remembers how far this run has come ([k]; "": there is nothing to go on with). A new
     *  game takes the place of the old one when it gets out of the first room. */
    private fun keep(k: String) {
        val state = view.run?.game?.state
        val world = view.run?.world ?: 0
        if (!trying && world > reached) { reached = world; prefs.edit().putInt("reached", world).apply() }
        if (trying || k.isEmpty() && (!ours || state != JourneyGame.State.OVER && state != JourneyGame.State.WON)) return
        ours = k.isNotEmpty()
        if (k == kept) return
        kept = k
        prefs.edit().putString("kept", k).apply()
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

    /** A new run from a place ("": the beginning), standing still until [go]. */
    private fun fresh(from: String) {
        if (running) view.run?.end("left")
        running = false
        lab.flush()
        inFile = false
        log.setLength(0)
        ours = !trying && from.isNotEmpty() && from == kept
        view.start(from)
    }

    private fun go() {
        came = SystemClock.uptimeMillis()
        if (!inFile) {
            lab.beginGame(lab.nextGameNo())
            lab.line(log.trimEnd().toString())
            inFile = true
        }
        running = true
        panel.visibility = View.GONE
        tuning.visibility = View.GONE
        bar.visibility = View.VISIBLE
        view.playing = true
    }

    /** The menu over the resting game: to begin with and at the end in the middle, on pause
     *  beside the picture, so that a room can be thought over. */
    private fun menu() {
        came = SystemClock.uptimeMillis()
        view.playing = false
        bar.visibility = View.GONE
        tuning.visibility = View.GONE
        panel.visibility = View.VISIBLE
        panel.removeAllViews()
        val run = view.run ?: return
        val paused = running
        if (paused) keep(run.kept())
        (panel.parent as View).layoutParams = FrameLayout.LayoutParams(WRAP, WRAP, if (paused) Gravity.CENTER_VERTICAL or Gravity.RIGHT else Gravity.CENTER)
            .apply { setMargins(dp(8), dp(8), dp(8), dp(8)) }
        panel.addView(Panels.label(this, getString(if (paused) R.string.paused else R.string.journey), if (paused) 21f else 26f, true), wrap())
        message.text = if (paused) "" else getString(R.string.swipe_hint)
        message.visibility = if (paused) View.GONE else View.VISIBLE
        panel.addView(message, wrap())
        panel.addView(Panels.playButton(this, getString(if (paused) R.string.go_on else if (kept.isNotEmpty()) R.string.continue_game else R.string.play)) {
            if (!paused) { trying = false; if (kept.isNotEmpty() || run.game.ticks > 0) fresh(kept) }
            go()
        }, wrap(top = 8))
        val others = ArrayList<View>()
        fun add(name: Int, click: () -> Unit) { others.add(Panels.button(this, getString(name), 15f) { click() }) }
        // from a room he only tries, or a new game begun by mistake, a way back
        if (paused && !ours && kept.isNotEmpty()) add(R.string.back_to_game) { trying = false; fresh(kept); go() }
        else if (paused || kept.isNotEmpty()) add(R.string.new_game) { trying = false; fresh(""); go() }
        run.chapters.getOrNull(reached)?.let { (at, zone, _) ->
            if (!paused && kept.isEmpty() && reached > 0) others.add(Panels.button(this,
                getString(R.string.from_world, if (hebrew) zone.titleHe else zone.titleEn.replaceFirst("The ", "the ").replaceFirst("Over ", "over ")), 15f) {
                trying = false; fresh("$at n=5 s=${view.how["first"].toInt()}"); go() })
        }
        add(R.string.camera_rules) { tune() }
        add(R.string.jump_to) { jump() }
        add(R.string.export_runs) { export() }
        // one under the other beside the picture, else two and two (large letters need the room)
        for (few in others.chunked(if (paused) 1 else 2)) panel.addView(LinearLayout(this).apply { for (b in few) addView(b, wrap(side = 4)) }, wrap(top = 6))
    }

    // ------------------------------------------------- the camera and the rules

    /** A panel beside the picture, filled anew by [fill]. Out of it lead its two buttons,
     *  always in sight, Back, and a tap on the picture. */
    private fun side(title: Int, fill: (LinearLayout) -> Unit) {
        val opened = tuning.visibility != View.VISIBLE
        val at = if (opened) 0 else knobs.scrollY
        if (opened) came = SystemClock.uptimeMillis()
        val side = if (hebrew) View.LAYOUT_DIRECTION_RTL else View.LAYOUT_DIRECTION_LTR
        val head = LinearLayout(this).apply {
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(18), dp(8), dp(12), dp(8))
            layoutDirection = side
        }
        head.addView(Panels.label(this, getString(title), 17f, true).apply { gravity = Gravity.START },
            LinearLayout.LayoutParams(0, WRAP, 1f))
        head.addView(chosen(Panels.button(this, getString(if (running) R.string.go_on else R.string.done), 15f) { if (running) go() else menu() }), wrap(side = 3))
        head.addView(Panels.button(this, "\u2715", 15f) { menu() }.apply { contentDescription = getString(R.string.to_the_menu) }, wrap(side = 3))
        val list = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(18), dp(2), dp(18), dp(14))
            layoutDirection = side
        }
        fill(list)
        knobs.removeAllViews()
        knobs.addView(list)
        tuning.removeAllViews()
        tuning.addView(head, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, WRAP))
        tuning.addView(View(this).apply { setBackgroundColor(Panels.INK) }, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(2)))
        tuning.addView(knobs, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f))
        panel.visibility = View.GONE
        tuning.visibility = View.VISIBLE
        knobs.post { knobs.scrollTo(0, at) }
    }

    private val hebrew: Boolean get() = view.run?.scene?.hebrew ?: false

    /** For testing: any world, and any room of it. */
    private fun jump() = side(R.string.jump_to) { list ->
        for ((at, zone, rooms) in view.run?.chapters ?: emptyList()) {
            list.addView(Panels.label(this, if (hebrew) zone.titleHe else zone.titleEn, 15f, true), wrap(top = 8))
            val places = listOf(getString(R.string.world_start) to at) + rooms.mapIndexed { i, r -> "${i + 1}" to r }
            for (few in places.chunked(6)) {
                val row = LinearLayout(this)
                for ((name, place) in few) row.addView(Panels.button(this, name, 14f) { trying = true; fresh("$place n=5 s=20"); go() }, wrap(top = 4, side = 3))
                list.addView(row)
            }
        }
        list.addView(Panels.label(this, getString(R.string.jump_hint), 13f, false).apply { gravity = Gravity.START }, wrap(top = 10))
    }

    /** Everything that can be changed: the picture follows at once. */
    private fun tune(): Unit = side(R.string.camera_rules) { list ->
        fun change(k: Knob, v: Double) {
            view.how = view.how.with(k.id, v)
            // (only what was changed: a later version may have other standards. "set" was version two's, with other words)
            prefs.edit().putString("set3", Settings.KNOBS.filter { view.how[it.id] != it.std }.joinToString(" ") { "${it.id}=${Settings.short(view.how[it.id])}" }).apply()
        }
        for (k in Settings.KNOBS) {
            val name = if (hebrew) k.he else k.en
            if (k.words.isNotEmpty()) {
                list.addView(Panels.label(this, name, 15f, true), wrap(top = 8))
                val words = if (hebrew) k.wordsHe else k.words
                for (pair in words.indices.chunked(if (words.size > 3) 2 else 3)) {
                    val row = LinearLayout(this)
                    for (i in pair) {
                        val b = Panels.button(this, words[i], 14f) { change(k, i.toDouble()); tune() }
                        row.addView(if (view.how.word(k.id) == i) chosen(b) else b, wrap(top = 4, side = 3))
                    }
                    list.addView(row)
                }
            } else {
                val label = Panels.label(this, "", 14f, false)
                val unit = if (hebrew) when (k.unit) { "cells" -> "משבצות"; "s" -> "שניות"; "cells/s" -> "משבצות בשנייה"; else -> k.unit } else k.unit
                fun say() { label.text = "$name:  ${Settings.short(view.how[k.id])}${if (unit == "%" || unit == "") unit else " $unit"}" }
                say()
                list.addView(label, wrap(top = 8))
                list.addView(SeekBar(this).apply {
                    max = Math.round((k.max - k.min) / k.step).toInt()
                    progress = Math.round((view.how[k.id] - k.min) / k.step).toInt()
                    contentDescription = name
                    ColorStateList.valueOf(Panels.INK).let { thumbTintList = it; progressTintList = it; progressBackgroundTintList = it }
                    setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                        override fun onProgressChanged(s: SeekBar, p: Int, byHand: Boolean) { if (byHand) { change(k, k.min + p * k.step); say() } }
                        override fun onStartTrackingTouch(s: SeekBar) {}
                        override fun onStopTrackingTouch(s: SeekBar) {}
                    })
                }, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(36)))
            }
        }
        list.addView(Panels.button(this, getString(R.string.as_it_was), 15f) {
            view.how = Settings.STANDARD
            prefs.edit().remove("set3").apply()
            tune()
        }, wrap(top = 14, side = 3))
    }

    /** A button as the one that counts: dark. */
    private fun chosen(b: TextView) = b.apply {
        (background as GradientDrawable).setColor(Panels.INK)
        setTextColor(Color.WHITE)
    }

    /** The line under the menu's title, also when the menu has been scrolled. */
    private fun tell(s: String) {
        message.text = s
        message.visibility = View.VISIBLE
        (panel.parent as ScrollView).scrollTo(0, 0)
    }

    private var exporting = false

    private fun export() {
        if (exporting) return
        exporting = true
        came = SystemClock.uptimeMillis()             // (the buttons move down: the second half of a double tap is for none of them)
        tell(getString(R.string.exporting))
        val m = resources.displayMetrics
        val header = Json().s("k", "journey").s("app", "david-snake").s("ver", version)
            .s("device", "${Build.MANUFACTURER} ${Build.MODEL}").n("sdk", Build.VERSION.SDK_INT)
            .f("density", m.density).raw("screen_dp", "[${view.width / m.density},${view.height / m.density}]")
            .n("tick_ms", JourneyGame.TICK_MS).n("t", SystemClock.uptimeMillis()).toString()
        lab.export(header, version) { msg -> runOnUiThread { exporting = false; tell(msg) } }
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

    // The second half of a double tap would press what the first has just brought up under the finger. (On
    // the running game that is only the bar: who taps Go on and swipes from the same place at once, steers.)
    private var came = 0L                   // when the menu, the settings or the game last took over the screen
    private var upAt = 0L
    private var upX = 0f
    private var upY = 0f
    private var deaf = false

    override fun dispatchTouchEvent(e: MotionEvent): Boolean {
        when (e.actionMasked) {
            MotionEvent.ACTION_DOWN -> deaf = e.eventTime - came < 400 && e.eventTime - upAt < 400 && hypot(e.x - upX, e.y - upY) < dp(40) &&
                (!view.playing || Rect().let { bar.getGlobalVisibleRect(it) && it.contains(e.x.toInt(), e.y.toInt()) })
            MotionEvent.ACTION_UP -> { upAt = e.eventTime; upX = e.x; upY = e.y }
        }
        return deaf || super.dispatchTouchEvent(e)
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        @Suppress("DEPRECATION")
        if (view.playing || tuning.visibility == View.VISIBLE) menu() else super.onBackPressed()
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
