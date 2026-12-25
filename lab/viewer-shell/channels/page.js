// The channels visit's page: docs/app/evidence/port-to-worker.md §Protocol. The app drives it.
const worker = new Worker('worker.js');
let load = 'idle';

function hold() {
  if (load !== 'held') return;
  const end = performance.now() + 50;
  while (performance.now() < end);
  setTimeout(hold, 0);
}

globalThis.setLoad = (next) => {
  const was = load;
  load = next;
  if (next === 'held' && was !== 'held') setTimeout(hold, 0);
  return next;
};

const passOn = (via) => (e) => worker.postMessage({ via, buffer: e.data }, [e.data]);

function fromBase64(text) {
  if (Uint8Array.fromBase64) return Uint8Array.fromBase64(text);
  const s = atob(text);
  const bytes = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) bytes[i] = s.charCodeAt(i);
  return bytes;
}

globalThis.deliver = (text) => {
  const bytes = fromBase64(text);
  worker.postMessage({ via: 'eval-main', buffer: bytes.buffer }, [bytes.buffer]);
};

addEventListener('message', (e) => {
  if (e.data !== 'channels') return;
  e.ports[0].onmessage = passOn('port-main');
  worker.postMessage('ports', [e.ports[1], e.ports[2]]);
});

if (globalThis.nativeListener) {
  nativeListener.onmessage = passOn('listener');
  nativeListener.postMessage('hello');
}

let socket;
worker.onmessage = (e) => {
  if (e.data.socketPort !== undefined) {
    socket = new WebSocket(`ws://127.0.0.1:${e.data.socketPort}/`);
    socket.binaryType = 'arraybuffer';
    socket.onopen = () => worker.postMessage({ socketState: 'open' });
    socket.onclose = (c) => worker.postMessage({ socketState: `closed: code ${c.code}` });
    socket.onmessage = (m) => worker.postMessage({ socketFrame: m.data }, [m.data]);
    return;
  }
  if (e.data.socketSend) return socket.send(e.data.socketSend);
  if (e.data.ready) globalThis.__channelsReady = JSON.stringify(e.data);
  if (e.data.arrivals) globalThis.__channels = JSON.stringify(e.data);
  document.getElementById('status').textContent = e.data.ready ? 'ready' : 'collected';
};

globalThis.channelsCollect = () => worker.postMessage('collect');
globalThis.channelsStream = (port) => worker.postMessage({ stream: true, port });
