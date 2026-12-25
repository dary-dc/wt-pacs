package net.wtpacs.viewershell

import android.app.Activity
import android.graphics.Color
import android.net.ConnectivityManager
import android.net.Network
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.SurfaceHolder
import android.view.SurfaceView
import android.view.WindowInsets
import android.view.WindowInsetsController
import android.webkit.WebView
import android.widget.FrameLayout
import androidx.webkit.JavaScriptReplyProxy
import androidx.webkit.WebViewClientCompat
import androidx.webkit.WebViewCompat
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/**
 * The release's viewer in a transparent WebView, its view held by the native client below it in a SurfaceView at the
 * picture's rectangle: docs/native/evidence/under-page-whole.md. Extras `page` (the link's query), `wtExact` (the exact
 * series' server), `opaque`, `drop` and `unwired` (the check's mutants); writes files/<mark>.json and .rgba at each of the page's marks.
 */
class WholeActivity : Activity(), SurfaceHolder.Callback {
    private lateinit var picture: SurfaceView
    private lateinit var webView: WebView
    private lateinit var server: AssetServer
    private val main = Handler(Looper.getMainLooper())
    private var painter = 0L
    private var proxy: JavaScriptReplyProxy? = null
    private var opened: Any = JSONObject.NULL
    private val counts = linkedMapOf("received" to 0, "sent" to 0, "shows" to 0, "dropped" to 0, "repaints" to 0)
    private val events = JSONArray()
    private var repainted: Any = JSONObject.NULL
    private var active = false
    private var attached = false
    private var back = false
    private var returning = false
    private var opaque = false
    private var drop = 0
    private var network: Network? = null
    private val networks = object : ConnectivityManager.NetworkCallback() {
        override fun onAvailable(n: Network) {
            main.post { networkAvailable(n) }
        }
    }

