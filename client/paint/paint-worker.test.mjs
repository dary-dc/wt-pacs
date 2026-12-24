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

/** A live context starts as before: its renderer named. */
assert.deepEqual(start(canvas(false)), { kind: "ready", renderer: "stub" });

console.log("paint-worker: 2 passed");
