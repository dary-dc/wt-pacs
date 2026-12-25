package net.wtpacs.appshellprobe

import android.app.Activity
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.HandlerThread
import android.os.Looper
import android.os.Process
import android.util.Log
import android.security.NetworkSecurityPolicy
import android.webkit.JavascriptInterface
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import androidx.webkit.JavaScriptReplyProxy
import androidx.webkit.Profile
import androidx.webkit.SharedArrayBuffer
import androidx.webkit.WebMessageCompat
import androidx.webkit.WebMessagePortCompat
import androidx.webkit.WebViewAssetLoader
import androidx.webkit.WebViewClientCompat
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayInputStream
import java.io.File
import java.io.IOException
import java.io.OutputStream
import java.io.PipedInputStream
import java.io.PipedOutputStream
import java.time.Instant
import kotlin.concurrent.thread

class MainActivity : Activity() {
    private val stamps = Stamps()
    private val echo = EchoServer(stamps)
    private val portThread = HandlerThread("message-port").apply { start() }
    private val source = Handler(HandlerThread("source").apply { start() }.looper)
    private val ui = Handler(Looper.getMainLooper())
    private lateinit var webView: WebView
    private val facts = JSONObject()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        intent.data?.let { openCell(it.toString(), intent.getStringExtra(QUIC_ORIGIN)); return }
        val url = EditText(this).apply { hint = "https://… the probe page served by serve.py"; setSingleLine() }
        fun button(label: String, start: () -> Unit) = Button(this).apply { text = label; setOnClickListener { start() } }
        setContentView(LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            addView(button("App page, the client's headers") { open("$APP_ORIGIN/coop/index.html", "app-coop") })
            addView(button("App page, + Document-Isolation-Policy") { open("$APP_ORIGIN/dip/index.html", "app-dip") })
            addView(button("App page, + Document-Isolation-Policy, empty allowlist") {
                open("$APP_ORIGIN/dip/index.html", "app-dip-empty-allowlist", allowlisted = false)
            })
            addView(button("Local links, timed (about 25 min)") { open("$APP_ORIGIN/dip/links.html", "links") })
            addView(url)
            addView(button("Page from this URL") { open(url.text.toString().trim(), "url") })
        })
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        intent.data?.let { if (::webView.isInitialized) webView.loadUrl(it.toString()) else openCell(it.toString(), null) }
    }

    /** A plain WebView at a URL from the launching intent, as a browser tab would hold it; frames-over-http3.md §The phone cell in the app's web view. */
    private fun openCell(pageUrl: String, quicOrigin: String?) {
        WebView.setWebContentsDebuggingEnabled(true)
        webView = WebView(this)
        webView.settings.javaScriptEnabled = true
        webView.keepScreenOn = true
        webView.webViewClient = WebViewClient()
        facts.put("source", "intent").put("webView", WebViewCompat.getCurrentWebViewPackage(this)?.let { "${it.packageName} ${it.versionName}" })
            .put("quicOrigin", quicOrigin).put("quicHint", quicOrigin?.let(::preferQuic) ?: "none asked")
        Log.i(CELL_TAG, facts.toString())
        setContentView(webView)
        webView.loadUrl(pageUrl)
    }

    /** Without a flag or an `Alt-Svc`, the stock way to send the origin's first request over QUIC: `Profile#preferQuicFor`. */
    @androidx.annotation.OptIn(markerClass = [Profile.ExperimentalAddQuicHints::class])
    private fun preferQuic(origin: String): String {
        if (!WebViewFeature.isFeatureSupported(WebViewFeature.MULTI_PROFILE) ||
            !WebViewFeature.isFeatureSupported(WebViewFeature.ADD_QUIC_HINTS_V1)
        ) return "not supported"
        return runCatching { WebViewCompat.getProfile(webView).preferQuicFor(setOf(origin)); "added" }
            .getOrElse { "${it.javaClass.simpleName}: ${it.message}" }
    }

    override fun onDestroy() {
        echo.close()
        portThread.quitSafely()
        source.looper.quitSafely()
        super.onDestroy()
    }

    private fun open(pageUrl: String, source: String, allowlisted: Boolean = true) {
        webView = WebView(this)
        webView.settings.javaScriptEnabled = true
        webView.keepScreenOn = true
        val origin = Uri.parse(pageUrl).let { "${it.scheme}://${it.authority}" }
        facts.put("source", source).put("pageUrl", pageUrl).put("echoPort", echo.port)
            .put("build", packageName)
            .put("cleartextToLoopbackPermitted", NetworkSecurityPolicy.getInstance().isCleartextTrafficPermitted("127.0.0.1"))
            .put("sdkInt", Build.VERSION.SDK_INT).put("targetSdk", applicationInfo.targetSdkVersion)
            .put("device", "${Build.MANUFACTURER} ${Build.MODEL}")
            .put("webView", WebViewCompat.getCurrentWebViewPackage(this)?.let { "${it.packageName} ${it.versionName}" })
            .put("mixedContentMode", webView.settings.mixedContentMode)
            .put("features", JSONObject().apply { FEATURES.forEach { put(it, WebViewFeature.isFeatureSupported(it)) } })
            .put("allowlist", setIsolationAllowlist(if (allowlisted) setOf(origin) else emptySet()))
            .put("messagePortSupported", PORT_FEATURES.all(WebViewFeature::isFeatureSupported))
            .put("replyProxySupported", addEchoListener(origin))
        webView.addJavascriptInterface(Bridge(), "probeApp")
        webView.webViewClient = Client(origin)
        setContentView(webView)
        webView.loadUrl(pageUrl)
    }

    /** Returns what the profile reports after the call, or why the call was not made. */
    private fun setIsolationAllowlist(origins: Set<String>): Any {
        if (!WebViewFeature.isFeatureSupported(WebViewFeature.MULTI_PROFILE) ||
            !WebViewFeature.isFeatureSupported(WebViewFeature.CROSS_ORIGIN_ISOLATED_ALLOWLIST)
        ) return "not supported"
        return runCatching {
            val profile = WebViewCompat.getProfile(webView)
            profile.setCrossOriginIsolatedAllowlist(origins)
            JSONArray(profile.crossOriginIsolatedAllowlist.toList())
        }.getOrElse { "${it.javaClass.simpleName}: ${it.message}" }
    }

    /** Injects `probeEcho`, whose every ArrayBuffer comes back through `JavaScriptReplyProxy.postMessage(byte[])` and whose every [Ask] is answered. */
    private fun addEchoListener(origin: String): Boolean {
        if (!LISTENER_FEATURES.all(WebViewFeature::isFeatureSupported)) return false
        WebViewCompat.addWebMessageListener(webView, "probeEcho", setOf(origin)) {
                _, message: WebMessageCompat, _, _, reply: JavaScriptReplyProxy ->
            when (message.type) {
                WebMessageCompat.TYPE_ARRAY_BUFFER -> reply.postMessage(message.arrayBuffer)
                WebMessageCompat.TYPE_STRING -> Ask.parse(message.data ?: "")?.let { ask ->
                    if (ask.link == SHARED_LINK) answerShared(ask, reply) else answerOnUiThread(ask, reply)
                }
            }
        }
        return true
    }

    /** Each frame leaves the source thread, as a shell's network thread would hand it over, and is posted from the UI thread, behind a `busyMs` spin when asked. */
    private fun answerOnUiThread(ask: Ask, reply: JavaScriptReplyProxy) = source.post {
        val frame = ByteArray(ask.frameBytes)
        repeat(ask.frames) {
            if (ask.busyMs > 0) ui.post { spin(ask.busyMs) }
            stamps.mark(ask.link)
            ui.post { reply.postMessage(frame) }
        }
    }

    private var shared: Pair<SharedArrayBuffer, java.nio.ByteBuffer>? = null

    /** The buffer is posted once; then each frame is copied into it and announced by a [FRAME_WRITTEN] string. No ring: a fill overwrites unread frames. */
    private fun answerShared(ask: Ask, reply: JavaScriptReplyProxy) = source.post {
        val (buffer, view) = shared?.takeIf { it.first.size == ask.frameBytes } ?: try {
            SharedArrayBuffer.allocate(null, ask.frameBytes).let { it to it.mapAndCreateByteBuffer() }
                .also { made -> shared = made; ui.post { reply.postMessage(made.first) } }
        } catch (e: Exception) {
            ui.post { reply.postMessage("error ${e.javaClass.simpleName}: ${e.message}") }
            return@post
        }
        val frame = ByteArray(buffer.size)
        repeat(ask.frames) {
            stamps.mark(ask.link)
            view.clear()
            view.put(frame)
            ui.post { reply.postMessage(FRAME_WRITTEN) }
        }
    }

    private inner class Client(private val origin: String) : WebViewClientCompat() {
        private val assets = WebViewAssetLoader.Builder()
            .addPathHandler("/coop/", withHeaders(CLIENT_HEADERS))
            .addPathHandler("/dip/", withHeaders(CLIENT_HEADERS + DIP_HEADER))
            .addPathHandler("/stream/") {
                streamed { out ->
                    repeat(STREAM_CHUNKS) { i ->
                        if (i > 0) Thread.sleep(STREAM_PAUSE_MS)
                        out.write(ByteArray(STREAM_CHUNK_BYTES) { i.toByte() })
                        out.flush()
                    }
                }
            }
            .addPathHandler("/held/") { streamed { out -> out.write(ByteArray(HELD_BYTES)); out.flush(); Thread.sleep(HELD_PAUSE_MS) } }
            .addPathHandler("/frame/", ::frame)
            .build()

        private fun withHeaders(headers: Map<String, String>): WebViewAssetLoader.PathHandler {
            val files = WebViewAssetLoader.AssetsPathHandler(this@MainActivity)
            return WebViewAssetLoader.PathHandler { path ->
                files.handle(path)?.apply { responseHeaders = (responseHeaders ?: emptyMap()) + headers }
            }
        }

        override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? =
            assets.shouldInterceptRequest(request.url)

        override fun onPageFinished(view: WebView, url: String) = offerEchoPort(origin)
    }

    /** A body that `write` fills from another thread; it ends when `write` returns. */
    private fun streamed(write: (OutputStream) -> Unit): WebResourceResponse {
        val body = PipedInputStream(STREAM_CHUNK_BYTES)
        val writer = PipedOutputStream(body)
        thread(isDaemon = true, name = "stream") {
            try {
                writer.use(write)
            } catch (_: IOException) {
            }
        }
        return WebResourceResponse("application/octet-stream", null, 200, "OK", CLIENT_HEADERS, body)
    }

    /** `/frame/<bytes>`: one frame, one response, stamped as the scheme's. */
    private fun frame(path: String): WebResourceResponse? {
        val bytes = path.toIntOrNull()?.takeIf { it > 0 } ?: return null
        stamps.mark(SCHEME_LINK)
        return WebResourceResponse("application/octet-stream", null, 200, "OK", CLIENT_HEADERS, ByteArrayInputStream(ByteArray(bytes)))
    }

    /** Hands the page one end of a message channel whose other end echoes every ArrayBuffer and answers every [Ask]. */
    private fun offerEchoPort(origin: String) {
        if (!PORT_FEATURES.all(WebViewFeature::isFeatureSupported)) return
        val (mine, theirs) = WebViewCompat.createWebMessageChannel(webView)
        mine.setWebMessageCallback(Handler(portThread.looper), object : WebMessagePortCompat.WebMessageCallbackCompat() {
            override fun onMessage(port: WebMessagePortCompat, message: WebMessageCompat?) {
                when (message?.type) {
                    WebMessageCompat.TYPE_ARRAY_BUFFER -> port.postMessage(WebMessageCompat(message.arrayBuffer))
                    WebMessageCompat.TYPE_STRING -> Ask.parse(message.data ?: "")?.let { ask ->
                        val frame = ByteArray(ask.frameBytes)
                        repeat(ask.frames) { stamps.mark(ask.link); port.postMessage(WebMessageCompat(frame)) }
                    }
                }
            }
        })
        WebViewCompat.postWebMessage(webView, WebMessageCompat("echo-port", arrayOf(theirs)), Uri.parse(origin))
    }

    private inner class Bridge {
        @JavascriptInterface
        fun facts(): String = facts.toString()

        /** `System.nanoTime`, in microseconds: the clock [Stamps] uses. */
        @JavascriptInterface
        fun nowUs(): Double = System.nanoTime() / 1000.0

        /** The link's frame stamps since the last call, in microseconds, as a JSON array. */
        @JavascriptInterface
        fun stamps(link: String): String = JSONArray(stamps.take(link)).toString()

        /** CPU time of the app's process, WebView's browser side and network service included, in ms. */
        @JavascriptInterface
        fun cpuMs(): Long = Process.getElapsedCpuTime()

        /** Writes the page's row where `adb pull` reaches it; returns the path. */
        @JavascriptInterface
        fun save(row: String): String {
            val dir = File(getExternalFilesDir(null), "rows").apply { mkdirs() }
            val file = File(dir, "${Instant.now().toString().replace(':', '-')}.json")
            file.writeText(row)
            return file.absolutePath
        }
    }

    companion object {
        private const val APP_ORIGIN = "https://appassets.androidplatform.net"
        private const val QUIC_ORIGIN = "quicOrigin"
        private const val CELL_TAG = "appshellprobe-cell"
        private const val STREAM_CHUNK_BYTES = 64 shl 10
        private const val STREAM_CHUNKS = 16
        private const val STREAM_PAUSE_MS = 100L
        private const val HELD_BYTES = 100 shl 10
        private const val HELD_PAUSE_MS = 2000L
        private const val SCHEME_LINK = "scheme"
        private const val SHARED_LINK = "sharedBuffer"
        private const val FRAME_WRITTEN = "frame"
        private val CLIENT_HEADERS = mapOf(
            "Cross-Origin-Opener-Policy" to "same-origin",
            "Cross-Origin-Embedder-Policy" to "require-corp",
            "Cross-Origin-Resource-Policy" to "same-origin",
        )
        private val DIP_HEADER = mapOf("Document-Isolation-Policy" to "isolate-and-require-corp")
        private val PORT_FEATURES = listOf(
            WebViewFeature.CREATE_WEB_MESSAGE_CHANNEL, WebViewFeature.POST_WEB_MESSAGE,
            WebViewFeature.WEB_MESSAGE_PORT_SET_MESSAGE_CALLBACK, WebViewFeature.WEB_MESSAGE_PORT_POST_MESSAGE,
            WebViewFeature.WEB_MESSAGE_ARRAY_BUFFER,
        )
        private val LISTENER_FEATURES = listOf(WebViewFeature.WEB_MESSAGE_LISTENER, WebViewFeature.WEB_MESSAGE_ARRAY_BUFFER)
        private val FEATURES = (listOf(WebViewFeature.MULTI_PROFILE, WebViewFeature.CROSS_ORIGIN_ISOLATED_ALLOWLIST) +
            PORT_FEATURES + LISTENER_FEATURES + WebViewFeature.WEB_MESSAGE_SHARED_ARRAY_BUFFER).distinct()

        private fun spin(ms: Int) {
            val end = System.nanoTime() + ms * 1_000_000L
            while (System.nanoTime() < end) Unit
        }
    }
}
