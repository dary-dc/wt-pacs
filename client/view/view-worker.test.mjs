// node client/view/view-worker.test.mjs — the view worker's intents, its paint module a stub: failing for want of a GPU, or recording.
import assert from "node:assert/strict";
import { register } from "node:module";

const PAINTER = `
export function start(canvas, lost, restored) {
  if (!canvas.stub) throw new Error("WebGL2 is not available");
  globalThis.painter = { restored, paints: [] };
  return "stub";
}
export async function paint(p) {
  globalThis.painter.paints.push(p);
  return { ms: 0, uploaded: !p.same, pixels: null, drawn: Date.now() };
}`;
const HOOKS = `export async function resolve(s, c, next) {
  return s.endsWith("/paint/paint-worker.js") ? { url: "data:text/javascript," + ${JSON.stringify(encodeURIComponent(PAINTER))}, shortCircuit: true } : next(s, c);
}`;
register(`data:text/javascript,${encodeURIComponent(HOOKS)}`);

globalThis.self = globalThis;
globalThis.onmessage = null;
const posted = [];
globalThis.postMessage = (m) => posted.push(m);
// The query passes the hook above: the real module, not the stub.
await import("../paint/paint-worker.js?unstubbed");
/** The paint module, as the view worker imports it, installs no handler of its own for the view worker's to replace. */
const paintModuleHandler = globalThis.onmessage;
await import("./view-worker.js");

const tests = [];
const test = (name, fn) => tests.push([name, fn]);

test("the paint module installs no handler", () => assert.equal(paintModuleHandler, null));

const send = (m) => onmessage({ data: m });
const settle = (ms) => new Promise((r) => setTimeout(r, ms));
let id = 0;
async function call(kind) {
  const asked = ++id;
  send({ kind, id: asked });
  await settle(10);
  return posted.find((m) => m.kind === "reply" && m.id === asked).value;
}

send({ kind: "start", canvas: {}, meta: { frameCount: 4 }, decode: Infinity, size: { width: 1, height: 1, dpr: 1 } });
import { now } from "./clock.js";
/** Each cine step to a frame no downloader can send is said as that frame's failure: the steps taken so far. */
const steps = () => posted.filter((m) => m.type === "failed" && m.scope === "frame").length;

/** A pause sent while the clock's module still loads stops the cine it was sent after: no frame is shown once paused. */
test("a pause right after play holds", async () => {
  send({ kind: "play", fps: 1000, t0: now(), source: "timeout" });
  send({ kind: "pause" });
  const paused = steps();
  await settle(100);
  assert.equal(steps(), paused);
  assert.equal((await call("cine")).length, 0);
});

/** A second play replaces the first, even while the clock's module loads: one cine runs, and the pause stops it. */
test("a second play leaves one cine running", async () => {
  send({ kind: "play", fps: 1000, t0: now(), source: "timeout" });
  send({ kind: "play", fps: 1000, t0: now(), source: "timeout" });
  await settle(50);
  send({ kind: "pause" });
  await settle(10);
  const paused = steps();
  await settle(50);
  assert.equal(steps(), paused);
});

/** The worker keeps the cine's paints only for a lab that asked at start: the product's cine, a frame painted, keeps none. */
test("the cine's paints are kept only for a lab that asked", async () => {
  const take = `data:text/javascript,${encodeURIComponent("export const take = ({ controller, frame }) => controller.take(frame);")}`;
  const info = { pixels: new Uint16Array(6).buffer, width: 3, height: 2, bits: 16, components: 1, signed: false, min: 0, max: 5, exact: true, stamps: {} };
  const kept = async (lab) => {
    send({ kind: "start", canvas: { stub: true }, meta: { frameCount: 4, width: 3, height: 2 }, decode: Infinity, size: { width: 1, height: 1, dpr: 1 }, lab: { check: take, ...lab } });
    const { port1, port2 } = new MessageChannel();
    onmessage({ data: { kind: "connect", id: ++id, port: port1, url: "https://x.invalid/", certHash: "ab", opts: {}, issuedAt: now(), sent: [] } });
    await settle(10);
    port2.postMessage({ kind: "started" });
    await settle(20);
    port2.close();
    send({ kind: "check", id: ++id, phase: "take", args: { frame: { frameIndex: 0, info } } });
    await settle(20);
    const painted = globalThis.painter.paints.length;
    send({ kind: "play", fps: 1, t0: performance.timeOrigin + performance.now() });
    await settle(30);
    send({ kind: "pause" });
    assert.ok(globalThis.painter.paints.length > painted, "the cine painted frame 0");
    return (await call("cine")).length;
  };
  assert.equal(await kept({}), 0);
  assert.equal(await kept({ logCine: true }), 1);
});

