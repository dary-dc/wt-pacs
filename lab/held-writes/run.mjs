// HELD-WRITES: the cache's writes held until the downloader is quiet, against one write at a time from each `done`.
// The protocol: docs/client/evidence/held-writes.md §1.
//
//   TREE=. DIR=demo-series ID=dbts_b1-q8-g8 CELLS=F,C25,C50,C75 LINKS=loopback,lte DELIVERIES=view,exact FIRST=0 RUNS=6 \
//     OUT=rows.jsonl NODE_PATH=$(npm root -g) node lab/held-writes/run.mjs
//   a phone: CDP=http://127.0.0.1:9222 HOST=<this machine's Wi-Fi address> LINKS=phone ... (held-writes.md §3)
import { spawn } from "node:child_process";
import { appendFileSync, cpSync, mkdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

const env = process.env;
const TREE = path.resolve(env.TREE || "."), DIR = path.resolve(env.DIR || "demo-series"), ID = env.ID || "dbts_b1-q8-g8";
const CELLS = (env.CELLS || "F,C25,C50,C75").split(","), LINKS = (env.LINKS || "loopback,lte").split(",");
const DELIVERIES = (env.DELIVERIES || "view,exact").split(",");
const RUNS = Number(env.RUNS || 6), FIRST = Number(env.FIRST || 0), OUT = env.OUT || "rows.jsonl";
const SETTLE_MS = 3000;
const LTE = ["--delay-ms", "19", "--rate-kbit", "50000", "--queue-pkts", "3300", "--loss", "0.1"];
/** A phone's Chrome over adb: no relay, the link is the phone's own; each visit clears the origin's OPFS first. */
const CDP = env.CDP, HOST = env.HOST || "127.0.0.1";
const { order } = await import(path.join(TREE, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const RUN = path.join(TREE, "target/held-writes");
mkdirSync(RUN, { recursive: true });

// Each arm's own copy of the page's tree, served by its own static host: a worker's nested worker is not routed by
// the browser driver. Every arm: the page hears the downloader's cache counters on each progress and shown event.
// The `done` arm alone: `quiet` left to the cache's default, an already-resolved wait.
const EDITS = {
  "client/view/controller.js": [
    ["seen: this.seen, fillMs: this.fillMs, at: now() });", "seen: this.seen, fillMs: this.fillMs, at: now(), cached: this.client.stats().cached });"],
    ["about: about(f.info) })", "about: about(f.info), cached: this.client.stats().cached })"],
  ],
};
const DONE = { "client/transport/downloader.js": [["openCache(cfg.cache, { quiet })", "openCache(cfg.cache, {})"]] };
function tree(arm, edits) {
  const root = path.join(RUN, arm);
  rmSync(root, { recursive: true, force: true });
  for (const d of ["client", "server/scripts"]) cpSync(path.join(TREE, d), path.join(root, d), { recursive: true, filter: (f) => !f.includes("node_modules") });
  cpSync(path.join(TREE, "server/dev-server.py"), path.join(root, "server/dev-server.py"));
  for (const [file, pairs] of Object.entries(edits)) {
    const s = pairs.reduce((s, [a, b]) => {
      if (!s.includes(a)) throw new Error(`${file} no longer holds: ${a}`);
      return s.replace(a, b);
    }, readFileSync(path.join(root, file), "utf8"));
    writeFileSync(path.join(root, file), s);
  }
  return root;
}
const TREES = { held: tree("held", EDITS), done: tree("done", { ...EDITS, ...DONE }) };
const kids = [];
const run = (cmd, args, log) => {
  const c = spawn(cmd, args, { cwd: TREE, stdio: ["ignore", "pipe", "pipe"], detached: true });
  if (log) for (const s of [c.stdout, c.stderr]) s.on("data", (d) => appendFileSync(log, d));
  kids.push(c);
  return c;
};
process.on("exit", () => { for (const c of kids) try { process.kill(-c.pid, "SIGKILL"); } catch {} });
const ready = (c, re) => new Promise((ok, no) => {
  let out = "";
  const read = (d) => { out += d; if (re.test(out)) ok(); };
  c.stdout.on("data", read);
  c.stderr.on("data", read);
  c.once("exit", (code) => no(new Error(`exited ${code}: ${out}`)));
});

// One server per series, and one static host per link: loopback's transport files name the servers, the relay's name
// the relay's ports in front of them, and its page comes through the relay's TCP plane.
const cert = JSON.parse(readFileSync(path.join(TREE, "client/dev-transport.json"))).cert_sha256;
const certArgs = ["--cert-pem", path.join(TREE, "server/dev-cert/cert.pem"), "--key-pem", path.join(TREE, "server/dev-cert/key.pem")];
const meta = JSON.parse(readFileSync(path.join(DIR, `${ID}.metadata.json`)));
const SERIES = { view: { id: ID, port: 4433 }, exact: { id: meta.exactSeries, port: 4434 } };
for (const s of Object.values(SERIES)) {
  s.bytes = statSync(path.join(DIR, `${s.id}.sbnd`)).size;
  s.n = meta.frameCount;
}
const servers = Object.values(SERIES).map((s) =>
  run(path.join(TREE, "target/release/series-server"), ["--port", String(s.port), "--series", path.join(DIR, `${s.id}.sbnd`), ...certArgs], path.join(RUN, `${s.id}.log`)));
const HOSTS = { loopback: { port: 8770, shift: 0 }, lte: { port: 8772, shift: 1000, relayed: 9770 }, phone: { port: 8774, shift: 0 } };
const hosts = LINKS.flatMap((link) => {
  const h = HOSTS[link];
  for (const [name, s] of Object.entries(SERIES)) {
    writeFileSync(path.join(RUN, `${link}-${name}.json`), JSON.stringify({ wt_url: `https://${HOST}:${s.port + h.shift}/`, cert_sha256: cert }));
  }
  return Object.entries(TREES).map(([arm, root], k) => {
    const web = run("python3", [path.join(root, "server/dev-server.py"), "--port", String(h.port + k), "--metadata", path.join(DIR, `${ID}.metadata.json`),
      "--transport", path.join(RUN, `${link}-view.json`), "--exact-metadata", path.join(DIR, `${meta.exactSeries}.metadata.json`),
      "--exact-transport", path.join(RUN, `${link}-exact.json`)], path.join(RUN, `host-${link}-${arm}.log`));
    return ready(web, /port=87/);
  });
});
await Promise.all([...servers.map((s) => ready(s, /transport=/)), ...hosts]);

const phone = CDP && (await chromium.connectOverCDP(CDP));

/** The view worker's events as the page hears them; with `share`, the first progress past it asks the harness to close the tab. */
function watch(share) {
  globalThis.__events = [];
  let asked = false;
  const d = Object.getOwnPropertyDescriptor(Worker.prototype, "onmessage");
  Object.defineProperty(Worker.prototype, "onmessage", {
    get() { return d.get.call(this); },
    set(fn) {
      d.set.call(this, fn && function (e) {
        const m = e.data;
        if (m?.kind === "event" && m.type !== "renderer") {
          globalThis.__events.push({ t: performance.now(), type: m.type, i: m.i, have: m.have, total: m.total, fillMs: m.fillMs, drawnMs: m.drawnMs, cached: m.cached, scope: m.scope, reason: m.reason });
          if (share && !asked && m.type === "progress" && m.have >= Math.ceil(share * m.total)) asked = globalThis.__close(m.have, m.total) || true;
        }
        return fn.call(this, e);
      });
    },
  });
}

/** The numbered files in each series' OPFS directory: the frames a reopen lists as kept. */
const keptOnDisk = () => (async () => {
  const kept = {};
  const root = await navigator.storage.getDirectory();
  const coded = await root.getDirectoryHandle("coded").catch(() => null);
  if (coded) for await (const [name, dir] of coded.entries()) {
    kept[decodeURIComponent(name)] = 0;
    for await (const f of dir.keys()) if (/^\d+$/.test(f)) kept[decodeURIComponent(name)] += 1;
  }
  return kept;
})();

const until = (page, fn, arg, timeout = 240000) => page.waitForFunction(fn, arg, { timeout, polling: 10 }).then((h) => h.jsonValue());
const failed = () => (globalThis.__events ?? []).find((x) => x.type === "failed" && x.scope !== "frame");

/** The contexts the close binding is on, and the visit it answers: a phone's one context serves every visit. */
const bound = new WeakSet();
let closing = null;

async function visit(arm, link, delivery, cell) {
  const h = HOSTS[link], S = SERIES[delivery], port = h.port + (arm === "done" ? 1 : 0);
  const relay = link === "lte" ? run("taskset", ["-c", "3", "chrt", "-f", "50", "python3", path.join(TREE, "lab/scripts/link_impair.py"), "--self-timing",
    ...Object.values(SERIES).flatMap((s) => ["--udp", `${s.port + h.shift}:${s.port}`]), "--tcp", `${h.relayed}:${port}`, ...LTE]) : null;
  let tally = "";
  if (relay) for (const s of [relay.stdout, relay.stderr]) s.on("data", (d) => (tally += d));
  if (relay) await ready(relay, /READY/);
  const browser = phone ? null : await chromium.launch();
  const context = phone ? phone.contexts()[0] : await browser.newContext({ viewport: { width: 1024, height: 768 } });
  const origin = `http://${phone ? HOST : "127.0.0.1"}:${h.relayed ?? port}`;
  const row = { arm, link, delivery, cell, id: S.id, n: S.n, seriesBytes: S.bytes };
  const pages = [];
  try {
    if (phone) {
      const p = await context.newPage();
      await p.goto(`${origin}/client/viewer/slider.js`);
      await p.evaluate(async () => { const r = await navigator.storage.getDirectory(); for await (const k of r.keys()) await r.removeEntry(k, { recursive: true }); });
      await p.close();
    }
    const share = cell === "F" ? 0 : Number(cell.slice(1)) / 100;
    const close = (closing = Promise.withResolvers());
    if (!bound.has(context)) await context.exposeBinding("__close", (_, have, total) => closing.resolve({ have, total }));
    bound.add(context);
    await context.addInitScript(watch, share);
    const page = await context.newPage();
    pages.push(page);
    await page.goto(`${origin}/${delivery === "exact" ? "?delivery=exact" : ""}`, { waitUntil: "commit" });
    if (cell === "F") {
      const f = await until(page, () => {
        const bad = (globalThis.__events ?? []).find((x) => x.type === "failed" && x.scope !== "frame");
        if (bad) return { error: `${bad.scope}: ${bad.reason}` };
        const e = globalThis.__events ?? [];
        const p = e.find((x) => x.type === "progress" && x.fillMs != null);
        return p && { fillMs: p.fillMs, total: p.total, firstMs: e.find((x) => x.type === "shown")?.drawnMs };
      });
      if (f.error) throw new Error(f.error);
      Object.assign(row, f);
      await page.waitForTimeout(SETTLE_MS);
      // A step inside the window: its shown event carries the counters after every write the fill made.
      const shown = await page.evaluate(async () => {
        const t = performance.now(), el = document.getElementById("slice");
        el.value = "1";
        el.dispatchEvent(new Event("input"));
        for (;;) {
          await new Promise((ok) => setTimeout(ok, 5));
          const s = globalThis.__events.find((x) => x.type === "shown" && x.i === 1 && x.t >= t);
          if (s) return s;
          if (performance.now() - t > 30000) return null;
        }
      });
      row.waitingPeak = shown?.cached?.waitingPeak;
      row.cachedCount = shown && shown.cached.ahead + shown.cached.decoded;
      row.kept = (await page.evaluate(keptOnDisk))[keyOf(link, delivery)] ?? 0;
      const fillBytes = (S.bytes * row.total) / S.n;
      row.holds = arm === "done" ? row.waitingPeak < fillBytes / 2 : row.waitingPeak >= 0.9 * fillBytes;
    } else {
      const at = await Promise.race([close.promise, until(page, () => {
        const bad = (globalThis.__events ?? []).find((x) => x.type === "failed" && x.scope !== "frame");
        return bad && { error: `${bad.scope}: ${bad.reason}` };
      })]);
      if (at.error) throw new Error(at.error);
      Object.assign(row, { closedAt: at.have, total: at.total });
      await page.close({ runBeforeUnload: false });
      const after = await context.newPage();
      pages.push(after);
      await after.goto(`${origin}/client/viewer/slider.js`);
      row.kept = (await after.evaluate(keptOnDisk))[keyOf(link, delivery)] ?? 0;
      row.holds = true;
    }
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    if (phone) for (const p of pages) await p.close().catch(() => {});
    else await browser.close();
  }
  if (relay) await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  row.void = /VOID/.test(tally);
  row.relay = tally.match(/self-timing[^\n]*/)?.[0];
  return row;
}

/** The cache's key for a series: the viewer names it by its WebTransport URL. */
const keyOf = (link, delivery) => JSON.parse(readFileSync(path.join(RUN, `${link}-${delivery}.json`))).wt_url;

const ARMS = { F: ["held", "done", "AA"], C25: ["held", "done"], C50: ["held", "done"], C75: ["held", "done"] };
for (let k = FIRST; k < FIRST + RUNS; k++) {
  for (const link of LINKS) for (const delivery of DELIVERIES) for (const cell of CELLS) {
    let prev = null;
    for (const label of order(ARMS[cell], k)) {
      const row = { round: k, prev, t: new Date().toISOString(), label, ...(await visit(label === "AA" ? "held" : label, link, delivery, cell)) };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      const what = row.error ?? (cell === "F" ? `first ${Math.round(row.firstMs)} fill ${Math.round(row.fillMs)} peak ${(row.waitingPeak / 1e6).toFixed(1)} MB kept ${row.kept}` : `closed at ${row.closedAt}/${row.total}, kept ${row.kept}`);
      process.stderr.write(`${k} ${link} ${delivery} ${cell} ${label}: ${what}${row.holds === false ? " (arm not held)" : ""}${row.void ? " VOID" : ""}\n`);
      prev = label;
    }
  }
}
process.exit(0);
