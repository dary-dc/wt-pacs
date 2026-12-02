/** The `?metrics=1` panel's text from a poll of `view.metrics()` and the one before it: bandwidth is the bytes between the two. */
export function metricsText(m, before) {
  const ms = (x) => (x === null || x === undefined ? "–" : `${Math.round(x)} ms`);
  const link = m.link;
  const was = before?.link;
  const mbits = link && was && m.at > before.at ? (8 * (link.bytesReceived - was.bytesReceived)) / ((m.at - before.at) * 1000) : null;
  return [
    `window ${m.have} of ${m.total}, ${m.ahead} ahead`,
    `cached ${m.cached}, read from the cache ${m.fromCache}`,
    `mean download ${ms(m.wireMs)} · decode ${ms(m.decodeMs)} · paint ${ms(m.paintMs)}`,
    link
      ? `in ${mbits === null ? "–" : mbits.toFixed(1)} Mbit/s · round trip ${ms(link.rttMs)} · lost ${link.packetsLost} of ${link.packetsSent} sent`
      : "link: this browser or transport keeps no counters",
  ].join("\n");
}
