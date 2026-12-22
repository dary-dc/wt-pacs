# Where can the boundary sit, so the page keeps working while a part is native, without building a bridge?

*2026-12-22, by one session that wrote none of the studies it starts from. **A survey: nothing was built or run.** It
starts from [`candidate-discovery.md`](candidate-discovery.md) (*CD*, the hosts of an app shell, §2.1) and
[`local-link-cost.md`](local-link-cost.md) (*LL*, the three local links' copies and times), with
[`app-shell-options.md`](app-shell-options.md) (*AS*) behind them, and does not redo them: where they settled a point
this page points there. The question (the owner, 2026-12-22): the app's routes are few; how can the page's code keep
working while the transport, or any other module, is native, **without a bridge** — here, glue between JavaScript and
native code written and kept by hand for each platform. Organised by where the boundary sits, not by framework, as the
brief asks. Eliminated only on a sourced hard constraint (`CLAUDE.md` §Measurement).*

**Labels.** **source**: quoted verbatim from a page fetched 2026-12-22 (§Sources, N1–N43 and N26b); **derived**: a step written
out from sources or from this repository's code at `55da266aa`; **theory**: follows, not checked; **not found**: looked
for in the source named and absent; **measured**: a row of another study, cited at its place.

## The answer

* **The client already has its boundaries, and each is a message interface, not a bridge** (derived): the wire
  ([`../../WIRE.md`](../../WIRE.md)), which the server, `ws-session.ts` and the Rust clients all speak; `TransportSession`
  ([`../../CLIENTS.md`](../../CLIENTS.md) §The seam), which three implementations fill today (TypeScript over WebTransport,
  TypeScript over a WebSocket, Rust compiled to WASM, chosen by the transport file's `client`); and the downloader
  worker's `want`/`ack`/`frame` messages ([`../../client/design.md`](../../client/design.md) §What it is). A native part
  that speaks one of these needs nothing new in the page. **At the wire, nothing new at all**: option (a).
* **Eliminated on a sourced constraint:** an engine of our own on iOS (c), outside the EU and Japan and, inside the EU,
  for an app whose primary focus is not browsing (N19–N21; Japan's condition not read); the browser with a helper app on iOS (e), since a
  backgrounded app is suspended (N26); `addJavascriptInterface` as a frame's link, since an `ArrayBuffer` arrives as
  `null` and arrays cannot be returned (N1).
* **Worth a trial, in order:** **(a)** the page unchanged in an app shell over the loopback WebSocket, a cache of coded
  frames free to move behind it later; **(d)** the transport session as one Rust crate, compiled to WASM for the browser
  and natively for the app, bindings generated, not written; **(b)** on Android only, decoded pixels written by a native
  part into memory the page shares (`SharedArrayBuffer`, alpha), the one route to a copy-free native decoder. §8 gives
  the smallest trial of each on an emulator. (c) and (e) survive on Android only, each at a cost the others avoid; (f)
  gives up the page.

## 0. The three boundaries the client already has

| boundary | what crosses | what is native behind it | page code that changes | defined in |
| --- | --- | --- | --- | --- |
| **the wire** | coded frames and FoD messages, as bytes | the transport, and any cache of coded frames that answers an ask (theory) | none: `ws-session.ts` dials any `ws_url` (*LL* §2.1) | `docs/WIRE.md` |
| **`TransportSession`** | `requestFrame(i)`, `fillFrames(…)`, `endStream()`, a `FrameResult` | the same as the wire | one module exporting `TransportSession`, selected by the transport file | `docs/CLIENTS.md` §The seam |
| **the downloader worker** | `want {ordered misses}`, `ack`, `frame {ArrayBuffer, transferred}` | the session, the cache of coded frames, the decoders | the downloader's worker replaced by a carrier of these messages | `docs/client/design.md` §What it is |

**What may move to native later without redoing the boundary (theory).** Behind the wire, a native part may answer an
ask from its own cache of coded frames, and the page cannot tell. Decoders cannot move behind the wire, which carries
coded frames; they move only at the downloader's boundary, where a frame crosses decoded, larger than coded (theory).
So the wire is the boundary for the transport and the
cache; the downloader's is the one for decoders, and only (b)'s shared memory makes that crossing copy-free (§2).

## 1. (a) The page unchanged, a link on the device

*LL* and *AS* settled this one; read there. In short: a loopback WebSocket from an in-process relay (`lab/loopback-relay`
speaks the server's WebSocket mapping) carries the wire to the unchanged page, 4–6 copies and 1.2–6.5 ms a 262 144-byte
frame on Android, 4–5 copies and 0.17–1.5 ms on iOS, against 53–65 ms on the wire, about 3% of one small core at
40 Mbit/s (*LL* §3, theory). The shell: Tauri 2 recommended provisionally (*AS*), whose Rust runs in the app's own process.

| | |
| --- | --- |
| built and kept by | us: the relay and the shell's start-up; the shell by its project; the WebViews by Google and Apple |
| Android / iOS | both; iOS takes the port away in the background, the page re-dials on return (*LL* §4) |
| store rules | the page bundled in the app: "Apps should be self-contained in their bundles … nor may they download, install, or execute code which introduces or changes features or functionality of the app" (N29). A page fetched from the server and given native powers reads on 4.7.2: "Your app may not extend or expose native platform APIs or technologies to the software without prior permission from Apple" (N30); whether 4.7 covers an app's own page is Apple's reading (theory). 4.2: "Your app should include features, content, and UI that elevate it beyond a repackaged website" (N31). Google Play's WebView rule is about other owners' sites: "provide a webview of a website without permission from the website owner" (N32) |
| size | "a minimal Tauri app can be less than 600KB in size" (N35); not stated for a phone: **not found** |
| lost | nothing of the page; the decoders stay in the page |
| to the browser | the same page; the transport file names WebTransport instead of the loopback URL |

## 2. (b) Native functions called from the page's own JavaScript

Two kinds: a WebView's own calls, where the page stays a page, and engines whose native modules share memory with
JavaScript, where the JavaScript is not in a browser.

**In a WebView.** Android's three ways:

* `addJavascriptInterface`: "**Not supported as arrays.** ArrayBuffer and DataView instances evaluate to `null`"; "**Array
  return values are not supported.**"; "**Synchronous**: The JavaScript execution environment blocks until the method in
  your Android code returns" (N1); called "on a private, background thread of this WebView" (N2). **Eliminated as a
  frame's link** (source): a frame can go neither way as binary.
* Web messages with `ArrayBuffer` (`WEB_MESSAGE_ARRAY_BUFFER`, "Added in 1.8.0", N3): "Even with byte arrays, the system
  copies data across the inter-process communication (IPC) boundary"; "The listener callback runs on the application's
  main (UI) thread" (N4). Copies and times: *LL* §2.1, §3.
* **The app's scheme** (`shouldInterceptRequest`, `WebViewAssetLoader`): the page `fetch`es a URL the app answers with a
  stream of bytes; binary, **4–5 copies** and **0.30–2.8 ms** a 262 144-byte frame, 4 KiB a JNI call, a frame's tail held
  until the next 64 KiB or the response's end, a new carrier reading a streamed body (*LL* §2.1, §3, theory).
* **Shared memory** (`androidx.webkit` 1.19.0-alpha04, `WEB_MESSAGE_SHARED_ARRAY_BUFFER`): "writes performed on one side
  are visible on the other side without copying the data or posting another message"; "Web content that is not
  cross-origin isolated cannot use a `SharedArrayBuffer`"; the native side gets "a direct `ByteBuffer` that gives access
  to the shared memory region" (N5). One copy, the producer's write (derived); whether the page is cross-origin isolated
  in the WebView is *AS* §9.4's open check I0.

iOS: page to native, "Allowed types are NSNumber, NSString, NSDate, NSArray, NSDictionary, and NSNull" (N6, also the
reply, N7); native to page, "Supported value types are NSNumber, NSString, NSDate, NSArray, NSDictionary, or NSNull"
(N8). No binary type, so base64 on these messages (*LL* §2.2). Binary goes by **the app's scheme**
(`WKURLSchemeHandler`): the page `fetch`es a URL the app answers with `Data`; **3–4 copies** and **0.17–1.8 ms** a
262 144-byte frame, each delivery on the app's main thread with the caller waiting (`callOnMainRunLoopAndWait`), so a
busy main thread adds its longest task, about a display frame (*LL* §2.2, §3, theory); ranked second on both platforms,
after the loopback WebSocket (*LL* §3's verdict). An API sharing memory with the page: **not found** (WKWebView's
reference searched for "buffer" and "shared memory"). (*Corrected 2026-12-22, after this page's review:* this
paragraph said only "No binary type, so base64", which dropped the scheme.)

**In a JavaScript engine with native modules** (the page's JavaScript runs in the app's engine, not a WebView):

* React Native: "JSI is an interface that allows JavaScript to hold a reference to a C++ object and vice-versa. With a
  memory reference, you can directly invoke methods without serialization costs" (N9); its header wraps native memory
  as an `ArrayBuffer`, "the returned MutableBuffer directly points to \p arrayBuffer's data instead of copying the data
  over" (N10). WebTransport: an open proposal only, "WebTransport support in RN (#764)" (N11).
* Expo modules: "When the JavaScript buffer already uses native memory, the native buffer uses the same memory without
  a copy"; "To return Data without a copy, use ArrayBuffer.wrap(dataWithoutCopy:)" (N12, marked beta).
* NativeScript: "access to all native platform (Android/Objective-C) APIs through JavaScript, without using
  (de)serialization or reflection"; "in NativeScript there is no such concept as object transferring" (N13).

| | in a WebView (Android shared memory) | in an engine with native modules |
| --- | --- | --- |
| built and kept by | us: a `TransportSession` or downloader carrier in the page, a native writer and its ring protocol | us: the client's modules ported off the browser's APIs; the engine by Meta, Expo or the NativeScript project |
| copies a frame | one, the native write (source N5, derived) | zero, a native buffer wrapped (N10, N12) |
| Android / iOS | Android only; iOS: no shared memory; binary by the app's scheme, 3–4 copies; messages base64 (*LL* §2.2) | both |
| what may move later | anything at the downloader's boundary, decoders included (§0) | anything, each module separately |
| size | the WebView is the system's; the carrier's and the native writer's: **not found** | the engines': **not found** |
| store rules | as (a) | as (a); the code bundled (N29) |
| lost | on iOS, the copy-free path; the feature is alpha | **the page** (theory): the client uses `Worker`, WebGL2, OPFS, WebCodecs and WebTransport, browser APIs that a JavaScript engine without a browser does not provide (not read in these engines' docs); the paint, the cache and the workers would be rewritten |
| to the browser | the same page, the carrier not chosen | a second client to keep beside the browser's |

So the engines are not eliminated, but they do not keep the page: they belong with (f), at the cost of a second client.

## 3. (c) An engine we ship, its own WebTransport made to move

* **Android, Chromium.** The WebView cannot be swapped per app: "the WebView implementation on the device can only be
  provided by a predetermined set of package names" (N14), and "Android also checks the signature of WebView providers"
  (N15). Shipping Chromium means our own embedder; Chromium's minimal one: "Content shell Wraps the content module (but not
  the /chrome embedder)" (N16). Chromium's QUIC moves its connections when asked: "active QUIC connections will be
  migrated onto the new network when the platform indicates that the default network is changing" (Cronet, N17); its
  Android test of it loads a page (N18). Whether a WebTransport session moves: **not found** in Chromium's docs.
  **Measured elsewhere** (emulator, behaviour only): the page's WebTransport session in Chromium on the Android emulator
  ended at 10 of 10 switches each way, with Android's `mobile_data_always_on` at 0
  (`docs/transport/evidence/emulator-network-switch.md` on PR 626, as its body reports it).
* **Android, Gecko.** "GeckoView is particularly suited for building mobile browsers, but it can be embedded as a web
  engine component in any kind of app"; "a standalone library that you bundle with your application" (N22). Firefox for
  Android has WebTransport from 114 (MDN's compatibility data, N23). Its QUIC: "The HTTP/3 and QUIC protocol are
  implemented in the neqo library" (N24); migration on a network change: **not found** there.
* **iOS.** "2.5.6 Apps that browse the web must use the appropriate WebKit framework and WebKit JavaScript. You may apply
  for an entitlement to use an alternative web browser engine in your app" (N19). The entitlements are "available to EU
  users on devices running a minimum of iOS 17.4 or iPadOS 18" (N20); the embedded one requires "The primary focus of
  your app while providing in-app browsing must be to provide web browsing functionality" (N21). **Eliminated on iOS**
  (source): a viewer's focus is not browsing, and outside the EU and Japan there is no entitlement. N21's focus
  condition is the EU page's; Japan's condition was not read.

| | |
| --- | --- |
| built and kept by | us: a patch in the engine's network code, carried at every engine release; the engine by Google or Mozilla |
| copies, CPU | the browser's own (the page unchanged); no local link |
| what may move later | nothing to native without the engine's own embedding calls; the page is the client |
| size | GeckoView's and a Chromium build's: **not found** |
| lost | iOS; the system WebView's updates (we ship engine updates ourselves, N22: "the code you test is the code that will actually run") |
| to the browser | the same page |

## 4. (d) One source for both: the client's modules in Rust

Half of it exists (derived): `client/transport/wasm` is the Rust session compiled to WASM behind `TransportSession`, over
web-sys's `WebTransport` ("This API is unstable and requires `--cfg=web_sys_unstable_apis`", N25); `client/native`'s
transport is a second Rust session over `wtransport` ("WebTransport protocol implementation in pure Rust", N26). The two
share only the wire's crates (`common/fod`, `common/frame-envelope`). One crate for both exists upstream: "web-transport
provides a platform-selected API backed by Quinn or the browser WebTransport API" (N27).

The bindings are generated, not written: wasm-bindgen "facilitate[s] high-level interactions between Wasm modules and
JavaScript" (N28); UniFFI "automatically generates foreign-language bindings targeting Rust libraries", "full support
for Kotlin, Swift and Python" (N33). A shared Rust core with native shells, the pattern named: "Crux helps you share
your app's business logic and behavior across mobile (iOS/Android) and web — as a single reusable core built with
Rust"; "the core must request it from the shell as an `Effect`" (N34).

| | |
| --- | --- |
| built and kept by | us: one crate where there are two sessions; the generators by their projects |
| copies a frame | in the browser, "The contents of the slice are copied into a JavaScript TypedArray from the Wasm linear memory when returning a boxed slice to JavaScript" (N36), unless the page reads a view, which "does not copy" but is "only valid so long as the backing buffer isn't resized" (N37); natively, UniFFI's `&[u8]` "no copy is made", foreign to Rust only (N38) |
| size | the WASM module's and the native library's: **not found** |
| what it is not | a boundary: in an app, the native build still reaches the page through (a) or (b), or replaces it (f) (theory) |
| what may move later | each module ported to the crate serves both targets |
| Android / iOS / store | both; native code in the bundle (N29) |
| lost | WASM for the browser's transport: the shipped default is the TypeScript client; the WASM one's cost a frame against it is not measured here |
| to the browser | it is the browser's client |

## 5. (e) The browser, and a helper app

The page in the reader's browser dials a helper app on `127.0.0.1`, which holds the QUIC connection.

* **Chrome's permission.** "Local Network Access restricts the ability of websites to send requests to servers on a
  user's local network (including servers running locally on the user's machine)"; the prompt "is launching in Chrome
  142"; "WebSockets …, WebTransport …, and WebRTC … connections to the local network are not yet gated on the LNA
  permission" (N39, a post of June 2025 updated September 2025: whether still true today, not checked).
* **WebTransport to the helper.** The page pins a certificate the helper makes: "the total length of the validity
  period MUST NOT exceed two weeks"; "It MUST NOT contain RSA keys" (N40). A certificate a launch suffices (theory).
* **Android keeps the helper alive** with a typed foreground service: "If your app targets Android 14, it must specify
  appropriate foreground service types" (N41); "The system permits dataSync and mediaProcessing foreground services to
  run for a total of 6 hours in a 24-hour period" (N42). A Trusted Web Activity reaches its app by `postMessage` "From
  Chrome 115" (N43; *CD* §2.1).
* **iOS: eliminated** (source). "UIKit moves the associated scene to the background state and eventually to the
  suspended state"; "a background app must do as little work as possible, and preferably nothing" (N26b). With Safari
  in front, the helper is in the background.

| | |
| --- | --- |
| built and kept by | us: a helper app, its certificate, the page's choice between it and its own WebTransport |
| copies, CPU | as (a)'s loopback link, plus the browser's (theory) |
| size | the helper app's: **not found** |
| lost | iOS; the reader installs two things; Chrome may prompt |
| to the browser | the page is the browser's; it falls back to its own WebTransport when no helper answers |

## 6. (f) All native

`client/native` (Rust, its own window, `wtransport`) is this, on computers; on phones it is the native design's
candidate C (`../design.md` §Open 1): every screen again. It keeps no page code; listed so the scale is in view, not
weighed again.

## 7. Side by side

| | the page kept | bridge written by hand | copies a frame (the link) | Android | iOS | what moves later at no new boundary | eliminated by |
| --- | --- | --- | --- | --- | --- | --- | --- |
| (a) link on the device | whole | none: the wire | 4–6 / 4–5 (*LL*) | yes | yes | transport, cache of coded frames | — |
| (b) WebView messages | whole, plus a carrier | a native poster a platform | Android 1 shared, more copied; iOS 3–4 by the app's scheme (*LL*) | yes | yes, by the app's scheme; no shared memory | Android shared: decoders too | `addJavascriptInterface` as a link (N1) |
| (b) engine with native modules | no | generated or by type | 0 (N10, N12) | yes | yes | anything | — |
| (c) engine shipped | whole | none; an engine patch | the browser's | yes | **no** (N19–N21) | nothing | iOS |
| (d) one Rust source | whole | generated (N28, N33) | WASM: a copy unless a view (N36, N37) | yes | yes | each ported module | — (with (a), (b) or (f)) |
| (e) browser + helper | whole | none: the wire | as (a) | yes, a typed service | **no** (N26b) | as (a) | iOS |
| (f) all native | no | — | — | yes | yes | — | — |

## 8. Worth a trial, and the smallest trial of each on an emulator

Each shows behaviour on an emulator; no time from one is quoted as a phone's.

1. **(a), the page unchanged over the loopback WebSocket.** The app-shell probe already runs on the Android 16 emulator
   in CI (*AS* §9.4, [`app-shell-emulator.md`](app-shell-emulator.md)). Smallest trial: the shell loads the product's
   viewer page with its transport file naming the in-process relay's `ws://127.0.0.1:<port>/<secret>`; passes when the
   viewer shows a demo series' first frame and its full fill, and the page's code is byte-identical to the served one.
   On iOS, the simulator as in [`ios-shell.md`](ios-shell.md).
2. **(d), one transport crate for both.** Smallest trial: `client/transport/wasm`'s session rebuilt on one crate whose
   API is backed by the browser's WebTransport in WASM and by quinn natively (N27's shape), and the contract suite
   (`docs/CLIENTS.md` §The contract suite) passed twice: in headless Chromium as today, and as a native test binary run
   by `adb` on the Android emulator against the same server. It decides whether one source serves both without a
   bridge; its copy a frame in the browser is a separate, interleaved timing against the TypeScript client.
3. **(b), Android shared memory for decoded frames.** Smallest trial: the probe app writes one decoded 262 144-byte frame
   into a `SharedArrayBuffer` (N5) and posts its index; the page paints it from that memory. Passes when
   `crossOriginIsolated` reads true in the WebView (*AS* I0) and the painted bytes equal the written ones. It decides
   whether a native decoder can sit behind the downloader's boundary on Android without a copy; iOS has no counterpart
   (not found), so a pass is Android's alone.

Not trialled: (c) on Android, which costs an engine patch for each release while the browser's own session ended at
every emulated switch; (e) on Android, which needs the reader to install a helper and buys what (a) buys inside one app.

## 9. What this does not settle

Every cost and copy count above is theory or derived; none is measured. Whether Apple reads 4.7.2 against an app's own
bundled page is Apple's (N29, N30). GeckoView's and a Chromium build's sizes, and whether a Chromium WebTransport
session could move with Chromium's own QUIC migration enabled, are not found. The JavaScript engines' lack of the
browser APIs the client uses is theory (§2).

## Fixtures and limits

Read, not run: official pages fetched 2026-12-22 by three helper sessions of this one, each quote checked against the
page's text; six re-fetched and matched by this session (N4, N5, N12 twice, N39, and the Tauri front page's "can be as
small as 600 KB", beside N35). This repository at `55da266aa`
(`claude/release-gather-studies`). The emulator result in §3 is another study's, quoted from its PR, not re-read. No
phone, no emulator, no lab host.

## Sources (fetched 2026-12-22 UTC)

* N1 https://developer.android.com/develop/ui/views/layout/webapps/native-api-access-jsbridge — conversion table, synchronous calls
* N2 https://developer.android.com/reference/android/webkit/WebView#addJavascriptInterface(java.lang.Object,%20java.lang.String)
* N3 https://developer.android.com/reference/androidx/webkit/WebViewFeature
* N4 N1's page — "Limitation", "Threading"
* N5 https://developer.android.com/reference/androidx/webkit/SharedArrayBuffer (added in 1.19.0-alpha04)
* N6 https://developer.apple.com/documentation/webkit/wkscriptmessage/body
* N7 https://developer.apple.com/documentation/webkit/wkscriptmessagehandlerwithreply/usercontentcontroller(_:didreceive:replyhandler:)
* N8 https://developer.apple.com/documentation/webkit/wkwebview/callasyncjavascript(_:arguments:in:in:completionhandler:)
* N9 https://reactnative.dev/architecture/landing-page
* N10 https://github.com/facebook/react-native/blob/main/packages/react-native/ReactCommon/jsi/jsi/jsi.h
* N11 https://github.com/react-native-community/discussions-and-proposals/issues/764
* N12 https://docs.expo.dev/modules/v2/reference/binary-data/
* N13 https://docs.nativescript.org/guide/multithreading
* N14 https://chromium.googlesource.com/chromium/src/+/HEAD/android_webview/docs/build-instructions.md
* N15 https://chromium.googlesource.com/chromium/src/+/HEAD/android_webview/docs/webview-providers.md
* N16 https://chromium.googlesource.com/chromium/src/+/HEAD/docs/android_build_instructions.md
* N17 https://developer.android.com/develop/connectivity/cronet/reference/org/chromium/net/ConnectionMigrationOptions.Builder
* N18 https://chromium.googlesource.com/chromium/src.git/+/lkgr/content/browser/network/quic_connection_migration_android_browsertest.cc
* N19 https://developer.apple.com/app-store/review/guidelines/ — 2.5.6
* N20, N21 https://developer.apple.com/support/alternative-browser-engines/
* N22 https://mozilla.github.io/geckoview/
* N23 MDN browser-compat-data 8.1.14, `api.WebTransport.WebTransport` (firefox_android 114), via https://unpkg.com/@mdn/browser-compat-data/data.json
* N24 https://source.firefox.dev/docs/networking/http/http3.html
* N25 https://docs.rs/web-sys/latest/web_sys/struct.WebTransport.html
* N26 https://docs.rs/wtransport/latest/wtransport/
* N26b https://developer.apple.com/documentation/uikit/managing-your-app-s-life-cycle
* N27 https://github.com/kixelated/web-transport (README)
* N28 https://rustwasm.github.io/docs/wasm-bindgen/
* N29 N19's page — 2.5.2
* N30 N19's page — 4.7, 4.7.2
* N31 N19's page — 4.2
* N32 https://support.google.com/googleplay/android-developer/answer/9899034
* N33 https://mozilla.github.io/uniffi-rs/latest/
* N34 https://github.com/redbadger/crux (README)
* N35 https://v2.tauri.app/start/
* N36 https://wasm-bindgen.github.io/wasm-bindgen/reference/types/boxed-number-slices.html
* N37 https://docs.rs/js-sys/latest/js_sys/struct.Uint8Array.html
* N38 https://mozilla.github.io/uniffi-rs/latest/types/bytes.html
* N39 https://developer.chrome.com/blog/local-network-access
* N40 https://www.w3.org/TR/webtransport/ (CR Snapshot 30 July 2026)
* N41 https://developer.android.com/about/versions/14/changes/fgs-types-required
* N42 https://developer.android.com/develop/background-work/services/fgs/timeout
* N43 https://developer.chrome.com/docs/android/post-message-twa

## How each works, in plain words

**What a boundary is.** The client is a chain: the page asks the downloader for frames, the downloader asks the
transport, the transport speaks the wire to the server. Wherever two links of the chain already talk by messages, you
can swap what is on one side without the other noticing. A "bridge" is what you write when there is no such place:
code on both sides, by hand, for each phone platform.

* **(a) A link on the device.** The app runs a tiny server inside itself that speaks exactly what our server speaks
  over a WebSocket, and holds the real QUIC connection to our server. The page is told "your server is at this local
  address" and never knows. Later the app can keep frames it already has and answer from them; the page still never knows.
* **(b) Calling native code from the page.** Android and iOS let a page send messages to the app. Android can also give
  both sides one piece of memory, so a native decoder writes a picture and the page paints it without copying. iOS has no
  shared memory, but the app can answer the page's requests with bytes, so pictures still cross, with a few copies. Apps written in React Native and similar tools share memory
  freely, but their JavaScript is not running in a browser, so our page's drawing, storage and workers would have to be
  rebuilt.
* **(c) Shipping our own browser engine.** On Android the app could carry Firefox's or Chrome's engine and change how
  its network code behaves when Wi-Fi drops. We would then own a patch to a browser for ever. Apple does not allow it for
  an app like ours.
* **(d) One source in Rust.** Write the transport once in Rust; a compiler makes the browser version (WASM) and the
  phone version, and tools generate the glue for Kotlin and Swift. We already have both halves as two separate Rust
  programs; this joins them.
* **(e) The browser plus a helper app.** The page stays in Chrome and talks to a second app on the phone. Android can
  keep that helper alive; iOS stops it as soon as the reader switches to Safari.
* **(f) All native.** Every screen written again for each phone.

## For the owner, in plain words

The page can keep working unchanged while the transport is native, and nothing new needs writing in the page, because
our client already talks to its transport through the wire: an app that answers the wire on the phone itself (a) is
invisible to the page, costs a few milliseconds a frame against about 60 on the network (theory, from the earlier
study), and leaves room to move the frame cache into the app later without touching the page again. To move the
decoders too, the boundary must be the downloader's messages, and only Android offers a way to hand decoded pictures
over without copying (b, still in preview). Writing the transport once in Rust for both the browser and the app (d)
removes the second copy of it we keep today, and the tools generate the glue. Our own browser engine (c) and a helper
app beside the browser (e) are ruled out on iPhone by Apple's rules and by how iOS suspends apps, and cost more than (a)
on Android. Nothing here was measured; §8 names the three smallest emulator trials that would show whether (a), (d)
and (b) work as read.
