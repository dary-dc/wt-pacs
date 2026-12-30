// The model's visits, each cell of the rig on each link, by arm: today, the build, the build with one rule changed, the
// spec. docs/design/evidence/list-losses-traced.md §2
//
//   node lab/want-message/model/run.mjs [ARMS=T,L,...] [CELLS=TURN-CLOCK,...] [LINKS=r40,...] [FRAME=bytes] [COND=drop|rtt|loss] > rows.jsonl
import { readFileSync } from "node:fs";
import { BUILD, LINKS, SEND_WINDOW, SPEC, visit } from "./model.mjs";

const N = 50;
const PIECE = 64_000;
const up = (from, to) => Array.from({ length: to - from }, (_, k) => from + 1 + k);
export const CELLS = {
  NORMAL: { path: up(0, 12) },
  RUN: { path: [up(0, 24)], gap: 215 },
  FLICK: { path: [up(0, 24)], gap: 16 },
  JUMPS: { path: [30, 25, 35] },
  "TURN-CLOCK": { path: [[...up(0, 24), ...up(16, 23).reverse()]], gap: 215 },
  BURST: { path: Array.from({ length: 6 }, (_, b) => up(5 * b, 5 * b + 5)), gap: 30 },
  SMALL: { small: true, path: [599, ...Array.from({ length: 15 }, (_, k) => 598 - k)] },
  "OPEN-SCROLL": { open: true, path: [up(0, 8)], gap: 215 },
  "SMALL-AT-ROWS": { small: true, atRows: true, path: [599, ...Array.from({ length: 15 }, (_, k) => 598 - k)] },
};

/** SMALL as the rows had it at the jump: ms after the dial and the congestion window (`fixed-tip-small.jsonl` medians), and
 * 3 MB in flight at most, fitted at c725. docs/design/evidence/list-two-gains.md §6 */
const SMALL_AT_ROWS = { r40: [1230, 265_000], r150: [1687, 985_000], c725: [1165, 7_200_000], c725q: [1165, 990_000] };

/** The build, with each of its rules in turn set as the spec has it, then the spec whole. */
export const ARMS = {
  T: { list: false, rules: BUILD },
  L: { list: true, rules: BUILD },
  "L+fifo": { list: true, rules: { ...BUILD, rank: "fifo" } },
  "L+waits": { list: true, rules: { ...BUILD, onMessage: "waits" } },
  "L+shallow": { list: true, rules: { ...BUILD, limit: SPEC.limit } },
  "L+again": { list: true, rules: { ...BUILD, twice: "again" } },
  S: { list: true, rules: SPEC },
  "S+pause": { list: true, rules: { ...SPEC, stale: "pause" } },
  "S+cancel": { list: true, rules: { ...SPEC, stale: "cancel" } },
  "S+pause-listed": { list: true, rules: { ...SPEC, stale: "pause-listed" } },
  "S+deep": { list: true, rules: { ...SPEC, limit: SEND_WINDOW } },
  "S+deep+cancel": { list: true, rules: { ...SPEC, limit: SEND_WINDOW, stale: "cancel" } },
  "T+shallow": { list: false, rules: { ...BUILD, limit: SPEC.limit, onMessage: "waits" } },
  "list+4": { list: true, rules: { ...SPEC, limit: { frames: 4 } } },
  "S+acked": { list: true, rules: { ...SPEC, twice: "acked" } },
  "list+4+acked": { list: true, rules: { ...SPEC, limit: { frames: 4 }, twice: "acked" } },
  "S+4f": { list: true, rules: { ...SPEC, limit: { unsent: SPEC.limit, frames: 4 } } },
  "S+1MB": { list: true, rules: { ...SPEC, limit: { unsent: SPEC.limit, bytes: 1_000_000 } } },
  "S+w2MB": { list: true, rules: SPEC, window: 2_000_000 },
  "S+w4MB": { list: true, rules: SPEC, window: 4_000_000 },
  "w2MB": { list: true, rules: { ...SPEC, limit: SEND_WINDOW }, window: 2_000_000 },
  "S+rate": { list: true, rules: { ...SPEC, limit: { unsent: SPEC.limit, rate: 2 } } },
  ...windows(),
};

/** The send window's size scan, docs/design/evidence/list-under-way-limit.md §7: byte for byte (`w`), as quinn-proto
 * 0.11.19 counts it with each frame one write (`q`), and so with the frame in pieces of `PIECE` bytes (`p`). */
