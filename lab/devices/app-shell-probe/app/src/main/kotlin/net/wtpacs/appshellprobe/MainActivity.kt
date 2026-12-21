package net.wtpacs.appshellprobe

import android.app.Activity
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.HandlerThread
import android.security.NetworkSecurityPolicy
import android.webkit.JavascriptInterface
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import androidx.webkit.JavaScriptReplyProxy
import androidx.webkit.WebMessageCompat
import androidx.webkit.WebMessagePortCompat
import androidx.webkit.WebViewAssetLoader
import androidx.webkit.WebViewClientCompat
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.IOException
import java.io.PipedInputStream
import java.io.PipedOutputStream
import java.time.Instant
import kotlin.concurrent.thread

class MainActivity : Activity() {
    private val echo = EchoServer()
    private val portThread = HandlerThread("message-port").apply { start() }
    private lateinit var webView: WebView
    private val facts = JSONObject()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val url = EditText(this).apply { hint = "https://… the probe page served by serve.py"; setSingleLine() }
        fun button(label: String, start: () -> Unit) = Button(this).apply { text = label; setOnClickListener { start() } }
        setContentView(LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            addView(button("App page, the client's headers") { open("$APP_ORIGIN/coop/index.html", "app-coop") })
            addView(button("App page, + Document-Isolation-Policy") { open("$APP_ORIGIN/dip/index.html", "app-dip") })
            addView(button("App page, + Document-Isolation-Policy, empty allowlist") {
                open("$APP_ORIGIN/dip/index.html", "app-dip-empty-allowlist", allowlisted = false)
            })
            addView(url)
            addView(button("Page from this URL") { open(url.text.toString().trim(), "url") })
        })
    }

    override fun onDestroy() {
        echo.close()
        portThread.quitSafely()
        super.onDestroy()
    }

    private fun open(pageUrl: String, source: String, allowlisted: Boolean = true) {
        webView = WebView(this)
        webView.settings.javaScriptEnabled = true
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

    /** Injects `probeEcho`, whose every ArrayBuffer comes back through `JavaScriptReplyProxy.postMessage(byte[])`. */
    private fun addEchoListener(origin: String): Boolean {
        if (!LISTENER_FEATURES.all(WebViewFeature::isFeatureSupported)) return false
        WebViewCompat.addWebMessageListener(webView, "probeEcho", setOf(origin)) {
                _, message: WebMessageCompat, _, _, reply: JavaScriptReplyProxy ->
            if (message.type == WebMessageCompat.TYPE_ARRAY_BUFFER) reply.postMessage(message.arrayBuffer)
        }
        return true
    }

    private inner class Client(private val origin: String) : WebViewClientCompat() {
        private val assets = WebViewAssetLoader.Builder()
            .addPathHandler("/coop/", withHeaders(CLIENT_HEADERS))
            .addPathHandler("/dip/", withHeaders(CLIENT_HEADERS + DIP_HEADER))
            .addPathHandler("/stream/") { streamed() }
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

    /** A body written by another thread in `STREAM_CHUNKS` chunks of `STREAM_CHUNK_BYTES`, `STREAM_PAUSE_MS` apart. */
    private fun streamed(): WebResourceResponse {
        val body = PipedInputStream(STREAM_CHUNK_BYTES)
        val writer = PipedOutputStream(body)
        thread(isDaemon = true, name = "stream") {
            try {
                writer.use {
                    repeat(STREAM_CHUNKS) { i ->
                        if (i > 0) Thread.sleep(STREAM_PAUSE_MS)
                        it.write(ByteArray(STREAM_CHUNK_BYTES) { i.toByte() })
                        it.flush()
                    }
                }
            } catch (_: IOException) {
            }
        }
        return WebResourceResponse("application/octet-stream", null, 200, "OK", CLIENT_HEADERS, body)
    }

    /** Hands the page one end of a message channel whose other end echoes every ArrayBuffer. */
    private fun offerEchoPort(origin: String) {
        if (!PORT_FEATURES.all(WebViewFeature::isFeatureSupported)) return
        val (mine, theirs) = WebViewCompat.createWebMessageChannel(webView)
        mine.setWebMessageCallback(Handler(portThread.looper), object : WebMessagePortCompat.WebMessageCallbackCompat() {
            override fun onMessage(port: WebMessagePortCompat, message: WebMessageCompat?) {
                if (message?.type == WebMessageCompat.TYPE_ARRAY_BUFFER) port.postMessage(WebMessageCompat(message.arrayBuffer))
            }
        })
        WebViewCompat.postWebMessage(webView, WebMessageCompat("echo-port", arrayOf(theirs)), Uri.parse(origin))
    }

    private inner class Bridge {
        @JavascriptInterface
        fun facts(): String = facts.toString()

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
        private const val STREAM_CHUNK_BYTES = 64 shl 10
        private const val STREAM_CHUNKS = 16
        private const val STREAM_PAUSE_MS = 100L
        private val CLIENT_HEADERS = mapOf(
            "Cross-Origin-Opener-Policy" to "same-origin",
            "Cross-Origin-Embedder-Policy" to "require-corp",
            "Cross-Origin-Resource-Policy" to "same-origin",
        )
        private val DIP_HEADER = mapOf("Document-Isolation-Policy" to "isolate-and-require-corp")
        private val PORT_FEATURES = listOf(
            WebViewFeature.CREATE_WEB_MESSAGE_CHANNEL, WebViewFeature.POST_WEB_MESSAGE,
            WebViewFeature.WEB_MESSAGE_PORT_SET_MESSAGE_CALLBACK, WebViewFeature.WEB_MESSAGE_ARRAY_BUFFER,
        )
        private val LISTENER_FEATURES = listOf(WebViewFeature.WEB_MESSAGE_LISTENER, WebViewFeature.WEB_MESSAGE_ARRAY_BUFFER)
        private val FEATURES = (listOf(WebViewFeature.MULTI_PROFILE, WebViewFeature.CROSS_ORIGIN_ISOLATED_ALLOWLIST) +
            PORT_FEATURES + LISTENER_FEATURES).distinct()
    }
}
