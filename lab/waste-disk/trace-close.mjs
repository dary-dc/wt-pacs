// What the server's disk side does for one reading session, counted by strace, never timed: docs/queue/WASTE-DISK/page.md
// on claude/work-ledger. The product's downloader asks, as scripts/perf_counts.mjs drives it, over the WebSocket, which
// feeds the same planner and readers as QUIC.
//   node lab/waste-disk/count.mjs --rounds 3 --out lab/waste-disk/rows.jsonl [--pilot]
//   needs target/release/{series-server,pack-series} built with --features series-server/lab-levers, strace, and the
//   TS bundles (client/transport/ts/build.sh)
import { execFileSync, spawn } from "node:child_process";
import { appendFileSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { order } from "../order.mjs";

const ROOT = path.resolve(import.meta.dirname, "../..");
const BIN = path.join(process.env.CARGO_TARGET_DIR ?? path.join(ROOT, "target"), "release");
const arg = (name, fallback) => {
  const i = process.argv.indexOf(name);
  return i < 0 ? fallback : process.argv[i + 1];
};
const ROUNDS = Number(arg("--rounds", 3));
const OUT = arg("--out", null);
const PILOT = process.argv.includes("--pilot");
// How long after a close its reads still count as the session's; `--only fixture/cache/gesture` runs that cell alone.
const SETTLE_MS = Number(arg("--settle-ms", 400));
const ONLY = arg("--only", null);
const T = mkdtempSync(path.join(tmpdir(), "waste-disk-"));
let server = null;
// The group, not strace alone: a tracer killed leaves its tracee serving.
const stopServer = () => { if (server) { try { process.kill(-server.pid, "SIGKILL"); } catch {} server = null; } };
process.on("exit", () => { stopServer(); if (!process.env.KEEP) rmSync(T, { recursive: true, force: true }); else console.error(T); });

// Two frame sizes either side of the fill window's 4 MiB over 25 frames: CT-like and two-frames-past-2-MiB.
const FIXTURES = PILOT ? [{ name: "p40k", frames: 12, bytes: 40_000 }] : [
  { name: "s164k", frames: 200, bytes: 164_000 },
  { name: "s2500k", frames: 24, bytes: 2_500_000 },
];
const STUDY = "AAAA";
const SERIES = Object.fromEntries(FIXTURES.map((f, i) => [f.name, `S${i}S${i}`]));

/** The ingest's metadata shape (ingest/coded-frames/ingest.py `metadata`): display keys, then a digest a frame, indent 1. */
function metadataJson(n) {
  const digests = Array.from({ length: n }, (_, i) => (0x9e3779b97f4a7c15n * BigInt(i + 1) % (1n << 64n)).toString(16).padStart(16, "0"));
  const display = { rows: 2457, columns: 1890, bitsStored: 12, photometric: "MONOCHROME2", windowCenter: 2048, windowWidth: 4096,
    pixelSpacing: [0.1, 0.1], modality: "MG", seriesDescription: "synthetic" };
  return JSON.stringify({ frameCount: n, ...display, min: 0, max: 4095, codec: "htj2k",
    digests: { algorithm: "xxh3-64", frames: digests }, sourceFingerprint: "0123456789abcdef" }, null, 1) + "\n";
}

mkdirSync(`${T}/root/${STUDY}`, { recursive: true });
const layout = {};
for (const f of FIXTURES) {
  const dir = `${T}/${f.name}`;
  mkdirSync(`${dir}/frames`, { recursive: true });
  for (let i = 0; i < f.frames; i++) writeFileSync(`${dir}/frames/${String(i).padStart(3, "0")}.htj2k`, Buffer.alloc(f.bytes, i & 0xff));
  writeFileSync(`${dir}/metadata.json`, metadataJson(f.frames));
  const sbnd = `${T}/root/${STUDY}/${SERIES[f.name]}.sbnd`;
  execFileSync(`${BIN}/pack-series`, ["--metadata", `${dir}/metadata.json`, "--frames", `${dir}/frames`, "--output", sbnd], { stdio: "ignore" });
  const b = readFileSync(sbnd);
  const metaLen = b.readUInt32LE(8), n = b.readUInt32LE(12);
  const spans = Array.from({ length: n }, (_, i) => [Number(b.readBigUInt64LE(16 + 12 * i)), b.readUInt32LE(16 + 12 * i + 8)]);
  layout[f.name] = { sbnd, n, metaLen, indexEnd: 16 + 12 * n, dataBase: 16 + 12 * n + metaLen, fileLen: b.length, spans };
  rmSync(`${dir}/frames`, { recursive: true });
}
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", `${T}/key.pem`,
  "-out", `${T}/cert.pem`, "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=IP:127.0.0.1"], { stdio: "ignore" });