function windows() {
  const arms = {};
  for (const mb of [0.5, 0.75, 1, 2, 4]) {
    const window = mb * 1_000_000;
    if (mb < 2) arms[`S+w${mb}MB`] = { list: true, rules: SPEC, window };
    arms[`S+q${mb}MB`] = { list: true, rules: SPEC, window, count: "segments" };
    arms[`S+p${mb}MB`] = { list: true, rules: SPEC, window, count: "segments", piece: PIECE };
  }
  return arms;
}

/** The conditions of docs/design/evidence/list-under-way-limit.md §2: 0.5 % loss, the window cut on the Cubic-like c725. */
const LOSS = { loss: 0.005 };
const CONTROLLER = { c725: { cubic: true }, c725q: { follows: true } };

/** `dbts_b1`'s padded sizes as the rows' landings give them. */
function sizes() {
  const rows = readFileSync(new URL("../rows/fixed-tip-gestures.jsonl", import.meta.url), "utf8").trim().split("\n").map(JSON.parse);
  const bytes = new Map();
  for (const r of rows) for (const f of r.landed) if (f.bytes) bytes.set(f.i, f.bytes);
  return (i) => bytes.get(i) ?? 2_140_000;
}

const env = Object.fromEntries(process.argv.slice(2).map((a) => a.split("=")));
const pick = (v, all) => (v ? v.split(",") : Object.keys(all));
const padded = env.FRAME ? () => +env.FRAME : sizes();
if (env.WINDOW) for (const l of Object.values(LINKS)) l.window = +env.WINDOW;
for (const k of ["seen", "ackDelay"]) if (env[k.toUpperCase()]) for (const l of Object.values(LINKS)) l[k] = +env[k.toUpperCase()];
for (const link of pick(env.LINKS, LINKS))
  for (const cell of pick(env.CELLS, CELLS))
    for (const arm of pick(env.ARMS, ARMS)) {
      const c = CELLS[cell];
      const a = ARMS[arm];
      const fixture = c.small
        ? { frames: 600, frameBytes: () => 50_000, budget: 819, fromDial: true, afterMs: c.atRows ? SMALL_AT_ROWS[link][0] : 1000 }
        : c.open
          ? { frames: N, frameBytes: padded, budget: 15, fromDial: true, afterMs: 300 }
          : { frames: N, frameBytes: padded, budget: 15, held: [...Array(15).keys()] };
      const at = { ...(c.atRows ? { ...LINKS[link], cwnd: SMALL_AT_ROWS[link][1], window: 3_000_000 } : LINKS[link]), ...CONTROLLER[link], ...(env.COND === "loss" && LOSS), ...(a.window && { window: a.window }), ...(a.count && { count: a.count }), ...(a.piece && { piece: a.piece }) };
      const change = env.COND === "drop" || env.COND === "rtt" ? env.COND : null;
      const r = visit({ link: at, rules: a.rules, list: a.list, path: c.path, gap: c.gap, change, ...fixture });
      const stop = cell === "JUMPS" || cell === "BURST" ? r.waits.reduce((n, w) => n + w.wait, 0) / r.waits.length : c.small ? r.waits[0]?.wait : r.waits.at(-1)?.wait;
      // The rig reads a visit's landings a second after its last step is shown.
      const last = r.waits.at(-1);
      const end = last ? last.at + last.wait + 1000 : Infinity;
      const landed = r.landed.filter((f) => c.small || c.open || f.t <= end).map((f) => [f.i, f.t]);
      console.log(JSON.stringify({ link, cell, arm, stop, waits: r.waits.map((w) => [w.i, w.at, w.wait]), lists: r.lists, bytesPerByteNeeded: +r.bytesPerByteNeeded.toFixed(3), idleMs: r.idleMs, linkIdleMs: r.linkIdleMs, underWayAtStop: r.underWayAtStop, cond: env.COND ?? "base", lastLanded: r.landed.at(-1)?.t ?? null, twice: r.twice, cancels: r.cancels, resetBytes: r.resetBytes, peakHeld: r.peakHeld, stuck: r.stuck, seen: LINKS[link].seen ?? 0, ackDelay: LINKS[link].ackDelay ?? 0, frame: env.FRAME ? +env.FRAME : null, mostUnsentAtWrite: Math.max(0, ...r.writes.map((w) => w.unsent)), landed, writes: r.writes.map((w) => [w.frame, w.t]) }));
    }
