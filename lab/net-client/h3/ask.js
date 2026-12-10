// S's arms of an ask during a fill and of the fill's own levers, apart from the page so a fake fetch can test them:
// docs/transport/delivery-prior-art.md §8.2 (An ask during a fill). `io` is { fetch, now, sleep }; times are io.now()'s.

/** Each frame stamped as the running byte count of one body passes its end; `ends` are cumulative offsets in that body. */
export function stamper(ends, now) {
  const stamps = [];
  let have = 0;
  return {
    stamps,
    get have() {
      return have;
    },
    add(n) {
      have += n;
      while (stamps.length < ends.length && have >= ends[stamps.length]) stamps.push(now());
    },
  };
}

export function concat(chunks) {
  const body = new Uint8Array(chunks.reduce((n, c) => n + c.byteLength, 0));
  let at = 0;
  for (const c of chunks) body.set(c, (at += c.byteLength) - c.byteLength);
  return body;
}

async function drain(response, sink) {
  const reader = response.body.getReader();
  for (;;) {
    const { value, done } = await reader.read();
    if (done) return;
    sink(value);
  }
}

const range = (from, to) => ({ Range: `bytes=${from}-${to}` });

/** One body read whole, its last byte stamped; `length` is the bytes expected. */
async function one(io, url) {
  const response = await io.fetch(url, { cache: "no-store" });
  const headersAt = io.now();
  const chunks = [];
  let at = null;
  await drain(response, (c) => {
    chunks.push(c);
    at = io.now();
  });
  return { headersAt, at, body: concat(chunks), status: response.status };
}

/**
 * Sb: `fill` = { url, from, ends } (a range of one file from byte `from`, its frames' cumulative ends) read as a stream;
 * `afterMs` after its ask, one GET of `askUrl` beside it on the same connection.
 */
export async function askBeside(io, fill, askUrl, afterMs) {
  const s = stamper(fill.ends, io.now);
  const chunks = [];
  const fillAsk = io.now();
  const filling = io.fetch(fill.url, { headers: range(fill.from, fill.from + fill.ends.at(-1) - 1), cache: "no-store" })
    .then((r) => drain(r, (c) => (chunks.push(c), s.add(c.byteLength))));
  await Promise.race([filling, io.sleep(afterMs)]);
  const endedBeforeAsk = s.stamps.length === fill.ends.length;
  const ask = io.now();
  const [asked] = await Promise.all([one(io, askUrl), filling]);
  return { fillAsk, ask, endedBeforeAsk, stamps: s.stamps, body: concat(chunks), asked, lateBytes: 0 };
}

/**
 * Sa: the same fill; at `afterMs` its GET is aborted and `askUrl` asked; once that answer's headers arrive, the rest of
 * the fill is asked from its first byte not read. A byte of the aborted body read after the abort is counted, never kept.
 */
export async function askAbort(io, fill, askUrl, afterMs) {
  const total = fill.ends.at(-1);
  const s = stamper(fill.ends, io.now);
  const chunks = [];
  const controller = new AbortController();
  let aborted = false;
  let lateBytes = 0;
  const take = (c) => {
    if (aborted) lateBytes += c.byteLength;
    else chunks.push(c), s.add(c.byteLength);
  };
  const fillAsk = io.now();
  const filling = io.fetch(fill.url, { headers: range(fill.from, fill.from + total - 1), signal: controller.signal, cache: "no-store" })
    .then((r) => drain(r, take))
    .catch((e) => {
      if (e.name !== "AbortError") throw e;
    });
  await Promise.race([filling, io.sleep(afterMs)]);
  const endedBeforeAsk = s.stamps.length === fill.ends.length;
  const ask = io.now();
  controller.abort();
  aborted = true;
  const askResponse = await io.fetch(askUrl, { cache: "no-store" });
  const restFrom = s.have;
  const rest = restFrom < total
    ? io.fetch(fill.url, { headers: range(fill.from + restFrom, fill.from + total - 1), cache: "no-store" }) : null;
  const askChunks = [];
  let askAt = null;
  const reading = drain(askResponse, (c) => {
    askChunks.push(c);
    askAt = io.now();
  });
  const resting = rest?.then(async (r) => {
    await drain(r, (c) => (chunks.push(c), s.add(c.byteLength)));
    return { status: r.status, contentRange: r.headers.get("Content-Range") };
  });
  const [, restAnswer] = await Promise.all([reading, resting, filling]);
  return {
    fillAsk, ask, endedBeforeAsk, stamps: s.stamps, body: concat(chunks), lateBytes,
    asked: { at: askAt, body: concat(askChunks), status: askResponse.status },
    rest: rest ? { from: fill.from + restFrom, to: fill.from + total - 1, ...restAnswer } : null,
  };
}

/** K1, K4, Sf, g4: `requests` = [{ url, range?, ends }] issued `k` at a time in order, the next when one body ends. */
export async function fillBy(io, requests, k) {
  const out = [];
  let next = 0;
  let inFlight = 0;
  let mostInFlight = 0;
  async function lane() {
    while (next < requests.length) {
      const q = requests[next];
      const j = next++;
      inFlight++;
      mostInFlight = Math.max(mostInFlight, inFlight);
      const response = await io.fetch(q.url, { headers: q.range ? range(...q.range) : {}, cache: "no-store" });
      const s = stamper(q.ends, io.now);
      const chunks = [];
      await drain(response, (c) => (chunks.push(c), s.add(c.byteLength)));
      inFlight--;
      out[j] = { stamps: s.stamps, body: concat(chunks), status: response.status };
    }
  }
  const ask = io.now();
  await Promise.all(Array.from({ length: Math.min(k, requests.length) }, lane));
  return { ask, out, mostInFlight };
}
