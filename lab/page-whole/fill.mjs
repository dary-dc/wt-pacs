// One fill through the relay, as the page's `ws` client would open it: prints the first frame's and the last frame's
// time from the dial, and one SHA-256 over every frame by index, so two arms' bytes can be compared.
//   node lab/page-whole/fill.mjs WS_URL FRAMES
import { createHash } from "node:crypto";

const [url, frames] = [process.argv[2], Number(process.argv[3])];
const t0 = performance.now();
const socket = new WebSocket(`${url}&ask=fill:0-${frames - 1}`);
socket.binaryType = "arraybuffer";
const byIndex = new Map();
let pending = Buffer.alloc(0), first = null;
socket.onmessage = (m) => {
  if (typeof m.data === "string") return;
  pending = Buffer.concat([pending, Buffer.from(m.data)]);
  while (pending.length >= 4 && pending.length >= 4 + pending.readUInt32BE(0)) {
    const total = 4 + pending.readUInt32BE(0);
    byIndex.set(pending.readUInt32BE(4), createHash("sha256").update(pending.subarray(0, total)).digest("hex"));
    pending = pending.subarray(total);
    first ??= performance.now() - t0;
  }
  if (byIndex.size === frames) {
    const all = createHash("sha256");
    for (const i of [...byIndex.keys()].sort((a, b) => a - b)) all.update(byIndex.get(i));
    console.log(JSON.stringify({ frames: byIndex.size, first_ms: Math.round(first), last_ms: Math.round(performance.now() - t0), sha256: all.digest("hex") }));
    socket.close();
  }
};
socket.onclose = (e) => {
  if (byIndex.size < frames) console.log(JSON.stringify({ frames: byIndex.size, closed: e.code, last_ms: Math.round(performance.now() - t0) }));
  process.exit(byIndex.size === frames ? 0 : 1);
};
