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

self.onmessage = async ({ data: { clip, acceleration, loops, rgba } }) => {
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
};
