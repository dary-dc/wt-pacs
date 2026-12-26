package net.wtpacs.proxiedpage

import android.app.Activity
import android.os.Bundle
import android.util.Log
import android.webkit.WebView
import androidx.webkit.ProxyConfig
import androidx.webkit.ProxyController
import androidx.webkit.WebViewClientCompat
import androidx.webkit.WebViewFeature

/**
 * One WebView on `about:blank`, its proxy the extra `proxy` (`http://127.0.0.1:8118`) or none; lab/page-through-our-proxy/run.sh
 * navigates it over DevTools. Logs `proxy set` or `proxy none` under the tag `proxied-page` once the WebView may load.
 */
class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        WebView.setWebContentsDebuggingEnabled(true)
        val webView = WebView(this)
        webView.settings.javaScriptEnabled = true
        webView.settings.domStorageEnabled = true
        webView.keepScreenOn = true
        webView.webViewClient = WebViewClientCompat()
        setContentView(webView)
        val proxy = intent.getStringExtra("proxy")
        if (proxy == null) {
            Log.i(TAG, "proxy none")
            webView.loadUrl("about:blank")
            return
        }
        check(WebViewFeature.isFeatureSupported(WebViewFeature.PROXY_OVERRIDE)) { "PROXY_OVERRIDE not offered" }
        val config = ProxyConfig.Builder().addProxyRule(proxy).build()
        ProxyController.getInstance().setProxyOverride(config, mainExecutor) {
            Log.i(TAG, "proxy set $proxy")
            webView.loadUrl("about:blank")
        }
    }

    private companion object {
        const val TAG = "proxied-page"
    }
}
