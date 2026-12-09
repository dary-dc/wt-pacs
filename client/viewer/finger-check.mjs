/**
 * A finger on the picture in headless Chromium with touch, at a phone's 412 × 915 CSS px, on a 50- and a 280-slice series
 * (the contract's grey frame each slice): one finger steps by distance, every slice in turn and one a refresh, stops when
 * lifted and at the ends; two fingers zoom with no slice moved; the finger button turns one finger into window and level;
 * a mouse drag still moves window and level; the slider or a key during a lifted flick's trail wins. client/README.md §The viewer, *Touch on the picture*
 *
 *   NODE_PATH=$(npm root -g) node client/viewer/finger-check.mjs [--shots DIR]
 */
import { execFileSync, spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { createSocket } from "node:dgram";
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const T = mkdtempSync(path.join(tmpdir(), "finger-check-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });
const i = process.argv.indexOf("--shots");
const SHOTS = i > 0 ? path.resolve(process.argv[i + 1]) : null;
if (SHOTS) mkdirSync(SHOTS, { recursive: true });

const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});
async function freeUdpPort() {
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  return port;
}

const [key, cert] = [`${T}/key.pem`, `${T}/cert.pem`];
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
const digest = readFileSync(path.join(ROOT, "client/contract/frames/grey-16.xxh3"), "utf8").trim();

/** A series of `n` grey frames, served: its page's URL. */
async function serve(n) {
  const dir = `${T}/s${n}`;
  mkdirSync(dir);
  for (let k = 0; k < n; k++) copyFileSync(path.join(ROOT, "client/contract/frames/grey-16.j2c"), `${dir}/${String(k).padStart(3, "0")}.htj2k`);
  const meta = { frameCount: n, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT", window: { center: [30000], width: [60000], function: "LINEAR" },
    digests: { algorithm: "xxh3-64", frames: Array(n).fill(digest) } };
  writeFileSync(`${dir}.json`, JSON.stringify(meta));
  execFileSync(path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/pack-series"), ["--metadata", `${dir}.json`, "--frames", dir, "--output", `${dir}.sbnd`], { stdio: "ignore" });
  const udp = await freeUdpPort();
  const server = spawn(path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/series-server"),
    ["--port", String(udp), "--bind", "127.0.0.1", "--series", `${dir}.sbnd`, "--cert-pem", cert, "--key-pem", key], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(server);
  await started(server, /transport=/);
  writeFileSync(`${dir}-transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${udp}/`, cert_sha256: hash, client: "ts" }));
  const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--series", "finger", "--metadata", `${dir}.json`, "--transport", `${dir}-transport.json`],
    { stdio: ["ignore", "pipe", "inherit"] });
  children.push(http);
  const [, port] = await started(http, /port=(\d+)/);
  return `http://127.0.0.1:${port}/?series=finger`;
}

const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
const failures = [];
const say = (ok, why) => ok || failures.push(why);

