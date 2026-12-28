package net.wtpacs.pagewhole

import android.content.Intent
import android.os.Handler
import android.os.Looper
import android.system.Os
import android.webkit.ConsoleMessage
import android.webkit.WebChromeClient
import android.webkit.WebView
import net.wtpacs.viewershell.Carrier
import net.wtpacs.viewershell.Native
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream

/**
 * The lab's visits, none of them the app's (lab/page-whole/android/run.sh). Started with `visit` (fill, on-demand, first,
 * return, hold, slow, rubbish or probe-session), it picks the page and writes files/<visit>.json once the page answers, with what carried the
 * frames; a later start with `step` (a slice, 1-based, or `after`) asks it and writes files/step-<step>.json. The relay's
 * stderr goes to files/relay.log, and what the page and the web view said to files/events.json.
 */
object Lab {
    private const val CHECK = "/client/viewer/index.html?check=1&deadline=300"
    private const val RESULT = "globalThis.__viewerResult ? JSON.stringify({result: __viewerResult, isolated: crossOriginIsolated}) : null"

    /** Eleven malformed messages and a stray buffer on the app's port as `viewerApp` resolves, before the page's worker takes the port. */
    private const val JUNK = "for (const j of ['', 'x', '{}', '[1]', '{\"link\":\"read\"}', '{\"link\":\"read\",\"at\":\"x\"}'," +
        " '{\"link\":\"read\",\"at\":-1}', '{\"link\":\"read\",\"at\":1e12}', '{\"link\":\"read\",\"at\":0}'," +
        " '{\"link\":\"dial\"}', '{\"link\":\"dial\",\"url\":7}']) port.postMessage(j); port.postMessage(new Uint8Array(16).buffer);"

    /** The downloader's decoders made `slow-decoder.js`, each decode `ms` late: the page's own hold on its shared memory. */
    private fun slow(ms: Int) = "{ const post = Worker.prototype.postMessage; Worker.prototype.postMessage = function (m, ...rest) {" +
        " if (m?.kind === 'start') m = { ...m, config: { ...m.config, decoderWorker: new URL('/lab/page-whole/android/slow-decoder.js?ms=$ms', location).href } };" +
        " return post.call(this, m, ...rest); }; }"

    /** The junk, then once frames arrive, for `s` seconds, random words over both shared memories, as any page could. */
    private fun rubbish(s: Int) = "viewerApp.then(({ port, ring, journal }) => { $JUNK let end = 0;" +
        " const r = () => Math.random() * 2 ** 32 >>> 0, words = [ring, journal].filter(Boolean).map((b) => new Uint32Array(b));" +
        " (function tick() { if (!end) { if (!/received [1-9]/.test(document.getElementById('status')?.textContent ?? '')) return setTimeout(tick, 20);" +
        "  end = performance.now() + ${s * 1000}; } if (performance.now() > end) return;" +
        "  for (const w of words) for (let i = 0; i < 64; i++) w[i < 8 ? i : r() % w.length] = r(); setTimeout(tick, 20); })(); })"

    /** The junk, then a dial of its own and, 0.5 s later, a buffer on that session's port. */
    private const val PROBE_SESSION = "viewerApp.then(({ port }) => { $JUNK const c = new MessageChannel();" +
        " port.postMessage(JSON.stringify({ link: 'dial', url: '' }), [c.port2]); setTimeout(() => c.port1.postMessage(new Uint8Array(16).buffer), 500); })"

    private val ui = Handler(Looper.getMainLooper())
    private val events = JSONArray()
    private lateinit var files: File
    private lateinit var app: MainActivity
    private var visit: String? = null
    private val counts = JSONArray()

    fun attach(activity: MainActivity, webView: WebView): String? {
        visit = activity.intent.getStringExtra("visit") ?: return null
        app = activity
        files = activity.filesDir
        Os.dup2(FileOutputStream(File(files, "relay.log"), true).fd, 2)
        WebView.setWebContentsDebuggingEnabled(true)
        webView.webChromeClient = object : WebChromeClient() {
            override fun onConsoleMessage(m: ConsoleMessage): Boolean {
                note("console ${m.messageLevel()} ${m.sourceId()}:${m.lineNumber()} ${m.message()}")
                return true
            }
        }
        note("visit $visit")
        sample()
        return when (visit) {
            "fill", "hold", "slow" -> CHECK
            "rubbish", "probe-session" -> "/client/viewer/index.html?check=1&deadline=90"
            "on-demand" -> "$CHECK&preset=on-demand"
            else -> "/client/viewer/index.html?preset=on-demand"
        }
    }

    /** A lab visit's lever on the link's choice: `allowlist` left unset, or the page served without `isolation`. */
    fun drop(intent: Intent): String? = intent.getStringExtra("visit")?.let { intent.getStringExtra("drop") }

    /** Before the app gives its port, so a lab script is in place when the page's link starts. */
    fun loaded(webView: WebView, url: String) {
        val visit = visit ?: return
        note("loaded $url")
        when (visit) {
            "hold" -> Carrier.holdFirstWakeMs = app.intent.getIntExtra("holdS", 20) * 1000L
            "slow" -> webView.evaluateJavascript(slow(app.intent.getIntExtra("decodeMs", 5000)), null)
            "rubbish" -> webView.evaluateJavascript(rubbish(app.intent.getIntExtra("rubbishS", 10)), null)
            "probe-session" -> webView.evaluateJavascript(PROBE_SESSION, null)
        }
        if (visit in listOf("fill", "on-demand", "hold", "slow", "rubbish", "probe-session")) return poll(webView, RESULT) { write(visit, it) }
        webView.evaluateJavascript(app.assets.open("drive.js").bufferedReader().readText(), null)
        run(webView, if (visit == "return") "before()" else "first()") { write(visit, it) }
    }

    fun step(webView: WebView, intent: Intent) {
        val step = intent.getStringExtra("step") ?: return
        note("step $step")
        run(webView, if (step == "after") "after()" else "ask($step)") { write("step-$step", it) }
    }

    fun note(event: String) {
        if (events.length() < 200) events.put("${System.currentTimeMillis()} $event")
        if (::files.isInitialized) File(files, "events.json").writeText(events.toString())
    }

    /** The ring's counts each second, the last 600: when the memory filled, the writer waited and went on. */
    private fun sample() {
        val ring = app.facts.optLong("ring")
        if (ring != 0L && counts.length() < 600) counts.put(JSONArray().put(System.currentTimeMillis()).put(JSONObject(Native.ringCounts(ring))))
        ui.postDelayed(::sample, 1000)
    }

    /** What carried the frames, beside the label asked: the ring's counts and the messages posted on the session's port. */
    private fun carried(): JSONObject {
        val ring = app.facts.optLong("ring")
        return JSONObject(app.facts.toString())
            .put("ringCounts", if (ring == 0L) JSONObject.NULL else JSONObject(Native.ringCounts(ring)))
            .put("postedTexts", Carrier.texts.get()).put("postedArrays", Carrier.arrays.get()).put("countsBySecond", counts)
    }

    private fun write(name: String, page: Any) {
        File(files, "$name.json").writeText(JSONObject().put("page", page).put("carried", carried()).put("events", events).toString())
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
