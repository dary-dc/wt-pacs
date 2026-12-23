// The demo's check: an optimal-quality series and its exact series from scripts/demo-series.sh, served by README §Demo's own
// starter (scripts/demo-pair.sh), opened as a reader would, and every claim of the demo failed by name. README.md §Demo
//
//   node client/viewer/demo-check.mjs DIR LOSSY_ID [--route av1-webcodecs|av1-dav1d] [--refuse-webcodecs] [--link "OPTIONS"] [--json]
//     DIR as demo-series.sh wrote it: ID.sbnd and ID.metadata.json for LOSSY_ID and its exactSeries
//     --refuse-webcodecs: the lab's refuseWebCodecs lever, so every frame must reach dav1d with that refusal named
//     --link: both series' sessions through one lab/scripts/link_impair.py with OPTIONS, a phone on lossy wireless
import { spawn } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = new URL("../..", import.meta.url).pathname;
const [dir, id] = process.argv.slice(2);
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const REFUSE = process.argv.includes("--refuse-webcodecs");
const ROUTE = REFUSE ? "av1-dav1d" : arg("--route", "av1-webcodecs");
const LEVERS = REFUSE ? `&opts=${encodeURIComponent(JSON.stringify({ refuseWebCodecs: true }))}` : "";
const LINK = arg("--link");
const T = mkdtempSync(path.join(tmpdir(), "demo-check-"));
const children = [];
const stop = () => { for (const c of children.splice(0)) try { process.kill(-c.pid, "SIGKILL"); } catch {} };
process.on("exit", () => { stop(); rmSync(T, { recursive: true, force: true }); });
const failures = [];
const check = (ok, claim) => ok || (failures.push(claim), false);
/** A claim the rest of a pass waits on: the check ends there. */
const must = (ok, claim) => { if (!ok) throw new Error(claim); };

const file = (name) => {
  const p = path.join(dir, name);
  if (!existsSync(p)) throw new Error(`${p} missing: run scripts/demo-series.sh ${dir}`);
  return p;
};
const lossyMeta = JSON.parse(readFileSync(file(`${id}.metadata.json`)));
const exactId = lossyMeta.exactSeries;
const exactMetaPath = file(`${exactId}.metadata.json`);
/** The frames of the groups that hold `frames`: what an on-demand view asks to show them. */
const groupsOf = (frames) => {
  const { lossy: { g = 1 } = {}, frameCount: n } = lossyMeta;
  return [...new Set(frames.map((i) => Math.floor(i / g)))].reduce((s, k) => s + Math.min(g, n - k * g), 0);
};
/** On demand, 13 steps and a jump to the last frame: the frames of the whole groups they reach. */
const ON_DEMAND = groupsOf([...Array(13).keys(), lossyMeta.frameCount - 1]);

const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  const read = (d) => { out += d; if (re.test(out)) resolve(); };
  child.stdout.on("data", read);
  child.stderr.on("data", read);
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});
// Each in its own process group, so a stop reaches the starter's servers too.
const run = (cmd, args, env = {}) => {
  const child = spawn(cmd, args, { cwd: ROOT, stdio: ["ignore", "pipe", "pipe"], detached: true, env: { ...process.env, ...env } });
  children.push(child);
  return child;
};

/** README §Demo's pair through its own starter, scripts/demo-pair.sh, from `from`: a folder holding the pair's four files. */
async function serve(from) {
  // Under --link the page dials the relay, 1000 above each server's port.
  const pair = run("scripts/demo-pair.sh", [from, id], { ...(LINK && { DIAL_PORTS: "5433 5434" }) });
  const link = LINK && run("python3", ["lab/scripts/link_impair.py", "--udp", "5433:4433", "--udp", "5434:4434", ...LINK.split(/\s+/)]);
  await Promise.all([started(pair, /demo pair ready/), link && started(link, /READY/)]);
}

/** The relay's own count of what crossed it, read as it stops. */
async function tally() {
  const relay = children.find((c) => c.spawnargs.includes("lab/scripts/link_impair.py"));
  let out = "";
  relay.stdout.on("data", (d) => (out += d));
  await new Promise((done) => (relay.once("exit", done), relay.kill("SIGTERM")));
  return out.trim().split("\n");
}

/** Each write to the label, the overlay and the status line, timed on the page's clock; the overlay is written on every paint. */
function watch() {
  globalThis.__log = [];
  addEventListener("DOMContentLoaded", () => {
    for (const id of ["quality", "overlay", "status", "lossless"]) {
      const el = document.getElementById(id);
      new MutationObserver(() => {
        const frame = Number(document.getElementById("status").textContent.match(/^frame (\d+)/)?.[1]);
        globalThis.__log.push({ t: performance.now(), id, text: el.hidden ? "" : el.textContent, frame });
      }).observe(el, { childList: true, characterData: true, subtree: true, attributes: true });
    }
  });
}

