package net.wtpacs.appshellprobe

import java.io.DataInputStream
import java.io.DataOutputStream
import java.net.Socket
import java.net.URI
import kotlin.random.Random
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class EchoServerTest {
    /** The accept value is RFC 6455 §1.3's worked example. */
    @Test
    fun acceptMatchesTheRfcExample() {
        assertEquals("s3pPLMBiTxaQ9kYGzzhZRbK+xOo=", EchoServer.accept("dGhlIHNhbXBsZSBub25jZQ=="))
    }

    /** The echo answers at the URL the page is given: a listener on another address than the one dialled (Android's `getLoopbackAddress()`, `::1`, against `ws://127.0.0.1`) fails here. */
    @Test
    fun listensWhereThePageDials() {
        EchoServer().use { server ->
            val dialled = URI(server.url)
            assertEquals("ws", dialled.scheme)
            Socket(dialled.host, dialled.port).apply { soTimeout = 5_000 }.use { socket ->
                val input = DataInputStream(socket.getInputStream().buffered())
                val output = DataOutputStream(socket.getOutputStream().buffered())
                handshake(input, output)
                sendMasked(output, byteArrayOf(7))
                assertFrame(0x82, byteArrayOf(7), readFrame(input))
            }
        }
    }

    /** Every length form (7-bit, 16-bit, 64-bit), each the shortest RFC 6455 §5.2 allows, and every size the page sends, to 4 MiB, comes back byte for byte. */
    @Test
    fun maskedBinaryMessagesComeBackExact() {
        EchoServer().use { server ->
            connect(server).use { socket ->
                val input = DataInputStream(socket.getInputStream().buffered())
                val output = DataOutputStream(socket.getOutputStream().buffered())
                handshake(input, output)
                for (size in listOf(5, 125, 126, 65_535, 65_536, 64 shl 10, 1 shl 20, 4 shl 20)) {
                    val sent = Random(size).nextBytes(size)
                    sendMasked(output, sent)
                    assertArrayEquals("size $size", sent, readUnmasked(input))
                }
            }
        }
    }

    /** A message in three frames, as Chromium splits a large one, comes back as one binary message (RFC 6455 §5.4). */
    @Test
    fun fragmentedMessageComesBackWhole() {
        EchoServer().use { server ->
            connect(server).use { socket ->
                val input = DataInputStream(socket.getInputStream().buffered())
                val output = DataOutputStream(socket.getOutputStream().buffered())
                handshake(input, output)
                val parts = listOf(Random(1).nextBytes(70_000), Random(2).nextBytes(100), Random(3).nextBytes(300))
                sendMasked(output, parts[0], first = 0x02)
                sendMasked(output, parts[1], first = 0x00)
                sendMasked(output, parts[2], first = 0x80)
                assertArrayEquals(parts.reduce(ByteArray::plus), readUnmasked(input))
            }
        }
    }

    /** A ping is answered by a pong carrying its payload (RFC 6455 §5.5.2), and the connection keeps echoing. */
    @Test
    fun pingIsAnsweredWithItsPayload() {
        EchoServer().use { server ->
            connect(server).use { socket ->
                val input = DataInputStream(socket.getInputStream().buffered())
                val output = DataOutputStream(socket.getOutputStream().buffered())
                handshake(input, output)
                sendMasked(output, "are you there".toByteArray(), first = 0x89)
                assertFrame(0x8A, "are you there".toByteArray(), readFrame(input))
                sendMasked(output, byteArrayOf(1, 2, 3))
                assertFrame(0x82, byteArrayOf(1, 2, 3), readFrame(input))
            }
        }
    }

    /** A close frame is answered with a close frame carrying its status code, then the server ends the connection (§5.5.1). */
    @Test
    fun closeIsAnsweredThenTheConnectionEnds() {
        EchoServer().use { server ->
            connect(server).use { socket ->
                val input = DataInputStream(socket.getInputStream().buffered())
                val output = DataOutputStream(socket.getOutputStream().buffered())
                handshake(input, output)
                val normalClosure = byteArrayOf(0x03, 0xE8.toByte())
                sendMasked(output, normalClosure, first = 0x88)
                assertFrame(0x88, normalClosure, readFrame(input))
                assertEquals(-1, input.read())
            }
        }
    }

    /** A peer that leaves mid-message, without a close frame, ends its connection quietly: no uncaught exception, and the server still echoes for the next peer. */
    @Test
    fun peerGoneWithoutCloseLeavesNoUncaughtException() {
        val uncaught = mutableListOf<Throwable>()
        val previous = Thread.getDefaultUncaughtExceptionHandler()
        Thread.setDefaultUncaughtExceptionHandler { _, e -> synchronized(uncaught) { uncaught += e } }
        try {
            EchoServer().use { server ->
                val gone = connect(server)
                val goneThread = gone.localPort
                gone.use { socket ->
                    val output = DataOutputStream(socket.getOutputStream().buffered())
                    handshake(DataInputStream(socket.getInputStream().buffered()), output)
                    output.write(byteArrayOf(0x82.toByte(), (0x80 or 100).toByte(), 1, 2))
                    output.flush()
                }
                Thread.getAllStackTraces().keys.firstOrNull { it.name == "echo-$goneThread" }?.join(5_000)
                connect(server).use { socket ->
                    val input = DataInputStream(socket.getInputStream().buffered())
                    val output = DataOutputStream(socket.getOutputStream().buffered())
                    handshake(input, output)
                    sendMasked(output, byteArrayOf(9))
                    assertFrame(0x82, byteArrayOf(9), readFrame(input))
                }
            }
        } finally {
            Thread.setDefaultUncaughtExceptionHandler(previous)
        }
        assertEquals(emptyList<Throwable>(), uncaught)
    }

    /** A text ask is answered with its frames cut into binary messages of at most its message size, one stamp a frame under its link; a text that is not an ask comes back as text. */
    @Test
    fun askIsAnsweredWithItsFramesAndStamps() {
        val stamps = Stamps()
        EchoServer(stamps).use { server ->
            connect(server).use { socket ->
                val input = DataInputStream(socket.getInputStream().buffered())
                val output = DataOutputStream(socket.getOutputStream().buffered())
                handshake(input, output)
                sendMasked(output, "webSocket 2 150000 65536 0".toByteArray(), first = 0x81)
                val sizes = List(6) { readUnmasked(input).size }
                assertEquals(listOf(65536, 65536, 18928, 65536, 65536, 18928), sizes)
                sendMasked(output, "not an ask".toByteArray(), first = 0x81)
                assertFrame(0x81, "not an ask".toByteArray(), readFrame(input))
            }
        }
        assertEquals(2, stamps.take("webSocket").size)
        assertEquals(emptyList<Double>(), stamps.take("webSocket"))
    }

    /** An ask needs five words, whole numbers after the link, at least one frame of at least one byte in messages of at least one byte. */
    @Test
    fun askParsesOnlyItsOwnForm() {
        assertEquals(Ask("port", 130, 262144, 262144, 10), Ask.parse("port 130 262144 262144 10"))
        for (text in listOf("port 1 2 3", "port 1 2 3 4 5", "port x 2 3 0", "port 0 2 3 0", "port 1 0 3 0", "port 1 2 0 0", "port 1 2 3 -1")) {
            assertEquals(text, null, Ask.parse(text))
        }
    }

    private fun connect(server: EchoServer) = Socket("127.0.0.1", server.port).apply { soTimeout = 5_000 }

    private fun handshake(input: DataInputStream, output: DataOutputStream) {
        output.write("GET / HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nSec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\n\r\n".toByteArray())
        output.flush()
        val response = generateSequence { readLine(input) }.takeWhile { it.isNotEmpty() }.toList()
        assertTrue(response.contains("Sec-WebSocket-Accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo="))
    }

    private fun readLine(input: DataInputStream): String {
        val line = StringBuilder()
        while (true) {
            val c = input.readUnsignedByte().toChar()
            if (c == '\n') return line.toString().trimEnd('\r')
            line.append(c)
        }
    }

    private fun sendMasked(output: DataOutputStream, payload: ByteArray, first: Int = 0x82) {
        output.writeByte(first)
        when {
            payload.size < 126 -> output.writeByte(0x80 or payload.size)
            payload.size < 65536 -> { output.writeByte(0x80 or 126); output.writeShort(payload.size) }
            else -> { output.writeByte(0x80 or 127); output.writeLong(payload.size.toLong()) }
        }
        val mask = byteArrayOf(0x12, 0x34, 0x56, 0x78)
        output.write(mask)
        output.write(ByteArray(payload.size) { (payload[it].toInt() xor mask[it and 3].toInt()).toByte() })
        output.flush()
    }

    private fun readUnmasked(input: DataInputStream): ByteArray =
        readFrame(input).also { assertEquals(0x82, it.first) }.second

    private fun assertFrame(firstByte: Int, payload: ByteArray, frame: Pair<Int, ByteArray>) {
        assertEquals(firstByte, frame.first)
        assertArrayEquals(payload, frame.second)
    }

    private fun readFrame(input: DataInputStream): Pair<Int, ByteArray> {
        val first = input.readUnsignedByte()
        val length = when (val short = input.readUnsignedByte()) {
            126 -> input.readUnsignedShort().toLong().also { assertTrue("16-bit form for $it", it >= 126) }
            127 -> input.readLong().also { assertTrue("64-bit form for $it", it >= 65536) }
            else -> short.toLong()
        }
        return first to ByteArray(length.toInt()).also(input::readFully)
    }
}
