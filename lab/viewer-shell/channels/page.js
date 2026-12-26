// The channels visits' page: docs/app/evidence/port-to-worker.md §Protocol, leanest-link-on-the-iphone.md §Protocol. The app drives it.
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

worker.onmessage = (e) => {
  if (e.data.ready) globalThis.__channelsReady = JSON.stringify(e.data);
  if (e.data.arrivals) globalThis.__channels = JSON.stringify(e.data);
  document.getElementById('status').textContent = e.data.ready ? 'ready' : 'collected';
};

globalThis.channelsCollect = () => worker.postMessage('collect');
globalThis.channelsStream = (port) => worker.postMessage({ stream: true, port });

async function serviceWorkerProbe() {
  if (!navigator.serviceWorker) return 'navigator.serviceWorker undefined';
  try {
    const registration = await navigator.serviceWorker.register('frames.js');
    return `registered, scope ${registration.scope}`;
  } catch (err) {
    return String(err);
  }
}

globalThis.channelsLean = async () => {
  let shared = null;
  let sharedError = null;
  try {
    const worker = new SharedWorker('side.js');
    worker.onerror = (e) => (sharedError = `error event: ${e.message ?? e.type}`);
    shared = worker.port;
  } catch (err) {
    sharedError = String(err);
  }
  const serviceWorker = await serviceWorkerProbe();
  await new Promise((r) => setTimeout(r, 2000));
  const lean = { serviceWorker, sharedError, crossOriginIsolated: globalThis.crossOriginIsolated };
  worker.postMessage({ lean }, shared ? [shared] : []);
};
