package net.wtpacs.chosenquic

import java.io.File
import kotlinx.coroutines.delay
import uniffi.web_transport.Client
import uniffi.web_transport.ClientConfig
import uniffi.web_transport.Session

/** One visit of docs/app/evidence/chosen-quic-webtransport.md: [arm]'s record into [dir]/<arm>.json, then done-<arm>.json. */
suspend fun visit(arm: String, plan: Plan, dir: File) {
    val record = Record(arm)
    val all = (0 until plan.count).toSet()
    val pin = if (arm == "wrong-pin") plan.pin.copyOf().also { it[0] = (it[0].toInt() xor 1).toByte() } else plan.pin
    val client = Client(ClientConfig(serverCertificateHashes = listOf(pin)))
    try {
        val session = record.dial(client, plan.url)
        if (session != null) {
            when (arm) {
                "fill" -> record.carry(session, record.control(session), listOf(fill(0, plan.count - 1)), all)
                "asks" -> record.carry(session, record.control(session), plan.order.map(::ask), all)
                "change" -> record.change(client, session, plan, dir)
                "wrong-pin" -> record.events += "a session opened under a wrong pin"
            }
            session.close(0u, "done")
        }
    } catch (e: Exception) {
        record.failures += e.toString()
    } finally {
        client.close(0uL, "done")
    }
    File(dir, "$arm.json").writeText(record.json().toString())
    File(dir, "done-$arm.json").writeText("{}")
}

/** The first half on one session; the network changed by the runner between the halves; the rest re-dialled if lost. */
private suspend fun Record.change(client: Client, first: Session, plan: Plan, dir: File) {
    val half = plan.count / 2
    val control = control(first)
    carry(first, control, listOf(fill(0, half - 1)), (0 until half).toSet())
    File(dir, "ready-change.json").writeText("{}")
    val go = File(dir, "go")
    repeat(180) { if (!go.exists()) delay(1000) }
    events += if (go.exists()) "go seen" else "no go within 180 s"
    val rest = (half until plan.count).toSet()
    val carried = try {
        carry(first, control, listOf(fill(half, plan.count - 1)), rest)
    } catch (e: Exception) {
        events += "the first session after the change: $e"
        false
    }
    events += "the first session carried the rest: $carried; closed: ${first.isClosed()}; reason: ${first.closeReason()}"
    val missing = rest - frames.keys
    if (missing.isEmpty()) return
    val second = dial(client, plan.url) ?: return
    try {
        carry(second, control(second), missing.sorted().map(::ask), missing)
        events += "re-dial asked ${missing.size} frames"
    } finally {
        second.close(0u, "done")
    }
}
