package net.wtpacs.pagewhole

import android.app.Activity
import android.content.Intent
import android.net.ConnectivityManager
import android.net.Network
import android.os.Bundle
import android.webkit.CookieManager
import android.webkit.WebView
import android.widget.Toast
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import org.json.JSONObject
import java.io.IOException
import java.security.SecureRandom

/** The product's viewer page whole in a plain WebView, only its transport native: docs/app/evidence/page-whole-android.md. */
class MainActivity : Activity() {
    private lateinit var webView: WebView
    private var server: AssetServer? = null
    private var relayed = false
    private val networks by lazy { getSystemService(ConnectivityManager::class.java) }
    private val noticing = object : ConnectivityManager.NetworkCallback() {
        override fun onAvailable(network: Network) = Relay.networkChanged(network.networkHandle)
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val key = ByteArray(16).also { SecureRandom().nextBytes(it) }.joinToString("") { "%02x".format(it) }
        webView = WebView(this)
        val page = Lab.attach(this, webView) ?: PAGE
        val transport = Lab.server(intent) ?: JSONObject(assets.open("wt/dev-transport.json").bufferedReader().readText())
        var headers = HEADERS
        if (Lab.ownTransport(intent)) {
            transport.put("client", "ts")
            val upstream = transport.getString("wt_url").trimEnd('/')
            headers = HEADERS + (CSP to HEADERS.getValue(CSP).replace("connect-src 'self'", "connect-src 'self' $upstream"))
        } else {
            val network = networks.activeNetwork?.networkHandle ?: 0
            val port = Relay.start(transport.getString("wt_url"), transport.getString("cert_sha256"), key, network)
            if (port < 0) return end("The viewer's connection did not start.")
            relayed = true
            transport.put("client", "ws").put("ws_url", Lab.relayUrl(intent) ?: "ws://127.0.0.1:$port/?key=$key")
        }
        val made = mapOf("/wt/dev-transport.json" to transport.toString().toByteArray())
        server = try {
            AssetServer(assets, PORT, key, made, headers).also { it.start() }
        } catch (e: IOException) {
            return end("Another app holds the viewer's port $PORT (${e.message}).")
        }
        if (relayed) networks.registerDefaultNetworkCallback(noticing)
        webView.settings.javaScriptEnabled = true
        if (WebViewFeature.isFeatureSupported(WebViewFeature.MULTI_PROFILE) &&
            WebViewFeature.isFeatureSupported(WebViewFeature.CROSS_ORIGIN_ISOLATED_ALLOWLIST)
        ) WebViewCompat.getProfile(webView).setCrossOriginIsolatedAllowlist(setOf(ORIGIN))
        setContentView(webView)
        CookieManager.getInstance().setCookie(ORIGIN, "key=$key; HttpOnly; Path=/") { webView.loadUrl(ORIGIN + page) }
    }

    private fun end(why: String) {
        Toast.makeText(this, why, Toast.LENGTH_LONG).show()
        finish()
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        Lab.step(webView, intent)
    }

    override fun onDestroy() {
        if (relayed) networks.unregisterNetworkCallback(noticing)
        server?.close()
        if (relayed) Relay.stop()
        super.onDestroy()
    }

    companion object {
        /** The page's origin, and so its storage: the cache, IndexedDB and its settings stay only while this port does. */
        const val PORT = 47200
        const val ORIGIN = "http://127.0.0.1:$PORT"
        const val PAGE = "/client/viewer/index.html"
        const val CSP = "Content-Security-Policy"

        /** The product's host's headers (server/dev-server.py), Document-Isolation-Policy added, connect-src the relay alone. */
        val HEADERS = mapOf(
            "Cross-Origin-Opener-Policy" to "same-origin",
            "Cross-Origin-Embedder-Policy" to "require-corp",
            "Cross-Origin-Resource-Policy" to "same-origin",
            "Document-Isolation-Policy" to "isolate-and-require-corp",
            CSP to "default-src 'self'; script-src 'self' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; " +
                "img-src 'self' data:; connect-src 'self' ws://127.0.0.1:*; object-src 'none'; base-uri 'none'; " +
                "frame-ancestors 'none'; form-action 'none'",
        )
    }
}
