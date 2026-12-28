package net.wtpacs.pagewhole

import android.content.Intent
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.system.Os
import android.webkit.ConsoleMessage
import android.webkit.WebChromeClient
import android.view.ViewGroup
import android.view.WindowInsets
import android.webkit.WebView
import net.wtpacs.viewershell.Carrier
import net.wtpacs.viewershell.Native
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream
import java.nio.ByteBuffer
import kotlin.concurrent.thread

/**
 * The lab's visits, none of them the app's (lab/page-whole/android/run.sh). Started with `visit` (fill, on-demand, first,
 * return, hold, slow, rubbish, probe-session, whole or cost), it picks the page and writes files/<visit>.json once the
 * page answers, with what carried the frames; a later start with `step` (a slice, 1-based, `after` or `carried`) asks it
 * and writes files/step-<step>.json. The relay's stderr goes to files/relay.log, and what the page and the web view said
 * to files/events.json. Files are the app's external ones, which adb reads from a release build too.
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
        files = activity.getExternalFilesDir(null)!!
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
        burn(activity.intent.getIntExtra("burnMsPerS", 0), activity.intent.getIntExtra("burnMiB", 0))
        return when (visit) {
            "fill", "hold", "slow" -> CHECK
            "rubbish", "probe-session" -> "/client/viewer/index.html?check=1&deadline=90"
            "on-demand" -> "$CHECK&preset=on-demand"
            // lab/page-whole/phone/run.sh names the rest of the page: the collector it posts to, the fill's bytes.
            "whole" -> "/client/viewer/index.html?" + activity.intent.getStringExtra("query")
            "cost" -> "/lab/link-total-cost/index.html?" + activity.intent.getStringExtra("query")
            else -> "/client/viewer/index.html?preset=on-demand"
        }
    }

    /** The series' server a lab start names (`wt_url`, `cert_sha256`) in place of the one built in. */
    fun named(intent: Intent, transport: JSONObject): JSONObject {
        if (visit == null) return transport
        for (k in listOf("wt_url", "cert_sha256")) intent.getStringExtra(k)?.let { transport.put(k, it) }
        return transport
    }

    /** Where the page may post its lab result, beside its link: lab/page-whole/phone/collect.py. */
    fun post(intent: Intent): String = intent.getStringExtra("post")?.takeIf { visit != null } ?: ""

    /** The web view's height in pixels, so its canvas is the browser's: docs/app/evidence/links-on-a-phone.md §Fairness. */
    fun height(intent: Intent): Int = intent.getIntExtra("heightPx", 0).takeIf { visit != null && it > 0 } ?: ViewGroup.LayoutParams.MATCH_PARENT

    /** With `heightPx`, the web view below the status bar and given no insets, as the browser's page is: §Fairness. */
    fun place(webView: WebView) {
        if (visit == null || app.intent.getIntExtra("heightPx", 0) <= 0 || Build.VERSION.SDK_INT < 30) return
        webView.setOnApplyWindowInsetsListener { v, insets ->
            (v.layoutParams as ViewGroup.MarginLayoutParams).topMargin = insets.getInsets(WindowInsets.Type.systemBars()).top
            v.requestLayout()
            WindowInsets.CONSUMED
        }
    }

    /** The sensitivity arm's known cost: `msPerS` of one thread's processor each second, and `mib` held and touched. */
    private fun burn(msPerS: Int, mib: Int) {
        if (msPerS <= 0 && mib <= 0) return
        thread(isDaemon = true, name = "lab-burn") {
            val held = ByteBuffer.allocateDirect(mib shl 20)
            for (i in 0 until held.capacity() step 4096) held.put(i, 1)
            burnHeld = held
            val start = SystemClock.currentThreadTimeMillis()
            var tick = SystemClock.uptimeMillis()
            while (true) {
                val until = SystemClock.currentThreadTimeMillis() + msPerS / 10
                while (SystemClock.currentThreadTimeMillis() < until) Unit
                burnedMs = SystemClock.currentThreadTimeMillis() - start
                tick += 100
                SystemClock.sleep(maxOf(0, tick - SystemClock.uptimeMillis()))
            }
        }
    }

    @Volatile private var burnedMs = 0L
    private var burnHeld: ByteBuffer? = null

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
        if (visit == "cost") return poll(webView, "globalThis.__linkCost ? JSON.stringify(__linkCost) : null") { write(visit, it) }
        if (visit == "whole") return
        webView.evaluateJavascript(app.assets.open("drive.js").bufferedReader().readText(), null)
        run(webView, if (visit == "return") "before()" else "first()") { write(visit, it) }
    }

    fun step(webView: WebView, intent: Intent) {
        val step = intent.getStringExtra("step") ?: return
        note("step $step")
        if (step == "carried") return write("step-carried", step)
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
            .put("burnedMs", burnedMs).put("burnMiB", (burnHeld?.capacity() ?: 0) shr 20)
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
