package net.wtpacs.viewershell

import android.os.Handler
import android.os.Looper
import androidx.webkit.WebMessageCompat
import androidx.webkit.WebMessagePortCompat
import kotlin.concurrent.thread

/**
 * One page session on the port a dial brought, its native part Rust's (Native), as client/transport/ts/app-session.ts
 * reads it: docs/native/evidence/shared-memory-one-copy.md §The link. `ring` 0 is the messages link.
 */
class Carrier(private val port: WebMessagePortCompat, url: String, server: String, cert: String, ring: Long, private val note: (String) -> Unit) {
    private val ui = Handler(Looper.getMainLooper())
    private val query = url.substringAfter('?', "").let { if (it.isEmpty()) "" else "?$it" }
    private val session = Native.dial(ring, server, cert, query)
    /** Guards `session` from use after `free`. */
    private val lock = Object()
    private var freed = false

    init {
        port.setWebMessageCallback(object : WebMessagePortCompat.WebMessageCallbackCompat() {
            override fun onMessage(p: WebMessagePortCompat, message: WebMessageCompat?) {
                val text = message?.data ?: return
                if (text.startsWith("{\"link\":\"close\"")) close()
                else if (!text.startsWith("{\"link\"")) live { Native.send(session, text) }
            }
        })
        thread(name = "carrier") {
            while (true) {
                val next = Native.next(session, 1000) ?: continue
                val message = if (next is ByteArray) WebMessageCompat(next) else WebMessageCompat(next as String)
                ui.post { port.postMessage(message) }
                if (next is String && next.startsWith("{\"link\":\"close\"")) {
                    note("carrier $next")
                    break
                }
            }
            synchronized(lock) { freed = true; Native.free(session) }
        }
    }

    private fun live(call: () -> Unit) = synchronized(lock) { if (!freed) call() }

    fun close() = live { Native.close(session) }

    companion object {
        /** The server on the host, through the emulator's network so a switch reaches it. */
        const val SERVER_HOST = "10.0.2.2"
        const val RING_BYTES = 16 shl 20
    }
}
