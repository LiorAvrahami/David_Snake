// The few pieces of the Java library the shared game code uses, for the browser build.
@file:Suppress("unused")

package com.davidsnake.game

object Math {
    fun round(x: Float): Int = kotlin.math.floor(x + 0.5f).toInt()
    fun round(x: Double): Long = kotlin.math.floor(x + 0.5).toLong()
    fun toDegrees(r: Double): Double = r * 180.0 / kotlin.math.PI
    fun toRadians(d: Double): Double = d * kotlin.math.PI / 180.0
}

fun String.format(l: java.util.Locale, vararg a: Any?): String {
    var i = 0
    return Regex("%(?:\\.(\\d+))?([fds])").replace(this) { m ->
        val v = a[i++]
        if (m.groupValues[2] == "f") (v as Number).toDouble().asDynamic().toFixed(m.groupValues[1].toInt()) as String
        else v.toString()
    }
}
