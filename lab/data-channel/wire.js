/** What the page and its peer share: a frame's bytes and the offers' relay (signalling.py). */
export const FRAME_BYTES = 102400;

/** Frame `i`: its index as a big-endian u32, then `i & 255` to the end. */
export function frame(i) {
  const b = new Uint8Array(FRAME_BYTES).fill(i & 255);
  new DataView(b.buffer).setUint32(0, i);
  return b;
}

/** The index of a whole frame, or -1 for bytes that are not one. */
export function frameIndex(buffer) {
  if (buffer.byteLength !== FRAME_BYTES) return -1;
  const b = new Uint8Array(buffer);
  const i = new DataView(buffer).getUint32(0);
  for (let k = 4; k < FRAME_BYTES; k++) if (b[k] !== (i & 255)) return -1;
  return i;
}

/** Resolves when ICE has gathered, or after `ms`: the description then carries what it has. */
export function gathered(pc, ms) {
  if (pc.iceGatheringState === "complete") return Promise.resolve();
  return new Promise((resolve) => {
    const done = () => { if (pc.iceGatheringState === "complete") { clearTimeout(limit); resolve(); } };
    const limit = setTimeout(() => { pc.removeEventListener("icegatheringstatechange", done); resolve(); }, ms);
    pc.addEventListener("icegatheringstatechange", done);
  });
}

export const relay = (base) => ({
  post: (path, body) => fetch(base + path, { method: "POST", body, headers: { "Content-Type": "text/plain" } }),
  get: (path) => fetch(base + path, { cache: "no-store" }),
});
