// node client/transport/cache.test.mjs — the downloader's cache of coded frames, on a stand-in OPFS; no browser.
import { existsSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { frameFile, standInRoot } from "./opfs-stand-in.mjs";

const WASM = fileURLToPath(new URL("../decode/wasm/built/xxh3/xxh3.wasm", import.meta.url));
if (!existsSync(WASM)) {
  console.log(`SKIPPED: the downloader's cache — no ${WASM} (client/decode/wasm/build/build.sh)`);
  process.exit(0);
}
globalThis.fetch = async (url) => new Response(readFileSync(String(url).replace(/^file:\/\//, "")));
const { MEMORY_BYTES, openCache } = await import("./cache.js");
const { hasher } = await import("../decode/xxh3.js");

let failed = 0;
const check = (ok, what) => {
  if (!ok) {
    failed++;
    console.error(`FAIL ${what}`);
  }
};
const series = { key: "https://x.invalid/s", identity: "50 frames, lossy q8 g8, source 0123456789abcdef" };
const bytesOf = (i, n = 64) => Uint8Array.from({ length: n }, (_, k) => (i * 7 + k) & 255);
const same = (a, b) => a !== null && a.length === b.length && a.every((x, k) => x === b[k]);
const opened = (root, s = series) => openCache(s, { root: async () => root });

/** A frame written is listed by the next open of the series and reads back as its bytes; another identity keeps none. */
async function aReopenListsWhatWasWritten() {
  const root = standInRoot();
  const first = await opened(root);
  await first.write(3, bytesOf(3));
  const again = await opened(root);
  check(again.has(3) && same(await again.read(3), bytesOf(3)), "a reopen lists frame 3 and reads its bytes");
  const other = await opened(root, { ...series, identity: "re-ingested" });
  check(!other.has(3) && (await other.read(3)) === null, "a series of another identity keeps none of the old frames");
}
await aReopenListsWhatWasWritten();

/**
 * Two series of one host, each its own session URL (`?series=`, client/README.md §The viewer, *Several series*), opened in turn: each
 * keeps its own frames, and a reopen of either reads them locally. Mutant: the directory named by the URL's origin alone.
 */
async function twoSeriesOfOneHostKeepTheirOwnFrames() {
  const root = standInRoot();
  const a = { key: "https://h.invalid:4433/id/6131", identity: "3 frames, a" };
  const b = { key: "https://h.invalid:4433/id/6231", identity: "5 frames, b" };
  await (await opened(root, a)).write(1, bytesOf(1));
  await (await opened(root, b)).write(1, bytesOf(2));
  const [againA, againB] = [await opened(root, a), await opened(root, b)];
  check(same(await againA.read(1), bytesOf(1)), "series a reads its own frame 1 after b was opened");
  check(same(await againB.read(1), bytesOf(2)), "series b reads its own frame 1");
}
await twoSeriesOfOneHostKeepTheirOwnFrames();

/**
 * A frame's file is its coded bytes then their XXH3-64 big-endian, written from the caller's own array with no copy of
 * it. Mutant: the bytes and digest assembled in one new buffer, the parent's `store`.
 */
async function aWriteKeepsTheFormatWithoutACopy() {
  const root = standInRoot();
  const cache = await opened(root);
  const dir = await (await root.getDirectoryHandle("coded")).getDirectoryHandle(encodeURIComponent(series.key));
  const get = dir.getFileHandle.bind(dir);
  const written = [];
  dir.getFileHandle = async (name, options) => {
    const file = await get(name, options);
    const create = file.createWritable.bind(file);
    file.createWritable = async () => {
      const out = await create();
      const write = out.write;
      return Object.assign(out, { write: (d) => (written.push(d), write(d)) });
    };
    return file;
  };
  const bytes = bytesOf(9, 300).subarray(20, 280);
  await cache.write(9, bytes);
  const sum = BigInt(`0x${(await hasher()).init().update(bytes).digest("hex")}`);
  const expected = new Uint8Array(bytes.length + 8);
  expected.set(bytes);
  new DataView(expected.buffer).setBigUint64(bytes.length, sum);
  check(same((await frameFile(root, series.key, 9)).bytes, expected), "the file is the bytes then their digest, big-endian");
  check(written.some((d) => d.buffer === bytes.buffer), "the caller's bytes are written as they are, not copied");
}
await aWriteKeepsTheFormatWithoutACopy();

/** Test 5: a kept frame with one byte flipped reads as a miss and its entry is gone. Mutant: `read` skips the hash. */
async function aFlippedByteIsAMiss() {
  const root = standInRoot();
  await (await opened(root)).write(5, bytesOf(5));
  const file = await frameFile(root, series.key, 5);
  file.bytes[10] ^= 1;
  const reopened = await opened(root);
  check((await reopened.read(5)) === null, "a flipped byte reads as a miss");
  check(!reopened.has(5) && (await frameFile(root, series.key, 5).catch(() => null)) === null, "and the entry is gone");
}
await aFlippedByteIsAMiss();

/**
 * Test 6: a store filled by the series being read sends that write and the later ones to memory, deletes none of its
 * frames, and those on disk still read. Mutant: the series being read freed for its own write.
 */
async function aFullStoreKeepsLaterFramesInMemory() {
  const root = standInRoot(160);
  const cache = await opened(root);
  await cache.write(1, bytesOf(1));
  await cache.write(2, bytesOf(2));
  check(!cache.onDisk(), "the refusal turns the store to memory");
  await cache.write(3, bytesOf(3));
  check([1, 2, 3].every((i) => cache.has(i)), "the refused frame and the next are kept");
  check(same(await cache.read(1), bytesOf(1)) && same(await cache.read(2), bytesOf(2)) && same(await cache.read(3), bytesOf(3)), "each reads back");
  check((await frameFile(root, series.key, 1).catch(() => null)) !== null, "its frame on disk is not deleted");
}
await aFullStoreKeepsLaterFramesInMemory();

/**
 * A store full after two series frees, for a third, the series least recently opened, not the first created, and
 * keeps the third on disk. Mutants: no removal; the order of creation; the series being read among those freed.
 */
async function aFullStoreFreesTheLeastRecentlyOpenedSeries() {
  const root = standInRoot();
  const [a, b, c] = ["a", "b", "c"].map((n) => ({ key: `https://h.invalid/id/${n}`, identity: `2 frames, ${n}` }));
  for (const s of [a, b]) {
    const cache = await opened(root, s);
    await cache.write(1, bytesOf(1));
    await cache.write(2, bytesOf(2));
  }
  await opened(root, a);
  const third = await opened(root, c);
  root.quota = root.used() + 8;
  await third.write(1, bytesOf(1));
  await third.write(2, bytesOf(2));
  check(third.onDisk() && third.kept().length === 2, `the third series is kept on disk (${third.kept()})`);
  check((await frameFile(root, b.key, 1).catch(() => null)) === null, "the least recently opened series is gone");
  check((await opened(root, a)).kept().length === 2 && (await opened(root, c)).kept().length === 2, "the one opened since and the third keep theirs");
}
await aFullStoreFreesTheLeastRecentlyOpenedSeries();

const named = (n) => ({ key: `https://h.invalid/id/${n}`, identity: `2 frames, ${n}` });
const gone = async (root, s) => (await frameFile(root, s.key, 1).catch(() => null)) === null;
async function written(root, s, frames = [1, 2], n = 64) {
  const cache = await opened(root, s);
  for (const i of frames) await cache.write(i, bytesOf(i, n));
}

/** A store left full by one series frees it for a new series' manifest, and the new series is on disk. Mutant: the manifest's write not freeing. */
async function aFullOpenFreesForTheManifest() {
  const root = standInRoot();
  const [a, c] = ["a", "c"].map(named);
  await written(root, a);
  root.quota = root.used();
  const cache = await opened(root, c);
  await cache.write(1, bytesOf(1));
  check(cache.onDisk() && cache.kept().length === 1, `the new series is on disk (on disk ${cache.onDisk()}, kept ${cache.kept()})`);
  check(await gone(root, a), "the other series is freed");
}
await aFullOpenFreesForTheManifest();

/**
 * An open whose `recent` is refused as full frees the least recently opened other series and still goes last, so the
 * next series freed is the older one, not the one just opened. Mutant: the `recent` write not freeing.
 */
async function aFullOpenStillGoesLast() {
  const root = standInRoot();
  const [a, b, c, d] = ["a", "b", "c", "d"].map(named);
  await written(root, a);
  await written(root, b);
  root.quota = root.used() + 30;
  await opened(root, c);
  check(await gone(root, a), "the refused `recent` frees the least recently opened series");
  root.quota = Infinity;
  const last = await opened(root, d);
  root.quota = root.used() + 8;
  await last.write(1, bytesOf(1));
  check(await gone(root, b), "the next full write frees the older series");
  check((await (await root.getDirectoryHandle("coded")).getDirectoryHandle(encodeURIComponent(c.key)).catch(() => null)) !== null, "not the one opened before it");
}
await aFullOpenStillGoesLast();

/** A directory in `coded/` that `recent` does not name is freed before any series it names. Mutant: such a directory sorted last. */
async function anUnlistedDirectoryIsFreedFirst() {
  const root = standInRoot();
  const [a, b, c] = ["a", "b", "c"].map(named);
  await written(root, a);
  await written(root, b);
  const stray = await (await root.getDirectoryHandle("coded")).getDirectoryHandle("stray", { create: true });
  const out = await (await stray.getFileHandle("1", { create: true })).createWritable();
  await out.write(bytesOf(0, 100));
  await out.close();
  const cache = await opened(root, c);
  root.quota = root.used() + 8;
  await cache.write(1, bytesOf(1));
  check(cache.kept().length === 1, "the write lands");
  check((await (await root.getDirectoryHandle("coded")).getDirectoryHandle("stray").catch(() => null)) === null, "the unlisted directory is freed");
  check(!(await gone(root, a)) && !(await gone(root, b)), "the listed series are kept");
}
await anUnlistedDirectoryIsFreedFirst();

/** A write that needs two series freed frees both and lands on disk. Mutant: one series freed a write. */
async function oneWriteFreesTwoSeries() {
  const root = standInRoot();
  const [a, b, c] = ["a", "b", "c"].map(named);
  await written(root, a, [1], 40);
  await written(root, b, [1], 40);
  const cache = await opened(root, c);
  root.quota = root.used() + 8;
  await cache.write(1, bytesOf(1, 150));
  check(cache.onDisk() && cache.kept().length === 1, `the write lands on disk (on disk ${cache.onDisk()}, kept ${cache.kept()})`);
  check((await gone(root, a)) && (await gone(root, b)), "both series are freed");
}
await oneWriteFreesTwoSeries();

/** Test 7: OPFS refused at open serves from memory, which keeps no frame past MEMORY_BYTES. Mutant: no bound. */
async function noStoreKeepsOneSeriesInMemory() {
  const cache = await openCache(series, { root: async () => Promise.reject(new DOMException("no OPFS here", "SecurityError")) });
  check(!cache.onDisk(), "OPFS refused, the cache is memory");
  await cache.write(0, bytesOf(0));
  check(same(await cache.read(0), bytesOf(0)), "a frame kept in memory reads back");
  const half = MEMORY_BYTES / 2;
  await cache.write(1, new Uint8Array(half));
  await cache.write(2, new Uint8Array(half));
  check(cache.has(1) && !cache.has(2), `a frame past ${MEMORY_BYTES} bytes is not kept`);
}
await noStoreKeepsOneSeriesInMemory();

/** Test 8: a frame read while its write is in flight is read from the pending copy. Mutant: no pending copy. */
async function aWriteInFlightIsRead() {
  const cache = await opened(standInRoot());
  const writing = cache.write(4, bytesOf(4));
  check(cache.has(4) && same(await cache.read(4), bytesOf(4)), "frame 4 reads while its write is in flight");
  await writing;
}
await aWriteInFlightIsRead();

/**
 * Keep-ahead's rule 4: a frame dropped while its write waits is not kept, and one on disk is removed. Mutants: a
 * write lands after its drop; drop leaves the file. ask-model.md §12.1
 */
async function aDroppedFrameIsGone() {
  const root = standInRoot();
  const open = Promise.withResolvers();
  const cache = await openCache(series, { root: async () => root, quiet: () => open.promise });
  const writing = cache.write(6, bytesOf(6));
  check(cache.waitingPeak() === 64, `its bytes wait for the write (${cache.waitingPeak()})`);
  await cache.drop(6);
  open.resolve();
  await writing;
  check(!cache.has(6) && (await frameFile(root, series.key, 6).catch(() => null)) === null, "a frame dropped while its write waits is not kept");
  await cache.write(7, bytesOf(7));
  await cache.drop(7);
  check(!cache.has(7) && (await frameFile(root, series.key, 7).catch(() => null)) === null, "a frame on disk is removed");
}
await aDroppedFrameIsGone();

/** A cache on `root` whose write of frame 6 is dropped while it is on disk; `hold()` then holds later writes. */
async function racedDrop(root) {
  let held = Promise.resolve();
  const gate = Promise.withResolvers();
  const cache = await openCache(series, { root: async () => root, quiet: () => held });
  const dir = await (await root.getDirectoryHandle("coded")).getDirectoryHandle(encodeURIComponent(series.key));
  const get = dir.getFileHandle.bind(dir);
  dir.getFileHandle = async (name, options) => (name === "6" && options?.create && (await gate.promise), get(name, options));
  const writing = cache.write(6, bytesOf(6));
  await new Promise((r) => setTimeout(r, 0));
  await cache.drop(6);
  gate.resolve();
  await writing;
  return Object.assign(cache, { hold: () => (held = new Promise(() => {})) });
}

/**
 * A frame dropped while its write is on disk is not listed and its file is removed, and its bytes leave the waiting
 * count once; one that fills the store is not kept in memory. Mutants: each `current()` check removed.
 */
async function aDropRacingAWriteWins() {
  const root = standInRoot();
  const cache = await racedDrop(root);
  check(!cache.has(6) && (await frameFile(root, series.key, 6).catch(() => null)) === null, "a frame dropped while its write is on disk is not kept");
  cache.hold();
  cache.write(7, bytesOf(7));
  cache.write(8, bytesOf(8));
  check(cache.waitingPeak() === 128, `a dropped write leaves the waiting count once (${cache.waitingPeak()})`);
  const full = await racedDrop(standInRoot(50));
  check(!full.has(6) && full.onDisk() === false, "a frame dropped while its write fills the store is not kept in memory");
}
await aDropRacingAWriteWins();

/**
 * A frame dropped while its write is on disk, whose file the store then refuses to remove: the frame stays forgotten,
 * the store stays on disk and keeps the next frame there. Mutant: a refused remove taking the store off disk.
 */
async function aRefusedRemoveKeepsTheStore() {
  const root = standInRoot();
  const gate = Promise.withResolvers();
  const cache = await opened(root);
  const dir = await (await root.getDirectoryHandle("coded")).getDirectoryHandle(encodeURIComponent(series.key));
  const get = dir.getFileHandle.bind(dir);
  dir.getFileHandle = async (name, options) => (name === "6" && options?.create && (await gate.promise), get(name, options));
  dir.removeEntry = async () => { throw new DOMException("the stand-in refused", "NoModificationAllowedError"); };
  const writing = cache.write(6, bytesOf(6));
  await new Promise((r) => setTimeout(r, 0));
  await cache.drop(6);
  gate.resolve();
  await writing;
  check(!cache.has(6) && cache.onDisk(), `the dropped frame is forgotten and the store stays on disk (has ${cache.has(6)}, on disk ${cache.onDisk()})`);
  await cache.write(7, bytesOf(7));
  check(cache.kept().includes(7) && same(await cache.read(7), bytesOf(7)), "the next frame is kept on disk");
}
await aRefusedRemoveKeepsTheStore();

console.log(failed ? `${failed} failed` : "the downloader's cache: a reopen, two series of one host, the file's format without a copy, a flipped byte, a full store, the oldest series freed, a full open, an unlisted directory, two freed for one write, no store, a write in flight, its room, a drop, a drop racing a write, a refused remove: ok");
process.exit(failed ? 1 : 0);
