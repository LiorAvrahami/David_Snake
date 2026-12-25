package com.davidsnake.game.journey

/** Directions, as in the classic engine: 0 up, 1 right, 2 down, 3 left. */
const val UP = 0
const val RIGHT = 1
const val DOWN = 2
const val LEFT = 3

fun dx(d: Int): Int = when (d) { RIGHT -> 1; LEFT -> -1; else -> 0 }
fun dy(d: Int): Int = when (d) { DOWN -> 1; UP -> -1; else -> 0 }

/** What a cell is made of. */
const val SOLID: Byte = 0   // scenery: nobody walks here, spears stop at it
const val FLOOR: Byte = 1   // path
const val GAP: Byte = 2     // water, chasm, sky: not walkable unless something spans it; spears fly over it

/** One line under "things:" in a zone file, with x already shifted to the
 *  world: a kind, its plain arguments, and its key=value options. */
class Spec(val kind: String, val args: List<String>, val opts: Map<String, String>, val zone: Zone) {
    fun int(i: Int): Int = args[i].toInt()
    /** A world column / row given as argument [i]. */
    fun cx(i: Int): Int = int(i) + zone.x0
    fun cy(i: Int): Int = int(i)
    /** The other end of something longer than a cell ("to=x,y"), or the cell given as argument [i] itself. */
    fun toX(i: Int): Int = opts["to"]?.let { it.substringBefore(',').toInt() + zone.x0 } ?: cx(i)
    fun toY(i: Int): Int = opts["to"]?.substringAfter(',')?.toInt() ?: cy(i)
    fun num(key: String, def: Double): Double = opts[key]?.toDouble() ?: def
    fun has(word: String): Boolean = word in args || word in opts
}

/** One stretch of the journey: [w] columns of the world from [x0] on.
 *  Saul stands there in [onGround] on scenery, in [onGap] over gaps ("plain":
 *  as he is; "-": never there); David wears [wear] ("": nothing). */
class Zone(val name: String, val titleEn: String, val titleHe: String, val x0: Int, val w: Int,
           val onGround: String, val onGap: String, val wear: String)

/**
 * The world: zones standing side by side, left to right, on one grid.
 *
 * A zone file is plain text:
 *
 *     name: palace
 *     title: The palace|הארמון
 *     size: 120 36
 *     saul: bush boat       (his costume on the ground, and on gaps)
 *     wear: helmet          (what David wears, may be left out)
 *     grid:
 *     <36 rows of 120 characters: space scenery, '.' path, '~' gap>
 *     things:
 *     button red 46 7
 *     gate red 50 6 50 8
 *     ...
 *
 * Lines starting with '#' are comments (outside the grid). What the things
 * mean is in [JourneyGame].
 */
class JourneyMap(val w: Int, val h: Int, val tile: ByteArray, val zones: List<Zone>, val specs: List<Spec>) {

    fun inside(x: Int, y: Int): Boolean = x in 0 until w && y in 0 until h
    fun at(x: Int, y: Int): Byte = if (inside(x, y)) tile[y * w + x] else SOLID
    fun zoneAt(x: Int): Zone = zones.lastOrNull { x >= it.x0 } ?: zones[0]

    /** The picture of background slice [i] ([Scene.SLICE] columns), or null past the end. */
    fun sliceName(i: Int): String? {
        val x = i * Scene.SLICE
        if (x < 0 || x >= w) return null
        val z = zoneAt(x)
        return "${z.name}_${(x - z.x0) / Scene.SLICE}"
    }

    companion object {
        /** Tells one state of the zones' files from another. A run's log
         *  carries it: only on the same zones can it be played again. */
        fun sum(files: List<String>): String {
            var h = 7
            for (f in files) for (c in f) h = h * 31 + c.code
            return h.toUInt().toString(16)
        }

        fun load(files: List<String>): JourneyMap {
            class Raw(val name: String, val title: String, val w: Int, val h: Int,
                      val rows: List<String>, val things: List<String>, val saul: List<String>, val wear: String)
            val raws = files.map { text ->
                val lines = text.split('\n').map { it.trimEnd('\r') }
                var name = "?"
                var title = "|"
                var saul = listOf("plain", "-")
                var wear = ""
                var w = 0
                var h = 0
                val rows = ArrayList<String>()
                val things = ArrayList<String>()
                var i = 0
                while (i < lines.size) {
                    val line = lines[i++]
                    when {
                        line.startsWith("#") || line.isBlank() -> Unit
                        line.startsWith("name:") -> name = line.substring(5).trim()
                        line.startsWith("title:") -> title = line.substring(6).trim()
                        line.startsWith("saul:") -> saul = line.substring(5).trim().split(' ')
                        line.startsWith("wear:") -> wear = line.substring(5).trim()
                        line.startsWith("size:") -> {
                            val p = line.substring(5).trim().split(' ')
                            w = p[0].toInt(); h = p[1].toInt()
                        }
                        line.startsWith("grid:") -> repeat(h) { rows.add(lines[i++].padEnd(w)) }
                        line.startsWith("things:") -> Unit
                        else -> things.add(line.trim())
                    }
                }
                require(rows.size == h && rows.all { it.length == w }) { "bad grid in zone $name" }
                Raw(name, title, w, h, rows, things, saul, wear)
            }
            val h = raws[0].h
            require(raws.all { it.h == h }) { "zones differ in height" }
            require(raws.all { it.w % Scene.SLICE == 0 }) { "a zone is a whole number of slices wide" }
            val total = raws.sumOf { it.w }
            val tile = ByteArray(total * h)
            val zones = ArrayList<Zone>()
            val specs = ArrayList<Spec>()
            var x0 = 0
            for (r in raws) {
                val t = r.title.split('|')
                val z = Zone(r.name, t[0], t.getOrElse(1) { t[0] }, x0, r.w, r.saul[0], r.saul[1], r.wear)
                zones.add(z)
                for (y in 0 until h) for (x in 0 until r.w) {
                    tile[y * total + x0 + x] = when (r.rows[y][x]) {
                        '.' -> FLOOR
                        '~' -> GAP
                        else -> SOLID
                    }
                }
                for (line in r.things) {
                    val words = line.split(' ').filter { it.isNotEmpty() }
                    val opts = HashMap<String, String>()
                    val args = ArrayList<String>()
                    for (word in words.drop(1)) {
                        val eq = word.indexOf('=')
                        if (eq > 0) opts[word.substring(0, eq)] = word.substring(eq + 1) else args.add(word)
                    }
                    specs.add(Spec(words[0], args, opts, z))
                }
                x0 += r.w
            }
            return JourneyMap(total, h, tile, zones, specs)
        }
    }
}
