package com.davidsnake.game.journey

import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.max
import kotlin.math.sin

/** What the player sees and hears about: the scene and the sounds read these. */
class Event(val kind: String, val x: Double, val y: Double, val tag: String = "", val n: Int = 0)

/** A named signal of one zone. It is on while all its [sources] are. Its
 *  colour is its name without the digits ("red2" is red). "red1+red2" is on
 *  while both of them are. [done]: he has passed all that its buttons open,
 *  and they need not run down any more. */
class Channel(val name: String) {
    val color: String = name.substringBefore('+').trimEnd { it.isDigit() }
    val sources = ArrayList<Source>()
    /** What it takes, each shown as a gem: one of the sources of every group has to be on. (The usual: every source is a
     *  group of its own. "any" in the zone file: all of one colour are.) */
    var groups: List<Gem> = emptyList()
    val done: Boolean get() = sources.any { it is Timed } && sources.all { it !is Timed || it.done }
    val on: Boolean get() = if (groups.isEmpty()) sources.isNotEmpty() && sources.all { it.on } else groups.all { it.on }
    val lit: Int get() = sources.count { it.on }
}

/** One of the things that a gate needs: any of [of] does it. */
class Gem(val color: String, val of: List<Source>) { val on: Boolean get() = of.any { it.on } }

/** Something that drives a channel. [onAt]: when it last went on, or -1. */
interface Source { val on: Boolean; val onAt: Int }

/** A thing on the ground that takes a cell, or some side by side: from ([x], [y]) to ([x1], [y1]). */
interface Placed {
    val x: Int
    val y: Int
    val x1: Int
    val y1: Int
    fun has(cx: Int, cy: Int): Boolean = cx in x..x1 && cy in y..y1
    val midX: Double get() = (x + x1) / 2.0
    val midY: Double get() = (y + y1) / 2.0
}

/** Something that goes off again after [hold] ticks (0: never), if David has
 *  not passed what it opens by then. */
interface Timed : Source, Placed {
    override var on: Boolean
    override var onAt: Int
    val ch: Channel
    val hold: Int
    /** He has passed all that it helps to open. */
    var done: Boolean
    /** Its countdown is running. */
    val runs: Boolean get() = on && hold > 0 && !done
}

/** A floor button: stepped on, it goes down, and comes up again when its time is over. */
class Button(override val x: Int, override val y: Int, override val ch: Channel, override val hold: Int,
             override val x1: Int = x, override val y1: Int = y) : Timed {
    override var on = false
    override var onAt = -1
    override var done = false
}

/** A pressure plate: down only while something lies on it (David, a note
 *  of his tail, a sheep). */
class Plate(override val x: Int, override val y: Int, val ch: Channel, override val x1: Int = x, override val y1: Int = y) : Source, Placed {
    override var on = false
    override var onAt = -1
}

/** What a spear or a stone can hit: a gong, or a rope (cut for good), which
 *  hangs across, or up and down ([upright]). */
class Target(override val x: Int, override val y: Int, override val ch: Channel, val rope: Boolean, val upright: Boolean, override val hold: Int,
             override val x1: Int = x, override val y1: Int = y) : Timed {
    /** A hit does something: it is silent, or its time begins anew. */
    val rings: Boolean get() = !on || hold > 0 && !done
    override var on = false
    override var onAt = -1
    override var done = false
}

/** A star: lit when David passes, it fades after a while unless the whole
 *  group is lit. */
class Star(val x: Int, val y: Int, val ch: Channel, val index: Int) : Source {
    override var on = false
    override var onAt = -1
}

/** A gate across the path: [open] slides 0..1. With [need] > 0 it has that
 *  many sockets, one for every harp David has picked up, and opens for good
 *  when they are all full; else it follows its channel, until David has
 *  walked through it: then it stays open ([latched]). [not]: the other way
 *  round, it is open but while its channel is on. [wall]: a piece of wall of
 *  any size that falls. [bare]: it is not drawn, for the scenery shows
 *  something else there. */
class Gate(val x0: Int, val y0: Int, val x1: Int, val y1: Int, val ch: Channel?, val need: Int, val vertical: Boolean,
           val not: Boolean = false, val wall: Boolean = false, val bare: Boolean = false) {
    var open = if (not) 1.0 else 0.0
    var latched = false
    var target = not
    /** when David walked through and it stayed open for good, or -1 */
    var keptAt = -1
    var filled = 0
    /** ticks since the last socket filled or emptied (for the glow) */
    var filledAt = -1
    fun has(x: Int, y: Int) = x in x0..x1 && y in y0..y1
    val passable: Boolean get() = target && open > 0.35
}

/** A bridge over a gap: grows cell by cell in direction [dir] while its
 *  channel is on, and folds back when it goes off. Once David has set foot
 *  on it, it stays ([latched]). [bare]: no planks are drawn, for the scenery
 *  shows something else there (a giant who has fallen over the valley). */
