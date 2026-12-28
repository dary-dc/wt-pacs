// node client/paint/paint-worker.test.mjs — the painter worker's start on stub WebGL2 contexts.
import assert from "node:assert/strict";

const painter = await import("./paint-worker.js");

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
// As the view worker starts it: a throw is the painter's failure, the reason its message.
const start = (c) => {
  try {
    return { kind: "ready", renderer: painter.start(c, () => {}) };
  } catch (e) {
    return { kind: "lost", reason: e.message };
  }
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
  let named;
  assert.throws(() => painter.start(c, () => {}, (renderer) => (named = renderer)), { message: "the WebGL2 context was lost" });
  lost = false;
  listeners.webglcontextrestored();
  /** A context lost at start and given back names its renderer, which the start could only name as lost. */
  assert.equal(named, "stub", "the restored context's renderer is never named: the page keeps the loss as its renderer");
  await painter.paint({ frame: { width: 2, height: 2, bits: 8, signed: false, components: 1, samples: new Uint8Array(4) }, display: { voi: { center: 128, width: 256 } }, width: 2, height: 2, dpr: 1 });
}

/** A frame of the same width and a new height is uploaded into a texture of its own size, not the last frame's: its rows past the old height would be cut. */
{
  const size = new Map();
  const uploads = [];
  let bound = null;
  const base = canvas(false).getContext();
  const answers = {
    getShaderParameter: () => true,
    getProgramParameter: () => true,
    createTexture: () => ({}),
    bindTexture: (_target, t) => (bound = t),
    texStorage2D: (_target, _levels, _internal, w, h) => size.set(bound, [w, h]),
    texSubImage2D: (_target, _level, _x, _y, w, h) => uploads.push({ into: size.get(bound), w, h }),
  };
  // A constant answers its own name, so a format compares equal from one paint to the next.
  const gl = new Proxy(base, { get: (t, k) => t[k] ?? answers[k] ?? (/^[A-Z]/.test(k) ? k : () => ({})) });
  start({ width: 1, height: 1, addEventListener() {}, getContext: () => gl });
  const paint = (height) => painter.paint({ frame: { width: 2, height, bits: 8, signed: false, components: 1, pixels: new ArrayBuffer(2 * height) }, display: { voi: { center: 128, width: 256 } }, width: 2, height: 2, dpr: 1 });
  await paint(2);
  await paint(3);
  const last = uploads.at(-1);
  assert.deepEqual([last.w, last.h], [2, 3]);
  assert.deepEqual(last.into, [2, 3], `a 2 × 3 frame was uploaded into a ${last.into?.join(" × ")} texture`);
}

/** A live context starts as before: its renderer named. */
assert.deepEqual(start(canvas(false)), { kind: "ready", renderer: "stub" });

console.log("paint-worker: 4 passed");
