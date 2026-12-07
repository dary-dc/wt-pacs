// One run of the clip probe: a fresh decoder for the exactness pass, another for the paced run. lab/devices/README.md §The clip probe
import { codecString, sequence } from "/client/decode/av1-payload.js";

const WAIT_MS = 1000;

const failure = (e) => ({ name: e?.name ?? typeof e, message: e?.message ?? String(e) });
const RGB_AT = { RGBA: 0, RGBX: 0, BGRA: 2, BGRX: 2 };

/**
 * The frame's luma as 8-bit samples (R where it was read as RGB), its chroma's largest step from 128 (null if read as RGB), and
 * the format it was read back in: its own, or RGBA when `rgba` forces it or the engine's own cannot be read.
 */
async function planes(frame, rgba) {
  const w = frame.visibleRect.width, h = frame.visibleRect.height;
  const own = !rgba && frame.format && (frame.format in RGB_AT || /^(I420|NV12)/.test(frame.format));
  const options = own ? {} : { format: "RGBA" };
  const buf = new Uint8Array(frame.allocationSize(options));
  const layout = await frame.copyTo(buf, options);
  const as = options.format ?? frame.format;
  const luma = new Uint8Array(w * h);
  const every = as in RGB_AT ? 4 : 1, at = RGB_AT[as] ?? 0;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) luma[y * w + x] = buf[layout[0].offset + y * layout[0].stride + x * every + at];
  let chroma = null;
  if (!(as in RGB_AT)) {
    chroma = 0;
    const cw = Math.ceil(w / 2), ch = Math.ceil(h / 2);
    const nv12 = as === "NV12";
    for (const [p, step, off] of nv12 ? [[1, 2, 0], [1, 2, 1]] : [[1, 1, 0], [2, 1, 0]]) {
      for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) {
        chroma = Math.max(chroma, Math.abs(buf[layout[p].offset + y * layout[p].stride + x * step + off] - 128));
      }
    }
  }
  return { readback: as, luma, chroma };
}

function decoder(config, onFrame, events) {
  const vd = new VideoDecoder({ output: onFrame, error: (e) => events.push({ error: failure(e), at: performance.now() }) });
  vd.configure(config);
  return vd;
}

const chunk = (data, key, k, periodUs) => new EncodedVideoChunk({ type: key ? "key" : "delta", timestamp: k * periodUs, data });

/** Every frame decoded in order, each waited for (WAIT_MS at most): its format, ms from decode() to output, luma and chroma. */
async function exactness(clip, config, rgba) {
  const events = [], frames = clip.units.map(() => null), sent = [];
  let colorSpace = null;
  let wake = () => {};
  const vd = decoder(config, (frame) => {
    const i = Math.round(frame.timestamp / clip.periodUs);
    const ms = performance.now() - sent[i];
    if (i === 0) colorSpace = frame.colorSpace?.toJSON?.() ?? null;
    planes(frame, rgba).then((p) => { frames[i] = { i, key: i % clip.g === 0, format: frame.format, ms, ...p }; },
      (e) => { frames[i] = { i, format: frame.format, ms, error: failure(e) }; })
      .finally(() => { frame.close(); wake(); });
  }, events);
  for (let i = 0; i < clip.units.length && vd.state === "configured"; i++) {
    sent[i] = performance.now();
    vd.decode(chunk(clip.units[i], i % clip.g === 0, i, clip.periodUs));
    const until = performance.now() + WAIT_MS;
    while (!frames[i] && !events.length && performance.now() < until) await new Promise((r) => { wake = r; setTimeout(r, 20); });
  }
  if (vd.state === "configured") await vd.flush().catch((e) => events.push({ flush: failure(e) }));
  if (vd.state !== "closed") vd.close();
  return { frames: frames.map((f, i) => f ?? { i, missing: true }), events, colorSpace };
}

/** The clip `loops` times, frame k fed at t0 + k periods from a timer: each frame's feed and output, ms after its own slot, and its key flag. */
async function paced(clip, config, loops) {
  const n = clip.units.length, total = n * loops, period = clip.periodUs / 1000;
  const events = [], fed = new Array(total).fill(null), out = new Array(total).fill(null), keys = [];
  const vd = decoder(config, (frame) => {
    const k = Math.round(frame.timestamp / clip.periodUs);
    out[k] = performance.now();
    frame.close();
  }, events);
  const t0 = performance.now() + 50;
  for (let k = 0; k < total && vd.state === "configured"; k++) {
    const wait = t0 + k * period - performance.now();
    if (wait > 0) await new Promise((r) => setTimeout(r, wait));
    fed[k] = performance.now();
    keys[k] = (k % n) % clip.g === 0;
    vd.decode(chunk(clip.units[k % n], keys[k], k, clip.periodUs));
  }
  const end = t0 + (total + 2) * period + WAIT_MS;
  while (out.some((t, k) => t === null && fed[k] !== null) && performance.now() < end && !events.length) {
    await new Promise((r) => setTimeout(r, 10));
  }
  if (vd.state !== "closed") vd.close();
  const at = (t, k) => (t === null ? null : t - t0 - k * period);
  return { periodMs: period, fedMs: fed.map(at), outMs: out.map(at), keys, events };
}

