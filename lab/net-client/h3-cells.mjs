// The HTTP/3 comparison's cells, arms and void rules, apart from the browser: docs/transport/delivery-prior-art.md §8.1, §8.2's
// C3, C4, C1s and T0-T2, §8.1.1's K0-K3. WW is W again (the A/A arm); every other arm is named in those tables.

export const ARMS = {
  C0: ["W", "S"], C1: ["W", "WW", "Sf", "Se"], C2: ["W", "WW", "Sr", "Sf"],
  C3: ["W", "WW", "Sa", "Sb"], C4: ["W", "Sf", "K1", "K4", "g4"], C1s: ["Sk"],
  T0: ["W", "WS", "H2"], T1: ["W", "WW", "WS", "H2"], T2: ["W", "WW", "WS", "H2"],
  K0: ["S", "H", "W"], K1: ["W", "S", "H", "HH"], K2: ["W", "S", "H"], K3: ["W", "S", "H"],
};
export const H_ARMS = ["H", "HH"];
export const K0_FILE = "k0.bin";
export const K0_BYTES = 1200;
export const K3_PROFILES = ["clean-40", "deep-18", "none"];

/** A JSON GET on a connection of its own, closed after (null on any failure): a kept-alive harness socket would carry one
 *  block's controller into the next and fail §8.1.1's SC3. `get` is node's http(s).get. */
export function freshJson(url, get) {
  return new Promise((ok) => {
    const req = get(url, { agent: false, headers: { connection: "close" } }, (res) => {
      let body = "";
      res.setEncoding("utf8");
      res.on("data", (c) => (body += c));
      res.on("end", () => {
        try {
          ok(res.statusCode === 200 ? JSON.parse(body) : null);
        } catch {
          ok(null);
        }
      });
    });
    req.on("error", () => ok(null));
    req.setTimeout(10_000, () => req.destroy());
  });
}

/** Whether `cell` runs in lab/host/h2.sh's `segment` ({profile, kind}), null when unread; once the job has `announced` one, an
 * unread segment runs no K3. H and HH are §8.1.1's H and H′, §8.2's QUIC-less browser. */
export function cellRuns(cell, segment, announced = false) {
  if (cell !== "K3") return true;
  if (!segment) return !announced;
  return K3_PROFILES.includes(segment.profile) && segment.kind !== "stock";
}
/** The shape of §8.1 each TCP-ways cell repeats. */
export const SHAPE = { T0: "C0", T1: "C1", T2: "C2" };
export const IDLE_ASK_MS = 5000;
export const DEFAULT_CELLS = ["C0", "C1", "C2"];
export const C1X_FRAME = 37;
export const C2_FRAMES = 16;
export const C2A_FRAME = 40;
export const ASK_AFTER_MS = 2000;
export const SEEK_FRAME = 56;
export const IN_FLIGHT = { Sf: 16, K1: 1, K4: 4, g4: 4 };
const GROUP = 4;

/** C4's S requests, each with its frames' cumulative ends in its body: a GET a frame, or (g4) ranges of four frames of `all`. */
export function fillRequests(arm, manifest, frameUrl, allUrl) {
  if (arm !== "g4") {
    return [...Array(C2_FRAMES).keys()].map((i) => {
      const n = manifest.frames[i].length;
      return { url: frameUrl(i), ends: [n], frames: [{ i, start: 0, end: n }] };
    });
  }
  return [...Array(C2_FRAMES / GROUP).keys()].map((g) => {
    const parts = rangeParts(manifest, g * GROUP, g * GROUP + GROUP - 1);
    const base = manifest.frames[g * GROUP].offset;
    return { url: allUrl, range: [base, base + parts.at(-1).end - 1], ends: parts.map((p) => p.end), frames: parts };
  });
}

export function askVoid(r) {
  if (r.endedBeforeAsk) return "the fill ended before the ask";
  if (r.lateBytes > 0) return `${r.lateBytes} B of the aborted fill read after the abort`;
  if (r.rest && (r.rest.status !== 206 || !r.rest.contentRange?.startsWith(`bytes ${r.rest.from}-${r.rest.to}/`))) {
    return `the rest answered ${r.rest.status} ${r.rest.contentRange}`;
  }
  return null;
}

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

/** Why an S check is void by Resource Timing, or null: every expected request read on `protocol` (H2's `h2`, else `h3`), and
 *  after C0 on the page's connection (a new one shows a handshake between connectStart and connectEnd: §8.1 m-a). */
export function resourcesVoid(entries, expected, { reuse, protocol = "h3" }) {
  for (const name of expected) {
    const e = entries.find((x) => x.name === name);
    if (!e) return `${name}: no Resource Timing entry`;
    if (e.nextHopProtocol !== protocol) return `${name}: on ${e.nextHopProtocol || "an unknown protocol"}, not ${protocol}`;
    if (reuse && e.connectEnd > e.connectStart) return `${name}: on a new connection`;
  }
  return null;
}

/** K0's reading from one Resource Timing entry: the GET's fetchStart to responseEnd, and its connect span. */
export function coldReading(e) {
  return { ms: e.responseEnd - e.fetchStart, connectMs: e.connectEnd - e.connectStart };
}

/** K2's arrivals across its sixteen bodies, as ms after the ask, in order: the reader's stall input. */
export function arrivals(ask, streams) {
  return streams.flatMap((s) => s.chunks).map((at) => Math.round((at - ask) * 10) / 10).sort((a, b) => a - b);
}

/** ms from the ask to the last frame in hand, and to the first. */
export function reading({ ask, frames }) {
  const at = frames.map((f) => f.at);
  return { ms: Math.max(...at) - ask, frame0Ms: frames[0].at - ask };
}

/** The manifest's hashes of frames `from`..`to`, by index. */
export const hashes = (manifest, from, to = from) =>
  Object.fromEntries(manifest.frames.slice(from, to + 1).map((f, k) => [from + k, f.sha256]));
