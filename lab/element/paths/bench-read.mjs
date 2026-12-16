// bench.mjs's reader: each cell by one definition for every arm, then docs/design/us-element-bench.md §2's rule against O.
//   node lab/element/paths/bench-read.mjs ROWS.jsonl
import { readFileSync } from "node:fs";
import { elementPresented, loops, onTime, oursPresented, periodOf } from "./read.mjs";

const median = (v) => {
  const s = v.filter((x) => x !== null && x !== undefined && !Number.isNaN(x)).sort((a, b) => a - b);
  return s.length ? (s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2) : null;
};
const quantile = (v, q) => [...v].sort((a, b) => a - b)[Math.min(v.length - 1, Math.floor(q * v.length))] ?? null;
const bits = (rate) => Number(/^([\d.]+)/.exec(rate)[1]) * { k: 1e3, m: 1e6, g: 1e9 }[/(k|m|g)bit$/i.exec(rate)[1].toLowerCase()];
const loopsOf = (set) => (set === "usb_cine_long" ? 2 : 3);

/** Loops 2 on of playback: the on-time share (low, high: the element's unreported frames, M1) and stalls, an interval over two periods. */
export function playback(row) {
  const { play } = row;
  const P = periodOf(play.rafBefore);
  const element = row.arm !== "O";
  const shown = element ? elementPresented(play.log, play.timeOrigin) : oursPresented(play.log, play.raf, play.n);
  const whole = loops(shown).slice(1, loopsOf(row.set));
  const shares = whole.map((l) => onTime(l, play.n, play.fps, P, element));
  const stalls = whole.flatMap((l) => l.slice(1).filter((e, k) => e.at - l[k].at > 2000 / play.fps)).length;
  return { P, low: median(shares.map((s) => s.low)), high: median(shares.map((s) => s.high)), stalls, dropped: play.quality?.dropped ?? null };
}

/** Steps by kind: median and 90th percentile ms, and the moves never seen in 3 s. */
export function steps(row) {
  const out = {};
  for (const kind of ["forward", "back"]) {
    const all = row.steps.filter((m) => m.kind === kind);
    const ms = all.map((m) => m.ms).filter((m) => m !== null);
    out[kind] = { median: median(ms), p90: quantile(ms, 0.9), unseen: all.length - ms.length };
  }
  return out;
}

/** Scroll: the share of wheel steps whose slice was shown before the next step, their median wait, and the last slice's settle. */
export function scroll(row) {
  const { asked, seen } = row.scroll;
  const waits = asked.map((a, k) => {
    const until = asked[k + 1]?.at ?? Infinity;
    const hit = seen.find((s) => s.i === a.i && s.at >= a.at && s.at < until);
    return hit ? hit.at - a.at : null;
  });
  const last = asked.at(-1);
  const settle = seen.find((s) => s.i === last.i && s.at >= last.at);
  return { seen: waits.filter((w) => w !== null).length / asked.length, wait: median(waits), settle: settle ? settle.at - last.at : null };
}

/** A cell's CPU seconds by process type, every process (one first seen at the end counts whole), wall s, and PSS kB at its end. */
export function usage([a, b]) {
  const before = new Map(a.procs.map((p) => [p.key, p.cpu]));
  const cpu = {};
  const pss = {};
  for (const p of b.procs) {
    const type = p.key.split(":")[0];
    cpu[type] = (cpu[type] ?? 0) + p.cpu - (before.get(p.key) ?? 0);
    pss[type] = (pss[type] ?? 0) + (p.pss ?? 0);
  }
  const sum = (o) => Object.values(o).reduce((x, y) => x + y, 0);
  const wall = (b.at - a.at) / 1000;
  return { cpu: sum(cpu), pss: sum(pss), cores: sum(cpu) / wall, byType: { cpu, pss } };
}

/** The interventions, T1 to T3, and the exact frame, true when each holds for the row. */
export function checks(row) {
  const bytes = row.arm === "U" ? row.bytes.mp4 : row.bytes.view;
  return {
    T1: row.arm !== "U" || row.h3 === true,
    T2: row.shaped.fillMs === null || row.shaped.fillMs >= (bytes * 8 * 1000) / bits(row.shaped.rate),
    T3: row.arm !== "U" || row.shaped.clipRequests.filter((l) => / 206 /.test(l)).length >= 2,
    exact: row.exact.quality === "lossless",
  };
}

