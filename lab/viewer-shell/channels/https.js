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

if (typeof document === 'undefined') {
  reach('worker').then((r) => postMessage(r));
} else {
  const worker = new Worker('https.js');
  const fromWorker = new Promise((resolve) => (worker.onmessage = (e) => resolve(e.data)));
  Promise.all([reach('page'), fromWorker]).then(([page, inWorker]) => {
    globalThis.__https = JSON.stringify({ isolated: globalThis.crossOriginIsolated, sharedArrayBuffer: typeof SharedArrayBuffer, page, worker: inWorker, userAgent: navigator.userAgent });
  });
}