class Bridge(val x0: Int, val y0: Int, val x1: Int, val y1: Int, val dir: Int, val ch: Channel, val bare: Boolean = false) {
    val len: Int = if (dx(dir) != 0) x1 - x0 + 1 else y1 - y0 + 1
    /** how many rows are out, 0..len */
    var out = 0.0
    var latched = false
    /** when David set foot on it and it stayed for good, or -1 */
    var keptAt = -1
    fun has(x: Int, y: Int) = x in x0..x1 && y in y0..y1
    /** Row of a cell, counted from the side the bridge grows from. */
    fun row(x: Int, y: Int): Int = when (dir) {
        RIGHT -> x - x0
        LEFT -> x1 - x
        DOWN -> y - y0
        else -> y1 - y
    }
    fun passable(x: Int, y: Int) = out >= row(x, y) + 0.7
}

/** A sheep: David pushes it one cell at a time. When it is left alone it
 *  waits for its [patience], then it walks home, a cell every [TROT]; on a
 *  plate it stays. */
class Sheep(val homeX: Int, val homeY: Int, val patience: Int = PATIENCE) {
    var x = homeX
    var y = homeY
    var px = homeX          // where it hops from
    var py = homeY
    var hop = 0             // ticks left of the hop
    var face = DOWN
    var alone = 0           // ticks since David was near
    var bleatAt = -9999
    var noAt = -9999        // when it was last pushed where it can't go
    /** It is about to walk home. */
    val restless: Boolean get() = alone > patience - BLEAT

    companion object { const val PATIENCE = 900; const val BLEAT = 200; const val TROT = 108 }
}

/** A harp on the path: one note. Once taken it never comes back. */
class Harp(val x: Int, val y: Int, val loose: Boolean = false) {
    var taken = false
    var takenAt = 0
}

/** The classic board's harps: one at a time at a random free cell, until
 *  the gate with the sockets opens. */
class HarpRoom(val x0: Int, val y0: Int, val x1: Int, val y1: Int)

/** A checkpoint: there is one in every world, near its beginning. */
class Lamp(val x: Int, val y: Int, val dir: Int, val order: Int) { var lit = false; var litAt = -1 }

/** A riddle: all that is in x0..x1, y0..y1 belongs to it. He comes in at
 *  ([px], [py]) in direction [dir]: there the game waits when he sees it for
 *  the first time, there the sea washes him ashore, and there he gets up
 *  again if the player wants it so. ([ex], [ey]): where it is done. */
class Room(val name: String, val x0: Int, val y0: Int, val x1: Int, val y1: Int, val px: Int, val py: Int, val dir: Int,
           val ex: Int, val ey: Int, val order: Int) {
    var seen = false
    fun has(x: Int, y: Int) = x in x0..x1 && y in y0..y1
    /** Not in the passage that he comes in by, nor behind it. */
    private fun within(x: Int, y: Int) = has(x, y) && (x - px) * dx(dir) + (y - py) * dy(dir) >= 0
    private fun behind(x: Int, y: Int) = (x - px) * dx(dir) + (y - py) * dy(dir) < 0
    /** Jonathan sees David's step in direction [d] to (x, y): he makes it too. (The step into the room is none: they begin
     *  together.) */
    fun copies(x: Int, y: Int, d: Int) = within(x, y) && within(x - dx(d), y - dy(d))
    /** With this step David goes back out of the door: then Jonathan goes to his place, or David could shift him by taking
     *  some of his steps out there, where he isn't seen. */
    fun leaves(x: Int, y: Int, d: Int) = behind(x, y) && within(x - dx(d), y - dy(d)) &&
        abs(x - px) + abs(y - py) < abs(x - ex) + abs(y - ey)                    // (the way out may lie on the same side)
    fun enters(x: Int, y: Int, d: Int) = within(x, y) && !within(x - dx(d), y - dy(d))
}

/** One place of the view: its left and top edge, and the cells ([areas], as
 *  x0, y0, x1, y1) from which the world is seen like this. */
class View(val left: Double, val top: Double, val areas: List<IntArray>) {
    fun has(x: Int, y: Int) = areas.any { x in it[0]..it[2] && y in it[1]..it[3] }
}

/** A sling with a stone in it: whoever runs over it sends the stone off the
 *  way he is going. Some time later there is a new one. */
class Sling(val x: Int, val y: Int) {
    var usedAt = -9999
    /** ticks until there is a stone again */
    var empty = 0
}

/** A stone on its way: from cell ([x], [y]) to the next one in direction
 *  [d]; [k]: ticks into this step. */
class Stone(var x: Int, var y: Int, val d: Int) {
    var k = 0
    var done = false
}

