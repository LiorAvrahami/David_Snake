package com.davidsnake.game.journey.ui

import android.content.Context
import android.media.AudioAttributes
import android.media.SoundPool
import com.davidsnake.game.journey.Sounds
import java.io.File
import java.io.IOException
import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlin.concurrent.thread

/** Plays the journey's computed sounds ([Sounds]) through a SoundPool. They
 *  are computed on a thread of their own the first time and kept as files. */
class Speaker(context: Context) {
    private companion object {
        const val LOUD = 0.6f
        const val VERSION = 1            // a new number when Sounds changes
        /** Also kept an octave higher: SoundPool plays at most 2 times as fast. */
        val HIGH = setOf("pluck")
    }

    private val pool = SoundPool.Builder().setMaxStreams(14).setAudioAttributes(
        AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_GAME)
            .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build()
    ).build()
    private val ids = java.util.concurrent.ConcurrentHashMap<String, Int>()
    @Volatile private var closed = false
    var muted = false

    init {
        val dir = File(context.cacheDir, "journey_sounds_$VERSION")
        thread(name = "sounds", priority = Thread.MIN_PRIORITY) {
            try {
                dir.mkdirs()
                for (name in Sounds.NAMES) {
                    load(name, File(dir, "$name.wav")) { Sounds.samples(name) }
                    if (name in HIGH) load("$name^", File(dir, "${name}_high.wav")) {
                        val a = Sounds.samples(name)
                        FloatArray(a.size / 2) { (a[2 * it] + a[2 * it + 1]) / 2 }
                    }
                }
            } catch (e: IOException) {
                // no room for the files: a silent game
            }
        }
    }

    private fun load(key: String, file: File, samples: () -> FloatArray) {
        if (closed) return
        if (!file.exists()) {
            val part = File(file.path + ".part")
            part.writeBytes(wav(samples()))
            part.renameTo(file)
        }
        synchronized(pool) { if (!closed) ids[key] = pool.load(file.path, 1) }
    }

    /** 16 bit mono. */
    private fun wav(a: FloatArray): ByteArray {
        val b = ByteBuffer.allocate(44 + 2 * a.size).order(ByteOrder.LITTLE_ENDIAN)
        b.put("RIFF".toByteArray()).putInt(36 + 2 * a.size).put("WAVEfmt ".toByteArray()).putInt(16)
            .putShort(1).putShort(1).putInt(Sounds.RATE).putInt(2 * Sounds.RATE).putShort(2).putShort(16)
            .put("data".toByteArray()).putInt(2 * a.size)
        for (v in a) b.putShort((v * 32767).toInt().toShort())
        return b.array()
    }

    private class Due(val at: Double, val what: Sounds.Play)
    private val due = ArrayList<Due>()

    /** [now]: the frame's time, s. */
    fun hear(list: List<Sounds.Play>, now: Double) {
        if (muted) return
        for (p in list) if (p.volume > 0.01) due.add(Due(now + p.delay, p))
    }

    /** Plays what is due by [now]; once per frame. */
    fun frame(now: Double) {
        var i = 0
        while (i < due.size) {
            if (due[i].at > now) { i++; continue }
            play(due.removeAt(i).what)
        }
    }

    private fun play(p: Sounds.Play) {
        val high = p.rate > 2 && p.name in HIGH
        val id = ids[if (high) p.name + "^" else p.name] ?: return
        val v = (p.volume * LOUD).toFloat().coerceIn(0f, 1f)
        pool.play(id, v, v, 1, 0, (if (high) p.rate / 2 else p.rate).toFloat().coerceIn(0.5f, 2f))
    }

    fun hush() {
        due.clear()
        pool.autoPause()
    }

    fun close() {
        synchronized(pool) {
            closed = true
            pool.release()
        }
    }
}
