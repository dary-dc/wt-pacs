// Our worker's end of the channels visit: stamps each arrival, then checks its bytes. port-to-worker.md §Protocol.
const arrivals = [];
const errors = [];
let socket;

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

// A frame, on the stream or as one socket message: u32 little-endian length, a kind byte (0 a message, 1 a ping: u32 sequence), the body.
function frame(via, kind, buffer, start) {
  if (kind === 0) return arrive(via, buffer, start);
  const seq = new DataView(buffer, start, 4).getUint32(0, true);
  if (via === 'socket-worker') postMessage({ socketSend: `pong ${seq} ${performance.now()}` });
  else fetch(`/channels/pong?seq=${seq}&tw=${performance.now()}`);
}

async function readStream(reader) {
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
        frame('scheme-worker', head[4], body.buffer, 0);
        body = null;
      }
    }
  }
}

async function openStream() {
  const response = await fetch('/channels/stream');
  readStream(response.body.getReader()).catch((err) => errors.push(String(err)));
  return response.status;
}

// MUTANT (review): the socket lives on the page's main thread; each message is passed on to the worker.
let socketOpened;
function openSocket(port) {
  return new Promise((resolve) => { socketOpened = resolve; postMessage({ socketPort: port }); });
}

// CONTROL (review): the worker's own 5 ms timer, each lateness of 2 ms or more as [worker ms, late ms].
const late = [];
let tickAt = performance.now();
setInterval(() => { const t = performance.now(); if (t - tickAt - 5 >= 2) late.push([t, t - tickAt - 5]); tickAt = t; }, 5);

onmessage = (e) => {
  if (e.data === 'ports') {
    const [toWorker, sync] = e.ports;
    toWorker.onmessage = (m) => arrive('port-worker', m.data);
    sync.onmessage = (m) => sync.postMessage(`pong ${m.data.split(' ')[1]} ${performance.now()}`);
    postMessage({ ready: true, listenerInWorker: typeof self.nativeListener, userAgent: navigator.userAgent });
  } else if (e.data.stream) {
    Promise.all([openStream(), openSocket(e.data.port)]).then(([status, socketState]) =>
      postMessage({ ready: true, status, socket: socketState, webTransportInWorker: typeof self.WebTransport, userAgent: navigator.userAgent }))
      .catch((err) => postMessage({ ready: true, error: String(err) }));
  } else if (e.data.socketState) {
    socketOpened(e.data.socketState);
  } else if (e.data.socketFrame) {
    const m = e.data.socketFrame;
    frame('socket-worker', new Uint8Array(m, 4, 1)[0], m, 5);
  } else if (e.data === 'collect') {
    postMessage({ arrivals, errors, late });
  } else arrive(e.data.via, e.data.buffer);
};
