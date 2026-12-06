// Drive a test page headless, print its log, and exit with its failure count.
// usage: NODE_PATH=$(npm root -g) node drive_page.cjs URL [timeout_ms]
const { chromium } = require("playwright");
const url = process.argv[2];
const timeoutMs = Number(process.argv[3] || 120000);
(async () => {
  const browser = await chromium.launch({
    headless: true,
    executablePath: process.env.CHROME_PATH || undefined,
    // A WebSocket cannot pin a certificate by hash, so a test cert is trusted by its key's hash here.
    args: ["--disable-background-networking"].concat(
      process.env.WTPACS_TRUST_SPKI ? [`--ignore-certificate-errors-spki-list=${process.env.WTPACS_TRUST_SPKI}`] : [],
    ),
  });
  const page = await browser.newPage();
  page.on("pageerror", (e) => process.stderr.write("[pageerror] " + e.message + "\n"));
  const T = Date.now(); const made = new Map();
  page.on("worker", async (w) => { const at = Date.now() - T; const last = await page.evaluate(() => (document.getElementById("log")?.innerText || "").trim().split("\n").slice(-1)[0]).catch(() => "?"); made.set(w, { at, last, url: w.url().replace(/\?.*/, "") }); w.once("close", () => (made.get(w).closed = Date.now() - T)); });
  await page.goto(url);
  await page.waitForFunction(() => globalThis.__wtpacsDone, null, { timeout: timeoutMs });
  const log = await page.evaluate(() => document.getElementById("log")?.innerText || "");
  // A failed or skipped check must survive the gate's `| tail -2`: name it on stderr as well.
  for (const line of log.split("\n")) if (/FAIL|threw|SKIPPED/.test(line)) process.stderr.write(line + "\n");
  let failed = await page.evaluate(() => globalThis.__wtpacsFailed ?? 1);
  // Every clause closes what it opened, so a worker still here is one a closed client left running.
  const t0 = Date.now(); const doneAt = t0 - T;
  const born = new Map();
  for (const w of page.workers()) w.once("close", () => born.set(w.url(), Date.now() - t0));
  process.stderr.write(`PROBE at done: ${page.workers().length} workers listed\n`);
  while (page.workers().length > 0 && Date.now() - t0 < Number(process.env.PROBE_MS || 60000)) await new Promise((r) => setTimeout(r, 100));
  process.stderr.write(`PROBE all gone after ${Date.now() - t0} ms: ${JSON.stringify([...born])}\n`);
  for (const w of page.workers()) process.stderr.write(`PROBE left: ${JSON.stringify(made.get(w))}\n`);
  for (const [w, m] of made) if (m.closed === undefined || m.closed > Date.now() - T - 60000) {}
  const late = [...made.values()].filter((m) => m.closed !== undefined && m.closed > doneAt);
  process.stderr.write(`PROBE closed after done (done at ${doneAt} ms): ${JSON.stringify(late)}\n`);
  const left = page.workers().map((w) => w.url().replace(/\?.*/, ""));
  console.log(`workers left running after every client closed: ${left.length}`);
  if (left.length) {
    process.stderr.write(`FAIL: ${left.length} workers outlived their closed clients: ${[...new Set(left)].join(", ")}\n`);
    failed += 1;
  }
  console.log(log);
  await browser.close();
  process.exit(failed ? 1 : 0);
})().catch((e) => {
  console.error("chrome run failed:", e.message.split("\n")[0]);
  process.exit(1);
});
