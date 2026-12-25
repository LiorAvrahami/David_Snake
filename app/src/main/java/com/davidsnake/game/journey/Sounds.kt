package com.davidsnake.game.journey

import kotlin.math.PI
import kotlin.math.exp
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.math.sin
import kotlin.random.Random

/** The journey's sounds, all computed: a plucked string (David's harp) and
 *  a few knocks and noises. The app and the browser play the same ones. */
object Sounds {
    const val RATE = 22050

    /** One sound to play: [delay] seconds from now, at [rate] times its pitch. */
    class Play(val name: String, val volume: Double, val rate: Double = 1.0, val delay: Double = 0.0)

    val NAMES = listOf("pluck", "tick", "click", "rumble", "thud", "pop", "creak", "whoosh", "stick", "gong", "bell", "bleat", "snap", "wave", "sweep", "wood", "horn")

    private fun make(seconds: Double, f: (Double, Int) -> Double): FloatArray {
        val n = (seconds * RATE).toInt()
        val a = FloatArray(n) { f(it / RATE.toDouble(), it).toFloat() }
        // no click at the end
        val fade = min(n, 400)
        for (i in 0 until fade) a[n - 1 - i] *= i / fade.toFloat()
        var top = 0.001f
        for (v in a) top = max(top, if (v < 0) -v else v)
        for (i in a.indices) a[i] = a[i] / top * 0.9f
        return a
    }

    private fun sine(f: Double, t: Double) = sin(2 * PI * f * t)

    /** The samples of a sound, -1..1. */
    fun samples(name: String): FloatArray {
        val r = Random(name.length * 31 + name[0].code)
        var lp = 0.0
        fun noise(k: Double): Double { lp += k * (r.nextDouble() * 2 - 1 - lp); return lp }
        return when (name) {
            "pluck" -> {
                // a plucked string: a noise burst running round a loop that softens it
                val period = RATE / 329.63
                val n = period.toInt()
                val frac = period - n
                val loop = DoubleArray(n + 1)
                var soft = 0.0
                for (i in loop.indices) { soft += 0.55 * (r.nextDouble() * 2 - 1 - soft); loop[i] = soft }
                val mean = loop.average()
                for (i in loop.indices) loop[i] -= mean
                var at = 0
                var prev = 0.0
                make(1.6) { t, _ ->
                    val a = loop[at]
                    val b = loop[(at + 1) % loop.size]
                    val v = a * (1 - frac) + b * frac
                    val y = 0.997 * (0.52 * v + 0.48 * prev)
                    prev = v
                    loop[at] = y
                    at = (at + 1) % loop.size
                    y * min(1.0, t * 600)
                }
            }
            "tick" -> make(0.03) { t, _ -> noise(0.6) * exp(-t * 220) + 0.4 * sine(1500.0, t) * exp(-t * 260) }
            // the knocks have a voice above 300 Hz too: a phone's speaker plays little below
            "click" -> make(0.22) { t, _ ->
                noise(0.7) * exp(-t * 130) + 0.7 * sine(165 - 240 * t, t) * exp(-t * 28) + 0.8 * sine(520 - 500 * t, t) * exp(-t * 45)
            }
            "rumble" -> make(0.62) { t, _ ->
                (noise(0.16) * 2.4 + 0.25 * sine(52.0, t)) * min(1.0, t * 14) * exp(-t * 2.6) * (0.75 + 0.25 * sine(17.0, t))
            }
            "thud" -> make(0.28) { t, _ ->
                noise(0.3) * exp(-t * 45) + 0.8 * sine(95 - 110 * t, t) * exp(-t * 18) + 0.7 * sine(330 - 420 * t, t) * exp(-t * 26)
            }
            "pop" -> make(0.12) { t, _ -> sine(360 + 2600 * t, t) * exp(-t * 32) }
            "creak" -> make(0.24) { t, _ -> (((t * (62 + 160 * t)) % 1.0) * 2 - 1) * noise(0.8) * min(1.0, t * 30) * exp(-t * 9) }
            "whoosh" -> make(0.3) { t, _ -> noise(0.10 + 1.2 * t) * sin(PI * min(1.0, t / 0.3)).pow(1.5) }
            "stick" -> make(0.42) { t, _ ->
                noise(0.5) * exp(-t * 90) + 0.5 * sine(118.0, t) * exp(-t * 11) + 0.6 * sine(354.0, t) * (0.6 + 0.4 * sine(23.0, t)) * exp(-t * 13)
            }
            "gong" -> make(2.4) { t, _ ->
                0.8 * sine(196.0, t) * exp(-t * 1.5) + 0.7 * sine(271.0, t) * exp(-t * 1.9) + 0.7 * sine(408.0, t) * exp(-t * 2.4) +
                    0.55 * sine(537.0, t) * exp(-t * 3.0) + 0.45 * sine(702.0, t) * exp(-t * 4)
            }
            "bell" -> make(1.1) { t, _ ->
                sine(1046.5, t) * exp(-t * 4) + 0.45 * sine(2093.0 * 1.004, t) * exp(-t * 6) + 0.2 * sine(3139.0 * 1.01, t) * exp(-t * 9)
            }
            "bleat" -> {
                var ph = 0.0
                var b1 = 0.0; var b2 = 0.0
                make(0.55) { t, _ ->
                    val f = 330 + 40 * t + 26 * sine(9.5, t)
                    ph = (ph + f / RATE) % 1.0
                    val saw = ph * 2 - 1
                    // one resonance around 1100 Hz makes it a mouth
                    val w = 2 * PI * 1100 / RATE
                    val v = saw + 1.86 * kotlin.math.cos(w) * b1 - 0.865 * b2
                    b2 = b1; b1 = v
                    v * min(1.0, t * 25) * min(1.0, (0.55 - t) * 9) * (0.7 + 0.3 * sine(9.5, t))
                }
            }
            "snap" -> make(0.3) { t, _ -> noise(0.9) * exp(-t * 160) + 0.6 * sine(420 - 900 * t, t) * exp(-t * 20) }
            "wave" -> make(2.6) { t, _ -> noise(0.05 + 0.10 * sin(PI * t / 2.6)) * sin(PI * t / 2.6).pow(1.3) }
            "sweep" -> make(0.5) { t, _ -> sine(300 + 900 * t + 20 * sine(14.0, t), t) * sin(PI * t / 0.5) }
            "horn" -> {
                // a ram's horn: low, then up a fifth, a little hoarse
                var ph = 0.0
                make(1.25) { t, _ ->
                    val up = min(1.0, max(0.0, (t - 0.32) / 0.07))
                    ph += (220 + 110 * up + 3 * sine(6.0, t)) / RATE
                    val a = 2 * PI * ph
                    (sin(a) + 0.6 * sin(2 * a) + 0.42 * sin(3 * a) + 0.25 * sin(4 * a) + 0.16 * sin(5 * a) + 0.12 * noise(0.5)) *
                        min(1.0, t * 18) * min(1.0, (1.25 - t) * 4) * (0.8 + 0.2 * up)
                }
            }
            else -> make(0.12) { t, _ -> noise(0.4) * exp(-t * 80) + 0.8 * sine(310.0, t) * exp(-t * 42) }   // wood
        }
    }

