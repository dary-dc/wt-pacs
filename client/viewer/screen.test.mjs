// node client/viewer/screen.test.mjs — what the page writes of a shown frame says one thing of it.
import assert from "node:assert/strict";
import { cacheText, labelOf, lastError, losslessAskable, markOf, noticeOf, noticeOn, telemetryText, numberOf, overlayText, panelOn, refusalMark, rendererOf, unfoldOnTap, withExtras, withheldMark } from "./screen.js";
import { deviceOf } from "./telemetry.js";

const lossy = { q: 8, g: 16, depth: 10, bitsStored: 12 };
const about = { route: "htj2k", wireBytes: 2048, decodeMs: 3 };

/** An address carries each extra turned on, and only those: none on leaves it as it was, whatever else the query holds. */
const extrasWith = (href, query) => withExtras(href, new URLSearchParams(query));
assert.equal(extrasWith("/?series=b1", "telemetry=1&strip=1&metrics=1&delivery=level"), "/?series=b1&strip=1&telemetry=1");
assert.equal(extrasWith("/", "overlay=1&series=b1"), "/?overlay=1");
assert.equal(extrasWith("/?series=b1", "strip=0&series=c1"), "/?series=b1");

/** A frame of a series without a label is marked by its check: none when exact, NOT EXACT, or unchecked. */
assert.deepEqual(markOf({ exact: true, quality: null }), { className: "", text: "" });
assert.deepEqual(markOf({ exact: false, reason: "digest", quality: null }), { className: "inexact", text: "NOT EXACT, not shown — digest" });
assert.deepEqual(markOf({ exact: "unchecked", quality: null }), { className: "unchecked", text: "no digest" });

/** An optimal-quality frame carries no digest: its label says what it is, and no `unchecked` mark beside it reads as a failure (REVIEW-BLIND C1). */
assert.deepEqual(markOf({ exact: "unchecked", quality: "optimal" }), { className: "", text: "" });
assert.deepEqual(markOf({ exact: undefined, quality: "asking" }), { className: "", text: "" });
assert.deepEqual(markOf({ exact: false, reason: "decode", quality: "optimal" }), { className: "inexact", text: "NOT EXACT, not shown — decode" });

/** A slice withheld for good is marked with why: a check that read false as NOT EXACT, a frame that never came as NOT SHOWN, each saying it is not shown before the reason. */
assert.deepEqual(withheldMark({ exact: false, reason: "htj2k gave 1, not 2; htj2k gave 1" }), { className: "inexact", text: "NOT EXACT, not shown — htj2k gave 1, not 2; htj2k gave 1" });
assert.deepEqual(withheldMark({ reason: "undecodable: the decoder refused the codestream" }), { className: "refused", text: "NOT SHOWN — undecodable: the decoder refused the codestream" });

/** A page that does not open is marked NOT SHOWN with why: a series the host does not serve by its name, or as the series, not as a URL and an HTTP code; any other refusal as it reads. */
assert.deepEqual(refusalMark("refused: http://127.0.0.1:8000/series/absent/metadata answered 404"), { className: "refused", text: "NOT SHOWN — series absent is not on this server" });
assert.deepEqual(refusalMark("refused: http://127.0.0.1:8000/series/metadata answered 404"), { className: "refused", text: "NOT SHOWN — the series is not on this server" });
assert.deepEqual(refusalMark("refused: http://127.0.0.1:8000/series/absent/metadata answered 500"), { className: "refused", text: "NOT SHOWN — http://127.0.0.1:8000/series/absent/metadata answered 500" });
assert.deepEqual(refusalMark("refused: a dialling link names no ?series="), { className: "refused", text: "NOT SHOWN — a dialling link names no ?series=" });

/** The overlay gives an optimal-quality frame its series' Q, G and depth cut, and the exact frame none of them (REVIEW-BLIND C3). */
assert.equal(overlayText({ route: "av1-webcodecs", wireBytes: 1024, decodeMs: 1.25 }, "optimal", lossy), "av1-webcodecs · 1.0 KB · decode 1.3 ms · Q 8 · G 16 · 10-bit depth cut of 12");
assert.equal(overlayText(about, "lossless", lossy), "htj2k · 2.0 KB · decode 3.0 ms");
assert.equal(overlayText({ route: "av1-dav1d", refusal: "config" }, null, undefined), "av1-dav1d after WebCodecs refused: config · ? KB · decode ? ms");

