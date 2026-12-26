// node lab/ask-order/gestures.mjs <message> <case> [--rtt R] [--ws] [--mutant M] [--trace]: the page's real controller and
// downloader through one gesture, a model server with a round trip; one JSON row. `--all` writes every row to rows-gestures.jsonl.
// docs/design/evidence/list-every-gesture.md
import { spawnSync } from "node:child_process";
import { writeFileSync } from "node:fs";
import { Controller } from "../../client/view/controller.js";

export const MESSAGES = ["ships", "built", "whole", "new", "lessArriving"];
export const CASES = {
  opening: [[0, { at: 10 }], [40]],
  "steady-slow": [[0, { at: 40 }], [30, { steps: 10, every: 2 }], [20]],
  "steady-pace": [[0, { at: 40 }], [30, { steps: 20, every: 1 }], [20]],
  "steady-fast": [[0, { at: 40 }], [30, { steps: 30, every: 1 / 3 }], [30]],
  "run-to-12": [[0, { at: 10 }], [2, { to: 12, every: 1 / 4 }], [40]],
  "run-to-15": [[0, { at: 10 }], [2, { to: 15, every: 1 / 4 }], [40]],
  "run-to-19": [[0, { at: 10 }], [2, { to: 19, every: 1 / 4 }], [40]],
  "run-to-23": [[0, { at: 10 }], [2, { to: 23, every: 1 / 4 }], [40]],
  "run-to-19-held": [[0, { at: 10 }], [30, { to: 19, every: 1 / 4 }], [40]],
  "short-jump-ahead": [[0, { at: 10 }], [3, { jump: 18 }], [40]],
  "short-jump-back": [[0, { at: 18 }], [3, { jump: 10 }], [40]],
  turn: [[0, { at: 30 }], [30, { to: 45, every: 1 / 3 }], [2, { to: 38, every: 1 / 3 }], [40]],
  "far-jump": [[0, { at: 10 }], [30, { jump: 90 }], [40]],
  "jumps-in-a-row": [[0, { at: 10 }], [30, { jump: 90 }], [1, { jump: 50 }], [1, { jump: 70 }], [50]],
  return: [[0, { at: 10 }], [30, { to: 40, every: 1 }], [10, { jump: 10 }], [40]],
  "series-end": [[0, { at: 110 }], [30, { to: 119, every: 1 / 4 }], [30]],
  "burst-back": [[0, { at: 40 }], [30, { jump: 70 }], [0.5, { to: 72, every: 1 / 2 }], [0.5, { to: 70, every: 1 / 2 }], [40]],
  "finger-rate": [[0, { at: 40 }], [30, { steps: 40, every: 1 / 4 }], [40]],
};

const N = 120;
const WINDOW = 24;
const P = 4;
const arg = (name, fallback) => (process.argv.includes(name) ? process.argv[process.argv.indexOf(name) + 1] : fallback);
const flag = (name) => process.argv.includes(name);

if (flag("--all")) {
  const rows = [];
  for (const ws of [false, true])
    for (const rtt of ["0.25", "4"])
      for (const name of Object.keys(CASES))
        for (const message of MESSAGES) {
          if (ws && !["run-to-19", "short-jump-ahead", "far-jump", "turn", "burst-back"].includes(name)) continue;
          const extra = [...(ws ? ["--ws"] : []), ...(flag("--mutant") ? ["--mutant", arg("--mutant")] : [])];
          const r = spawnSync(process.execPath, [process.argv[1], message, name, "--rtt", rtt, ...extra], { encoding: "utf8" });
          if (r.status !== 0) throw new Error(`${message} ${name} ${rtt}: ${r.stderr}`);
          rows.push(r.stdout.trim());
        }
  writeFileSync(arg("--out", new URL("rows-gestures.jsonl", import.meta.url).pathname), rows.join("\n") + "\n");
  process.exit(0);
}

