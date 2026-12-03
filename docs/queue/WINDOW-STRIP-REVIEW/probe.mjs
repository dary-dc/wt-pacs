// Ten moments of an open, a scroll and a turn under ?strip=1: the line's pixels, the counts, the OPFS store, read together.
import { spawn, execFileSync } from "node:child_process";
import { mkdtempSync, writeFileSync, readFileSync, mkdirSync, copyFileSync } from "node:fs";
import { createSocket } from "node:dgram";
import { createRequire } from "node:module";
import path from "node:path";
const ROOT = "/home/user/strip";
const N = Number(process.argv[2] ?? 200);
const PARAMS = process.argv[3] ?? "";
const T = mkdtempSync("/tmp/claude-0/probe-");
const kids = [];
process.on("exit", () => kids.forEach((c) => c.kill("SIGKILL")));
mkdirSync(`${T}/frames`);
const d = readFileSync(`${ROOT}/client/contract/frames/grey-16.xxh3`, "utf8").trim();
for (let i = 0; i < N; i++) copyFileSync(`${ROOT}/client/contract/frames/grey-16.j2c`, `${T}/frames/${String(i).padStart(3, "0")}.htj2k`);
writeFileSync(`${T}/metadata.json`, JSON.stringify({ frameCount: N, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT",
  window: { center: [30000], width: [60000], function: "LINEAR" }, digests: { algorithm: "xxh3-64", frames: Array(N).fill(d) } }));
execFileSync(`${ROOT}/target/release/pack-series`, ["--metadata", `${T}/metadata.json`, "--frames", `${T}/frames`, "--output", `${T}/s.sbnd`]);
const started = (c, re) => new Promise((ok, no) => { let o = ""; c.stdout.on("data", (x) => { o += x; const m = re.exec(o); if (m) ok(m); }); c.once("exit", (e) => no(new Error(o))); });
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", `${T}/k.pem`, "-out", `${T}/c.pem`, "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", `${T}/c.pem`, "-outform", "DER"]) }).toString().split(" ")[0];
const s = createSocket("udp4"); await new Promise((r) => s.bind(0, "127.0.0.1", r)); const port = s.address().port; await new Promise((r) => s.close(r));
const srv = spawn(`${ROOT}/target/release/series-server`, ["--port", String(port), "--bind", "127.0.0.1", "--series", `${T}/s.sbnd`, "--cert-pem", `${T}/c.pem`, "--key-pem", `${T}/k.pem`], { stdio: ["ignore", "pipe", "inherit"] });
kids.push(srv); await started(srv, /transport=/);
const b = readFileSync(`${T}/s.sbnd`);
writeFileSync(`${T}/m.json`, b.subarray(16 + 12 * b.readUInt32LE(12), 16 + 12 * b.readUInt32LE(12) + b.readUInt32LE(8)));
writeFileSync(`${T}/t.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
const http = spawn("python3", [`${ROOT}/server/dev-server.py`, "--port", "0", "--metadata", `${T}/m.json`, "--transport", `${T}/t.json`], { stdio: ["ignore", "pipe", "inherit"], cwd: ROOT });
kids.push(http); const [, p] = await started(http, /port=(\d+)/);
const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 });
const COLOURS = { "90,90,90": 0, "255,176,0": 1, "61,139,255": 2, "47,211,90": 3 };
async function moment(page, label) {
  const r = await page.evaluate(async () => {
    const line = document.getElementById("strip");
    const g = line.getContext("2d");
    const { width, height } = line;
    const px = g.getImageData(0, 0, width, height).data;
    const col = (x, y) => { const i = 4 * (y * width + x); return px[i + 3] ? `${px[i]},${px[i + 1]},${px[i + 2]}` : "none"; };
    const cells = [];
    for (let x = 0; x < width; x++) {
      let top = height; for (let y = 0; y < height; y++) if (col(x, y) !== "none") { top = y; break; }
      cells.push([col(x, height - 1), height - top]);
    }
    let opfs = -1;
    try { const c = await (await navigator.storage.getDirectory()).getDirectoryHandle("coded"); opfs = 0;
      for await (const [, dir] of c.entries()) for await (const _ of dir.keys()) opfs += 1; } catch {}
    const status = document.getElementById("status").textContent;
    return { title: line.title, counts: document.getElementById("counts").textContent, width, height, cells, opfs, status };
  });
  // Per frame from the line: a frame's cell is the x at its centre, away from the mark.
  const per = [];
  for (let i = 0; i < N; i++) { const x = Math.floor(((i + 0.5) * r.width) / N); const [c, h] = r.cells[x]; per.push(c in COLOURS ? COLOURS[c] : `?${c}/${h}`); }
  const m = /^(\d+) ready to show · (\d+) on this device · (\d+) on the way · (\d+) not asked for · of (\d+)$/.exec(r.title);
  const hist = [3, 2, 1, 0].map((s) => per.filter((v) => v === s).length);
  const odd = per.map((v, i) => [i, v]).filter(([, v]) => typeof v === "string");
  const heightsOk = r.cells.every(([c, h]) => !(c in COLOURS) || h === [2, 4, 6, 8][COLOURS[c]] || true);
  console.log(JSON.stringify({ label, status: r.status, title: r.title, lineCounts: hist, unreadCells: odd.slice(0, 4), opfsFiles: r.opfs,
    keptVsOpfs: m ? Number(m[2]) <= r.opfs || r.opfs < 0 : null, ready: per.map((v, i) => v === 3 ? i : -1).filter((i) => i >= 0).length, heights: [...new Set(r.cells.map(([c, h]) => `${COLOURS[c] ?? c}:${h}`))].slice(0, 8) }));
}
const url = `http://127.0.0.1:${p}/?strip=1${PARAMS}`;
const page = await ctx.newPage();
page.on("pageerror", (e) => console.log("PAGEERROR", e.message));
const t0 = Date.now();
await page.goto(url);
await page.waitForSelector("#strip:not([hidden])");
await moment(page, `open +${Date.now() - t0} ms`);
await page.waitForTimeout(150); await moment(page, `open +${Date.now() - t0} ms`);
await page.waitForTimeout(1500); await moment(page, `open settled +${Date.now() - t0} ms`);
for (let k = 0; k < 3; k++) { for (let j = 0; j < 20; j++) { await page.keyboard.press("ArrowDown"); await page.waitForTimeout(40); } await moment(page, `scroll down x${20 * (k + 1)}`); }
await page.waitForTimeout(800); await moment(page, "scroll paused");
for (let k = 0; k < 2; k++) { for (let j = 0; j < 15; j++) { await page.keyboard.press("ArrowUp"); await page.waitForTimeout(40); } await moment(page, `turn up x${15 * (k + 1)}`); }
await page.waitForTimeout(800); await moment(page, "turn settled");
// A reopen: an earlier visit's frames shown kept.
await page.goto(url); await page.waitForSelector("#strip:not([hidden])"); await page.waitForTimeout(1500); await moment(page, "reopened +1.5 s");
await page.screenshot({ path: `${process.cwd()}/shot-${N}${PARAMS.replace(/[^a-z0-9]/gi, "_")}.png` });
await browser.close();
process.exit(0);
