// Review probe: the draw's cost with a fresh WebGL2 context a run (as written) against one context kept for the page, interleaved.
import { spawn } from "node:child_process";
import { mkdtempSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join } from "node:path";
const ROOT = new URL("../..", import.meta.url).pathname, TOKEN = "hwcost-review-token-0123456789";
const rounds = process.argv[2] ?? 3, out = process.argv[3];
const work = mkdtempSync(join(tmpdir(), "glprobe-"));
const host = spawn("python3", [join(ROOT, "lab/devices/collector.py"), "--studies", work, "--wt", work, "--out", join(work, "rows"),
  "--host", "127.0.0.1", "--port", "0"], { env: { ...process.env, DEVICES_TOKEN: TOKEN }, stdio: ["ignore", "pipe", "inherit"] });
process.on("exit", () => host.kill());
const port = await new Promise((r) => host.stdout.on("data", (c) => { const m = /port=(\d+)/.exec(c); if (m) r(m[1]); }));
const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const context = await browser.newContext();
await context.addCookies([{ name: "t", value: TOKEN, url: `http://127.0.0.1:${port}` }]);
const page = await context.newPage();
await page.goto(`http://127.0.0.1:${port}/lab/devices/hwcost-glprobe.html?rounds=${rounds}&arms=prefer-software,prefer-software~sharedgl`);
await page.waitForSelector("body[data-done]", { timeout: 1800 * 1000 });
console.log((await page.textContent("#log")).trim());
const rows = readdirSync(join(work, "rows")).flatMap((f) => readFileSync(join(work, "rows", f), "utf8").trim().split("\n"));
if (out) writeFileSync(out, rows.join("\n") + "\n");
await browser.close(); process.exit(0);
