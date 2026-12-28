# Which of the page's needs does each way into a phone app meet, and what does each lose?

*2026-12-24, reading only: no run was made for this page. Labels as in `CLAUDE.md`: **source** (a platform's own page or
MDN's compatibility data, quoted, fetched 2026-12-24), **measured** (a run of ours, named; behaviour on a simulator or an
emulator only, never a phone's time), **derived** (a step written out from those), **theory** (follows from sources, not
checked), **not known** (searched, not found: a case for the probe). The needs are read from `client/` at `2b7610d05`
(`claude/release-v0`'s tip); the routes are [`ways-into-an-app.md`](ways-into-an-app.md)'s (*WA*). It crosses what
*WA* §3, [`../../native/evidence/app-shell-options.md`](../../native/evidence/app-shell-options.md) §2 (*AS*) and
[`../../decode/engines.md`](../../decode/engines.md) (*EN*) hold apart, and repeats their sources by name only.*

*Corrected 2026-12-24 after its review, each place marked: the oldest Android WebView is 119, not 109 (C1: the
built-ins the code calls, n35); the paint on WebKit is a measured fault on macOS runners, not known on a device (C2: n2,
n34); the AV1 decoder is asked for software (C3: n6, n7); Lockdown Mode turns WebGL off in WebKit (C4); and three minor
corrections (C5). Nothing else changed.*

*Corrected again 2026-12-24 after its re-review, each place marked: the oldest Android WebView is 120, not 119 (C6:
`URL.canParse`, n35); n34's second loss not read (C7a); top-level `await` on iOS (C7b); the loss before the first paint
(C7c); what item 11's device check passes on (C7d); Lockdown Mode as theory where it read as fact (C7e); the decoders'
glue and a content policy (C7f). Nothing else changed.*

*Corrected a third time 2026-12-24 after its third review, each place marked: the page's CSS is a need, n36, and its
slice slider's vertical form needs WebView 124; the floor stays 120 with that cost named, by the page's own rule (C8);
`viewport-fit=cover` needs WebView 135, a cell per route (C9); `@starting-style`, the slider's styling on iOS and the
files the CSS was read from (C10). Nothing else changed.*

## In short

**No need rules out a route that keeps the page from reading alone, but one measured fault on WebKit could**
(*corrected 2026-12-24*, C2; it read "No need rules out a route that keeps the page"). Every need the product has today
is met, or done without at a cost we can name, in Android's WebView (current, 159; and back to 120, set by
`URL.canParse`, n35; *corrected 2026-12-24*, C6: it read 119, and before C1 109; on 120 to 123 at the slice slider's
cost, n36, C8) and in WKWebView on iOS 26 and 27, but for the
paint (n2) on WebKit: Safari's view worker stalls about 15 s after a paint and loses its WebGL2 context on every round
on GitHub's macOS runners, and stalls again after a restore (a second loss not read; C7a) (*measured*, [`safari-draws-the-release.md`](../../client/evidence/safari-draws-the-release.md)
§5), the one fix found is not built, and whether a real Apple GPU does the same is not known. (*Corrected 2026-12-26*:
the fix is built, PR 796's bitmap hand-off, reviewed and not merged, and it never stalled on those runners; WebKit's
source shows the stalled call is the transferred WebGL canvas's commit, made on any GPU, and that the hand-off does not
make it, [`page-paint-on-iphone.md`](page-paint-on-iphone.md) §2. Whether the hand-off holds on a device is not measured.) Today's product no
longer needs cross-origin isolation (`client/transport/consumer.js` starts without it since `ad333f40f`), which removed
the one need that differed most between web views.

**What a route loses, need by need, is small but real:**

* **The slice slider on Android WebView 120 to 123** (*added 2026-12-24*, C8). The slider is turned upright by
  `writing-mode: vertical-lr` on a range input (`client/viewer/index.html:64`), which WebView takes for a range slider
  from 124 (*source*: MDN); ~~below it the slider stays horizontal inside its 2 em column at the right edge, a control a
  finger cannot drag along the series (*theory*, not run: no emulator image ships 120 to 123)~~ (*corrected 2026-12-25*,
  *measured* on WebView 120.0.6099.193, an Android 15 preview image, `features-by-route/probe.md` Verdict 6): on 120 the
  slider is drawn upright and drags along the series, but **from bottom to top**, the reverse of 124 and later; 121 to 123
  not run. The reader still steps through every slice: one finger on the
  picture scrolls the slices by default (`client/viewer/touch.js`, "finger: slices"), and the slice's number is shown
  on a touch screen; what is lost is ~~the jump to a far slice and the slider's position~~ the slider's sense, which runs
  against the finger on the picture (*corrected 2026-12-25*). That is a cost we can name, so
  the floor stays 120 (the rule of this section: met, or done without at a cost we can name), not 124.
* **The bar's place under Android's system bars below WebView 135** (*added 2026-12-24*, C9). The viewer asks
  `viewport-fit=cover` and places the bar, the slider and the overlay by `env(safe-area-inset-*)`; WebView reads
  `viewport-fit` from 135 (*source*: MDN). An app targeting Android 15 is drawn edge to edge (*source*, P10), so on an
  older WebView the bar may sit under the navigation bar unless the app insets its view (*theory*: what WebView reports
  as the insets below 135 is not read). It is a shell's choice, not a floor: the native part can inset the view.
* **The full-screen control on iOS.** WKWebView's page has no Fullscreen API (*source*: MDN, `webview_ios: false`); the
  viewer already hides the control where `fullscreenEnabled` is false (`client/viewer/fullscreen.js`). An app owns its
  whole screen anyway, so in an app this loses nothing; in Safari on an iPhone it is already lost.
* **The cache across visits below iOS 26** (`createWritable` from 26, *source*; *measured* undefined on iOS 18.6, a
  function on 26.2). The product's targets are 26 and up (`docs/CLIENTS.md`), so nothing is lost there.
