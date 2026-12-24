/**
 * Lab only: the product's paint module on a 512 × 512 canvas, a new 16-bit frame each paint; `transferred` hands the
 * frame off at the task's end as the product does, `bitmap` by transferToImageBitmap to the page, `copied` by drawImage onto a
 * transferred 2D canvas, `worker-bitmap` by transferToImageBitmap onto a transferred bitmaprenderer canvas.
 * docs/client/evidence/where-safari-holds-the-asks.md §10, §15, §17
 */
import "/lab/redial-after-drop/beat.js";
import * as painter from "/client/paint/paint-worker.js";

const SIDE = 512;
const display = { photometric: "MONOCHROME2", voi: { center: 30000, width: 60000, function: "LINEAR" }, view: { fit: true } };
let canvas = null;
let arm = null;
let shown = null;

function frame(i) {
  const pixels = new SharedArrayBuffer(SIDE * SIDE * 2);
  new Uint16Array(pixels).fill((i * 7919) % 65536);
  return { pixels, width: SIDE, height: SIDE, bits: 16, components: 1, signed: false };
}

// Set after the paint module's own handler, which its import installed.
onmessage = async ({ data }) => {
  if (data.kind === "start") {
    arm = data.arm;
    const kind = { copied: "2d", "worker-bitmap": "bitmaprenderer" }[arm];
    shown = kind ? data.canvas.getContext(kind) : null;
    canvas = arm === "transferred" ? data.canvas : new OffscreenCanvas(SIDE, SIDE);
    painter.start(canvas, (error) => postMessage({ kind: "lost", error }), () => postMessage({ kind: "restored" }));
    return postMessage({ kind: "ready" });
  }
  try {
    await painter.paint({ frame: frame(data.i), same: false, display, width: SIDE, height: SIDE, dpr: 1 });
    if (arm === "copied") shown.drawImage(canvas, 0, 0);
    if (arm === "worker-bitmap") shown.transferFromImageBitmap(canvas.transferToImageBitmap());
    const image = arm === "bitmap" ? canvas.transferToImageBitmap() : null;
    postMessage({ kind: "painted", i: data.i, image }, image ? [image] : []);
  } catch (e) {
    postMessage({ kind: "painted", i: data.i, error: e.message });
  }
};
