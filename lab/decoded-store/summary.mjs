// The decoded store's rows read by cache-options.md §8.6's rule: medians a cell, rounds kept by their A/A, wait (i) adjusted.
//   node lab/decoded-store/summary.mjs rows.jsonl
import { readFileSync } from "node:fs";

const BOUND = 0.1;
const median = (v) => {
  const s = v.filter((x) => Number.isFinite(x)).sort((a, b) => a - b);
  if (!s.length) return NaN;
  return s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2;
};

/** Decodes overlapping [start, end), the frame's own left out: `frames` as [k, decodeStart, decodeEnd, ...]. */
export function inFlight(frames, start, end, k) {
  return frames.filter(([i, s, e]) => s && i !== k && s < end && e > start).length;
}

/** The median decode of a frame of `key`'s kind that ran with no other decode, or NaN when the visit has none. */
export function loneDecode(frames, g, key) {
  return median(frames.filter(([i, s, e]) => s && (i % g === 0) === key && inFlight(frames, s, e, i) === 0).map(([, s, e]) => e - s));
}

/** Rule (i)'s wait: less the time queued before the decode and the decode's excess over the lone decode of its kind. */
export function adjusted(step, frames, g) {
  if (!step.stalled || !step.decodeStart) return { wait: step.total, judged: Boolean(step.stalled) };
  const lone = loneDecode(frames, g, step.to % g === 0);
  const flight = inFlight(frames, step.decodeStart, step.decodeEnd, step.to);
  if (!Number.isFinite(lone)) return { wait: NaN, judged: false, flight };
  return { wait: step.total - step.queue - Math.max(0, step.decode - lone), judged: true, flight, lone };
}

const stalled = (m) => m?.steps.filter((s) => s.stalled) ?? [];
const sum = (v) => v.reduce((a, b) => a + b, 0);

/** Every cell of one visit's row, by name. */
export function cells(r) {
  const all = [r.m1, [r.m2], [r.m3]].flat().filter(Boolean).flatMap((m) => m.frames).concat(r.walk ?? []);
  const out = { "m5 first": r.m5?.firstMs, "m5 fill": r.m5?.fillMs, "m4 first": r.m4?.firstMs, "m4 fill": r.m4?.fillMs };
  for (const m of r.m1 ?? []) {
    const s = m.steps[0], a = adjusted(s, all, r.g);
    out[`m1 ${s.to}`] = s.total;
    out[`m1 ${s.to} (i)`] = a.wait;
    out[`m1 ${s.to} in flight`] = a.flight ?? 0;
  }
  out["m2 stalled"] = sum(stalled(r.m2).map((s) => s.total));
  out["m2 worst (i)"] = Math.max(0, ...stalled(r.m2).map((s) => adjusted(s, all, r.g).wait).filter(Number.isFinite));
  out["m3 stalled"] = sum(stalled(r.m3).map((s) => s.total));
  Object.assign(out, { "m6 decodes": r.m6?.decodes, "m6 reads": r.m6?.storeReads, "m6 renderer s": r.m6?.cpu.renderer, "m6 gpu s": r.m6?.cpu.gpu,
    "m6 stalled": r.m6?.stalledMs, "m6 passes": r.m6?.passes, "rss m3 MiB": r.m3?.procs.renderer.rssMiB, "rss m6 MiB": r.m6?.procs.renderer.rssMiB });
  if (r.m2?.arm) out["m2 let go unwritten"] = r.m2.arm[1].letGoUnwritten - r.m2.arm[0].letGoUnwritten;
  if (r.arm1) Object.assign(out, { "let go unwritten": r.arm1.letGoUnwritten, "MB written": r.arm1.bytesWritten / 1e6, "writer busy": r.arm1.writerBusy });
  return out;
}

/** A round counts when its A/A is within the bound of C on every timed cell; pairs both under 50 ms count as within. */
export function holds(c, aa) {
  return ["m5 first", "m5 fill", "m4 first", "m4 fill", "m2 stalled", "m3 stalled"].concat(Object.keys(c).filter((k) => /^m1 \d+$/.test(k)))
    .every((k) => (c[k] < 50 && aa[k] < 50) || Math.abs(aa[k] - c[k]) <= BOUND * c[k]);
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const rows = readFileSync(process.argv[2], "utf8").trim().split("\n").map((l) => JSON.parse(l));
  for (const g of [...new Set(rows.map((r) => r.g))]) {
    const mine = rows.filter((r) => r.g === g);
    const rounds = [...new Set(mine.map((r) => r.round))];
    const kept = rounds.filter((k) => {
      const c = mine.find((r) => r.round === k && r.arm === "C" && !r.error), aa = mine.find((r) => r.round === k && r.arm === "AA" && !r.error);
      return c && aa && holds(cells(c), cells(aa));
    });
    const errors = mine.filter((r) => r.error).map((r) => `${r.round} ${r.arm}: ${r.error}`);
    console.log(`\nG = ${g}: rounds ${rounds.join(", ")}; kept by the A/A ${kept.join(", ") || "none"}${errors.length ? `; errors: ${errors.join("; ")}` : ""}`);
    const arms = [...new Set(mine.map((r) => r.arm))];
    const table = arms.map((a) => [a, mine.filter((r) => r.arm === a && !r.error).map(cells)]);
    const names = [...new Set(table.flatMap(([, cs]) => cs.flatMap(Object.keys)))];
    console.log(["cell (median, all rounds)", ...arms].join(" | "));
    for (const n of names) console.log([n, ...table.map(([, cs]) => { const m = median(cs.map((c) => c[n])); return Number.isFinite(m) ? (Math.abs(m) < 10 ? m.toFixed(2) : Math.round(m)) : "-"; })].join(" | "));
  }
}