/** Jonathan (or who else is seen there: [skin]). He makes David's steps with him, as long as David is in
 *  his [room]; with [mirror] left and right are swapped. With a [shield] (so many cells to
 *  either side of him; -1: none) stones end at him, until the giant behind him has fallen: then he is [gone].
 *  He is in cell ([x], [y]): a step counts when David has finished it. */
class Twin(val homeX: Int, val homeY: Int, val homeDir: Int, val mirror: Boolean, val skin: String = "jonathan", val shield: Int = -1) {
    var x = homeX
    var y = homeY
    var dir = homeDir
    var gone = false

    // where he is seen, now and a tick ago: on his way to the next cell while David is
    var seenX = homeX.toDouble(); private set
    var seenY = homeY.toDouble(); private set
    var wasX = seenX; private set
    var wasY = seenY; private set
    /** How far he has come with the step, 0..1. */
    var step = 0.0; private set
    private var toX = seenX; private var toY = seenY
    private var offX = 0.0; private var offY = 0.0

    /** David is [k] of the way to the next cell, and he goes along in direction [d]: over there it is [open], or he only leans against a wall. */
    fun glide(d: Int, k: Double, open: Boolean) {
        val far = if (open) k else 0.24 * sin(k * PI)
        val nx = x + dx(d) * far; val ny = y + dy(d) * far
        // a step taken back, or a gate that shuts before him: he does not jump
        if (abs(nx - toX) + abs(ny - toY) > 0.1) { offX += toX - nx; offY += toY - ny }
        toX = nx; toY = ny
        offX *= 0.89; offY *= 0.89
        wasX = seenX; wasY = seenY
        seenX = nx + offX; seenY = ny + offY
        step = if (open) k else 0.0
    }

    /** At once where he belongs. */
    fun stand() { toX = x.toDouble(); toY = y.toDouble(); offX = 0.0; offY = 0.0; seenX = toX; seenY = toY; wasX = toX; wasY = toY; step = 0.0 }

    /** David's reflection, seen in a hand mirror: it stands level with him, in whichever row he comes in. */
    val glass: Boolean get() = mirror && skin == "jonathan"
    /** Where he stands when David comes into the room at ([ox], [oy]). */
    fun startX(ox: Int): Int = homeX - (room?.takeIf { glass && dy(it.dir) != 0 }?.let { ox - it.px } ?: 0)
    fun startY(oy: Int): Int = homeY + (room?.takeIf { glass && dx(it.dir) != 0 }?.let { oy - it.py } ?: 0)
    /** What flies in direction [d] and comes to cell (x, y) hits his shield. */
    fun covers(cx: Int, cy: Int, d: Int): Boolean = shield >= 0 && !gone && if (dx(d) != 0) cx == x && cy in y - shield..y + shield else cy == y && cx in x - shield..x + shield
    /** when his shield last caught something */
    var clangAt = -9999
    var room: Room? = null
    fun way(d: Int): Int = if (mirror && dx(d) != 0) (d + 2) % 4 else d
}

/** "Sun, stand still over Gibeon": stepped on, all clocks, Saul and his
 *  spears stand still for [hold] ticks. */
class Sun(override val x: Int, override val y: Int, val hold: Int, override val x1: Int = x, override val y1: Int = y) : Placed { var onAt = -9999 }

/** Jericho: on for good once David has walked [need] times around the block. With a [line] (the left edge of that column, from the block up to the
 *  wall above it, or below it if not [above]) a round is done when he crosses that line as he did the last time. */
class Laps(val x0: Int, val y0: Int, val x1: Int, val y1: Int, val ch: Channel, val need: Int, val line: Int = -1, val above: Boolean = true) : Source {
    override var on = false
    override var onAt = -1
    /** how far he has come around, in turns (either way round) */
    var turns = 0.0
    var done = 0
    /** The way round in which he crossed the line last: 1 clockwise, -1 the other way, 0: not yet known. Whoever comes in left of it is taken to have just crossed it to the left. */
    var last = 0
    /** Does a step from (ax, ay) to (bx, by) cross the line: 1 clockwise, -1 the other way, 0 no. */
    fun crosses(ax: Int, ay: Int, bx: Int, by: Int): Int =
        if (line < 0 || ay != by || maxOf(ax, bx) != line || minOf(ax, bx) != line - 1 || (if (above) by >= y0 else by <= y1)) 0 else if ((bx > ax) == above) 1 else -1
    /** What [last] is for somebody who comes in at (cx, cy): the line lies before him one way round or the other. */
    fun before(cx: Int, cy: Int): Int {
        val at = kotlin.math.atan2(if (above) y0 - 1 - y else y1 + 1 - y, line - 0.5 - x)
        var a = kotlin.math.atan2(cy - y, cx - x) - at
        if (a > PI) a -= 2 * PI
        if (a < -PI) a += 2 * PI
        return if (a < 0) -1 else 1
    }
    val x: Double get() = (x0 + x1) / 2.0
    val y: Double get() = (y0 + y1) / 2.0
}

