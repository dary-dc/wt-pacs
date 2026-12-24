globalThis.self = globalThis; globalThis.postMessage = () => {};
const p = await import("./paint-worker.js");
let isLost = true; const on = {};
const gl = { MAX_TEXTURE_SIZE: 1, MAX_VIEWPORT_DIMS: 2, RENDERER: 3, isContextLost: () => isLost,
  getParameter: (q) => (isLost ? null : { 1: 4096, 2: [8192, 8192], 3: "stub" }[q]), getExtension: () => null, pixelStorei() {}, createFramebuffer: () => ({}),
  clearColor() {}, clear() {}, COLOR_BUFFER_BIT: 0 };
const canvas = { width: 1, height: 1, addEventListener: (k, f) => (on[k] = f), getContext: () => gl };
try { p.start(canvas, () => {}, () => console.log("restored told")); } catch (e) { console.log("start:", e.message); }
isLost = false; on.webglcontextrestored();
try { await p.paint({ frame: { width: 512, height: 512 }, display: {}, width: 1, height: 1, dpr: 1 }); } catch (e) { console.log("paint after restore:", e.message); }
