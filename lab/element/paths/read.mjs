// Protocol C's reader (docs/design/us-element.md §7.4 on claude/us-element): race.mjs's rows to measures 1 to 3 per arm and
// fixture, by one definition for every arm, with US-PATHS-PROTOCOL-REVIEW's M1 to M3.
//
//   node lab/element/paths/read.mjs ROWS.jsonl
import { readFileSync } from "node:fs";

const median = (v) => {
  const s = [...v].sort((a, b) => a - b);
  return s.length ? (s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2) : null;
};
const quantile = (v, q) => [...v].sort((a, b) => a - b)[Math.min(v.length - 1, Math.floor(q * v.length))] ?? null;

/** The display period P: the median interval of the rendering steps over the second before play. */
export const periodOf = (raf) => median(raf.slice(1).map((t, k) => t - raf[k]));

/** A log split where its frame index goes back: each loop's `{ i, at }` in order. */
function loops(entries) {
  const out = [];
  for (const e of entries) {
    if (!out.length || e.i < out.at(-1).at(-1).i) out.push([]);
    out.at(-1).push(e);
  }
  return out;
}

/**
 * Our path's presentations: each paint's end on the next rendering step. Two paints before one step: the earlier is never
 * shown (M2). `log` is Cine.log, its index unwrapped over `n` frames; `raf` the page's rendering steps, both epoch ms.
 */
export function oursPresented(log, raf, n) {
  const at = (t) => raf.find((r) => r >= t) ?? null;
  const out = log.map((e) => ({ i: e.i % n, at: at(e.end) }));
  return out.filter((e, k) => e.at !== null && !(out[k + 1] && out[k + 1].at === e.at && out[k + 1].i !== e.i));
}

/** The element's presentations: each playing frame callback's expected display time, epoch ms; one a frame, the first kept. */
export function elementPresented(log, timeOrigin) {
  return log.filter((e) => !e.paused).map((e) => ({ i: e.i, at: timeOrigin + e.expected }))
    .filter((e, k, all) => k === 0 || all[k - 1].i !== e.i);
}

/**
 * One loop's on-time share over frames 1 … n−1 (frame 0 left out): the anchor t0 the median of presentation minus i/fps (M3),
 * on time when presented by t0 + i/fps + P. Frames not presented are late; for the element, whose missing frames may be
 * unreported rather than dropped (M1), `high` counts them on time, so the share is a bound.
 */
export function onTime(loop, n, fps, P, unreported = false) {
  const due = loop.filter((e) => e.i > 0);
  const t0 = median(due.map((e) => e.at - (1000 * e.i) / fps));
  const ok = due.filter((e) => e.at <= t0 + (1000 * e.i) / fps + P).length;
  const missing = n - 1 - new Set(due.map((e) => e.i)).size;
  return { low: ok / (n - 1), high: (ok + (unreported ? missing : 0)) / (n - 1), missing, t0 };
}

/** A row's playback: each whole loop's share, loops after the asked count dropped. */
export function playback(row, loopsAsked) {
  const { play } = row;
  const P = periodOf(play.rafBefore);
  const element = row.arm === "E";
  const shown = element ? elementPresented(play.log, play.timeOrigin) : oursPresented(play.log, play.raf, play.n);
  const whole = loops(shown).slice(0, loopsAsked);
  return { P, loops: whole.map((l) => onTime(l, play.n, play.fps, P, element)) };
}

/** A row's moves by kind: median, 90th percentile, n, the share over 1.3 P, and those never seen (§7.4, measure 3). */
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
const f = (x, d = 1) => (x === null || x === undefined ? "–" : x.toFixed(d));

if (import.meta.url === `file://${process.argv[1]}`) {
  const rows = readFileSync(process.argv[2], "utf8").trim().split("\n").map((l) => JSON.parse(l));
  console.log("arm\tset\trun\tfirst ms\tP ms\tloop 1 on time\tloops 2-3 on time\tforward med/p90\tback med/p90\tjump med/p90\tunseen");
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
      ["forward", "back", "jump"].map((k) => m[k].unseen).reduce((a, b) => a + b)].join("\t"));
  }
}
