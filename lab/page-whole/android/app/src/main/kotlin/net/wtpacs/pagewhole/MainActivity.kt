package net.wtpacs.pagewhole

import android.app.Activity
import android.content.Intent
import android.net.ConnectivityManager
import android.net.Network
import android.net.Uri
import android.os.Bundle
import android.view.ViewGroup
import android.webkit.CookieManager
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Toast
import androidx.webkit.SharedArrayBuffer
import androidx.webkit.WebMessageCompat
import androidx.webkit.WebMessagePortCompat
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import net.wtpacs.viewershell.Carrier
import net.wtpacs.viewershell.Native
import org.json.JSONObject
import java.io.IOException
import java.nio.ByteBuffer
import java.security.SecureRandom

/**
 * The product's viewer page whole in a plain WebView, only its transport native: docs/app/evidence/page-whole-android.md.
 * Its link is client/transport/ts/app-session.ts over the carrier (lab/viewer-shell/android/carrier): shared memory and
 * its journal where [sharedMemory] holds, else the message port; `link` (ws or wt) starts the loopback WebSocket or the
 * page's own WebTransport instead, and `link=port` the port though shared memory would hold.
 */
class MainActivity : Activity() {
    private lateinit var webView: WebView
    private var server: AssetServer? = null
    private var current: Carrier? = null
    private val networks by lazy { getSystemService(ConnectivityManager::class.java) }
    private val noticing = object : ConnectivityManager.NetworkCallback() {
        override fun onAvailable(network: Network) = Relay.networkChanged(network.networkHandle)
    }
    private lateinit var link: String
    /** What chose the link and what carried it, for the lab's rows. */
    val facts = JSONObject()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val key = ByteArray(16).also { SecureRandom().nextBytes(it) }.joinToString("") { "%02x".format(it) }
        webView = WebView(this)
        val page = Lab.attach(this, webView) ?: PAGE
        link = intent.getStringExtra("link") ?: "app"
        val transport = transport()
        var connect = "ws://127.0.0.1:*"
        when (link) {
            "ws" -> {
                val network = networks.activeNetwork?.networkHandle ?: 0
                val port = Relay.start(transport.getString("wt_url"), transport.getString("cert_sha256"), key, network)
                if (port < 0) return end("The viewer's connection did not start.")
                transport.put("client", "ws").put("ws_url", "ws://127.0.0.1:$port/?key=$key")
                networks.registerDefaultNetworkCallback(noticing)
            }
            "wt" -> {
                transport.put("client", "ts")
                connect = Uri.parse(transport.getString("wt_url")).let { "${it.scheme}://${it.authority}" }
            }
            else -> {
                if (!WebViewFeature.isFeatureSupported(WebViewFeature.DOCUMENT_START_SCRIPT)) return end("This web view cannot reach the viewer's connection.")
                WebViewCompat.addDocumentStartJavaScript(webView, Carrier.PORT_SCRIPT, setOf(ORIGIN))
                transport.put("client", "app").put("ws_url", "port:")
            }
        }
        val made = mapOf("/wt/dev-transport.json" to transport.toString().toByteArray())
        server = try {
            AssetServer(assets, PORT, key, made, headers("$connect ${Lab.post(intent)}".trim(), Lab.drop(intent) != "isolation")).also { it.start() }
        } catch (e: IOException) {
            return end("Another app holds the viewer's port $PORT (${e.message}).")
        }
        webView.settings.javaScriptEnabled = true
        facts.put("asked", link).put("allowlisted", Lab.drop(intent) != "allowlist" && allowlist())
        webView.webViewClient = object : WebViewClient() {
            private var finished = false

            override fun onReceivedHttpError(view: WebView, request: WebResourceRequest, response: WebResourceResponse) =
                Lab.note("http ${response.statusCode} ${request.url}")

            override fun onPageFinished(view: WebView, url: String) {
                if (finished) return
                finished = true
                Lab.loaded(webView, url)
                if (link != "ws" && link != "wt") givePort()
            }
        }
        setContentView(webView, ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, Lab.height(intent)))
        Lab.place(webView)
        CookieManager.getInstance().setCookie(ORIGIN, "key=$key; HttpOnly; Path=/") { webView.loadUrl(ORIGIN + page) }
    }

    /** The page's one origin on the allowlist, never "*": docs/app/evidence/page-kept-whole.md §1, isolation. */
    private fun allowlist(): Boolean {
        if (!WebViewFeature.isFeatureSupported(WebViewFeature.MULTI_PROFILE) ||
            !WebViewFeature.isFeatureSupported(WebViewFeature.CROSS_ORIGIN_ISOLATED_ALLOWLIST)
        ) return false
        return runCatching { WebViewCompat.getProfile(webView).setCrossOriginIsolatedAllowlist(setOf(ORIGIN)) }.isSuccess
    }

    /** Shared memory only when the web view offers it, the allowlist took the origin and the page says it is isolated. */
    private fun givePort() = webView.evaluateJavascript("crossOriginIsolated") { isolated ->
        val offered = WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_SHARED_ARRAY_BUFFER)
        val shared = offered && facts.getBoolean("allowlisted") && isolated == "true" && link != "port"
        facts.put("offered", offered).put("isolated", isolated == "true").put("link", if (shared) "journal" else "messages")
        val ring = if (shared) openRing() else 0L
        facts.put("ring", ring)
        val transport = transport()
        val (mine, theirs) = WebViewCompat.createWebMessageChannel(webView)
        mine.setWebMessageCallback(object : WebMessagePortCompat.WebMessageCallbackCompat() {
            override fun onMessage(port: WebMessagePortCompat, message: WebMessageCompat?) {
                // The page's word is untrusted input: anything not as expected is noted and dropped.
                val m = runCatching { JSONObject(message?.data ?: "") }.getOrNull() ?: return Lab.note("port: not a JSON object")
                when (m.optString("link")) {
                    "read" -> m.optInt("at", -1).let { at -> if (!Native.giveBack(ring, at)) Lab.note("port: a place given back that was not held: $at") }
                    "dial" -> {
                        val session = message?.ports?.firstOrNull() ?: return Lab.note("port: a dial brought no port")
                        current?.close()
                        current = Carrier(session, m.optString("url"), transport.getString("wt_url"), transport.getString("cert_sha256"),
                            ring, m.optInt("dial"), Lab::note)
                    }
                    else -> Lab.note("port: unknown ${m.optString("link")}")
                }
            }
        })
        WebViewCompat.postWebMessage(webView, WebMessageCompat("app-port", arrayOf(theirs)), Uri.parse(ORIGIN))
    }

    /** The ring and its journal, posted to the window before the port, as the page's start script reads them. */
    private fun openRing(): Long {
        val bytes = intent.getIntExtra("ringBytes", Carrier.RING_BYTES)
        fun posted(name: String, size: Int) = SharedArrayBuffer.allocate(name, size).also {
            WebViewCompat.postWebMessage(webView, WebMessageCompat(it), Uri.parse(ORIGIN))
        }.mapAndCreateByteBuffer().also { mappings += it }
        return Native.ringOpen(posted("carrier", bytes), posted("journal", Carrier.JOURNAL_BYTES))
    }

    private fun transport() = Lab.named(intent, JSONObject(assets.open("wt/dev-transport.json").bufferedReader().readText()))

    private fun end(why: String) {
        Toast.makeText(this, why, Toast.LENGTH_LONG).show()
        finish()
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        Lab.step(webView, intent)
    }

    override fun onDestroy() {
        current?.close()
        if (link == "ws" && server != null) networks.unregisterNetworkCallback(noticing)
        server?.close()
        if (link == "ws") Relay.stop()
        super.onDestroy()
    }

    companion object {
        /** The page's origin, and so its storage: the cache, IndexedDB and its settings stay only while this port does. */
        const val PORT = 47200
        const val ORIGIN = "http://127.0.0.1:$PORT"
        const val PAGE = "/client/viewer/index.html"
        /** Every ring's mapping, for the process's life: Rust writes what they name (Native.ringOpen). */
        private val mappings = mutableListOf<ByteBuffer>()

        /** The product's host's headers (server/dev-server.py), Document-Isolation-Policy added, connect-src the link's alone. */
        fun headers(connect: String, isolated: Boolean) = (if (isolated) mapOf(
            "Cross-Origin-Embedder-Policy" to "require-corp",
            "Document-Isolation-Policy" to "isolate-and-require-corp",
        ) else mapOf()) + mapOf(
            "Cross-Origin-Opener-Policy" to "same-origin",
            "Cross-Origin-Resource-Policy" to "same-origin",
            "Content-Security-Policy" to "default-src 'self'; script-src 'self' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; " +
                "img-src 'self' data:; connect-src 'self' $connect; object-src 'none'; base-uri 'none'; " +
                "frame-ancestors 'none'; form-action 'none'",
        )
    }
}
