package net.wtpacs.transportchange

import android.content.Context
import android.net.http.ConnectionMigrationOptions
import android.net.http.HttpEngine
import android.net.http.HttpException
import android.net.http.UrlRequest
import android.net.http.UrlResponseInfo
import java.io.IOException
import java.nio.ByteBuffer
import java.util.concurrent.Executors
import java.util.concurrent.LinkedBlockingQueue
import java.util.concurrent.TimeUnit
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import okhttp3.WebSocket
import okhttp3.WebSocketListener
import okio.ByteString

/** One ask of what the fill still owes; returns when its answer ends, throws when it fails. */
interface Fill {
    fun attempt(env: Envelopes, rows: Rows, deadlineMs: Long)
}

const val CHUNK = 64 * 1024

class Failed(message: String) : IOException(message)

/** HttpEngine, HTTP/3 with the QUIC hint and the default-network migration given, or HTTP/2 with QUIC off. */
class EngineFill(context: Context, private val url: String, private val end: Long, quic: Pair<String, Int>?, migration: Int) : Fill {
    private val executor = Executors.newSingleThreadExecutor()
    private val engine: HttpEngine = HttpEngine.Builder(context).apply {
        setEnableHttp2(true)
        setEnableQuic(quic != null)
        if (quic != null) {
            addQuicHint(quic.first, quic.second, quic.second)
            setConnectionMigrationOptions(ConnectionMigrationOptions.Builder().setDefaultNetworkMigration(migration).build())
        }
    }.build()

    val version: String get() = HttpEngine.getVersionString()

    override fun attempt(env: Envelopes, rows: Rows, deadlineMs: Long) {
        val outcome = LinkedBlockingQueue<Result<Unit>>()
        val buffer = ByteBuffer.allocateDirect(CHUNK)
        val bytes = ByteArray(CHUNK)
        val callback = object : UrlRequest.Callback {
            override fun onRedirectReceived(r: UrlRequest, info: UrlResponseInfo, location: String) = r.cancel()
            override fun onResponseStarted(r: UrlRequest, info: UrlResponseInfo) {
                rows.row("response", note = "proto=${info.negotiatedProtocol} status=${info.httpStatusCode}")
                if (info.httpStatusCode != 206) return outcome.put(Result.failure(Failed("status ${info.httpStatusCode}")))
                r.read(buffer)
            }
            override fun onReadCompleted(r: UrlRequest, info: UrlResponseInfo, b: ByteBuffer) {
                b.flip()
                val n = b.remaining()
                b.get(bytes, 0, n)
                env.feed(bytes, 0, n)
                b.clear()
                r.read(b)
            }
            override fun onSucceeded(r: UrlRequest, info: UrlResponseInfo) { outcome.put(Result.success(Unit)) }
            override fun onFailed(r: UrlRequest, info: UrlResponseInfo?, e: HttpException) { outcome.put(Result.failure(e)) }
            override fun onCanceled(r: UrlRequest, info: UrlResponseInfo?) { outcome.put(Result.failure(Failed("canceled"))) }
        }
        val request = engine.newUrlRequestBuilder(url, executor, callback)
            .addHeader("Range", "bytes=${env.received}-${end - 1}")
            .build()
        rows.row("ask", note = "from=${env.received}")
        request.start()
        val result = outcome.poll(maxOf(1, deadlineMs - System.currentTimeMillis()), TimeUnit.MILLISECONDS)
        if (result == null) {
            request.cancel()
            throw Failed("visit limit")
        }
        result.getOrThrow()
    }
}

/** OkHttp over HTTP/2, its defaults kept. */
class OkHttpFill(private val client: OkHttpClient, private val url: String, private val end: Long) : Fill {
    override fun attempt(env: Envelopes, rows: Rows, deadlineMs: Long) {
        val request = Request.Builder().url(url).header("Range", "bytes=${env.received}-${end - 1}").build()
        rows.row("ask", note = "from=${env.received}")
        client.newCall(request).execute().use { response: Response ->
            rows.row("response", note = "proto=${response.protocol} status=${response.code}")
            if (response.code != 206) throw Failed("status ${response.code}")
            val source = response.body.byteStream()
            val bytes = ByteArray(CHUNK)
            while (!env.done) {
                val n = source.read(bytes)
                if (n < 0) break
                env.feed(bytes, 0, n)
            }
        }
    }
}

/** OkHttp's WebSocket on the WebSocket mapping (docs/WIRE.md): FoD as text, envelopes as binary. */
class WebSocketFill(private val client: OkHttpClient, private val url: String, private val last: Int) : Fill {
    override fun attempt(env: Envelopes, rows: Rows, deadlineMs: Long) {
        val from = env.whole
        env.rewindToFrame()
        val outcome = LinkedBlockingQueue<Result<Unit>>()
        val listener = object : WebSocketListener() {
            override fun onOpen(ws: WebSocket, response: Response) {
                rows.row("response", note = "proto=websocket status=${response.code}")
                ws.send("""{"op":"stream_frames","from":$from,"to":$last}""")
            }
            override fun onMessage(ws: WebSocket, bytes: ByteString) {
                val b = bytes.toByteArray()
                env.feed(b, 0, b.size)
                if (env.done) {
                    ws.close(1000, null)
                    outcome.put(Result.success(Unit))
                }
            }
            override fun onMessage(ws: WebSocket, text: String) = rows.row("refused", note = text)
            override fun onClosed(ws: WebSocket, code: Int, reason: String) { outcome.put(Result.failure(Failed("closed $code"))) }
            override fun onFailure(ws: WebSocket, t: Throwable, response: Response?) {
                outcome.put(Result.failure(if (t is IOException) t else IOException(t)))
            }
        }
        rows.row("ask", from, note = "from=$from")
        val ws = client.newWebSocket(Request.Builder().url(url).build(), listener)
        val result = outcome.poll(maxOf(1, deadlineMs - System.currentTimeMillis()), TimeUnit.MILLISECONDS)
        if (result == null) {
            ws.cancel()
            throw Failed("visit limit")
        }
        result.getOrThrow()
    }
}
