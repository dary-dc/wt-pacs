// LOSSLESS-BACK-M2: the product's controller (client/view/controller.js) in headless Chromium, its exact client the product's
// downloader (decode off) against series-server; the exact frame's decode and check stood in by a checked frame once the
// bytes arrived. Three view frames held. Frame 0 arrives, the server is SIGKILLed for STOP_S; slice 1 is pressed lossless
// 1 s into the stop, slice 2 at min(STOP_S/2, 30 s) (the hand moves there). The server starts again on the same port; each
// pressed slice's end is timed: lossless, or failed (never asked again without a press).
// Usage: NODE_PATH=$(npm root -g) node press.mjs <client checkout> <server binary> <series .sbnd> STOP_S WAIT_S HTTP_PORT WT_PORT
import { createRequire } from "node:module";
import { spawn } from "node:child_process";
import { readFileSync } from "node:fs";
const { chromium } = createRequire(process.env.NODE_PATH + "/")("playwright");
const [www, bin, sbnd, STOP, WAIT, HP, WP] = process.argv.slice(2);
const hash = JSON.parse(readFileSync(`${www}/client/dev-transport.json`, "utf8")).cert_sha256;
const http = spawn("python3", ["-m", "http.server", HP, "--bind", "127.0.0.1", "--directory", www], { stdio: "ignore" });
const serve = () => spawn(bin, ["--port", WP, "--series", sbnd, "--cert-pem", `${www}/server/dev-cert/cert.pem`, "--key-pem", `${www}/server/dev-cert/key.pem`], { stdio: "ignore" });
let server = serve();
await new Promise((r) => setTimeout(r, 1500));
const b = await chromium.launch();
const p = await b.newPage();
await p.goto(`http://127.0.0.1:${HP}/client/transport/`);
await p.evaluate(async ([hash, WP]) => {
  const { DownloaderClient } = await import("/client/transport/consumer.js");
  const { Controller } = await import("/client/view/controller.js");
  const c = await DownloaderClient.connect(`https://127.0.0.1:${WP}/`, hash, { decode: false, decoders: 0, transport: "/client/transport/ts/dist/probe-wrap.js" });
  globalThis.wire = [];
  new BroadcastChannel("probe").onmessage = (m) => wire.push(`${Math.round(performance.now() - (globalThis.t0 ?? 0))} ${m.data}`);
  const frame = (i, v) => ({ frameIndex: i, info: { pixels: new Uint16Array(6).fill(v).buffer, width: 3, height: 2, bits: 16, components: 1, signed: false, min: 0, max: 9, exact: v === 9 ? true : "unchecked", route: v === 9 ? "htj2k" : "av1", stamps: {} } });
  globalThis.events = [];
  const at = () => Math.round(performance.now() - (globalThis.t0 ?? 0));
  const ctl = new Controller({
    meta: { frameCount: 3, width: 3, height: 2, window: { center: [3], width: [6] }, codec: "av1", lossy: { q: 30, g: 1, depth: 10 }, exactSeries: "s" },
    fillMode: true, size: { width: 2, height: 3, dpr: 1 }, budget: 3, paint: () => ({}),
    emit: (t, e) => events.push(`${at()} ${t} ${e.i ?? ""} ${e.quality ?? e.reason ?? ""}`),
  });
  ctl.client = { requestFrame: (i) => Promise.resolve(frame(i, 1)), cancel: () => Promise.resolve(), fill() {} };
  for (const i of [0, 1, 2]) ctl.take(frame(i, 1));
  globalThis.asks = [];
  ctl.exactClient = { requestFrame: (i) => (asks.push(`${at()} ${i}`), c.requestFrame(i).then(() => frame(i, 9))) };
  globalThis.ctl = ctl;
  globalThis.state = (i) => ctl.quality(i, ctl.store.get(i));
  globalThis.press = async (i) => { await ctl.show(i); ctl.showExact(); };
  await c.requestFrame(0);
  wire.length = 0;
}, [hash, WP]);
server.kill("SIGKILL");
const killed = Date.now();
const pressAt = Math.min(Number(STOP) / 2, 30) * 1000;
await p.evaluate(() => { t0 = performance.now(); events.length = 0; });
await new Promise((r) => setTimeout(r, 1000));
await p.evaluate(() => press(1));
await new Promise((r) => setTimeout(r, pressAt - 1000));
await p.evaluate(() => press(2));
await new Promise((r) => setTimeout(r, Number(STOP) * 1000 - pressAt));
server = serve();
const backAt = await p.evaluate(() => Math.round(performance.now() - t0));
const ends = {};
const endBy = Date.now() + Number(WAIT) * 1000;
while (Date.now() < endBy && Object.keys(ends).length < 2) {
  for (const i of [1, 2]) {
    const s = await p.evaluate((i) => state(i), i);
    if (!ends[i] && (s === "lossless" || s === "failed")) ends[i] = `${s} ${((await p.evaluate(() => performance.now() - t0)) - backAt) / 1000 >= 0 ? "+" : ""}${(((await p.evaluate(() => performance.now() - t0)) - backAt) / 1000).toFixed(1)} s`;
  }
  await new Promise((r) => setTimeout(r, 100));
}
const [events, asks, wire, states] = await p.evaluate(() => [events, asks, wire, [1, 2].map(state)]);
server.kill("SIGKILL"); http.kill(); await b.close();
for (const i of [1, 2]) if (ends[i]?.startsWith("failed")) ends[i] = `failed at ${(Number(events.findLast((e) => e.split(" ")[1] === "failed" && e.split(" ")[2] === String(i)).split(" ")[0]) / 1000).toFixed(1)} s into the stop`;
const fails = (i) => events.filter((e) => e.split(" ")[1] === "failed" && e.split(" ")[2] === String(i)).length;
const seen = (i) => events.filter((e) => / (shown|waiting) /.test(e) && e.split(" ")[2] === String(i)).map((e) => (e.split(" ")[1] === "waiting" ? "waiting" : e.split(" ")[3])).filter((q, k, a) => q !== a[k - 1]);
console.log(`stop ${STOP} s (server back at ${(backAt / 1000).toFixed(1)} s); slice 1 pressed at 1 s: ${ends[1] ?? `${states[0]} after ${WAIT} s`}, labels ${seen(1).join(">")}, failed events ${fails(1)}, exact asks ${asks.filter((a) => a.endsWith(" 1")).length}; slice 2 pressed at ${pressAt / 1000} s: ${ends[2] ?? `${states[1]} after ${WAIT} s`}, labels ${seen(2).join(">")}, failed events ${fails(2)}, exact asks ${asks.filter((a) => a.endsWith(" 2")).length}; dials ${wire.filter((w) => / dial /.test(w)).length}`);
console.log("  dials:", wire.filter((w) => / dial /.test(w)).map((w) => w.replace(/ dial /, ":")).join(", "));
console.log("  last events:", events.slice(-6).join(" | "));
process.exit(0);