/** Every number a cell is judged on, `kind` time (ms, lower better), share (higher better) or cost (lower better, 10 %). */
export function cells(row) {
  const p = playback(row);
  const s = steps(row);
  const sc = scroll(row);
  const u = Object.fromEntries(Object.entries(row.usage).map(([k, v]) => [k, usage(v)]));
  return {
    "first frame ms": ["time", row.first.navigationMs ?? null],
    "on time, loops 2+ (low)": ["share", p.low],
    "on time, loops 2+ (high)": ["share", p.high],
    "stalls, loops 2+": ["count", p.stalls],
    "step forward ms": ["time", s.forward.median],
    "step back ms": ["time", s.back.median],
    "step forward p90 ms": ["time", s.forward.p90],
    "step back p90 ms": ["time", s.back.p90],
    "scroll: steps seen": ["share", sc.seen],
    "scroll: settle ms": ["time", sc.settle],
    "shaped first frame ms": ["time", row.shaped.first.navigationMs ?? null],
    "far seek during load ms": ["time", row.shaped.seek.ms],
    "far seek never shown (20 s)": ["count", row.shaped.seek.ms === null ? 1 : 0],
    "shaped fill ms": ["time", row.shaped.fillMs],
    ...Object.fromEntries(Object.entries(u).flatMap(([k, v]) => [[`${k}: CPU s`, ["cost", v.cpu]], [`${k}: PSS MB`, ["cost", v.pss / 1024]], [`${k}: cores`, ["load", v.cores]]])),
  };
}

/** §2's rule: an element arm against O on one cell, from each arm's runs `{ round, value }`. */
export function verdict(kind, o, e, P = 16.7) {
  const aa = (runs) => Math.max(0, ...Object.values(Object.groupBy(runs, (r) => r.round)).filter((g) => g.length === 2).map(([a, b]) => Math.abs(a.value - b.value)));
  const [mo, me] = [median(o.map((r) => r.value)), median(e.map((r) => r.value))];
  if (mo === null || me === null) return { mo, me, call: "no data" };
  const spread = Math.max(aa(o), aa(e));
  const margin = kind === "time" ? Math.max(P, spread) : kind === "share" ? Math.max(0.05, spread) : kind === "cost" ? Math.max(0.1 * mo, spread) : 0;
  if (kind === "load") return { mo, me, margin: null, call: "" };
  const d = kind === "share" ? mo - me : me - mo;
  return { mo, me, margin, call: Math.abs(d) <= margin ? "ties" : d > 0 ? "worse" : "better" };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const rows = readFileSync(process.argv[2], "utf8").trim().split("\n").map((l) => JSON.parse(l));
  const f = (x) => (x === null || x === undefined ? "–" : Math.abs(x) < 10 ? x.toFixed(2) : x.toFixed(0));
  for (const r of rows.filter((r) => r.error)) console.log(`error\t${r.arm}\t${r.set}\tr${r.round}k${r.run}\t${r.error}`);
  const good = rows.filter((r) => !r.error);
  for (const r of good) {
    const c = checks(r);
    const failed = Object.entries(c).filter(([, ok]) => !ok).map(([k]) => k);
    if (failed.length) console.log(`check\t${r.arm}\t${r.set}\tr${r.round}k${r.run}\tfails ${failed.join(",")}`);
  }
  console.log(["set", "cell", "O", "E", "E vs O", "U", "U vs O", "margin E", "margin U"].join("\t"));
  for (const set of [...new Set(good.map((r) => r.set))]) {
    const of = (arm) => good.filter((r) => r.set === set && r.arm === arm).map((r) => ({ round: r.round, cells: cells(r), ok: checks(r) }));
    const [O, E, U] = ["O", "E", "U"].map(of);
    for (const [name, [kind]] of Object.entries(O[0]?.cells ?? {})) {
      const valid = (r) => (!(name.startsWith("shaped") || name.startsWith("far")) || r.ok.T2) && (!name.startsWith("far") || r.ok.T3);
      const runs = (arm) => arm.filter(valid).map((r) => ({ round: r.round, value: r.cells[name][1] }));
      const e = verdict(kind, runs(O), runs(E));
      const u = verdict(kind, runs(O), runs(U));
      console.log([set, name, f(e.mo), f(e.me), e.call, f(u.me), u.call, f(e.margin), f(u.margin)].join("\t"));
    }
  }
}
