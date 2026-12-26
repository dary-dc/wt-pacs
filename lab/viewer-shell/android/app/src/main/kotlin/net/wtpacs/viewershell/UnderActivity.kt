package net.wtpacs.viewershell

import android.app.Activity
import android.graphics.Color
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.util.Log
import android.view.MotionEvent
import android.view.SurfaceHolder
import android.view.SurfaceView
import android.view.View
import android.view.WindowInsets
import android.view.WindowInsetsController
import android.webkit.ConsoleMessage
import android.webkit.WebChromeClient
import android.webkit.WebView
import android.widget.FrameLayout
import androidx.webkit.WebViewClientCompat
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.util.concurrent.FutureTask

/**
 * The page's slice controls in a transparent WebView over a SurfaceView the native client paints:
 * docs/native/evidence/paint-under-page.md. Extras `wt` (the server's URL as the emulator reaches it; absent, the
 * bundle in the app's assets), `opaque` and `drop` (the check's mutants), `timed` (no drive: the phone's fingers, the
 * page's paint when `arm` is `page`); writes files/<mark>.json and .rgba at each of the page's marks.
 */
class UnderActivity : Activity(), SurfaceHolder.Callback {
    private lateinit var picture: SurfaceView
    private lateinit var webView: WebView
    private lateinit var server: AssetServer
    private var painter = 0L
    private var opened: Any = JSONObject.NULL
    private val counts = linkedMapOf("messages" to 0, "shows" to 0, "painted" to 0, "dropped" to 0, "away" to 0, "repaints" to 0)
    private val events = JSONArray()
    private var current = 0
    private var repainted: Any = JSONObject.NULL
    private var active = false
    private var attached = false
    private var back = false
    private var returning = false
    private var opaque = false
    private var drop = 0
    private var timed = false
    private var arm = "app"
    private val ui = Handler(Looper.getMainLooper())
    /** Each touch the window took: action, its event time and when it was dispatched, ns of `System.nanoTime` (the uptime clock). */
    private val touches = JSONArray()
    /** Each show the app took in a timed visit: frame, when it arrived and when its paint returned, ns of the same clock. */
    private val shown = JSONArray()
    private val extra = JSONObject()

