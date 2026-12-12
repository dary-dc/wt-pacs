import assert from "node:assert/strict";
import { test } from "node:test";
import { readSession } from "./session.mjs";

const E = "\x1b[2m";
const log = [
  `2026-12-10T18:00:00.000Z DEBUG series_server::transport::link: frame written frame=0 bytes=100 ask=false`,
  `2026-12-10T18:00:00.001Z DEBUG ${E}series_server::transport::link${E}: frame written ${E}frame${E}=1 ${E}bytes${E}=200 ask=false`,
  `2026-12-10T18:00:00.002Z DEBUG series_server::transport::link: frame written frame=49 bytes=300 ask=true`,
  `2026-12-10T18:00:00.002Z DEBUG series_server::transport::link: ask written frame=49 cwnd=480000 rtt_us=41000`,
  `2026-12-10T18:00:00.003Z DEBUG series_server::transport::link: frame written frame=1 bytes=200 ask=false`,
  `2026-12-10T18:00:00.004Z DEBUG series_server::transport::link: ask written frame=48 cwnd=999 rtt_us=999`,
  `2026-12-10T18:00:01.000Z  INFO series_server::transport::server: session path mtu=1452 rtt_us=846000 cwnd=1900000 sent=8392 lost_bytes=2800000 lost=1953 udp_tx_bytes=12151288 stream_frames_tx=9000 reset_stream_tx=0 stop_sending_rx=0 congestion_events=3 datagrams_tx=8392 sendmsg=8000`,
].join("\n");

/** A frame index written a second time counts that copy's bytes as sent twice, and only that copy. */
test("an index written again is counted once as sent twice", () => {
  const r = readSession(log);
  assert.equal(r.frames, 4);
  assert.equal(r.bytes, 800);
  assert.equal(r.twice, 1);
  assert.equal(r.twiceBytes, 200);
  assert.deepEqual(r.twiceIdx, [1]);
});

/** The fill's frames written before the first ask are the ones written ahead; a fill frame after an ask is not. */
test("the frames written ahead of the first ask", () => {
  const r = readSession(log);
  assert.deepEqual(r.ahead, [0, 1]);
  assert.equal(r.aheadBytes, 300);
  assert.deepEqual(r.written, [0, 1, "a49", 1]);
});

/** quinn's counters are read by name, `lost` not taken from `lost_bytes`, through the log's colour codes. */
test("the session's counters are read by name", () => {
  const r = readSession(log);
  assert.equal(r.lost, 1953);
  assert.equal(r.lost_bytes, 2800000);
  assert.equal(r.sent, 8392);
  assert.equal(r.reset_stream_tx, 0);
  assert.equal(r.udp_tx_bytes, 12151288);
  assert.equal(r.ended, true);
});

/** A slice with no session end says so, so a visit whose report never came is not read as complete. */
test("a slice without the session's end is not ended", () => {
  assert.equal(readSession(log.split("\n").slice(0, 2).join("\n")).ended, undefined);
});

/** The path at the first ask, the frames-in-flight check's numerator, is the first ask's, not a later one's. */
test("the first ask's cwnd and round trip are read", () => {
  const r = readSession(log);
  assert.equal(r.askCwnd, 480000);
  assert.equal(r.askRttUs, 41000);
});
