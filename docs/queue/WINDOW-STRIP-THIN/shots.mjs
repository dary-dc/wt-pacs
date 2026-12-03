// WINDOW-STRIP-THIN's pictures: the page with ?strip=1 on 515 copies of the contract's grey frame, after a first visit kept frames 0-149
// and a second visit, on demand, scrolled to frame 300; at a phone's width (Pixel 7 emulated) and as a 1280x720 desktop shared at low
// quality (halved, JPEG quality 20). Needs the series-server and pack-series built (CARGO_TARGET_DIR) and the client's vendor files.
//   ROOT=<checkout> OUT=<dir> NODE_PATH=$(npm root -g) node shots.mjs
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = path.resolve(process.env.ROOT);
const OUT = path.resolve(process.env.OUT ?? ".");
const TARGET = path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release");
const N = 515;
const T = mkdtempSync(path.join(tmpdir(), "strip-shots-"));
const children = [];
process.on("exit", () => children.forEach((c) => c.kill("SIGKILL")));
const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});

mkdirSync(`${T}/frames`);
const digest = readFileSync(`${ROOT}/client/contract/frames/grey-16.xxh3`, "utf8").trim();
for (let i = 0; i < N; i++) copyFileSync(`${ROOT}/client/contract/frames/grey-16.j2c`, `${T}/frames/${String(i).padStart(3, "0")}.htj2k`);
const meta = { frameCount: N, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT", window: { center: [30000], width: [60000], function: "LINEAR" },
  digests: { algorithm: "xxh3-64", frames: Array(N).fill(digest) } };
writeFileSync(`${T}/metadata.json`, JSON.stringify(meta));
execFileSync(`${TARGET}/pack-series`, ["--metadata", `${T}/metadata.json`, "--frames", `${T}/frames`, "--output", `${T}/s.sbnd`]);
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", `${T}/key.pem`, "-out", `${T}/cert.pem`,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", `${T}/cert.pem`, "-outform", "DER"]) }).toString().split(" ")[0];
const s = createSocket("udp4");
await new Promise((r) => s.bind(0, "127.0.0.1", r));
const { port } = s.address();
await new Promise((r) => s.close(r));
const server = spawn(`${TARGET}/series-server`, ["--port", String(port), "--bind", "127.0.0.1", "--series", `${T}/s.sbnd`, "--cert-pem", `${T}/cert.pem`, "--key-pem", `${T}/key.pem`], { stdio: ["ignore", "pipe", "inherit"] });
children.push(server);
await started(server, /transport=/);
writeFileSync(`${T}/transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
const http = spawn("python3", [`${ROOT}/server/dev-server.py`, "--port", "0", "--metadata", `${T}/metadata.json`, "--transport", `${T}/transport.json`], { cwd: ROOT, stdio: ["ignore", "pipe", "inherit"] });
children.push(http);
const [, p] = await started(http, /port=(\d+)/);
const url = `http://127.0.0.1:${p}/?fill=0&strip=1`;

const pw = createRequire(import.meta.url)("playwright");
const browser = await pw.chromium.launch();
const shot = async (name, options) => {
  const context = await browser.newContext(options);
  const tab = await context.newPage();
  const visit = async (to) => {
    await tab.goto(url);
    await tab.waitForFunction(() => /^\d+ ready/.test(document.getElementById("counts").textContent), null, { timeout: 60000 });
    for (let i = 0; i < to; i += 5) { for (let k = 0; k < 5; k++) await tab.keyboard.press("ArrowDown"); await tab.waitForTimeout(20); }
  };
  await visit(149);
  await tab.waitForTimeout(1500);
  await visit(300);
  await tab.waitForTimeout(300);
  const file = `${OUT}/${name}.png`;
  await tab.screenshot({ path: file });
  const title = await tab.getAttribute("#strip", "title");
  await context.close();
  return title;
};
console.log("phone:", await shot("phone-pixel7", { ...pw.devices["Pixel 7"] }));
console.log("desktop:", await shot("desktop-1280", { viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 }));
const tab = await browser.newPage();
const src = `data:image/png;base64,${readFileSync(`${OUT}/desktop-1280.png`).toString("base64")}`;
const jpeg = await tab.evaluate(async (src) => {
  const i = new Image();
  i.src = src;
  await i.decode();
  const c = Object.assign(document.createElement("canvas"), { width: 640, height: 360 });
  c.getContext("2d").drawImage(i, 0, 0, 640, 360);
  return c.toDataURL("image/jpeg", 0.2);
}, src);
writeFileSync(`${OUT}/desktop-shared-640-q20.jpg`, Buffer.from(jpeg.split(",")[1], "base64"));
await browser.close();
process.exit(0);
