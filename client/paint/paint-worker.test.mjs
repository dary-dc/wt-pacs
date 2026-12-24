// node client/paint/paint-worker.test.mjs — the painter worker's start on stub WebGL2 contexts.
import assert from "node:assert/strict";

globalThis.self = globalThis;
const posted = [];
globalThis.postMessage = (m) => posted.push(m);
await import("./paint-worker.js");

const LIMITS = { MAX_TEXTURE_SIZE: 1, MAX_VIEWPORT_DIMS: 2, RENDERER: 3 };
function canvas(lost) {
  const gl = {
    ...LIMITS,
    isContextLost: () => lost,
    getParameter: (p) => (lost ? null : { 1: 4096, 2: [8192, 8192], 3: "stub" }[p]),
    getExtension: () => null,
    pixelStorei() {},
    createFramebuffer: () => ({}),
  };
  return { addEventListener() {}, getContext: () => gl };
}
const start = (c) => {
  posted.length = 0;
  self.onmessage({ data: { kind: "start", canvas: c } });
  return posted[0];
};

/** A context already lost when start gets it is named as lost, not as a renderer's failure to read its limits. */
assert.deepEqual(start(canvas(true)), { kind: "lost", reason: "the WebGL2 context was lost" });

/** A context lost at start and restored later paints a frame: its limits are read again at the restore. Run before any live start, whose limits would linger. */
{
  let lost = true;
  const listeners = {};
  const base = canvas(false).getContext();
  const answers = { getShaderParameter: () => true, getProgramParameter: () => true };
  // Every other GL call answers an object, enough for a paint's uploads and draws.
  const gl = new Proxy(base, {
    get: (t, k) => (k === "isContextLost" ? () => lost : k === "getParameter" ? (p) => (lost ? null : t.getParameter(p)) : (t[k] ?? answers[k] ?? (() => ({})))),
  });
  const c = { width: 1, height: 1, addEventListener: (kind, f) => (listeners[kind] = f), getContext: () => gl };
  assert.deepEqual(start(c), { kind: "lost", reason: "the WebGL2 context was lost" });
  lost = false;
  listeners.webglcontextrestored();
  posted.length = 0;
  await self.onmessage({ data: { id: 1, frame: { width: 2, height: 2, bits: 8, signed: false, components: 1, samples: new Uint8Array(4) }, display: { voi: { center: 128, width: 256 } }, width: 2, height: 2, dpr: 1 } });
  assert.equal(posted[0].error, undefined);
}

/** A live context starts as before: its renderer named. */
assert.deepEqual(start(canvas(false)), { kind: "ready", renderer: "stub" });

console.log("paint-worker: 3 passed");
