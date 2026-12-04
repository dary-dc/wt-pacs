// LOSSLESS-BACK-REVIEW: the product's downloader (decode off) in headless Chromium against series-server: frame 0 arrives;
// the server is killed for STOP_S; frame 1 is a slice shown exact (asked again 1 s after each lost answer, as the
// controller's #wait); frame 2 is pressed during the stop (one lost ask asked once more, then the slice falls back, as
// #fetchExact). The server starts again on the same port; frame 1's return is timed. The server's own log
// (RUST_LOG=debug, "ask written") counts what each server life was asked, so an arrived frame asked twice shows.
// Usage: NODE_PATH=$(npm root -g) node stops.mjs <client checkout> <server binary> <series .sbnd> STOP_S WAIT_S HTTP_PORT WT_PORT LOGDIR
import { createRequire } from "node:module";
import { spawn } from "node:child_process";
import { readFileSync, openSync } from "node:fs";
const { chromium } = createRequire(process.env.NODE_PATH + "/")("playwright");
const [www, bin, sbnd, STOP, WAIT, HP, WP, LOGDIR] = process.argv.slice(2);
const hash = JSON.parse(readFileSync(`${www}/client/dev-transport.json`, "utf8")).cert_sha256;
const http = spawn("python3", ["-m", "http.server", HP, "--bind", "127.0.0.1", "--directory", www], { stdio: "ignore" });
let life = 0;
const serve = () => spawn(bin, ["--port", WP, "--series", sbnd, "--cert-pem", `${www}/server/dev-cert/cert.pem`, "--key-pem", `${www}/server/dev-cert/key.pem`],
  { stdio: ["ignore", openSync(`${LOGDIR}/life${++life}.log`, "w"), openSync(`${LOGDIR}/life${life}.log`, "a")], env: { ...process.env, RUST_LOG: "debug" } });
let server = serve();
await new Promise((r) => setTimeout(r, 1500));
const b = await chromium.launch();
const p = await b.newPage();
await p.goto(`http://127.0.0.1:${HP}/client/transport/`);
await p.evaluate(async ([hash, WP]) => {
  const { DownloaderClient } = await import("/client/transport/consumer.js");
  globalThis.c = await DownloaderClient.connect(`https://127.0.0.1:${WP}/`, hash, { decode: false, decoders: 0, transport: "/client/transport/ts/dist/probe-wrap.js" });
  globalThis.wire = []; new BroadcastChannel("probe").onmessage = (m) => wire.push(`${Math.round(performance.now() - (globalThis.t0 ?? 0))} ${m.data}`);
  globalThis.t0 = performance.now();
  globalThis.log = [];
  const at = () => Math.round(performance.now() - t0);
  globalThis.shown = async (i) => { for (;;) { try { await c.requestFrame(i); log.push(`${at()} frame ${i}`); return at(); } catch (e) { log.push(`${at()} ${i} lost=${e.lost} ${e.message.slice(0, 70)}`); if (!e.lost) return -1; await new Promise((r) => setTimeout(r, 1000)); } } };
  globalThis.pressed = async (i) => { for (let again = true; ; again = false) { try { await c.requestFrame(i); log.push(`${at()} pressed ${i} arrived`); return `arrived at ${at()} ms`; } catch (e) { log.push(`${at()} pressed ${i} lost=${e.lost} ${e.message.slice(0, 70)}`); if (!again || !e.lost) return `fell back to the view at ${at()} ms (${e.message.slice(0, 60)})`; await new Promise((r) => setTimeout(r, 1000)); } } };
  await c.requestFrame(0);
  wire.length = 0;
}, [hash, WP]);
server.kill("SIGKILL");
const killed = Date.now();
await p.evaluate((pressAt) => { t0 = performance.now(); log = []; globalThis.done = shown(1); globalThis.press = new Promise((r) => setTimeout(r, pressAt)).then(() => pressed(2)); }, Math.min(Number(STOP) / 2, 30) * 1000);
await new Promise((r) => setTimeout(r, Number(STOP) * 1000));
server = serve();
const backAt = (Date.now() - killed);
const got = await p.evaluate((ms) => Promise.race([done, new Promise((r) => setTimeout(() => r("waiting"), ms))]), Number(WAIT) * 1000);
const press = await p.evaluate(() => Promise.race([press, new Promise((r) => setTimeout(() => r("still pending"), 100))]));
const log = await p.evaluate(() => log);
const wire = await p.evaluate(() => wire);
await new Promise((r) => setTimeout(r, 500));
server.kill("SIGKILL"); http.kill(); await b.close();
const asks = (n) => { const m = {}; for (const l of readFileSync(`${LOGDIR}/life${n}.log`, "utf8").split("\n")) { const f = l.match(/ask written.*?frame[=: ]+(\d+)|frame[=: ]+(\d+).*ask written/); if (f) { const k = f[1] ?? f[2]; m[k] = (m[k] ?? 0) + 1; } } return JSON.stringify(m); };
const lost = log.filter((l) => / 1 lost=true/.test(l)).length;
console.log(`stop ${STOP} s (server back at ${(backAt / 1000).toFixed(1)} s); frame 1 asks lost ${lost}; ${typeof got === "number" && got >= 0 ? `BACK ${((got - backAt) / 1000).toFixed(1)} s after the server` : `NOT BACK in ${WAIT} s (${got})`}; press of frame 2: ${press}; dials ${wire.filter((w) => / dial /.test(w)).length}; asks after the kill ${JSON.stringify(wire.filter((w) => / (ask|fill) /.test(w)).map((w) => w.split(" ").slice(1).join(" ")))}`);
  console.log("  dials:", wire.filter((w) => / dial /.test(w)).map((w) => w.replace(/ dial /, ":")).join(", "));
console.log("  last answers:", log.slice(-5).join(" | "));
process.exit(0);
