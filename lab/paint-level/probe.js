/**
 * Where the viewer's paint leaves its CPU reference: the suite's cells through the painter, then each pass alone.
 * docs/app/evidence/page-whole-android.md §Why the paint is one level off
 */
import { Painter } from "../../client/paint/painter.js";
import { paintReference, toSource } from "../../client/paint/reference.js";
import { tableShape, windowTable } from "../../client/paint/voi.js";
import { start, paint } from "../../client/paint/paint-worker.js";

const CSS = { w: 100, h: 72 };
const KEPT = 40;

async function frame(cell) {
  const s = cell.spec;
  const bytes = new Uint8Array(await (await fetch(`../../client/paint/frames/${cell.set}.raw`)).arrayBuffer());
  const pixels = globalThis.crossOriginIsolated ? new SharedArrayBuffer(bytes.length) : new ArrayBuffer(bytes.length);
  new Uint8Array(pixels).set(bytes);
  const View = s.components === 3 || s.bits <= 8 ? (s.signed ? Int8Array : Uint8Array) : s.signed ? Int16Array : Uint16Array;
  return { f: { pixels, width: s.width, height: s.height, bits: s.bits, components: s.components, signed: s.signed }, samples: new View(pixels) };
}

/** Each pixel that differs, with its windowed source value and the reference's value before rounding. */
function differences(f, samples, display, pixels, width, height, dpr) {
  const ref = paintReference({ ...f, samples }, display, width, height, dpr);
  const table = windowTable(f, display);
  const { offset } = tableShape(f);
  const at = toSource(f, display.view, width, height, dpr);
  const seen = [];
  let worst = 0;
  let differ = 0;
  const signs = { up: 0, down: 0 };
  for (let k = 0; k < ref.length; k++) {
    const d = pixels[k] - ref[k];
    if (!d) continue;
    differ++;
    worst = Math.max(worst, Math.abs(d));
    signs[d > 0 ? "up" : "down"]++;
    if (seen.length >= KEPT) continue;
    const p = k >> 2;
    const [X, Y] = [p % width, Math.floor(p / width)];
    const src = at(X, Y);
    const c = f.components === 3 ? k & 3 : 0;
    const sx = src && Math.min(f.width - 1, Math.max(0, Math.floor(src[0])));
    const sy = src && Math.min(f.height - 1, Math.max(0, Math.floor(src[1])));
    const stored = src && samples[(sy * f.width + sx) * f.components + c];
    seen.push({ X, Y, channel: k & 3, ref: ref[k], got: pixels[k], source: src, stored, windowed: src && table[stored + offset] });
  }
  return { worst, differ, samples: ref.length, signs, seen };
}

async function cells(list) {
  const canvas = document.createElement("canvas");
  canvas.style.width = `${CSS.w}px`;
  canvas.style.height = `${CSS.h}px`;
  document.body.append(canvas);
  const painter = new Painter(canvas);
  const renderer = await painter.renderer;
  const dpr = devicePixelRatio;
  const [w, h] = [Math.round(CSS.w * dpr), Math.round(CSS.h * dpr)];
  const out = [];
  for (const cell of list) {
    try {
      const { f, samples } = await frame(cell);
      const { pixels } = await painter.paint(f, cell.display, { read: true });
      out.push({ name: cell.name, exact: cell.exact, ...differences(f, samples, cell.display, pixels, w, h, dpr) });
    } catch (e) {
      out.push({ name: cell.name, exact: cell.exact, error: String(e?.message ?? e) });
    }
  }
  return { renderer, dpr, size: `${w}x${h}`, out };
}

function compile(gl, vert, frag) {
  const p = gl.createProgram();
  for (const [kind, text] of [[gl.VERTEX_SHADER, vert], [gl.FRAGMENT_SHADER, frag]]) {
    const sh = gl.createShader(kind);
    gl.shaderSource(sh, text);
    gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh));
    gl.attachShader(p, sh);
  }
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  return p;
}

const FULL = `#version 300 es
void main() {
  vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
  gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
}`;

/** Every byte b written as the window pass writes it, b / 255 to an RGBA8 target, then read back. */
function write(gl, target) {
  const p = compile(gl, FULL, `#version 300 es
precision highp float;
out vec4 frag;
void main() {
  frag = vec4(vec3(float(int(gl_FragCoord.x)) / 255.0), 1.0);
}`);
  let fbo = null;
  if (target === "texture") {
    const t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, 256, 1);
    fbo = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, fbo);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
  }
  gl.viewport(0, 0, 256, 1);
  gl.useProgram(p);
  gl.drawArrays(gl.TRIANGLES, 0, 3);
  const px = new Uint8Array(256 * 4);
  gl.readPixels(0, 0, 256, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  const wrong = [];
  for (let b = 0; b < 256; b++) if (px[b * 4] !== b) wrong.push([b, px[b * 4]]);
  return { target, wrong: wrong.length, first: wrong.slice(0, 16) };
}

