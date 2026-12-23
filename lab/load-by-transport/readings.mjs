/** The arms, cells and readings of docs/server/evidence/load-by-transport.md §5 with §A1 and §A2, as functions. */
import { spawnSync } from "node:child_process";

const WS = { client: "ws", server: ["--websocket"] };
const WT = { client: "wt", server: [] };
const NQ = { client: "nq", server: ["--raw-quic"] };
const BOUND = ["--congestion", "bbr-bound"];
const LEAN = [...BOUND, "--send-window-follows-cwnd"];
export const ARMS = {
  WS,
  "WS'": WS,
  "WS-lowat": { ...WS, sysctl: { tcp_notsent_lowat: 16384 } },
  "WS-retries": { ...WS, sysctl: { tcp_retries2: 6 } },
  WT,
  "WT-bound": { ...WT, server: BOUND },
  "WT-lean": { ...WT, server: LEAN },
  NQ,
  "NQ-bound": { ...NQ, server: [...NQ.server, ...BOUND] },
  "NQ-lean": { ...NQ, server: [...NQ.server, ...LEAN] },
  "NQ-ackfreq": { ...NQ, server: [...NQ.server, "--ack-every", "10"] },
};
const LINKS = ["clean", "r1", "bursts", "police"];
const MAIN = ["WS", "WS'", "WS-lowat", "WT", "WT-bound", "NQ", "NQ-bound"];
const SECOND = ["WS", "WS'", "WT", "NQ", "WT-lean", "NQ-lean", "NQ-ackfreq"];
export const ORDERS = {
  main: { links: LINKS, sessions: [1, 16, 64], arms: MAIN, cells: ["fill"], rounds: 6 },
  second: { links: ["clean", "police"], sessions: [16, 64], arms: SECOND, cells: ["fill"], rounds: 6 },
  hold: { links: ["clean"], sessions: [16], arms: ["WS", "WS-retries", "WT", "NQ"], cells: ["idle", "reconnect", "killed", "vanished"], rounds: 6,
    only: { idle: ["WS", "WT"], reconnect: ["WS", "WT"] } },
  trace: { links: LINKS, sessions: [1, 16, 64], arms: MAIN, cells: ["fill"], rounds: 1 },
  pilot: { links: LINKS, sessions: [1, 16, 64], arms: [...MAIN, "WT-lean", "NQ-lean", "NQ-ackfreq"], cells: ["fill"], rounds: 1 },
};

/** The Williams order's offset for a cell, so the runs and links do not all start on the same row. */
export function seedOf(...parts) {
  let h = 2166136261;
  for (const c of parts.join("|")) h = Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0;
  return h % 1000;
}

/** Bytes the server's sockets hold, from `ss -tumnH -a`: TCP r + w + f (its t is inside w), UDP r + t + f. */
export function skmem(ss) {
  const out = { tcp: 0, udp: 0 };
  let netid = null;
  for (const line of ss.split("\n")) {
    const id = line.match(/^(tcp|udp)\s/);
    if (id) netid = id[1];
    const m = line.match(/skmem:\(([^)]*)\)/);
    if (!m || !netid) continue;
    const v = Object.fromEntries(m[1].split(",").map((f) => [f.match(/^[a-z]+/)[0], Number(f.replace(/^[a-z]+/, ""))]));
    out[netid] += v.r + v.f + (netid === "tcp" ? v.w : v.t);
  }
  return out;
}

/** What ended a session, counted from the server's log: one `session path` a QUIC session, however it ended. */
export function sessionEnds(log) {
  const count = (re) => (log.match(re) ?? []).length;
  return { quic: count(/ session path/g), quic_by_peer: count(/ session closed by peer/g), quic_error: count(/ session ended/g),
    ws_by_peer: count(/WebSocket session closed by peer/g), ws_error: count(/WebSocket session ended/g) };
}

/** Places the server holds now: the WebSocket's live sockets, or the QUIC sessions dialled and not yet ended. */
export function placesOpen(arm, dialled, wsSockets, log) {
  if (arm.client === "ws") return wsSockets.split("\n").filter((l) => l.trim()).length;
  return Math.max(0, dialled - sessionEnds(log).quic);
}

/** /proc/stat's per-core fields: user nice system idle iowait irq softirq steal. */
const busyOf = (a, b) => {
  const d = b.map((v, i) => v - a[i]);
  const total = d.reduce((x, y) => x + y, 0) || 1;
  return { busy: (total - d[3] - d[4]) / total, softirq: d[6] / total };
};

/** Each core's busy and softirq share between two readings. */
export function busy(before, after) {
  return after.map((c, i) => {
    const s = busyOf(before[i], c);
    return { busy: Math.round(s.busy * 1000) / 1000, softirq: Math.round(s.softirq * 1000) / 1000 };
  });
}

/**
 * §5 Saturation, in one-second bins: the server's core 0, the clients' cores 1-3 together, the busiest core's softirq.
 * A visit is saturated when one of them is at 0.9 or more in two bins running (over 1 s).
 */
export function saturation(samples) {
  const bins = [];
  for (let i = 0, j = 0; j < samples.length; j++) {
    if (samples[j].t - samples[i].t < 1000) continue;
    const s = samples[j].cores.map((c, k) => busyOf(samples[i].cores[k], c));
    bins.push({ server: s[0].busy, clients: s.slice(1).reduce((a, c) => a + c.busy, 0) / (s.length - 1), softirq: Math.max(...s.map((c) => c.softirq)) });
    i = j;
  }
  const by = ["server", "clients", "softirq"].filter((k) => bins.some((b, n) => n > 0 && b[k] >= 0.9 && bins[n - 1][k] >= 0.9));
  const max = Object.fromEntries(["server", "clients", "softirq"].map((k) => [k, Math.round(Math.max(0, ...bins.map((b) => b[k])) * 1000) / 1000]));
  const r2 = (v) => Math.round(v * 100) / 100;
  return { saturated: by.length > 0, by: by.join(",") || undefined, max, seconds: bins.length, bins: bins.map((b) => [r2(b.server), r2(b.clients), r2(b.softirq)]) };
}

const ETHERNET = 14; // bytes a veth counts a frame beyond the IP packet

/** The router's counts: its port wkr1 faces the server, wkr0 the clients. Bytes are IP bytes. */
export function routerCounts(rns) {
  const run = (cmd) => spawnSync("nsenter", [`--net=${rns}`, ...cmd]).stdout.toString();
  const link = (dev) => JSON.parse(run(["ip", "-j", "-s", "link", "show", dev]))[0].stats64;
  const drops = (cmd) => [...run(cmd).matchAll(/"drops":(\d+)/g)].reduce((a, m) => a + Number(m[1]), 0);
  const [c, s] = [link("wkr0"), link("wkr1")];
  return {
    from_server_packets: s.rx.packets, from_server_bytes: s.rx.bytes - ETHERNET * s.rx.packets,
    to_client_packets: c.tx.packets, to_client_bytes: c.tx.bytes - ETHERNET * c.tx.packets,
    from_client_packets: c.rx.packets, to_server_packets: s.tx.packets,
    dropped_to_client: drops(["tc", "-s", "-j", "qdisc", "show", "dev", "wkr0"]),
    policed: drops(["tc", "-s", "-j", "filter", "show", "dev", "wkr1", "ingress"]),
  };
}
