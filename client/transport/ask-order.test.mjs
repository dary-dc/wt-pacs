// node client/transport/ask-order.test.mjs — which frame the page asks, in which order, and what a frame the server never writes costs.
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

const framesOf = (order) => order.flatMap(([a, b]) => Array.from({ length: Math.abs(b - a) + 1 }, (_, k) => (a <= b ? a + k : a - k)));

/** A session whose lists are recorded and whose frames are written by hand, each once, or never for those in `silent`. */
function aServer(silent = new Set()) {
  const w = { lists: [], forgets: [], owed: new Set(), written: new Set() };
  globalThis.fakeTransport = {
    connect: async () => ({
      want: (order, forget, onFrame) => {
        w.lists.push(order);
        w.forgets.push(forget);
        w.onFrame = onFrame;
        for (const i of framesOf(order)) if (!w.written.has(i) && !silent.has(i)) w.owed.add(i);
      },
      stats: () => ({ closed: null, lastByteAt: performance.now() }),
      releaseWireBuffer() {},
      close() {},
    }),
  };
  w.serve = async (i) => (w.owed.delete(i), w.written.add(i), w.onFrame(frame(i)), await settle());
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
 * The want goes whole, as one list in its order, and a jump's want replaces it at once, its head first, whatever the old
 * list still owes: the newest list is the only ask. Mutant: a want sent only once the last list's frames have landed.
 */
async function aJumpReplacesTheList() {
  const w = aServer();
  await aPage("jump-replaces");
  const scroll = wantOrder(40, 120, 1, 1).slice(0, 24);
  await onmessage({ data: { kind: "want", indices: scroll } });
  check(w.lists.length === 1 && framesOf(w.lists[0]).join() === scroll.join(), `the want is one list in its order (${JSON.stringify(w.lists)})`);
  await w.serve(scroll[0]);
  check(w.lists.length === 1, `an arrival sends no list (${w.lists.length} lists)`);
  const jump = wantOrder(90, 120, 1, 1).slice(0, 24);
  await onmessage({ data: { kind: "want", indices: jump } });
  check(w.lists.length === 2 && framesOf(w.lists[1]).join() === jump.join(), `the jump's list goes at once, its head first (${JSON.stringify(w.lists[1])})`);
}
await aJumpReplacesTheList();

/**
 * A frame the server never writes, while every other lands, is never forgotten, so never written twice, and never failed
 * to the page: a server that drops a frame without a word costs that frame alone. Mutant: the stall watch counts silence
 * from the oldest owed frame, not from the last byte.
 */
async function aDroppedFrameIsNeverAskedAgain() {
  const w = aServer(new Set([41]));
  await aPage("dropped", { survival: { stallMs: 20, redialMs: 1, tries: 1 } });
  const scroll = wantOrder(40, 120, 1, 1).slice(0, 24);
  await onmessage({ data: { kind: "want", indices: scroll } });
  for (let n = 0; n < 40 && w.owed.size; n++) await w.serve([...w.owed][0]);
  await new Promise((r) => setTimeout(r, 60));
  await onmessage({ data: { kind: "want", indices: wantOrder(90, 120, 1, 1).slice(0, 24) } });
  for (let n = 0; n < 40 && w.owed.size; n++) await w.serve([...w.owed][0]);
  check(w.forgets.every((f) => !f.includes(41)), `frame 41 was never forgotten (${JSON.stringify(w.forgets)})`);
  check(!posted.some((m) => m.kind === "failed" && m.index === 41), "and never failed to the page");
  check(!posted.some((m) => m.kind === "ended"), "and no session was condemned for it");
}
await aDroppedFrameIsNeverAskedAgain();

console.log(failed ? `${failed} failed` : "a step asks only the frame it uncovers, a jump replaces the list, a dropped frame is never asked again: ok");
process.exit(failed ? 1 : 0);
