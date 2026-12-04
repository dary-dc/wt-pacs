// The viewer's page check: a series served, the page opened with ?check=1, and anything short of a complete,
// exact, drawn page failed by name. client/README.md §The viewer
//
//   NODE_PATH=$(npm root -g) node client/viewer/check.mjs --series X.sbnd --decoder htj2k [--pair Y.sbnd --pair-decoder D]
//     [--engine chromium|firefox] [--cine] [--fill 0] [--window v0] [--client ts|wasm] [--opts JSON] [--tabs] [--metrics] [--strip] [--phones]
//   --tabs: the downloader's cache across tabs, Chromium only: a second tab beside the first, a reopen, a corrupted entry,
//     and a reopen on demand whose `?strip=1` shows the frames not asked as kept
//   ... --url https://host/[?series=ID][&client=ws] --decoder htj2k [--client C]   (Chromium alone: a host already running, such as the deploy image, whose transport
//     file or `?client=` names C; no request log, so no code check)
//   --visit-report keep|send: the host offers visit reports, the user's choice already made; none: neither (lab/visit-report/fill.sh)
//   ... --url http://host/ --fill 0 --restart CMD   (CMD restarts the host's server and prints its `transport=` line)
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = new URL("../..", import.meta.url).pathname;
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const ENGINE = arg("--engine", "chromium");
const CLIENT = arg("--client", "ts");
const METRICS = process.argv.includes("--metrics");
const STRIP = process.argv.includes("--strip");
const REPORTS = process.argv.includes("--reports");
const CLIENTS = {
  ts: ["/client/transport/ts/dist/session.js"],
  ws: [],
  wasm: ["/client/transport/wasm/session-adapter.js", "/client/transport/wasm/pkg/transport_wasm.js", "/client/transport/wasm/pkg/transport_wasm_bg.wasm"],
};
const T = mkdtempSync(path.join(tmpdir(), "viewer-check-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });
const failures = [];
const fail = (why) => failures.push(why);

const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});

/** A UDP port nothing holds, for the server's QUIC endpoint. */
async function freeUdpPort() {
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  return port;
}

/** The bundle's own metadata, which the page reads at /series/metadata. */
function metadataOf(sbnd) {
  const b = readFileSync(sbnd);
  return JSON.parse(b.subarray(16 + 12 * b.readUInt32LE(12), 16 + 12 * b.readUInt32LE(12) + b.readUInt32LE(8)).toString());
}

/** A series served: the server on a fresh cert, the static host told its metadata and transport, every request logged. */
async function host(sbnd, name) {
  const key = `${T}/${name}-key.pem`;
  const cert = `${T}/${name}-cert.pem`;
  execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
    "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
  const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) })
    .toString().split(" ")[0];
  const port = await freeUdpPort();
  const server = spawn(path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/series-server"), ["--port", String(port), "--bind", "127.0.0.1", "--series", sbnd,
    "--cert-pem", cert, "--key-pem", key], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(server);
  await started(server, /transport=/);
  writeFileSync(`${T}/${name}.json`, JSON.stringify(metadataOf(sbnd)));
  writeFileSync(`${T}/${name}-transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: CLIENT }));
  const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--metadata", `${T}/${name}.json`,
    "--transport", `${T}/${name}-transport.json`, "--log-requests", ...(REPORTS ? ["--visit-reports", `${T}/visits.log`] : [])], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(http);
  const [, p] = await started(http, /port=(\d+)/);
  const requests = [];
  // A chunk can end inside a line: only whole lines are read.
  let partial = "";
  http.stdout.on("data", (d) => {
    const lines = (partial + d).split("\n");
    partial = lines.pop();
    requests.push(...lines.filter((l) => l.startsWith("GET ")));
  });
  return { url: `http://127.0.0.1:${p}/`, requests, key: `https://127.0.0.1:${port}/` };
}

/** `url` with the check's parameters added to its own, such as a host's `?series=<id>`. */
const pageOf = (url) => {
  const page = new URL(url);
  for (const [k, v] of Object.entries({ check: process.argv.includes("--cine") ? "cine" : "1",
    ...(arg("--fill") && { fill: arg("--fill") }), ...(arg("--window") && { window: arg("--window") }), ...(arg("--opts") && { opts: arg("--opts") }), ...(METRICS && { metrics: "1" }), ...(STRIP && { strip: "1" }) })) page.searchParams.set(k, v);
  return page.href;
};
const noResult = () => new Promise((resolve) => setTimeout(() => resolve({ error: "no result in 300 s" }), 300000).unref());



