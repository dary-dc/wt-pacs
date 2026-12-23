/** The run's metrics and checks, as functions of a visit's record. docs/transport/evidence/exact-frames-under-loss.md §6, §8 */
import crypto from "node:crypto";

export const FILL = [...Array(16).keys()];
export const JUMP_TO = 40;
export const DIRECTIONS = ["client->server", "server->client"];
/** The frames a visit of each kind waits for, as `page.js` has them. */
export const OWED = { plain: FILL, jump: [...FILL, JUMP_TO], move: [...FILL.slice(0, 5), JUMP_TO], back: [...FILL, JUMP_TO], scroll: [FILL.at(-1)] };

/** Forms, §4: one-way delay in ms, the loss arguments, and the loss each way in percent. */
export const FORMS = Object.fromEntries(
  [["c", [], 0], ["r1", ["--loss", "1"], 1], ["r3", ["--loss", "3"], 3],
    ["b1", ["--loss-model", "ge", "--ge-p", "0.2525", "--ge-r", "25"], 1],
    ["b3", ["--loss-model", "ge", "--ge-p", "0.7732", "--ge-r", "25"], 3]]
    .flatMap(([kind, loss, percent]) => [[20, 40], [75, 150]].map(([delay, rtt]) => [
      kind === "c" ? `c${rtt}` : `${kind}-${rtt}`,
      { delay, loss, percent, bursty: kind.startsWith("b") },
    ])),
);
/** docs/transport/evidence/sent-bytes.md §4: `c150` with a 400 ms queue, and through a kernel qdisc instead of the relay. */
FORMS["c150-q400"] = { ...FORMS.c150, queueMs: 400 };
FORMS["c150-kernel"] = { ...FORMS.c150, kernel: true };
/** docs/transport/evidence/tcp-controllers.md §4: 1 % loss at 50 Mbit/s and 60 ms, `c40` on a 400 ms queue, `c40` policed. */
FORMS["r1-60-50"] = { delay: 30, loss: ["--loss", "1"], percent: 1, bursty: false, rateKbit: 50000 };
FORMS["c40-q400"] = { ...FORMS.c40, queueMs: 400 };
FORMS["c40-police"] = { ...FORMS.c40, queueMs: 10 };

export function relayArgs(form, mutate) {
  const f = FORMS[form];
  const loss = mutate === "ge-r-100" ? f.loss.map((a, k) => (f.loss[k - 1] === "--ge-r" ? "100" : a)) : f.loss;
  const link = ["--rate-kbit", String(f.rateKbit ?? 20000), "--queue-ms", String(f.queueMs ?? 100), "--delay-ms", String(f.delay)];
  return f.kernel ? link : ["--tun", ...link, ...loss, "--self-timing"];
}

/** A 31-bit seed from (form, run, round, arm, kind): no two visits share a loss draw (§8 Order). */
export function seedOf(...key) {
  return crypto.createHash("sha256").update(key.join("|")).digest().readUInt32BE(0) >>> 1;
}

/**
 * §6's metrics in ms from the page's epoch stamps; a visit that timed out takes, for each metric it did not reach, the
 * time at the timeout (§8), J from the ask or, with no ask, the whole limit.
 */
export function metrics({ kind, dial, askAt, backAt, end, timedOut, lastByte }) {
  const t = (i) => lastByte[i] ?? (timedOut ? end : null);
  const lastOf = (frames) => (frames.some((i) => t(i) === null) ? null : Math.max(...frames.map(t)));
  const since = (from, to) => (to === null ? null : to - from);
  const out = { F0: since(dial, t(0)) };
  if (kind === "jump") {
    out.J = since(askAt ?? dial, t(JUMP_TO));
    out.JF = since(dial, lastOf(FILL));
    return out;
  }
  if (kind === "move" || kind === "back") {
    out.J = since(askAt ?? dial, t(JUMP_TO));
    if (kind === "back") out.B = since(backAt ?? askAt ?? dial, lastOf(FILL.slice(5)));
    return out;
  }
  if (kind === "scroll") {
    out.S = since(dial, t(FILL.at(-1)));
    return out;
  }
  out.F = since(dial, t(FILL.at(-1)));
  let done = dial;
  const gaps = [];
  for (const i of FILL) {
    if (lastByte[i] === undefined) break;
    const now = Math.max(done, lastByte[i]);
    if (i > 0) gaps.push(now - done);
    done = now;
  }
  out.gaps = gaps;
  const waits = [...gaps, ...(timedOut && gaps.length < FILL.length - 1 ? [end - done] : [])];
  out.G = waits.length ? Math.max(...waits) : null;
  return out;
}

/** IP and UDP header bytes per datagram; IP and TCP with timestamps per segment. sent-bytes.md §2 */
const UDP_IP = 28;
const TCP_IP = 52;

