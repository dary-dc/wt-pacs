// The waits of a fast scroll, telemetry off and on, this tree against its parent, interleaved: the step's record adds
// nothing to a step. docs/adr/telemetry-in-production.md §8, *The steps, timed*.
//
//   P=http://127.0.0.1:8801/ S=http://127.0.0.1:8802/ SERIES=grey256 ROUNDS=12 OUT=rows/waits.jsonl NODE_PATH=$(npm root -g) node waits.mjs
// P and S: the parent's and this tree's dev-server, each `--series-dir` of the same series.
import { appendFileSync } from "node:fs";
import { createRequire } from "node:module";
import { order } from "../order.mjs";

const env = process.env;
const ROUNDS = Number(env.ROUNDS || 12), STEPS = Number(env.STEPS || 120), EVERY_MS = Number(env.EVERY_MS || 16);
const ARMS = [["P", env.P, ""], ["S", env.S, ""], ["P+t", env.P, "&telemetry=1"], ["S+t", env.S, "&telemetry=1"]];
const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch();

// The page's clock at each `shown` event of the view worker, read beside the page's own listener: the same for both trees.
const watchShown = () => {
  globalThis.__shown = [];
  const W = globalThis.Worker;
  globalThis.Worker = class extends W {
    constructor(...a) {
      super(...a);
      this.addEventListener("message", ({ data }) => data?.kind === "event" && data.type === "shown" && globalThis.__shown.push([data.i, performance.now()]));
    }
  };
};

/** One visit: STEPS ArrowRight presses EVERY_MS apart, from 500 ms after the first picture; each step's wait until its frame's next picture. */
async function visit(url) {
  const context = await browser.newContext({ viewport: { width: 1024, height: 768 } });
  await context.addInitScript(watchShown);
  const tab = await context.newPage();
  await tab.goto(url);
  await tab.waitForFunction(() => /first picture/.test(document.getElementById("status").textContent), null, { timeout: 60_000 });
  await tab.waitForTimeout(500);
  const keys = await tab.evaluate(async ([steps, every]) => {
    const at = [];
    for (let k = 0; k < steps; k++) {
      at.push(performance.now());
      dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight" }));
      await new Promise((r) => setTimeout(r, every));
    }
    await new Promise((r) => setTimeout(r, 1000));
    return at;
  }, [STEPS, EVERY_MS]);
  const { shown, n } = await tab.evaluate(() => ({ shown: globalThis.__shown, n: Number(document.getElementById("slice").max) + 1 }));
  await context.close();
  return keys.map((at, k) => {
    const frame = (k + 1) % n;
    const next = keys[k + 1] ?? Infinity;
    const hit = shown.find(([i, t]) => i === frame && t >= at);
    return hit && hit[1] < next ? Math.round((hit[1] - at) * 10) / 10 : null;
  });
}

for (let round = 0; round < ROUNDS; round++) {
  for (const [arm, base, query] of order(ARMS, round)) {
    const waits = await visit(`${base}?series=${env.SERIES}${query}`);
    appendFileSync(env.OUT || "waits.jsonl", JSON.stringify({ t: new Date().toISOString(), round, arm, waits }) + "\n");
    const painted = waits.filter((w) => w !== null).sort((a, b) => a - b);
    console.log(round, arm, `painted ${painted.length}/${waits.length}`, `median ${painted[painted.length >> 1]}`);
  }
}
await browser.close();