/** The page's claims, each a pinned cell; every `--mutant` of the server's rule breaks one. */
if (flag("--check")) {
  const cell = (message, name, rtt, ...more) => {
    const extra = [...more, ...(flag("--mutant") ? ["--mutant", arg("--mutant")] : [])];
    return JSON.parse(spawnSync(process.execPath, [process.argv[1], message, name, "--rtt", rtt, ...extra], { encoding: "utf8" }).stdout);
  };
  const claims = {
    "the whole list stops a fast run at one frame behind, ships at four": () => cell("whole", "run-to-19", "0.25").wait <= 1.5 && cell("ships", "run-to-19", "0.25").wait >= 4,
    "naming only what is new leaves the stop behind every older list": () => cell("new", "run-to-19", "0.25").behind.length >= 20,
    "less arriving leaves a paused frame last, the whole list does not": () => cell("lessArriving", "burst-back", "0.25").wait >= 10 && cell("whole", "burst-back", "0.25").wait <= 1,
    "what the newest list no longer names is let go, so next to nothing lands for nothing": () => ["run-to-19", "jumps-in-a-row"].every((n) => cell("whole", n, "0.25").forNothing <= 2),
    "a written frame the newest list names is raised to its place, so a turn lands nothing for nothing": () => cell("whole", "turn", "0.25").forNothing === 0,
    "a list crossing a landing sends nothing twice": () => ["run-to-12", "steady-fast", "burst-back"].every((n) => cell("whole", n, "4").twice === 0 && cell("whole", n, "0.25").twice === 0),
  };
  const failed = Object.entries(claims).filter(([, holds]) => !holds()).map(([claim]) => claim);
  console.log(failed.length ? `fails: ${failed.join("; ")}` : "all hold");
  process.exit(failed.length ? 1 : 0);
}

const [message, name] = process.argv.slice(2);
if (!MESSAGES.includes(message) || !CASES[name]) throw new Error(`usage: gestures.mjs ${MESSAGES.join("|")} ${Object.keys(CASES).join("|")}`);
const mutant = arg("--mutant", "");
const ws = flag("--ws");
// Units of one part: a frame is P parts on the wire, so a frame's time Tf is P units.
const rtt = Math.round(Number(arg("--rtt", "0.25")) * P);
const UP = Math.ceil(rtt / 2);
const DOWN = rtt - UP;
// "built": ships' asks on the server as built, quinn's 10 MB window in frames (2.15 MB at 0.25 Tf, 25 kB at 4 Tf), never overtaken.
const BUILT_WRITTEN = rtt <= 1 ? 5 : Infinity;
const WRITTEN = message === "built" ? BUILT_WRITTEN : Number(arg("--written", "2"));
const inOrder = ws || message === "built";
const bytesUp = (body) => JSON.stringify(body).length;

globalThis.navigator ??= { hardwareConcurrency: 2 };
globalThis.addEventListener ??= () => {};
globalThis.onmessage ??= null;
const settle = () => new Promise((r) => setTimeout(r, 0));
let t = 0;
const log = [];
const note = (kind, what) => log.push({ t, kind, ...what });

/**
 * The server. `queue` frames to write, best first; `written` handed to QUIC, at most WRITTEN, each with parts left; a
 * unit sends one part of the best-ranked written frame (the oldest written on a WebSocket). A list's frames rank by the
 * newest list first, in its order; what it no longer names is let go if no part is sent, else ranked last.
 */
const server = { seq: 0, queue: [], written: [], rank: new Map(), delivered: new Map(), fill: null, letGo: 0, memory: 0 };
const upPipe = [];
const downPipe = [];
const handlers = new Map();
const LAST = 1e15;
const rankOf = (i) => server.rank.get(i) ?? LAST;

function onList(frames) {
  const base = -++server.seq * 1e6;
  const named = new Set(frames);
  const remembered = (i) => server.delivered.has(i) && server.delivered.get(i) >= t - rtt;
  if (message !== "new" && mutant !== "no-let-go") {
    for (const [i, r] of server.rank) if (!named.has(i) && r < LAST) server.rank.set(i, LAST + r / 1e6);
    server.queue = server.queue.filter((i) => named.has(i) || (server.letGo++, note("let go", { i }), false));
    server.written = server.written.filter((w) => w.left < P || named.has(w.i) || (server.letGo++, note("reset", { i: w.i }), false));
    for (const i of server.rank.keys()) if (!named.has(i) && !server.written.some((w) => w.i === i)) server.rank.delete(i);
  }
  frames.forEach((i, at) => {
    const written = server.written.some((w) => w.i === i);
    if (!(written && mutant === "no-raise")) server.rank.set(i, base + at);
    if (!written && !server.queue.includes(i) && (mutant === "no-memory" || !remembered(i))) server.queue.push(i);
  });
  server.queue.sort((a, b) => rankOf(a) - rankOf(b));
  if (mutant === "oldest-first") server.queue.reverse();
}

