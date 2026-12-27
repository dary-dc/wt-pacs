// node client/viewer/list.test.mjs — the list at `/` of a host of several series: one row a study, a link for each way it opens.
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { codeOf, rowsOf, dialPort, usageChoices } from "./list.js";
import { choosePreset, PRESETS } from "../view/presets.js";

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

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const read = (u) => fs.readFileSync(path.join(ROOT, u), "utf8");

/** Every file of the viewer's code: from the page's scripts, each static import, dynamic import and worker or asset URL, transitively. */
function viewerGraph() {
  const found = new Set();
  const next = ["/client/viewer/head.js", "/client/viewer/viewer.js"];
  const refs = [/\bfrom\s+"([^"]+)"/g, /\bimport\(\s*"([^"]+)"/g, /new URL\(\s*"([^"]+)",\s*import\.meta\.url/g, /importer\(\s*"([^"]+)"/g, /\? "(\.\/[\w-]+\.js)" : "(\.\/[\w-]+\.js)"/g];
  while (next.length) {
    const f = next.shift();
    if (!f.startsWith("/client/")) continue;
    if (found.has(f) || !f.endsWith(".js")) found.add(f);
    else {
      found.add(f);
      for (const rx of refs) for (const m of read(f).matchAll(rx)) for (const u of m.slice(1)) next.push(u.startsWith("/") ? u : path.posix.join(path.posix.dirname(f), u));
    }
  }
  return found;
}

/** What head.js links for one series' metadata, run as the page runs it. */
function headLinks(meta) {
  const links = [];
  const document = { currentScript: { src: "https://host/client/viewer/head.js" }, head: { append: (l) => links.push(l.href) }, createElement: () => ({}) };
  const fetch = async (u) => ({ ok: true, json: async () => (u.endsWith("metadata") ? meta : {}) });
  vm.runInNewContext(read("client/viewer/head.js"), { document, fetch, location: { search: "?series=s" }, URL, URLSearchParams, Promise });
  return new Promise((r) => setTimeout(() => r(links), 10));
}

const codeOfRoot = (metas) => codeOf(metas).map((f) => `/client/${f}`);

/** The list fetches every file of the viewer's code but the strip's (opened by a lab setting), and nothing it does not serve. */
const code = new Set(codeOfRoot([exact, view(8)]));
const graph = [...viewerGraph()].filter((f) => f !== "/client/viewer/strip.js");
assert.deepEqual(graph.filter((f) => !code.has(f)), []);
for (const f of code) assert.ok(fs.existsSync(path.join(ROOT, f)) || f.includes("/ts/dist/"), f);

/** The page's own preloads, the TS client among them, are in the list's; none names a series' JSON, which head.js fetches by the page's id. */
const preloads = [...read("client/viewer/index.html").matchAll(/<link rel="(?:module)?preload" href="([^"]+)"/g)].map((m) => m[1]);
assert.deepEqual(preloads.filter((f) => !code.has(f)), []);

/** The decoder manifest is preloaded as the page's `fetch()` asks it, with `crossorigin`, else that fetch asks again: docs/client/evidence/manifest-preload.md */
assert.match(read("client/viewer/index.html"), /<link rel="preload" href="\/client\/decode\/wasm\/build\/manifest\.sha256" as="fetch" crossorigin>/);

/** For each codec, head.js preloads nothing the list does not fetch for that series, and the list fetches no decoder file head.js would not but dav1d's, which the list warms and the view leaves to its worker. */
const dav1d = ["/client/decode/av1-dav1d.js", "/client/decode/wasm/built/dav1d/dav1d.js", "/client/decode/wasm/built/dav1d/dav1d.wasm"];
for (const meta of [view(8), exact, undigested]) {
  const linked = (await headLinks(meta)).filter((f) => f.startsWith("/client/decode/"));
  assert.deepEqual(linked.filter((f) => !codeOfRoot([meta]).includes(f)), []);
  assert.deepEqual(codeOfRoot([meta]).filter((f) => !codeOfRoot([]).includes(f) && !linked.includes(f) && !dav1d.includes(f)), []);
}

/** The list warms dav1d's three files for an AV1 view: its module, glue and WASM. */
assert.deepEqual(dav1d.filter((f) => !codeOfRoot([view(8)]).includes(f)), []);

/** The view preloads no dav1d file, for any series: its decoder worker fetches dav1d at start or on WebCodecs' refusal (docs/client/evidence/dav1d-fetched-on-need.md). */
for (const meta of [view(8), exact]) assert.deepEqual((await headLinks(meta)).filter((f) => dav1d.includes(f)), []);

/** Where the host's transport is trusted, each AV1 view's link dials at once, its exact series named (viewer/dial-link.js); the exact series' and the preview's never do. */
const dialling = "port=4433&n=50&size=2560x3328&bits=10&lossy=8.8.10&fp=0123456789abcdef";
assert.deepEqual(rowsOf(["b1", "b1-level", "b1-q8-g8"], [exact, level, view(8)], 4433)[0].ways.map((w) => w.href), [
  `/?series=b1-q8-g8&${dialling}&exact=b1`, "/?series=b1-q8-g8&delivery=exact", "/?series=b1-q8-g8&delivery=level",
]);
assert.deepEqual(rowsOf(["b1-q8-g8", "s"], [view(8, 8, "gone"), exact], 4433).map((r) => r.href), [`/?series=b1-q8-g8&${dialling}&exact=gone`, "/?series=s"]);

/** The port is the transport's only where it is the page's own host and no certificate is pinned: the development host's, pinned, gives none. */
assert.equal(dialPort({ wt_url: "https://h.example:4433/id/6231", cert_sha256: "" }, "h.example"), 4433);
assert.equal(dialPort({ wt_url: "https://h.example/id/6231" }, "h.example"), 443);
assert.equal(dialPort({ wt_url: "https://127.0.0.1:4433/", cert_sha256: "ab".repeat(32) }, "127.0.0.1"), undefined);
assert.equal(dialPort({ wt_url: "https://other.example:4433/", cert_sha256: "" }, "h.example"), undefined);
assert.equal(dialPort({ wt_url: "not a url" }, "h.example"), undefined);

/** A transport naming any client but the TypeScript one gives no port: a dialling page loads that client before the file lands (viewer/head.js). */
assert.equal(dialPort({ wt_url: "https://h.example:4433/id/6231", cert_sha256: "", client: "ts" }, "h.example"), 4433);
for (const client of ["wasm", "ws", ""]) assert.equal(dialPort({ wt_url: "https://h.example:4433/id/6231", cert_sha256: "", client }, "h.example"), undefined, client);

/** The *Data usage* setting lists the four presets with their lines, the kept choice chosen, nearby where none is kept or the browser keeps none. */
const store = (kept = {}) => ({ getItem: (k) => kept[k] ?? null, setItem: (k, v) => (kept[k] = v) });
const on = (choices) => choices.filter((c) => c.on).map((c) => c.name);
assert.deepEqual(usageChoices(store()).map((c) => [c.name, c.says]), Object.entries(PRESETS).map(([name, { says }]) => [name, says]));
assert.deepEqual(on(usageChoices(store())), ["nearby"]);
const kept = store();
choosePreset("on-demand", kept);
assert.deepEqual(on(usageChoices(kept)), ["on-demand"]);
assert.deepEqual(on(usageChoices({ getItem: () => { throw new Error("no storage"); } })), ["nearby"]);

console.log("list: ok");
