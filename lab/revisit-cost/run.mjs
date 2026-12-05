// REVISIT-COST: the wait for a slice stepped back to past the memory window, split from the client's own stamps.
// The protocol: docs/client/evidence/revisit-cost.md §1.
//
//   TREE=. DIR=demo-series SET=dbts_b1 GS=1,8 CELLS=K,M,S RUNS=6 OUT=rows.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/revisit-cost/run.mjs
//   a phone: CDP=http://127.0.0.1:9222 HOST=<this machine's Wi-Fi address> ... (docs/client/evidence/revisit-cost.md §3)
import { spawn } from "node:child_process";
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

const env = process.env;
const TREE = path.resolve(env.TREE || "."), DIR = path.resolve(env.DIR || "demo-series"), SET = env.SET || "dbts_b1";
const GS = (env.GS || "1,8").split(","), CELLS = (env.CELLS || "K,M,S").split(",");
const RUNS = Number(env.RUNS || 6), FIRST = Number(env.FIRST || 0), OUT = env.OUT || "rows.jsonl";
const WALK_DWELL_MS = 150, SCROLL_DWELL_MS = 100, QUIET_MS = 3000;
const TARGET = { K: 16, M: 20 }, HELD = 44;
const LTE = ["--delay-ms", "19", "--rate-kbit", "50000", "--queue-pkts", "3300", "--loss", "0.1"];
/** A phone's Chrome over adb: no relay, the link is the phone's own; each visit clears the origin's OPFS first. */
const CDP = env.CDP, HOST = env.HOST || "127.0.0.1";
const { order } = await import(path.join(TREE, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

// The shown event's `about` carries the frame's stamps, its arrival and its draw: the lab's one edit, on every arm.
const CONTROLLER = readFileSync(path.join(TREE, "client/view/controller.js"), "utf8");
const patched = [
  ["const about = ({ route, refusal, wireBytes, stamps }) => ({ route, refusal, wireBytes,", "const about = ({ route, refusal, wireBytes, stamps, arrived, drawn }) => ({ route, refusal, wireBytes, stamps, arrived, drawn,"],
  ["about: about(f.info) })", "about: about({ ...f.info, arrived: f.arrived, drawn }) })"],
].reduce((s, [a, b]) => {
  if (!s.includes(a)) throw new Error(`controller.js no longer holds: ${a}`);
  return s.replace(a, b);
}, CONTROLLER);

const RUN = path.join(TREE, "target/revisit-cost");
mkdirSync(RUN, { recursive: true });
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

// One server pair and one static host per G: the view on 44x3, its exact series on 44x4, the host on 87x0.
const cert = JSON.parse(readFileSync(path.join(TREE, "client/dev-transport.json"))).cert_sha256;
const certArgs = ["--cert-pem", path.join(TREE, "server/dev-cert/cert.pem"), "--key-pem", path.join(TREE, "server/dev-cert/key.pem")];
const SERIES = {};
for (const [k, g] of GS.entries()) {
  const id = `${SET}-q8-g${g}`, meta = JSON.parse(readFileSync(path.join(DIR, `${id}.metadata.json`)));
  const [view, exact, host, relayed] = [4433 + 10 * k, 4434 + 10 * k, 8770 + k, 9700 + k];
  for (const [name, port] of [["view", view + 1000], ["exact", exact + 1000]]) {
    writeFileSync(path.join(RUN, `${id}-${name}.json`), JSON.stringify({ wt_url: `https://${HOST}:${CDP ? port - 1000 : port}/`, cert_sha256: cert }));
  }
  const servers = [[view, id], [exact, meta.exactSeries]].map(([port, s]) =>
    run(path.join(TREE, "target/release/series-server"), ["--port", String(port), "--series", path.join(DIR, `${s}.sbnd`), ...certArgs], path.join(RUN, `${s}.log`)));
  const web = run("python3", ["server/dev-server.py", "--port", String(host), "--metadata", path.join(DIR, `${id}.metadata.json`),
    "--transport", path.join(RUN, `${id}-view.json`), "--exact-metadata", path.join(DIR, `${meta.exactSeries}.metadata.json`),
    "--exact-transport", path.join(RUN, `${id}-exact.json`)], path.join(RUN, `host-${id}.log`));
  await Promise.all([...servers.map((s) => ready(s, /transport=/)), ready(web, /port=87/)]);
  SERIES[g] = { id, n: meta.frameCount, udp: [[view + 1000, view], [exact + 1000, exact]], host, relayed };
}

const phone = CDP && (await chromium.connectOverCDP(CDP));

/** The view worker's events as the page hears them, on now()'s clock. */
function watch() {
  globalThis.__events = [];
  const d = Object.getOwnPropertyDescriptor(Worker.prototype, "onmessage");
  Object.defineProperty(Worker.prototype, "onmessage", {
    get() { return d.get.call(this); },
    set(fn) {
      d.set.call(this, fn && function (e) {
        const m = e.data;
        if (m?.kind === "event" && m.type !== "renderer") {
          globalThis.__events.push({ t: performance.timeOrigin + performance.now(), type: m.type, i: m.i, have: m.have, total: m.total, fillMs: m.fillMs, about: m.about, scope: m.scope, reason: m.reason });
        }
        return fn.call(this, e);
      });
    },
  });
}

/** The parts of one step's wait, each a difference of two stamps, summing to the total: the protocol's table. */
function split(step, shown) {
  const a = shown.about ?? {}, s = a.stamps ?? {};
  const total = a.drawn - step.t0;
  if (!(s.decodeEnd > step.t0)) return { total, paint: total, decodedBefore: true, fromCache: Boolean(s.cacheRead), decodeEnd: s.decodeEnd };
  const got = s.cacheRead || s.lastByte;
  return {
    total, want: s.ask - step.t0, [s.cacheRead ? "read" : "wire"]: got - s.ask, queue: s.decodeStart - got,
    decode: s.decodeEnd - s.decodeStart, handOver: a.arrived - s.decodeEnd, paint: a.drawn - a.arrived,
    fromCache: Boolean(s.cacheRead), route: a.route,
  };
}

/** Whether a step's row is the arm it claims (the protocol's check); false rows are kept, marked, not counted. */
const armHolds = (arm, p) => arm === "memory" ? p.decodedBefore === true : p.decodedBefore ? false : arm === "wire" ? !p.fromCache && p.wire >= 0 : p.fromCache;

async function visit(arm, g, cell) {
  const S = SERIES[g];
  const relay = CDP ? null : run("taskset", ["-c", "3", "chrt", "-f", "50", "python3", path.join(TREE, "lab/scripts/link_impair.py"), "--self-timing",
    ...S.udp.flatMap(([from, to]) => ["--udp", `${from}:${to}`]), "--tcp", `${S.relayed}:${S.host}`, ...LTE]);
  let tally = "";
  if (relay) for (const s of [relay.stdout, relay.stderr]) s.on("data", (d) => (tally += d));
  if (relay) await ready(relay, /READY/);
  const browser = phone ? null : await chromium.launch();
  const origin = `http://127.0.0.1:${phone ? S.host : S.relayed}`;
  const row = { arm, g, cell, id: S.id };
  try {
    const page = phone ? await phone.contexts()[0].newPage() : await browser.newPage({ viewport: { width: 1024, height: 768 } });
    row.page = page;
    if (phone) {
      await page.goto(`${origin}/client/viewer/slider.js`);
      await page.evaluate(async () => { for await (const k of (await navigator.storage.getDirectory()).keys()) await (await navigator.storage.getDirectory()).removeEntry(k, { recursive: true }); });
    }
    await page.route("**/client/view/controller.js", (r) => r.fulfill({ body: patched, contentType: "text/javascript" }));
    await page.addInitScript(watch);
    const opts = arm === "wire" ? `?opts=${encodeURIComponent(JSON.stringify({ cache: null }))}` : "";
    await page.goto(`${origin}/${opts}`, { waitUntil: "commit" });
    const filled = await page.waitForFunction(() => {
      const e = globalThis.__events ?? [];
      const bad = e.find((x) => x.type === "failed");
      if (bad) return { error: `${bad.scope}: ${bad.reason}` };
      const f = e.find((x) => x.type === "progress" && x.fillMs != null);
      return f && { fillMs: f.fillMs };
    }, null, { timeout: 180000, polling: 20 }).then((h) => h.jsonValue());
    if (filled.error) throw new Error(filled.error);
    row.fillMs = filled.fillMs;
    const path = cell === "S" ? [...Array(S.n - 1).keys()].reverse() : [arm === "memory" ? HELD : TARGET[cell]];
    const r = await page.evaluate(async ({ n, path, walkMs, scrollMs, quietMs }) => {
      const el = document.getElementById("slice");
      const go = async (to) => {
        const t0 = performance.timeOrigin + performance.now();
        el.value = String(to);
        el.dispatchEvent(new Event("input"));
        for (;;) {
          await new Promise((ok) => setTimeout(ok, 2));
          const e = globalThis.__events;
          const bad = e.find((x) => x.type === "failed" && x.t >= t0);
          if (bad) return { error: `${bad.scope}: ${bad.reason}` };
          const s = e.find((x) => x.type === "shown" && x.i === to && x.t >= t0);
          if (s) return { to, t0, shown: s };
          if (performance.timeOrigin + performance.now() - t0 > 60000) return { error: `${to}: no paint in 60 s` };
        }
      };
      for (let i = 1; i < n; i++) {
        const s = await go(i);
        if (s.error) return s;
        await new Promise((ok) => setTimeout(ok, walkMs));
      }
      await new Promise((ok) => setTimeout(ok, quietMs));
      const steps = [];
      for (const to of path) {
        const s = await go(to);
        if (s.error) return s;
        steps.push(s);
        if (path.length > 1) await new Promise((ok) => setTimeout(ok, scrollMs));
      }
      return { steps };
    }, { n: S.n, path, walkMs: WALK_DWELL_MS, scrollMs: SCROLL_DWELL_MS, quietMs: QUIET_MS });
    if (r.error) throw new Error(r.error);
    const parts = r.steps.map((s) => ({ to: s.to, ...split(s, s.shown) }));
    if (cell === "S") {
      // The arm is judged on the frames decoded once the scroll began, prefetched ahead of their step or not.
      const fresh = parts.filter((p) => !p.decodedBefore || p.decodeEnd > r.steps[0].t0);
      row.steps = parts.map((p) => ({ to: p.to, total: Math.round(p.total), fromCache: p.fromCache, decodedBefore: Boolean(p.decodedBefore) }));
      row.holds = fresh.length > 0 && (arm === "wire" ? !fresh.some((p) => p.fromCache) : fresh.some((p) => p.fromCache));
    } else {
      Object.assign(row, parts[0]);
      row.holds = armHolds(arm, parts[0]);
    }
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    await (phone ? row.page?.close() : browser.close());
    delete row.page;
  }
  if (relay) await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  row.void = /VOID/.test(tally);
  row.relay = tally.match(/self-timing[^\n]*/)?.[0];
  return row;
}

const ARMS = { K: ["cache", "wire"], M: ["cache", "wire", "memory"], S: ["cache", "wire"] };
const withAA = (cell, g) => ARMS[cell].concat((cell === "M" || cell === "S") && g === "8" ? ["AA"] : []);
for (let k = FIRST; k < FIRST + RUNS; k++) {
  for (const g of GS) for (const cell of CELLS) {
    let prev = null;
    for (const label of order(withAA(cell, g), k)) {
      const row = { round: k, prev, t: new Date().toISOString(), label, ...(await visit(label === "AA" ? "cache" : label, g, cell)) };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      process.stderr.write(`${k} g${g} ${cell} ${label}: ${row.error ?? (row.steps ? `${row.steps.filter((s) => s.total > 50).length} waits` : `${Math.round(row.total)} ms`)}${row.holds === false ? " (arm not held)" : ""}${row.void ? " VOID" : ""}\n`);
      prev = label;
    }
  }
}
process.exit(0);
