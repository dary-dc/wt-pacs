// non-cine-series.md §7's two yes/no probes: WebCodecs at AV1 level 6; a 4097-row frame on this host's WebGL2. Serve over http://localhost (WebCodecs needs a secure context).
import { createRequire } from "node:module";
const { chromium } = createRequire(process.env.NODE_PATH + "/")("playwright");
const b = await chromium.launch();
const p = await b.newPage();
await p.goto(process.argv[2] ?? "http://localhost:8765/");
const out = await p.evaluate(async () => {
  const r = { ua: navigator.userAgent, webcodecs: {}, webgl: {} };
  const cfgs = {
    "L6.0 Main 10, 3328x4096": { codec: "av01.0.16M.10", codedWidth: 3328, codedHeight: 4096 },
    "L6.0 Main 10, 3328x4096, prefer-software": { codec: "av01.0.16M.10", codedWidth: 3328, codedHeight: 4096, hardwareAcceleration: "prefer-software" },
    "L6.0 Main 10, 3328x4096, prefer-hardware": { codec: "av01.0.16M.10", codedWidth: 3328, codedHeight: 4096, hardwareAcceleration: "prefer-hardware" },
    "L5.1 Main 10, 2560x3328 (control)": { codec: "av01.0.13M.10", codedWidth: 2560, codedHeight: 3328 },
    "L6.0 Main 10, 5928x4728 (50 um)": { codec: "av01.0.16M.10", codedWidth: 4728, codedHeight: 5928 },
  };
  for (const [k, c] of Object.entries(cfgs)) {
    try { r.webcodecs[k] = (await VideoDecoder.isConfigSupported(c)).supported; } catch (e) { r.webcodecs[k] = "threw " + e.name; }
  }
  const gl = document.querySelector("canvas").getContext("webgl2");
  const dbg = gl.getExtension("WEBGL_debug_renderer_info");
  r.webgl.renderer = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
  r.webgl.MAX_TEXTURE_SIZE = gl.getParameter(gl.MAX_TEXTURE_SIZE);
  r.webgl.MAX_VIEWPORT_DIMS = [...gl.getParameter(gl.MAX_VIEWPORT_DIMS)];
  const largest = Math.min(r.webgl.MAX_TEXTURE_SIZE, ...r.webgl.MAX_VIEWPORT_DIMS);
  r.webgl.painterLargest = largest;
  for (const [w, h] of [[3328, 4097], [1, largest + 1]]) {
    const k = `${w}x${h}`;
    while (gl.getError()) {}
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texStorage2D(gl.TEXTURE_2D, 1, gl.R16UI, w, h);
    const e1 = gl.getError();
    const px = new Uint16Array(w * h); px[px.length - 1] = 4095;
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, w, h, gl.RED_INTEGER, gl.UNSIGNED_SHORT, px);
    const e2 = gl.getError();
    // Read the last row's last sample back through a framebuffer.
    const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
    let back = null;
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE) {
      const o = new Uint32Array(4); gl.readPixels(w - 1, h - 1, 1, 1, gl.RGBA_INTEGER, gl.UNSIGNED_INT, o); back = o[0];
    }
    r.webgl[k] = { withinPainterLimit: Math.max(w, h) <= largest, texStorage2D: e1 || "no error", texSubImage2D: e2 || "no error", lastSampleReadBack: back };
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(fb); gl.deleteTexture(t);
  }
  return r;
});
out.browser = b.version();
console.log(JSON.stringify(out, null, 1));
await b.close();
