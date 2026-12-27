/**
 * The painter's worker half, and the view worker's paint module: WebGL2 on the page's transferred canvas, or on a canvas
 * of its own, each paint handed on as a bitmap (docs/client/evidence/safari-paint-three-ways.md §1).
 * Pass 1 windows the frame through the table into an RGBA8 texture at source size; pass 2 draws one quad
 * that samples it bilinearly. client/paint/README.md §How it paints
 */
import { tableShape, windowTable } from "./voi.js";
import { now } from "../view/clock.js";

const VERT_FULL = `#version 300 es
void main() {
  vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
  gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
}`;

const WINDOW = (sampler, rgb) => `#version 300 es
precision highp float;
precision highp int;
precision highp ${sampler};
precision highp usampler2D;
uniform ${sampler} samples;
uniform usampler2D table;
uniform int offset;
out vec4 frag;
float lookup(int s) {
  int i = s + offset;
  return float(texelFetch(table, ivec2(i & 255, i >> 8), 0).r) / 255.0;
}
void main() {
  ivec4 t = ivec4(texelFetch(samples, ivec2(gl_FragCoord.xy), 0));
  frag = ${rgb ? "vec4(lookup(t.r), lookup(t.g), lookup(t.b), 1.0)" : "vec4(vec3(lookup(t.r)), 1.0)"};
}`;

const VERT_QUAD = `#version 300 es
uniform vec2 corner[4];
uniform vec2 coord[4];
out vec2 uv;
void main() {
  uv = coord[gl_VertexID];
  gl_Position = vec4(corner[gl_VertexID], 0.0, 1.0);
}`;

const PLACE = `#version 300 es
precision highp float;
uniform sampler2D picture;
in vec2 uv;
out vec4 frag;
void main() {
  frag = vec4(texture(picture, uv).rgb, 1.0);
}`;

let gl = null;
let lost = null;
let canvas = null;
let screen = null;
let present = null;
const programs = new Map();
let source = null;
let tableTex = null;
let picture = null;
let fbo = null;
let largest = 0;
const cached = { frame: null, table: null };

/** The texture format a frame uploads as, from its depth, sign and components. */
function format(f) {
  if (f.components === 3) {
    if (f.bits > 8 || f.signed) throw new Error("RGB is painted only as unsigned 8-bit");
    return { internal: gl.RGB8UI, fmt: gl.RGB_INTEGER, type: gl.UNSIGNED_BYTE, sampler: "usampler2D", View: Uint8Array };
  }
  if (f.bits <= 8 && !f.signed) return { internal: gl.R8UI, fmt: gl.RED_INTEGER, type: gl.UNSIGNED_BYTE, sampler: "usampler2D", View: Uint8Array };
  if (f.bits <= 16 && !f.signed) return { internal: gl.R16UI, fmt: gl.RED_INTEGER, type: gl.UNSIGNED_SHORT, sampler: "usampler2D", View: Uint16Array };
  if (f.bits <= 8) return { internal: gl.R8I, fmt: gl.RED_INTEGER, type: gl.BYTE, sampler: "isampler2D", View: Int8Array };
  if (f.bits <= 16) return { internal: gl.R16I, fmt: gl.RED_INTEGER, type: gl.SHORT, sampler: "isampler2D", View: Int16Array };
  throw new Error(`${f.bits}-bit ${f.signed ? "signed" : "unsigned"} samples are not painted`);
}

function program(name, vert, frag) {
  if (programs.has(name)) return programs.get(name);
  const compile = (kind, text) => {
    const sh = gl.createShader(kind);
    gl.shaderSource(sh, text);
    gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh));
    return sh;
  };
  const p = gl.createProgram();
  gl.attachShader(p, compile(gl.VERTEX_SHADER, vert));
  gl.attachShader(p, compile(gl.FRAGMENT_SHADER, frag));
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const at = (u) => gl.getUniformLocation(p, u);
  const entry = { p, at };
  programs.set(name, entry);
  return entry;
}

function texture(internal, w, h, filter) {
  const t = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, t);
  gl.texStorage2D(gl.TEXTURE_2D, 1, internal, w, h);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, filter);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, filter);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  return t;
}

/** Uploads straight from the shared buffer into textures kept while the size and format hold; skipped for the same frame. */
function upload(frame, f, same) {
  if (same && source) return false;
  const { width, height } = frame;
  const sized = cached.frame?.width === width && cached.frame?.height === height;
  if (sized && cached.frame.internal === f.internal) gl.bindTexture(gl.TEXTURE_2D, source);
  else {
    gl.deleteTexture(source);
    source = texture(f.internal, width, height, gl.NEAREST);
  }
  gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, width, height, f.fmt, f.type,
    new f.View(frame.pixels, frame.byteOffset ?? 0, width * height * frame.components));
  if (!sized) {
    gl.deleteTexture(picture);
    picture = texture(gl.RGBA8, width, height, gl.LINEAR);
  }
  cached.frame = { width, height, internal: f.internal };
  return true;
}

