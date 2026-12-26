// One downloader against the release, interleaved, on the link relay: docs/client/evidence/exact-frames-as-further-indexes.md
// §The final check. Each arm is its own tree, built with log.patch: its server, its client and its static host.
//
//   REL=tree OD=tree DIR=demo-series RUNS=6 OUT=rows.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node run.mjs
import { spawn } from "node:child_process";
import dgram from "node:dgram";
import { appendFileSync, existsSync, mkdirSync, readFileSync, rmSync, statSync, symlinkSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

const env = process.env;
const DIR = path.resolve(env.DIR), ID = env.ID || "dbts_b1-q8-g8";
const TREES = { REL: path.resolve(env.REL), OD: path.resolve(env.OD) };
const FORMS_ASKED = (env.FORMS || "LTE,LOSS").split(",");
const RUNS = Number(env.RUNS || 6), FIRST = Number(env.FIRST || 0);
const OUT = env.OUT || "rows.jsonl";
const ge = (mean) => { const r = 100 / 3.5, m = mean / 100; return ["--loss-model", "ge", "--ge-p", (m * r / (1 - m)).toFixed(5), "--ge-r", r.toFixed(4)]; };
// The forms of lab/exact-pauses/run.mjs at 28c873d82.
const FORMS = {
  CLEAN: ["--delay-ms", "1", "--rate-kbit", "90000", "--queue-pkts", "300"],
  LTE: ["--delay-ms", "19", "--rate-kbit", "50000", "--queue-pkts", "3300", "--loss", "0.1"],
  LOSS: ["--delay-ms", "20", "--rate-kbit", "20000", "--queue-pkts", "200", ...ge(1)],
  DEEP18: ["--delay-ms", "23", "--rate-kbit", "18000", "--queue-ms", "800"],
};
// X: the first picture, a step to slice 1 once it is shown, Lossless pressed on slice 1 1 s after the first picture, then the
// refill and the bytes. XJ: Lossless pressed on slice 0 1 s after the first picture, a jump to the last slice 100 ms later.
// S: the first picture, then five steps, slices 1 to 5, each as the last is shown; no press, no bytes.
const CELLS = (env.CELLS || "X,XJ").split(",");
const STEPS = 5;
const PRESS_AFTER_MS = 1000, JUMP_AFTER_MS = 100, QUIET_MS = 2500, REFILL_CAP_MS = 45000;
const { order } = await import(path.join(TREES.OD, "lab/order.mjs"));
const { readSession } = await import(path.join(TREES.OD, "lab/ranked-deep-cause/session.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const meta = JSON.parse(readFileSync(path.join(DIR, `${ID}.metadata.json`)));
const EXACT = meta.exactSeries, N = meta.frameCount;
const hex = (id) => Buffer.from(id).toString("hex");
const kids = [];
const run = (cmd, args, cwd, log, extraEnv) => {
  const c = spawn(cmd, args, { cwd, stdio: ["ignore", "pipe", "pipe"], detached: true, env: { ...process.env, ...extraEnv } });
  if (log) { c.stdout.on("data", (d) => appendFileSync(log, d)); c.stderr.on("data", (d) => appendFileSync(log, d)); }
  kids.push(c);
  return c;
};
const stopAll = () => { for (const c of kids) try { process.kill(-c.pid, "SIGKILL"); } catch {} };
process.on("exit", stopAll);
const ready = (c, re) => new Promise((ok, no) => {
  let out = "";
  const read = (d) => { out += d; if (re.test(out)) ok(); };
  c.stdout.on("data", read);
  c.stderr.on("data", read);
  c.once("exit", (code) => no(new Error(`exited ${code}: ${out}`)));
});
const LOGGING = { RUST_LOG: "series_server::transport::link=debug,series_server::transport::server=info" };

/** REL as the release serves a pair (two servers, --series each); OD as this branch does (one server, --root, /id/ hex). */
function arm(label) {
  const tree = TREES[label], run_ = path.join(tree, "target/one-downloader-check");
  rmSync(run_, { recursive: true, force: true });
  mkdirSync(path.join(run_, "root/id"), { recursive: true });
  const cert = JSON.parse(readFileSync(path.join(tree, "client/dev-transport.json"))).cert_sha256;
  const certArgs = ["--cert-pem", path.join(tree, "server/dev-cert/cert.pem"), "--key-pem", path.join(tree, "server/dev-cert/key.pem")];
  const bin = path.join(tree, "target/release/series-server");
  const t = (url) => JSON.stringify({ wt_url: url, cert_sha256: cert });
  const base = label === "REL" ? 4433 : 4443, host = label === "REL" ? 8765 : 8775;
  let servers;
  if (label === "REL") {
    writeFileSync(path.join(run_, "view-transport.json"), t("https://127.0.0.1:5433/"));
    writeFileSync(path.join(run_, "exact-transport.json"), t("https://127.0.0.1:5434/"));
    servers = { view: [base, ["--series", path.join(DIR, `${ID}.sbnd`)]], exact: [base + 1, ["--series", path.join(DIR, `${EXACT}.sbnd`)]] };
  } else {
    for (const id of [ID, EXACT]) symlinkSync(path.join(DIR, `${id}.sbnd`), path.join(run_, `root/id/${hex(id)}.sbnd`));
    writeFileSync(path.join(run_, "view-transport.json"), t(`https://127.0.0.1:5433/id/${hex(ID)}`));
    writeFileSync(path.join(run_, "exact-transport.json"), t(`https://127.0.0.1:5433/id/${hex(EXACT)}`));
    servers = { view: [base, ["--root", path.join(run_, "root")]] };
  }
  const procs = Object.fromEntries(Object.entries(servers).map(([name, [port, series]]) => {
    const log = path.join(run_, `${name}.log`);
    return [name, { port, log, proc: run("taskset", ["-c", "0-2", bin, "--port", String(port), ...series, ...certArgs], tree, log, LOGGING) }];
  }));
  const site = run("taskset", ["-c", "0-2", "python3", "server/dev-server.py", "--port", String(host),
    "--metadata", path.join(DIR, `${ID}.metadata.json`), "--transport", path.join(run_, "view-transport.json"),
    "--exact-metadata", path.join(DIR, `${EXACT}.metadata.json`), "--exact-transport", path.join(run_, "exact-transport.json")],
    tree, path.join(run_, "host.log"));
  const udp = label === "REL" ? ["--udp", `5433:${base}`, "--udp", `5434:${base + 1}`] : ["--udp", `5433:${base}`];
  return { tree, procs, site, host, udp };
}
const ARMS = { REL: arm("REL"), OD: arm("OD") };
await Promise.all(Object.values(ARMS).flatMap((a) => [...Object.values(a.procs).map((p) => ready(p.proc, /transport=/)), ready(a.site, /port=87/)]));

/** The view worker's events as the page hears them, on the page's clock. */
function watch() {
  globalThis.__events = [];
  const d = Object.getOwnPropertyDescriptor(Worker.prototype, "onmessage");
  Object.defineProperty(Worker.prototype, "onmessage", {
    get() { return d.get.call(this); },
    set(fn) {
      d.set.call(this, fn && function (e) {
        const m = e.data;
        if (m?.kind === "event" && m.type !== "renderer") globalThis.__events.push({ t: performance.now(), type: m.type, i: m.i, exact: m.exact, have: m.have, total: m.total, scope: m.scope, reason: m.reason });
        return fn.call(this, e);
      });
    },
  });
}

/** The view port's last data packet in the relay's tally (wall clock, ms). */
async function lastFull(relayOut, ctrl) {
  const before = relayOut().length;
  const sock = dgram.createSocket("udp4");
  await new Promise((ok) => sock.send("stats", ctrl, "127.0.0.1", ok));
  sock.close();
  for (let n = 0; n < 50; n++) {
    const m = relayOut().slice(before).match(/udp :5433 [^\n]*last_full ([\d.]+)/);
    if (m) return Number(m[1]) * 1000;
    await new Promise((ok) => setTimeout(ok, 10));
  }
  return null;
}

const size = (f) => { try { return statSync(f).size; } catch { return 0; } };
async function sessionsOf(log, from) {
  for (let waited = 0; waited < 20000; waited += 200) {
    const text = readFileSync(log).subarray(from).toString();
    if (/session path/.test(text)) return text.split(/(?<=session path[^\n]*\n)/).filter((s) => /session path/.test(s)).map(readSession);
    await new Promise((ok) => setTimeout(ok, 200));
  }
  return [{ ...readSession(readFileSync(log).subarray(from).toString()), ended: false }];
}

let ctrlPort = 9800;
async function visit(label, form, cell) {
  const a = ARMS[label];
  const from = Object.fromEntries(Object.entries(a.procs).map(([k, p]) => [k, size(p.log)]));
  const ctrl = ctrlPort++;
  const relay = run("taskset", ["-c", "3", "chrt", "-f", "50", "python3", path.join(TREES.OD, "lab/scripts/link_impair.py"), "--self-timing",
    ...a.udp, "--tcp", `9700:${a.host}`, "--control-port", String(ctrl), ...FORMS[form]], TREES.OD);
  let tally = "";
  relay.stdout.on("data", (d) => (tally += d));
  relay.stderr.on("data", (d) => (tally += d));
  await ready(relay, /READY/);
  const browser = await chromium.launch();
  const row = { label, form, cell, id: ID };
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    await page.addInitScript(watch);
    await page.goto("http://127.0.0.1:9700/?preset=nearby", { waitUntil: "commit" });
    const r = await page.evaluate(async ({ cell, pressAfter, jumpAfter, last, steps }) => {
      const events = () => globalThis.__events ?? [];
      const until = async (pick, ms, what) => {
        for (const t0 = performance.now(); ; await new Promise((ok) => setTimeout(ok, 2))) {
          const bad = events().find((v) => v.type === "failed");
          if (bad) throw new Error(`${bad.scope}: ${bad.reason}`);
          const hit = pick(events());
          if (hit) return hit;
          if (performance.now() - t0 > ms) throw new Error(`no ${what} in ${ms} ms`);
        }
      };
      const slide = (i) => { const s = document.getElementById("slice"); s.value = String(i); s.dispatchEvent(new Event("input")); };
      try {
        const first = await until((e) => e.find((v) => v.type === "shown" && v.i === 0), 180000, "first picture");
        const out = { firstShown: Math.round(first.t), origin: performance.timeOrigin };
        if (cell === "S") {
          await until(() => !document.getElementById("slice").hidden, 30000, "slider");
          out.steps = [];
          for (let i = 1; i <= steps; i++) {
            const stepAt = performance.now();
            slide(i);
            out.steps.push((await until((e) => e.find((v) => v.type === "shown" && v.i === i && v.t >= stepAt), 60000, `step ${i} paint`)).t - stepAt);
          }
          out.stepMs = out.steps.toSorted((a, b) => a - b)[Math.floor(steps / 2)];
          return out;
        }
        const el = document.getElementById("lossless");
        const slice = cell === "X" ? 1 : 0;
        if (cell === "X") {
          await until(() => !document.getElementById("slice").hidden, 30000, "slider");
          const stepAt = performance.now();
          slide(1);
          out.stepMs = (await until((e) => e.find((v) => v.type === "shown" && v.i === 1 && v.t >= stepAt), 60000, "step paint")).t - stepAt;
        }
        await new Promise((ok) => setTimeout(ok, Math.max(0, first.t + pressAfter - performance.now())));
        await until(() => !el.hidden, 30000, "lossless button");
        const press = performance.now();
        el.click();
        out.press = press;
        if (cell === "XJ") {
          await new Promise((ok) => setTimeout(ok, jumpAfter));
          const jumpAt = performance.now();
          slide(last);
          out.jumpMs = (await until((e) => e.find((v) => v.type === "shown" && v.i === last && v.t >= jumpAt), 60000, "jump paint")).t - jumpAt;
        } else {
          out.xMs = (await until((e) => e.find((v) => v.type === "shown" && v.i === slice && v.exact === true && v.t >= press), 60000, "exact paint")).t - press;
        }
        return out;
      } catch (e) {
        return { error: e.message };
      }
    }, { cell, pressAfter: PRESS_AFTER_MS, jumpAfter: JUMP_AFTER_MS, last: N - 1, steps: STEPS });
    if (r.error) throw new Error(r.error);
    const { press, origin, ...readings } = r;
    Object.assign(row, readings);
    if (cell === "X") {
      const pressWall = origin + press;
      for (const t0 = Date.now(); ; ) {
        await new Promise((ok) => setTimeout(ok, 500));
        const last = await lastFull(() => tally, ctrl);
        if (last !== null && Date.now() - last > QUIET_MS) { row.refillMs = Math.round(last - pressWall); break; }
        if (Date.now() - t0 > REFILL_CAP_MS) { row.refillCapped = true; break; }
      }
      row.fillDone = await page.evaluate(() => { const p = globalThis.__events.filter((v) => v.type === "progress"); return p.at(-1) ? p.at(-1).have === p.at(-1).total : null; });
    }
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    await browser.contexts()[0]?.pages()[0]?.goto("about:blank").catch(() => {});
    await new Promise((ok) => setTimeout(ok, 300));
    await browser.close();
  }
  await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
  row.void = /VOID/.test(tally);
  if (cell === "S") return row;
  // Bytes sent for each byte needed: quinn's udp_tx_bytes over every session of the visit, against each distinct frame's bytes.
  row.sessions = [];
  for (const [name, p] of Object.entries(a.procs)) for (const s of await sessionsOf(p.log, from[name])) {
    const { written, twiceIdx, ahead, ...kept } = s;
    row.sessions.push({ name, ...kept });
  }
  row.sentBytes = row.sessions.reduce((n, s) => n + (s.udp_tx_bytes ?? 0), 0);
  row.neededBytes = row.sessions.reduce((n, s) => n + s.bytes - s.twiceBytes, 0);
  row.sentPerNeeded = row.neededBytes ? +(row.sentBytes / row.neededBytes).toFixed(4) : null;
  return row;
}

for (let k = FIRST; k < FIRST + RUNS; k++) {
  for (const form of FORMS_ASKED) for (const cell of CELLS) {
    for (const label of order(["REL", "OD"], k)) {
      const row = { round: k, t: new Date().toISOString(), ...(await visit(label, form, cell)) };
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      process.stderr.write(`${k} ${form} ${cell} ${label}: first ${row.firstShown ?? "-"} step ${row.stepMs?.toFixed(0) ?? "-"} x ${row.xMs?.toFixed(0) ?? "-"} j ${row.jumpMs?.toFixed(0) ?? "-"} per ${row.sentPerNeeded ?? "-"} ${row.void ? "VOID " : ""}${row.error ?? ""}\n`);
    }
  }
}
stopAll();
process.exit(0);
