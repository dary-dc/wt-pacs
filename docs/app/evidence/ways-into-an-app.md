# Which ways keep the reader's viewer going across a network change in a phone app, and what does each take of ours?

*2026-12-23, by one session that wrote none of the studies it reads. **A survey: nothing was built or run.** The
question (the owner, 2026-12-23): a new goal, not the October one of a faster native client
([`../../native/README.md`](../../native/README.md)), started from zero: the options read first from the platforms' own
pages, then the earlier studies read against this goal (§2.2), our client counted by module (§3), the options in two
families kept apart (§4), one frame for each (§5). Eliminated only on a sourced hard constraint (`CLAUDE.md`
§Measurement). The subproject's front page: [`../README.md`](../README.md). Corrected in place the same day after a
blind review (§7 lists each change).*

**Labels.** **source**: quoted verbatim from a page fetched 2026-12-23 (§Sources, O1–O64), each quote matched against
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
* **The one way with no native part at all is Android's web view fetching over HTTP/3**, and its source contradicts
  itself: Chromium enables moving QUIC sessions on a network change by default on Android (O4), a header says that
  default is set "on Android but not on WebView" (O5), and WebView passes Android's network signals to its stack by
  default (O6), and WebView's own start-up and field-trial code holds no override of that default (read, O61). Whether
  a page's `fetch` in WebView moves is **re-opened**, leaning to "moves" (theory), not settled; an emulator shows it
  (§6).
  A WebTransport session would not move in either case: Chromium's dedicated WebTransport client has no migration
  code (derived, O7). On Apple's side no such way was found: no statement that WKWebView's networking survives a change
  (**not found**, O20–O25).
* **The way with the least new code is the shipped client unchanged in the web view, over its own WebTransport,
  re-dialling on a change as it does in the browser** (§4.1 f): Blink exposes `WebTransport` to a secure context with
  no flag on the interface (O51), and WebKit's trunk turns it on by default for iOS (O52). Both are theory for the
  web views that ship; neither has been run. On Android a Trusted Web Activity keeps that page in Chrome itself.
* **Without a socket inside the phone, the page reaches native code three ways, each sourced:** on iOS a scheme
  handler that streams a response "incrementally" (O20); on Android binary `ArrayBuffer` messages from WebView 116
  (O10, O11) and, in alpha, memory shared between app and page (O13, O14). iOS messages carry no binary type (O21).
* **Without a web view, sourced constraints fix where the work goes, and eliminate nothing:** React Native has no
  production WebAssembly (O30, O31), so the decoders are native, as they already are in `client/native`; Flutter's
  shaders take no unsigned integers (O38), Android's AGSL is GLSL ES 1.0 (O42), .NET MAUI's canvas is 2D (O45), so in
  each the 12-bit paint is our wgpu painter on a native surface (derived). React Native is the one where our JavaScript
  runs on, after Metro's transpile: 661 lines of planning as they are and 1 424 lines of downloading and view logic
  over stand-ins (§3). The downloader carries every frame's bytes, so in it frames pass through JavaScript, as handles
  over the Rust's memory (§6 trial 2, theory). Full Rust keeps the most of ours that is Rust: `client/native` already
  holds the session, the view's downloader, the cache, the paint thread and a desktop winit window (§4.2 e).
* **Ranked only where a source decides:** on iOS, of the no-socket links, the scheme handler before messages (O20,
  O21); of the bindings to Rust in React Native, the generated one says of itself "should not yet be used in
  production" (O28), Nitro states no maturity (O26). Nothing else is ranked: no option has been run for this goal.
* **The trials** (§6): the page kept with the shipped client on its own WebTransport, each no-socket link and
  Android's HTTP/3 `fetch`; React Native with our downloader on Hermes and the Rust under it; a third worth its cost:
  the shipped browser viewer with frames held ahead across an emulated change, the way back that needs no app; and
  one trial each for Flutter, Compose, .NET MAUI and full Rust, named in §5 even where none is planned.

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
  NSString, NSDate, NSArray, NSDictionary and NSNull (O21, the six named by link): no binary type. WebTransport:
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
| Android `ArrayBuffer` messages; iOS native to page in binary **not found** | `app-shell-options.md` §3 | **holds**; O10, O21 confirm both |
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
  [`local-link-cost.md`](../../native/evidence/local-link-cost.md) §2.1 read it, with **a held tail**: `Read` loops
  `while (remaining_length > 0)` until 64 KiB or the stream's end, so a frame's last bytes wait (derived there). One
  new carrier behind `TransportSession` (`docs/CLIENTS.md` §The seam), asks as requests.
* **(c) Messages**: Android, `ArrayBuffer` both ways (O10, O11, O12), WebView 116 and up; iOS, no binary in a body
  (O21), so base64 or (b). One new carrier.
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
  Expo's DOM components are the page kept (§4.1), not this.
