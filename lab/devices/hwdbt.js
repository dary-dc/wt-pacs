// The DBT view through the phone's hardware decoder against software: a slice's latency, the fill's rate, and the depth
// our window and level keep from a half-float draw. docs/decode/hardware.md §23
import { codecString, sequence } from "/client/decode/av1-payload.js";
import { hasher } from "/client/decode/xxh3.js";
import { windowTable } from "/client/paint/voi.js";
import { ARMS, INSTANCES, against, distinct, order, paired, summarize } from "./hwdbt.mjs";

const q = new URLSearchParams(location.search);
const ROUNDS = Number(q.get("rounds") ?? 8);
const OUTPUT_MS = 20000;
const say = (line) => { document.querySelector("#log").textContent += `${line}\n`; };
const failure = (e) => ({ name: e?.name ?? typeof e, message: e?.message ?? String(e) });
const hold = (ms) => { if (!ms) return; const end = performance.now() + ms; while (performance.now() < end); };

async function post(rows) {
  const r = await fetch("/collect", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(rows) });
  if (!r.ok) say(`post: ${r.status}`);
}

/** One decoder; `onFrame` gets each output with its time, after a mutant's hold. */
function decoder(config, holdMs, onFrame, onError) {
  const vd = new VideoDecoder({ output: (f) => { hold(holdMs); onFrame(f, performance.now()); }, error: onError });
  vd.configure(config);
  return vd;
}

const chunk = (slice, k) => new EncodedVideoChunk({ type: slice.key ? "key" : "delta", timestamp: k, data: slice.data });

const gl = new OffscreenCanvas(1, 1).getContext("webgl2");
gl?.getExtension("EXT_color_buffer_float");
const surfaces = new Map();
const pixel = new Float32Array(4);

/** One mutable RGBA16F texture object a size, made outside any timed draw; texImage2D re-specifies it (§22.1 step 10c). */
function surface(w, h) {
  const key = `${w}x${h}`;
  if (!surfaces.has(key)) {
    const tex = gl.createTexture(), fb = gl.createFramebuffer();
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
    surfaces.set(key, { tex, fb });
  }
  return surfaces.get(key);
}

/** The frame into its half-float texture, then one pixel read so the time ends when the copy has. */
function draw(frame) {
  const { tex, fb } = surface(frame.displayWidth, frame.displayHeight);
  gl.bindTexture(gl.TEXTURE_2D, tex);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT, frame);
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
  gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.FLOAT, pixel);
  const e = gl.getError();
  return e ? `0x${e.toString(16)}` : null;
}

// Our window and level read from the half-float texture: R × 1023 rounded is the stored code, looked up in the
// painter's own table (client/paint/voi.js), as client/paint/paint-worker.js does from an integer texture.
const WINDOW = `#version 300 es
precision highp float;
precision highp int;
precision highp usampler2D;
uniform sampler2D samples;
uniform usampler2D table;
uniform float nudge;
out vec4 frag;
void main() {
  int s = clamp(int(floor(texelFetch(samples, ivec2(gl_FragCoord.xy), 0).r * 1023.0 + 0.5)), 0, 1023);
  frag = vec4(vec3(float(texelFetch(table, ivec2(s & 255, s >> 8), 0).r) / 255.0 + nudge), 1.0);
}`;
const VERT = `#version 300 es
void main() {
  vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
  gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
}`;
let windowProgram;

function program() {
  if (windowProgram) return windowProgram;
  const p = gl.createProgram();
  for (const [type, src] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, WINDOW]]) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    gl.attachShader(p, s);
  }
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  windowProgram = p;
  return p;
}

/** The painter's table for one window, its 1 024 codes as a 256 × 4 R8UI texture. */
function tableTexture(center, width) {
  const table = windowTable({ bits: 10, components: 1 }, { voi: { center, width } }).subarray(0, 1024);
  const t = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, t);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8UI, 256, 4, 0, gl.RED_INTEGER, gl.UNSIGNED_BYTE, table);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
  return { t, table };
}