class Portal(val x: Int, val y: Int, val color: String) { lateinit var other: Portal }

/** The sea path: parts when its channel goes on, and closes again from its
 *  start. [k] of a cell is its distance along the path. */
class SeaPath(val ch: Channel, val holdTicks: Int, val closeTicks: Int) {
    /** how long it stays parted: as the zone has it, or as the player wants it */
    var hold = holdTicks
    val cells = ArrayList<Int>()     // cell indices, by k
    val k = HashMap<Int, Int>()      // cell index -> k
    var len = 0
    var t = -1                       // ticks since it parted, -1 closed
    /** cells with k below this are under water again */
    fun closedTo(): Double = if (t < 0) 1e9 else (t - hold) / closeTicks.toDouble()
    fun openTo(): Double = if (t < 0) -1.0 else t / 12.0
    /** Its button is trodden on once more: its time runs anew, as if it had just finished parting. */
    fun again(): Boolean { val whole = len * 12; if (t <= whole) return false; t = whole; return true }
    /** What is left of the time until the water comes back, 1..0. */
    fun left(): Double = if (t < 0) 0.0 else max(0.0, 1 - t / hold.toDouble())
    fun dry(cell: Int): Boolean {
        val i = k[cell] ?: return false
        return t >= 0 && i <= openTo() && i >= closedTo()
    }
}

/** A straight line a spear takes: from Saul's cell ([sx], [sy]), outside the
 *  path, in direction [d]; it ends [len] cells on (stuck there, or lost in
 *  the water when [splash]). */
class Lane(val sx: Int, val sy: Int, val d: Int, val len: Int, val splash: Boolean, val target: Target?, val targetAt: Int)

class Saul(val lane: Lane, var born: Int, val aim: Int, val tower: Tower?) {
    var gone = false
    var thrown = false
    /** when a stone hit him, or -1 */
    var hitAt = -1
}

class Spear(val lane: Lane, var born: Int) {
    var done = false
    /** it has passed what hangs in its line */
    var struck = false
}

class StuckSpear(val x: Int, val y: Int, val d: Int, val at: Int)

/** Saul on a wall-walk: he keeps to his track (x0..x1, y0..y1, one cell
 *  wide), follows David along it and throws in direction [dir] whenever
 *  David stands in his line inside the arena. With a channel ([ch]) it is
 *  Goliath ([skin]): he reels when a stone hits him, and the last of [hits]
 *  fells him for good: that turns it on. Where his rhythm is part of a riddle
 *  he is [calm]: he throws as at the start, however far David has come. */
class Tower(val x0: Int, val y0: Int, val x1: Int, val y1: Int, val dir: Int,
            val ax0: Int, val ay0: Int, val ax1: Int, val ay1: Int, val ch: Channel? = null, val skin: String = "", val hits: Int = 1, val calm: Boolean = false) : Source {
    override var on = false
    override var onAt = -1
    /** how many stones have hit the giant, and when the last one did */
    var hit = 0
    var hitAt = -9999
    val reels: Boolean get() = !on && hit > 0
    var saul: Saul? = null
    var wait = 0
    /** ticks he has been ready to throw, but off the screen */
    var unseen = 0
    /** A stone has hit him: until then he lies there, and things fly over him. */
    var downUntil = -1

    companion object { const val DOWN = 540; const val REEL = 150 }
    val along: Int = if (dx(dir) != 0) y1 - y0 else x1 - x0
    var pos = along / 2.0   // along the track, from its first cell
    val px: Double get() = if (dx(dir) != 0) x0.toDouble() else x0 + pos
    val py: Double get() = if (dx(dir) != 0) y0 + pos else y0.toDouble()
}

/** Where Saul attacks: [rate] times as often as usual at this point of the
 *  journey (0: never). The last region that holds David counts. How hard he
 *  is depends only on how far David has come ([JourneyGame.far]). [along]:
 *  the share of throws along his way rather than across it, or -1. */
class Attack(val x0: Int, val y0: Int, val x1: Int, val y1: Int, val rate: Double, val along: Double) {
    fun has(x: Int, y: Int) = x in x0..x1 && y in y0..y1
}

/** A rectangle of cells: a dark place, where only a circle around David is
 *  lit, or a stretch with its own costume for Saul over the gaps ([what]). */
class Region(val x0: Int, val y0: Int, val x1: Int, val y1: Int, val what: String = "") {
    fun has(x: Double, y: Double) = x >= x0 - 0.5 && x <= x1 + 0.5 && y >= y0 - 0.5 && y <= y1 + 0.5
}
