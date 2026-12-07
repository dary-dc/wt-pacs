// The decodes a move costs, counted headless with the product's own FrameStore, wantFrom and downloader.js; the
// transport and the decoders are stand-ins, a frame's decode one tick. docs/client/evidence/revisit-cost.md §4
//
//   node lab/revisit-cost/decodes.mjs [OUT.jsonl]     N=50 W=15 GS=1,8,16
import { appendFileSync, writeFileSync } from "node:fs";
import { wantFrom } from "../../client/view/controller.js";
import { FrameStore } from "../../client/view/store.js";

const env = process.env;
const N = Number(env.N || 50), W = Number(env.W || 15), GS = (env.GS || "1,8,16").split(",").map(Number);
const OUT = process.argv[2];
/** Lab lever: the store's budget in frames; the product's is max(W, 2G) in groups, W at G = 1 (controller.js). */
const budgetOf = (g) => Number(env.BUDGET || (g > 1 ? Math.max(W, 2 * g) : W));
const settle = () => new Promise((r) => setTimeout(r, 0));

Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 4 }, configurable: true });
globalThis.postMessage = () => {};
globalThis.onmessage ??= null;
globalThis.addEventListener ??= () => {};
const decoders = [];
globalThis.Worker = class {
  constructor() {
    this.pending = [];
    this.id = decoders.length;
    decoders.push(this);
  }
  postMessage(m) {
    if (m.kind === "init") queueMicrotask(() => this.onmessage({ data: { kind: "ready" } }));
    if (m.kind === "decode") this.pending.push(m);
  }
  terminate() {}
};
globalThis.fakeTransport = {
  connect: async () => ({
    requestFrame: async (i) => ({ frameIndex: i, bytes: new Uint8Array(4), timing: {} }),
    stats: () => ({ closed: null, lastByteAt: performance.now() }),
    fillFrames: (from, to, onFrame) => queueMicrotask(() => { for (let i = from; i <= to; i++) onFrame({ frameIndex: i, bytes: new Uint8Array(4), timing: {} }); }),
    endStream: async () => {},
    releaseWireBuffer() {},
    close() {},
  }),
};
const transport = "data:text/javascript,export const TransportSession = globalThis.fakeTransport;";

/** Of the decodes of held frames, those a later miss of their group decodes against: what held frames given as references would save. */
const asReference = (decoded, held, g) =>
  decoded.filter((d, at) => held.has(d.index) && decoded.slice(at + 1).some((e) => Math.floor(e.index / g) === Math.floor(d.index / g) && e.index > d.index && !held.has(e.index))).length;

/** The same over a whole visit, across moves: a decode of a frame held at that moment that its decoder's chain then carries to a frame not held. */
const referencesInVisit = (log) =>
  log.filter((d, at) => {
    if (!d.held) return false;
    for (const e of log.slice(at + 1)) {
      if (e.decoder !== d.decoder) continue;
      if (e.key || e.index <= d.index) return false;
      if (!e.held) return true;
    }
    return false;
  });
const asReferenceInVisit = (log) => referencesInVisit(log).length;

