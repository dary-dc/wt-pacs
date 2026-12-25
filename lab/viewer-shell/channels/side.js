// A nested or a shared worker of the lean visit: its own stream, its arrivals on its own clock with its time origin.
// docs/app/evidence/leanest-link-on-the-iphone.md §Protocol
importScripts('frames.js');

function serve(port, via) {
  openStream(via).then((status) => port.postMessage({ ready: via, status }), (err) => port.postMessage({ ready: via, error: String(err) }));
  port.onmessage = (e) => {
    if (e.data === 'collect') port.postMessage({ via, arrivals, errors, timeOrigin: performance.timeOrigin });
  };
}

if ('onconnect' in self) self.onconnect = (e) => serve(e.ports[0], 'shared-worker');
else serve(self, 'nested-worker');
