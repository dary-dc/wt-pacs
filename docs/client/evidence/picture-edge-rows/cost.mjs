// The scissor's cost against its parent, interleaved (lab/order.mjs): a place-only paint (a pan of 1 px) of a 512² frame
// on a 512² canvas, and a new 4096 × 3072 frame fit into 768 × 576, each painted by the parent's paint-worker.js
// (`git show <parent>:client/paint/paint-worker.js > PARENT`) and by the checkout's, settled by the read.
//   NODE_PATH=$(npm root -g) node docs/client/evidence/picture-edge-rows/cost.mjs PARENT [rounds]
import fs from "node:fs";
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import path from "node:path";
import { order } from "../../../../lab/order.mjs";
import { SETS, make } from "../../../../client/paint/cells.mjs";
const { chromium } = createRequire(import.meta.url)("playwright");
const [parentFile, roundsArg] = process.argv.slice(2);
const ROUNDS = Number(roundsArg ?? 30);
const ISOLATED = { "Cross-Origin-Opener-Policy": "same-origin", "Cross-Origin-Embedder-Policy": "require-corp", "Cross-Origin-Resource-Policy": "same-origin" };
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../../../..");
const server = spawn("python3", ["server/dev-server.py", "--port", "0"], { cwd: ROOT, stdio: ["ignore", "pipe", "ignore"] });
process.on("exit", () => server.kill());
const port = await new Promise((r) => { let o = ""; server.stdout.on("data", (d) => { o += d; const m = /port=(\d+)/.exec(o); if (m) r(m[1]); }); });
const browser = await chromium.launch({ args: ["--no-sandbox", "--ignore-gpu-blocklist", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const stats = { ct512: make("ct512", SETS.ct512), big16: make("big16", SETS.big16) };
const pages = {};
for (const arm of ["parent", "scissor"]) {
  const ctx = await browser.newContext({ deviceScaleFactor: 1, viewport: { width: 1200, height: 900 } });
  if (arm === "parent") {
    const body = fs.readFileSync(parentFile, "utf8");
    await ctx.route("**/client/paint/paint-worker.js", (r) => r.fulfill({ body, contentType: "text/javascript", headers: ISOLATED }));
  }
  const page = await ctx.newPage();
  await page.goto(`http://127.0.0.1:${port}/client/paint/check.html`);
  await page.waitForFunction(() => globalThis.ready);
  pages[arm] = page;
}
const cases = {
  "512² pan": { set: "ct512", css: { w: 512, h: 512 }, newFrame: false, view: (k) => ({ fit: true, panX: k % 2 }) },
  "4096×3072 new frame": { set: "big16", css: { w: 768, h: 576 }, newFrame: true, view: () => ({ fit: true }) },
};
const units = Object.keys(cases).flatMap((c) => ["parent", "scissor"].map((arm) => ({ c, arm })));
const rows = [];
let k = 0;
for (let round = -1; round < ROUNDS; round++) {
  for (const u of order(units, Math.max(round, 0))) {
    const cs = cases[u.c];
    const s = SETS[cs.set];
    const st = stats[cs.set];
    const spec = { width: s.width, height: s.height, components: 1, bits: s.bits, signed: s.signed };
    const display = { voi: { center: st.p50, width: Math.max(2, st.p90 - st.p10), function: "LINEAR" }, view: cs.view(k++) };
    const t = await pages[u.arm].evaluate(([set, sp, d, css, nf]) => globalThis.time(set, sp, d, css, nf), [cs.set, spec, display, cs.css, cs.newFrame]);
    if (round >= 0) rows.push({ round, case: u.c, arm: u.arm, worker: t.worker, roundTrip: t.roundTrip, uploaded: t.uploaded });
  }
}
fs.writeFileSync(process.env.ROWS ?? "cost-rows.json", JSON.stringify(rows));
const med = (xs) => { const s = [...xs].sort((a, b) => a - b); return s.length % 2 ? s[s.length >> 1] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2; };
console.log(`SwiftShader; worker ms (message to the draw executed, settled by the read), median [min–max] of ${ROUNDS} interleaved rounds`);
for (const c of Object.keys(cases)) {
  const by = (arm) => rows.filter((r) => r.case === c && r.arm === arm).map((r) => r.worker);
  const p = by("parent"), q = by("scissor");
  const diffs = p.map((x, i) => q[i] - x);
  const span = (xs) => `${med(xs).toFixed(2)} [${Math.min(...xs).toFixed(2)}–${Math.max(...xs).toFixed(2)}]`;
  const d = [...diffs].sort((a, b) => a - b);
  const q1 = d[Math.floor(0.25 * (d.length - 1))], q3 = d[Math.ceil(0.75 * (d.length - 1))];
  console.log(`${c.padEnd(22)} parent ${span(p)}  scissor ${span(q)}  paired scissor − parent, median ${med(diffs).toFixed(3)} [IQR ${q1.toFixed(3)} to ${q3.toFixed(3)}], scissor slower in ${diffs.filter((x) => x > 0).length}/${diffs.length}`);
}
process.exit(0);
