// The clip probe's page: each clip and form in rounds of A B B A runs, every frame judged, the rows posted to hwclip.py.
const q = new URLSearchParams(location.search);
const ROUNDS = Number(q.get("rounds") ?? 8);
const LOOPS = 3;
const RUN_MS = 120000;
const MUTATE = q.get("mutate");
// ?readback=rgba reads every frame as RGBA: the control that the RGB path reads R = Y before a hardware RGB frame counts.
const RGBA = q.get("readback") === "rgba";
// The dry run may stand another acceleration in for the hardware arm, to exercise the judging; the rows name it.
const HARDWARE = q.get("hardware") ?? "prefer-hardware";
const ORDER = [HARDWARE, "prefer-software", "prefer-software", HARDWARE];

const say = (text) => { document.getElementById("say").textContent = text; };
const post = (kind, body) => fetch(`/hwclip/${kind}`, { method: "POST", body: JSON.stringify({ kind, ...body }) });
const bytes = async (path) => new Uint8Array(await (await fetch(path)).arrayBuffer());

/** n, then n little-endian u32 lengths, then the units: hwclip.py's packing. */
function unpack(b) {
  const v = new DataView(b.buffer);
  const n = v.getUint32(0, true);
  let at = 4 + 4 * n;
  return Array.from({ length: n }, (_, i) => { const len = v.getUint32(4 + 4 * i, true); at += len; return b.slice(at - len, at).buffer; });
}

function run(clip, acceleration) {
  return new Promise((resolve) => {
    const w = new Worker("/lab/devices/hwclip-worker.js", { type: "module" });
    const t = setTimeout(() => (w.terminate(), resolve({ row: { acceleration, error: { name: "hung", message: `no answer in ${RUN_MS} ms` } }, frames: [] })), RUN_MS);
    w.onmessage = ({ data }) => (clearTimeout(t), w.terminate(), resolve(data));
    w.onerror = (e) => (clearTimeout(t), w.terminate(), resolve({ row: { acceleration, error: { name: "worker error", message: e.message } }, frames: [] }));
    w.postMessage({ clip, acceleration, loops: LOOPS, rgba: RGBA });
  });
}

/** R as a conversion that takes full range for limited range gives it: (Y - 16) x 255 / 219, clamped, within its rounding. */
const expanded = (r, y) => Math.abs(r - Math.min(255, Math.max(0, ((y - 16) * 255) / 219))) < 0.6;

/**
 * `got` against `want`, sample by sample; ?mutate=plane flips one sample of `got` first, so every judged frame must read off.
 * A frame off by exactly the limited-range expansion everywhere says so.
 */
function judge(got, want) {
  const g = MUTATE === "plane" ? got.slice() : got;
  if (MUTATE === "plane") g[1] ^= 1;
  let differing = 0, maxDiff = 0, expansion = g.length === want.length;
  for (let k = 0; k < want.length; k++) {
    const e = Math.abs(g[k] - want[k]);
    if (e) { differing++; maxDiff = Math.max(maxDiff, e); }
    if (!expanded(g[k], want[k])) expansion = false;
  }
  const exact = differing === 0 && g.length === want.length;
  return { exact, differing, maxDiff, limitedRange: !exact && expansion };
}

/**
 * One round's four runs judged. L: each frame's luma against the source. V: against the luma of the round's first
 * software run (itself the reference, not judged), only where its chroma is all 128 (R = Y holds only there);
 * ?mutate=chroma reads every chroma off by one.
 */
function judgeRound(form, runs, source, n) {
  const chroma = (f) => (MUTATE === "chroma" && Number.isInteger(f?.chroma) ? f.chroma + 1 : f?.chroma);
  const reference = runs[1];
  return runs.map(({ row, frames }, k) => {
    if (form === "V") row.referenceArm = reference.row.acceleration;
    // A run that stopped early, or never answered, misses the frames it did not return.
    const all = Array.from({ length: n }, (_, i) => frames[i] ?? { i, missing: true });
    row.frames = all.map(({ luma, ...f }) => {
      const out = { ...f, chroma: chroma(f) };
      if (!luma || (form === "V" && runs[k] === reference)) return out;
      if (form === "L") return { ...out, judged: true, ...judge(luma, source[f.i]) };
      const ref = reference.frames[f.i];
      if (!ref?.luma || chroma(ref) !== 0) return { ...out, judged: false, referenceChroma: ref?.luma ? chroma(ref) : "missing" };
      return { ...out, judged: true, ...judge(luma, ref.luma) };
    });
    return row;
  });
}

// ?cell=copies: protocol A's cell C, the neighbour drawn as `copy` and as `frame`, and `software` (today's path: prefer-software drawn as
// copy) beside them (docs/design/us-element.md §5.1). The host opens a
// fresh browser a run and names the run in the query: clip, form, pass, round, run, draw and seq, its place in the cell's order.
const CELL = q.get("cell");
const SECONDS = Number(q.get("seconds") ?? 90);

