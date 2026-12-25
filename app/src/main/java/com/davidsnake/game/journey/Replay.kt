package com.davidsnake.game.journey

/** Plays a run's log ([JourneySession]) again, tick by tick: the [nth] of
 *  the runs in [text], for an exported file holds many, one after another. */
class Replay(files: List<String>, text: List<String>, nth: Int = 0) {
    val game: JourneyGame
    private class Input(val at: Int, val dir: Int, val how: Settings?)
    private val inputs = ArrayList<Input>()
    private var next = 0
    /** The tick of the log's last line. */
    val end: Int
    /** The run was played on other zones than these: this is not what happened. */
    val strange: Boolean

    init {
        val starts = text.indices.filter { "\"k\":\"run\"" in text[it] }
        val log = text.subList(starts[nth], starts.getOrElse(nth + 1) { text.size })
        val run = log.first()
        game = JourneyGame(JourneyMap.load(files), num(run, "seed"), JourneySession.VIEW_W, JourneySession.VIEW_H)
        game.set(settings(run))
        fun opt(key: String, def: Int) = if ("\"$key\":" in run) num(run, key) else def
        game.begin(num(run, "at"), opt("notes", -1), opt("score", 0),
            (Regex("\"taken\":\"([0-9.]*)\"").find(run)?.groupValues?.get(1) ?: "").split('.').mapNotNull { it.toIntOrNull() }, opt("rests", 0) == 1)
        strange = "\"zones\":" in run && "\"zones\":\"${JourneyMap.sum(files)}\"" !in run
        var last = 0
        for (l in log) {
            if ("\"n\":" in l) last = maxOf(last, num(l, "n"))
            if ("\"k\":\"turn\"" in l) inputs.add(Input(num(l, "n"), num(l, "d"), null))
            if ("\"k\":\"set\"" in l) inputs.add(Input(num(l, "n"), -1, settings(l)))
        }
        end = last
    }

    private fun num(line: String, key: String): Int = Regex("\"$key\":(-?[0-9]+)").find(line)!!.groupValues[1].toInt()

    private fun settings(line: String) = Settings.of(Regex("\"set\":\"([^\"]*)\"").find(line)?.groupValues?.get(1) ?: "")

    fun tick() {
        while (next < inputs.size && inputs[next].at <= game.ticks) {
            val i = inputs[next++]
            if (i.how != null) game.set(i.how) else game.turn(i.dir)
        }
        game.tick()
    }
}
