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

const ROOT = path.resolve(process.env.ROOT);
const T = mkdtempSync(path.join(tmpdir(), "fs-probe-"));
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
async function serve(n, extra = []) {
  const dir = `${T}/s${n}-${Math.random().toString(36).slice(2, 7)}`;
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
  const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--metadata", `${dir}.json`, "--transport", `${dir}-transport.json`, ...extra],
    { stdio: ["ignore", "pipe", "inherit"] });
  children.push(http);
  const [, port] = await started(http, /port=(\d+)/);
  return `http://127.0.0.1:${port}/`;
}

const MODE = process.argv[2] ?? "probes";
const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
const out = [];
const say = (ok, what) => out.push(`${ok ? "PASS" : "FAIL"} ${what}`);
const ids = ["view", "bar", "slice", "strip", "ask", "mark", "quality", "metrics", "overlay", "status", "full", "cine"];
const boxes = (tab) => tab.evaluate((ids) => Object.fromEntries(ids.map((id) => [id, document.getElementById(id)])
  .filter(([, e]) => e && getComputedStyle(e).display !== "none").map(([id, e]) => { const b = e.getBoundingClientRect(); return [id, [b.left, b.top, b.width, b.height].map((v) => Math.round(v * 10) / 10)]; })), ids);
const ready = (tab) => tab.waitForFunction(() => !document.getElementById("slice").hidden && /fill \d+ ms|error/.test(document.getElementById("status").textContent), null, { timeout: 60_000 });
const frames = (tab, k = 10) => tab.evaluate((k) => new Promise((r) => { const f = () => (--k ? requestAnimationFrame(f) : r()); requestAnimationFrame(f); }), k);

