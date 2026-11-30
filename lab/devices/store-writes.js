/**
 * Cell S's writer, a worker of its own: each frame, as the fill receives it, written as a file of its own by
 * createWritable, one write at a time. docs/phone-rows/round-2.md §Cell S
 */
const DIR = "round-store";
const epochMs = () => performance.timeOrigin + performance.now();

let dir = null;
let bytes = null;
let queue = Promise.resolve();
let writes = [];
let error = null;

async function clear() {
  await (await navigator.storage.getDirectory()).removeEntry(DIR, { recursive: true }).catch(() => {});
}

/** Random bytes, so no layer below can store a frame smaller than its size. */
function randomBytes(n) {
  const b = new Uint8Array(n);
  for (let k = 0; k < n; k += 65536) crypto.getRandomValues(b.subarray(k, k + 65536));
  return b;
}

async function write(i, arrived) {
  if (error) return;
  const start = epochMs();
  try {
    const w = await (await dir.getFileHandle(String(i), { create: true })).createWritable();
    await w.write(bytes);
    await w.close();
    writes.push([i, arrived, start, epochMs() - start]);
  } catch (e) {
    error = `frame ${i}: ${e?.name ?? e}`;
  }
}

const kinds = {
  /** Frames posted before the directory is open wait behind it. */
  open({ frameBytes }) {
    queue = (async () => {
      await clear();
      dir = await (await navigator.storage.getDirectory()).getDirectoryHandle(DIR, { create: true });
      bytes = randomBytes(frameBytes);
    })();
    return queue;
  },
  frame({ i, arrived }) {
    queue = queue.then(() => write(i, arrived));
  },
  /** The writes landed by `untilMs` (epoch), then the directory removed: a later write is not waited for. */
  async end({ untilMs }) {
    await Promise.race([queue, new Promise((r) => setTimeout(r, Math.max(0, untilMs - epochMs())))]);
    const kept = { writes: writes.slice(), error };
    error = "ended";
    await queue;
    await clear();
    return kept;
  },
};

onmessage = async ({ data }) => {
  try {
    postMessage({ id: data.id, ...(await kinds[data.kind](data)) });
  } catch (e) {
    postMessage({ id: data.id, error: `${data.kind}: ${e?.name ?? e}` });
  }
};
