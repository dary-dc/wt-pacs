// The touch screen's panel photographed after the first picture is painted, over the gate's grey series and a bright one
// (the same frames under a window that whites them out), at 360 x 740, 412 x 915 and 915 x 412: hidden, tapped, every
// control shown by style. `--boxes FILE` instead writes every element's box at 1280 x 800 without touch, for a diff.
//   node shots.mjs ROOT OUTDIR [--boxes FILE]
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { mkdtempSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const [ROOT, OUT] = process.argv.slice(2);
const boxes = process.argv.includes("--boxes") && process.argv[process.argv.indexOf("--boxes") + 1];
const T = mkdtempSync(path.join(tmpdir(), "look-"));
const kids = [];
process.on("exit", () => kids.forEach((c) => c.kill("SIGKILL")));
const started = (c, re) => new Promise((ok, no) => { let o = ""; c.stdout.on("data", (d) => { o += d; const m = re.exec(o); if (m) ok(m); }); c.once("exit", (x) => no(new Error(`exited ${x}: ${o}`))); });
async function freePort() { const s = createSocket("udp4"); await new Promise((r) => s.bind(0, "127.0.0.1", r)); const { port } = s.address(); await new Promise((r) => s.close(r)); return port; }

function series(name, center, width) {
  mkdirSync(`${T}/${name}`);
  for (const i of ["000", "001", "002"]) execFileSync("cp", [`${ROOT}/client/contract/frames/grey-16.j2c`, `${T}/${name}/${i}.htj2k`]);
  const d = readFileSync(`${ROOT}/client/contract/frames/grey-16.xxh3`, "utf8").trim();
  writeFileSync(`${T}/${name}.meta.json`, JSON.stringify({ frameCount: 3, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT",
    window: { center: [center], width: [width], function: "LINEAR" }, digests: { algorithm: "xxh3-64", frames: [d, d, d] } }));
  execFileSync(`${ROOT}/target/release/pack-series`, ["--metadata", `${T}/${name}.meta.json`, "--frames", `${T}/${name}`, "--output", `${T}/${name}.sbnd`]);
  return `${T}/${name}.sbnd`;
}
async function host(sbnd, name) {
  const key = `${T}/${name}-key.pem`, cert = `${T}/${name}-cert.pem`;
  execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert, "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
  const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
  const port = await freePort();
  const s = spawn(`${ROOT}/target/release/series-server`, ["--port", String(port), "--bind", "127.0.0.1", "--series", sbnd, "--cert-pem", cert, "--key-pem", key], { stdio: ["ignore", "pipe", "inherit"] });
  kids.push(s); await started(s, /transport=/);
  const b = readFileSync(sbnd);
  writeFileSync(`${T}/${name}.json`, b.subarray(16 + 12 * b.readUInt32LE(12), 16 + 12 * b.readUInt32LE(12) + b.readUInt32LE(8)));
  writeFileSync(`${T}/${name}-transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
  const h = spawn("python3", [`${ROOT}/server/dev-server.py`, "--port", "0", "--metadata", `${T}/${name}.json`, "--transport", `${T}/${name}-transport.json`], { stdio: ["ignore", "pipe", "inherit"] });
  kids.push(h);
  const [, p] = await started(h, /port=(\d+)/);
  return `http://127.0.0.1:${p}/`;
}

const browser = await createRequire(import.meta.url)("playwright").chromium.launch();
const painted = (tab) => tab.waitForFunction(() => /^\d+ \/ \d+$/.test(document.getElementById("number").textContent), null, { timeout: 30000 });
if (boxes) {
  const url = await host(series("grey", 30000, 60000), "grey");
  const tab = await (await browser.newContext({ viewport: { width: 1280, height: 800 } })).newPage();
  await tab.goto(url);
  await tab.waitForFunction(() => /^frame \d+ of \d+/.test(document.getElementById("status").textContent), null, { timeout: 30000 });
  await tab.waitForTimeout(500);
  writeFileSync(boxes, await tab.evaluate(() => [...document.body.querySelectorAll("*")].map((e) => {
    const b = e.getBoundingClientRect(); return `${e.tagName}#${e.id} ${b.x},${b.y},${b.width},${b.height}`; }).join("\n")));
} else {
  mkdirSync(OUT, { recursive: true });
  for (const [picture, c, w] of [["grey", 30000, 60000], ["bright", 2000, 4000]]) {
    const url = await host(series(picture, c, w), picture);
    for (const [width, height] of [[360, 740], [412, 915], [915, 412]]) {
      const tab = await (await browser.newContext({ viewport: { width, height }, hasTouch: true, isMobile: true, deviceScaleFactor: 1 })).newPage();
      await tab.goto(url);
      await painted(tab);
      // Zoomed in, the bright picture lies under the number, the slider and the panel.
      if (picture === "bright") for (let i = 0; i < 4; i++) await tab.keyboard.press("+");
      await tab.waitForTimeout(200);
      const at = (what) => tab.screenshot({ path: path.join(OUT, `${width}x${height}-${picture}-${what}.png`) });
      await at("hidden");
      await tab.tap("#view", { position: { x: width / 2, y: height / 2 } });
      await tab.waitForTimeout(300);
      await at("tapped");
      // The page hides these by state (one series, no exact one, no host keeping reports): shown as the page would show them.
      await tab.evaluate(() => { for (const id of ["list", "lossless", "finger", "sending", "full"]) document.getElementById(id).hidden = false; });
      await tab.waitForTimeout(100);
      await at("shown");
      await tab.context().close();
    }
  }
}
await browser.close();
process.exit(0);
