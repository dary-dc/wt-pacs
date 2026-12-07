/**
 * In-order decode and the jump, per cell, through dav1d-WASM and WebCodecs (software): each round a fresh headless
 * Chromium, the sets in a Williams row and each set's cells with its base twice (the A/A) in that round's row; every
 * frame hashed against native dav1d; rows appended as each round ends. README.md §Timed.
 *
 *   NODE_PATH=$(npm root -g) node lab/av1/qg-modality/decode.mjs --streams lab/.av1-work/qg/streams --out rows.jsonl
 *     [--sets a,b] [--rounds 8] [--first-round 0] [--mutate hash]
 */
import { spawn } from "node:child_process";
import { appendFileSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { relative } from "node:path";
import { order } from "../../order.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const ROOT = new URL("../../..", import.meta.url).pathname;
const STREAMS = relative(ROOT, arg("--streams", "lab/.av1-work/qg/streams"));
const OUT = arg("--out", "rows.jsonl");
const ROUNDS = Number(arg("--rounds", 8));
const FIRST = Number(arg("--first-round", 0));
const MUTATE = arg("--mutate", "");
const BASE = { dbt: "q8-g1-400", us: "q8-g8-400" };
const PORT = 30000 + ((Math.random() * 10000) | 0);

const index = JSON.parse(readFileSync(`${ROOT}/${STREAMS}/streams.json`, "utf8"));
const sets = [...new Set(Object.values(index).map((s) => s.set))].filter((s) => !arg("--sets") || arg("--sets").split(",").includes(s));
const unitsOf = (set) => {
  const cells = Object.entries(index).filter(([, s]) => s.set === set);
  const base = `${set}-${set.startsWith("dbts") ? BASE.dbt : BASE.us}`;
  const out = [];
  for (const dec of ["dav1d", "webcodecs"]) {
    for (const [tag, s] of cells) out.push({ name: `${tag}|${dec}`, tag, dec, s });
    out.push({ name: `${base}'|${dec}`, tag: base, dec, s: index[base], aa: true });
  }
  return out;
};

const http = spawn("python3", ["server/dev-server.py", "--port", String(PORT)], { cwd: ROOT, stdio: "ignore" });
process.on("exit", () => http.kill());
await new Promise((r) => setTimeout(r, 1000));

for (let round = FIRST; round < FIRST + ROUNDS; round++) {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto(`http://127.0.0.1:${PORT}/lab/av1/qg-modality/decode.html`);
  await page.waitForFunction(() => globalThis.ready);
  const t0 = Date.now();
  for (const set of order(sets, round)) {
    let prev = null;
    for (const u of order(unitsOf(set), round)) {
      const got = await page.evaluate((x) => globalThis.unit(x),
        { file: `/${STREAMS}/${u.s.file}`, sizes: u.s.sizes, decoder: u.dec, g: u.s.g });
      const want = u.s.hashes.map((h, i) => (MUTATE === "hash" && i === 1 ? `x${h}` : h));
      const matched = got.hashes ? got.hashes.filter((h, i) => h === want[i]).length : 0;
      const row = { round, set, cell: u.tag, aa: !!u.aa, prev, q: u.s.q, g: u.s.g, layout: u.s.layout, dec: u.dec,
        ms: got.ms ?? null, matched, frames: want.length, jump: got.jump ? { ...got.jump, matched: got.jump.hash === want[got.jump.to] } : null,
        error: got.error ?? null, version: browser.version() };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      if (got.error || matched !== want.length || !row.jump?.matched) console.error(`round ${round} ${u.name}: ${matched}/${want.length} jump ${row.jump?.matched} ${got.error ?? ""}`);
      prev = u.name;
    }
  }
  await browser.close();
  console.error(`round ${round} done, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
}
process.exit(0);
