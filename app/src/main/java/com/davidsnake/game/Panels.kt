package com.davidsnake.game

import android.app.Activity
import android.graphics.Color
import android.graphics.Rect
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Build
import android.view.Gravity
import android.view.View
import android.view.WindowManager
import android.widget.TextView

/** What the app's two screens (the classic game and the journey) share:
 *  the look of their panels and buttons, and the full screen. */
object Panels {
    val INK = Color.rgb(40, 60, 90)
    val INK_SOFT = Color.rgb(70, 90, 120)

    fun dp(a: Activity, v: Int): Int = (v * a.resources.displayMetrics.density).toInt()

    /** The white card that the menus stand on. */
    fun card(a: Activity) = GradientDrawable().apply {
        cornerRadius = dp(a, 18).toFloat()
        setColor(Color.argb(235, 255, 255, 255))
        setStroke(dp(a, 2), INK)
    }

    fun label(a: Activity, s: String, size: Float, bold: Boolean) = TextView(a).apply {
        text = s
        textSize = size
        gravity = Gravity.CENTER
        setTextColor(if (bold) INK else INK_SOFT)
        if (bold) setTypeface(Typeface.DEFAULT_BOLD)
    }

    /** A button to play: dark, big and bold. */
    fun playButton(a: Activity, s: String, click: () -> Unit) = label(a, s, 20f, true).apply {
        setTextColor(Color.WHITE)
        setPadding(dp(a, 36), dp(a, 12), dp(a, 36), dp(a, 12))
        background = GradientDrawable().apply {
            cornerRadius = dp(a, 14).toFloat()
            setColor(INK)
        }
        setOnClickListener { click() }
    }

    /** Any other button. */
    fun button(a: Activity, s: String, size: Float, click: () -> Unit) = label(a, s, size, false).apply {
        setTextColor(INK)
        setPadding(dp(a, 16), dp(a, 10), dp(a, 16), dp(a, 10))
        background = GradientDrawable().apply {
            cornerRadius = dp(a, 12).toFloat()
            setColor(Color.rgb(222, 234, 248))
            setStroke(dp(a, 1), INK_SOFT)
        }
        setOnClickListener { click() }
    }

    /** Full screen, around the camera's hole too, and always lit. */
    fun fullScreen(a: Activity) {
        a.window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            val attrs = a.window.attributes
            attrs.layoutInDisplayCutoutMode =
                WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
            a.window.attributes = attrs
        }
        hideSystemBars(a)
    }

    /** While [on], a swipe that begins at the very edge of the screen is the
     *  game's too, and not the system's gesture for "back". */
    fun keepEdges(v: View, on: Boolean) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q)
            v.systemGestureExclusionRects = if (on) listOf(Rect(0, 0, v.width, v.height)) else emptyList()
    }

    @Suppress("DEPRECATION")
    fun hideSystemBars(a: Activity) {
        a.window.decorView.systemUiVisibility = (
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                or View.SYSTEM_UI_FLAG_FULLSCREEN
                or View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                or View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                or View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                or View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
            )
    }
}