/** Windows the frame into the picture; the table is built and uploaded only when `key` changes. */
function windowPass(frame, display, f, key) {
  const { entries, offset } = tableShape(frame);
  if (cached.table !== key) {
    const table = windowTable(frame, display);
    gl.deleteTexture(tableTex);
    tableTex = texture(gl.R8UI, 256, entries / 256, gl.NEAREST);
    gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 256, entries / 256, gl.RED_INTEGER, gl.UNSIGNED_BYTE, table);
  }
  const { p, at } = program(`window:${f.sampler}:${frame.components}`, VERT_FULL, WINDOW(f.sampler, frame.components === 3));
  gl.bindFramebuffer(gl.FRAMEBUFFER, fbo);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, picture, 0);
  gl.viewport(0, 0, frame.width, frame.height);
  gl.useProgram(p);
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_2D, source);
  gl.activeTexture(gl.TEXTURE1);
  gl.bindTexture(gl.TEXTURE_2D, tableTex);
  gl.uniform1i(at("samples"), 0);
  gl.uniform1i(at("table"), 1);
  gl.uniform1i(at("offset"), offset);
  gl.drawArrays(gl.TRIANGLES, 0, 3);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);
}

/**
 * The image's box on the canvas, in device pixels, and the source coordinate at each corner:
 * centred, rounded down to a whole pixel, then panned; the display is the image turned clockwise, then flipped.
 */
function placement(frame, view, width, height, dpr) {
  const v = { fit: true, zoom: 1, panX: 0, panY: 0, rotate: 0, flipH: false, flipV: false, ...view };
  const q = ((v.rotate / 90) % 4 + 4) % 4;
  if (!Number.isInteger(q)) throw new Error(`rotation ${v.rotate} is not a quarter turn`);
  const { width: w, height: h } = frame;
  const dw = q % 2 ? h : w;
  const dh = q % 2 ? w : h;
  const s = (v.fit ? Math.min(width / dw, height / dh) : 1) * v.zoom;
  const x0 = Math.floor((width - s * dw) / 2) + v.panX * dpr;
  const y0 = Math.floor((height - s * dh) / 2) + v.panY * dpr;
  // Corners in strip order: top-left, top-right, bottom-left, bottom-right of the display box.
  const display = [[0, 0], [1, 0], [0, 1], [1, 1]];
  const corner = display.map(([cx, cy]) => [((x0 + cx * s * dw) / width) * 2 - 1, 1 - ((y0 + cy * s * dh) / height) * 2]);
  // Image-space (u, v) in [0, 1] at a display corner: undo the flips, then the clockwise turn.
  const coord = display.map(([cx, cy]) => {
    const a = v.flipH ? 1 - cx : cx;
    const b = v.flipV ? 1 - cy : cy;
    return [[a, b], [b, 1 - a], [1 - a, 1 - b], [1 - b, a]][q];
  });
  return { corner, coord };
}

function placePass(display, width, height, dpr) {
  const { corner, coord } = placement(cached.frame, display.view, width, height, dpr);
  const { p, at } = program("place", VERT_QUAD, PLACE);
  gl.viewport(0, 0, width, height);
  gl.clearColor(0, 0, 0, 1);
  gl.clear(gl.COLOR_BUFFER_BIT);
  gl.useProgram(p);
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_2D, picture);
  gl.uniform1i(at("picture"), 0);
  gl.uniform2fv(at("corner"), corner.flat());
  gl.uniform2fv(at("coord"), coord.flat());
  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
}

function readback(width, height) {
  const bottomUp = new Uint8Array(width * height * 4);
  gl.readPixels(0, 0, width, height, gl.RGBA, gl.UNSIGNED_BYTE, bottomUp);
  const rows = new Uint8ClampedArray(bottomUp.length);
  const stride = width * 4;
  for (let y = 0; y < height; y++) rows.set(bottomUp.subarray((height - 1 - y) * stride, (height - y) * stride), y * stride);
  return rows;
}

/** WebKit's engine, Safari's and every iOS browser's: its read of a transferred WebGL canvas holds the worker, bitmap-hand-off.md §1. */
export const holdsAtRead = (userAgent) => /AppleWebKit/.test(userAgent) && !/Chrome\//.test(userAgent);

