package net.wtpacs.viewershell

import androidx.webkit.WebMessageCompat
import androidx.webkit.WebMessagePortCompat
import java.util.concurrent.atomic.AtomicLong
import kotlin.concurrent.thread

/**
 * One page session on the port a dial brought, its native part Rust's (Native), as client/transport/ts/app-session.ts
 * reads it: docs/native/evidence/shared-memory-one-copy.md §The link. `ring` 0 is the messages link.
 */
class Carrier(private val port: WebMessagePortCompat, url: String, server: String, cert: String, ring: Long, dial: Int, private val note: (String) -> Unit) {
    private val query = url.substringAfter('?', "").let { if (it.isEmpty()) "" else "?$it" }
    private val session = Native.dial(ring, server, cert, query, dial)
    /** Guards `session` from use after `free`. */
    private val lock = Object()
    private var freed = false

    init {
        port.setWebMessageCallback(object : WebMessagePortCompat.WebMessageCallbackCompat() {
            override fun onMessage(p: WebMessagePortCompat, message: WebMessageCompat?) {
                // The page's word is untrusted: `data` throws on a buffer, docs/app/evidence/app-links-in-the-whole-app.md.
                if (message?.type != WebMessageCompat.TYPE_STRING) return
                val text = message.data ?: return
                if (text.startsWith("{\"link\":\"close\"")) close()
                else if (!text.startsWith("{\"link\"")) {
                    Stamps.put(Stamps.ASKED)
                    live { Native.send(session, text) }
                }
            }
        })
        thread(name = "carrier") {
            while (true) {
                val next = Native.next(session, 1000) ?: continue
                Stamps.put(Stamps.NEXT)
                if (holdFirstWakeMs > 0 && next == WAKE) Thread.sleep(holdFirstWakeMs).also { holdFirstWakeMs = 0 }
                val message = if (next is ByteArray) WebMessageCompat(next) else WebMessageCompat(next as String)
                // From this thread: the port takes any thread, docs/app/evidence/link-total-cost.md §Posting from the relay's thread.
                port.postMessage(message)
                Stamps.put(Stamps.POSTED)
                (if (next is ByteArray) arrays else texts).incrementAndGet()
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
        /** Before the page's own scripts: the shared memory and the port the app posts once the page has loaded. */
        const val PORT_SCRIPT = "{ let ring = null, journal = null; globalThis.viewerApp = new Promise((r) => addEventListener('message', (e) => {" +
            " if (globalThis.SharedArrayBuffer && e.data instanceof SharedArrayBuffer) { if (ring) journal = e.data; else ring = e.data; }" +
            " if (e.data === 'app-port') r({ port: e.ports[0], ring, journal }); })); }"
        const val WAKE = "{\"link\":\"wake\"}"
        /** A lab lever: the first wake held this long, so the page reads nothing meanwhile: docs/app/evidence/app-links-in-the-whole-app.md. */
        @Volatile var holdFirstWakeMs = 0L
        const val RING_BYTES = 16 shl 20
        /** Four words of header and 4095 records of four: client/transport/ts/app-session.ts's `Journal`. */
        const val JOURNAL_BYTES = 16 shl 12
        /** Messages posted to the page in this process, text and byte arrays: docs/native/evidence/ring-fewer-notices.md. */
        val texts = AtomicLong()
        val arrays = AtomicLong()
    }
}
