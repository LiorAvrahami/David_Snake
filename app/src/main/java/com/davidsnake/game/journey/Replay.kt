package com.davidsnake.game.journey

/** Plays a run's log ([JourneySession]) again, tick by tick: the [nth] of
 *  the runs in [text], for an exported file holds many, one after another. */
class Replay(files: List<String>, text: List<String>, nth: Int = 0) {
    val game: JourneyGame
    private val at = ArrayList<Int>()
    private val dir = ArrayList<Int>()
    private var next = 0
    /** The tick of the log's last line. */
    val end: Int
    /** The run was played on other zones than these: this is not what happened. */
    val strange: Boolean

    init {
        val starts = text.indices.filter { "\"k\":\"run\"" in text[it] }
        val log = text.subList(starts[nth], starts.getOrElse(nth + 1) { text.size })
        val run = log.first()
        val view = Regex("\"view\":\\[([0-9.]+),([0-9.]+)\\]").find(run)!!.groupValues
        game = JourneyGame(JourneyMap.load(files), num(run, "seed"), view[1].toDouble(), view[2].toDouble())
        game.begin(num(run, "at"), if ("\"notes\":" in run) num(run, "notes") else -1)     // the checks' runs may start with other tails
        strange = "\"zones\":" in run && "\"zones\":\"${JourneyMap.sum(files)}\"" !in run
        var last = 0
        for (l in log) {
            if ("\"n\":" in l) last = maxOf(last, num(l, "n"))
            if ("\"k\":\"turn\"" in l) { at.add(num(l, "n")); dir.add(num(l, "d")) }
        }
        end = last
    }

    private fun num(line: String, key: String): Int = Regex("\"$key\":(-?[0-9]+)").find(line)!!.groupValues[1].toInt()

    fun tick() {
        while (next < at.size && at[next] <= game.now) game.turn(dir[next++])
        game.tick()
    }
}
