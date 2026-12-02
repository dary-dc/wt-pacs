// WS-VS-WT-CELLS: the WebSocket (`?client=ws`) against WebTransport, a fill and the scroll, through the packet-layer
// relay so kernel TCP and QUIC meet one queue and one loss model; TCP's controller is Cubic, as quinn's. predictions.md
//
//   unshare -rn sh -c 'ip link set lo up; TREE=... DIR=demo-series FORMS=CLEAN,LOSS CELLS=F,S RUNS=8 OUT=rows.jsonl \
//     NODE_PATH=$(npm root -g) taskset -c 0-2 node cells.mjs'
import { execSync, spawn } from "node:child_process";
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

const env = process.env;
const TREE = env.TREE, DIR = env.DIR, ID = env.ID || "dbts_b1-q8-g8";
const FORMS_ASKED = (env.FORMS || "CLEAN").split(",");
const CELLS_ASKED = (env.CELLS || "F").split(",");
const RUNS = Number(env.RUNS || 8), FIRST = Number(env.FIRST || 0);
const OUT = env.OUT || "rows.jsonl";
const HERE = path.dirname(new URL(import.meta.url).pathname);
// WINDOW-V0-TIMED's profiles (claude/delivery lab/delivery/plan.mjs): one-way delay ms, kbit/s, queue packets.
const ge = (mean) => { const r = 100 / 3.5, m = mean / 100; return ["--loss-model", "ge", "--ge-p", (m * r / (1 - m)).toFixed(5), "--ge-r", r.toFixed(4)]; };
const FORMS = {
  CLEAN: ["--delay-ms", "1", "--rate-kbit", "90000", "--queue-pkts", "300"],
  LOSS: ["--delay-ms", "20", "--rate-kbit", "20000", "--queue-pkts", "200", ...ge(1)],
};
// T2 is T again: aa_rule.py's A/A arm.
const UNITS = (env.ARMS || "T,T2,W").split(",").map((u) => ({ T: ["T", ""], T2: ["T2", ""], W: ["W", "&client=ws"] })[u]);
const { order } = await import(path.join(TREE, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const meta = JSON.parse(readFileSync(path.join(DIR, `${ID}.metadata.json`)));
const EXACT = meta.exactSeries, N = meta.frameCount;
const RELAY_CPU = env.RELAY_CPU || "3";
const DWELL_MS = Number(env.DWELL_MS || 300);
const SERVER_IP = "10.77.0.2";
const RUN = path.join(TREE, "target/ws-vs-wt");
mkdirSync(RUN, { recursive: true });
const sh = (c) => execSync(c, { cwd: RUN }).toString().trim();
sh(`openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout key.pem -out cert.pem -days 10 -nodes \
  -subj '/CN=localhost' -addext 'extendedKeyUsage=serverAuth' -addext 'subjectAltName=DNS:localhost,IP:${SERVER_IP}' 2>/dev/null`);
const hash = sh("openssl x509 -in cert.pem -outform DER | openssl dgst -sha256 | awk '{print $2}'");
// A WebSocket cannot pin by hash: Chromium trusts this one key instead.
const spki = sh("openssl x509 -in cert.pem -pubkey -noout | openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | base64");
sh(`cc -shared -fPIC -o tcp_cc.so ${path.join(TREE, "lab/stream-shape/tcp_cc.c")} -ldl`);
for (const [name, port] of [["lossy", 4433], ["exact", 4434]]) {
  writeFileSync(path.join(RUN, `${name}-transport.json`), JSON.stringify({ wt_url: `https://${SERVER_IP}:${port}/`, cert_sha256: hash }));
}

const kids = [];
const run = (cmd, args, log, extraEnv = {}) => {
  const c = spawn(cmd, args, { cwd: TREE, stdio: ["ignore", "pipe", "pipe"], detached: true, env: { ...env, ...extraEnv } });
  if (log) { c.stdout.on("data", (d) => appendFileSync(log, d)); c.stderr.on("data", (d) => appendFileSync(log, d)); }
  kids.push(c);
  return c;
};
const kill = (c) => { try { process.kill(-c.pid, "SIGKILL"); } catch {} };
process.on("exit", () => kids.forEach(kill));
const ready = (c, re) => new Promise((ok, no) => {
  let out = "";
  const read = (d) => { out += d; const m = out.match(re); if (m) ok(m); };
  c.stdout.on("data", read);
  c.stderr.on("data", read);
  c.once("exit", (code) => no(new Error(`exited ${code}: ${out}`)));
});

const host = run("python3", ["server/dev-server.py", "--port", "8765", "--metadata", path.join(DIR, `${ID}.metadata.json`),
  "--transport", path.join(RUN, "lossy-transport.json"), "--exact-metadata", path.join(DIR, `${EXACT}.metadata.json`),
  "--exact-transport", path.join(RUN, "exact-transport.json")], path.join(RUN, "host.log"));
await ready(host, /port=87/);

/** The view worker's events as the page hears them, on the page's clock. */
function watch() {
  globalThis.__events = [];
  const d = Object.getOwnPropertyDescriptor(Worker.prototype, "onmessage");
  Object.defineProperty(Worker.prototype, "onmessage", {
    get() { return d.get.call(this); },
    set(fn) {
      d.set.call(this, fn && function (e) {
        const m = e.data;
        if (m?.kind === "event" && m.type !== "renderer") globalThis.__events.push({ t: performance.now(), type: m.type, i: m.i, have: m.have, fillMs: m.fillMs, scope: m.scope, reason: m.reason });
        return fn.call(this, e);
      });
    },
  });
}

async function visit(unit, form, cell, round) {
  const [label, query] = unit;
  const relay = run("taskset", ["-c", RELAY_CPU, "python3", path.join(TREE, "lab/scripts/link_impair.py"), "--tun", "--self-timing", "--seed", String(round), ...FORMS[form]],
    path.join(RUN, "relay.log"));
  let tally = "";
  relay.stdout.on("data", (d) => (tally += d));
  relay.stderr.on("data", (d) => (tally += d));
  const [, netns] = await ready(relay, /server_netns=(\S+)/);
  const servers = [["lossy", 4433, ID], ["exact", 4434, EXACT]].map(([name, port, id]) => run("nsenter", [`--net=${netns}`,
    path.join(TREE, "target/release/series-server"), "--port", String(port), "--bind", SERVER_IP, "--series", path.join(DIR, `${id}.sbnd`),
    "--cert-pem", path.join(RUN, "cert.pem"), "--key-pem", path.join(RUN, "key.pem"), "--websocket"], path.join(RUN, `${name}.log`),
    { LD_PRELOAD: path.join(RUN, "tcp_cc.so"), WTPACS_TCP_CC: "cubic" }));
  await Promise.all(servers.map((s) => ready(s, /transport=/)));
  const browser = await chromium.launch({ args: [`--ignore-certificate-errors-spki-list=${spki}`] });
  const row = { label, form, cell, id: ID, round };
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    await page.addInitScript(watch);
    await page.goto(`http://127.0.0.1:8765/?view=worker${query}`, { waitUntil: "commit" });
    const filled = await page.waitForFunction(() => {
      const e = globalThis.__events ?? [];
      const bad = e.find((x) => x.type === "failed");
      if (bad) return { error: `${bad.scope}: ${bad.reason}` };
      const s = e.find((x) => x.type === "progress" && x.fillMs != null);
      return s && { t: s.t, fillMs: s.fillMs };
    }, null, { timeout: 300000, polling: 20 }).then((h) => h.jsonValue());
    if (filled.error) throw new Error(filled.error);
    row.firstShown = await page.evaluate(() => globalThis.__events.find((x) => x.type === "shown")?.t);
    row.fillMs = filled.fillMs;
    row.filledAt = filled.t;
    // fillMs runs from the page's connect (before the client module's import and the dial): its start on the page's clock.
    row.firstFromConnect = row.firstShown - (filled.t - filled.fillMs);
    if (cell === "S") {
      // WINDOW-V0-TIMED's S: from 500 ms after the fill, a pass to the last frame and back, a step `DWELL_MS` after each paint.
      const path = [...Array(N).keys()].slice(1).concat([...Array(N - 1).keys()].reverse());
      const r = await page.evaluate(async ({ start, path, dwell }) => {
        await new Promise((ok) => setTimeout(ok, start + 500 - performance.now()));
        const el = document.getElementById("slice");
        const steps = [];
        for (const to of path) {
          const t0 = performance.now();
          el.value = String(to);
          el.dispatchEvent(new Event("input"));
          for (;;) {
            await new Promise((ok) => setTimeout(ok, 2));
            const e = globalThis.__events;
            const bad = e.find((x) => x.type === "failed" && x.t >= t0);
            if (bad) return { error: `${bad.scope}: ${bad.reason}` };
            if (e.some((x) => x.type === "shown" && x.i === to && x.t >= t0)) break;
            if (performance.now() - t0 > 60000) return { error: `${to}: no paint in 60 s` };
          }
          steps.push(Math.round(performance.now() - t0));
          await new Promise((ok) => setTimeout(ok, dwell));
        }
        return { steps };
      }, { start: filled.t, path, dwell: DWELL_MS });
      if (r.error) throw new Error(r.error);
      row.steps = r.steps;
    }
  } catch (e) {
    row.error = String(e.message).slice(0, 300);
  } finally {
    await browser.close();
    servers.forEach(kill);
    await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  }
  row.void = /VOID/.test(tally);
  row.relay = tally.match(/self-timing[^\n]*/)?.[0];
  row.tally = tally.split("\n").filter((l) => /unread|lost|drop/.test(l)).join(" | ").slice(0, 400);
  return row;
}

for (let round = FIRST; round < FIRST + RUNS; round++) {
  for (const form of FORMS_ASKED) for (const cell of CELLS_ASKED) {
    for (const unit of order(UNITS, round)) {
      // A VOID visit (the relay late, not the link) is run again in its place, up to three attempts, each recorded.
      for (let attempt = 0; attempt < 3; attempt++) {
        const row = { ...(await visit(unit, form, cell, round)), attempt };
        appendFileSync(OUT, JSON.stringify(row) + "\n");
        console.log(JSON.stringify({ ...row, steps: row.steps && `${row.steps.length} steps` }));
        if (!row.void || row.error) break;
      }
    }
  }
}
process.exit(0);