function onAsk(i) {
  server.fill = null;
  server.rank.set(i, -LAST + ++server.seq);
  server.queue.push(i);
  server.queue.sort((a, b) => rankOf(a) - rankOf(b));
}

function topUp() {
  while (server.written.length < WRITTEN) {
    let i = server.queue.shift();
    if (i === undefined && server.fill) {
      i = server.fill.from++;
      server.rank.set(i, ++server.seq);
      if (server.fill.from > server.fill.to) server.fill = null;
    }
    if (i === undefined) return;
    server.written.push({ i, left: P, seq: ++server.seq });
  }
}

function sendPart() {
  topUp();
  if (!server.written.length) return;
  const begunFirst = (a, b) => (mutant === "finish-begun" ? (a.left < P ? 0 : 1) - (b.left < P ? 0 : 1) : 0);
  server.written.sort(inOrder ? (a, b) => a.seq - b.seq : (a, b) => begunFirst(a, b) || rankOf(a.i) - rankOf(b.i) || a.seq - b.seq);
  const w = server.written[0];
  w.left -= 1;
  downPipe.push({ at: t + 1 + DOWN, i: w.i, first: w.left === P - 1, last: w.left === 0 });
  if (w.left === 0) server.written.shift(), server.delivered.set(w.i, t), server.rank.delete(w.i);
  server.memory = Math.max(server.memory, server.rank.size + [...server.delivered.values()].filter((d) => d >= t - rtt).length);
}

let messagesUp = 0;
let bytes = 0;
const everNamed = new Set();
const up = (body, run) => {
  messagesUp += 1;
  bytes += bytesUp(body);
  upPipe.push({ at: t + UP, run });
};
const expand = (order) => order.flatMap(([a, b]) => Array.from({ length: Math.abs(b - a) + 1 }, (_, k) => a + Math.sign(b - a) * k));

const arriving = new Set();
const session = {
  arriving,
  want(order, onFrame, onError) {
    let frames = expand(order);
    for (const i of frames) handlers.set(i, onFrame);
    if (message === "new") frames = frames.filter((i) => !everNamed.has(i));
    frames.forEach((i) => everNamed.add(i));
    note("list", { frames });
    if (frames.length || message !== "new") up({ op: "want", order: ranges(frames) }, () => onList(frames));
  },
  requestFrame: (i) => new Promise((deliver) => (handlers.set(i, deliver), note("ask", { i }), up({ op: "frame", index: i }, () => onAsk(i)))),
  fillFrames: (from, to, onFrame) => {
    for (let i = from; i <= to; i++) handlers.set(i, onFrame);
    note("fill", { from, to });
    up({ op: "stream_frames", from, to }, () => ((server.fill = { from, to }), (server.queue = server.queue.filter((i) => i < from || i > to))));
  },
  stats: () => ({ closed: null, lastByteAt: performance.now() }),
  endStream: async () => {},
  releaseWireBuffer() {},
  close() {},
};
function ranges(frames) {
  const out = [];
  for (const i of frames) {
    const r = out.at(-1);
    if (r && Math.abs(i - r[1]) === 1 && (r[0] === r[1] || Math.sign(r[1] - r[0]) === i - r[1])) r[1] = i;
    else out.push([i, i]);
  }
  return out;
}

globalThis.fakeTransport = {
  connect: async (_u, _h, options) => {
    if (options.want) session.want(options.want.order, options.want.onFrame, options.want.onError);
    if (options.fill) {
      const { from, to, onFrame } = options.fill;
      for (let i = from; i <= to; i++) handlers.set(i, onFrame);
      server.fill = { from, to };
    }
    return session;
  },
};

