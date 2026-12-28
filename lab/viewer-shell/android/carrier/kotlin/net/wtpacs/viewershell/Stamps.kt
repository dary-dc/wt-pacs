package net.wtpacs.viewershell

import org.json.JSONArray
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicLongArray

/** The shell's hops of an asked frame, on Native's clock: carrier/src/stamps.rs, docs/native/evidence/carrier-ask-wait.md. */
object Stamps {
    const val ASKED = 1
    const val NEXT = 7
    const val POSTED = 8
    private const val KEPT = 4096
    private val kept = AtomicLongArray(KEPT)
    private val count = AtomicInteger()
    /** Microseconds: the epoch's less the monotonic clock's, read once. */
    private val offset = Native.micros() - System.nanoTime() / 1000

    fun put(hop: Int) = kept.set(count.getAndIncrement() % KEPT, (hop.toLong() shl 56) or (offset + System.nanoTime() / 1000))

    /** The shell's latest and Native's, each `[hop, micros]`. */
    fun latest(): JSONArray {
        val all = JSONArray(Native.stamps())
        val n = count.get()
        for (i in maxOf(0, n - KEPT) until n) kept.get(i % KEPT).let { all.put(JSONArray().put(it ushr 56).put(it and (1L shl 56) - 1)) }
        return all
    }
}
