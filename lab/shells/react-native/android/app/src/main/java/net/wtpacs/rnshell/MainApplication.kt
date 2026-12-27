package net.wtpacs.rnshell

import android.app.Application
import android.net.ConnectivityManager
import android.net.Network
import com.facebook.react.PackageList
import com.facebook.react.ReactApplication
import com.facebook.react.ReactHost
import com.facebook.react.ReactNativeApplicationEntryPoint.loadReactNative
import com.facebook.react.ReactNativeHost
import com.facebook.react.ReactPackage
import com.facebook.react.defaults.DefaultReactHost.getDefaultReactHost
import com.facebook.react.defaults.DefaultReactNativeHost
import net.wtpacs.pagewhole.AssetServer
import net.wtpacs.pagewhole.MainActivity
import net.wtpacs.pagewhole.Relay
import org.json.JSONObject
import java.io.IOException
import java.security.SecureRandom

/** The relay and the page's server start here, natively, before React Native: docs/app/evidence/shell-react-native.md §3. */
class MainApplication : Application(), ReactApplication {
  /** The relay's and the page server's key; empty when either did not start. */
  var key = ""
    private set
  private var server: AssetServer? = null
  private val noticing = object : ConnectivityManager.NetworkCallback() {
    override fun onAvailable(network: Network) = Relay.networkChanged(network.networkHandle)
  }

  override val reactNativeHost: ReactNativeHost =
      object : DefaultReactNativeHost(this) {
        override fun getPackages(): List<ReactPackage> = PackageList(this).packages.apply { add(OurPagePackage()) }

        override fun getJSMainModuleName(): String = "index"

        override fun getUseDeveloperSupport(): Boolean = false

        override val isNewArchEnabled: Boolean = BuildConfig.IS_NEW_ARCHITECTURE_ENABLED
        override val isHermesEnabled: Boolean = BuildConfig.IS_HERMES_ENABLED
      }

  override val reactHost: ReactHost
    get() = getDefaultReactHost(applicationContext, reactNativeHost)

  override fun onCreate() {
    super.onCreate()
    startRelay()
    loadReactNative(this)
  }

  private fun startRelay() {
    val made = ByteArray(16).also { SecureRandom().nextBytes(it) }.joinToString("") { "%02x".format(it) }
    val networks = getSystemService(ConnectivityManager::class.java)
    val transport = JSONObject(assets.open("wt/dev-transport.json").bufferedReader().readText())
    val port = Relay.start(transport.getString("wt_url"), transport.getString("cert_sha256"), made, networks.activeNetwork?.networkHandle ?: 0)
    if (port < 0) return
    transport.put("client", "ws").put("ws_url", "ws://127.0.0.1:$port/?key=$made")
    server = try {
      AssetServer(assets, MainActivity.PORT, made, mapOf("/wt/dev-transport.json" to transport.toString().toByteArray()), MainActivity.HEADERS)
          .also { it.start() }
    } catch (e: IOException) {
      return
    }
    networks.registerDefaultNetworkCallback(noticing)
    key = made
  }
}