const QUAD = `#version 300 es
in vec2 p; void main() { gl_Position = vec4(p, 0.0, 1.0); }`;
const SHOW = `#version 300 es
precision highp float; uniform highp sampler2D t; out vec4 o;
void main() { float y = texelFetch(t, ivec2(gl_FragCoord.xy), 0).r; o = vec4(y, y, y, 1.0); }`;

/** A WebGL2 canvas of the clip's size that shows one texture's R as grey, texel for pixel: the painter's last step either way. */
function painter(w, h, canvas = new OffscreenCanvas(w, h)) {
  const gl = canvas.getContext("webgl2", { antialias: false, preserveDrawingBuffer: true });
  const program = gl.createProgram();
  for (const [kind, src] of [[gl.VERTEX_SHADER, QUAD], [gl.FRAGMENT_SHADER, SHOW]]) {
    const s = gl.createShader(kind);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    gl.attachShader(program, s);
  }
  gl.linkProgram(program);
  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
  for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST);
  gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  gl.viewport(0, 0, w, h);
  return gl;
}

/**
 * Draws one frame by `form`: `copy`, today's painter (copyTo, the luma packed, a texture of one byte a sample uploaded);
 * `frame`, the `VideoFrame` handed to `texImage2D` (no copy in JS: the engine converts). Returns the bytes copied in JS.
 * ?mutate=draw uploads nothing, so the check must read every frame not exact.
 */
async function draw(gl, frame, form) {
  const w = frame.visibleRect.width, h = frame.visibleRect.height;
  if (MUTATE_DRAW) return 0;
  if (form === "frame") {
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, frame);
    return 0;
  }
  const rgb = frame.format in RGB_AT || !/^(I420|NV12)/.test(frame.format ?? "");
  const options = rgb ? { format: "RGBA" } : {};
  const buf = new Uint8Array(frame.allocationSize(options));
  const [luma] = await frame.copyTo(buf, options);
  const plane = new Uint8Array(w * h);
  if (rgb) for (let k = 0; k < w * h; k++) plane[k] = buf[luma.offset + Math.floor(k / w) * luma.stride + (k % w) * 4];
  else for (let y = 0; y < h; y++) plane.set(buf.subarray(luma.offset + y * luma.stride, luma.offset + y * luma.stride + w), y * w);
  if (!gl.r8) gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, w, h, 0, gl.RED, gl.UNSIGNED_BYTE, null);
  gl.r8 = true;
  gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, w, h, gl.RED, gl.UNSIGNED_BYTE, plane);
  return buf.length + plane.length;
}

const show = (gl) => { gl.drawArrays(gl.TRIANGLES, 0, 3); gl.flush(); };

/** The check pass: every frame drawn by `form`, then read back from the canvas: its R as luma, waited for frame by frame. */
async function drawnCheck(clip, config, form) {
  const gl = painter(clip.width, clip.height);
  const events = [], frames = clip.units.map(() => null);
  let wake = () => {};
  const vd = decoder(config, (frame) => {
    const i = Math.round(frame.timestamp / clip.periodUs);
    draw(gl, frame, form).then(() => {
      show(gl);
      const px = new Uint8Array(clip.width * clip.height * 4);
      gl.readPixels(0, 0, clip.width, clip.height, gl.RGBA, gl.UNSIGNED_BYTE, px);
      const luma = new Uint8Array(clip.width * clip.height);
      for (let k = 0; k < luma.length; k++) luma[k] = px[4 * k];
      frames[i] = { i, format: frame.format, readback: `drawn:${form}`, luma, chroma: null };
    }, (e) => { frames[i] = { i, format: frame.format, error: failure(e) }; }).finally(() => { frame.close(); wake(); });
  }, events);
  for (let i = 0; i < clip.units.length && vd.state === "configured"; i++) {
    vd.decode(chunk(clip.units[i], i % clip.g === 0, i, clip.periodUs));
    const until = performance.now() + WAIT_MS;
    while (!frames[i] && !events.length && performance.now() < until) await new Promise((r) => { wake = r; setTimeout(r, 20); });
  }
  if (vd.state === "configured") await vd.flush().catch((e) => events.push({ flush: failure(e) }));
  if (vd.state !== "closed") vd.close();
  return { frames: frames.map((f, i) => f ?? { i, missing: true }), events };
}

