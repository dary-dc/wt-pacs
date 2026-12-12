// The element path's rules in the product's page, headless Chromium, on a synthetic 4:2:0 view and its exact series:
// the canvas up while paused and down while playing, the labels, E1 (never seeked onto a slice shown exact), E4 and E6
// (every pause settled on a frame's middle, the page's or not; a seek not the page's settled), and with the switch off no
// element module loaded; then `?play=element-seek`'s clock (the video never plays, no exact slice sought).
// docs/design/us-element-play.md §2.3, §7
//
//   NODE_PATH=$(npm root -g) node lab/element/paths/rules.mjs      needs ingest/tools.sh's build and pack-series
import { execFileSync, spawn } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = new URL("../../..", import.meta.url).pathname;
const BUILD = process.env.INGEST_BUILD ?? path.join(ROOT, "ingest/.build");
const T = mkdtempSync(path.join(tmpdir(), "element-rules-"));
const [N, W, H, FPS] = [24, 160, 120, 10];
let pair = null;
process.on("exit", () => (pair && process.kill(-pair.pid, "SIGTERM"), rmSync(T, { recursive: true, force: true })));
let failed = 0;
const check = (ok, what) => ok || (failed++, console.error(`FAIL ${what}`));

/** A moving ramp, each frame distinct, 8-bit grey. */
const set = path.join(T, "set");
mkdirSync(set);
for (let i = 0; i < N; i++) {
  const px = Buffer.alloc(W * H);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) px[y * W + x] = (x * 2 + y + i * 9) % 256;
  writeFileSync(path.join(set, `${String(i).padStart(3, "0")}.raw`), px);
  writeFileSync(path.join(set, `${String(i).padStart(3, "0")}.sha256`), `${createHash("sha256").update(px).digest("hex")}\n`);
}
writeFileSync(path.join(set, "metadata.json"), JSON.stringify({ frameCount: N, width: W, height: H, channels: 1, bitsStored: 8, signed: false, min: 0, max: 255, frameTimeMs: 1000 / FPS }));
const series = path.join(T, "series");
mkdirSync(series);
for (const [id, more] of [["ramp", ["--codec", "htj2k"]], ["ramp-e8", ["--lossy", "8", "8", "--grey8", "420", "--exact-series", "ramp"]]]) {
  execFileSync(process.env.PYTHON ?? "python3", [path.join(ROOT, "lab/av1/tools/ingest_coded.py"), BUILD, set, path.join(T, id), "--jobs", "2", ...more], { stdio: ["ignore", "ignore", "inherit"] });
  execFileSync(path.join(ROOT, "target/release/pack-series"), ["--metadata", path.join(T, id, "metadata.json"), "--frames", path.join(T, id), "--output", path.join(series, `${id}.sbnd`)], { stdio: "ignore" });
  execFileSync("cp", [path.join(T, id, "metadata.json"), path.join(series, `${id}.metadata.json`)]);
}
pair = spawn("bash", [path.join(ROOT, "scripts/demo-pair.sh"), series, "ramp-e8"], { cwd: ROOT, stdio: ["ignore", "pipe", "inherit"], detached: true });
await new Promise((resolve, reject) => {
  let said = "";
  pair.stdout.on("data", (d) => ((said += d), /demo pair ready/.test(said) && resolve()));
  pair.once("exit", (c) => reject(new Error(`demo-pair.sh exited ${c}: ${said}`)));
});

const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch({ args: ["--autoplay-policy=no-user-gesture-required"] });
const tab = await browser.newPage({ viewport: { width: 800, height: 600 } });
tab.on("pageerror", (e) => check(false, `page error: ${e.message}`));
const state = () => tab.evaluate((fps) => {
  const v = document.getElementById("element");
  return { covered: document.body.classList.contains("covered"), quality: document.getElementById("quality").textContent,
    number: document.getElementById("number").textContent, lossless: !document.getElementById("lossless").hidden,
    paused: v?.paused, at: v && v.currentTime * fps, seeks: globalThis.__seeks?.length };
}, FPS);
const settle = (ms = 400) => tab.waitForTimeout(ms);
const middle = (at) => Math.abs((at % 1) - 0.5) < 0.05;