/** One reader's pass: open, scroll in order, Home, End or the slider (a jump), `l` (again on a failed check), a step away and back. */
async function pass(browser, query) {
  const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
  const errors = [];
  page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
  page.on("pageerror", (e) => errors.push(e.message));
  await page.addInitScript(watch);
  await page.goto(`http://127.0.0.1:8765/?overlay=1${LEVERS}${query}`);
  const log = () => page.evaluate(() => globalThis.__log);
  const now = () => page.evaluate(() => performance.now());
  const until = async (pred, ms = 60000) => {
    for (const end = Date.now() + ms; Date.now() < end; await page.waitForTimeout(20)) if (await pred(await log())) return true;
    return false;
  };
  const shown = (i, after) => until((l) => l.some((e) => e.id === "overlay" && e.text && e.frame === i + 1 && e.t > after), 30000);
  const n = lossyMeta.frameCount;
  const filling = !query.includes("preset=on-demand");
  const status = async () => (await log()).findLast((e) => e.id === "status")?.text;
  const arrived = async () => Number((await status())?.match(/received (\d+)/)?.[1] ?? 0);
  const ahead = [];
  /** On demand, before a step: nothing arrived from a group the steps so far have not reached. */
  const notAhead = async (shown) => {
    const k = await arrived();
    if (!filling && k > groupsOf(shown)) ahead.push(`${k} frames after frames 1 to ${shown.length}`);
  };
  if (filling) must(await until((l) => /fill \d+ ms/.test(l.findLast((e) => e.id === "status")?.text), 120000), `${query}: the fill completes in 120 s: ${await status()}`);
  must(await shown(0, 0), `${query}: frame 1 painted`);
  const steps = [];
  for (let i = 1; i < (filling ? n : Math.min(n, 13)); i++) {
    await notAhead([...Array(i).keys()]);
    const t = await now();
    await page.keyboard.press("ArrowRight");
    must(await shown(i, t), `${query}: frame ${i + 1} painted after its step`);
    steps.push(Math.round((await log()).findLast((e) => e.id === "overlay").t - t));
  }
  await notAhead([...Array(filling ? n : Math.min(n, 13)).keys()]);
  const home = await now();
  await page.keyboard.press("Home");
  must(await shown(0, home), `${query}: Home painted frame 1`);
  const before = await now();
  // On demand the far jump is the slice slider's, as a finger would make it; filled, End's, which must move the slider too.
  if (query) await page.locator("#slice").fill(String(n - 1));
  else await page.keyboard.press("End");
  must(await shown(n - 1, before), `${query}: the jump to frame ${n} painted`);
  check(await page.locator("#slice").inputValue() === String(n - 1), `${query}: the slider not at frame ${n} after the jump`);
  const jumpMs = Math.round((await log()).findLast((e) => e.id === "overlay").t - before);
  // The view worker posts its count at most every 100 ms (PROGRESS_MS, client/view/view-worker.js): read once it has come.
  const count = (l) => Number(l.findLast((e) => e.id === "status")?.text.match(/received (\d+)/)?.[1] ?? 0);
  if (!filling) await until((l) => count(l) >= ON_DEMAND, 2000);
  const atJump = count(await log());
  const pressed = await now();
  await page.keyboard.press("l");
  await until((l) => /^✓ Lossless/.test(l.findLast((e) => e.id === "quality")?.text), 30000);
  const losslessMs = Math.round((await log()).findLast((e) => e.id === "quality").t - pressed);
  const labelled = (l) => l.filter((e) => e.id === "quality");
  const buttonOnLossless = await page.locator("#lossless").isVisible();
  if (labelled(await log()).at(-1).text === FAILED) {
    const writes = labelled(await log()).length;
    await page.keyboard.press("l");
    await until((l) => labelled(l).length > writes && !/fetching/.test(labelled(l).at(-1).text), 60000);
  }
  // A slice asked exact keeps its exact frame: a step away and back paints it again, never its view.
  const away = await now();
  await page.keyboard.press("ArrowLeft");
  must(await shown(n - 2, away), `${query}: frame ${n - 1} painted after the step away`);
  const back = await now();
  await page.keyboard.press("ArrowRight");
  must(await shown(n - 1, back), `${query}: frame ${n} painted after the step back`);
  const l = await log();
  await page.close();
  const overlays = l.filter((e) => e.id === "overlay" && e.text);
  const lossless = l.findIndex((e) => e.id === "quality" && e.text === LABELS[2]);
  const received = [];
  for (const e of l.filter((e) => e.id === "status")) {
    const k = Number(e.text.match(/received (\d+)/)?.[1] ?? 0);
    while (received.length < k) received.push(Math.round(e.t));
  }
  return {
    query, errors, steps, jumpMs, losslessMs, ahead, atJump,
    labels: l.filter((e) => e.id === "quality" && e.text).map((e) => e.text).filter((t, k, a) => t !== a[k - 1]),
    firstPictureMs: Math.round(overlays[0]?.t), receivedMs: received,
    frames: Object.values(Object.fromEntries(overlays.filter((e) => !e.text.startsWith("htj2k")).map((e) => [e.frame, e.text]))),
    paintedWithLossless: lossless < 0 ? null : l.slice(lossless + 1).find((e) => e.id === "overlay")?.text,
    buttonOnLossless, paintedOnReturn: l.filter((e) => e.id === "overlay" && e.text && e.t > back).map((e) => e.text.split(" ")[0]),
    status: l.findLast((e) => e.id === "status")?.text,
  };
}

