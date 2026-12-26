// node client/viewer/pair.test.mjs — an optimal-quality series paired with its exact series, and every malformed pair refused by name.
import assert from "node:assert/strict";
import { cutShift } from "../decode/depth-cut.js";
import { checkPair, deliveryOf, levelOn, pairOf, withExact } from "./pair.js";

const source = { frameCount: 3, width: 4, height: 2, bitsStored: 10, signed: false, sourceFingerprint: "00000000f00df00d" };
const optimal = { ...source, codec: "av1", lossy: { q: 30, g: 8, depth: 10 }, exactSeries: "1.2.840.5" };
const exact = { ...source, digests: { algorithm: "xxh3-64", frames: ["0123456789abcdef", "123456789abcdef0", "23456789abcdef01"] } };

/** A series without `lossy` is not paired: today's path, untouched. */
assert.equal(pairOf({ frameCount: 3 }), null);
assert.equal(pairOf({ frameCount: 3, codec: "htj2k" }), null);

/** An AV1 series without `lossy` is lossless AV1, the lab's: refused by name before anything is fetched or decoded. */
assert.throws(() => pairOf({ frameCount: 3, codec: "av1" }), /refused: a lossless AV1 series \(codec "av1" without "lossy"\), decoded in the lab only/);

/** An optimal-quality series names where its exact series' metadata is served, by its id. */
assert.deepEqual(pairOf(optimal), { id: "1.2.840.5", metadata: "/series/1.2.840.5/metadata" });

/** An optimal-quality series that is not AV1, has a malformed `lossy`, or names no exact series by a plain id is refused. */
for (const [bad, why] of [
  [{ codec: "htj2k" }, /codec "htj2k"/],
  [{ lossy: { q: 30, g: 0, depth: 10 } }, /g ≥ 1/],
  [{ lossy: { q: 30, depth: 10 } }, /g ≥ 1/],
  [{ lossy: null }, /lossy null/],
  [{ exactSeries: undefined }, /exactSeries undefined/],
  [{ exactSeries: "../x" }, /exactSeries "\.\.\/x"/],
]) assert.throws(() => pairOf({ ...optimal, ...bad }), why);

/**
 * The view's dial URL names the exact series from the view's metadata alone, in the coding of the view's own path: a
 * static host's `/id/` segment is the id's bytes in hex, a tree's coded UID is itself. With every fetch held unsettled it
 * is already a URL, not a promise, so the dial waits for neither of the pair's fetches.
 */
{
  const held = globalThis.fetch;
  globalThis.fetch = () => new Promise(() => {});
  const view = { ...optimal, exactSeries: "EXAC" };
  assert.equal(withExact("https://h:4433/TOMG/TOMG", view), "https://h:4433/TOMG/TOMG?exact=EXAC");
  assert.equal(withExact("https://h:4433/TOMG/TOMG?digest=ab", view), "https://h:4433/TOMG/TOMG?digest=ab&exact=EXAC");
  assert.equal(withExact("https://h:4433/id/62312d7138", { ...optimal, exactSeries: "b1" }), "https://h:4433/id/62312d7138?exact=6231");
  assert.equal(withExact("https://h:4433/TOMG/TOMG", { frameCount: 3 }), "https://h:4433/TOMG/TOMG", "no pair: the view alone");
  globalThis.fetch = held;
}

/** The exact series must be HTJ2K, of the same source, and carry the digests a "Lossless" label needs. */
checkPair(optimal, exact);
assert.throws(() => checkPair({ ...optimal, sourceFingerprint: undefined }, exact), /not shown to be of this source/);
assert.throws(() => checkPair({ ...optimal, sourceFingerprint: "f00d" }, { ...exact, sourceFingerprint: "f00d" }), /not shown to be of this source/);
for (const [bad, why] of [
  [{ codec: "av1" }, /not an HTJ2K series/],
  [{ lossy: { q: 1, g: 1, depth: 8 } }, /not an HTJ2K series/],
  [{ frameCount: 4 }, /4 frames, not 3/],
  [{ width: 5 }, /is 5×2, not 4×2/],
  [{ height: 3 }, /is 4×3, not 4×2/],
  [{ bitsStored: 12 }, /bitsStored 12, not 10/],
  [{ signed: true }, /signed true, not false/],
  [{ sourceFingerprint: "00000000beefbeef" }, /this source: sourceFingerprint 00000000beefbeef, not 00000000f00df00d/],
  [{ sourceFingerprint: undefined }, /this source: sourceFingerprint undefined/],
  [{ framesSha256: "f00d", sourceFingerprint: undefined }, /this source: sourceFingerprint undefined/],
  [{ digests: undefined }, /no xxh3-64 frame digests/],
  [{ digests: { algorithm: "sha256", frames: [] } }, /no xxh3-64 frame digests/],
]) assert.throws(() => checkPair(optimal, { ...exact, ...bad }), why);

