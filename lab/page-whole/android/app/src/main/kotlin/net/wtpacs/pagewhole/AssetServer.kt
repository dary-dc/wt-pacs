package net.wtpacs.pagewhole

import android.content.res.AssetManager
import java.io.BufferedReader
import java.io.IOException
import java.io.InputStreamReader
import java.net.InetAddress
import java.net.ServerSocket
import java.net.Socket
import kotlin.concurrent.thread

/**
 * The app's files over HTTP/1.1 on 127.0.0.1:[port], one request a connection, GET only, the query ignored; [made]'s
 * paths before the assets; 403 to a request without the cookie `key=<key>`. Throws if the port is held.
 * Why a socket and not `shouldInterceptRequest`: docs/native/evidence/viewer-in-app-shell.md §Setup runs.
 */
class AssetServer(
    private val assets: AssetManager,
    port: Int,
    private val key: String,
    private val made: Map<String, ByteArray>,
    private val headers: Map<String, String>,
) {
    private val socket = ServerSocket(port, 50, InetAddress.getByName("127.0.0.1"))

    fun start() = thread(isDaemon = true, name = "asset-server") {
        while (!socket.isClosed) {
            val client = try { socket.accept() } catch (e: IOException) { break }
            thread(isDaemon = true) { client.use(::answer) }
        }
    }

    fun close() = socket.close()

    private fun answer(client: Socket) {
        val reader = BufferedReader(InputStreamReader(client.getInputStream(), Charsets.ISO_8859_1))
        val target = reader.readLine()?.split(" ")?.getOrNull(1) ?: return
        var keyed = false
        while (true) {
            val line = reader.readLine() ?: return
            if (line.isEmpty()) break
            if (line.startsWith("Cookie:", ignoreCase = true)) keyed = keyed || line.substringAfter(':').split(';').any { it.trim() == "key=$key" }
        }
        val path = target.substringBefore('?')
        val body = if (!keyed) null else made[path] ?: try { assets.open(path.removePrefix("/")).use { it.readBytes() } } catch (e: IOException) { null }
        val status = if (!keyed) "403 Forbidden" else if (body == null) "404 Not Found" else "200 OK"
        val fields = headers + mapOf(
            "Content-Type" to (if (body == null) "text/plain" else mimeType(path)),
            "Content-Length" to "${body?.size ?: 0}",
            "Connection" to "close",
        )
        val out = client.getOutputStream()
        out.write(("HTTP/1.1 $status\r\n" + fields.entries.joinToString("") { "${it.key}: ${it.value}\r\n" } + "\r\n").toByteArray(Charsets.ISO_8859_1))
        body?.let(out::write)
        out.flush()
    }

    private fun mimeType(path: String): String = when {
        path.startsWith("/series/") -> "application/json"
        else -> when (path.substringAfterLast('.', "")) {
            "html" -> "text/html"
            "js", "mjs" -> "text/javascript"
            "wasm" -> "application/wasm"
            "json" -> "application/json"
            "css" -> "text/css"
            "svg" -> "image/svg+xml"
            else -> "application/octet-stream"
        }
    }
}
