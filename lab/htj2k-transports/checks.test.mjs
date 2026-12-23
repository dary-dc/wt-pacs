// The run's metrics and checks against hand-made visits:  node lab/htj2k-transports/checks.test.mjs
import assert from "node:assert/strict";
import { test } from "node:test";
import { FILL, JUMP_TO, countsAgree, dropRuns, failedVisit, judge, metrics, pooledLoss, relayArgs, seedOf, sentBytes, tally } from "./checks.mjs";
import { ccSummary, pathTotals, tcpCounts } from "./server-counts.mjs";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

const stamps = (f) => Object.fromEntries(FILL.map((i) => [i, f(i)]));
const relay = (lost = [0, 0], lines = lost) => ({
  guardP99: 0.2,
  "client->server": { sent: 1000, lost: lost[0], overflowed: 0, codel: 0 },
  "server->client": { sent: 2000, lost: lost[1], overflowed: 0, codel: 0 },
  log: { "client->server": { lines: lines[0], runs: lines[0] }, "server->client": { lines: lines[1], runs: lines[1] } },
});
const exactAll = (extra = []) => Object.fromEntries([...FILL, ...extra].map((i) => [i, true]));
const plain = (over = {}) => ({ kind: "plain", lastByte: stamps((i) => 100 * (i + 1)), exact: exactAll(), relay: relay(),
  busiestCore: { visit: 0.5 }, banner: "transport=congestion=bbr\nlab_get=port=4434,path=/series.bin,congestion=bbr", ...over });

/** F ends at the fill's last frame; G is the largest wait between in-order completions, a frame landing early waiting for its predecessor. */
test("F, F0 and G from the frames' last bytes, in order of completion", () => {
  const lastByte = stamps((i) => 100 * (i + 1));
  lastByte[6] = 650;
  lastByte[5] = 900;
  const m = metrics({ kind: "plain", dial: 0, end: 1700, lastByte });
  assert.equal(m.F, 1600);
  assert.equal(m.F0, 100);
  assert.equal(m.gaps.length, 15);
  assert.equal(m.G, 400);
  assert.equal(m.gaps[5], 0);
});

/** F ends at frame 15's last byte (§6), even when an earlier frame lands after it. */
test("F is frame 15's last byte, not the fill's last", () => {
  const lastByte = stamps((i) => 100 * (i + 1));
  lastByte[14] = 1700;
  assert.equal(metrics({ kind: "plain", dial: 0, end: 1800, lastByte }).F, 1600);
});

/** A timed-out visit's unreached metrics take the time at the timeout; G counts the wait since the last in-order frame. */
test("a TIMEOUT takes the time at the timeout for what it did not reach", () => {
  const lastByte = { 0: 100, 1: 200, 2: 300 };
  const p = metrics({ kind: "plain", dial: 0, end: 5000, timedOut: true, lastByte });
  assert.deepEqual([p.F, p.G], [5000, 4700]);
  const j = metrics({ kind: "jump", dial: 0, askAt: 500, end: 5000, timedOut: true, lastByte });
  assert.deepEqual([j.J, j.JF], [4500, 5000]);
  assert.equal(metrics({ kind: "jump", dial: 0, askAt: null, end: 5000, timedOut: true, lastByte: {} }).J, 5000);
});

/** J runs from the page's ask to frame 40's last byte; JF from the dial to the fill's last frame. */
test("J and JF from a jump visit", () => {
  const lastByte = { ...stamps((i) => 100 * (i + 1)), [JUMP_TO]: 900 };
  const m = metrics({ kind: "jump", dial: 0, askAt: 500, end: 2000, lastByte });
  assert.deepEqual([m.J, m.JF], [400, 1600]);
});

/** Drops at consecutive arrival indices in one direction are one run; the other direction's lines are not mixed in. */
test("the drop log's runs, each way", () => {
  const log = ["1 server->client 10 loss 1200", "2 server->client 11 loss 1200", "3 client->server 12 loss 80",
    "4 server->client 12 loss 1200", "5 server->client 14 loss 1200", "6 server->client 40 loss 1200", ""].join("\n");
  const r = dropRuns(log);
  assert.deepEqual(r["server->client"], { lines: 5, runs: 3, meanRun: 5 / 3, maxRun: 3 });
  assert.deepEqual(r["client->server"], { lines: 1, runs: 1, meanRun: 1, maxRun: 1 });
});