const TRACED = "write,writev,sendto,sendmsg,recvfrom,recvmsg,epoll_wait,openat,close,fstat,newfstatat,statx,read,pread64,preadv,preadv2,fadvise64,io_uring_setup,io_uring_enter,io_uring_register,clone,clone3,mmap,munmap,mremap,brk,madvise";

/** `warm`: the product's `--root` serving, the page cache as it is. `miss`: one series, every read forced to the pool. */
async function startServer(cache, fixture, tag) {
  const port = 20000 + ((Math.random() * 25000) | 0);
  const serve = cache === "warm" ? ["--root", `${T}/root`] : ["--series", layout[fixture].sbnd, "--force-pool-reads"];
  mkdirSync(`${T}/trace/${tag}`, { recursive: true });
  const log = [];
  server = spawn("strace", ["-ff", "-ttt", "-qq", "-yy", "-s", "0", "-e", `trace=${TRACED}`, "-o", `${T}/trace/${tag}/t`,
    `${BIN}/series-server`, "--port", String(port), "--bind", "127.0.0.1", ...serve, "--cert-pem", `${T}/cert.pem`,
    "--key-pem", `${T}/key.pem`, "--websocket"], { stdio: ["ignore", "pipe", "pipe"], detached: true, env: { ...process.env, RUST_LOG: "info", NO_COLOR: "1" } });
  server.stderr.on("data", (d) => log.push(String(d)));
  await new Promise((resolve, reject) => {
    let out = "";
    server.stdout.on("data", (d) => { out += d; log.push(String(d)); if (/^transport=/m.test(out)) resolve(); });
    server.once("exit", (c) => reject(new Error(`the server exited ${c}: ${out}`)));
  });
  return { port, log, dir: `${T}/trace/${tag}` };
}

/** Every traced call of the server in [t0, t1], unfinished calls joined to their resumption. */
function calls(dir, t0, t1) {
  const out = [];
  for (const file of readdirSync(dir)) {
    let pending = null;
    for (const line of readFileSync(`${dir}/${file}`, "utf8").split("\n")) {
      const m = /^(\d+\.\d+) (.*)$/.exec(line);
      if (!m) continue;
      const t = Number(m[1]);
      let text = m[2];
      if (text.endsWith("<unfinished ...>")) { pending = { t, text: text.slice(0, -"<unfinished ...>".length) }; continue; }
      const resumed = /^<\.\.\. \w+ resumed>(.*)$/.exec(text);
      if (resumed && pending) { text = pending.text + resumed[1]; pending = null; }
      if (t >= t0 && t <= t1) out.push([t, text]);
    }
  }
  return out;
}