/** The windowed greys of the texture drawn last at this size, read back as bytes. */
function windowed(w, h, win, nudge) {
  const p = program();
  const out = gl.createTexture(), fb = gl.createFramebuffer();
  gl.bindTexture(gl.TEXTURE_2D, out);
  gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, w, h);
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, out, 0);
  gl.useProgram(p);
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_2D, surface(w, h).tex);
  gl.activeTexture(gl.TEXTURE1);
  gl.bindTexture(gl.TEXTURE_2D, win.t);
  gl.uniform1i(gl.getUniformLocation(p, "samples"), 0);
  gl.uniform1i(gl.getUniformLocation(p, "table"), 1);
  gl.uniform1f(gl.getUniformLocation(p, "nudge"), nudge);
  gl.viewport(0, 0, w, h);
  gl.drawArrays(gl.TRIANGLES, 0, 3);
  const rgba = new Uint8Array(w * h * 4);
  gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, rgba);
  gl.activeTexture(gl.TEXTURE0);
  gl.deleteFramebuffer(fb);
  gl.deleteTexture(out);
  const grey = new Uint8Array(w * h);
  for (let i = 0; i < grey.length; i++) grey[i] = rgba[4 * i];
  return grey;
}

/**
 * The depth read of one drawn slice, after its timed draw: the texture's levels against the exact slice and the view's
 * luma, and the greys our window shows from it against the exact slice's, in a wide and a narrow window.
 */
function depthRead(u, nudge) {
  const { width: w, height: h } = u;
  gl.bindFramebuffer(gl.FRAMEBUFFER, surface(w, h).fb);
  const level = new Float32Array(w * h), band = 256, rgba = new Float32Array(w * band * 4);
  for (let y = 0; y < h; y += band) {
    const rows = Math.min(band, h - y);
    gl.readPixels(0, y, w, rows, gl.RGBA, gl.FLOAT, rgba);
    for (let i = 0; i < w * rows; i++) level[y * w + i] = rgba[4 * i] * 1023;
  }
  const e = gl.getError();
  if (e) return { error: `0x${e.toString(16)}` };
  const read = { levels: distinct(level), vsExact: against(level, u.exact), vsView: against(level, u.view), windows: {} };
  for (const [name, win] of Object.entries(u.windows)) {
    const grey = windowed(w, h, win, nudge);
    const want = Uint8Array.from(u.exact, (s) => win.table[s]);
    read.windows[name] = { center: win.center, width: win.width, greys: distinct(grey), exactGreys: distinct(want), vsExact: against(grey, want) };
  }
  return read;
}

/**
 * A latency run: one decoder, one slice in flight, each output timed (`own`), then its draw timed; the depth slice read
 * after. A slice's `output` is what showing it alone costs: its group's `own` from the key frame through it, the units
 * sent one at a time as client/decode/av1-webcodecs.js sends them.
 */
async function latency(u, config, holdMs, mutate, xxh) {
  const rows = [];
  let resolve, chain = 0;
  const vd = decoder(config, holdMs, (f, at) => resolve({ f, at }), (e) => resolve({ error: failure(e) }));
  for (let k = 0; k < u.slices.length; k++) {
    const got = await new Promise((r) => {
      resolve = r;
      const timer = setTimeout(() => r({ error: { name: "timeout", message: `no output in ${OUTPUT_MS} ms` } }), OUTPUT_MS);
      const t0 = performance.now();
      const done = r;
      resolve = (v) => { clearTimeout(timer); done({ ...v, ms: v.at - t0 }); };
      vd.decode(chunk(u.slices[k], k));
    });
    const row = { slice: k, first: k === 0 };
    if (got.error) { rows.push({ ...row, error: got.error, state: vd.state }); break; }
    chain = (u.slices[k].key ? 0 : chain) + got.ms;
    Object.assign(row, { own: got.ms, output: mutate === "nochain" ? got.ms : chain, format: got.f.format });
    const t = performance.now();
    const drawError = draw(got.f);
    if (drawError) row.drawError = drawError; else row.draw = performance.now() - t;
    if (k === u.depth.slice && !drawError) row.depth = depthRead(u, mutate === "grey" ? 1 / 255 : 0);
    if (got.f.format === "I420P10") row.exact = await sameLuma(got.f, u.slices[k].luma, xxh);
    got.f.close();
    rows.push(row);
  }
  if (vd.state !== "closed") vd.close();
  return rows;
}

