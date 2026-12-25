package net.wtpacs.viewershell

import android.net.Uri
import android.os.Handler
import android.os.HandlerThread
import android.os.Looper
import android.webkit.WebView
import androidx.webkit.JavaScriptReplyProxy
import androidx.webkit.WebMessageCompat
import androidx.webkit.WebMessagePortCompat
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import org.json.JSONArray
import org.json.JSONObject

/**
 * The `channels` visit: the app's messages to our worker by a port the page hands on, a port kept on its main thread and
 * the listener's reply: docs/app/evidence/port-to-worker.md. Made before the page loads, so the listener is injected.
 */
class Channels(private val webView: WebView, schedule: String, private val note: (String) -> Unit) {
    private val ui = Handler(Looper.getMainLooper())
    private val replies = Handler(HandlerThread("channels-replies").apply { start() }.looper)
    private val plan = JSONObject(schedule)
    private val blocks = plan.getJSONArray("blocks")
    private val sends = JSONArray()
    private val pings = JSONArray()
    private val pingSent = java.util.concurrent.ConcurrentHashMap<Int, Double>()
    private var proxy: JavaScriptReplyProxy? = null
    private lateinit var toMain: WebMessagePortCompat
    private lateinit var toWorker: WebMessagePortCompat
    private lateinit var sync: WebMessagePortCompat

    val offered = JSONObject().apply {
        for (f in listOf(WebViewFeature.WEB_MESSAGE_LISTENER, WebViewFeature.WEB_MESSAGE_ARRAY_BUFFER, WebViewFeature.CREATE_WEB_MESSAGE_CHANNEL, WebViewFeature.POST_WEB_MESSAGE)) {
            put(f, WebViewFeature.isFeatureSupported(f))
        }
    }

    init {
        WebViewCompat.addWebMessageListener(webView, "nativeListener", setOf(MainActivity.ORIGIN)) { _, _, _, _, reply -> proxy = reply }
    }

    fun start(done: (JSONObject) -> Unit) {
        val main = WebViewCompat.createWebMessageChannel(webView)
        val worker = WebViewCompat.createWebMessageChannel(webView)
        val clock = WebViewCompat.createWebMessageChannel(webView)
        toMain = main[0]
        toWorker = worker[0]
        sync = clock[0]
        sync.setWebMessageCallback(replies, object : WebMessagePortCompat.WebMessageCallbackCompat() {
            override fun onMessage(port: WebMessagePortCompat, message: WebMessageCompat?) {
                val now = millis()
                val (_, seq, tw) = (message?.data ?: return).split(" ")
                synchronized(pings) { pings.put(JSONArray().put(pingSent[seq.toInt()]).put(tw.toDouble()).put(now)) }
            }
        })
        WebViewCompat.postWebMessage(webView, WebMessageCompat("channels", arrayOf(main[1], worker[1], clock[1])), Uri.parse(MainActivity.ORIGIN))
        whenSet("__channelsReady") { ready ->
            note("ready")
            ping(0) { block(0) { ping(0) { collect(ready, done) } } }
        }
    }

    private fun millis() = System.nanoTime() / 1e6

    private fun ping(i: Int, next: () -> Unit) {
        if (i == plan.getInt("pings")) {
            ui.postDelayed(next, 200)
            return
        }
        val seq = pingSent.size
        pingSent[seq] = millis()
        sync.postMessage(WebMessageCompat("ping $seq"))
        ui.postDelayed({ ping(i + 1, next) }, 50)
    }

    private fun block(k: Int, next: () -> Unit) {
        if (k == blocks.length()) return next()
        val b = blocks.getJSONObject(k)
        webView.evaluateJavascript("setLoad('${b.getString("load")}')") { send(b, 0) { block(k + 1, next) } }
    }

    private fun send(b: JSONObject, seq: Int, next: () -> Unit) {
        if (seq == plan.getInt("messages")) {
            ui.postDelayed(next, plan.getLong("tailMs"))
            return
        }
        val bytes = message(b.getInt("block"), seq, b.getInt("bytes"))
        val sent = millis()
        when (b.getString("arm")) {
            "port-worker" -> toWorker.postMessage(WebMessageCompat(bytes))
            "port-main" -> toMain.postMessage(WebMessageCompat(bytes))
            "listener" -> proxy?.postMessage(bytes) ?: note("listener: no reply proxy")
        }
        sends.put(JSONArray().put(b.getInt("block")).put(seq).put(sent))
        ui.postDelayed({ send(b, seq + 1, next) }, plan.getLong("gapMs"))
    }

    private fun collect(ready: Any, done: (JSONObject) -> Unit) {
        webView.evaluateJavascript("setLoad('idle'); channelsCollect()", null)
        whenSet("__channels") { page ->
            done(JSONObject().put("system", "android").put("ready", ready).put("offered", offered).put("plan", plan)
                .put("sends", sends).put("pings", synchronized(pings) { JSONArray(pings.toString()) }).put("page", page))
        }
    }

    /** Polls `globalThis[name]`, a JSON string the page sets, every half second. */
    private fun whenSet(name: String, then: (Any) -> Unit) {
        webView.evaluateJavascript("globalThis.$name ?? null") { value ->
            val text = runCatching { JSONArray("[$value]").get(0) }.getOrNull()
            if (text is String) then(runCatching { JSONObject(text) }.getOrElse { text })
            else ui.postDelayed({ whenSet(name, then) }, 500)
        }
    }

    companion object {
        /** Block and sequence as little-endian u32, then byte i = (i + 7 block + 13 seq) mod 256: worker.js checks it. */
        fun message(block: Int, seq: Int, size: Int) = ByteArray(size) { i ->
            when {
                i < 4 -> (block ushr (8 * i)).toByte()
                i < 8 -> (seq ushr (8 * (i - 4))).toByte()
                else -> (i + 7 * block + 13 * seq).toByte()
            }
        }
    }
}
