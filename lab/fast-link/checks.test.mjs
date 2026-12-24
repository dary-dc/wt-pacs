import assert from "node:assert/strict";
import { test } from "node:test";
import { ARMS, CELLS, blastVerdict, judge, orderOf, shaperQdiscs, threadCpu, visitsOf } from "./checks.mjs";

/** The shaper holds half the round trip each way and a 100 ms tail-drop queue at the cell's rate: 12.5 MB, 8 333 full packets, at 1 Gbit/s. */
test("shaper qdiscs", () => {
  const [netem, tbf] = shaperQdiscs("c0", CELLS["1000-150"]);
  assert.match(netem, /netem delay 75ms /);
  assert.match(tbf, /tbf rate 1000mbit burst 125000 limit 12500000$/);
  assert.equal(Math.floor(12_500_000 / 1500), 8333);
  assert.match(shaperQdiscs("s0", CELLS["300-40"])[1], /rate 300mbit burst 65536 limit 3750000$/);
});

/** The shallow cell's queue is 10 ms at 1 Gbit/s, 1.25 MB; the lossy cell drops 1 % at netem and keeps the 100 ms queue; no other cell loses. */
test("shallow and lossy cells", () => {
  const [netem, tbf] = shaperQdiscs("s0", CELLS["1000-40-q10"]);
  assert.match(netem, /netem delay 20ms limit/);
  assert.match(tbf, /limit 1250000$/);
  const [lossy, lossyTbf] = shaperQdiscs("s0", CELLS["300-40-l1"]);
  assert.match(lossy, /netem delay 20ms loss 1% limit/);
  assert.match(lossyTbf, /limit 3750000$/);
  assert.doesNotMatch(shaperQdiscs("s0", CELLS["300-40"])[0], /loss/);
});

/** The order is every arm once, the same for one seed, cell and round, not the same in every round, and drawn per cell. */
test("seeded order", () => {
  const a = orderOf("7", "1000-5", 0);
  assert.deepEqual([...a].sort(), [...ARMS].sort());
  assert.deepEqual(orderOf("7", "1000-5", 0), a);
  const rounds = new Set([...Array(10).keys()].map((r) => orderOf("7", "1000-5", r).join()));
  assert.ok(rounds.size > 5, `${rounds.size} distinct orders in 10 rounds`);
  assert.notDeepEqual(orderOf("8", "1000-5", 0), a);
  const cells = new Set(Object.keys(CELLS).map((c) => orderOf("7", c, 0).join()));
  assert.ok(cells.size > 1, "every cell drew one order for round 0");
});

/** Each arm's plain and jump visits run back to back, and which comes first flips every round. */
test("plain and jump alternated", () => {
  const r0 = visitsOf("7", "300-40", 0);
  const r1 = visitsOf("7", "300-40", 1);
  assert.equal(r0.length, 10);
  assert.deepEqual(r0.slice(0, 2).map((v) => v.kind), ["plain", "jump"]);
  assert.deepEqual(r1.slice(0, 2).map((v) => v.kind), ["jump", "plain"]);
  assert.equal(r0[0].arm, r0[1].arm);
});

/** The network service's IO thread is counted apart; every other thread is ranked by its share of a core. */
test("thread cpu", () => {
  const before = { "1/2": { ns: 0, comm: "Chrome_ChildIOThread", networkService: true }, "3/3": { ns: 0, comm: "series-server", networkService: false } };
  const after = { "1/2": { ns: 450e6, comm: "Chrome_ChildIOThread", networkService: true }, "3/3": { ns: 300e6, comm: "series-server", networkService: false },
    "4/5": { ns: 100e6, comm: "Chrome_ChildIOThread", networkService: false } };
  const c = threadCpu(before, after, 500);
  assert.equal(c.ioMs, 450);
  assert.equal(c.ioShare, 0.9);
  assert.equal(c.busiestOther[0].thread, "3/3 series-server");
  assert.equal(c.busiestOther[0].share, 0.6);
});

/** Check 1 passes when the UDP blast each way reaches 0.95 of the cell's rate as the shaper counts it; a short TCP blast is recorded, not failed. */
test("check 1", () => {
  const row = (test, mbps) => ({ test, [test.endsWith("down") ? "client_received" : "host_received"]: { mbps_steady_median: mbps } });
  const ok = [row("tcp_down", 860), row("tcp_up", 910), row("udp_down", 920), row("udp_up", 920), { test: "echo" }];
  const v = blastVerdict(ok, 1000);
  assert.equal(v.ok, true);
  assert.deepEqual(v.blasts.map((b) => b.ok), [false, true, true, true]);
  assert.equal(blastVerdict([...ok.slice(0, 3), row("udp_up", 910)], 1000).ok, false);
  assert.equal(blastVerdict([...ok.slice(0, 2), row("udp_down", 910), ok[3]], 1000).ok, false);
  assert.equal(blastVerdict(ok.slice(0, 3), 1000).ok, false);
});

const plain = (extra) => ({ kind: "plain", banner: "transport=x congestion=bbr", lastByte: Object.fromEntries([...Array(16).keys()].map((i) => [i, i])),
  exact: Object.fromEntries([...Array(16).keys()].map((i) => [i, true])), cpu: { busiestOther: [{ thread: "s", share: 0.5 }] }, softirq: [0.1], ...extra });

/** A visit is VOID when a thread other than the network service's IO thread, or a core's softirq, passes 0.8 of a core. */
test("check 2", () => {
  const wt = { quic: ["transport"] };
  assert.equal(judge(plain(), wt), null);
  const busy = plain({ cpu: { busiestOther: [{ thread: "1/1 series-server", share: 0.85 }] } });
  judge(busy, wt);
  assert.match(busy.void[0], /check 2: 1\/1 series-server at 0.85/);
  const irq = plain({ softirq: [0.2, 0.81] });
  judge(irq, wt);
  assert.match(irq.void[0], /softirq at 0.81/);
});

/** A frame not exact stops the run; a fetch arm whose jump lands behind a fill frame owed at the ask stops it too. */
test("stops", () => {
  assert.match(judge(plain({ exact: { 0: false } }), { quic: ["transport"] }), /not exact/);
  const lastByte = { ...Object.fromEntries([...Array(16).keys()].map((i) => [i, i * 10])), 40: 120 };
  const jump = { kind: "jump", askAt: 45, lastByte, exact: Object.fromEntries(Object.keys(lastByte).map((i) => [i, true])), protocols: ["h2"], tcpCongestion: ["bbr"] };
  assert.match(judge({ ...jump }, { tcp: true, proto: "h2" }), /landed after frame 6, 7, 8, 9, 10, 11, 12/);
  assert.equal(judge({ ...jump, lastByte: { ...lastByte, 40: 55 } }, { tcp: true, proto: "h2" }), null);
});
