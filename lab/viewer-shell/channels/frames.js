// The checks and the stream reader every worker of the channels visits shares: docs/app/evidence/port-to-worker.md §Protocol.
const arrivals = [];
const errors = [];

function arrive(via, buffer, start = 0) {
  const t = performance.now();
  const bytes = new Uint8Array(buffer, start);
  const head = new DataView(buffer, start, 8);
  const block = head.getUint32(0, true);
  const seq = head.getUint32(4, true);
  let exact = true;
  for (let i = 8; i < bytes.length; i++) {
    if (bytes[i] !== ((i + 7 * block + 13 * seq) & 0xff)) { exact = false; break; }
  }
  arrivals.push([block, seq, t, bytes.length, exact, via]);
}

// A frame, on a stream or as one socket message: u32 little-endian length, a kind byte (0 a message, 1 a ping), the body.
async function readStream(via, reader, onFrame) {
  const head = new Uint8Array(5);
  let headAt = 0;
  let body = null;
  let bodyAt = 0;
  for (;;) {
    const { value, done } = await reader.read();
    if (done) return;
    let at = 0;
    while (at < value.length) {
      if (!body) {
        const n = Math.min(5 - headAt, value.length - at);
        head.set(value.subarray(at, at + n), headAt);
        headAt += n;
        at += n;
        if (headAt < 5) break;
        body = new Uint8Array(new DataView(head.buffer).getUint32(0, true));
        headAt = 0;
        bodyAt = 0;
      }
      const n = Math.min(body.length - bodyAt, value.length - at);
      body.set(value.subarray(at, at + n), bodyAt);
      bodyAt += n;
      at += n;
      if (bodyAt === body.length) {
        onFrame(via, head[4], body.buffer, 0);
        body = null;
      }
    }
  }
}

async function openStream(via, onFrame = arrive) {
  const response = await fetch(`/channels/stream?arm=${via}`);
  readStream(via, response.body.getReader(), (v, kind, buffer, start) => (kind === 0 ? arrive(v, buffer, start) : onFrame(v, kind, buffer, start)))
    .catch((err) => errors.push(`${via}: ${err}`));
  return response.status;
}
