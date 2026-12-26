// One fill through the relay, as the page's `ws` client would open it: prints the first frame's and the last frame's
// time from the dial, and one SHA-256 over every frame by index, so two arms' bytes can be compared. With IDLE_S, the
// session is then left quiet that long and frame 0 asked again on it: `again_ms`, or `again: null` if it never came.
// With UNTIL_CLOSED_S instead, nothing more is sent: `closed_ms` when the relay closes the socket, or `closed: null`.
//   node lab/page-whole/fill.mjs WS_URL FRAMES [IDLE_S]
import { createHash } from "node:crypto";

const [url, frames, idle] = [process.argv[2], Number(process.argv[3]), Number(process.argv[4] ?? 0)];
const t0 = performance.now();
const socket = new WebSocket(`${url}&ask=fill:0-${frames - 1}`);
socket.binaryType = "arraybuffer";
const byIndex = new Map();
let pending = Buffer.alloc(0), first = null, done = null, asked = null;
socket.onmessage = (m) => {
  if (typeof m.data === "string") return;
  pending = Buffer.concat([pending, Buffer.from(m.data)]);
  while (pending.length >= 4 && pending.length >= 4 + pending.readUInt32BE(0)) {
    const total = 4 + pending.readUInt32BE(0);
    byIndex.set(pending.readUInt32BE(4), createHash("sha256").update(pending.subarray(0, total)).digest("hex"));
    pending = pending.subarray(total);
    first ??= performance.now() - t0;
    if (asked !== null) return finish({ ...done, again_ms: Math.round(performance.now() - asked) });
  }
  if (byIndex.size === frames && done === null) {
    const all = createHash("sha256");
    for (const i of [...byIndex.keys()].sort((a, b) => a - b)) all.update(byIndex.get(i));
    done = { frames: byIndex.size, first_ms: Math.round(first), last_ms: Math.round(performance.now() - t0), sha256: all.digest("hex") };
    const until = Number(process.env.UNTIL_CLOSED_S ?? 0);
    if (until) {
      socket.onclose = () => finish({ ...done, closed_ms: Math.round(performance.now() - t0 - done.last_ms) });
      return void setTimeout(() => finish({ ...done, closed: null }), until * 1000);
    }
    if (!idle) return finish(done);
    setTimeout(() => {
      asked = performance.now();
      socket.send(JSON.stringify({ op: "request_frame", frame: 0 }));
      setTimeout(() => finish({ ...done, again: null }), 5000);
    }, idle * 1000);
  }
};
function finish(result) {
  console.log(JSON.stringify(result));
  socket.onclose = null;
  socket.close();
  process.exit(result.again === null || result.closed === null ? 1 : 0);
}
socket.onclose = (e) => {
  if (done) return finish({ ...done, again: null, closed: e.code });
  if (byIndex.size < frames) console.log(JSON.stringify({ frames: byIndex.size, closed: e.code, last_ms: Math.round(performance.now() - t0) }));
  process.exit(byIndex.size === frames ? 0 : 1);
};
