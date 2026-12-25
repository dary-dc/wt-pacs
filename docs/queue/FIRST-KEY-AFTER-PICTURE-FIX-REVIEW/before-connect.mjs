/**
 * A key on a picture painted before the dial settles moves the view, and the step is kept once it settles, in the
 * default preset and in on-demand: an 8-slice series loaded once, so its frames are in the downloader's cache, then
 * reloaded with its server stopped; the first picture comes from the cache while the dial is held, the right arrow
 * pressed then moves the number to slice 2, and once the server is continued and the slider shows, slice 2 is shown.
 * docs/client/design.md §Rules
 *
 *   NODE_PATH=$(npm root -g) node client/viewer/early-key-check.mjs
 */
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = path.resolve("/home/user/wt-pacs");
const BIN = path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release");
const T = mkdtempSync(path.join(tmpdir(), "early-key-check-"));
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

const n = 8;
const [key, cert] = [`${T}/key.pem`, `${T}/cert.pem`];
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
const digest = readFileSync(path.join(ROOT, "client/contract/frames/grey-16.xxh3"), "utf8").trim();
mkdirSync(`${T}/frames`);
for (let k = 0; k < n; k++) copyFileSync(path.join(ROOT, "client/contract/frames/grey-16.j2c"), `${T}/frames/${String(k).padStart(3, "0")}.htj2k`);
writeFileSync(`${T}/meta.json`, JSON.stringify({ frameCount: n, codec: "htj2k", photometric: "MONOCHROME2", modality: "OT",
  window: { center: [30000], width: [60000], function: "LINEAR" }, digests: { algorithm: "xxh3-64", frames: Array(n).fill(digest) } }));
execFileSync(path.join(BIN, "pack-series"), ["--metadata", `${T}/meta.json`, "--frames", `${T}/frames`, "--output", `${T}/s.sbnd`], { stdio: "ignore" });
const udp = await freeUdpPort();
const server = spawn(path.join(BIN, "series-server"), ["--port", String(udp), "--bind", "127.0.0.1", "--series", `${T}/s.sbnd`, "--cert-pem", cert, "--key-pem", key],
  { stdio: ["ignore", "pipe", "inherit"] });
children.push(server);
await started(server, /transport=/);
writeFileSync(`${T}/transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${udp}/`, cert_sha256: hash, client: "ts" }));
const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--metadata", `${T}/meta.json`, "--transport", `${T}/transport.json`],
  { stdio: ["ignore", "pipe", "inherit"] });
children.push(http);
const [, port] = await started(http, /port=(\d+)/);

const browser = await createRequire("/home/user/wt-pacs/client/viewer/x.mjs")("playwright").chromium.launch();
const out = [];
for (const query of ["", "?preset=on-demand"]) for (const act of ["ArrowRight", "Space", "End"]) {
  const label = `${query || "default"} ${act}`;
  const ctx = await browser.newContext({ viewport: { width: 800, height: 600 } });
  const tab = await ctx.newPage();
  const errs = [];
  tab.on("pageerror", (e) => errs.push(e.message));
  server.kill("SIGSTOP");
  await tab.goto(`http://127.0.0.1:${port}/${query}`);
  await tab.waitForFunction(() => typeof document.getElementById("cine").onclick === "function", null, { timeout: 20000 });
  const t = (id) => tab.$eval(`#${id}`, (el) => el.textContent);
  const pre = { number: await t("number"), status: await t("status"), slice: await tab.$eval("#slice", (e) => e.hidden) };
  await tab.keyboard.press(act === "Space" ? " " : act);
  await tab.waitForTimeout(500);
  server.kill("SIGCONT");
  await tab.waitForFunction(() => !document.getElementById("slice").hidden, null, { timeout: 30000 }).catch(() => errs.push("slider never showed"));
  await tab.waitForTimeout(act === "Space" ? 1500 : 3000);
  const a = await t("number");
  await tab.waitForTimeout(700);
  const b = await t("number");
  out.push(`${label}: before ${JSON.stringify(pre)} | after ${a} then ${b} | cine ${await t("cine")} | status ${await t("status")} | errors ${JSON.stringify(errs)}`);
  await ctx.close();
}
await browser.close();
console.log(out.join("\n"));
process.exit(0);
