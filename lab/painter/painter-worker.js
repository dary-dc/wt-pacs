// The Painter's worker (lab/painter/painter.js): the paint module on a thread of its own, as the paint bench runs it.
import { paint, start } from "../../client/paint/paint-worker.js";

self.onmessage = async ({ data }) => {
  if (data.kind === "start") {
    try {
      self.postMessage({ kind: "ready", renderer: start(data.canvas, (reason) => self.postMessage({ kind: "lost", reason })) });
    } catch (e) {
      self.postMessage({ kind: "lost", reason: e.message });
    }
    return;
  }
  try {
    const r = await paint({ ...data, settle: data.settle && (await import(data.settle)).settle });
    self.postMessage({ kind: "painted", id: data.id, ...r }, r.pixels ? [r.pixels.buffer] : []);
  } catch (e) {
    self.postMessage({ kind: "painted", id: data.id, error: e.message });
  }
};
