// node lab/ask-order/trace.mjs <rule> <written> [--trace]: the page's real controller through an opening, ten steps, a fast
// scroll, a jump with asks owed and a jump from rest, against a server rule, `written` frames handed to QUIC ahead of the wire. docs/transport/evidence/ask-order.md
import { Controller, openingWant } from "../../client/view/controller.js";

const N = 120;
const WINDOW = 24;
const ASK_DEPTH = 4;
const [rule = "ships", written = "4"] = process.argv.slice(2);
const W = Number(written);
const RULES = ["ships", "newest", "named", "list"];
if (!RULES.includes(rule) || !(W >= 1)) throw new Error(`usage: trace.mjs ${RULES.join("|")} <written ≥ 1> [--trace]`);
/** ships and newest run the page's real downloader; named and list replace it with the message they propose. */
const realPage = rule === "ships" || rule === "newest";
const settle = () => new Promise((r) => setTimeout(r, 0));

globalThis.navigator ??= { hardwareConcurrency: 2 };
globalThis.addEventListener ??= () => {};
globalThis.onmessage ??= null;
const log = [];
const owed = new Set();
let gesture = "opening";
let tick = 0;
const note = (kind, what) => {
  log.push({ tick, gesture, kind, ...what });
  if (kind === "ask") owed.add(what.i);
  if (kind === "arrived") owed.delete(what.i);
};

/**
 * The server: `inHand` not yet written, `wire` handed to QUIC (at most W), each with a rank; a tick delivers the
 * highest-ranked written frame whole. Rules: ships (planner.rs, link.rs: asks in arrival order above the fill, an ask
 * ends the fill), newest (the newest ask first, unwritten older asks dropped, written ones kept below it), named and
 * list (the newest want's order; what it no longer names dropped if unwritten, else ranked below).
 */
const server = { inHand: [], wire: [], fill: null, seq: 0, dropped: new Set(), order: null, later: [] };
const rankOf = (job) => {
  if (server.order) return server.order.has(job.i) ? -server.order.get(job.i) : -Infinity;
  if (job.ask) return rule === "newest" ? 1e9 + job.seq : 1e9 - job.seq;
  return -job.seq;
};
function arrive(job) {
  job.seq = ++server.seq;
  if (rule === "newest") {
    for (const old of server.inHand) server.dropped.add(old.i), note("dropped", { i: old.i });
    server.inHand = [];
  }
  if (job.ask && rule === "ships") server.fill = null;
  server.inHand.push(job);
  topUp();
}
function topUp() {
  while (rule === "named" && server.later.length && server.inHand.length + server.wire.length < ASK_DEPTH) server.inHand.push(server.later.shift());
  while (server.wire.length < W) {
    const next = server.inHand.shift() ?? fillNext();
    if (!next) return;
    server.wire.push(next);
  }
}
function fillNext() {
  const f = server.fill;
  if (!f) return null;
  const i = f.from++;
  if (f.from > f.to) server.fill = null;
  return { i, seq: ++server.seq, deliver: f.onFrame };
}
function serveOne() {
  topUp();
  if (!server.wire.length) return null;
  server.wire.sort((a, b) => rankOf(b) - rankOf(a));
  const job = server.wire.shift();
  job.deliver({ frameIndex: job.i, bytes: new Uint8Array(4), timing: {} });
  topUp();
  return job.i;
}
/** named and list: the newest want replaces what is unwritten; `named` keeps ASK_DEPTH of it named at a time, `list` names it all. */
function newWant(misses) {
  note(rule, { names: misses.slice() });
  server.order = new Map(misses.map((i, at) => [i, at]));
  const onWire = new Set(server.wire.map((j) => j.i));
  for (const j of server.inHand) if (!server.order.has(j.i)) server.dropped.add(j.i), note("dropped", { i: j.i });
  const jobs = misses.filter((i) => !onWire.has(i)).map((i) => ({ i, deliver: (f) => take(f.frameIndex) }));
  if (rule === "named") (server.inHand = []), (server.later = jobs);
  else server.inHand = jobs;
  topUp();
}

globalThis.fakeTransport = {
  connect: async (_u, _h, options) => {
    if (options.fill) (server.fill = { ...options.fill }), note("fill", { from: options.fill.from, to: options.fill.to, dial: true }), topUp();
    return {
      requestFrame: (i) => new Promise((deliver) => (note("ask", { i }), arrive({ i, ask: true, deliver }))),
      fillFrames: (from, to, onFrame) => (note("fill", { from, to }), (server.fill = { from, to, onFrame }), topUp()),
      stats: () => ({ closed: null, lastByteAt: performance.now() }),
      endStream: async () => {},
      releaseWireBuffer() {},
      close() {},
    };
  },
};

