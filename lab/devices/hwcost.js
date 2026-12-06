// The hardware cost probe: each size's frames under each arm, one frame in flight, the decoder's output timed apart from
// the one use that follows it. docs/decode/hardware.md §22
import { codecString, sequence } from "/client/decode/av1-payload.js";
import { hasher } from "/client/decode/xxh3.js";
import { ARMS, DECODES_A_RUN, decodeOf, formats, paired, schedule, summarize } from "./hwcost.mjs";

const q = new URLSearchParams(location.search);
const ROUNDS = Number(q.get("rounds") ?? 8);
const OUTPUT_MS = 10000;
const say = (line) => { document.querySelector("#log").textContent += `${line}\n`; };
const failure = (e) => ({ name: e?.name ?? typeof e, message: e?.message ?? String(e) });

/** Holds the thread `ms`: a mutant's cost the fit must find where it was put. */
const hold = (ms) => { if (!ms) return; const end = performance.now() + ms; while (performance.now() < end); };

async function post(rows) {
  const r = await fetch("/collect", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(rows) });
  if (!r.ok) say(`post: ${r.status}`);
}

/** One decoder for one run: decode() to output with one frame in flight; a mutant holds the output `extraMs` first. */
function decoder(config, extraMs) {
  const waiting = [];
  const settle = (v) => waiting.shift()?.(v);
  const output = (frame) => { hold(extraMs); settle({ frame, at: performance.now() }); };
  const vd = new VideoDecoder({ output, error: (e) => settle({ error: failure(e) }) });
  vd.configure(config);
  const decode = (data, k) => new Promise((resolve) => {
    const t = setTimeout(() => settle({ error: { name: "timeout", message: `no output in ${OUTPUT_MS} ms` } }), OUTPUT_MS);
    const t0 = performance.now();
    waiting.push((v) => (clearTimeout(t), resolve({ ...v, ms: v.at - t0 })));
    vd.decode(new EncodedVideoChunk({ type: "key", timestamp: k, data }));
  });
  return { vd, decode };
}

const gl = new OffscreenCanvas(1, 1).getContext("webgl2");
gl?.getExtension("EXT_color_buffer_float");
const surfaces = new Map();
const pixel = new Float32Array(4);

/** One texture a size for the page, allocated once by texStorage2D as client/paint/paint-worker.js does, never in a timed use. */
function surface(w, h) {
  const key = `${w}x${h}`;
  if (!surfaces.has(key)) {
    const tex = gl.createTexture(), fb = gl.createFramebuffer();
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA16F, w, h);
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
    surfaces.set(key, { tex, fb });
  }
  return surfaces.get(key);
}

/** The frame copied into its size's texture, then one pixel read so the time ends when the copy has. */
function draw(frame) {
  if (!gl) return { error: { name: "absent", message: "no webgl2 context" } };
  const { tex, fb } = surface(frame.displayWidth, frame.displayHeight);
  gl.bindTexture(gl.TEXTURE_2D, tex);
  gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.HALF_FLOAT, frame);
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
  gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.FLOAT, pixel);
  const error = gl.getError();
  return error ? { error: { name: "gl", message: `0x${error.toString(16)}` } } : { format: frame.format };
}

/** Before any timed decode: each size's texture made and drawn once from each arm's decoder, so no timed draw is its first. */
async function warm(units, arms) {
  for (const u of units.filter((x) => x.frame === 0)) {
    for (const arm of new Set(arms.map((a) => a.split("~")[0]))) {
      let d;
      try {
        d = decoder({ codec: u.codec, codedWidth: u.width, codedHeight: u.height, hardwareAcceleration: arm, optimizeForLatency: true }, 0);
        const got = await d.decode(u.data, 0);
        if (got.frame) { draw(got.frame); got.frame.close(); }
      } catch {
        // an arm this browser cannot decode warms nothing; its runs record the refusal
      } finally {
        if (d && d.vd.state !== "closed") d.vd.close();
      }
    }
  }
}

/** The three uses a frame can have; each returns its own extra fields, the time is taken around it. */
function uses(u, xxh, mutate) {
  const buffers = new Map();
  const buffer = (frame, options) => {
    const n = frame.allocationSize(options), key = `${options.format ?? "own"}:${n}`;
    if (!buffers.has(key)) buffers.set(key, new Uint8Array(n));
    return buffers.get(key);
  };
  return {
    prepare: (frame, use) => (use === "native" ? buffer(frame, {}) : use === "rgba" ? buffer(frame, { format: "RGBA" }) : null),
    native: async (frame, buf) => {
      hold(mutate === "use" ? 10 : 0);
      const layout = await frame.copyTo(buf);
      return { format: frame.format, layout: layout.map((l) => ({ offset: l.offset, stride: l.stride })) };
    },
    rgba: async (frame, buf) => { await frame.copyTo(buf, { format: "RGBA" }); return { format: frame.format }; },
    draw: async (frame) => draw(frame),
    /** The luma of a native copy against dav1d's, for 10-bit planar frames: is the software arm's frame the one coded? */
    check: (frame, buf, layout) => {
      if (frame.format !== "I420P10") return null;
      const { offset, stride } = layout[0], row = frame.codedWidth * 2;
      const luma = new Uint8Array(row * frame.codedHeight);
      for (let y = 0; y < frame.codedHeight; y++) luma.set(buf.subarray(offset + y * stride, offset + y * stride + row), y * row);
      if (mutate === "plane") luma[1] ^= 1;
      return xxh.hash(luma) === u.luma;
    },
  };
}

