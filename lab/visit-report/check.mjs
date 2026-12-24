// Telemetry from the user's choice or the address to the line the server keeps, the page served by the static host and read
// in headless Chromium; then the server's receiving end abused. Needs series-server and pack-series built (release).
//   NODE_PATH=$(npm root -g) node lab/visit-report/check.mjs     docs/adr/telemetry-in-production.md §8, §10
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { request } from "node:https";
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
import { MOST_BYTES, SCHEMA } from "../../client/viewer/telemetry.js";

const ROOT = new URL("../..", import.meta.url).pathname;
const BIN = path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release");
const T = mkdtempSync(path.join(tmpdir(), "visit-report-"));
const children = [];
process.on("exit", () => {
  for (const c of children) c.kill("SIGKILL");
  rmSync(T, { recursive: true, force: true });
});
const failures = [];
const say = (ok, why) => (ok ? console.log(`ok: ${why}`) : (failures.push(why), console.log(`FAIL: ${why}`)));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const REPORTS = `${T}/reports`;
/** Every kept line, the day files' in the order of their names. */
const log = () => (existsSync(REPORTS) ? readdirSync(REPORTS).sort().flatMap((f) => readFileSync(`${REPORTS}/${f}`, "utf8").split("\n").filter(Boolean)) : []);
const dayFile = () => `${REPORTS}/visits-${new Date().toISOString().slice(0, 10)}.log`;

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

const started = (child, re) => new Promise((resolve) => {
  let seen = "";
  child.stdout.on("data", (d) => {
    seen += d;
    const m = seen.match(re);
    if (m) resolve(m);
  });
});
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", `${T}/key.pem`, "-out", `${T}/cert.pem`,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", `${T}/cert.pem`, "-outform", "DER"]) }).toString().split(" ")[0];
/** The certificate's key, which Chromium is told to trust: a beacon cannot pin a hash. */
const spki = execFileSync("openssl", ["dgst", "-sha256", "-binary"], { input: execFileSync("openssl", ["pkey", "-pubin", "-outform", "DER"], { input: execFileSync("openssl", ["x509", "-in", `${T}/cert.pem`, "-pubkey", "-noout"]) }) }).toString("base64");
let server = null;
let serverLog = "";
/** The server on a fresh port, keeping reports unless `keep` is false, and the transport file the page reads naming it. */
async function serve(keep = true) {
  server?.kill("SIGKILL");
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  mkdirSync(REPORTS, { recursive: true });
  server = spawn(`${BIN}/series-server`, ["--port", String(port), "--bind", "127.0.0.1", "--series", `${T}/grey.sbnd`, "--cert-pem", `${T}/cert.pem`,
    "--key-pem", `${T}/key.pem`, "--websocket", ...(keep ? ["--reports", REPORTS] : [])], { stdio: ["ignore", "pipe", "pipe"] });
  server.stderr.on("data", (d) => (serverLog += d));
  children.push(server);
  await started(server, /transport=/);
  const reports = keep ? { reports_url: `https://127.0.0.1:${port}/visit-report` } : {};
  writeFileSync(`${T}/transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts", ...reports }));
  return { wt: `https://127.0.0.1:${port}/`, receiver: reports.reports_url ?? `https://127.0.0.1:${port}/visit-report` };
}
/** The static host, which serves the page and keeps no report: every path asked for logged. */
const pageHost = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--metadata", `${T}/studies/grey.metadata.json`,
  "--transport", `${T}/transport.json`, "--log-requests"], { stdio: ["ignore", "pipe", "inherit"] });
children.push(pageHost);
const pagePort = started(pageHost, /port=(\d+)/);
const asked = [];
pageHost.stdout.on("data", (d) => asked.push(...String(d).split("\n").filter((l) => l.startsWith("GET "))));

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
let { wt, receiver } = await serve();
const PAGE = `http://127.0.0.1:${(await pagePort)[1]}/`;
const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ args: [`--ignore-certificate-errors-spki-list=${spki}`] });
/** A person's browser: the receiver keeps no automated visit, which a browser WebDriver drives reports itself. */
async function personal(options) {
  const context = await browser.newContext({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1, ...options });
  await context.addInitScript(() => Object.defineProperty(Navigator.prototype, "webdriver", { get: () => false }));
  return context;
}
const context = await personal({ acceptDownloads: true });

