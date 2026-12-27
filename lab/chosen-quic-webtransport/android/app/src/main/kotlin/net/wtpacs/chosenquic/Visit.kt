package net.wtpacs.chosenquic

import java.io.File
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.security.MessageDigest
import java.util.Collections
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.launch
import kotlinx.coroutines.withTimeoutOrNull
import org.json.JSONArray
import org.json.JSONObject
import uniffi.web_transport.Client
import uniffi.web_transport.BiStream
import uniffi.web_transport.Session

private const val MAX_STREAM_BYTES = 8uL + 64uL * 1024uL * 1024uL
private const val CARRY_TIMEOUT_MS = 120_000L

class Plan(json: JSONObject) {
    val url: String = json.getString("url")
    val pin: ByteArray = json.getString("cert").chunked(2).map { it.toInt(16).toByte() }.toByteArray()
    val count: Int = json.getInt("count")
    val order: List<Int> = json.getJSONArray("order").let { a -> List(a.length()) { a.getInt(it) } }
}

class Record(val arm: String) {
    val sessions = Collections.synchronizedList(mutableListOf<JSONObject>())
    val events = Collections.synchronizedList(mutableListOf<String>())
    val failures = Collections.synchronizedList(mutableListOf<String>())
    val refusals = Collections.synchronizedList(mutableListOf<String>())
    val frames = Collections.synchronizedMap(mutableMapOf<Int, JSONObject>())

    fun json(): JSONObject = JSONObject()
        .put("arm", arm)
        .put("sessions", JSONArray(sessions.toList()))
        .put("events", JSONArray(events.toList()))
        .put("failures", JSONArray(failures.toList()))
        .put("refusals", JSONArray(refusals.toList()))
        .put("frames", JSONObject().also { o -> frames.toMap().forEach { (i, f) -> o.put(i.toString(), f) } })
}

/** `[4B LE len][JSON]`, docs/WIRE.md §FoD messages. */
fun fod(json: String): ByteArray {
    val body = json.toByteArray()
    return ByteBuffer.allocate(4 + body.size).order(ByteOrder.LITTLE_ENDIAN).putInt(body.size).put(body).array()
}

fun fill(from: Int, to: Int) = fod("""{"op":"stream_frames","from":$from,"to":$to}""")
fun ask(frame: Int) = fod("""{"op":"request_frame","frame":$frame}""")

/** `[4B BE envelope_len][4B BE display_index][coded frame]`, docs/WIRE.md §The envelope; one frame a stream. */
fun Record.take(stream: ByteArray) {
    if (stream.size < 8) {
        failures += "stream of ${stream.size} bytes"
        return
    }
    val head = ByteBuffer.wrap(stream).order(ByteOrder.BIG_ENDIAN)
    val envelopeLen = head.getInt(0).toLong() and 0xffffffffL
    val index = head.getInt(4)
    if (envelopeLen + 4 != stream.size.toLong()) failures += "frame $index: envelope_len $envelopeLen, stream ${stream.size}"
    val digest = MessageDigest.getInstance("SHA-256").digest(stream.copyOfRange(8, stream.size))
    val prior = frames.put(index, JSONObject().put("bytes", stream.size - 8).put("sha256", digest.joinToString("") { "%02x".format(it) }))
    if (prior != null) events += "frame $index arrived twice"
}

suspend fun Record.dial(client: Client, url: String): Session? = try {
    client.connect(url).also { sessions += JSONObject().put("opened", true) }
} catch (e: Exception) {
    sessions += JSONObject().put("opened", false).put("error", e.toString())
    null
}

/** The session's one control stream (docs/WIRE.md: the client opens one), its refusals read as they come. */
suspend fun Record.control(session: Session): BiStream {
    val control = session.openBi()
    CoroutineScope(Dispatchers.IO).launch {
        try {
            while (true) {
                val len = ByteBuffer.wrap(control.recv.readExact(4uL)).order(ByteOrder.LITTLE_ENDIAN).int
                refusals += String(control.recv.readExact(len.toULong()))
            }
        } catch (_: Exception) {
        }
    }
    return control
}

/** Sends [asks] and reads one media stream per frame of [wanted], each as it comes. */
suspend fun Record.carry(session: Session, control: BiStream, asks: List<ByteArray>, wanted: Set<Int>): Boolean {
    asks.forEach { control.send.write(it) }
    return withTimeoutOrNull(CARRY_TIMEOUT_MS) {
        coroutineScope {
            repeat(wanted.size) {
                val media = session.acceptUni()
                launch { take(media.readToEnd(MAX_STREAM_BYTES)) }
            }
        }
        true
    } ?: false.also { events += "carry: ${wanted.size - frames.keys.intersect(wanted).size} frames not held after $CARRY_TIMEOUT_MS ms" }
}