const c = new Controller({ meta: { frameCount: N, width: 3, height: 2 }, decode: Infinity, budget: WINDOW, size: { width: 2, height: 3, dpr: 1 }, emit: () => {}, paint: () => ({}) });
const info = () => ({ pixels: new Uint16Array(6).buffer, width: 3, height: 2, bits: 16, components: 1, signed: false, min: 0, max: 0, exact: true, stamps: {} });
const take = (i) => (note("arrived", { i, wanted: c.store.asked.includes(i) || c.store.has(i) }), c.take({ frameIndex: i, info: info() }));
globalThis.postMessage = (m) => m.kind === "frame" && take(m.index);
const first = openingWant(N, { decode: Infinity, keepMs: 0 }, WINDOW);
if (realPage) {
  await import("../../client/transport/downloader.js");
  const transport = "data:text/javascript,export const TransportSession = globalThis.fakeTransport;";
  await onmessage({ data: { kind: "start", config: { transport, decode: false, decoders: 0, survival: false, askDepth: ASK_DEPTH, want: first } } });
}
c.store.downloader = {
  want: (indices, decodeFirst) => {
    note("want", { current: c.current, misses: indices.slice() });
    if (realPage) onmessage({ data: { kind: "want", indices, decodeFirst } });
    else newWant(indices);
  },
};
c.store.want(c.want(), c.decodeFirst);
if (realPage) await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
await settle();

/** Each stop the reader makes, and the tick it was first held: a stop already held waited 0. */
const stops = [];
function stopAt(i) {
  c.show(i);
  stops.push({ gesture, i: c.current, at: tick, held: c.store.has(c.current) ? tick : null });
}
/** When each gesture begins: asks sent and not landed (today's page), or frames the server still holds named (named, list). */
const owedAtStart = {};
const owedNow = () => (realPage ? owed.size : server.inHand.length + server.wire.length + server.later.length);
async function run(ticks, stepsPerTick = 0, everyTicks = 1) {
  for (let t = 0; t < ticks; t++) {
    if (stepsPerTick && t % everyTicks === 0) for (let s = 0; s < stepsPerTick; s++) stopAt(c.current + 1), await settle();
    tick++;
    serveOne();
    await settle();
    for (const s of stops) if (s.held === null && !s.left && c.store.has(s.i)) s.held = tick;
  }
}
stops.push({ gesture, i: 0, at: 0, held: null });
await run(30);
gesture = "steady";
owedAtStart.steady = owedNow();
await run(20, 1, 2);
gesture = "fast";
owedAtStart.fast = owedNow();
await run(10, 3);
await run(10);
gesture = "jump";
owedAtStart.jump = owedNow();
stopAt(90);
await settle();
await run(60);
gesture = "jumpFromRest";
owedAtStart.jumpFromRest = owedNow();
const unheldBeforeRest = stops.filter((s) => s.held === null).length;
stops.forEach((s) => (s.left = true));
stopAt(60);
await settle();
await run(60);

if (process.argv.includes("--trace"))
  for (const e of log) {
    const what = e.kind === "want" ? `at ${e.current}: ${e.misses.join(" ")}` : e.names ? e.names.join(" ") : e.kind === "fill" ? `${e.from}-${e.to}${e.dial ? " (dial)" : ""}` : `${e.i}${e.wanted === false ? " (no longer wanted)" : ""}`;
    console.log(`${String(e.tick).padStart(3)} ${e.gesture.padEnd(12)} ${e.kind.padEnd(7)} ${what}`);
  }
/** Each ask against the want it was sent under: the farthest it wants, farther than every ask still owed, or nearer than one. */
const placed = {};
{
  let misses = [];
  const owed = new Set();
  for (const e of log) {
    if (e.kind === "want") misses = e.misses;
    if (e.kind === "arrived") owed.delete(e.i);
    if (e.kind !== "ask") continue;
    const rank = (i) => (misses.includes(i) ? misses.indexOf(i) : Infinity);
    const p = (placed[e.gesture] ??= { farthestWanted: 0, fartherThanOwed: 0, nearerThanAnOwed: 0 });
    const others = [...owed].map(rank);
    p.farthestWanted += rank(e.i) === misses.length - 1;
    p.fartherThanOwed += others.every((r) => r < rank(e.i));
    p.nearerThanAnOwed += others.some((r) => r > rank(e.i));
    owed.add(e.i);
  }
}
const summary = {};
for (const g of ["opening", "steady", "fast", "jump", "jumpFromRest"]) {
  const mine = stops.filter((s) => s.gesture === g);
  const waits = mine.map((s) => (s.held ?? Infinity) - s.at);
  summary[g] = {
    owedAtStart: owedAtStart[g] ?? 0,
    stops: mine.length,
    waited: waits.filter((w) => w > 0).length,
    neverHeld: waits.filter((w) => w === Infinity).length,
    longest: Math.max(0, ...waits.filter((w) => w < Infinity)),
    last: waits.at(-1),
    stale: log.filter((e) => e.gesture === g && e.kind === "arrived" && !e.wanted).length,
    dropped: log.filter((e) => e.gesture === g && e.kind === "dropped").length,
    asks: log.filter((e) => e.gesture === g && e.kind === "ask").length,
    ...placed[g],
  };
}
const owedForever = [...server.dropped].filter((i) => c.store.asked.includes(i) && !c.store.has(i));
console.log(JSON.stringify({ rule, written: W, ...summary, owedForever, unheldBeforeRest }));
process.exit(0);
