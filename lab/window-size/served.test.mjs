// node lab/window-size/served.test.mjs — the served controller counts every frame the decoders deliver, and its bytes.
import assert from "node:assert/strict";
import { readFileSync, rmSync, writeFileSync } from "node:fs";
import { served } from "./served.mjs";

const view = new URL("../../client/view/", import.meta.url);
const source = readFileSync(new URL("controller.js", view), "utf8");
// Beside the real one, so its relative imports resolve.
const file = new URL(`served-test-${process.pid}.mjs`, view);
writeFileSync(file, served(source, 12, 2));
try {
  const { Controller } = await import(file);
  const events = [];
  const c = new Controller({ meta: { frameCount: 6, width: 3, height: 2, window: { center: [3], width: [6] } }, fillMode: true,
    size: { width: 2, height: 3, dpr: 1 }, emit: (type, e) => events.push([type, e]), paint: () => ({ uploaded: true }) });
  c.client = { requestFrame: () => new Promise(() => {}), cancel: async () => {}, fill: () => {} };
  const frame = (i) => ({ frameIndex: i, info: { pixels: new ArrayBuffer(12), width: 3, height: 2, bits: 16, components: 1, signed: false, exact: true, stamps: {} } });

  /** Five frames taken, frame 1 twice (held already) and two past the window of 2: five deliveries, every one counted, stored or not. */
  for (const i of [0, 1, 1, 2, 5]) c.take(frame(i));
  const last = events.at(-1)[1];
  assert.equal(last.decoded, 5);
  assert.equal(last.delivered, 5 * 12);

  /** The window is the frames asked: 2 frames of 12 bytes is a budget of 24. */
  assert.match(served(source, 12, 2), /const VIEW_MEMORY = 24;/);

  /** A controller the edits no longer match is refused, not served unedited. */
  assert.throws(() => served(source.replace("  take(f) {\n", "  take(frame) {\n"), 12, 2), /no longer holds/);
  console.log("served: 3 of 3");
} finally {
  rmSync(file);
}
