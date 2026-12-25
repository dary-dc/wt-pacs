/**
 * What the page shows when something fails, on series the check makes: a frame the decoder refuses and a frame whose
 * check fails are each named on the status line, their slice shown with no picture (the failed check marked NOT EXACT),
 * and the next slice shown; the painter's context lost names the loss, and the picture comes back exact once it is
 * restored; an AV1 view whose exact series is not found names it and shows no lossless button; a dialling link whose
 * transport file is not found leaves no unhandled rejection. docs/client/evidence/what-the-page-shows-on-failure.md
 *
 *   NODE_PATH=$(npm root -g) node client/viewer/failure-check.mjs
 */
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const BIN = path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release");
const T = mkdtempSync(path.join(tmpdir(), "failure-check-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });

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

const GREY = path.join(ROOT, "client/contract/frames/grey-16.j2c");
const CUT = path.join(ROOT, "client/contract/av1/payloads/depth-cut");

/** A 3-frame grey series: frame 0 garbage under `refused`, or given a digest it does not have under `unchecked`. */
function grey({ refused = false, unchecked = false } = {}) {
  const meta = { frameCount: 3, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT", window: { center: [30000], width: [60000], function: "LINEAR" },
    digests: { algorithm: "xxh3-64", frames: [unchecked ? "0123456789abcdef" : digest, digest, digest] } };
  return { meta, frames: [refused ? Buffer.alloc(200, 0x55) : GREY, GREY, GREY] };
}

/** The series `meta` of `frames` (a path or the bytes) served on its own host. */
async function host(name, { meta, frames }) {
  const d = `${T}/${name}`;
  mkdirSync(`${d}/frames`, { recursive: true });
  const ext = meta.codec === "av1" ? "av1" : "htj2k";
  for (const [k, f] of frames.entries()) {
    const to = `${d}/frames/${String(k).padStart(3, "0")}.${ext}`;
    if (typeof f === "string") copyFileSync(f, to);
    else writeFileSync(to, f);
  }
  writeFileSync(`${d}/meta.json`, JSON.stringify(meta));
  execFileSync(path.join(BIN, "pack-series"), ["--metadata", `${d}/meta.json`, "--frames", `${d}/frames`, "--output", `${d}/s.sbnd`], { stdio: "ignore" });
  const udp = await freeUdpPort();
  const server = spawn(path.join(BIN, "series-server"), ["--port", String(udp), "--bind", "127.0.0.1", "--series", `${d}/s.sbnd`, "--cert-pem", cert, "--key-pem", key],
    { stdio: ["ignore", "pipe", "inherit"] });
  children.push(server);
  await started(server, /transport=/);
  writeFileSync(`${d}/transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${udp}/`, cert_sha256: hash, client: "ts" }));
  const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--metadata", `${d}/meta.json`, "--transport", `${d}/transport.json`],
    { stdio: ["ignore", "pipe", "inherit"] });
  children.push(http);
  const [, port] = await started(http, /port=(\d+)/);
  return { url: `http://127.0.0.1:${port}/`, udp };
}

const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
const failures = [];
const say = (label, ok, why) => ok || failures.push(`${label}: ${why}`);

/** A fresh tab on `url`; `before(tab)` runs ahead of the visit. */
async function tabOn(url, before = () => {}) {
  const tab = await (await browser.newContext({ viewport: { width: 800, height: 600 } })).newPage();
  tab.errors = [];
  tab.on("pageerror", (e) => tab.errors.push(e.message));
  const ahead = before(tab);
  await tab.goto(url);
  return Object.assign(tab, { ahead });
}
const text = (tab, id) => tab.$eval(`#${id}`, (el) => el.textContent);
/** Until the status line matches `re`, or 20 s: its text then. */
const statusOnce = (tab, re) => tab.waitForFunction((s) => new RegExp(s).test(document.getElementById("status").textContent), re.source, { timeout: 20_000 })
  .catch(() => {}).then(() => text(tab, "status"));