/** The software frame's luma against dav1d's digest: is the frame the one coded? */
async function sameLuma(frame, digest, xxh) {
  const buf = new Uint8Array(frame.allocationSize());
  const [{ offset, stride }] = await frame.copyTo(buf);
  const row = frame.codedWidth * 2, luma = new Uint8Array(row * frame.codedHeight);
  for (let y = 0; y < frame.codedHeight; y++) luma.set(buf.subarray(offset + y * stride, offset + y * stride + row), y * row);
  return xxh.hash(luma) === digest;
}

/** A fill run: every slice queued at once over `n` decoders, a group to each in turn; frames a second from the first decode() to the last output. */
async function fill(u, config, holdMs, n) {
  const formats = {};
  let left = u.slices.length, last = 0, error = null;
  let finish;
  const done = new Promise((r) => { finish = r; });
  const onFrame = (f, at) => { formats[f.format] = (formats[f.format] ?? 0) + 1; f.close(); last = at; if (--left === 0) finish(); };
  const onError = (e) => { error = failure(e); finish(); };
  const decoders = [];
  try {
    for (let i = 0; i < n; i++) decoders.push(decoder(config, holdMs, onFrame, onError));
  } catch (e) {
    return { error: failure(e) };
  }
  const timer = setTimeout(() => { error ??= { name: "timeout", message: `${left} slices left` }; finish(); }, OUTPUT_MS * 3);
  const t0 = performance.now();
  u.slices.forEach((s, k) => decoders[Math.floor(k / u.g) % n].decode(chunk(s, k)));
  await done;
  clearTimeout(timer);
  for (const d of decoders) if (d.state !== "closed") d.close();
  const ms = last - t0;
  return error ? { error, decoded: u.slices.length - left, formats } : { ms, fps: (1000 * u.slices.length) / ms, formats };
}

/** The energy cell's DBT arm (§24): a slice decoded and drawn every 1/rate s on one decoder for `seconds`; a slice not out when the next is due is late. */
async function paced(u, config, rate, seconds) {
  const got = { decoded: 0, late: 0, formats: {} };
  let fed = 0, error = null, vd;
  try {
    vd = decoder(config, 0, (f) => { draw(f); got.formats[f.format] = (got.formats[f.format] ?? 0) + 1; f.close(); got.decoded++; },
      (e) => { error = failure(e); });
  } catch (e) {
    return { ...got, fed, seconds: 0, error: failure(e) };
  }
  const t0 = performance.now();
  for (let k = 0; k < rate * seconds && !error; k++) {
    await new Promise((r) => setTimeout(r, Math.max(0, t0 + (1000 * k) / rate - performance.now())));
    if (got.decoded < fed) got.late++;
    try {
      vd.decode(chunk(u.slices[k % u.slices.length], k));
    } catch (e) {
      error ??= failure(e);
      break;
    }
    fed++;
  }
  if (vd.state === "configured") await vd.flush().catch((e) => { error ??= failure(e); });
  if (vd.state !== "closed") vd.close();
  return { ...got, fed, seconds: (performance.now() - t0) / 1000, ...(error && { error }) };
}