/**
 * The cine: the clip looped for `seconds`, frame k fed at t0 + k periods, each output drawn by `form` and closed, no readback.
 * Per frame: ms after its slot when drawn, the draw's ms on this thread (the call itself: copyTo, pack and upload, or texImage2D),
 * the bytes copied in JS.
 */
async function cine(clip, config, form, seconds, canvas) {
  const gl = painter(clip.width, clip.height, canvas);
  const n = clip.units.length, period = clip.periodUs / 1000, total = Math.round((seconds * 1000) / period);
  const events = [], fed = new Array(total).fill(null), drawn = new Array(total).fill(null);
  const workMs = new Array(total).fill(null), copied = new Array(total).fill(null);
  const vd = decoder(config, async (frame) => {
    const k = Math.round(frame.timestamp / clip.periodUs);
    const t = performance.now();
    try {
      copied[k] = await draw(gl, frame, form);
      show(gl);
      workMs[k] = performance.now() - t;
      drawn[k] = performance.now();
    } catch (e) {
      events.push({ draw: failure(e), k });
    } finally {
      frame.close();
    }
  }, events);
  const t0 = performance.now() + 50;
  for (let k = 0; k < total && vd.state === "configured" && !events.length; k++) {
    const wait = t0 + k * period - performance.now();
    if (wait > 0) await new Promise((r) => setTimeout(r, wait));
    fed[k] = performance.now();
    vd.decode(chunk(clip.units[k % n], (k % n) % clip.g === 0, k, clip.periodUs));
  }
  const end = t0 + (total + 2) * period + WAIT_MS;
  while (drawn.some((t, k) => t === null && fed[k] !== null) && performance.now() < end && !events.length) {
    await new Promise((r) => setTimeout(r, 10));
  }
  if (vd.state !== "closed") vd.close();
  const at = (t, k) => (t === null ? null : t - t0 - k * period);
  return { periodMs: period, fedMs: fed.map(at), outMs: drawn.map(at), workMs, copied, events };
}

let MUTATE_DRAW = false;

self.onmessage = async ({ data }) => {
  if (data.cell === "copies") return copies(data);
  return decodeRun(data);
};

async function copies({ clip, acceleration, form, pass, seconds, mutate, canvas }) {
  MUTATE_DRAW = mutate === "draw";
  const row = { acceleration, draw: form, pass, wallStart: Date.now() };
  try {
    const config = { codec: codecString(sequence(new Uint8Array(clip.units[0]))), codedWidth: clip.width, codedHeight: clip.height,
      hardwareAcceleration: acceleration, optimizeForLatency: true };
    row.config = config;
    if (pass === "check") {
      const { frames, events } = await drawnCheck(clip, config, form);
      Object.assign(row, { events, wallEnd: Date.now() });
      return postMessage({ row, frames }, frames.flatMap((f) => (f.luma ? [f.luma.buffer] : [])));
    }
    row.cine = await cine(clip, config, form, seconds, canvas);
  } catch (e) {
    row.error = failure(e);
  }
  row.wallEnd = Date.now();
  postMessage({ row, frames: [] });
}

async function decodeRun({ clip, acceleration, loops, rgba }) {
  const row = { acceleration, wallStart: Date.now() };
  try {
    const config = { codec: codecString(sequence(new Uint8Array(clip.units[0]))), codedWidth: clip.width, codedHeight: clip.height,
      hardwareAcceleration: acceleration, optimizeForLatency: true };
    row.config = config;
    row.supported = (await VideoDecoder.isConfigSupported(config).catch((e) => ({ error: failure(e) }))).supported ?? null;
    const pass = await exactness(clip, config, rgba);
    Object.assign(row, { colorSpace: pass.colorSpace, events: pass.events });
    row.paced = await paced(clip, config, loops);
    const frames = pass.frames;
    row.wallEnd = Date.now();
    postMessage({ row, frames }, frames.flatMap((f) => (f.luma ? [f.luma.buffer] : [])));
  } catch (e) {
    row.error = failure(e);
    row.wallEnd = Date.now();
    postMessage({ row, frames: [] });
  }
}
