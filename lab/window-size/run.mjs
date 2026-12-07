// WINDOW-SIZE: the reader's wait stepping and scrolling back, against the memory window's size in frames.
// The protocol: docs/client/evidence/window-size.md §2, the phone's §4.
//
//   TREE=. DIR=demo-series SET=dbts_b1 GS=1,8,16 WS=8,15,30,50 RUNS=6 OUT=rows.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/window-size/run.mjs
//   a phone: CDP=http://127.0.0.1:9222 HOST=<this machine's Wi-Fi address>, adb reverse of 8770 + k a G, UDP 4433 + 10 k and 4434 + 10 k open;
//     ANDROID_SERIAL=<serial> where adb sees more than one device
import { execFileSync, spawn } from "node:child_process";
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { byPid } from "./meminfo.mjs";

const env = process.env;
const CDP = env.CDP, HOST = env.HOST || "127.0.0.1";
const TREE = path.resolve(env.TREE || "."), DIR = path.resolve(env.DIR || "demo-series"), SET = env.SET || "dbts_b1";
const GS = (env.GS || "1,8,16").split(","), WS = (env.WS || "8,15,30,50").split(",").map(Number);
const RUNS = Number(env.RUNS || 6), FIRST = Number(env.FIRST || 0), OUT = env.OUT || "rows.jsonl";
const WALK_DWELL_MS = 150, SCROLL_DWELL_MS = 100, QUIET_MS = 3000, BLANK_MS = 5000;
/** The reader walks forward to HOME, steps back BACK slices once, returns, then scrolls back to 0. */
const HOME = 35, BACK = 10;
const { order } = await import(path.join(TREE, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

// The lab's two edits to the served controller.js, on every arm: the shown event carries the frame's stamps, and the
// window is W frames of the series (the product's 256 MiB is W = 15 on dbts_b1).
const CONTROLLER = readFileSync(path.join(TREE, "client/view/controller.js"), "utf8");
const edit = (s, [a, b]) => {
  if (!s.includes(a)) throw new Error(`controller.js no longer holds: ${a}`);
  return s.replace(a, b);
};
const served = (frameBytes, w) => [
  ["const about = ({ route, refusal, wireBytes, stamps }) => ({ route, refusal, wireBytes,", "const about = ({ route, refusal, wireBytes, stamps, arrived, drawn }) => ({ route, refusal, wireBytes, stamps, arrived, drawn,"],
  ["about: about(f.info) })", "about: about({ ...f.info, arrived: f.arrived, drawn }) })"],
  ["const VIEW_MEMORY = 256 * 2 ** 20;", `const VIEW_MEMORY = ${frameBytes * w};`],
].reduce(edit, CONTROLLER);

const RUN = path.join(TREE, "target/window-size");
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

const cert = JSON.parse(readFileSync(path.join(TREE, "client/dev-transport.json"))).cert_sha256;
const certArgs = ["--cert-pem", path.join(TREE, "server/dev-cert/cert.pem"), "--key-pem", path.join(TREE, "server/dev-cert/key.pem")];
const SERIES = {};
for (const [k, g] of GS.entries()) {
  const id = `${SET}-q8-g${g}`, meta = JSON.parse(readFileSync(path.join(DIR, `${id}.metadata.json`)));
  const [view, exact, host] = [4433 + 10 * k, 4434 + 10 * k, 8770 + k];
  for (const [name, port] of [["view", view], ["exact", exact]]) {
    writeFileSync(path.join(RUN, `${id}-${name}.json`), JSON.stringify({ wt_url: `https://${HOST}:${port}/`, cert_sha256: cert }));
  }
  const servers = [[view, id], [exact, meta.exactSeries]].map(([port, s]) =>
    run(path.join(TREE, "target/release/series-server"), ["--port", String(port), "--series", path.join(DIR, `${s}.sbnd`), ...certArgs], path.join(RUN, `${s}.log`)));
  const web = run("python3", ["server/dev-server.py", "--port", String(host), "--metadata", path.join(DIR, `${id}.metadata.json`),
    "--transport", path.join(RUN, `${id}-view.json`), "--exact-metadata", path.join(DIR, `${meta.exactSeries}.metadata.json`),
    "--exact-transport", path.join(RUN, `${id}-exact.json`)], path.join(RUN, `host-${id}.log`));
  await Promise.all([...servers.map((s) => ready(s, /transport=/)), ready(web, /port=87/)]);
  const sample = meta.channels === 3 || meta.bitsStored <= 8 ? 1 : 2;
  SERIES[g] = { id, n: meta.frameCount, host, frameBytes: meta.width * meta.height * (meta.channels ?? 1) * sample };
}

const phone = CDP && (await chromium.connectOverCDP(CDP));
const system = phone && (await phone.newBrowserCDPSession());

const adb = (...a) => {
  try {
    return execFileSync("adb", ["shell", ...a], { maxBuffer: 1 << 26, stdio: ["ignore", "pipe", "pipe"] }).toString();
  } catch (e) {
    throw new Error(`adb ${a.join(" ")}: ${String(e.stderr || e.message).trim().split("\n")[0]}`);
  }
};
const celsius = () => Number(/temperature: (\d+)/.exec(adb("dumpsys", "battery"))[1]) / 10;
const renderersCpu = async () =>
  new Map((await system.send("SystemInfo.getProcessInfo")).processInfo.filter((p) => p.type === "renderer").map((p) => [p.id, p.cpuTime]));
/** Milliseconds until renderer `pid` leaves the process list, polled for 15 s; null if it stays, so the next visit may share it. */
async function exited(pid) {
  for (const t0 = Date.now(); Date.now() - t0 < 15000; await new Promise((ok) => setTimeout(ok, 250))) {
    if (!(await renderersCpu()).has(pid)) return Date.now() - t0;
  }
  return null;
}
/** The visit's renderer: the one whose CPU time grew most since `before`, the fill's decodes being its work; the runner-up shows the margin. */
function visitRenderer(before, after) {
  const [first, second] = [...after].map(([pid, s]) => ({ pid, cpuS: Math.round((s - (before.get(pid) ?? 0)) * 10) / 10 })).sort((a, b) => b.cpuS - a.cpuS);
  return { pid: first.pid, cpuS: first.cpuS, runnerUpCpuS: second?.cpuS ?? null };
}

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
          globalThis.__events.push({ t: performance.timeOrigin + performance.now(), type: m.type, i: m.i, fillMs: m.fillMs, about: m.about, scope: m.scope, reason: m.reason });
        }
        return fn.call(this, e);
      });
    },
  });
}

