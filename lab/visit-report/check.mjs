// Telemetry from the user's choice or the address to the line the host keeps, through the deploy's nginx template and the
// viewer in headless Chromium; then the receiving end abused. Needs nginx on PATH and series-server built.
//   NODE_PATH=$(npm root -g) node lab/visit-report/check.mjs     docs/adr/telemetry-in-production.md §8
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { request } from "node:http";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = new URL("../..", import.meta.url).pathname;
const BIN = path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release");
const PAGE = "http://127.0.0.1:8765/";
const T = mkdtempSync(path.join(tmpdir(), "visit-report-"));
const children = [];
process.on("exit", () => {
  // nginx's workers outlive a killed master and keep the port.
  for (const c of children) c.kill(c.nginx ? "SIGTERM" : "SIGKILL");
  rmSync(T, { recursive: true, force: true });
});
const failures = [];
const say = (ok, why) => (ok ? console.log(`ok: ${why}`) : (failures.push(why), console.log(`FAIL: ${why}`)));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let serverLog = "";
const pathLines = () => serverLog.split("\n").filter((l) => l.includes("session path"));
const log = () => (existsSync(`${T}/reports/visits.log`) ? readFileSync(`${T}/reports/visits.log`, "utf8").split("\n").filter(Boolean) : []);

/** A series of `n` copies of the contract's grey frame, packed. */
function series(n) {
  mkdirSync(`${T}/frames`);
  const d = readFileSync(`${ROOT}/client/contract/frames/grey-16.xxh3`, "utf8").trim();
  for (let i = 0; i < n; i++) execFileSync("cp", [`${ROOT}/client/contract/frames/grey-16.j2c`, `${T}/frames/${String(i).padStart(3, "0")}.htj2k`]);
  const meta = { frameCount: n, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT", window: { center: [30000], width: [60000], function: "LINEAR" },
    digests: { algorithm: "xxh3-64", frames: Array(n).fill(d) } };
  mkdirSync(`${T}/studies`);
  writeFileSync(`${T}/studies/grey.metadata.json`, JSON.stringify(meta));
  execFileSync(`${BIN}/pack-series`, ["--metadata", `${T}/studies/grey.metadata.json`, "--frames", `${T}/frames`, "--output", `${T}/grey.sbnd`]);
}

async function freePort() {
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  return port;
}