/** A depth cut is 10-bit codes of the series' own bitsStored, over 10: its shift is D − 10, and a lossy form uncut is 0. */
const cut = { ...optimal, bitsStored: 12, lossy: { q: 8, g: 16, depth: 10, bitsStored: 12 } };
assert.equal(pairOf(cut).id, "1.2.840.5");
assert.equal(cutShift(cut), 2);
assert.equal(cutShift({ ...cut, bitsStored: 16, lossy: { ...cut.lossy, bitsStored: 16 } }), 6);
assert.equal(cutShift(optimal), 0);
assert.equal(cutShift({ frameCount: 3 }), 0);

/** A D ≤ 10 series is never cut, and a cut not to 10 bits or not of the series' bitsStored is refused. */
for (const [bad, why] of [
  [{ bitsStored: 10, lossy: { ...cut.lossy, bitsStored: 10 } }, /over 10/],
  [{ bitsStored: 9, lossy: { ...cut.lossy, bitsStored: 9 } }, /over 10/],
  [{ lossy: { ...cut.lossy, depth: 12 } }, /depth 10/],
  [{ lossy: { ...cut.lossy, bitsStored: 14 } }, /bitsStored 12/],
  [{ bitsStored: 17, lossy: { ...cut.lossy, bitsStored: 17 } }, /depth cut/],
]) assert.throws(() => pairOf({ ...cut, ...bad }), why);

/** A known gap: its claim fails on today's code and prints so; once it holds, this throws until the mark is removed. */
function knownGap(claim, why, f) {
  try { f(); } catch (e) { console.log(`known gap: ${claim} — ${why} (${e.message})`); return; }
  throw new Error(`gap closed: ${claim} holds; make it an assertion`);
}

/** F1 (docs/reviews/ingest-oq.md §6): an exact series served by its PCS-coded UIDs, `<Study>/<Series>` as the server parses
 * the name (server/src/media/series_tree.rs `SeriesName::parse`). "1.2.3" codes as TOMG and "1.2.999" as TON~x0 (docs/ingest/contract.md §The layout). */
const F1 = "pairOf's /^[\\w.-]+$/ is not the serving grammar";
knownGap("pairOf admits a coded UID with ~", F1, () => assert.equal(pairOf({ ...optimal, exactSeries: "TON~x0" }).id, "TON~x0"));
knownGap("pairOf admits <Study>/<Series>", F1, () => assert.equal(pairOf({ ...optimal, exactSeries: "TOMG/TON~x0" }).id, "TOMG/TON~x0"));

/** Whatever grammar replaces it, a name that leaves its study, or has an empty or third segment, stays refused. */
for (const bad of ["TOMG/../x0", "TOMG/..", "../TON~x0", "TOMG/", "/TON~x0", "TOMG//TON~x0", "TOMG/TON~x0/x0", "TOMG\\TON~x0"]) {
  assert.throws(() => pairOf({ ...optimal, exactSeries: bad }), /exactSeries/, bad);
}

/** The delivery switch (client/README.md §Deliveries): the view is the served series; exact and level are served beside it under the ids its exactSeries gives. */
assert.equal(deliveryOf(optimal, "view"), null);
assert.deepEqual(deliveryOf(optimal, "exact"), { id: optimal.exactSeries, metadata: `/series/${optimal.exactSeries}/metadata`, transport: `/wt/${optimal.exactSeries}/dev-transport.json` });
assert.equal(deliveryOf(optimal, "level").id, `${optimal.exactSeries}-level`);
assert.throws(() => deliveryOf(optimal, "fit"), /delivery "fit" — view, exact, level/);
assert.throws(() => deliveryOf({ frameCount: 3 }, "level"), /not an AV1 view/);

/** A level is used where the frame shrinks onto the screen by 2^level or more, so the painter only scales down; else 0, the exact series. */
const frame = { width: 2560, height: 3328 };
assert.equal(levelOn(frame, { width: 1080, height: 2100 }, 1), 1, "a phone upright: shrink 2.37");
assert.equal(levelOn(frame, { width: 2560, height: 1300 }, 1), 1, "a desktop window: the larger of the two shrinks, 2.56 by height");
assert.equal(levelOn(frame, { width: 1700, height: 1700 }, 1), 0, "shrink 1.96: under 2, so exact");
assert.equal(levelOn(frame, { width: 1080, height: 2100 }, 2), 0, "level 2 would scale up on that phone");
assert.equal(levelOn(frame, { width: 640, height: 832 }, 2), 2, "shrink 4 exactly");

console.log("pair: ok");
