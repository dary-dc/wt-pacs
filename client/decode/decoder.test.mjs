// node client/decode/decoder.test.mjs — decoder.js over stand-in OpenJPH and dav1d glues: the frame's buffer and its transfer list, and the route an optimal-quality frame names.
import { readFileSync } from "node:fs";

const GLUE = `var OpenJPHModule = () => ({ HTJ2KDecoder: class {
  getEncodedBuffer(n) { return new Uint8Array(n); }
  readHeader() {}
  getFrameInfo() { return { width: 2, height: 1, componentCount: 1, bitsPerSample: 12, isSigned: false }; }
  decode() { globalThis.decodes = (globalThis.decodes ?? 0) + 1; }
  getDecodedBuffer() { return new Uint8Array([1, 0, 2, 0]); }
} });`;
// A 1×1 10-bit grey dav1d: every unit decodes to sample 7.
const DAV1D = `var Dav1dModule = () => ({ HEAPU8: new Uint8Array(1 << 16), HEAPU16: Uint16Array.of(7), _malloc: () => 0, _free() {},
  _av1_open: () => 0, _av1_flush() {}, _av1_decode: () => 0, _av1_top_layer: () => 0, _av1_layer: () => 0, _av1_layout: () => 0,
  _av1_bits: () => 10, _av1_plane: () => 0, _av1_stride: () => 1, _av1_width: () => 1, _av1_height: () => 1, _av1_matrix: () => 0 });`;
globalThis.fetch = async (url) => new Response(String(url).includes("dav1d") ? DAV1D : GLUE);

let failed = 0;
const check = (ok, what) => {
  if (!ok) {
    failed++;
    console.error(`FAIL ${what}`);
  }
};

let reply = null;
globalThis.postMessage = (m) => reply?.(m);
globalThis.onmessage = null;
await import("./decoder.js");
const next = () => new Promise((r) => { reply = r; });

/** One frame decoded under `pixels`: what reached the consumer, and the transfer list it rode with. */
async function frameUnder(pixels) {
  const sent = [];
  const ready = next();
  onmessage({ data: { kind: "init", toConsumer: { postMessage: (m, transfer = []) => sent.push({ m, transfer }) }, decoder: { glue: "g", wasm: "w" }, pixels } });
  check((await ready).kind === "ready", `the decoder starts under pixels=${pixels}`);
  const done = next();
  onmessage({ data: { kind: "decode", index: 0, gen: 0, bytes: new Uint8Array(4), stamps: {} } });
  check((await done).kind === "done", `the frame decodes under pixels=${pixels}`);
  return sent[0];
}

/** By default a frame is an ArrayBuffer in its message's transfer list, so the decoder keeps none of it: navigation-memory.md §7. */
{
  const { m, transfer } = await frameUnder(undefined);
  check(m.pixels instanceof ArrayBuffer, "the default frame is an ArrayBuffer");
  check(transfer.length === 1 && transfer[0] === m.pixels, "the default frame is in its transfer list");
  check(new Uint16Array(m.pixels).join() === "1,2" && m.min === 1 && m.max === 2, "the default frame's samples and range are the decoder's");
}

/** Under the lab's "shared" a frame is a SharedArrayBuffer, shared, never transferred. */
{
  const { m, transfer } = await frameUnder("shared");
  check(m.pixels instanceof SharedArrayBuffer, "under shared the frame is a SharedArrayBuffer");
  check(transfer.length === 0, "under shared the frame rides no transfer list");
}

/** A decoder started again without the setting goes back to transferred frames. */
check((await frameUnder(undefined)).m.pixels instanceof ArrayBuffer, "a later start without the setting is transferred again");

