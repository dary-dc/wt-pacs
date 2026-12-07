// The DBT hardware view's order and arithmetic, apart from the browser so a test can hold them: docs/decode/hardware.md §23
import { quantile, schedule } from "./hwcost.mjs";

export const ARMS = ["prefer-hardware", "prefer-software"];
// latency: one slice in flight, each output timed, then drawn; fill1, fill3: every slice queued at once on 1 or 3 decoders.
export const KINDS = ["latency", "fill1", "fill3"];
export const INSTANCES = { fill1: 1, fill3: 3 };

/** Every run in order: each (unit set, kind) cell every round, A B B A, A alternating by round (hwcost.mjs's schedule). */
export function order(rounds, sizes, arms = ARMS) {
  return schedule(rounds, sizes * KINDS.length, arms)
    .map(({ round, size, arm }) => ({ round, arm, size: Math.floor(size / KINDS.length), kind: KINDS[size % KINDS.length] }));
}

const spread = (xs) => {
  const s = [...xs].sort((x, y) => x - y);
  return s.length ? { median: quantile(s, 0.5), q1: quantile(s, 0.25), q3: quantile(s, 0.75), n: s.length } : null;
};
const median = (xs) => spread(xs)?.median;

/** A latency run's one number a part: the median over its slices, its first decode apart. */
const runMedian = (rows, part) => median(rows.filter((r) => !r.first && r[part] >= 0).map((r) => r[part]));

/**
 * Per arm and size: latency (`output`, `own`, `draw`, `first`) over every slice of every run, and fill (frames a second)
 * over its runs. Rows are a latency run's slices ({ kind: "latency", first, output, own, draw }) or a fill run's ({ kind, fps }).
 */
export function summarize(rows) {
  const out = {};
  for (const r of rows) {
    const cell = ((out[r.arm] ??= {})[r.size] ??= { output: [], own: [], draw: [], first: [], fill1: [], fill3: [] });
    if (r.kind === "latency") {
      if (r.first) cell.first.push(r.output);
      else for (const part of ["output", "own", "draw"]) if (r[part] >= 0) cell[part].push(r[part]);
    } else if (r.fps > 0) cell[r.kind].push(r.fps);
  }
  for (const arm of Object.values(out)) for (const [size, c] of Object.entries(arm)) {
    arm[size] = Object.fromEntries(Object.entries(c).map(([k, v]) => [k, spread(v)]));
  }
  return out;
}

/**
 * Hardware minus software within each round, per size and quantity (each arm's two runs averaged), then the median and
 * range over rounds: the latency medians in ms, the fill in frames a second. `arms` names [mutated or hardware, base].
 */
export function paired(rows, arms = ARMS) {
  const runs = new Map();
  for (const r of rows) {
    const key = `${r.round}|${r.size}|${r.kind}|${r.arm}|${r.run}`;
    if (!runs.has(key)) runs.set(key, []);
    runs.get(key).push(r);
  }
  const per = new Map();
  for (const [key, rs] of runs) {
    const [round, size, kind, arm] = key.split("|");
    const values = kind === "latency" ? { output: runMedian(rs, "output"), own: runMedian(rs, "own"), draw: runMedian(rs, "draw") } : { [kind]: rs[0].fps };
    for (const [q, v] of Object.entries(values)) {
      if (!(v >= 0)) continue;
      const k = `${size}|${q}|${round}|${arm}`;
      if (!per.has(k)) per.set(k, []);
      per.get(k).push(v);
    }
  }
  const mean = (xs) => xs.reduce((s, x) => s + x, 0) / xs.length;
  const diffs = new Map();
  for (const [k, a] of per) {
    const [size, q, round, arm] = k.split("|");
    if (arm !== arms[0]) continue;
    const b = per.get(`${size}|${q}|${round}|${arms[1]}`);
    if (!b) continue;
    const id = `${size}|${q}`;
    if (!diffs.has(id)) diffs.set(id, []);
    diffs.get(id).push(mean(a) - mean(b));
  }
  return [...diffs].map(([id, d]) => {
    const [size, quantity] = id.split("|");
    return { size: Number(size), quantity, rounds: d.length, median: median(d), low: Math.min(...d), high: Math.max(...d) };
  });
}

/** Distinct values, and |Δ| against a reference as counts of 0, 1 and ≥ 2 with the largest and the mean signed Δ. */
export function against(values, reference) {
  let zero = 0, one = 0, more = 0, largest = 0, signed = 0;
  for (let i = 0; i < values.length; i++) {
    const d = values[i] - reference[i], a = Math.abs(d);
    if (a < 0.5) zero++; else if (a < 1.5) one++; else more++;
    if (a > largest) largest = a;
    signed += d;
  }
  return { zero, one, more, largest, meanSigned: signed / values.length };
}

export const distinct = (values) => new Set(values).size;