/** One run: a fresh decoder, its first decode apart, then DECODES_A_RUN decodes each followed by one use. */
async function run(r, index, units, xxh) {
  const pair = units.filter((u) => u.size === r.size);
  const [w, h] = [pair[0].width, pair[0].height];
  // An arm named "ACCELERATION~MUTANT" is that acceleration with a mutant in it, interleaved with the arm it mutates.
  const [acceleration, mutate] = r.arm.split("~");
  const config = { codec: pair[0].codec, codedWidth: w, codedHeight: h, hardwareAcceleration: acceleration, optimizeForLatency: true };
  const base = { round: r.round, run: index, arm: r.arm, width: w, height: h };
  let d;
  try {
    d = decoder(config, mutate === "fixed" ? 20 : mutate === "pixels" ? (4 * w * h) / 1e6 : 0);
  } catch (e) {
    return [{ ...base, error: failure(e) }];
  }
  const rows = [];
  const tools = pair.map((u) => uses(u, xxh, mutate));
  for (let k = -1; k < DECODES_A_RUN; k++) {
    const { frame: f, use } = k < 0 ? { frame: 0, use: null } : decodeOf(k);
    const u = pair[f];
    const row = { ...base, k, frame: f, bytes: u.bytes, first: k < 0 };
    const got = await d.decode(u.data, k);
    if (got.error) {
      rows.push({ ...row, error: got.error, state: d.vd.state });
      break;
    }
    row.output = got.ms;
    row.format = got.frame.format;
    if (use) {
      row.use = use;
      const buf = tools[f].prepare(got.frame, use);
      const t = performance.now();
      try {
        const extra = await tools[f][use](got.frame, buf);
        row.useMs = performance.now() - t;
        if (extra.error) Object.assign(row, { useError: extra.error, useMs: undefined });
        if (use === "native" && extra.layout) row.exact = tools[f].check(got.frame, buf, extra.layout);
      } catch (e) {
        row.useError = failure(e);
      }
    }
    got.frame.close();
    rows.push(row);
  }
  if (d.vd.state !== "closed") d.vd.close();
  return rows;
}

async function main() {
  const file = await (await fetch("/lab/devices/hw-cost-units.json")).json();
  const sizes = [...new Set(file.units.map((u) => `${u.width}x${u.height}`))];
  const units = file.units.map((u) => {
    const data = Uint8Array.from(atob(u.unit), (c) => c.charCodeAt(0));
    return { ...u, unit: undefined, data, size: sizes.indexOf(`${u.width}x${u.height}`), codec: codecString(sequence(data)) };
  });
  const arms = (q.get("arms") ?? ARMS.join(",")).split(",");
  const h = await hasher();
  const xxh = { hash: (bytes) => h.init().update(bytes).digest() };
  const head = { run: "hwcost", userAgent: navigator.userAgent, rounds: ROUNDS, arms, aom: file.aom,
    units: units.map(({ data, ...u }) => u), support: {} };
  for (const u of units.filter((x) => x.frame === 0)) {
    for (const arm of arms) {
      const config = { codec: u.codec, codedWidth: u.width, codedHeight: u.height, hardwareAcceleration: arm.split("~")[0] };
      head.support[`${u.width}x${u.height} ${arm}`] = await VideoDecoder.isConfigSupported(config)
        .then((s) => s.supported, (e) => failure(e));
    }
  }
  await post([{ ...head, kind: "start" }]);
  await warm(units, arms);
  const runs = schedule(ROUNDS, sizes.length, arms);
  const rows = [];
  for (let i = 0; i < runs.length; i++) {
    const r = runs[i];
    document.querySelector("#status").textContent = `run ${i + 1}/${runs.length}: round ${r.round}, ${sizes[r.size]}, ${r.arm}`;
    const got = await run(r, i, units, xxh);
    rows.push(...got);
    if (i === runs.length - 1 || runs[i + 1].round !== r.round) await post([{ run: "hwcost", kind: "round", round: r.round, rows: rows.filter((x) => x.round === r.round) }]);
  }
  const summary = summarize(rows.filter((r) => !r.error));
  const report = { ...head, kind: "summary", summary, paired: paired(rows.filter((r) => !r.error), arms), formats: formats(rows),
    errors: rows.filter((r) => r.error).map(({ arm, width, height, error }) => ({ arm, width, height, error })),
    exact: Object.fromEntries(arms.map((arm) => {
      const judged = rows.filter((r) => r.arm === arm && typeof r.exact === "boolean");
      return [arm, { checked: judged.length, failed: judged.filter((r) => !r.exact).length }];
    })) };
  await post([report]);
  for (const arm of Object.keys(summary)) {
    for (const [part, s] of Object.entries(summary[arm])) {
      const i = s.interval, r = (x) => x.map((v) => v.toFixed(2)).join("–");
      if (s.fit) say(`${arm} ${part}: a ${s.fit.a.toFixed(2)} ms, b ${s.fit.b.toFixed(2)} ms/MP, r² ${s.fit.r2.toFixed(3)}${i ? `; rounds a ${r(i.a)}, b ${r(i.b)}` : ""}`);
    }
  }
  for (const [arm, e] of Object.entries(report.exact)) say(`${arm}: exact ${e.checked - e.failed}/${e.checked}`);
  for (const [arm, f] of Object.entries(report.formats)) say(`${arm}: formats ${JSON.stringify(f)}`);
  say(`errors ${report.errors.length}`);
  document.querySelector("#status").textContent = "done";
  document.body.dataset.done = "1";
}

main().catch((e) => { say(`failed: ${e.message}`); post([{ run: "hwcost", kind: "error", error: failure(e) }]); document.body.dataset.done = "1"; });