/** With the switch off, the incumbent: no video, none of the element's modules fetched. */
await tab.goto("http://127.0.0.1:8765/");
await tab.waitForFunction(() => document.getElementById("quality").textContent === "AV1 view", null, { timeout: 30000 });
const loaded = await tab.evaluate(() => performance.getEntriesByType("resource").map((e) => e.name).filter((u) => /element|fmp4/.test(u)));
check(!(await tab.$("#element")) && loaded.length === 0, `switch off: no video, no element module (loaded: ${loaded})`);

/** Opened with the switch, paused: the canvas up, labelled as the view. */
await tab.goto("http://127.0.0.1:8765/?play=element");
await tab.waitForFunction(() => document.getElementById("quality").textContent === "AV1 view", null, { timeout: 30000 });
await tab.evaluate(() => {
  const v = document.getElementById("element");
  globalThis.__seeks = [];
  v.addEventListener("seeking", () => __seeks.push(v.currentTime));
});
let s = await state();
check(s.covered && s.paused, "open: paused, the canvas up");

/** Playing: the canvas down, the label claims nothing, no lossless button, whatever the worker paints meanwhile (an invert). */
await tab.keyboard.press(" ");
await settle(300);
await tab.evaluate(() => {
  const v = document.getElementById("element");
  globalThis.__labels = [];
  new MutationObserver(() => !v.paused && __labels.push(document.getElementById("quality").textContent))
    .observe(document.getElementById("quality"), { childList: true, characterData: true, subtree: true });
});
for (let k = 0; k < 4; k++) (await tab.keyboard.press("i"), await settle(60));
s = await state();
const labels = await tab.evaluate(() => [...new Set(__labels)]);
check(!s.covered && s.quality === "AV1 video · not checked" && !s.lossless, `playing: canvas down, the video's label, no button (${JSON.stringify(s)})`);
check(labels.every((l) => l === "AV1 video · not checked"), `playing: no other label, the worker painting meanwhile (${labels})`);

/** E4: the page's pause settles on the frame it stopped on, sought to its middle, the canvas up and labelled the view. */
await tab.keyboard.press(" ");
await settle();
s = await state();
check(s.covered && s.quality === "AV1 view" && middle(s.at) && s.number === `${Math.floor(s.at) + 1} / ${N}`, `pause: covered, the view, at a frame's middle (${JSON.stringify(s)})`);

/** E1: a slice shown exact is drawn again with no seek; any other is sought. */
await tab.keyboard.press("l");
await tab.waitForFunction(() => document.getElementById("quality").textContent === "✓ Lossless", null, { timeout: 10000 }).catch(() => {});
const exactAt = (await state()).number;
check((await state()).quality === "✓ Lossless", "the press: lossless on the canvas");
await tab.keyboard.press("ArrowRight");
await settle();
const off = await state();
check(off.quality === "AV1 view", "stepped off the exact slice: the view");
await tab.keyboard.press("ArrowLeft");
await settle();
s = await state();
check(s.quality === "✓ Lossless" && s.number === exactAt && s.seeks === off.seeks, `back on the exact slice: lossless, no seek (${JSON.stringify(s)}, ${off.seeks} before)`);

/** E6: a pause the page did not start (a media key's) is settled like the page's. */
await tab.keyboard.press(" ");
await settle(500);
await tab.evaluate(() => document.getElementById("element").pause());
await settle();
s = await state();
check(s.covered && s.quality !== "AV1 video · not checked" && middle(s.at), `a pause not the page's: covered, settled at a frame's middle (${JSON.stringify(s)})`);

/** E5's counter-case: a play the page did not start (a media key's) takes the canvas down and the label with it. */
await tab.evaluate(() => document.getElementById("element").play());
await settle(300);
s = await state();
check(!s.covered && s.quality === "AV1 video · not checked", `a play not the page's: canvas down, the video's label (${JSON.stringify(s)})`);
await tab.evaluate(() => document.getElementById("element").pause());
await settle();

/** E6: a seek the page did not start, while paused, names the slice under the hand. */
await tab.evaluate((fps) => (document.getElementById("element").currentTime = 17.5 / fps), FPS);
await settle();
s = await state();
check(s.covered && s.number === `18 / ${N}`, `a seek not the page's: settled on its frame (${JSON.stringify(s)})`);

