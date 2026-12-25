package net.wtpacs.transportchange

import android.os.SystemClock
import android.util.Log

/** The switch-client's row shape on logcat, `t_us event frame bytes note`, `t_us` from the visit's start. */
class Rows {
    private val start = SystemClock.elapsedRealtimeNanos()

    fun row(event: String, frame: Int? = null, bytes: Long? = null, note: String = "") {
        val us = (SystemClock.elapsedRealtimeNanos() - start) / 1000
        Log.i(TAG, "$us\t$event\t${frame ?: ""}\t${bytes ?: ""}\t$note")
    }

    companion object {
        const val TAG = "ntc"
    }
}