test("the relay's tally and guard are read each way", () => {
  const t = tally("tun client->server sent 10 lost 2 overflowed 0 codel 0 | server->client sent 30 lost 4 overflowed 1 codel 0 promoted 0\n"
    + "self-timing packets 40 late p50 0.05 p99 1.20 max 3.00 ms VOID: p99 over 1 ms");
  assert.deepEqual(t["server->client"], { sent: 30, lost: 4, overflowed: 1, codel: 0 });
  assert.equal(t.guardP99, 1.2);
});

/** Check 1: a TCP arm whose sockets read anything but bbr is VOID, as is a QUIC arm whose banner does not read bbr. */
test("check 1 voids a controller other than bbr", () => {
  const ws = plain({ tcpCongestion: ["cubic"] });
  assert.equal(judge(ws, { tcp: true }), null);
  assert.match(ws.void.join(), /check 1/);
  const h3 = plain({ banner: "transport=default\nlab_get=port=4434,path=/series.bin,congestion=cubic", protocols: ["h3"] });
  judge(h3, { quic: ["transport", "lab_get"], proto: "h3" });
  assert.match(h3.void.join(), /check 1/);
  const ok = plain({ tcpCongestion: ["bbr"] });
  judge(ok, { tcp: true });
  assert.equal(ok.void, undefined);
});

/** Check 2's per-visit part: each direction's drop-log lines equal the tally's lost. */
test("check 2 voids a drop log that misses a direction", () => {
  const row = plain({ relay: relay([3, 5], [0, 5]) });
  judge(row, {});
  assert.match(row.void.join(), /check 2: client->server/);
});

/** Check 3: a fetch arm on another protocol, or none, is VOID. */
test("check 3 voids the wrong protocol", () => {
  const row = plain({ protocols: ["h2", "h3"] });
  judge(row, { proto: "h3" });
  assert.match(row.void.join(), /check 3/);
});

/** Check 4: frame 40 must land before every fill frame owed at the ask but the one then in flight. */
test("check 4 stops a jump whose frame 40 landed behind the fill", () => {
  const lastByte = { ...stamps((i) => 100 * (i + 1)), [JUMP_TO]: 2000 };
  const late = plain({ kind: "jump", askAt: 500, lastByte, exact: exactAll([JUMP_TO]), protocols: ["h2"] });
  assert.match(judge(late, { proto: "h2" }), /check 4: frame 40 landed after frame 6, 7/);
  const inTime = { ...lastByte, [JUMP_TO]: 650, 5: 600 };
  for (const i of FILL.slice(6)) inTime[i] += 200;
  assert.equal(judge(plain({ kind: "jump", askAt: 500, lastByte: inTime, exact: exactAll([JUMP_TO]), protocols: ["h2"] }), { proto: "h2" }), null);
});

/** Check 5: a frame that fails its digest stops the run, a VOID visit's too; a frame never delivered stops it unless VOID or TIMEOUT. */
test("check 5 stops on a frame not exact", () => {
  assert.match(judge(plain({ exact: { ...exactAll(), 3: false } }), {}), /check 5: frame 3 false/);
  assert.match(judge(plain({ exact: { ...exactAll(), 3: false }, busiestCore: { visit: 0.99 } }), {}), /check 5/);
  const missing = { ...stamps((i) => i), 15: undefined };
  delete missing[15];
  assert.match(judge(plain({ lastByte: missing }), {}), /frame 15 not delivered/);
  assert.equal(judge(plain({ lastByte: missing, timedOut: true }), {}), null);
});

