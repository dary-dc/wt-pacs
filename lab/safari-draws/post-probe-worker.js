// Grey bitmaps made each way and posted to the page as each lands, an error a result too: post-probe.html.
const GL = { alpha: false, antialias: false, depth: false, stencil: false, preserveDrawingBuffer: false };
const VIEWER = [800, 563];

const grey = (kind, [w, h] = [64, 64]) => {
  const c = new OffscreenCanvas(w, h);
  if (kind === "2d") {
    const x = c.getContext("2d");
    x.fillStyle = "rgb(128, 128, 128)";
    x.fillRect(0, 0, w, h);
  } else {
    const gl = c.getContext("webgl2", GL);
    gl.clearColor(0.5, 0.5, 0.5, 1);
    gl.clear(gl.COLOR_BUFFER_BIT);
  }
  return c;
};

/** The view worker's canvas: made 1 × 1, resized, drawn, then read back or fenced as client/paint/paint-worker.js paints. */
function viewerCanvas() {
  const c = new OffscreenCanvas(1, 1);
  const gl = c.getContext("webgl2", GL);
  const shader = (type, src) => {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    return s;
  };
  const p = gl.createProgram();
  gl.attachShader(p, shader(gl.VERTEX_SHADER, "#version 300 es\nvoid main() { gl_Position = vec4(vec2(gl_VertexID & 1, gl_VertexID >> 1) * 4.0 - 1.0, 0, 1); }"));
  gl.attachShader(p, shader(gl.FRAGMENT_SHADER, "#version 300 es\nprecision mediump float; out vec4 o; void main() { o = vec4(0.5, 0.5, 0.5, 1); }"));
  gl.linkProgram(p);
  const draw = async (finish) => {
    [c.width, c.height] = VIEWER;
    gl.viewport(0, 0, ...VIEWER);
    gl.useProgram(p);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (finish === "read") gl.readPixels(0, 0, ...VIEWER, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(VIEWER[0] * VIEWER[1] * 4));
    if (finish === "fence") {
      const sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
      gl.flush();
      do await new Promise((r) => setTimeout(r, 1));
      while (gl.clientWaitSync(sync, 0, 0) === gl.TIMEOUT_EXPIRED);
      gl.deleteSync(sync);
    }
    return c.transferToImageBitmap();
  };
  return draw;
}

const CASES = [];
for (const kind of ["webgl2", "2d"]) {
  CASES.push([`${kind} transferToImageBitmap, transferred`, () => grey(kind).transferToImageBitmap(), true]);
  CASES.push([`${kind} transferToImageBitmap, cloned`, () => grey(kind).transferToImageBitmap(), false]);
  CASES.push([`${kind} createImageBitmap, transferred`, () => createImageBitmap(grey(kind)), true]);
}
CASES.push(["webgl2 800 × 563, transferred", () => grey("webgl2", VIEWER).transferToImageBitmap(), true]);
for (const finish of ["drawn", "read", "fence"]) {
  let draw;
  for (const k of [1, 2]) CASES.push([`viewer's shape: resized, ${finish}, transferred, ${k} of 2`, () => (draw ??= viewerCanvas())(finish), true]);
}

for (const [name, make, transfer] of CASES) {
  try {
    const bitmap = await make();
    postMessage({ case: name, inWorker: bitmap ? [bitmap.width, bitmap.height] : String(bitmap), bitmap }, transfer && bitmap ? [bitmap] : []);
  } catch (e) {
    postMessage({ case: name, error: `in the worker: ${e?.name}: ${e?.message ?? e}` });
  }
}
postMessage({ done: true });
