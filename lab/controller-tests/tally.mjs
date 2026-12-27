// The relay's exit tally as a row's link fields. docs/transport/evidence/controller-tests.md §Protocol.

/** The relay's tally: what the server sent and what the link dropped, and the server-to-client queue's sojourn. */
export function readTally(text) {
  const u = text.match(/udp :5433 [^\n]*server->client sent (\d+) lost (\d+) overflowed (\d+) codel (\d+)/);
  const flows = [...text.matchAll(/flow client udp \S+ \S+ packets (\d+) bytes (\d+) sojourn p50 ([\d.]+) p99 ([\d.]+) ms/g)]
    .map((m) => m.slice(1).map(Number)).sort((a, b) => b[1] - a[1]);
  if (!u || !flows.length) return null;
  const [delivered, lost, overflowed, codel] = u.slice(1).map(Number);
  const [, bytes, p50, p99] = flows[0];
  return { delivered, lost, overflowed, codel, deliveredBytes: bytes, sentBytes: Math.round((bytes / delivered) * (delivered + lost + overflowed + codel)), queueP50Ms: p50, queueP99Ms: p99 };
}

/** The server log's drain round lines from `text`, without a terminal's colours. */
export function drainLines(text) {
  return text.split("\n").filter((l) => l.includes("drain round")).map((l) => l.replace(/\x1b\[[0-9;]*m/g, "").trim());
}
