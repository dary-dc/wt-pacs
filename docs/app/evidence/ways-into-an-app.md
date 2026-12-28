# Which ways keep the reader's viewer going across a network change in a phone app, and what does each take of ours?

*2026-12-23, by one session that wrote none of the studies it reads. **A survey: this page built and ran nothing.** The trials it asked for (§6) ran the same day on emulators and
simulators, on their own pages; §5, rewritten after them, gives every way one frame, Android and iOS apart. The
question (the owner, 2026-12-23): a new goal, not the October one of a faster native client
([`../../native/README.md`](../../native/README.md)), started from zero: the options read first from the platforms' own
pages, then the earlier studies read against this goal (§2.2), our client counted by module (§3), the options in two
families kept apart (§4), one frame for each (§5). Eliminated only on a sourced hard constraint (`CLAUDE.md`
§Measurement). The subproject's front page: [`../README.md`](../README.md). Corrected in place the same day after a
blind review (§7 lists each change). Extended the same day (§8): iOS's binary buffers into the page, and our
JavaScript on the platform's own engine with no web view (§5.14), and what language each way binds us to (§5.15). Completed the same day (§9): every way between our code and an iPhone's screen from zero, from WebKit's public headers, then Android's, each judged from its source.*

**Labels.** **source**: quoted verbatim from a page fetched 2026-12-23 (§Sources, O1–O102; O84–O102 fetched by §8's session, WebKit at `c6cb3010c`; O65–O80 fetched by a helper of the session that rewrote §5, WebKit's commit not recorded), each quote matched against
the fetched text by this session (Apple's pages through their documentation JSON, Chromium's through gitiles' text
form; a `//` comment's lines joined); **derived**: a step written out from sources or from this repository at
`67bb35c3d`; **theory**: follows, not checked; **not found**: looked for in the sources named and absent;
**measured**: a row of another study, cited at its place. *A1*–*A30* are the sources of
[`../../native/evidence/app-frameworks.md`](../../native/evidence/app-frameworks.md) (*AF*), cited there.
`native-parts.md` is on `claude/native-parts-survey` at `0e2e88df9`, as *AF* cites it.

## The answer

* **Two families, and they do not compete for the same thing.** *The page kept* (§4.1) keeps every line of today's
  client and changes only how its bytes reach it; *no web view* (§4.2) keeps the Rust and, in React Native only, the
  planning logic, and writes the screens and the paint again. A network change is handled in the first by a native
  part beside the page or by the web view's own stack, in the second by the Rust session directly (derived).
* **Of the two ways with no native part, the one that may move is Android's web view fetching over HTTP/3**, and its
  source contradicts itself: Chromium enables moving QUIC sessions on a network change by default on Android (O4), a header says that
  default is set "on Android but not on WebView" (O5), and WebView passes Android's network signals to its stack by
  default (O6), and WebView's own start-up and field-trial code holds no override of that default (read, O61). The emulator
  showed it moves, 20 of 20 switches per WebView (*measured*, §5.5); a phone's WebView is not run.
  A WebTransport session would not move in either case: Chromium's dedicated WebTransport client has no migration
  code (derived, O7). On Apple's side no such way was found: no statement that WKWebView's networking survives a change
  (**not found**, O20–O25).
* **The way with the least new code is the shipped client unchanged in the web view, over its own WebTransport,
  re-dialling on a change as it does in the browser** (§4.1 f): Blink exposes `WebTransport` to a secure context with
  no flag on the interface (O51), and WebKit's trunk turns it on by default for iOS (O52). Both are theory for the
  web views that ship; neither has been run. On Android a Trusted Web Activity keeps that page in Chrome itself.
* **Without a socket inside the phone, the page reaches native code three ways, each sourced:** on iOS a scheme
  handler that streams a response "incrementally" (O20); on Android binary `ArrayBuffer` messages from WebView 116
  (O10, O11) and, in alpha, memory shared between app and page (O13, O14). iOS messages carry no binary type either
  way (O21, O89); from iOS 27 only, the app can hand the page bytes one way as a named buffer, which the page reads
  as a string, Latin-1 or, losslessly, UTF-16 (`asUTF16String()`, §9.1 a13), on its main thread (O84–O87, §5.3).
* **Our JavaScript runs with no web view on both platforms' own engines** (§5.14): JavaScriptCore in the app's process
  on iOS, Android's JavaScriptEngine in an isolated process of the WebView's; neither gives a timer, `fetch`, a worker
  or a canvas, and on Android every call between our JavaScript and the app is an asynchronous message across a
  process (O93–O97, *derived*). A way, not eliminated; not run.
* **Without a web view, sourced constraints fix where the work goes, and eliminate nothing:** React Native has no
  production WebAssembly (O30, O31), so the decoders are native, as they already are in `client/native`; Flutter's
  shaders take no unsigned integers (O38), Android's AGSL is GLSL ES 1.0 (O42), .NET MAUI's canvas is 2D (O45), so in
  each the 12-bit paint is our wgpu painter on a native surface (derived). React Native is the one where our JavaScript
  runs on, after Metro's transpile: 661 lines of planning as they are and 1 424 lines of downloading and view logic
  over stand-ins (§3). In the trial the bytes stayed in Rust, `client/native`'s downloader in place of ours, and
  JavaScript held an index and a shape (§5.7); our downloader over handles is not run. Full Rust keeps the most of ours that is Rust: `client/native` already
  holds the session, the view's downloader, the cache, the paint thread and a desktop winit window (§4.2 e).
* **After the trials (§5, behaviour only, no phone):** every way built so far ran the viewer exact on an Android 16
  emulator and an iOS 18.6 simulator (iOS 26.2 too for the page kept); on Android each way changed under test came through Wi-Fi lost and
  back (the loopback was not changed), the page kept by re-dialling through its link, the no-web-view apps by their Rust session's re-dial, and the web
  view's own HTTP/3 by **moving**, 20 of 20 switches per WebView, against its source's reading (O5). No change was run
  on iOS. On iOS the web view's own links re-dial: WebKit handles no path event and opts nothing in (O65, O66). An app's
  own QUIC may move: `Network.framework`'s if the app opts in with `.handover`, which Apple documents for QUIC (WWDC22,
  O81, *source*; its QUIC reference pages name no migration, O68; untried here), quinn's on the app's rebind (O55);
  Multipath TCP moves with the server's support (O70, O76). Every iOS socket may be taken
  from a suspended app (O78), so every way re-dials on a long absence. The page's own WebTransport (4.1 f) is **owed**.
* **Ranked only where a source decides:** on iOS, of the no-socket links, the scheme handler before messages (O20,
  O21); of the bindings to Rust in React Native, the generated one says of itself "should not yet be used in
  production" (O28), Nitro states no maturity (O26). Nothing else is ranked: no option has been timed
  on a phone for this goal, and a trial shows only that a way is possible.
* **The trials** (§6): the page kept with the shipped client on its own WebTransport, each no-socket link and
  Android's HTTP/3 `fetch`; React Native with our downloader on Hermes and the Rust under it; a third worth its cost:
  the shipped browser viewer with frames held ahead across an emulated change, the way back that needs no app; and
  one trial each for Flutter, Compose, .NET MAUI and full Rust, named in §5 even where none is planned.
* **Every way, from zero (§9): on the iPhone, 37 ways between app and page, 15 with no page, 5 that keep the page to
  the controls**, each with its copies, threads, worker, memory, the app away and back, and the App Store's rule. With no socket at all and exact frames, four kinds stand: the scheme handler (from iOS 11, run), whose
  request also carries the page's ask as a body (O105, *derived*, new); the named buffer, iOS 27 only, one way; the
  app's own paint under a transparent page that keeps only the controls, its gestures kept native by `hitTest` (not run); JavaScriptCore with no page (not
  run). Out, each by its source or a labelled step: the pasteboard (a user gesture, O110), BrowserEngineKit (the EU's terms, Japan's not read: browsers and in-app browsing that "doesn't include content embedded within or only obtainable via the app",
  O107), images and video (8-bit or lossy, *theory*), documents and user scripts per frame (a navigation, *derived*), WebKit's private interfaces (2.5.1, O130). Also in:
  the page's own WebSocket to the server, and a Safari web extension that gives the viewer, still in Safari, native code
  with no socket (asks out and answers back as JSON; nothing pushed from the app, O131). Memory shared with the page:
  none in iOS's public headers (O133).
  Two trials appended: the named buffer, and the paint under the page.

## 1. The goal, before any option

**The reader's viewer goes on across a network change, on Android and on Apple devices.** Five conditions, each with
what would show it met (behaviour on an emulator or simulator, times only on a phone):

| condition | shown met when |
| --- | --- |
| **goes on across a change**: Wi-Fi lost, Wi-Fi found, mobile to Wi-Fi, the app sent away and back | the frame asked next after the change is painted with no act of the reader, and its wait is no longer than the shipped browser viewer's on the same phone and change. That wait is **not measured**. The one switch measured, 1.6–2.7 s on Wi-Fi lost (*measured*, one phone, [`candidate-discovery.md`](../../native/evidence/candidate-discovery.md) §1), is a lab page's: it "asks one frame at a time, so nothing is held ahead: the worst case for a reader". It is a stand-in, not the reader's wait |
| **frames exact as today** | every frame asked exact is checked against the ingest's digest and painted equal to the decoded pixels, as the page's own check does (`client/viewer/check.mjs`) |
| **no slower than the browser's viewer** | first picture, full fill and a jump's frame on the same phone, link and series, interleaved against the browser's viewer: none worse beyond the run's noise |
| **the least new code to keep** | the lines written and kept per platform, counted; the lines of today's client kept as they are, counted (§3) |
| **fits the web platform as it is, the browser a way back** | the same series opens in the browser's viewer, the server changed only by what the way adds beside its served path; a link opens the study in either |

**Not asked:** a client faster than the browser's (the October goal); a desktop app; a rewrite for its own sake, which
comes among the last options and is weighed only where it is the one way to meet a condition.

## 2. The options from zero

### 2.1 From the platforms' own pages

What each platform offers an app for this goal, before any of our studies (source):

* **Android's web view.** HTTP/3 by itself: "By default, when connecting to a new server, WebView attempts both a HTTP3
  (QUIC) and HTTP2 connection, choosing the one that responds faster" (O1), and an app can ask "to prefer HTTP3
  connections for these origins" (O1). The page's online state is the app's to set: "This is used to set the
  JavaScript property window.navigator.isOnline and generates the online/offline event" (O2). Pages served by the app:
  `shouldInterceptRequest`, where "If the return value is `null`, the WebView will continue to load the resource as
  usual. Otherwise, the return response and data will be used" (O8), the body an `InputStream` of which "Callers must
  implement `InputStream.read(byte[])`" (O9). Messages: `ArrayBuffer` over `JsReplyProxy` and the message listener,
  "Please note that this API will only be available from WebView version 116" (O10). Shared memory, alpha (O13, O14).
  WebTransport: Blink's interface is `Exposed=(Window,Worker), SecureContext` with no runtime flag on it (O51), so it is
  in WebView as in Chrome wherever the page is a secure context (theory; not run in WebView).
* **Android's platform.** `NetworkCallback.onAvailable`, "Called when the framework connects and has declared a new
  network ready for use", and `onLost` (O15); `Network.bindSocket`: "All data traffic on the socket will be sent on this
  `Network`" (O16). The platform's own HTTP stack moves QUIC: "active QUIC connections will be migrated onto the new
  network when the platform indicates that the default network is changing" (O17), and "The features are only
  available for QUIC connections and the server needs to support connection migration" (O18).
* **Apple's web view.** A scheme handler streams: "You may call that method multiple times to deliver data
  incrementally, or call it once with all of the data" (O20). A message's body: "Allowed types are" NSNumber,
  NSString, NSDate, NSArray, NSDictionary and NSNull (O21, the six named by link): no binary type; the same six for
  arguments into the page (O89). From iOS 27, bytes into the page as a named buffer, read as a string (O84; §5.3). WebTransport:
  "Added support for WebTransport" in Safari 26.4 (O22). In WKWebView, **on by default at WebKit's trunk**:
  `WebTransportEnabled` takes `WebKit: WebKit::defaultWebTransportEnabled()` (O52), which returns `true` under
  `HAVE(WEBTRANSPORT_WITHOUT_SOFT_LINKING)`, defined for iOS from a minimum of 27, and under `HAVE(WEBTRANSPORT)`, iOS 26
  and up, when the Network framework's WebTransport functions load (O52b, O52c; derived). For the shipped iOS, theory.
* **Apple's platform.** Multipath TCP handover, "seamless handover between Wi-Fi and cellular in order to preserve the
  connection", with an entitlement (O24); on a better path, "If you can migrate your work to a new connection, try
  establishing a new connection. Once that new connection is ready, cancel the original connection" (O25).
* **The frameworks without a web view**, each in its own words: React Native's New Architecture, "enabled by default"
  since 0.76, JSI "to hold a reference to a C++ object" (O26b); Nitro's "zero-copy" `ArrayBuffer` (O26);
  `uniffi-bindgen-react-native`, "early development" (O28); Worklets, "Version: 0.15" in its docs, 0.14.3 npm's latest
  (O29, O63); Hermes's WebAssembly, "an
  early preview" (O30); react-native-webgpu (O32); Flutter's `dart:ffi` (O36) and flutter_rust_bridge, "officially
  Flutter Favorite" (O37); Compose Multiplatform "Stable" on Android and iOS (O40); .NET MAUI, iOS 15 and Android 7 and
  up (O43); Slint: "Slint applications written in Rust or C++ can be cross-compiled to iOS and run on iPhones, iPads,
  and their respective simulators" (O53; the "tech-preview" of O47 was 1.12, June 2025); winit has `android` and `ios`
  platform modules (O54); Dioxus's "experimentally with WGPU" (O48); egui's own frame, eframe, naming no iOS (O49);
  Makepad's build tool with iOS and Android targets (O62); wgpu's Metal and Vulkan "First Class Support" (O50).

### 2.2 The earlier studies, read against this goal

| claim used | where | for this goal |
| --- | --- | --- |
| "the reader does not notice a network change" is the requirement, over "the connection migrates" | `candidate-discovery.md` §The answer | **holds**: it is §1's first condition |
| frames held ahead deep enough to cover a switch (E) | `candidate-discovery.md` §2 | **holds**, for every option; the third trial (§6) |
| Electron is out on phones | `app-shell-options.md` §The answer | **holds** |
| a Trusted Web Activity with a native part: "survives, **new**", the page in Chrome itself | `candidate-discovery.md` §2.1 | **holds**, as 4.1 f's Android host: isolation and WebTransport as in the browser (theory there) |
| Tauri 2 recommended as the shell: "the only shell found whose official pages name both phones and computers" | `app-shell-options.md` §The answer | **moot** as a reason (no desktop asked); Tauri stays a host whose relay is Rust in its own process, no binding |
| the loopback WebSocket keeps the client unchanged | `app-shell-options.md` §3, `native-parts.md` (a) | **holds**; 4.1 f keeps it unchanged with no link at all |
| Android `ArrayBuffer` messages; iOS native to page in binary **not found** | `app-shell-options.md` §3 | **holds to iOS 26**; from iOS 27 a buffer, one way, read as a string, Latin-1 or UTF-16 (O84–O87, §9.1 a13) |
| on iOS the page is served on the app's own scheme, the loopback blocked from `https` | `docs/native/design.md` §Rules, `ios-shell.md` i3, i4 | **holds** |
| the shipped page's guard stops a page that is not isolated; the app's scheme is not isolated | `app-frameworks.md` §1, `ios-shell.md` i1 | **holds**; the owner's decision there stays open |
| B on Android: the page's HTTP/3 `fetch`, "which Chromium then moves on every switch" (theory) | `docs/native/design.md` §Open 1 | **re-open**: O4 against O5 (§4.1 e) |
| "No browser moves a WebTransport session" | `docs/native/design.md` §Rules | **holds**; WebView's dedicated client has no migration code (O7) |
| `addJavascriptInterface` is out as a frame's link; an own engine on iOS is out | `native-parts.md` §The answer | **holds** |
| the transport session as one Rust crate, WASM in the browser, native in the app, bindings generated | `native-parts.md` (d) | **holds**: the generator also targets WASM "using wasm-bindgen" (O28); React Native is where it pays (§4.2 a) |
| React Native's engine lists no `Worker`, `WebAssembly`, WebGL | `app-frameworks.md` §2 | **holds**; Hermes's WebAssembly is a preview (O30) |
| none of the four frameworks runs the page's JavaScript as it is | `app-frameworks.md` §The answer | **re-open** in part: React Native runs the planning logic with stand-ins (§3) |
| ".NET MAUI · React Native: **no Linux**", "fails desktop first" | `docs/native/README.md` §4 | **moot**: no desktop asked |
| Flutter: "five texture paths" | `docs/native/README.md` §4 | **moot** in part: two on phones (a `CVPixelBuffer` on Apple, `SurfaceProducer` on Android) |
| Slint: "all five (iOS in Rust only)" | `docs/native/README.md` §4 | **holds**: its current iOS guide names no preview (O53) |
| Compose Multiplatform: iOS stable since 1.8.0 | `docs/native/README.md` §4 | **holds** (O40) |
| a native client "earns its place only where it beats the browser on a measurement" | `docs/lines/native.md` §Goal | **moot**: this goal's bar is "no slower" |

## 3. Our client by module

Counted at `67bb35c3d` (derived): lines of the product's files, tests, checks, rigs and built glue left out. **As it
is**: the code runs unchanged in a JavaScript engine that is not a browser (Hermes, A2, A3) **after Metro's
transpile**: Hermes excludes "Other features added to ECMAScript after ES6 not listed under "Supported"" and lists ES
modules "In Progress" (O57), so lowering the syntax is the bundler's (theory that Metro lowers all of ours);
`setTimeout`, `performance.now` and `structuredClone` are taken as React Native's globals (theory, not checked). **A
stand-in**: its logic runs and a browser feature under it, at the seam named, is replaced by a module of the same
shape; **no**: what it does is a browser feature, so it is replaced, not ported. Inside a web view every module runs as
it is: the page is the web view's.

| module | files | lines | browser features it uses | outside a browser |
| --- | --- | --- | --- | --- |
| transport | `client/transport/ts/` (5 files); the Rust session `client/transport/wasm/src/` | 715 TS; 872 Rust | `WebTransport`, `WebSocket`, `ReadableStream`, `TextDecoder` | **no** for WebTransport (none in Hermes or React Native, A2, A3, O34); React Native's WebSocket takes `'arraybuffer'` (O33) and its own `fetch` does not stream (O35), but Expo's does: "expo/fetch provides a WinterCG-compliant Fetch API that works consistently across web and mobile environments", with a `resp.body.getReader()` example (O56); the Rust session targets WASM and has a native twin, `client/native` (2 348 lines without tests, `build.rs` and its example, 3 201 with them; `wt-pacs/1` on quinn) |
| planner | `client/view/controller.js`, `store.js` | 661 | `setTimeout`; two dynamic `import()` in `valueAt` (`controller.js:505`) | **as it is**, after Metro's transpile (the two imports bundled: theory) |
| downloader | `client/transport/downloader.js` | 963 | the decoders' `Worker` by `new URL(…, import.meta.url)` (`:762`), the transport by dynamic `import()` (`:834`), the transport file by `fetch` (`:822`), `cache.read` and `cache.write` (`:329`, `:389`), `navigator.connection` (`:643`), `online`/`offline` (`:915`–`916`), `navigator.hardwareConcurrency` (`:26`) | **a stand-in** at each of those seams; its order, queue, re-dials and per-frame records run. It carries every frame's bytes, to the cache and to the decoders |
| consumer | `client/transport/consumer.js` | 267 | `postMessage` to the downloader, the `crossOriginIsolated` check; its page hooks return when there is no `document` | **a stand-in** for the message seam and the isolation check |
| cache | `client/transport/cache.js` | 119 | the origin's private file system (`navigator.storage.getDirectory`) | **no**: replaced by a file store of the same shape |
| decoders | `client/decode/` (12 modules); three WASM builds (OpenJPH 260 kB, dav1d 623 kB, XXH3 12 kB) | 950 JS | `WebAssembly`, `VideoDecoder`, `fetch`, a worker | **no** for the glue (no production WebAssembly, O30, O31); the decoders are C and C++ and build natively, as `client/native` does; the AV1 payload's reader and the HTJ2K range pass are plain logic |
| painter | `client/paint/paint-worker.js`, `painter.js`, `voi.js` | 400 | WebGL2 on an `OffscreenCanvas` in a worker, `R16UI` textures by a `usampler2D` | **no**: our wgpu painter (`client/native`) or a framework's GPU path; the window table `voi.js` is plain logic |
| the view's worker | `client/view/view-worker.js`, `presets.js` | 194 | its messages, a lab check by dynamic `import()` (`view-worker.js:55`); `localStorage` (`presets.js`) | **a stand-in** for the messages and the presets' store |
| the view and its clock | `client/view/view.js`, `clock.js` | 280 | a `Worker` by `import.meta` (`view.js:5`, `:25`), `transferControlToOffscreen`; `SharedArrayBuffer`, `Atomics.wait` and `requestAnimationFrame` (`clock.js`) | **no**: one native thread holding the frames and the clock |
| interface | `client/viewer/` (12 files) | 1 303 | the DOM, `fetch`, `history`, `location`, `localStorage`, `visibilitychange`, a 2D canvas | **no**: every screen again |
| telemetry | `client/telemetry/`; `client/viewer/telemetry.js` | 1 595; 150 | `performance`, `crossOriginIsolated`, `WebTransport` wrapped, `ReadableStream` | **a stand-in** for its records; its taps wrap the browser's transport and move with it |

*Corrected 2026-12-25*: `clock.js` now holds `performance` and `setTimeout` only, not shared memory, `requestAnimationFrame` or `MessageChannel`; the scan by file at `230602b40`, and every other engine: [`engine-without-web-view.md`](engine-without-web-view.md) §3.