/** How a paint reaches the screen: drawn on the transferred canvas, or as a bitmap put there or on the page's: safari-paint-three-ways.md §1. */
export const WAYS = ["transferred", "worker-bitmap", "page-bitmap"];
export const wayFor = (userAgent) => (holdsAtRead(userAgent) ? "worker-bitmap" : "transferred");

function show() {
  present?.(canvas.transferToImageBitmap());
}

/** The page's half of "page-bitmap": a paint's bitmap on the page's canvas, sized to it first, as a bitmap is stretched to its canvas. */
export function put(canvas, onScreen, bitmap) {
  if (canvas.width !== bitmap.width || canvas.height !== bitmap.height) [canvas.width, canvas.height] = [bitmap.width, bitmap.height];
  onScreen.transferFromImageBitmap(bitmap);
}

/** Every object the context held is gone after a loss: the next paint makes them again; its limits are read again. */
function prepare() {
  programs.clear();
  source = tableTex = picture = null;
  cached.frame = cached.table = null;
  gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  fbo = gl.createFramebuffer();
  // Pass 1 uploads the frame and windows it whole, so a side is bounded by the texture and the viewport alike.
  largest = Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE), ...gl.getParameter(gl.MAX_VIEWPORT_DIMS));
}

/**
 * The renderer's name, or a throw saying why nothing can be painted; `onLost` hears of a context lost later, `onRestored` of its return.
 * `target`: the transferred canvas, or for "page-bitmap" the function each paint's bitmap is given to.
 */
export function start(target, onLost, onRestored = () => {}, way = wayFor(navigator.userAgent)) {
  if (!WAYS.includes(way)) throw new Error(`no way to paint called ${way}`);
  screen = way === "page-bitmap" ? null : target;
  canvas = way === "transferred" ? target : new OffscreenCanvas(screen?.width ?? 1, screen?.height ?? 1);
  const onScreen = way === "worker-bitmap" ? screen.getContext("bitmaprenderer") : null;
  present = way === "transferred" ? null : way === "page-bitmap" ? target : (bitmap) => onScreen.transferFromImageBitmap(bitmap);
  canvas.addEventListener("webglcontextlost", (e) => {
    e.preventDefault();
    lost = "the WebGL2 context was lost";
    onLost(lost);
  });
  canvas.addEventListener("webglcontextrestored", () => {
    lost = null;
    prepare();
    onRestored();
  });
  gl = canvas.getContext("webgl2", { alpha: false, antialias: false, depth: false, stencil: false, preserveDrawingBuffer: false });
  if (!gl) {
    lost = "WebGL2 is not available";
    throw new Error(lost);
  }
  if (gl.isContextLost()) {
    lost = "the WebGL2 context was lost";
    throw new Error(lost);
  }
  prepare();
  const dbg = gl.getExtension("WEBGL_debug_renderer_info");
  return dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
}

/**
 * One paint, a null `frame` the cleared canvas: upload if the frame is new, window if the frame or the window changed, place always. A lab's
 * `settle(gl)` returns once drawn: README §When a paint has executed
 */
export async function paint({ frame, same, display, width, height, dpr, read, settle }) {
  if (lost) throw new Error(lost);
  const t0 = performance.now();
  for (const c of screen ? [canvas, screen] : [canvas]) {
    if (c.width !== width || c.height !== height) {
      c.width = width;
      c.height = height;
    }
  }
  if (!frame) {
    gl.viewport(0, 0, width, height);
    gl.clearColor(0, 0, 0, 1);
    gl.clear(gl.COLOR_BUFFER_BIT);
    const pixels = read ? readback(width, height) : null;
    show();
    return { ms: performance.now() - t0, uploaded: false, pixels, drawn: now() };
  }
  if (frame.width > largest || frame.height > largest) {
    gl.clearColor(0, 0, 0, 1);
    gl.clear(gl.COLOR_BUFFER_BIT);
    show();
    throw new Error(`a ${frame.width} × ${frame.height} frame is over this GPU's largest texture, ${largest} pixels a side`);
  }
  const f = format(frame);
  const fresh = upload(frame, f, same);
  // Everything `windowTable` and `tableShape` read: the frame's samples are not in it.
  const key = JSON.stringify([display.photometric, display.invert, display.rescale, display.voi, frame.cutShift, frame.bits, frame.signed, frame.components]);
  if (fresh || cached.table !== key) {
    windowPass(frame, display, f, key);
    cached.table = key;
  }
  placePass(display, width, height, dpr);
  const pixels = read ? readback(width, height) : null;
  if (!read && settle) await settle(gl);
  show();
  // `drawn`: ms since the epoch, so a thread that waits for the reply can still time the draw; unsettled, its issue.
  return { ms: performance.now() - t0, uploaded: fresh, pixels, drawn: now() };
}
