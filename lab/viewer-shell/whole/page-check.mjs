// The page's half alone: the release's viewer, its view replaced, driven in headless Chromium against a stand-in for the
// app that paints nothing and answers as the app's view does. Fails on a gesture that sends or hears other than expected.
//   node lab/viewer-shell/whole/page-check.mjs REV [OUT]   (playwright on NODE_PATH)
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";
import { createRequire } from "node:module";

const here = path.dirname(new URL(import.meta.url).pathname);
const [rev = "origin/claude/release-v0", out = fs.mkdtempSync(path.join(os.tmpdir(), "whole-"))] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const n = 30;
const common = { frameCount: n, width: 64, height: 64, bitsStored: 12, signed: false, channels: 1, sourceFingerprint: "0123456789abcdef", window: { center: [2048], width: [4096] } };
const view = { ...common, codec: "av1", lossy: { q: 8, g: 1, depth: 10, bitsStored: 12 }, exactSeries: "exact-one" };
const exact = { ...common, codec: "htj2k", digests: { algorithm: "xxh3-64", frames: Array.from({ length: n }, (_, i) => i.toString(16).padStart(16, "0")) } };
fs.writeFileSync(path.join(out, "view.json"), JSON.stringify(view));
fs.writeFileSync(path.join(out, "exact.json"), JSON.stringify(exact));
const site = path.join(out, "site");
execFileSync("bash", [path.join(here, "site.sh"), rev, site, path.join(out, "view.json"), "exact-one", path.join(out, "exact.json"), "https://10.0.2.2:4433/", "0".repeat(64)], { stdio: "inherit" });

const TYPES = { ".js": "text/javascript", ".mjs": "text/javascript", ".html": "text/html", ".json": "application/json", ".css": "text/css" };
const asked = [];
const server = http.createServer((req, res) => {
  const p = new URL(req.url, "http://x").pathname;
  const file = path.join(site, p);
  const ok = file.startsWith(site) && fs.existsSync(file) && fs.statSync(file).isFile();
  asked.push(`${ok ? 200 : 404} ${p}`);
  res.writeHead(ok ? 200 : 404, { "Content-Type": TYPES[path.extname(p)] ?? (p.includes("metadata") ? "application/json" : "text/plain") });
  res.end(ok ? fs.readFileSync(file) : "");
}).listen(0, "127.0.0.1");
await new Promise((r) => server.once("listening", r));
const origin = `http://127.0.0.1:${server.address().port}`;

/** The app's view as a stand-in: every frame held at once, each show painted, an exact frame a moment after it is asked. */
function standIn() {
  let current = 0, exactOn = new Set(), window_ = { center: 2048, width: 4096 }, meta;
  const reply = (s) => setTimeout(() => globalThis.appView.receive(JSON.stringify(s)), 5);
  const shown = (i) => ({ event: "shown", i, painted: true, differing: 0, window: window_, exact: exactOn.has(i) ? true : null,
    quality: exactOn.has(i) ? "lossless" : "optimal", about: { route: "app" } });
  globalThis.standInMarks = {};
  globalThis.appViewStandIn = {
    postMessage(s) {
      const m = JSON.parse(s);
      if (m.kind === "connect") {
        meta = m.meta;
        reply([{ reply: m.id, value: { connected: true } }, { event: "progress", progress: { have: meta.frameCount, total: meta.frameCount, fillMs: 40, seen: { exact: 0, inexact: 0, unchecked: meta.frameCount, routes: { app: meta.frameCount } } } }]);
      } else if (m.kind === "exactOnView") reply([{ reply: m.id, value: null }]);
      else if (m.kind === "show") reply([shown((current = m.i))]);
      else if (m.kind === "display") {
        if (m.display.window) window_ = m.display.window;
        reply([shown(current)]);
      } else if (m.kind === "exact") {
        const i = current;
        setTimeout(() => (exactOn.add(i), i === current && reply([shown(i)])), 200);
        reply([{ ...shown(i), quality: "asking" }]);
      } else if (m.kind === "telemetry") reply([{ reply: m.id, error: "the app's view keeps no telemetry" }]);
      else if (m.kind === "lab") globalThis.standInMarks[m.mark] = m.page ?? true;
    },
  };
}

const browser = await createRequire(import.meta.url)("playwright").chromium.launch();
const page = await browser.newPage({ hasTouch: true, isMobile: true, viewport: { width: 412, height: 915 } });
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
await page.addInitScript(standIn);
await page.goto(`${origin}/client/viewer/index.html?drive=1`);
const consoled = [];
page.on("console", (m) => m.type() === "error" && consoled.push(m.text()));
await page.waitForFunction(() => globalThis.standInMarks?.before, null, { timeout: 60_000 }).catch(async (e) => {
  console.log(await page.evaluate(() => [globalThis.driveAt, document.getElementById("status").textContent, document.getElementById("quality").textContent]), errors, asked.filter((a) => a.startsWith("404")));
  throw e;
});
const before = await page.evaluate(() => globalThis.standInMarks.before);
await browser.close();
server.close();
fs.writeFileSync(path.join(out, "page-check.json"), JSON.stringify({ before, asked, errors, consoled }, null, 1));

const step = Object.fromEntries(before.steps.map((s) => [s.name, s]));
const sent = (s, kind) => s.messages[`sent ${kind}`]?.n ?? 0;
const claims = {
  "no page error": errors.length === 0,
  "nothing of transport, decode or paint asked but the three kept": !asked.some((a) => a.startsWith("200 ") && /^200 \/client\/(transport|paint\/(?!voi|reference)|decode\/(?!depth-cut|wasm-glue))/.test(a)),
  "a step is one show and one shown": sent(step.step, "show") === 1 && step.step.shown === 1,
  "a scroll of 12 × 16 px is 24 shows and 24 shown": sent(step.scroll, "show") === 24 && step.scroll.shown === 24,
  "a jump is one show": sent(step.jump, "show") === 1 && step.jump.lastShown === Math.floor((2 * n) / 3),
  "a contrast drag is a display a move": sent(step.contrast, "display") === 10 && step.contrast.shown === 10,
  "a pinch is a display a finger a move": sent(step.zoom, "display") === 20 && sent(step.pan, "display") === 20,
  "cine shows frames on the page's clock": sent(step.cine, "show") >= 10,
  "lossless is one exact and ends lossless": sent(step.lossless, "exact") === 1 && step.lossless.seen.quality === "✓ Lossless",
};
for (const [claim, ok] of Object.entries(claims)) console.log(`${ok ? "ok  " : "FAIL"} ${claim}`);
console.log(`${out}/page-check.json`);
process.exit(Object.values(claims).every(Boolean) ? 0 : 1);