/**
 * A texture of known bytes, uploaded (no shader write), sampled at 1:1 as the place pass samples it: at each pixel's
 * own coordinate, or through the viewer's quad (its corners and coordinates interpolated), set 4, 3 into a larger target.
 */
function place(gl, filter, quad) {
  const [w, h, x0, y0] = [64, 64, 4, 3];
  const [W, H] = quad ? [w + 8, h + 6] : [w, h];
  const bytes = new Uint8Array(w * h * 4);
  for (let i = 0; i < w * h; i++) bytes.fill((i * 37 + (i >> 6) * 11) & 255, i * 4, i * 4 + 3), (bytes[i * 4 + 3] = 255);
  const t = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, t);
  gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, w, h);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, filter);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, filter);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, bytes);
  const p = quad
    ? compile(gl, `#version 300 es
uniform vec2 corner[4];
uniform vec2 coord[4];
out vec2 uv;
void main() {
  uv = coord[gl_VertexID];
  gl_Position = vec4(corner[gl_VertexID], 0.0, 1.0);
}`, `#version 300 es
precision highp float;
uniform sampler2D picture;
in vec2 uv;
out vec4 frag;
void main() {
  frag = vec4(texture(picture, uv).rgb, 1.0);
}`)
    : compile(gl, FULL, `#version 300 es
precision highp float;
uniform sampler2D picture;
out vec4 frag;
void main() {
  frag = vec4(texture(picture, gl_FragCoord.xy / vec2(${w}.0, ${h}.0)).rgb, 1.0);
}`);
  gl.viewport(0, 0, W, H);
  gl.clearColor(0, 0, 0, 1);
  gl.clear(gl.COLOR_BUFFER_BIT);
  gl.useProgram(p);
  gl.uniform1i(gl.getUniformLocation(p, "picture"), 0);
  const box = [[0, 0], [1, 0], [0, 1], [1, 1]];
  if (quad) {
    gl.uniform2fv(gl.getUniformLocation(p, "corner"), box.flatMap(([cx, cy]) => [((x0 + cx * w) / W) * 2 - 1, 1 - ((y0 + cy * h) / H) * 2]));
    gl.uniform2fv(gl.getUniformLocation(p, "coord"), box.flat());
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  } else gl.drawArrays(gl.TRIANGLES, 0, 3);
  const px = new Uint8Array(W * H * 4);
  gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px);
  const wrong = [];
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      // The quad's row 0 is the target's top; readPixels' row 0 its bottom. Unquaded, both are texture row 0.
      const r = quad ? H - 1 - (y0 + y) : y;
      const got = px[(r * W + (quad ? x0 + x : x)) * 4];
      const want = bytes[(y * w + x) * 4];
      if (got !== want) wrong.push([x, y, want, got]);
    }
  }
  return { filter: filter === gl.LINEAR ? "LINEAR" : "NEAREST", quad, wrong: wrong.length, of: w * h, first: wrong.slice(0, 16) };
}

/** The viewer's own paint module on this thread: the cell, painted and read back, against the reference. */
async function viewer(cell) {
  const s = cell.spec;
  const canvas = new OffscreenCanvas(s.width + 8, s.height + 6);
  const renderer = start(canvas, () => {});
  const { f, samples } = await frame(cell);
  const { pixels } = await paint({ frame: f, same: false, display: cell.display, width: canvas.width, height: canvas.height, dpr: 1, read: true });
  return { renderer, name: cell.name, size: `${canvas.width}x${canvas.height}`, ...differences(f, samples, cell.display, pixels, canvas.width, canvas.height, 1) };
}

async function run() {
  const list = await (await fetch("cells.json")).json();
  const out = { isolated: globalThis.crossOriginIsolated, userAgent: navigator.userAgent };
  out.cells = await cells(list);
  const gl = new OffscreenCanvas(256, 72).getContext("webgl2", { alpha: false, antialias: false, depth: false, stencil: false });
  out.write = [write(gl, "texture"), write(gl, "canvas")];
  out.place = [place(gl, gl.LINEAR, false), place(gl, gl.NEAREST, false), place(gl, gl.LINEAR, true), place(gl, gl.NEAREST, true)];
  out.viewer = await viewer(list.find((c) => c.name === "grey8 tight 1:1"));
  return out;
}

run().then((r) => (globalThis.__viewerResult = r), (e) => (globalThis.__viewerResult = { error: String(e?.stack ?? e) }));