/** A lossless check that failed and then passed on its frame leaves no error on the status line; any other error stays (REVIEW-BLIND C2). */
const failed = "frame 3: lossless: not exact: digest";
assert.equal(lastError(["frame 1: refused", failed], { i: 2, quality: "lossless" }), "frame 1: refused");
assert.equal(lastError([failed], { i: 2, quality: "lossless" }), undefined);
assert.equal(lastError([failed], { i: 2, quality: "failed" }), failed);
assert.equal(lastError([failed], { i: 3, quality: "optimal" }), failed);
assert.equal(lastError(["frame 3: refused"], { i: 2, quality: "lossless" }), "frame 3: refused");

/** A lost ask's error leaves the status line once its frame is shown after it, and stands again if lost again after; a lost lossless ask does not leave on any picture. */
const lostAsk = "frame 23: Failed to fetch dynamically imported module; asked again";
assert.equal(lastError(["frame 1: refused", lostAsk], { i: 150, quality: "optimal" }, new Map([[22, 2]])), "frame 1: refused");
assert.equal(lastError([lostAsk], { i: 150, quality: "optimal" }, new Map([[22, 0]])), lostAsk);
assert.equal(lastError([lostAsk], { i: 22, quality: "optimal" }, new Map([[21, 1]])), lostAsk);
assert.equal(lastError(["frame 23: lossless: dial; asked again"], { i: 22, quality: "optimal" }, new Map([[22, 1]])), "frame 23: lossless: dial; asked again");

/** The painter's loss leaves the status line once its context is back, and stands again if lost after; any other error before the restore stays. */
const loss = "worker: painter: the WebGL2 context was lost";
assert.equal(lastError([loss], { i: 0 }, new Map(), 1), undefined);
assert.equal(lastError(["frame 1: refused", loss], { i: 0 }, new Map(), 2), "frame 1: refused");
assert.equal(lastError([loss, loss], { i: 0 }, new Map(), 1), loss);
assert.equal(lastError([loss], { i: 0 }), loss);

/** A paint tried while the context was lost leaves the status line once the context is back and the frame painted. */
const paintLost = "worker: paint: the WebGL2 context was lost";
assert.equal(lastError([loss, paintLost], { i: 0 }, new Map(), 2), undefined, "a paint failed during the loss still stands after the restore");

/** A restore clears only the painter's words: a view worker's error from before it stands after it. */
const showFailed = "worker: show: frame 3 not decoded";
assert.equal(lastError([showFailed, loss], { i: 0 }, new Map(), 2), showFailed);

/** A report names no renderer kind until the painter names one: none before its first word, none after a start's error, its kind once named or back. */
const kind = (said) => deviceOf({ userAgent: "" }, { width: 1, height: 1, dpr: 1 }, rendererOf(said).name).renderer;
assert.deepEqual([kind(), kind({ error: "WebGL2 is not available" }), kind({ error: "the WebGL2 context was lost" })], [null, null, null]);
assert.deepEqual([kind({ renderer: "Adreno (TM) 740" }), kind({ renderer: "Google SwiftShader" })], ["hardware", "software"]);
/** The status line's renderer words are those it showed before: the start's error, or "starting" before any word. */
assert.deepEqual([rendererOf().shows, rendererOf({ error: "WebGL2 is not available" }).shows, rendererOf({ renderer: "Apple GPU" }).shows],
  ["starting", "WebGL2 is not available", "Apple GPU"]);

/** The label's colour is its class, and its text says the same beside it: green the neutral *AV1 view*, blue Lossless with a check mark, red a failed check; none on a series without a pair. */
assert.deepEqual(labelOf("optimal"), { className: "optimal", text: "AV1 view" });
assert.deepEqual(labelOf("asking"), { className: "asking", text: "AV1 view · fetching lossless…" });
assert.deepEqual(labelOf("lossless"), { className: "lossless", text: "✓ Lossless" });
assert.deepEqual(labelOf("failed"), { className: "failed", text: "Lossless check failed · AV1 view shown" });
assert.deepEqual(labelOf("waiting"), { className: "waiting", text: "Not ready · lossless asked again when connected" });
/** A view whose pair was refused says no lossless copy is to come, beside the view's own words. */
assert.deepEqual(labelOf("unpaired"), { className: "unpaired", text: "AV1 view · no lossless copy to come" });
assert.equal(losslessAskable("unpaired"), false);