    private fun note(event: String) {
        events.put("${System.currentTimeMillis()} $event")
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        opaque = intent.getBooleanExtra("opaque", false)
        drop = intent.getIntExtra("drop", 0)
        if (!intent.getBooleanExtra("unwired", false)) getSystemService(ConnectivityManager::class.java).registerDefaultNetworkCallback(networks)
        filesDir.listFiles()?.forEach { it.delete() }
        WebView.setWebContentsDebuggingEnabled(true)
        server = AssetServer(assets, MainActivity.PORT, emptyMap()).also { it.start() }
        picture = SurfaceView(this)
        picture.holder.addCallback(this)
        webView = WebView(this)
        webView.settings.javaScriptEnabled = true
        webView.settings.domStorageEnabled = true
        webView.keepScreenOn = true
        if (!opaque) webView.setBackgroundColor(Color.TRANSPARENT)
        webView.webViewClient = object : WebViewClientCompat() {}
        WebViewCompat.addWebMessageListener(webView, "appViewLink", setOf(MainActivity.ORIGIN)) { _, message, _, _, reply ->
            proxy = reply
            answer(JSONObject(message.data ?: "{}"))
        }
        setContentView(FrameLayout(this).apply {
            addView(picture, FrameLayout.LayoutParams(1, 1))
            addView(webView, FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT))
        })
        note("create")
    }

    private fun fullScreen() {
        if (Build.VERSION.SDK_INT < 30) return
        window.insetsController?.apply {
            hide(WindowInsets.Type.systemBars())
            systemBarsBehavior = WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        }
    }

    /** The first default network is the one the view dials on; each one after it, the view's sessions dial again. */
    private fun networkAvailable(n: Network) {
        val was = network
        network = n
        if (was == null || was == n) return
        note("network $was to $n")
        if (painter != 0L) send(Painter.message(painter, JSONObject().put("kind", "network").toString()))
    }

    override fun surfaceCreated(holder: SurfaceHolder) = note("surface created")

    override fun surfaceChanged(holder: SurfaceHolder, format: Int, width: Int, height: Int) {
        note("surface changed $width x $height")
        if (painter == 0L) return open(holder, width, height)
        attached = false
        val refused = Painter.attach(painter, holder.surface, width, height)
        if (refused != null) return note("attach refused: $refused")
        attached = true
        if (returning) returned() else if (active) send(Painter.active(painter, true))
    }

    override fun surfaceDestroyed(holder: SurfaceHolder) {
        attached = false
        if (painter != 0L) Painter.detach(painter)
        note("surface destroyed")
    }

    /** The painter on its first surface, no series yet: the page's view connects it. */
    private fun open(holder: SurfaceHolder, width: Int, height: Int) {
        val scale = resources.displayMetrics.density.toDouble()
        val error = arrayOfNulls<String>(1)
        painter = Painter.open(holder.surface, width, height, scale, "", "", "{}", error)
        opened = if (painter == 0L) JSONObject().put("error", error[0]) else JSONObject().put("width", width).put("height", height).put("scale", scale)
        attached = painter != 0L
        note("painter ${if (painter == 0L) "failed" else "open"}")
        webView.loadUrl("${MainActivity.ORIGIN}/client/viewer/index.html?drive=1${intent.getStringExtra("page") ?: ""}")
        poll()
    }

    /** The app's view's own news (frames landed, progress, failures), sent to the page as it comes. */
    private fun poll() {
        if (painter != 0L && active) send(Painter.poll(painter))
        main.postDelayed(::poll, 100)
    }

    private fun send(messages: String) {
        if (messages == "[]") return
        counts["sent"] = counts.getValue("sent") + 1
        proxy?.postMessage(messages)
    }

    override fun onPause() {
        super.onPause()
        active = false
        returning = back
        if (painter != 0L) send(Painter.active(painter, false))
        note("pause")
    }

    override fun onResume() {
        super.onResume()
        fullScreen()
        active = true
        note("resume")
        returned()
    }

    /** Once back, resumed and on a surface again: the shown slice painted again, then the page's return gesture. */
    private fun returned() {
        if (!returning || !active || !attached) return
        returning = false
        counts["repaints"] = counts.getValue("repaints") + 1
        val r = Painter.active(painter, true)
        repainted = JSONArray(r)
        send(r)
        webView.evaluateJavascript("globalThis.wholeReturn?.()", null)
    }

    /** The picture's rectangle on the page, CSS px, as the SurfaceView's place in physical px. */
    private fun place(rect: JSONObject) {
        val dpr = rect.optDouble("dpr", resources.displayMetrics.density.toDouble())
        val px = { k: String -> Math.round(rect.optDouble(k, 0.0) * dpr).toInt() }
        picture.layoutParams = FrameLayout.LayoutParams(px("width").coerceAtLeast(1), px("height").coerceAtLeast(1)).apply {
            leftMargin = px("left")
            topMargin = px("top")
        }
    }

    private fun answer(m: JSONObject) {
        counts["received"] = counts.getValue("received") + 1
        when (m.optString("kind")) {
            "lab" -> return lab(m)
            "size" -> place(m.getJSONObject("rect"))
            "connect" -> m.put("exactUrl", intent.getStringExtra("wtExact") ?: "")
            "show" -> {
                counts["shows"] = counts.getValue("shows") + 1
                if (drop > 0 && counts.getValue("shows") % drop == 0) {
                    counts["dropped"] = counts.getValue("dropped") + 1
                    return send(JSONArray().put(JSONObject().put("event", "shown").put("i", m.getInt("i")).put("painted", true).put("differing", 0)).toString())
                }
            }
        }
        if (painter == 0L) return send(JSONArray().put(JSONObject().put("event", "failed").put("scope", "worker").put("reason", "no painter: $opened")).toString())
        send(Painter.message(painter, m.toString()))
    }

    private fun lab(m: JSONObject) {
        val mark = m.getString("mark")
        if (painter != 0L) Painter.save(painter, File(filesDir, "$mark.rgba").path)
        val at = IntArray(2).also { picture.getLocationOnScreen(it) }
        val bars = window.decorView.rootWindowInsets?.getInsets(WindowInsets.Type.systemBars())
        val native = JSONObject().put("counts", JSONObject(counts as Map<*, *>)).put("events", events)
            .put("state", if (painter == 0L) JSONObject.NULL else JSONObject(Painter.wholeState(painter)))
            .put("surface", JSONObject().put("left", at[0]).put("top", at[1]).put("width", picture.width).put("height", picture.height))
            .put("opened", opened).put("repainted", repainted).put("opaque", opaque).put("drop", drop).put("at", System.currentTimeMillis())
            .put("bars", JSONObject().put("top", bars?.top ?: JSONObject.NULL).put("bottom", bars?.bottom ?: JSONObject.NULL))
            .put("asked", JSONArray(server.asked.toList()))
            .put("device", "${Build.MANUFACTURER} ${Build.MODEL}").put("sdkInt", Build.VERSION.SDK_INT)
            .put("webView", WebViewCompat.getCurrentWebViewPackage(this)?.let { "${it.packageName} ${it.versionName}" })
        val record = JSONObject().put("page", m.opt("page")).put("native", native)
        File(filesDir, "$mark.json.part").writeText(record.toString())
        File(filesDir, "$mark.json.part").renameTo(File(filesDir, "$mark.json"))
        if (mark == "before") back = true
    }

    override fun onDestroy() {
        main.removeCallbacksAndMessages(null)
        if (!intent.getBooleanExtra("unwired", false)) getSystemService(ConnectivityManager::class.java).unregisterNetworkCallback(networks)
        server.close()
        super.onDestroy()
    }
}