async function pacedMain(units) {
  const u = units[Number(q.get("size") ?? 0)], arm = q.get("arm"), rate = Number(q.get("pace")), seconds = Number(q.get("seconds"));
  await warm([u], [arm]);
  document.querySelector("#status").textContent = `paced: ${u.name}, ${arm}, ${rate} slices a second for ${seconds} s`;
  const config = { codec: u.codec, codedWidth: u.width, codedHeight: u.height, hardwareAcceleration: arm, optimizeForLatency: true };
  const row = { run: "hwdbt", kind: "paced", userAgent: navigator.userAgent, name: u.name, arm, rate, startEpochMs: Date.now(), ...(await paced(u, config, rate, seconds)) };
  await post([{ ...row, endEpochMs: Date.now() }]);
  say(`paced ${arm} ${u.name}: ${row.decoded} of ${row.fed} decoded, ${row.late} late, formats ${JSON.stringify(row.formats)}${row.error ? `, ${row.error.message}` : ""}`);
  document.querySelector("#status").textContent = "done";
  document.body.dataset.done = "1";
}

async function load() {
  const index = await (await fetch("/lab/devices/hw-dbt-units.json")).json();
  const blob = new Uint8Array(await (await fetch("/lab/devices/hw-dbt-units.bin")).arrayBuffer());
  const samples = (at, n) => new Uint16Array(blob.buffer.slice(at, at + 2 * n));
  return index.sizes.map((s) => {
    const slices = s.slices.map((x) => ({ ...x, data: blob.slice(x.offset, x.offset + x.bytes) }));
    const exact = samples(s.depth.exact, s.width * s.height);
    const tissue = exact.filter((v) => v > 0).sort(), mid = tissue[tissue.length >> 1];
    const windows = { wide: { center: 512, width: 1024 }, narrow: { center: mid, width: 64 } };
    for (const w of Object.values(windows)) Object.assign(w, tableTexture(w.center, w.width));
    return { ...s, slices, exact, view: samples(s.depth.view, s.width * s.height), windows,
      codec: codecString(sequence(slices[0].data)) };
  });
}

/** Before any timed run: each size's texture made and drawn once from each arm, so no timed draw is its first. */
async function warm(units, arms) {
  for (const u of units) {
    for (const arm of new Set(arms.map((a) => a.split("~")[0]))) {
      const got = await new Promise((resolve) => {
        try {
          const vd = decoder({ codec: u.codec, codedWidth: u.width, codedHeight: u.height, hardwareAcceleration: arm, optimizeForLatency: true },
            0, (f) => { draw(f); f.close(); vd.close(); resolve(true); }, () => resolve(false));
          vd.decode(chunk(u.slices[0], 0));
          setTimeout(() => resolve(false), OUTPUT_MS);
        } catch {
          resolve(false);
        }
      });
      say(`warm ${u.name} ${arm}: ${got ? "drawn" : "refused"}`);
    }
  }
}