/** Frame 0, the first slice, fails as `kind`: named on the status line, no picture under it, slice 2 shown after a step. */
async function aFailedFirstSlice(label, served, named) {
  const tab = await tabOn(served.url);
  const status = await statusOnce(tab, named);
  say(label, named.test(status), `the status line does not name frame 0's failure: ${status}`);
  say(label, (await text(tab, "number")).endsWith("…"), `slice 1 claims a picture: "${await text(tab, "number")}"`);
  const mark = await tab.$eval("#mark", (el) => ({ className: el.className, text: el.textContent }));
  await tab.keyboard.press("ArrowRight");
  await tab.waitForFunction(() => document.getElementById("number").textContent === "2 / 3", null, { timeout: 10_000 })
    .catch(async () => say(label, false, `slice 2 was not shown after a step: "${await text(tab, "number")}"`));
  say(label, !tab.errors.length, `page errors: ${tab.errors.join("; ")}`);
  await tab.context().close();
  return mark;
}

const refused = await aFailedFirstSlice("a frame the decoder refuses", await host("refused", grey({ refused: true })), /received 2, .* · error: frame 0: \S/);
say("a frame the decoder refuses", refused.text === "", `a mark on a frame never decoded: ${refused.text}`);
const unchecked = await aFailedFirstSlice("a frame whose check fails", await host("unchecked", grey({ unchecked: true })), /not exact 1, .* · error: frame 0: not exact: /);
say("a frame whose check fails", unchecked.className === "inexact" && unchecked.text.startsWith("NOT EXACT"), `the slice is not marked NOT EXACT: ${JSON.stringify(unchecked)}`);

const ok = await host("ok", grey());
{
  const label = "the painter's context lost";
  const tab = await tabOn(`${ok.url}?check=lost`);
  const r = await (await tab.waitForFunction(() => globalThis.__viewerResult, null, { timeout: 60_000 })).jsonValue().catch((e) => ({ error: e.message }));
  say(label, r.lost === "lost and restored", `the check could not lose it: ${r.lost ?? r.error}`);
  say(label, /error: worker: painter: the WebGL2 context was lost/.test(r.status ?? ""), `the status line does not name the loss: ${r.status}`);
  say(label, r.readbacks?.length === 4 && r.readbacks.every((b) => b.worst === 0), `the picture is not back exact once restored: ${JSON.stringify(r.readbacks ?? r)}`);
  say(label, !tab.errors.length, `page errors: ${tab.errors.join("; ")}`);
  await tab.context().close();
}
{
  // The dial itself is not reached: a dialling link trusts the host's own certificate, which no CA here signs.
  const label = "a dialling link whose transport file is not found";
  const link = new URLSearchParams({ series: "absent", port: String(ok.udp), n: "3", size: "64x64", bits: "16", lossy: "8.8.10", fp: "0123456789abcdef" });
  const tab = await tabOn(`${ok.url}?${link}`, (t) => t.waitForResponse((r) => r.url().endsWith("/wt/absent/dev-transport.json"), { timeout: 10_000 }).catch(() => null));
  say(label, (await tab.ahead)?.status() === 404, "the transport file was not asked, or not refused");
  await new Promise((r) => setTimeout(r, 1000));
  // The metadata's refusal is unread until the dial settles: docs/client/evidence/what-the-page-shows-on-failure.md §Found.
  const own = tab.errors.filter((e) => e.includes("dev-transport.json"));
  say(label, !own.length, `the transport file's refusal went unhandled: ${own.join("; ")}`);
  await tab.context().close();
}

{
  const label = "an AV1 view whose exact series is not found";
  const meta = JSON.parse(readFileSync(path.join(CUT, "metadata.json")));
  const frames = Array.from({ length: meta.frameCount }, (_, k) => path.join(CUT, `${String(k).padStart(3, "0")}.av1`));
  const tab = await tabOn((await host("view", { meta, frames })).url);
  const status = await statusOnce(tab, /error: refused: \/series\/cut\/metadata answered 404/);
  say(label, /error: refused: \/series\/cut\/metadata answered 404/.test(status), `the status line does not name the missing pair: ${status}`);
  say(label, await tab.$eval("#lossless", (el) => el.hidden), "the lossless button shows with no pair");
  say(label, !tab.errors.length, `page errors: ${tab.errors.join("; ")}`);
  await tab.context().close();
}

await browser.close();
if (failures.length) {
  console.error(`failure-check: FAIL\n  ${failures.join("\n  ")}`);
  process.exit(1);
}
console.log("failure-check: a refused frame and a failed check named, their slice unpainted and the next one shown; a lost painter named and its picture back exact; a missing pair named; a dialling link's missing transport file left no unhandled rejection");
process.exit(0);
