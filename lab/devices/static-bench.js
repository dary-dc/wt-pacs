/** Cell 1 from static HTTPS: both series fetched whole, then every arm decoded from memory. lab/devices/README.md §Cell 1 from static HTTPS */
import { decodeHeld, decodersFor } from "./held.js";
import { BENCH } from "./round.mjs";
import { readBundle } from "./sbnd.js";
import { WARMUP, reading, staticArms, together } from "./static-bench-plan.mjs";

const q = new URLSearchParams(location.search);
const $ = (s) => document.querySelector(s);
const say = (text) => ($("#status").textContent = text);
const result = { device: null, bundles: {}, warmup: [], rows: [], reading: null, failure: null };

/** The model, never a serial; the browser's versions; the cores and memory the page is told of. */
async function device() {
  const high = await navigator.userAgentData?.getHighEntropyValues(["model", "platformVersion", "fullVersionList"]).catch(() => null);
  return {
    userAgent: navigator.userAgent,
    model: high?.model ?? null,
    platformVersion: high?.platformVersion ?? null,
    browsers: high?.fullVersionList ?? null,
    hardwareConcurrency: navigator.hardwareConcurrency ?? null,
    deviceMemory: navigator.deviceMemory ?? null,
  };
}

async function bundle(codec) {
  const name = `${BENCH.series[codec]}.sbnd`;
  const t0 = performance.now();
  const res = await fetch(new URL(name, new URL(q.get("bundles") ?? "bundles/", location.href)));
  if (!res.ok) throw new Error(`${name}: HTTP ${res.status}`);
  const { meta, frames } = readBundle(await res.arrayBuffer());
  const count = Math.min(Number(q.get("frames") ?? BENCH.frames), meta.frameCount);
  result.bundles[codec] = { name, frames: count, groupLength: meta.lossy?.g ?? 1, bytes: frames.slice(0, count).reduce((n, f) => n + f.length, 0), fetchMs: performance.now() - t0 };
  return { meta, frames: frames.slice(0, count) };
}

/** A fresh copy of each frame, handed over to the decoders; `?mutate=1` flips a byte in the middle of each. */
function held(frames) {
  return new Map(frames.map((f, i) => {
    const copy = new Uint8Array(f);
    if (q.get("mutate") === "1") copy[copy.length >> 1] ^= 0xff;
    return [i, copy];
  }));
}

/** Every set's decoders started and its frames copied before any set's clock, so a split arm's sets decode together. */
async function arm(a, series) {
  const failed = (s, e) => ({ codec: s.codec, decoders: s.decoders, failure: String(e?.message ?? e) });
  const started = await Promise.allSettled(a.sets.map((s) => decodersFor(series[s.codec].meta, s.decoders)));
  const coded = a.sets.map((s) => held(series[s.codec].frames));
  const results = await Promise.all(a.sets.map(async (s, k) => {
    if (started[k].status === "rejected") return failed(s, started[k].reason);
    try {
      return { ...(await decodeHeld(started[k].value, series[s.codec].meta, coded[k])), codec: s.codec };
    } catch (e) {
      return failed(s, e);
    }
  }));
  return { arm: a.arm, ...(a.rep !== undefined && { rep: a.rep }), ...(a.drift && { drift: true }), at: performance.timeOrigin + performance.now(), results };
}

const line = (r) => {
  const both = r.results.length > 1 && r.results.every((x) => !x.failure) ? together(r) : null;
  const time = (x) => (both ? `${both[x.codec].ms?.toFixed(1) ?? "-"} ms over ${both[x.codec].frames} frames together` : `${x.effectiveMs.toFixed(1)} ms`);
  return `${r.arm.padEnd(8)} ${r.results.map((x) => `${x.codec} ${x.failure ? `FAILED ${x.failure}` : time(x)}`).join(", ")}`;
};

async function run() {
  $("#start").disabled = true;
  try {
    if (!globalThis.crossOriginIsolated) throw new Error("not cross-origin isolated: the host must send COOP same-origin and COEP require-corp");
    result.device = await device();
    say("fetching both series…");
    const series = { htj2k: await bundle("htj2k"), view: await bundle("view") };
    say("warming up…");
    for (const a of WARMUP) result.warmup.push(await arm(a, series));
    const arms = staticArms(Number(q.get("reps") ?? 3));
    for (const [k, a] of arms.entries()) {
      say(`arm ${k + 1} of ${arms.length}: ${a.arm}`);
      const r = await arm(a, series);
      result.rows.push(r);
      console.log(`static-bench ${JSON.stringify(r)}`);
      $("#reading").textContent += `${line(r)}\n`;
      $("#save").disabled = false;
    }
    result.reading = reading(result.rows);
    console.log(`static-bench-reading ${JSON.stringify(result.reading)}`);
    $("#reading").textContent += `\n${JSON.stringify(result.reading, null, 1)}\n`;
    say(`done: ${result.rows.length} arms, ${result.reading.failed} failed. Save the results.`);
  } catch (e) {
    result.failure = String(e?.message ?? e);
    say(`stopped: ${result.failure}`);
  }
  $("#save").disabled = false;
  globalThis.staticBench = result;
}

$("#start").onclick = run;
$("#save").onclick = () => {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify(result)], { type: "application/json" }));
  a.download = `static-bench-${Date.now()}.json`;
  a.click();
};
if (q.get("run") === "1") run();