/**
 * The exact series' metadata held until the page has painted a frame, then answered (`refused`: with a frame count that is
 * not the pair's): the session dials and paints without the pair, and the lossless button waits for its check. `atOnce`:
 * answered with no wait, so a refusal settles while the session dials.
 */
async function heldPair(browser, refused, atOnce = false) {
  const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.addInitScript(watch);
  const log = () => page.evaluate(() => globalThis.__log ?? []);
  const painted = (l) => l.some((e) => ["overlay", "quality"].includes(e.id) && e.text);
  const offered = (l) => l.some((e) => e.id === "lossless" && e.text);
  let releasedAt = null;
  let placeHeld = null;
  await page.route(`**/series/${exactId}/metadata`, async (route) => {
    for (const end = Date.now() + 15000; !atOnce && Date.now() < end && !painted(await log()); ) await page.waitForTimeout(20);
    [releasedAt, placeHeld] = await page.evaluate(() => [performance.now(), document.body.classList.contains("paired")]);
    const meta = JSON.parse(readFileSync(exactMetaPath));
    if (refused) meta.frameCount += 1;
    await route.fulfill({ contentType: "application/json", body: JSON.stringify(meta) });
  });
  await page.goto(`http://127.0.0.1:8765/?overlay=1${LEVERS}`);
  const settled = (l) => releasedAt !== null && (refused ? l.some((e) => e.id === "status" && /error: refused/.test(e.text)) : offered(l));
  for (const end = Date.now() + 60000; Date.now() < end && !settled(await log()); ) await page.waitForTimeout(20);
  if (refused) await page.waitForTimeout(2000);
  const l = await log();
  const held = l.filter((e) => e.t < releasedAt);
  const r = { paintedHeld: painted(held), offeredHeld: offered(held), offered: offered(l), placeHeld, status: l.findLast((e) => e.id === "status")?.text,
    slider: await page.locator("#slice").isVisible(), errors };
  await page.unrouteAll({ behavior: "ignoreErrors" });
  await page.close();
  return r;
}

const LABELS = ["AV1 view", "AV1 view · fetching lossless…", "✓ Lossless", "AV1 view", "✓ Lossless"];
const FAILED = "Lossless check failed · AV1 view shown";
const routeOf = (overlay) => overlay.match(/^(\S+)( after WebCodecs refused: (.*?))? · ([\d.]+) KB · decode ([\d.]+) ms/);

function judge(r) {
  // The label and the overlay are written by one paint, the label first: the overlay after it names what was painted.
  check(r.paintedWithLossless?.startsWith("htj2k"), `${r.query}: Lossless written with ${r.paintedWithLossless ?? "no paint"}, not the exact frame's`);
  check(!r.buttonOnLossless, `${r.query}: the lossless button shown on a lossless slice`);
  check(r.ahead.length === 0, `${r.query}: on demand, frames arrived from a group no step had reached: ${r.ahead.join("; ")}`);
  check(r.errors.length === 0, `${r.query}: console errors ${JSON.stringify(r.errors)}`);
  for (const f of r.frames) {
    const m = routeOf(f);
    check(m?.[1] === ROUTE, `${r.query}: a frame decoded by ${m?.[1]}, not ${ROUTE}: ${f}`);
    check(m?.[1] !== "av1-dav1d" || m[3], `${r.query}: dav1d without WebCodecs' refusal named: ${f}`);
    check(!REFUSE || /refuseWebCodecs/.test(m?.[3]), `${r.query}: the lab's refusal not named: ${f}`);
  }
}

