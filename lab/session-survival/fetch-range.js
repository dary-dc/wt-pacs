// The fetch arm's one ranged read and its retry, apart from the page so a fake fetch can test it.
// docs/transport/evidence/h3-fetch.md §A cut, *What the page must retry*. `io` is { fetch, settled, now, sleep }.
// `io.fetch(path, from, last, meta)` asks `Range: bytes=<from>-<last>`, `last` inclusive.

export const RETRY_MS = 1000;

/**
 * The first `length` bytes of `path`, asked again from the first byte not read after a rejected `fetch()` or an
 * errored body, 1 s later, until `giveUpMs` after the first ask. `onBytes(have)` after each chunk.
 */
export async function fetchRange(io, path, length, meta, giveUpMs, onBytes = () => {}) {
  const body = new Uint8Array(length);
  let have = 0;
  const started = io.now();
  for (let attempt = 0; ; attempt++) {
    const row = io.fetch(path, have, length - 1, { ...meta, retry: attempt > 0 });
    try {
      const r = await row.response;
      const range = r.headers.get("Content-Range");
      if (!range?.startsWith(`bytes ${have}-${length - 1}/`)) throw new Error(`status ${r.status}, Content-Range ${range}`);
      const reader = r.body.getReader();
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        body.set(value, have);
        have += value.byteLength;
        onBytes(have);
      }
      if (have !== length) throw new Error(`body ended at ${have} of ${length}`);
      io.settled(row, { ok: true, status: r.status, to: have });
      return body;
    } catch (e) {
      io.settled(row, { ok: false, error: `${e.name}: ${e.message}`, to: have });
      if (io.now() - started >= giveUpMs) throw e;
      await io.sleep(RETRY_MS);
    }
  }
}