/**
 * sent-bytes.md §2: the server's IP bytes toward the reader ÷ the envelopes of the frames owed, split into resent,
 * unshown and headers (the rest), with the relay's offered bytes beside it. `ranges[i]` is frame i's [offset, length].
 */
export function sentBytes({ kind, lastByte, server, tcp, relay }, ranges) {
  const owed = kind === "jump" ? [...FILL, JUMP_TO] : FILL;
  const size = (i) => ranges[i][1];
  const needed = owed.reduce((n, i) => n + size(i), 0);
  const quinn = server?.sentBytes != null;
  const ip = quinn ? server.sentBytes + UDP_IP * server.sentPackets : tcp ? tcp.bytesSent + TCP_IP * tcp.segsOut : null;
  const out = { needed, server: ip };
  const s2c = relay?.bytes?.[DIRECTIONS[1]];
  if (s2c) {
    const mean = quinn && server.sentPackets ? ip / server.sentPackets : 1400;
    out.relayOffered = s2c.sent + s2c.lost + s2c.overflowed + s2c.codel + Math.round((relay.unread?.[DIRECTIONS[1]] ?? 0) * mean);
    out.relayCrossed = s2c.sent;
  }
  if (ip === null) return out;
  const written = server?.frames ? Object.entries(server.frames).reduce((n, [i, b]) => n + b, 0) : null;
  out.resent = quinn ? server.lostBytes : tcp.bytesRetrans;
  out.unshown = written === null
    ? Object.keys(lastByte).filter((i) => !owed.includes(+i)).reduce((n, i) => n + size(i), 0)
    : Math.max(0, written - needed);
  out.headers = ip - needed - out.unshown - out.resent;
  out.ratio = ip / needed;
  return out;
}

/** §2's count check: a quinn arm's sent bytes and the relay's offered bytes toward the client within 1 %. */
export function countsAgree({ server, sent }) {
  if (server?.sentBytes == null || sent?.relayOffered == null) return true;
  return Math.abs(sent.server - sent.relayOffered) <= 0.01 * sent.relayOffered;
}

/** Why a visit that ended early without every owed frame failed (a dial or `fetch` lost to the link), else null: it counts against its arm as a `TIMEOUT` does (§8). */
export function failedVisit({ kind, timedOut, error, failures, lastByte }) {
  const owed = OWED[kind];
  if (timedOut || owed.every((i) => i in lastByte)) return null;
  return error ?? failures?.[0]?.reason ?? null;
}

/** The relay's exit tally each way, and its self-timing guard's p99 in ms. */
export function tally(log) {
  const tun = log.match(/tun client->server sent (\d+) lost (\d+) overflowed (\d+) codel (\d+) \| server->client sent (\d+) lost (\d+) overflowed (\d+) codel (\d+)/);
  const side = (k) => tun && { sent: +tun[k], lost: +tun[k + 1], overflowed: +tun[k + 2], codel: +tun[k + 3] };
  const p99 = log.match(/self-timing packets \d+ late p50 \S+ p99 (\S+)/);
  const bytes = log.match(/tun bytes client->server sent (\d+) lost (\d+) overflowed (\d+) codel (\d+) \| server->client sent (\d+) lost (\d+) overflowed (\d+) codel (\d+)/);
  const unread = log.match(/\| unread (-?\d+) (-?\d+)/);
  const sideBytes = (k) => bytes && { sent: +bytes[k], lost: +bytes[k + 1], overflowed: +bytes[k + 2], codel: +bytes[k + 3] };
  return {
    [DIRECTIONS[0]]: side(1), [DIRECTIONS[1]]: side(5), guardP99: p99 ? Number(p99[1]) : null,
    bytes: bytes ? { [DIRECTIONS[0]]: sideBytes(1), [DIRECTIONS[1]]: sideBytes(5) } : undefined,
    unread: unread ? { [DIRECTIONS[0]]: +unread[1], [DIRECTIONS[1]]: +unread[2] } : undefined,
  };
}

/** The drop log's lines each way, and its runs: drops at consecutive arrival indices are one run. */
export function dropRuns(log) {
  const out = {};
  for (const dir of DIRECTIONS) {
    const idx = log.split("\n").map((l) => l.split(" ")).filter((w) => w[1] === dir).map((w) => Number(w[2]));
    const runs = [];
    for (let k = 0; k < idx.length; k++) {
      if (k > 0 && idx[k] === idx[k - 1] + 1) runs[runs.length - 1] += 1;
      else runs.push(1);
    }
    out[dir] = { lines: idx.length, runs: runs.length, meanRun: runs.length ? idx.length / runs.length : null, maxRun: Math.max(0, ...runs) };
  }
  return out;
}

/** The busiest core's busy fraction over a span of two /proc/stat readings. */
export function busiest(a, b) {
  return Math.max(...a.map((c, k) => (b[k].busy - c.busy) / Math.max(1, b[k].total - c.total)));
}