* **The link type and memory figures in the report on iOS** (`navigator.connection`, `deviceMemory`,
  `measureUserAgentSpecificMemory` are Chromium's only, *source*): the report shows `null`. In an app the native part
  can report the link itself.
* **WebTransport in WKWebView before iOS 26.4** (*source*: MDN gives 26.4, MDN's mirror of Safari's version, not Apple's word on WKWebView; *EN* row 7 gives 26 where Network.framework
  loads, 27 unconditionally). Below it the page takes the WebSocket, as it does in a browser.
* **Everything for a reader in Lockdown Mode on iOS** (*added 2026-12-24*, C4). WebKit's own preferences mark WebGL,
  the origin's file system, its writable streams, IndexedDB, WebCodecs AV1 and WebTransport `disableInLockdownMode:
  true` (*source*, W1), and an app's web view follows the device's setting by default (*source*, P9). So the page
  paints nothing there, in Safari and in every iOS route that keeps it (*theory*: WebKit's main branch read, the shipped
  iOS 26 and 27 not run); the app can exclude itself only by the reader's own choice in Settings (*source*, P8).
  WebAssembly under Lockdown Mode is **not known** from Apple's or WebKit's pages. A route without a web view does
  not depend on it (*theory*).

**Pairs that cannot be had together** (*measured*, simulator and emulator):

* **On iOS, shared memory and a loopback link.** A WKWebView page is isolated only over https (`ios-shell.md` i1b), and
  an https page cannot open `ws://127.0.0.1` (i4, WebCore's mixed-content check); the app-scheme page reaches the
  loopback (i3) but is never isolated (i1). So a threaded decoder and a native part on a loopback socket are one or the
  other. Today's product needs neither isolation nor threads, so this binds only a wanted next step.
* **On Android, isolation and an older WebView.** The page is isolated only through the allowlist, which WebView 133
  lacks (*measured*, `viewer-in-app-shell.md`); 162 has it. A threaded decoder would need the newer WebView.

**The cells that would change the decision, all not known, all the probe's cases:** whether the paint holds on
WebKit on a real Apple GPU (n2, n34: on the runners it stalls about 15 s every step or two, *measured*; if a device
stalls too, every iOS route that keeps the page needs the bitmap hand-off, a structural change to `client/view/`,
before it can carry the product; *added 2026-12-24*, C2; *corrected 2026-12-26*: the hand-off is built in the view worker's paint call alone, `client/view/` unchanged,
PR 796, and by WebKit's source a device that ran today's paint would meet the same call, so the hand-off is the iOS
paint whatever a device shows, [`page-paint-on-iphone.md`](page-paint-on-iphone.md)); whether WebCodecs AV1 runs in each
web view and which iPhones decode it in hardware (none of our runs played the AV1 view in a shell); whether WebTransport
in WKWebView on iOS 26.x and in Android's WebView carries a whole series (Safari stalls after 23 MiB on macOS 26,
*measured*, `docs/transport/design.md` T9; WebView never run); how much memory one page may hold before the system ends
its process, on each system (only a device can tell); and whether WKWebView keeps an app-scheme origin's private file
system across relaunches on a phone (26.2 simulator: yes, *measured*).

**Routes without a web view** have no cell here that the page could fail: each need is "the native counterpart"
(§5), and each counterpart is code we write and keep. Their cost is every screen again, not a missing feature.

## 1. The needs, from the code

**Status**: *product* (the shipped viewer uses it), *lab* (only a lab or a test lever), *next* (a wanted next step named
in `docs/`). **Without it**: what the code does today where the feature is missing (*derived* from the code).

