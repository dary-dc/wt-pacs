// The receiving worker: each message's wait on its own clock, `[kind, i, ms]`, reported to its parent at the end.
const now = () => performance.timeOrigin + performance.now();
let rows = [];
const take = ({ data: m }) => {
  if (m.kind === "join") {
    if (m.port) m.port.onmessage = take;
    return;
  }
  if (m.kind === "end") {
    postMessage({ kind: "report", phase: m.phase, rows });
    rows = [];
    return;
  }
  rows.push([m.kind, m.i, Math.round((now() - m.sent) * 1000) / 1000, m.bytes?.byteLength ?? 0]);
};
onmessage = take;
