package net.wtpacs.viewershell

import android.content.res.AssetManager
import java.io.BufferedReader
import java.io.IOException
import java.io.InputStreamReader
import java.net.InetAddress
import java.net.ServerSocket
import java.net.Socket
import kotlin.concurrent.thread

/**
 * The app's files over HTTP/1.1 on 127.0.0.1:[port], one request a connection, GET only, the query ignored; [replaced]'s
 * bytes, when given, in place of the file at its path.
 * Why not `shouldInterceptRequest`: docs/native/evidence/viewer-in-app-shell.md §Setup runs.
 */
class AssetServer(
    private val assets: AssetManager,
    val port: Int,
    private val headers: Map<String, String>,
    private val replaced: Pair<String, ByteArray?>,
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
        while (reader.readLine()?.isNotEmpty() == true) Unit
        val path = target.substringBefore('?')
        val file = path.removePrefix("/")
        val body = replaced.second.takeIf { file == replaced.first }
            ?: try { assets.open(file).use { it.readBytes() } } catch (e: IOException) { null }
        val status = if (body == null) "404 Not Found" else "200 OK"
        val fields = headers + mapOf(
            "Content-Type" to (if (body == null) "text/plain" else MainActivity.mimeType(path)),
            "Content-Length" to "${body?.size ?: 0}",
            "Connection" to "close",
        )
        val out = client.getOutputStream()
        out.write(("HTTP/1.1 $status\r\n" + fields.entries.joinToString("") { "${it.key}: ${it.value}\r\n" } + "\r\n").toByteArray(Charsets.ISO_8859_1))
        body?.let(out::write)
        out.flush()
    }
}