/** One visit: a fresh downloader, store and reader at G `g`. */
async function visit(g, label) {
  decoders.length = 0;
  await import(`../../client/transport/downloader.js?${label}`);
  const downloader = globalThis.onmessage;
  await downloader({ data: { kind: "start", config: { transport, survival: false, decoders: 3, perDecoder: 2, decoderWorker: "x", groupLength: g, frameCount: N } } });
  await downloader({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  const store = new FrameStore({ arrived: () => {}, budget: budgetOf(g), frames: N });
  store.downloader = { want: (indices, decodeFirst) => downloader({ data: { kind: "want", indices, decodeFirst } }) };
  const log = [];
  let [current, toward, lastStep, wantedGroups, waiting] = [0, 0, 0, new Set(), false];
  /** The controller's step (controller.js `show`): the direction, the want, its misses to the downloader. */
  const step = async (to) => {
    const sign = Math.sign(to - current);
    if (sign) [toward, lastStep] = [sign === lastStep ? sign : 0, sign];
    current = to;
    store.near = to;
    const order = wantFrom(current, N, true, W, g, wantedGroups, toward);
    wantedGroups = new Set(order.map((i) => Math.floor(i / g)));
    store.want(order);
    for (let k = 0; k < 4; k++) await settle();
  };
  /** Every busy decoder ends one decode: one tick. */
  const tick = async () => {
    let busy = false;
    for (const d of decoders) {
      const m = d.pending.shift();
      if (!m) continue;
      busy = true;
      log.push({ index: m.index, decoder: d.id, key: m.key, held: store.has(m.index), waiting });
      d.onmessage({ data: { kind: "done", index: m.index, gen: m.gen } });
      store.put(m.index, {}, () => downloader({ data: { kind: "ack", index: m.index, gen: m.gen } }));
    }
    for (let k = 0; k < 4; k++) await settle();
    return busy;
  };
  /** Ticks until frame `i` is held (0 if held already), then up to `more` ticks; the decodes in all. */
  const move = async (to, more = Infinity) => {
    const from = log.length;
    const heldBefore = store.has(to);
    const heldAt = new Set(store.keys());
    await step(to);
    let wait = 0;
    waiting = true;
    while (!store.has(to) && (await tick())) wait++;
    waiting = false;
    const target = log.slice(from).filter((d) => d.index === to).length;
    for (let k = 0; k < more && (await tick()); k++);
    return { to, heldBefore, ticksToTarget: store.has(to) ? wait : null, decodes: log.length - from, decodedTarget: target, redecodedHeld: log.slice(from).filter((d) => heldAt.has(d.index)).length, asReference: asReference(log.slice(from), heldAt, g), decoded: log.slice(from).map((d) => d.index) };
  };
  return { step, tick, move, store, log };
}

// The counters' own checks: 35 is a miss of 32's group decoded after it, so 32 is a reference; 40 and 41 are another
// group's; 33 decoded after 35 is not 35's successor; a chain is cut by its decoder's next key, and one that reaches
// only held frames saves nothing.
const checks = [
  [asReference([{ index: 32 }, { index: 35 }, { index: 40 }], new Set([32, 40]), 8), 1],
  [asReference([{ index: 32 }, { index: 41 }], new Set([32]), 8), 0],
  [asReference([{ index: 35 }, { index: 33 }], new Set([35]), 8), 0],
  [asReferenceInVisit([{ index: 32, decoder: 0, held: true }, { index: 7, decoder: 1, held: false }, { index: 33, decoder: 0, held: false }]), 1],
  [asReferenceInVisit([{ index: 32, decoder: 0, held: true }, { index: 40, decoder: 0, key: true, held: false }, { index: 41, decoder: 0, held: false }]), 0],
  [asReferenceInVisit([{ index: 32, decoder: 0, held: true }, { index: 33, decoder: 1, held: false }]), 0],
  [asReferenceInVisit([{ index: 32, decoder: 0, held: true }, { index: 33, decoder: 0, held: true }]), 0],
];
checks.forEach(([got, want], i) => { if (got !== want) throw new Error(`counter check ${i} gives ${got}, not ${want}`); });

const rows = [];
const emit = (row) => {
  row = { w: W, ...row };
  rows.push(row);
  if (OUT) appendFileSync(OUT, JSON.stringify(row) + "\n");
};
if (OUT) writeFileSync(OUT, "");

/** One row a visit: its held-frame decodes, counted across its moves. */
const visited = (g, cell, v) => emit({ g, cell: "visit", of: cell, decodes: v.log.length, redecodedHeld: v.log.filter((d) => d.held).length, asReference: asReferenceInVisit(v.log), whileWaiting: referencesInVisit(v.log).filter((d) => d.waiting).length });

/** Opened at 0 and walked forward to 49, each step settled: the revisit's §1 visit, then `cell`. */
async function walked(g, label, record) {
  const v = await visit(g, label);
  await v.move(0);
  for (let i = 1; i < N; i++) {
    const r = await v.move(i);
    if (record) emit({ g, cell: "walk", ...r });
  }
  return v;
}

for (const g of GS) {
  for (const [cell, to] of [["K", 16], ["M", 20]]) {
    const v = await walked(g, `${g}-${cell}`, cell === "K");
    emit({ g, cell, ...(await v.move(to)) });
    visited(g, cell, v);
  }
  for (const [cell, more] of [["S-slow", Infinity], ["S-fast", 1]]) {
    const v = await walked(g, `${g}-${cell}`);
    for (let i = N - 2; i >= 0; i--) emit({ g, cell, ...(await v.move(i, more)) });
    for (let i = 1; i < N; i++) emit({ g, cell: `${cell}-then-forward`, ...(await v.move(i, more)) });
    visited(g, cell, v);
  }
  const v = await walked(g, `${g}-rock`);
  for (let r = 0; r < 4; r++) for (const i of [...Array(20).keys()].map((k) => 29 - k).concat([...Array(20).keys()].map((k) => 11 + k))) emit({ g, cell: "rock", ...(await v.move(i, 1)) });
  visited(g, "rock", v);
  for (let j = 16; j < N; j++) {
    const v = await visit(g, `${g}-jump-${j}`);
    await v.move(0);
    emit({ g, cell: "jump", ...(await v.move(j)) });
    visited(g, `jump-${j}`, v);
  }
}

const sum = (xs) => xs.reduce((a, b) => a + b, 0);
for (const g of GS) {
  const of = (cell) => rows.filter((r) => r.g === g && r.cell === cell);
  const walk = of("walk"), slow = of("S-slow"), fast = of("S-fast"), jump = of("jump").filter((r) => !r.heldBefore);
  const [k, m] = [of("K")[0], of("M")[0]];
  const stalls = (rs) => rs.filter((r) => !r.heldBefore);
  console.log(`W ${W} G ${g} (budget ${budgetOf(g)}): walk forward, decodes a step ${sum(walk.map((r) => r.decodes)) / walk.length}, steps waited ${stalls(walk).length}/${walk.length}, ticks to target max ${Math.max(...walk.map((r) => r.ticksToTarget))}`);
  console.log(`  K 49->16: ticks to target ${k.ticksToTarget}, decodes ${k.decodes}; M 49->20: ticks ${m.ticksToTarget}, decodes ${m.decodes}`);
  console.log(`  scroll back settled: steps waited ${stalls(slow).length}/${slow.length}, ticks waited ${sum(slow.map((r) => r.ticksToTarget))}, decodes ${sum(slow.map((r) => r.decodes))}`);
  console.log(`  scroll back, one tick a step: steps waited ${stalls(fast).length}/${fast.length}, ticks waited ${sum(fast.map((r) => r.ticksToTarget ?? 0))}, decodes ${sum(fast.map((r) => r.decodes))}`);
  const moves = rows.filter((r) => r.g === g && r.cell !== "visit"), visits = of("visit");
  console.log(`  decodes of a frame the store held at the move's start, every move: ${sum(moves.map((r) => r.redecodedHeld))}, of which a later miss decodes against: ${sum(moves.map((r) => r.asReference))}`);
  console.log(`  across each visit's moves: decodes of a held frame ${sum(visits.map((r) => r.redecodedHeld))}, of which its decoder's chain then carries to a frame not held: ${sum(visits.map((r) => r.asReference))}, decoded while the reader waited: ${sum(visits.map((r) => r.whileWaiting))} (${visits.filter((r) => r.asReference).map((r) => `${r.of} ${r.asReference}`).join(", ") || "none"})`);
  console.log(`  jump from 0 to a slice not held, ${jump.length} of 16..${N - 1}: ticks to target mean ${(sum(jump.map((r) => r.ticksToTarget)) / jump.length).toFixed(2)}, max ${Math.max(...jump.map((r) => r.ticksToTarget))}; decoded the target more than once: ${rows.filter((r) => r.g === g && r.decodedTarget > 1).length}`);
}