* **(b) Flutter** by `dart:ffi` (O36) and flutter_rust_bridge (O37); shaders: "Unsigned integers and booleans aren't
  supported" (O38), so our painter renders into a `Texture` (O39, *AF* §4). The planning logic is rewritten in Dart or
  moved into Rust.
* **(c) Compose** on Android, Compose Multiplatform on iOS ("Stable", O40); Kotlin; AGSL "fixes its GLSL feature set
  at GLSL ES 1.0" (O42), which has no integer textures (theory, from GLSL ES 1.0), so our painter on a `SurfaceView` or
  the `UIKitView`'s layer. The planning logic in Kotlin or Rust.
* **(d) .NET MAUI**: "iOS 15.0 or higher", Android 7.0 (O43); a major version supported "a minimum of 6 months after a
  successor" (O44); its canvas "on which 2D graphics can be drawn" (O45); native code through "a pattern for accessing
  native SDKs" (O46); C# interop with a Rust library on iOS: **not found** on Microsoft's pages read. C#.
* **(e) Full Rust**: `client/native` as §3 counts it, the plan included (`view.rs`), so no binding and no second
  language; its window through winit, which has `android` and `ios` modules (O54), its winit build today desktop only
  (§3). A Rust interface on it: Slint, cross-compiled to iOS through its winit backend (O53); Dioxus, "rendered with
  either the platform's WebView or experimentally with WGPU" (O48); egui through our own wgpu and winit, which O49's
  eframe, naming no iOS, does not rule out (theory); Makepad, iOS and Android targets (O62); wgpu's Metal and Vulkan
  "First Class Support" (O50).

## 5. One frame for each

Kept and new in lines, derived from §3; copies of a frame and threads, theory; none run for this goal.

| | 4.1 a loopback | 4.1 b scheme | 4.1 c messages | 4.1 d shared memory | 4.1 e WebView HTTP/3 | 4.1 f its own WebTransport | 4.2 a React Native | 4.2 b Flutter | 4.2 c Compose | 4.2 d MAUI | 4.2 e full Rust |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| how it works | page ↔ loopback ↔ native QUIC part | page ← app's streamed response ← native QUIC part | page ↔ app's `ArrayBuffer` messages ↔ native part | native decode into memory the page maps | the page's own HTTP/3 requests | the shipped page in the web view, or on Android a TWA, dialling the server itself | React screens, our planner and downloader, Rust session, decoders, painter | Dart screens, Rust by FFI | Kotlin screens, Rust by bindings | C# screens, native wrappers | Rust everything: `client/native` grown |
| ours kept | all: ~6 000 lines of JS and TS, telemetry apart | all, plus a carrier | all, plus a carrier | all, plus a carrier | all, plus a carrier | all, nothing added | 661 JS lines as they are, 1 424 over stand-ins; the Rust | the Rust | the Rust | the Rust, if C# reaches it | the Rust and its plan: 2 348 lines of `client/native` |
| new, a platform | relay, start-up, scheme page (iOS); ×2 | a scheme handler; Android's held tail | a message bridge; iOS: base64 | the bridge, native decoders; Android only | a frame door on HTTP/3 (server); no app code but the shell | the shell; isolation (O3) on Android; on iOS the guard's answer | stand-ins, a binding, a painter view ×2, every screen | every screen, the plan, a texture ×2 | the same, Kotlin | the same, C#, a painter ×2 | every screen in a Rust toolkit; winit's mobile start-up ×2 |
| on a change, Android | the part moves or re-dials on `NetworkCallback` (O15) | the same | the same | the same | the stack may move it (O4 against O5, O61) | the page re-dials, as in the browser | the Rust session moves (`rebind_abstract`, O55) or re-dials on `NetworkCallback`: both seen on Linux namespaces, quinn 0.11.19 (*measured*, `migration-arms-emulated.md`), not on an emulator or a phone | the same | the same | the same | the same |
| on a change, Apple | the part re-dials on a better path (O25) or, if it is quinn, moves (O55; theory: quinn untested on iOS, `migrating-client.md`); a TCP leg may ride Multipath TCP handover (O24) | the same | the same | — | none found | the page re-dials, as in Safari (theory) | as 4.1 a's part: theory, quinn untested on iOS | the same | the same | the same | the same |
| copies of a frame's coded bytes, from the QUIC stack's buffer to the decoder's input | 4–6 on Android, 4–5 on iOS (`local-link-cost.md` §2) | 4–5 on Android, 3–4 on iOS (the same) | 3–4 on Android; iOS's base64, 2.3 copies and two passes (the same) | none past the native part | as the browser's, not counted | as the browser's, not counted | quinn's reassembly 0–1, a JSI `ArrayBuffer` over that memory 0 (O58) | quinn's reassembly 0–1 | the same | the same | the same |
| threads | the page's workers; the part's | the same | the same | the same | the page's | the page's | Hermes's one, Worklets (O29), the Rust's | Dart's, the Rust's | Kotlin's, the Rust's | .NET's, the Rust's | the Rust's |
| a reader sees differ | nothing | nothing | nothing | nothing | nothing | nothing | every screen | every screen | every screen | every screen | every screen |
| stores, updates | the page updates with the app; on iOS App Review's 4.2, 2.5.2 and 4.7.2 bear on it, review judgements, so bundled page code is the safe reading (`app-shell-options.md` §6, O64) | the same | the same | the same | the same | the same; a TWA's page is the server's, as the browser's | native code that updates with the app; no page, so 2.5.2 and 4.7.2 bear on nothing loaded (theory) | the same | the same | the same | the same |
| the way back | the page is the browser's | the same | the same | the same | the same | the same | the browser keeps its page; the planner and downloader are shared | a second client | a second client | a second client | a second client |
| out because | — | — | — | — | — | — | — | — | — | — | — |
| back if | — | — | — | — | — | — | — | — | — | — | — |
| judged for | the goal whole | iOS without a socket | Android without a socket | Android, the decoders native | Android, no native part | the least new code: no link at all | keeping our JS without a web view | one Dart codebase, our painter on a texture | Kotlin on Android, shared to iOS | a C# codebase over our Rust | one language, the plan already in Rust |
| the trial | the viewer in the shell, already pre-registered | §6 trial 1 | §6 trial 1 | §6 trial 1 | §6 trial 1 | §6 trial 1 | §6 trial 2 | §6 trial 4, planned | §6 trial 5, planned | §6 trial 6, not planned | §6 trial 7, not planned |

