package com.davidsnake.game

import kotlin.math.hypot

/**
 * Which finger steers when several are on the screen: the first, until
 * another one moves. A palm or a second thumb that only comes to rest no
 * longer breaks off the swipe under way (up to v1.25 any new contact took
 * over at once; every one of those in the recordings stayed within 1 dp).
 * A real swipe by another finger takes over after [TAKE_DP], with
 * everything it did until then, so nothing of it is lost. Free of Android;
 * positions in dp, times in ms.
 */
class Fingers(
    private val down: (t: Long, x: Float, y: Float) -> Unit,
    private val move: (t: Long, x: Float, y: Float) -> Unit,
    /** how: up (lifted at x, y) | steal (another finger took over) | cancel */
    private val end: (t: Long, how: String, x: Float, y: Float) -> Unit
) {
    companion object {
        /** A waiting finger takes over once this far from where it landed. */
        const val TAKE_DP = 4f
    }

    private class Sample(val t: Long, val x: Float, val y: Float)

    /** The finger that steers (-1: none). */
    var active = -1
        private set
    /** The others, the latest to land last, with all their samples. */
    private val waiting = LinkedHashMap<Int, ArrayList<Sample>>()

    fun down(id: Int, t: Long, x: Float, y: Float) {
        if (active >= 0) {
            waiting.remove(id)
            waiting[id] = arrayListOf(Sample(t, x, y))
        } else {
            active = id
            down(t, x, y)
        }
    }

    fun move(id: Int, t: Long, x: Float, y: Float) {
        if (id == active) {
            move(t, x, y)
            return
        }
        val w = waiting[id] ?: return
        w.add(Sample(t, x, y))
        if (hypot(x - w[0].x, y - w[0].y) >= TAKE_DP) {
            end(t, "steal", 0f, 0f)
            follow(id)
        }
    }

    fun up(id: Int, t: Long, x: Float, y: Float) {
        if (id != active) {
            waiting.remove(id)
            return
        }
        active = -1
        end(t, "up", x, y)
        waiting.keys.lastOrNull()?.let { follow(it) }
    }

    fun cancel(t: Long) {
        if (active >= 0) end(t, "cancel", 0f, 0f)
        active = -1
        waiting.clear()
    }

    private fun follow(id: Int) {
        val w = waiting.remove(id) ?: return
        active = id
        down(w[0].t, w[0].x, w[0].y)
        for (i in 1 until w.size) move(w[i].t, w[i].x, w[i].y)
    }
}