/** The counts the page's table names, for one session. */
function tally(timed, fx, sent, tClose) {
  const lines = timed.map(([, l]) => l);
  const L = layout[fx];
  const onBundle = (l) => l.includes(`<${L.sbnd}>`) || l.includes(`"${L.sbnd}"`);
  const reads = [], advised = [], late = [];
  const c = { bundle_calls: 0, open_probe: 0, nowait_probes: 0, nowait_eagain: 0, blocking_reads: 0, bytes_read: 0, prefix_bytes_read: 0,
    fadvise_calls: 0, opens: 0, uring_enter: 0, uring_setup: 0, clones: 0, mmap: 0, munmap: 0, brk: 0, madvise: 0, mremap: 0 };
  for (const [t, l] of timed) {
    const name = /^(\w+)\(/.exec(l)?.[1];
    if (!name) continue;
    if (name === "io_uring_enter") c.uring_enter++;
    if (name === "io_uring_setup") c.uring_setup++;
    if (name === "clone" || name === "clone3") c.clones++;
    if (name in c) c[name]++;
    if (!onBundle(l)) continue;
    c.bundle_calls++;
    if (name === "openat") c.opens++;
    const ret = /\) = (-?\d+)/.exec(l)?.[1];
    if (name === "preadv2" || name === "pread64") {
      const off = Number(/, (\d+)(, RWF_NOWAIT)?\) = /.exec(l)?.[1]);
      if (name === "preadv2") c.nowait_probes++; else c.blocking_reads++;
      if (/EAGAIN/.test(l)) { c.nowait_eagain++; continue; }
      const n = Number(ret);
      // FrameStore::open's RWF_NOWAIT probe: one byte at the first frame.
      if (name === "preadv2" && off === L.dataBase && n === 1) { c.open_probe++; continue; }
      if (n > 0) {
        if (t > tClose && off >= L.dataBase) late.push([off, off + n]);
        if (off < L.dataBase) c.prefix_bytes_read += Math.min(n, L.dataBase - off);
        c.bytes_read += n;
        reads.push([off, off + n]);
      }
    }
    if (name === "fadvise64") {
      c.fadvise_calls++;
      const [, off, len] = /fadvise64\([^,]+, (\d+), (\d+),/.exec(l) ?? [];
      advised.push([Number(off), Number(off) + Number(len)]);
    }
  }
  const sentSpans = sent.map((i) => L.spans[i]).map(([o, n]) => [o, o + n]);
  const sentSet = new Set(sent);
  // A frame read is one whose bytes a read covered at all; read and never sent: that, not on the wire.
  const readFrames = L.spans.map(([o, n], i) => (reads.some(([a, b]) => a < o + n && b > o) ? i : -1)).filter((i) => i >= 0);
  c.frames_read_after_close = L.spans.filter(([o, n]) => late.some(([a, b]) => a < o + n && b > o)).length;
  c.frames_sent = sent.length;
  c.frames_sent_distinct = sentSet.size;
  c.frame_bytes_sent = sentSpans.reduce((s, [a, b]) => s + b - a, 0);
  c.frame_bytes_read = c.bytes_read - c.prefix_bytes_read;
  c.frames_read_never_sent = readFrames.filter((i) => !sentSet.has(i)).length;
  const inFile = (r) => [Math.max(r[0], L.dataBase), Math.min(r[1], L.fileLen)];
  c.advised_bytes = measure(advised.map(inFile));
  c.advised_never_sent = measure(subtract(advised.map(inFile), sentSpans));
  return c;
}

function union(rs) {
  const s = rs.filter(([a, b]) => b > a).sort((x, y) => x[0] - y[0]);
  const out = [];
  for (const r of s) if (out.length && r[0] <= out.at(-1)[1]) out.at(-1)[1] = Math.max(out.at(-1)[1], r[1]); else out.push([...r]);
  return out;
}
const measure = (rs) => union(rs).reduce((s, [a, b]) => s + b - a, 0);
function subtract(rs, cut) {
  let out = union(rs);
  for (const [c0, c1] of union(cut)) out = out.flatMap(([a, b]) => [[a, Math.min(b, c0)], [Math.max(a, c1), b]].filter(([x, y]) => y > x));
  return out;
}

