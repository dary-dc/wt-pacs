// The exact frame on request against a host already running an optimal-quality series and its pair (deploy/README.md §Run it,
// the `pair` profile): the page opened, `l` pressed on frame 1, the label and the paint read; then the same with the exact
// frame's digest made wrong, which must read failed and never Lossless. client/README.md §Optimal quality, exact on request.
//
//   NODE_PATH=$(npm root -g) node lab/net-client/exact.mjs --url https://host/?series=ID[&client=C]
import { createRequire } from "node:module";
import path from "node:path";

const ROOT = new URL("../..", import.meta.url).pathname;
const arg = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : undefined; };
const asked = new URL(arg("--url"));
const SERIES = asked.searchParams.get("series");
const LOSSLESS = "✓ Lossless";
const FAILED = /^Lossless check failed/;
const failures = [];
const check = (ok, claim) => ok || failures.push(claim);

/** Each write to the label, the overlay, the status line and the button, on the page's clock (client/viewer/demo-check.mjs's). */
function watch() {
  globalThis.__log = [];
  addEventListener("DOMContentLoaded", () => {
    for (const id of ["quality", "overlay", "status", "lossless"]) {
      const el = document.getElementById(id);
      new MutationObserver(() => globalThis.__log.push({ t: performance.now(), id, text: el.hidden ? "" : el.textContent }))
        .observe(el, { childList: true, characterData: true, subtree: true, attributes: true });
    }
  });
}

/** One open: the fill awaited, `l` pressed, the label settled. `tamper`: the exact series' digest of frame 1 flipped on its way. */
async function pass(browser, tamper) {
  const context = await browser.newContext({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 });
  await context.route("**/lab/**", (route) => route.fulfill({ path: path.join(ROOT, new URL(route.request().url()).pathname) }));
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  let exactId = null;
  await page.route(/\/series\/[^/]+\/metadata$/, async (route) => {
    const id = new URL(route.request().url()).pathname.split("/")[2];
    if (id === SERIES) return route.continue();
    exactId = id;
    const response = await route.fetch();
    const meta = await response.json();
    if (tamper) meta.digests.frames[0] = meta.digests.frames[0].replace(/^./, (c) => (c === "0" ? "1" : "0"));
    await route.fulfill({ response, json: meta });
  });
  await page.addInitScript(watch);
  const opened = new URL(asked);
  opened.searchParams.set("overlay", "1");
  await page.goto(opened.href);
  const log = () => page.evaluate(() => globalThis.__log ?? []);
  const until = async (pred, ms) => {
    for (const end = Date.now() + ms; Date.now() < end; await page.waitForTimeout(50)) if (pred(await log())) return true;
    return false;
  };
  const last = (l, id) => l.findLast((e) => e.id === id)?.text ?? "";
  const filled = await until((l) => /fill \d+ ms/.test(last(l, "status")), 180_000);
  const offered = await until((l) => last(l, "lossless") !== "", 60_000);
  const pressed = await page.evaluate(() => performance.now());
  await page.keyboard.press("l");
  await until((l) => l.some((e) => e.id === "quality" && e.t > pressed && (e.text === LOSSLESS || FAILED.test(e.text))), 60_000);
  await page.waitForTimeout(500);
  const l = await log();
  await context.close();
  const labels = l.filter((e) => e.id === "quality" && e.text).map((e) => e.text).filter((t, k, a) => t !== a[k - 1]);
  const settled = l.find((e) => e.id === "quality" && e.t > pressed && (e.text === LOSSLESS || FAILED.test(e.text)));
  const at = settled ? l.indexOf(settled) : -1;
  return {
    exactId, filled, offered, labels, errors, status: last(l, "status"),
    firstPictureMs: Math.round(l.find((e) => e.id === "overlay" && e.text)?.t ?? NaN),
    losslessMs: settled ? Math.round(settled.t - pressed) : null,
    paintedWith: at < 0 ? null : l.slice(at + 1).find((e) => e.id === "overlay" && e.text)?.text ?? null,
  };
}

const browser = await createRequire(import.meta.url)("playwright").chromium.launch({
  executablePath: process.env.CHROME_PATH || undefined, args: (process.env.CHROME_ARGS ?? "").split(" ").filter(Boolean) });
try {
  const r = await pass(browser, false);
  console.log(`exact: series ${SERIES}, exact series ${r.exactId}, client ${asked.searchParams.get("client") ?? "the host's"}: first picture ` +
    `${r.firstPictureMs} ms, ${r.filled ? "filled" : "fill not reported in 180 s"}, status "${r.status}", lossless ${r.losslessMs} ms after l, ` +
    `labels ${JSON.stringify(r.labels)}, painted with "${r.paintedWith}"`);
  check(r.exactId, "the exact series' metadata never asked");
  check(r.offered, "the lossless button never offered");
  check(r.labels.includes(LOSSLESS) && r.labels.at(-1) === LOSSLESS, `the label never settled on Lossless: ${JSON.stringify(r.labels)}`);
  check(r.paintedWith?.startsWith("htj2k"), `Lossless written with ${r.paintedWith ?? "no paint"}, not the exact frame's`);
  check(r.errors.length === 0, `page errors ${JSON.stringify(r.errors)}`);
  const bad = await pass(browser, true);
  console.log(`exact, frame 1's digest made wrong: lossless ${bad.losslessMs} ms after l, labels ${JSON.stringify(bad.labels)}, painted with "${bad.paintedWith}"`);
  check(!bad.labels.includes(LOSSLESS) && FAILED.test(bad.labels.at(-1)), `a wrong digest read ${JSON.stringify(bad.labels)}, not failed`);
} catch (e) {
  failures.push(e.message);
} finally {
  await browser.close();
}
for (const f of failures) console.log(`FAIL ${f}`);
console.log(failures.length ? `exact check: ${failures.length} failing` : "exact check: the exact frame painted and checked, a wrong digest refused");
process.exit(failures.length ? 1 : 0);
