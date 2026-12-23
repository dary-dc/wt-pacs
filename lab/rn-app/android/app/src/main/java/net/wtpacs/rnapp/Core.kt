package net.wtpacs.rnapp

import java.nio.ByteBuffer

/** The Rust module (`lab/rn-app/core/src/android.rs`): each call answers JSON, `{"error": …}` on failure. */
object Core {
  init {
    System.loadLibrary("decode")
    System.loadLibrary("rn_app_core")
  }

  @JvmStatic external fun open(url: String, cert: String, metadata: String): String
  @JvmStatic external fun want(order: String): String
  @JvmStatic external fun networkChanged(): String
  @JvmStatic external fun events(waitMs: Int): String
  @JvmStatic external fun paint(index: Int, display: String, width: Int, height: Int, dpr: Double, rgba: ByteBuffer, samplesPath: String): String
}
