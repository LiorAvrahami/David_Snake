package com.davidsnake.game

import android.app.Activity
import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView
import com.davidsnake.game.journey.ui.JourneyActivity

/**
 * The app's first screen: the classic game, fullscreen, and the way to the
 * journey ([JourneyActivity]). All UI is built in code (no layout XML):
 * the GameView underneath and a centered overlay panel for the start,
 * pause and lose screens.
 */
class MainActivity : Activity() {

    private lateinit var gameView: GameView
    private lateinit var panel: LinearLayout
    private lateinit var titleView: TextView
    private lateinit var subtitleView: TextView
    private lateinit var playButton: TextView
    private lateinit var journeyButton: TextView        // beside the play button, on the start screen
    private lateinit var journeyLink: TextView          // below it, after a game
    private lateinit var exportButton: TextView
    private var panelText = ""

    private lateinit var prefs: SharedPreferences

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        prefs = getSharedPreferences("david_snake", Context.MODE_PRIVATE)

        Panels.fullScreen(this)

        val root = FrameLayout(this)
        gameView = GameView(this)
        gameView.bestScore = prefs.getInt("best", 0)
        root.addView(
            gameView,
            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        )
        buildOverlay(root)
        setContentView(root)

        gameView.onDebugChanged = {
            if (gameView.engine.phase != GameEngine.Phase.PLAYING) {
                exportButton.visibility = if (gameView.recording) View.VISIBLE else View.GONE
            }
        }
        gameView.engine.listener = { phase ->
            Panels.keepEdges(gameView, phase == GameEngine.Phase.PLAYING)
            gameView.onPhase(phase)
            onPhase(phase)
        }
        onPhase(gameView.engine.phase)
    }

    override fun onPause() {
        super.onPause()
        gameView.onPauseApp()
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus) Panels.hideSystemBars(this)
    }

    // ------------------------------------------------------------ overlay UI

    private fun dp(v: Int): Int = Panels.dp(this, v)

    private fun journey() = startActivity(Intent(this, JourneyActivity::class.java))

    private fun buildOverlay(root: FrameLayout) {
        panel = LinearLayout(this)
        panel.orientation = LinearLayout.VERTICAL
        panel.gravity = Gravity.CENTER_HORIZONTAL
        panel.setPadding(dp(32), dp(22), dp(32), dp(22))
        panel.background = Panels.card(this)

        titleView = Panels.label(this, "", 26f, true)
        panel.addView(titleView)
        subtitleView = Panels.label(this, "", 15f, false)
        subtitleView.setPadding(0, dp(8), 0, 0)
        panel.addView(subtitleView)

        // the one way to start, and to play again after a loss: a tap or a
        // swipe anywhere else does nothing (in debug mode a double tap on
        // the lose screen marks the game that just ended)
        playButton = Panels.playButton(this, "") { gameView.engine.play() }
        journeyButton = Panels.playButton(this, getString(R.string.journey)) { journey() }
        panel.addView(row(journeyButton, playButton), below(16))

        journeyLink = Panels.button(this, getString(R.string.journey), 17f) { journey() }
        // debug mode: close the test file from the lose screen
        exportButton = Panels.button(this, getString(R.string.export_games), 17f) {
            exportButton.isEnabled = false
            subtitleView.text = panelText + "\n\n" + getString(R.string.exporting)
            gameView.exportGames { msg ->
                exportButton.isEnabled = true
                subtitleView.text = panelText + "\n\n" + msg
            }
        }
        panel.addView(row(exportButton, journeyLink), below(12))

        root.addView(
            panel,
            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT,
                ViewGroup.LayoutParams.WRAP_CONTENT,
                Gravity.CENTER
            )
        )
    }

    private fun below(gap: Int) = LinearLayout.LayoutParams(
        ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT
    ).apply { topMargin = dp(gap) }

    private fun row(vararg views: View) = LinearLayout(this).apply {
        for (v in views) addView(v, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT
        ).apply { leftMargin = dp(6); rightMargin = dp(6) })
    }

    // --------------------------------------------------------- phase handling

    private fun onPhase(phase: GameEngine.Phase) {
        when (phase) {
            GameEngine.Phase.PLAYING -> panel.visibility = View.GONE
            GameEngine.Phase.READY -> {
                panel.visibility = View.VISIBLE
                titleView.text = getString(R.string.app_name)
                subtitleView.text = getString(R.string.swipe_hint)
                panelText = subtitleView.text.toString()
                playButton.text = getString(R.string.classic)
                journeyButton.visibility = View.VISIBLE
                journeyLink.visibility = View.GONE
                exportButton.visibility = if (gameView.recording) View.VISIBLE else View.GONE
            }
            GameEngine.Phase.LOST -> {
                val score = gameView.engine.score
                if (score > gameView.bestScore) {
                    gameView.bestScore = score
                    prefs.edit().putInt("best", score).apply()
                }
                panel.visibility = View.VISIBLE
                titleView.text = getString(R.string.you_lost)
                val sub = getString(R.string.final_score, score, gameView.bestScore)
                panelText = sub
                subtitleView.text = sub
                playButton.text = getString(R.string.play_again)
                journeyButton.visibility = View.GONE
                journeyLink.visibility = View.VISIBLE
                exportButton.visibility = if (gameView.recording) View.VISIBLE else View.GONE
            }
        }
    }
}
