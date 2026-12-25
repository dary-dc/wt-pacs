// The https visit: from a page the runner serves over https, can the page or our worker reach the app's scheme?
// docs/app/evidence/leanest-link-on-the-iphone.md §Protocol
async function reach(from) {
  try {
    const response = await fetch(`viewer://app/channels/probe?from=${from}`);
    return { status: response.status, body: await response.text() };
  } catch (err) {
    return { error: String(err) };
  }
}

if ('onconnect' in self) {
  self.onconnect = (e) => reach('shared').then((r) => e.ports[0].postMessage(r));
} else if (typeof document === 'undefined') {
  reach('worker').then((r) => postMessage(r));
} else {
  const worker = new Worker('https.js');
  const fromWorker = new Promise((resolve) => (worker.onmessage = (e) => resolve(e.data)));
  const fromShared = new Promise((resolve) => {
    try {
      const shared = new SharedWorker('https.js');
      shared.onerror = (e) => resolve({ error: `error event: ${e.message ?? e.type}` });
      shared.port.onmessage = (e) => resolve(e.data);
    } catch (err) {
      resolve({ error: String(err) });
    }
    setTimeout(() => resolve({ error: 'no answer in 10 s' }), 10000);
  });
  Promise.all([reach('page'), fromWorker, fromShared]).then(([page, inWorker, shared]) => {
    globalThis.__https = JSON.stringify({ isolated: globalThis.crossOriginIsolated, sharedArrayBuffer: typeof SharedArrayBuffer, page, worker: inWorker, shared, userAgent: navigator.userAgent });
  });
}