After the decoder, every column uploads the pixels to the GPU once (theory); the copies row leaves out the QUIC
stack's own receive, the same in every column. Nothing is out, so no "back if" is owed. Maturity in each one's own
words: (d) alpha; Nitro none stated, its V1 a nightly; `uniffi-bindgen-react-native` early development; Worklets 0.15
in its docs, 0.14.3 released; Hermes's WebAssembly a preview; Compose Multiplatform stable; Slint's iOS named without
a preview; Dioxus's WGPU experimental.

## 6. What the trials must show

All behaviour on the Android emulator and the iOS simulator, no time quoted as a phone's (§1: behaviour on an emulator or
simulator, times only on a phone).

1. **The page kept.** The shipped viewer unchanged in the web view over its own WebTransport (4.1 f), against the
   browser's re-dial on the same change; on iOS the scheme carrier (4.1 b) streaming the frames into a `fetch` body; on
   Android the `ArrayBuffer` messages (4.1 c) and, apart, shared memory (4.1 d, alpha); and Android's HTTP/3 `fetch`
   with no native part (4.1 e). Passes as the viewer in the shell does (a series' first frame and fill painted exact, a
   jump, a scroll, a second visit from the cache, the app away and back), plus an emulated network change. **What it
   must show beyond those:** for 4.1 f, whether `WebTransport` exists and the page is isolated in each web view, and
   whether the re-dial on a change matches the browser's; for 4.1 e, whether the server sees the same QUIC connection
   on the new path (a move) or a new handshake (a re-dial), which settles O4 against O5; for 4.1 b on Android, the held
   tail: whether a frame's last bytes wait for the next 64 KiB or the response's end; the lines of each carrier. The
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
   simulator (**not found** on Microsoft's pages, 4.2 d); a series painted follows only if it does.
7. **Full Rust**, not planned: `client/native`'s window through winit on the Android emulator and the iOS simulator,
   a series painted exact, across the emulated change; the interface toolkit is a later choice.

## 7. Corrected after review (2026-12-23)

Each change in place; the review's findings are in the work ledger.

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

## Fixtures and limits

Read, not run: platform, framework and project pages fetched 2026-12-23 (O1–O64), Chromium's source at `HEAD` and
WebKit's at `main` on 2026-12-23 (O4–O7, O51, O52, O60, O61; no tag pinned: a later read may differ, and trunk is not
what a phone ships), this repository at `67bb35c3d`. Measured lines are other
studies' (one phone's switch; one iOS simulator; one Android emulator). No framework built, no binary's size, start-up
or frame time found or measured. Community and personal sources (O26, O28, O29, O30, O31, O32, O35) state no support
beyond their pages. WebView's field trials were read in code only; the variations a server may send them, Cronet's
options and Flutter's iOS C-interop page were not read. O31, O34 and O35 were not re-read at the correction (GitHub's
pages refused).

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
