# APP-FEATURES-BY-ROUTE-REVIEW: findings

*2026-12-24, blind review of `docs/app/evidence/features-by-route.md` at `claude/app-features-by-route` `288fccd5d` (PR 838,
into `claude/app-options`). Reading only. The needs re-read from `client/` at `2b7610d05` (the product's files: `viewer/`,
`view/`, `paint/`, `decode/`, `transport/`, tests and checks left out) by a grep for browser globals, events and
built-ins; MDN cells from `@mdn/browser-compat-data` 8.1.14 fetched again with `npm pack`.*

**Recomputed.** `bcd.py` on 8.1.14's `data.json` gives `bcd.txt` byte for byte (*measured*: `diff` empty). The claim that
`webview_ios` equals `safari_ios` on every row but the Fullscreen API holds (*derived*: an `awk` over the rows, the two
Fullscreen rows the only difference). `ios-shell.md` i1, i1b, i3, i4, i5 and `viewer-in-app-shell.md`'s 133/162
isolation read as the page cites them. `ad333f40f` is in `2b7610d05` and makes isolation a lab need, as said.
P2 and P4 fetched again: P4's quote is verbatim; P2's first quote is, its second is not (m1).

## Blockers

**B1. The oldest Android WebView the product runs in is 119, not 109.** `Promise.withResolvers` is called at the
page's start and in three workers: `client/view/view.js:67` (`ViewClient.dial`, before the downloader can run),
`client/view/view-worker.js:27`, `client/view/store.js:102`, `client/transport/downloader.js:753`. MDN 8.1.14
(*source*): `javascript.builtins.Promise.withResolvers` — `chrome_android` 119, `webview_android` 119, `safari_ios` 17.4,
`webview_ios` 17.4. No polyfill in `client/` (*derived*: grep). So on WebView 109–118 `dial` throws a `TypeError` and
the viewer does not open (*theory* from the code and the source, not run). §2 says "the cache needs 109 (n8), the
transport 97 (n12), every other product need is older (*derived*)" and §In short "back to 109": both wrong. Also in the
code and not in §1, each with its MDN first version on `webview_android` / `webview_ios`: `AbortSignal.timeout`
(`downloader.js:910`; 124, partial from 103 / 16), `structuredClone` (`consumer.js:206`; 98 / 15.4), `Object.hasOwn`
(`head.js:42`; 93 / 15.4), `Array.prototype.findLast` (`screen.js:27`; 97 / 15.4), `crypto.randomUUID`
(`viewer.js:96`; 92 / 15.4, a secure context's), and `serverCertificateHashes` when a hash is pinned
(`session.ts:36`; 100 / 26.4, not 97). None moves iOS below 26.

**B2. The paint (n2) on WebKit is a known failure the page does not cite, and it is a cell that could change the
decision.** n2's I-net and I-app cells read "yes, 17 (S)" and "yes; **M** VS". The release's own evidence at
`2b7610d05` has Safari losing the view worker's WebGL2 context on every Safari round on GitHub's Apple-silicon macOS
runners: "the view worker silent about 15–16 s after a paint, then "the WebGL2 context was lost""
(`docs/client/evidence/safari-draws-the-release.md` §1, P3: "no Safari round passed"; cause traced in
`where-safari-holds-the-asks.md` §5, §8, §13: the stall comes back after a restored context), with the one fix found —
the bitmap hand-off, `transferToImageBitmap` to a `bitmaprenderer` canvas — "Proposed, not built" (§11), and "whether a
real Apple GPU does the same is not decided by any runner". VS's iOS simulator paints (software), which does not answer
it either. WKWebView is the same WebKit, so every iOS route that keeps the page carries this open fault (*theory*);
if a real iPhone stalls, each needs the hand-off (a structural change to `view.js` and `view-worker.js`) before it can
carry the product. The page must (a) make n2 on I-net and I-app "partly": painted on the iOS simulator (*measured*
VS), stalls and loses its context on macOS runners (*measured*, the two pages), a device's answer **not known**;
(b) add it to §In short's cells that could change the decision and to §6 as a case (on the simulator in WKWebView:
the steps of `where-safari-holds-the-asks.md` §13; on a device: the owner's check that §12 names); (c) add the
missing need it rests on: **the WebGL2 context lost and restored on an `OffscreenCanvas` in a worker**
(`client/paint/paint-worker.js:215`, `:220`; product; without a restore the view stays black after a loss, as
`view-worker.js:65` reports it failed). MDN has no `webglcontextlost` row for `OffscreenCanvas` (8.1.14:
`api.OffscreenCanvas` holds only the 2D `contextlost_event`, `webview_ios` `false`), so its WebKit cell is **not
known** from reading.

## Majors

**M1. n6 and n7 leave out that the product asks for software.** `client/decode/av1-webcodecs.js:83` configures
`hardwareAcceleration: "prefer-software"`, deliberately (`docs/av1/README.md` "The client asks for `prefer-software`").
So n7's "through n6" is not today's path: hardware AV1 needs that line changed, and on WebKit, whose WebCodecs AV1 is
turned on only where an AV1 hardware decoder exists (*EN* E11), what `prefer-software` does to `isConfigSupported` is
**not known** (a probe case; §6 item 1 "the client's per-layout probe, as it is" covers it only if it says so).

## Minors

* **m1.** P2's second quote is not verbatim: the page has "no direct access to web state such as cookies and
  `localStorage`"; the page fetched 2026-12-24 reads "The host app doesn't have direct access to web content in a
  Trusted Web Activity or any other kind of web state, like cookies and localStorage".
* **m2.** Needs in the code and not in §1 that move no cell: `pageshow` with `persisted` reloads the page
  (`viewer.js:107`; with n18); `document.wasDiscarded` in the report (`viewer.js:218`; Chromium only, `webview_ios`
  `false`; with n28); `contextmenu` suppressed on the canvas (`viewer.js:210`; `webview_ios` `false`, so a long press on
  iOS is not stopped by it, *theory*); `MessageChannel` between the workers (`view.js:70`, `downloader.js:848`; in
  `bcd.txt` but not named in n11); the `wasm` transport client chosen by `?client=wasm` (`head.js:28`), absent from n10
  and n12.
* **m3.** `docs/app/README.md`'s new line ("Every need of today's page is met … on iOS 26 and 27") moves with B2.
* **m4.** iOS Lockdown Mode is said to turn WebAssembly off in Safari and in apps' web views; if so n4 fails for those
  readers on every route that keeps the page and on none without one (*theory*, not sourced here: the fix row finds
  Apple's or WebKit's own page or marks it not known).

## What the fix row does

`APP-FEATURES-BY-ROUTE-FIX`: corrects the page in place on `claude/app-features-by-route`, each change dated and labelled
(the model is `docs/adr/disk-access.md` §2): B1 in §2 and §In short (the floor 119, its source, the list of built-ins
added to §1 as a need "the language and platform built-ins the code calls", with each first version from MDN, rows added
to `bcd.py` and `bcd.txt` regenerated); B2 (a), (b), (c); M1 in n6, n7 and §6 item 1; m1 to m4; the README line. The
probe (APP-FEATURES-PROBE) should take B2's and M1's cases whatever order the rows run in.

## Verdict

Not ready to merge: two blockers. B1 is a wrong derived floor; B2 is a measured fault of the release on WebKit that the
page's "no need rules out a route" does not weigh. Neither rules a route out from reading alone, and the page's other
cells, its raw rows and its measured citations hold.
