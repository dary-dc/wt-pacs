// node client/decode/decoder.test.mjs — decoder.js over stand-in OpenJPH and dav1d glues: the frame's buffer and its transfer list, and the route an optimal-quality frame names.
import { existsSync, readFileSync } from "node:fs";
import { carve, claim, held } from "./frame-buffer.js";

const GLUE = `var OpenJPHModule = () => ({ HTJ2KDecoder: class {
  getEncodedBuffer(n) { return new Uint8Array(n); }
  readHeader() {}
  getFrameInfo() { return { width: 2, height: 1, componentCount: 1, bitsPerSample: 12, isSigned: false }; }
  decode() {}
  getDecodedBuffer() { return new Uint8Array([1, 0, 2, 0]); }
} });`;
// A 1×1 10-bit grey dav1d: every unit decodes to sample 7.
const DAV1D = `var Dav1dModule = () => ({ HEAPU8: new Uint8Array(1 << 16), HEAPU16: Uint16Array.of(7), _malloc: () => 0, _free() {},
  _av1_open: () => 0, _av1_flush() {}, _av1_decode: () => 0, _av1_top_layer: () => 0, _av1_layer: () => 0, _av1_layout: () => 0,
  _av1_bits: () => 10, _av1_plane: () => 0, _av1_stride: () => 1, _av1_width: () => 1, _av1_height: () => 1, _av1_matrix: () => 0 });`;
// A glue whose decode fails, for a frame that fails after its slot is claimed.
const BROKEN = GLUE.replace("decode() {}", "decode() { throw new Error('broken'); }");
// A glue whose n-th decode gives samples n and n + 1, so two decodes of one frame differ.
const COUNTING = `var OpenJPHModule = () => { let n = 0; return { HTJ2KDecoder: class {
  getEncodedBuffer(k) { return new Uint8Array(k); }
  readHeader() {}
  getFrameInfo() { return { width: 2, height: 1, componentCount: 1, bitsPerSample: 12, isSigned: false }; }
  decode() { n++; }
  getDecodedBuffer() { return new Uint8Array([n, 0, n + 1, 0]); }
} }; };`;
// The built hasher and its manifest from disk, for a decoder given digests.
globalThis.fetch = async (url) => {
  const u = String(url);
  const file = u.startsWith("file:") ? new URL(u) : u;
  if ((u.startsWith("/") || u.startsWith("file:")) && existsSync(file)) return new Response(readFileSync(file));
  return new Response(u.includes("dav1d") ? DAV1D : u.includes("broken") ? BROKEN : u.includes("counting") ? COUNTING : GLUE);
};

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

/** Frames decoded under `pixels: "slots"` into `slots`: what reached the consumer, the decoder's port to it, and the replies. */
async function underSlots(slots, frames, { glue = "g", digests } = {}) {
  const sent = [];
  const toConsumer = { postMessage: (m, transfer = []) => sent.push({ m, transfer }) };
  const ready = next();
  onmessage({ data: { kind: "init", toConsumer, decoder: { glue, wasm: "w" }, pixels: "slots", slots, digests } });
  check((await ready).kind === "ready", "the decoder starts under slots");
  const replies = [];
  reply = (m) => replies.push(m);
  for (const index of frames) onmessage({ data: { kind: "decode", index, gen: 0, bytes: new Uint8Array(4), stamps: {} } });
  await new Promise((r) => setTimeout(r, 20));
  return { sent, toConsumer, replies };
}

/** Under slots a frame is written into a slot it claimed: the slot's number and take ride the message, the shared buffer rides no transfer list. */
{
  const slots = carve(2, 4);
  const { sent } = await underSlots(slots, [0]);
  const { m, transfer } = sent[0];
  check(m.pixels === slots.buffer && transfer.length === 0, "the frame is the slots' buffer, not transferred");
  check(m.slot === 0 && held(slots, m.slot, m.take), `in slot 0, held under its take (${m.slot}, ${m.take})`);
  check(new Uint16Array(m.pixels, m.byteOffset, 2).join() === "1,2" && m.min === 1 && m.max === 2, "its samples and range are the decoder's");
}

/** A frame larger than a slot takes a buffer of its own, and its decoder hands the slot back: none is lost. */
{
  // A slot of two bytes, under the carve's eight, for the stand-in's four-byte frame.
  const slots = { ...carve(1, 8), slotBytes: 2 };
  const { sent } = await underSlots(slots, [0]);
  const kinds = sent.map(({ m }) => m.kind);
  check(kinds.join() === "free,frame" && sent[0].m.slot === 0 && sent[0].m.take === 1, `the slot handed back first (${kinds})`);
  check(sent[1].m.pixels instanceof ArrayBuffer && sent[1].m.slot === undefined, "the frame in its own buffer, naming no slot");
}

/** A decode that fails after its claim hands its slot back. */
{
  const slots = carve(1, 4);
  const { sent, replies } = await underSlots(slots, [0], { glue: "broken" });
  check(replies.map((r) => r.kind).join() === "failed", `the frame fails (${replies.map((r) => r.kind)})`);
  check(sent.map(({ m }) => m.kind).join() === "free" && sent[0].m.slot === 0, `its slot is handed back (${sent.map(({ m }) => m.kind)})`);
}

/** With every slot held the decoder says so and waits, decoding nothing, until the view answers; then it takes the slot freed. */
{
  const slots = carve(1, 4);
  const holder = claim(slots);
  const { sent, toConsumer, replies } = await underSlots(slots, [0]);
  check(sent.map(({ m }) => m.kind).join() === "dry" && replies.length === 0, `dry, and no frame yet (${sent.map(({ m }) => m.kind)})`);
  Atomics.store(slots.takes, holder.slot, holder.take + 1);
  toConsumer.onmessage({ data: { kind: "freed" } });
  await new Promise((r) => setTimeout(r, 20));
  const frame = sent.at(-1).m;
  check(frame.kind === "frame" && frame.slot === 0 && frame.take === holder.take + 2, `then decoded into the slot freed (${frame.kind}, take ${frame.take})`);
  check(frame.stamps.slotWaitMs >= 0 && replies.map((r) => r.kind).join() === "done", "its wait is stamped, and it is done");
}

/** A frame that fails its check is decoded again into its one slot, and the frame sent describes what the slot then holds: the second decode. */
{
  const slots = carve(2, 4);
  const { sent } = await underSlots(slots, [0], { glue: "counting", digests: ["0000000000000000"] });
  const { m } = sent[0];
  check(m.kind === "frame" && m.exact === false && /gave/.test(m.reason), `not exact, both decodes named (${m.reason})`);
  check(m.slot === 0 && Atomics.load(slots.takes, 1) === 0, "in its first slot, the second never claimed");
  const samples = new Uint16Array(m.pixels, m.byteOffset, 2).join();
  check(samples === "2,3" && m.min === 2 && m.max === 3, `the second decode's samples and range (${samples}; ${m.min}..${m.max})`);
}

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
  return { info: { width: 1, height: 1, bitsPerSample: 8, componentCount: 1, isSigned: false }, sab: new SharedArrayBuffer(1),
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

console.log(failed ? `${failed} failed` : "decoder frame buffer: ok");
process.exit(failed ? 1 : 0);
