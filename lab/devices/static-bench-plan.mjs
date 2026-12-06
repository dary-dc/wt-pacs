/** Cell 1 from static HTTPS, the split arm added, and its reading: docs/phone-rows/round-2.md §Middle-band phone */
import { order } from "../order.mjs";
import { BENCH } from "./round.mjs";

/** route-policy.md §6: the view at three decoders with HTJ2K at one or two, decoding together. */
export const SPLIT = { view: 3, htj2k: [1, 2] };
/** Cell 1's rules (next-round.md §4): the saturation band, the drift bound, both as fractions. */
export const SATURATION = 0.1;
export const DRIFT = 0.15;

const alone = (codec, decoders) => ({ arm: `${codec}-${decoders}`, sets: [{ codec, decoders }] });
const split = (k) => ({ arm: `split-${k}`, sets: [{ codec: "view", decoders: SPLIT.view }, { codec: "htj2k", decoders: k }] });

/** The page's arms in order: `reps` Williams rows of cell 1's eight arms and the two split arms, then the drift arms. */
export function staticArms(reps = 3) {
  const units = [...Object.keys(BENCH.series).flatMap((c) => BENCH.decoders.map((d) => alone(c, d))), ...SPLIT.htj2k.map(split)];
  const repeated = Array.from({ length: reps }, (_, rep) => order(units, rep).map((u) => ({ ...u, rep })));
  const drift = Object.keys(BENCH.series).flatMap((c) => BENCH.drift.map((d) => ({ ...alone(c, d), drift: true })));
  return [...repeated.flat(), ...drift];
}

/** Each codec once at one decoder before the first timed arm, its rows kept out of the reading: the page's own warm-up. */
export const WARMUP = Object.keys(BENCH.series).map((c) => ({ ...alone(c, 1), warmup: true }));

const median = (v) => {
  const s = [...v].sort((a, b) => a - b);
  return s.length ? (s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2) : null;
};

const fpsOf = (ms) => (ms ? 1000 / ms : null);

/** A two-set row's frames of each codec over the window both decode in, the later start to the earlier set's last frame; no rate unless every set has a frame in it. */
export function together(row) {
  const start = Math.max(...row.results.map((x) => x.t0));
  const stop = Math.min(...row.results.map((x) => Math.max(...x.frames.map((f) => f.end))));
  const counts = row.results.map((x) => [x.codec, x.frames.filter((f) => f.end > start && f.end <= stop).length]);
  const shared = counts.every(([, frames]) => frames > 0);
  return Object.fromEntries(counts.map(([codec, frames]) => [codec, { frames, ms: shared ? (stop - start) / frames : null }]));
}

const effectiveMs = (row, codec) => (row.results.length === 1 ? row.results[0].effectiveMs : together(row)[codec].ms);

/** rows as the page records them (README.md §Cell 1 from static HTTPS); a row with a failure is counted and left out of every number. */
export function reading(rows) {
  const ok = rows.filter((r) => r.results.every((x) => !x.failure));
  const effective = (arm, codec, pick = (r) => !r.drift) =>
    median(ok.filter((r) => r.arm === arm && pick(r)).map((r) => effectiveMs(r, codec)).filter((ms) => ms !== null));
  const codecs = {};
  for (const codec of Object.keys(BENCH.series)) {
    const ms = Object.fromEntries(BENCH.decoders.map((d) => [d, effective(`${codec}-${d}`, codec)]));
    const counts = BENCH.decoders.filter((d) => ms[d] !== null);
    const saturation = counts.find((d, k) => k + 1 < counts.length && ms[d] <= (1 + SATURATION) * ms[counts[k + 1]]) ?? null;
    const drift = Object.fromEntries(BENCH.drift.map((d) => {
      const start = effective(`${codec}-${d}`, codec, (r) => r.rep === 0);
      const end = effective(`${codec}-${d}`, codec, (r) => r.drift);
      const later = effective(`${codec}-${d}`, codec, (r) => r.rep > 0 && !r.drift);
      return [d, start && end ? { ratio: end / start, thermal: end > (1 + DRIFT) * start, firstRep: later && start / later } : null];
    }));
    codecs[codec] = { effectiveMs: ms, saturation, drift };
  }
  const splits = Object.fromEntries(SPLIT.htj2k.map((k) => {
    const rates = {
      "view alone": fpsOf(effective(`view-${SPLIT.view}`, "view")),
      "HTJ2K alone": fpsOf(effective(`htj2k-${k}`, "htj2k")),
      "view together": fpsOf(effective(`split-${k}`, "view")),
      "HTJ2K together": fpsOf(effective(`split-${k}`, "htj2k")),
    };
    const missing = Object.keys(rates).filter((n) => !rates[n]);
    if (missing.length) return [k, { missing }];
    const [v, h, vT, hT] = Object.values(rates);
    const windows = ok.filter((r) => r.arm === `split-${k}`).map(together).filter((t) => Object.values(t).every((x) => x.ms !== null));
    const fewest = Object.fromEntries(Object.keys(BENCH.series).map((c) => [c, Math.min(...windows.map((t) => t[c].frames))]));
    return [k, { alone: { view: v, htj2k: h }, together: { view: vT, htj2k: hT }, fewest, verdict: splitVerdict(v, h, vT, hT) }];
  }));
  return { codecs, splits, failed: rows.length - ok.length, rows: rows.length };
}

/** route-policy.md §6's three outcomes in frames a second, the band cell 1's own. */
export function splitVerdict(v, h, vT, hT) {
  const holds = (together, alone) => together >= (1 - SATURATION) * alone;
  if (vT + hT < v) return "dead: together decode less than the view alone";
  if (holds(vT, v) && holds(hT, h)) return "better: the view's rate and HTJ2K's both hold together";
  if (holds(vT + hT, v + h)) return "adds: the two rates add";
  return "partial: more than the view alone, less than the two added";
}