// The client's side: the product's downloader, as scripts/perf_counts.mjs drives it.
process.env.NODE_TLS_REJECT_UNAUTHORIZED = "0";
globalThis.onmessage ??= null;
globalThis.addEventListener ??= () => {};
let arrivals = [];
// The wire: frames and bytes the server put on the WebSocket, whether or not the downloader kept them.
const wire = { messages: 0, bytes: 0 };
globalThis.WebSocket = class extends WebSocket {
  constructor(url) {
    super(url);
    this.addEventListener("message", (e) => {
      if (typeof e.data === "string") return;
      wire.messages++;
      wire.bytes += e.data.byteLength;
    });
  }
};
// The page's consumer acks each frame as it takes it (client/transport/consumer.js `#deliver`).
globalThis.postMessage = (m) => {
  if (m.kind !== "frame") return;
  arrivals.push(m.index);
  queueMicrotask(() => onmessage({ data: { kind: "ack", index: m.index } }));
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (cond, ms = 20000) => {
  const end = Date.now() + ms;
  while (!cond()) { if (Date.now() > end) throw new Error("timed out"); await sleep(2); }
};

/** The gestures: what a reader does, as the messages the viewer sends its downloader. */
const GESTURES = {
  // The link, then the first picture, then away.
  open: async (n, send) => { send({ kind: "want", indices: [0] }); await until(() => arrivals.includes(0)); },
  // The whole series in order: the fill the viewer starts on open.
  fill: async (n, send) => { send({ kind: "want", indices: [...Array(n).keys()] }); await until(() => new Set(arrivals).size === n); },
  // A scroll on demand: one frame asked as the one before it is shown.
  scroll: async (n, send) => {
    for (let i = 0; i < n; i++) { send({ kind: "ask", index: i }); await until(() => arrivals.includes(i)); }
  },
  // A fill, then a jump to three quarters in: the want restarts there, less what the page already holds.
  jump: async (n, send) => {
    send({ kind: "want", indices: [...Array(n).keys()] });
    await until(() => new Set(arrivals).size >= Math.ceil(n / 4));
    const to = Math.floor((3 * n) / 4);
    const have = new Set(arrivals);
    const rest = [...Array(n).keys()].filter((i) => i >= to).concat([...Array(to).keys()]).filter((i) => !have.has(i));
    send({ kind: "want", indices: rest });
    await until(() => new Set(arrivals).size === n);
  },
  // A fill stopped a quarter in: the reader leaves.
  stop: async (n, send) => {
    send({ kind: "want", indices: [...Array(n).keys()] });
    await until(() => new Set(arrivals).size >= Math.ceil(n / 4));
  },
};

let sessionNo = 0;
async function session(srv, fx, gesture) {
  const n = layout[fx].n;
  arrivals = [];
  Object.assign(wire, { messages: 0, bytes: 0 });
  const t0 = Date.now() / 1000;
  await import(`${pathToFileURL(path.join(ROOT, "client/transport/downloader.js"))}?s${sessionNo++}`);
  const transport = pathToFileURL(path.join(ROOT, "client/transport/ts/dist/ws-session.js")).href;
  const send = (data) => onmessage({ data });
  await send({ kind: "start", config: { decode: false, survival: false, frameCount: n, transport } });
  const url = srv.root ? `https://127.0.0.1:${srv.port}/${STUDY}/${SERIES[fx]}` : `https://127.0.0.1:${srv.port}/`;
  await send({ kind: "dial", url, certHash: "" });
  await GESTURES[gesture](n, send);
  const tClose = Date.now() / 1000;
  await send({ kind: "close" });
  const tAfter = Date.now() / 1000;
  console.error(JSON.stringify({ trace_dir: srv.dir, t_close: tClose, t_close_returned: tAfter }));
  // A read the session started may land after it closed; it is the session's.
  await sleep(SETTLE_MS);
  const t1 = Date.now() / 1000;
  await sleep(100);
  return { ...tally(calls(srv.dir, t0, t1), fx, [...arrivals], tClose),
    // A frame is split over several messages (64 KiB each, docs/WIRE.md), so frames are counted by bytes: 8 B of head each.
    wire_messages: wire.messages, wire_bytes: wire.bytes, wire_frames: wire.bytes / (layout[fx].spans[0][1] + 8) };
}

const CACHES = ["warm", "miss"];
const UNITS = FIXTURES.flatMap((f) => CACHES.map((c) => `${f.name}/${c}`));
const GESTURE_NAMES = Object.keys(GESTURES);
for (let round = 0; round < ROUNDS; round++) {
  let prev = null;
  for (const unit of order(UNITS, round)) {
    const [fx, cache] = unit.split("/");
    if (ONLY && !ONLY.startsWith(`${unit}/`)) continue;
    const tag = `r${round}-${fx}-${cache}`;
    const srv = { ...(await startServer(cache, fx, tag)), root: cache === "warm" };
    // The server's own banner and per-session telemetry line.
    const banner = srv.log.join("").match(/read_fast_path=\S+/)?.[0] ?? null;
    for (const gesture of order(GESTURE_NAMES, round + UNITS.indexOf(unit))) {
      if (ONLY && ONLY !== `${unit}/${gesture}`) continue;
      const logFrom = srv.log.length;
      const counts = await session(srv, fx, gesture);
      const telemetry = srv.log.slice(logFrom).join("").replace(/\x1b\[[0-9;]*m/g, "").match(/session reads.*$/m)?.[0]?.slice(0, 400) ?? null;
      const row = { pilot: PILOT || undefined, settle_ms: SETTLE_MS, round, unit, prev, fixture: fx, cache, gesture, frames: layout[fx].n,
        frame_bytes: FIXTURES.find((f) => f.name === fx).bytes, metadata_bytes: layout[fx].metaLen, index_bytes: layout[fx].indexEnd,
        banner, telemetry, ...counts };
      console.log(JSON.stringify(row));
      if (OUT) appendFileSync(OUT, JSON.stringify(row) + "\n");
      prev = `${unit}/${gesture}`;
    }
    stopServer();
    await sleep(300);
  }
}
process.exit(0);