// ---- PHONE-SCREEN-BUILD-REVIEW: the brief's hand cases, in headless Chromium with touch emulated through CDP.
const out = [];
const note = (k, v) => { out.push([k, v]); console.log(`${k}: ${typeof v === "string" ? v : JSON.stringify(v)}`); };
const series = path.resolve(arg("--series"));
const { url } = await host(series, "series");
const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
async function phone(width, height, query = {}) {
  const context = await browser.newContext({ viewport: { width, height }, hasTouch: true, isMobile: true });
  if (!query.ask) await context.addInitScript(() => localStorage.setItem("wt-pacs.visit-report", "keep"));
  delete query.ask;
  const tab = await context.newPage();
  const errors = [];
  tab.on("pageerror", (e) => errors.push(e.message));
  const page = new URL(url);
  for (const [k, v] of Object.entries(query)) page.searchParams.set(k, v);
  await tab.goto(page.href);
  await tab.waitForFunction(() => /^frame \d+ of \d+/.test(document.getElementById("status").textContent), null, { timeout: 30000 });
  await tab.waitForFunction(() => !/…/.test(document.getElementById("number").textContent), null, { timeout: 30000 }).catch(() => {});
  const cdp = await tab.context().newCDPSession(tab);
  const touch = (type, points) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: points.map(([x, y], id) => ({ x, y, id })) });
  const shown = () => tab.evaluate(() => getComputedStyle(document.getElementById("bar")).display !== "none");
  const number = () => tab.evaluate(() => document.getElementById("number").textContent);
  const box = (sel) => tab.evaluate((s) => JSON.parse(JSON.stringify(document.querySelector(s).getBoundingClientRect())), sel);
  const picture = () => tab.evaluate(async () => { for (let i = 0; i < 3; i++) await new Promise(requestAnimationFrame); return JSON.stringify(document.getElementById("view").getBoundingClientRect()); });
  const wait = (ms) => tab.waitForTimeout(ms);
  /** One finger along `path` ([x, y] points), `gap` ms between events, then lifted. */
  const finger = async (pathPts, gap = 16) => { await touch("touchStart", [pathPts[0]]); for (const p of pathPts.slice(1)) { await wait(gap); await touch("touchMove", [p]); } await wait(gap); await touch("touchEnd", []); await wait(60); };
  const reach = () => tab.evaluate(() => [...document.getElementById("bar").querySelectorAll("button, a, label")].filter((e) => getComputedStyle(e).display !== "none")
    .map((e) => { const b = e.getBoundingClientRect(); const hit = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2); return [e.id, e.contains(hit) ? "ok" : `covered by ${hit?.id || hit?.tagName}`, Math.round(b.width), Math.round(b.height)]; }));
  return { tab, cdp, touch, shown, number, box, picture, wait, finger, reach, errors };
}

