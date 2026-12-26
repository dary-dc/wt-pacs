package net.wtpacs.networkcallbacks

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Intent
import android.content.pm.ServiceInfo
import android.net.ConnectivityManager
import android.net.Network
import android.net.NetworkCapabilities
import android.net.NetworkRequest
import android.os.Build
import android.os.Handler
import android.os.Looper

private val TRANSPORTS = listOf(
    NetworkCapabilities.TRANSPORT_WIFI to "WIFI",
    NetworkCapabilities.TRANSPORT_CELLULAR to "CELLULAR",
    NetworkCapabilities.TRANSPORT_ETHERNET to "ETHERNET",
    NetworkCapabilities.TRANSPORT_VPN to "VPN",
)
private const val CLOCK_EVERY_MS = 1000L

/** The default network's callback and Wi-Fi's, logged as they arrive, in a foreground service so the app is never cached. */
class Logger : Service() {
    private val main = Handler(Looper.getMainLooper())
    private lateinit var connectivity: ConnectivityManager
    private val default = Watch("default")
    private val wifi = Watch("wifi")
    private val clock = object : Runnable {
        override fun run() {
            row("clock")
            main.postDelayed(this, CLOCK_EVERY_MS)
        }
    }

    override fun onCreate() {
        super.onCreate()
        val channel = NotificationChannel(TAG, "Network callbacks", NotificationManager.IMPORTANCE_LOW)
        getSystemService(NotificationManager::class.java).createNotificationChannel(channel)
        val shown = Notification.Builder(this, TAG).setContentTitle("Logging network callbacks")
            .setSmallIcon(android.R.drawable.stat_notify_sync).build()
        if (Build.VERSION.SDK_INT >= 34) startForeground(1, shown, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE)
        else startForeground(1, shown)
        row("service.start")
        connectivity = getSystemService(ConnectivityManager::class.java)
        connectivity.registerDefaultNetworkCallback(default)
        connectivity.registerNetworkCallback(NetworkRequest.Builder().addTransportType(NetworkCapabilities.TRANSPORT_WIFI).build(), wifi)
        main.post(clock)
    }

    override fun onDestroy() {
        main.removeCallbacks(clock)
        connectivity.unregisterNetworkCallback(default)
        connectivity.unregisterNetworkCallback(wifi)
        row("service.stop")
        super.onDestroy()
    }

    override fun onBind(intent: Intent?) = null

    private fun transports(caps: NetworkCapabilities?) =
        TRANSPORTS.filter { caps?.hasTransport(it.first) == true }.joinToString("|") { it.second }

    /** Rows for one callback; a capabilities change only when the transports or validation change, not the signal. */
    private inner class Watch(private val name: String) : ConnectivityManager.NetworkCallback() {
        private val seen = HashMap<Network, Pair<String, Boolean>>()

        override fun onAvailable(network: Network) {
            row("$name.available") { mapOf("net" to "$network", "transports" to transports(connectivity.getNetworkCapabilities(network))) }
        }

        override fun onLost(network: Network) {
            seen.remove(network)
            row("$name.lost") { mapOf("net" to "$network") }
        }

        override fun onCapabilitiesChanged(network: Network, caps: NetworkCapabilities) {
            val now = transports(caps) to caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED)
            if (seen.put(network, now) == now) return
            row("$name.capabilities") { mapOf("net" to "$network", "transports" to now.first, "validated" to now.second) }
        }
    }
}
