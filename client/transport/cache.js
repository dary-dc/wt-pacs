/** The downloader's cache of coded frames: a file a frame in OPFS, memory where OPFS refuses. docs/client/evidence/cache-plan.md §11.6 */
import { hasher } from "../decode/xxh3.js";

/** Coded bytes kept in memory where OPFS refuses: one series. */
export const MEMORY_BYTES = 256 * 2 ** 20;
/** Bytes of a frame's file after its coded bytes: their XXH3-64, big-endian. */
const DIGEST = 8;

const full = (e) => e?.name === "QuotaExceededError" || e?.name === "NS_ERROR_FILE_NO_DEVICE_SPACE";

/**
 * `key` names the series' directory; `identity`, a string, its contents: a different identity drops what is kept.
 * Nothing is evicted; a full store keeps later frames in memory. Each write to disk waits for `quiet()`; `root` is a
 * test's stand-in for OPFS.
 */
export async function openCache({ key, identity }, { quiet = async () => {}, root = () => navigator.storage.getDirectory() } = {}) {
  const xxh3 = await hasher();
  const digest = (bytes) => BigInt(`0x${xxh3.init().update(bytes).digest("hex")}`);
  const listed = new Set();
  const pending = new Map();
  const memory = new Map();
  let inMemory = 0;
  const named = String(digest(new TextEncoder().encode(identity)));
  const dir = await Promise.resolve().then(root).then((r) => seriesDir(r, key, named, listed)).catch(() => null);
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
  // Called once, at the open, before any write: what an earlier visit left is all there is.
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
      const file = new Uint8Array(bytes.length + DIGEST);
      file.set(bytes);
      new DataView(file.buffer).setBigUint64(bytes.length, digest(bytes));
      const out = await (await dir.getFileHandle(String(i), { create: true })).createWritable();
      await out.write(file);
      await out.close();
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

  /** Forgets frame `i`, its write too if it waits. */
  async function drop(i) {
    waiting -= pending.get(i)?.length ?? 0;
    pending.delete(i);
    inMemory -= memory.get(i)?.length ?? 0;
    memory.delete(i);
    if (listed.delete(i)) await dir.removeEntry(String(i)).catch(() => {});
  }

  /** Bytes the store can still take: unbounded on disk, else what memory has left. */
  const room = () => (onDisk ? Infinity : MEMORY_BYTES - inMemory);

  return { has, kept, read, write, drop, room, onDisk: () => onDisk, waitingPeak: () => waitingPeak };
}

/** The series' directory, emptied when its manifest names another identity; `listed` gets the frames it holds. */
async function seriesDir(root, key, identity, listed) {
  const coded = await root.getDirectoryHandle("coded", { create: true });
  const dir = await coded.getDirectoryHandle(encodeURIComponent(key), { create: true });
  const kept = await dir.getFileHandle("manifest").then((h) => h.getFile()).then((f) => f.text(), () => null);
  if (kept !== identity) {
    for await (const name of dir.keys()) await dir.removeEntry(name);
    const out = await (await dir.getFileHandle("manifest", { create: true })).createWritable();
    await out.write(identity);
    await out.close();
  }
  for await (const name of dir.keys()) if (/^\d+$/.test(name)) listed.add(Number(name));
  return dir;
}
