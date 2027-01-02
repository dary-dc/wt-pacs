// SMALL (600 frames of 50 000 B) at the trials' timing and links, with and without the relay's drop-tail queue.
// docs/queue/LIST-SMALL-FRAMES/page.md on claude/work-ledger
//
//   node lab/want-message/model/small.mjs [QUEUE=0|1] [CWND=rows|model] > rows.jsonl
import { BUILD, LINKS, SPEC, visit } from "./model.mjs";

const env = Object.fromEntries(process.argv.slice(2).map((a) => a.split("=")));
const MiB = 1 << 20;
/** The trials' links (ORDERED-LIST-TRIAL and ORDERED-LIST-ONLY-TRIAL §1): bytes a ms, one way ms, the queue in bytes. */
const TRIAL = {
  r40: { ...LINKS.r40, queue: 170 * 1452 },
  r150: { ...LINKS.r150, queue: 170 * 1452 },
  c725: { ...LINKS.c725q, queue: 725 * 12_875 },
  c55: { ...LINKS.c725q, oneWay: 27.5, queue: 725 * 12_875 },
  f20: { rate: 12_500, oneWay: 10, cwnd: 1_000_000, srtt: 40, window: 8_000_000, queue: 100 * 12_500 },
};
/** The congestion window each arm's server read at the visit's end, the rows' medians (rows.py). */
const ROWS_CWND = {
  r40: { T: 457_000, TS: 478_000, D: 280_000, L6: 249_000, L2: 304_000 },
  r150: { T: 2_800_000, TS: 2_980_000, D: 762_000, L6: 604_000, L2: 553_000 },
  c725: { T: 1_330_000, TS: 877_000, D: 1_160_000, L6: 2_040_000, L2: 1_680_000 },
  c55: { T: 1_800_000, L6: 2_890_000, L2: 2_370_000 },
  f20: { T: 847_000, TS: 638_000, D: 1_040_000 },
};
/** The trials' arms in the model: T today (fill and asks), TS today with the shallow buffer, D and L6 the list at L with
 * quinn's window at 6 MiB counted by segments in 64 KiB pieces, L2 the same at 2 MiB. */
const ARMS = {
  T: { list: false, rules: BUILD },
  TS: { list: false, rules: { ...BUILD, limit: SPEC.limit, onMessage: "waits" } },
  D: { list: true, rules: SPEC, window: 2 * MiB, count: "segments", piece: 64 * 1024 },
  L6: { list: true, rules: SPEC, window: 6 * MiB, count: "segments", piece: 64 * 1024 },
  L2: { list: true, rules: SPEC, window: 2 * MiB, count: "segments", piece: 64 * 1024 },
};
const path = [599, ...Array.from({ length: 15 }, (_, k) => 598 - k)];
for (const [link, cwnds] of Object.entries(ROWS_CWND))
  for (const arm of Object.keys(cwnds)) {
    const a = ARMS[arm];
    const at = { ...TRIAL[link], ...(env.CWND !== "model" && { cwnd: cwnds[arm] }), ...(a.window && { window: a.window, count: a.count, piece: a.piece }) };
    if (env.QUEUE === "0") delete at.queue;
    // The rows' jump: about 1 050 ms after the first frame landed, which lands a round trip and a frame after the dial.
    const afterMs = Math.round(1050 + 2 * at.oneWay + 50_000 / at.rate);
    const r = visit({ link: at, rules: a.rules, list: a.list, path, frames: 600, frameBytes: () => 50_000, budget: 819, fromDial: true, afterMs });
    const jumpAt = r.waits[0].at;
    const got = r.landed.find((f) => f.i === 599 && f.t >= jumpAt).t;
    const ahead = r.landed.filter((f) => f.t >= jumpAt && f.t < got).length;
    const before = r.landed.filter((f) => f.t < jumpAt).length;
    console.log(JSON.stringify({ link, arm, queue: at.queue ?? null, cwnd: at.cwnd, jump: r.waits[0].wait, all: r.landed.at(-1).t - r.landed[0].t, before, ahead, dropped: r.dropped, bytes: r.bytesPerByteNeeded, twice: r.twice, linkIdleMs: r.linkIdleMs }));
  }
