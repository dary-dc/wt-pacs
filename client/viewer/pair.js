/** An optimal-quality series and the HTJ2K series its exact frames come from: client/README.md §Optimal quality, exact on request */
import { CUT_DEPTH } from "../decode/depth-cut.js";
import { idSegment } from "./dial-link.js";

/** Where the exact series of `meta` is described, or null when `meta` is not an optimal-quality series; a malformed one, or lossless AV1, is refused by name. */
export function pairOf(meta) {
  if (meta.lossy === undefined && meta.codec === "av1") throw new Error('refused: a lossless AV1 series (codec "av1" without "lossy"), decoded in the lab only');
  if (meta.lossy === undefined) return null;
  const { q, g, depth, bitsStored } = meta.lossy ?? {};
  if (meta.codec !== "av1") throw new Error(`refused: an optimal-quality series of codec ${JSON.stringify(meta.codec)} — av1`);
  if (![q, g, depth].every(Number.isInteger) || g < 1 || depth < 8) {
    throw new Error(`refused: lossy ${JSON.stringify(meta.lossy)} — whole q, g ≥ 1 and depth ≥ 8`);
  }
  if (bitsStored !== undefined && !(depth === CUT_DEPTH && bitsStored > CUT_DEPTH && bitsStored <= 16 && bitsStored === meta.bitsStored)) {
    throw new Error(`refused: a depth cut ${JSON.stringify(meta.lossy)} of bitsStored ${meta.bitsStored} — depth ${CUT_DEPTH} from the series' bitsStored, over ${CUT_DEPTH}`);
  }
  const id = meta.exactSeries;
  if (typeof id !== "string" || !/^[\w.-]+$/.test(id) || /^\.\.?$/.test(id)) throw new Error(`refused: exactSeries ${JSON.stringify(id)} — a series id`);
  return { id, metadata: `/series/${id}/metadata` };
}

export function withExact(url, meta) {
  const id = meta.exactSeries;
  if (typeof id !== "string") return url;
  const segment = new URL(url).pathname.startsWith("/id/") ? idSegment(id) : id;
  return `${url}${url.includes("?") ? "&" : "?"}exact=${encodeURIComponent(segment)}`;
}

/** What the controller reads the exact frame through: the optimal-quality series' own. */
const READ_AS = ["photometric", "rescale", "perFrame"];
const wholeDigests = (frames, n) => Array.isArray(frames) && frames.length === n && frames.every((d) => /^[0-9a-f]{16}$/.test(d));

/** Refuses an exact series that is not this optimal-quality series' source, or that could never show a frame as lossless. */
export function checkPair(optimal, exact) {
  const readOtherwise = READ_AS.find((k) => JSON.stringify(exact[k]) !== JSON.stringify(optimal[k]));
  const why = (exact.codec ?? "htj2k") !== "htj2k" || exact.lossy !== undefined ? "is not an HTJ2K series"
    : exact.frameCount !== optimal.frameCount ? `has ${exact.frameCount} frames, not ${optimal.frameCount}`
    : exact.width !== optimal.width || exact.height !== optimal.height ? `is ${exact.width}×${exact.height}, not ${optimal.width}×${optimal.height}`
    : exact.bitsStored !== optimal.bitsStored ? `has bitsStored ${exact.bitsStored}, not ${optimal.bitsStored}`
    : exact.signed !== optimal.signed ? `is signed ${exact.signed}, not ${optimal.signed}`
    : readOtherwise ? `is read otherwise: its ${readOtherwise} differs`
    : !/^[0-9a-f]{16}$/.test(optimal.sourceFingerprint) || exact.sourceFingerprint !== optimal.sourceFingerprint ? `is not shown to be of this source: sourceFingerprint ${exact.sourceFingerprint}, not ${optimal.sourceFingerprint}`
    : exact.digests?.algorithm !== "xxh3-64" ? "has no xxh3-64 frame digests, so no frame of it could be shown as lossless"
    : !wholeDigests(exact.digests.frames, exact.frameCount) ? `has no 16-hex digest for each of its ${exact.frameCount} frames, so not every frame could be shown as lossless`
    : null;
  if (why) throw new Error(`refused: exact series ${JSON.stringify(optimal.exactSeries)} ${why}`);
}

/** The three deliveries, `?delivery=`: the AV1 view first (the default), the exact series only, a resolution preview first. client/README.md §Deliveries */
export const DELIVERIES = ["view", "exact", "level"];

/** Where `delivery` of the served optimal-quality series `meta` is served, or null for the view itself; refused by name where it cannot be. */
export function deliveryOf(meta, delivery) {
  if (!DELIVERIES.includes(delivery)) throw new Error(`refused: delivery ${JSON.stringify(delivery)} — ${DELIVERIES.join(", ")}`);
  if (delivery === "view") return null;
  const p = pairOf(meta);
  if (!p) throw new Error(`refused: delivery ${delivery} of a series that is not an AV1 view, whose exactSeries names it`);
  const id = delivery === "exact" ? p.id : `${p.id}-level`;
  return { id, metadata: `/series/${id}/metadata`, transport: `/wt/${id}/dev-transport.json` };
}

/**
 * The level a level series of `level` is shown at on a canvas of `screen` device pixels: its own, where the frame
 * shrinks onto the screen by 2^level or more, so the painter only scales down; else 0, the exact series. ADR resolution-fitting §8.2
 */
export function levelOn({ width, height }, screen, level) {
  const shrink = Math.max(width / screen.width, height / screen.height);
  return 2 ** level <= shrink ? level : 0;
}

