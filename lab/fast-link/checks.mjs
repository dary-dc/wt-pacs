/** The run of docs/transport/evidence/fast-link.md §4: its cells, the shaper, the seeded order and the checks, as functions. */
import crypto from "node:crypto";
import { FILL, JUMP_TO } from "../htj2k-transports/checks.mjs";

export { FILL, JUMP_TO };
export const ARMS = ["WT", "WT'", "H3", "H2", "WS"];
export const QUEUE_MS = 100;
export const CORE_BAR = 0.8;
export const BLAST_BAR = 0.95;
/** Ethernet frame bytes (as the shaper counts them) per payload byte of a full packet: UDP 1 200 B (ceiling.py), TCP 1 448 B. */
export const ON_WIRE = { udp: 1242 / 1200, tcp: 1514 / 1448 };

/** §4's cells: the link in Mbit/s and the round trip in ms. */
export const CELLS = { "300-40": { mbps: 300, rtt: 40 }, "1000-5": { mbps: 1000, rtt: 5 }, "1000-40": { mbps: 1000, rtt: 40 }, "1000-150": { mbps: 1000, rtt: 150 } };

/** One direction's qdiscs: netem holds half the round trip, its child tbf the rate and a tail-drop queue of QUEUE_MS. */
export function shaperQdiscs(dev, { mbps, rtt }) {
  const bytesPerMs = (mbps * 1e6) / 8 / 1e3;
  const burst = Math.max(65_536, Math.round(bytesPerMs));
  return [
    `tc qdisc add dev ${dev} root handle 1: netem delay ${rtt / 2}ms limit 1000000`,
    `tc qdisc add dev ${dev} parent 1:1 handle 10: tbf rate ${mbps}mbit burst ${burst} limit ${Math.round(bytesPerMs * QUEUE_MS)}`,
  ];
}

const hash = (s) => crypto.createHash("sha256").update(s).digest("hex");

/** The arms of `round` in an order drawn from the page's seed; the cell is part of the draw. */
export function orderOf(seed, cell, round, arms = ARMS) {
  return [...arms].sort((a, b) => (hash(`${seed}|${cell}|${round}|${a}`) < hash(`${seed}|${cell}|${round}|${b}`) ? -1 : 1));
}

/** A round's visits: each arm in the drawn order, its plain and jump visits back to back, the kind first flipped every round. */
export function visitsOf(seed, cell, round, arms = ARMS, kinds = ["plain", "jump"]) {
  const k = round % 2 ? [...kinds].reverse() : kinds;
  return orderOf(seed, cell, round, arms).flatMap((arm) => k.map((kind) => ({ arm, kind })));
}

/** CPU in ms from two per-thread snapshots `{ "pid/tid": { ns, comm, ns: bool } }`, the network service's IO thread apart. */
export function threadCpu(before, after, spanMs) {
  let ioMs = 0;
  const others = [];
  for (const [key, t] of Object.entries(after)) {
    const ms = (t.ns - (before[key]?.ns ?? 0)) / 1e6;
    if (t.networkService && /^Chrome_ChildIOT/.test(t.comm)) ioMs += ms;
    else others.push({ thread: `${key} ${t.comm}`, share: ms / spanMs });
  }
  others.sort((a, b) => b.share - a.share);
  return { ioMs, ioShare: ioMs / spanMs, busiestOther: others.slice(0, 3) };
}

/**
 * Check 1 from ceiling.py's rows: each blast's steady rate as the shaper counts it. It passes on the UDP blast each way at
 * ≥ BLAST_BAR of the cell's rate; the TCP blasts are recorded, their controller's ramp being the sender's (fast-link.md §4, as built).
 */
export function blastVerdict(rows, mbps) {
  const out = [];
  for (const r of rows) {
    const got = r.client_received ?? r.host_received;
    if (!["tcp_down", "tcp_up", "udp_down", "udp_up"].includes(r.test)) continue;
    const onWire = (got?.mbps_steady_median ?? 0) * ON_WIRE[r.test.slice(0, 3)];
    out.push({ test: r.test, payloadMbps: got?.mbps_steady_median ?? null, onWireMbps: onWire, ok: onWire >= BLAST_BAR * mbps });
  }
  const ok = ["udp_down", "udp_up"].every((t) => out.some((o) => o.test === t && o.ok));
  return { ok, blasts: out };
}

/**
 * §4's checks on a visit: VOID reasons (a crash, check 2's core, the server's controller) and why the run stops
 * (a frame not exact, a frame not delivered, a fetch arm's jump behind the fill), or null.
 * `arm`: `{ quic }` an arm whose banner must read bbr, `{ tcp }` one whose sockets must, `{ proto }` its fetches' protocol.
 */
export function judge(row, arm) {
  const voids = [];
  if (row.crash) voids.push(`crash: ${row.crash}`);
  const other = row.cpu?.busiestOther?.[0];
  if (other && other.share > CORE_BAR) voids.push(`check 2: ${other.thread} at ${other.share.toFixed(2)} of a core`);
  const softirq = Math.max(0, ...(row.softirq ?? []));
  if (softirq > CORE_BAR) voids.push(`check 2: a core's softirq at ${softirq.toFixed(2)}`);
  if (arm.quic && !arm.quic.every((key) => new RegExp(`^${key}=.*congestion=bbr\\b`, "m").test(row.banner))) voids.push("the banner does not read congestion=bbr");
  const cc = row.tcpCongestion ?? [];
  if (arm.tcp && !(row.failed && !cc.length) && !(cc.length && cc.every((c) => c === "bbr"))) voids.push(`the server's sockets ran ${cc.join(",") || "nothing read"}`);
  const spoke = (row.protocols ?? []).filter(Boolean);
  if (arm.proto && !(row.failed && !spoke.length) && !(spoke.length && spoke.every((p) => p === arm.proto))) voids.push(`spoke ${spoke.join(",") || "nothing"}, not ${arm.proto}`);
  if (arm.ws && !row.upgrade && !row.failed) voids.push("no WebSocket upgrade read");
  row.void = voids.length ? voids : undefined;
  if (row.crash) return null;
  const owed = row.kind === "jump" ? [...FILL, JUMP_TO] : FILL;
  const wrong = owed.filter((i) => i in row.lastByte && row.exact?.[i] !== true);
  if (wrong.length) return `frame ${wrong.map((i) => `${i} ${row.exact?.[i] ?? "unchecked"}`).join(", ")} not exact`;
  const missing = owed.filter((i) => !(i in row.lastByte));
  if (missing.length && !row.timedOut && !row.void) return `frame ${missing.join(", ")} not delivered: ${JSON.stringify(row.failures)}`;
  if (arm.proto && row.kind === "jump" && !missing.length) {
    const t = row.lastByte;
    const after = FILL.filter((i) => !(t[i] <= row.askAt)).slice(1).filter((i) => t[i] <= t[JUMP_TO]);
    if (after.length) return `frame ${JUMP_TO} landed after frame ${after.join(", ")}`;
  }
  return null;
}