async function serve() {
  const port = await freePort();
  execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", `${T}/key.pem`, "-out", `${T}/cert.pem`,
    "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
  const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", `${T}/cert.pem`, "-outform", "DER"]) })
    .toString().split(" ")[0];
  const server = spawn(`${BIN}/series-server`, ["--port", String(port), "--bind", "127.0.0.1", "--series", `${T}/grey.sbnd`, "--cert-pem", `${T}/cert.pem`,
    "--key-pem", `${T}/key.pem`], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(server);
  server.stdout.on("data", (d) => (serverLog += d));
  await new Promise((resolve) => server.stdout.on("data", (d) => /transport=/.test(d) && resolve()));
  execFileSync("bash", [`${ROOT}/deploy/web-files.sh`, `${T}/srv`]);
  // The image copies the built client bundles beside web-files.sh's list: deploy/Containerfile.
  mkdirSync(`${T}/srv/client/transport/ts`);
  execFileSync("cp", ["-r", `${ROOT}/client/transport/ts/dist`, `${T}/srv/client/transport/ts/dist`]);
  mkdirSync(`${T}/srv/wt`);
  writeFileSync(`${T}/srv/wt/dev-transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
  return { wt: `https://127.0.0.1:${port}/`, hash };
}

/** A second server, under `--root` with no series in it, so every session it takes is refused. */
async function refusing() {
  const port = await freePort();
  mkdirSync(`${T}/root`);
  const server = spawn(`${BIN}/series-server`, ["--port", String(port), "--bind", "127.0.0.1", "--root", `${T}/root`, "--cert-pem", `${T}/cert.pem`,
    "--key-pem", `${T}/key.pem`], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(server);
  server.stdout.on("data", (d) => (serverLog += d));
  await new Promise((resolve) => server.stdout.on("data", (d) => /transport=/.test(d) && resolve()));
  return `https://127.0.0.1:${port}/`;
}

/** Dials `url` from a file of the host, its policy bypassed so any port may be dialled, pinning `hex`: how the dial ended. */
async function dialFrom(url, hex) {
  const context = await browser.newContext({ bypassCSP: true });
  const tab = await context.newPage();
  await tab.goto(`${PAGE}client/transport/ts/dist/session.js`);
  const how = await tab.evaluate(async ([url, hex]) => {
    const wt = new WebTransport(url, { serverCertificateHashes: [{ algorithm: "sha-256", value: new Uint8Array(hex.match(/../g).map((b) => parseInt(b, 16))) }] });
    try {
      await wt.ready;
      const { closeCode, reason } = await wt.closed;
      return `closed ${closeCode} ${reason}`;
    } catch (e) {
      return String(e);
    }
  }, [url, hex]);
  await context.close();
  return how;
}

/** The template rendered as deploy/nginx/entrypoint.sh renders it, its container paths moved under T, and nginx started on it. */
async function nginx(offer, wt) {
  for (const c of children.filter((c) => c.nginx && c.exitCode === null)) await new Promise((r) => (c.once("exit", r), c.kill("SIGTERM")));
  const vars = { SERIES: "grey", EXACT_SERIES: "", TLS_LISTEN: "", WT_ORIGINS: `${wt} ${wt.replace("https:", "wss:")}`,
    VISIT_REPORT: offer ? readFileSync(`${ROOT}/deploy/nginx/visit-report.conf`, "utf8") : "" };
  const conf = readFileSync(`${ROOT}/deploy/nginx/wt-pacs.conf.template`, "utf8").replace(/\$\{(\w+)\}/g, (m, k) => vars[k] ?? m)
    .replaceAll("/srv/wt-pacs", `${T}/srv`).replaceAll("/studies/", `${T}/studies/`).replaceAll("/reports/", `${T}/reports/`);
  mkdirSync(`${T}/reports`, { recursive: true });
  mkdirSync(`${T}/tmp`, { recursive: true });
  writeFileSync(`${T}/default.conf`, conf);
  // The image's http block logs every request with its address; the report's location must not.
  writeFileSync(`${T}/nginx.conf`, `user root; worker_processes 1; pid ${T}/nginx.pid; error_log ${T}/error.log;
events {}
http { access_log ${T}/access.log combined; client_body_temp_path ${T}/tmp; proxy_temp_path ${T}/tmp; include ${T}/default.conf; }\n`);
  const n = spawn("nginx", ["-p", T, "-e", `${T}/error.log`, "-c", `${T}/nginx.conf`, "-g", "daemon off;"], { stdio: "inherit" });
  n.nginx = true;
  children.push(n);
  for (let i = 0; i < 50; i++) {
    if (await fetch(PAGE).then(() => true, () => false)) return;
    await sleep(100);
  }
  throw new Error("nginx did not answer");
}

const visible = (tab, sel) => tab.locator(sel).isVisible();

async function open(context, query = "") {
  const tab = await context.newPage();
  tab.on("pageerror", (e) => say(false, `page error: ${e.message}`));
  await tab.goto(`${PAGE}${query}`);
  await tab.waitForFunction(() => /first picture/.test(document.getElementById("status").textContent), null, { timeout: 60000 });
  await sleep(1500);
  return tab;
}

/** Waits up to 5 s for the log to hold `expected` lines. */
async function arrived(expected) {
  for (let i = 0; i < 50 && log().length < expected; i++) await sleep(100);
}

/** Leaves the page, which hides it: the report, if sent, is sent now. */
async function leave(tab, expected) {
  await tab.goto("about:blank");
  await arrived(expected);
  await sleep(500);
  await tab.close();
}

const N = 24;
series(N);
const { wt, hash } = await serve();
await nginx(true, wt);
const browser = await createRequire(import.meta.url)("playwright").chromium.launch();
const context = await browser.newContext({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1, acceptDownloads: true });

let tab = await open(context);
say(await visible(tab, "#ask"), "a host that keeps reports asks, once the first picture is up");
say(!(await visible(tab, "#sending")), "the toggle waits for the choice");
await leave(tab, 0);
say(log().length === 0, `unchosen, a visit sends nothing: ${log().length} lines`);

tab = await open(context);
say(await visible(tab, "#ask"), "unchosen, the next visit asks again");
await tab.click("#ask-send");
say(!(await visible(tab, "#ask")) && (await tab.locator("#sending input").isChecked()), "chosen: the question goes, the toggle shows send on");
await arrived(1);
const pressed = JSON.parse(JSON.parse(log()[0] ?? '{"report":"{}"}').report);
say(log().length === 1 && pressed.by === "user" && pressed.sent === 1 && Number.isInteger(pressed.fillMs) && pressed.view?.held === N,
  `pressed after the fill, its send goes at the press, the page still visible: ${log().length} lines`);
await sleep(6000);
await leave(tab, 2);
const lines = log();
say(lines.length === 2, `and once more on leaving: ${lines.length} lines`);
const line = lines[1] ?? "{}";
const outer = JSON.parse(line);
const report = JSON.parse(outer.report ?? "null");
say(Object.keys(outer).join() === "at,report" && /^\d{4}-\d\d-\d\dT/.test(outer.at), `the line is its time and the report: ${Object.keys(outer)}`);
say(report?.schema === 3 && report.by === "user" && report.sent === 2 && report.series.fillFrames === N && report.series.frames === N && report.frames.received === N && report.frames.exact === N,
  `the report counts the visit: ${JSON.stringify(report?.frames)}`);
say(Number.isInteger(report?.firstPictureMs) && report.firstExactMs === report.firstPictureMs && Number.isInteger(report?.fillMs) && report.view?.held === N && report.device?.engine === "chromium",
  `times, the view's counts and the device: first ${report?.firstPictureMs} ms, first exact ${report?.firstExactMs} ms, fill ${report?.fillMs} ms, view ${JSON.stringify(report?.view)}`);
say(Number.isInteger(report?.allViewableMs) && Number.isInteger(report.allExactMs) && report.allExactMs >= report.allViewableMs && Number.isFinite(report.view?.decodeMs?.exact)
  && report.view.decodeMs.view === null && report.view.decodeMs.level === null,
  `every slice viewable at ${report?.allViewableMs} ms, exact at ${report?.allExactMs} ms; decode by kind ${JSON.stringify(report?.view?.decodeMs)}`);
for (const secret of ["127.0.0.1", "grey", hash, wt, "HeadlessChrome", "SwiftShader"]) say(!line.includes(secret), `the line holds no ${secret.slice(0, 24)}`);
console.log(`a report's line: ${line.length} bytes`);

const sentBy2 = log().length;
tab = await open(context);
say(!(await visible(tab, "#ask")) && (await tab.locator("#sending input").isChecked()), "the choice is remembered on the device");
await arrived(sentBy2 + 1);
await sleep(500);
say(log().length === sentBy2 + 1 && JSON.parse(JSON.parse(log().at(-1)).report).sent === 1,
  `kept, it sends once as the fill ends or the choice is read, whichever is last, the page still visible: ${log().length - sentBy2} lines`);
const [file] = await Promise.all([tab.waitForEvent("download"), tab.click("#report")]);
const saved = readFileSync(await file.path(), "utf8");
const mine = JSON.parse(saved);
say(mine.schema === 3 && mine.view?.held === N && saved.includes('\n  "series"'), `the button saves the visit's report, indented: ${file.suggestedFilename()}`);
// The abuse below counts from the first visit's line alone.
const sentBy3 = log().length;
await tab.locator("#sending input").uncheck();
await tab.locator("#sending input").check();
await sleep(1500);
say(log().length === sentBy3, `turned off and on again after the fill, it sends nothing more: ${log().length - sentBy3} lines`);
await tab.locator("#sending input").uncheck();
await leave(tab, sentBy3 + 1);
say(log().length === sentBy3, `turned off, nothing more is sent: ${log().length - sentBy3} lines`);
writeFileSync(`${T}/reports/visits.log`, `${lines[0]}\n`);
const addressed = readFileSync(`${T}/access.log`, "utf8").split("\n").filter((l) => / \/visit-report[ ?]/.test(l));
say(!addressed.length, `no report request reaches the address-keeping log: ${addressed.slice(0, 2)}`);

/** A POST to the receiver from loopback address `from`, with `origin` as its Origin header when given; resolves to its status. */
const post = (body, { origin, from = "127.0.0.1" } = {}) => new Promise((resolve, reject) => {
  const headers = { "content-type": "text/plain", ...(origin && { origin }) };
  const r = request(`${PAGE}visit-report`, { method: "POST", headers, localAddress: from }, (res) => (res.resume(), resolve(res.statusCode)));
  r.on("error", reject);
  r.end(body);
});
const aReport = (filler, schema = 2) => `{"schema":${schema},"a":"${filler}"}`;
say((await post("x".repeat(4 * 1024 + 1))) === 413, "a body over 4 KiB is refused");
say(log().length === 1, "and not kept");
say((await post(aReport("\u0001".repeat(10)), { origin: "https://elsewhere.example" })) === 403 && log().length === 1,
  "a POST from another site's page is refused and not kept");
say((await post(aReport("x"), { origin: "null" })) === 403, "an opaque Origin is refused");
say((await post(aReport("\x01".repeat(4000)))) === 204 && log().length === 1, "a body holding a control byte is not kept");
say((await post("not a report")) === 204 && log().length === 1, "a body that is not a report is not kept");
say((await post(aReport('\\"}\\n{\\"forged\\":true'), { origin: PAGE.slice(0, -1) })) === 204 && log().length === 2
  && JSON.parse(JSON.parse(log()[1]).report).a.includes('"forged"'), "a report from the page's own origin with quotes and backslashes stays one line, escaped");
const worst = `{"schema":2,${'"'.repeat(4 * 1024 - 13)}}`;
// Its own address: the page's three sends above spent most of 127.0.0.1's burst.
say((await post(worst, { from: "127.0.0.199" })) === 204 && log().length === 3, "the largest report the receiver keeps is kept");
const widest = log()[2].length + 1;
say(widest <= 2 * 4 * 1024 + 64, `and its line is at most twice the cap: ${widest} bytes`);
say((await fetch(`${PAGE}visit-report`)).status === 204 && log().length === 3, "a GET offers and keeps nothing");
say((await post(aReport("x", 4), { from: "127.0.0.200" })) === 204 && log().length === 3, "a schema the page never wrote is not kept");
say((await post(aReport("x", 1), { from: "127.0.0.201" })) === 204 && log().length === 4, "a schema 1 report, from a page loaded before the step, is kept");
const statuses = await Promise.all(Array.from({ length: 40 }, () => post(aReport("x"))));
const kept = statuses.filter((s) => s === 204).length;
say(kept <= 6 && log().length === 4 + kept, `a burst from one address is cut: ${kept} of 40 kept`);
const before = log().length;
const many = await Promise.all(Array.from({ length: 120 }, (_, i) => post(aReport("y"), { from: `127.0.0.${2 + (i % 60)}` })));
const keptMany = log().length - before;
say(many.filter((s) => s === 429).length > 0 && keptMany <= 30, `a burst from 60 addresses is cut by the host's rate: ${keptMany} of 120 kept`);
await sleep(30000);
const after = log().length;
await Promise.all(Array.from({ length: 30 }, (_, i) => post(aReport("z"), { from: `127.0.0.${100 + i}` })));
say(log().length - after <= 4, `30 s later, 30 more from new addresses: ${log().length - after} kept, the host's 6 a minute`);
console.log(`the worst case a day, derived: 6 lines a minute of ${widest} bytes, ${(6 * 1440 * widest / 1e6).toFixed(1)} MB`);

// The address, in a context of its own: no choice kept there.
await nginx(true, wt);
const fresh = await browser.newContext({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 });
const ahead = log().length;
tab = await open(fresh, "?telemetry=1");
say(!(await visible(tab, "#ask")) && (await visible(tab, "#telemetry")) && (await tab.locator("#sending input").isChecked()),
  "?telemetry=1: no question, the panel shown, the toggle on");
for (let i = 0; i < 50 && log().length < ahead + 1; i++) await sleep(100);
say(log().length === ahead + 1, `sent once as the fill ended, the page still visible: ${log().length - ahead} lines`);
const filled = JSON.parse(JSON.parse(log().at(-1) ?? '{"report":"{}"}').report);
say(filled.schema === 3 && filled.by === "address" && filled.sent === 1 && Number.isInteger(filled.fillMs) && Number.isInteger(filled.allViewableMs)
  && Number.isInteger(filled.allExactMs) && filled.series?.fillFrames === N && filled.view?.held === N,
  `the fill's report has the delivery's times: fill ${filled.fillMs} ms, every slice viewable ${filled.allViewableMs} ms, exact ${filled.allExactMs} ms`);
say(/^window: \d+ ahead/m.test(await tab.textContent("#telemetry")), "the panel shows the counts it sends");
const unnamed = pathLines().filter((l) => !/visit=/.test(l)).length;
await leave(tab, ahead + 2);
say(log().length === ahead + 2 && JSON.parse(JSON.parse(log().at(-1)).report).sent === 2, "and once more at the hide");
for (let i = 0; i < 50 && !pathLines().some((l) => l.includes(filled.visit)); i++) await sleep(100);
say(pathLines().some((l) => l.includes(filled.visit)) && unnamed > 0 && pathLines().filter((l) => /visit=/.test(l)).every((l) => l.includes(filled.visit)),
  `the server's session path line names the report's visit, and only the address's visit is named (${unnamed} sessions before it unnamed): docs/adr/telemetry-in-production.md §9`);
// What a connect error with no path line can be, §9: a handshake failed before the URL is read, or a refused series.
const ended = () => serverLog.split("\n").filter((l) => l.includes("session ended"));
const stale = crypto.randomUUID();
const endedBefore = ended().length;
const how = await dialFrom(`${wt}?visit=${stale}`, "00".repeat(32));
for (let i = 0; i < 50 && ended().length === endedBefore; i++) await sleep(100);
say(ended().length > endedBefore && ended().at(-1).includes("handshake") && !serverLog.includes(stale),
  `a dial whose pinned hash is stale (${how}) leaves an unnamed "session ended" warning, its handshake, and no line naming its visit: §9`);
console.log(`its line: ${ended().at(-1)?.replace(/\x1b\[[0-9;]*m/g, "")}`);
const refused = crypto.randomUUID();
const refusedHow = await dialFrom(`${await refusing()}none/none?visit=${refused}`, hash);
for (let i = 0; i < 50 && !serverLog.includes(refused); i++) await sleep(100);
say(serverLog.split("\n").some((l) => l.includes("session refused") && l.includes(`visit=${refused}`)) && !pathLines().some((l) => l.includes(refused)),
  `a refused series (${refusedHow}) is on the "session refused" line, its visit in the url, and on no path line: §9`);
console.log(`its line: ${serverLog.split("\n").find((l) => l.includes(refused))?.replace(/\x1b\[[0-9;]*m/g, "")}`);
tab = await open(fresh);
say(await visible(tab, "#ask"), "the address kept no choice: the next visit without it asks");
say(!(await visible(tab, "#telemetry")), "and shows no panel");
await tab.close();
await fresh.close();

await nginx(false, wt);
say((await fetch(`${PAGE}visit-report`)).status === 404, "a host without VISIT_REPORTS answers 404");
tab = await open(context);
say(!(await visible(tab, "#ask")) && !(await visible(tab, "#sending")), "and its page shows no choice");
const [other] = await Promise.all([tab.waitForEvent("download"), tab.click("#report")]);
say(JSON.parse(readFileSync(await other.path(), "utf8")).series.frames === N, "the button saves the report all the same");
await tab.close();
await browser.close();
console.log(failures.length ? `telemetry check: ${failures.length} failing` : "telemetry check: ok");
process.exit(failures.length ? 1 : 0);
