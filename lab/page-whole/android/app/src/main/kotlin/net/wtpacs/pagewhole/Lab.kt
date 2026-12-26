package net.wtpacs.pagewhole

import android.app.Activity
import android.content.Intent
import android.os.Handler
import android.os.Looper
import android.system.Os
import android.webkit.ConsoleMessage
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream

/**
 * The lab's visits, none of them the app's (lab/page-whole/android/run.sh). Started with `visit` (fill, on-demand, first
 * or return), it picks the page and writes files/<visit>.json once the page answers; a later start with `step` (a slice,
 * 1-based, or `after`) asks it and writes files/step-<step>.json. The relay's stderr goes to files/relay.log, and what
 * the page and the web view said to files/events.json.
 */
object Lab {
    private const val CHECK = "/client/viewer/index.html?check=1&deadline=300"
    private const val RESULT = "globalThis.__viewerResult ? JSON.stringify({result: __viewerResult, isolated: crossOriginIsolated}) : null"
    private val ui = Handler(Looper.getMainLooper())
    private val events = JSONArray()
    private lateinit var files: File

    fun attach(activity: Activity, webView: WebView): String? {
        val visit = activity.intent.getStringExtra("visit") ?: return null
        files = activity.filesDir
        Os.dup2(FileOutputStream(File(files, "relay.log"), true).fd, 2)
        WebView.setWebContentsDebuggingEnabled(true)
        val drive = activity.assets.open("drive.js").bufferedReader().readText()
        webView.webChromeClient = object : WebChromeClient() {
            override fun onConsoleMessage(m: ConsoleMessage): Boolean {
                note("console ${m.messageLevel()} ${m.sourceId()}:${m.lineNumber()} ${m.message()}")
                return true
            }
        }
        webView.webViewClient = object : WebViewClient() {
            private var finished = false

            override fun onReceivedHttpError(view: WebView, request: WebResourceRequest, response: WebResourceResponse) =
                note("http ${response.statusCode} ${request.url}")

            override fun onPageFinished(view: WebView, url: String) {
                if (finished) return
                finished = true
                note("loaded $url")
                if (visit == "fill" || visit == "on-demand") return poll(webView, RESULT) { write(visit, it) }
                webView.evaluateJavascript(drive, null)
                run(webView, if (visit == "return") "before()" else "first()") { write(visit, it) }
            }
        }
        note("visit $visit")
        return when (visit) {
            "fill" -> CHECK
            "on-demand" -> "$CHECK&preset=on-demand"
            else -> "/client/viewer/index.html?preset=on-demand"
        }
    }

    /** `transport=page`: the page's own WebTransport, no relay; docs/app/evidence/page-whole-phone-cost.md arm (b). */
    fun ownTransport(intent: Intent) = intent.getStringExtra("transport") == "page"

    /** `wt_url` and `cert_sha256`: the server of this start, so one built APK dials any run's (lab/page-whole/cost/run.sh). */
    fun server(intent: Intent): JSONObject? {
        val url = intent.getStringExtra("wt_url") ?: return null
        return JSONObject().put("wt_url", url).put("cert_sha256", intent.getStringExtra("cert_sha256"))
    }

    /** `ws_url`: a relay the page dials in place of the app's own; the relay-on-host mutant of page-whole-phone-cost.md. */
    fun relayUrl(intent: Intent): String? = intent.getStringExtra("ws_url")

    fun step(webView: WebView, intent: Intent) {
        val step = intent.getStringExtra("step") ?: return
        note("step $step")
        run(webView, if (step == "after") "after()" else "ask($step)") { write("step-$step", it) }
    }

    private fun note(event: String) {
        if (events.length() < 200) events.put("${System.currentTimeMillis()} $event")
        if (::files.isInitialized) File(files, "events.json").writeText(events.toString())
    }

    private fun write(name: String, page: Any) {
        File(files, "$name.json").writeText(JSONObject().put("page", page).put("events", events).toString())
    }

    /** Polls `read`, a JSON string or null, every half second until it is not null. */
    private fun poll(webView: WebView, read: String, done: (Any) -> Unit) {
        webView.evaluateJavascript(read) { value ->
            val text = runCatching { JSONArray("[$value]").get(0) }.getOrNull()
            if (text is String) done(runCatching { JSONObject(text) }.getOrElse { text })
            else ui.postDelayed({ poll(webView, read, done) }, 500)
        }
    }

    /** `shellDrive.<call>` of drive.js, its result once it settles. */
    private fun run(webView: WebView, call: String, done: (Any) -> Unit) {
        val slot = "__lab_" + call.filter { it.isLetterOrDigit() }
        webView.evaluateJavascript(
            "shellDrive.$call.then(r => globalThis.$slot = JSON.stringify(r), e => globalThis.$slot = JSON.stringify({error: String(e)}))",
            null,
        )
        poll(webView, "globalThis.$slot ?? null", done)
    }
}
