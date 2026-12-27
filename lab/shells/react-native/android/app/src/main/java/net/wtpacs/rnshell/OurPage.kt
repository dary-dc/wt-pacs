package net.wtpacs.rnshell

import android.webkit.CookieManager
import android.webkit.WebView
import android.widget.Toast
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import com.facebook.react.ReactPackage
import com.facebook.react.bridge.NativeModule
import com.facebook.react.bridge.ReactApplicationContext
import com.facebook.react.uimanager.SimpleViewManager
import com.facebook.react.uimanager.ThemedReactContext
import com.facebook.react.uimanager.ViewManager
import net.wtpacs.pagewhole.Lab
import net.wtpacs.pagewhole.MainActivity.Companion.ORIGIN
import net.wtpacs.pagewhole.MainActivity.Companion.PAGE

/** Our page in a WebView of our own, set up as the plain shell's MainActivity sets its own (lab/page-whole/android). */
class OurPage : SimpleViewManager<WebView>() {
  override fun getName() = "OurPage"

  override fun createViewInstance(context: ThemedReactContext): WebView {
    val webView = WebView(context)
    val activity = context.currentActivity ?: return webView
    val key = (activity.application as MainApplication).key
    if (key.isEmpty()) {
      Toast.makeText(context, "The viewer's connection did not start.", Toast.LENGTH_LONG).show()
      return webView
    }
    val page = Lab.attach(activity, webView) ?: PAGE
    webView.settings.javaScriptEnabled = true
    if (WebViewFeature.isFeatureSupported(WebViewFeature.MULTI_PROFILE) &&
        WebViewFeature.isFeatureSupported(WebViewFeature.CROSS_ORIGIN_ISOLATED_ALLOWLIST)
    ) WebViewCompat.getProfile(webView).setCrossOriginIsolatedAllowlist(setOf(ORIGIN))
    CookieManager.getInstance().setCookie(ORIGIN, "key=$key; HttpOnly; Path=/") { webView.loadUrl(ORIGIN + page) }
    shown = webView
    return webView
  }

  companion object {
    @Volatile var shown: WebView? = null
  }
}

class OurPagePackage : ReactPackage {
  override fun createNativeModules(context: ReactApplicationContext): List<NativeModule> = emptyList()

  override fun createViewManagers(context: ReactApplicationContext): List<ViewManager<*, *>> = listOf(OurPage())
}
