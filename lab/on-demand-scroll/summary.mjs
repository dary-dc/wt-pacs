// The scroll's measures per arm and speed, medians over rounds: node lab/on-demand-scroll/summary.mjs rows.jsonl.
// What each measures: docs/client/evidence/on-demand-past-the-decoder.md §2.
import { readFileSync } from "node:fs";

const quantile = (xs, q) => {
  if (!xs.length) return null;
  const s = [...xs].sort((a, b) => a - b);
  return s[Math.min(s.length - 1, Math.floor(q * s.length))];
};
const median = (xs) => quantile(xs, 0.5);

/** A sweep's measures: each step's wait for its own frame, painted before the next step; the paints against the steps. */
function sweep(stepped, drawn, next) {
  const waits = stepped.map(({ i, at }, k) => {
    const until = (stepped[k + 1] ?? next)?.at ?? Infinity;
    const own = drawn.find((d) => d.i === i && d.at >= at && d.at < until);
    return own ? own.at - at : null;
  });
  const shown = waits.filter((w) => w !== null);
  const end = next?.at ?? Infinity;
  const during = drawn.filter((d) => d.at >= stepped[0].at && d.at < end);
  const paints = during.filter((d, k) => k === 0 || d.i !== during[k - 1].i).length;
  return { shownShare: shown.length / stepped.length, waitMedian: median(shown), waitP90: quantile(shown, 0.9), paintsPerStep: paints / stepped.length, last: waits.at(-1) };
}

/** One run's measures: down the series (frames never decoded in this tab) and back, apart. */
export function measures({ n, stepped, events, issuedAt, held, heldPeak, heldAtFirstStep, toFrame0Ms, cpuBusy, paintMs, decodeMs }) {
  const drawn = events.filter((e) => e.type === "shown").map((e) => ({ i: e.i, at: e.drawnMs + issuedAt }));
  const down = sweep(stepped.slice(0, n - 1), drawn, stepped[n - 1]);
  const back = sweep(stepped.slice(n - 1), drawn, null);
  const decoded = events.filter((e) => e.type === "progress").map((e) => e.decoded);
  return {
    downShown: down.shownShare, downWait: down.waitMedian, downP90: down.waitP90, downPaints: down.paintsPerStep,
    backShown: back.shownShare, backWait: back.waitMedian, backPaints: back.paintsPerStep,
    settleMs: back.last,
    decodedPerStep: decoded.length ? (Math.max(...decoded) - Math.min(...decoded) + 1) / stepped.length : 0,
    held, heldPeak, heldAtFirstStep, toFrame0Ms, cpuBusy, paintMs, decodeMs,
  };
}

const COLUMNS = [["downShown", 2], ["downWait", 0], ["downP90", 0], ["downPaints", 2], ["backShown", 2], ["backWait", 0], ["backPaints", 2],
  ["settleMs", 0], ["decodedPerStep", 2], ["held", 0], ["heldPeak", 0], ["heldAtFirstStep", 0], ["toFrame0Ms", 0], ["cpuBusy", 2], ["paintMs", 1], ["decodeMs", 1]];

function main() {
  const rows = readFileSync(process.argv[2], "utf8").trim().split("\n").map(JSON.parse);
  const cells = new Map();
  for (const r of rows) {
    const key = `${r.series} rest ${r.restMs} ${r.speed}/s ${r.arm}`;
    if (!cells.has(key)) cells.set(key, []);
    cells.get(key).push({ ...measures(r), errors: r.errors.length, short: r.kept < r.n });
  }
  const fmt = (x, d) => (x === null || x === undefined ? "–" : x.toFixed(d));
  console.log(`cell | runs | ${COLUMNS.map(([c]) => c).join(" | ")} | settle never | kept short | errors`);
  for (const [key, ms] of [...cells].sort(([a], [b]) => a.localeCompare(b, "en", { numeric: true }))) {
    const m = (f) => median(ms.map((x) => x[f]).filter((x) => x !== null && x !== undefined));
    console.log([key, ms.length, ...COLUMNS.map(([c, d]) => fmt(m(c), d)), ms.filter((x) => x.settleMs === null).length,
      ms.filter((x) => x.short).length, ms.reduce((s, x) => s + x.errors, 0)].join(" | "));
  }
}

if (import.meta.url === `file://${process.argv[1]}`) main();
