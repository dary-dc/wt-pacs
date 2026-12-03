// Interleaved: the page without ?series= on the parent tree (A) and this one (B), one series server, fresh profile each load.
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync, appendFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
const [CHILD, PARENT, OUT, PAIRS] = process.argv.slice(2);
const T = mkdtempSync(path.join(tmpdir(), "time-"));
const kids = [];
process.on("exit", () => kids.forEach((c) => c.kill("SIGKILL")));
const started = (c, re) => new Promise((ok, no) => { let o = ""; c.stdout.on("data", (d) => { o += d; const m = re.exec(o); if (m) ok(m); }); c.once("exit", (x) => no(new Error(o))); });
const N = 24;
const digest = readFileSync(`${CHILD}/client/contract/frames/grey-16.xxh3`, "utf8").trim();
mkdirSync(`${T}/f`);
for (let i = 0; i < N; i++) copyFileSync(`${CHILD}/client/contract/frames/grey-16.j2c`, `${T}/f/${String(i).padStart(3, "0")}.htj2k`);
writeFileSync(`${T}/m.json`, JSON.stringify({ frameCount: N, codec: "htj2k", photometric: "MONOCHROME2", window: { center: [30000], width: [60000], function: "LINEAR" }, digests: { algorithm: "xxh3-64", frames: Array(N).fill(digest) } }));
execFileSync(`${CHILD}/target/release/pack-series`, ["--metadata", `${T}/m.json`, "--frames", `${T}/f`, "--output", `${T}/g.sbnd`]);
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", `${T}/k.pem`, "-out", `${T}/c.pem`, "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", `${T}/c.pem`, "-outform", "DER"]) }).toString().split(" ")[0];
const s = createSocket("udp4"); await new Promise((r) => s.bind(0, "127.0.0.1", r)); const udp = s.address().port; await new Promise((r) => s.close(r));
const srv = spawn(`${CHILD}/target/release/series-server`, ["--port", String(udp), "--bind", "127.0.0.1", "--series", `${T}/g.sbnd`, "--cert-pem", `${T}/c.pem`, "--key-pem", `${T}/k.pem`], { stdio: ["ignore", "pipe", "inherit"] });
kids.push(srv); await started(srv, /transport=/);
writeFileSync(`${T}/t.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${udp}/`, cert_sha256: hash, client: "ts" }));
const hosts = {};
for (const [arm, root] of [["parent", PARENT], ["child", CHILD]]) {
  const h = spawn("python3", [`${root}/server/dev-server.py`, "--port", "0", "--metadata", `${T}/m.json`, "--transport", `${T}/t.json`], { stdio: ["ignore", "pipe", "inherit"] });
  kids.push(h); hosts[arm] = (await started(h, /port=(\d+)/))[1];
}
const browser = await createRequire(import.meta.url)("playwright").chromium.launch();
for (let k = 0; k < Number(PAIRS); k++) {
  for (const arm of k % 2 ? ["child", "parent"] : ["parent", "child"]) {
    const ctx = await browser.newContext();
    const tab = await ctx.newPage();
    await tab.goto(`http://127.0.0.1:${hosts[arm]}/`);
    await tab.waitForFunction(() => /fill \d+ ms|error/.test(document.getElementById("status").textContent), null, { timeout: 60_000 });
    const st = await tab.textContent("#status");
    const first = Number(/first picture (\d+) ms/.exec(st)?.[1]);
    const fill = Number(/fill (\d+) ms/.exec(st)?.[1]);
    const nav = await tab.evaluate(() => performance.getEntriesByType("navigation")[0].startTime);
    appendFileSync(OUT, JSON.stringify({ pair: k, arm, firstPictureMs: first, fillMs: fill, exact: /exact 24, not exact 0/.test(st) }) + "\n");
    await ctx.close();
  }
}
await browser.close();
process.exit(0);
