package net.wtpacs.viewertauri

import android.os.Bundle
import android.webkit.WebView
import androidx.activity.enableEdgeToEdge
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import java.io.File

class MainActivity : TauriActivity() {
  override fun onCreate(savedInstanceState: Bundle?) {
    enableEdgeToEdge()
    super.onCreate(savedInstanceState)
  }

  /** Before the first load (wry's WryActivity.setWebView): both page origins made cross-origin isolated where the WebView offers it. */
  override fun onWebViewCreate(webView: WebView) {
    WebView.setWebContentsDebuggingEnabled(true)
    val allowlist = if (!WebViewFeature.isFeatureSupported(WebViewFeature.MULTI_PROFILE) ||
      !WebViewFeature.isFeatureSupported(WebViewFeature.CROSS_ORIGIN_ISOLATED_ALLOWLIST)
    ) "not supported" else runCatching {
      WebViewCompat.getProfile(webView).setCrossOriginIsolatedAllowlist(setOf("http://127.0.0.1:47200", "http://tauri.localhost"))
      WebViewCompat.getProfile(webView).crossOriginIsolatedAllowlist.joinToString(" ")
    }.getOrElse { "${it.javaClass.simpleName}: ${it.message}" }
    File(dataDir, "allowlist.txt").writeText(allowlist)
  }
}
