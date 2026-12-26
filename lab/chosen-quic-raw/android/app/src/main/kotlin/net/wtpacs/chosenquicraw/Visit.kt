package net.wtpacs.chosenquicraw

import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.os.ParcelFileDescriptor
import java.io.File
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.security.MessageDigest
import org.json.JSONArray
import org.json.JSONObject

private const val DIAL_TIMEOUT_MS = 10_000
private const val FRAME_TIMEOUT_MS = 60_000

class Server(json: JSONObject) {
    val port: Int = json.getInt("port")
    val pem: String = json.getString("pem")
    val sha256: String = json.getString("sha256")
}

class Plan(json: JSONObject) {
    val ip: String = json.getString("ip")
    val serverName: String = json.getString("server_name")
    val count: Int = json.getInt("count")
    val order: List<Int> = json.getJSONArray("order").let { a -> List(a.length()) { a.getInt(it) } }
    val servers: Map<String, Server> = json.getJSONObject("servers").let { o -> o.keys().asSequence().associateWith { Server(o.getJSONObject(it)) } }
}

class Record(val arm: String) {
    val sessions = mutableListOf<JSONObject>()
    val events = mutableListOf<String>()
    val failures = mutableListOf<String>()
    val refusals = mutableListOf<String>()
    val frames = mutableMapOf<Int, JSONObject>()

    fun json(): JSONObject = JSONObject()
        .put("arm", arm)
        .put("sessions", JSONArray(sessions))
        .put("events", JSONArray(events))
        .put("failures", JSONArray(failures))
        .put("refusals", JSONArray(refusals))
        .put("frames", JSONObject().also { o -> frames.forEach { (i, f) -> o.put(i.toString(), f) } })
}

/** `[4B LE len][JSON]`, docs/WIRE.md §FoD messages. */
fun fod(json: String): ByteArray {
    val body = json.toByteArray()
    return ByteBuffer.allocate(4 + body.size).order(ByteOrder.LITTLE_ENDIAN).putInt(body.size).put(body).array()
}

fun fill(from: Int, to: Int) = fod("""{"op":"stream_frames","from":$from,"to":$to}""")
fun ask(frame: Int) = fod("""{"op":"request_frame","frame":$frame}""")

fun hex(bytes: ByteArray) = bytes.joinToString("") { "%02x".format(it) }
fun sha256(bytes: ByteArray): ByteArray = MessageDigest.getInstance("SHA-256").digest(bytes)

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
    val prior = frames.put(index, JSONObject().put("bytes", stream.size - 8).put("sha256", hex(sha256(stream.copyOfRange(8, stream.size)))))
    if (prior != null) events += "frame $index arrived twice"
}

/** The handshake checked by quiche against `server`'s own certificate as the only root; the leaf's hash read after. */
fun Record.dial(plan: Plan, port: Int, roots: String, dir: File, fd: Int = Quic.socket()): Long? {
    val rootsFile = File(dir, "roots.pem").apply { writeText(roots) }
    val handle = Quic.dial(plan.serverName, plan.ip, port, rootsFile.path, fd, DIAL_TIMEOUT_MS)
    val opened = Quic.established(handle)
    sessions += JSONObject().put("opened", opened).put("port", port)
        .put("peer_cert_sha256", hex(sha256(Quic.peerCert(handle)))).put("quic", JSONObject(Quic.info(handle)))
    if (opened) return handle
    Quic.close(handle)
    return null
}

/** Sends [asks] on the control stream and takes server streams until every frame of [wanted] is held. */
fun Record.carry(handle: Long, asks: List<ByteArray>, wanted: Set<Int>): Boolean {
    for (message in asks) if (Quic.send(handle, message) != 0) failures += "send failed"
    while (!frames.keys.containsAll(wanted)) {
        val stream = Quic.next(handle, FRAME_TIMEOUT_MS) ?: break
        take(stream)
    }
    readRefusals(handle)
    val held = frames.keys.containsAll(wanted)
    if (!held) events += "carry: ${(wanted - frames.keys).size} frames not held"
    return held
}

