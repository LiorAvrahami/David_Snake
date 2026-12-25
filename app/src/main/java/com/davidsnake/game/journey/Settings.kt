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
 * How the player wants the journey to be: the view, the walls, what a fall
 * and a note are worth. The menus of the app and of the browser page are built from
 * [KNOBS], and a run's log carries the values ([toString], [of]), so that it
 * can be played again exactly.
 */
class Settings private constructor(private val values: Map<String, Double>) {

    operator fun get(id: String): Double = values[id] ?: BY.getValue(id).std
    fun yes(id: String): Boolean = get(id) > 0.5
    fun word(id: String): Int = get(id).toInt()
    fun with(id: String, v: Double): Settings = Settings(values + (id to BY.getValue(id).fit(v)))

    /** "time=0.6 wait=1 ...", everything, also what is as usual. */
    override fun toString(): String = KNOBS.joinToString(" ") { "${it.id}=${short(this[it.id])}" }

    companion object {
        // what a wall does
        const val ALL = 0            // takes all notes, and without any he falls
        const val HALF = 1           // takes half of them
        const val DEAD = 2           // he falls
        const val STOP = 3           // it only stops him

        private val NO_YES = listOf("No", "Yes")
        private val LO_KEN = listOf("לא", "כן")

        val KNOBS: List<Knob> = listOf(
            Knob("time", "view", "A change of the view takes", "מעבר המבט נמשך", 0.6, 0.1, 2.0, 0.1, "s"),
            Knob("wait", "view", "The game waits meanwhile", "המשחק מחכה בינתיים", 1.0, words = NO_YES, wordsHe = LO_KEN),
            Knob("look", "view", "In a new room it waits for you", "בחדר חדש הוא מחכה לך", 1.0, words = NO_YES, wordsHe = LO_KEN),
            Knob("again", "rules", "After a fall: back to", "אחרי נפילה חוזרים אל", 0.0, words = listOf("The world's beginning", "The room's door"),
                wordsHe = listOf("תחילת העולם", "פתח החדר")),
            Knob("wall", "rules", "Running into a wall", "התנגשות בקיר", ALL.toDouble(), words = listOf("All notes gone", "Half of them", "Deadly", "Just stops him"),
                wordsHe = listOf("כל התווים אובדים", "חצי מהם", "קטלני", "רק עוצר")),
            Knob("grace", "rules", "Time to turn away from a wall", "זמן לפנות מהקיר", 0.25, 0.0, 0.8, 0.05, "s"),
            Knob("bank", "rules", "So many notes turn into score", "כך הרבה תווים הופכים לניקוד", 15.0, 3.0, 40.0, 1.0),
            Knob("keep", "rules", "... and so many stay", "... וכך הרבה נשארים", 2.0, 0.0, 10.0, 1.0),
            Knob("first", "rules", "Score to begin with", "ניקוד בהתחלה", 20.0, 0.0, 50.0, 5.0),
            Knob("rise", "rules", "Notes after a fall, from the score", "תווים אחרי נפילה, מהניקוד", 10.0, 0.0, 20.0, 1.0),
            Knob("clock", "rules", "Countdowns", "ספירות לאחור", 100.0, 80.0, 300.0, 10.0, "%"),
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
