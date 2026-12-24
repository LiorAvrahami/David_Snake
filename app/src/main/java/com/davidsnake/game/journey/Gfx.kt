package com.davidsnake.game.journey

/** The few drawing calls the journey needs, so that one scene draws on an
 *  Android canvas and on a browser's. Sizes are in the current units
 *  (world pixels, 48 to a cell, inside the world). Colours are 0xAARRGGBB. */
interface Gfx {
    fun save()
    fun restore()
    fun move(x: Float, y: Float)
    fun turn(degrees: Float)
    fun scale(x: Float, y: Float)
    fun clip(x: Float, y: Float, w: Float, h: Float)
    /** How solid the sprites that follow are, 0..1. */
    fun alpha(a: Float)

    /** A sprite of the atlas, centred on (x, y). */
    fun sprite(name: String, x: Float, y: Float)
    /** One background slice ([Scene.SLICE] columns of the world), its left
     *  edge at [x], its top at 0. False while it is still loading. */
    fun slice(i: Int, x: Float): Boolean

    fun box(x: Float, y: Float, w: Float, h: Float, color: Int)
    fun disc(x: Float, y: Float, r: Float, color: Int)
    fun ring(x: Float, y: Float, r: Float, width: Float, color: Int)
    fun line(x0: Float, y0: Float, x1: Float, y1: Float, width: Float, color: Int)
    /** Part of a ring, [width] wide around radius [r]: from [from] degrees (0: the top) clockwise for [sweep]. */
    fun arc(x: Float, y: Float, r: Float, width: Float, from: Float, sweep: Float, color: Int)
    /** Text with its baseline at [y]; [align] -1 left, 0 centre, 1 right. */
    fun text(s: String, x: Float, y: Float, size: Float, color: Int, align: Int)
    /** Everything dark except a soft circle of radius [r] around (x, y); or
     *  only what lies in the boxes [at] (x, y, w, h each), without seams. */
    fun night(x: Float, y: Float, r: Float, strength: Float, at: FloatArray? = null)
}
