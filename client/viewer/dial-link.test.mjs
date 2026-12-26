// node client/viewer/dial-link.test.mjs — a dialling link carries what the dial needs, and the metadata that lands must be the series it dialled.
import assert from "node:assert/strict";
import { cacheOf, canonical, checkDial, dialFields, dialOf } from "./dial-link.js";
import { dialPort } from "./list.js";

const view = { frameCount: 50, width: 2560, height: 3328, bitsStored: 12, signed: false, codec: "av1", lossy: { q: 8, g: 8, depth: 10, bitsStored: 12 },
  sourceFingerprint: "0123456789abcdef", exactSeries: "b1", window: { center: 2048, width: 4096 } };
const link = (fields) => new URLSearchParams({ series: "b1-q8", ...fields });
const served = { wt_url: "https://h.example:4433/id/62312d7138", cert_sha256: "" };

/** The list's fields read back as the view's own: the dial's metadata fields, and the URL its own host serves the id at, its bytes in hex. */
const dial = dialOf(link(dialFields(view, 4433)), "b1-q8", "h.example");
assert.equal(dial.url, "https://h.example:4433/id/62312d7138");
assert.deepEqual(dial.meta, { frameCount: 50, width: 2560, height: 3328, bitsStored: 12, codec: "av1", lossy: { q: 8, g: 8, depth: 10, bitsStored: 12 }, sourceFingerprint: "0123456789abcdef", exactSeries: "b1" });
checkDial(dial, view, served);

/** A paired view's link names its exact series, which the metadata must name too: a link without it, or naming another, is refused. Mutant: `exact` not read back. */
const { exact: __, ...unpaired } = dialFields(view, 4433);
assert.equal(dialFields(view, 4433).exact, "b1");
assert.throws(() => checkDial(dialOf(link(unpaired), "b1-q8", "h.example"), view, served), /the link's exactSeries undefined is not the metadata's "b1"/);
assert.throws(() => checkDial(dialOf(link({ ...dialFields(view, 4433), exact: "b2" }), "b1-q8", "h.example"), view, served), /exactSeries "b2"/);

/** A view without a depth cut has three lossy numbers, and reads back without one. */
const plain = { ...view, bitsStored: 10, lossy: { q: 8, g: 1, depth: 10 } };
assert.equal(dialFields(plain, 4433).lossy, "8.1.10");
checkDial(dialOf(link(dialFields(plain, 4433)), "b1-q8", "h"), plain, { wt_url: "https://h:4433/id/62312d7138" });

/** A link without the fields is today's: no dial before the metadata. */
assert.equal(dialOf(link({}), "b1-q8", "h"), null);

/** A link with some of the fields, or none of a series, is refused by what it lacks. */
const { fp: _, ...noFp } = dialFields(view, 4433);
assert.throws(() => dialOf(link(noFp), "b1-q8", "h"), /refused: a dialling link without fp/);
assert.throws(() => dialOf(new URLSearchParams(dialFields(view, 4433)), null, "h"), /names no \?series=/);

/** Each malformed field is refused by name. */
for (const [k, v] of [["port", "0"], ["port", "70000"], ["n", "0"], ["n", "-3"], ["size", "2560"], ["size", "0x5"], ["bits", "17"], ["lossy", "8.8"], ["lossy", "8.x.10"], ["fp", "0123"], ["fp", "0123456789ABCDEF"]]) {
  assert.throws(() => dialOf(link({ ...dialFields(view, 4433), [k]: v }), "b1-q8", "h"), new RegExp(`refused: a dialling link's ${k} `), `${k}=${v}`);
}

/** Metadata that is not the series dialled, any field the dial used differing, is refused before anything is shown: a link older than a series written again. */
for (const [k, v] of [["frameCount", 51], ["width", 2048], ["height", 4096], ["bitsStored", 10], ["sourceFingerprint", "fedcba9876543210"], ["lossy", { q: 8, g: 4, depth: 10, bitsStored: 12 }], ["codec", undefined], ["exactSeries", "b2"]]) {
  assert.throws(() => checkDial(dial, { ...view, [k]: v }, served), new RegExp(`refused: the link's ${k} `), k);
}

