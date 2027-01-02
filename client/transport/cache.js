/** The downloader's cache of coded frames: a file a frame in OPFS, memory where OPFS refuses. docs/client/evidence/cache-plan.md §11.6 */
import { hasher } from "../decode/xxh3.js";

/** Coded bytes kept in memory where OPFS refuses: one series. */
export const MEMORY_BYTES = 256 * 2 ** 20;
/** Bytes of a frame's file after its coded bytes: their XXH3-64, big-endian. */
const DIGEST = 8;

const full = (e) => e?.name === "QuotaExceededError" || e?.name === "NS_ERROR_FILE_NO_DEVICE_SPACE";

/**
 * `key` names the series' directory; `identity`, a string, its contents: a different identity drops what is kept.
 * A full store frees the least recently opened other series, one at a time, then keeps later frames in memory.
 * Each write to disk waits for `quiet()`; `root` is a test's stand-in for OPFS.
 */
export async function openCache({ key, identity }, { quiet = async () => {}, root = () => navigator.storage.getDirectory() } = {}) {
  const xxh3 = await hasher();
  const digest = (bytes) => BigInt(`0x${xxh3.init().update(bytes).digest("hex")}`);
  const listed = new Set();
  const pending = new Map();
  const memory = new Map();
  let inMemory = 0;
  const named = String(digest(new TextEncoder().encode(identity)));
  const own = encodeURIComponent(key);
  const top = await Promise.resolve().then(root).catch(() => null);
  const dir = top && (await seriesDir(top, own, named, listed).catch(() => null));
  let onDisk = dir !== null;

  /** Bytes waiting for their write to disk, and the most that ever did: beside the view's 256 MiB, ask-model.md §12.12 R1. */
  let waiting = 0;
  let waitingPeak = 0;

  const remember = (i, bytes) => {
    if (inMemory + bytes.length > MEMORY_BYTES) return;
    memory.set(i, bytes);
    inMemory += bytes.length;
  };
  const has = (i) => listed.has(i) || pending.has(i) || memory.has(i);
  const kept = () => [...listed];

  /** The frame's coded bytes, a copy of the caller's own; null when it is not here or fails its digest, which drops it. */
  async function read(i) {
    const held = pending.get(i) ?? memory.get(i);
    if (held) return held.slice();
    if (!listed.has(i)) return null;
    try {
      const file = new Uint8Array(await (await (await dir.getFileHandle(String(i))).getFile()).arrayBuffer());
      const bytes = file.subarray(0, file.length - DIGEST);
      if (file.length > DIGEST && new DataView(file.buffer).getBigUint64(bytes.length) === digest(bytes)) return bytes;
    } catch {
      /* gone or unreadable: a miss, as a wrong digest is */
    }
    listed.delete(i);
    await dir.removeEntry(String(i)).catch(() => {});
    return null;
  }

  /** Keeps `bytes`, which stay the caller's to forget: never waited on by the fill; one write at a time. */
  let writing = Promise.resolve();
  function write(i, bytes) {
    if (has(i)) return writing;
    if (!onDisk) return remember(i, bytes);
    pending.set(i, bytes);
    waiting += bytes.length;
    waitingPeak = Math.max(waitingPeak, waiting);
    return (writing = writing.then(quiet).then(() => store(i, bytes)));
  }

  async function store(i, bytes) {
    /** False once `drop(i)` has run: the frame stays forgotten. */
    const current = () => pending.get(i) === bytes;
    try {
      if (!onDisk) throw new DOMException("the store is full", "QuotaExceededError");
      await freeing(top, own, () => put(i, bytes));
      if (current()) listed.add(i);
      else await dir.removeEntry(String(i)).catch(() => {});
    } catch (e) {
      onDisk &&= !full(e);
      if (!onDisk && current()) remember(i, bytes);
    } finally {
      if (current()) {
        pending.delete(i);
        waiting -= bytes.length;
      }
    }
  }

  async function put(i, bytes) {
    const sum = new Uint8Array(DIGEST);
    new DataView(sum.buffer).setBigUint64(0, digest(bytes));
    const out = await (await dir.getFileHandle(String(i), { create: true })).createWritable();
    await out.write(bytes);
    await out.write(sum);
    await out.close();
  }

  /** Forgets frame `i`, its write too if it waits. */
  async function drop(i) {
    waiting -= pending.get(i)?.length ?? 0;
    pending.delete(i);
    inMemory -= memory.get(i)?.length ?? 0;
    memory.delete(i);
    if (listed.delete(i)) await dir.removeEntry(String(i)).catch(() => {});
  }

  return { has, kept, read, write, drop, onDisk: () => onDisk, waitingPeak: () => waitingPeak };
}

/**
 * The series' directory, emptied when its manifest names another identity; `listed` gets the frames it holds. The
 * series goes last in `recent`, the directories' names in the order their series were last opened.
 */
async function seriesDir(root, name, identity, listed) {
  const coded = await root.getDirectoryHandle("coded", { create: true });
  const dir = await coded.getDirectoryHandle(name, { create: true });
  const kept = await dir.getFileHandle("manifest").then((h) => h.getFile()).then((f) => f.text(), () => null);
  if (kept !== identity) {
    for await (const name of dir.keys()) await dir.removeEntry(name);
    await freeing(root, name, async () => {
      const out = await (await dir.getFileHandle("manifest", { create: true })).createWritable();
      await out.write(identity);
      await out.close();
    });
  }
  for await (const frame of dir.keys()) if (/^\d+$/.test(frame)) listed.add(Number(frame));
  const last = async () => saveRecent(root, [...(await readRecent(root)).filter((n) => n !== name), name]);
  await freeing(root, name, last).catch(() => {});
  return dir;
}

/** Runs `write`, freeing a series but `own` each time it is refused as full; the refusal nothing frees is thrown. */
async function freeing(root, own, write) {
  for (;;) {
    try {
      return await write();
    } catch (e) {
      if (!full(e) || !(await freeOldest(root, own).catch(() => false))) throw e;
    }
  }
}

/** Removes the least recently opened series but `own`, one missing from `recent` first; false when none is removed. */
async function freeOldest(root, own) {
  const coded = await root.getDirectoryHandle("coded");
  const recent = await readRecent(root);
  const others = [];
  for await (const name of coded.keys()) if (name !== own) others.push(name);
  const [oldest] = others.sort((a, b) => recent.indexOf(a) - recent.indexOf(b));
  if (oldest === undefined) return false;
  const removed = await coded.removeEntry(oldest, { recursive: true }).then(() => true, () => false);
  if (removed) await saveRecent(root, recent.filter((n) => n !== oldest)).catch(() => {});
  return removed;
}

const readRecent = (root) =>
  root.getFileHandle("recent").then((h) => h.getFile()).then((f) => f.text()).then((t) => t.split("\n").filter(Boolean), () => []);

async function saveRecent(root, names) {
  const out = await (await root.getFileHandle("recent", { create: true })).createWritable();
  await out.write(names.join("\n"));
  await out.close();
}
