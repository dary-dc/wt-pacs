// Protocol C's reader, measures 1 to 3 of race.mjs's rows by one definition for every arm: lab/element/paths/README.md
//   node lab/element/paths/read.mjs ROWS.jsonl
//   node lab/element/paths/read.mjs PLANTED.jsonl --planted slow|drop7 [--against CLEAN.jsonl]   exits 1 unless the fault reads
import { existsSync, readFileSync } from "node:fs";

const median = (v) => {
  const s = [...v].sort((a, b) => a - b);
  return s.length ? (s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2) : null;
};
const quantile = (v, q) => [...v].sort((a, b) => a - b)[Math.min(v.length - 1, Math.floor(q * v.length))] ?? null;

/** The display period P: the median interval of the rendering steps over the second before play. */
export const periodOf = (raf) => median(raf.slice(1).map((t, k) => t - raf[k]));

export function loops(entries) {
  const out = [];
  for (const e of entries) {
    if (!out.length || e.i < out.at(-1).at(-1).i) out.push([]);
    out.at(-1).push(e);
  }
  return out;
}

/** Our path's presentations: each paint's end on the next rendering step, the earlier of two before one step not shown (M2). */
export function oursPresented(log, raf, n) {
  const at = (t) => raf.find((r) => r >= t) ?? null;
  const out = log.map((e) => ({ i: e.i % n, at: at(e.end) }));
  return out.filter((e, k) => e.at !== null && !(out[k + 1] && out[k + 1].at === e.at && out[k + 1].i !== e.i));
}

/** The element's presentations: each playing frame callback's expected display time, one a frame; arm D's video never plays, so all of its. */
export function elementPresented(log, timeOrigin, seeks = false) {
  return log.filter((e) => seeks || !e.paused).map((e) => ({ i: e.i, at: timeOrigin + e.expected }))
    .filter((e, k, all) => k === 0 || all[k - 1].i !== e.i);
}

/** One loop's on-time share over frames 1 … n−1, anchored on a median (M3); the element's missing frames bound it both ways (M1). */
export function onTime(loop, n, fps, P, unreported = false) {
  const due = loop.filter((e) => e.i > 0);
  const t0 = median(due.map((e) => e.at - (1000 * e.i) / fps));
  const ok = due.filter((e) => e.at <= t0 + (1000 * e.i) / fps + P).length;
  const missing = n - 1 - new Set(due.map((e) => e.i)).size;
  return { low: ok / (n - 1), high: (ok + (unreported ? missing : 0)) / (n - 1), missing, t0 };
}

export function playback(row, loopsAsked) {
  const { play } = row;
  const P = periodOf(play.rafBefore);
  const element = row.arm === "E" || row.arm === "D";
  const shown = element ? elementPresented(play.log, play.timeOrigin, row.arm === "D") : oursPresented(play.log, play.raf, play.n);
  const whole = loops(shown).slice(0, loopsAsked);
  return { P, loops: whole.map((l) => onTime(l, play.n, play.fps, P, element)) };
}

/** A row's moves by kind: median, 90th percentile, n, the share over 1.3 P, those never seen. */
export function moves(row, P) {
  const out = {};
  for (const kind of ["forward", "back", "jump"]) {
    const all = row.moves.filter((m) => m.kind === kind);
    const ms = all.map((m) => m.ms).filter((m) => m !== null);
    out[kind] = { median: median(ms), p90: quantile(ms, 0.9), n: ms.length, unseen: all.length - ms.length, over: ms.filter((m) => m > 1.3 * P).length / (ms.length || 1) };
  }
  return out;
}

const loopsOf = (set) => (set === "usb_cine_long" ? 2 : 3);

/** The share of on-time frames a planted slow paint must cost our loops 2-3 against the clean rows: a quarter of the frames late. */
export const SLOW_COST = 0.15;

/** Whether each planted row reads its fault (slow: our loops 2-3 at least SLOW_COST fewer on time than the clean rows' median of
 * the same arm and set; drop7: frame 7 absent from every loop of the element's), with a line a row saying why; a hidden row is void. */
