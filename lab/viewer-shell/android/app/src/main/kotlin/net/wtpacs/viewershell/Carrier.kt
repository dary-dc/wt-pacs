package net.wtpacs.viewershell

import android.os.Handler
import android.os.Looper
import androidx.webkit.SharedArrayBuffer
import androidx.webkit.WebMessageCompat
import androidx.webkit.WebMessagePortCompat
import androidx.webkit.WebViewFeature
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import okhttp3.WebSocket
import okhttp3.WebSocketListener
import okio.ByteString
import org.json.JSONObject
import java.nio.ByteBuffer
import java.util.concurrent.TimeUnit

/**
 * One page session on the port a dial brought, bridged to the relay (the native part's stand-in), as
 * client/transport/ts/app-session.ts reads it: docs/native/evidence/viewer-without-socket.md §The links.
 * `shared`: the relay's bytes go through one shared ring instead of ArrayBuffer messages.
 */
class Carrier(private val port: WebMessagePortCompat, url: String, private val shared: Boolean, private val note: (String) -> Unit) {
    private val ui = Handler(Looper.getMainLooper())
    private val lock = Object()
    private var ring: SharedArrayBuffer? = null
    private var view: ByteBuffer? = null
    private var written = 0L
    private var read = 0L
    @Volatile private var ended = false
    private lateinit var socket: WebSocket

    init {
        port.setWebMessageCallback(object : WebMessagePortCompat.WebMessageCallbackCompat() {
            override fun onMessage(p: WebMessagePortCompat, message: WebMessageCompat?) {
                val text = message?.data ?: return
                if (!text.startsWith("{\"link\"")) {
                    socket.send(text)
                    return
                }
                val m = JSONObject(text)
                when (m.getString("link")) {
                    "read" -> synchronized(lock) { read += m.getLong("n"); lock.notifyAll() }
                    "close" -> socket.close(1000, null)
                }
            }
        })
        val query = url.substringAfter('?', "").let { if (it.isEmpty()) "" else "?$it" }
        socket = client.newWebSocket(Request.Builder().url(RELAY + query).build(), Listener())
    }

    private fun post(message: WebMessageCompat) {
        ui.post { if (!ended || message.type == WebMessageCompat.TYPE_STRING) port.postMessage(message) }
    }

    private fun link(o: JSONObject) {
        post(WebMessageCompat(o.toString()))
    }

    private inner class Listener : WebSocketListener() {
        override fun onOpen(webSocket: WebSocket, response: Response) {
            if (shared) {
                if (!WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_SHARED_ARRAY_BUFFER)) {
                    note("shared memory not offered: WEB_MESSAGE_SHARED_ARRAY_BUFFER unsupported")
                    webSocket.close(1011, "shared memory not offered by this WebView")
                    return
                }
                ring = SharedArrayBuffer.allocate("carrier", RING_BYTES).also { view = it.mapAndCreateByteBuffer() }
                link(JSONObject().put("link", "ring"))
                post(WebMessageCompat(ring!!))
            }
            link(JSONObject().put("link", "open"))
        }

        override fun onMessage(webSocket: WebSocket, text: String) {
            post(WebMessageCompat(text))
        }

        override fun onMessage(webSocket: WebSocket, bytes: ByteString) {
            if (!shared) {
                post(WebMessageCompat(bytes.toByteArray()))
                return
            }
            if (view == null) return
            var i = 0
            while (i < bytes.size && !ended) {
                val n = minOf(RING_BYTES / 4, bytes.size - i)
                write(bytes, i, n)
                i += n
            }
        }

        override fun onClosing(webSocket: WebSocket, code: Int, reason: String) {
            webSocket.close(code, reason)
        }

        override fun onClosed(webSocket: WebSocket, code: Int, reason: String) {
            end(code, reason)
        }

        override fun onFailure(webSocket: WebSocket, t: Throwable, response: Response?) {
            end(1006, t.toString())
        }
    }

    /** Whole and contiguous: a part that does not fit before the ring's end starts the next lap. Blocks for credit. */
    private fun write(bytes: ByteString, from: Int, n: Int) {
        synchronized(lock) {
            var at = (written % RING_BYTES).toInt()
            val skip = if (at + n > RING_BYTES) RING_BYTES - at else 0
            while (written + skip + n - read > RING_BYTES && !ended) lock.wait(1000)
            if (ended) return
            written += skip
            read += skip
            at = (written % RING_BYTES).toInt()
            val out = view!!.duplicate()
            out.position(at)
            val src = bytes.asByteBuffer()
            src.position(from)
            src.limit(from + n)
            out.put(src)
            written += n
            link(JSONObject().put("link", "at").put("at", at).put("n", n))
        }
    }

    private fun end(code: Int, reason: String) {
        if (ended) return
        ended = true
        synchronized(lock) { lock.notifyAll() }
        note("carrier closed $code $reason")
        link(JSONObject().put("link", "close").put("code", code).put("reason", reason))
    }

    companion object {
        /** The relay on the host's loopback, through the emulator's network so a switch reaches it. */
        const val RELAY = "ws://10.0.2.2:47100/"
        const val RING_BYTES = 16 shl 20
        val client: OkHttpClient = OkHttpClient.Builder().readTimeout(0, TimeUnit.MILLISECONDS).build()
    }
}