/** Check 2 pooled: the loss each way within ±20 % of the form's, and on a `b` form a mean run of 3 to 5; a visit VOID by another check is left out. */
test("check 2 pooled over a form's visits", () => {
  const ok = { relay: { "client->server": { sent: 970, lost: 30, overflowed: 0, codel: 0 }, "server->client": { sent: 9700, lost: 300, overflowed: 0, codel: 0 },
    log: { "client->server": { lines: 30, runs: 8 }, "server->client": { lines: 300, runs: 75 } } } };
  assert.deepEqual(pooledLoss("b3-40", [ok]).fails, []);
  const ones = structuredClone(ok);
  ones.relay.log["server->client"].runs = 300;
  assert.match(pooledLoss("b3-40", [ones]).fails.join(), /server->client mean run 1.00/);
  assert.match(pooledLoss("r1-40", [ok]).fails.join(), /loss 3.000 %, the form's 1 %/);
  const voided = { void: ["check 3: spoke nothing, not h3"], relay: structuredClone(ones.relay) };
  assert.deepEqual(pooledLoss("b3-40", [ok, voided]).fails, []);
});

test("each visit's seed is its own, and the mutant ge-r-100 changes only --ge-r", () => {
  const seeds = new Set(["WT", "WT'"].flatMap((a) => ["plain", "jump"].map((k) => seedOf("b3-40", "1", 0, a, k))));
  assert.equal(seeds.size, 4);
  assert.equal(seedOf("b3-40", "1", 0, "WT", "plain"), seedOf("b3-40", "1", 0, "WT", "plain"));
  const a = relayArgs("b3-40");
  const b = relayArgs("b3-40", "ge-r-100");
  assert.deepEqual(b.map((v, k) => (v === a[k] ? null : [a[k], v])).filter(Boolean), [["25", "100"]]);
  assert.deepEqual(relayArgs("r3-150").slice(0, 9), ["--tun", "--rate-kbit", "20000", "--queue-ms", "100", "--delay-ms", "75", "--loss", "3"]);
});

/** A dial or fetch lost to the link fails the visit against its arm, at the timeout, and is neither VOID nor a stop. */
test("a visit whose dial or fetches failed counts against its arm", () => {
  assert.equal(failedVisit({ kind: "plain", error: "Opening handshake failed.", failures: [], lastByte: {} }), "Opening handshake failed.");
  assert.equal(failedVisit({ kind: "plain", failures: [{ i: 0, reason: "Failed to fetch" }], lastByte: {} }), "Failed to fetch");
  assert.equal(failedVisit({ kind: "plain", failures: [], lastByte: stamps(() => 1) }), null);
  assert.equal(failedVisit({ kind: "plain", timedOut: true, failures: [{ i: 0, reason: "aborted" }], lastByte: {} }), null);
  const row = plain({ lastByte: {}, protocols: ["", ""], failed: "Failed to fetch", timedOut: true });
  assert.equal(judge(row, { proto: "h3" }), null);
  assert.equal(row.void, undefined);
  const ws = plain({ lastByte: {}, failed: "Opening handshake failed.", timedOut: true, tcpCongestion: [] });
  assert.equal(judge(ws, { tcp: true, ws: true }), null);
  assert.equal(ws.void, undefined);
});

const ranges = Array.from({ length: 50 }, (_, i) => [i * 1000, 1000 + i]);
const quinnRow = (over = {}) => plain({ server: { sentBytes: 20_000, sentPackets: 20, lostBytes: 2_500 },
  relay: { ...relay(), bytes: { "client->server": { sent: 1, lost: 0, overflowed: 0, codel: 0 },
    "server->client": { sent: 9_000, lost: 0, overflowed: 11_560, codel: 0 } }, unread: { "client->server": 0, "server->client": 0 } }, ...over });

/** sent-bytes.md §2: the ratio is the server's IP bytes (UDP payload + 28 B a datagram) over the owed frames' envelopes, split into resent, unshown and headers. */
test("the sent-bytes ratio and its split, for a quinn arm", () => {
  const s = sentBytes(quinnRow(), ranges);
  const needed = FILL.reduce((n, i) => n + 1000 + i, 0);
  assert.equal(s.needed, needed);
  assert.equal(s.server, 20_000 + 28 * 20);
  assert.equal(s.ratio, (20_000 + 28 * 20) / needed);
  assert.equal(s.resent, 2_500);
  assert.equal(s.unshown, 0);
  assert.equal(s.headers, 20_560 - needed - 2_500);
  assert.equal(s.relayOffered, 20_560);
  assert.equal(s.relayCrossed, 9_000);
});

/** sent-bytes.md §2: the link's offered bytes count its random losses as well as its overflow, so a lossy form's quinn visit still passes the count check. */
test("the relay's offered bytes include its random losses", () => {
  const row = quinnRow();
  row.relay.bytes["server->client"] = { sent: 9_000, lost: 1_560, overflowed: 10_000, codel: 0 };
  row.sent = sentBytes(row, ranges);
  assert.equal(row.sent.relayOffered, 20_560);
  assert.ok(countsAgree(row));
});

/** Unshown is what the server wrote past the owed frames when its report says, else the delivered frames that were not owed. */
test("unshown from the server's report, else from the frames delivered", () => {
  const delivered = quinnRow({ lastByte: { ...stamps((i) => i), 16: 5, 17: 6 } });
  assert.equal(sentBytes(delivered, ranges).unshown, 1016 + 1017);
  const written = Object.fromEntries([...FILL, 16, 16].map((i) => [i, 1000 + i]));
  delivered.server.frames = { ...written, 16: 2 * 1016 };
  assert.equal(sentBytes(delivered, ranges).unshown, 2 * 1016);
});

/** A kernel arm counts `ss`'s bytes_sent plus 52 B a segment, and bytes_retrans as resent; a jump owes frame 40 too. */
test("the sent-bytes ratio for a kernel arm on a jump", () => {
  const row = plain({ kind: "jump", tcp: { bytesSent: 30_000, bytesRetrans: 100, segsOut: 25 } });
  const s = sentBytes(row, ranges);
  assert.equal(s.needed, FILL.reduce((n, i) => n + 1000 + i, 0) + 1040);
  assert.equal(s.server, 30_000 + 52 * 25);
  assert.equal(s.resent, 100);
});

/** §2's count check voids a quinn visit whose sent bytes and the link's offered bytes differ by more than 1 %, and only a quinn visit. */
test("the count check", () => {
  const row = quinnRow();
  row.sent = sentBytes(row, ranges);
  assert.equal(countsAgree(row), true);
  judge(row, {});
  assert.equal(row.void, undefined);
  const off = quinnRow({ server: { sentBytes: 21_000, sentPackets: 20, lostBytes: 0 } });
  off.sent = sentBytes(off, ranges);
  judge(off, {});
  assert.match(off.void.join(), /count check/);
  const unread = quinnRow({ server: { sentBytes: 21_000, sentPackets: 20, lostBytes: 0 } });
  unread.relay.unread["server->client"] = 1;
  unread.sent = sentBytes(unread, ranges);
  assert.equal(countsAgree(unread), true);
  const tcp = plain({ tcp: { bytesSent: 1e6, bytesRetrans: 0, segsOut: 10 }, tcpCongestion: ["bbr"] });
  tcp.sent = sentBytes(tcp, ranges);
  assert.equal(countsAgree(tcp), true);
});

test("the relay's byte tally and its unread packets, each way", () => {
  const t = tally("tun client->server sent 10 lost 2 overflowed 0 codel 0 | server->client sent 30 lost 4 overflowed 1 codel 0 promoted 0 not-ipv4 0 | unread 7 9\n"
    + "tun bytes client->server sent 500 lost 100 overflowed 0 codel 0 | server->client sent 42000 lost 5000 overflowed 1400 codel 3");
  assert.deepEqual(t.bytes["server->client"], { sent: 42000, lost: 5000, overflowed: 1400, codel: 3 });
  assert.deepEqual(t.unread, { "client->server": 7, "server->client": 9 });
});

/** Check 1 reads the controller each arm asks for: `bbr-bound` passes for WT-bound and fails for an arm that wants bbr. */
test("check 1 reads the arm's own controller", () => {
  const bound = plain({ banner: "transport=congestion=bbr-bound\ntelemetry=present" });
  judge(bound, { quic: ["transport"], cc: "bbr-bound" });
  assert.equal(bound.void, undefined);
  judge(bound, { quic: ["transport"] });
  assert.match(bound.void.join(), /check 1/);
});

/** The kernel link takes the rate, queue and delay alone, and its visits skip the relay's self-timing guard. */
test("the queue and kernel forms", () => {
  assert.deepEqual(relayArgs("c150-q400").slice(0, 5), ["--tun", "--rate-kbit", "20000", "--queue-ms", "400"]);
  assert.deepEqual(relayArgs("c150-kernel"), ["--rate-kbit", "20000", "--queue-ms", "100", "--delay-ms", "75"]);
  const row = plain({ relay: { ...relay(), guardP99: undefined, kernel: true } });
  judge(row, {});
  assert.equal(row.void, undefined);
});

/** The controller trace's summary: bytes and time under each mode, counted under the mode after each batch, and the late window. */
test("the controller trace by mode", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "cc-"));
  const row = (conn, t, mode, delivered, lost, window) => JSON.stringify({ conn, t_us: t, window, pacing: 1, in_flight: window, delivered, lost,
    srtt_us: 200, min_rtt_us: 150, mode });
  fs.writeFileSync(`${dir}/cc.jsonl`, [row(1, 0, "Startup", 0, 0, 10), row(1, 1000, "Startup", 100, 5, 20), row(1, 3000, "Drain", 150, 25, 30),
    row(1, 4000, "ProbeBw", 300, 25, 40), row(2, 0, "Startup", 0, 0, 1)].join("\n") + "\n");
  const c = ccSummary(`${dir}/cc.jsonl`);
  assert.deepEqual(c.byMode, { Startup: { ms: 1, delivered: 100, lost: 5 }, Drain: { ms: 2, delivered: 50, lost: 20 }, ProbeBw: { ms: 1, delivered: 150, lost: 0 } });
  assert.equal(c.startupEndMs, 3);
  assert.equal(c.windowMax, 40);
  assert.equal(c.late.window, 30);
  assert.equal(c.conns, 2);
  fs.writeFileSync(`${dir}/path.jsonl`, [{ closed: false, sent_bytes: 1 }, { closed: true, sent_bytes: 900, sent_packets: 3, lost_bytes: 7,
    lost_packets: 1, current_mtu: 1452 }].map((r) => JSON.stringify(r)).join("\n"));
  assert.deepEqual(pathTotals(`${dir}/path.jsonl`), { sessions: 1, sentBytes: 900, sentPackets: 3, lostBytes: 7, lostPackets: 1, mtu: 1452 });
  assert.deepEqual(pathTotals(`${dir}/none.jsonl`), {});
});

