package net.wtpacs.shellcapacitor

import android.content.Intent
import android.net.ConnectivityManager
import android.net.Network
import android.os.Bundle
import android.webkit.CookieManager
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Toast
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import com.getcapacitor.Bridge
import com.getcapacitor.BridgeActivity
import com.getcapacitor.BridgeWebViewClient
import net.wtpacs.pagewhole.AssetServer
import net.wtpacs.pagewhole.Lab
import net.wtpacs.pagewhole.Relay
import org.json.JSONObject
import java.io.ByteArrayInputStream
import java.io.File
import java.io.IOException
import java.security.SecureRandom
import net.wtpacs.pagewhole.MainActivity as Plain

/**
 * The plain shell's relay (lab/page-whole/android) under Capacitor's own web view and local server; with the extra
 * `serve=loopback`, the plain shell's page server instead: docs/app/evidence/shell-capacitor.md.
 */
class MainActivity : BridgeActivity() {
    private var server: AssetServer? = null
    private var noticed = false
    private val networks by lazy { getSystemService(ConnectivityManager::class.java) }
    private val noticing = object : ConnectivityManager.NetworkCallback() {
        override fun onAvailable(network: Network) = Relay.networkChanged(network.networkHandle)
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val view = bridge.webView
        val page = Lab.attach(this, view) ?: Plain.PAGE
        val lab = view.webViewClient.takeIf { intent.hasExtra("visit") }
        val key = ByteArray(16).also { SecureRandom().nextBytes(it) }.joinToString("") { "%02x".format(it) }
        val transport = JSONObject(assets.open("public/wt/dev-transport.json").bufferedReader().readText())
        val port = Relay.start(transport.getString("wt_url"), transport.getString("cert_sha256"), key, networks.activeNetwork?.networkHandle ?: 0)
        if (port < 0) return end("The viewer's connection did not start.")
        transport.put("client", "ws").put("ws_url", "ws://127.0.0.1:$port/?key=$key")
        val made = mapOf(
            "/wt/dev-transport.json" to transport.toString().toByteArray(),
            "/series/metadata" to assets.open("public/series/metadata").use { it.readBytes() },
        )
        bridge.setWebViewClient(Answers(bridge, made, lab))
        networks.registerDefaultNetworkCallback(noticing)
        noticed = true
        if (intent.getStringExtra("serve") != "loopback") return view.loadUrl(bridge.localUrl + page)
        server = try {
            AssetServer(assets, Plain.PORT, key, made, Plain.HEADERS).also { it.start() }
        } catch (e: IOException) {
            return end("Another app holds the viewer's port ${Plain.PORT} (${e.message}).")
        }
        if (WebViewFeature.isFeatureSupported(WebViewFeature.MULTI_PROFILE) &&
            WebViewFeature.isFeatureSupported(WebViewFeature.CROSS_ORIGIN_ISOLATED_ALLOWLIST)
        ) WebViewCompat.getProfile(view).setCrossOriginIsolatedAllowlist(setOf(Plain.ORIGIN))
        CookieManager.getInstance().setCookie(Plain.ORIGIN, "key=$key; HttpOnly; Path=/") { view.loadUrl(Plain.ORIGIN + page) }
    }

    /** The launch's transport file and the extensionless metadata, which Capacitor's server would answer with index.html. */
    private inner class Answers(bridge: Bridge, private val made: Map<String, ByteArray>, private val lab: WebViewClient?) :
        BridgeWebViewClient(bridge) {
        override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? {
            if (request.url.host != "localhost") return super.shouldInterceptRequest(view, request)
            val body = made[request.url.path] ?: return super.shouldInterceptRequest(view, request)
            return WebResourceResponse("application/json", null, ByteArrayInputStream(body))
        }

        override fun onPageFinished(view: WebView, url: String) {
            super.onPageFinished(view, url)
            if (!url.contains(Plain.PAGE)) return
            lab?.onPageFinished(view, url)
            view.evaluateJavascript("JSON.stringify({origin: location.origin, secure: isSecureContext})") {
                File(filesDir, "origin.json").writeText(JSONObject().put("page", it).toString())
            }
        }

        override fun onReceivedHttpError(view: WebView, request: WebResourceRequest, response: WebResourceResponse) {
            super.onReceivedHttpError(view, request, response)
            lab?.onReceivedHttpError(view, request, response)
        }
    }

    private fun end(why: String) {
        Toast.makeText(this, why, Toast.LENGTH_LONG).show()
        finish()
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        if (bridge != null) Lab.step(bridge.webView, intent)
    }

    override fun onDestroy() {
        if (noticed) networks.unregisterNetworkCallback(noticing)
        server?.close()
        Relay.stop()
        super.onDestroy()
    }
}
