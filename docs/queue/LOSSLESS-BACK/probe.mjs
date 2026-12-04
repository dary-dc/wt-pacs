// LOSSLESS-BACK: the product's downloader in headless Chromium against series-server: one frame asked, the server
// killed, the frame asked again 1 s after each lost answer (the view's retry), the server started again after
// DOWN_S seconds; prints when the frame comes back, or that it did not within WAIT_S.
// Usage: NODE_PATH=$(npm root -g) node probe.mjs <checkout with the server built> [DOWN_S=60] [WAIT_S=150] [client checkout]
import { createRequire } from "node:module";
import { spawn } from "node:child_process";
import { readFileSync } from "node:fs";
const { chromium } = createRequire(process.env.NODE_PATH + "/")("playwright");
const [root, DOWN = "60", WAIT = "150", www = root] = process.argv.slice(2);
const hash = JSON.parse(readFileSync(`${root}/client/dev-transport.json`, "utf8")).cert_sha256;
const http = spawn("python3", ["-m", "http.server", "8798", "--bind", "127.0.0.1", "--directory", www], { stdio: "ignore" });
const serve = () => spawn(`${root}/target/release/series-server`, ["--port", "4498", "--series", `${root}/fixtures/us_cine_smoke/us_cine_smoke.sbnd`, "--cert-pem", `${root}/server/dev-cert/cert.pem`, "--key-pem", `${root}/server/dev-cert/key.pem`], { stdio: "ignore" });
let server = serve();
await new Promise((r) => setTimeout(r, 1500));
const b = await chromium.launch();
const p = await b.newPage();
await p.goto("http://127.0.0.1:8798/client/transport/");
await p.evaluate(async (hash) => {
  const { DownloaderClient } = await import("/client/transport/consumer.js");
  globalThis.c = await DownloaderClient.connect("https://127.0.0.1:4498/", hash, { decode: false, decoders: 0 });
  globalThis.t0 = performance.now();
  globalThis.log = [];
  globalThis.ask = async (i) => { for (;;) { try { await c.requestFrame(i); log.push(`frame ${i} at ${Math.round(performance.now() - t0)} ms`); return true; } catch (e) { log.push(`${Math.round(performance.now() - t0)} lost=${e.lost} ${e.message.slice(0, 80)}`); if (!e.lost) return false; await new Promise((r) => setTimeout(r, 1000)); } } };
  await ask(0);
}, hash);
server.kill("SIGKILL");
const killed = Date.now();
await p.evaluate(() => { t0 = performance.now(); log = []; globalThis.done = ask(1); });
await new Promise((r) => setTimeout(r, Number(DOWN) * 1000));
server = serve();
const back = (Date.now() - killed) / 1000;
const got = await p.evaluate((ms) => Promise.race([done, new Promise((r) => setTimeout(() => r("waiting"), ms))]), Number(WAIT) * 1000);
const log = await p.evaluate(() => log);
console.log(`server down ${back.toFixed(1)} s; asks lost while down: ${log.filter((l) => /lost=true/.test(l)).length}; ${got === true ? log.at(-1) + " (" + ((Number(log.at(-1).match(/at (\d+)/)[1]) / 1000) - back).toFixed(1) + " s after the server was back)" : "NOT BACK " + WAIT + " s after the server was back"}`);
console.log("last answers:", log.slice(-4).join(" | "));
server.kill("SIGKILL"); http.kill(); await b.close(); process.exit(0);
