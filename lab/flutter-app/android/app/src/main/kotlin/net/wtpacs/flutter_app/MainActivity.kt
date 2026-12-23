package net.wtpacs.flutter_app

import android.graphics.Bitmap
import android.net.ConnectivityManager
import android.net.Network
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel
import io.flutter.view.TextureRegistry
import java.nio.ByteBuffer

/** The texture the Dart shows, painted here from the Rust library's RGBA, and the system's word of a network change. */
class MainActivity : FlutterActivity() {
  private lateinit var producer: TextureRegistry.SurfaceProducer
  private lateinit var bitmap: Bitmap
  private var network: Network? = null

  override fun configureFlutterEngine(engine: FlutterEngine) {
    super.configureFlutterEngine(engine)
    val channel = MethodChannel(engine.dartExecutor.binaryMessenger, "frame")
    channel.setMethodCallHandler { call, result ->
      when (call.method) {
        "launch" -> {
          val side = call.argument<Int>("side")!!
          producer = engine.renderer.createSurfaceProducer().also { it.setSize(side, side) }
          bitmap = Bitmap.createBitmap(side, side, Bitmap.Config.ARGB_8888)
          watchNetwork(channel)
          result.success(mapOf("texture" to producer.id(), "visit" to (intent.getStringExtra("visit") ?: "plain"), "files" to getExternalFilesDir(null)!!.path))
        }
        "present" -> {
          bitmap.copyPixelsFromBuffer(ByteBuffer.wrap(call.argument<ByteArray>("rgba")!!))
          val surface = producer.surface
          val canvas = surface.lockHardwareCanvas()
          canvas.drawBitmap(bitmap, 0f, 0f, null)
          surface.unlockCanvasAndPost(canvas)
          result.success(mapOf("thread" to Thread.currentThread().name))
        }
        else -> result.notImplemented()
      }
    }
  }

  /** The default network's change, after the first one seen, is the Rust's word to re-dial, through the Dart. */
  private fun watchNetwork(channel: MethodChannel) {
    getSystemService(ConnectivityManager::class.java).registerDefaultNetworkCallback(object : ConnectivityManager.NetworkCallback() {
      override fun onAvailable(n: Network) {
        val changed = network != null && network != n
        network = n
        if (changed) runOnUiThread { channel.invokeMethod("network", null) }
      }
    })
  }
}