    private fun note(event: String) {
        events.put("${System.currentTimeMillis()} $event")
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        opaque = intent.getBooleanExtra("opaque", false)
        drop = intent.getIntExtra("drop", 0)
        timed = intent.getBooleanExtra("timed", false)
        arm = intent.getStringExtra("arm") ?: "app"
        filesDir.listFiles()?.forEach { it.delete() }
        WebView.setWebContentsDebuggingEnabled(true)
        server = AssetServer(assets, MainActivity.PORT, MainActivity.HEADERS, ::frame).also { it.start() }
        picture = SurfaceView(this)
        picture.holder.addCallback(this)
        webView = WebView(this)
        webView.settings.javaScriptEnabled = true
        webView.keepScreenOn = true
        if (!opaque) webView.setBackgroundColor(Color.TRANSPARENT)
        extra.put("isolated", MainActivity.isolate(webView))
        webView.webViewClient = object : WebViewClientCompat() {}
        webView.webChromeClient = object : WebChromeClient() {
            override fun onConsoleMessage(m: ConsoleMessage): Boolean {
                Log.i("under", "${m.messageLevel()} ${m.sourceId()}:${m.lineNumber()} ${m.message()}")
                return true
            }
        }
        if (WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_LISTENER)) {
            WebViewCompat.addWebMessageListener(webView, "under", setOf(MainActivity.ORIGIN)) { _, message, _, _, reply ->
                reply.postMessage(answer(JSONObject(message.data ?: "{}")).toString())
            }
        } else note("WEB_MESSAGE_LISTENER not offered")
        setContentView(FrameLayout(this).apply {
            addView(picture, FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT))
            addView(webView, FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT))
        })
        note("create")
    }

    /** The system bars hidden, so the screen is the app's from edge to edge. */
    private fun fullScreen() {
        if (Build.VERSION.SDK_INT < 30) return
        window.insetsController?.apply {
            hide(WindowInsets.Type.systemBars())
            systemBarsBehavior = WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        }
    }


    /** `/frames/<i>`: frame i's samples for the page that paints them itself, taken on the main thread as the painter asks. */
    private fun frame(path: String): ByteArray? {
        val i = path.removePrefix("/frames/").takeIf { it != path }?.toIntOrNull() ?: return null
        val task = FutureTask<ByteArray?> { if (painter == 0L) null else Painter.samples(painter, i) }
        ui.post(task)
        return task.get()
    }

    override fun dispatchTouchEvent(ev: MotionEvent): Boolean {
        val at = if (Build.VERSION.SDK_INT >= 34) ev.eventTimeNanos else ev.eventTime * 1_000_000
        touches.put(JSONArray().put(ev.actionMasked).put(at).put(System.nanoTime()).put(ev.y.toDouble()))
        return super.dispatchTouchEvent(ev)
    }

    override fun surfaceCreated(holder: SurfaceHolder) = note("surface created")

    override fun surfaceChanged(holder: SurfaceHolder, format: Int, width: Int, height: Int) {
        note("surface changed $width x $height")
        if (painter == 0L) return open(holder, width, height)
        attached = false
        val refused = Painter.attach(painter, holder.surface, width, height)
        if (refused != null) return note("attach refused: $refused")
        attached = true
        returned()
    }

    /** The painter lets the surface go before this returns, as `SurfaceHolder.Callback.surfaceDestroyed` asks. */
    override fun surfaceDestroyed(holder: SurfaceHolder) {
        attached = false
        if (painter != 0L) Painter.detach(painter)
        note("surface destroyed")
    }

    private fun open(holder: SurfaceHolder, width: Int, height: Int) {
        val metadata = assets.open("series/metadata").bufferedReader().readText()
        val wt = intent.getStringExtra("wt")
        val url = wt ?: bundle()
        val cert = if (wt == null) "" else JSONObject(assets.open("wt/dev-transport.json").bufferedReader().readText()).getString("cert_sha256")
        val scale = resources.displayMetrics.density.toDouble()
        val error = arrayOfNulls<String>(1)
        painter = Painter.open(holder.surface, width, height, scale, url, cert, metadata, error)
        opened = if (painter == 0L) JSONObject().put("error", error[0]) else JSONObject().put("width", width).put("height", height).put("scale", scale)
        attached = painter != 0L
        note("painter ${if (painter == 0L) "failed" else "open"}")
        note("load")
        if (painter != 0L && timed) Painter.checking(painter, false)
        val query = if (timed) "timed=1&arm=$arm" else "drive=1"
        webView.loadUrl("${MainActivity.ORIGIN}/lab/viewer-shell/under/index.html?$query")
    }

    /** The bundle in the app's assets, copied where the painter can open it by path. */
    private fun bundle(): String {
        val f = File(filesDir, "series.sbnd")
        assets.open("series/series.sbnd").use { from -> f.outputStream().use { from.copyTo(it) } }
        return "file:${f.path}"
    }

    override fun onPause() {
        super.onPause()
        active = false
        returning = back
        note("pause")
    }

    override fun onResume() {
        super.onResume()
        fullScreen()
        active = true
        note("resume")
        returned()
    }

    /** Once back, resumed and on a surface again: the shown frame painted again, then the page's return gesture. */
    private fun returned() {
        if (!returning || !active || !attached) return
        returning = false
        counts["repaints"] = counts.getValue("repaints") + 1
        repainted = paint(current)
        webView.evaluateJavascript("globalThis.underReturn?.()", null)
    }

    /** The painter stops while the app is not resumed, as on iOS: docs/native/evidence/paint-under-page.md §The way. */
    private fun paint(index: Int): JSONObject {
        if (painter == 0L) return JSONObject().put("frame", index).put("painted", false).put("reason", "no painter")
        if (!active) {
            counts["away"] = counts.getValue("away") + 1
            return JSONObject().put("frame", index).put("painted", false).put("reason", "away")
        }
        return JSONObject(Painter.show(painter, index))
    }

    private fun state(): JSONObject = if (painter == 0L) JSONObject() else JSONObject(Painter.state(painter))

    private fun answer(body: JSONObject): Any {
        counts["messages"] = counts.getValue("messages") + 1
        if (body.has("show")) {
            val i = body.getInt("show")
            counts["shows"] = counts.getValue("shows") + 1
            current = i
            val came = System.nanoTime()
            if (drop > 0 && counts.getValue("shows") % drop == 0) {
                counts["dropped"] = counts.getValue("dropped") + 1
                return JSONObject().put("frame", i).put("painted", true).put("differing", 0)
            }
            val r = paint(i)
            if (r.optBoolean("painted")) counts["painted"] = counts.getValue("painted") + 1
            if (timed) shown.put(JSONArray().put(i).put(came).put(System.nanoTime()))
            return r
        }
        if (body.has("state")) return state().put("opened", opened)
        if (body.has("under")) {
            picture.visibility = if (body.getBoolean("under")) View.VISIBLE else View.GONE
            return true
        }
        if (body.has("mark")) {
            val mark = body.getString("mark")
            if (painter != 0L) Painter.save(painter, File(filesDir, "$mark.rgba").path)
            val bars = window.decorView.rootWindowInsets?.getInsets(WindowInsets.Type.systemBars())
            val native = JSONObject().put("counts", JSONObject(counts as Map<*, *>)).put("events", events).put("state", state())
                .put("opened", opened).put("repainted", repainted).put("opaque", opaque).put("drop", drop)
                .put("bars", JSONObject().put("top", bars?.top ?: JSONObject.NULL).put("bottom", bars?.bottom ?: JSONObject.NULL))
                .put("device", "${Build.MANUFACTURER} ${Build.MODEL}").put("sdkInt", Build.VERSION.SDK_INT)
                .put("webView", WebViewCompat.getCurrentWebViewPackage(this)?.let { "${it.packageName} ${it.versionName}" })
                .put("arm", arm).put("timed", timed).put("touches", touches).put("shown", shown).put("extra", extra)
                .put("refresh", window.decorView.display?.refreshRate)
            val record = JSONObject().put("page", body.opt("page")).put("native", native)
            File(filesDir, "$mark.json.part").writeText(record.toString())
            File(filesDir, "$mark.json.part").renameTo(File(filesDir, "$mark.json"))
            back = !timed
            return true
        }
        return JSONObject().put("error", "unknown message")
    }

    override fun onDestroy() {
        server.close()
        super.onDestroy()
    }
}
