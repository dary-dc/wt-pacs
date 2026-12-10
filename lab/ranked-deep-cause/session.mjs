// One session's slice of a server log built with log.patch, as a row. RANKED-DEEP-CAUSE.
const plain = (t) => t.replace(/\x1b\[[0-9;]*m/g, "");

/** The session's frames written (each index's later copies counted as sent twice) and quinn's counters at its end. */
export function readSession(text) {
  const seen = new Map();
  const row = { frames: 0, bytes: 0, twice: 0, twiceBytes: 0, twiceIdx: [] };
  for (const line of plain(text).split("\n")) {
    const w = line.match(/frame written frame=(\d+) bytes=(\d+) ask=(true|false)/);
    if (w) {
      const [i, b] = [Number(w[1]), Number(w[2])];
      row.frames++; row.bytes += b;
      if (seen.has(i)) { row.twice++; row.twiceBytes += b; row.twiceIdx.push(i); }
      seen.set(i, (seen.get(i) ?? 0) + 1);
      continue;
    }
    if (/session path/.test(line)) {
      for (const k of ["sent", "lost", "lost_bytes", "udp_tx_bytes", "stream_frames_tx", "reset_stream_tx", "stop_sending_rx", "congestion_events", "cwnd", "rtt_us"]) {
        const m = line.match(new RegExp(`\\b${k}=(\\d+)`));
        if (m) row[k] = Number(m[1]);
      }
      row.ended = true;
    }
  }
  return row;
}