const script = CASES[name];
const c = new Controller({ meta: { frameCount: N, width: 3, height: 2 }, decode: Infinity, budget: WINDOW, size: { width: 2, height: 3, dpr: 1 }, emit: () => {}, paint: () => ({}) });
const info = () => ({ pixels: new Uint16Array(6).buffer, width: 3, height: 2, bits: 16, components: 1, signed: false, min: 0, max: 0, exact: true, stamps: {} });
const landings = [];
const take = (i) => (everNamed.delete(i), c.take({ frameIndex: i, info: info() }));
globalThis.postMessage = (m) => m.kind === "frame" && take(m.index);
c.current = script[0][1].at;
const wantOnWire = { ships: undefined, built: undefined, whole: true, new: true, lessArriving: "lessArriving" }[message];
await import("../../client/transport/downloader.js");
const transport = "data:text/javascript,export const TransportSession = globalThis.fakeTransport;";
await onmessage({ data: { kind: "start", config: { transport, decode: false, decoders: 0, survival: false, askDepth: 4, wantOnWire, want: c.want() } } });
c.store.downloader = { want: (indices, decodeFirst) => onmessage({ data: { kind: "want", indices, decodeFirst } }) };
c.show(c.current);
await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
await settle();

const stops = [];
const stopAt = (i) => (c.show(i), stops.push({ i: c.current, at: t, held: c.store.has(c.current) ? t : null, behind: [] }));
stops.push({ i: c.current, at: 0, held: null, behind: [] });
async function unit() {
  for (const m of upPipe.filter((m) => m.at <= t)) m.run();
  upPipe.splice(0, Infinity, ...upPipe.filter((m) => m.at > t));
  sendPart();
  t += 1;
  for (const d of downPipe.filter((d) => d.at <= t)) {
    if (d.first) arriving.add(d.i);
    if (d.last) {
      arriving.delete(d.i);
      const open = stops.filter((s) => s.held === null);
      landings.push({ t, i: d.i, held: c.store.has(d.i), wanted: c.want().slice(0, WINDOW).includes(d.i) && !c.store.has(d.i) });
      handlers.get(d.i)?.({ frameIndex: d.i, bytes: new Uint8Array(4), timing: {} });
      await settle();
      for (const s of open) if (s.i !== d.i) s.behind.push(d.i);
    }
  }
  downPipe.splice(0, Infinity, ...downPipe.filter((d) => d.at > t));
  await settle();
  for (const s of stops) if (s.held === null && c.store.has(s.i)) s.held = t;
}
const gestureStops = [];
for (const [frames, step] of script.slice(1)) {
  for (let u = 0; u < frames * P; u++) await unit();
  if (!step) continue;
  const from = c.current;
  const path = step.jump !== undefined ? [step.jump] : Array.from({ length: step.steps ?? Math.abs(step.to - from) }, (_, k) => from + (step.to < from ? -1 - k : 1 + k));
  const start = t;
  for (const [k, i] of path.entries()) {
    while (t < start + Math.round(k * (step.every ?? 0) * P)) await unit();
    stopAt(i);
    gestureStops.push(stops.at(-1));
    await settle();
  }
}

if (flag("--trace")) for (const e of [...log, ...landings.map((l) => ({ ...l, kind: "landed" }))].sort((a, b) => a.t - b.t)) console.log(JSON.stringify(e));
const twice = landings.filter((l) => l.held).length;
const last = gestureStops.at(-1) ?? stops[0];
const wait = (s) => (s.held === null ? null : (s.held - s.at) / P);
const behindLast = last.held === null ? null : last.behind;
const owed = c.want().slice(0, WINDOW).filter((i) => !c.store.has(i));
console.log(
  JSON.stringify({
    message,
    case: name,
    rttTf: rtt / P,
    ws,
    mutant: mutant || undefined,
    stop: last.i,
    wait: wait(last),
    behind: behindLast,
    longest: Math.max(0, ...(gestureStops.length ? gestureStops : stops).map(wait).filter((w) => w !== null)),
    neverHeld: [stops[0], ...gestureStops].filter((s) => s.held === null).length,
    forNothing: landings.filter((l) => !l.wanted).length,
    twice,
    messagesUp,
    bytesUp: bytes,
    letGo: server.letGo,
    serverMemory: server.memory,
    owedAtEnd: owed.length,
  }),
);
process.exit(0);
