/** The round's hook in the viewer, `?round=<host>&at=<k>`: one load recorded, then the host's next. lab/devices/README.md §The round */
import { Cine, now } from "../../client/view/clock.js";
import { memoryWindow } from "../../client/view/controller.js";
import { beaconHooks } from "./beacon.js";
import * as roundView from "./round-view.js";
import { bench, exactFill } from "./bench.js";
import { TICK_MS, fillFailure, heldFrames, largestGap, losslessFailure, verdict } from "./round.mjs";

const epochMs = () => performance.timeOrigin + performance.now();
const VIEW_MODULE = new URL("./round-view.js", import.meta.url).href;
/** ms between two moves of cell W's drag, how long a move may wait for its paint, and the fewest moves a load makes. */
const DRAG_EVERY_MS = 50;
const DRAG_PAINT_MS = 2000;
const DRAG_MOVES = 20;
/** ms after the fill's end that cell S waits for writes behind it; a frame not written by then is recorded unwritten. */
const STORE_DRAIN_MS = 30000;

export function roundHooks(q) {
  const k = Number(q.get("at"));
  const fillS = Number(q.get("fillS") ?? 120);
  const decoders = q.has("decoders") ? Number(q.get("decoders")) : null;
  const { recorder, finished } = beaconHooks(q, { step: k, cell: q.get("cell"), arm: q.get("arm"), counted: q.get("counted") !== "0", decoders, cores: navigator.hardwareConcurrency });
  holdScreen(recorder);
  const ticks = [performance.now()];
  const ticker = setInterval(() => ticks.push(performance.now()), TICK_MS);
  let left = false;
  const leave = async (failure) => {
    if (left) return;
    left = true;
    clearInterval(ticker);
    ticks.push(performance.now());
    recorder.record("verdict", verdict(failure, largestGap(ticks)));
    await recorder.drain();
    location.assign(new URL(`/next?after=${k}`, q.get("round")));
  };
  const late = setTimeout(() => leave(`no ${q.has("bench") ? "bench end" : "fill"} in ${fillS} s`), fillS * 1000);
  let thread = null;
  let dragged = null;
  let stored = null;
  return {
    ...(q.get("thread") === "1" && { viewModule: VIEW_MODULE }),
    // `?thread=1`: the view's thread timed from the dial, its record kept per phase (round-view.js).
    dialled(page) {
      if (q.get("thread") !== "1") return;
      thread = page.worker ? { watch: () => page.worker.check("watch"), read: () => page.worker.check("read") }
        : { watch: async () => roundView.watch(page), read: async () => roundView.read() };
      thread.watch();
      if (q.get("seq") === "drag") dragged = dragDuringFill(page);
      if (q.has("store")) stored = storeDuringFill(page, q.get("store"), Number(q.get("storeBytes")));
    },
    // Cell 1 before the viewer dials, which it then never does: the load is the bench's alone.
    ...(q.has("bench") && { started: async () => {
      let failure;
      try {
        const [meta, transport] = await Promise.all([globalThis.viewerMetadata, globalThis.viewerTransport]);
        const r = await bench({ meta, transport, count: Number(q.get("bench")), decoders });
        recorder.record("bench", r);
        failure = r.failure;
      } catch (e) {
        failure = `bench: ${e?.message ?? e}`;
      }
      leave(failure);
      await new Promise(() => {});
    } }),
    async finished(ledger, page) {
      clearTimeout(late);
      const afterS = Number(q.get("afterS") ?? 300);
      setTimeout(() => leave(`no end ${afterS} s after the fill`), afterS * 1000);
      let failure;
      try {
        await finished(ledger);
        await fault(q.get("fault"));
        const quality = document.getElementById("quality");
        const lossless = document.getElementById("lossless");
        const meta = await globalThis.viewerMetadata;
        const held = heldFrames(meta, q.has("budget") ? Number(q.get("budget")) : memoryWindow(meta));
        recorder.record("memory", { budget: q.has("budget") ? Number(q.get("budget")) : null, window: held, received: ledger.frames?.length ?? 0, deviceMemory: navigator.deviceMemory ?? null, ...glFacts() });
        failure = fillFailure(ledger, held);
        const phase = async (name) => {
          const t = await thread?.read();
          if (t) recorder.record("thread", { phase: name, ...t });
          return t;
        };
        // A drag's last move gets its paint's time before the fill's record is read.
        const drags = await dragged;
        if (drags) await new Promise((r) => setTimeout(r, DRAG_PAINT_MS));
        const fill = await phase("fill");
        if (!failure && drags) failure = dragFailure(recorder, drags, fill?.paints ?? []);
        if (stored) {
          const s = await stored.end();
          recorder.record("store", s);
          if (!failure && s.error) failure = `store: ${s.error}`;
        }
        if (!failure && q.get("exactFill") === "1") {
          const r = await exactFill(await globalThis.viewerMetadata, await globalThis.viewerTransport, decoders);
          recorder.record("exactFill", r);
          failure = r.failure;
        }
        if (!failure && q.get("press") === "lossless") failure = await losslessFailure(quality, lossless);
        if (!failure && q.get("seq") === "view") failure = await viewSequence(q, recorder, { ...page, n: ledger.frames.length }, quality, lossless, phase);
      } catch (e) {
        failure = `after the fill: ${e?.message ?? e}`;
      }
      if (q.has("stall")) stall(Number(q.get("stall")));
      leave(failure);
    },
  };
}

