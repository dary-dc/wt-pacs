/**
 * A clip's delivery against the link's rate: `exact` and `view` interleaved ABBA, at k × G* (G* the exact series' mean
 * frame bytes × the clip's rate), behind lab/scripts/link_impair.py on both planes. A row per load: each frame's
 * decode-and-store time after the first ask, the first picture and the fill. docs/client/evidence/clip-delivery-by-rate.md §2
 *
 *   NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/clip-switch/cell.mjs DIR OUT.jsonl [--sets uscine_crc1,...] [--ks 0.5,0.8,1.25,2] [--rounds 5]
 *     DIR holds ID.sbnd and ID.metadata.json for ID and ID-q8-g8 of each set (scripts/demo-series.sh)
 */
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { appendFileSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createServer } from "node:net";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const argv = process.argv.slice(2);
const [DIR, OUT] = argv;
const arg = (k, d) => (argv.includes(k) ? argv[argv.indexOf(k) + 1] : d);
const SETS = arg("--sets", "uscine_crc1,uscine_crc2,uscine_crc3,usb_cine").split(",");
const KS = arg("--ks", "0.5,0.8,1.25,2").split(",").map(Number);
const ROUNDS = Number(arg("--rounds", 5));
const RELAY_CPU = process.env.RELAY_CPU || "3";
const T = mkdtempSync(path.join(tmpdir(), "clip-switch-"));
const children = new Set();
const kill = () => { for (const c of children) c.kill("SIGKILL"); };
process.on("exit", () => { kill(); rmSync(T, { recursive: true, force: true }); });

const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out.slice(-400)}`)));
});
const run = (cmd, args) => { const c = spawn(cmd, args, { stdio: ["ignore", "pipe", "inherit"] }); children.add(c); return c; };
async function freePort(udp) {
  const s = udp ? createSocket("udp4") : createServer();
  await new Promise((r) => (udp ? s.bind(0, "127.0.0.1", r) : s.listen(0, "127.0.0.1", r)));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  return port;
}

/** Each frame's bytes, from the bundle's index (docs/disk-layout/README.md: 16 B header, then 12 B a frame, its length the last 4). */
function frameBytes(sbnd) {
  const b = readFileSync(sbnd);
  return Array.from({ length: b.readUInt32LE(12) }, (_, i) => b.readUInt32LE(16 + 12 * i + 8));
}
const mean = (xs) => xs.reduce((a, b) => a + b, 0) / xs.length;

const [key, cert] = [`${T}/key.pem`, `${T}/cert.pem`];
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];

/** One clip behind one rate: both series' servers, the relay in front of them and of the static host. */
async function world(set, kbit) {
  const ids = [`${set}-q8-g8`, set];
  const ports = await Promise.all(ids.map(() => freePort(true)));
  const relayed = await Promise.all(ids.map(() => freePort(true)));
  const [http, page] = [await freePort(false), await freePort(false)];
  for (const [k, id] of ids.entries()) {
    const s = run(path.join(ROOT, "target/release/series-server"), ["--port", String(ports[k]), "--bind", "127.0.0.1", "--series", `${DIR}/${id}.sbnd`, "--cert-pem", cert, "--key-pem", key]);
    await started(s, /transport=/);
    writeFileSync(`${T}/${id}-transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${relayed[k]}/`, cert_sha256: hash, client: "ts" }));
  }
  const relay = run("taskset", ["-c", RELAY_CPU, "chrt", "-f", "50", "python3", path.join(ROOT, "lab/scripts/link_impair.py"), ...ids.flatMap((_, k) => ["--udp", `${relayed[k]}:${ports[k]}`]),
    "--tcp", `${page}:${http}`, "--delay-ms", "19", "--rate-kbit", String(kbit), "--queue-pkts", "3300", "--self-timing"]);
  let tally = "";
  relay.stdout.on("data", (d) => (tally += d));
  await started(relay, /READY/);
  const host = run("python3", [path.join(ROOT, "server/dev-server.py"), "--port", String(http), "--metadata", `${DIR}/${ids[0]}.metadata.json`, "--transport", `${T}/${ids[0]}-transport.json`,
    "--exact-metadata", `${DIR}/${set}.metadata.json`, "--exact-transport", `${T}/${set}-transport.json`]);
  await started(host, /port=/);
  // The relay's self-timing tally comes at its exit: VOID there voids the (clip, rate)'s loads.
  const stop = async () => {
    await new Promise((done) => { relay.once("exit", done); relay.kill("SIGTERM"); });
    kill();
    children.clear();
    return tally.match(/self-timing[^\n]*/)?.[0] ?? null;
  };
  return { url: `http://127.0.0.1:${page}/`, stop };
}