/** No label word claims a quality the view cannot back, nor calls it lossy (visually-lossless 1 and 2, Amendment 1): only the exact frame's says Lossless. */
for (const q of ["optimal", "asking", "failed", "waiting", "unpaired"]) assert.doesNotMatch(labelOf(q).text, /optimal|quality|lossy|visually|✓/i);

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
 * The telemetry panel: 1.25 MB of coded frames in the second between two polls is 10.0 Mbit/s, none is *idle*; the session's own round trip
 * and loss only where the browser counts them (Firefox's `getStats`; Chromium 158 has none); the first poll has no bandwidth; the decode
 * time by kind, only the kinds decoded.
 */
const poll = { at: 1000, have: 30, total: 50, decodedAhead: 12, decodedBehind: 4, cached: { ahead: 10, decoded: 30 }, fromCache: 3, wireMs: 21.4, decodeMs: { view: 6.6, level: null, exact: 40.2 }, paintMs: null, arrivals: { bytes: 250_000, frames: 5 }, link: { rttMs: 18.2, packetsSent: 400, packetsLost: 2 } };
const next = { ...poll, at: 2000, arrivals: { bytes: 1_500_000, frames: 30 } };
assert.equal(telemetryText(next, poll), [
  "window: 12 ahead, 4 behind",
  "mean download 21 ms · decode: view 7 ms, exact 40 ms · paint –",
  "network: 10.0 Mbit/s · 1.5 MB received · round trip 18 ms · lost 2 of 400 sent",
].join("\n"));
assert.match(telemetryText(poll, null), /^network: – · 0\.3 MB received/m);
assert.match(telemetryText({ ...next, at: 3000, link: null }, next), /network: idle · 1\.5 MB received$/);
assert.match(telemetryText({ ...next, link: null, arrivals: null }, poll), /^network: –$/m);
assert.match(telemetryText({ ...next, decodeMs: { view: null, level: null, exact: null } }, poll), /decode – ·/);
assert.equal(cacheText(next), "cached 40; read from the cache 3");

/** The panel: a toggle shows it and the next hides it; shown, it goes 5 s after it came, a touch on it restarts the 5 s, and it comes back folded. */
{
  const classes = new Set();
  const on = {};
  const panel = { classList: { contains: (c) => classes.has(c), toggle: (c, f) => (f ? classes.add(c) : classes.delete(c)), remove: (c) => classes.delete(c) },
    addEventListener: (t, f) => (on[t] = f) };
  const timers = new Map();
  let id = 0;
  const later = (f, ms) => (timers.set(++id, { f, ms }), id);
  const cancel = (t) => timers.delete(t);
  const fire = () => [...timers.values()].forEach(({ f }) => f());
  const toggle = panelOn(panel, undefined, { later, cancel });
  assert.ok(!classes.has("shown"), "hidden at first");
  toggle();
  assert.ok(classes.has("shown"), "a tap shows it");
  assert.deepEqual([...timers.values()].map((t) => t.ms), [5000], "one timer of 5 s");
  const first = [...timers.keys()];
  on.pointerdown();
  assert.equal(timers.size, 1, "a touch on it leaves one timer");
  assert.notDeepEqual([...timers.keys()], first, "a new one: the 5 s restarted");
  classes.add("unfolded");
  fire();
  assert.ok(!classes.has("shown") && !classes.has("unfolded"), "5 s on, it is gone, folded");
  assert.equal(timers.size, 0, "and no timer is left");
  on.pointerdown();
  assert.equal(timers.size, 0, "a touch where it was hidden starts nothing");
  toggle();
  toggle();
  assert.ok(!classes.has("shown") && timers.size === 0, "the next tap hides it, its timer gone");
}

/** The slice's number reads the slice under the hand, marked while its picture is not the one painted. */
assert.equal(numberOf(47, 96, 47), "48 / 96");
assert.equal(numberOf(47, 96, 46), "48 / 96 · …");
assert.equal(numberOf(0, 96, null), "1 / 96 · …");
assert.equal(numberOf(0, 96, undefined), "1 / 96 · …");

const UA = {
  chrome: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
  edge: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0",
  samsung: "Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/26.0 Chrome/122.0.0.0 Mobile Safari/537.36",
  firefox: "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0",
  safari: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15",
  chromeIos: "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/131.0.6778.73 Mobile/15E148 Safari/604.1",
  appIos: "Mozilla/5.0 (iPhone; CPU iPhone OS 18_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148",
  appIpad: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko)",
  appAndroid: "Mozilla/5.0 (Linux; Android 16; sdk_gphone64_x86_64 Build/BE2A.250530.026.F3; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/133.0.6943.137 Mobile Safari/537.36",
};
const RECOMMENDS = /^Made for Chrome, Edge and other Chromium browsers\./;
const IOS = /iPhone or iPad.*not fully supported yet/;