/**
 * Cell 3's load after its fill, next-round.md §4: frame changes, cine, then exact frames, each with the page's thread
 * idle and then busy. Every frame stepped to is one never painted, so its ledger's `painted` is this step's paint.
 */
async function viewSequence(q, r, page, quality, lossless, phase = async () => {}) {
  const steps = Number(q.get("steps") ?? 20);
  const cineMs = Number(q.get("cineS") ?? 10) * 1000;
  if (page.n < 2 * steps + 1) return `${page.n} frames: cell 3's ${steps} steps idle and busy need ${2 * steps + 1}`;
  const busyWhile = async (busy, f) => {
    const lever = busy && (await busyThread(r));
    try {
      return await f();
    } finally {
      if (lever) lever.stop();
    }
  };
  const asked = [];
  for (const busy of [false, true]) {
    const why = await busyWhile(busy, async () => {
      for (let s = 0; s < steps; s += 1) {
        const failed = await step(page, asked, busy);
        if (failed) return failed;
      }
      return null;
    });
    if (why) return why;
    await phase(`steps ${busy ? "busy" : "idle"}`);
  }
  const painted = new Map((await page.ledger()).frames.map((f) => [f.i, f.painted]));
  r.record("frameChange", { steps: asked.map((a) => ({ ...a, ms: painted.get(a.i) - a.due })) });
  for (const busy of [false, true]) {
    const { draws, period } = await busyWhile(busy, () => cineRun(page, cineMs));
    r.record("cine", { busy, due: Math.floor(cineMs / period), painted: draws.length, draws });
    await phase(`cine ${busy ? "busy" : "idle"}`);
  }
  for (const busy of [false, true]) {
    const why = await step(page, [], false);
    if (why) return why;
    const exact = await busyWhile(busy, () => exactFrame(quality, lossless));
    r.record("exactFrame", { busy, i: page.shown()?.i, ...exact });
    if (exact.failure) return exact.failure;
  }
  return null;
}

/** ms: next-round.md §4 cell 3's lever, a long task of 100 ms every 250 ms on this, the viewer document's, thread. */
const BUSY_MS = 100;
const BUSY_EVERY_MS = 250;

/** The lever on, resolved once its first task has run, so what follows meets a busy thread. */
async function busyThread(r) {
  let tasks = 0;
  let first;
  const started = new Promise((resolve) => (first = resolve));
  const timer = setInterval(() => {
    const t0 = performance.now();
    while (performance.now() - t0 < BUSY_MS);
    tasks += 1;
    first();
  }, BUSY_EVERY_MS);
  r.record("busy", { on: true, ms: BUSY_MS, everyMs: BUSY_EVERY_MS });
  await started;
  return { stop: () => (clearInterval(timer), r.record("busy", { on: false, tasks })) };
}