let tab = await open(context);
say(await visible(tab, "#ask"), "a server that keeps reports, named by the transport file, asks once the first picture is up");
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
say(report?.schema === SCHEMA && report.by === "user" && report.sent === 2 && report.series.fillFrames === N && report.series.frames === N && report.frames.received === N && report.frames.exact === N,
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
say(mine.schema === SCHEMA && mine.view?.held === N && saved.includes('\n  "series"'), `the button saves the visit's report, indented: ${file.suggestedFilename()}`);
// The abuse below counts from the first visit's line alone.
const sentBy3 = log().length;
await tab.locator("#sending input").uncheck();
await tab.locator("#sending input").check();
await sleep(1500);
say(log().length === sentBy3, `turned off and on again after the fill, it sends nothing more: ${log().length - sentBy3} lines`);
await tab.locator("#sending input").uncheck();
await leave(tab, sentBy3 + 1);
say(log().length === sentBy3, `turned off, nothing more is sent: ${log().length - sentBy3} lines`);
// Truncated in place: the server's writer holds the day's file open, appending.
writeFileSync(dayFile(), `${lines[0]}\n`);
say(!asked.some((l) => l.includes("visit-report")), `no report, nor the old offer's GET, reaches the static host: ${asked.filter((l) => l.includes("visit")).slice(0, 2)}`);

/** A POST to the server's receiver from loopback address `from`, with `origin` as its Origin header when given; resolves to its status. */
const post = (body, { origin, from = "127.0.0.1" } = {}) => new Promise((resolve, reject) => {
  const headers = { "content-type": "text/plain", ...(origin && { origin }) };
  const r = request(receiver, { method: "POST", headers, localAddress: from, ca: readFileSync(`${T}/cert.pem`) }, (res) => (res.resume(), resolve(res.statusCode)));
  r.on("error", reject);
  r.end(body);
});
const aReport = (filler, schema = SCHEMA) => `{"schema":${schema},"a":"${filler}"}`;
say((await post("x".repeat(MOST_BYTES + 1), { from: "127.0.0.2" })) === 413, `a body over ${MOST_BYTES} bytes is refused`);
say(log().length === 1, "and not kept");
say((await post(aReport("x"), { origin: "https://elsewhere.example", from: "127.0.0.3" })) === 403 && log().length === 1,
  "a POST from another site's page is refused and not kept");
say((await post(aReport("x"), { origin: "null", from: "127.0.0.3" })) === 403, "an opaque Origin is refused");
say((await post(aReport("\x01".repeat(4000)), { from: "127.0.0.4" })) === 204 && log().length === 1, "a body holding a control byte, not JSON, is not kept");
say((await post("not a report", { from: "127.0.0.4" })) === 204 && log().length === 1, "a body that is not a report is not kept");
say((await post(aReport('\\"}\\n{\\"forged\\":true'), { origin: PAGE.slice(0, -1), from: "127.0.0.5" })) === 204 && (await arrived(2), log().length === 2)
  && JSON.parse(JSON.parse(log()[1]).report).a.includes('"forged"'), "a report from the page's own origin with quotes and backslashes stays one line, escaped");
const worst = `{"schema":${SCHEMA},"a":"${'\\"'.repeat((MOST_BYTES - 20) / 2)}"}`;
say((await post(worst, { from: "127.0.0.199" })) === 204 && (await arrived(3), log().length === 3), `the largest report the server keeps is kept: ${worst.length} bytes`);
const widest = log()[2].length + 1;
say(widest <= 2 * MOST_BYTES + 64, `and its line is at most twice the cap: ${widest} bytes`);
say((await post(`{"a":1,"schema":${SCHEMA}}`, { from: "127.0.0.198" })) === 204 && (await arrived(4), log().length === 4), "a report whose fields come in another order is kept");
say((await fetch(receiver.replace("https:", "http:")).then((r) => r.status, () => "refused")) === "refused", "the receiver answers no plain HTTP");
say((await post(aReport("x", SCHEMA + 1), { from: "127.0.0.200" })) === 204 && log().length === 4, "a schema the page never wrote is not kept");
say((await post(aReport("x", 1), { from: "127.0.0.201" })) === 204 && (await arrived(5), log().length === 5), "a schema 1 report, from a page loaded before the step, is kept");
// Past 16 at once from one address the admission bound closes the connection before TLS: docs/WIRE.md §How many sessions a server admits.
const statuses = await Promise.all(Array.from({ length: 40 }, () => post(aReport("x"), { from: "127.0.0.6" }).catch(() => "closed")));
await sleep(500);
const kept = statuses.filter((s) => s === 204).length;
say(kept === 5 && statuses.every((s) => [204, 429, "closed"].includes(s)) && log().length === 5 + kept,
  `a burst from one address is cut at 5: ${kept} of 40 kept, ${statuses.filter((s) => s === 429).length} answered 429, ${statuses.filter((s) => s === "closed").length} closed by admission`);
const before = log().length;
const many = await Promise.all(Array.from({ length: 120 }, (_, i) => post(aReport("y"), { from: `127.0.1.${2 + (i % 60)}` })));
await arrived(before + 120);
say(many.every((s) => s === 204) && log().length - before === 120, `two each from 60 addresses are each within its own burst: ${log().length - before} of 120 kept`);
say(!["127.0.0.199", "127.0.0.6", "127.0.1.2"].some((a) => serverLog.includes(a)), "the server's log names no reporter's address");
console.log(`the worst case a day: the day's cap, 64 MiB, ${Math.floor((64 << 20) / widest)} lines of ${widest} bytes`);

// The address, in a context of its own: no choice kept there; a server started anew, its rates fresh.
({ wt, receiver } = await serve());
const fresh = await personal();
const ahead = log().length;
tab = await open(fresh, "?telemetry=1");
say(!(await visible(tab, "#ask")) && (await visible(tab, "#telemetry")) && (await tab.locator("#sending input").isChecked()),
  "?telemetry=1: no question, the panel shown, the toggle on");
for (let i = 0; i < 50 && log().length < ahead + 1; i++) await sleep(100);
say(log().length === ahead + 1, `sent once as the fill ended, the page still visible: ${log().length - ahead} lines`);
const filled = JSON.parse(JSON.parse(log().at(-1) ?? '{"report":"{}"}').report);
say(filled.schema === SCHEMA && filled.by === "address" && filled.sent === 1 && Number.isInteger(filled.fillMs) && Number.isInteger(filled.allViewableMs)
  && Number.isInteger(filled.allExactMs) && filled.series?.fillFrames === N && filled.view?.held === N,
  `the fill's report has the delivery's times: fill ${filled.fillMs} ms, every slice viewable ${filled.allViewableMs} ms, exact ${filled.allExactMs} ms`);
say(/^window: \d+ ahead/m.test(await tab.textContent("#telemetry")), "the panel shows the counts it sends");
await leave(tab, ahead + 2);
say(log().length === ahead + 2 && JSON.parse(JSON.parse(log().at(-1)).report).sent === 2, "and once more at the hide");
tab = await open(fresh);
say(await visible(tab, "#ask"), "the address kept no choice: the next visit without it asks");
say(!(await visible(tab, "#telemetry")), "and shows no panel");
await tab.close();
await fresh.close();

({ wt, receiver } = await serve(false));
say((await post(aReport("x"), { from: "127.0.0.7" })) === 404, "a server with no --reports answers a report 404");
tab = await open(context);
say(!(await visible(tab, "#ask")) && !(await visible(tab, "#sending")), "and its page shows no choice");
const [other] = await Promise.all([tab.waitForEvent("download"), tab.click("#report")]);
say(JSON.parse(readFileSync(await other.path(), "utf8")).series.frames === N, "the button saves the report all the same");
await tab.close();
await browser.close();
console.log(failures.length ? `telemetry check: ${failures.length} failing` : "telemetry check: ok");
process.exit(failures.length ? 1 : 0);
