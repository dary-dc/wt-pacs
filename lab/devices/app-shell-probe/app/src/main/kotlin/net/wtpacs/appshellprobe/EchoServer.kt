package net.wtpacs.appshellprobe

import java.io.BufferedInputStream
import java.io.DataInputStream
import java.io.IOException
import java.io.OutputStream
import java.net.InetAddress
import java.net.ServerSocket
import java.net.Socket
import java.security.MessageDigest
import java.util.Base64
import kotlin.concurrent.thread

/** A WebSocket echo on the loopback interface (RFC 6455): every message comes back with its own opcode, but a text [Ask], answered with binary frames. */
class EchoServer(private val stamps: Stamps = Stamps()) : AutoCloseable {
    private val listener = ServerSocket(0, 8, InetAddress.getByName(HOST))
    val port: Int get() = listener.localPort
    val url: String get() = "ws://$HOST:$port/"

    init {
        thread(isDaemon = true, name = "echo-accept") {
            while (!listener.isClosed) {
                val socket = runCatching { listener.accept() }.getOrNull() ?: break
                thread(isDaemon = true, name = "echo-${socket.port}") { socket.use(::serveUntilGone) }
            }
        }
    }

    override fun close() = listener.close()

    /** A peer gone without a close frame ends its connection only: an uncaught exception would end the app's process. */
    private fun serveUntilGone(socket: Socket) {
        try {
            serve(socket)
        } catch (_: IOException) {
        }
    }

    private fun serve(socket: Socket) {
        socket.tcpNoDelay = true
        val input = DataInputStream(BufferedInputStream(socket.getInputStream(), 1 shl 16))
        val output = socket.getOutputStream()
        val key = readRequest(input).lineSequence()
            .map { it.split(":", limit = 2) }
            .firstOrNull { it.size == 2 && it[0].trim().equals("Sec-WebSocket-Key", ignoreCase = true) }
            ?.get(1)?.trim() ?: return
        output.write(
            ("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n" +
                "Sec-WebSocket-Accept: ${accept(key)}\r\n\r\n").toByteArray()
        )
        var messageOpcode = 0
        val message = java.io.ByteArrayOutputStream()
        while (true) {
            val b0 = input.readUnsignedByte()
            val b1 = input.readUnsignedByte()
            val fin = b0 and 0x80 != 0
            val opcode = b0 and 0x0F
            val length = when (val short = b1 and 0x7F) {
                126 -> input.readUnsignedShort().toLong()
                127 -> input.readLong()
                else -> short.toLong()
            }
            val mask = ByteArray(4).also { if (b1 and 0x80 != 0) input.readFully(it) }
            val payload = ByteArray(Math.toIntExact(length)).also(input::readFully)
            for (i in payload.indices) payload[i] = (payload[i].toInt() xor mask[i and 3].toInt()).toByte()
            when (opcode) {
                OP_CLOSE -> { writeFrame(output, OP_CLOSE, payload); return }
                OP_PING -> writeFrame(output, OP_PONG, payload)
                OP_PONG -> Unit
                else -> {
                    if (opcode != OP_CONTINUATION) messageOpcode = opcode
                    message.write(payload)
                    if (fin) {
                        val ask = if (messageOpcode == OP_TEXT) Ask.parse(message.toString(Charsets.UTF_8)) else null
                        if (ask != null) answer(output, ask) else writeFrame(output, messageOpcode, message.toByteArray())
                        message.reset()
                    }
                }
            }
        }
    }

    private fun answer(output: OutputStream, ask: Ask) {
        val frame = ByteArray(ask.frameBytes)
        repeat(ask.frames) {
            stamps.mark(ask.link)
            for (offset in 0 until ask.frameBytes step ask.messageBytes) {
                writeFrame(output, OP_BINARY, frame, offset, minOf(ask.messageBytes, ask.frameBytes - offset))
            }
        }
    }

    private fun readRequest(input: DataInputStream): String {
        val bytes = java.io.ByteArrayOutputStream()
        while (!bytes.toString(Charsets.ISO_8859_1).endsWith("\r\n\r\n")) bytes.write(input.readUnsignedByte())
        return bytes.toString(Charsets.ISO_8859_1)
    }

    private fun writeFrame(output: OutputStream, opcode: Int, payload: ByteArray, offset: Int = 0, length: Int = payload.size) {
        val header = java.io.ByteArrayOutputStream()
        header.write(0x80 or opcode)
        when {
            length < 126 -> header.write(length)
            length < 65536 -> { header.write(126); header.write(length ushr 8); header.write(length and 0xFF) }
            else -> { header.write(127); for (shift in 56 downTo 0 step 8) header.write(((length.toLong() ushr shift) and 0xFF).toInt()) }
        }
        output.write(header.toByteArray())
        output.write(payload, offset, length)
        output.flush()
    }

    companion object {
        /** By number: Android's `InetAddress.getLoopbackAddress()` is `::1`, which `ws://127.0.0.1` never reaches. */
        const val HOST = "127.0.0.1"
        private const val OP_CONTINUATION = 0x0
        private const val OP_TEXT = 0x1
        private const val OP_BINARY = 0x2
        private const val OP_CLOSE = 0x8
        private const val OP_PING = 0x9
        private const val OP_PONG = 0xA

        fun accept(key: String): String = Base64.getEncoder().encodeToString(
            MessageDigest.getInstance("SHA-1").digest((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").toByteArray())
        )
    }
}