/** Chrome, Edge and Samsung Internet, all Chromium, get no notice; Firefox and Safari on a computer are told the Chromium browsers are the ones the viewer is made for. */
for (const b of ["chrome", "edge", "samsung"]) assert.equal(noticeOf({ userAgent: UA[b] }), null, b);
for (const b of ["firefox", "safari"]) assert.match(noticeOf({ userAgent: UA[b] }), RECOMMENDS, b);

/** Chrome on an iPhone is WebKit, and so is an iPad's Safari that asks for a computer's pages: told this device is not fully supported, never to install Chrome. */
for (const nav of [{ userAgent: UA.chromeIos, maxTouchPoints: 5 }, { userAgent: UA.safari, maxTouchPoints: 5 }]) {
  assert.match(noticeOf(nav), IOS, nav.userAgent);
  assert.doesNotMatch(noticeOf(nav), /Chrome|Edge|install/, nav.userAgent);
}

/** Inside an app's own web view no notice shows, since the app chooses its engine: the iOS shell's agent (no `Safari/`), an iPad's that asks for a computer's pages, and Android's WebView. */
for (const nav of [{ userAgent: UA.appIos, maxTouchPoints: 5 }, { userAgent: UA.appIpad, maxTouchPoints: 5 }, { userAgent: UA.appAndroid, maxTouchPoints: 5 }]) {
  assert.equal(noticeOf(nav), null, nav.userAgent);
}

const fakeDoc = () => {
  const made = (tag) => ({ tag, hidden: false, children: [], attrs: {}, append(...c) { this.children.push(...c); }, setAttribute(k, v) { this.attrs[k] = v; } });
  return { body: { first: null, prepend(e) { this.first = e; } }, createElement: made };
};
const memory = () => {
  const m = new Map();
  return { getItem: (k) => m.get(k) ?? null, setItem: (k, v) => m.set(k, v) };
};

/** The notice goes on top of the page with its words and a close button; closed, it hides, and this browser does not show it again; a Chromium browser gets none. */
{
  const s = memory();
  const doc = fakeDoc();
  const n = noticeOn(doc, { userAgent: UA.firefox }, s);
  assert.equal(doc.body.first, n);
  assert.match(n.children[0], RECOMMENDS);
  const close = n.children[1];
  assert.equal(close.attrs["aria-label"], "Close");
  close.onclick();
  assert.equal(n.hidden, true);
  assert.equal(noticeOn(fakeDoc(), { userAgent: UA.firefox }, s), null);
  assert.equal(noticeOn(fakeDoc(), { userAgent: UA.chrome }, memory()), null);
}

/** Where storage throws the notice is still shown and still closes; it is shown again at the next page, never hidden by an error. */
{
  const broken = { getItem() { throw new Error("denied"); }, setItem() { throw new Error("denied"); } };
  const n = noticeOn(fakeDoc(), { userAgent: UA.safari }, broken);
  assert.doesNotThrow(() => n.children[1].onclick());
  assert.equal(n.hidden, true);
  assert.notEqual(noticeOn(fakeDoc(), { userAgent: UA.safari }, broken), null);
}

console.log("screen: ok");