export function caught(rows, planted, clean = []) {
  const late = (r) => median(playback(r, loopsOf(r.set)).loops.slice(1).map((l) => l.low));
  const lines = [];
  let all = rows.length > 0;
  for (const r of rows) {
    let ok = false;
    const voided = r.error ? `error: ${r.error}` : r.hidden ? "hidden: void" : "";
    let why = voided;
    if (!voided && planted === "slow") {
      const base = median(clean.filter((c) => !c.error && !c.hidden && c.arm === r.arm && c.set === r.set).map(late));
      ok = r.arm.startsWith("O-") && base !== null && late(r) <= base - SLOW_COST;
      why = `loops 2-3 on time ${f(100 * late(r))} % against clean ${base === null ? "none" : `${f(100 * base)} %`}`;
    }
    if (!voided && planted === "drop7") {
      const ls = loops(elementPresented(r.play.log, r.play.timeOrigin)).slice(0, loopsOf(r.set));
      ok = r.arm === "E" && ls.length > 0 && ls.every((l) => !l.some((e) => e.i === 7));
      why = `frame 7 presented in ${ls.filter((l) => l.some((e) => e.i === 7)).length} of ${ls.length} loops`;
    }
    all &&= ok;
    lines.push(`${ok ? "caught" : "MISSED"}\t${r.arm}\t${r.set}\t${r.round}.${r.run}\t${why}`);
  }
  return { all, lines };
}

const DECODER = /\b(?:c2|OMX)\.[\w.-]*av1[\w.-]*/gi;
const SOFTWARE = /^(?:c2\.android\.|OMX\.google\.)/i;

/** The AV1 decoders the phone's device log named during a row, from race.mjs's log of its run; hardware only if none is software. */
export function decoderOf(row, lines) {
  const names = new Set();
  for (const line of lines) {
    const t = 1000 * Number(/^\s*(\d+\.\d+)\s/.exec(line)?.[1]);
    if (t >= row.wallStart && t <= row.wallEnd) for (const m of line.matchAll(DECODER)) names.add(m[0]);
  }
  const path = !names.size ? "none named" : [...names].some((n) => SOFTWARE.test(n)) ? "software" : "hardware";
  return { names: [...names].sort(), path };
}
const f = (x, d = 1) => (x === null || x === undefined ? "–" : x.toFixed(d));

const rowsOf = (file) => readFileSync(file, "utf8").trim().split("\n").map((l) => JSON.parse(l));
const opt = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };

if (import.meta.url === `file://${process.argv[1]}` && opt("--planted")) {
  const against = opt("--against");
  const { all, lines } = caught(rowsOf(process.argv[2]), opt("--planted"), against ? rowsOf(against) : []);
  console.log(lines.join("\n"));
  console.log(all ? "the plant was caught on every row: the cell may count" : "the plant was MISSED: the cell does not count");
  process.exit(all ? 0 : 1);
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const rows = rowsOf(process.argv[2]);
  const logOf = (r) => `${process.argv[2]}.r${r.round}k${r.run}.logcat.txt`;
  const logs = new Map();
  const decoder = (r) => {
    if (!existsSync(logOf(r))) return "–";
    if (!logs.has(logOf(r))) logs.set(logOf(r), readFileSync(logOf(r), "utf8").split("\n"));
    return decoderOf(r, logs.get(logOf(r))).path;
  };
  console.log("arm\tset\trun\tfirst ms\tP ms\tloop 1 on time\tloops 2-3 on time\tforward med/p90\tback med/p90\tjump med/p90\tunseen\tdecoder\t°C\thidden");
  for (const r of rows) {
    if (r.error) {
      console.log(`${r.arm}\t${r.set}\t${r.round}.${r.run}\terror: ${r.error}`);
      continue;
    }
    const p = playback(r, loopsOf(r.set));
    const m = moves(r, p.P);
    const share = (ls) => (ls.length ? `${f(100 * median(ls.map((l) => l.low)))}–${f(100 * median(ls.map((l) => l.high)))} %` : "–");
    console.log([r.arm, r.set, `${r.round}.${r.run}`, f(r.firstRafMs, 0), f(p.P), share(p.loops.slice(0, 1)), share(p.loops.slice(1)),
      ...["forward", "back", "jump"].map((k) => `${f(m[k].median, 0)}/${f(m[k].p90, 0)} (${m[k].n})`),
      ["forward", "back", "jump"].map((k) => m[k].unseen).reduce((a, b) => a + b), decoder(r), r.temperature ?? "–", r.hidden ? "HIDDEN: void" : "no"].join("\t"));
  }
}
