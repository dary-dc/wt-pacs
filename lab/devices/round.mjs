/** The round's rules, shared by the viewer's hook and its tests: lab/devices/README.md §The round */
import { wantFrom } from "../../client/view/controller.js";

/** ms: the runner's timer period, and the gap between two ticks that marks a load stopped (next-round.md §3). */
export const TICK_MS = 250;
export const STOPPED_GAP_MS = 2000;

/** Why a filled load failed, or null: exactly the frames the window holds received, and no error. */
export function fillFailure({ error, frames = [], errors = [] }, held) {
  if (error) return error;
  if (frames.length < held) return `received ${frames.length} of ${held}`;
  if (frames.length > held) return `received ${frames.length}, past the window of ${held}`;
  return errors[0] ?? null;
}

/** The frames a fill from frame 0 holds under `budget`: whole groups on a series in groups over it (round-2.md §1). */
export const heldFrames = (meta, budget) => wantFrom(0, meta.frameCount, true, true, budget, meta.lossy?.g > 1 ? meta.lossy.g : 1).length;

/** The largest gap between consecutive ticks, ms. */
export const largestGap = (ticks) => ticks.reduce((g, t, k) => (k ? Math.max(g, t - ticks[k - 1]) : g), 0);

/** A load's verdict: `failure` its reason or null; a gap past the bar makes it VOID whatever else happened. */
export function verdict(failure, gapMs) {
  if (gapMs > STOPPED_GAP_MS) return { ok: false, void: "stopped", why: `the runner's timers stopped ${Math.round(gapMs)} ms`, gapMs };
  return failure ? { ok: false, why: failure, gapMs } : { ok: true, gapMs };
}

const until = (done, ms) => new Promise((resolve) => {
  const t0 = performance.now();
  const poll = setInterval(() => {
    const ok = done();
    if (ok || performance.now() - t0 > ms) (clearInterval(poll), resolve(Boolean(ok)));
  }, 20);
});

/** One exact frame asked and back to the view, as a reader presses: why not, or null. */
export async function losslessFailure(quality, lossless, { losslessMs = 30000, optimalMs = 10000 } = {}) {
  const shown = () => `${quality.className || "none"} (${quality.textContent})`;
  if (!(await until(() => quality.className === "optimal", 10000))) return `label ${shown()} after the fill, not optimal`;
  if (!(await until(() => !lossless.hidden, 10000))) return "no lossless button: the exact series did not connect";
  lossless.click();
  if (!(await until(() => ["lossless", "failed"].includes(quality.className), losslessMs))) return `no Lossless ${losslessMs / 1000} s after the press: ${shown()}`;
  if (quality.className !== "lossless") return `lossless pressed: ${shown()}`;
  lossless.click();
  return (await until(() => quality.className === "optimal", optimalMs)) ? null : `not Optimal quality ${optimalMs / 1000} s after the second press: ${shown()}`;
}

/** next-round.md §4's series and arms; the round's loads in order: cell 1's repetitions, the warm-ups, cell 2's rounds, cell 3's pairs, cell 1's drift check. */
export const SERIES = ["dbts_b1-q8-g8", "dbts_a1-q8-g8-cut"];
export const ARMS = ["A", "B", "C1", "C2"];
/** Cell 1's arms, each a codec's series and a decoder count, 50 frames held in memory. */
export const BENCH = { frames: 50, series: { htj2k: "dbts_b1", view: "dbts_b1-q8-g8" }, decoders: [1, 2, 3, 4], drift: [1, 3] };
const benchArm = (codec, decoders) => ({ cell: "1", arm: `${codec}-${decoders}`, view: "page", series: BENCH.series[codec], bench: BENCH.frames, decoders, counted: true });
const benchArms = (counts) => Object.keys(BENCH.series).flatMap((codec) => counts.map((d) => benchArm(codec, d)));

export async function roundOrder({ rounds = 16, pairs = 24, benchReps = 3 } = {}) {
  const { order } = await import("../order.mjs");
  const cell1 = Array.from({ length: benchReps }, (_, r) => order(benchArms(BENCH.decoders), r).map((l) => ({ ...l, rep: r })));
  const drift = benchArms(BENCH.drift).map((l) => ({ ...l, drift: true }));
  const warmUps = [["A", "page"], ["A", "page"], ["A", "worker"], ["A", "worker"]].map(([arm, view]) => ({ cell: "2", arm, view, series: SERIES[0], counted: false }));
  const cell2 = Array.from({ length: rounds }, (_, r) => order(ARMS, r).map((arm) => ({ cell: "2", arm, view: "page", series: SERIES[r % 2], round: r, counted: true, ...(arm === "C1" && { press: "lossless" }), ...(arm === "C2" && { exactFill: 1 }) })));
  const abba = (p) => (p % 2 ? ["worker", "page"] : ["page", "worker"]);
  const cell3 = Array.from({ length: pairs }, (_, p) => abba(p).map((view) => ({ cell: "3", arm: view, view, series: SERIES[0], pair: p, seq: "view", counted: true })));
  return [...cell1.flat(), ...warmUps, ...cell2.flat(), ...cell3.flat(), ...drift];
}
