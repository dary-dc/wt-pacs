// The HTTP/3 comparison's cells, arms and void rules, apart from the browser: docs/transport/delivery-prior-art.md §8.1.
// WW is W again (the A/A arm); Sf, Sr and Se are S as one GET of the whole file or a GET a frame, one range, and the element.

export const ARMS = { C0: ["W", "S"], C1: ["W", "WW", "Sf", "Se"], C2: ["W", "WW", "Sr", "Sf"] };
export const C1X_FRAME = 37;
export const C2_FRAMES = 16;
export const C2A_FRAME = 40;

/** Frames `from`..`to` of a manifest as parts of one body that starts at frame `from`'s offset. */
export function rangeParts(manifest, from, to) {
  const base = manifest.frames[from].offset;
  return manifest.frames.slice(from, to + 1).map((f, k) => ({ i: from + k, start: f.offset - base, end: f.offset + f.length - base }));
}

/** The MP4's samples as parts of its whole body, one a frame. */
export const mp4Parts = (mp4) => mp4.samples.map((s, i) => ({ i, start: s.end - s.length, end: s.end }));

/** Why these frames are void, or null: each expected index present, in hand, and its SHA-256 the manifest's. */
export function framesVoid(frames, hashes) {
  for (const [i, sha256] of Object.entries(hashes)) {
    const f = frames.find((x) => x.i === Number(i));
    if (!f?.at) return `frame ${i} not in hand`;
    if (f.sha256 !== sha256) return `frame ${i} off its hash`;
  }
  return null;
}

/** Why an S check is void by Resource Timing, or null: every expected request read on `h3`, and after C0 on the page's
 *  connection (a new one shows a handshake between connectStart and connectEnd: §8.1 m-a). */
export function resourcesVoid(entries, expected, { reuse }) {
  for (const name of expected) {
    const e = entries.find((x) => x.name === name);
    if (!e) return `${name}: no Resource Timing entry`;
    if (e.nextHopProtocol !== "h3") return `${name}: on ${e.nextHopProtocol || "an unknown protocol"}, not h3`;
    if (reuse && e.connectEnd > e.connectStart) return `${name}: on a new connection`;
  }
  return null;
}

/** ms from the ask to the last frame in hand, and to the first. */
export function reading({ ask, frames }) {
  const at = frames.map((f) => f.at);
  return { ms: Math.max(...at) - ask, frame0Ms: frames[0].at - ask };
}

/** The manifest's hashes of frames `from`..`to`, by index. */
export const hashes = (manifest, from, to = from) =>
  Object.fromEntries(manifest.frames.slice(from, to + 1).map((f, k) => [from + k, f.sha256]));
