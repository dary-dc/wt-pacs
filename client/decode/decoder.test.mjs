// node client/decode/decoder.test.mjs — decoder.js over stand-in OpenJPH and dav1d glues: the frame's buffer and its transfer list, and the route an optimal-quality frame names.
import { readFileSync } from "node:fs";

const GLUE = `var OpenJPHModule = () => ({ HTJ2KDecoder: class {
  getEncodedBuffer(n) { return new Uint8Array(n); }
  readHeader() {}
  getFrameInfo() { return { width: 2, height: 1, componentCount: 1, bitsPerSample: 12, isSigned: false }; }
  decode() {}
  getDecodedBuffer() { return new Uint8Array([1, 0, 2, 0]); }
} });`;
// A 1×1 10-bit grey dav1d: every unit decodes to sample 7.
const DAV1D = `var Dav1dModule = () => ({ HEAPU8: new Uint8Array(1 << 16), HEAPU16: Uint16Array.of(7), _malloc: () => 0, _free() {},
  _av1_open: () => 0, _av1_flush() {}, _av1_decode: () => 0, _av1_top_layer: () => 0, _av1_layout: () => 0,
  _av1_bits: () => 10, _av1_plane: () => 0, _av1_stride: () => 1, _av1_width: () => 1, _av1_height: () => 1, _av1_matrix: () => 0 });`;
// The digest check's hasher and its manifest are the built ones, read from disk.
const BUILT = /manifest\.sha256$|xxh3\.wasm$/;
globalThis.fetch = async (url) =>
  new Response(BUILT.test(String(url)) ? readFileSync(String(url).replace(/^file:\/\//, "")) : String(url).includes("dav1d") ? DAV1D : GLUE);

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
  onmessage({ data: { kind: "decode", index: 0, bytes: new Uint8Array(4), stamps: {} } });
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
  onmessage({ data: { kind: "decode", index: 0, key: true, bytes, stamps: {} } });
  const d = await done;
  check(d.kind === "done", `the optimal-quality frame decodes (${d.reason})`);
  check(sent[0]?.route === "av1-dav1d" && sent[0]?.refusal === "no VideoDecoder", `its frame names the route and the refusal (${sent[0]?.route}; ${sent[0]?.refusal})`);
}

/** Each frame is checked against its own index's digest and reaches the consumer under that index; a mismatch is never exact. */
{
  const { hasher } = await import("./xxh3.js");
  const xxh3 = await hasher();
  const { m: plain } = await frameUnder(undefined);
  const right = xxh3.init().update(new Uint8Array(plain.pixels)).digest("hex");
  const sent = [];
  const ready = next();
  onmessage({ data: { kind: "init", toConsumer: { postMessage: (m) => sent.push(m) }, decoder: { glue: "g", wasm: "w" }, digests: [right, right, "0123456789abcdef"] } });
  check((await ready).kind === "ready", "a decoder with digests starts");
  const done = [];
  for (const index of [1, 2]) {
    const d = next();
    onmessage({ data: { kind: "decode", index, bytes: new Uint8Array(4), stamps: {} } });
    done.push(await d);
  }
  check(sent[0]?.index === 1 && sent[0]?.exact === true && done[0].exact === true, `frame 1 matches its own digest, under its index (${sent[0]?.index}, ${sent[0]?.exact})`);
  check(sent[1]?.index === 2 && sent[1]?.exact === false && done[1].exact === false, `frame 2's mismatch is not exact (${sent[1]?.index}, ${sent[1]?.exact})`);
  check(/0123456789abcdef/.test(sent[1]?.reason), `the mismatch names the digest it missed (${sent[1]?.reason})`);
}

/**
 * A session whose `?exact=` names another series' file: its frames arrive as entries `from..`, where the exact decoder holds
 * the paired series' digests as the downloader lays them (`exactOn`), and none of them is exact, so none is called lossless.
 */
{
  const from = 3;
  const sent = [];
  const ready = next();
  const paired = ["0123456789abcdef", "fedcba9876543210"];
  onmessage({ data: { kind: "init", toConsumer: { postMessage: (m) => sent.push(m) }, decoder: { glue: "g", wasm: "w" }, digests: [...Array(from).fill(null), ...paired] } });
  check((await ready).kind === "ready", "an exact decoder with the paired digests at entries from.. starts");
  for (const index of [from, from + 1]) {
    const d = next();
    onmessage({ data: { kind: "decode", index, bytes: new Uint8Array(4), stamps: {} } });
    await d;
  }
  check(sent.length === 2 && sent.every((m) => m.exact === false), `another series' frames are never exact (${sent.map((m) => `${m.index}:${m.exact}`)})`);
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
  for (const index of [0, 1]) onmessage({ data: { kind: "decode", index, bytes: new Uint8Array(4), stamps: {} } });
  await new Promise((r) => setTimeout(r, 20));
  check(__started.join() === "0,1" && !replies.includes("done"), `frame 1 starts while frame 0 is undelivered (${__started}; ${replies})`);
  open();
  await new Promise((r) => setTimeout(r, 20));
  check(replies.join() === "ready,done,done", `then both are delivered (${replies})`);
}

/** A frame that misses its digest on its first route is decoded again avoiding that route: a match there reaches the consumer as
 * that second picture, exact, naming the route that missed; a second miss stays not exact and names both routes. */
{
  const STUB = `export async function init() {}
export async function decodeFrame(bytes, unit, avoid) {
  const route = avoid === "first" ? "second" : "first";
  return { info: { width: 1, height: 1, bitsPerSample: 8, componentCount: 1, isSigned: false }, pixels: Uint8Array.of(route === "second" ? 2 : 1).buffer,
    byteCount: 1, range: { min: 0, max: 0 }, route };
}`;
  const { register } = await import("node:module");
  register(`data:text/javascript,${encodeURIComponent(`export async function resolve(s, c, next) {
  return c.parentURL?.endsWith("?mended") && s === "./av1.js" ? { url: "data:text/javascript,${encodeURIComponent(STUB)}", shortCircuit: true } : next(s, c);
}`)}`);
  const { hasher } = await import("./xxh3.js");
  const second = (await hasher()).init().update(Uint8Array.of(2)).digest("hex");
  await import("./decoder.js?mended");
  const sent = [];
  const ready = next();
  onmessage({ data: { kind: "init", toConsumer: { postMessage: (m) => sent.push(m) }, decoder: { codec: "av1" }, digests: [second, "0123456789abcdef"] } });
  check((await ready).kind === "ready", "a decoder over two routes starts");
  const done = [];
  for (const index of [0, 1]) {
    const d = next();
    onmessage({ data: { kind: "decode", index, bytes: new Uint8Array(4), stamps: {} } });
    done.push(await d);
  }
  const [mended, missed] = sent;
  check(new Uint8Array(mended.pixels).join() === "2" && mended.route === "second", `the consumer gets the second route's picture (${new Uint8Array(mended.pixels)}, ${mended.route})`);
  check(mended.exact === true && done[0].exact === true, `the mended frame is exact (${mended.exact}, ${done[0].exact})`);
  check(mended.mismatchOn === "first", `the mended frame names the route that missed (${mended.mismatchOn})`);
  check(missed.exact === false && done[1].exact === false, `a frame both routes miss is not exact (${missed.exact}, ${done[1].exact})`);
  check(/first gave/.test(missed.reason) && /second gave/.test(missed.reason), `its reason names both routes (${missed.reason})`);
}

console.log(failed ? `${failed} failed` : "decoder frame buffer: ok");
process.exit(failed ? 1 : 0);