/** `ms` of cine on the thread that holds the frames, on the timeout clock: each paint against the frames due. */
async function cineRun({ worker, controller, fps }, ms) {
  const t0 = now() + 2 * BUSY_EVERY_MS;
  const page = !worker && new Cine({ fps, t0, source: "timeout", show: async (i) => (await controller.show(i), controller.lastPaint?.drawn) });
  if (worker) worker.play(fps, t0, "timeout");
  await new Promise((r) => setTimeout(r, t0 + ms - now()));
  if (worker) worker.pause();
  else page.stop();
  return { period: 1000 / fps, draws: worker ? await worker.cine() : page.log };
}

/**
 * One frame change as a reader's key press, due at a random phase of the busy lever's period; a page task cannot
 * dispatch it while a long task runs, so its latency counts from when it was due (`due`), its dispatch beside it.
 */
async function step(page, asked, busy) {
  const wait = Math.random() * BUSY_EVERY_MS;
  const due = epochMs() + wait;
  await new Promise((r) => setTimeout(r, wait));
  const from = page.view.current;
  const i = from + 1 < page.n ? from + 1 : from - 1;
  asked.push({ i, busy, due, at: epochMs() });
  dispatchEvent(new KeyboardEvent("keydown", { key: i > from ? "ArrowRight" : "ArrowLeft", bubbles: true }));
  return (await until(() => page.shown()?.i === i, 10000)) ? null : `frame ${i} not painted 10 s after its step`;
}

/** The exact-frame latency: the Lossless control pressed, to its label showing; then back to the view. */
async function exactFrame(quality, lossless) {
  if (!(await until(() => !lossless.hidden && quality.className === "optimal", 10000))) return { failure: "no lossless button, or the label not optimal" };
  const shown = new Promise((resolve) => {
    const o = new MutationObserver(() => ["lossless", "failed"].includes(quality.className) && (o.disconnect(), resolve(epochMs())));
    o.observe(quality, { attributes: true, attributeFilter: ["class"] });
  });
  const at = epochMs();
  lossless.click();
  const end = await Promise.race([shown, new Promise((r) => setTimeout(() => r(null), 30000))]);
  if (end === null || quality.className !== "lossless") return { at, failure: `exact frame: ${quality.className} (${quality.textContent})` };
  lossless.click();
  return (await until(() => quality.className === "optimal", 10000)) ? { at, ms: end - at } : { at, ms: end - at, failure: "not back to optimal quality" };
}

const until = (done, ms) => new Promise((resolve) => {
  const t0 = performance.now();
  const poll = setInterval(() => {
    const ok = done();
    if (ok || performance.now() - t0 > ms) (clearInterval(poll), resolve(Boolean(ok)));
  }, 5);
});

/** The screen wake lock, asked at load, on each return to visible and after each release; every outcome recorded. */
function holdScreen(r) {
  const ask = async (why) => {
    try {
      const lock = await navigator.wakeLock.request("screen");
      r.record("wakeLock", { event: "acquired", why });
      lock.addEventListener("release", () => (r.record("wakeLock", { event: "released" }), document.visibilityState === "visible" && ask("released")));
    } catch (e) {
      r.record("wakeLock", { event: "refused", why, error: `${e.name}: ${e.message}` });
    }
  };
  ask("load");
  document.addEventListener("visibilitychange", () => {
    r.record("visibility", { state: document.visibilityState });
    if (document.visibilityState === "visible") ask("visible");
  });
}

/** The lab's faults after the fill, round_headless.sh's: `throw` rejects, `hang` never settles. */
async function fault(kind) {
  if (kind === "throw") throw new Error("injected fault");
  if (kind === "hang") await new Promise(() => {});
}

/** The lab's stall: the page's thread held for `ms`, so the runner's timers stop as a screen turned off would stop them. */
function stall(ms) {
  const t0 = performance.now();
  while (performance.now() - t0 < ms);
}

/** A renderer string of a software rasterizer; anything else is the device's GPU. */
const SOFTWARE = /SwiftShader|llvmpipe|softpipe|Software/i;

/**
 * WebGL2's largest texture side (phone-decode-route's MAX_TEXTURE_SIZE ask), whether it paints on a GPU or in software
 * (the renderer's name itself not kept: a public repository), and whether GPU time could be read; nulls without WebGL2.
 */