for (const n of [50, 280]) {
  const context = await browser.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
  const tab = await context.newPage();
  tab.on("pageerror", (e) => failures.push(`${n}: page error: ${e.message}`));
  await tab.goto(await serve(n));
  await tab.waitForFunction(() => /fill \d+ ms|error/.test(document.getElementById("status").textContent), null, { timeout: 60_000 });
  const cdp = await context.newCDPSession(tab);
  const touch = (type, points) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: points.map(([x, y], id) => ({ x, y, id })) });
  const slice = () => tab.$eval("#slice", (el) => Number(el.value));
  const picture = async () => createHash("sha256").update(await tab.locator("#view").screenshot({ mask: [tab.locator("#slice")] })).digest("hex");
  const shot = (name) => SHOTS && tab.screenshot({ path: path.join(SHOTS, `${n}-${name}.png`) });
  /** The slider's value once a refresh, from now: one entry a refresh, so two slices in one refresh would show as a leap. */
  const record = () => tab.evaluate(() => {
    const seen = (globalThis.__seen = []);
    const el = document.getElementById("slice");
    const tick = () => (seen.push(Number(el.value)), (globalThis.__rec = requestAnimationFrame(tick)));
    tick();
  });
  const recorded = () => tab.evaluate(() => (cancelAnimationFrame(globalThis.__rec), globalThis.__seen));
  /** Until the slice has held for 300 ms: the screen has caught up with the hand. */
  const settle = async () => {
    for (let last = -1, now = await slice(); now !== last; last = now, now = await slice()) await tab.waitForTimeout(300);
  };
  const leaps = (seen) => seen.filter((v, k) => k && Math.abs(v - seen[k - 1]) > 1).length;

  // On a touch screen the button lies in the panel a tap on the picture shows: docs/design/phone-screen.md §3.
  const press = async (control) => {
    if (!(await tab.isVisible(control))) await tab.tap("#view");
    await tab.tap(control);
  };
  say(!(await tab.isVisible("#finger")), `${n}: the finger button is shown before any tap`);
  await tab.tap("#view");
  say(await tab.isVisible("#finger") && (await tab.getAttribute("#finger", "aria-label")) === "finger: slices", `${n}: a tap did not show the finger button naming slices`);
  await tab.tap("#view");
  // A tap lifted after TAP_MS on a busy host is no tap, and a shown panel lies over the picture until its 5 s run out: wait it out.
  await tab.waitForFunction(() => getComputedStyle(document.getElementById("bar")).display === "none", null, { timeout: 10_000 });
  await shot("open");
  // The slice's number over the picture changes with the slice and its width with it: the pictures compared below are the canvas's alone.
  await tab.addStyleTag({ content: "#number { visibility: hidden; }" });
  const x = 206;
  const y0 = 300;
  const at0 = await slice();

  // A slow drag of 80 px down, 8 px a move: 10 slices; every slice is the same frame, so the picture must not change.
  const still = await picture();
  await record();
  await touch("touchStart", [[x, y0]]);
  for (let k = 1; k <= 10; k++) await touch("touchMove", [[x, y0 + 8 * k]]);
  await settle();
  await touch("touchEnd", []);
  let seen = await recorded();
  say((await slice()) === at0 + 10, `${n}: 80 px down moved to slice ${await slice()}, not ${at0 + 10}`);
  say(leaps(seen) === 0, `${n}: a slow drag leapt over a slice: ${seen.join(",")}`);
  say((await picture()) === still, `${n}: a finger's scroll changed the picture: window, level or pose moved`);
  await shot("ten-down");

  // A quick move of 30 slices in one event: each in turn, one a refresh; lifted after a few refreshes, it shows the rest and stops.
  const from = await slice();
  await record();
  await touch("touchStart", [[x, y0]]);
  await touch("touchMove", [[x, y0 + 240]]);
  await tab.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
  await touch("touchEnd", []);
  const lifted = await slice();
  await settle();
  seen = await recorded();
  say(leaps(seen) === 0, `${n}: a quick move leapt over a slice: ${seen.join(",")}`);
  say(lifted > from && lifted < from + 30, `${n}: three refreshes into a 30-slice move the slice was ${lifted} from ${from}`);
  say((await slice()) === from + 30, `${n}: after the lift the slice is ${await slice()}, not the hand's ${from + 30}`);

  // The last slice: strokes of 800 px down, the last one held, stop there and never wrap; 8 px back up is one slice.
  await record();
  const strokes = Math.ceil(((n - 1 - (await slice())) * 8) / 800) + 1;
  for (let k = 1; k <= strokes; k++) {
    await touch("touchStart", [[x, 100]]);
    for (let y = 140; y <= 900; y += 40) await touch("touchMove", [[x, y]]);
    await settle();
    if (k < strokes) await touch("touchEnd", []);
  }
  seen = await recorded();
  say(Math.max(...seen) === n - 1 && !seen.slice(seen.indexOf(n - 1)).some((v) => v < n - 2), `${n}: at the end the slices went ${seen.slice(-8).join(",")}`);
  await touch("touchMove", [[x, 892]]);
  await settle();
  say((await slice()) === n - 2, `${n}: 8 px back from the last slice is ${await slice()}, not ${n - 2}`);
  await touch("touchEnd", []);
  await shot("last");

  // Two fingers spreading: the picture zooms, no slice moves.
  const before = await picture();
  const s0 = await slice();
  await touch("touchStart", [[x, 400]]);
  await touch("touchStart", [[x, 400], [x, 500]]);
  for (let k = 1; k <= 10; k++) await touch("touchMove", [[x, 400 - 15 * k], [x, 500 + 15 * k]]);
  await settle();
  await touch("touchEnd", [[x, 650]]);
  await touch("touchMove", [[x, 800]]);
  await touch("touchEnd", []);
  await settle();
  say((await slice()) === s0, `${n}: a pinch moved the slice ${s0} to ${await slice()}`);
  say((await picture()) !== before, `${n}: a pinch left the picture as it was`);
  await shot("pinched");

  // The finger button: one finger moves window and level, no slice; back, it scrolls again.
  await press("#finger");
  say((await tab.getAttribute("#finger", "aria-label")) === "finger: window", `${n}: the button did not turn to window`);
  const lit = await picture();
  await touch("touchStart", [[x, 400]]);
  for (let k = 1; k <= 10; k++) await touch("touchMove", [[x - 10 * k, 400 + 10 * k]]);
  await touch("touchEnd", []);
  await settle();
  say((await slice()) === s0, `${n}: window and level moved the slice`);
  say((await picture()) !== lit, `${n}: window and level by a finger left the picture as it was`);
  await shot("window");
  await press("#finger");
  await touch("touchStart", [[x, 400]]);
  await touch("touchMove", [[x, 384]]);
  await touch("touchEnd", []);
  await settle();
  say((await slice()) === s0 - 2, `${n}: back to slices, 16 px up moved ${s0} to ${await slice()}`);

  // A mouse drag is window and level as before: the picture changes, the slice does not.
  const mouseBefore = await picture();
  const s1 = await slice();
  await tab.mouse.move(x, 400);
  await tab.mouse.down();
  await tab.mouse.move(x + 60, 450, { steps: 6 });
  await tab.mouse.up();
  await settle();
  say((await slice()) === s1, `${n}: a mouse drag moved the slice`);
  say((await picture()) !== mouseBefore, `${n}: a mouse drag left the picture as it was`);

  // A flick of 800 px from the first slice, lifted; five refreshes on, the slider or a key moves the slice: the trail stops there.
  const refreshes = (k) => tab.evaluate((k) => new Promise((r) => { const f = () => (--k ? requestAnimationFrame(f) : r()); requestAnimationFrame(f); }), k);
  const slider = (v) => tab.$eval("#slice", (el, v) => ((el.value = String(v)), el.dispatchEvent(new Event("input"))), v);
  for (const [input, move, to] of [["the slider", () => slider(n === 50 ? 2 : 250), n === 50 ? 2 : 250], ["the Home key", () => tab.keyboard.press("Home"), 0]]) {
    await slider(0);
    await settle();
    await touch("touchStart", [[x, 100]]);
    await touch("touchMove", [[x, 900]]);
    await touch("touchEnd", []);
    await refreshes(5);
    await move();
    await settle();
    say((await slice()) === to, `${n}: ${input} during a lifted flick's trail set ${to}, and the trail took it to ${await slice()}`);
  }
  await context.close();
}
await browser.close();
for (const f of failures) console.log(`FAIL ${f}`);
console.log(failures.length ? `finger check: ${failures.length} failed` : "finger check: ok");
process.exit(failures.length ? 1 : 0);
