// node client/view/view-worker.test.mjs — the view worker's intents, its paint module failing for want of a GPU.
import assert from "node:assert/strict";

globalThis.self = globalThis;
globalThis.onmessage = null;
const posted = [];
globalThis.postMessage = (m) => posted.push(m);
await import("../paint/paint-worker.js");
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
