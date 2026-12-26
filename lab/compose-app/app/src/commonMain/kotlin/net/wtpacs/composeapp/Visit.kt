package net.wtpacs.composeapp

import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.boolean
import kotlinx.serialization.json.int
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import kotlin.concurrent.Volatile
import kotlin.time.TimeSource

private const val STEPS = 10
private const val IDLE_MS = 60_000L

/**
 * The visit of docs/native/evidence/compose-app.md §The visit: the plan is the core's, so the visit only says which
 * frame is shown and paints it once held; rows written to the app's files for the runner, in react-native-app.md's shape.
 */
class Visit(private val host: Host) {
    /** The visit's records are touched on this one thread only. */
    private val one = Dispatchers.Default.limitedParallelism(1)
    private val core = host.core
    private val started = TimeSource.Monotonic.markNow()
    private val steps = mutableListOf<JsonElement>()
    private val shown = mutableListOf<JsonObject>()
    private val native = mutableListOf<JsonElement>()
    private val paints = mutableListOf<JsonElement>()
    private val errors = mutableListOf<JsonElement>()
    private val arrived = mutableMapOf<Int, JsonElement>()
    /** When the core's event for each frame was taken, in the visit's ms. */
    private val arrivedAt = mutableMapOf<Int, Double>()
    private var networks = 0
    @Volatile
    private var open = true
    private var view: JsonElement = JsonNull

    private fun now() = started.elapsedNow().inWholeMicroseconds / 1000.0

    private fun obj(vararg pairs: Pair<String, Any?>) = JsonObject(pairs.associate { (k, v) -> k to json(v) })

    private fun json(v: Any?): JsonElement = when (v) {
        null -> JsonNull
        is JsonElement -> v
        is Number -> JsonPrimitive(v)
        is Boolean -> JsonPrimitive(v)
        else -> JsonPrimitive(v.toString())
    }

    private fun step(name: String, vararg extra: Pair<String, Any?>) {
        steps += obj("name" to name, "at" to now(), *extra)
    }

    private suspend fun until(what: String, seconds: Int, test: () -> Boolean) {
        val t = TimeSource.Monotonic.markNow()
        while (!test()) {
            if (t.elapsedNow().inWholeSeconds > seconds) error("$what: not within $seconds s")
            delay(50)
        }
    }

    private fun state() = Json.parseToJsonElement(core.state()).jsonObject

    private fun paint(i: Int, keep: String) {
        val r = Json.parseToJsonElement(core.paint(i, keep)).jsonObject
        paints += JsonObject(r.filterKeys { it != "display" || keep.isNotEmpty() } + ("i" to JsonPrimitive(i)))
        shown += obj("i" to i, "exact" to arrived[i], "at" to now())
    }

    /** The frame shown is `i`; painted once the store holds it. */
    private suspend fun show(i: Int, keep: String) {
        core.show(i, 0)
        until("frame $i held", 120) { arrived.containsKey(i) && state()["held"]!!.jsonPrimitive.boolean }
        paint(i, keep)
    }

    /**
     * docs/native/evidence/idle-session-redial.md §Protocol: nothing asked for IDLE_MS, then the one frame `i`; its wait
     * ends at the core's event, `polledMs` at the 50 ms poll that saw it (docs/transport/evidence/keep-alive-on-a-phone.md §5).
     */
    private suspend fun next(i: Int) {
        delay(IDLE_MS)
        val asked = now()
        core.show(i, 1)
        until("frame $i held", 120) { arrived.containsKey(i) }
        step("next", "i" to i, "waitMs" to arrivedAt.getValue(i) - asked, "polledMs" to now() - asked)
    }

    /** The core's events, waited for on another thread and taken on the visit's own. */
    private fun pump(scope: CoroutineScope) = scope.launch(Dispatchers.Default) {
        while (open) {
            val events = Json.parseToJsonElement(core.events(200)).jsonArray
            withContext(one) { take(events) }
        }
    }

    private fun take(events: JsonArray) {
        for (e in events) {
            val o = e.jsonObject
            val frame = o["frame"]
            if (frame == null) {
                native += o
                if (o["network"] != null) networks++
                continue
            }
            if (native.none { it.jsonObject["collectThread"] != null }) native += obj("collectThread" to o["thread"])
            arrived[frame.jsonPrimitive.int] = o["exact"] ?: JsonNull
            arrivedAt.getOrPut(frame.jsonPrimitive.int) { now() }
        }
    }

    suspend fun run() = withContext(one) { visit() }

    private suspend fun visit() {
        val kind = host.kind
        val visit = Json.parseToJsonElement(host.read("visit.json") ?: error("no visit.json")).jsonObject
        val meta = visit["metadata"]!!.jsonObject
        val n = meta["frameCount"]!!.jsonPrimitive.int
        val mid = n / 2
        var fill: JsonObject? = null
        val scope = CoroutineScope(one)
        try {
            until("the view's surface", 60) { host.attached() }
            step("open")
            core.open(visit["url"]!!.jsonPrimitive.content, visit["cert"]!!.jsonPrimitive.content, meta.toString(), host.files)
            pump(scope)
            // The change and idle visits ask frame 0 alone; the change visit the rest once the runner has taken Wi-Fi away.
            core.show(0, if (kind == "change" || kind == "idle") 1 else 0)
            until("first frame", 120) { arrived.containsKey(0) }
            paint(0, "first")
            step("first", "exact" to arrived[0])
            save(kind, n)
            if (kind == "idle") next(mid) else {
                if (kind == "change") {
                    host.write("ready-change.json", "{}")
                    until("the runner's go", 120) { host.read("go") != null }
                    step("go")
                    core.show(0, 0)
                }
                until("fill", 600) { state().let { it["exact"]!!.jsonPrimitive.int + it["inexact"]!!.jsonPrimitive.int == n } }
                val s = state()
                fill = obj("exact" to s["exact"], "inexact" to s["inexact"])
                step("fill", "fillMs" to core.sinceOpen(), "seen" to fill)
                if (kind == "change") {
                    runCatching { until("both changes", 120) { networks >= 2 } }.onFailure { errors += obj("scope" to "change", "reason" to it.message) }
                }
                show(mid, "jump")
                step("jump", "i" to mid, "lastShown" to shown.last())
                for (k in 1..STEPS) show((mid + k) % n, if (k == STEPS) "scroll" else "")
                step("scroll", "i" to (mid + STEPS) % n, "lastShown" to shown.last())
            }
            view = Json.parseToJsonElement(host.viewRect())
        } catch (e: Throwable) {
            errors += obj("scope" to "visit", "reason" to (e.message ?: e.toString()))
        }
        open = false
        delay(300)
        save(kind, n)
        host.write("done-$kind.json", "{}")
    }

    private fun save(kind: String, n: Int) {
        val rows = obj(
            "kind" to kind, "missing" to JsonArray(emptyList()), "n" to n, "dpr" to 1, "side" to SIDE,
            "steps" to JsonArray(steps.toList()), "shown" to JsonArray(shown.toList()), "native" to JsonArray(native.toList()),
            "paints" to JsonArray(paints.toList()), "errors" to JsonArray(errors.toList()), "view" to view, "done" to now(),
        )
        host.write("$kind.json", rows.toString())
    }
}
