package net.wtpacs.composeapp

import android.net.ConnectivityManager
import android.net.Network
import android.os.Bundle
import android.view.Surface
import android.view.SurfaceHolder
import android.view.SurfaceView
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.viewinterop.AndroidView
import java.io.File
import uniffi.compose_app_core.attachWindow
import uniffi.compose_app_core.detach
import uniffi.compose_app_core.networkChanged

/** The one call UniFFI cannot carry: a `Surface` to the `ANativeWindow` the core paints on. */
object Surfaces {
    init {
        System.loadLibrary("compose_app_core")
    }

    external fun window(surface: Surface): Long
}

/** UniFFI's generated functions, as the common visit calls them. */
object AndroidCore : Core {
    override fun open(url: String, cert: String, metadata: String, files: String) = uniffi.compose_app_core.open(url, cert, metadata, files)
    override fun show(index: Int, reach: Int) = uniffi.compose_app_core.show(index.toUInt(), reach.toUInt())
    override fun state() = uniffi.compose_app_core.state()
    override fun events(waitMs: Int) = uniffi.compose_app_core.events(waitMs.toUInt())
    override fun paint(index: Int, keep: String) = uniffi.compose_app_core.paint(index.toUInt(), keep)
    override fun sinceOpen() = uniffi.compose_app_core.sinceOpen()
}

class MainActivity : ComponentActivity() {
    @Volatile private var attached = false
    private var view: SurfaceView? = null
    private var network: Network? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        watchNetwork()
        val host = object : Host {
            override val core = AndroidCore
            override val kind = intent.getStringExtra("visit") ?: "plain"
            override val files: String = filesDir.path
            override fun read(name: String) = File(filesDir, name).takeIf { it.exists() }?.readText()
            override fun write(name: String, text: String) = File(filesDir, name).writeText(text)
            override fun attached() = attached

            override fun viewRect(): String {
                val at = IntArray(4)
                runOnUiThreadBlocking { view?.run { getLocationOnScreen(at); at[2] = width; at[3] = height } }
                return """{"x":${at[0]},"y":${at[1]},"width":${at[2]},"height":${at[3]}}"""
            }

            @Composable
            override fun FrameView(modifier: Modifier) {
                AndroidView(modifier = modifier, factory = { context -> SurfaceView(context).also { view = it; it.holder.addCallback(callback) } })
            }
        }
        setContent { App(host) }
    }

    private val callback = object : SurfaceHolder.Callback {
        override fun surfaceCreated(holder: SurfaceHolder) {}

        override fun surfaceChanged(holder: SurfaceHolder, format: Int, width: Int, height: Int) {
            attachWindow(Surfaces.window(holder.surface).toULong(), width.toUInt(), height.toUInt())
            attached = true
        }

        override fun surfaceDestroyed(holder: SurfaceHolder) {
            attached = false
            detach()
        }
    }

    /** The default network's change, after the first one seen, is the core's word to re-dial. */
    private fun watchNetwork() {
        getSystemService(ConnectivityManager::class.java).registerDefaultNetworkCallback(object : ConnectivityManager.NetworkCallback() {
            override fun onAvailable(n: Network) {
                val changed = network != null && network != n
                network = n
                if (changed) runCatching { networkChanged() }
            }
        })
    }

    private fun runOnUiThreadBlocking(block: () -> Unit) {
        val done = java.util.concurrent.CountDownLatch(1)
        runOnUiThread { block(); done.countDown() }
        done.await()
    }
}
