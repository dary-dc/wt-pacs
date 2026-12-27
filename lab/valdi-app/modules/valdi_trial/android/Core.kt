package com.wtpacs.valditrial

import android.view.Surface
import org.json.JSONObject

/** The Rust core, linked into libvaldi.so (valdi_trial's BUILD.bazel). */
object Core {
    external fun open(dir: String)
    external fun note(event: String, detail: String)
    external fun attach(surface: Surface, width: Int, height: Int)
    external fun resize(width: Int, height: Int)
    external fun show(slice: Int)
    external fun detach()

    fun note(event: String, vararg fields: Pair<String, Any>) {
        val detail = JSONObject()
        detail.put("on", Thread.currentThread().name)
        fields.forEach { (k, v) -> detail.put(k, v) }
        note(event, detail.toString())
    }
}