async function main() {
  if (!gl) throw new Error("no webgl2 context");
  const groups = (q.get("g") ?? "1,8").split(",").map(Number);
  const units = (await load()).filter((u) => groups.includes(u.g));
  if (q.has("pace")) return pacedMain(units);
  const arms = (q.get("arms") ?? ARMS.join(",")).split(",");
  const h = await hasher();
  const xxh = { hash: (bytes) => h.init().update(bytes).digest() };
  const head = { run: "hwdbt", userAgent: navigator.userAgent, rounds: ROUNDS, arms, support: {},
    units: units.map((u) => ({ name: u.name, width: u.width, height: u.height, g: u.g, codec: u.codec, slices: u.slices.length,
      bytes: u.slices.reduce((s, x) => s + x.bytes, 0), depth: u.depth.slice, windows: Object.fromEntries(Object.entries(u.windows).map(([k, w]) => [k, [w.center, w.width]])) })) };
  for (const u of units) for (const arm of arms) {
    const config = { codec: u.codec, codedWidth: u.width, codedHeight: u.height, hardwareAcceleration: arm.split("~")[0] };
    head.support[`${u.name} ${arm}`] = await VideoDecoder.isConfigSupported(config).then((s) => s.supported, (e) => failure(e));
  }
  await post([{ ...head, kind: "start" }]);
  await warm(units, arms);
  const runs = order(ROUNDS, units.length, arms);
  const rows = [];
  for (let i = 0; i < runs.length; i++) {
    const r = runs[i], u = units[r.size];
    // An arm named "ACCELERATION~MUTANT" is that acceleration with a mutant in it, interleaved with the arm it mutates.
    const [acceleration, mutate] = r.arm.split("~");
    const config = { codec: u.codec, codedWidth: u.width, codedHeight: u.height, hardwareAcceleration: acceleration, optimizeForLatency: true };
    const holdMs = mutate === "fixed" ? 20 : 0;
    document.querySelector("#status").textContent = `run ${i + 1}/${runs.length}: round ${r.round}, ${u.name}, ${r.kind}, ${r.arm}`;
    const base = { round: r.round, run: i, arm: r.arm, size: r.size, name: u.name, kind: r.kind, startEpochMs: Date.now() };
    let got;
    try {
      got = r.kind === "latency" ? await latency(u, config, holdMs, mutate, xxh) : [await fill(u, config, holdMs, INSTANCES[r.kind])];
    } catch (e) {
      got = [{ error: failure(e) }];
    }
    const endEpochMs = Date.now();
    rows.push(...got.map((x) => ({ ...base, endEpochMs, ...x })));
    if (i === runs.length - 1 || runs[i + 1].round !== r.round) {
      await post([{ run: "hwdbt", kind: "round", round: r.round, rows: rows.filter((x) => x.round === r.round) }]);
    }
  }
  const ok = rows.filter((r) => !r.error);
  const report = { ...head, kind: "summary", summary: summarize(ok), paired: paired(ok, arms),
    depth: ok.filter((r) => r.depth).map(({ round, arm, size, format, depth }) => ({ round, arm, size, format, ...depth })),
    formats: Object.fromEntries(arms.map((arm) => [arm, ok.filter((r) => r.arm === arm).reduce((m, r) => {
      for (const [f, n] of Object.entries(r.formats ?? (r.format ? { [r.format]: 1 } : {}))) m[f] = (m[f] ?? 0) + n;
      return m;
    }, {})])),
    exact: Object.fromEntries(arms.map((arm) => {
      const judged = ok.filter((r) => r.arm === arm && typeof r.exact === "boolean");
      return [arm, { checked: judged.length, failed: judged.filter((r) => !r.exact).length }];
    })),
    errors: rows.filter((r) => r.error).map(({ arm, name, kind, error }) => ({ arm, name, kind, error })) };
  await post([report]);
  const f = (s) => (s ? `${s.median.toFixed(1)} (${s.q1.toFixed(1)}–${s.q3.toFixed(1)}, n ${s.n})` : "—");
  for (const [arm, sizes] of Object.entries(report.summary)) {
    for (const [size, c] of Object.entries(sizes)) {
      say(`${arm} ${units[size].name}: output ${f(c.output)} ms, own ${f(c.own)} ms, draw ${f(c.draw)} ms, first ${f(c.first)} ms; fill1 ${f(c.fill1)} f/s, fill3 ${f(c.fill3)} f/s`);
    }
  }
  for (const d of report.depth) say(`depth ${d.arm} ${units[d.size].name} r${d.round}: levels ${d.levels}, narrow greys ${d.windows?.narrow?.greys}/${d.windows?.narrow?.exactGreys}`);
  for (const [arm, e] of Object.entries(report.exact)) say(`${arm}: exact ${e.checked - e.failed}/${e.checked}, formats ${JSON.stringify(report.formats[arm])}`);
  say(`errors ${report.errors.length}`);
  document.querySelector("#status").textContent = "done";
  document.body.dataset.done = "1";
}

main().catch((e) => { say(`failed: ${e.message}`); post([{ run: "hwdbt", kind: "error", error: failure(e) }]); document.body.dataset.done = "1"; });
