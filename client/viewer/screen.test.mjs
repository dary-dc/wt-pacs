// node client/viewer/screen.test.mjs — what the page writes of a shown frame says one thing of it.
import assert from "node:assert/strict";
import { labelOf, lastError, losslessAskable, markOf, metricsText, overlayText, unfoldOnTap } from "./screen.js";

const lossy = { q: 8, g: 16, depth: 10, bitsStored: 12 };
const about = { route: "htj2k", wireBytes: 2048, decodeMs: 3 };

/** A frame of a series without a label is marked by its check: none when exact, NOT EXACT, or unchecked. */
assert.deepEqual(markOf({ exact: true, quality: null }), { className: "", text: "" });
assert.deepEqual(markOf({ exact: false, reason: "digest", quality: null }), { className: "inexact", text: "NOT EXACT — digest" });
assert.deepEqual(markOf({ exact: "unchecked", quality: null }), { className: "unchecked", text: "no digest" });

/** An optimal-quality frame carries no digest: its label says what it is, and no `unchecked` mark beside it reads as a failure (REVIEW-BLIND C1). */
assert.deepEqual(markOf({ exact: "unchecked", quality: "optimal" }), { className: "", text: "" });
assert.deepEqual(markOf({ exact: undefined, quality: "asking" }), { className: "", text: "" });
assert.deepEqual(markOf({ exact: false, reason: "decode", quality: "optimal" }), { className: "inexact", text: "NOT EXACT — decode" });

/** The overlay gives an optimal-quality frame its series' Q, G and depth cut, and the exact frame none of them (REVIEW-BLIND C3). */
assert.equal(overlayText({ route: "av1-webcodecs", wireBytes: 1024, decodeMs: 1.25 }, "optimal", lossy), "av1-webcodecs · 1.0 KB · decode 1.3 ms · Q 8 · G 16 · 10-bit depth cut of 12");
assert.equal(overlayText(about, "lossless", lossy), "htj2k · 2.0 KB · decode 3.0 ms");
assert.equal(overlayText({ route: "av1-dav1d", refusal: "config" }, null, undefined), "av1-dav1d after WebCodecs refused: config · ? KB · decode ? ms");

/** A lossless check that failed and then passed on its frame leaves no error on the status line; any other error stays (REVIEW-BLIND C2). */
const failed = "frame 2: lossless: not exact: digest";
assert.equal(lastError(["frame 1: refused", failed], { i: 2, quality: "lossless" }), "frame 1: refused");
assert.equal(lastError([failed], { i: 2, quality: "lossless" }), undefined);
assert.equal(lastError([failed], { i: 2, quality: "failed" }), failed);
assert.equal(lastError([failed], { i: 3, quality: "optimal" }), failed);
assert.equal(lastError(["frame 2: refused"], { i: 2, quality: "lossless" }), "frame 2: refused");

/** The label's colour is its class, and its text says the same beside it: green the neutral *AV1 view*, blue Lossless with a check mark, red a failed check; none on a series without a pair. */
assert.deepEqual(labelOf("optimal"), { className: "optimal", text: "AV1 view" });
assert.deepEqual(labelOf("asking"), { className: "asking", text: "AV1 view · fetching lossless…" });
assert.deepEqual(labelOf("lossless"), { className: "lossless", text: "✓ Lossless" });
assert.deepEqual(labelOf("failed"), { className: "failed", text: "Lossless check failed · AV1 view shown" });
assert.deepEqual(labelOf("waiting"), { className: "waiting", text: "Not ready · lossless asked again when connected" });

/** No label word claims a quality the view cannot back, nor calls it lossy (visually-lossless 1 and 2, Amendment 1): only the exact frame's says Lossless. */
for (const q of ["optimal", "asking", "failed", "waiting"]) assert.doesNotMatch(labelOf(q).text, /optimal|quality|lossy|visually|✓/i);

/** The button is there only where a press asks something: never while the exact frame is asked or shown, nor on a series without a pair. */
for (const q of ["optimal", "failed"]) assert.equal(losslessAskable(q), true);
for (const q of ["lossless", "asking", "waiting", null]) assert.equal(losslessAskable(q), false);
assert.deepEqual(labelOf(null), { className: "", text: "" });

/** A tap unfolds the status bar and the next tap folds it; a mouse click leaves it as it is, so the desktop is unchanged. */
const bar = { classList: new Set() };
bar.classList.toggle = (c) => (bar.classList.has(c) ? bar.classList.delete(c) : bar.classList.add(c));
unfoldOnTap(bar, { pointerType: "touch" });
assert.ok(bar.classList.has("unfolded"));
unfoldOnTap(bar, { pointerType: "mouse" });
assert.ok(bar.classList.has("unfolded"));
unfoldOnTap(bar, { pointerType: undefined });
assert.ok(bar.classList.has("unfolded"));
unfoldOnTap(bar, { pointerType: "touch" });
assert.ok(!bar.classList.has("unfolded"));

// A level picture says so, whatever its digest state: it is a resolution preview, not the frame (client/README.md §Deliveries).
assert.deepEqual(markOf({ exact: "unchecked", level: 1 }), { className: "level", text: "resolution preview · level 1" });
assert.deepEqual(markOf({ exact: true }), { className: "", text: "" });

/**
 * The metrics panel: 1.25 MB of coded frames in the second between two polls is 10.0 Mbit/s; the session's own round trip and loss where
 * the browser counts them (Firefox's `getStats`), else both said uncounted (Chromium 158 has none); the first poll has no bandwidth.
 */
const poll = { at: 1000, have: 30, total: 50, decodedAhead: 12, cached: { ahead: 10, decoded: 30 }, fromCache: 3, wireMs: 21.4, decodeMs: 6.6, paintMs: null, arrivals: { bytes: 250_000, frames: 5 }, link: { rttMs: 18.2, packetsSent: 400, packetsLost: 2 } };
const next = { ...poll, at: 2000, arrivals: { bytes: 1_500_000, frames: 30 } };
assert.equal(metricsText(next, poll), [
  "window 30 of 50, 12 decoded ahead",
  "cached 40, 10 of them kept ahead; read from the cache 3",
  "mean download 21 ms · decode 7 ms · paint –",
  "in 10.0 Mbit/s · round trip 18 ms · lost 2 of 400 sent",
].join("\n"));
assert.match(metricsText(poll, null), /^in – Mbit\/s/m);
assert.match(metricsText({ ...next, link: null }, poll), /in 10\.0 Mbit\/s · round trip not counted by this browser · nor loss$/);
assert.match(metricsText({ ...next, link: null, arrivals: null }, poll), /^in – Mbit\/s/m);

console.log("screen: ok");
