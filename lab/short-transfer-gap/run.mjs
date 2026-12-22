// One short transfer, W (our WebTransport, one fill of the series) against S (nginx HTTP/3, one GET of the same frames
// as an MP4), every arm every round in lab/order.mjs's order, each check a fresh context on S's page. One JSON row a check.
// docs/transport/evidence/short-transfers-against-http3.md.
//
//   node run.mjs <rounds> <rows.jsonl> <series.sbnd> <series.mp4>     ARMS='[{"arm":"W","port":5533},{"arm":"S","port":5534}]'
//   S0 loads its page from COLD_PAGE_PORT, another origin; NETLOG=<file> writes Chromium's net log (the traced pass only).
import { appendFileSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { order } from "../order.mjs";

const { chromium } = (await import("node:module")).createRequire(import.meta.url)("playwright");
const [rounds, out, sbnd, mp4] = [Number(process.argv[2]), process.argv[3], process.argv[4], process.argv[5]];
const ARMS = JSON.parse(process.env.ARMS);
const SPORT = ARMS.find((a) => a.arm === "S").port;
const PAGE = `https://127.0.0.1:${SPORT}/h3/`;
const COLD_PAGE = `https://127.0.0.1:${process.env.COLD_PAGE_PORT}/h3/`;
const MP4_URL = `data/${mp4.split("/").pop().replace(/\.mp4$/, "")}/${mp4.split("/").pop()}`;
const sha = (b) => createHash("sha256").update(b).digest("hex");

/** Each frame's SHA-256 in an SBND bundle: docs/FIXTURES.md §SBND series bundle. */
function frames(path) {
  const b = readFileSync(path);
  const count = b.readUInt32LE(12);
  return Array.from({ length: count }, (_, i) => {
    const at = 16 + 12 * i;
    const off = Number(b.readBigUInt64LE(at));
    return sha(b.subarray(off, off + b.readUInt32LE(at + 8)));
  });
}

/** The end offset of each `mdat` payload: the element writer puts one frame in each fragment's. */
function mdatEnds(b) {
  const ends = [];
  for (let at = 0; at + 8 <= b.length; at += b.readUInt32BE(at)) if (b.toString("latin1", at + 4, at + 8) === "mdat") ends.push(at + b.readUInt32BE(at));
  return ends;
}

const want = frames(sbnd);
const mp4Bytes = readFileSync(mp4);
const ends = mdatEnds(mp4Bytes);
if (ends.length !== want.length) throw new Error(`${ends.length} mdat against ${want.length} frames`);

const browser = await chromium.launch({
  args: [`--origin-to-force-quic-on=127.0.0.1:${SPORT}`, `--ignore-certificate-errors-spki-list=${process.env.SPKI}`,
    ...(process.env.NETLOG ? [`--log-net-log=${process.env.NETLOG}`] : [])],
});

async function check(arm) {
  const context = await browser.newContext();
  try {
    const page = await context.newPage();
    await page.goto(arm.arm === "S0" ? COLD_PAGE : PAGE);
    await page.waitForFunction(() => globalThis.__ready, null, { timeout: 30_000 });
    if (arm.arm === "S") {
      const r = await page.evaluate(([u, e]) => sGet(u, e), [MP4_URL, ends]);
      const ok = r.sha256 === sha(mp4Bytes) && r.stamps.length === ends.length;
      return { frame0: r.stamps[0] - r.ask, last: r.stamps.at(-1) - r.ask, bytes: r.bytes, protocol: r.protocol, void: ok ? null : "bytes differ" };
    }
    if (arm.arm === "S0") {
      const r = await page.evaluate(([u, e]) => s0Get(u, e), [new URL(MP4_URL, PAGE).href, ends]);
      const ok = r.sha256 === sha(mp4Bytes) && r.stamps.length === ends.length;
      return { handshakeMs: r.ready - r.ask, frame0: r.stamps[0] - r.ready, last: r.stamps.at(-1) - r.ready, bytes: r.bytes, protocol: r.protocol,
        void: !ok ? "bytes differ" : r.connectMs > 0 ? null : "not a fresh connection" };
    }
    const dial = await page.evaluate(([u]) => wOpen(u), [`https://127.0.0.1:${arm.port}/`]);
    const r = await page.evaluate(([n]) => wFill(0, n, 60_000), [want.length - 1]);
    const bad = r.frames.findIndex((f, i) => f.sha256 !== want[i]);
    const last = Math.max(...r.frames.map((f) => f.at ?? Infinity));
    return { dialMs: dial.dialMs, frame0: r.frames[0].at - r.ask, last: last - r.ask, void: bad < 0 ? null : `frame ${bad} ${r.errors[0] ?? "differs"}` };
  } catch (e) {
    return { void: String(e.message ?? e).slice(0, 200) };
  } finally {
    await context.close();
  }
}

for (let round = 0; round < rounds; round++) {
  let prev = null;
  for (const [pos, arm] of order(ARMS, round).entries()) {
    const row = { round, pos, arm: arm.arm, prev, utc: new Date().toISOString(), ...(await check(arm)) };
    appendFileSync(out, JSON.stringify(row) + "\n");
    console.log(JSON.stringify(row));
    prev = arm.arm;
  }
}
await browser.close();