private fun Record.readRefusals(handle: Long) {
    val bytes = ByteBuffer.wrap(Quic.control(handle)).order(ByteOrder.LITTLE_ENDIAN)
    while (bytes.remaining() >= 4) {
        val len = bytes.int
        if (len > bytes.remaining()) break
        refusals += String(ByteArray(len).also { bytes.get(it) })
    }
}

private fun Record.closeWith(handle: Long) {
    sessions.last().put("quic_end", JSONObject(Quic.info(handle)))
    Quic.close(handle)
}

/** One visit of docs/app/evidence/chosen-quic-raw.md: [arm]'s record into [dir]/<arm>.json, then done-<arm>.json. */
fun visit(arm: String, plan: Plan, dir: File, net: ConnectivityManager) {
    val record = Record(arm)
    val rooted = plan.servers.getValue("rooted")
    val all = (0 until plan.count).toSet()
    try {
        when (arm) {
            "fill" -> record.dial(plan, rooted.port, rooted.pem, dir)?.let { record.carry(it, listOf(fill(0, plan.count - 1)), all); record.closeWith(it) }
            "asks" -> record.dial(plan, rooted.port, rooted.pem, dir)?.let { record.carry(it, plan.order.map(::ask), all); record.closeWith(it) }
            "wrong-cert" -> record.dial(plan, rooted.port, plan.servers.getValue("other").pem, dir)?.let {
                record.events += "a session opened under a wrong root"
                record.closeWith(it)
            }
            "product-cert" -> plan.servers.getValue("product").let { p ->
                record.dial(plan, p.port, p.pem, dir)?.let { record.events += "the product's certificate opened"; record.closeWith(it) }
            }
            "change" -> record.change(plan, rooted, dir, net)
        }
    } catch (e: Throwable) {
        record.failures += e.toString()
    }
    File(dir, "$arm.json").writeText(record.json().toString())
    File(dir, "done-$arm.json").writeText("{}")
}

private fun describe(net: ConnectivityManager): String {
    val network = net.activeNetwork ?: return "none"
    val caps = net.getNetworkCapabilities(network)
    val kind = when {
        caps == null -> "?"
        caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) -> "wifi"
        caps.hasTransport(NetworkCapabilities.TRANSPORT_CELLULAR) -> "cellular"
        else -> "other"
    }
    return "$network $kind"
}

/** Frames 0 to half on one socket; the runner turns Wi-Fi off; the rest after migrate_source to a socket bound to the new network. */
private fun Record.change(plan: Plan, server: Server, dir: File, net: ConnectivityManager) {
    val half = plan.count / 2
    events += "default network before: ${describe(net)}"
    val handle = dial(plan, server.port, server.pem, dir) ?: return
    carry(handle, listOf(fill(0, half - 1)), (0 until half).toSet())
    File(dir, "ready-change.json").writeText("{}")
    val go = File(dir, "go")
    repeat(180) { if (!go.exists()) Thread.sleep(1000) }
    events += if (go.exists()) "go seen" else "no go within 180 s"
    events += "default network after: ${describe(net)}"
    val network = net.activeNetwork
    val fd = Quic.socket()
    if (network != null) {
        val socket = ParcelFileDescriptor.adoptFd(fd)
        network.bindSocket(socket.fileDescriptor)
        socket.detachFd()
        events += "new socket bound to $network"
    }
    events += "migrate_source: ${Quic.migrate(handle, fd)}"
    val rest = (half until plan.count).toSet()
    val carried = carry(handle, rest.sorted().map(::ask), rest)
    events += "the first connection carried the rest: $carried"
    closeWith(handle)
    val missing = rest - frames.keys
    if (missing.isEmpty()) return
    val second = dial(plan, server.port, server.pem, dir) ?: return
    carry(second, missing.sorted().map(::ask), missing)
    events += "re-dial asked ${missing.size} frames"
    closeWith(second)
}
