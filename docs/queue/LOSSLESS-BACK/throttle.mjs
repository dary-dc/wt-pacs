import { createRequire } from "node:module"; const { chromium } = createRequire(process.env.NODE_PATH + "/")("playwright");
import { spawn } from "node:child_process";
const http = spawn("python3", ["-m", "http.server", "8799", "--bind", "127.0.0.1", "--directory", process.argv[2]], { stdio: "ignore" });
await new Promise((r) => setTimeout(r, 800));
const b = await chromium.launch();
const p = await b.newPage();
await p.goto("http://127.0.0.1:8799/");
const rows = await p.evaluate(async () => {
  const out = [];
  const t0 = performance.now();
  for (let n = 1; n <= 20; n++) {
    const s = performance.now();
    const wt = new WebTransport("https://127.0.0.1:4499/", { serverCertificateHashes: [{ algorithm: "sha-256", value: new Uint8Array(32) }] });
    let how;
    const timer = new Promise((r) => setTimeout(() => r("timeout"), 5000));
    how = await Promise.race([wt.ready.then(() => "open", (e) => "rejected"), timer]);
    if (how === "timeout") { try { wt.close(); } catch {} }
    out.push(`${n} start ${Math.round(s - t0)} ms, ${how} after ${Math.round(performance.now() - s)} ms`);
    await new Promise((r) => setTimeout(r, 1000));
  }
  return out;
});
console.log(rows.join("\n"));
await b.close(); http.kill();
