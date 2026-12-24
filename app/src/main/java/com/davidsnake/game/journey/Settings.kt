package com.davidsnake.game.journey

/** One thing the player can change to try it out: a choice among [words]
 *  (its value is the number of the word), or a number from [min] to [max]. */
class Knob(val id: String, val group: String, val en: String, val he: String, val std: Double,
           val min: Double = 0.0, val max: Double = 1.0, val step: Double = 1.0, val unit: String = "",
           val words: List<String> = emptyList(), val wordsHe: List<String> = emptyList()) {
    /** The nearest value it can have. */
    fun fit(v: Double): Double {
        val top = if (words.isEmpty()) max else words.size - 1.0
        val low = if (words.isEmpty()) min else 0.0
        return kotlin.math.round((v.coerceIn(low, top) - low) / step) * step + low
    }
}

/**
 * How the player wants the journey to be: the view, the walls, the
 * checkpoints. The menus of the app and of the browser page are built from
 * [KNOBS], and a run's log carries the values ([toString], [of]), so that it
 * can be played again exactly.
 */
class Settings private constructor(private val values: Map<String, Double>) {

    operator fun get(id: String): Double = values[id] ?: BY.getValue(id).std
    fun yes(id: String): Boolean = get(id) > 0.5
    fun word(id: String): Int = get(id).toInt()
    fun with(id: String, v: Double): Settings = Settings(values + (id to BY.getValue(id).fit(v)))

    /** "camera=0 near=5 ...", everything, also what is as usual. */
    override fun toString(): String = KNOBS.joinToString(" ") { "${it.id}=${short(this[it.id])}" }

    companion object {
        // the ways to show the world
        const val SLIDE = 0          // stands still, slides on, stands still
        const val SCREENS = 1        // the same from one fixed screen to the next
        const val BOX = 2            // stands still while he is inside a box in its middle
        const val GLIDE = 3          // glides with the path under him
        // what a wall does
        const val ALL = 0            // takes all notes, and without any he falls
        const val HALF = 1           // takes half of them
        const val DEAD = 2           // he falls
        const val STOP = 3           // it only stops him

        private val NO_YES = listOf("No", "Yes")
        private val LO_KEN = listOf("לא", "כן")

        val KNOBS: List<Knob> = listOf(
            Knob("camera", "view", "The view", "המבט", SLIDE.toDouble(), words = listOf("Slide and stick", "Screen by screen", "Loose box", "Glide"),
                wordsHe = listOf("מחליק ונעצר", "מסך אחר מסך", "תיבה חופשית", "גולש")),
            Knob("near", "view0", "Way ahead he always sees", "הדרך שתמיד רואים קדימה", 5.0, 2.0, 12.0, 0.5, "cells"),
            Knob("back", "view0", "Distance kept behind him", "המרחק שנשאר מאחוריו", 5.0, 2.0, 14.0, 0.5, "cells"),
            Knob("time", "view0", "One slide takes", "החלקה אחת נמשכת", 0.9, 0.2, 2.5, 0.1, "s"),
            Knob("wait", "view0", "The game waits while it slides", "המשחק מחכה בזמן ההחלקה", 0.0, words = NO_YES, wordsHe = LO_KEN),
            Knob("over", "view1", "Neighbouring screens share", "חפיפה בין מסכים", 15.0, 0.0, 50.0, 5.0, "%"),
            Knob("time1", "view1", "One slide takes", "החלקה אחת נמשכת", 0.7, 0.2, 2.5, 0.1, "s"),
            Knob("wait1", "view1", "The game waits while it slides", "המשחק מחכה בזמן ההחלקה", 1.0, words = NO_YES, wordsHe = LO_KEN),
            Knob("wide", "view2", "The box: width", "התיבה: רוחב", 40.0, 0.0, 70.0, 5.0, "%"),
            Knob("high", "view2", "The box: height", "התיבה: גובה", 40.0, 0.0, 70.0, 5.0, "%"),
            Knob("soft", "view2", "It follows softly, over", "עוקב ברכות, במשך", 0.3, 0.0, 1.5, 0.1, "s"),
            Knob("pull", "view3", "Quickness", "זריזות", 4.6, 1.0, 10.0, 0.2),
            Knob("fast", "view3", "Top speed", "מהירות מרבית", 8.0, 3.0, 25.0, 1.0, "cells/s"),
            Knob("look", "view3", "Looks ahead", "מסתכל קדימה", 100.0, 0.0, 200.0, 10.0, "%"),
            Knob("wall", "rules", "Running into a wall", "התנגשות בקיר", ALL.toDouble(), words = listOf("All notes gone", "Half of them", "Deadly", "Just stops him"),
                wordsHe = listOf("כל התווים אובדים", "חצי מהם", "קטלני", "רק עוצר")),
            Knob("grace", "rules", "Time to turn away from a wall", "זמן לפנות מהקיר", 0.25, 0.0, 0.8, 0.05, "s"),
            Knob("lamps", "rules", "Checkpoints", "נקודות שמירה", 0.0, words = listOf("One a world", "Many"), wordsHe = listOf("אחת לעולם", "הרבה")),
            Knob("clock", "rules", "Countdowns", "ספירות לאחור", 100.0, 50.0, 300.0, 10.0, "%"),
            Knob("spears", "rules", "Spears", "חניתות", 100.0, 0.0, 300.0, 10.0, "%"),
        )
        private val BY = KNOBS.associateBy { it.id }
        val STANDARD = Settings(emptyMap())

        /** Reads what [toString] wrote (or part of it); unknown words are left out. */
        fun of(text: String): Settings {
            val m = HashMap<String, Double>()
            for (w in text.split(' ', ',')) {
                val k = BY[w.substringBefore('=')] ?: continue
                val v = w.substringAfter('=', "").toDoubleOrNull() ?: continue
                m[k.id] = k.fit(v)
            }
            return Settings(m)
        }

        /** A value without the noise of binary fractions: "0.3", "5". */
        fun short(v: Double): String {
            val h = kotlin.math.round(v * 100).toInt()
            val s = if (h < 0) "-" else ""
            val a = kotlin.math.abs(h)
            return s + if (a % 100 == 0) "${a / 100}" else "${a / 100}.${(a % 100).toString().padStart(2, '0').trimEnd('0')}"
        }
    }
}