/**
 * The page started and dialled the downloader, the first want riding its start: the view worker joins it with no start
 * or dial of its own, and sends no want while its own is the one that rode. The first join, told nothing rode, learns it.
 */
test("the view worker joins the page's dial and sends nothing it already rode", async () => {
  globalThis.crossOriginIsolated = true;
  const join = async (sent) => {
    const { port1, port2 } = new MessageChannel();
    const heard = [];
    port2.onmessage = ({ data }) => heard.push(data);
    const asked = ++id;
    onmessage({ data: { kind: "connect", id: asked, port: port1, url: "https://x.invalid/", certHash: "ab", opts: {}, issuedAt: now(), sent } });
    await settle(10);
    port2.postMessage({ kind: "started" });
    await settle(20);
    assert.ok(posted.some((m) => m.kind === "reply" && m.id === asked && !m.error), "connect replied");
    port2.close();
    return heard.filter((m) => ["start", "dial", "want"].includes(m.kind));
  };
  const first = await join([]);
  assert.deepEqual(first.map((m) => m.kind), ["want"]);
  assert.deepEqual(await join(first[0].indices), []);
});

/**
 * Once Safari gives the context back, the view worker paints the reader's current frame again on it, uploaded anew: the
 * new context holds none of the old one's textures. docs/client/evidence/where-safari-holds-the-asks.md §9
 */
test("a restored context repaints the current frame, uploaded anew", async () => {
  const check = `data:text/javascript,${encodeURIComponent("export const take = ({ controller, frame }) => controller.take(frame);")}`;
  send({ kind: "start", canvas: { stub: true }, meta: { frameCount: 4, width: 3, height: 2 }, decode: Infinity, size: { width: 1, height: 1, dpr: 1 }, lab: { check } });
  const { port1, port2 } = new MessageChannel();
  onmessage({ data: { kind: "connect", id: ++id, port: port1, url: "https://x.invalid/", certHash: "ab", opts: {}, issuedAt: now(), sent: [] } });
  await settle(10);
  port2.postMessage({ kind: "started" });
  await settle(20);
  port2.close();
  const info = { pixels: new Uint16Array(6).buffer, width: 3, height: 2, bits: 16, components: 1, signed: false, min: 0, max: 5, exact: true, stamps: {} };
  send({ kind: "check", id: ++id, phase: "take", args: { frame: { frameIndex: 0, info } } });
  await settle(20);
  const { paints, restored } = globalThis.painter;
  assert.ok(paints.at(-1)?.frame, "the frame painted before the loss");
  const before = paints.length;
  restored();
  await settle(20);
  assert.equal(paints.length, before + 1);
  assert.equal(paints.at(-1).frame.width, 3);
  assert.equal(paints.at(-1).same, false);
});

/** A restored context names its renderer to the page before it says the context is back, so neither the status line nor a report keeps the loss as the renderer. */
test("a restored context names its renderer before it says restored", async () => {
  const from = posted.length;
  globalThis.painter.restored("restored renderer");
  await settle(20);
  const told = posted.slice(from).filter((m) => m.kind === "event" && ["renderer", "restored"].includes(m.type));
  assert.deepEqual(told, [{ kind: "event", type: "renderer", renderer: "restored renderer" }, { kind: "event", type: "restored" }]);
});

/**
 * A series with an optimal-quality pair asks its exact frames on the view's one session: a drop ends it, and the page
 * hears one break.
 */
test("a pair's exact series on the view's session: one drop gives one break", async () => {
  const { port1, port2 } = new MessageChannel();
  onmessage({ data: { kind: "connect", id: ++id, port: port1, issuedAt: now(), sent: [] } });
  await settle(10);
  port2.postMessage({ kind: "started" });
  await settle(20);
  onmessage({ data: { kind: "exactOnView", id: ++id, exact: { from: 3, digests: [] } } });
  await settle(10);
  const before = posted.filter((m) => m.type === "ended").length;
  port2.postMessage({ kind: "ended", cause: "closed", code: null });
  await settle(20);
  port2.close();
  assert.equal(posted.filter((m) => m.type === "ended").length - before, 1);
});

let failed = 0;
for (const [name, fn] of tests) {
  try {
    await fn();
  } catch (e) {
    failed++;
    console.error(`FAIL ${name}: ${e.message}`);
  }
}
console.log(`view worker: ${tests.length - failed}/${tests.length} passed`);
process.exit(failed ? 1 : 0);
