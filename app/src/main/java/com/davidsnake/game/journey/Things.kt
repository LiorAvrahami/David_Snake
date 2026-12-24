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

/** A star: lit when David passes, it fades after [HOLD] ticks unless the
 *  whole group is lit. */
class Star(val x: Int, val y: Int, val ch: Channel, val index: Int) : Source {
    override var on = false
    override var onAt = -1
}

/** A gate across the path: [open] slides 0..1. With [need] > 0 it has that
 *  many sockets, which fill with the notes David carries, and opens for
 *  good when they are all full; else it follows its channel, until David
 *  has walked through it: then it stays open ([latched]). */
class Gate(val x0: Int, val y0: Int, val x1: Int, val y1: Int, val ch: Channel?, val need: Int, val vertical: Boolean) {
    var open = 0.0
    var latched = false
    var target = false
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

/** A harp on the path. [regrow]: comes back some seconds after it was taken. */
class Harp(val x: Int, val y: Int, val regrow: Boolean) {
    var taken = false
    var takenAt = 0
    var bornAt = 0
}

/** The classic board's harps: one at a time at a random free cell, until
 *  the gate with the sockets opens. */
class HarpRoom(val x0: Int, val y0: Int, val x1: Int, val y1: Int)

/** A checkpoint. A [post] is a lamp only when the player wants many of them
 *  ([Settings]); it always marks where the sea washes him ashore, and where a
 *  run of the checks can begin. */
class Lamp(val x: Int, val y: Int, val dir: Int, val order: Int, val post: Boolean) { var lit = false; var litAt = -1 }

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

class Saul(val lane: Lane, val born: Int, val aim: Int, val tower: Tower?) {
    var gone = false
    var thrown = false
}

class Spear(val lane: Lane, val born: Int) {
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

/** Where and how Saul attacks. The last region that holds David counts. */
class Attack(val x0: Int, val y0: Int, val x1: Int, val y1: Int,
             /** seconds between attacks (0: none here) */ val every: Double,
             /** Sauls at once */ val max: Int,
             /** thrown together */ val burst: Int,
             /** cells ahead of David aimed at, from..to */ val lead0: Int, val lead1: Int,
             /** share of throws along his way rather than across it */ val along: Double,
             /** first attack no sooner than this many seconds after he enters */ val first: Double) {
    fun has(x: Int, y: Int) = x in x0..x1 && y in y0..y1
}

/** A part of the world with a fixed camera focus (cells). */
class Frame(val x0: Int, val y0: Int, val x1: Int, val y1: Int, val fx: Double, val fy: Double) {
    fun has(x: Int, y: Int) = x in x0..x1 && y in y0..y1
}

/** A rectangle of cells: a dark place, where only a circle around David is
 *  lit, or a stretch with its own costume for Saul over the gaps ([what]). */
class Region(val x0: Int, val y0: Int, val x1: Int, val y1: Int, val what: String = "") {
    fun has(x: Double, y: Double) = x >= x0 - 0.5 && x <= x1 + 0.5 && y >= y0 - 0.5 && y <= y1 + 0.5
}