/** One step's wait from the step to the draw, and whether its frame was decoded before the step (held). */
function wait(step) {
  const a = step.shown.about ?? {}, s = a.stamps ?? {};
  const held = !(s.decodeEnd > step.t0);
  return { to: step.to, total: Math.round(a.drawn - step.t0), held, fromCache: Boolean(s.cacheRead), decode: held ? 0 : Math.round(s.decodeEnd - s.decodeStart) };
}

async function visit(g, w) {
  const S = SERIES[g];
  const browser = phone ? null : await chromium.launch();
  const row = { g: Number(g), w, mb: Math.round((S.frameBytes * w) / 1e6), id: S.id };
  let page, renderer;
  const cpuBefore = phone && (await renderersCpu());
  try {
    page = phone ? await phone.contexts()[0].newPage() : await browser.newPage({ viewport: { width: 1024, height: 768 } });
    if (phone) {
      await page.goto(`http://127.0.0.1:${S.host}/client/viewer/slider.js`);
      await page.evaluate(async () => { const d = await navigator.storage.getDirectory(); for await (const k of d.keys()) await d.removeEntry(k, { recursive: true }); });
      row.deviceMemory = await page.evaluate(() => navigator.deviceMemory ?? null);
    }
    await page.route("**/client/view/controller.js", (r) => r.fulfill({ body: served(S.frameBytes, w), contentType: "text/javascript" }));
    await page.addInitScript(watch);
    await page.goto(`http://127.0.0.1:${S.host}/`, { waitUntil: "commit" });
    const filled = await page.waitForFunction(() => {
      const e = globalThis.__events ?? [];
      const bad = e.find((x) => x.type === "failed");
      if (bad) return { error: `${bad.scope}: ${bad.reason}` };
      const f = e.find((x) => x.type === "progress" && x.fillMs != null);
      return f && { fillMs: f.fillMs };
    }, null, { timeout: 180000, polling: 20 }).then((h) => h.jsonValue());
    if (filled.error) throw new Error(filled.error);
    row.fillMs = Math.round(filled.fillMs);
    const r = await page.evaluate(async ({ home, back, walkMs, scrollMs, quietMs }) => {
      const el = document.getElementById("slice");
      const pause = (ms) => new Promise((ok) => setTimeout(ok, ms));
      const go = async (to) => {
        const t0 = performance.timeOrigin + performance.now();
        el.value = String(to);
        el.dispatchEvent(new Event("input"));
        for (;;) {
          await pause(2);
          const e = globalThis.__events;
          const bad = e.find((x) => x.type === "failed" && x.t >= t0);
          if (bad) return { error: `${bad.scope}: ${bad.reason}` };
          const s = e.find((x) => x.type === "shown" && x.i === to && x.t >= t0);
          if (s) return { to, t0, shown: s };
          if (performance.timeOrigin + performance.now() - t0 > 60000) return { error: `${to}: no paint in 60 s` };
        }
      };
      const walk = async (path, dwell) => {
        const steps = [];
        for (const to of path) {
          const s = await go(to);
          if (s.error) throw new Error(s.error);
          steps.push(s);
          await pause(dwell);
        }
        return steps;
      };
      try {
        await walk([...Array(home).keys()].map((i) => i + 1), walkMs);
        await pause(quietMs);
        const [step] = await walk([home - back], 0);
        await walk([home], 0);
        await pause(quietMs);
        const scroll = await walk([...Array(home).keys()].reverse(), scrollMs);
        return { step, scroll };
      } catch (e) {
        return { error: e.message };
      }
    }, { home: HOME, back: BACK, walkMs: WALK_DWELL_MS, scrollMs: SCROLL_DWELL_MS, quietMs: QUIET_MS });
    if (r.error) throw new Error(r.error);
    row.back = wait(r.step);
    const scroll = r.scroll.map(wait);
    const stalls = scroll.filter((s) => !s.held);
    row.scroll = { steps: scroll.length, stalls: stalls.length, stalledMs: stalls.reduce((a, s) => a + s.total, 0), waits: stalls.map((s) => s.total) };
    if (phone) {
      renderer = visitRenderer(cpuBefore, await renderersCpu());
      row.renderer = renderer;
      row.scrollEnd = byPid(adb("dumpsys", "meminfo"), renderer.pid);
      if (row.scrollEnd.pssKb === null) throw new Error(`adb dumpsys meminfo: no PSS line for renderer pid ${renderer.pid}`);
    }
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    if (phone) {
      try {
        if (renderer) {
          await page.goto("about:blank");
          await new Promise((ok) => setTimeout(ok, BLANK_MS));
          row.blank = byPid(adb("dumpsys", "meminfo"), renderer.pid);
        }
        row.celsius = celsius();
      } catch (e) {
        row.error ??= e.message.split("\n")[0];
      }
    }
    await (phone ? page?.close() : browser.close());
    if (renderer) row.rendererExitMs = await exited(renderer.pid);
  }
  return row;
}

// Each G's arms: every W, and W 15 again as the A/A, interleaved by a Williams square.
for (let k = FIRST; k < FIRST + RUNS; k++) {
  for (const g of GS) {
    let prev = null;
    for (const label of order([...WS.map(String), "AA"], k)) {
      const w = label === "AA" ? 15 : Number(label);
      const row = { round: k, prev, t: new Date().toISOString(), label, ...(await visit(g, w)) };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      process.stderr.write(`${k} g${g} ${label}: ${row.error ?? `back ${row.back.total} ms${row.back.held ? " held" : ""}, scroll ${row.scroll.stalls} stalls ${row.scroll.stalledMs} ms`}\n`);
      prev = label;
    }
  }
}
process.exit(0);
