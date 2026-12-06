// One fault for one frame, read from the decoder worker's query: lab/faultbench/README.md
import { hasher } from "/client/decode/xxh3.js";

const q = new URLSearchParams(self.location.search);
const fault = q.get("fault");
const at = Number(q.get("at"));
// Before av1.js looks for it, so the AV1 arm can be held to dav1d-WASM.
if (q.get("webcodecs") === "off") delete self.VideoDecoder;
/** The coded-bytes digests the cells 1 and 2 arm checks before every decode: a design not built, simulated here. */
const coded = q.get("coded") ? fetch(q.get("coded")).then((r) => r.json()) : null;
const xxh3 = coded && hasher();
let calls = 0;
const tell = (what) => q.get("post") && fetch(q.get("post"), { method: "POST", body: JSON.stringify({ index: at, call: calls, ...what }) }).catch(() => {});

/** Frame `at`'s coded bytes as the fault leaves them: a byte flipped (the store), or half of them (a short frame). */
function damaged(bytes) {
  if (fault === "truncate" || fault === "hang-damaged") return bytes.subarray(0, bytes.length >> 1);
  if (fault !== "flip-coded") return bytes;
  const copy = bytes.slice();
  copy[Number(q.get("byte") ?? copy.length >> 1)] ^= 0x10;
  return copy;
}

/** `decode(bytes, unit, avoid, out)` as it is, but for frame `at`; the first decode is the one with no route to avoid. */
export const inject = (decode) => async (bytes, unit, avoid, out) => {
  if (unit?.index !== at) return decode(bytes, unit, avoid, out);
  calls += 1;
  tell({ fault, avoid: avoid ?? null });
  const given = damaged(bytes);
  if (coded) {
    const want = (await coded)[at];
    const got = (await xxh3).init().update(given).digest("hex");
    if (got !== want) throw new Error(`coded bytes ${got}, not ${want}: the bytes, not the decoder`);
  }
  if (fault === "hang" || fault === "hang-damaged") return new Promise(() => {});
  if (fault === "throw") throw new Error("faultbench: the decoder threw");
  const r = await decode(given, unit, avoid, out);
  if (fault === "sample-always" || (fault === "sample" && avoid == null)) new Uint8Array(r.pixels)[0] ^= 1;
  return r;
};
