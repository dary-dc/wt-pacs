// The CI cell: each round every arm once in lab/order.mjs's order, one visit each, the link set before and cleared
// after. Runs as root in the client's namespace. lab/policer-bundles/rule.md
//
//   TREE=... BIN=... SERIES=... CERT=... KEY=... HASH=... ROUNDS=8 OUT=rows.jsonl NODE_PATH=$(npm root -g) node run.mjs
import { execFileSync, spawn } from "node:child_process";
import { appendFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

const env = process.env;
const TREE = env.TREE, HERE = path.join(TREE, "lab/policer-bundles");
const ROUNDS = Number(env.ROUNDS || 8), FIRST = Number(env.FIRST || 0), OUT = env.OUT || "rows.jsonl";
const CAP_MS = Number(env.CAP_MS || 150000);
const SRV = env.SRV_IP || "10.77.0.1", PAGE = "http://127.0.0.1:8000";
const LOCAL = env.LOCAL === "1";  // a smoke run on loopback: no namespaces, no link
const { order } = await import(path.join(TREE, "lab/order.mjs"));
const { chromium } = createRequire(import.meta.url)("playwright");

const SERVERS = {
  Wb: ["--congestion", "bbr"], Wbo: ["--congestion", "bbr", "--segmentation-offload", "false"],
  Wr: ["--congestion", "cubic-restart"], Wro: ["--congestion", "cubic-restart", "--segmentation-offload", "false"],
  H: null, HH: null,
};
// [link, server]; HH (H again on HOST) is the A/A arm. UNITS="WIRE/Wb,HOST/Wr" runs those alone.
const UNITS = env.UNITS ? env.UNITS.split(",").map((u) => u.split("/"))
  : ["HOST", "BUNDLE", "WIRE"].flatMap((l) => ["Wb", "Wbo", "Wr", "Wro", "H"].map((s) => [l, s])).concat([["HOST", "HH"]]);

const inSrv = (cmd, args) => (LOCAL ? [cmd, args] : ["ip", ["netns", "exec", "srv", cmd, ...args]]);
const link = (...args) => (LOCAL ? "" : execFileSync(path.join(HERE, "link.sh"), args, { encoding: "utf8" }));
const kids = [];
const start = (cmd, args, extra = {}) => {
  const c = spawn(...inSrv(cmd, args), { stdio: ["ignore", "pipe", "pipe"], detached: true, ...extra });
  kids.push(c);
  return c;
};
process.on("exit", () => { for (const c of kids) try { process.kill(-c.pid, "SIGKILL"); } catch {} });
const ready = (c, re) => new Promise((ok, no) => {
  let out = "";
  const read = (d) => { out += d; if (re.test(out)) ok(out); };
  c.stdout.on("data", read);
  c.stderr.on("data", read);
  c.once("exit", (code) => no(new Error(`exited ${code}: ${out}`)));
});
const stop = (c) => new Promise((done) => (c.exitCode != null ? done() : (c.once("exit", done), process.kill(-c.pid, "SIGTERM"))));

/** The policer's decisions (`hits`), sent and dropped packets, and every qdisc's drops, from `tc -s -j`. */
function counters() {
  if (LOCAL) return null;
  const [qdiscs, ...police] = link("counters").split("\n");
  const out = JSON.parse(qdiscs).map((q) => ({ kind: q.kind, handle: q.handle, sent: q.packets, bytes: q.bytes, drops: q.drops, overlimits: q.overlimits }));
  const m = police.join("\n").match(/Sent (\d+) bytes (\d+) pkt \(dropped (\d+), overlimits (\d+)/);
  const hits = police.join("\n").match(/rule hit (\d+)/);
  if (m) out.push({ kind: "police", handle: "ffff:", hits: Number(hits?.[1]), sent: Number(m[2]), bytes: Number(m[1]), drops: Number(m[3]), overlimits: Number(m[4]) });
  return out;
}
const delta = (a, b) => b && b.map((q) => {
  const p = a.find((x) => x.handle === q.handle && x.kind === q.kind) ?? { hits: 0, sent: 0, bytes: 0, drops: 0, overlimits: 0 };
  return { kind: q.kind, handle: q.handle, ...(q.hits != null && { hits: q.hits - p.hits }), sent: q.sent - p.sent, bytes: q.bytes - p.bytes, drops: q.drops - p.drops, overlimits: q.overlimits - p.overlimits };
});

const page = spawn("python3", ["-I", "-m", "http.server", "8000", "--bind", "127.0.0.1", "--directory", TREE], { stdio: ["ignore", "pipe", "pipe"], detached: true });
kids.push(page);
await new Promise((ok) => setTimeout(ok, 1000));

async function visit([lk, arm], visitId) {
  const row = { link: lk, arm };
  link("set", lk);
  let server = null;
  try {
    const before = counters();
    const w = SERVERS[arm];
    if (w) {
      server = start(env.BIN, ["--port", "4433", "--series", env.SERIES, "--cert-pem", env.CERT, "--key-pem", env.KEY,
        "--allow-origin", PAGE, ...w], { env: { ...process.env, RUST_LOG: "series_server::transport::link=debug" } });
      let log = "";
      server.stdout.on("data", (d) => (log += d));
      server.stderr.on("data", (d) => (log += d));
      row.serverLog = () => log;
      await ready(server, /transport=/);
    }
    const url = w ? `https://${SRV}:4433/` : `https://${SRV}:4434/f0.bin`;
    const browser = await chromium.launch();
    try {
      const ctx = await browser.newContext({ ignoreHTTPSErrors: true });
      const p = await ctx.newPage();
      const q = new URLSearchParams({ arm: w ? "W" : "H", url, hash: env.HASH, visit: String(visitId) });
      await p.goto(`${PAGE}/lab/policer-bundles/page.html?${q}`);
      const r = await p.waitForFunction(() => globalThis.__row?.done && globalThis.__row, null, { timeout: CAP_MS, polling: 20 })
        .then((h) => h.jsonValue(), () => ({ error: `no last byte in ${CAP_MS} ms`, capped: true }));
      Object.assign(row, r);
    } finally {
      await browser.close();
    }
    if (server) await stop(server);
    row.qdisc = delta(before, counters());
  } finally {
    if (server) await stop(server);
    link("clear");
  }
  if (row.serverLog) {
    row.sessionPath = row.serverLog().replace(/\x1b\[[0-9;]*m/g, "").split("\n").filter((l) => /session path/.test(l))
      .map((l) => Object.fromEntries([...l.matchAll(/\b([a-z_]+)=(\d+)\b/g)].map(([, k, v]) => [k, Number(v)])));
    delete row.serverLog;
  }
  delete row.done;
  return row;
}

for (let k = FIRST; k < FIRST + ROUNDS; k++) {
  let prev = null;
  for (const [i, unit] of order(UNITS, k).entries()) {
    const row = { round: k, prev, t: new Date().toISOString(), ...(await visit(unit, k * 100 + i)) };
    appendFileSync(OUT, JSON.stringify(row) + "\n");
    process.stderr.write(`${k} ${row.link} ${row.arm}: ${row.totalMs?.toFixed?.(0)} ms ${row.bytes ?? ""} ${row.error ?? ""}\n`);
    prev = `${row.link}/${row.arm}`;
  }
}
process.exit(0);