const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
/** One load: the check's result once the fill is whole (lab/viewer/check-page.js), its `arrivals` the frames' times. */
async function load(url, delivery) {
  const context = await browser.newContext({ viewport: { width: 1080, height: 2100 }, deviceScaleFactor: 1 });
  const tab = await context.newPage();
  const errors = [];
  tab.on("pageerror", (e) => errors.push(e.message));
  if (process.env.DEBUG) tab.on("console", (m) => console.error("console:", m.text().slice(0, 300)));
  await tab.goto(`${url}?delivery=${delivery}&check=1`, { waitUntil: "commit" });
  let result = null;
  try {
    await tab.waitForFunction(() => globalThis.__viewerResult, null, { timeout: 180_000, polling: 100 });
    result = await tab.evaluate(() => globalThis.__viewerResult);
  } catch {
    errors.push("no check result in 180 s");
  }
  const status = await tab.textContent("#status").catch(() => "");
  await context.close();
  const a = result?.arrivals;
  return { delivered: /delivery (\w+)/.exec(status)?.[1] ?? null, at: a?.at ?? null, firstMs: a?.firstShownMs ?? null, fillMs: a?.fillMs ?? null,
    exact: result?.exact ?? null, inexact: result?.inexact ?? null, errors: [...errors, ...(result?.errors ?? [])] };
}

for (const set of SETS) {
  const meta = JSON.parse(readFileSync(`${DIR}/${set}.metadata.json`));
  // main's demo series carry no rate (fixed on the release branches since): the source's, from the fixture's manifest.
  const rate = meta.cineRate ?? Number(/(\d+) frames\/s/.exec(JSON.parse(readFileSync(path.join(ROOT, "lab/av1/data.json"))).sets.find((d) => d.name === set)?.what)?.[1]);
  const bytes = { E: frameBytes(`${DIR}/${set}.sbnd`), V: frameBytes(`${DIR}/${set}-q8-g8.sbnd`) };
  const gStar = mean(bytes.E) * rate * 8 / 1000;
  for (const k of KS) {
    const kbit = Math.round(k * gStar);
    const w = await world(set, kbit);
    for (let r = 0; r < ROUNDS; r++) {
      for (const arm of r % 2 ? ["V", "E"] : ["E", "V"]) {
        const row = { at: new Date().toISOString(), set, rate, k, kbit, gStarKbit: Math.round(gStar), round: r, arm, bytes: bytes[arm],
          ...(await load(w.url, arm === "E" ? "exact" : "view")) };
        appendFileSync(OUT, JSON.stringify(row) + "\n");
        console.log(`${set} k ${k} (${kbit} kbit) r${r} ${arm}: ${row.delivered} first ${row.firstMs?.toFixed(0)} fill ${row.fillMs?.toFixed(0)}${row.errors.length ? ` ${row.errors}` : ""}`);
      }
    }
    const relay = await w.stop();
    appendFileSync(OUT, JSON.stringify({ kind: "relay", set, k, kbit, relay, void: /VOID/.test(relay ?? "VOID") }) + "\n");
  }
}
await browser.close();
process.exit(0);