| # | need | where | status | without it |
| --- | --- | --- | --- | --- |
| n1 | module workers, nested (decoders inside the downloader's worker) | `client/transport/downloader.js` `new Worker(…, {type: "module"})`; `client/view/view.js`; `client/paint/painter.js` | product | nothing runs: every stage is a module worker |
| n2 | `transferControlToOffscreen`, WebGL2 on an `OffscreenCanvas` in a worker | `client/view/view.js`, `client/paint/paint-worker.js` | product | no paint (no main-thread painter is kept) |
| n3 | WebGL2 integer textures: `R16UI` read by a `usampler2D` | `client/paint/paint-worker.js` | product | no exact paint above 8 bits |
| n4 | WebAssembly with fixed-width SIMD (OpenJPH, dav1d, XXH3 all built `-msimd128`) | `client/decode/wasm/build/README.md` | product | no HTJ2K, no dav1d, no frame check: no build without SIMD is kept |
| n5 | shared memory and isolation: `SharedArrayBuffer`, `Atomics.wait`, threaded WASM | `client/decode/frame-buffer.js` (`pixels: "shared"`); dav1d `simd-mt` | lab; next (a threaded decoder) | the product starts without it (`ad333f40f`); one decoder thread each |
| n6 | WebCodecs `VideoDecoder` for AV1, in a worker, by a per-layout probe, configured `hardwareAcceleration: "prefer-software"` (*corrected 2026-12-24*, C3) | `client/decode/av1.js`, `av1-webcodecs.js:83` | product | dav1d-WASM takes the AV1 view (`av1.js`), exact, slower (*EN* row 2) |
| n7 | AV1 decoded in hardware, by chip | not today's path: n6 asks for software (`av1-webcodecs.js:83`, `docs/av1/README.md`), so hardware needs that line changed (*corrected 2026-12-24*, C3: it read "through n6") | next (speed) | software decode in WebCodecs or dav1d |
| n8 | the origin's private file system: `getDirectory`, `createWritable` | `client/transport/cache.js` | product | the cache holds bytes in memory only: a revisit refills from the wire |
| n9 | storage quota, persistence and eviction (`estimate`, `persist`) | not called by the product | next (the cache's limits, `docs/client/evidence/cache-in-opfs.md`) | the system's eviction decides, unseen |
| n10 | streams: `ReadableStream` readers, `WritableStream`; a BYOB reader with `read(view, {min})` under the lab's `readMin` (*added 2026-12-24*, C1) | `client/transport/ts/session.ts`, `ws-session.ts`, `frame-session.ts:351`; the `wasm` client by `?client=wasm` (`client/viewer/head.js:28`) | product; lab (`readMin`, the `wasm` client) | no transport; without a BYOB reader the default one reads (`frame-session.ts:203`) |
| n11 | transferable buffers in `postMessage`, `MessageChannel` between the workers (*added 2026-12-24*, C5) | `downloader.js`, `decoder.js`, `view.js:70`, `painter.js`, `downloader.js:848` | product | each frame copied once more per hop |
| n12 | `WebTransport` over HTTP/3 with `serverCertificateHashes` when a hash is pinned | `client/transport/ts/session.ts:36` | product | the page falls to the WebSocket and remembers the host a day (`downloader.js`, IndexedDB) |
| n13 | `WebSocket` in a worker, binary | `client/transport/ts/ws-session.ts` | product | no fallback transport |
| n14 | `WebTransport.getStats()` | `session.ts` | product, read where present | the link's counters missing from the report |
| n15 | memory for one page, and what happens at the limit | the decoded window, 256 MiB (`docs/client/design.md`) | product | the system ends the page's process (§3, row n15) |
| n16 | `navigator.connection` `type` and `change`, in a worker | `downloader.js:698`, `:1066` | product | a switch between two live links is not seen until a send fails |
| n17 | `online` and `offline` in a worker | `downloader.js:1061` | product | as n16, for a link lost |
| n18 | page visibility, `pagehide`, `freeze`/`resume` | `client/viewer/viewer.js:106`, `:258`; `consumer.js` forwards them | product | the page is not told it is frozen; the downloader learns at its next send |
| n19 | timers in a worker (`setTimeout`), `performance.now` and `timeOrigin` | `client/view/clock.js` (cine's `timeout` source), `downloader.js` | product | no cine |
| n20 | `localStorage` (preset, usage choices) and IndexedDB in a worker | `client/view/presets.js`, `client/viewer/list.js`, `downloader.js:979` | product | the preset and the host's fallback forgotten at each visit |
| n21 | high bit depth or wide colour on the canvas (`drawingBufferColorSpace`, `drawingBufferStorage`) | not used: the painter writes 8-bit sRGB after its window | next at most (none named in `docs/`) | none today |
| n22 | the screen's refresh: `requestAnimationFrame` on the page | `client/viewer/strip.js`, `touch.js` (cine runs on a timer, n19) | product | the strip's and the gesture's redraws on a timer |
| n23 | pointer events, capture, `(pointer: coarse)`, wheel, keys | `client/viewer/touch.js`, `screen.js`, `viewer.js` | product | no pinch, drag or scroll |
| n24 | `devicePixelRatio`, `ResizeObserver` | `painter.js`, `strip.js`, `viewer.js` | product | a blurred or wrongly sized canvas |
| n25 | Fullscreen API | `client/viewer/fullscreen.js` | product, hidden where absent | the control hidden |
| n26 | screen wake lock | not used | next at most (none named) | the screen sleeps through a long cine |
| n27 | the report at close: `sendBeacon` (64 KiB), `fetch` `keepalive` | `client/viewer/telemetry.js:149` | product | the visit's report lost |
| n28 | the report's device fields: `hardwareConcurrency`, `deviceMemory`, `connection.effectiveType`, `measureUserAgentSpecificMemory` | `client/viewer/telemetry.js:79`, `:99` | product, `null` where absent | `null` in the report (`hardwareConcurrency` also sizes the decoders, `downloader.js:29`) |
| n29 | `crypto.subtle.digest` (the decoders' builds pinned by SHA-256) | `client/decode/wasm-glue.js:14` | product | the WASM builds not loaded |
| n30 | `fetch`, dynamic `import()`, `import.meta.url` | throughout | product | nothing loads |
| n31 | sign-in and cookies | none in `client/` or the server today (*derived*: no cookie, header or token read) | next (a product with readers' accounts) | none today |
| n32 | links that open the viewer (a dialling link, `dial-link.js`), and links that open the app | `client/viewer/dial-link.js`, `head.js` | product (the link); next (the app's) | the link opens the browser, not the app |
| n33 | a secure context (every need above marked so: n6, n8, n12, n29, n5) | where the page is served | product | none of those |
| n34 | the WebGL2 context lost and restored on an `OffscreenCanvas` in a worker: `webglcontextlost` with `preventDefault`, `webglcontextrestored` (*added 2026-12-24*, C2) | `client/paint/paint-worker.js:215`, `:220`; `client/view/view-worker.js:66` repaints on the restore | product | after a loss the view stays black and the worker reports it failed (`view-worker.js:65`) |
| n36 | the CSS and HTML the controls need (*added 2026-12-24*, C8, C9, C10): a range input turned upright by `writing-mode: vertical-lr`; `viewport-fit=cover` with `env(safe-area-inset-*)`; `@starting-style` for the bar's fade; `::-webkit-slider-runnable-track` and `::-webkit-slider-thumb` for the slider's touch styling | `client/viewer/index.html:64` (`#slice`, the input at `:122`); `:5`, `:31`; `:72`; `:95`, `:96` | product | ~~the slider horizontal in a 2 em column, not draggable along the series~~ the slider upright but bottom to top on 120 (*measured*, Verdict 6; *corrected 2026-12-25*; one finger on the picture still scrolls the slices); the bar under the system's bars where the shell draws edge to edge and does not inset the view; the bar shown without its fade; the default slider thumb (*theory*, not run) |
| n35 | the language and platform built-ins the code calls (*added 2026-12-24*, C1): `Promise.withResolvers`; `AbortSignal.timeout`; `structuredClone`; `Object.hasOwn`; `Array.prototype.findLast`; `crypto.randomUUID`; an async iterator over a directory handle; `URL.canParse` (*added 2026-12-24*, C6); top-level `await` in the two entry modules (*added 2026-12-24*, C7b) | `client/view/view.js:67` (at the viewer's start), `view-worker.js:27`, `store.js:102`, `downloader.js:753`; `downloader.js:910`; `consumer.js:206`; `head.js:42`; `client/viewer/screen.js:27`; `viewer.js:96`; `cache.js:112`; `client/viewer/list.js:90` (`dialPort`, at `:106` each time the series list loads) and `dial-link.js:62` (`href`, on a dialling link); `viewer.js:49`, `:63`, `:64`, `:66`, `:110` and `list.js:105` | product | no polyfill in `client/` (*derived*: grep): below `URL.canParse`'s version the series list shows "error: URL.canParse is not a function" and draws no series, and a dialling link refuses; below `Promise.withResolvers`'s `dial` throws a `TypeError` and the viewer does not open (*theory*, not run; C6) |

Added to the brief's list from the code: n10's three sessions, n14, n20's IndexedDB in a worker, n22–n24, n29, n30 and
n33; after the review (*added 2026-12-24*), n34, n35, n36 (C8), and three that move no cell (C5, `bcd.txt`): `pageshow` with
`persisted` reloads the page (`viewer.js:107`; everywhere); `document.wasDiscarded` in the report (`viewer.js:218`;
Chromium's only, `null` on iOS); `contextmenu` suppressed on the canvas (`viewer.js:210`; `webview_ios` `false`, so a
long press on iOS is not stopped by it, *theory*). And one that moves no cell (*added 2026-12-24*, C7f):
`client/decode/wasm-glue.js:9` runs the decoders' glue through `new Function`, so the page needs a content policy that
allows `'unsafe-eval'` (and WebAssembly's compile, `'wasm-unsafe-eval'` at least). In every route that keeps the page
the app sets that policy (Tauri and Capacitor by their config), so no cell moves (*theory*); an app route with a strict
default policy must allow it. Nothing in `client/` uses service workers, WebGPU, `BroadcastChannel` outside telemetry's tests, notifications or
the clipboard (*derived*: grep over the product's files).

## 2. The routes

The page kept runs in one of two engines on a phone (*AS* §2): **Android's WebView** (Chromium, updated from the Play
store, outside our release) or **WKWebView** (WebKit, updated with iOS). The columns below are split by where the page
is served from, because a secure context, isolation and the links to a native part follow from it:

* **A-net**: Android WebView, the page from our server over https.
* **A-app**: Android WebView, the page from the app: `WebViewAssetLoader` on an https origin the app answers — "Loading
  local files using web-like URLs instead of "file://" is desirable as it is compatible with the Same-Origin policy",
  on "the default domain reserved for this: `appassets.androidplatform.net`" (*source*, P1) — or a server on the phone's
  loopback, as `viewer-in-app-shell.md` did (`http://127.0.0.1:47200/`, a secure context as a loopback origin, *theory*
  from the secure-contexts rule, measured to run there).
* **TWA**: a Trusted Web Activity: "rendered by the user's browser, in exactly the same way as a user would see it in
  their browser … except they are run fullscreen" (*source*, P2). Its cells are Chrome for Android's; "The host app
  doesn't have direct access to web content in a Trusted Web Activity or any other kind of web state, like cookies and
  localStorage" (P2; *corrected 2026-12-24*, C5: the quote was not verbatim), so no native part reaches the page but by
  the network.
* **I-net**: WKWebView, the page from our server over https.
* **I-app**: WKWebView, the page on the app's own scheme (`WKURLSchemeHandler`).
* **Tauri** and **Capacitor** are A-app and I-app with their own schemes: Tauri "uses the system Android WebView",
  WebKit "through WKWebView" on Apple's systems (*source*, P3); Capacitor's `androidScheme` defaults to `https` and its
  `iosScheme` to `capacitor` and "Can't be set to schemes that the WKWebView already handles, such as http or https"
  (*source*, P4). So their cells are those columns' (*derived*), and neither adds a feature to the page.
* **Controls**: Chrome for Android, Safari on iOS (the browsers of today), Electron (desktop Chromium; not a phone route).

Versions: Android WebView current is 159 (MDN, released 2026-12-08); "the oldest we would take" is set by the needs, not
chosen here: `URL.canParse` needs 120 (n35), called each time the series list loads and on a dialling link
(*corrected 2026-12-24*, C6: it read "`Promise.withResolvers` needs 119"); `Promise.withResolvers` 119, called at the
viewer's start; the cache 109 (n8); a pinned
certificate hash 100 (n12); the transport 97; every other product need is older (*derived* from §3's source;
*corrected 2026-12-24*, C1: it read "the cache needs 109 (n8), the transport 97 (n12)"). `AbortSignal.timeout` from 103
aborts with an `AbortError`, not a `TimeoutError`, before 124 (*source*); the code catches either alike
(`downloader.js:914`, *derived*). The page's CSS (n36; *added 2026-12-24*, C8) holds one need past 120: the slice
slider's vertical form, 124 for a range input (*source*: MDN, "Supported for select, button, textarea, textual input,
range slider, meter, and progress elements." from 124; 121–123 "Supported for select, button, textarea and textual
input elements."; 119–120 "Only supported for select and button elements."); the floor stays 120 because the slices are
still stepped by a finger on the picture, and the cost on 120 to 123 is named in §In short; `viewport-fit` (135) is a
cell per route, not a floor (C9). On iOS every n35 built-in is 17.4 or older (*source*), so none moves iOS below 26; of
the CSS, `@starting-style` is 17.5 and the slider's `::-webkit-slider-*` styling 18 (*source*), so none moves iOS
below 26 either (C10). Top-level `await` is
`webview_ios` partial from 15 to 26.6, full from 27: "Doesn't support multiple modules simultaneously importing a module
containing a top-level await (see … bug 242740)" (*source*, MDN 8.1.14); the product's two such modules are entries,
`viewer.js` (`index.html:126`) and `list.js` (`list.html:41`), each loaded once and imported by no other module
(*derived*: grep), so the bug's condition is not met on iOS 26 (*theory*, not run; *added 2026-12-24*, C7b). iOS 26 and 27: MDN's current Safari on iOS is 27.3. No run of ours used iOS 27.

The routes without a web view (React Native, Flutter, Compose, .NET MAUI, full Rust) are §5.

## 3. The matrix, the page kept

*Source* cells are MDN's browser-compat-data 8.1.14 (2026-12-17), its `webview_android` and `webview_ios` columns, raw
in [`features-by-route/bcd.txt`](features-by-route/bcd.txt) (made by `features-by-route/bcd.py`). Its `webview_ios`
column equals `safari_ios` on every feature read here but the Fullscreen API (*derived* from the raw rows), so for
WKWebView it is Safari's claim carried over, not a separate test: **theory** for WKWebView where no run of ours says
more. A number is the first version. **M** cells name the run (*VS* `viewer-in-app-shell.md`, *IS* `ios-shell.md`,
*AE* `app-shell-emulator.md`, all under `docs/native/evidence/`).

| # | A-net | A-app | TWA (Chrome) | I-net | I-app | cost without it |
| --- | --- | --- | --- | --- | --- | --- |
| n1 module workers | yes, 80 (S); **M** VS 133, 162 | as A-net | yes, 80 (S) | yes, 15; nested 15.5, their script loading 16.4 (S) | yes (S); **M** VS iOS 18.6, 26.2 | the product does not run |
| n2 `OffscreenCanvas` WebGL2 in a worker | yes, 69 (S) | yes; **M** VS | yes, 69 (S) | **partly** (*corrected 2026-12-24*, C2: it read "yes, 17 (S)"): 17 (S); Safari 27.2 on GitHub's macOS runners stalls the view worker about 15 s after a paint and loses the context every round, and stalls again after a restore, a second loss not read (*corrected 2026-12-24*, C7a: it read "loses the context, every round, again after a restore") (**M** `safari-draws-the-release.md` §5, `where-safari-holds-the-asks.md` §13); a device's answer **not known** (*added 2026-12-26*: PR 796's hand-off does not make the stalled call, [`page-paint-on-iphone.md`](page-paint-on-iphone.md) §2) | **partly** (C2): painted on the iOS simulator in software (**M** VS; its steps waited up to 20 s each, so a 15 s stall would pass unseen, *derived*); as I-net otherwise | no paint; on WebKit, the bitmap hand-off (`where-safari-holds-the-asks.md` §11, proposed, not built) |
| n3 `R16UI`, `usampler2D` | yes, WebGL2 58 (S: WebGL2 is integer textures by spec); **M** VS (painted, \|Δ\| ≤ 1 at a fractional DPR) | as A-net | yes (S) | yes, 15 (S) | yes; **M** VS (\|Δ\| 0) | no exact paint |
| n4 WASM SIMD | yes, 91 (S) | yes; **M** VS (HTJ2K exact) | yes, 91 (S) | yes, 16.4 (S) | yes; **M** VS | no exact frame |
| n5 isolation, `SharedArrayBuffer` | partly: `SharedArrayBuffer` `false`, `threads-and-atomics` `false` (S: MDN); the allowlist and `Document-Isolation-Policy` (S: *AS* S10, S11); **M** VS: no on 133, yes on 162 | as A-net; **M** VS, AE | yes, 89 (S) with COOP and COEP | yes, 15.2 (S); **M** IS i1b: isolated over https | **no** (**M** IS i1, VS: never isolated, COOP and COEP sent) | lab and next only: one thread per decoder |
| n6 WebCodecs, AV1, in a worker | partly: `VideoDecoder` 94 (S); AV1 by codec, asked `prefer-software` (C3), **not known** in WebView; Chromium decodes AV1 with dav1d on every platform (*EN* E24, S) | as A-net | yes, 94 (S); AV1 exact on desktop Chromium (**M** *EN* row 1) | partly: `VideoDecoder` 16.4 (S); AV1 only where hardware exists (*EN* E9–E11, S), so what `prefer-software` gives there is **not known** (C3) | as I-net | dav1d-WASM, exact, slower |
| n7 AV1 in hardware | not asked today (C3: `prefer-software`); **not known** (by chip; *EN* E24: Android's hardware frames come as RGB, so the probe would refuse them) | as A-net | as A-net | **not known** which iPhones (*EN* note 1, U); 10-bit `format` `null` in one report (*EN* E25) | as I-net | software decode |
| n8 private file system, `createWritable` | yes, 109 (S); **M** VS (56 of 56 from the cache) | yes; **M** VS | yes, 109 (S) | yes, 26 (S); none below | yes, 26 (**M** VS: 26.2 yes, 18.6 no) | no cache across visits |
| n9 quota, `persist`, eviction | `estimate` 61, `persist` 55 (S); eviction **not known** | as A-net | as A-net | `estimate` 17, `persist` 15.2 (S); WebKit's deletion rules (*EN* row 10, `cache-in-opfs.md`) | **not known** for an app-scheme origin | unseen eviction |
| n10 streams | yes, 43 (S) | yes; **M** VS | yes (S) | yes, 10.3 (S); transferable streams only from 27 (S), not used | yes; **M** IS i5, VS | no transport |
| n11 transferable buffers | yes (*theory*: in every engine since long before n1; not in the raw rows) | yes; **M** VS | yes | yes (*theory*, as A-net) | yes; **M** VS | a copy per hop |
| n12 WebTransport | yes, 97 (S: MDN); Blink gives it to a secure context with no flag (*WA* O51); **not run** in a WebView | as A-net, from an https origin (P1); from the loopback origin **not known** | yes, 97 (S) | from 26.4 (S: MDN, MDN's mirror of Safari's version, not Apple's word on WKWebView); 26 where Network.framework's functions load, 27 always (*EN* row 7, S); **yes** on the 26.5 simulator, 32 frames exact from our server by hashes (**M** `probe.md` §Verdict 2; *corrected 2026-12-25*, it read "**not run** in WKWebView") | **yes** on 26.5 once the server lists the scheme's origin (`--allow-origin`); refused without (**M**, the same; it read "on a custom scheme **not known**") | the WebSocket |
| n13 WebSocket in a worker | yes (S) | yes; **M** VS (loopback relay) | yes (S) | yes (S); to the loopback **no** (**M** IS i4) | yes; to the loopback yes (**M** IS i3, VS) | no fallback |
| n14 `getStats` | 160 (S); current 159 lacks it | as A-net | as A-net | 26.4 (S) | as I-net | counters missing |
| n15 one page's memory | the render process, which "Multiple WebView instances may be associated with"; the app must handle `onRenderProcessGone` or it "will crash … or be killed" (S, P5); the limit **not known** (a device's) | as A-net | Chrome's tab limits, **not known** | the content process: "WebKit calls this method when the process for the specified web view terminates for any reason" (S, P6); the limit **not known** | as I-net | the page lost; the app reloads it |
| n16 `navigator.connection` | yes, 50, in a worker too (S) | as A-net | yes, 38 (S) | **no** (S) | **no** (S) | a switch seen at the next send (`docs/transport/evidence/apple-network-change.md`); in an app the native part sees it |
| n17 `online`/`offline` | yes (S) | as A-net | yes (S) | yes (S) | yes (S) | a lost link seen at the next send |
| n18 visibility, `pagehide`, `freeze` | yes; `freeze` 68 (S); `WebView.onPause` "does not pause JavaScript" (*WA* O2) | as A-net | yes (S) | visibility 14.5, `pagehide` (S); `freeze` **no** (S) | as I-net | frozen without notice; iOS suspends the app "shortly after" it leaves (*WA* O77) |
| n19 timers in a worker | yes (*theory*: HTML timers on every worker global) | yes; **M** VS (cine not run there; the downloader's timers ran) | yes | yes (*theory*) | yes; **M** VS | no cine |
| n20 `localStorage`, IndexedDB | yes (S) | yes (S) | yes (S); the app cannot reach them (P2) | yes (S) | yes (S); persistence on an app scheme **not known** | settings forgotten |
| n21 high bit depth, wide colour | `drawingBufferColorSpace` 104, `drawingBufferStorage` 122 (S) | as A-net | as A-net | colour space 16.4; `drawingBufferStorage` **no** (S) | as I-net | none today |
| n22 refresh, `requestAnimationFrame` | yes (S); in a worker 67 (S) | as A-net | yes (S) | yes (S); in a worker 16.4 (S); the rate on a 120 Hz iPhone **not known** | as I-net | redraws on a timer |
| n23 pointer events, capture | yes, 55 (S) | as A-net | yes (S) | yes, 13 (S) | yes; **M** VS (slider and wheel driven, a finger not) | no gestures |
| n24 `devicePixelRatio`, `ResizeObserver` | yes (S) | yes; **M** VS (DPR about 2.63) | yes (S) | yes (S); DPR fixed under page zoom before 26.4 (S) | as I-net | wrong canvas size |
| n25 Fullscreen API | yes, 71 (S) | as A-net | yes; the TWA is full screen already (P2) | **no**: `webview_ios: false` (S); `WKPreferences.isElementFullscreenEnabled` from iOS 15.4, "whether a web view can display content full screen" (S, P7), whether it gives the page the element API **not known**; on an iPhone Safari has it "Only available on iPad, not on iPhone" (S) | as I-net | the app's own full screen; nothing lost in an app |
| n26 wake lock | yes, 84 (S) | as A-net | yes (S) | 18.4 (S) | as I-net | the app's native keep-awake (*theory*) |
| n27 `sendBeacon`, `keepalive` | yes (S) | as A-net | yes (S) | yes, 11.3 and 13 (S) | **not known** to an app scheme's own host; to our server over https yes (*theory*) | the report lost |
| n28 device fields | all four (S) | as A-net | as A-net | `deviceMemory`, `connection`, `measureUserAgentSpecificMemory` **no**; `hardwareConcurrency` "clamped to 4 or 8 cores" (S) | as I-net | `null` fields; decoders sized from a clamped count |
| n29 `crypto.subtle` | yes (S) | yes; **M** VS (builds pinned and loaded) | yes | yes (S) | yes; **M** VS | no decoders |
| n30 `fetch`, `import()` | yes | yes; **M** VS | yes | yes | yes; **M** VS | nothing loads |
| n31 sign-in, cookies | the WebView's own cookie store (*theory*) | per origin (*theory*) | the browser's, shared with Chrome (P2: the app has no access) | the web view's store (*theory*) | an app scheme's cookies **not known** | none today |
| n32 links that open the app | App Links (*AS* S20, S) open the app, which loads the page | as A-net | the TWA is opened by its verified site (*AS* §5, S) | Universal Links (*AS* §5, S) | as I-net | the browser opens instead |
| n33 secure context | yes, https | yes: https (P1), and the loopback (**M** VS) | yes | yes | yes (**M** IS i1) | none of n5, n6, n8, n12, n29 |
| n34 context lost and restored (C2) | **not known**: MDN has no WebGL row for `OffscreenCanvas` (its `contextlost_event` is the 2D one, 99); on an element 4.4 (S) | as A-net | as A-net | **partly**: lost and restored, then stalled again, a second loss not read (*corrected 2026-12-24*, C7a: it read "then lost again"), on Safari 27.2 on macOS runners (**M** `where-safari-holds-the-asks.md` §9, §13); on `macos-15-intel`, which has WebGL2 for neither browser, "Safari there lost its context before the first paint, every round of every arm" and the painter's start failed on a `TypeError` (**M** `safari-draws-the-release.md` §5), fixed by reading the limits in `prepare` (`ad5196b11`, in `2b7610d05`; *added 2026-12-24*, C7c); MDN no row, `OffscreenCanvas.contextlost_event` `false` (S) | **not known** (not run) | a black view after a loss |
| n36 CSS for the controls (C8, C9) | the upright slider from 124 (S), ~~horizontal in its column on 120–123 (*theory*)~~ upright but bottom to top on 120 (*measured*, Verdict 6; 121–123 not run); `viewport-fit` from 135 (S): below it, edge to edge (P10) the bar sits under the navigation bar unless the shell insets the view (*measured* on 120 and 133, Verdict 6); `@starting-style` 117 (S) | as A-net | as A-net: Chrome for Android's own versions, the same 124 and 135 (S) | yes: the upright slider 17.4, `viewport-fit` 11, `@starting-style` 17.5, `::-webkit-slider-*` 18 (S) | as I-net | ~~the slider not draggable~~ the slider reversed on 120 (the finger on the picture still steps); the bar under the system's bars; no fade |
| n35 built-ins (C1, C6) | from 120 (S: `URL.canParse`; `Promise.withResolvers` 119; the others 89–109; *corrected 2026-12-24*, C6: it read "from 119") | as A-net | as A-net | from 17.4 (S); top-level `await` partial to 26.6, its bug's condition not met (C7b, *theory*) | as I-net | the series list or the viewer does not open |

**Controls** (*source*, the same raw rows): Chrome for Android has every row that A-net has, plus isolation by COOP and
COEP (n5: `SharedArrayBuffer` 89); Safari on iOS has I-net's rows but the Fullscreen API on iPhones; Electron is desktop
Chromium with its process isolation (*AS* §2, *theory*) and is no phone route.

**Every "no" above** has its source: n5 I-app (**M** IS i1, VS), n13 I-net (**M** IS i4), n16 and n28 on iOS (S: MDN),
n18 `freeze` on iOS (S: MDN), n21 `drawingBufferStorage` on iOS (S: MDN), n25 on iOS (S: MDN). None of them is a need of
today's product that has no fallback (*derived* from §1's status column), so **no route that keeps the page is ruled
out by a "no"** (*derived*). The "partly" of n2 on WebKit is a product need without a built fallback: it rules out no
route from these runners, and it would hold up every iOS route that keeps the page if a device stalls too (*added
2026-12-24*, C2). Lockdown Mode (§In short, C4) is a reader's setting, not a route's cell.

## 4. The link to a native part

From *WA* §4.1 and §5, where each is sourced and run; repeated here only to cross with the needs:

| link | Android WebView | WKWebView | needs it costs |
| --- | --- | --- | --- |
| loopback socket | yes from A-app's loopback origin (**M** VS) | from I-app only (**M** IS i3); never from I-net (i4) | on iOS, excludes n5 (isolation needs I-net) |
| the app's scheme, streamed | `shouldInterceptRequest`, not served whole in that shell (VS setup 5, cause derived) | yes, piece by piece (**M** IS i5) | none of §1 |
| message port, binary | yes (**M** *WA* §5.3, 5 of 6 re-dials) | to iOS 26 not binary; from 27 app to page only, as a Latin-1 string on the main thread (S, *WA* §5.3) | on iOS, n11's zero copy |
| shared memory | an alpha library; offered on WebView 162 (emulator) and 159 (the S23, `page-kept-whole.md` §1), not 133 (**M** *WA* §5.4) | none found | the alpha's (owner's question 2 in `../README.md`) |

## 5. No web view: each need's native counterpart

React Native, Flutter, Compose, .NET MAUI and full Rust run none of the page, so each need reads "the native
counterpart", which is ours to write or already in `client/native` (*WA* §3, §5.7–5.11; *theory* unless named).

| needs | Android | iOS | ours today |
| --- | --- | --- | --- |
| n1, n19, n11 workers, timers, transfer | threads | threads | `client/native`'s view on native threads (`view.rs`) |
| n2, n3, n21, n22, n24, n34 paint | GL ES or Vulkan through wgpu | Metal through wgpu | the wgpu painter, exact on lavapipe only (`docs/native/README.md` M1) |
| n4, n6, n7, n29 decode, check | OpenJPH, dav1d, XXH3 built natively; `MediaCodec` for AV1 hardware | the same; VideoToolbox | native decoders in `client/native`; no hardware path |
| n8, n9, n20 storage | app files | app files | `cache.rs` |
| n10, n12–n14 transport | quinn, or Cronet | quinn, or Network.framework | `transport.rs` on quinn |
| n15 memory | the app's own heap, the system's kill | jetsam | none |
| n16–n18 network and lifecycle | `NetworkCallback` (*WA* O15) | `NWPathMonitor` (*WA* O72) | none |
| n23, n25, n26, n32 screens, gestures, full screen, keep-awake, links | each framework's | each framework's | none: every screen again |
| n27, n28, n31 report, device fields, sign-in | ours | ours | none |

So no need rules out a route without a web view either (*derived*); what each costs is §5's last column, and every
screen (*WA* §4.2).

## 6. Not known: the probe's cases

Each is a case for APP-FEATURES-PROBE's page, run in A-app, I-app and the controls; those marked *device* stay owed on a
device whatever the probe shows:

1. n6: `VideoDecoder.isConfigSupported` for the view's AV1 layouts in Android's WebView and in WKWebView, and whether a
   decode is exact (the client's per-layout probe, as it is, with `hardwareAcceleration: "prefer-software"`, and once
   with `no-preference`, to see what WebKit, whose AV1 rests on hardware, answers to each; *corrected 2026-12-24*, C3).
2. n7: AV1 in hardware, by chip — *device*.
3. n12: WebTransport from A-app's loopback and https origins, and from I-app's scheme on iOS 26 and 27, carrying a whole
   series (past 23 MiB).
4. n9: `estimate` and `persist` for an app-scheme origin; eviction — *device* for the eviction.
5. n15: one page's memory at the limit — *device*.
6. n20, n31: `localStorage`, IndexedDB and cookies on an app scheme, across a relaunch.
7. n22: the rate of `requestAnimationFrame` on a 120 Hz screen — *device*.
8. n25: whether `isElementFullscreenEnabled` gives WKWebView's page the element Fullscreen API.
9. n27: `sendBeacon` from an app-scheme page to our server.
10. n5 in Tauri's and Capacitor's own schemes (their documented headers, *AS* S5) on iOS: isolated or not.
11. n2, n34 (*added 2026-12-24*, C2): in WKWebView on the iOS simulator, the steps of `where-safari-holds-the-asks.md`
    §13 (one step, the loss, seven steps after the restore), each step's paint timed against a 2 s bound, not 20 s; on
    a device, the owner's check that its §12 names (`?preset=on-demand`, the right arrow a few times) — *device*.
    It passes on §13's bound: "all 7 steps after the restore paint, and the view worker's longest silence from the first
    of them is under 2 s"; a silence of about 15 s fails. Safari on the device answers WebKit on an Apple GPU; a
    WKWebView shell (VS's) answers I-app's own cell; that the two agree is *theory* (*added 2026-12-24*, C7d).
    *Run 2026-12-25 on the iOS 26.5 simulator*: passes for I-app and I-net, no context lost, no view-worker silence of
    2 s in 24 rounds, the simulator's Safari the same ([`probe.md`](features-by-route/probe.md) Verdict 4); the device check stands.
12. Lockdown Mode (C4): whether WebAssembly and WebGL2 run in WKWebView with it on, on a simulator if it can be set
    there, else — *device*.
13. n36 (*added 2026-12-24*, C8, C9): on an emulator whose WebView is 120 to 123, whether the slice slider is drawn
    horizontal and cannot be dragged along the series, and whether one finger on the picture steps the slices; in an
    edge-to-edge shell on a WebView below 135, where the bar sits and what `env(safe-area-inset-bottom)` reads.
    *Run 2026-12-25* (`probe.md` Verdict 6, 120 on an Android 15 preview against 133 and 162): upright and draggable but
    bottom to top on 120; the picture steps on all; the inset 0 below 135, the bar under the navigation edge to edge.

## 7. The probe's answers (*measured* 2026-12-25)

The page of §6 run three rounds in the two shell probes on an Android 16 emulator (WebView 133 and 162) and on iOS
26.2 and 26.5 simulators, Chrome and Safari as controls; protocol, rows and scope in
[`features-by-route/probe.md`](features-by-route/probe.md). The cells it moves, each for the versions named:

* n6 (item 1): A-net and A-app **exact**, both layouts, both WebViews; I-net, I-app: not supported on the runner's chip.
* n12 (item 3): A-app from `appassets.androidplatform.net` carries 32 MiB exactly with `serverCertificateHashes`; iOS
  26.2 has no `WebTransport`; on 26.5 ~~the session is refused after the handshake by the stand-in server in every
  WKWebView route and Safari: **still not known** against ours~~ (*corrected 2026-12-25*: the stand-in's log then
  showed the ALPN chosen, not the handshake's end; with the end logged, TLS completed and the client cancelled its
  request) WKWebView carries our server's 32 frames exactly (by `serverCertificateHashes` alone, *measured* 2026-12-25 with no
  CA trusted, a wrong hash refused: `probe.md` §Verdict 5) from I-net, as Safari does, and **from I-app only once the server lists the app
  scheme's origin** (`--allow-origin probe://app`, then 32 frames exact, 3 of 3): with no list, ours refuses
  `probe://app` ("origin not allowed"). The stand-in was refused for want of a max-sessions setting, which ours sends.
  The loopback origin not run.
* Lockdown Mode (item 12, *added 2026-12-25*): set on the web view, WKWebView's page has no WebAssembly, WebGL2,
  `WebTransport`, `VideoDecoder` or IndexedDB on the iOS 26.5 simulator, so the viewer cannot run for a reader in
  Lockdown Mode on any route that keeps the page.
* n9, n20, n31 (items 4, 6): an iOS app scheme has a quota and keeps `localStorage`, IndexedDB and the private file
  system across a relaunch; its cookie is never set. Android keeps all four, **once the shell enables DOM storage**
  (without it `localStorage` is `null`).
* n25 (item 8): `isElementFullscreenEnabled` gives WKWebView's page the element API on an iPhone; Android's WebView
  offers it **only with a `WebChromeClient` that shows the view** (A-net and A-app without one: no).
* n27 (item 9): `sendBeacon` from `probe://` reaches our https server whole.
* n5 (item 10): `probe://`, `tauri://` and `capacitor://` are not isolated with COOP and COEP sent.

## Fixtures and limits

Reading only: MDN's compatibility data is a third party's summary of the engines, mostly from their releases, and its
WebView iOS column is Safari's carried over (§3); Android WebView cells there are the Chromium version's, not a test of a
WebView. The runs cited are behaviour on simulators (iPhone 16, iOS 18.6 and 26.2, Xcode 16.4, a `macos-15` runner) and
one x86_64 Android 16 emulator (WebViews 133 and 162) with software GPUs, one HTJ2K series, no AV1 view, no network
change, over loopback; none gives a phone's time, memory or hardware decoder. No iOS 27 run exists. n2's and n34's
WebKit cells rest on Safari 27.2 on GitHub's Apple-silicon macOS runners, virtual GPUs, one 16-bit grey frame copied 80
times, loopback (those pages' scope); no WKWebView and no Apple GPU there. Lockdown Mode is read from WebKit's main
branch, not from a shipped iOS. The needs are from
the product's files at `2b7610d05`; lab rigs, tests and checks are left out but where §1 marks *lab*. n36's rows were
read from every identifier, CSS and HTML name of the product's scripts, its two pages (`client/viewer/index.html` and
`list.html`, where the CSS lives) and the decoders' built glue (`client/decode/wasm/built/*/*.js`), each row past WebView
120 or iOS 17.4 in MDN 8.1.14 read by hand: most are keyword values the CSS does not use (`anchor-size`, `stretch`,
`white-space: collapse` and the like); the four used are n36's (*derived*; *added 2026-12-24*, C10). The decoders'
glue gave no row past the floor.

## Sources (fetched 2026-12-24 UTC)

* MDN browser-compat-data 8.1.14, `data.json` from the npm package `@mdn/browser-compat-data`; the rows read are
  [`features-by-route/bcd.txt`](features-by-route/bcd.txt), each feature by its key.
* P1 https://developer.android.com/reference/androidx/webkit/WebViewAssetLoader
* P2 https://developer.chrome.com/docs/android/trusted-web-activity/overview
* P3 https://v2.tauri.app/reference/webview-versions/
* P4 https://capacitorjs.com/docs/config (`server.androidScheme`, `server.iosScheme`)
* P5 https://developer.android.com/reference/android/webkit/WebViewClient (`onRenderProcessGone`)
* P6 https://developer.apple.com/documentation/webkit/wknavigationdelegate/webviewwebcontentprocessdidterminate(_:)
* P7 https://developer.apple.com/documentation/webkit/wkpreferences/iselementfullscreenenabled
* P8 https://support.apple.com/en-us/105120 (About Lockdown Mode): "Certain complex web technologies are blocked, which
  might cause some websites to load more slowly or not operate correctly"; "You can exclude an app on iOS or iPadOS so
  that the web content limits are removed for that app." It names neither WebGL nor WebAssembly.
* P10 https://developer.android.com/about/versions/15/behavior-changes-15 (Edge-to-edge enforcement): "Apps are
  edge-to-edge by default on devices running Android 15 if the app is targeting Android 15 (API level 35)." (*added
  2026-12-24*, C9)
* P9 https://developer.apple.com/documentation/webkit/wkwebpagepreferences/islockdownmodeenabled (iOS 16.0): "By default,
  this reflects whether the user has enabled Lockdown Mode on the device."
* W1 WebKit's `Source/WTF/Scripts/Preferences/UnifiedWebPreferences.yaml` at `main` `2136abd80`, applied by
  `WebPage::adjustSettingsForLockdownMode` (`settings.disableFeaturesForLockdownMode()`): `disableInLockdownMode: true`
  under `WebGLEnabled`, `FileSystemEnabled`, `FileSystemWritableStreamEnabled`, `IndexedDBAPIEnabled`,
  `WebCodecsAV1Enabled`, `WebTransportEnabled`, among others; no WebAssembly preference carries it.
* The release's Safari runs: `../../client/evidence/safari-draws-the-release.md`, `where-safari-holds-the-asks.md`.
* *WA*, *AS*, *EN* and the runs *VS*, *IS*, *AE*, by their own source lists.

## For the owner, in plain words

The question was whether anything our web page needs is missing from any of the ways to put it in a phone app. I went
through the page's code and listed 36 things it uses (33 at first, three added after the reviews) — workers, the GPU painting, the compiled decoders, the video
decoder, the file cache, the network connections, gestures, the report at close and so on — and checked each one in
Android's built-in browser view and in the iPhone's, as served from our server or from inside the app.

Nothing on that list rules out keeping the page on paper, but one thing we have already seen could. Every thing the
shipped viewer needs is there on Android's web view from version 120 (not 109 as first written, nor 119 as corrected:
a small JavaScript helper the series list calls each time it loads needs 120) and on iOS 26 and 27, or the page already copes without it. On
Android's web view 120 to 123 one control is drawn wrong: the slice slider on the right ~~stays sideways and too narrow
to drag~~ runs upside down on 120 (*corrected 2026-12-25*, seen on an emulator; 121 to 123 not seen), though a finger on the picture still steps through every slice — so we keep 120 and name that loss rather than
raise the bar to 124. And in an Android app drawn edge to edge, a web view older than 135 may put our bottom bar under
the phone's own buttons unless the app leaves room for them, which the app can do. The exception is
the drawing on Apple's engine: on GitHub's Mac test machines Safari freezes our drawing for about 15 seconds every
picture or two, the fix found is not built, and we do not know whether a real iPhone does the same. If it does, every
iPhone app that keeps our page needs that fix first. And by WebKit's own source, though not yet tried on a shipped iPhone, an iPhone in Lockdown Mode
turns the 3D drawing off in every web page and app web view, so our page would show nothing there unless the reader
exempts the app. Otherwise: on an iPhone there is no full-screen API (an app is full screen
anyway), no network-type signal (in an app the native part can supply it), and fewer device numbers in the report. The
one big difference between the two systems — shared memory between threads — no longer matters to today's product,
which stopped requiring it; it matters only if we later want a decoder on several threads, and on the iPhone that
cannot be combined with talking to the app's native part over a local socket.

What could still change the choice is not known from reading: whether the drawing freezes on a real iPhone, whether the AV1 video decoder works in each phone's web
view and which iPhones do it in hardware, whether WebTransport inside the web views carries a whole series, and how much
memory a page may use before the phone closes it. The first two the probe row can test on emulators and simulators; the
memory limit and the hardware decoder need a real phone. The ways without a web view lack nothing either: there every
item is our own native code, much of it already in the paused Rust client, plus every screen written again.
