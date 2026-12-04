// The exact frame's latency by stage: each press of `l` from the press to *✓ Lossless*, split at the stamps the client
// already takes, three presses a load, a fresh browser context a load. lab/exact-stages/README.md
//
//   node lab/exact-stages/run.mjs DIR LOSSY_ID [--loads N] [--frames A,B,C] [--link "OPTIONS"] [--out ROWS.jsonl]
//     DIR as scripts/demo-series.sh wrote it; --link as client/viewer/demo-check.mjs takes it
import { spawn } from "node:child_process";
import { appendFileSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";

const ROOT = new URL("../..", import.meta.url).pathname;
const [dir, id] = process.argv.slice(2);
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const LOADS = Number(arg("--loads", 10));
const meta = JSON.parse(readFileSync(`${dir}/${id}.metadata.json`));
const n = meta.frameCount;
// Far apart and none the first: a press never finds its frame's neighbour decoded by the press before.
const FRAMES = arg("--frames", [Math.floor(n / 2), Math.floor(n / 4), n - 2].join(",")).split(",").map(Number);
const LINK = arg("--link");
const OUT = arg("--out");

const children = [];
const stop = () => { for (const c of children.splice(0)) try { process.kill(-c.pid, "SIGKILL"); } catch {} };
process.on("exit", stop);
const run = (cmd, args, env = {}) => {
  const child = spawn(cmd, args, { cwd: ROOT, stdio: ["ignore", "pipe", "pipe"], detached: true, env: { ...process.env, ...env } });
  children.push(child);
  return child;
};
const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  const read = (d) => { out += d; if (re.test(out)) resolve(); };
  child.stdout.on("data", read);
  child.stderr.on("data", read);
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});

const pair = run("scripts/demo-pair.sh", [dir, id], LINK ? { DIAL_PORTS: "5433 5434" } : {});
const link = LINK && run("python3", ["lab/scripts/link_impair.py", "--udp", "5433:4433", "--udp", "5434:4434", ...LINK.split(/\s+/)]);
await Promise.all([started(pair, /demo pair ready/), link && started(link, /READY/)]);

/** The label's writes and each `l` keydown, on the epoch clock the view worker's stamps use. */
function watch() {
  globalThis.__log = [];
  const epoch = (t) => performance.timeOrigin + t;
  addEventListener("keydown", (e) => e.key === "l" && globalThis.__log.push({ id: "press", t: epoch(e.timeStamp) }), true);
  addEventListener("DOMContentLoaded", () => {
    for (const id of ["quality", "status"]) {
      const el = document.getElementById(id);
      new MutationObserver(() => globalThis.__log.push({ id, t: epoch(performance.now()), text: el.hidden ? "" : el.textContent }))
        .observe(el, { childList: true, characterData: true, subtree: true, attributes: true });
    }
  });
}

async function load(browser, k) {
  const context = await browser.newContext({ viewport: { width: 1024, height: 768 } });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.addInitScript(watch);
  await page.goto("http://127.0.0.1:8765/?stages=1");
  const log = () => page.evaluate(() => globalThis.__log);
  const until = async (pred, ms) => {
    for (const end = Date.now() + ms; Date.now() < end; await page.waitForTimeout(10)) if (pred(await log())) return true;
    throw new Error(`load ${k}: timed out, ${errors.join("; ") || (await log()).findLast((e) => e.id === "status")?.text}`);
  };
  const last = (l, id) => l.findLast((e) => e.id === id)?.text ?? "";
  await until((l) => /fill \d+ ms/.test(last(l, "status")), 120000);
  await page.waitForFunction(() => globalThis.__stages);
  await page.evaluate(() => globalThis.__stages.armed);
  const labels = [];
  for (const i of FRAMES) {
    await page.locator("#slice").fill(String(i));
    await until((l) => last(l, "status").startsWith(`frame ${i + 1} of`) && last(l, "quality") === "AV1 view", 10000);
    await page.waitForTimeout(500);
    await page.keyboard.press("l");
    await until((l) => last(l, "quality").startsWith("✓ Lossless"), 30000);
    const l = await log();
    labels.push({ i, press: l.findLast((e) => e.id === "press").t, label: l.findLast((e) => e.id === "quality").t });
    await page.waitForTimeout(300);
    await page.keyboard.press("l");
    await until((l) => last(l, "quality") === "AV1 view", 10000);
  }
  const { asks } = await page.evaluate(() => globalThis.__stages.log());
  const fillMs = Number(last(await log(), "status").match(/fill (\d+) ms/)[1]);
  await context.close();
  return labels.map((p, order) => ({ load: k, order: order + 1, fillMs, link: LINK ?? "loopback", ...p, ...asks.find((a) => a.i === p.i), errors }));
}

const browser = await createRequire(import.meta.url)("playwright").chromium.launch();
for (let k = 0; k < LOADS; k++) {
  for (const row of await load(browser, k)) {
    const line = JSON.stringify(row);
    if (OUT) appendFileSync(OUT, `${line}\n`);
    console.log(line);
  }
}
await browser.close();
stop();
