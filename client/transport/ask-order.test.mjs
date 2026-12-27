// node client/transport/ask-order.test.mjs — which frame the page asks, in which order, and what an ask the server never answers costs.
import { Controller, wantOrder } from "../view/controller.js";
globalThis.navigator ??= { hardwareConcurrency: 2 };
globalThis.addEventListener ??= () => {};
globalThis.onmessage ??= null;
const posted = [];
globalThis.postMessage = (m) => posted.push(m);

let failed = 0;
const check = (ok, what) => ok || (failed++, console.error(`FAIL ${what}`));
const settle = () => new Promise((r) => setTimeout(r, 0));
const frame = (i) => ({ frameIndex: i, bytes: new Uint8Array(4), timing: {} });
const info = () => ({ pixels: new Uint16Array(6).buffer, width: 3, height: 2, bits: 16, components: 1, signed: false, min: 0, max: 0, exact: true, stamps: {} });

/** A session whose asks are recorded and answered by hand, frame by frame, or never for those in `silent`. */
function aServer(silent = new Set()) {
  const w = { asks: [], answer: new Map() };
  globalThis.fakeTransport = {
    connect: async () => ({
      requestFrame: (i) => new Promise((resolve) => (w.asks.push(i), silent.has(i) || w.answer.set(i, () => resolve(frame(i))))),
      stats: () => ({ closed: null, lastByteAt: performance.now() }),
      fillFrames() {},
      endStream: async () => {},
      releaseWireBuffer() {},
      close() {},
    }),
  };
  w.serve = async (i) => (w.answer.get(i)(), w.answer.delete(i), await settle());
  return w;
}

async function aPage(name, config = {}) {
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // ${name}`;
  await import(`./downloader.js?${name}`);
  await onmessage({ data: { kind: "start", config: { transport, decode: false, decoders: 0, survival: false, askDepth: 4, ...config } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
}

/**
 * A step inside a held window wants nothing until its edge, then exactly the one frame it uncovers, the farthest ahead:
 * the newest ask is the farthest wanted only because it is the only miss. Mutant: the store sends its whole order.
 */
function aStepAsksOnlyTheFrameItUncovers() {
  const c = new Controller({ meta: { frameCount: 120, width: 3, height: 2 }, decode: Infinity, budget: 24, size: { width: 2, height: 3, dpr: 1 }, emit: () => {}, paint: () => ({}) });
  const sent = [];
  c.store.downloader = { want: (misses) => sent.push({ at: c.current, misses: misses.slice() }) };
  for (let i = 0; i < 24; i++) c.take({ frameIndex: i, info: info() });
  c.store.want(c.want(), c.decodeFirst);
  for (let i = 1; i <= 8; i++) {
    c.show(i);
    for (const k of c.store.owed.slice()) c.take({ frameIndex: k, info: info() });
  }
  const asked = sent.map((s) => `${s.at}:${s.misses}`).join(" ");
  check(asked === "7:24 8:25", `steps 1 to 6 want nothing, 7 and 8 one frame each (${asked})`);
  const wanted = c.want();
  check(Math.max(...wanted) === 25, `that frame is the farthest ahead in the want (${Math.max(...wanted)})`);
}
aStepAsksOnlyTheFrameItUncovers();

/**
 * The page asks the nearest frame it has not asked, D_min at a time: with D_min owed, a jump's want sends nothing until
 * one of the old asks lands, wanted or not, and then the jump's head. Mutant: `owedAsks` counts only wanted frames.
 */
async function aJumpWaitsForAnOldAskToLand() {
  const w = aServer();
  await aPage("jump-waits");
  const scroll = wantOrder(40, 120, 1, 1).slice(0, 24);
  await onmessage({ data: { kind: "want", indices: scroll } });
  check(w.asks.join() === scroll.slice(0, 4).join(), `the first four asks are the want's first four (${w.asks})`);
  await w.serve(scroll[0]);
  check(w.asks.at(-1) === scroll[4], `an arrival sends the next nearest unasked, not the farthest (${w.asks.at(-1)}, not ${scroll.at(-1)})`);
  const jump = wantOrder(90, 120, 1, 1).slice(0, 24);
  await onmessage({ data: { kind: "want", indices: jump } });
  check(w.asks.length === 5, `with four owed the jump asks nothing (${w.asks.slice(5)})`);
  await w.serve(scroll[1]);
  check(w.asks.slice(5).join() === "90", `one old ask landing sends the jump's head (${w.asks.slice(5)})`);
}
await aJumpWaitsForAnOldAskToLand();

/**
 * An ask the server never answers, while every other frame lands, is never asked again and keeps one of the D_min
 * places for the session, wanted or not: a server that drops an ask without a word stalls the page's depth.
 * Mutant: the stall watch counts silence from the oldest owed ask, not from the last byte.
 */
async function aDroppedAskIsNeverAskedAgain() {
  const w = aServer(new Set([41]));
  await aPage("dropped", { survival: { stallMs: 20, redialMs: 1, tries: 1 } });
  const scroll = wantOrder(40, 120, 1, 1).slice(0, 24);
  await onmessage({ data: { kind: "want", indices: scroll } });
  for (let n = 0; n < 40 && w.answer.size; n++) await w.serve([...w.answer.keys()][0]);
  await new Promise((r) => setTimeout(r, 60));
  await onmessage({ data: { kind: "want", indices: wantOrder(90, 120, 1, 1).slice(0, 24) } });
  for (let n = 0; n < 40 && w.answer.size; n++) await w.serve([...w.answer.keys()][0]);
  check(w.asks.filter((i) => i === 41).length === 1, `frame 41 was asked once (${w.asks.filter((i) => i === 41).length})`);
  check(!posted.some((m) => m.kind === "failed" && m.index === 41), "and never failed to the page");
  const { arrivals } = await telemetry();
  check(arrivals.owed === 1, `it stays owed, one of the four places (${arrivals.owed} owed)`);
}
async function telemetry() {
  await onmessage({ data: { kind: "telemetry" } });
  return posted.findLast((m) => m.kind === "telemetry");
}
await aDroppedAskIsNeverAskedAgain();

console.log(failed ? `${failed} failed` : "a step asks only the frame it uncovers, a jump waits for an old ask to land, a dropped ask is never asked again: ok");
process.exit(failed ? 1 : 0);
