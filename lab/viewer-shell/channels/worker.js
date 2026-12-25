// Our worker's end of the channels visit: stamps each arrival, then checks its bytes. port-to-worker.md §Protocol.
const arrivals = [];
const errors = [];

function arrive(via, buffer) {
  const t = performance.now();
  const bytes = new Uint8Array(buffer);
  const head = new DataView(buffer, 0, 8);
  const block = head.getUint32(0, true);
  const seq = head.getUint32(4, true);
  let exact = true;
  for (let i = 8; i < bytes.length; i++) {
    if (bytes[i] !== ((i + 7 * block + 13 * seq) & 0xff)) { exact = false; break; }
  }
  arrivals.push([block, seq, t, bytes.length, exact, via]);
}

// Each frame on the stream: u32 little-endian length, then a kind byte, 0 a message, 1 a ping (u32 sequence).
async function readStream() {
  const response = await fetch('/channels/stream');
  postMessage({ ready: true, status: response.status, listenerInWorker: typeof self.nativeListener, userAgent: navigator.userAgent });
  const reader = response.body.getReader();
  let pending = new Uint8Array(0);
  for (;;) {
    const { value, done } = await reader.read();
    if (done) return;
    const joined = new Uint8Array(pending.length + value.length);
    joined.set(pending);
    joined.set(value, pending.length);
    let at = 0;
    while (joined.length - at >= 5) {
      const length = new DataView(joined.buffer, at, 4).getUint32(0, true);
      if (joined.length - at - 5 < length) break;
      const body = joined.slice(at + 5, at + 5 + length);
      if (joined[at + 4] === 1) {
        const seq = new DataView(body.buffer).getUint32(0, true);
        fetch(`/channels/pong?seq=${seq}&tw=${performance.now()}`);
      } else arrive('scheme-worker', body.buffer);
      at += 5 + length;
    }
    pending = joined.slice(at);
  }
}

onmessage = (e) => {
  if (e.data === 'ports') {
    const [toWorker, sync] = e.ports;
    toWorker.onmessage = (m) => arrive('port-worker', m.data);
    sync.onmessage = (m) => sync.postMessage(`pong ${m.data.split(' ')[1]} ${performance.now()}`);
    postMessage({ ready: true, listenerInWorker: typeof self.nativeListener, userAgent: navigator.userAgent });
  } else if (e.data === 'stream') {
    readStream().catch((err) => errors.push(String(err)));
  } else if (e.data === 'collect') {
    postMessage({ arrivals, errors });
  } else arrive(e.data.via, e.data.buffer);
};