test("ss's counters, summed over connections", () => {
  const ss = "ESTAB 0 0 10.77.0.2:4433 10.77.0.1:5000\n\t bbr wscale:7,7 bytes_sent:1000 bytes_retrans:10 segs_out:5 data_segs_out:4\n"
    + "ESTAB 0 0 10.77.0.2:4433 10.77.0.1:5001\n\t bbr wscale:7,7 bytes_sent:500 segs_out:2 data_segs_out:1";
  assert.deepEqual(tcpCounts(ss), { connections: 2, bytesSent: 1500, bytesRetrans: 10, segsOut: 7, dataSegsOut: 5 });
});

/** A move's J runs from the want's move to frame 40's last byte; a back's B from the want's return to the last of frames 5–15. */
test("J of a move and B of a back, and a timed-out back takes its end", () => {
  const lastByte = { ...stamps((i) => 100 * (i + 1)), [JUMP_TO]: 900 };
  assert.equal(metrics({ kind: "move", dial: 0, askAt: 500, end: 1000, lastByte }).J, 400);
  const back = metrics({ kind: "back", dial: 0, askAt: 500, backAt: 900, end: 2000, lastByte: { ...lastByte, 15: 1950 } });
  assert.deepEqual([back.J, back.B], [400, 1050]);
  const { 12: _, ...short } = lastByte;
  assert.equal(metrics({ kind: "back", dial: 0, askAt: 500, backAt: 900, end: 5000, timedOut: true, lastByte: short }).B, 4100);
});

