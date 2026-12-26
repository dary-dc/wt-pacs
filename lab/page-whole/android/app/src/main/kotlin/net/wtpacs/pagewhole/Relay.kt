package net.wtpacs.pagewhole

/** lab/loopback-relay, built as libloopback_relay.so: one relay a process. */
object Relay {
    init {
        System.loadLibrary("loopback_relay")
    }

    /** Its port on 127.0.0.1, or -1; `network` is [android.net.Network.getNetworkHandle], 0 for none. */
    @JvmStatic external fun start(server: String, certSha256: String, key: String, network: Long): Int
    @JvmStatic external fun networkChanged(network: Long)
    @JvmStatic external fun stop()
}
