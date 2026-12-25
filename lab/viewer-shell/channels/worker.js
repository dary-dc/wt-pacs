// Our worker's end of the channels visits: stamps each arrival, then checks its bytes. port-to-worker.md §Protocol;
// the lean visit's arms: leanest-link-on-the-iphone.md §Protocol.
importScripts('frames.js');
let socket;
const sides = [];

function frame(via, kind, buffer, start) {
  if (kind === 0) return arrive(via, buffer, start);
  const seq = new DataView(buffer, start, 4).getUint32(0, true);
  if (via === 'socket-worker') socket.send(`pong ${seq} ${performance.now()}`);
  else fetch(`/channels/pong?seq=${seq}&tw=${performance.now()}`);
}

// Resolves with "open", or with what refused it: the thrown error, or the close's code and reason.
function openSocket(port) {
  return new Promise((resolve) => {
    try {
      socket = new WebSocket(`ws://127.0.0.1:${port}/`);
    } catch (err) {
      return resolve(String(err));
    }
    socket.binaryType = 'arraybuffer';
    socket.onopen = () => resolve('open');
    socket.onerror = () => errors.push('socket error event');
    socket.onclose = (e) => {
      const why = `closed: code ${e.code}, reason "${e.reason}", clean ${e.wasClean}`;
      errors.push(why);
      resolve(why);
    };
    socket.onmessage = (m) => frame('socket-worker', new Uint8Array(m.data, 4, 1)[0], m.data, 5);
  });
}

// One response a frame: the app answers each `/channels/next` with the next message, whole.
async function eachFrame() {
  for (;;) {
    const response = await fetch('/channels/next');
    if (response.status !== 200) return;
    arrive('scheme-each', await response.arrayBuffer());
  }
}

const within = (ms, promise, late) => Promise.race([promise, new Promise((r) => setTimeout(() => r(late), ms))]);

// A side worker's port: its `ready` settles the promise; its collected arrivals are moved onto this worker's clock.
function side(port, via) {
  sides.push(port);
  return within(15000, new Promise((resolve) => {
    port.onmessage = (m) => {
      if (m.data.ready) return resolve(m.data);
      const shift = m.data.timeOrigin - performance.timeOrigin;
      for (const a of m.data.arrivals) arrivals.push([a[0], a[1], a[2] + shift, a[3], a[4], a[5]]);
      errors.push(...m.data.errors);
      port.collected();
    };
  }), { ready: via, error: 'no answer in 15 s' });
}

function sideWorkers(shared) {
  const ready = [shared ? side(shared, 'shared-worker') : { ready: 'shared-worker', error: 'no port from the page' }];
  try {
    const nested = new Worker('side.js');
    nested.onerror = (e) => errors.push(`nested-worker: ${e.message}`);
    ready.push(side(nested, 'nested-worker'));
  } catch (err) {
    ready.push({ ready: 'nested-worker', error: String(err) });
  }
  return Promise.all(ready);
}

const collectSides = () => Promise.all(sides.map((port) => within(5000, new Promise((done) => {
  port.collected = done;
  port.postMessage('collect');
}))));

const ready = (extra) => postMessage({ ready: true, ...extra, webTransportInWorker: typeof self.WebTransport, userAgent: navigator.userAgent });

onmessage = (e) => {
  if (e.data === 'ports') {
    const [toWorker, sync] = e.ports;
    toWorker.onmessage = (m) => arrive('port-worker', m.data);
    sync.onmessage = (m) => sync.postMessage(`pong ${m.data.split(' ')[1]} ${performance.now()}`);
    postMessage({ ready: true, listenerInWorker: typeof self.nativeListener, userAgent: navigator.userAgent });
  } else if (e.data.stream) {
    Promise.all([openStream('scheme-worker', frame), openSocket(e.data.port)]).then(([status, socketState]) => ready({ status, socket: socketState }))
      .catch((err) => postMessage({ ready: true, error: String(err) }));
  } else if (e.data.lean) {
    eachFrame().catch((err) => errors.push(`scheme-each: ${err}`));
    Promise.all([openStream('scheme-worker', frame), openStream('scheme-pieces'), openStream('scheme-offmain'), sideWorkers(e.ports[0])])
      .then(([status, pieces, offmain, sideStates]) => ready({ status, pieces, offmain, sides: sideStates, ...e.data.lean }))
      .catch((err) => postMessage({ ready: true, error: String(err) }));
  } else if (e.data === 'collect') {
    collectSides().then(() => postMessage({ arrivals, errors }));
  } else arrive(e.data.via, e.data.buffer);
};
