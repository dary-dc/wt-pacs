// One link cell: rounds of both arms in a Williams order, each a fill load then an asks load, one row per load.
// env: BASE, WT_URL, CERT_SHA256, WS_URL, CHROME_PATH, OUT, CELL, ROUNDS, FRAMES, ASKS
import { appendFileSync } from "node:fs";
import { createRequire } from "node:module";
import { order } from "../order.mjs";
const { chromium } = createRequire(import.meta.url)("playwright");

const { BASE, WT_URL, CERT_SHA256, WS_URL, CHROME_PATH, OUT, CELL } = process.env;
const [rounds, frames, asks] = ["ROUNDS", "FRAMES", "ASKS"].map((k) => Number(process.env[k]));
const browser = await chromium.launch({ executablePath: CHROME_PATH, headless: true });

async function load(transport, kind, round) {
  const context = await browser.newContext();
  const page = await context.newPage();
  const q = new URLSearchParams({ transport, load: kind, wt_url: WT_URL, cert: CERT_SHA256, ws_url: WS_URL, frames, asks, seed: round + 1 });
  await page.goto(`${BASE}/lab/loopback-relay/page.html?${q}`);
  await page.waitForFunction(() => globalThis.__loopbackRelay?.done, null, { timeout: 600_000 });
  const r = await page.evaluate(() => globalThis.__loopbackRelay);
  await context.close();
  return r;
}

let prev = null;
for (let round = 0; round < rounds; round++) {
  for (const arm of order(["wt", "ws"], round)) {
    for (const kind of ["fill", "asks"]) {
      const r = await load(arm, kind, round);
      const row = { cell: CELL, round, unit: arm, prev, at: new Date().toISOString(), ...r };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      console.log(CELL, round, arm, kind, r.error ?? (r.fill_ms ?? r.ask_ms?.join(",")));
    }
    prev = arm;
  }
}
await browser.close();
