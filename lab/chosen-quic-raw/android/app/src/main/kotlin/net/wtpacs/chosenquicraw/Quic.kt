package net.wtpacs.chosenquicraw

/** quiche's C API through jni/jni.c; a handle is one connection, used from one thread at a time. */
object Quic {
    init {
        System.loadLibrary("quicvisit")
    }

    external fun socket(): Int
    external fun dial(serverName: String, ip: String, port: Int, rootsPath: String, fd: Int, timeoutMs: Int): Long
    external fun established(handle: Long): Boolean
    external fun send(handle: Long, data: ByteArray): Int
    external fun next(handle: Long, timeoutMs: Int): ByteArray?
    external fun control(handle: Long): ByteArray
    external fun peerCert(handle: Long): ByteArray
    external fun migrate(handle: Long, fd: Int): Int
    external fun info(handle: Long): String
    external fun close(handle: Long)
}