/** A field the dial did not use may change: the window. */
checkDial(dial, { ...view, window: { center: 1, width: 2 } }, served);

/** The metadata's lossy keys in another writer's order are the same series. */
checkDial(dial, { ...view, lossy: { bitsStored: 12, depth: 10, g: 8, q: 8 } }, served);

/**
 * A link whose port went stale, to a port refused, dropped or now another server's, is refused by name once the series' transport file lands,
 * whatever its dial did; so is a link to a server that now pins its certificate.
 */
for (const wt_url of ["https://h.example:4434/id/62312d7138", "https://h.example:4433/id/6232", "https://other.example:4433/id/62312d7138", "not a url", undefined]) {
  assert.throws(() => checkDial(dial, view, { ...served, wt_url }), /refused: the link dials https:\/\/h\.example:4433\/id\/62312d7138, the transport file names .*: open the series from the list again/, wt_url);
}
assert.throws(() => checkDial(dial, view, { ...served, cert_sha256: "ab".repeat(32) }), /refused: the link dials with no pinned certificate/);

/**
 * A link kept across a switch of the host's client (`CLIENT=wasm`) dialled with the TypeScript client, the one a dialling page loads, and is
 * refused by name; a file naming the client dialled, or none, opens.
 */
assert.throws(() => checkDial(dial, view, { ...served, client: "wasm" }, "ts"), /refused: the link dials with client ts, the transport file names "wasm": open the series from the list again/);
assert.throws(() => checkDial(dial, view, { ...served, client: "ts" }, "wasm"), /refused: the link dials with client wasm, the transport file names "ts"/);
for (const [client, dialled] of [["ts", "ts"], ["wasm", "wasm"], [undefined, "ts"], [undefined, "wasm"]]) checkDial(dial, view, { ...served, client }, dialled);

/**
 * A transport file that spells the served URL another way, its default port left out or written, or a capital in its host, names the URL
 * dialled: the list's dialling link to it opens.
 */
for (const wt_url of ["https://h.example/id/62312d7138", "https://h.example:443/id/62312d7138", "https://H.example/id/62312d7138", "https://H.EXAMPLE:4433/id/62312d7138"]) {
  const file = { wt_url, cert_sha256: "" };
  checkDial(dialOf(link(dialFields(view, dialPort(file, "h.example"))), "b1-q8", "h.example"), view, file);
}

/** A link to port 443 dials the URL as the browser spells it, the key the series' kept frames are filed under on an ordinary link to `host`. */
assert.equal(dialOf(link(dialFields(view, 443)), "b1-q8", "h.example").url, "https://h.example/id/62312d7138");

/** A link and a dialling link to one series share its kept frames, whichever way the transport file spells the URL the link dials. */
for (const wt_url of ["https://h.example:443/id/62312d7138", "https://H.example/id/62312d7138"]) {
  const d = dialOf(link(dialFields(view, 443)), "b1-q8", "h.example");
  assert.deepEqual(cacheOf(wt_url, view), cacheOf(d.url, d.meta), wt_url);
}

/** A series ingested again from another source, or coded at another Q, G or depth, keeps none of the old frames. */
const url = "https://h.example/id/62312d7138";
for (const other of [{ sourceFingerprint: "fedcba9876543210" }, { lossy: { ...view.lossy, q: 9 } }, { lossy: { ...view.lossy, g: 16 } }, { lossy: { ...view.lossy, depth: 8 } }]) {
  assert.notEqual(cacheOf(url, { ...view, ...other }).identity, cacheOf(url, view).identity, JSON.stringify(other));
}

/** Two writers of the same object in another key order are the same identity. */
assert.equal(canonical([1, { q: 8, g: 8, depth: 10 }]), canonical([1, { depth: 10, g: 8, q: 8 }]));

console.log("dial-link: ok");
