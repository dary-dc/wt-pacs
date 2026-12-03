/**
 * The deliveries timed, interleaved: for each volume and link, rounds of `view` and `level` in ABBA order, each load a
 * fresh browser context on a phone-sized canvas behind lab/scripts/link_impair.py (both planes: the page's TCP and
 * every series' UDP). A row per load: the page's own first picture and fill (from its connect), and the same two from
 * navigation. client/README.md §Deliveries, *Deliveries, timed*
 *
 *   NODE_PATH=$(npm root -g) node lab/resolution-preview/time.mjs DIR OUT.jsonl [--sets dbts_b1,...] [--links CLEAN,LTE] [--rounds 6]
 *     DIR holds ID.sbnd and ID.metadata.json for ID, ID-level and ID-q8-g8 of each set
 */
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { appendFileSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { createServer } from "node:net";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const argv = process.argv.slice(2);
const [DIR, OUT] = argv;
const arg = (k, d) => (argv.includes(k) ? argv[argv.indexOf(k) + 1] : d);
const SETS = arg("--sets", "dbts_a1,dbts_b1,dbts_c1").split(",");
/** lab/delivery/plan.mjs's forms on claude/delivery (one-way delay, rate, queue), LTE without its blackouts. */
const LINKS = { CLEAN: ["--delay-ms", "1", "--rate-kbit", "90000", "--queue-pkts", "300"], LTE: ["--delay-ms", "19", "--rate-kbit", "50000", "--queue-pkts", "3300", "--loss", "0.1"] };
const links = arg("--links", "CLEAN,LTE").split(",");
const ROUNDS = Number(arg("--rounds", 6));
const VIEWPORT = { width: 1080, height: 2100 };
const T = mkdtempSync(path.join(tmpdir(), "level-time-"));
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
  if (udp) {
    const s = createSocket("udp4");
    await new Promise((r) => s.bind(0, "127.0.0.1", r));
    const { port } = s.address();
    await new Promise((r) => s.close(r));
    return port;
  }
  const s = createServer();
  await new Promise((r) => s.listen(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  return port;
}

const [key, cert] = [`${T}/key.pem`, `${T}/cert.pem`];
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];

/** One volume behind one link: the three series' servers, the relay in front of them and of the static host. */
async function world(set, link) {
  const ids = [`${set}-q8-g8`, set, `${set}-level`];
  const ports = await Promise.all(ids.map(() => freePort(true)));
  const relayed = await Promise.all(ids.map(() => freePort(true)));
  const [http, page] = [await freePort(false), await freePort(false)];
  for (const [k, id] of ids.entries()) {
    const s = run(path.join(ROOT, "target/release/series-server"), ["--port", String(ports[k]), "--bind", "127.0.0.1", "--series", `${DIR}/${id}.sbnd`, "--cert-pem", cert, "--key-pem", key]);
    await started(s, /transport=/);
    writeFileSync(`${T}/${id}-transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${relayed[k]}/`, cert_sha256: hash, client: "ts" }));
  }
  const relay = run("python3", [path.join(ROOT, "lab/scripts/link_impair.py"), ...ids.flatMap((_, k) => ["--udp", `${relayed[k]}:${ports[k]}`]), "--tcp", `${page}:${http}`, ...LINKS[link]]);
  await started(relay, /READY/);
  const host = run("python3", [path.join(ROOT, "server/dev-server.py"), "--port", String(http), "--metadata", `${DIR}/${ids[0]}.metadata.json`, "--transport", `${T}/${ids[0]}-transport.json`,
    "--exact-metadata", `${DIR}/${set}.metadata.json`, "--exact-transport", `${T}/${set}-transport.json`, "--level-metadata", `${DIR}/${set}-level.metadata.json`, "--level-transport", `${T}/${set}-level-transport.json`]);
  await started(host, /port=/);
  return { url: `http://127.0.0.1:${page}/`, stop: () => { for (const c of [relay, host]) c.kill("SIGKILL"); kill(); children.clear(); } };
}

const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
/** One load: the status line's first picture and fill, and when each appeared since navigation. */
async function load(url, delivery) {
  const context = await browser.newContext({ viewport: VIEWPORT, deviceScaleFactor: 1 });
  const tab = await context.newPage();
  const errors = [];
  tab.on("pageerror", (e) => errors.push(e.message));
  await tab.addInitScript(() => {
    globalThis.__seen = {};
    new MutationObserver(() => {
      const t = document.getElementById("status")?.textContent ?? "";
      // The first paint: the view's label, a level picture's mark, or an exact frame's first picture on the status line.
      if (/first picture/.test(t) || document.getElementById("quality")?.hidden === false || /resolution preview/.test(document.getElementById("mark")?.textContent)) __seen.first ??= performance.now();
      if (/fill \d+ ms/.test(t)) __seen.fill ??= performance.now();
    }).observe(document, { childList: true, characterData: true, subtree: true });
  });
  await tab.goto(`${url}?delivery=${delivery}`);
  let status = "";
  try {
    await tab.waitForFunction(() => /fill \d+ ms|error/.test(document.getElementById("status").textContent), null, { timeout: 180_000 });
  } catch (e) {
    errors.push(`no fill in 180 s`);
  }
  status = await tab.textContent("#status");
  const seen = await tab.evaluate(() => __seen);
  await context.close();
  const num = (re) => Number(re.exec(status)?.[1] ?? NaN);
  return { delivered: /delivery (\w+)/.exec(status)?.[1], firstMs: num(/first picture (\d+) ms/), fillMs: num(/fill (\d+) ms/), navFirstMs: seen.first ?? null, navFillMs: seen.fill ?? null,
    received: num(/received (\d+)/), exact: num(/exact (\d+)/), routes: /routes: ([^·]+)/.exec(status)?.[1]?.trim(), errors, ...(errors.length && { status }) };
}

for (const link of links) {
  for (const set of SETS) {
    const w = await world(set, link);
    for (let r = 0; r < ROUNDS; r++) {
      for (const delivery of r % 2 ? ["level", "view"] : ["view", "level"]) {
        const row = { at: new Date().toISOString(), link, set, round: r, arm: delivery, ...(await load(w.url, delivery)) };
        appendFileSync(OUT, JSON.stringify(row) + "\n");
        console.log(`${link} ${set} r${r} ${delivery}: ${row.delivered} first ${row.firstMs} fill ${row.fillMs} (nav ${Math.round(row.navFirstMs)} / ${Math.round(row.navFillMs)})${row.errors.length ? ` ${row.errors}` : ""}`);
      }
    }
    w.stop();
  }
}
await browser.close();
