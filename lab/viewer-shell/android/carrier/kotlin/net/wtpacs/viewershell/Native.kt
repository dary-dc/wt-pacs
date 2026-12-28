package net.wtpacs.viewershell

import java.nio.ByteBuffer

/** The shell's native part, lab/viewer-shell/android/carrier (libviewer_shell_carrier.so): its handles are Rust's. */
object Native {
    init {
        System.loadLibrary("viewer_shell_carrier")
    }

    /** `memory` and `journal` must stay referenced for the process's life: the ring is never freed, and Rust writes the mappings they name. */
    @JvmStatic external fun ringOpen(memory: ByteBuffer, journal: ByteBuffer?): Long
    /** Before a new page life is given the ring: the bytes its places dropped, or -1 while a session still holds it. */
    @JvmStatic external fun ringReset(ring: Long): Int
    @JvmStatic external fun giveBack(ring: Long, at: Int): Boolean
    /** JSON `{"written": bytes, "waits": n}`, or `null` for ring 0: carrier/src/android.rs. */
    @JvmStatic external fun ringCounts(ring: Long): String
    /** `ring` 0 is the messages link; `dial` the page's number for it, which the ring's journal records carry. */
    @JvmStatic external fun dial(ring: Long, server: String, cert: String, query: String, dial: Int): Long
    @JvmStatic external fun send(session: Long, text: String)
    /** A String, a ByteArray, or null after `waitMs`; the last is the link's close, then `free`. */
    @JvmStatic external fun next(session: Long, waitMs: Int): Any?
    @JvmStatic external fun close(session: Long)
    @JvmStatic external fun free(session: Long)
    @JvmStatic external fun micros(): Long
    /** JSON, `[[hop, micros, drops], …]`: carrier/src/stamps.rs. */
    @JvmStatic external fun stamps(): String
}