/** A scroll's S ends at frame 15's last byte, whatever the frames passed. */
test("S of a scroll", () => {
  assert.equal(metrics({ kind: "scroll", dial: 0, end: 3000, lastByte: { 3: 400, 15: 2500 } }).S, 2500);
});

/** tcp-controllers.md §3: an arm that asks for the kernel's cubic is VOID on bbr sockets and passes on cubic ones. */
test("check 1 reads a TCP arm's own controller", () => {
  const onBbr = plain({ tcpCongestion: ["bbr"] });
  judge(onBbr, { tcp: true, tcpCc: "cubic" });
  assert.match(onBbr.void.join(), /check 1: .* ran bbr, not cubic/);
  const onCubic = plain({ tcpCongestion: ["cubic"] });
  judge(onCubic, { tcp: true, tcpCc: "cubic" });
  assert.equal(onCubic.void, undefined);
});

/** tcp-controllers.md §12: on a host whose default is cubic, an arm whose server asks for bbr is judged by its sockets' bbr. */
test("check 1 reads the server's own controller over the host's default", () => {
  const arm = { tcp: true, tcpCc: "cubic", socketCc: "bbr" };
  const onCubic = plain({ tcpCongestion: ["cubic"] });
  judge(onCubic, arm);
  assert.match(onCubic.void.join(), /check 1: .* ran cubic, not bbr/);
  const onBbr = plain({ tcpCongestion: ["bbr"] });
  judge(onBbr, arm);
  assert.equal(onBbr.void, undefined);
});

/** tcp-controllers.md §4: the 50 Mbit/s form sets its own rate; the policed form is a 10 ms queue. */
test("a form's rate and queue reach the relay", () => {
  assert.deepEqual(relayArgs("r1-60-50").slice(0, 9), ["--tun", "--rate-kbit", "50000", "--queue-ms", "100", "--delay-ms", "30", "--loss", "1"]);
  assert.deepEqual(relayArgs("c40-police").slice(0, 7), ["--tun", "--rate-kbit", "20000", "--queue-ms", "10", "--delay-ms", "20"]);
});