/**
 * §8's VOID reasons (a machine fault, or check 1, 2 or 3 failing) and why the run stops (checks 4 and 5), or null.
 * `arm`: `{ quic }` an arm whose banner must read `cc` (bbr unset), `{ tcp }` one whose sockets must read `socketCc`, else the host default `tcpCc` (bbr unset), `{ proto }` its fetches' protocol.
 */
export function judge(row, arm) {
  const voids = [];
  if (row.crash) voids.push(`crash: ${row.crash}`);
  if (!row.relay.kernel && !(row.relay.guardP99 <= 1)) voids.push(`relay guard p99 ${row.relay.guardP99} ms`);
  if (!countsAgree(row)) voids.push(`count check: the server sent ${row.sent.server} B, the link was offered ${row.sent.relayOffered} B`);
  if (row.busiestCore?.visit > 0.95) voids.push(`a core ${(100 * row.busiestCore.visit).toFixed(0)} % busy`);
  const controller = arm.cc ?? "bbr";
  if (arm.quic && !arm.quic.every((key) => new RegExp(`^${key}=.*congestion=${controller}(,|$)`, "m").test(row.banner))) voids.push(`check 1: the banner does not read congestion=${controller}`);
  const cc = row.tcpCongestion ?? [];
  const kernel = arm.socketCc ?? arm.tcpCc ?? "bbr";
  if (arm.tcp && !(row.failed && !cc.length) && !(cc.length && cc.every((c) => c === kernel))) voids.push(`check 1: the server's sockets ran ${cc.join(",") || "nothing read"}, not ${kernel}`);
  for (const dir of DIRECTIONS) {
    const lost = row.relay[dir]?.lost;
    if (row.relay.log[dir].lines !== lost) voids.push(`check 2: ${dir} drop log ${row.relay.log[dir].lines} lines, tally lost ${lost}`);
  }
  const spoke = (row.protocols ?? []).filter(Boolean);
  if (arm.proto && !(row.failed && !spoke.length) && !(spoke.length && spoke.every((p) => p === arm.proto))) voids.push(`check 3: spoke ${spoke.join(",") || "nothing"}, not ${arm.proto}`);
  if (arm.ws && !row.upgrade && !row.failed) voids.push("check 3: no WebSocket upgrade read");
  row.void = voids.length ? voids : undefined;
  if (row.crash) return null;
  const owed = OWED[row.kind];
  const wrong = Object.keys(row.lastByte).map(Number).filter((i) => i in row.lastByte && row.exact?.[i] !== true);
  if (wrong.length) return `check 5: frame ${wrong.map((i) => `${i} ${row.exact?.[i] ?? "unchecked"}`).join(", ")}`;
  const missing = owed.filter((i) => !(i in row.lastByte));
  if (missing.length && !row.timedOut && !row.void) return `frame ${missing.join(", ")} not delivered: ${JSON.stringify(row.failures)}`;
  if (arm.proto && row.kind === "jump" && !missing.length) {
    const t = row.lastByte;
    const owedAtAsk = FILL.filter((i) => !(t[i] <= row.askAt));
    const after = owedAtAsk.slice(1).filter((i) => t[i] <= t[JUMP_TO]);
    if (after.length) return `check 4: frame ${JUMP_TO} landed after frame ${after.join(", ")}`;
  }
  return null;
}

/** Check 2 pooled over a form's visits, but those crashed or VOID by another check: the loss each way within ±20 % of the form's, and on a `b` form runs of 3–5. */
export function pooledLoss(form, visits) {
  const rows = visits.filter((r) => !r.crash && !(r.void ?? []).some((v) => !v.startsWith("check 2")));
  const f = FORMS[form];
  const fails = [];
  const out = {};
  for (const dir of DIRECTIONS) {
    const sum = (k) => rows.reduce((n, r) => n + (r.relay[dir]?.[k] ?? 0), 0);
    const offered = sum("sent") + sum("lost") + sum("overflowed") + sum("codel");
    const percent = offered ? (100 * sum("lost")) / offered : 0;
    const lines = rows.reduce((n, r) => n + r.relay.log[dir].lines, 0);
    const runs = rows.reduce((n, r) => n + r.relay.log[dir].runs, 0);
    out[dir] = { offered, percent, meanRun: runs ? lines / runs : null };
    if (!offered) {
      fails.push(`${dir}: no visit to pool`);
      continue;
    }
    if (Math.abs(percent - f.percent) > 0.2 * f.percent) fails.push(`${dir} loss ${percent.toFixed(3)} %, the form's ${f.percent} %`);
    if (f.bursty && !(out[dir].meanRun >= 3 && out[dir].meanRun <= 5)) fails.push(`${dir} mean run ${out[dir].meanRun?.toFixed(2)} packets, not 3–5`);
  }
  return { ...out, fails };
}
