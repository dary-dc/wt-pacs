package net.wtpacs.shell_flutter

import android.content.Context
import android.content.Intent
import android.net.ConnectivityManager
import android.net.Network
import android.webkit.CookieManager
import android.webkit.WebView
import android.widget.Toast
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.StandardMessageCodec
import io.flutter.plugin.platform.PlatformView
import io.flutter.plugin.platform.PlatformViewFactory
import net.wtpacs.pagewhole.AssetServer
import net.wtpacs.pagewhole.Lab
import net.wtpacs.pagewhole.Relay
import org.json.JSONObject
import java.io.IOException
import java.security.SecureRandom
import net.wtpacs.pagewhole.MainActivity as Plain

/** The plain shell's web view and relay (lab/page-whole/android) as Flutter's platform view `viewer`: docs/app/evidence/shell-flutter.md. */
class MainActivity : FlutterActivity() {
    private var webView: WebView? = null
    private var server: AssetServer? = null
    private val networks by lazy { getSystemService(ConnectivityManager::class.java) }
    private val noticing = object : ConnectivityManager.NetworkCallback() {
        override fun onAvailable(network: Network) = Relay.networkChanged(network.networkHandle)
    }

    override fun configureFlutterEngine(engine: FlutterEngine) {
        super.configureFlutterEngine(engine)
        engine.platformViewsController.registry.registerViewFactory("viewer", object : PlatformViewFactory(StandardMessageCodec.INSTANCE) {
            override fun create(context: Context, id: Int, args: Any?): PlatformView {
                val view = webView ?: open()
                return object : PlatformView {
                    override fun getView() = view
                    override fun dispose() {}
                }
            }
        })
    }

    /** As the plain shell's onCreate, the web view made once a launch. */
    private fun open(): WebView {
        val key = ByteArray(16).also { SecureRandom().nextBytes(it) }.joinToString("") { "%02x".format(it) }
        val view = WebView(this).also { webView = it }
        val page = Lab.attach(this, view) ?: Plain.PAGE
        val transport = JSONObject(assets.open("wt/dev-transport.json").bufferedReader().readText())
        val network = networks.activeNetwork?.networkHandle ?: 0
        val port = Relay.start(transport.getString("wt_url"), transport.getString("cert_sha256"), key, network)
        if (port < 0) return view.also { end("The viewer's connection did not start.") }
        transport.put("client", "ws").put("ws_url", "ws://127.0.0.1:$port/?key=$key")
        val made = mapOf("/wt/dev-transport.json" to transport.toString().toByteArray())
        server = try {
            AssetServer(assets, Plain.PORT, key, made, Plain.HEADERS).also { it.start() }
        } catch (e: IOException) {
            return view.also { end("Another app holds the viewer's port ${Plain.PORT} (${e.message}).") }
        }
        networks.registerDefaultNetworkCallback(noticing)
        view.settings.javaScriptEnabled = true
        if (WebViewFeature.isFeatureSupported(WebViewFeature.MULTI_PROFILE) &&
            WebViewFeature.isFeatureSupported(WebViewFeature.CROSS_ORIGIN_ISOLATED_ALLOWLIST)
        ) WebViewCompat.getProfile(view).setCrossOriginIsolatedAllowlist(setOf(Plain.ORIGIN))
        CookieManager.getInstance().setCookie(Plain.ORIGIN, "key=$key; HttpOnly; Path=/") { view.loadUrl(Plain.ORIGIN + page) }
        return view
    }

    private fun end(why: String) {
        Toast.makeText(this, why, Toast.LENGTH_LONG).show()
        finish()
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        webView?.let { Lab.step(it, intent) }
    }

    override fun onDestroy() {
        if (server != null) networks.unregisterNetworkCallback(noticing)
        server?.close()
        Relay.stop()
        super.onDestroy()
    }
}
