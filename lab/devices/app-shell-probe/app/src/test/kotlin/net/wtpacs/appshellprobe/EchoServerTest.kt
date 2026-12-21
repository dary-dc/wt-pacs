package net.wtpacs.appshellprobe

import java.net.URI
import java.net.http.HttpClient
import java.net.http.WebSocket
import java.nio.ByteBuffer
import java.util.concurrent.CompletableFuture
import java.util.concurrent.CompletionStage
import java.util.concurrent.TimeUnit
import kotlin.random.Random
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Test

class EchoServerTest {
    /** The accept value is RFC 6455 §1.3's worked example. */
    @Test
    fun acceptMatchesTheRfcExample() {
        assertEquals("s3pPLMBiTxaQ9kYGzzzZgVbK1xo=", EchoServer.accept("dGhlIHNhbXBsZSBub25jZQ=="))
    }

    /** Every size the probe page sends, 64 KiB to 4 MiB, and a short one, come back byte for byte. */
    @Test
    fun binaryMessagesComeBackExact() {
        EchoServer().use { server ->
            val sizes = listOf(5, 125, 126, 65_535, 65_536, 64 shl 10, 1 shl 20, 4 shl 20)
            val sent = sizes.map { Random(it).nextBytes(it) }
            val received = Collector(sent.size)
            val socket = HttpClient.newHttpClient().newWebSocketBuilder()
                .buildAsync(URI("ws://127.0.0.1:${server.port}/"), received).get(5, TimeUnit.SECONDS)
            for (bytes in sent) socket.sendBinary(ByteBuffer.wrap(bytes), true).get(5, TimeUnit.SECONDS)
            val echoed = received.done.get(20, TimeUnit.SECONDS)
            sent.zip(echoed).forEach { (a, b) -> assertArrayEquals(a, b) }
        }
    }

    private class Collector(private val expected: Int) : WebSocket.Listener {
        val done = CompletableFuture<List<ByteArray>>()
        private val messages = mutableListOf<ByteArray>()
        private val partial = java.io.ByteArrayOutputStream()

        override fun onBinary(webSocket: WebSocket, data: ByteBuffer, last: Boolean): CompletionStage<*>? {
            partial.write(ByteArray(data.remaining()).also(data::get))
            if (last) {
                messages += partial.toByteArray()
                partial.reset()
                if (messages.size == expected) done.complete(messages.toList())
            }
            webSocket.request(1)
            return null
        }
    }
}