const browser = await createRequire(import.meta.url)("playwright").chromium.launch();
const report = { id, exactId, passes: [] };
try {
  await serve(dir);
  for (const query of ["", "&preset=on-demand"]) {
    const r = await pass(browser, query);
    judge(r);
    check(JSON.stringify(r.labels) === JSON.stringify(LABELS), `${query}: the label ran ${JSON.stringify(r.labels)}, not ${JSON.stringify(LABELS)}`);
    check(r.paintedOnReturn.length > 0 && r.paintedOnReturn.every((route) => route.startsWith("htj2k")), `${query}: back on the slice asked exact, painted ${r.paintedOnReturn.join()}`);
    if (query) {
      check(r.atJump === ON_DEMAND, `${query}: on demand, 13 steps and a jump asked the whole groups, ${ON_DEMAND} frames, not ${r.atJump}: ${r.status}`);
    }
    report.passes.push(r);
  }
  if (LINK) report.link = await tally();
  stop();
  // The exact frame's digest made wrong: the label must say the check failed, and never Lossless.
  const bad = JSON.parse(readFileSync(exactMetaPath));
  const last = bad.digests.frames.length - 1;
  bad.digests.frames[last] = bad.digests.frames[last].replace(/^./, (c) => (c === "0" ? "1" : "0"));
  for (const f of [`${id}.sbnd`, `${id}.metadata.json`, `${exactId}.sbnd`]) symlinkSync(path.resolve(file(f)), `${T}/${f}`);
  writeFileSync(`${T}/${exactId}.metadata.json`, JSON.stringify(bad));
  await serve(T);
  const r = await pass(browser, "&preset=on-demand");
  // The pass's second `l` lands on the failed label, so it asks again (the retry) and fails again; away and back, the view stays labelled failed.
  const RETRIED = [LABELS[0], LABELS[1], FAILED, LABELS[1], FAILED, LABELS[0], FAILED];
  check(JSON.stringify(r.labels) === JSON.stringify(RETRIED), `a wrong digest, \`l\` and its retry: the label ran ${JSON.stringify(r.labels)}, not ${JSON.stringify(RETRIED)}`);
  report.tampered = r.labels;
  stop();
  await serve(dir);
  const held = await heldPair(browser, false);
  check(held.paintedHeld, `the pair held: no frame painted before its metadata came, so the paint waited for it: ${held.status}`);
  check(held.placeHeld, "the pair held: the lossless button's place not kept before its check, so the phone's bar would move after the first picture");
  check(!held.offeredHeld && held.offered, `the pair held: ${held.offeredHeld ? "the lossless button offered before its check" : "the lossless button never offered after it"}`);
  const refused = await heldPair(browser, true);
  check(refused.paintedHeld && !refused.offered && refused.slider && /error: refused: exact series .* has \d+ frames/.test(refused.status),
    `a refused pair: painted ${refused.paintedHeld}, the lossless button offered ${refused.offered}, the slider shown ${refused.slider}, status ${refused.status}`);
  check(!refused.errors.length, `a refused pair: uncaught ${JSON.stringify(refused.errors)}`);
  // Answered before the dial ends: the refusal is still the status line's, and nothing is left uncaught.
  const early = await heldPair(browser, true, true);
  check(!early.offered && early.slider && /error: refused: exact series .* has \d+ frames/.test(early.status) && !early.errors.length,
    `a pair refused while the session dials: the lossless button offered ${early.offered}, the slider shown ${early.slider}, status ${early.status}, uncaught ${JSON.stringify(early.errors)}`);
  report.held = { held, refused, early };
} catch (e) {
  failures.push(e.message);
} finally {
  await browser.close();
  stop();
}
if (process.argv.includes("--json")) console.log(JSON.stringify(report));
else {
  for (const r of report.passes) {
    const kb = r.frames.reduce((s, f) => s + Number(routeOf(f)?.[4] ?? 0), 0);
    console.log(`${id}${r.query || " (fill)"}: first picture ${r.firstPictureMs} ms, ${r.receivedMs.length} frames by ${r.receivedMs.at(-1)} ms, ` +
      `${kb.toFixed(0)} KB over ${r.frames.length} frames painted, jump ${r.jumpMs} ms, lossless ${r.losslessMs} ms`);
  }
}
for (const line of report.link ?? []) console.log(`link: ${line}`);
for (const f of failures) console.log(`FAIL ${f}`);
console.log(failures.length ? `demo check: ${failures.length} failed` : `demo check: ${id} passed`);
process.exit(failures.length ? 1 : 0);
