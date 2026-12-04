// Chromium's WebTransport throttle after refused dials, then a server back on the port. Arms:
//   deadline: every dial closed at 5 s, 1 s apart (the downloader's dialMs and redialMs)
//   none:     the same refused phase, then dials with no deadline
//   idle:     the same refused phase, then 60 s with no dial, then dials with the deadline
//   fresh:    the server back in a new page of the same browser, the deadline
import { createRequire } from "node:module";
import { spawn } from "node:child_process";
const { chromium } = createRequire(process.env.NODE_PATH + "/")("playwright");
const [www, root, arm] = process.argv.slice(2);
const hash = JSON.parse(await (await import("node:fs/promises")).readFile(`${root}/client/dev-transport.json`, "utf8")).cert_sha256;
const http = spawn("python3", ["-m", "http.server", "8799", "--bind", "127.0.0.1", "--directory", www], { stdio: "ignore" });
await new Promise((r) => setTimeout(r, 800));
const b = await chromium.launch();
const p = await b.newPage();
await p.goto("http://127.0.0.1:8799/");
const dials = (page, n, deadline) => page.evaluate(async ({ n, deadline, hash }) => {
  const bytes = new Uint8Array(hash.match(/../g).map((h) => parseInt(h, 16)));
  const out = [];
  for (let k = 1; k <= n; k++) {
    const s = performance.now();
    const wt = new WebTransport("https://127.0.0.1:4499/", { serverCertificateHashes: [{ algorithm: "sha-256", value: bytes }] });
    const timer = deadline ? new Promise((r) => setTimeout(() => r("timeout"), deadline)) : new Promise(() => {});
    const how = await Promise.race([wt.ready.then(() => "open", () => "rejected"), timer]);
    try { wt.close(); } catch {}
    out.push(`${how} ${Math.round(performance.now() - s)}`);
    if (how === "open") break;
    await new Promise((r) => setTimeout(r, 1000));
  }
  return out.join(", ");
}, { n, deadline, hash });
const t0 = Date.now();
console.log(arm, "refused phase:", await dials(p, 16, 5000));
const server = spawn(`${root}/target/release/series-server`, ["--port", "4499", "--series", `${root}/fixtures/us_cine_smoke/us_cine_smoke.sbnd`, "--cert-pem", `${root}/server/dev-cert/cert.pem`, "--key-pem", `${root}/server/dev-cert/key.pem`], { stdio: "ignore" });
await new Promise((r) => setTimeout(r, 1500));
console.log(arm, "server up at", Math.round((Date.now() - t0) / 1000), "s");
if (arm === "deadline") console.log(arm, "back:", await dials(p, 12, 5000));
if (arm === "none") console.log(arm, "back:", await dials(p, 3, 0));
if (arm === "idle") { await new Promise((r) => setTimeout(r, 60000)); console.log(arm, "back after 60 s idle:", await dials(p, 6, 5000)); }
if (arm === "fresh") { const q = await b.newPage(); await q.goto("http://127.0.0.1:8799/"); console.log(arm, "back, new page:", await dials(q, 3, 5000)); }
server.kill(); http.kill(); await b.close();
