// The decoded store's arm (D1, D3, DW): the view's frames written while held, read before the coded cache.
// Lab only, served by run.mjs in place of nothing the product ships. docs/client/evidence/cache-options.md §8.6.

/** Bytes before a file's samples: its header, JSON padded with spaces. */
export const HEAD = 4096;
export const DIR = "decoded-store";

/** The frames of a series' store, named by index; `root` OPFS or a test's stand-in. */
export async function openDir(root, key) {
  const top = await (await root()).getDirectoryHandle(DIR, { create: true });
  return top.getDirectoryHandle(key, { create: true });
}

export async function listed(dir) {
  const out = new Set();
  for await (const name of dir.keys()) if (/^\d+$/.test(name)) out.add(Number(name));
  return out;
}

/** Frame `i`'s info and samples, or `ok: false` when its samples fail the digest its header holds. */
export async function readFrame(dir, i, digest) {
  const file = await (await dir.getFileHandle(String(i))).getFile();
  const head = JSON.parse(await file.slice(0, HEAD).text());
  const pixels = await file.slice(HEAD).arrayBuffer();
  return { info: head.info, pixels, ok: digest(new Uint8Array(pixels)) === head.digest };
}

/**
 * Attaches the arm to the view worker's controller. `readers` reads at once; `worker`, a reader worker's URL (DW);
 * `n` the series' frames. Returns the hooks the patched store calls and the arm's counts.
 */
export async function attach(controller, { readers = 1, worker = null, key, n }, { root, digest, now }) {
  const store = controller.store;
  const dir = await openDir(root, key);
  const written = await listed(dir);
  const t0 = now();
  const stats = { written: 0, bytesWritten: 0, writeMs: 0, letGo: 0, letGoUnwritten: 0, reads: 0, readMs: 0, refused: 0, listed: written.size };
  const asked = new Map();
  const reading = new Set();
  let queue = [];
  let writing = null;

  const isView = (k) => k < n && !store.exactSlices.has(k);
  const rank = (k) => 2 * Math.abs(k - store.near) + (k < store.near);

  async function write(k, { info }) {
    const { pixels, stamps, ...rest } = info;
    const samples = new Uint8Array(pixels);
    const head = new TextEncoder().encode(JSON.stringify({ info: rest, digest: digest(samples) }).padEnd(HEAD));
    if (head.length > HEAD) throw new Error(`frame ${k}'s header is over ${HEAD} bytes`);
    const out = await (await dir.getFileHandle(String(k), { create: true })).createWritable();
    await out.write(head);
    await out.write(samples);
    await out.close();
    written.add(k);
    stats.written += 1;
    stats.bytesWritten += HEAD + samples.length;
  }

  /** One writer: the held frame the store would let go first, until every held view frame is written. */
  async function writeHeld() {
    if (writing !== null) return;
    for (;;) {
      const k = [...store.keys()].filter((i) => isView(i) && !written.has(i)).sort((a, b) => rank(b) - rank(a))[0];
      if (k === undefined) return;
      writing = k;
      const start = now();
      await write(k, store.get(k)).catch(() => written.delete(k));
      stats.writeMs += now() - start;
      writing = null;
    }
  }

  const fetchFrame = worker ? viaWorker(worker, key) : (i) => readFrame(dir, i, digest);

  function pump() {
    while (reading.size < readers && queue.length) {
      const i = queue.shift();
      reading.add(i);
      const start = now();
      fetchFrame(i)
        .then((r) => landed(i, r, start), () => landed(i, { ok: false }, start))
        .finally(() => (reading.delete(i), pump()));
    }
  }

  function landed(i, { info, pixels, ok }, start) {
    stats.reads += 1;
    stats.readMs += now() - start;
    if (!ok) {
      stats.refused += 1;
      written.delete(i);
      dir.removeEntry(String(i)).catch(() => {});
      store.lost(i);
      return void store.want(controller.want(), controller.decodeFirst);
    }
    if (store.has(i)) return;
    controller.take({ frameIndex: i, info: { ...info, pixels, stamps: { ask: asked.get(i), readStart: start, storeRead: now() } } });
  }

  return {
    stats: () => ({ ...stats, writerBusy: stats.writeMs / (now() - t0), held: written.size }),
    arrived: () => void writeHeld(),
    letGo(k) {
      if (!isView(k)) return;
      stats.letGo += 1;
      if (!written.has(k) && writing !== k) stats.letGoUnwritten += 1;
    },
    /** The misses the downloader is sent: those not in this store; the rest read here, in the want's order. */
    divert(misses) {
      const here = misses.filter((i) => written.has(i));
      for (const i of here) if (!reading.has(i) && !queue.includes(i)) asked.set(i, now());
      queue = here.filter((i) => !reading.has(i));
      pump();
      return misses.filter((i) => !written.has(i));
    },
  };
}

/** DW: a reader worker, the read's copy and digest off the view worker; `readers` of them in flight. */
function viaWorker(url, key) {
  const w = new Worker(url, { type: "module" });
  const owed = new Map();
  w.onmessage = ({ data }) => {
    owed.get(data.i)?.(data);
    owed.delete(data.i);
  };
  return (i) => new Promise((ok) => (owed.set(i, ok), w.postMessage({ i, key })));
}
