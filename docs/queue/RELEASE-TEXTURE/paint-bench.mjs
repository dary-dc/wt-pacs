// Fix against parent, interleaved (Williams order per round), worker ms a paint on SwiftShader.
import fs from "node:fs";
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
const ROOT = "/home/user/tex";
const { order } = await import(`${ROOT}/lab/order.mjs`);
const { SETS, make } = await import(`${ROOT}/client/paint/cells.mjs`);
const { chromium } = createRequire(import.meta.url)(process.env.NODE_PATH + "/playwright");
const ROUNDS = Number(process.argv[2] ?? 16);
for (const n of ["ct512", "big16"]) make(n, SETS[n]);
const st = { ct512: make("ct512", SETS.ct512), big16: make("big16", SETS.big16) };
const server = spawn("python3", ["server/dev-server.py", "--port", "0"], { cwd: ROOT, stdio: ["ignore", "pipe", "ignore"] });
process.on("exit", () => server.kill());
const port = await new Promise((res) => { let o = ""; server.stdout.on("data", (d) => { o += d; const m = /port=(\d+)/.exec(o); if (m) res(m[1]); }); });
const browser = await chromium.launch({ headless: true, args: ["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const ISOLATED = { "Cross-Origin-Opener-Policy": "same-origin", "Cross-Origin-Embedder-Policy": "require-corp", "Cross-Origin-Resource-Policy": "same-origin" };
const pages = {};
for (const [arm, file] of [["parent", "parent-paint-worker.js"], ["fix", `${ROOT}/client/paint/paint-worker.js`]]) {
  const ctx = await browser.newContext({ viewport: { width: 1200, height: 900 } });
  const body = fs.readFileSync(file, "utf8");
  await ctx.route("**/client/paint/paint-worker.js", (r) => r.fulfill({ body, contentType: "text/javascript", headers: ISOLATED }));
  const page = await ctx.newPage();
  await page.goto(`http://127.0.0.1:${port}/client/paint/check.html`);
  await page.waitForFunction(() => globalThis.ready);
  pages[arm] = page;
}
const cells = [
  { name: "512² new frame", set: "ct512", css: { w: 512, h: 512 }, nf: true },
  { name: "4096×3072 new frame", set: "big16", css: { w: 768, h: 576 }, nf: true },
  { name: "4096×3072 window change", set: "big16", css: { w: 768, h: 576 }, nf: false },
];
const units = ["parent", "fix"];
const rows = [];
let toggle = 0;
for (let round = -1; round < ROUNDS; round++) {
  for (const arm of order(units, Math.max(round, 0))) {
    for (const c of cells) {
      const s = SETS[c.set];
      const spec = { width: s.width, height: s.height, components: 1, bits: s.bits, signed: s.signed };
      const t = st[c.set];
      const display = { voi: { center: t.p50 + (toggle++ % 2), width: Math.max(2, t.p90 - t.p10), function: "LINEAR" }, view: { fit: true } };
      const r = await pages[arm].evaluate(([set, sp, d, css, nf]) => globalThis.time(set, sp, d, css, nf), [c.set, spec, display, c.css, c.nf]);
      if (round >= 0) rows.push({ round, arm, cell: c.name, worker: r.worker });
    }
  }
}
fs.writeFileSync("timed-rows.json", JSON.stringify(rows));
const med = (v) => { const s = [...v].sort((a, b) => a - b); return s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2; };
for (const c of cells) {
  const p = rows.filter((r) => r.cell === c.name && r.arm === "parent").map((r) => r.worker);
  const f = rows.filter((r) => r.cell === c.name && r.arm === "fix").map((r) => r.worker);
  const ratios = p.map((x, i) => f[i] / x).sort((a, b) => a - b);
  const q = (k) => ratios[Math.floor(k * (ratios.length - 1))];
  console.log(`${c.name.padEnd(26)} parent ${med(p).toFixed(2)} ms  fix ${med(f).toFixed(2)} ms  fix÷parent median ${med(ratios).toFixed(3)} [IQR ${q(0.25).toFixed(3)}–${q(0.75).toFixed(3)}], ${ratios.length} rounds`);
}
process.exit(0);
