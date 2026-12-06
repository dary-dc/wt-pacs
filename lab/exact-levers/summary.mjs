// Each arm against `base` in the same round, load kind and press: lab/exact-levers/README.md §Results.
//   node lab/exact-levers/summary.mjs ROWS.jsonl ...
import { readFileSync } from "node:fs";

export const STAGES = {
  total: (r) => r.label - r.press,
  wire: (r) => r.stamps.lastByte - r.stamps.ask,
  decode: (r) => r.stamps.decodeEnd - r.stamps.decodeStart,
  paint: (r) => r.paint && r.paint.end - r.paint.start,
  viewDone: (r) => r.viewDoneMs,
};

export const median = (xs) => {
  const s = xs.filter((x) => x !== null && x !== undefined).sort((a, b) => a - b);
  if (!s.length) return null;
  const m = s.length >> 1;
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
};

/** The median of the paired differences and its 95 % bootstrap interval, a seeded generator so a summary reads the same twice. */
export function paired(diffs, draws = 2000) {
  let seed = 1;
  const rand = () => ((seed = (seed * 48271) % 2147483647) / 2147483647);
  const meds = [];
  for (let k = 0; k < draws; k++) meds.push(median(diffs.map(() => diffs[Math.floor(rand() * diffs.length)])));
  meds.sort((a, b) => a - b);
  return { median: median(diffs), lo: meds[Math.floor(0.025 * draws)], hi: meds[Math.floor(0.975 * draws) - 1], n: diffs.length };
}

/** A load whose next jump came before the view's part was in: its view done is that jump's time, a lower bound. */
export function boundCut(rows) {
  const load = (r) => `${r.link}|${r.round}|${r.arm}|${r.when}`;
  const cell = (r) => `${r.link}|${r.when}|${r.order}`;
  const full = new Map();
  for (const r of rows) full.set(cell(r), Math.max(full.get(cell(r)) ?? 0, r.viewFrames ?? 0));
  return rows.map((r) => {
    const next = rows.find((n) => load(n) === load(r) && n.order === r.order + 1);
    if (!next || r.viewFrames >= full.get(cell(r))) return r;
    return { ...r, viewDoneMs: next.step - r.step, cut: true };
  });
}

export function summarize(rows) {
  const good = boundCut(rows.filter((r) => !r.error && r.exact === true));
  const key = (r) => `${r.link}|${r.when}|${r.order}`;
  const out = [];
  for (const k of [...new Set(good.map(key))]) {
    const cell = good.filter((r) => key(r) === k);
    const base = new Map(cell.filter((r) => r.arm === "base").map((r) => [r.round, r]));
    for (const arm of [...new Set(cell.map((r) => r.arm))]) {
      const mine = cell.filter((r) => r.arm === arm);
      const line = { cell: k, arm, n: mine.length, cut: mine.filter((r) => r.cut).length };
      for (const [s, f] of Object.entries(STAGES)) {
        line[s] = median(mine.map(f));
        if (arm === "base") continue;
        const diffs = mine.filter((r) => base.has(r.round) && f(r) !== null && f(base.get(r.round)) !== null).map((r) => f(r) - f(base.get(r.round)));
        if (diffs.length) line[`${s}Δ`] = paired(diffs);
      }
      out.push(line);
    }
  }
  return { rows: rows.length, failed: rows.filter((r) => r.error || r.exact !== true).length, lines: out };
}

/** The relay's arguments as the README names the link: its rate, the round trip (twice the one-way delay), the queue. */
export const linkLabel = (link) => {
  const m = /--rate-kbit (\d+) --delay-ms (\d+) --queue-ms (\d+)/.exec(link);
  const loss = /--loss (\S+)/.exec(link);
  return m ? `${m[1] / 1000} Mbit/s, ${2 * m[2]} ms, ${m[3]} ms${loss ? `, ${loss[1]} % loss` : ""}` : link;
};

const fmt = (x) => (x === null || x === undefined ? "–" : x.toFixed(1));
const d = (p) => (p ? `${fmt(p.median)} [${fmt(p.lo)}, ${fmt(p.hi)}]` : "");

if (import.meta.url === `file://${process.argv[1]}`) {
  const rows = process.argv.slice(2).flatMap((f) => readFileSync(f, "utf8").trim().split("\n").map((l) => JSON.parse(l)));
  const { rows: n, failed, lines } = summarize(rows);
  console.log(`${n} rows, ${failed} failed or not exact; *cut*: loads whose view done is a lower bound, their next jump's time\n`);
  console.log("| link · load · press | arm | n | total ms | Δ total | wire | Δ wire | decode | Δ decode | cut | view done | Δ view done |");
  console.log("| --- | --- | ---: | ---: | --- | ---: | --- | ---: | --- | ---: | ---: | --- |");
  for (const l of lines) {
    console.log(`| ${[linkLabel(l.cell.split("|")[0]), ...l.cell.split("|").slice(1)].join(" · ")} | ${l.arm} | ${l.n} | ${fmt(l.total)} | ${d(l["totalΔ"])} | ${fmt(l.wire)} | ${d(l["wireΔ"])} | ${fmt(l.decode)} | ${d(l["decodeΔ"])} | ${l.cut} | ${fmt(l.viewDone)} | ${d(l["viewDoneΔ"])} |`);
  }
}
