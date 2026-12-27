package net.wtpacs.viewershell

import android.app.Activity
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.util.Log
import android.view.ViewGroup
import android.webkit.ConsoleMessage
import android.webkit.WebChromeClient
import android.webkit.RenderProcessGoneDetail
import android.webkit.WebResourceRequest
import android.webkit.WebView
import androidx.webkit.SharedArrayBuffer
import androidx.webkit.WebMessageCompat
import androidx.webkit.WebMessagePortCompat
import androidx.webkit.WebViewClientCompat
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/**
 * The product's viewer page in a plain WebView, its files the app's own, over [AssetServer]: docs/native/evidence/viewer-in-app-shell.md.
 * Started with extras `page` (a path and query), `visit` (check, return, change, cost, or channels: [Channels]) and `link` (messages,
 * shared or journal, for the `app` client: docs/native/evidence/viewer-without-socket.md); writes files/<visit>.json. `cost` is
 * docs/app/evidence/link-total-cost.md's. A later start with
 * `step` (a slice, 1-based) while open asks it and writes files/step-<slice>.json. The `gone` visit is the page's process
 * ending and its recovery, `recover=none` the handler removed: docs/app/evidence/route-a-process-gone.md.
 */
class MainActivity : Activity() {
    private val ui = Handler(Looper.getMainLooper())
    private lateinit var webView: WebView
    private lateinit var visit: String
    private var current: Carrier? = null
    private val native = JSONObject()
    private val events = JSONArray()
    private val console = JSONArray()
    private var before: Any? = null
    private var asking = false
    private lateinit var server: AssetServer
    private var channels: Channels? = null
    private lateinit var page: String
    private var lives = 0
    private val resets = JSONArray()
    /** Set while a page asks back the slice the last one showed, so [track] does not store the new page's first. */
    private var restoring = false
    /** `crash=first`: the first page crashed at its first picture, while it still fills; never in an activity the system restores. */
    private var armed = false
    private var restored = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        restored = savedInstanceState != null
        visit = intent.getStringExtra("visit") ?: "check"
        for (v in listOf("check", "before", "return", "progress", "channels", "cost")) File(filesDir, "$v.json").delete()
        WebView.setWebContentsDebuggingEnabled(true)
        server = AssetServer(assets, PORT, headers(serverOrigins())).also { it.start() }
        // `url`, with the visit `page`: a lab page from the host, only loaded (android/webview_handover.py drives it).
        page = intent.getStringExtra("url") ?: (ORIGIN + (intent.getStringExtra("page") ?: "/client/viewer/index.html"))
        native.put("url", page).put("visit", visit).put("sdkInt", Build.VERSION.SDK_INT)
            .put("device", "${Build.MANUFACTURER} ${Build.MODEL}")
            .put("webView", WebViewCompat.getCurrentWebViewPackage(this)?.let { "${it.packageName} ${it.versionName}" })
            .put("events", events)
        native.put("sharedMemoryOffered", WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_SHARED_ARRAY_BUFFER))
        native.put("console", console)
        open()
        native.put("allowlist", allowlistOrigin(Uri.parse(page).let { "${it.scheme}://${it.authority}" }))
        progress()
        if (visit == "gone") track()
    }

    /** A new web view on [page]: at the start, and again for each page process that ended. */
    private fun open() {
        webView = WebView(this)
        webView.settings.javaScriptEnabled = true
        webView.keepScreenOn = true
        if (WebViewFeature.isFeatureSupported(WebViewFeature.DOCUMENT_START_SCRIPT)) {
            WebViewCompat.addDocumentStartJavaScript(webView, PORT_SCRIPT, setOf(ORIGIN))
        } else note("document-start script not offered: no port for the app client")
        if (visit == "channels") channels = Channels(webView, assets.open("channels/schedule.json").bufferedReader().readText(), ::note)
        webView.webViewClient = Client()
        webView.webChromeClient = object : WebChromeClient() {
            override fun onConsoleMessage(m: ConsoleMessage): Boolean {
                if (armed && m.message().startsWith(PAINTED)) {
                    armed = false
                    File(filesDir, "slice.json").writeText(JSONObject().put("kept", m.message().removePrefix(PAINTED).trim().toInt()).toString())
                    note("crash asked at the first picture")
                    webView.loadUrl("chrome://crash")
                }
                val line = "${m.messageLevel()} ${m.sourceId()}:${m.lineNumber()} ${m.message()}"
                Log.i("viewer-shell", line)
                if (console.length() < 50) console.put(line)
                return true
            }
        }
        setContentView(webView)
        restoring = stored() != null
        note("load")
        webView.loadUrl(page)
    }

    private fun stored(): Int? = runCatching { JSONObject(File(filesDir, "slice.json").readText()).getInt("kept") }.getOrNull()

    /**
     * Each second, files/slice.json: what the page shows (none: it did not answer), and `kept`, the last slice it
     * painted, which a page started after a death asks back.
     */
    private fun track() {
        webView.evaluateJavascript("document.getElementById('number')?.textContent ?? null") { value ->
            val shown = runCatching { JSONArray("[$value]").opt(0) as? String }.getOrNull()
            val painted = shown?.let { Regex("^(\\d+) / \\d+$").find(it)?.groupValues?.get(1)?.toInt() }
            val kept = if (restoring) stored() else painted ?: stored()
            File(filesDir, "slice.json").writeText(
                JSONObject().put("at", System.currentTimeMillis()).put("shown", shown).put("kept", kept).put("life", lives).toString()
            )
        }
        ui.postDelayed(::track, 1000)
    }

    /** What the page shows every 5 s, to files/progress.json: a visit that times out still says how far it got. */
    private fun progress() {
        webView.evaluateJavascript(assets.open("progress.js").bufferedReader().readText()) { status ->
            File(filesDir, "progress.json").writeText(JSONObject().put("status", status).put("native", native).toString())
        }
        ui.postDelayed(::progress, 5000)
    }

    /** The page's origin made cross-origin isolated where the WebView offers it, as app-shell-emulator.md's I1 did. */
    private fun allowlistOrigin(origin: String): Any {
        if (!WebViewFeature.isFeatureSupported(WebViewFeature.MULTI_PROFILE) ||
            !WebViewFeature.isFeatureSupported(WebViewFeature.CROSS_ORIGIN_ISOLATED_ALLOWLIST)
        ) return "not supported"
        return runCatching {
            WebViewCompat.getProfile(webView).setCrossOriginIsolatedAllowlist(setOf(origin))
            JSONArray(WebViewCompat.getProfile(webView).crossOriginIsolatedAllowlist.toList())
        }.getOrElse { "${it.javaClass.simpleName}: ${it.message}" }
    }

    /** The server the `ts` client dials, WebTransport and its WebSocket fallback: serve.sh's `LINK=fallback` alone. */
    private fun serverOrigins(): String {
        val t = runCatching { JSONObject(assets.open("wt/dev-transport.json").bufferedReader().readText()) }.getOrNull()
        if (t?.optString("client") != "ts") return ""
        return listOf("wt_url", "ws_url").joinToString("") { k -> Uri.parse(t.getString(k)).let { " ${it.scheme}://${it.authority}" } }
    }

    private fun note(event: String) {
        events.put("${System.currentTimeMillis()} $event")
    }

    /** The server the native part dials, and its certificate's hash, as the transport file serve.sh wrote them. */
    private fun server(): Pair<String, String> {
        val t = JSONObject(assets.open("wt/dev-transport.json").bufferedReader().readText())
        return t.getString("wt_url") to t.getString("cert_sha256")
    }

    /**
     * The page's port to the app: each dial on it brings its own session's port. The shared memory where the WebView
     * offers it (its own feature flag), else the messages link; `link=messages` forces the second for a comparison, and
     * `link=journal` gives the memory a journal: docs/native/evidence/ring-fewer-notices.md.
     */
    private fun givePort() {
        val offered = WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_SHARED_ARRAY_BUFFER)
        val asked = intent.getStringExtra("link")
        val shared = offered && asked != "messages"
        val journaled = shared && asked == "journal"
        native.put("link", if (journaled) "journal" else if (shared) "shared" else "messages")
        // Posted to the window, the ring first: a SharedArrayBuffer over a port is refused (measured, viewer-without-socket.md).
        fun posted(b: SharedArrayBuffer) = WebViewCompat.postWebMessage(webView, WebMessageCompat(b), Uri.parse(ORIGIN))
        val link = if (shared) processLink ?: Link(journaled).also { processLink = it } else null
        if (link != null) {
            val dropped = Native.ringReset(link.ring)
            if (dropped < 0) {
                note("the ring still held by an ended life's session")
                val view = webView
                ui.postDelayed({ if (view === webView) givePort() }, 50)
                return
            }
            resets.put(dropped)
            native.put("ringResets", resets)
            posted(link.memory)
            link.journal?.let(::posted)
        }
        val ring = link?.ring ?: 0L
        val life = link?.let { ++it.life }
        val (address, cert) = server()
        val (mine, theirs) = WebViewCompat.createWebMessageChannel(webView)
        mine.setWebMessageCallback(object : WebMessagePortCompat.WebMessageCallbackCompat() {
            override fun onMessage(port: WebMessagePortCompat, message: WebMessageCompat?) {
                val m = runCatching { JSONObject(message?.data ?: "") }.getOrNull() ?: return
                when (m.optString("link")) {
                    "read" -> if (life != link?.life) note("a give-back from an ended page life, dropped")
                        else if (!Native.giveBack(ring, m.getInt("at"))) note("a place given back that was not held: ${m.getInt("at")}")
                    "dial" -> {
                        val session = message?.ports?.firstOrNull() ?: return note("a dial brought no port")
                        note("dial")
                        current?.close()
                        current = Carrier(session, m.getString("url"), address, cert, ring, m.optInt("dial"), ::note)
                    }
                }
            }
        })
        WebViewCompat.postWebMessage(webView, WebMessageCompat("app-port", arrayOf(theirs)), Uri.parse(ORIGIN))
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        if (intent.hasExtra("crash")) return webView.loadUrl("chrome://crash")
        val step = intent.getStringExtra("step")?.toIntOrNull() ?: return
        run("ask($step)") { r -> write("step-$step", JSONObject().put("page", r)) }
    }

    override fun onDestroy() {
        current?.close()
        webView.destroy()
        server.close()
        super.onDestroy()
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
        val slot = "__shell_" + step.filter { it.isLetterOrDigit() }
        webView.evaluateJavascript(
            "shellDrive.${if ('(' in step) step else "$step()"}.then(r => globalThis.$slot = JSON.stringify(r), e => globalThis.$slot = JSON.stringify({error: String(e)}))",
            null,
        )
        poll("globalThis.$slot ?? null", done)
    }

    private inner class Client : WebViewClientCompat() {
        private var finished = false

        override fun onPageStarted(view: WebView, url: String, favicon: android.graphics.Bitmap?) = note("started $url")

        override fun onReceivedError(view: WebView, request: WebResourceRequest, error: androidx.webkit.WebResourceErrorCompat) {
            note("error ${request.url}: ${if (WebViewFeature.isFeatureSupported(WebViewFeature.WEB_RESOURCE_ERROR_GET_DESCRIPTION)) error.description else "?"}")
        }

        override fun onPageFinished(view: WebView, url: String) {
            if (finished) return
            finished = true
            note("loaded")
            if (visit == "page") return
            channels?.let { return it.start { r -> write("channels", r) } }
            givePort()
            if (visit == "change") {
                webView.evaluateJavascript(assets.open("drive.js").bufferedReader().readText(), null)
                run("first") { b -> write("change", JSONObject().put("page", b)) }
            } else if (visit == "gone") {
                webView.evaluateJavascript(assets.open("drive.js").bufferedReader().readText(), null)
                armed = lives == 0 && !restored && intent.getStringExtra("crash") == "first"
                if (armed) webView.evaluateJavascript(
                    "{ const n = document.getElementById('number'); new MutationObserver(() => { const k = /^(\\d+) \\/ \\d+$/.exec(n.textContent)?.[1];" +
                        " if (k) console.log('$PAINTED ' + k); }).observe(n, { childList: true, characterData: true, subtree: true }); }", null)
                val life = lives
                val k = stored()
                if (k == null) run("gone") { r -> write("first", JSONObject().put("page", r).put("life", life)) }
                else run("back($k)") { r ->
                    restoring = false
                    write("recovered", JSONObject().put("page", r).put("life", life).put("asked", k))
                }
            } else if (visit == "cost") {
                poll("globalThis.__linkCost ? JSON.stringify(__linkCost) : null") { r ->
                    write("cost", JSONObject().put("page", r).put("posted", JSONObject().put("texts", Carrier.texts.get()).put("bytes", Carrier.arrays.get()))
                        .put("stamps", Stamps.latest()))
                }
            } else if (visit == "check") {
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

        override fun onReceivedSslError(view: WebView, handler: android.webkit.SslErrorHandler, error: android.net.http.SslError) {
            note("certificate refused by the WebView: ${error.primaryError}, accepted (the lab's own)")
            handler.proceed()
        }

        override fun onRenderProcessGone(view: WebView, detail: RenderProcessGoneDetail): Boolean {
            note("render process gone, crashed ${detail.didCrash()}")
            if (intent.getStringExtra("recover") == "none") return false
            // The view cannot be used again (WebViewClient's own words); its app session dies with it.
            current?.close()
            current = null
            (view.parent as? ViewGroup)?.removeView(view)
            view.destroy()
            lives++
            open()
            return true
        }
    }

    /** The ring and its journal, made once: Rust writes the mappings held here, so they live as the process does. */
    private class Link(journaled: Boolean) {
        val memory: SharedArrayBuffer = SharedArrayBuffer.allocate("carrier", Carrier.RING_BYTES)
        val journal: SharedArrayBuffer? = if (journaled) SharedArrayBuffer.allocate("journal", Carrier.JOURNAL_BYTES) else null
        private val mapped = listOfNotNull(memory, journal).map { it.mapAndCreateByteBuffer() }
        val ring = Native.ringOpen(mapped[0], mapped.getOrNull(1))
        /** The page life the ring is posted to; a give-back from any other is dropped. */
        var life = 0
    }

    companion object {
        const val PORT = 47200
        const val PAINTED = "shell: painted"
        /** The process's one shared link, given to each page life; the first life's `link=journal` or not decides its journal. */
        private var processLink: Link? = null
        const val ORIGIN = "http://127.0.0.1:$PORT"

        /** Before the page's own scripts: the shared memory and the port the app posts once the page has loaded. */
        const val PORT_SCRIPT = "{ let ring = null, journal = null; globalThis.viewerApp = new Promise((r) => addEventListener('message', (e) => {" +
            " if (globalThis.SharedArrayBuffer && e.data instanceof SharedArrayBuffer) { if (ring) journal = e.data; else ring = e.data; }" +
            " if (e.data === 'app-port') r({ port: e.ports[0], ring, journal }); })); }"

        /** The product's host's headers (server/dev-server.py), Document-Isolation-Policy added, connect-src naming the loopback relay and [servers]. */
        fun headers(servers: String) = mapOf(
            "Cross-Origin-Opener-Policy" to "same-origin",
            "Cross-Origin-Embedder-Policy" to "require-corp",
            "Cross-Origin-Resource-Policy" to "same-origin",
            "Document-Isolation-Policy" to "isolate-and-require-corp",
            "Content-Security-Policy" to "default-src 'self'; script-src 'self' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; " +
                "img-src 'self' data:; connect-src 'self' ws://127.0.0.1:*$servers; object-src 'none'; base-uri 'none'; " +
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
