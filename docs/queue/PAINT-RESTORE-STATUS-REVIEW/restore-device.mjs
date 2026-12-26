// argv[2]: worktree. A context lost at start, given back with a software renderer; device.renderer before and after.
const root = process.argv[2];
const painter = await import(`${root}/client/paint/paint-worker.js`);
const { deviceOf } = await import(`${root}/client/viewer/telemetry.js`);
let lost = true; const L = {};
const P = { 1: 4096, 2: [8192, 8192], 3: "Google SwiftShader" };
const gl = new Proxy({ MAX_TEXTURE_SIZE: 1, MAX_VIEWPORT_DIMS: 2, RENDERER: 3 }, { get: (t, k) => k === "isContextLost" ? () => lost
  : k === "getParameter" ? (p) => (lost ? null : P[p]) : k === "getExtension" ? () => null : (t[k] ?? (() => ({}))) });
const c = { width: 1, height: 1, addEventListener: (k, f) => (L[k] = f), getContext: () => gl };
let rendererName = "starting";
const on = ({ renderer, error }) => (rendererName = renderer ?? error); // viewer.js:426
const restored = (r) => on({ renderer: r }); // the fix's view-worker emit; the parent emitted nothing
try { on({ renderer: painter.start(c, () => {}, restored) }); } catch (e) { on({ error: e.message }); }
const dev = () => deviceOf({ userAgent: "x", maxTouchPoints: 0 }, { width: 1, height: 1, dpr: 1 }, rendererName === "starting" ? null : rendererName).renderer;
console.log("lost at start:", JSON.stringify(rendererName), "device.renderer =", dev());
lost = false; L.webglcontextrestored();
console.log("after restore:", JSON.stringify(rendererName), "device.renderer =", dev());
