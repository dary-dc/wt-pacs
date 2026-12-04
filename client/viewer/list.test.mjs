// node client/viewer/list.test.mjs — the list at `/` of a host of several series: one row a study, a link for each way it opens.
import assert from "node:assert/strict";
import { rowsOf, trustedPort } from "./list.js";

const exact = { modality: "MG", frameCount: 50, width: 2560, height: 3328, bitsStored: 10, signed: false, sourceFingerprint: "0123456789abcdef",
  digests: { algorithm: "xxh3-64", frames: Array(50).fill("fedcba9876543210") } };
const { digests: _, ...undigested } = exact;
const view = (g, q = 8, of = "b1") => ({ ...undigested, codec: "av1", lossy: { q, g, depth: 10 }, exactSeries: of });
const level = { ...exact, resolutionPreview: { level: 1 } };
const rows = (series) => rowsOf(Object.keys(series), Object.values(series));
const about = ["MG", "50 frames", "2560×3328"];

/** A DBT volume served as its exact series, its level series and two views is one row, named by the exact series, with its frames and size, and a link for each way it opens, in words. */
assert.deepEqual(rows({ b1: exact, "b1-level": level, "b1-q8-g1": view(1), "b1-q8-g8": view(8) }), [{
  name: "b1", about, ways: [
    { text: "AV1 view, single frames", href: "/?series=b1-q8-g1" },
    { text: "AV1 view, groups of 8", href: "/?series=b1-q8-g8" },
    { text: "exact series", href: "/?series=b1-q8-g1&delivery=exact" },
    { text: "resolution preview", href: "/?series=b1-q8-g1&delivery=level" },
  ],
}]);

/** One view is the AV1 view; with no level series served, no resolution preview is offered; the row stands where its exact series is listed. */
assert.deepEqual(rows({ "cine-q8-g8": view(8, 8, "cine"), other: exact, cine: exact }), [
  { name: "other", href: "/?series=other", about, ways: [] },
  { name: "cine", about, ways: [
    { text: "AV1 view", href: "/?series=cine-q8-g8" },
    { text: "exact series", href: "/?series=cine-q8-g8&delivery=exact" },
  ] },
]);

/** Two views of the same groups are told apart by their quality. */
assert.deepEqual(rows({ b1: exact, "b1-a": view(8, 8), "b1-b": view(8, 24) }).map((r) => r.ways.map((w) => w.text)),
  [["AV1 view, groups of 8, Q 8", "AV1 view, groups of 8, Q 24", "exact series"]]);

/** A level series never has a row, even without its study; the level is found by the viewer's own rule and its metadata, not by its name alone. */
assert.deepEqual(rows({ "b1-level": level }), []);
assert.deepEqual(rows({ b1: exact, "b1-level": exact, "b1-q8-g8": view(8) })[0].ways.map((w) => w.text), ["AV1 view", "exact series"]);
assert.deepEqual(rows({ b1: exact, "b1-q8-g8-level": level, "b1-q8-g8": view(8) })[0].ways.map((w) => w.text), ["AV1 view", "exact series"]);

/** A lone exact series, a view whose exact series is not served, a view of a series that is not exact, and a malformed view each keep their own row, opened as before. */
assert.deepEqual(rows({ lone: exact }), [{ name: "lone", href: "/?series=lone", about, ways: [] }]);
assert.deepEqual(rows({ "x-q8-g8": view(8, 8, "x") }), [{ name: "x-q8-g8", href: "/?series=x-q8-g8", about, ways: [{ text: "AV1 view of x" }] }]);
assert.deepEqual(rows({ v: view(8, 8, "w"), w: view(8, 8, "z") }).map((r) => r.href), ["/?series=v", "/?series=w"]);
assert.deepEqual(rows({ "b1-level": level, v: view(8, 8, "b1-level") }).map((r) => r.href), ["/?series=v"]);
assert.deepEqual(rows({ b1: exact, bad: { ...view(8), lossy: { q: 8, g: 0, depth: 10 } } }).map((r) => r.href), ["/?series=b1", "/?series=bad"]);

/** A view the viewer would refuse to pair with its exact series leaves both their rows as before: an exact series without digests, or of another source. */
assert.deepEqual(rows({ b1: undigested, "b1-q8-g8": view(8) }).map((r) => [r.href, r.ways]),
  [["/?series=b1", []], ["/?series=b1-q8-g8", [{ text: "AV1 view of b1" }]]]);
assert.deepEqual(rows({ b1: { ...exact, sourceFingerprint: "aaaaaaaaaaaaaaaa" }, "b1-q8-g8": view(8) }).map((r) => r.href), ["/?series=b1", "/?series=b1-q8-g8"]);

/** A row without width, height or modality leaves those cells empty. */
assert.deepEqual(rows({ s: { frameCount: 3 } })[0].about, ["", "3 frames", ""]);

/** Where the host's transport is trusted, each AV1 view's link dials at once (viewer/dial-link.js); the exact series' and the preview's never do. */
const dialling = "port=4433&n=50&size=2560x3328&bits=10&lossy=8.8.10&fp=0123456789abcdef";
assert.deepEqual(rowsOf(["b1", "b1-level", "b1-q8-g8"], [exact, level, view(8)], 4433)[0].ways.map((w) => w.href), [
  `/?series=b1-q8-g8&${dialling}`, "/?series=b1-q8-g8&delivery=exact", "/?series=b1-q8-g8&delivery=level",
]);
assert.deepEqual(rowsOf(["b1-q8-g8", "s"], [view(8, 8, "gone"), exact], 4433).map((r) => r.href), [`/?series=b1-q8-g8&${dialling}`, "/?series=s"]);

/** The port is the transport's only where it is the page's own host and no certificate is pinned: the development host's, pinned, gives none. */
assert.equal(trustedPort({ wt_url: "https://h.example:4433/id/6231", cert_sha256: "" }, "h.example"), 4433);
assert.equal(trustedPort({ wt_url: "https://h.example/id/6231" }, "h.example"), 443);
assert.equal(trustedPort({ wt_url: "https://127.0.0.1:4433/", cert_sha256: "ab".repeat(32) }, "127.0.0.1"), undefined);
assert.equal(trustedPort({ wt_url: "https://other.example:4433/", cert_sha256: "" }, "h.example"), undefined);
assert.equal(trustedPort({ wt_url: "not a url" }, "h.example"), undefined);

console.log("list: ok");
