// node lab/plan-parity/wire.mjs [--probe PATH] [--out PATH] [--expect PATH]: one want sequence through each downloader's records.
// docs/native/evidence/plan-parity.md §3
import { spawn } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";
import { createInterface } from "node:readline";

const here = (p) => new URL(p, import.meta.url).pathname;
const arg = (name, fallback) => {
  const at = process.argv.indexOf(name);
  return at < 0 ? fallback : process.argv[at + 1];
};
const DEPTH = 4;
const around = (c, count, n = 60) => {
  const out = [c];
  for (let d = 1; out.length < count; d++) for (const i of [c + d, c - d]) if (i >= 0 && i < n && out.length < count) out.push(i);
  return out;
};
const span = (a, b) => Array.from({ length: b - a + 1 }, (_, k) => a + k);
const CASES = [
  { name: "an ascending want", steps: [{ want: span(0, 15) }, { serve: 16 }] },
  { name: "a nearest-first want", steps: [{ want: around(45, 16) }, { serve: 16 }] },
  { name: "a jump during a fill", steps: [{ want: span(0, 15) }, { serve: 4 }, { want: around(20, 16) }, { serve: 32 }] },
  { name: "an ascending want after a nearest-first one", steps: [{ want: around(10, 16) }, { serve: 2 }, { want: span(12, 27) }, { serve: 32 }] },
  { name: "a want with holes", steps: [{ want: [1, 3, 5, 7, 9, 11, 13, 15] }, { serve: 8 }] },
  { name: "a short ascending want", steps: [{ want: [0, 1, 2] }, { serve: 3 }] },
  { name: "an ascending head, then a gap", steps: [{ want: [...span(0, 7), ...span(20, 23)] }, { serve: 12 }] },
  { name: "a descending want", steps: [{ want: [59, 58, 57, 56, 55, 54] }, { serve: 6 }] },
];

/** The server as both downloaders assume it: asks and fill frames sent in the order asked, and any ask ends a running fill. */
class Server {
  queue = [];
  wire = [];
  delivered = [];
  ask(i, deliver) {
    this.queue = this.queue.filter((q) => !q.fill);
    this.wire.push(["ask", i]);
    this.queue.push({ i, deliver });
  }
  fill(from, to, deliver) {
    this.wire.push(["fill", from, to]);
    for (let i = from; i <= to; i++) this.queue.push({ i, fill: true, deliver });
  }
  async serve(k, after) {
    for (; k > 0 && this.queue.length; k--) {
      const { i, deliver } = this.queue.shift();
      this.delivered.push(i);
      await deliver(i);
      await after();
    }
  }
}

const settle = () => new Promise((r) => setTimeout(r, 0));

/** The release's downloader in this process, as its own tests run it, over a stand-in transport the server answers. */
async function browser(c, k) {
  const server = new Server();
  globalThis.onmessage ??= null;
  globalThis.navigator ??= { hardwareConcurrency: 4 };
  globalThis.addEventListener ??= () => {};
  globalThis.postMessage = () => {};
  globalThis.planParityTransport = {
    connect: async () => ({
      requestFrame: (i) => new Promise((resolve) => server.ask(i, () => resolve({ frameIndex: i, bytes: new Uint8Array(4), timing: {} }))),
      fillFrames: (from, to, onFrame) => server.fill(from, to, (i) => onFrame({ frameIndex: i, bytes: new Uint8Array(4), timing: {} })),
      stats: () => ({ closed: null, lastByteAt: performance.now() }),
      endStream: async () => {},
      releaseWireBuffer() {},
      close() {},
    }),
  };
  const transport = `data:text/javascript,export const TransportSession = globalThis.planParityTransport; // ${k}`;
  await import(`../../client/transport/downloader.js?case=${k}`);
  const send = (data) => globalThis.onmessage({ data });
  await send({ kind: "start", config: { transport, survival: false, decode: false, decoders: 0, askDepth: DEPTH } });
  await send({ kind: "dial", url: "https://x.invalid/", certHash: "ab" });
  for (const s of c.steps) {
    if (s.want) await send({ kind: "want", indices: s.want });
    else await server.serve(s.serve, settle);
    await settle();
  }
  return { wire: server.wire, delivered: server.delivered };
}

/** The Rust client's records, `plan-probe --asking`, drained after each want and each arrival as `download` does. */
async function rust(c, probe) {
  const server = new Server();
  const proc = spawn(probe, ["--asking", String(DEPTH)], { stdio: ["pipe", "pipe", "inherit"] });
  const lines = createInterface({ input: proc.stdout })[Symbol.asyncIterator]();
  const send = async (m) => (proc.stdin.write(JSON.stringify(m) + "\n"), JSON.parse((await lines.next()).value));
  const drain = async () => {
    for (let w; (w = (await send({ next: true })).wire); ) {
      if (w[0] === "ask") server.ask(w[1], (i) => send({ arrived: i }));
      else server.fill(w[1], w[2], (i) => send({ arrived: i }));
    }
  };
  for (const s of c.steps) {
    if (s.want) await send({ want: s.want });
    else await server.serve(s.serve, drain);
    await drain();
  }
  proc.stdin.end();
  return { wire: server.wire, delivered: server.delivered };
}

const probe = arg("--probe", here("../../target/debug/plan-probe"));
const rows = [];
for (const [k, c] of CASES.entries()) {
  const b = await browser(c, k);
  const r = await rust(c, probe);
  const same = (x, y) => JSON.stringify(x) === JSON.stringify(y);
  rows.push({ name: c.name, steps: c.steps, browser: b, rust: r });
  console.log(`${c.name}: wire ${same(b.wire, r.wire) ? "same" : `browser ${JSON.stringify(b.wire)} rust ${JSON.stringify(r.wire)}`}; delivered ${same(b.delivered, r.delivered) ? "same" : `browser ${b.delivered} rust ${r.delivered}`}`);
}
const out = arg("--out");
if (out) writeFileSync(out, JSON.stringify(rows, null, 1) + "\n");
const expect = arg("--expect");
if (expect) {
  const was = JSON.parse(readFileSync(expect, "utf8"));
  const moved = rows.filter((r, k) => JSON.stringify(r) !== JSON.stringify(was[k])).map((r) => r.name);
  if (moved.length) {
    console.error(`FAIL the downloaders' wire moved from ${expect}: ${moved.join("; ")}`);
    process.exit(1);
  }
  console.log(`every case's wire as in ${expect}`);
}
process.exit(0);