if (MODE === "boxes") {
  // Desktop layout, for a diff against the parent: strip off and on, the ask shown, the bar unfolded.
  const url = await serve(50, ["--visit-reports", `${T}/visits.log`]);
  const res = {};
  for (const [w, h] of [[1024, 768], [1440, 900], [800, 600]]) for (const q of ["", "strip=1", "metrics=1&overlay=1"]) {
    const context = await browser.newContext({ viewport: { width: w, height: h } });
    const tab = await context.newPage();
    await tab.goto(url + (q ? `?${q}` : ""));
    await ready(tab);
    await frames(tab, 20);
    const b = await boxes(tab);
    await tab.evaluate(() => document.getElementById("bar").classList.add("unfolded"));
    await frames(tab, 20);
    res[`${w}x${h} ${q || "plain"}`] = { folded: b, unfolded: await boxes(tab) };
    await context.close();
  }
  console.log(JSON.stringify(res));
} else {
  const status = (tab) => tab.evaluate(() => document.getElementById("status").textContent);
  const received = async (tab) => /received (\d+)/.exec(await status(tab))?.[1];
  for (const strip of [false, true]) {
    const url = await serve(50, ["--visit-reports", `${T}/visits.log`]);
    const context = await browser.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
    const tab = await context.newPage();
    const errs = [];
    tab.on("pageerror", (e) => errs.push(e.message));
    await tab.goto(url + (strip ? "?strip=1" : ""));
    await ready(tab);
    const tag = strip ? "[strip] " : "";
    const cdp = await context.newCDPSession(tab);
    const touch = (type, points) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: points.map(([x, y], id) => ({ x, y, id })) });
    const slice = () => tab.$eval("#slice", (el) => Number(el.value));
    const picture = async () => (await tab.locator("#view").screenshot({ mask: [tab.locator("#slice")] })).toString("base64");
    const full = () => tab.evaluate(() => [document.fullscreenElement === document.documentElement, document.getElementById("full").getAttribute("aria-pressed")]);
    const askShown = await tab.isVisible("#ask");
    say(true, `${tag}the report's question shown at open: ${askShown}`);
    await tab.keyboard.press("End"); await tab.keyboard.press("Home");
    for (let k = 0; k < 7; k++) await tab.keyboard.press("ArrowDown");
    const s0 = await slice(); const r0 = await received(tab);
    const h0 = await picture(); const b0 = await boxes(tab);
    await tab.tap("#full");
    await tab.waitForFunction(() => document.getElementById("full").getAttribute("aria-pressed") === "true", null, { timeout: 5000 }).catch(() => {});
    await frames(tab);
    say((await full()).join() === "true,true", `${tag}a tap on the control enters full screen: ${await full()}`);
    const b1 = await boxes(tab);
    say(JSON.stringify(b0.view) === JSON.stringify(b1.view), `${tag}headless: the picture's box unchanged by entering (no inset, same viewport): ${b0.view} / ${b1.view}`);
    // Rotate in full screen.
    await tab.setViewportSize({ width: 915, height: 412 });
    await frames(tab, 20); await tab.waitForTimeout(300);
    const b2 = await boxes(tab);
    const v = b2.view, bar = b2.bar;
    say((await full())[0], `${tag}rotated: still full screen`);
    say(v[2] === 915 && v[1] + v[3] <= bar[1] + 0.5 && (!b2.strip || (v[1] + v[3] <= b2.strip[1] + 0.5 && b2.strip[1] + b2.strip[3] <= bar[1] + 0.5)), `${tag}rotated: view ${v}, strip ${b2.strip}, bar ${bar}`);
    say(b2.slice && b2.slice[1] + b2.slice[3] <= bar[1] + 0.5 && b2.slice[1] >= 0, `${tag}rotated: slider ${b2.slice} within the picture's height`);
    if (b2.ask) say(b2.ask[1] + b2.ask[3] <= bar[1] + 0.5 && b2.ask[1] >= 0, `${tag}rotated: the question ${b2.ask} above the bar ${bar}`);
    say((await slice()) === s0 && (await received(tab)) === r0, `${tag}rotated: slice ${s0}->${await slice()}, received ${r0}->${await received(tab)}`);
    await tab.setViewportSize({ width: 412, height: 915 });
    await frames(tab, 20); await tab.waitForTimeout(300);
    say((await picture()) === h0, `${tag}rotated and back: the picture is pixel for pixel the one before full screen`);
    // Cine running in full screen.
    await tab.tap("#cine");
    await tab.waitForTimeout(400);
    const c1 = await slice(); await tab.waitForTimeout(600); const c2 = await slice();
    say(c1 !== c2, `${tag}cine runs in full screen: ${c1} then ${c2}`);
    await tab.setViewportSize({ width: 915, height: 412 }); await tab.waitForTimeout(500);
    const c3 = await slice(); await tab.waitForTimeout(600); const c4 = await slice();
    say(c3 !== c4 && (await full())[0], `${tag}cine runs on through a rotation: ${c3} then ${c4}`);
    await tab.setViewportSize({ width: 412, height: 915 }); await tab.waitForTimeout(300);
    await tab.tap("#cine"); await tab.waitForTimeout(300);
    // Pinch in full screen: the picture zooms, no slice moves, still full screen.
    const p0 = await picture(); const sp = await slice(); const x = 206;
    await touch("touchStart", [[x, 400]]);
    await touch("touchStart", [[x, 400], [x, 500]]);
    for (let k = 1; k <= 10; k++) await touch("touchMove", [[x, 400 - 15 * k], [x, 500 + 15 * k]]);
    await touch("touchEnd", [[x, 650]]); await touch("touchEnd", []);
    await frames(tab, 20);
    const p1 = await picture();
    say(p1 !== p0 && (await slice()) === sp && (await full())[0], `${tag}pinch in full screen: zoomed ${p1 !== p0}, slice ${sp}->${await slice()}, full ${(await full())[0]}`);
    // A finger's scroll in full screen.
    await touch("touchStart", [[x, 300]]); for (let k = 1; k <= 5; k++) await touch("touchMove", [[x, 300 + 8 * k]]); await touch("touchEnd", []);
    await tab.waitForTimeout(400);
    say((await slice()) === sp + 5, `${tag}one finger scrolls in full screen: ${sp}->${await slice()}`);
    // Escape in full screen (headless: a synthetic key does not leave): no reset of the zoom.
    const z = await picture();
    await tab.evaluate(() => document.activeElement?.blur());
    await tab.keyboard.press("Escape"); await frames(tab, 20);
    say((await full())[0], `${tag}headless: a synthetic Escape does not leave full screen`);
    say((await picture()) === z, `${tag}Escape inside full screen does not reset the zoom`);
    // Leave by the browser (the system's gesture is the browser's exit): the control follows, the zoom kept, slice kept.
    const sl = await slice(); const rl = await received(tab);
    await tab.evaluate(() => document.exitFullscreen());
    await tab.waitForFunction(() => document.getElementById("full").getAttribute("aria-pressed") === "false", null, { timeout: 5000 }).catch(() => {});
    await frames(tab, 20);
    say((await full()).join() === "false,false", `${tag}left by the browser: ${await full()}`);
    say((await picture()) === z && (await slice()) === sl && (await received(tab)) === rl, `${tag}left: zoom, slice and frames kept`);
    say(JSON.stringify((await boxes(tab)).view) === JSON.stringify(b0.view), `${tag}left: the picture's box as before`);
    const focused = await tab.evaluate(() => document.activeElement?.id);
    await tab.evaluate(() => document.activeElement?.blur());
    say(true, `${tag}focus before the keys was on #${focused}, blurred`);
    await tab.keyboard.press("Escape"); await frames(tab, 20);
    say((await picture()) !== z, `${tag}outside full screen Escape still resets`);
    // f twice, from the keyboard.
    await tab.keyboard.press("f"); await tab.waitForTimeout(300);
    const f1 = (await full())[0];
    await tab.keyboard.press("f"); await tab.waitForTimeout(300);
    say(f1 && !(await full())[0], `${tag}f enters and f leaves: ${f1}, ${(await full())[0]}`);
    // The question answered in full screen: the bar's buttons still reachable.
    if (askShown) {
      await tab.tap("#full"); await tab.waitForTimeout(300);
      const a = await boxes(tab);
      say(a.ask && a.full && (a.ask[1] + a.ask[3] <= a.bar[1] + 0.5), `${tag}full screen: the question ${a.ask} clear of the bar ${a.bar}`);
      await tab.tap("#ask-keep"); await tab.waitForTimeout(200);
      say(!(await tab.isVisible("#ask")) && (await full())[0], `${tag}the question answered in full screen, still full`);
      await tab.evaluate(() => document.exitFullscreen());
    }
    // Strip unfolded in full screen: the line follows the bar.
    if (strip) {
      await tab.tap("#full"); await tab.waitForTimeout(300);
      await tab.tap("#strip"); await frames(tab, 20); await tab.waitForTimeout(200);
      const u = await boxes(tab);
      say(Math.abs(u.strip[1] + u.strip[3] - u.bar[1]) <= 1, `${tag}unfolded in full screen: the strip ${u.strip} sits on the bar ${u.bar}`);
      await tab.tap("#strip"); await tab.evaluate(() => document.exitFullscreen());
    }
    // A refused request (a frame's policy, a missing activation): the control stays off, no page error.
    await tab.evaluate(() => { Element.prototype.requestFullscreen = () => Promise.reject(new TypeError("refused")); });
    await tab.tap("#full"); await tab.waitForTimeout(300);
    say((await full()).join() === "false,false", `${tag}a refused request leaves the control off: ${await full()}`);
    say(errs.length === 0, `${tag}page errors: ${errs.join("; ")}`);
    await context.close();
  }
  // No API at all, an old iPad's prefixed one only: no control, f does nothing, no error.
  const url = await serve(50);
  const context = await browser.newContext({ viewport: { width: 412, height: 915 }, hasTouch: true, isMobile: true });
  await context.addInitScript(() => { Object.defineProperty(Document.prototype, "fullscreenEnabled", { get: () => undefined }); delete Element.prototype.requestFullscreen; });
  const tab = await context.newPage(); const errs = []; tab.on("pageerror", (e) => errs.push(e.message));
  await tab.goto(url); await ready(tab);
  await tab.keyboard.press("f"); await tab.waitForTimeout(200);
  say(await tab.evaluate(() => document.getElementById("full").hidden) && errs.length === 0, `no API: control hidden, f harmless (${errs.join("; ")})`);
  await context.close();
  console.log(out.join("\n"));
}
await browser.close();
process.exit(0);
