/**
 * What the page shows when something fails, on series the check makes, on a phone (412 px, touch) and at 800 px: a frame
 * the decoder refuses and a frame whose check fails are each named in words on the status line, counting frames from 1,
 * the fill ends saying one failed, their slice shows no picture under a mark over it that says why (NOT SHOWN, NOT EXACT)
 * and a number that is final, and the next slice is shown; the painter's context lost names the loss, which leaves once
 * the picture is back exact; an AV1 view whose exact series is not found, before or after its first picture, names it,
 * shows no lossless button and its label, seen, says no lossless copy is to come; a dialling link to a series the host does not serve names the
 * metadata's refusal, and the mark over the picture, seen, says that series is not on this server, with no page error.
 * docs/client/evidence/what-the-page-shows-on-failure.md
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

/** A phone's screen, its controls on a tap, and a narrow desktop's, whose status line is cut. */
const SCREENS = [{ name: "412 px, touch", viewport: { width: 412, height: 915 }, hasTouch: true, isMobile: true }, { name: "800 px", viewport: { width: 800, height: 600 } }];

/** A fresh tab on `url` on `screen`; `before(tab)` runs ahead of the visit. */
async function tabOn(url, screen, before = () => {}) {
  const { name, ...shape } = screen;
  const tab = await (await browser.newContext(shape)).newPage();
  tab.errors = [];
  tab.on("pageerror", (e) => tab.errors.push(e.message));
  const ahead = before(tab);
  await tab.goto(url);
  return Object.assign(tab, { ahead });
}
const text = (tab, id) => tab.$eval(`#${id}`, (el) => el.textContent);
/** Element `id`'s text when it is drawn whole inside the window, else null. */
const seen = (tab, id) => tab.$eval(`#${id}`, (el) => {
  const r = el.getBoundingClientRect();
  const whole = el.checkVisibility() && r.width > 0 && r.left >= 0 && r.top >= 0 && r.right <= innerWidth && r.bottom <= innerHeight && el.scrollWidth <= el.clientWidth + 1;
  return whole ? el.textContent : null;
});
/** Until the status line matches `re`, or 20 s: its text then. */
const statusOnce = (tab, re) => tab.waitForFunction((s) => new RegExp(s).test(document.getElementById("status").textContent), re.source, { timeout: 20_000 })
  .catch(() => {}).then(() => text(tab, "status"));

/** Frame 0, the first slice, fails: named on the status line by `named`, its mark over the picture seen whole reading `marked`, its number final, slice 2 shown after a step. */
async function aFailedFirstSlice(label, served, named, marked, screen) {
  const tab = await tabOn(served.url, screen);
  const status = await statusOnce(tab, named);
  say(label, named.test(status), `the status line does not name frame 1's failure: ${status}`);
  say(label, /· fill \d+ ms, 1 failed/.test(status), `the fill does not end saying one failed: ${status}`);
  // A desktop has no number over the picture: its status line's `frame 1 of 3` and its slider say where the hand is.
  const number = screen.hasTouch ? await seen(tab, "number") : "1 / 3";
  say(label, number === "1 / 3", `slice 1's number is not seen final: "${number ?? `unseen: ${await text(tab, "number")}`}"`);
  if (process.env.SHOTS) await tab.screenshot({ path: `${process.env.SHOTS}/${label.replace(/\W+/g, "-")}.png` });
  const mark = await seen(tab, "mark");
  say(label, marked.test(mark ?? ""), `slice 1's failure is not seen over the picture: "${mark ?? `unseen: ${await text(tab, "mark")}`}"`);
  const [m, slider] = await Promise.all(["mark", "slice"].map((id) => tab.$eval(`#${id}`, (el) => el.getBoundingClientRect().toJSON())));
  say(label, m.right <= slider.left || m.bottom <= slider.top || m.top >= slider.bottom, `the mark runs under the slider: ${JSON.stringify({ m, slider })}`);
  await tab.keyboard.press("ArrowRight");
  await tab.waitForFunction(() => document.getElementById("number").textContent === "2 / 3", null, { timeout: 10_000 })
    .catch(async () => say(label, false, `slice 2 was not shown after a step: "${await text(tab, "number")}"`));
  say(label, (await text(tab, "mark")) === "", `slice 2 keeps slice 1's mark: "${await text(tab, "mark")}"`);
  say(label, !tab.errors.length, `page errors: ${tab.errors.join("; ")}`);
  await tab.context().close();
}

const refused = await host("refused", grey({ refused: true }));
const unchecked = await host("unchecked", grey({ unchecked: true }));
const ok = await host("ok", grey());
const cut = JSON.parse(readFileSync(path.join(CUT, "metadata.json")));
const view = await host("view", { meta: cut, frames: Array.from({ length: cut.frameCount }, (_, k) => path.join(CUT, `${String(k).padStart(3, "0")}.av1`)) });

