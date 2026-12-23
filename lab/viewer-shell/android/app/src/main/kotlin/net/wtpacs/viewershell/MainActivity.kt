package net.wtpacs.viewershell

import android.app.Activity
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.util.Log
import android.webkit.ConsoleMessage
import android.webkit.WebChromeClient
import android.webkit.RenderProcessGoneDetail
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import androidx.webkit.WebViewClientCompat
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.IOException

/**
 * The product's viewer page in a plain WebView, served from the app's assets: docs/native/evidence/viewer-in-app-shell.md.
 * Started with extras `page` (a path and query) and `visit` (check or return); writes files/<visit>.json.
 */
class MainActivity : Activity() {
    private val ui = Handler(Looper.getMainLooper())
    private lateinit var webView: WebView
    private lateinit var visit: String
    private val native = JSONObject()
    private val events = JSONArray()
    private val console = JSONArray()
    private var before: Any? = null
    private var asking = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        visit = intent.getStringExtra("visit") ?: "check"
        for (v in listOf("check", "before", "return", "progress")) File(filesDir, "$v.json").delete()
        WebView.setWebContentsDebuggingEnabled(true)
        webView = WebView(this)
        webView.settings.javaScriptEnabled = true
        webView.keepScreenOn = true
        val page = ORIGIN + (intent.getStringExtra("page") ?: "/client/viewer/index.html")
        native.put("url", page).put("visit", visit).put("sdkInt", Build.VERSION.SDK_INT)
            .put("device", "${Build.MANUFACTURER} ${Build.MODEL}")
            .put("webView", WebViewCompat.getCurrentWebViewPackage(this)?.let { "${it.packageName} ${it.versionName}" })
            .put("allowlist", allowlistOrigin())
            .put("events", events)
        webView.webViewClient = Client()
        webView.webChromeClient = object : WebChromeClient() {
            override fun onConsoleMessage(m: ConsoleMessage): Boolean {
                val line = "${m.messageLevel()} ${m.sourceId()}:${m.lineNumber()} ${m.message()}"
                Log.i("viewer-shell", line)
                if (console.length() < 50) console.put(line)
                return true
            }
        }
        native.put("console", console)
        setContentView(webView)
        note("load")
        webView.loadUrl(page)
        progress()
    }

    /** What the page shows every 5 s, to files/progress.json: a visit that times out still says how far it got. */
    private fun progress() {
        webView.evaluateJavascript("document.getElementById('status')?.textContent ?? null") { status ->
            File(filesDir, "progress.json").writeText(JSONObject().put("status", status).put("native", native).toString())
        }
        ui.postDelayed(::progress, 5000)
    }

    /** The page's origin made cross-origin isolated where the WebView offers it, as app-shell-emulator.md's I1 did. */
    private fun allowlistOrigin(): Any {
        if (!WebViewFeature.isFeatureSupported(WebViewFeature.MULTI_PROFILE) ||
            !WebViewFeature.isFeatureSupported(WebViewFeature.CROSS_ORIGIN_ISOLATED_ALLOWLIST)
        ) return "not supported"
        return runCatching {
            WebViewCompat.getProfile(webView).setCrossOriginIsolatedAllowlist(setOf(ORIGIN))
            JSONArray(WebViewCompat.getProfile(webView).crossOriginIsolatedAllowlist.toList())
        }.getOrElse { "${it.javaClass.simpleName}: ${it.message}" }
    }

    private fun note(event: String) {
        events.put("${System.currentTimeMillis()} $event")
    }

    override fun onStop() {
        note("background")
        super.onStop()
    }

    override fun onResume() {
        super.onResume()
        note("active")
        if (before != null && !asking) {
            asking = true
            ui.postDelayed({ run("after") { after -> write("return", JSONObject().put("before", before).put("after", after)) } }, 1000)
        }
    }

    private fun write(name: String, body: JSONObject) {
        File(filesDir, "$name.json").writeText(body.put("native", native).toString())
    }

    /** Polls `read`, a JSON string or null, every half second until it is not null. */
    private fun poll(read: String, done: (Any) -> Unit) {
        webView.evaluateJavascript(read) { value ->
            val text = runCatching { JSONArray("[$value]").get(0) }.getOrNull()
            if (text is String) done(runCatching { JSONObject(text) }.getOrElse { text })
            else ui.postDelayed({ poll(read, done) }, 500)
        }
    }

    /** `shellDrive[step]()` of drive.js, its result once it settles. */
    private fun run(step: String, done: (Any) -> Unit) {
        val slot = "__shell_$step"
        webView.evaluateJavascript(
            "shellDrive.$step().then(r => globalThis.$slot = JSON.stringify(r), e => globalThis.$slot = JSON.stringify({error: String(e)}))",
            null,
        )
        poll("globalThis.$slot ?? null", done)
    }

    private inner class Client : WebViewClientCompat() {
        private var finished = false

        override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? {
            if (request.url.host != HOST) return null
            val path = request.url.path ?: "/"
            if (path.startsWith("/client/decode/")) ui.post { note("served $path") }
            return try {
                WebResourceResponse(mimeType(path), null, 200, "OK", HEADERS, assets.open(path.removePrefix("/")))
            } catch (e: IOException) {
                ui.post { note("404 $path") }
                WebResourceResponse("text/plain", null, 404, "Not Found", HEADERS, null)
            }
        }

        override fun onPageStarted(view: WebView, url: String, favicon: android.graphics.Bitmap?) = note("started $url")

        override fun onReceivedError(view: WebView, request: WebResourceRequest, error: androidx.webkit.WebResourceErrorCompat) {
            note("error ${request.url}: ${if (WebViewFeature.isFeatureSupported(WebViewFeature.WEB_RESOURCE_ERROR_GET_DESCRIPTION)) error.description else "?"}")
        }

        override fun onPageFinished(view: WebView, url: String) {
            if (finished) return
            finished = true
            note("loaded")
            if (visit == "check") {
                poll("globalThis.__viewerResult ? JSON.stringify({result: __viewerResult, userAgent: navigator.userAgent, isolated: crossOriginIsolated, createWritable: typeof globalThis.FileSystemFileHandle?.prototype.createWritable}) : null") { read ->
                    val r = read as JSONObject
                    native.put("userAgent", r.opt("userAgent")).put("crossOriginIsolated", r.opt("isolated")).put("createWritable", r.opt("createWritable"))
                    write("check", JSONObject().put("page", r.opt("result")))
                }
            } else {
                webView.evaluateJavascript(assets.open("drive.js").bufferedReader().readText(), null)
                run("before") { b ->
                    before = b
                    write("before", JSONObject().put("page", b))
                }
            }
        }

        override fun onRenderProcessGone(view: WebView, detail: RenderProcessGoneDetail): Boolean {
            note("render process gone, crashed ${detail.didCrash()}")
            write(visit, JSONObject())
            return true
        }
    }

    companion object {
        const val HOST = "appassets.androidplatform.net"
        const val ORIGIN = "https://$HOST"

        /** The product's host's headers (server/dev-server.py), Document-Isolation-Policy added, connect-src naming the loopback relay. */
        val HEADERS = mapOf(
            "Cross-Origin-Opener-Policy" to "same-origin",
            "Cross-Origin-Embedder-Policy" to "require-corp",
            "Cross-Origin-Resource-Policy" to "same-origin",
            "Document-Isolation-Policy" to "isolate-and-require-corp",
            "Content-Security-Policy" to "default-src 'self'; script-src 'self' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; " +
                "img-src 'self' data:; connect-src 'self' ws://127.0.0.1:*; object-src 'none'; base-uri 'none'; " +
                "frame-ancestors 'none'; form-action 'none'",
        )

        fun mimeType(path: String): String = when {
            path.startsWith("/series/") -> "application/json"
            else -> when (path.substringAfterLast('.', "")) {
                "html" -> "text/html"
                "js", "mjs" -> "text/javascript"
                "wasm" -> "application/wasm"
                "json" -> "application/json"
                "css" -> "text/css"
                "svg" -> "image/svg+xml"
                else -> "application/octet-stream"
            }
        }
    }
}
