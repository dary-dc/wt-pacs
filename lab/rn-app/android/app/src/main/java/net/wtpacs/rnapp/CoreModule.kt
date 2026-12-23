package net.wtpacs.rnapp

import android.graphics.Bitmap
import android.net.ConnectivityManager
import android.net.Network
import com.facebook.react.bridge.Promise
import com.facebook.react.bridge.ReactApplicationContext
import com.facebook.react.bridge.ReactContextBaseJavaModule
import com.facebook.react.bridge.ReactMethod
import com.facebook.react.bridge.UiThreadUtil
import java.io.File
import java.io.FileOutputStream
import java.nio.ByteBuffer
import java.util.concurrent.Executors

/** The JavaScript's calls, none carrying a frame: one thread for the calls, one for the wait on events. */
class CoreModule(private val context: ReactApplicationContext) : ReactContextBaseJavaModule(context) {
  private val calls = Executors.newSingleThreadExecutor { Thread(it, "core-calls") }
  private val waits = Executors.newSingleThreadExecutor { Thread(it, "core-events") }
  private var rgba: ByteBuffer? = null
  private var network: Network? = null
  private var watching = false

  override fun getName() = "Core"

  @ReactMethod
  fun launch(promise: Promise) {
    promise.resolve(context.currentActivity?.intent?.getStringExtra("visit") ?: "plain")
  }

  @ReactMethod
  fun open(url: String, cert: String, metadata: String, promise: Promise) {
    calls.execute {
      val answer = Core.open(url, cert, metadata)
      watchNetwork()
      promise.resolve(answer)
    }
  }

  /** The default network's change, after the first one seen, is the Rust's word to re-dial. */
  private fun watchNetwork() {
    if (watching) return
    watching = true
    val manager = context.getSystemService(ConnectivityManager::class.java)
    manager.registerDefaultNetworkCallback(object : ConnectivityManager.NetworkCallback() {
      override fun onAvailable(n: Network) {
        val changed = network != null && network != n
        network = n
        if (changed) Core.networkChanged()
      }
    })
  }

  @ReactMethod
  fun want(order: String, promise: Promise) { calls.execute { promise.resolve(Core.want(order)) } }

  @ReactMethod
  fun events(waitMs: Int, promise: Promise) { waits.execute { promise.resolve(Core.events(waitMs)) } }

  /** `keep`, when not empty, names files/<keep>.rgba and .samples for the runner's reference. */
  @ReactMethod
  fun paint(index: Int, display: String, width: Int, height: Int, dpr: Double, keep: String, promise: Promise) {
    calls.execute {
      val size = width * height * 4
      val buffer = rgba?.takeIf { it.capacity() == size } ?: ByteBuffer.allocateDirect(size).also { rgba = it }
      val samples = if (keep.isEmpty()) "" else File(context.filesDir, "$keep.samples").path
      val answer = Core.paint(index, display, width, height, dpr, buffer, samples)
      if (answer.startsWith("{\"error\"")) return@execute promise.resolve(answer)
      val bitmap = Bitmap.createBitmap(width, height, Bitmap.Config.ARGB_8888)
      bitmap.density = context.resources.displayMetrics.densityDpi
      buffer.rewind()
      bitmap.copyPixelsFromBuffer(buffer)
      if (keep.isNotEmpty()) FileOutputStream(File(context.filesDir, "$keep.rgba")).channel.use { buffer.rewind(); it.write(buffer) }
      UiThreadUtil.runOnUiThread {
        FrameViewManager.shown?.setImageBitmap(bitmap)
        promise.resolve(answer)
      }
    }
  }

  @ReactMethod
  fun write(name: String, text: String, promise: Promise) {
    calls.execute {
      File(context.filesDir, name).writeText(text)
      promise.resolve(null)
    }
  }

  @ReactMethod
  fun exists(name: String, promise: Promise) { calls.execute { promise.resolve(File(context.filesDir, name).exists()) } }

  /** The frame view's rectangle in screen pixels, for the runner's screenshot. */
  @ReactMethod
  fun viewRect(promise: Promise) {
    UiThreadUtil.runOnUiThread {
      val view = FrameViewManager.shown ?: return@runOnUiThread promise.resolve("null")
      val at = IntArray(2)
      view.getLocationOnScreen(at)
      promise.resolve("{\"x\":${at[0]},\"y\":${at[1]},\"width\":${view.width},\"height\":${view.height}}")
    }
  }
}