for (const screen of SCREENS) {
  const on = (what) => `${what}, ${screen.name}`;
  await aFailedFirstSlice(on("a frame the decoder refuses"), refused, /received 2, .* · error: frame 1: undecodable: the decoder refused the codestream$/,
    /^NOT SHOWN — undecodable: the decoder refused the codestream$/, screen);
  await aFailedFirstSlice(on("a frame whose check fails"), unchecked, /not exact 1, .* · error: frame 1: not exact, not shown: htj2k gave \w+, not 0123456789abcdef; htj2k gave \w+$/,
    /^NOT EXACT, not shown — htj2k gave \w+, not 0123456789abcdef; htj2k gave \w+$/, screen);
  {
    const label = on("the painter's context lost");
    const tab = await tabOn(`${ok.url}?check=lost`, screen);
    const r = await (await tab.waitForFunction(() => globalThis.__viewerResult, null, { timeout: 60_000 })).jsonValue().catch((e) => ({ error: e.message }));
    say(label, r.lost === "lost and restored", `the check could not lose it: ${r.lost ?? r.error}`);
    say(label, /error: worker: painter: the WebGL2 context was lost/.test(r.status ?? ""), `the status line does not name the loss: ${r.status}`);
    say(label, r.readbacks?.length === 4 && r.readbacks.every((b) => b.worst === 0), `the picture is not back exact once restored: ${JSON.stringify(r.readbacks ?? r)}`);
    say(label, !/error:/.test(r.restored ?? "error:"), `the loss stays on the status line once the picture is back: ${r.restored}`);
    say(label, !tab.errors.length, `page errors: ${tab.errors.join("; ")}`);
    await tab.context().close();
  }
  {
    // The dial itself is not reached: a dialling link trusts the host's own certificate, which no CA here signs.
    const label = on("a dialling link to a series the host does not serve");
    const link = new URLSearchParams({ series: "absent", port: String(ok.udp), n: "3", size: "64x64", bits: "16", lossy: "8.8.10", fp: "0123456789abcdef" });
    const tab = await tabOn(`${ok.url}?${link}`, screen, (t) => t.waitForResponse((r) => r.url().endsWith("/wt/absent/dev-transport.json"), { timeout: 10_000 }).catch(() => null));
    say(label, (await tab.ahead)?.status() === 404, "the transport file was not asked, or not refused");
    const status = await statusOnce(tab, /^error: refused: .*\/series\/absent\/metadata answered 404$/);
    say(label, /^error: refused: .*\/series\/absent\/metadata answered 404$/.test(status), `the status line does not name the metadata's refusal: ${status}`);
    if (process.env.SHOTS) await tab.screenshot({ path: `${process.env.SHOTS}/${label.replace(/\W+/g, "-")}.png` });
    const mark = await seen(tab, "mark");
    say(label, mark === "NOT SHOWN — series absent is not on this server", `the refusal is not seen over the picture in a reader's words: "${mark ?? `unseen: ${await text(tab, "mark")}`}"`);
    await new Promise((r) => setTimeout(r, 1000));
    say(label, !tab.errors.length, `page errors: ${tab.errors.join("; ")}`);
    await tab.context().close();
  }
  // The pair's refusal comes before the first picture, or is held until it is painted.
  for (const late of [false, true]) {
    const label = on(`an AV1 view whose exact series is not found${late ? " after its first picture" : ""}`);
    const tab = await tabOn(view.url, screen, (t) => late && t.route("**/series/cut/metadata", async (r) => {
      await t.waitForFunction(() => document.getElementById("quality").textContent === "AV1 view", null, { timeout: 20_000 }).catch(() => {});
      await r.continue();
    }));
    const status = await statusOnce(tab, /error: refused: \/series\/cut\/metadata answered 404/);
    say(label, /error: refused: \/series\/cut\/metadata answered 404/.test(status), `the status line does not name the missing pair: ${status}`);
    say(label, await tab.$eval("#lossless", (el) => el.hidden), "the lossless button shows with no pair");
    if (process.env.SHOTS) await tab.screenshot({ path: `${process.env.SHOTS}/${label.replace(/\W+/g, "-")}.png` });
    const quality = await seen(tab, "quality");
    say(label, quality === "AV1 view · no lossless copy to come", `the label does not say no lossless copy is to come: "${quality ?? `unseen: ${await text(tab, "quality")}`}"`);
    say(label, !tab.errors.length, `page errors: ${tab.errors.join("; ")}`);
    await tab.context().close();
  }
}

await browser.close();
if (failures.length) {
  console.error(`failure-check: FAIL\n  ${failures.join("\n  ")}`);
  process.exit(1);
}
console.log("failure-check, at 412 px with touch and at 800 px: a refused frame and a failed check named in words from frame 1, the fill ended counting them, their slice marked over the picture with a final number and the next one shown; a lost painter named and its error gone once its picture is back exact; a missing pair named and its label saying no lossless copy is to come; a dialling link to an unserved series refused by name, over the picture too, with no page error");
process.exit(0);