So (derived), in a JavaScript engine without a browser and after Metro's transpile, of the 2 484 lines of planning,
downloading and view logic, 661 run as they are, 1 424 run over stand-ins at the seams named, and 399 are replaced.
The transport, the decoders' glue, the painter and the screens, about 3 400 lines, are replaced too. The Rust that
replaces the transport and hosts the decoders natively exists, paused: `client/native` holds the session
(`transport.rs`), the view's downloader and decoders on native threads (`view.rs`), the cache of checked frames
(`cache.rs`), the painter, exact, |Δ| = 0 in 54 cells on lavapipe only (`paint.rs`, `docs/native/README.md` M1), its
paint thread (`screen.rs`) and a desktop winit window (`window.rs`, built with winit's X11 and Wayland features only).

## 4. Sub-options by what is taken

### 4.1 The page kept

Every line of §3 is kept; what changes is the link between the page and what fetches its frames.

* **(a) Loopback WebSocket** to a native QUIC part in the app: the client unchanged on its `"ws"` transport
  (`app-shell-options.md` §3); the native part moves or re-dials on the OS's signal (O15, O16; on iOS O25), and on iOS
  a TCP leg to the server could ride Multipath TCP handover instead (O24, `candidate-discovery.md` G). Android and iOS
  (from the app's scheme, `ios-shell.md` i3).
* **(b) A scheme the app answers**, a streamed body as the frames' carrier: iOS streams it (O20); Android's
  `shouldInterceptRequest` hands back an `InputStream` (O9), and Chromium streams it: the loader sends the response
  "if possible now", then reads block by block (O60), as
  [`local-link-cost.md`](../../native/evidence/local-link-cost.md) §2.1 read it, with a held tail read in source: `Read` loops
  `while (remaining_length > 0)` until 64 KiB or the stream's end (derived there), **refuted** on one phone: a 100 KiB
  response then a 2 s pause reached the page whole (`local-link-cost.md` §6, on `claude/phone-sitting-1-read`). One
  new carrier behind `TransportSession` (`docs/CLIENTS.md` §The seam), asks as requests.
* **(c) Messages**: Android, `ArrayBuffer` both ways (O10, O11, O12), WebView 116 and up; iOS, no binary in a body
  (O21), so base64 or (b), and from iOS 27 a named buffer one way, app to page (O84; §5.3). One new carrier.
* **(d) Android's shared memory**: "Adds `SharedArrayBuffer` which supplies a `ByteBuffer` for the shared memory, this
  can be used in `WebMessageCompat`" (O13), **alpha** (1.19.0-alpha, O13, O14); the page cross-origin isolated by the
  allowlist, "WebView does not enable this feature by default because WebView does not support renderer process
  isolation" (O3), with the `Document-Isolation-Policy` header (O3). The one way a native decoder's pixels reach the
  page without a copy (`native-parts.md` (b), theory). One new carrier and the native decoders.
* **(e) Android's HTTP/3 `fetch` in the web view, no native part.** The page's frames over HTTP/3 requests to the
  server, which the web view's stack may move. Chromium: "Network-change migration requires NetworkHandle support,
  which are currently only supported on Android" and `kMigrateSessionsOnNetworkChangeV2Default =
  base::FEATURE_ENABLED_BY_DEFAULT` under `IS_ANDROID` (O4); but "This is needed as a workaround to set this value to
  true on Android but not on WebView (until crbug.com/1430082 has been fixed)" (O5); and WebView will "Propagate
  Android's network change notification signals to the networking stack", on by default (O6). WebView's own field
  trials and start-up code were read: no `kMigrateSessionsOnNetworkChangeV2` or `migrate_sessions` in
  `aw_field_trials.cc`, `aw_main_delegate.cc` or `aw_browser_context.cc` (O61); the variations a server may send are
  not readable, and crbug 1430082 is not public. So moving is **theory leaning to "moves"**, and the emulator's
  server-side view of the connection decides it (§6). It needs a frame door on HTTP/3 at the server
  (`docs/native/design.md` §Open 1, B) and a new carrier in the page. **Apple:** no counterpart found.
* **(f) The shipped client unchanged in the web view, over its own WebTransport**, re-dialling on a change as it does in
  the browser: no carrier, no frame door, no native part; the app is the shell. It needs WebTransport in the web view
  (Android: O51; iOS: on by default at WebKit's trunk, O52; both theory for the shipped web views) and, for the cine
  clock's `SharedArrayBuffer`, the page isolated: on Android by the allowlist and `Document-Isolation-Policy` (O3); on
  iOS the app's scheme is not isolated (`ios-shell.md` i1), so the owner's decision on the start-up guard bears here
  too. On Android a **Trusted Web Activity** hosts the same page in Chrome itself, isolation and WebTransport as in the
  browser (`candidate-discovery.md` §2.1, theory there). Its bar is §1's own: the browser's re-dial, no worse.

### 4.2 No web view, so nothing between page and app

The screens written again; our Rust kept; frames go from the Rust session to the Rust decoder to a native surface
(derived). They never enter the framework's language except in React Native, where our downloader carries them
(§3, §6 trial 2).

* **(a) React Native**, our JavaScript planning and downloading logic on Hermes, the Rust under it. Bindings:
  hand-written JSI ("to hold a reference to a C++ object", O26b), whose own `ArrayBuffer(IRuntime& runtime,
  std::shared_ptr<MutableBuffer> buffer)` wraps native memory with no copy and no further library (O58, theory), Turbo
  Modules, whose codegen types list no `ArrayBuffer` (O27, **not
  found**), Nitro, "Passing an ArrayBuffer between JS and native is zero-copy" with non-owning buffers "not
  thread-safe" (O26), whose V1 "requires React Native 0.88 or newer" (O26c), a nightly on npm while the released 0.37.2
  takes any version and React Native's latest is 0.89.1 (O63), or `uniffi-bindgen-react-native`, generated from Rust, `Vec<u8>`
  as `ArrayBuffer` (O28b), "still in early development, and should not yet be used in production" (O28). Threads:
  Worklets, "runs JavaScript code on more than one thread" (O29), whose worker runtimes carry `WebSocket` and
  `AbortSignal` but mark "Response streaming ❌" (O59): a ready stand-in for the downloader's worker, its bytes through
  a binding, not `fetch`. WebAssembly: Hermes's is "an early preview" and "not
  yet ready for production use" (O30, a Hermes developer's own blog, not the project's docs); react-native-webassembly
  runs Wasm3, an interpreter (O31). Paint: our wgpu painter on a native view; or react-native-webgpu, "WebGPU for
  React Native, powered by Dawn" (O32), `r16uint` in it **not found**, its 0.30.0 needing `react-native >= 0.81` and
  Worklets (O63); expo-gl's WebGL2 partial (A7).
  The trial bound the Rust by a hand-written module through React Native's interop layer, no call carrying a frame,
  and ran `client/native`'s downloader in place of ours (§5.7). Expo's DOM components are the page kept (§4.1), not this.
* **(b) Flutter** by `dart:ffi` (O36) and flutter_rust_bridge (O37); shaders: "Unsigned integers and booleans aren't
  supported" (O38), so our painter renders into a `Texture` (O39, *AF* §4). The plan is `client/native`'s, already Rust, unchanged in
  the trial (§5.8); in Dart it would be a port (*theory*).
* **(c) Compose** on Android, Compose Multiplatform on iOS ("Stable", O40); Kotlin; AGSL "fixes its GLSL feature set
  at GLSL ES 1.0" (O42), which has no integer textures (theory, from GLSL ES 1.0), so our painter on a `SurfaceView` or
  the `UIKitView`'s layer. The planning logic in Kotlin or Rust.
* **(d) .NET MAUI**: "iOS 15.0 or higher", Android 7.0, for .NET 11; iOS 12.2 and Android 5.0 for MAUI 9 and 10 (O43); a major version supported "a minimum of 6 months after a
  successor" (O44); its canvas "on which 2D graphics can be drawn" (O45); native code through "a pattern for accessing
  native SDKs" (O46); on iOS, for Xamarin.iOS: "Since you can only use static libraries on iOS, there is no external shared
  library to link with, so the path parameter in the DllImport attribute needs to use the special name `__Internal`"
  (O82, *source*; scope: MAUI's predecessor, whether it holds unchanged for .NET for iOS **not read**). C#.
* **(e) Full Rust**: `client/native` as §3 counts it, the plan included (`view.rs`), so no binding and no second
  language; its window through winit, which has `android` and `ios` modules (O54), its winit build today desktop only
  (§3). A Rust interface on it: Slint, cross-compiled to iOS through its winit backend (O53); Dioxus, "rendered with
  either the platform's WebView or experimentally with WGPU" (O48); egui through our own wgpu and winit, which O49's
  eframe, naming no iOS, does not rule out (theory); Makepad, iOS and Android targets (O62); wgpu's Metal and Vulkan
  "First Class Support" (O50).

* **(f) Our JavaScript on the platform's own engine**, no web view and no React Native: native screens; the planner
  (`controller.js`, `store.js`, `clock.js`, `depth-cut.js`) on JavaScriptCore on iOS or Android's JavaScriptEngine,
  "without creating a WebView instance" (O94); the Rust session, decoders and painter beside it, as in 4.2 a (§5.14).

## 5. One frame a way, Android and iOS apart

*Rewritten 2026-12-23 after the trials, at the owner's word that theory is the base of this phase and a trial shows
only that a way is possible.* Every way of §4 in the same rows, Android and iOS in their own columns, since what each
platform allows differs. No way is ranked where no source or measurement decides (§The answer says where one does). Labels as
the head of this page; a cell with no label is derived from §3 and §4.

### 5.0 What every frame shares

**A change, in round trips** (*theory*, the terms of
[`apple-network-change.md`](https://github.com/dary-dc/wt-pacs/blob/claude/apple-network-change/docs/transport/evidence/apple-network-change.md)
§3, on `claude/apple-network-change` at `6529c618a`): `S` the device's own switch; `D` the time until the client
knows; `T` the transport file fetched before a dial (2–3 `R`); the dial `2.1R` (QUIC's handshake and WebTransport's
`CONNECT`); `R` one ask's round trip; `X(F)` a frame half received when the path went, sent again whole. A **re-dial**
costs `S + D + T + 2.1R + R + X(F)`; a **move** (the same QUIC connection on the new path) `S + D + R + X(f)`, `f` the
part still owed. On one Android phone's mobile path `R` was 49–111 ms at the server (*measured*, there), so `T + 2.1R`
is 0.20–0.57 s (*derived*, there). Where the frames reach the page through the app (4.1 a–d), `T` is served by the app
itself, with no network round trip (*derived*: the shell answers the transport file).

**The three events.**

* **Wi-Fi lost.** The path under every connection goes; the OS names a new default network. Android tells an app with
  `NetworkCallback.onLost` and `onAvailable` (O15); iOS with a path monitor's update and a connection's
  `betterPathUpdateHandler` (O25). A page learns only by its own sends failing, or by `online`/`offline`.
* **Wi-Fi back.** The old path (mobile) still works; the OS prefers the new one. Nothing breaks: a client that does
  nothing stays on mobile until the OS takes that path away (*theory*). A client that follows the OS dials on Wi-Fi
  first and drops the old session after (make-before-break), or moves.
* **The app away and back.** Android leaves a backgrounded app's process and sockets running until the platform's power
  rules restrict it (§5.12); iOS suspends the app, and a suspended app's sockets may be taken from it:
  "your app should close the listening socket when it goes into the background and reopen it when it comes back into
  the foreground" (TN2277, quoted in `local-link-cost.md` L8). On return the client re-dials if the server's 30 s idle
  timeout or the OS ended the session (`D` is the first send's failure), else carries on.

**The page's files on Android.** Every Android trial of the page kept served the page from the shell's own loopback
server, whatever carried the frames: the decoders' worker files slipped past the interception hook
(`viewer-in-app-shell.md` setup run 5, its cause *derived*, not shown). So on Android a listener exists under every
link as built, and "no socket" below means the frames' link only.

**Copies** are counted on one basis where a way has two: from the QUIC stack to the bytes the page or the decoder
holds (`local-link-cost.md` §2, the decoder's own input copy left out), and, for the ways without a web view, from the
socket to the screen as each trial derived it.

**Where the drawing runs** is *theory* for every way, from the code, a trial's rows cited where they name a thread.

**Our code, counted at `67bb35c3d`** (§3): about 6 000 lines of JavaScript and TypeScript in the page, telemetry
apart; `client/native`'s Rust, 2 348 lines without tests, holding a session, the plan, the decoders, the cache and the
painter.

### 5.1 The page kept (4.1 a), over a loopback WebSocket

| | Android | iOS |
| --- | --- | --- |
| how it works | The page is today's, in the system web view. A native part in the app holds the QUIC session to the server and listens on `127.0.0.1`; the page's client, on its WebSocket carrier, dials it as it would a server. | The same; the page is served on the app's own scheme, since a page on `https` may not reach the loopback (`ios-shell.md` i3, i4). |
| needs from the platform | a listening socket; cleartext to the loopback allowed for the page (*theory*) | a listening socket while in the foreground; a scheme handler for the page (O20) |
| Wi-Fi lost | The loopback stays up. The part's QUIC session fails or is told: on `onLost` it re-dials on the new network (`Network.bindSocket`, O16) or, if it is quinn, moves (`rebind_abstract`, O55). If the part closes the page's socket, the page re-dials through it (`T` local); if it keeps it, the part re-asks what was owed itself (*theory*: neither form is built; the trial's part was a relay, and **no change was run on this link**). A re-dial `S + D + 2.1R + R + X(F)`, a move `S + D + R + X(f)`. | As Android, told by the path monitor (§5.12). The part, if quinn, moves by a rebind (*theory*: quinn untested on iOS, `migrating-client.md`); if `Network.framework`, it moves with `.handover` set, which Apple documents for QUIC (*source*, O81; untried), else re-dials (§5.12). A TCP leg could ride Multipath TCP handover (O24). |
| Wi-Fi back | The part dials on Wi-Fi before closing the mobile session (`onAvailable`) or moves; the page sees nothing (*theory*). | As Android, on `betterPathUpdateHandler` (O25). |
| app away and back | The part and the page keep running while the platform allows (§5.12); on return, a frame asked (*measured*, the shell trial). | Apple advises closing the listening socket on leaving and reopening it on return (TN2277, L8), so the page's link breaks at a return and the page re-dials inside the phone, with no network round trip if the part's session survived (*theory*); a frame asked on return (*measured*, simulator, but the relay listened on the host, so an in-app listener is untested). |
| what binds its speed | The network: a frame 53–65 ms and a 34 MB fill 6.9–8.4 s on LTE, against the loopback's 1.17–6.54 ms and 27.3–224.1 ms by §3's bands (`local-link-cost.md`, *theory*); the phone's loopback row **not measured** (the probe listened on `::1`, the page dialled `127.0.0.1`, §6 there). | The network: the loopback 0.17–1.5 ms a frame, 18–143 ms a fill by the same bands (*theory*); no iPhone timed. |
| ours kept, ours added | all of the page; added the part (its QUIC session, a relay), the shell, two of them | all of the page; the part, the scheme page, the shell |
| copies and threads | 4–6 copies from the QUIC stack to the bytes the page holds (`local-link-cost.md` §2); the page's workers, the part's; its frames cross neither the app's UI thread nor its main thread (*theory*). Drawing: the page's paint worker on an `OffscreenCanvas`, off the page's main thread, composed by the web view (*theory*). | 4–5; as Android. |
| versions | any system web view the page runs in; seen on Android 16, WebView 133 and 162 (emulator) | seen on iOS 18.6 and 26.2 (simulator); the cache only from iOS 26 (`createWritable`, the shell trial) |
| pros | no line of the page changed; one client for browser and app; the part may move or re-dial on the OS's word; the one link run on both systems | the same; a `Network.framework` part may move by `.handover` (O81, untried); TCP to the server could ride Multipath TCP |
| cons | the part's session is new code on two systems, as in 5.2–5.4, which need the same part; a port other apps can dial, refused by a per-launch secret (`local-link-cost.md` §4, a design, not built), which on Android every kept way as built has (§5.0) | the same; the link breaks at a return (above); the page on the app's scheme is not cross-origin isolated, so the client's start-up guard needs the owner's answer (§Open 4) |
| not known, and the cheapest thing that settles it | the loopback's time on a phone: the probe's page dialling `::1` (one sitting); a QUIC part in place of the relay across a change: the shell trial with quinn in the part, on the emulator | the same; the break at return, timed: one iPhone, the shell, a return after 30 s |
| shown possible on | [`viewer-in-app-shell.md`](https://github.com/dary-dc/wt-pacs/blob/claude/viewer-in-app-shell/docs/native/evidence/viewer-in-app-shell.md) (`claude/viewer-in-app-shell`): Android 16 emulator, a relay as the part; no change emulated | the same page: iOS 18.6 and 26.2 simulators |

### 5.2 The page kept (4.1 b), over a scheme the app answers

| | Android | iOS |
| --- | --- | --- |
| how it works | The page asks the app by `fetch` on an address the app intercepts (`shouldInterceptRequest`, O8); the app answers with a body it writes as frames arrive from its native part, one long response or one per frame. | The same through `WKURLSchemeHandler`, whose task "may call that method multiple times to deliver data incrementally" (O20). |
| needs from the platform | `shouldInterceptRequest` returning an `InputStream` (O9); called "on a thread other than the UI thread" (L2) | a scheme handler (O20) |
| Wi-Fi lost | As 5.1 a for the part; the page's link has no socket and does not break (*theory*). Not run on Android. | As 5.1 a's iOS for the part (a `Network.framework` part moves with `.handover`, *source*, O81, untried); no change was emulated on the simulator. |
| Wi-Fi back | As 5.1 a. | As 5.1 a. |
| app away and back | As 5.1 a, with no socket to reopen (*theory*). | No listening socket, so nothing to reopen (*theory*); a frame asked on return, 3 of 3 on 18.6 and 26.2 (*measured*, simulator, the no-socket trial). |
| what binds its speed | The network: on one S23 the scheme took 10.98 ms a paced frame (p90 11.94), **over** its predicted 0.30–2.78 ms, 2.30 ms a frame inside a fill and 299.5 ms a 34 MB fill, the slowest link timed but the message channel with the UI busy (13.83 ms, 1 340.7 ms a fill, §5.3), against 53–65 ms and 6.9–8.4 s on the network (*measured*, `local-link-cost.md` §6: "**no link binds**"). | The network: 0.17–1.8 ms a frame, 7–88 ms a fill with the main thread idle by §3's bands (*theory*); no iPhone timed. |
| ours kept, ours added | the page and the carrier (`app-session.ts`, 195 lines, shared with messages and shared memory); outside it only the client's name; the part | the same carrier; 87 lines of Swift in the trial |
| copies and threads | 4–5 copies (`local-link-cost.md` §2); the interceptor's thread, "a thread other than the UI thread" (L2), the part's. Drawing as 5.1 a. | 3–4 (`local-link-cost.md` §2.2, *theory*), against the loopback's 4–5; every `didReceive` goes through the app's main thread and the caller waits (`callOnMainRunLoopAndWait`, there), so a busy screen delays frames (*theory*, not timed). Drawing as 5.1 a. |
| versions | `shouldInterceptRequest` with a request object from API 21 (*not read* here; the cheapest: its reference page) | `WKURLSchemeHandler` from iOS 11 (*not read* here; its reference page) |
| pros | no socket; the page unchanged but for its carrier | iOS's one binary way without a socket to iOS 26 (O20, O21); from iOS 27 a buffer too (§5.3); nothing to reopen at return |
| cons | the ask must ride the URL: a request has no body (L4) | each page→app message is a `fetch` of its own, in no bound order (*theory*); the main-thread hop above; the page is not isolated |
| not known, and the cheapest thing that settles it | the carrier on Android, not run: the no-socket trial with the scheme on the emulator. Chromium's 64 KiB held tail, read in source, is **refuted** on one phone (`local-link-cost.md` §6) | the scheme on an iPhone, timed: the probe's scheme row on one iPhone; WebKit stopping the task on the page's abort (*theory*): one simulator run with the `/close` back |
| shown possible on | not run on Android (Android ran messages, §5.3) | [`viewer-without-socket.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-trial-no-socket/docs/native/evidence/viewer-without-socket.md) (`claude/app-trial-no-socket`): iOS 18.6 and 26.2 simulators, every pass but the cache on 18.6 |

### 5.3 The page kept (4.1 c), over binary messages

| | Android | iOS |
| --- | --- | --- |
| how it works | The app hands the page a message port; frames cross as `ArrayBuffer` messages both ways (O10, O11). | **To iOS 26, not as binary**: a message's body allows "NSNumber, NSString, NSDate, NSArray, NSDictionary, and NSNull" (O21), and `callAsyncJavaScript`'s arguments the same six (O89); frames would cross as base64 text, or the way is 5.2 b. **From iOS 27, app to page only**: `addBuffer(_:name:to:)`, "Adds a data buffer that will be available to JavaScript through the `window.webkit.buffers` object" (O84), "The buffer will only be visible to JavaScript executing in that content world" (O84), so added to `.page` for our client's own script; the page reads it only as `asLatin1String()` or `asUTF16String()` (O86) and turns the string into bytes itself; the app names each new buffer to the page by a text call (*derived*). Asks, page to app, stay text messages (O21), small enough (*theory*). |
| needs from the platform | androidx.webkit's `WEB_MESSAGE_ARRAY_BUFFER` (O12), WebView 116 and up (O10) | iOS 27 (O84) for the buffer; to iOS 26, WebKit's messages (O21) |
| Wi-Fi lost | As 5.1 a for the part; the port does not break. In the trial the part's relay socket ended, the carrier closed and the page dialled again through the same port: 5 of 6 changes (WebView 133: 2 of 3; 162: 3 of 3); the miss, a session lost 0.6 s after the page's first dial, ends the page, a fault of our client's start, not the link's (a WebSocket or WebTransport session would end the same way, *theory*; fix row queued) (*measured*, emulator). | As 5.1 a for the part; nothing between page and app breaks (*theory*: not run) |
| Wi-Fi back | Nothing broke: the session re-dialled at the loss carried on, no new dial at Wi-Fi's return, and the asked slice painted (*measured*, emulator, the run's rows). | As Wi-Fi lost (*theory*) |
| app away and back | A frame asked on return, 3 of 3 on WebView 133 and 162 (*measured*, emulator, 15 s away). | As 5.2: nothing to reopen (*theory*) |
| what binds its speed | The network: the message port 3.52 ms a paced frame (p90 3.91), 59.0 ms a 34 MB fill; the message channel 3.33 ms idle and 65.5 ms a fill, 13.83 ms with the UI busy 10 ms and 1 340.7 ms a fill (*measured*, `local-link-cost.md` §6, one S23), against 53–65 ms and 6.9–8.4 s on the network ("**no link binds**"). The channel's replies are `@UiThread` (L1), so a busy screen delays its frames; the port was not timed with the UI busy, so that it avoids this is *theory*, and the trial's shell posted on the port from the UI thread. | As base64 text: 0.58–5.8 ms a frame, 72–724 ms a fill, binding above about 380 Mbit/s, and base64 on the main thread (`local-link-cost.md` §3, *theory*). As a buffer: the page's copy loop on the main thread, **not timed** (*theory*: one step a byte). |
| ours kept, ours added | the page and the carrier (as 5.2); 135 lines of Kotlin in the trial (`Carrier.kt`, the shared memory's ring included) | the page and a carrier that reads the buffer named, turns it to bytes and frees its name; a Swift part that adds and removes buffers (not written) |
| copies and threads | 3–4 on §5.0's basis (the channel, `local-link-cost.md` §2.1, *theory*); the trial's table, on its own basis, ≥ 3; the port's thread or the UI thread, the part's. Drawing as 5.1 a. | Buffer, by API (*derived*, O85, O87): **Swift's `addBuffer(_: RawSpan, ...)` (O84) copies twice in the app's process, 3–4 on §5.0's basis, as the scheme's (5.2)**: `_addDataSpan` passes no `NSData` (`WKUserContentController.mm` 285–288), so `SharedBuffer::create(span)` builds a `Vector` from the span (`SharedBuffer.cpp` 480–483, `SharedBuffer.h` 117, `Vector.h` 766) and `SharedMemory::copyBuffer` copies that into shared memory (`SharedMemory.cpp` 53–65). Objective-C's `addBuffer:name:contentWorld:` passes `NSData`, which `SharedBuffer::create(NSData *)` wraps (`SharedBufferCocoa.mm` 94–99): one copy, 2–3. Bytes in a read-only region are mapped, not copied (`WKUserContentController.mm` 259–261): none, 1–2. "WebKit is going to immediately make a copy of the passed-in bytes" (O85) is why the Swift form may take an unsafe span, not a count. The page's process maps it and the string is made over it without a copy (`ExternalStringImpl`, O87); the page copies the string into a `Uint8Array` by a loop of its own, one character a byte (no API found that does it: `TextEncoder` writes UTF-8, so every byte above 127 would become two, *derived*). `window.webkit` is `Exposed=Window` (O86), so the loop runs on the page's main thread and the bytes reach the worker by a transfer. Base64: as `local-link-cost.md` §3. Drawing as 5.1 a. |
| versions | WebView 116 and up (O10); seen on 133 and 162 | buffer: iOS 27.0 (O84), the latest major only, so under a two-latest-majors floor iOS 26 needs 5.2 b or base64 (*derived*) |
| pros | no frame socket; the port is passed to the downloader's worker, so frames skip the page's main thread; every pass on stock WebView 133, with no page isolation; the fastest fill timed but shared memory (one phone) | from iOS 27, binary into the page with no socket and no request a frame; a buffer added after the page loads is seen at its next read (the lookup is live, O87, *derived*) |
| cons | the channel through the UI thread is held by a busy screen (*measured*); the port's freedom from it is not measured | one way only; the page's main thread copies every frame; a name is not listed to the page ("Prevent JS from iterating available matchers", O86), so each is told; memory is freed only when the page's strings over it are collected, not at `removeBuffer` (each string holds the shared memory, O87, *derived*) |
| not known, and the cheapest thing that settles it | a frame on the wire when Wi-Fi goes (the trial's first change came across the dial or before the asks): a change at a seeded point inside a fill, on the emulator | the copy loop's time a frame on an iPhone on iOS 27: a page that reads a 1 MB buffer into bytes, timed, on a phone (no simulator time is a phone's) |
| shown possible on | `viewer-without-socket.md`: Android 16 emulator, WebViews 133 and 162, with an emulated change | not run; base64 not run either |

### 5.4 The page kept (4.1 d), over memory shared with the app

| | Android | iOS |
| --- | --- | --- |
| how it works | The app writes frames into a ring both see (`SharedArrayBuffer` over a `ByteBuffer`, O13); a short notice per write crosses as a message; the page copies out and returns the credit. | No counterpart found. |
| needs from the platform | androidx.webkit **1.19.0-alpha04** (O14), a WebView that offers it, and the page cross-origin isolated (O3, L1), which the shipped page's guard asks of every page-kept way | — |
| Wi-Fi lost, Wi-Fi back, app away and back | As 5.3 c: in the same trial, 3 of 3 passes each on WebView 162 (*measured*, emulator) | — |
| what binds its speed | The network: 1.30 ms a paced frame (p90 1.41), 27.8 ms a 34 MB fill, against 53–65 ms and 6.9–8.4 s on the network (*measured*, `local-link-cost.md` §6, one S23, the probe app) | — |
| ours kept, ours added | the page and the carrier (`app-session.ts`, shared with messages); in the app `Carrier.kt` (135 lines, shared) and the ring and port in the activity | — |
| copies and threads | one copy into the buffer, none after (`local-link-cost.md` §2.1, *theory*, past the part's own); the trial's table, on its own basis, 3; a native decoder writing pixels the page reads would make it 0 past the part (`native-parts.md` (b), *theory*). Drawing as 5.1 a. | — |
| versions | offered on WebView 159 (one S23, `local-link-cost.md` §6) and 162; **not** on 133 (`WEB_MESSAGE_SHARED_ARRAY_BUFFER` false there, *measured*) | — |
| pros | the fastest link timed (one phone); no copy at the crossing; the one way native pixels could reach the page uncopied (*theory*) | — |
| cons | an alpha library; not over a `MessagePort`: posted by `postWebMessage` or `JavaScriptReplyProxy#postMessage` (the trial's setup run 3), so its own ring protocol; only on newer WebViews | — |
| not known, and the cheapest thing that settles it | when the library leaves alpha (its release notes); a frame's time in our viewer, not the probe's (one phone sitting) | — |
| shown possible on | `viewer-without-socket.md`: Android 16 emulator, WebView 162; the link alone on one S23, WebView 159 (`local-link-cost.md` §6) | — |

### 5.5 The page kept (4.1 e), over the web view's own HTTP/3

| | Android | iOS |
| --- | --- | --- |
| how it works | No native part: the page fetches its frames over HTTP/3 from the server, through a frame door on HTTP/3 the server would add (`docs/native/design.md` §Open 1, B), and Chromium's stack in the web view carries the connection. | The same requests through WKWebView's networking. |
| needs from the platform | HTTP/3 in WebView (O1); `ACCESS_NETWORK_STATE` held by the app, "for the socket to open at all" (the no-socket trial) | HTTP/3 in WKWebView (*not read*; a lead: WebKit gives its URL session a persistent alternative-services store, `_alternativeServicesStorage` under `HAVE(ALTERNATIVE_SERVICE)`, `NetworkSessionCocoa.mm` l.1231, O66) |
| Wi-Fi lost | **Moves** while a request is open (Chromium closes a connection with no request stream open, *source* in `frames-over-http3.md` on `claude/frames-over-http3-design`): the fill's ranged `GET` moved at 10 of 10 drops on WebViews 133 and 162, by Chromium's own migration in the round whose net log was kept (*measured*, emulator), though the source reads it off for WebView (O5): the run decides here. `S + D + R + X(f)`, `D` the OS's signal (O6). | **Re-dials**: WebKit does not opt its URL session into multipath (*source*, O66); beneath, closed. The request fails and the page asks again, with `Range` keeping the half frame: `S + D + 2R + X(f)` (*theory*, `frames-over-http3.md`). §5.12 for what the framework could do if asked. |
| Wi-Fi back | Moves, 10 of 10 returns on each WebView with the fill in flight (*measured*, emulator); with a `GET` a frame 1 s apart on the product's server, 5 of 10 returns moved and 5 dialled anew (Chromium, not WebView, `frames-over-http3.md`). | Stays on mobile until that path goes (*theory*, nothing opted in). |
| app away and back | As any page: the web view's timers and connection while the app runs (§5.12) (*theory*). | The content process suspended with the app (*theory*); the next request dials again. |
| what binds its speed | The network; the server's pace on the trial's door was ~1 s a frame, so its gaps (1.0–2.1 s at a switch) are the door's, not a reader's (*measured*, emulator) | The network (*theory*) |
| ours kept, ours added | the page and a carrier on `fetch` (50–100 lines, an estimate, the fill only); a frame door on HTTP/3 at the server (about 150–250 lines, *theory*, `frames-over-http3.md`); no carrier in the app, no frame crosses it | the same |
| copies and threads | as the browser's, not counted; the page's workers and the web view's network thread. Drawing as 5.1 a. | as Android |
| versions | seen on WebView 133 and 162, Android 16 | **not read**: from which iOS WKWebView speaks HTTP/3 to a page's `fetch` (O66 a lead only); not run |
| pros | no native part on Android, and it moved both ways; on the product's server the fill moved 20 of 20 while its WebTransport session, interleaved, died and re-dialled 20 of 20 (Chromium, emulator, `frames-over-http3.md`) | the server's door would serve both, and the browser |
| cons | a second door on the server; the WebView exclusion in Chromium's source (O5) may land in a later release (crbug 1430082 is not public) | no move on iOS: it is a re-dial, as today's browser |
| not known, and the cheapest thing that settles it | whether a phone's WebView moves, and whether that beats the best re-dial: one phone, interleaved; the viewer on a `fetch` carrier, not built | whether WKWebView reaches the door over HTTP/3 at all: the lab's door from the iOS simulator, the protocol read from the server's log (behaviour); whether the re-dial is all it does across a change: a run on a Mac with a real interface removed (`apple-network-change.md`'s fixture) |
| shown possible on | `viewer-without-socket.md` §HTTP/3 `fetch`, apart: Android 16 emulator, WebViews 133 and 162, the lab's door, not the viewer | not run |

### 5.6 The page kept (4.1 f), over its own WebTransport

**Owed: the cells marked *owed* wait for the web-view-own-transport trial (queued, not started at this writing).**

| | Android | iOS |
| --- | --- | --- |
| how it works | Today's client in the web view, its start-up guard relaxed where the web view cannot isolate the page, dialling the server over its own WebTransport; on a change it re-dials as in the browser. Or a Trusted Web Activity: the same page in Chrome itself. | The same in WKWebView, the guard relaxed (the app's scheme is never isolated). |
| needs from the platform | `WebTransport` in WebView: Blink exposes it to a secure context with no flag on the interface (O51, *theory* for WebView); the page isolated by the allowlist on WebView 162, not on stock 133 (*measured*, `viewer-in-app-shell.md`); the server admitting the app page's origin (`--allow-origin`, *theory* for the shell) | `WebTransport` in WKWebView: on by default at WebKit's trunk (O52); the app's scheme a secure context, not isolated (*measured*, `ios-shell.md` i1); the guard's answer (§Open 4); the server admitting the origin |
| Wi-Fi lost | Re-dials: no browser moves a WebTransport session, WebView's dedicated client has no migration code (O7); `S + D + 2.1R + R + X(F)` with the transport file served by the shell, `+ T` in a TWA or if the file comes from the server (*theory*). *Owed*: whether it matches the browser's. | Re-dials: WebKit ignores the group's `waiting` and tells the page only at `failed` (*source*, O65); Safari failed the session at the first send after a loopback address was removed, 12 of 12, and with nothing sent carried on through 3 s and 20 s and served the next ask, 12 of 12 (*measured*, macOS, no interface switch, `apple-network-change.md` §2). *Owed* in WKWebView. |
| Wi-Fi back | Stays on mobile until that path goes, then re-dials (*theory*). *Owed*. | As Android (*theory*). *Owed*. |
| app away and back | As the browser's tab (*theory*). *Owed*. | Content process suspended; the session likely past the server's 30 s idle on a long absence, then re-dials (*theory*). *Owed*. |
| what binds its speed | The network, as the browser's (*theory*; *owed*) | As Android |
| ours kept, ours added | all of it; nothing added but the shell (*owed*: whether the guard's relaxing is all) | the same |
| copies and threads | as the browser's (*theory*; *owed*). Drawing as 5.1 a. | as Android |
| versions | *Owed* (which WebView releases expose it) | WebKit's trunk compiles it for iOS 26 and up (O52c, *theory* for what ships); Safari's note is 26.4 (O22); *owed* in WKWebView |
| pros | the least new code: no link at all; the browser's behaviour exactly; no socket in the phone, no port open to other apps, no second door on the server (*theory*; *owed*) | the same |
| cons | a change costs what the browser's does, the dial's `2.1R` at least, 0.10–0.23 s on one phone's mobile path (§5.0) (*theory*; *owed*) | the same; isolation needs the owner's answer; WebKit turns WebTransport off in Lockdown Mode (`WebTransportEnabled`, `disableInLockdownMode: true`, O52), so there the page needs another carrier |
| not known, and the cheapest thing that settles it | the trial itself: `WebTransport` present, the page isolated, a re-dial across the emulated change | the same on the simulator, without the change |
| shown possible on | *owed* | *owed* |

### 5.7 React Native (4.2 a), no web view

| | Android | iOS |
| --- | --- | --- |
| how it works | React screens; our planner (`controller.js`, `store.js`) on Hermes; the Rust session, decoders and painter under it as one native module; the Rust never hands the pixels to JavaScript. | The same. |
| needs from the platform | React Native's New Architecture (O26b); a native module: the trial's is hand-written (Kotlin with JNI, Objective-C) through React Native's interop layer, no call carrying a frame; JSI, Nitro or `uniffi-bindgen-react-native` only if bytes must enter JavaScript (§4.2 a); a native view for the painter | the same |
| Wi-Fi lost | The Rust session, on the system's word, re-dials make-before-break: one re-dial a change; at the first, the asks owed across it were served exact by the new session (*measured*, emulator; no frame on the wire when Wi-Fi went). quinn could move instead (`rebind_abstract`, O55; seen on Linux namespaces, `migration-arms-emulated.md`). `S + D + 2.1R + R + X(F)`, no `T`. | As Android, on the path monitor (§5.12): quinn moves by a rebind or re-dials; a session on `Network.framework` instead would move with `.handover` (*source*, O81; untried) (*theory*: no change on the simulator). |
| Wi-Fi back | A re-dial as above; in the trial every frame had already arrived, so it carried nothing (*measured*, emulator). | As Android (*theory*). |
| app away and back | The process runs while the platform allows; the session re-dials when found dead (*theory*: not in the trial's passes). | Suspended; the session re-dials at return (*theory*). |
| what binds its speed | The network (*theory*); the paint, on the module's call thread (below), as the trial built it | As Android |
| ours kept, ours added | 752 lines of ours ran untouched (*measured*: the planner and what it imports), stand-ins for the rest; `client/native`'s downloader in place of ours, so the bytes stay in Rust; the Rust; written about 1 000 lines, a third for one platform (the trial); every screen to write | the same |
| copies and threads | 0–1 copies from quinn's reassembly to the decoder, none into JavaScript; nine from the socket to the screen, two of them the trial's own, which a surface painted in place would drop (the trial, *derived*). The JavaScript thread holds the order and the store; tokio threads read the network; the decoder thread decodes. Drawing: on the module's call thread, not the main one (from the code; the rows cannot name it) | the same |
| versions | React Native 0.81.6, Hermes; seen on Android 16 (API 36), emulator; `minSdkVersion` 24 the trial's setting, React Native's own floor **not read** | seen on iOS 18.6, simulator; React Native's iOS floor **not read** |
| pros | the browser's own planner runs unedited, so no plan is ported (*measured*; its downloader not run); Rust native, no WASM | the same |
| cons | two languages over a binding (the trial's hand-written per platform; generated ones exist, §4.2 a); every screen again; a second client beside the browser's | the same |
| not known, and the cheapest thing that settles it | a frame on the wire at a change: a seeded change inside a fill, on the emulator; our downloader on Hermes over handles, not run | a change on iOS: a run on a Mac with a real interface removed (`apple-network-change.md`'s fixture) |
| shown possible on | [`react-native-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-trial-react-native/docs/native/evidence/react-native-app.md) (`claude/app-trial-react-native`): Android 16 emulator, a change | iOS 18.6 simulator, no change |

### 5.8 Flutter (4.2 b), no web view

| | Android | iOS |
| --- | --- | --- |
| how it works | Dart screens that say which frame to show; the Rust plans, dials, decodes, checks and paints offscreen; Dart passes the pixels to Kotlin or Swift, which write them into a `Texture` Flutter composes (O39). | The same. |
| needs from the platform | `dart:ffi` (O36), the trial's binding hand-written, six C calls; flutter_rust_bridge (O37) not tried; an external texture | the same |
| Wi-Fi lost | The Rust session re-dials on the system's word; the frames still owed arrived exact (*measured*, emulator). As 5.7 otherwise. | As 5.7 (*theory*). |
| Wi-Fi back | As 5.7 (*measured*, emulator). | As 5.7 (*theory*). |
| app away and back | As 5.7 (*theory*). | As 5.7 (*theory*). |
| what binds its speed | The network (*theory*). Dart's isolate runs on the platform's main thread (*source*, `FlutterDartProject.mm` at 3.50.4: "FLTEnableMergedPlatformUIThread=false is no longer allowed."); the trial called the paint synchronously over `dart:ffi`, so it ran there too (*measured*, behaviour: `main` true in every paint); that is the trial's build, not Flutter's: the Rust may paint on its own thread (not tried). A paint on the main thread holds the interface while it runs (*theory*) | the same |
| ours kept, ours added | the Rust, its plan and painter unchanged, no planner written in Dart: `client/native`'s `Store` kept, 38 lines of plan glue and the display's rule ported (33 lines, `flutter-app.md`); none of the JavaScript; written about 1 100 lines, a sixth for one platform | the same |
| copies and threads | 0–1 copies to the decoder, none of the samples into Dart; ten from the socket to the screen, three of them the trial's own, which a surface painted in place would drop (*derived*, the trial). Tokio threads, the decoder thread. Drawing: on the screen's main thread in the trial, which called it there (*measured*); on a Rust thread, as Compose's paint runs off the main thread, not tried | the same, nine to the screen |
| versions | Flutter 3.50 supports Android API 24 to 37 (O83); seen on Android 16, emulator, Flutter 3.50.4, NDK 28.2 | Flutter 3.50 supports iOS 15 to 27 (O83); seen on iOS 18.6, simulator, Xcode 16.4, a debug (JIT) build, the simulator's only mode |
| pros | one Dart codebase; our Rust whole, its plan and painter unchanged | the same |
| cons | two languages over a binding; every screen in Dart; a second client; the browser's plan not run | the same |
| not known, and the cheapest thing that settles it | the paint off the main thread, the trial's choice undone: the paint on a Rust thread and the texture marked from it; a frame on the wire at a change | the same; a change on iOS |
| shown possible on | [`flutter-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-trial-flutter/docs/native/evidence/flutter-app.md) (`claude/app-trial-flutter`): Android 16 emulator, a change | iOS 18.6 simulator, no change |

### 5.9 Compose (4.2 c; Multiplatform on iOS), no web view

| | Android | iOS |
| --- | --- | --- |
| how it works | Compose screens; the Rust core (session, plan, decoders, check, painter) behind UniFFI's generated Kotlin; the Rust draws straight into the platform's surface. | Compose Multiplatform's screens ("Stable", O40); the same core behind UniFFI's generated Swift; the surface a `UIKitView`'s layer. |
| needs from the platform | an `ANativeWindow` from a surface (one hand-written JNI call, 4 lines of Rust) | a Metal layer; a hand build that records the installed SDK (the trial's build script, fixed) |
| Wi-Fi lost | One re-dial per change, make-before-break, no session ended, every frame exact (*measured*, emulator). As 5.7 otherwise. | As 5.7 (*theory*). |
| Wi-Fi back | As Wi-Fi lost (*measured*, emulator). | As 5.7 (*theory*). |
| app away and back | As 5.7 (*theory*). | As 5.7 (*theory*). |
| what binds its speed | The network (*theory*) | The network (*theory*) |
| ours kept, ours added | the Rust and `client/native`'s plan (simpler than the browser's: parity not shown); written about 1 200 lines, about a quarter for one platform; the bindings generated (1 345 lines of Kotlin), not committed; the browser's plan in Kotlin would be a ~660-line port (*theory*) | the same |
| copies and threads | 0–1 copies from quinn's reassembly to the decoder, none into Kotlin or Swift; six or seven from the socket to the screen (the trial, *derived*). Tokio threads, the decoder thread. Drawing: on the visit's Kotlin thread, not the main thread (*theory*, from the code; the rows cannot name it) | the same |
| versions | Compose Multiplatform 1.9.3, Kotlin 2.2.21; seen on Android 16, emulator; its Android floor **not read** | seen on iOS 18.6, simulator, Xcode 16.4; the trial's build records minos 15.1 (`compose-app.md`); Compose Multiplatform's own iOS floor **not read** |
| pros | the binding generated by a standard tool; one Kotlin interface for both; `client/native` and the decoders unchanged; no frame crosses into Kotlin or Swift | the same |
| cons | two languages over a binding; every screen in Kotlin; a second client; the browser's plan not run | the same |
| not known, and the cheapest thing that settles it | the browser's plan's parity: the plan's rig run against `client/native`'s plan on one series; a frame on the wire at a change | the same; a change on iOS |
| shown possible on | [`compose-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-trial-compose/docs/native/evidence/compose-app.md) (`claude/app-trial-compose`): Android 16 emulator, a change | iOS 18.6 simulator, no change |

### 5.10 .NET MAUI (4.2 d), no web view

| | Android | iOS |
| --- | --- | --- |
| how it works | C# screens; our Rust as a native library through "a pattern for accessing native SDKs" (O46); our painter on a native view. | The same; C# reaches a static library on iOS by `DllImport("__Internal")`, documented for Xamarin.iOS, MAUI's predecessor (O82, *source*; for .NET for iOS **not read**). |
| needs from the platform | the versions below; a native library through O46's pattern | the same; our Rust as a static library (O82) |
| Wi-Fi lost, Wi-Fi back, app away and back | As 5.7, the Rust session's (*theory*) | As 5.7 (*theory*) |
| what binds its speed | The network (*theory*) | The network (*theory*) |
| ours kept, ours added | the Rust; every screen in C#, a binding, a painter view each | the same |
| copies and threads | 0–1 to the decoder (*theory*); .NET's threads and the Rust's. Drawing: on a thread of our choosing behind a native view (*theory*) | the same |
| versions | Android 7.0 (API 24) and up for .NET 11; Android 5.0 (API 21) for .NET MAUI 9 and 10 (O43) | iOS 15.0 and up for .NET 11; iOS 12.2 for .NET MAUI 9 and 10 (O43) |
| pros | one C# codebase for both (*theory*); our Rust and its plan kept; supported for "a minimum of 6 months after a successor" (O44) | the same |
| cons | two languages over a binding; every screen in C#; a second client | the same; C# to a static library on iOS documented for Xamarin.iOS only (O82), not tried with ours |
| not known, and the cheapest thing that settles it | C# calling our Rust `.so` by O46's pattern: one hello-world build on the emulator, on a CI runner | C# calling our Rust static library by `__Internal` (O82) on the iOS simulator: one hello-world build on a CI runner |
| shown possible on | not run (not planned); the Rust core it would load built unchanged and ran in 5.9 | the same; the C# side untested |

### 5.11 Full Rust (4.2 e), no web view

| | Android | iOS |
| --- | --- | --- |
| how it works | `client/native` grown: its session, plan, cache, decoders and paint thread, in a window through winit's `android` module (O54), the screens in a Rust toolkit. | The same through winit's `ios` module (O54). |
| needs from the platform | winit's Android start-up; Vulkan for wgpu (O50) | winit's iOS start-up; Metal for wgpu (O50) |
| Wi-Fi lost, Wi-Fi back, app away and back | As 5.7 once the trials' re-dial loop (the Compose core's) is taken into `client/native`, which has none; the system's word needs a small JNI call to `NetworkCallback` (*theory*) | As 5.7, the path monitor through a small Objective-C call (*theory*) |
| what binds its speed | The network (*theory*) | The network (*theory*) |
| ours kept, ours added | the Rust and its plan, 2 348 lines; winit's mobile start-up and every screen in a Rust toolkit (Slint, Dioxus's WGPU, egui, Makepad: §4.2 e) | the same |
| copies and threads | 0–1 to the decoder; the Rust's threads only. Drawing: `window.rs`'s view thread, off the interface's thread (built for the desktop; *theory* on a phone) | the same |
| versions | not read (winit's and the toolkit's floors) | not read |
| pros | one language; the plan already in Rust; no binding; session, decoders, check, plan and painter ran unchanged on both systems in 5.9 (*measured*, emulator and simulator); a winit window and a cache of checked frames already written (desktop) | the same |
| cons | every screen in a Rust toolkit, none tried on a phone; Dioxus's WGPU "experimentally" (O48); `client/native`'s window desktop only today | the same |
| not known, and the cheapest thing that settles it | `client/native`'s window on the emulator, a series painted exact | the same on the simulator |
| shown possible on | not run (not planned); the Rust core it would run is the one 5.9 ran on Android 16 | not run; the same core ran on iOS 18.6 in 5.9 |

### 5.12 At a switch, each stack on its own

**iOS** (*source* where quoted: Apple's pages and WebKit's `main`, fetched 2026-12-23, O65–O80; WebKit's commit not
recorded, GitHub's API refused the listing):

| stack | at Wi-Fi lost | at Wi-Fi back | in the background | floor |
| --- | --- | --- | --- | --- |
| **WKWebView's own networking** (4.1 e, f) | WebTransport is a Network.framework group (`nw_connection_group_create`, O65); WebKit sets one QUIC option, `nw_quic_set_max_datagram_frame_size`, and handles only the group's state: "case nw_connection_group_state_waiting: return; // We will get another callback with another state change.", and at `failed` sends `DidFail` to the page (O65). No path, viability, better-path or multipath handling in the session or stream files (**not found**, O65). `fetch` runs over WebKit's URL session, which only reads `multipath` from metrics and never sets `multipathServiceType` (O66). So the page re-dials when the framework fails the group (*derived*); whether the framework keeps a group alive across a lost path is closed source (*not readable*); Safari failed the session at the first send (*measured*, macOS, `apple-network-change.md` §2). | Nothing moves it to Wi-Fi: no better-path handling (O65); it stays on mobile until that path goes (*theory*). | WebKit's network process, suspending, flushes cookies and storage only (O67); what happens to a page's connections at suspension: **not found** (O65–O67, the WKWebView pages). | WebTransport compiled for an iOS deployment target of 26 or later (`HAVE_WEBTRANSPORT`, O52c); Safari 26.4 "Added support for WebTransport" (O22); a WKWebView-specific statement **not found** |
| **`Network.framework`'s QUIC** (a native part, 4.1 a–c, or a no-web-view app's session on iOS) | Apple documents an opt-in move for QUIC: WWDC22 10078, code caption at 6:29, "Enable connection migration on NWParameters for QUIC", `let parameters = NWParameters.quic(alpn: ["myproto"])` / `parameters.multipathServiceType = .handover`; transcript: "To opt in, set the multipathServiceType property to .handover on your URLSession configuration, or on your NWParameters." and "Using connection migration eliminates those stalls." (O81, *source*; `apple-network-change.md` l.366 at `6529c618a` reads the same). So, opted in, a move, `S + D_os + R + X(f)`, the server allowing it (quinn's default, O73). **Not known**: whether it moves on a phone (untried here) and from which iOS for QUIC (the session names none, O81); the cheapest settlement: a part on `Network.framework` with `.handover`, on a Mac with a real interface removed (`apple-network-change.md`'s fixture), the server counting one connection or two. Apple's QUIC reference pages name no migration: "migrat" appears in none of NWProtocolQUIC, its Options and Metadata, NWConnection, NWConnectionGroup, NWMultiplexGroup (**not found**, O68); the options list holds no migration setting (O68). WWDC21 says of the protocol, not of Apple's stack: "The protocol also supports connection migration which allows connections to move seamlessly across different network interfaces without reestablishing a session" (O69). The documented model is the app's own new connection: "If you can migrate your work to a new connection, try establishing a new connection. Once that new connection is ready, cancel the original connection." (O25). On a lost path, viability: "don't necessarily tear down your connection" (O70). `.handover` on `NWParameters` "only use[s] other interfaces when the primary interface is lost" (O75); the reference pages speak of TCP, WWDC22 of QUIC (O81). Not opted in: a re-dial the app makes, `S + D_os + 2.1R + R + X(F)`. | The better-path event (O25): the app dials on Wi-Fi and cancels the old connection once the new one is ready, make-before-break; with `.handover`, it stays on cellular until Wi-Fi is primary, as O75 words the mode (*theory* for QUIC). | As every socket of a suspended app (below). | NWProtocolQUIC iOS 15; NWConnection's handlers and NWPathMonitor iOS 12 (O68, O72) |
| **quinn in the app** (the Rust session, 4.2 a–e, or a native part) | The app watches the path ("An observer that you use to monitor and react to network changes.", NWPathMonitor, O72) and rebinds: "Allows the endpoint's address to be updated live, affecting all active connections. Incoming connections and connections to servers unreachable from the new address will be lost." (O55); the server allows it, "Enabled by default" (O73). A move, `S + D_os + R + X(f)`, or the trials' re-dial (*theory* on iOS: quinn untested there, `migrating-client.md`). | The same rebind, or a make-before-break re-dial, on the path update (*theory*). | As every socket of a suspended app (below). | NWPathMonitor iOS 12 (O72); quinn's own floor not read |
| **Multipath TCP** (a TCP leg: the WebSocket carrier to the server, or `URLSession`) | "your connection will automatically migrate between networks as they come and go" (WWDC18, O70), with `.handover`: "seamless handover between Wi-Fi and cellular in order to preserve the connection" (O24), the entitlement (O74), and "Multipath TCP requires the destination server to have Multipath TCP enabled." (O76). TCP only: "Multipath TCP allows a single TCP connection to continue as the device switches from one network to another." (O69b). No `D`, no dial: `S` and the retransmission (*theory*). | `.handover` stays on cellular until Wi-Fi is primary again and uses "other interfaces when the primary interface is lost" only (O75); `.interactive` "attempts to use the lowest-latency interface" (O74). | Under "Limitations when using Multipath TCP with Wi-Fi Assist", a user setting: "Wi-Fi Assist prevents flows from using cellular data when your app is in the background." and "Wi-Fi Assist limits the amount of data that your app can send over cellular networks. When the limit is reached, Multipath TCP is disabled." (O76); whether a 34 MB fill reaches that limit: **not read** | `URLSessionConfiguration` iOS 11, `NWParameters` iOS 12 (O74, O75); our server speaks no TCP but the WebSocket's, and its host's MPTCP is **not read** |

**Every iOS socket in the background** (*source*): the app has "five seconds to perform any tasks and return. Shortly
after that method returns, the system puts your app into the suspended state." (O77); "while the app is suspended the
system may choose to reclaim resources out from underneath a network socket used by the app, thereby closing the
network connection represented by that socket." and "The only thing you can do with the socket at this point is to
close it." (O78). Only background `URLSession` transfers "continue to run even when your app is suspended" (O78b). So
every way on iOS re-dials on a return after the socket was reclaimed (*derived*), and none keeps a session through a
long absence.

**Android** (*source*): Chromium's stack in the web view moved HTTP/3 (5.5, *measured*); its WebTransport has no
migration code (O7); the platform's own HTTP stack moves QUIC on the default network's change (O17, O18); a native
part is told by `NetworkCallback` (O15) and binds a socket to a network (O16). In the background: Doze "Suspends
network access" and App Standby "defers background network activity for apps with no recent user activity" (O80);
`WebView.onPause` "does not pause JavaScript"; `pauseTimers()` "Pauses all layout, parsing, and JavaScript timers for
all WebViews" (O2). So a backgrounded app's sessions run until Doze or Standby restricts it, then re-dial on return
(*derived*).

### 5.13 What a loopback buys over the scheme and the message port, and what it costs

The phone's figures (*measured*, `local-link-cost.md` §6, one S23, Android 16, WebView 159.0.8154.107, 2026-12-22):
the scheme 10.98 ms a paced frame and 299.5 ms a 34 MB fill; the message port 3.52 ms and 59.0 ms; the network 53–65
ms a frame and 6.9–8.4 s a fill on another evening. The loopback's row is **not measured** (the probe listened on
`::1`, the page dialled `127.0.0.1`); its band by §3 there is 1.17–6.54 ms a frame and 27.3–224.1 ms a fill (*theory*).

* **It buys:** no change to the page at all (its WebSocket carrier exists); one carrier for both systems; on a page
  reload the socket closes and the page re-dials the loopback while the QUIC connection stays up (`local-link-cost.md`
  §4, *theory*: a gain), where the scheme's asks stop and the port's proxy is the old page's.
  Speed: the loopback was not measured; by §3's bands it does not bind below about 1.4 Gbit/s (*theory*), and the
  links measured beside it did not bind ("**no link binds**", §6).
* **It costs:** a listening socket inside the phone, which on iOS Apple advises closing at background and reopening at
  return (TN2277, "should close", L8), so the page's link breaks at every return, where the scheme's and the port's do not (*theory*); the
  page on iOS served on the app's scheme anyway (`ios-shell.md` i3), so the scheme handler is written in either case;
  a port other apps can dial, refused by a per-launch secret (`local-link-cost.md` §4, a design, not built). On
  Android the shell as built serves the page from a loopback server under every link (§5.0), so there the listener
  is not the loopback's extra cost.
* **So**, on these sources: the loopback has no advantage of speed and one of code (the scheme's carrier, 195 lines in
  the no-socket trial, and the client's name; the other 16 lines changed there are the port's and shared memory's,
  `viewer-without-socket.md` §What changes), against a break at every iOS return and an open port.
  `local-link-cost.md` §The answer ranks "the loopback WebSocket first on both ... the scheme second" (*theory*, resting
  partly on the held tail its §6 refuted); that ranking is withdrawn here. Nothing ranks them further: no iPhone was timed.

### 5.14 Our JavaScript on the platform's engine (4.2 f), no web view

*Added 2026-12-23 (§8), read and not run.* The way React Native ran (5.7) without React Native: the planner's 752 lines
on the engine each platform ships, the bytes kept in Rust as that trial kept them, so no frame enters JavaScript.

| | Android | iOS |
| --- | --- | --- |
| how it works | Android's JavaScriptEngine: "a connection to an isolated process" (O95), an isolate a context; our planner evaluated there as one script; the app talks to it only by `evaluateJavaScriptAsync` ("The response is always returned as a String", O94), `provideNamedData` ("a one-time transfer", O95) and message ports (strings or `ArrayBuffer`, O95). The context holds ECMAScript and an `android` object with `consumeNamedDataAsArrayBuffer` and `getNamedPort`, and V8's `console`, forwarded to the app when it enables it (`consoleAPIMessage`, `console_enabled_`), nothing else (`js_sandbox_isolate.cc`, O97, *derived*). | `JavaScriptCore` in the app's process: a `JSContext` on a `JSVirtualMachine`, "concurrent JavaScript execution supported by allocating separate instances of JSVirtualMachine" (O90); native functions called synchronously, by `JSExport` from Swift or Objective-C or by the C API's callbacks (O90, O91). The global object holds ECMAScript and `console` only (O93, `JSGlobalObject.cpp` 433, *derived*). |
| needs from the platform | API 26 and up "if the WebView implementation supports it", and features that differ "Depending on the underlying WebView version" (O94); `androidx.javascriptengine` 1.1.1 (O96) | iOS 7 for `JSContext` (O90), iOS 10 for `JSObjectMakeArrayBufferWithBytesNoCopy` (O91) |
| Wi-Fi lost, Wi-Fi back, app away and back | As 5.7: the Rust session re-dials or moves; the engine holds no socket (*theory*) | As 5.7 (*theory*) |
| what binds its speed | The network (*theory*). Every call between planner and Rust is a message across a process, asynchronous (O95, *derived*); its time **not read or timed**. Whether the isolate's engine compiles our JavaScript to machine code: **not read**. | The network (*theory*). JavaScriptCore compiles to machine code only in a process holding `dynamic-codesigning` or `com.apple.developer.cs.allow-jit` (O92), which an ordinary app does not (*theory*), so our planner runs in its interpreter: speed **not timed** |
| what we write | the timers (`setTimeout`, 2 in `controller.js`, 2 in `clock.js`), `performance` (`clock.js`), `requestAnimationFrame` and `MessageChannel` for `clock.js`'s `raf` and `channel` sources (or only its `timeout` source runs), `Promise.withResolvers` if absent (5.7's trial needed it on Hermes), the bundling into one script (the isolate takes a script, not modules, O94, *derived*), a Kotlin bridge from the ports to the Rust over JNI; every screen in Compose | the same globals and bundling (modules through the Objective-C API's loader are **not read**), a bridge from JavaScriptCore's C API to the Rust (both C, *derived*) or through Swift; every screen in SwiftUI or UIKit |
| ours kept, ours added | the planner's 752 lines, as in 5.7's trial (*theory*: not run on this engine); `client/native`'s downloader, decoders and painter | the same |
| copies and threads | No frame enters JavaScript (as 5.7). If bytes had to: `provideNamedData` or an `ArrayBuffer` message, from a `byte[]` into another process (≥ 2, *theory*). The isolate runs on its own process's thread; the app's side on the executor it names (O95). | No frame enters JavaScript. If bytes had to: `JSObjectMakeArrayBufferWithBytesNoCopy`, "whose backing store is the same as the one pointed to by bytes" (O91): none. A virtual machine is locked for use from any thread, and JavaScript runs at the same time only on separate virtual machines (O90); its deferred work on "the run loop of the thread it was initialized on" (O90). |
| WebAssembly | `WebAssembly.compile(ArrayBuffer)` where `JS_FEATURE_WASM_COMPILATION` holds (O95); not needed, the decoders are native | at WebKit's trunk WebAssembly stays on with no machine code, in its in-place interpreter (O92, *derived*); in iOS's shipped JavaScriptCore **not read**; not needed |
| versions | 1.1.1 stable 2026-09-23, 1.2.0-alpha01 2026-11-18 (O96) | as above |
| pros | no web view and no React Native: one dependency less than 5.7, the planner unported | the same, and the planner's calls into Rust synchronous, in one process |
| cons | two engines to keep the planner on beside the browser's; every planner call a message across a process; every screen written per platform (or Compose Multiplatform, 5.9) | the interpreter only; every screen written per platform |
| not known, and the cheapest thing that settles it | a planner call's round trip into the isolate: the 752 lines and a stand-in Rust on the emulator, behaviour and order only | the planner on `JSContext` on the simulator, behaviour only; its interpreter's time on an iPhone |
| shown possible on | not run | not run |

**Against React Native and against Rust** (*theory*, from 5.7's trial and §3): React Native gives the timers, the
event loop and the bundling the bare engine lacks, and one screen language for both platforms; the bare engine drops
the framework and its binding layer, and adds a bridge per platform, Android's across a process. Rewriting the 752
lines in Rust once instead gives one language in the app and no engine, at the cost of a second planner to keep in
step with the browser's; `client/native` already holds a simpler plan (`view.rs`), whose parity with the browser's is
5.9's open question. An engine shipped in the app is 5.7's Hermes without React: "optimized for fast start-up of
React Native apps", with "ahead-of-time static optimization and compact bytecode" (O102); it is the same on both
platforms and synchronous in the app's process, and brings no timers of its own (*theory*), so it costs what 5.14's
engines cost plus its binary. By the items asked of each engine:
* WebAssembly: none in production, an "early preview" (O30); in React Native an interpreter, Wasm3 (O31). Not needed: the decoders are native.
* Machine code on iOS: none; a process without O92's entitlements runs no JIT, so Hermes's bytecode is interpreted as JavaScriptCore's would be (*theory*).
* Threads: one runtime runs our JavaScript on one thread; a second thread is a second runtime, which we would create (*theory*; 5.7's trial ran one).
* Bytes: by JSI's `ArrayBuffer` over native memory, in the app's process (O58), as 5.7's trial bound the Rust; there no frame entered JavaScript.

No source or run decides between the four.

### 5.15 What each way binds us to

*Added 2026-12-23 (§8).* Which platform calls exist only in the platform's own languages, and how each reaches our Rust.
Android: `NetworkCallback` is Java only; the NDK gives a socket's network (`android_setsocknetwork`) and "The Java
signed long value can be safely cast to a net_handle_t" (O98), but no callback (none listed, O98, *derived*). iOS:
`Network.framework`'s path monitor (`nw_path_monitor_create`, iOS 12, O101) and QUIC options (`nw_quic_create_options`,
iOS 15, O101) are the `nw_` family WebKit calls from C++ (O65), so Rust reaches them through C (*derived*).

| way | Android: in Java or Kotlin only | Android: to Rust | iOS: in Swift or Objective-C only | iOS: to Rust |
| --- | --- | --- | --- | --- |
| kept, a–d (a link) | the web view, its interception and message ports; `NetworkCallback` | JNI, or UniFFI's Kotlin | the web view, the scheme handler, messages, buffers (O84) | a C ABI, or UniFFI's Swift |
| kept, e and f (the web view's own network) | the web view only | none needed | the web view only | none needed |
| React Native | the module's registration, `NetworkCallback` | JNI under the module (the trial) | the module's registration | a C ABI (the trial) |
| Flutter | `NetworkCallback` | `dart:ffi` to C (O36) | none required (`nw_` is C) | `dart:ffi` |
| Compose | the screens, `NetworkCallback` | UniFFI's Kotlin (the trial) | Compose Multiplatform's host | UniFFI or C |
| .NET MAUI (*theory*) | `NetworkCallback` through .NET's bindings | P/Invoke | through .NET's bindings | `__Internal` (O82) |
| full Rust | `NetworkCallback` (one JNI call, 5.11) | — | none: `nw_` is C | — |
| our JS on the platform's engine (5.14) | the engine (an AndroidX library), `NetworkCallback` | JNI behind a Kotlin bridge | `JSContext`'s Objective-C API, if used | JavaScriptCore's C API, directly |

**QUIC on Android**, three stacks (*source* where quoted): **quinn** in Rust (O55, O73): raw QUIC, its streams and
datagrams, WebTransport through `client/native`; it moves on the app's rebind (O55) once told by `NetworkCallback`
through JNI, and its socket can be put on a network from Rust (O98). **`HttpEngine`**, the platform's from API 34 ("Added
in API level 34 Also in S Extensions 7"), and **Cronet**, shipped with the app: requests and "bidirectional sending and
receiving of data over HTTP/2 or QUIC connections" (O99, O100); no WebTransport, datagram or raw QUIC stream in either
reference (**not found**, O99, O100); they move QUIC sessions themselves on the platform's signal when migration is
turned on (O17, O18); `bindToNetwork`: "If this network disconnects all requests will fail" (O99). Both are Java, so
every byte reaches Rust over JNI (a copy, *theory*), and they reach our server only through an HTTP/3 door, as 5.5 does.

## 6. What the trials must show

All behaviour on the Android emulator and the iOS simulator, no time quoted as a phone's (§1: behaviour on an emulator or
simulator, times only on a phone).

*Run by 2026-12-23* (§5 links each page): trial 1 but 4.1 f (owed) and the scheme on Android; trials 2, 4 and 5.
Not run: trial 3, and 6 and 7 (not planned).

1. **The page kept.** The shipped viewer unchanged in the web view over its own WebTransport (4.1 f), against the
   browser's re-dial on the same change; on iOS the scheme carrier (4.1 b) streaming the frames into a `fetch` body; on
   Android the `ArrayBuffer` messages (4.1 c) and, apart, shared memory (4.1 d, alpha); and Android's HTTP/3 `fetch`
   with no native part (4.1 e). Passes as the viewer in the shell does (a series' first frame and fill painted exact, a
   jump, a scroll, a second visit from the cache, the app away and back), plus an emulated network change. **What it
   must show beyond those:** for 4.1 f, whether `WebTransport` exists and the page is isolated in each web view, and
   whether the re-dial on a change matches the browser's; for 4.1 e, whether the server sees the same QUIC connection
   on the new path (a move) or a new handshake (a re-dial), which settles O4 against O5; for 4.1 b on Android, the held
   tail (since refuted on one phone, §5.2); the lines of each carrier. The
   TWA is not run: its page is Chrome's, so on a change it does what the browser does (theory), which trial 3 shows.
2. **React Native, no web view, no socket. The bytes go through JavaScript, as the downloader carries them today.**
   After Metro's transpile, `controller.js` and `store.js` run on Hermes as they are; `downloader.js`, `consumer.js`,
   `view-worker.js` and `presets.js` run over stand-ins at the seams §3 names (the decoders' worker, the transport, the
   cache, the network signal, the messages, the presets' store); `view.js` and `clock.js` are replaced by the native
   view's thread. The Rust session and the HTJ2K decoder are bound as one native module; each frame reaches the
   downloader as an `ArrayBuffer` over the Rust's own memory (JSI's `MutableBuffer`, O58, or Nitro's, O26) and goes
   back to the Rust decoder and our wgpu painter on a native view, so JavaScript holds the frame and copies none of
   it (theory). If that cannot be done, the trial says why and moves the byte path into Rust (`client/native`'s
   `view.rs`), keeping only the planner in JavaScript. **What it must show:** which lines ran untouched, which over a
   stand-in and which were replaced, by module of §3; which binding was used and why (O26, O28, O58); the frame's
   copies and threads; a jump and a scroll; the session across the emulated change.
3. **A third, worth its cost: the browser's viewer with frames held ahead**, across an emulated change, no app: the
   way back, and the only option that needs nothing new on any platform (`candidate-discovery.md` E). It shows
   whether the reader reading forward waits at all; the depth that hides a phone's switch is a phone's to give.
4. **Flutter**, as trial 2's series, pass conditions and table: the Rust session and decoder by FFI (O36, O37), our
   painter into a `Texture` (O39), the plan in Rust (`view.rs`) or in Dart, with what each costs in lines.
5. **Compose Multiplatform**, the same: Android first, then the iOS simulator, the Rust bound by UniFFI, the picture
   by our painter on the platform's surface (4.2 c).
6. **.NET MAUI**, not planned: the one thing that tells most is whether C# reaches our Rust static library on the iOS
   simulator by `__Internal`, documented for Xamarin.iOS (O82, 4.2 d); a series painted follows only if it does.
7. **Full Rust**, not planned: `client/native`'s window through winit on the Android emulator and the iOS simulator,
   a series painted exact, across the emulated change; the interface toolkit is a later choice.

## 7. Corrected after review (2026-12-23)

Each change in place; the review's findings are in the work ledger.

* §5 *was* one table, every way a column and Android and Apple in one row each, written before any trial; rewritten
  after the trials as one frame a way, Android and iOS apart, the trials entered as "shown possible on", each stack at
  a switch on iOS read from Apple's and WebKit's own pages and source (§5.12), the loopback set against the scheme and
  the port on the phone's figures (§5.13).
* Before the table was final an advocate for each way, from sessions that wrote none of it, read its frame against its
  trial; their findings are folded in: the bindings the trials used, counts on one basis, measured and theory
  relabelled, the held tail marked refuted, the loopback not run across a change, the page's files on a loopback on
  Android under every link, a ranking of the port over the channel withdrawn (the busy screen was timed on the channel only).

* §1 and the front page's choice 1: the 1.6–2.7 s *was* given as "the browser's" wait; it is a lab page's worst case,
  a stand-in, and the shipped viewer's wait on a change is not measured.
* §4.1 f added (the shipped client on its own WebTransport, its TWA host), with its §5 column and a place in trial 1;
  §2.1's "whether it is on in WKWebView: **not found**" *was* wrong: WebKit's trunk turns it on (O52).
* Slint's iOS *was* "tech-preview" (O47, 1.12); its current guide names no preview (O53), so `docs/native/README.md`
  §4's Slint row holds. Full Rust counted from `client/native`; every §5 column given its goal and its trial.
* §3 *was* "about 2 500 lines … run as they are"; recounted by module after Metro's transpile: 661 as they are, 1 424
  over named stand-ins, 399 replaced. Trial 2 *was* "frames never crossing into JavaScript" while running the
  downloader that carries them; it now says the bytes go through JavaScript as handles.
* 4.1 b's Android stream *was* "**not found**"; Chromium streams it, with a held tail (O60, `local-link-cost.md`).
  4.1 e's field trials *were* "not read"; read, no override (O61). Copies counted on one basis for every column.
  The no-web-view columns' network change cites quinn's rebind and the repository's emulation; Expo's streaming
  `fetch`, Worklets' networking and JSI's own `ArrayBuffer` added; App Review's rules carried into §5's stores row.
* Minor: O10's quote completed; `native-parts.md`'s branch named; Multipath TCP for 4.1 a; `client/native`'s count
  without tests; Makepad and egui through our own winit added; Nitro's, Worklets' and react-native-webgpu's versions
  from npm; "queued" replaced by "planned".
* After the trials' blind review (2026-12-23), each against its source, nothing rerun:
  * `Network.framework`'s QUIC *was* "no migration found", a re-dial unless the framework moves it; Apple documents an
    opt-in move for QUIC, `.handover` on `NWParameters` (WWDC22, O81), so §5.12, 5.1, 5.2 and 5.7 iOS, §The answer and
    the front page now give it, untried, with its settlement. WebKit's re-dial stands (O65, O66).
  * 5.5 iOS versions and its not-known *were* empty; filled, WKWebView's HTTP/3 **not read**, O66's store a lead.
  * Flutter *was* charged with "the paint on the screen's thread" and an emulator's 1.0–1.6 s as what binds it: the
    paint ran there because the trial called it there; the time is behaviour only and is out of the frame.
  * .NET MAUI's C# to a Rust static library on iOS *was* "not found"; Xamarin.iOS documents `__Internal` (O82; for
    .NET for iOS not read). MAUI's floors *were* .NET 11's unnamed; both releases named (O43).
  * Minor facts: 5.2's "slowest link timed" (the busy channel was slower); copies of 5.3 and 5.4 on §5.0's basis;
    5.13's code advantage (the 16 lines are the port's and shared memory's) and the ranking `local-link-cost.md` gave,
    withdrawn; Flutter's floors (O83), Compose's build, React Native's *not read*; Lockdown Mode in 5.6; Wi-Fi Assist's
    data limit in 5.12. Wording: 5.6's cells marked owed; 5.3 iOS banded; React Native's and Flutter's own-build parts
    named; "must close" now Apple's advice; the reload in 5.13's gains; one label for WebKit's path events.

## 8. Extended (2026-12-23): iOS's buffers and our JavaScript on the platform's engine

At the owner's two questions of 2026-12-23, by a session that wrote none of §1–§7. Changed in place: §The answer's
no-socket and new-way bullets; §2.1's Apple paragraph; §2.2's row on iOS binary; 4.1 c; 4.2 f added; 5.2's iOS
*pros*; 5.3's iOS column, every cell; 5.14 and 5.15 added. Each "no binary type" on iOS now says to iOS 26, or names
the buffer's limits. Nothing was built or run; WebKit read at `c6cb3010c` (trunk, not what an iPhone ships; the API's
iOS 27.0 is Apple's own page, O84), Chromium's JavaScriptEngine at `HEAD`, Hermes at `30a3e65a4`.

**Corrected after blind review (2026-12-23).** 5.3's iOS copies cell said WebKit copies the app's bytes once into
shared memory, 2–3 on §5.0's basis, for the buffer as a whole. That holds for Objective-C's `NSData` form only;
Swift's form, the one O84 documents, copies twice in the app's process, 3–4, the scheme handler's count (*derived*,
O85's files). The cell now gives each API. 5.14's closing paragraph now gives the shipped engine (Hermes) item by
item; 5.14 names `console` in both engines, `clock.js`'s `requestAnimationFrame` and `MessageChannel`, and
JavaScriptCore's rule for threads as O90 words it; 5.3 names the buffer's content world.

## 9. Every way, from zero (2026-12-23): iPhone first, then Android

*Added by a session that wrote none of §1–§8, at the owner's word: "the iPhone may be the main mobile device; not one
option or sub-option may be missed, above all those that use no link over a local network address". Read, not run.
Started from WebKit's public headers (`Source/WebKit/UIProcess/API/Cocoa/*.h` and `API/Swift/*.swift` at WebKit
`d34fe31ff`, the 61 headers there that carry an availability mark, O103), Apple's pages and the engines' own pages (O104–O120), not from §4's list; §4's
ways are matched to their row afterwards. Nothing is dropped for being unlikely: a way that loses says what rules it
out and with what label.*

**What "a socket" means here.** A way **opens a socket** when page or app dials an address. TN3179: "A local network
is an IP network associated with a broadcast-capable network interface. Such interfaces include Wi-Fi and Ethernet,
but not cellular (WWAN) or VPN" (O109); loopback is not named there, so whether `127.0.0.1` counts as a local network
address for the privacy prompt is **not found** (the cheapest check: a simulator app that dials its own loopback
listener with `NSLocalNetworkUsageDescription` absent, and logs any prompt or refusal). The owner's word asks
for the ways with no such link; the loopback ways are kept and marked **L**.

### 9.1 The iPhone: every way between our code and the screen

Columns: **dir** app→page (↓) or page→app (↑); **as** the type each side sees; **iOS** the first version; **sock**
none, L (loopback) or N (the network); **kept** what of today's client stays as it is (§3); **standing** what rules it
in or out, labelled; **cheapest check** what is not known and the smallest simulator run that tells (time is a phone's
only, §Rules). **copies · threads · worker · memory · away and back · App Store** (corrected after review, 2026-12-23:
the brief's per-way questions, every row): **cp** a frame's copies across the way, on §5.0's basis; **th** the threads;
**wk** whether a dedicated worker reaches it; **mem** a limit; **away** the app sent away and back; **AS** the App Store
rule that bears on it. A way already run points to its §5 frame. What holds for every (a) way is said once here and
marked **=**:

* **mem =**: the page runs in WebKit's web content process, whose memory limit no page read publishes (**not known**; *corrected 2026-12-27*: WebKit's code ends it at 2 GB
  on an iPhone, [`route-a-downsides.md`](route-a-downsides.md) §1, *read*;
  the check: a simulator page that grows a buffer until `webViewWebContentProcessDidTerminate:` fires, "Invoked when
  the web view's web content process is terminated.", O129; a simulator's limit is not a phone's).
* **away =**: iOS gives a leaving app "five seconds to perform any tasks and return" and then suspends it (O77, §5.0);
  the page's process is suspended with it (*theory*, §5.5); a content process ended while away is told by the same
  callback (O129) and the page is reloaded; the check, as §5.2's: a frame asked on return.
* **wk =**: `window.webkit` is the window's alone: `Exposed=Window` (`WebKitNamespace.idl` 31, O133); a worker reaches
  only what it fetches or dials itself.
* **AS =**: no guideline names the way (*derived*, O130); the app as a whole meets 4.2, "Your app should include
  features, content, and UI that elevate it beyond a repackaged website." (O64), 2.5.1, "Apps may only use public APIs
  and must run on the currently shipping OS." (O130), and 1.4.1, "Medical apps that could provide inaccurate data or
  information, or that could be used for diagnosing or treating patients may be reviewed with greater scrutiny."
  (O130). Android's column names Play's rule only where one bears (none found, *not read* beyond the pages cited).

**(a) Bytes or pictures between native code and a page in a `WKWebView`**

| # | way | dir | as | iOS | sock | kept | standing | copies · threads · worker · memory · away and back · App Store | cheapest check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a1 | scheme handler, **one long response**, frames written as they come (§5.2) | ↓ | `NSData` → a `fetch` body's stream of `Uint8Array` | 11 (`WK_API_AVAILABLE(macos(10.13), ios(11.0))`, `WKURLSchemeHandler.h` 39) | none | all; a carrier (`app-session.ts`) | **in**: streamed "incrementally" (O20); run on 18.6 and 26.2 (§5.2, *measured*, simulator); every task call runs through `callOnMainRunLoopAndWait` (`WKURLSchemeTask.mm` 43, *source*), though the app may call it from its own thread (test `URLSchemeHandler, Threads`, O126). **A worker reaches it** (*derived*, O127): the worker's load is made on the main thread by `DocumentThreadableLoader::create(document, …)` and finds the page's handler (`webPage->urlSchemeHandlerForScheme`), its bytes then posted to the worker from the main thread | cp 2 inside WebKit a chunk of 4096 B or more, after ours into `NSData`: into shared memory in the app's process, mapped in the content process, then one copy into a JavaScript buffer (`SharedBuffer.cpp` 140, `FetchResponse.cpp` 451, O133, *derived*); th start and stop on the main thread; `didReceiveData:` from any thread, run on the main run loop while the caller waits (O127, O126); the page receives on its main thread; wk yes (*derived*, O127), by reference, no third copy, but through the page's main thread; mem no cap documented and **no back-pressure**: an unread stream grows in the content process (`FetchResponse.cpp` 442–444, O133); away leaving does not stop a task: `stopURLSchemeTask` is called on the page's close, the content process's end or the page's cancel only (`WebPageProxy.cpp` 2323, 18039, 18176, O133, *derived*); "We normally delay process suspension when the app is backgrounded until the current page load completes" (`WebPageProxyIOS.mm` 603, O133); a frame asked on return, 3 of 3 (§5.2, *measured*, simulator); AS 2.5.1, 2.5.6 met; 2.5.2 met with the page in the bundle (O130, O64) | the worker's fetch run once on a simulator |
| a2 | scheme handler, **one answer a frame** | ↓ | as a1, a request each | 11 | none | as a1 | **in** (O20); not run as one answer a frame | as a1 for each task; mem bounded by the page's asks (*derived*); th a start and a finish on the app's main thread a frame; away as a1; AS as a1 | as a1 |
| a3 | the ask as the request's **body** (`fetch` POST to the scheme) | ↑ | `ArrayBuffer` → `NSURLRequest.HTTPBody` | 11 | none | as a1 | **in, new**: the ask bounds what the app sends, so a3 with a2 has the back-pressure a1 lacks (*derived*); the task's request is built `nsURLRequest(WebCore::HTTPBodyUpdatePolicy::UpdateHTTPBody)` (O105), and WebKit's own test posts a `Uint8Array` by XHR and checks `EXPECT_STREQ(static_cast<const char*>(task.request.HTTPBody.bytes), "Hi there")` (O126, *source* for XHR; `fetch` the same, *theory*; a `Blob` body not: "XHR posting of Blobs is currently unsupported", there), so the ask need not ride the URL as Android's does (§5.2, L4) | cp page→app not traced, ≥ 2 (*theory*); th the body read in `startURLSchemeTask`, on the main thread; an upload may arrive as `HTTPBodyStream` instead (`WKURLSchemeHandler-1.mm` 780, O133), so both are read; wk as a1; mem no cap documented (**not known**, the row's check); away as a1; AS as a1 | the body seen by the handler for a 1 KB and a 1 MB POST, on a simulator |
| a4 | `XMLHttpRequest` to the scheme, `responseType = "arraybuffer"` | ↓↑ | as a1/a3, whole response | 11 | none | as a1 | **in**, a1–a3 by another API; a **synchronous** XHR to a scheme is answered in WebKit's test `URLSchemeHandler, SyncXHR` (O126, *source*), and hangs only if the app never answers | cp a1's, then the whole response once more into one `ArrayBuffer` (*theory*); th as a1, the page's main thread or its worker; wk yes, as a1 (*derived*); mem =; away = (a synchronous XHR in flight when the app leaves: **not known**, the check: leave mid-request); AS = | none |
| a5 | a **module** or **WebAssembly binary** answered by the scheme (`import("app://…")`, `WebAssembly.instantiateStreaming`) | ↓ | code or a `.wasm` compiled in the page | 11 | none | all | **in** for code we ship (it is a1 with a MIME type); for frames, no gain over a1 (*derived*); App Store 2.5.2 on code that "introduces or changes features" (O64) | cp none per frame (code, not frames); th compiled off the page's main thread (*theory*); wk a module worker loads from the scheme as a1 (*derived*); mem =; away =; AS 2.5.2 on code that "introduces or changes features" (O64), none for code in the bundle | none needed for frames |
| a6 | an **image** answered by the scheme (`<img>`, `createImageBitmap`) | ↓ | a decoded bitmap | 11 | none | the page; the paint changes | **out for exact frames** (*theory*: the page's 2D canvas reads pixels as 8-bit `ImageData`; our frames are 12-bit); a preview could ride it | cp a1's plus a decode into a bitmap (*theory*); th decode off the main thread (*theory*); wk `createImageBitmap` in a worker (*not read* for WebKit); mem =; away =; AS = | none for exact |
| a7 | a **media element** fed by the app (`<video>` on the scheme, or Managed Media Source fed bytes from a1) | ↓ | decoded video | 17.1 (MMS; *not read*) | none | the page; the paint changes | **out for exact frames**: a lossy video codec's picture is not the ingest's pixels (*theory*); whether WebKit's media loader asks a custom scheme at all: **not found** | cp the media decoder's own (*theory*); th the media stack's (*not read*); wk Managed Media Source in a worker **not read**; mem =; away a media element paused with the app (*theory*); AS = | a `<video src="app://…">` on a simulator: asked, or not |
| a8 | **message handler**, no reply (`postMessage`) | ↑ | the six types: "NSNumber, NSString, NSDate, NSArray, NSDictionary, and NSNull" (O21) | 8 | none | all; a carrier | **in** for asks; frames only as text (base64) | cp the bytes as base64 text, ≥ 2 by serialising (*theory*); th the handler on the app's main thread (*not read*); wk no: `window.webkit` is the page's, not a worker's (=); mem =; away a message sent as the app leaves: **not known** (the check: post in `visibilitychange`, log its arrival); AS = | none: §5.3 |
| a9 | **message handler with reply** (`addScriptMessageHandlerWithReply`) | ↑ then ↓ | the six types each way; the reply an `id` (O103) | 14 | none | as a8 | **in**: an ask and its answer in one call; the answer is not bytes (*derived*, O103, O106) | cp as a8, the reply as well; th as a8; wk no (=); mem =; away as a8, and a reply owed across a suspension: **not known** (same check); AS = | the reply's largest string and its time, on a simulator (behaviour only) |
| a10 | `evaluateJavaScript` | ↓ (↑ result) | a script string; the result as O106 | 8 | none | as a8 | **in** for small calls; a frame only as a string literal (base64); a result holds "bool, double, String, Seconds", arrays, maps, handles, nodes, no bytes (O106, *derived*) | cp the script text, built and parsed (*theory*); th called from the app's main thread (*theory*: `WKWebView` is a UIKit view); wk no: it runs in a frame (*derived*, O103); mem a script's largest size **not known**; away a call while the page is suspended: completion delayed or failed, **not known** (the check: call in `sceneWillEnterForeground`); AS = | none |
| a11 | `callAsyncJavaScript` with arguments | ↓ (↑ result) | the six types (O89) | 14 | none | as a8 | **in**, as a10 without building source text | as a10 with arguments instead of text (*theory*); AS = | none |
| a12 | **user scripts** (`addUserScript`) | ↓ | a source string, run at load | 8 | none | all | **out per frame**: run at document start or end only (*derived*, O103); in for the bridge's own code | — per frame (out); wk no: injected into frames (*derived*, O103); away the scripts run again on a reload after a content process ends (*theory*, O129); AS = | none |
| a13 | **named buffers** (Swift `addBuffer(_:name:to:)`, Objective-C `addBuffer:name:contentWorld:`, §5.3) | ↓ | `NSData` (Objective-C `addBuffer:name:contentWorld:`, one copy) or `RawSpan` (Swift `addBuffer(_:name:to:)`, two, §5.3) → `window.webkit.buffers.<name>` read with `asLatin1String()` or **`asUTF16String()`**, which keeps every 16-bit unit, an unpaired surrogate as `55357`, and throws `RangeError: Bad value` on an odd length (O126, `JSBuffer.mm` 45–62; `"abcd"` reads `\u6261\u6463`, little-endian) | 27 | none | all; a carrier | **in from iOS 27**, one way; the page's main thread turns the string to bytes, half the steps by `asUTF16String` on a frame padded to even length (*derived*); the buffer added to the page's world: "The buffer will only be visible to JavaScript executing in that content world." (`WKUserContentController.h` 149–150, O133); each string dropped at once after its copy, since the memory goes only with them (O87) | cp Objective-C 2 (into shared memory, then the page's loop), Swift 3 (a `Vector` first); a frame in read-only memory is mapped, not copied, in both forms, 1 (`WKUserContentController.mm` 259–260, O133, *derived*); th the app on the main thread (`@MainActor`, O84); the page reads on its main thread (*derived*); wk **no**: `Exposed=Window` (`WebKitNamespace.idl` 31, O133), the bytes reach a worker only as a transferred `ArrayBuffer` after the loop (*derived*); mem no cap documented; an add that fails to allocate is dropped with no error (O133, *derived*); the app's side holds each buffer until `removeBuffer`; away buffers not removed are handed to a new content process at its start (`WebUserContentControllerProxy.cpp` 174–178, O133, *derived*), so each frame's buffer is removed once read; nothing of the buffers handles the app's leaving (*derived*, by absence); AS 2.5.1 met, public from iOS 27 (O130) | §5.3's own: the copy loop's time on an iPhone; behaviour first on an iOS 27 simulator (§9.4 T1) |
| a14 | **`WKJSHandle`** (a handle to a page object, passed back to `callAsyncJavaScript`) | ↓↑ by reference | an opaque handle | 27 | none | all | **out as a carrier**: "a reference to a JavaScript object" kept alive while held, usable "as an argument to future JavaScript run via `callAsyncJavaScript`" (O103); no bytes are read through it (*derived*: O106 carries a `JSHandleInfo`, an identifier and its frame). It can spare a lookup per call (§9.4 T1 may use it) | — no bytes; wk no (=); away a handle dead once the content process ends (*theory*, O129); AS = | none |
| a15 | **files the app writes, the page reads**: page loaded by `loadFileURL(_:allowingReadAccessTo:)`, reading `file://` | ↓ | a file → `fetch`/XHR body | 9 | none | all; a carrier | **not known**: whether a `file://` page may `fetch` a `file://` URL in a `WKWebView` is **not found** in the headers read; a file served through a1 is a1 | cp the app's write and the page's read, 2 (*theory*); th the app's own thread writes (*theory*); wk a `file://` fetch from a worker **not known**; mem the file system, not memory; away the files persist (*theory*); AS 2.5.2's "may not read or write data outside the designated container area" (O64): the files stay in it | one simulator page under `loadFileURL` that fetches a sibling file and logs |
| a16 | **a download** the page starts (`<a download>` of a `Blob`) → `WKDownload` | ↑ | a file in the app's container | 14.5 (O103) | none | all | **in, page→app only**, a file a transfer (*derived*); no use for frames (wrong way), none for asks over a8 | cp the `Blob` into a file, 1 (*theory*); th `WKDownload`'s delegate (*not read*); wk no: a download is a document's act (*theory*); mem =; away a download open as the app leaves **not known**; AS = | none |
| a17 | **a file input** the app answers (`runOpenPanelWithParameters`) | ↓ | URLs the app picks → `File` objects | 18.4 (O103) | none | all | **out per frame** (*theory*): opening the panel needs the reader's act; a way for a one-off file | cp the file read by the page, 1 (*theory*); th the main thread (panel); wk no (*theory*); mem =; away =; AS = | none |
| a18 | **the pasteboard** (`navigator.clipboard`) | ↓↑ | text or images | 13.4 (*not read*) | none | all | **out**: "If a page attempts to programmatically read from the pasteboard outside of a user gesture, the promise will immediately reject" (O110, *source*) | — (out, O110); wk no (*theory*); AS = | none |
| a19 | **a navigation** the app watches (`decidePolicyFor`, a scheme in `location`, an `<iframe>`) | ↑ | a URL; a form's body | 8 | none | all | **in** for small asks, the old bridge; no gain over a8 (*derived*) | cp the URL or form body (*theory*); th main thread; wk no: a navigation is a document's (*theory*); mem =; away =; AS = | none |
| a20 | **cookies or storage** the app writes (`WKHTTPCookieStore`) | ↓ | a cookie string | 11 | none | all | **out for frames** by size (*theory*, a cookie's few kilobytes); none for asks | — (out by size); wk cookies only through a service worker's `cookieStore` (*not read*); AS = | none |
| a21 | **a document the app hands over** (`loadData`, `loadHTMLString`, `loadSimulatedRequest`) | ↓ | a whole document | 9; 15 | none | all | **out per frame**: each call is a navigation that replaces the page and its state (*derived*, O103) | — (out: a navigation per call); away the page's state lost on each, as after a content process ends (O129); AS = (4.2 bears hardest on an app that only loads a document) | none |
| a22 | **a web extension** in the web view (`WKWebExtensionController`, `browser.runtime.sendNativeMessage` or a port) | ↓↑ | "The message must be JSON-serializable according to `NSJSONSerialization`" (O103) | 18.4 (O103) | none | all; a carrier, an extension | **in**, as a8 with an extension's packaging; no binary (*source*) | cp JSON serialising both ends, ≥ 2 (*theory*); th **not read**; wk no: the extension's scripts, not the page's workers (*theory*); mem an extension's limit **not read**; away =; AS the extension ships in the app's bundle, 2.5.2 met (*theory*) | none |
| a23 | **a service worker** of the page, answering its fetches | — | the page's own fetches | **not found** for `WKWebView` | — | all | **no gain**: it answers from caches or the network, and has no channel to the app but a8–a22's (*theory*); WebKit's App-Bound Domains post names no service worker (O111, **not found**) | — (no channel to the app); wk it is a worker; AS = | one page that registers a worker, on a simulator: registered, or refused |
| a24 | **the page's own WebTransport**, to the server (§5.6, 4.1 f) | — | the page's own link | Safari 26.4: "Added support for WebTransport" (O22); its setting `status: developer`, `default: false`, `WebKit: WebKit::defaultWebTransportEnabled()` (`UnifiedWebPreferences.yaml` 8279–8291, O133), off in Lockdown Mode (`disableInLockdownMode: true`, there): on by default in a shipped `WKWebView` **not known** (the check: `typeof WebTransport` in a plain web view on the 26.4 and 27 simulators) | N | all, nothing added; `Exposed=(Window,Worker)`, and WebKit's test runs it from a dedicated worker in a `WKWebView` with the feature turned on (O126, `WebTransport.mm` 645–689), the app answering the test server's trust (there, 485–489), which a publicly trusted certificate does not need (*theory*) | **in**; it re-dials on a change and "cannot move a connection, so it decides nothing for the goal" (the owner, 12-23, holding its review) | cp none paid by the app; WebKit's own 3–4 a stream chunk (network process to content process to an `ArrayBuffer`, O133, *source* for two, *theory* for the rest), one more to a worker; th Network.framework in WebKit's network process; a worker's bytes pass the content process's main thread first: `ASSERT(RunLoop::isMain());` then `postTaskTo` (`WorkerWebTransportSession.cpp` 68–69, O133), so a busy page delays its worker (*derived*); wk **yes**: `Exposed=(Window,Worker)` (`WebTransport.idl` 29, O133); mem no back-pressure from the page: the network process reads again at once, `else if (!withFin) protectedThis->receiveLoop();` (`NetworkTransportStreamCocoa.mm` 305–306, O133); bounded by what our client asks (*theory*); away the session freezes with the app and ends at the server's 30 s idle or the process's end, a re-dial on the first failed send (*derived*, O133); AS 2.5.5, "Apps must be fully functional on IPv6-only networks" (O130): the server reachable over IPv6 or NAT64 | queued (§5.6) |
| a25 | the page's own `fetch` over the web view's HTTP/3 (§5.5) | — | the page's own link | 11 | N | all but the transport | **in**; WebKit handles no path event (O65, O66): re-dials (§5.0) | cp the browser's, uncounted (§5.5); th the network process and the page's worker; wk `fetch` in a worker (*theory*); mem =; away the connection dies with the suspended app, a re-dial on return (§5.0, O78); AS = | §5.5 |
| a35 | **the page's own WebSocket** to the server, the shipped client's other session (`client/transport/ts/ws-session.ts`, `server/src/transport/websocket.rs` on `claude/release-v0`) | — | the page's own link | 8 (*not read*) | N | all, nothing added | **in**: a TCP connection re-dials on every change (§5.0, *theory*); Multipath TCP is the platform's, not the page's (§5.12) | cp as a25 (*theory*); th the network process; wk WebSocket in a worker (*theory*); mem =; away the TCP connection ends with the suspended app, a re-dial on return (§5.0, O78); AS = | one simulator page's WebSocket across a simulated change: re-dialled, as a25 |
| a26 | **WebSocket, WebTransport or HTTP to an app part on loopback** (§5.1) | ↓↑ | the link's own types | 11 | **L** | all; the part | **in**, marked L (§9 head) | cp 4–6 (§5.1); th the part's and the page's worker; wk WebSocket and WebTransport in a worker (*theory*); mem the app's own and =; away close the listener on leaving, reopen on return (TN2277, §5.0); AS = | §5.1; the privacy prompt above |
| a27 | **WebRTC** data channel to a peer inside the app (a native WebRTC stack) | ↓↑ | `ArrayBuffer` | 11 (*not read*) | **L** (a host candidate) | all; a WebRTC stack | **out on cost** (*theory*): a whole native WebRTC stack and ICE for a link inside one process; marked L | cp DTLS and SCTP both ends, ≥ 4 (*theory*); th the native stack's; wk `RTCDataChannel` in a worker **not read** for WebKit; mem =; away ICE restarts on return (*theory*); AS = | none |
| a28 | **WebRTC** from the page to the server | — | the page's own link | 11 | N | all but the transport | **out on cost** (*derived*): our server speaks no WebRTC; a server transport added (`docs/WIRE.md`) | as a25; AS = | none |
| a29 | **a proxy the app names** for the page's loads (`WKWebsiteDataStore.proxyConfigurations`, an `nw_proxy_config_t`) | — | the page's own requests, through the proxy | 17 (O103) | L (a proxy in the app) or N (a relay) | all | **in as a variant** of a25/a26: the app's proxy in-process is L; "A proxy configuration for Relays, Oblivious HTTP, HTTP CONNECT, or SOCKSv5" (O121); a relay's behaviour across a change is **not known** | cp in and out of the proxy, +2 (*theory*); th the proxy's; wk the worker's loads pass through it (*theory*); mem =; away the in-app proxy suspended with the app (*theory*); AS = | a proxy config to a local proxy on a simulator: the page's loads seen there |
| a30 | **WebKit for SwiftUI**: `WebPage` with a Swift `URLSchemeHandler` answered as an `AsyncSequence` of `.response`/`.data` (O104) | ↓↑ | as a1–a3, Swift values | 26 (O104) | none | as a1 | **in**, a1 with Swift concurrency; the same task underneath (*theory*) | as a1 (*theory*: the same task underneath) | none beyond a1's |
| a31 | **pictures of the page to the app** (`takeSnapshot`, `createPDF`) | ↑ | an image, a PDF | 11; 14 (O103) | none | all | **no use** (the wrong way for frames, *derived*) | — (the wrong way); AS = | none |
| a32 | **`prompt()` answered by the app** (`runJavaScriptTextInputPanelWithPrompt`; `confirm()`, `alert()`) | ↑ then ↓ | an `NSString`, the answer an `NSString?`: "Pass the entered text if the user chose OK" (O103, `WKUIDelegate.h` 154–164); `WebPage`'s `case ok(Swift.String)` from 26 | 8 | none | as a8 | **in** for asks: the one call but a4's synchronous XHR where the page waits for the app (*theory*); strings only | cp the string (*theory*); th the page's main thread waits while the app answers (*theory*, the row's check); wk no: `prompt` is a `Window` method (*theory*); mem =; away a prompt open as the app leaves **not known**; AS = | the page's thread blocked or not while the app answers, on a simulator |
| a33 | **session storage fetched and restored** (`fetchDataOfTypes:`, `restoreData:`, `WKWebViewDataTypeSessionStorage`) | ↓↑ | `NSData`: "The serialized blob containing the data that the client wants to restore" (O103, `WKWebView.h` 758–774) | 26 (*not read*: the mark) | none | all | **out for frames**: the whole store moves each time (*theory*) | — (out: the whole store moves); AS = | none |
| a34 | **a packet tunnel in the app** (`NEPacketTunnelProvider`) carrying the page's own packets | — | the page's packets | 9 (O122) | none to loopback; the tunnel's own link N | all | **in as a variant** of a29: "The principal class for a packet tunnel provider app extension" (O122); the page's link ends at the tunnel's interface, and the tunnel's outer link could move across a change (*theory*); the reader consents to a VPN (*theory*) | cp the tunnel reads and writes each packet, +2 (*theory*); th the extension's own process (*theory*); wk every link of the page (*theory*); mem a tunnel extension's limit **not read**; away the tunnel's process is the system's, not suspended with the app (*theory*); AS 5.4: "Apps offering VPN services must utilize the NEVPNManager API and may only be offered by developers enrolled as an organization" (O130), whether a tunnel for one app's own traffic is "VPN services" **not known** (the check: App Review's answer, not a simulator) | a tunnel extension on a simulator carrying the page's WebTransport across a change |
| a36 | **WebKit's private interfaces** (SPI: the `…Private.h` headers, e.g. the module loader of b1 or the test's `_setEnabled:forFeature:`) | ↓↑ | any | — | none | all | **out, sourced**: 2.5.1, "Apps may only use public APIs and must run on the currently shipping OS." (O130) | — (out); AS 2.5.1 (O130) | none |
| a37 | **memory shared between app and page** (Android's A3 on iOS) | ↓↑ | — | — | none | all | **not found** at trunk: no `SharedArrayBuffer`, "shared memory" or `SharedBuffer` in any of the 230 public `.h` and `.swift` files of `Source/WebKit/UIProcess/API/Cocoa` and `API/Swift` at `d34fe31ff` (O133); a13 maps shared memory one way, read-only to the page (O133) | — (none found) | none: a source finding |

**(b) Native code and our JavaScript with no page**

| # | way | as | iOS | sock | kept | standing | copies · threads · worker · memory · away and back · App Store | cheapest check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| b1 | **JavaScriptCore** in the app (§5.14) | `JSValue`, typed arrays over app memory, "A JSObjectRef Array Buffer whose backing store is the same as the one pointed to by bytes" (O91) | 7; 10 for no-copy (O91), both ways (`JSObjectGetArrayBufferBytesPtr`, `ios(10.0)`, `JSTypedArray.h` 164) | none | the planner (661 lines by module, 752 with its imports as Hermes ran it, §3, §5.7) | **in**; no timer, `fetch` or worker (§5.14, *derived*); the module loader is SPI (`moduleLoaderDelegate`, `JSContextPrivate.h` 87), so the planner is one bundled script; its own `JSVirtualMachine` off the main thread (O90); JIT only in a process holding `dynamic-codesigning` or `com.apple.developer.cs.allow-jit` (O92), which an App Store app holding neither is *theory* | cp none either way: no-copy in (O91), and out by `JSObjectGetArrayBufferBytesPtr`, whose "pointer returned by this function is temporary and is not guaranteed to remain valid across JavaScriptCore API calls" (`JSTypedArray.h` 162, O133); the app's bytes freed by the deallocator "when the Typed Array data object is deallocated" (148), so when the collector decides (*derived*); th one thread a virtual machine at a time, "all other threads attempting to use the same virtual machine must wait" (O90), on a thread with a run loop for the collector's deferred tasks (`JSVirtualMachine.h` 39–42, O133); wk none: a second virtual machine on a second thread shares no value (O90); mem no heap cap in the public headers (*derived*), the app's own limit; away suspended with the app, its timers the app's (*derived*, O77); AS 2.5.2 met by a planner in the bundle (*derived*, O64) | §5.14's |
| b2 | **a hidden `WKWebView`** running our JavaScript, nothing shown | as (a) | 8 | as (a) | all of the client's logic; the paint replaced | **in**: the page's workers, timers, `fetch` and WebAssembly kept, the screen native (c1) (*derived*); every (a) way is its carrier | cp its carrier's; th the page's own; wk kept; mem =; away = (an off-screen view's timers throttled: **not known**, the row's check); AS =, the screen native | the same carrier with the view off-screen, on a simulator: does WebKit throttle an off-screen page's timers (**not known**) |
| b3 | **React Native**, Hermes, JSI (§5.7) | JSI's C++ objects; Nitro's "zero-copy" `ArrayBuffer` (O26) | 15.1 (*not read*) | none | the planner after transpile | **in**, run (§5.7) | cp §5.7's; th Hermes' JavaScript thread; wk none (*theory*); mem the app's own; away §5.7's (*theory*); AS 2.5.2 if bundles are downloaded (O64) | §5.7's |
| b4 | **NativeScript**: our JavaScript calling UIKit's classes directly | "the conversion of JavaScript data types to native platform language (Swift/Objective C and Kotlin/Java) data types and vice versa" (O114) | *not read* | none | the planner | **in**, not built here; no byte type found in its marshalling page (**not found**); its engine on iOS **not read** | cp **not found** (the row's check); th its runtime's (*not read*); wk its own worker API (*not read*); mem the app's own; away suspended with the app (*theory*); AS 2.5.2 as b3 | its marshalling of an `ArrayBuffer` to `NSData`, from its source |
| b5 | **Lynx**: "a dual-thread JavaScript runtime", "executing PrimJS bytecode" (O115) | its own elements | *not read* | none | the planner after its bundler | **in**, not built here; no page on native bytes read (**not found**) | cp **not found**; th "a dual-thread JavaScript runtime" (O115); wk **not read**; mem the app's own; away as b4; AS 2.5.2 as b3 | its native module's byte type, from its docs |
| b6 | **QuickJS** shipped in the app: "a small and embeddable Javascript engine. It supports the ES2025 specification" (O116) | its C API's values; Rust through a binding (*not read*) | any (C) | none | the planner | **in**, as b1 with an engine we ship and update; an interpreter (O116) | cp its C API's, 0–1 (*theory*); th any one thread a runtime (*theory*); wk none; mem the app's own; away as b4; AS 2.5.2 as b3 | none before b1 is run |
| b7 | **a WebAssembly engine** shipped in the app: Wasmtime's interpreter, "Pulley", `aarch64-apple-ios` in **Tier 3** (O117); Wasm3, "Wasm3 will enter a minimal maintenance phase" (O118) | Wasm memory | any | none | our decoders' `.wasm` | **out on gain** (*derived*): the decoders are already native Rust and C in `client/native`; an interpreter runs them slower than native (*theory*). Kept as a way for code we only ship as `.wasm` | — (out on gain); AS 2.5.2 as b3 | none |
| b8 | **Swift alone** (no shared code but the Rust) | Swift values; Rust by C | any | N | the Rust | **in**, the native client's iOS form (§4.2); every screen written again | cp §5.11's 0–1 to the decoder; th ours; wk none needed; mem the app's own; away §5.12; AS 4.2 met by a native app (*theory*) | none here |
| b9 | **Kotlin Multiplatform**, Compose on iOS (§5.9) | Kotlin/Native's C interop | 14+ (*not read*) | N | the Rust | **in**, run on Android and iOS (§5.9) | as b8, §5.9's | §5.9's |
| b10 | **Rust alone** (§5.11), Flutter (§5.8), .NET MAUI (§5.10) | — | as there | N | as there | as there | as b8, §5.8, §5.10, §5.11's | as there |
| b11 | **BrowserEngineKit**, another engine in the app | the engine's own | 17.4 (*not read*) | N | all, on another engine | **out, sourced**: "for dedicated browser apps and apps providing in-app browsing experiences in the EU"; in-app browsing "doesn't include content embedded within or only obtainable via the app"; a browser app must "Be distributed solely on iOS and/or iPadOS in the European Union" (O107); 2.5.6, "Apps that browse the web must use the appropriate WebKit framework and WebKit JavaScript" (O108). Japan's terms (O108 names them) **not read** | — (out, sourced) | none |
| b12 | **`SFSafariViewController`** or `ASWebAuthenticationSession`: Safari's own view | — | 9 | N | all, in Safari's view | **out for a link to the app** (*not read here*: no API passes data between it and the app was found in §2's sources); the browser way back (§1) | — (out for a link) | none |
| b13 | **Node.js in the app** (nodejs-mobile) | "nodejs-mobile runs in a background thread and the UI (in this case a WebView) must use a communication mechanism to send/receive data from Node.js" (O123) | *not read* | *not read* (its bridge) | the planner and downloader with Node's timers and `fetch` (*theory*) | **in**, not built: "a toolkit for integrating Node.js into mobile applications" (O123) | cp its bridge's **not read**; th "runs in a background thread" (O123); wk Node's own `worker_threads` (*not read* on iOS); mem the app's own; away suspended with the app (*theory*); AS 2.5.2 as b3 | whether its bridge opens a socket, from its source |
| b14 | **a web extension's background script** running our JavaScript with no page shown (a22's host) | JSON messages (O103) | 18.4 | none | the planner | **in as theory** (the gap reader's): not read whether a background page runs with no web view shown | as a22; away whether a background script outlives the app's leaving **not read** | one extension loaded with no view, on a simulator |
| b15 | **a Safari web extension, the page in Safari itself**, no web view in the app: "A Safari web extension consists of three parts that operate independently in their own sandboxed environments", one "A native app extension that mediates between the macOS or iOS app and the JavaScript code" (O131) | page→native: "From a script running in the browser or Mac web app, use `browser.runtime.sendNativeMessage` to send a message to the native app extension"; but "Content scripts that are injected into web content cannot send messages to the native app extension", so the page reaches it through a content script and the background script; app→page: "You can’t send messages from a containing iOS app to your web extension’s JavaScript scripts"; the app and its extension share data by app groups (O131) | 15 (*not read*: Safari web extensions on iOS) | none | the shipped viewer in Safari, an extension added | **in as theory**: the viewer keeps Safari and gains native code with no socket; asks out, answers back as JSON (*theory*), nothing pushed from the app; the native extension's type and whether it may hold a link to the server **not read** | cp JSON both ends and a hop between processes (*theory*); th the extension's own process (O131: the parts "operate independently in their own sandboxed environments"); wk the page's workers reach only the content script by `postMessage` (*theory*); mem a Safari extension's limit **not read**; away Safari's tab, not the app, holds the page: the app's leaving changes nothing (*derived*); AS 2.5.2 met in the bundle (*theory*) | an extension on a simulator: one `sendNativeMessage` from the viewer's page through its content script, answered with 1 MB |

**(c) Pictures on the screen while the page keeps only the controls**

| # | way | what the page keeps | iOS | sock | kept | standing | copies · threads · worker · memory · away and back · App Store | cheapest check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| c1 | **the app's Metal view under a transparent page**: the web view not opaque: `if (!opaque) backgroundColor = WebCore::Color(WebCore::Color::transparentBlack);` (O127, `WKWebViewIOS.mm` 2180–2183), its scroll view clear too (there, 704–705); not `underPageBackgroundColor`, "The color the web view displays behind the active page, visible when the user scrolls beyond the bounds of the page" (O128); the frames painted by the app's wgpu painter (`client/native`) beneath | the controls, its layout, the reader's gestures; the controls' rectangles told to the app by a8 (one way, iOS 8), by a9 (iOS 14) only where the page awaits an answer | 8 (`WK_CLASS_AVAILABLE(macos(10.10), ios(8.0))`, `WKWebView.h` 74) | none in the page; N in the app | the page's controls and planner; the downloader, decode and paint the native client's | **in**, not run: frames never enter the page (*derived*); a touch need not land on the page: `hitTest(_:with:)`, "you might override it to hide touch events from subviews" (O128), and "doesn’t take the view’s content into account when determining a hit, so it can return a view even if the specified point is in a transparent portion of that view’s content" (O134): a transparent web view left alone takes every touch, so one that answers `nil` outside the controls' rectangles (told by a9 when the layout changes) leaves the picture's gestures to the native view, no message a gesture (*theory*); its scroll view held still (`isScrollEnabled`, *theory*); the page's 12-bit paint is not used; the Metal layer presents "asynchronously to any Core Animation transactions" (`presentsWithTransaction`, O134), so a frame and its controls may show a refresh apart (*theory*) | cp 2 from decode to the screen, a CPU copy into staging and a GPU copy into the texture (wgpu 30.0.1, O134, *source*), the first avoidable by `write_buffer_with` (there); none into the page; th every view call on the main thread (UIKit, O134); a frame painted on any thread: Apple's rule **not found**; wk none needed; mem the frames charged to the app, not the page (*derived*); away "When your app is deactivated, stop sending work to Metal. Enable that code only after your app is reactivated." (O134), so the painter stops on resign and repaints on return (*derived*); AS 4.2 helped by a native picture (*theory*); 2.5.4: no background mode needed | §9.4 T2 |
| c2 | **the app's Metal view above the page**, placed at the rectangle the page reports | the controls around the picture | 8 | as c1 | as c1 | **in**, as c1 with the gestures on the native view (*theory*); the app reads the page's scrolling itself, `@property (nonatomic, readonly, strong) UIScrollView *scrollView;` (O103, `WKWebView.h` 541), with no message; scrolling inside the page's own elements still needs a9 (*theory*) | as c1, the native view above | as T2, the view on top |
| c3 | **a native player** (`AVPlayerLayer`) under or over the page | as c1 | 8 | as c1 | as c1 | **out for exact frames** as a7 (*theory*) | cp the media decoder's (*theory*); th AVFoundation's; wk n/a; mem the app's own; away playback paused with the app (*theory*); AS = | none |
| c5 | **`AVSampleBufferDisplayLayer`** as c1's or c2's painter: "An object that displays compressed or uncompressed video frames" (O124) | as c1 | 8 (O124) | as c1 | as c1, the painter the system's | **in as theory**: uncompressed frames could be exact, unlike c3's; whether it takes a 16-bit one-channel pixel format is **not read** | cp one into a `CMSampleBuffer` (*theory*); th any (*not read*); wk n/a; mem the app's own; away as c1; AS = | one 12-bit frame shown and read back, on a simulator |
| c4 | **the page paints, the app decodes** (a1–a13 carry decoded pixels) | everything | as the carrier | none | all but the decoders | **in**; 12-bit pixels are twice the bytes of the frame's HTJ2K (*theory*), so the carrier's cost grows | cp the carrier's on pixels, twice the HTJ2K bytes (*theory*); th the page's worker paints (*theory*); wk as its carrier; mem = with decoded pixels held twice; away =; AS = | none before T1 |

### 9.2 Android, the same pass, shorter

Its message port passes bytes, so fewer ways are needed; each is §2.1's or §5's unless marked new.

| # | way | dir | as | from | sock | standing | copies · threads · away and back · Play Store |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A1 | `shouldInterceptRequest` (§5.2) | ↓ | `InputStream` → body | API 21 | none | in, run on a phone (§5.2); the ask rides the URL (L4) | cp 4–5 (§5.2); th "a thread other than the UI thread" (§5.2, L2); away the process runs until Doze (§5.0); store none |
| A2 | message port / `addWebMessageListener` with `ArrayBuffer` (§5.3) | ↓↑ | `ArrayBuffer` | WebView 116 (O10) | none | in, run (§5.3) | cp 3–4 (§5.3); th the port's or the UI thread (§5.3); away §5.3: 3 of 3 (*measured*, emulator); store none |
| A3 | `SharedArrayBuffer` with the app (§5.4) | ↓↑ | shared memory | alpha (O13) | none | in, alpha | cp one (§5.4); th the part's; away as A2 (§5.4, *measured*); store alpha (O13): not on a released WebView |
| A4 | `addJavascriptInterface` (new here) | ↑ (sync return ↓) | strings and numbers (byte types **not found**) | API 1 (*not read*) | none | in for asks: "JavaScript interacts with Java object on a private, background thread of this WebView" (O120); synchronous for the page (*theory*) | cp strings only; th "a private, background thread" (O120); away as A1 (*theory*); store none |
| A5 | `evaluateJavascript`, `postWebMessage` | ↓ | a string; a message | API 19; 23 (*not read*) | none | in, strings (A2 is the binary form) | cp a string; th the UI thread (*theory*); away as A1; store none |
| A6 | files: `WebViewAssetLoader` or `file://` | ↓ | a response | androidx (*not read*) | none | a form of A1 | as A1 |
| A7 | the page's own WebTransport, HTTP/3 or WebSocket (§5.5, §5.6; a35's form) | — | its link | WebView | N | in; HTTP/3 moved on the emulator (§5.5, *measured*) | cp the browser's; th WebView's network thread; away re-dial (§5.12); store none |
| A8 | loopback WebSocket, WebTransport, HTTP (§5.1) | ↓↑ | its link | any | **L** | in, marked L | cp 4–6 (§5.1); th the part's; away as A1, the listener kept (§5.1, *measured*); store none |
| A9 | JavaScriptEngine, no page (§5.14) | ↓↑ | strings, `ArrayBuffer` on ports (O95) | API 26 | none | in | cp a copy into another process (§5.14, *theory*); th the isolate's process; away **not read**; store none |
| A10 | `SurfaceView` under a transparent WebView (c1's Android form) | — | — | any (*not read*) | none in the page | in, not run, as c1 | cp none in the page (as c1); th the app's render thread (*theory*); away as A1; store none |
| A11 | Trusted Web Activity, Custom Tabs | ↓↑ | strings: "Sends a request to create a two way postMessage channel between the client and the browser", `postMessage(@NonNull String message, …)` (O125) | Chrome | N | in, strings only (*source*) | cp strings; th Chrome's process; away Chrome's, not the app's; store none |
| A12 | React Native, Flutter, Compose, Rust alone (§5.7–§5.11) | — | — | as there | N | as there | as there |
| A13 | `onJsPrompt` (a32's form) | ↑ then ↓ | strings | API 1 (*not read*) | none | in for asks, as a32 | as A4 |
| A14 | a **`content://` URL** answered by the app's content provider: "Content URL access allows WebView to load content from a content provider installed in the system" (O132, `setAllowContentAccess`) | ↓ | a provider's stream → body | API 11 (*not read*) | none | a form of A1/A6 (*derived*), the ask in the URL as A1 | cp as A1 (*theory*); th the provider's binder thread (*not read*); away as A1; store the page's own warning: "Apps should not open content:// URLs from any external source in WebView" (O132) |

### 9.3 Between Kotlin or Swift and Rust, and what a call costs

| side | the binding | what a call does | cost, labelled |
| --- | --- | --- | --- |
| Swift → Rust | a C function exported by Rust (`extern "C"`), called through a C header; or UniFFI's generated Swift | a plain C call; pointers and lengths cross as they are; UniFFI lowers compound types into a buffer it serialises (*not read* here) | a C call: no runtime between (*theory*); UniFFI's serialising: **not measured** |
| Objective-C → Rust | the same C header | as above | as above |
| Kotlin → Rust | JNI: "a way for the bytecode that Android compiles from managed code (written in the Java or Kotlin programming languages) to interact with native code (written in C/C++)" (O113); or UniFFI's Kotlin over JNA ("the one shipped with JNA", O112) | a JNI call crosses from ART into native code; a direct `ByteBuffer` shares memory (*theory*) | "Marshalling across the JNI layer has non-trivial costs" (O113, *source*); JNA's per call above JNI's (*theory*, not read); no number found |
| JavaScript → Rust | JSI's C++ (b3), JavaScriptCore's C callbacks (b1), Android's JavaScriptEngine by asynchronous message (§5.14) | in-process call (b1, b3); a message across processes (A9) | **not measured** for any |
| page → Rust | only through a carrier of §9.1 (a) or §9.2 | the carrier's copies (§5.2, §5.3) | §5's |

### 9.4 The finalists, their advocates, and the way the list lacked

**Finalists** (the ways with no socket between page and app and no lossy picture, on the iPhone): **a1–a3** the
scheme (run, §5.2), **a13** the named buffer (iOS 27; *corrected 2026-12-27*, "not run": the doors app ran it on the iOS 27.2 simulator, live, main thread only, run 52155015626 on the iOS 27.2 simulator, [`iphone-memory-doors.md`](iphone-memory-doors.md) §Results), **c1** the native paint under the page's controls (not
run), **b1** JavaScriptCore (not run), and, with a socket to the network but none inside the phone, **a24** the page's own
WebTransport (queued). Each was given to **its own advocate** (corrected after review: one helper first argued all
five), a helper that wrote none of §9 and none of the other advocacies, asked to make its best case from the sources
and to correct any cell; their changes are in place and listed in §9.5.

**The reader for gaps**, a helper that wrote none of §9, asked only to find a way the list lacks: its findings are in
§9.5 with what was added.

**Two behaviour trials, the two best not yet run** (appended to the queue with their reviews):

* **T1, the named buffer on iOS 27** (a13, asks by a9 or a3): the shipped viewer's carrier reading frames from
  `window.webkit.buffers` on an iOS 27 simulator, frames exact by `check.mjs`, the app away and back; it tells
  whether iOS 27 needs a scheme at all. Not run if GitHub's macOS runners give no iOS 27 simulator: the row says so.
* **T2, the native paint under a transparent page** (c1): the page's controls over `client/native`'s painter on an
  iOS simulator, a scroll and a jump told by a9, the frame painted equal to the decoded pixels; it tells whether the
  page can keep the controls with no frame in it, and what a gesture costs in messages.

### 9.5 Changed by the advocates and the gap reader

**One advocate per finalist** (2026-12-23, after review; five helpers, each writing none of §9 nor another's case;
each quote re-fetched by this session at the line cited). No finalist dropped; the two trials stand.

* **a1–a3, the scheme**: copies traced, 2 inside WebKit a chunk; a1 has **no back-pressure**, an unread stream
  growing in the content process, which a2 and a3 avoid by answering only what was asked; leaving the app does not
  stop a task, only the page's close, the content process's end or a cancel does; an upload may come as
  `HTTPBodyStream`. §5.2's own cells are left for its line to correct (outside §9).
* **a13, the named buffer**: its Swift name is `addBuffer(_:name:to:)`; a frame in read-only memory is mapped, not
  copied, in both forms; `Exposed=Window`, so no worker; buffers not removed are handed to a new content process, so
  each is removed once read; the content-world citation moved to the header's own words.
* **c1, the paint under the page**: a transparent web view takes every touch unless `hitTest` is overridden (Apple's
  words); the rectangles go one way, so a8 suffices; Metal content may show a refresh apart from the controls; the
  painter stops on resign and repaints on return (Apple's words); two copies from decode to the screen.
* **b1, JavaScriptCore**: the outbound pointer is temporary across API calls; the virtual machine needs a run loop for
  its collector; "gives browsers" removed from the JIT cell, which O92 does not say.
* **a24, the page's WebTransport**: its setting is `status: developer` with a default from a function, so on by
  default in a shipped web view is **not known**; off in Lockdown Mode; a worker's bytes pass the page's main thread;
  no back-pressure from the page.

**The first advocate** (one helper that wrote none of §9, the five finalists in turn; each quote checked by this session):
a1's main-thread hop sourced and the app's own thread allowed, a worker shown to reach the scheme (*derived*), a3's body
sourced by WebKit's test, a4's synchronous XHR answered, not a deadlock; a13 read losslessly by `asUTF16String`, its
two API forms and the page's world; c1 made transparent by `isOpaque`, not `underPageBackgroundColor` (corrected), its
gestures kept native by `hitTest`, iOS 8; b1's zero copy both ways and its SPI module loader; a24 from Safari 26.4,
from a worker, the app trusting the server. No finalist dropped.

**The gap reader** (a helper that wrote none of §9; its quotes checked by this session against the files and pages
named): added a32 (`prompt()`, the page waiting on the app), a33 (session storage as a blob), a34 (a packet tunnel), b13
(Node.js in the app), b14 (a web extension's background script), c5 (`AVSampleBufferDisplayLayer`), A13; corrected
a29 (the proxy kinds, O121), c2 (the app reads the page's scroll view, no message) and A11 (Custom Tabs' string
channel, O125). It confirmed a9–a11's "no bytes" at trunk (`JavaScriptEvaluationResult.h` 62–72) and named
`loadFileRequest:allowingReadAccessToURL:` (iOS 15) as a15's sub-option.

## Fixtures and limits

§5's trials (each on its own page, linked there): one Android 16 x86_64 emulator image (WebViews 133 and 162 for the
page kept), iOS 18.6 (and 26.2) simulators on GitHub's `macos-15` runners, one demo series (`dbts_a1`, 56 HTJ2K
frames), the emulator's Wi-Fi and mobile both its own NAT, so a change moves the address and route, never the delay;
behaviour only, no time quoted as a phone's. The phone's link times are one S23's (`local-link-cost.md` §6). No change
was emulated on iOS. Not re-read for §5: the floors of React Native, Flutter, winit and the toolkits.

Read, not run: platform, framework and project pages fetched 2026-12-23 (O1–O64), Chromium's source at `HEAD` and
WebKit's at `main` on 2026-12-23 (O4–O7, O51, O52, O60, O61; no tag pinned: a later read may differ, and trunk is not
what a phone ships), this repository at `67bb35c3d`. Measured lines are other
studies' (one phone's switch; one iOS simulator; one Android emulator). No framework built, no binary's size, start-up
or frame time found or measured. Community and personal sources (O26, O28, O29, O30, O31, O32, O35) state no support
beyond their pages. WebView's field trials were read in code only; the variations a server may send them, Cronet's
options and Flutter's iOS C-interop page were not read. §8: no page read gives the cost of a call into Android's
JavaScriptEngine or of JavaScriptCore's interpreter, nor whether iOS's shipped JavaScriptCore keeps WebAssembly; the
Objective-C module loader and Cronet's experimental engine were not read. O31, O34 and O35 were not re-read at the correction (GitHub's
pages refused).

§9: WebKit's headers at `d34fe31ff` (trunk, 2026-12-23; not what a phone ships, but each API's availability mark
names the iOS that has it), Apple's and the engines' pages (O103–O120); read, not run. Not read: Japan's browser-engine terms, NativeScript's and Lynx's byte types, UniFFI's lowering,
JNA's per-call cost, WebKit's media loader on a custom scheme, `file://` fetches in a `WKWebView`.

## Sources (fetched 2026-12-23 UTC)

* O1, O3 https://developer.android.com/reference/androidx/webkit/Profile
* O2 https://developer.android.com/reference/android/webkit/WebView
* O4 https://chromium.googlesource.com/chromium/src/+/HEAD/net/base/features.cc
* O5 https://chromium.googlesource.com/chromium/src/+/HEAD/net/base/features.h
* O6 https://chromium.googlesource.com/chromium/src/+/HEAD/android_webview/common/aw_features.cc
* O7 https://chromium.googlesource.com/chromium/src/+/HEAD/net/quic/dedicated_web_transport_http3_client.cc (no "migrat" in it; its header: "Creates a dedicated HTTP/3 connection for a WebTransport session")
* O8 https://developer.android.com/reference/android/webkit/WebViewClient
* O9 https://developer.android.com/reference/android/webkit/WebResourceResponse
* O10, O13 https://developer.android.com/jetpack/androidx/releases/webkit (1.8.0; 1.19.0-alpha03)
* O11 https://developer.android.com/reference/androidx/webkit/WebMessageCompat ("Creates a WebMessage with JavaScript ArrayBuffer payload")
* O12 https://developer.android.com/reference/androidx/webkit/WebViewFeature (`WEB_MESSAGE_ARRAY_BUFFER`)
* O14 https://developer.android.com/reference/androidx/webkit/WebMessageCompat (`TYPE_SHARED_ARRAY_BUFFER`, 1.19.0-alpha04)
* O15 https://developer.android.com/reference/android/net/ConnectivityManager.NetworkCallback
* O16 https://developer.android.com/reference/android/net/Network
* O17 https://developer.android.com/reference/android/net/http/ConnectionMigrationOptions.Builder
* O18 https://developer.android.com/reference/android/net/http/ConnectionMigrationOptions
* O20 https://developer.apple.com/documentation/webkit/wkurlschemetask
* O21 https://developer.apple.com/documentation/webkit/wkscriptmessage/body
* O22 https://developer.apple.com/documentation/safari-release-notes/safari-26_4-release-notes
* O23 https://webkit.org/?p=17862
* O24 https://developer.apple.com/documentation/foundation/urlsessionconfiguration/multipathservicetype-swift.enum/handover
* O25 https://developer.apple.com/documentation/network/nwconnection/betterpathupdatehandler
* O26 https://nitro.margelo.com/docs/types/array-buffers; O26b https://reactnative.dev/architecture/landing-page; O26c https://nitro.margelo.com/docs/minimum-requirements ("Nitro V1's React Native package requires React Native 0.88 or newer with the New Architecture")
* O27 https://reactnative.dev/docs/appendix
* O28 https://jhugman.github.io/uniffi-bindgen-react-native/; O28b https://jhugman.github.io/uniffi-bindgen-react-native/idioms/common-types.html
* O29 https://docs.swmansion.com/react-native-worklets/docs/
* O30 https://tmikov.blogspot.com/2026/02/webassembly-comes-to-hermes_01829874520.html
* O31 https://github.com/cawfree/react-native-webassembly
* O32 https://github.com/wcandillon/react-native-webgpu (README)
* O33 https://github.com/facebook/react-native/blob/main/packages/react-native/Libraries/WebSocket/WebSocket.js (`type BinaryType = 'blob' | 'arraybuffer';`)
* O34 https://github.com/react-native-community/discussions-and-proposals/issues/764 (WebTransport, an open question)
* O35 https://github.com/facebook/react-native/issues/27741 (fetch without streams, open)
* O36 https://docs.flutter.dev/platform-integration/android/c-interop
* O37 https://cjycode.com/flutter_rust_bridge/
* O38 https://docs.flutter.dev/ui/design/graphics/fragment-shaders
* O39 https://api.flutter.dev/flutter/widgets/Texture-class.html
* O40 https://kotlinlang.org/docs/multiplatform/supported-platforms.html
* O42 https://developer.android.com/develop/ui/views/graphics/agsl/agsl-vs-glsl
* O43 https://learn.microsoft.com/en-us/dotnet/maui/supported-platforms
* O44 https://dotnet.microsoft.com/en-us/platform/support/policy/maui
* O45 https://learn.microsoft.com/en-us/dotnet/maui/user-interface/graphics/
* O46 https://learn.microsoft.com/en-us/dotnet/communitytoolkit/maui/native-library-interop
* O47 https://slint.dev/blog/slint-1.12-released
* O48 https://dioxuslabs.com/learn/0.7/guides/platforms/mobile/
* O49 https://github.com/emilk/egui (README)
* O50 https://github.com/gfx-rs/wgpu (README)
* O51 https://chromium.googlesource.com/chromium/src/+/HEAD/third_party/blink/renderer/modules/webtransport/web_transport.idl (`Exposed=(Window,Worker), SecureContext`; `RuntimeEnabled` only on members)
* O52 https://github.com/WebKit/WebKit/blob/main/Source/WTF/Scripts/Preferences/UnifiedWebPreferences.yaml (`WebTransportEnabled`); O52b https://github.com/WebKit/WebKit/blob/main/Source/WebKit/Shared/WebPreferencesDefaultValues.cpp (`defaultWebTransportEnabled`); O52c https://github.com/WebKit/WebKit/blob/main/Source/WTF/wtf/PlatformHave.h (`HAVE_WEBTRANSPORT`, `HAVE_WEBTRANSPORT_WITHOUT_SOFT_LINKING`); read through `raw.githubusercontent.com`
* O53 https://docs.slint.dev/latest/docs/slint/guide/platforms/mobile/ios.md
* O54 https://docs.rs/winit/latest/winit/platform/android/index.html, https://docs.rs/winit/latest/winit/platform/ios/index.html (winit 0.30.13)
* O55 https://docs.rs/quinn/latest/quinn/struct.Endpoint.html (quinn 0.11.12, `rebind_abstract`: "Allows the endpoint's address to be updated live, affecting all active connections")
* O56 https://docs.expo.dev/versions/latest/sdk/expo/ (expo/fetch)
* O57 https://github.com/facebook/hermes/blob/main/doc/Features.md (through `raw.githubusercontent.com`)
* O58 https://github.com/facebook/hermes/blob/main/API/jsi/jsi/jsi.h (`ArrayBuffer(IRuntime& runtime, std::shared_ptr<MutableBuffer> buffer)`; through `raw.githubusercontent.com`)
* O59 https://docs.swmansion.com/react-native-worklets/docs/bundleModeFeatures/networking
* O60 https://chromium.googlesource.com/chromium/src/+/HEAD/components/embedder_support/android/util/android_stream_reader_url_loader.cc (`SendBody`: "Send the response if possible now"; `DidRead`, `ReadMore`)
* O61 https://chromium.googlesource.com/chromium/src/+/HEAD/android_webview/browser/aw_field_trials.cc, `android_webview/lib/aw_main_delegate.cc`, `android_webview/browser/aw_browser_context.cc` (no `MigrateSessions`, no `migrate_sessions`)
* O62 https://github.com/makepad/makepad (README: `cargo makepad apple ios install-toolchain`, `cargo makepad android --abi=all install-toolchain`)
* O63 https://registry.npmjs.org/ (`react-native` latest 0.89.1; `react-native-nitro-modules` latest 0.37.2, peer `react-native: *`, `1.0.0` only as nightly; `react-native-worklets` latest 0.14.3, `next` 0.15.0; `react-native-webgpu` 0.30.0, peers `react-native >=0.81.0`, `react-native-worklets >=0.7.2`)
* O64 https://developer.apple.com/app-store/review/guidelines/ ("Last Updated: October 16, 2026"; 2.5.2, 4.2, 4.7.2 as `app-shell-options.md` §6 quotes them)
* O65 https://raw.githubusercontent.com/WebKit/WebKit/main/Source/WebKit/NetworkProcess/webtransport/cocoa/NetworkTransportSessionCocoa.mm (`nw_group_descriptor_create_multiplex`, `nw_connection_group_create`, `nw_quic_set_max_datagram_frame_size`, the `waiting` and `failed` cases), with `NetworkTransportStreamCocoa.mm` beside it (no `path`, `viab`, `better`, `migrat`, `multipath` handling)
* O66 https://raw.githubusercontent.com/WebKit/WebKit/main/Source/WebKit/NetworkProcess/cocoa/NetworkSessionCocoa.mm ("networkLoadMetrics.multipath = m.get().multipath;"; `NetworkDataTaskCocoa.mm` holds no `multipath`)
* O67 https://raw.githubusercontent.com/WebKit/WebKit/main/Source/WebKit/NetworkProcess/NetworkProcess.cpp (`prepareToSuspend`: `platformFlushCookies`, `storageManager().suspend`)
* O68 https://developer.apple.com/documentation/network/nwprotocolquic and its `options` page (iOS 15.0; no migration option); NWConnection, NWConnectionGroup (iOS 14.0; no viability or better-path handler, those pages 404), NWMultiplexGroup (iOS 15.0)
* O69 https://developer.apple.com/videos/play/wwdc2021/10094/ (transcript); O69b https://developer.apple.com/videos/play/wwdc2021/10239/ ("Multipath TCP allows a single TCP connection to continue as the device switches from one network to another.")
* O70 https://developer.apple.com/videos/play/wwdc2018/715/ (transcript: viability, "don't necessarily tear down your connection"; Multipath TCP "will automatically migrate between networks as they come and go")
* O72 https://developer.apple.com/documentation/network/nwpathmonitor (iOS 12.0)
* O73 https://docs.rs/quinn/latest/quinn/struct.ServerConfig.html (`migration`: "Enabled by default.")
* O74 https://developer.apple.com/documentation/foundation/urlsessionconfiguration/multipathservicetype-swift.property (iOS 11.0, "Multipath TCP requires server support.") and its `interactive` case; https://developer.apple.com/documentation/bundleresources/entitlements/com.apple.developer.networking.multipath
* O75 https://developer.apple.com/documentation/network/nwparameters/multipathservicetype-swift.property (iOS 12.0) and its `handover` and `interactive` cases
* O76 https://developer.apple.com/documentation/foundation/improving-network-reliability-using-multipath-tcp
* O77 https://developer.apple.com/documentation/uikit/extending-your-app-s-background-execution-time
* O78 https://developer.apple.com/library/archive/technotes/tn2277/_index.html ("This document is no longer being updated."); O78b https://developer.apple.com/documentation/foundation/downloading-files-in-the-background
* O80 https://developer.android.com/training/monitoring-device-state/doze-standby
* O81 https://developer.apple.com/videos/play/wwdc2022/10078/ ("Reduce networking delays for a more responsive app"; code caption 6:29 and transcript; fetched 2026-12-23 by the fix)
* O82 https://learn.microsoft.com/en-us/previous-versions/xamarin/ios/platform/native-interop ("Referencing Native Libraries in Xamarin.iOS", §Static Libraries; fetched 2026-12-23 by the fix)
* O83 https://docs.flutter.dev/reference/supported-platforms ("As of Flutter 3.50"; Android "24 to 37", iOS "15 to 27"; fetched 2026-12-23 by the fix)
* O84 https://developer.apple.com/documentation/webkit/wkusercontentcontroller/addbuffer(_:name:to:) (through its documentation JSON: iOS 27.0, not beta; "Adds a data buffer that will be available to JavaScript through the `window.webkit.buffers` object"; "The buffer will only be visible to JavaScript executing in that content world.")
* O85 WebKit `c6cb3010c`, `Source/WebKit/UIProcess/API/Cocoa/WKUserContentController.{h,mm,swift}`, `Source/WebCore/platform/SharedBuffer.{h,cpp}`, `Source/WebCore/platform/SharedMemory.cpp`, `Source/WebCore/platform/cocoa/SharedBufferCocoa.mm`, `Source/WTF/wtf/Vector.h` (`ios(27.0)`; `_addBuffer`: `SharedMemory::wrapMapWithZeroedEdges` for a read-only region, else `SharedMemory::copyBuffer`; the Swift form: "WebKit is going to immediately make a copy of the passed-in bytes into a safely managed object.")
* O86 WebKit `c6cb3010c`, `Source/WebCore/page/WebKitBuffer.idl` (`DOMString asUTF16String(); DOMString asLatin1String();`), `WebKitBufferNamespace.cpp` ("Prevent JS from iterating available matchers."), `WebKitNamespace.idl` (`Exposed=Window`), `LocalDOMWindow.cpp` (`shouldHaveWebKitNamespaceForWorld`: a world's buffers give it `window.webkit`)
* O87 WebKit `c6cb3010c`, `Source/WebKit/WebProcess/UserContent/SharedMemoryJSBuffer.cpp` (`ExternalStringImpl::create(spanReinterpretCast<const Latin1Character>(m_sharedMemory->span()), [protectedMemory = Ref { m_sharedMemory }] ...)`; `RangeError` for an odd length as UTF-16), `WebUserContentController.cpp` (`addJSBuffer`, `removeJSBuffer`, `buffer`), `UIProcess/UserContent/WebUserContentControllerProxy.cpp` (`AddJSBuffer` sent to every web process)
* O88 WebKit `c6cb3010c`, `Source/WebKit/Shared/JavaScriptEvaluationResult.serialization.in` (a result's values: empty, `bool`, `double`, `String`, `Seconds`, arrays, maps, handles, nodes: no bytes)
* O89 https://developer.apple.com/documentation/webkit/wkwebview/callasyncjavascript(_:arguments:in:in:completionhandler:) (iOS 14.0; "Supported value types are" NSNumber, NSString, NSDate, NSArray, NSDictionary, or NSNull, by link)
* O90 https://developer.apple.com/documentation/javascriptcore/jscontext and `.../jsvirtualmachine` (iOS 7.0); WebKit `c6cb3010c` `Source/JavaScriptCore/API/JSVirtualMachine.h` ("Thread safety is supported by locking the virtual machine, with concurrent JavaScript execution supported by allocating separate instances of JSVirtualMachine."; "By default, a virtual machine will use the run loop of the thread it was initialized on.")
* O91 WebKit `c6cb3010c`, `Source/JavaScriptCore/API/JSTypedArray.h` (`JSObjectMakeArrayBufferWithBytesNoCopy`, `ios(10.0)`: "A JSObjectRef Array Buffer whose backing store is the same as the one pointed to by bytes")
* O92 WebKit `c6cb3010c`, `Source/JavaScriptCore/jit/ExecutableAllocator.cpp` (under `HAVE(IOS_JIT_RESTRICTIONS)`: `processHasEntitlement("dynamic-codesigning"_s) || processHasEntitlement("com.apple.developer.cs.allow-jit"_s)`), `runtime/Options.cpp` (`if (!Options::useJIT()) disableAllWasmJITOptions();`, which leaves `useWasm` and `useWasmIPInt`)
* O93 WebKit `c6cb3010c`, `Source/JavaScriptCore/API/JSAPIGlobalObject.cpp` (the C API's global object; module loader entries `nullptr`), `runtime/JSGlobalObject.cpp` 433 (`ConsoleObject::create`)
* O94 https://developer.android.com/develop/ui/views/layout/webapps/jsengine ("evaluate JavaScript code without creating a WebView instance"; "The sandbox is supported on API 26 and above if the WebView implementation supports it."; "The response is always returned as a String")
* O95 https://developer.android.com/reference/androidx/javascriptengine/JavaScriptSandbox, `.../JavaScriptIsolate`, `.../Message` ("JavaScriptSandbox represents a connection to an isolated process."; `provideNamedData`: "This is a one-time transfer and the calls should be paired."; `createMessageChannel`, added in 1.1.0: "Messages delivered before JavaScript has set an onmessage handler will be silently dropped."; `Message`: "To send binary data, use createArrayBufferMessage."; `JS_FEATURE_WASM_COMPILATION`: "the JS API WebAssembly.compile(ArrayBuffer) can be used")
* O96 https://developer.android.com/jetpack/androidx/releases/javascriptengine (1.1.1, September 23, 2026; 1.2.0-alpha01, November 18, 2026)
* O97 https://chromium.googlesource.com/chromium/src/+/HEAD/android_webview/js_sandbox/service/js_sandbox_isolate.cc (`v8::Context::New`, then `context->Global()->Set(context, gin::StringToV8(isolate, "android"), ...)`; the template's two functions)
* O98 https://developer.android.com/ndk/reference/group/networking (`android_setsocknetwork`, `android_getaddrinfofornetwork`, `android_setprocnetwork`; "The Java signed long value can be safely cast to a net_handle_t")
* O99 https://developer.android.com/reference/android/net/http/HttpEngine and `.../BidirectionalStream` ("Added in API level 34 Also in S Extensions 7"; "Class for bidirectional sending and receiving of data over HTTP/2 or QUIC connections."; `bindToNetwork`)
* O100 https://developer.android.com/develop/connectivity/cronet/reference/org/chromium/net/CronetEngine
* O101 https://developer.apple.com/documentation/network/nw_path_monitor_create() (iOS 12.0) and `.../nw_quic_create_options()` (iOS 15.0), through their documentation JSON
* O102 https://github.com/facebook/hermes README at `30a3e65a4` ("Hermes is a JavaScript engine optimized for fast start-up of React Native apps."); "It features ahead-of-time static optimization and compact bytecode.")
* O103 WebKit `d34fe31ff` (main, 2026-12-23), `Source/WebKit/UIProcess/API/Cocoa/`: `WKUserContentController.h` (`addScriptMessageHandlerWithReply:contentWorld:name:` `ios(14.0)`; `addBuffer:name:contentWorld:` `ios(27.0)`), `WKJSHandle.h` (`ios(27.0)`; "A WKJSHandle object contains a reference to a JavaScript object."; "The `WKJSHandle` can also be used as an argument to future JavaScript run via `[WKWebView callAsyncJavaScript:...]`"), `WKUserScript.h` (`WKUserScriptInjectionTimeAtDocumentStart`, `…AtDocumentEnd`), `WKWebView.h` (`loadData:…` `ios(9.0)`, `loadSimulatedRequest:response:responseData:` `ios(15.0)`, `takeSnapshotWithConfiguration:` `ios(11.0)`, `createPDFWithConfiguration:` `ios(14.0)`, `underPageBackgroundColor` `ios(15.0)`), `WKWebsiteDataStore.h` (`proxyConfigurations`, `NSArray<nw_proxy_config_t>`, `ios(17.0)`), `WKDownload.h` (`ios(14.5)`), `WKUIDelegate.h` and `WKOpenPanelParameters.h` (`runOpenPanelWithParameters:` `ios(18.4)`), `WKWebExtensionMessagePort.h` (`ios(18.4)`; "The message must be JSON-serializable according to ``NSJSONSerialization``."), `WKWebExtensionControllerDelegate.h` (`sendMessage:toApplicationWithIdentifier:`)
* O104 WebKit `d34fe31ff`, `Source/WebKit/UIProcess/API/Swift/URLSchemeHandler.swift` (`@available(anyAppleOSAndDownlevels 26.0, *)`; `public enum URLSchemeTaskResult` with `case response(URLResponse)` and `case data(Data)`; `func reply(for request: URLRequest) -> TaskSequence`)
* O105 WebKit `d34fe31ff`, `Source/WebKit/UIProcess/WebURLSchemeTask.cpp` 249 (`m_request.nsURLRequest(WebCore::HTTPBodyUpdatePolicy::UpdateHTTPBody)`), `API/Cocoa/WKURLSchemeTask.mm` 105
* O106 WebKit `d34fe31ff`, `Source/WebKit/Shared/JavaScriptEvaluationResult.serialization.in` 32 (`Variant<…EmptyType, bool, double, String, Seconds, Vector<WebKit::JSObjectID>, HashMap<…>, UniqueRef<WebKit::JSHandleInfo>, UniqueRef<WebCore::SerializedNode>>`)
* O107 https://developer.apple.com/support/alternative-browser-engines/ ("Using alternative browser engines in the European Union")
* O108 https://developer.apple.com/app-store/review/guidelines/ ("Last Updated: October 16, 2026"; 2.5.6)
* O109 https://developer.apple.com/documentation/technotes/tn3179-understanding-local-network-privacy (through its documentation JSON)
* O110 https://webkit.org/blog/10855/async-clipboard-api/
* O111 https://webkit.org/blog/10882/app-bound-domains/ ("content supplied by the app through local files, data URLs, and HTML strings are always treated as app bound domains"; no service worker named)
* O112 https://mozilla.github.io/uniffi-rs/latest/kotlin/configuration.html
* O113 https://developer.android.com/training/articles/perf-jni
* O114 https://docs.nativescript.org/guide/marshalling.md
* O115 https://lynxjs.org/llms.txt
* O116 https://bellard.org/quickjs/
* O117 https://docs.wasmtime.dev/stability-tiers.html ("Target aarch64-apple-ios" under Tier 3; "This is how Wasmtime's interpreter works and this is intended to work on all platforms.")
* O118 https://github.com/wasm3/wasm3 README (raw)
* O119 https://developer.apple.com/documentation/browserenginekit (through its documentation JSON: "Create a browser that renders content using an alternative browser engine.")
* O120 https://developer.android.com/reference/android/webkit/WebView (`addJavascriptInterface`)
* O121 https://developer.apple.com/documentation/network/proxyconfiguration (through its documentation JSON; iOS 17)
* O122 https://developer.apple.com/documentation/networkextension/nepackettunnelprovider (through its documentation JSON; iOS 9)
* O123 https://github.com/nodejs-mobile/nodejs-mobile README and `doc_mobile/FAQ.md` 48 (raw)
* O124 https://developer.apple.com/documentation/avfoundation/avsamplebufferdisplaylayer (through its documentation JSON; iOS 8)
* O125 https://developer.android.com/reference/androidx/browser/customtabs/CustomTabsSession
* O126 WebKit `d34fe31ff`, `Tools/TestWebKitAPI/Tests/WebKit/WKWebView/`: `WKURLSchemeHandler-1.mm` (749, 794–795, `SyncXHR` 626–648, `Threads` 851–855), `JSBuffer.mm` (45–62, 105–115), `WebTransport.mm` (54–65, 485–489, 645–689)
* O127 WebKit `d34fe31ff`: `Source/WebKit/UIProcess/API/ios/WKWebViewIOS.mm` (704–705, 2180–2183), `Source/WebCore/loader/WorkerThreadableLoader.cpp` (189, 273–276), `Source/WebKit/WebProcess/Network/WebLoaderStrategy.cpp` 335, `Source/JavaScriptCore/API/JSContextPrivate.h` 87
* O128 https://developer.apple.com/documentation/webkit/wkwebview/underpagebackgroundcolor and https://developer.apple.com/documentation/uikit/uiview/hittest(_:with:) (through their documentation JSON)
* O129 WebKit `d34fe31ff`, `Source/WebKit/UIProcess/API/Cocoa/WKNavigationDelegate.h` 164–167 (`webViewWebContentProcessDidTerminate:`), `WKURLSchemeHandler.h` 49–57
* O130 https://developer.apple.com/app-store/review/guidelines/ ("Last Updated: October 16, 2026"; 1.4.1, 2.5.1, 2.5.4, 2.5.5, 5.4)
* O131 https://developer.apple.com/documentation/safariservices/messaging-between-the-app-and-javascript-in-a-safari-web-extension (through its documentation JSON)
* O132 https://developer.android.com/reference/android/webkit/WebSettings (`setAllowContentAccess`)
* O133 WebKit `d34fe31ff`, read by the advocates and re-read here: `Source/WebCore/page/WebKitNamespace.idl` 31; `Source/WebKit/UIProcess/API/Cocoa/WKUserContentController.h` 146–152, `.mm` 255–262; `Source/WebKit/UIProcess/UserContent/WebUserContentControllerProxy.cpp` 174–178; `Source/WebKit/WebProcess/UserContent/WebUserContentController.cpp` 112–113; `Source/WebCore/Modules/webtransport/WebTransport.idl` 28–30, `WorkerWebTransportSession.cpp` 68–69; `Source/WebKit/NetworkProcess/webtransport/cocoa/NetworkTransportStreamCocoa.mm` 304–306; `Source/WTF/Scripts/Preferences/UnifiedWebPreferences.yaml` 8279–8291; `Source/JavaScriptCore/API/JSTypedArray.h` 148, 151, 162, `JSVirtualMachine.h` 39–42; `Source/WebCore/Modules/fetch/FetchResponse.cpp` 440–452; `Source/WebKit/UIProcess/WebPageProxy.cpp` 2323, 18039, 18176; `Source/WebKit/UIProcess/ios/WebPageProxyIOS.mm` 603; `Tools/TestWebKitAPI/Tests/WebKit/WKWebView/WKURLSchemeHandler-1.mm` 780; `SharedBuffer.cpp` 140 (the advocate's, not re-read). The search for shared memory: the 230 `.h` and `.swift` files of `Source/WebKit/UIProcess/API/Cocoa` and `API/Swift` (names from WebKit's tip, each fetched at `d34fe31ff`) for `SharedArrayBuffer`, "shared memory", `SharedBuffer`: none
* O134 https://developer.apple.com/documentation/metal/preparing-your-metal-app-to-run-in-the-background, https://developer.apple.com/documentation/quartzcore/cametallayer/presentswithtransaction, https://developer.apple.com/documentation/uikit/uiview/hittest(_:with:) (through their documentation JSON); wgpu 30.0.1 `wgpu/src/api/queue.rs` 157–191, 251–252 (the advocate's, not re-read); UIKit's main-thread rule (the advocate's, not re-read)

## For the owner, in plain words

There are two ways to put the viewer in a phone app. The first keeps the web page exactly as it is, inside the
phone's own web view. The simplest form adds nothing at all: the page dials the server over its own WebTransport and,
on a network change, dials again as it does in the browser today. The web views' source suggests both Android's and
Apple's have WebTransport, but nobody has run it there yet. The other forms change only how the frames reach the page:
a small network part in the app over the phone's internal loopback, or, with no socket, the app answering the page's
requests itself, binary messages (Android), or memory both share (Android, still alpha). On Android the web view's
own network code may carry an HTTP/3 connection across a Wi-Fi to mobile switch by itself; its source leans that way,
and only a test can tell. On iPhone nothing like it was found. The second way drops the web view and writes the
screens again. React Native is the one framework where much of our JavaScript runs on (about 660 lines untouched and
1 400 more with small replacements under them), with our Rust doing the network, the decoding and the drawing.
Flutter, Compose, .NET MAUI and an all-Rust app keep only the Rust; the all-Rust one already exists for the desktop
and keeps the most. Nothing is ruled out. The 1.6–2.7 s wait we measured on one phone was a lab page at its worst,
not today's viewer, whose wait on a switch has not been measured. The trials that tell most: today's page unchanged
in the web view, the page with each socket-free link, React Native over our Rust, and, cheapest of all, today's
browser viewer holding frames ahead so that a switch passes unseen.

**After the trials (2026-12-23).** Every way we built ran the viewer correctly on Android's emulator and the iPhone
simulator; none of that says how fast it would be on a phone, and nothing was tried on a phone. On Android every way
switched under test came through Wi-Fi lost and back (the local socket was not switched), and the web view's own HTTP/3 even kept its connection by itself. On iPhone, Apple's and
WebKit's own pages and code show that the web view keeps no QUIC connection across a switch: it leaves it to the page to dial again;
Apple's own QUIC documents a move the app turns on with one setting (not tried here); Multipath TCP moves a connection
if our server supports it; and our own Rust QUIC can move if the app tells it the network changed. And an iPhone app sent to
the background may lose every connection, so every way dials again after a long absence. The local socket inside the
phone is no faster than the app answering the page itself or a message port, and on iPhone it breaks at every return
from the background, so it has no head start. Today's page on its own WebTransport inside the app is still being
tried. Nothing is ranked beyond that; which ways go on is the team's and the owner's choice.

**Added the same day (§8).** From iOS 27, an iPhone app can hand its page raw bytes for the first time, but only one
way, and the page can read them only as text it must turn back into bytes on its main thread, one byte at a time; iOS
26 still has no such way, so the app answering the page's requests stays the iPhone's way for both versions. And our
planning JavaScript can run inside a native app with no web view, on the engine each phone already carries: on iPhone
in the app itself, on Android in a separate process the app can only send messages to. Neither engine gives the
timers and the rest React Native gave our code, so we would write those; the screens are written natively per
platform. Nothing here was built or run; the trial that would tell most is our planner on each engine in the
emulator and simulator, behaviour only.

**The complete list (§9).** Going through everything Apple's web view offers, there are four ways to get frames from
the app to the page, or past it, with no network connection inside the phone at all. The app can answer the page's
requests itself (this already works on the simulator, and the page's request can carry its ask, which we had not
used); from iOS 27 the app can drop frames into a named buffer the page reads; the app can paint the pictures itself
beneath a see-through page that keeps only the buttons and the scroll; or our planning code can run in Apple's
JavaScript engine with no page at all. Everything else either needs the reader to tap (the clipboard, picking a file),
loses the exact pixels (images, video), reloads the page each time, or is only for browsers (the EU's terms read, Japan's not). Two
trials are queued for the two not yet tried: the named buffer, and the app painting under the page.

**Completed after review (§9).** Every way now says how many times a frame is copied, which threads carry it, whether
a background worker can use it, what memory limit applies, what happens when the reader leaves the app and comes back,
and which App Store rule bears on it; where nobody has published the answer, the row says so and names the smallest
simulator test that would tell. Three things learned matter: the app's own answers to the page's requests have no
brake, so the page must ask frame by frame rather than take one endless stream; the iOS 27 buffer cannot reach a
background worker, and old buffers come back after a page crash unless the app removes each one; and the page's own
WebTransport may not be switched on in an app's web view at all, which a one-line simulator check settles. New on the
list: the page's own WebSocket to our server, and a Safari extension that lets the viewer, still in Safari, ask our
installed app for things with no connection (the app cannot push to it). Apple's private interfaces are out by its rule
2.5.1, and iOS offers no memory shared between app and page. Each finalist now had its own advocate; none was dropped,
and the two queued trials stand.