function glFacts() {
  const gl = document.createElement("canvas").getContext("webgl2");
  const debug = gl?.getExtension("WEBGL_debug_renderer_info");
  const facts = {
    maxTextureSize: gl?.getParameter(gl.MAX_TEXTURE_SIZE) ?? null,
    renderer: gl ? (SOFTWARE.test(gl.getParameter(debug ? debug.UNMASKED_RENDERER_WEBGL : gl.RENDERER)) ? "software" : "gpu") : null,
    timerQuery: gl ? Boolean(gl.getExtension("EXT_disjoint_timer_query_webgl2")) : null,
  };
  gl?.getExtension("WEBGL_lose_context")?.loseContext();
  return facts;
}

/**
 * Cell W: from frame 0's paint until the fill ends, and for DRAG_MOVES moves at least, window and level dragged on the
 * canvas (a primary drag, the viewer's), a move every DRAG_EVERY_MS; each move's `at` and whether the fill was still
 * running, read against the paints round-view.js kept.
 */
async function dragDuringFill({ shown, progress }) {
  if (!(await until(() => shown()?.i === 0, 30000))) return { failure: "drag: frame 0 not painted in 30 s" };
  const canvas = document.querySelector("canvas");
  const box = canvas.getBoundingClientRect();
  const at = (x) => ({ pointerId: 1, pointerType: "mouse", isPrimary: true, button: 0, buttons: 1, bubbles: true, clientX: box.left + x, clientY: box.top + box.height / 2 });
  canvas.dispatchEvent(new PointerEvent("pointerdown", at(box.width / 4)));
  const moves = [];
  for (let k = 1; k <= DRAG_MOVES || progress().have < progress().total; k += 1) {
    await new Promise((r) => setTimeout(r, DRAG_EVERY_MS));
    moves.push({ at: epochMs(), filling: progress().have < progress().total });
    canvas.dispatchEvent(new PointerEvent("pointermove", at(box.width / 4 + k)));
  }
  canvas.dispatchEvent(new PointerEvent("pointerup", at(box.width / 4 + moves.length)));
  return { moves };
}

/** Each move's latency to the first paint after it, recorded; a move with no paint in DRAG_PAINT_MS fails the load. */
function dragFailure(r, { failure, moves }, paints) {
  if (failure) return failure;
  const ms = moves.map((m) => (paints.find(([drawn]) => drawn >= m.at)?.[0] ?? Infinity) - m.at);
  r.record("drag", { moves: moves.map((m, k) => ({ ...m, ms: Number.isFinite(ms[k]) ? ms[k] : null })) });
  const lost = ms.findIndex((x) => !(x <= DRAG_PAINT_MS));
  return lost < 0 ? null : `drag: move ${lost} not painted in ${DRAG_PAINT_MS} ms`;
}

/**
 * Cell S: arm `none` writes nothing; `coded` and `decoded` hand each frame the fill receives to store-writes.js, a
 * worker of its own, at `frameBytes` a frame. Kept raw, as `[i, arrived, start, ms]` per write; round_read.py reduces.
 */
function storeDuringFill({ progress }, arm, frameBytes) {
  if (arm === "none") return { end: async () => ({ arm }) };
  const worker = new Worker(new URL("./store-writes.js", import.meta.url), { type: "module" });
  const replies = new Map();
  let id = 0;
  const call = (kind, m = {}) => new Promise((resolve) => (replies.set(++id, resolve), worker.postMessage({ kind, id, ...m })));
  worker.onmessage = ({ data }) => (replies.get(data.id)?.(data), replies.delete(data.id));
  const opened = call("open", { frameBytes });
  let sent = 0;
  let fillEnd = null;
  const feed = () => {
    const { have, total } = progress();
    for (; sent < have; sent += 1) worker.postMessage({ kind: "frame", i: sent, arrived: epochMs() });
    if (have >= total && fillEnd === null) (fillEnd = epochMs(), clearInterval(poll));
  };
  const poll = setInterval(feed, 5);
  return {
    async end() {
      feed();
      const open = await opened;
      const { writes = [], error } = open.error ? {} : await call("end", { untilMs: fillEnd + STORE_DRAIN_MS });
      worker.terminate();
      return { arm, frameBytes, frames: sent, fillEnd, writes, error: open.error ?? error };
    },
  };
}