    // the scale David plays in, in semitones over the string's own note
    private val SCALE = intArrayOf(0, 1, 4, 5, 7, 8, 10)
    private fun tone(degree: Int): Double {
        val o = degree.floorDiv(7)
        return 2.0.pow((SCALE[degree.mod(7)] + 12 * o) / 12.0)
    }

    private fun strum(from: Int, steps: IntArray, gap: Double, vol: Double) =
        steps.mapIndexed { i, s -> Play("pluck", vol, tone(from + s), i * gap) }

    /** What to play for an event. [d]: how far from David it happens (cells). */
    fun of(e: Event, d: Double): List<Play> {
        val near = max(0.0, 1 - d / 22)
        return when (e.kind) {
            "turn" -> listOf(Play("tick", 0.10))
            "harp" -> strum((e.n - 1).mod(7) - 1, intArrayOf(0, 2, 4), 0.07, 0.75)
            "socket" -> listOf(Play("bell", 0.4, 0.6 * tone(e.n - 1)))
            "button" -> listOf(Play("click", 1.0), Play("wood", 0.5, 1.4))
            "buttonUp" -> listOf(Play("click", 0.8 * max(0.3, near), 0.6))
            // tick, tock; in the last seconds twice as fast, and louder
            "clock" -> listOf(Play("wood", if (e.n <= 6) 0.55 else 0.3, if (e.n <= 6) (if (e.n % 2 == 0) 1.9 else 1.7) else if (e.n % 4 == 0) 1.45 else 1.25))
            // it hooks in: open for good
            "kept" -> listOf(Play("click", 0.9, 0.75), Play("wood", 0.8, 1.15, 0.05), Play("bell", 0.22, 1.35, 0.07))
            // his own tail is in the way
            "knot" -> listOf(Play("wood", 0.5, 0.7), Play("wood", 0.4, 0.6, 0.07))
            "passed" -> strum(2, intArrayOf(0, 2, 4), 0.06, 0.45)
            "bump" -> listOf(Play("thud", 1.0, 0.9), Play("wood", 0.8, 0.7)) + if (e.n > 0) strum(6, intArrayOf(0, -1, -2, -4), 0.05, 0.6) else emptyList()
            "plateOn" -> listOf(Play("click", 0.9 * near, 0.8))
            "plateOff" -> listOf(Play("click", 0.7 * near, 0.62))
            "gateOpen" -> if (e.tag == "gold") listOf(Play("rumble", 1.0, 0.8, 0.05)) + strum(0, intArrayOf(0, 2, 4, 7, 9), 0.09, 0.8)
                          else listOf(Play("rumble", 0.9 * max(0.35, near), 1.0, 0.12))
            "gateShut" -> listOf(Play("rumble", 0.5 * near, 1.25), Play("thud", 0.8 * near, 1.0, 0.2))
            "plank" -> listOf(Play("wood", 0.8 * near, 0.9 + 0.05 * e.n))
            "lamp" -> strum(0, intArrayOf(0, 4, 7), 0.10, 0.5)
            "saul" -> listOf(Play("pop", 0.35 * near))
            "aim" -> listOf(Play("creak", 0.4 * near))
            "throw" -> listOf(Play("whoosh", 0.75 * near))
            "stick" -> listOf(Play("stick", 0.65 * near))
            "splash" -> if (e.tag == "boat") listOf(Play("wave", 0.3 * near, 2.0)) else emptyList()
            "hurt" -> listOf(Play("thud", 0.9)) + strum(6, intArrayOf(0, -1, -2), 0.05, 0.6)
            "cut" -> listOf(Play("snap", 0.7))
            "fall" -> listOf(Play("thud", 1.0, 0.8)) + strum(5, intArrayOf(0, -1, -3, -4, -6), 0.12, 0.7)
            "swept" -> listOf(Play("wave", 1.0, 1.5)) + strum(5, intArrayOf(0, -1, -3, -4, -6), 0.12, 0.6)
            "up" -> strum(0, intArrayOf(0, 2, 4), 0.08, 0.5)
            "bleat" -> listOf(Play("bleat", 0.5 * near))
            "gong" -> listOf(Play("gong", 1.0))
            // (what it held falls over: Scene.FALL)
            "cutRope" -> listOf(Play("snap", 0.9), Play("creak", 0.7, 0.6, 0.06), Play("whoosh", 0.5, 0.6, 0.25), Play("thud", 1.0, 0.65, 0.55), Play("wave", 0.6, 1.7, 0.56))
            "star" -> listOf(Play("bell", 0.45, tone(e.n - 1)))
            "starOff" -> listOf(Play("bell", 0.15, 0.5))
            "portal" -> listOf(Play("sweep", 0.35))
            "portalOut" -> listOf(Play("bell", 0.3, 1.5), Play("whoosh", 0.35, 1.5))
            "stoneOut" -> listOf(Play("sweep", 0.25 * near, 1.6))
            "home" -> listOf(Play("whoosh", 0.35 * near, 1.7))
            "sling" -> listOf(Play("snap", 0.6, 1.2), Play("whoosh", 0.8, 1.35, 0.03))
            "clack" -> listOf(Play("click", 0.9 * near, 1.5), Play("wood", 0.6 * near, 1.2, 0.03))
            "wool" -> listOf(Play("thud", 0.5 * near, 1.5))
            // (at the shield, a door; at the giant's armour)
            "clang" -> if (e.tag == "armour") listOf(Play("gong", 0.5 * near, 2.2), Play("click", 0.9 * near, 0.7)) else listOf(Play("wood", 1.0 * near, 0.8), Play("wood", 0.9 * near, 0.8, 0.13), Play("click", 0.7 * near, 0.7))
            "reels" -> listOf(Play("gong", 0.8, 1.7), Play("thud", 1.0, 0.75), Play("bell", 0.35, 1.2 + 0.2 * e.n, 0.1))
            "felled" -> listOf(Play("horn", 1.0, 1.0), Play("rumble", 1.0, 0.8, 0.45), Play("thud", 1.0, 0.6, 0.6))
            "dazed" -> listOf(Play("wood", 0.9, 0.8), Play("thud", 0.7)) + (0..4).map { Play("bell", 0.25, 1.6 + 0.25 * (it % 2), 0.15 + it * 0.16) }
            "sun" -> strum(4, intArrayOf(0, 2, 4, 7, 9, 11), 0.07, 0.5) + listOf(Play("bell", 0.6, 0.75), Play("bell", 0.4, 1.5, 0.3))
            "lap" -> listOf(Play("horn", 0.9, 0.9 + 0.04 * e.n), Play("rumble", 0.5 + 0.06 * e.n, 0.9, 0.5))
            "look" -> strum(0, intArrayOf(0, 4), 0.12, 0.22)
            "bank" -> strum(0, intArrayOf(0, 2, 4, 7, 9, 11, 14), 0.075, 0.55) + listOf(Play("bell", 0.5, 1.0, 0.55), Play("bell", 0.4, 1.5, 0.7))
            "over" -> listOf(Play("gong", 0.7, 0.6)) + strum(4, intArrayOf(0, -1, -2, -4, -7), 0.24, 0.6)
            "harpBack" -> listOf(Play("pluck", 0.12 * near, 2.0))
            "seaOpen" -> min(1.0, 1.5 * near).let { listOf(Play("wave", it), Play("rumble", 0.8 * it, 0.6)) }
            "seaShut" -> listOf(Play("wave", 0.5 * near))
            "crown" -> strum(0, intArrayOf(0, 2, 4, 7, 4, 7, 9, 11, 14), 0.13, 0.9)
            else -> emptyList()
        }
    }
}