for (const [w, h] of [[412, 915], [360, 740], [915, 412]]) {
  const p = await phone(w, h);
  const [cx, cy] = [Math.round(w / 3), Math.round(h / 2)];
  const at = `${w}x${h}`;
  const before = await p.picture();
  // Quick taps: five, 40 ms apart, each a toggle.
  const seq = [];
  for (let i = 0; i < 5; i++) { await p.finger([[cx, cy]], 10); seq.push(await p.shown()); await p.wait(40); }
  note(`${at} five quick taps, shown after each`, seq.join(" "));
  if (await p.shown()) await p.finger([[cx, cy]]);
  // A tap that becomes a scroll.
  let n0 = await p.number();
  await p.finger([[cx, cy], [cx, cy + 3], [cx, cy + 6], [cx, cy + 12], [cx, cy + 20]]);
  note(`${at} a tap that becomes a scroll: shown, number before and after`, [await p.shown(), n0, await p.number()]);
  // A scroll that ends where it began, lifted inside 400 ms.
  n0 = await p.number();
  await p.finger([[cx, cy], [cx, cy - 6], [cx, cy - 12], [cx, cy - 6], [cx, cy]]);
  note(`${at} a scroll back to where it began: shown, number before and after`, [await p.shown(), n0, await p.number()]);
  // A jiggle under 8 px, lifted inside 400 ms: a tap.
  await p.finger([[cx, cy], [cx + 3, cy + 3], [cx + 5, cy - 4], [cx, cy]]);
  note(`${at} a jiggle under 8 px: shown`, await p.shown());
  // A hold of 600 ms: not a tap.
  await p.touch("touchStart", [[cx, cy]]); await p.wait(600); await p.touch("touchEnd", []); await p.wait(60);
  note(`${at} a hold of 600 ms: shown (unchanged expected true)`, await p.shown());
  // Two fingers, quick and still: not a tap.
  await p.touch("touchStart", [[cx, cy], [cx + 60, cy]]); await p.wait(50); await p.touch("touchEnd", []); await p.wait(60);
  note(`${at} two fingers, quick and still: shown (unchanged expected true)`, await p.shown());
  // The panel's edge: its padding, and 3 px above it on the picture.
  const bar = await p.box("#bar");
  await p.finger([[Math.round(bar.left + 3), Math.round(bar.top + 3)]]);
  note(`${at} a tap on the panel's own corner: shown (expected true)`, await p.shown());
  await p.finger([[Math.round(bar.left + 20), Math.round(bar.top - 3)]]);
  note(`${at} a tap 3 px above the panel, on the picture: shown (a tap on the picture hides)`, await p.shown());
  // A press as the panel goes: shown, 4.8 s, press cine.
  if (!(await p.shown())) await p.finger([[cx, cy]]);
  note(`${at} shown before the 4.8 s wait`, await p.shown());
  await p.wait(4800);
  const cine = await p.box("#cine");
  await p.finger([[Math.round(cine.left + cine.width / 2), Math.round(cine.top + cine.height / 2)]], 30);
  const cineText = await p.tab.textContent("#cine");
  note(`${at} cine pressed at 4.8 s: its text, shown 1 s later, shown 5.5 s later`, [cineText, (await p.wait(1000), await p.shown()), (await p.wait(4500), await p.shown())]);
  // Cine running, the panel gone: the number follows the painted slice.
  const nums = new Set();
  for (let i = 0; i < 12; i++) { nums.add(await p.number()); await p.wait(100); }
  note(`${at} the number during cine`, [...nums]);
  // A tap during cine: it pauses (slice mode) and shows the panel.
  await p.finger([[cx, cy]]);
  note(`${at} a tap during cine: cine text, shown`, [await p.tab.textContent("#cine"), await p.shown()]);
  // A press the instant the panel goes: tap where cine was, just after it hid.
  await p.wait(5200);
  const gone = !(await p.shown());
  await p.finger([[Math.round(cine.left + cine.width / 2), Math.round(cine.top + cine.height / 2)]]);
  note(`${at} a press where cine was, after the panel went: gone first, cine text, shown`, [gone, await p.tab.textContent("#cine"), await p.shown()]);
  // Every control reachable; no lossless slot for a series with no exact one.
  note(`${at} the panel's controls at their centres`, await p.reach());
  note(`${at} lossless hidden and not laid out`, await p.tab.evaluate(() => { const l = document.getElementById("lossless"); return [l.hidden, getComputedStyle(l).display]; }));
  // Full screen from the panel and left by the system (no button): the box after.
  if (!(await p.shown())) await p.finger([[cx, cy]]);
  await p.tab.tap("#full").catch((e) => note(`${at} full screen button`, e.message));
  await p.wait(300);
  const inFs = await p.tab.evaluate(() => Boolean(document.fullscreenElement));
  await p.tab.evaluate(() => document.fullscreenElement && document.exitFullscreen());
  await p.wait(300);
  note(`${at} full screen: entered, left by the system, pressed state, picture box same as at load`, [inFs, await p.tab.evaluate(() => Boolean(document.fullscreenElement)), await p.tab.evaluate(() => document.getElementById("full").getAttribute("aria-pressed")), (await p.picture()) === before]);
  // Turned with the panel shown.
  if (!(await p.shown())) await p.finger([[cx, cy]]);
  await p.tab.setViewportSize({ width: h, height: w });
  await p.wait(300);
  note(`${at} turned with the panel shown: shown, controls`, [await p.shown(), await p.reach()]);
  note(`${at} page errors`, p.errors);
  await p.tab.context().close();
}

// Reports offered, no choice made yet: the question and the panel together; with the strip on too.
for (const q of [{ ask: 1 }, { ask: 1, strip: "1" }]) for (const [w, h] of [[360, 740], [412, 915], [915, 412]]) {
  const p = await phone(w, h, q);
  const at = `${w}x${h}${q.strip ? " strip" : ""} reports offered`;
  await p.tab.waitForFunction(() => !document.getElementById("ask").hidden, null, { timeout: 15000 }).catch(() => {});
  const askShown = await p.tab.evaluate(() => !document.getElementById("ask").hidden);
  await p.finger([[Math.round(w / 3), Math.round(h / 3)]]);
  const ask = askShown && await p.box("#ask");
  const bar = await p.box("#bar");
  note(`${at}: ask shown, ask bottom, panel top, overlap px`, [askShown, ask && Math.round(ask.bottom), Math.round(bar.top), ask ? Math.max(0, Math.round(ask.bottom - bar.top)) : 0]);
  note(`${at}: controls`, await p.reach());
  if (askShown) note(`${at}: ask's buttons`, await p.tab.evaluate(() => [...document.querySelectorAll("#ask button")].map((e) => { const b = e.getBoundingClientRect(); const hit = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2); return [e.textContent, e.contains(hit) ? "ok" : `covered by ${hit?.id || hit?.tagName}`]; })));
  if (arg("--shots")) await p.tab.screenshot({ path: path.join(arg("--shots"), `${w}x${h}${q.strip ? "-strip" : ""}-reports-tapped.png`) });
  if (q.strip) note(`${at}: strip box, panel bottom`, [await p.box("#strip"), Math.round(bar.bottom)]);
  await p.tab.context().close();
}
await browser.close();
writeFileSync(arg("--out", "/dev/null"), JSON.stringify(out, null, 1));
process.exit(0);