/** One run in a worker; `ended` is awaited before the worker goes, so the host reads its thread's CPU while it lives. */
function work(message, ended) {
  return new Promise((resolve) => {
    const w = new Worker("/lab/devices/hwclip-worker.js", { type: "module" });
    const ms = RUN_MS + 1000 * (message.seconds ?? 0);
    let settled = false;
    const done = (data) => settled || ((settled = true), ended().finally(() => (w.terminate(), resolve(data))));
    const t = setTimeout(() => done({ row: { error: { name: "hung", message: `no answer in ${ms} ms` } }, frames: [] }), ms);
    w.onmessage = ({ data }) => (clearTimeout(t), done(data));
    w.onerror = (e) => (clearTimeout(t), done({ row: { error: { name: "worker error", message: e.message } }, frames: [] }));
    w.postMessage({ cell: "copies", mutate: MUTATE, ...message });
  });
}

/** Cell C's one run: the check pass on L (every frame read back and judged) or a cine on V, its marks around it. */
async function copies(clips) {
  const c = clips.find((x) => x.name === q.get("clip"));
  const [form, pass, draw] = [q.get("form"), q.get("pass"), q.get("draw")];
  const at = { clip: c.name, form, round: Number(q.get("round")), run: Number(q.get("run")), seq: Number(q.get("seq")), draw, pass };
  if (at.run === 0) await post("round", { clip: c.name, form, round: at.round, wall: Date.now() });
  say(`${c.name} ${form} ${pass} round ${at.round + 1} run ${at.run + 1} ${draw}`);
  const units = unpack(await bytes(`/hwclip/units/${c.name}/${form}`));
  const clip = { name: c.name, width: c.width, height: c.height, g: c.g[form], periodUs: 1e6 / c.rate, units };
  await post("mark", { ...at, at: "start" });
  const [acceleration, painted] = draw === "software" ? ["prefer-software", "copy"] : [HARDWARE, draw];
  const { row, frames } = await work({ clip, acceleration, form: painted, pass, seconds: SECONDS }, () => post("mark", { ...at, at: "end" }));
  await post("mark", { ...at, at: "after" });
  if (pass === "check") {
    const size = c.width * c.height;
    const all = await bytes(`/hwclip/source/${c.name}`);
    row.frames = Array.from({ length: c.frames }, (_, i) => frames[i] ?? { i, missing: true })
      .map(({ luma, ...f }) => (luma ? { ...f, judged: true, ...judge(luma, all.subarray(f.i * size, (f.i + 1) * size)) } : f));
  }
  await post("run", { ...row, ...at });
}

async function main() {
  const clips = await (await fetch("/hwclip/clips.json")).json();
  const ua = navigator.userAgentData;
  const high = ua ? await ua.getHighEntropyValues(["model", "platformVersion", "fullVersionList"]).catch(() => null) : null;
  await post("env", { userAgent: navigator.userAgent, uaData: high, cores: navigator.hardwareConcurrency, mutate: MUTATE,
    hardwareArm: HARDWARE, readback: RGBA ? "RGBA" : "own", rounds: ROUNDS, loops: LOOPS, cell: CELL ?? "decode", seconds: SECONDS });
  if (CELL === "copies") return copies(clips).then(() => post("end", { wall: Date.now() })).then(() => say("done: the rows are on the host"));
  for (const c of clips) {
    const all = c.forms.includes("L") ? await bytes(`/hwclip/source/${c.name}`) : null;
    const size = c.width * c.height;
    const source = all && Array.from({ length: c.frames }, (_, i) => all.subarray(i * size, (i + 1) * size));
    for (const form of c.forms) {
      const units = unpack(await bytes(`/hwclip/units/${c.name}/${form}`));
      const clip = { name: c.name, width: c.width, height: c.height, g: c.g[form], periodUs: 1e6 / c.rate, units };
      for (let r = 0; r < ROUNDS; r++) {
        await post("round", { clip: c.name, form, round: r, wall: Date.now() });
        const runs = [];
        for (const [k, acceleration] of ORDER.entries()) {
          say(`${c.name} ${form} round ${r + 1}/${ROUNDS} run ${k + 1}/4 ${acceleration}`);
          runs.push(await run({ ...clip, units: clip.units.map((u) => u.slice(0)) }, acceleration));
        }
        const rows = judgeRound(form, runs, source, c.frames);
        for (const [k, row] of rows.entries()) await post("run", { clip: c.name, form, round: r, run: k, ...row });
      }
    }
  }
  await post("end", { wall: Date.now() });
  say("done: the rows are on the host");
}

main().catch((e) => post("end", { error: { name: e.name, message: e.message } }).finally(() => say(`stopped: ${e.message}`)));
