// The page's main thread from its start to the check's result, by the gaps between the turns of a loop of posted
// messages, as lab/viewer-shell/load.js reads it: a gap over GAP_MS is another task's time.
{
  const GAP_MS = 1;
  const meter = { turns: 0, busyMs: 0, gaps: 0, spanMs: 0 };
  globalThis.__mainMeter = meter;
  const { port1, port2 } = new MessageChannel();
  const t0 = performance.now();
  let last = t0;
  port1.onmessage = () => {
    const t = performance.now();
    meter.turns += 1;
    if (t - last > GAP_MS) (meter.busyMs += t - last), (meter.gaps += 1);
    last = t;
    meter.spanMs = t - t0;
    if (!globalThis.__viewerResult) port2.postMessage(0);
  };
  port2.postMessage(0);
}
