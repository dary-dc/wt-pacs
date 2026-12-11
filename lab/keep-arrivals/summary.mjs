// run.mjs's rows read by the rule of docs/queue/KEEP-ARRIVALS-BUILD.md: per jump, thrown, asked again, savable.
//
//   node summary.mjs rows.jsonl
import { readFileSync } from "node:fs";

/** Bytes/s at each relay form's rate, from run.mjs's FORMS. */
const RATE = { CLEAN: 90e6 / 8, LTE: 50e6 / 8, LOSS: 20e6 / 8, DEEP18: 18e6 / 8 };
const FLOOR_MS = 30;

/** One downloader's records: each `landed` outcome joined to the latest delivery of its index that has none. */
export function perJump(records, jumpAt) {
  const copies = new Map();
  const out = { thrown: 0, thrownBytes: 0, againBytes: 0, savable: 0, savableBytes: 0, inHand: 0, inHandBytes: 0, landedAfter: 0 };
  for (const r of records) {
    if (r.to) {
      const list = copies.get(r.i) ?? [];
      const prev = list.at(-1);
      const c = { t: r.t, b: r.b, fate: r.to === "none" ? "thrown" : null };
      list.push(c);
      copies.set(r.i, list);
      if (c.t < jumpAt) continue;
      out.landedAfter += 1;
      if (c.fate) { out.thrown += 1; out.thrownBytes += c.b; }
      if (prev) {
        out.againBytes += c.b;
        // Keeping would have saved this crossing only if the earlier copy was thrown away unread.
        if (prev.fate === "thrown") { out.savable += 1; out.savableBytes += c.b; }
      }
    } else {
      const c = copies.get(r.i)?.findLast((x) => x.fate === null);
      if (!c) continue;
      c.fate = r.l === "forgotten" ? "thrown" : r.l;
      if (c.t < jumpAt) continue;
      if (r.l === "forgotten") { out.thrown += 1; out.thrownBytes += c.b; }
      if (r.l === "in-hand") { out.inHand += 1; out.inHandBytes += c.b; }
    }
  }
  return out;
}

const median = (xs) => { const s = [...xs].sort((a, b) => a - b); return s.length ? (s[(s.length - 1) >> 1] + s[s.length >> 1]) / 2 : NaN; };

if (import.meta.url === `file://${process.argv[1]}`) {
  const rows = readFileSync(process.argv[2], "utf8").trim().split("\n").map((l) => JSON.parse(l));
  const groups = new Map();
  for (const row of rows) {
    const key = `${row.form} ${row.cell} ${row.arm}`;
    if (!groups.has(key)) groups.set(key, []);
    if (row.error || row.void || !row.workers?.length) { groups.get(key).push(null); continue; }
    const sum = row.workers.map((w) => perJump(w, row.jumpAt)).reduce((a, b) => Object.fromEntries(Object.keys(a).map((k) => [k, a[k] + b[k]])));
    groups.get(key).push({ ...sum, jumpMs: row.jumpMs });
  }
  const kb = (b) => (b / 1000).toFixed(0);
  console.log("form cell preset | visits kept | jump ms | thrown n, KB | asked again KB | savable n, KB [per round] | in hand n, KB | savable ms at the rate | over 30 ms in rounds");
  let build = false;
  for (const [key, list] of [...groups].sort()) {
    const kept = list.filter(Boolean);
    const form = key.split(" ")[0];
    const ms = kept.map((x) => (x.savableBytes / RATE[form]) * 1000);
    const over = ms.filter((m) => m >= FLOOR_MS).length;
    const hit = median(ms) >= FLOOR_MS && over >= 2;
    build ||= hit;
    const m = (k) => median(kept.map((x) => x[k]));
    console.log(`${key} | ${list.length} ${kept.length} | ${m("jumpMs").toFixed(0)} | ${m("thrown")}, ${kb(m("thrownBytes"))} | ${kb(m("againBytes"))} | ${m("savable")}, ${kb(m("savableBytes"))} [${kept.map((x) => kb(x.savableBytes)).join(" ")}] | ${m("inHand")}, ${kb(m("inHandBytes"))} | ${median(ms).toFixed(1)} | ${over}${hit ? "  BUILD" : ""}`);
  }
  console.log(build ? "verdict: build (some cell's savable bytes take 30 ms or more at its rate in 2 rounds or more)" : "verdict: stop, today's behaviour kept (no cell's savable bytes reach 30 ms at its rate)");
}
