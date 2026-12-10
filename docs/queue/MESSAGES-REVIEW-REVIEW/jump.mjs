// Scratch probe of MESSAGES-REVIEW-REVIEW, not product code: what a want-path jump during a run sends, and when.
// Copy into client/transport/scratch/ of claude/messages-review ffe73644c and run `node scratch/jump.mjs asc` and `... alt`.
// Fixture: a fake transport, decode false, no decoders, n = 40, G = 1, askDepth 4 (the default), frames 0-2 held.
globalThis.onmessage ??= null; globalThis.addEventListener ??= () => {};
const posted = []; globalThis.postMessage = (m) => posted.push(m);
globalThis.Worker = class { postMessage() {} };
const settle = () => new Promise((r) => setTimeout(r, 0));
const frame = (i) => ({ frameIndex: i, bytes: new Uint8Array(4), timing: {} });
const log = []; const asks = new Map(); let onFill;
globalThis.fakeTransport = { connect: async () => ({
  requestFrame: (i, onHead) => (log.push(`ask ${i}`), new Promise((resolve) => asks.set(i, { resolve, onHead }))),
  stats: () => ({ closed: null, lastByteAt: performance.now() }),
  fillFrames: (from, to, f) => (log.push(`run ${from}-${to}`), (onFill = f)),
  endStream: async () => {}, releaseWireBuffer() {}, close() {} }) };
const transport = "data:text/javascript,export const TransportSession = globalThis.fakeTransport;";
await import(`../downloader.js?${process.argv[2]}`);
await onmessage({ data: { kind: "start", config: { decode: false, decoders: 0, transport, survival: false } } });
await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
const n = 40;
await onmessage({ data: { kind: "want", indices: [...Array(n).keys()] } });
for (const i of [0, 1, 2]) onFill(frame(i));
await settle();
const c = 20;
// alt: fill mode's order at G 1 (controller.js wantFrom); asc: a want ascending from the head (keep-ahead toward +1).
const order0 = process.argv[2] === "alt" ? (() => { const o = [c]; for (let d = 1; o.length < n; d++) for (const i of [c + d, c - d]) if (i >= 0 && i < n) o.push(i); return o; })()
  : [...Array(n - c).keys()].map((k) => c + k).concat([...Array(c).keys()].reverse());
const order = order0.filter((i) => i > 2);
log.push(`-- jump want ${order.slice(0, 6)}…`);
await onmessage({ data: { kind: "want", indices: order } });
await settle();
for (let step = 0; step < 100 && asks.size; step++) {
  const [i, a] = [...asks][0]; asks.delete(i);
  log.push(`head ${i}`); a.onHead?.(); await settle();
  log.push(`land ${i}`); a.resolve(frame(i)); await settle();
}
console.log(process.argv[2], "|", log.join(" | "));
