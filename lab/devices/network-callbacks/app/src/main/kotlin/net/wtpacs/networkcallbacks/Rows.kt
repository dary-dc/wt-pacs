package net.wtpacs.networkcallbacks

import android.os.SystemClock
import android.util.Log
import org.json.JSONObject

const val TAG = "NetworkCallbacks"

/** One logcat line per event, both clocks read before `fields` runs: lab/devices/callback_times.py reads them. */
fun row(event: String, fields: () -> Map<String, Any?> = { emptyMap() }) {
    val wallMs = System.currentTimeMillis()
    val bootNs = SystemClock.elapsedRealtimeNanos()
    val o = JSONObject().put("event", event).put("wall_ms", wallMs).put("boot_ns", bootNs)
    fields().forEach { (k, v) -> o.put(k, v) }
    Log.i(TAG, o.toString())
}
