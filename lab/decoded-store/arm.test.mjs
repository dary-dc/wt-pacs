// The decoded store's arm against the tip's FrameStore with D's edits, on a stand-in for OPFS.
//   TREE=<the tip's checkout> node --test lab/decoded-store/arm.test.mjs
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { test } from "node:test";
import { attach } from "./arm.js";
import { patched } from "./patch.mjs";

const TREE = path.resolve(process.env.TREE || ".");
const SOURCES = Object.fromEntries(["client/view/controller.js", "client/view/store.js", "client/view/view-worker.js", "client/viewer/viewer.js"]
  .map((f) => [f, readFileSync(path.join(TREE, f), "utf8")]));
const storeFile = path.join(mkdtempSync(path.join(os.tmpdir(), "arm-test-")), "store.js");
writeFileSync(storeFile, patched(SOURCES, { arm: { readers: 1, key: "k", module: "/m" } })["client/view/store.js"]);
const { FrameStore } = await import(storeFile);

/** OPFS's directory and file handles, as far as the arm uses them; `files` by name, Uint8Array each. */
function opfs(files = new Map()) {
  const file = (bytes) => ({
    slice: (a, b) => ({ text: async () => new TextDecoder().decode(bytes.slice(a, b)), arrayBuffer: async () => bytes.slice(a, b).buffer }),
  });
  const dir = {
    files,
    getDirectoryHandle: async () => dir,
    getFileHandle: async (name, { create } = {}) => {
      if (!create && !files.has(name)) throw new DOMException("gone", "NotFoundError");
      return {
        getFile: async () => file(files.get(name)),
        createWritable: async () => {
          const parts = [];
          return { write: async (p) => void parts.push(new Uint8Array(p)), close: async () => void files.set(name, new Uint8Array(Buffer.concat(parts))) };
        },
      };
    },
    removeEntry: async (name) => void files.delete(name),
    keys: async function* () { yield* files.keys(); },
  };
  return dir;
}

const digest = (b) => String(b.reduce((s, x) => (s * 31 + x) >>> 0, 7));
let clock = 0;
const now = () => ++clock;
const tick = () => new Promise((ok) => setTimeout(ok, 0));
const settle = async () => { for (let k = 0; k < 50; k++) await tick(); };

/** A controller over the store: `budget` frames held, `n` frames; the downloader records what it is sent. */
async function rig({ budget = 4, n = 10, readers = 1, files } = {}) {
  const dir = opfs(files);
  const store = new FrameStore({ arrived: () => {}, budget, frames: n });
  const sent = [];
  store.downloader = { want: (m) => sent.push([...m]) };
  const taken = [];
  const controller = {
    store, decodeFirst: n, order: [],
    want() { return this.order; },
    take(f) { taken.push(f); store.put(f.frameIndex, { info: f.info }); },
  };
  const arm = await attach(controller, { readers, key: "k", n }, { root: async () => dir, digest, now });
  globalThis.__arm = arm;
  const frame = (i) => ({ info: { width: 2, height: 1, bits: 8, pixels: new Uint8Array([i, i + 1]).buffer, stamps: { decodeEnd: 1 } } });
  return { dir, store, sent, taken, controller, arm, frame };
}

test("each held view frame is written, after the one in progress the one the store lets go first", async () => {
  const { dir, store, arm, frame } = await rig();
  store.near = 0;
  for (const i of [0, 1, 2]) store.put(i, frame(i));
  await settle();
  assert.deepEqual([...dir.files.keys()], ["0", "2", "1"]);
  assert.equal(arm.stats().letGoUnwritten, 0);
});

test("a frame let go before its write is counted unwritten; one written is not", async () => {
  const { store, arm, frame } = await rig({ budget: 2 });
  store.near = 0;
  store.put(0, frame(0));
  await settle();
  store.put(5, frame(5));
  store.put(6, frame(6));
  store.put(1, frame(1));
  const s = arm.stats();
  assert.equal(s.letGo, 2);
  assert.equal(s.letGoUnwritten, 1, "6 was let go unwritten while 5 was being written");
});

test("misses the store holds are read there, in the want's order, and never sent to the downloader", async () => {
  const files = new Map();
  const first = await rig({ files });
  for (const i of [3, 4]) first.store.put(i, first.frame(i));
  await settle();
  const { store, sent, taken } = await rig({ files });
  store.want([4, 3, 5]);
  assert.deepEqual(sent.at(-1), [5]);
  await settle();
  assert.deepEqual(taken.map((f) => f.frameIndex), [4, 3]);
  assert.deepEqual([...new Uint8Array(store.get(3).info.pixels)], [3, 4]);
  assert.ok(taken[0].info.stamps.storeRead > taken[0].info.stamps.ask);
});

test("a read whose samples fail their digest is dropped and its frame asked of the downloader", async () => {
  const files = new Map();
  const first = await rig({ files });
  first.store.put(3, first.frame(3));
  await settle();
  files.get("3")[files.get("3").length - 1] ^= 1;
  const { store, sent, taken, controller, arm } = await rig({ files });
  controller.order = [3];
  store.want([3]);
  assert.deepEqual(sent.at(-1), []);
  await settle();
  assert.equal(taken.length, 0);
  assert.equal(files.has("3"), false);
  assert.deepEqual(sent.at(-1), [3]);
  assert.equal(arm.stats().refused, 1);
});

test("readers bounds the reads in flight", async () => {
  for (const readers of [1, 3]) {
    const files = new Map();
    const first = await rig({ files, budget: 8 });
    for (const i of [0, 1, 2, 3, 4]) first.store.put(i, first.frame(i));
    await settle();
    const { store, dir } = await rig({ files, readers, budget: 8 });
    let inFlight = 0, most = 0;
    const get = dir.getFileHandle;
    dir.getFileHandle = async (...a) => {
      most = Math.max(most, ++inFlight);
      const h = await get(...a);
      return { ...h, getFile: async () => (await tick(), inFlight--, h.getFile()) };
    };
    store.want([0, 1, 2, 3, 4]);
    await settle();
    assert.equal(most, readers);
  }
});

test("every edit holds once on the tip, and a text the tip no longer holds stops the run", () => {
  for (const o of [{}, { arm: { readers: 3, key: "k", module: "/m", worker: "/w" }, budgetMiB: 1024, start: 25 }]) assert.ok(patched(SOURCES, o));
  const moved = { ...SOURCES, "client/view/store.js": SOURCES["client/view/store.js"].replace("  near = 0;\n", "  near = 1;\n") };
  assert.throws(() => patched(moved, { start: 25 }), /no longer holds once/);
});
