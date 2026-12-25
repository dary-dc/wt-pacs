package net.wtpacs.transportchange

import java.security.MessageDigest

/**
 * The fill's bytes as envelopes (docs/WIRE.md §The envelope), in order from byte 0: a row at each frame's head and at
 * its last byte, the last with the envelope's SHA-256.
 */
class Envelopes(private val rows: Rows, private val frames: Int) {
    var received = 0L
        private set
    var whole = 0
        private set
    /** Every byte fed, a rewound frame's included: whether an ask got anywhere. */
    var fed = 0L
        private set
    private val head = ByteArray(8)
    private var inFrame = 0L
    private var need = 0L
    private var digest = MessageDigest.getInstance("SHA-256")

    val done get() = whole == frames

    /** The byte of the fill a re-ask at a frame's start begins from: the first frame not yet whole. */
    fun rewindToFrame(): Long {
        received -= inFrame
        inFrame = 0
        digest = MessageDigest.getInstance("SHA-256")
        return received
    }

    fun feed(bytes: ByteArray, offset: Int, length: Int) {
        var at = offset
        val end = offset + length
        while (at < end && !done) {
            if (inFrame < 8) {
                val n = minOf(8 - inFrame.toInt(), end - at)
                System.arraycopy(bytes, at, head, inFrame.toInt(), n)
                take(bytes, at, n)
                at += n
                if (inFrame == 8L) {
                    need = 4 + u32(0)
                    rows.row("first_byte", u32(4).toInt())
                }
                continue
            }
            val n = minOf(need - inFrame, (end - at).toLong()).toInt()
            take(bytes, at, n)
            at += n
            if (inFrame == need) {
                val hex = digest.digest().joinToString("") { "%02x".format(it) }
                rows.row("last_byte", u32(4).toInt(), need, "sha256=$hex")
                whole++
                inFrame = 0
                digest = MessageDigest.getInstance("SHA-256")
            }
        }
    }

    private fun take(bytes: ByteArray, at: Int, n: Int) {
        digest.update(bytes, at, n)
        inFrame += n
        received += n
        fed += n
    }

    private fun u32(at: Int): Long =
        ((head[at].toLong() and 0xff) shl 24) or ((head[at + 1].toLong() and 0xff) shl 16) or
            ((head[at + 2].toLong() and 0xff) shl 8) or (head[at + 3].toLong() and 0xff)
}
