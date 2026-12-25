package com.davidsnake.game.journey

/** What the player sees and hears about: the scene and the sounds read these. */
class Event(val kind: String, val x: Double, val y: Double, val tag: String = "", val n: Int = 0)

/** A named signal of one zone. It is on while all its [sources] are. Its
 *  colour is its name without the digits ("red2" is red). [done]: he has
 *  passed all that it opens, and its buttons need not run down any more. */
class Channel(val name: String) {
    val color: String = name.trimEnd { it.isDigit() }
    val sources = ArrayList<Source>()
    var done = false
    val on: Boolean get() = sources.isNotEmpty() && sources.all { it.on }
    val lit: Int get() = sources.count { it.on }
}

/** Something that drives a channel. [onAt]: when it last went on, or -1. */
interface Source { val on: Boolean; val onAt: Int }

/** Something that goes off again after [hold] ticks (0: never), if David has
 *  not passed what it opens by then. */
interface Timed : Source {
    override var on: Boolean
    override var onAt: Int
    val x: Int
    val y: Int
    val ch: Channel
    val hold: Int
    /** Its countdown is running. */
    val runs: Boolean get() = on && hold > 0 && !ch.done
}

/** A floor button: stepped on, it goes down, and comes up again when its time is over. */
class Button(override val x: Int, override val y: Int, override val ch: Channel, override val hold: Int) : Timed {
    override var on = false
    override var onAt = -1
}

/** A pressure plate: down only while something lies on it (David, a note
 *  of his tail, a sheep). */
class Plate(val x: Int, val y: Int, val ch: Channel) : Source {
    override var on = false
    override var onAt = -1
}

/** What a spear can hit: a gong, or a rope (cut for good), which hangs
 *  across, or up and down ([upright]). */
class Target(override val x: Int, override val y: Int, override val ch: Channel, val rope: Boolean, val upright: Boolean, override val hold: Int) : Timed {
    override var on = false
    override var onAt = -1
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
 *  any size that falls. */
class Gate(val x0: Int, val y0: Int, val x1: Int, val y1: Int, val ch: Channel?, val need: Int, val vertical: Boolean,
           val not: Boolean = false, val wall: Boolean = false) {
    var open = if (not) 1.0 else 0.0
    var latched = false
    var target = not
    var filled = 0
    /** ticks since the last socket filled or emptied (for the glow) */
    var filledAt = -1
    fun has(x: Int, y: Int) = x in x0..x1 && y in y0..y1
    val passable: Boolean get() = target && open > 0.35
}

/** A bridge over a gap: grows cell by cell in direction [dir] while its
 *  channel is on, and folds back when it goes off. Once David has set foot
 *  on it, it stays ([latched]). */
class Bridge(val x0: Int, val y0: Int, val x1: Int, val y1: Int, val dir: Int, val ch: Channel) {
    val len: Int = if (dx(dir) != 0) x1 - x0 + 1 else y1 - y0 + 1
    /** how many rows are out, 0..len */
    var out = 0.0
    var latched = false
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

/** A sheep: David pushes it one cell at a time. It walks home when it is
 *  left alone away from a plate. ([plateX], [plateY]): the plate it is there
 *  for, or -1. */
class Sheep(val homeX: Int, val homeY: Int, val plateX: Int = -1, val plateY: Int = -1) {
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
    val restless: Boolean get() = alone > RESTLESS

    companion object { const val RESTLESS = 700 }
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

/** Jonathan. He copies David's steps, one beat later, as long as David is in
 *  his [room]; with [mirror] left and right are swapped. */
class Twin(val homeX: Int, val homeY: Int, val homeDir: Int, val mirror: Boolean) {
    var x = homeX
    var y = homeY
    var px = homeX          // where he comes from
    var py = homeY
    var hop = 0             // ticks left of the step
    var dir = homeDir
    var noAt = -9999        // when a wall last held him
    var room: Room? = null
    fun way(d: Int): Int = if (mirror && dx(d) != 0) (d + 2) % 4 else d

    companion object { const val HOP = 30 }
}

/** "Sun, stand still over Gibeon": stepped on, all clocks, Saul and his
 *  spears stand still for [hold] ticks. */
class Sun(val x: Int, val y: Int, val hold: Int) { var onAt = -9999 }

/** Jericho: on for good once David has walked [need] times around the block. */
class Laps(val x0: Int, val y0: Int, val x1: Int, val y1: Int, val ch: Channel, val need: Int) : Source {
    override var on = false
    override var onAt = -1
    /** how far he has come around, in turns (either way round) */
    var turns = 0.0
    var done = 0
    val x: Double get() = (x0 + x1) / 2.0
    val y: Double get() = (y0 + y1) / 2.0
}

class Portal(val x: Int, val y: Int, val color: String) { lateinit var other: Portal }

/** The sea path: parts when its channel goes on, and closes again from its
 *  start. [k] of a cell is its distance along the path. */
class SeaPath(val ch: Channel, val holdTicks: Int, val closeTicks: Int) {
    val cells = ArrayList<Int>()     // cell indices, by k
    val k = HashMap<Int, Int>()      // cell index -> k
    var len = 0
    var t = -1                       // ticks since it parted, -1 closed
    /** cells with k below this are under water again */
    fun closedTo(): Double = if (t < 0) 1e9 else (t - holdTicks) / closeTicks.toDouble()
    fun openTo(): Double = if (t < 0) -1.0 else t / 12.0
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
}

class StuckSpear(val x: Int, val y: Int, val d: Int, val at: Int)

/** Saul on a wall-walk: he keeps to his track (x0..x1, y0..y1, one cell
 *  wide), follows David along it and throws in direction [dir] whenever
 *  David stands in his line inside the arena. */
class Tower(val x0: Int, val y0: Int, val x1: Int, val y1: Int, val dir: Int,
            val ax0: Int, val ay0: Int, val ax1: Int, val ay1: Int) {
    var pos = 0.0           // along the track, from its first cell
    var saul: Saul? = null
    var wait = 0
    /** ticks he has been ready to throw, but off the screen */
    var unseen = 0
    val along: Int = if (dx(dir) != 0) y1 - y0 else x1 - x0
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
