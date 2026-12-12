// One visit's slice of a server's controller trace (lab/server-telemetry cc_trace.rs), as a row. BBR-FILTER-FIX.

/** BBR's estimate over the visit against `linkBps` (bytes/s): its peak, how long it sat above twice the link, whether it ever fell;
 * the window at the first acknowledgement batch, which an initial-window arm bounds; the most bytes in flight in the first
 * connection's first 500 ms, the start's burst, and over the whole first connection (the exact frame's, which idles until asked). */
export function readTrace(text, linkBps) {
  const rows = text.split("\n").filter(Boolean).map((l) => JSON.parse(l));
  const out = { rows: rows.length, conns: new Set(rows.map((r) => r.conn)).size, estMax: 0, estEnd: null, decreases: 0,
    over2xMs: 0, firstOver2xMs: null, windowFirst: rows[0]?.window ?? null, lostFirst: rows[0]?.lost ?? null, firstLossMs: null, lostEnd: 0, windowMax: 0, sampleMax: null, takenMax: null, takenOver2x: 0, takenFirst250: 0, flightFirst500: 0, flightMax: 0, series: [] };
  let prev = null;
  for (const r of rows) {
    const est = r.estimate ?? 0;
    if (prev && prev.conn === r.conn) {
      if (est < (prev.estimate ?? 0)) out.decreases++;
      if ((prev.estimate ?? 0) > 2 * linkBps) out.over2xMs += (r.t_us - prev.t_us) / 1000;
    }
    if (est > 2 * linkBps && out.firstOver2xMs == null) out.firstOver2xMs = r.t_us / 1000;
    if (r.lost > 0 && out.firstLossMs == null) out.firstLossMs = r.t_us / 1000;
    if (est !== out.estEnd && out.series.length < 600) out.series.push([Math.round(r.t_us / 1000), est]);
    out.estMax = Math.max(out.estMax, est);
    out.estEnd = est;
    out.lostEnd = r.lost;
    out.windowMax = Math.max(out.windowMax, r.window);
    if (r.conn === rows[0].conn) out.flightMax = Math.max(out.flightMax, r.in_flight ?? 0);
    if (r.conn === rows[0].conn && r.t_us <= 500_000) out.flightFirst500 = Math.max(out.flightFirst500, r.in_flight ?? 0);
    if (r.sample && (!out.sampleMax || r.sample.bw > out.sampleMax.bw)) out.sampleMax = r.sample;
    if (r.taken != null) {
      out.takenMax = Math.max(out.takenMax ?? 0, r.taken);
      if (r.taken > 2 * linkBps) out.takenOver2x++;
      if (r.conn === rows[0].conn && r.t_us <= 250_000 && r.taken !== prev?.taken) out.takenFirst250++;
    }
    prev = r;
  }
  return out;
}
