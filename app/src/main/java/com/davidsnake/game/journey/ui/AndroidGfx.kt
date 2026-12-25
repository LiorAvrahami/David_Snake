package com.davidsnake.game.journey.ui

import android.content.res.AssetManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RadialGradient
import android.graphics.Rect
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.Typeface
import android.os.Handler
import android.os.Looper
import com.davidsnake.game.journey.Gfx
import java.util.concurrent.Executors

/** The journey's drawing calls on an Android canvas ([c], set before each
 *  picture), with the pictures from the app's assets. */
class AndroidGfx(private val assets: AssetManager, private val sliceName: (Int) -> String?) : Gfx {
    lateinit var c: Canvas

    /** The sheets of sprites, by their names: "" for the one that all worlds use, then one for each world. */
    private val sheets: Map<String, Bitmap> = assets.list("journey")!!.filter { it.startsWith("atlas") && it.endsWith(".png") }
        .associate { n -> n.removePrefix("atlas").removePrefix("_").removeSuffix(".png") to assets.open("journey/$n").use { BitmapFactory.decodeStream(it) } }
    private class Place(val sheet: Bitmap, val at: Rect)
    private val place = HashMap<String, Place>()
    private val picture = Paint(Paint.FILTER_BITMAP_FLAG)
    private val fill = Paint(Paint.ANTI_ALIAS_FLAG)
    private val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeCap = Paint.Cap.ROUND
    }
    private val words = Paint(Paint.ANTI_ALIAS_FLAG).apply { typeface = Typeface.DEFAULT_BOLD }
    private val to = RectF()

    init {
        assets.open("journey/atlas.txt").bufferedReader().forEachLine { line ->
            val w = line.trim().split(' ')
            val sheet = if (w.size < 5) null else sheets[w.getOrElse(5) { "" }]
            if (sheet != null) {
                val (x, y, width, height) = w.subList(1, 5).map { it.toInt() }
                place[w[0]] = Place(sheet, Rect(x, y, x + width, y + height))
            }
        }
        for (s in sheets.values) s.prepareToDraw()
    }

    // ---- the scenery: decoded ahead of the camera on a thread of its own

    private val decoder = Executors.newSingleThreadExecutor()
    private val main = Handler(Looper.getMainLooper())
    private val asked = HashSet<Int>()
    private val slices = HashMap<Int, Bitmap>()
    /** Straight into the graphics chip's memory, so that the first frame that shows it isn't late. */
    private val onChip = BitmapFactory.Options().apply { inPreferredConfig = Bitmap.Config.HARDWARE }

    private fun read(name: String, how: BitmapFactory.Options?): Bitmap? =
        assets.open("journey/$name.png").use { BitmapFactory.decodeStream(it, null, how) }

    /** Keeps slices [a] to [b] at hand and lets the far ones go. */
    fun keep(a: Int, b: Int) {
        for (i in a..b) {
            val name = sliceName(i) ?: continue
            if (!asked.add(i)) continue
            decoder.execute {
                val bmp = read(name, onChip) ?: read(name, null)
                main.post { if (bmp == null) asked.remove(i) else if (i in asked) slices[i] = bmp }
            }
        }
        val far = asked.filter { it < a - 1 || it > b + 1 }
        asked.removeAll(far.toSet())
        for (i in far) slices.remove(i)
    }

    fun ready(a: Int, b: Int): Boolean = (a..b).all { sliceName(it) == null || it in slices }

    fun close() = decoder.shutdown()

    // ---- [Gfx]

    override fun save() { c.save() }
    override fun restore() { c.restore() }
    override fun move(x: Float, y: Float) = c.translate(x, y)
    override fun turn(degrees: Float) = c.rotate(degrees)
    override fun scale(x: Float, y: Float) = c.scale(x, y)
    override fun clip(x: Float, y: Float, w: Float, h: Float) { c.clipRect(x, y, x + w, y + h) }
    override fun alpha(a: Float) { picture.alpha = (a * 255).toInt() }

    override fun sprite(name: String, x: Float, y: Float) {
        val p = place[name] ?: return
        val w = p.at.width() / 2f
        val h = p.at.height() / 2f
        to.set(x - w, y - h, x + w, y + h)
        c.drawBitmap(p.sheet, p.at, to, picture)
    }

    override fun slice(i: Int, x: Float): Boolean {
        c.drawBitmap(slices[i] ?: return false, x, 0f, picture)
        return true
    }

    override fun box(x: Float, y: Float, w: Float, h: Float, color: Int) {
        fill.color = color
        c.drawRect(x, y, x + w, y + h, fill)
    }

    override fun disc(x: Float, y: Float, r: Float, color: Int) {
        fill.color = color
        c.drawCircle(x, y, r, fill)
    }

    override fun ring(x: Float, y: Float, r: Float, width: Float, color: Int) {
        stroke.color = color
        stroke.strokeWidth = width
        c.drawCircle(x, y, r, stroke)
    }

    override fun line(x0: Float, y0: Float, x1: Float, y1: Float, width: Float, color: Int) {
        stroke.color = color
        stroke.strokeWidth = width
        c.drawLine(x0, y0, x1, y1, stroke)
    }

    private val bow = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }

    override fun arc(x: Float, y: Float, r: Float, width: Float, from: Float, sweep: Float, color: Int) {
        bow.color = color
        bow.strokeWidth = width
        to.set(x - r, y - r, x + r, y + r)
        c.drawArc(to, from - 90f, sweep, false, bow)
    }

    override fun text(s: String, x: Float, y: Float, size: Float, color: Int, align: Int) {
        words.color = color
        words.textSize = size
        words.textAlign = if (align < 0) Paint.Align.LEFT else if (align > 0) Paint.Align.RIGHT else Paint.Align.CENTER
        c.drawText(s, x, y, words)
    }

    // the night: clear up to 0.55 of the radius, dark from the radius on
    private val dark = 0x060614
    private val glow = RadialGradient(0f, 0f, 1f, intArrayOf(dark, dark, 0x8C000000.toInt() or dark, 0xFF000000.toInt() or dark),
        floatArrayOf(0f, 0.55f, 0.82f, 1f), Shader.TileMode.CLAMP)
    private val glowAt = Matrix()
    private val night = Paint(Paint.ANTI_ALIAS_FLAG)
    private val shape = Path()

    override fun night(x: Float, y: Float, r: Float, strength: Float, at: FloatArray?) {
        val far = 4000f
        glowAt.setScale(maxOf(r, 0.01f), maxOf(r, 0.01f))
        glowAt.postTranslate(x, y)
        glow.setLocalMatrix(glowAt)
        night.shader = glow
        night.alpha = (strength * 255).toInt()
        if (at == null) {
            c.drawRect(x - far, y - far, x + far, y + far, night)
            return
        }
        shape.rewind()
        for (i in at.indices step 4) shape.addRect(at[i], at[i + 1], at[i] + at[i + 2], at[i + 1] + at[i + 3], Path.Direction.CW)
        c.drawPath(shape, night)
    }
}
