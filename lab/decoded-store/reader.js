// DW's reader worker: a frame read from the decoded store and checked here, its samples transferred. cache-options.md §8.6.
import { hasher } from "/client/decode/xxh3.js";
import { openDir, readFrame } from "./arm.js";

const xxh3 = hasher();
const dirs = new Map();

onmessage = async ({ data: { i, key } }) => {
  const h = await xxh3;
  if (!dirs.has(key)) dirs.set(key, openDir(() => navigator.storage.getDirectory(), key));
  try {
    const r = await readFrame(await dirs.get(key), i, (b) => h.init().update(b).digest("hex"));
    postMessage({ i, ...r }, [r.pixels]);
  } catch {
    postMessage({ i, ok: false });
  }
};