/** An optimal-quality frame dav1d decoded reaches the consumer with why WebCodecs did not take it, for the overlay. */
{
  const sent = [];
  const ready = next();
  onmessage({ data: { kind: "init", toConsumer: { postMessage: (m) => sent.push(m) }, decoder: { codec: "av1", optimal: true, glue: "dav1d.js", wasm: "dav1d.wasm" } } });
  check((await ready).kind === "ready", "an optimal-quality AV1 decoder starts");
  const bytes = new Uint8Array(readFileSync(new URL("../contract/av1/payloads/plain/g10.av1", import.meta.url)));
  const done = next();
  onmessage({ data: { kind: "decode", index: 0, gen: 0, key: true, bytes, stamps: {} } });
  const d = await done;
  check(d.kind === "done", `the optimal-quality frame decodes (${d.reason})`);
  check(sent[0]?.route === "av1-dav1d" && sent[0]?.refusal === "no VideoDecoder", `its frame names the route and the refusal (${sent[0]?.route}; ${sent[0]?.refusal})`);
}

/** The next frame starts once its codec says the one before it is out, before that one is delivered; both are delivered. */
{
  const STUB = `export async function init() {}
export async function decodeFrame(bytes, unit, avoid, out) {
  globalThis.__started.push(unit.index);
  if (unit.index === 0) out?.();
  await globalThis.__gate;
  return { info: { width: 1, height: 1, bitsPerSample: 8, componentCount: 1, isSigned: false }, pixels: new SharedArrayBuffer(1),
    byteCount: 1, range: { min: 0, max: 0 }, route: "av1-webcodecs" };
}`;
  const { register } = await import("node:module");
  register(`data:text/javascript,${encodeURIComponent(`export async function resolve(s, c, next) {
  return c.parentURL?.endsWith("?overlap") && s === "./av1.js" ? { url: "data:text/javascript,${encodeURIComponent(STUB)}", shortCircuit: true } : next(s, c);
}`)}`);
  globalThis.__started = [];
  let open;
  globalThis.__gate = new Promise((r) => (open = r));
  await import("./decoder.js?overlap");
  const replies = [];
  reply = (m) => replies.push(m.kind);
  onmessage({ data: { kind: "init", toConsumer: { postMessage() {} }, decoder: { codec: "av1" } } });
  await new Promise((r) => setTimeout(r, 20));
  for (const index of [0, 1]) onmessage({ data: { kind: "decode", index, gen: 0, bytes: new Uint8Array(4), stamps: {} } });
  await new Promise((r) => setTimeout(r, 20));
  check(__started.join() === "0,1" && !replies.includes("done"), `frame 1 starts while frame 0 is undelivered (${__started}; ${replies})`);
  open();
  await new Promise((r) => setTimeout(r, 20));
  check(replies.join() === "ready,done,done", `then both are delivered (${replies})`);
}

/** Under the `warm` lever the decoder decodes its codestream once as it starts, before any frame, and the first frame alone carries the warm decode's stamps. */
{
  const sent = [];
  const ready = next();
  const before = globalThis.decodes ?? 0;
  onmessage({ data: { kind: "init", toConsumer: { postMessage: (m) => sent.push(m) }, decoder: { glue: "g", wasm: "w" }, warm: new Uint8Array(4) } });
  check((await ready).kind === "ready", "a warmed decoder starts");
  for (const index of [0, 1]) {
    const done = next();
    onmessage({ data: { kind: "decode", index, gen: 0, bytes: new Uint8Array(4), stamps: {} } });
    await done;
  }
  check(globalThis.decodes - before === 3, `one warm decode and two frames (${globalThis.decodes - before} decodes)`);
  const [first, second] = sent.map((m) => m.stamps);
  check(first.warmStart <= first.warmEnd && first.warmEnd <= first.decodeStart, "the first frame carries the warm decode's stamps, before its own");
  check(second.warmStart === undefined, "the second frame carries none");
  const plain = [];
  const up = next();
  onmessage({ data: { kind: "init", toConsumer: { postMessage: (m) => plain.push(m) }, decoder: { glue: "g", wasm: "w" } } });
  await up;
  const done = next();
  onmessage({ data: { kind: "decode", index: 0, gen: 0, bytes: new Uint8Array(4), stamps: {} } });
  await done;
  check(plain[0].stamps.warmStart === undefined, "without the lever nothing is warmed");
}

console.log(failed ? `${failed} failed` : "decoder frame buffer: ok");
process.exit(failed ? 1 : 0);
