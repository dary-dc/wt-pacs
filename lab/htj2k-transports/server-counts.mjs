/** What the server itself counted over a visit: docs/transport/evidence/sent-bytes.md §2. Each reader returns null when its file is absent. */
import fs from "node:fs";
import { execFileSync } from "node:child_process";

const read = (file) => (fs.existsSync(file) ? fs.readFileSync(file, "utf8") : null);
const lines = (file) => (read(file) ?? "").split("\n").filter(Boolean).map((l) => JSON.parse(l));
const median = (v) => (v.length ? [...v].sort((a, b) => a - b)[(v.length - 1) >> 1] : null);
const TICKS_PER_S = Number(execFileSync("getconf", ["CLK_TCK"]).toString());

/** User and system CPU of a live process, in ms. */
export function serverCpuMs(pid) {
  const stat = read(`/proc/${pid}/stat`);
  if (!stat) return null;
  const f = stat.slice(stat.lastIndexOf(")") + 2).split(" ");
  return ((Number(f[11]) + Number(f[12])) * 1000) / TICKS_PER_S;
}

/** The telemetry build's closing path rows (`WTPACS_PATH_TELEMETRY_PATH`), summed over the visit's sessions. */
export function pathTotals(file) {
  const closed = lines(file).filter((r) => r.closed);
  if (!closed.length) return {};
  const sum = (k) => closed.reduce((n, r) => n + r[k], 0);
  return { sessions: closed.length, sentBytes: sum("sent_bytes"), sentPackets: sum("sent_packets"), lostBytes: sum("lost_bytes"),
    lostPackets: sum("lost_packets"), mtu: Math.max(...closed.map((r) => r.current_mtu)) };
}

/** The telemetry report's frame bytes written, by frame index; null unless its frames are inlined. */
export function reportFrames(file) {
  const text = read(file);
  const report = text && JSON.parse(text);
  if (!report?.run_end?.frames_inlined) return null;
  const out = {};
  for (const f of report.server_frames) out[f.frame_index] = (out[f.frame_index] ?? 0) + f.server_bytes_sent;
  return out;
}

/**
 * The controller trace (`WTPACS_CC_TRACE`) of the visit's busiest connection: time, delivered and lost bytes by BBR
 * mode (a batch's change counted under the mode after it), and the window, pacing and round trips over its second half.
 */
export function ccSummary(file) {
  const rows = lines(file);
  if (!rows.length) return null;
  const counts = {};
  for (const r of rows) counts[r.conn] = (counts[r.conn] ?? 0) + 1;
  const conn = Number(Object.entries(counts).sort((a, b) => b[1] - a[1])[0][0]);
  const mine = rows.filter((r) => r.conn === conn);
  const byMode = {};
  for (let k = 1; k < mine.length; k++) {
    const [a, b] = [mine[k - 1], mine[k]];
    const m = (byMode[b.mode ?? "none"] ??= { ms: 0, delivered: 0, lost: 0 });
    m.ms += (b.t_us - a.t_us) / 1000;
    m.delivered += b.delivered - a.delivered;
    m.lost += b.lost - a.lost;
  }
  const exit = mine.find((r) => r.mode && r.mode !== "Startup");
  const late = mine.filter((r) => r.t_us >= mine.at(-1).t_us / 2);
  const pick = (k) => late.map((r) => r[k]).filter((v) => v != null);
  return {
    rows: mine.length, conns: Object.keys(counts).length, byMode,
    startupEndMs: exit ? exit.t_us / 1000 : null,
    windowMax: Math.max(...mine.map((r) => r.window)), inFlightMax: Math.max(...mine.map((r) => r.in_flight)),
    late: { window: median(pick("window")), inFlight: median(pick("in_flight")), pacingBps: median(pick("pacing")),
      srttUs: median(pick("srtt_us")), minRttUs: median(pick("min_rtt_us")) },
  };
}

/** `ss -tin`'s counters, summed over the server's connections. */
export function tcpCounts(ss) {
  const conns = ss.split("\n").filter((l) => /bytes_sent:/.test(l));
  if (!conns.length) return null;
  const sum = (k) => conns.reduce((n, l) => n + Number(l.match(new RegExp(`\\b${k}:(\\d+)`))?.[1] ?? 0), 0);
  return { connections: conns.length, bytesSent: sum("bytes_sent"), bytesRetrans: sum("bytes_retrans"), segsOut: sum("segs_out"),
    dataSegsOut: sum("data_segs_out") };
}
