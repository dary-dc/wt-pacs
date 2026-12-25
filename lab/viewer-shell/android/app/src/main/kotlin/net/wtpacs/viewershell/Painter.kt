package net.wtpacs.viewershell

import android.view.Surface

/** The native client's downloader, decode and painter: lab/app-painter/src/android.rs. Every call on the main thread. */
object Painter {
    init {
        System.loadLibrary("app_painter")
    }

    /** The painter's handle, or 0 with the reason in `error[0]`. */
    external fun open(surface: Surface, width: Int, height: Int, scale: Double, url: String, cert: String, metadata: String, error: Array<String?>): Long
    /** Null, or why the new surface cannot be painted on. */
    external fun attach(app: Long, surface: Surface, width: Int, height: Int): String?
    external fun detach(app: Long)
    external fun show(app: Long, index: Int): String
    external fun state(app: Long): String
    external fun save(app: Long, path: String): Boolean
}