/** E2's picture: the canvas holds the paused video's own frame, the same picture as the video under it within a few levels. */
const box = await tab.evaluate(() => {
  const r = document.getElementById("view").getBoundingClientRect();
  return { x: r.x, y: r.y, width: r.width, height: r.height };
});
const shot = async () => (await tab.screenshot({ clip: box })).toString("base64");
const canvasShot = await shot();
await tab.evaluate(() => document.body.classList.remove("covered"));
await settle(100);
const videoShot = await shot();
await tab.evaluate(() => document.body.classList.add("covered"));
const diff = await tab.evaluate(async ([a, b]) => {
  const px = async (b64) => {
    const img = Object.assign(new Image(), { src: `data:image/png;base64,${b64}` });
    await img.decode();
    const g = Object.assign(document.createElement("canvas"), { width: img.width, height: img.height }).getContext("2d");
    g.drawImage(img, 0, 0);
    return g.getImageData(0, 0, img.width, img.height).data;
  };
  const [p, q] = await Promise.all([px(a), px(b)]);
  let sum = 0;
  for (let k = 0; k < p.length; k += 4) sum += Math.abs(p[k] - q[k]);
  return sum / (p.length / 4);
}, [canvasShot, videoShot]);
check(diff < 3, `the canvas paints the paused video's frame: mean difference ${diff.toFixed(2)} levels, under 3 (a slice off is about 9)`);

/** `?play=element-seek`: the video never plays; our clock seeks it a frame a period, the canvas down, the arm named first. */
await tab.goto("http://127.0.0.1:8765/?play=element-seek");
await tab.waitForFunction(() => document.getElementById("quality").textContent === "AV1 view", null, { timeout: 30000 });
await tab.evaluate(() => {
  const v = document.getElementById("element");
  globalThis.__seeks = [];
  globalThis.__played = false;
  v.addEventListener("seeking", () => __seeks.push(v.currentTime));
  v.addEventListener("play", () => (__played = true));
});
const cine = () => tab.evaluate(() => document.getElementById("cine").textContent);
s = await state();
const said = await tab.evaluate(() => document.getElementById("status").textContent);
check(s.covered && s.paused && said.startsWith("play element by seeks"), `seek arm, open: paused, covered, named first (${said.slice(0, 40)})`);
await tab.keyboard.press(" ");
await settle(1000);
s = await state();
check(!s.covered && s.paused && s.quality === "AV1 video · not checked" && s.seeks >= 6 && (await cine()) === "❚❚",
  `seek arm, playing: the video paused, sought a frame a period, canvas down, the video's label (${JSON.stringify(s)})`);
await tab.keyboard.press(" ");
await settle();
s = await state();
check(s.covered && s.quality === "AV1 view" && middle(s.at) && s.number === `${Math.floor(s.at) + 1} / ${N}` && (await cine()) === "▶",
  `seek arm, stopped: covered, the view, at a frame's middle (${JSON.stringify(s)})`);

/** E1 by our clock: a slice shown exact is never sought while the clock plays a whole loop; the video never plays. */
await tab.keyboard.press("l");
await tab.waitForFunction(() => document.getElementById("quality").textContent === "✓ Lossless", null, { timeout: 10000 }).catch(() => {});
const exactSlice = Number((await state()).number.split(" ")[0]) - 1;
check((await state()).quality === "✓ Lossless", "seek arm: the press, lossless on the canvas");
const before = (await state()).seeks;
await tab.keyboard.press(" ");
await settle((N / FPS) * 1000 + 500);
const sought = await tab.evaluate((k) => __seeks.slice(k), before);
check(sought.length >= N / 2 && sought.every((t) => Math.floor(t * FPS) !== exactSlice) && !(await tab.evaluate(() => __played)),
  `seek arm, a loop: ${sought.length} seeks, none onto exact slice ${exactSlice}, no play`);

/** A step while the clock plays stops it, as a pause on the element arm does. */
await tab.keyboard.press("ArrowRight");
await settle();
s = await state();
check(s.covered && s.quality !== "AV1 video · not checked" && (await cine()) === "▶", `seek arm, a step while playing: stopped, covered (${JSON.stringify(s)})`);

await browser.close();
console.log(failed ? `element rules: ${failed} claims fail` : "element rules: every claim holds");
process.exit(failed ? 1 : 0);
