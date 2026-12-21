# Could the browser client run inside an installed app, over native QUIC?

**The question:** could the browser client run inside an installed app, opened from a link, with a native QUIC
connection under it, keeping the page's code so that a return to the browser is cheap? Time-boxed: each part is
answered or written "not found", then the work stops.

*Written 2026-12-20 by one session, corrected the same day after a blind review. Nothing built or run. Official pages
fetched 2026-12-20, quoted verbatim in §Sources (S1–S26) with each page's own date where it shows one. Labels as in `CLAUDE.md`: **source** (quoted),
**theory**, **derived** (from sources and this repository's code), **not found**. Nothing here is measured, and no
claim holds for an engine version, device or store decision it does not name. The repository read at
`claude/release-v0` 2026-12-20.* Already settled elsewhere and not repeated: the engines' features for the browser
([`../../decode/engines.md`](../../decode/engines.md), rows 1–12), the QUIC stacks and their migration
([`../quic.md`](../quic.md) §2 Mobility, [`../quic-compared.md`](../quic-compared.md) §4.5, §8.5), app shapes, stores,
medical rules and update channels for a native client ([`../README.md`](../README.md) §4, §5).

## The answer

| option | platforms | isolation, so `SharedArrayBuffer` | frames from native QUIC to the page | link | page updates | ruled out by | work, in parts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Tauri 2** | Windows, macOS, Linux, Android, iOS (S4) | headers on the app's own scheme, documented for COOP/COEP (S5); on Android also the allowlist (S10, S11); whether `crossOriginIsolated` then reads true: **not found** | loopback WebSocket from in-process Rust; or Channels, "fast and deliver ordered data" (S6), binary cost **not found** | App Links, Universal Links (S19, S20) | bundled: the stores on phones, its updater not on Android or iOS (S7) | nothing on any platform | R, I, L, S below; no FFI: the app is Rust |
| **Capacitor** | iOS, Android (S8), web (S24); desktop: **not found** | Android: the allowlist (S10, S11); iOS: its `capacitor://` scheme, whether headers there isolate: **not found** | loopback WebSocket from a Swift/Kotlin plugin; plugin calls' binary cost **not found** | as Tauri | bundled; a remote `server.url` is "not intended for use in production" (S9) | nothing; desktop: **not found** (S8 names none) | R, I, L, S, plus the Rust core through FFI twice |
| **The system WebViews used directly** (Android WebView, WKWebView) | Android; iOS, macOS | as Capacitor, written by hand | loopback WebSocket; or an intercepted scheme (S13); or Android's `ArrayBuffer` messages (S12) | as Tauri | bundled or loaded from the server | nothing | R, I, L, S, two native projects, FFI twice |
| **Electron** | Windows, macOS, Linux (S1) | Chromium's own, headers on a `protocol.handle` scheme (S2) | loopback WebSocket or a streamed scheme (S2); but Chromium already dials WebTransport itself (engines.md row 7) | desktop: not read | its updater on macOS and Windows only (S3) | **phones: desktop only (S1)** | R in Node or a native module (not read), I, S |
| **Full native client** (yardstick) | all five, by the shape chosen ([`../README.md`](../README.md) §4) | not needed | in-process | as Tauri | the stores ([`../README.md`](../README.md) §5) | nothing | the core (exists, paused), a UI and a paint surface per platform, the cache, every page feature again |

Work parts shared by every shell (derived; parts, not days): **R** the relay: the native QUIC client the paused crate
has (`client/native`, `wt-pacs/1`), plus a loopback listener speaking [`../../WIRE.md`](../../WIRE.md) §The WebSocket
mapping, plus an OS network signal calling the stack's rebind or migrate, plus the app origin answering what the page
fetches root-relative (below), plus the deployed server run with `--raw-quic`, off today
([`../../WIRE.md`](../../WIRE.md) §The raw QUIC mapping); **I** isolation per WebView, or the clock
without `SharedArrayBuffer` (§2); **L** the two association files on the deployed server and the app's manifest entries
(§5); **S** two store listings under the rules [`../README.md`](../README.md) §5 already reads.

**What R serves the page (derived from the code).** A bundled page's origin is the app's, so its root-relative
fetches land on the shell: the metadata, `/series/metadata` or `/series/<id>/metadata`, and the transport file,
`/wt/dev-transport.json` or `/wt/<id>/dev-transport.json` (`client/viewer/head.js`), the transport file read again
before every re-dial (`followTransportFile`, `client/transport/downloader.js`), and the listing's. The shell answers
each: the metadata proxied from the deployed server over HTTPS (`wt-pacs/1` carries none, [`../../WIRE.md`](../../WIRE.md)
§The raw QUIC mapping), and a transport file of its own naming the loopback `ws_url` and `"client": "ws"` (which
`head.js` honours), every response with the isolation headers (§2). Those fetches go over HTTP, not over the relay's
connection, so they do not migrate. **The client's code still does not change** (derived): every one of these is a
fetch the page already makes, answered by a different server.

**Recommendation, provisional on the trial (§8): Tauri 2 with a loopback WebSocket relay.** It is the only shell found
whose official pages name both phones and computers (Capacitor's name iOS, Android and the web, S8, S24, and no desktop), its app is Rust, so
the relay is the project's own QUIC code in the same process with no FFI, it documents the isolation headers, and the
page's code runs unchanged on the client's existing `"ws"` transport (§3), the shell answering its metadata and
transport-file fetches (R).
**What decides it:** whether each phone's WebView reports `crossOriginIsolated` inside the shell, and whether the page
may open `ws://127.0.0.1`. If the first fails, the clock leaves `Atomics.wait` (§2); if the second fails, the
intercepted scheme becomes the carrier and the client gains one file (§3). Nothing found rules out any option on phones
but Electron.

## 1. The shells and their platforms

* **Electron:** "cross-platform apps that work on Windows, macOS, and Linux" (S1). No phone: a sourced hard constraint
  for the phones, none for computers.
* **Tauri 2:** WebView2 on Windows, WKWebView on macOS and iOS, webkit2gtk on Linux, the system Android WebView (S4),
  "Tauri does not bundle a WebView with your app" (S4): the page's features are the device's WebView's.
* **Capacitor:** "iOS, Android, and more" (S8), and the web: "Capacitor fully supports traditional web and Progressive
  Web Apps" (S24); the same two WebViews. Desktop: **not found** on its official pages read (S8, S24), an absence, not a
  constraint.
* **Android WebView, WKWebView used directly:** the platform's own; every shell above but Electron is these.

## 2. The features the client needs, in each

**Derived:** every phone shell runs one of two engines, the Android WebView (Chromium) or WKWebView (WebKit), so
[`engines.md`](../../decode/engines.md)'s Chromium and Safari-on-iOS columns are the best prior for workers, WASM,
WebCodecs, OPFS, `OffscreenCanvas` and WebGL2. That a WebView exposes what the browser of the same engine version does
is **theory**: no official per-feature WebView table was found. WebKit's dates, for orientation: COOP and COEP with
`SharedArrayBuffer` from Safari 15.2 (S15), video WebCodecs and Offscreen Canvas from 16.4 (S16), `createWritable`
from 26 (S17).

**Cross-origin isolation, the part that differs.**

* **Android WebView, after the 2026-10 changes (source):** androidx.webkit 1.18.0 (2026-10-21) adds
  `Profile#setCrossOriginIsolatedAllowlist`; "WebView does not enable this feature by default because WebView does not
  support renderer process isolation" (S11); pages "must also opt in by setting the Document-Isolation-Policy header",
  and allowlisted origins "will be permitted to use these APIs despite not being fully cross-origin isolated" (S10).
  So the page needs a `Document-Isolation-Policy` header from wherever it is served, and the app one call, which is
  `@RequiresFeature(name = WebViewFeature.CROSS_ORIGIN_ISOLATED_ALLOWLIST, enforcement =
  "androidx.webkit.WebViewFeature#isFeatureSupported")` (S11): whether it is there depends "on the combination of the
  desired feature, the Android version of device, and the WebView APK on the device" (S25), not only on the app's
  library. Whether
  `globalThis.crossOriginIsolated`, which `client/transport/consumer.js` reads, is then true: **not found**.
* **WKWebView:** the embedder decides per global whether `SharedArrayBuffer` is exposed (engines.md E12). A page served
  from the app's custom scheme with COOP and COEP: whether WebKit isolates it: **not found**. Tauri documents the two
  headers on its scheme "to allow for the use of SharedArrayBuffer" (S5); on iOS that is the claim of the shell, not of
  WebKit.
* **Electron:** Chromium with its process isolation (theory); headers on a `protocol.handle` response.

**What needs `SharedArrayBuffer`, and could it do without (derived from the code):** the cine clock's `wait` source
(`client/view/clock.js`, `Atomics.wait` on a 4-byte cell), the lab's `pixels: "shared"` (`client/decode/frame-buffer.js`,
not the product's), and the guard in `configOf` (`client/transport/consumer.js`). The clock has three sources that need
none (`raf`, a timer, a `MessageChannel` loop); which is best had **no verdict** in the one run made
([`../../client/evidence/frame-clock-in-a-worker.md`](../../client/evidence/frame-clock-in-a-worker.md)). So the
product can run without isolation by choosing another clock source and relaxing the guard: a small code change whose
cost to cine is unmeasured.

## 3. How native code hands frames to the page

| carrier | the client | copies (theory) | throughput | security |
| --- | --- | --- | --- | --- |
| **loopback WebSocket** | **unchanged**: the `"ws"` transport dials any `ws_url` (`client/transport/ts/ws-session.ts`), so the transport file names `ws://127.0.0.1:<port>/<secret>` | QUIC receive buffer → relay → kernel loopback (in, out) → the engine's network side → the page; the same as a WebSocket from the network after the socket | published: **not found** | any process on the device can connect to a loopback port (theory): a secret per launch in the URL; Chromium's Local Network Access counts a public page to loopback as a local network request, WebSockets "not yet gated" (S18, June 2025), the page's own 2025-09-29 update launching the prompt in Chrome 142 for the
gated kinds; the current state for WebSockets, from Chrome's feature status (S26, updated 2026-03-24): "WebSockets
connections to local address will now start triggering permission prompts", status "Proposed", milestone 147 for
desktop and Android, none for WebView; whether it shipped in 147 and
whether WebView gates it: **not found**; a page from the app's own scheme: classification **not found**; `ws://` loopback from a secure page in WKWebView: **not found** |
| **intercepted scheme** | a new carrier beside `ws-session.ts` reading a streamed `fetch` body; asks as requests | relay → the engine's loader → the page | **not found** | no port; only this WebView sees the scheme. WKWebView streams in pieces ("Sends some or all of the resource data", S13) but only for schemes it does not handle (S13); Electron "should set `stream: true`" (S2); Android's `shouldInterceptRequest` not read |
| **message port or bridge** | a new carrier | a copy per message at least (theory) | **not found**; Tauri's events are "not designed for low latency or high throughput" (S6), its Channels for "streaming operations" (S6) | Android: `ArrayBuffer` messages with an origin allowlist (S12); iOS: page to native only (S14), native to page in binary **not found** |

**Fits the WebSocket mapping unchanged (derived):** yes, if the relay writes what the server writes — FoD as one text
message each, the frames' envelopes as binary messages in send order, the codestream split every 64 KiB
([`../../WIRE.md`](../../WIRE.md) §The WebSocket mapping). The relay turns QUIC's stream a frame into that one ordered
stream, which the server's own WebSocket writer already does. What the page loses is QUIC's per-frame streams on the
last hop, on loopback (theory: negligible next to the network).

## 4. The QUIC libraries, on migration and how each learns of a change

Which stacks migrate and how is [`../quic.md`](../quic.md) §2 Mobility and [`../quic-compared.md`](../quic-compared.md)
§4.5. Extended here only on the signal: the client's detection is its own, an OS signal where the stack takes one, otherwise
the application's call (quic-compared.md §8.5); msquic has "no OS watching" and Google QUICHE's embedder supplies the
signals (quic.md §2). The app's signal is the platform's: Android's `ConnectivityManager.NetworkCallback`,
`onAvailable` "Called when the framework connects and has declared a new network ready for use" (S22); iOS's
`NWPathMonitor`, "An observer that you use to monitor and react to network changes" (S22). Cronet and Network.framework
watch for themselves (quic.md §2). **Derived:** in a shell the page's loopback socket survives a network change, so
what the reader waits is the relay's alone; what that costs against a re-dial is the network-change study's question
(`docs/transport/evidence/network-change.md` at `b09888154` on `claude/network-change-theory`, in review). The page's
HTTP fetches (R) are not on that connection and do not migrate.

**quinn, the recommended relay's stack:** it watches nothing. `Endpoint::rebind` "Allows the endpoint’s address to be
updated live, affecting all active connections. Incoming connections and connections to servers unreachable from the
new address will be lost." (S23); the app calls it from the platform's signal above, so in a shell the relay supplies
the signal. quinn has Android CI and **no iOS CI** ([`../quic.md`](../quic.md) §2 Mobility): on iOS it is untested.

## 5. A link that opens the app

Both platforms use the same `https://` link the browser opens. iOS: "If the person hasn’t installed your app, the system
opens the URL in their default web browser, allowing your website to handle it" (S19), but a tap from the same domain
inside Safari stays in Safari (S19). Android: "users who don't have the app installed go to your website instead"; App
Links work "on Android 6 and later, on devices that have Google services" (S20). **Derived:** not installed, the link is
today's page: the return to the browser costs nothing. Each needs a file on the deployed server (S19, S20). Desktop
links: not read.

## 6. Distribution and updates

Stores, medical rules and update channels are [`../README.md`](../README.md) §5. New for a shell: **bundled page code**
updates only with the app (Tauri's updater: no Android, no iOS, S7; Electron's: macOS and Windows, S3); **page code
loaded from the server** updates on the next load, but Capacitor calls its remote URL "not intended for use in
production" (S9), and on iOS three App Review rules bear on it (S21): apps may not "download, install, or execute code
which introduces or changes features or functionality of the app" (2.5.2, which [`../README.md`](../README.md) §5
already reads); "HTML5 and JavaScript mini apps" are the stated exception (4.7), but such an app "may not extend or
expose native platform APIs or technologies to the software without prior permission from Apple" (4.7.2), and the relay
is such a technology (derived); and an app should be more than "a repackaged website" (4.2). Each is a review
judgement, not a hard constraint, so none rules an option out; on iOS they make bundled page code, updated with the app,
the safe reading (theory). Browsing in an iOS app must use WebKit (2.5.6, S21), which every iOS shell
does.

## 7. The work against a full native client

In the table's last column. **Derived:** every shell keeps the page (UI, decoders in WASM, paint, cache, the clock) and
adds R, I, L and S; the full native client keeps the core and rebuilds everything the page does per platform
([`../README.md`](../README.md) §4, the mobile window untried). The shell's new code is the relay and the shell project;
the native client's is every screen.

## 8. The smallest trial that would prove or refute the best option

A Tauri 2 app on one Android phone and one iPhone, bundling the page unchanged, with an in-process echo listener on
loopback. **Step 1, a probe page** reports, on Android, `WebViewFeature.isFeatureSupported(CROSS_ORIGIN_ISOLATED_ALLOWLIST)`
and the WebView's version (from the app), then `crossOriginIsolated`, `typeof SharedArrayBuffer`, an AV1 and the HTJ2K
decoders' configurations, `createWritable` on OPFS, WebGL2 on an `OffscreenCanvas`, and whether
`new WebSocket("ws://127.0.0.1:<port>")` opens. **Refutes the recommendation** if loopback is refused in either
WebView (the scheme carrier is next) or if isolation is absent and the owner will not run the clock without
`Atomics.wait`. **Step 2, only if step 1 passes:** the relay over quinn, and one fill through it against the same
page's own WebSocket on the same phone, interleaved (`CLAUDE.md` §Measurement); the relay loses if it is slower beyond
the noise. Fixtures and limits: one device per platform, the owner's (a device only, engines.md **D**).

## In plain words, for the owner

The page could live inside an app. Every phone app shell is a thin wrapper around the phone's own browser engine (Chrome's
on Android, Safari's on iOS), so the page keeps nearly everything it already does. The app adds one small native piece:
it holds the QUIC connection (so it can move to a new network without the page noticing) and passes frames to the page
over a WebSocket to the phone itself, which the client already speaks, so the client's code does not change. The app
also answers the page's few ordinary requests (the series' description and where to connect), and the server must
have its native protocol switched on, which it is not today. A link to
the viewer opens the app when it is installed and the normal page when it is not, so going back to the browser is free.
Two things are not known and decide it: whether each phone's web view allows the shared memory the cine clock uses
(Android made this possible in October 2026 with an app setting and a page header; iOS is not documented), and whether
the page may connect to the phone's own address. Without shared memory the clock can switch to another timing method,
a small change whose cost is unmeasured. Electron is out for phones (desktop only). Tauri is the best fit because it
is the only shell found that names both phones and computers, and its app is written in Rust like our QUIC code;
its QUIC library has no iOS test runs of its own, so on iPhones it is untried. Apple's rules frown on an app that downloads new
features, so on iPhones the page would ship inside the app and update with it. A probe on one Android phone
and one iPhone answers both unknowns before anything is built. **Owner's decision:** whether to run that probe, and
whether the cine clock may leave `Atomics.wait` if isolation fails.

## Sources

Fetched 2026-12-20 with `curl`; quotes verbatim; the page's own date where it shows one.

* **S1** Electron, "What is Electron?", https://www.electronjs.org/docs/latest/ (undated): "Electron is a framework for
  building desktop applications using JavaScript, HTML, and CSS. By embedding Chromium and Node.js into its binary,
  Electron allows you to maintain one JavaScript codebase and create cross-platform apps that work on Windows, macOS,
  and Linux — no native development experience required."
* **S2** Electron `protocol`, https://www.electronjs.org/docs/latest/api/protocol (undated): "protocol.handle(scheme,
  handler)"; "Protocols that use streams (http and stream protocols) should set stream: true."
* **S3** Electron `autoUpdater`, https://www.electronjs.org/docs/latest/api/auto-updater (undated): "Currently, only
  macOS and Windows are supported. There is no built-in support for auto-updater on Linux".
* **S4** Tauri, "Webview Versions", https://v2.tauri.app/reference/webview-versions/ (undated): "Tauri uses WebKit on
  macOS (through WKWebView) and Linux (through webkit2gtk)." (section "WebKit (macOS, iOS, & Linux)"); "Tauri uses the
  system Android WebView, which is based on Chromium. Tauri does not bundle a WebView with your app, so the runtime
  version depends on the device’s currently selected WebView provider."; "Tauri uses WebView2 which is based on
  Microsoft Edge and therefore Chromium."
* **S5** Tauri, "HTTP Headers", https://v2.tauri.app/security/http-headers/ (undated): "In this example
  Cross-Origin-Opener-Policy and Cross-Origin-Embedder-Policy are set to allow for the use of SharedArrayBuffer."; "Tauri
  can’t inject headers into the framework’s dev server – it can only inject headers to the final build output."
* **S6** Tauri, "Calling the Frontend from Rust", https://v2.tauri.app/develop/calling-frontend/ (undated): "The event
  system is not designed for low latency or high throughput situations."; "Under the hood it directly evaluates
  JavaScript code so it might not be suitable to sending a large amount of data."; "Channels are designed to be fast
  and deliver ordered data. They are used internally for streaming operations such as download progress, child process
  output and WebSocket messages."
* **S7** Tauri, "Updater", https://v2.tauri.app/plugin/updater/ (undated): the Supported Platforms table marks
  `android` and `ios` "No support".
* **S8** Capacitor, https://capacitorjs.com/docs (v9, undated): "Capacitor is a cross-platform native runtime that makes
  it easy to build performant mobile applications that run natively on iOS, Android, and more using modern web
  tooling."
* **S9** Capacitor, "Configuration", https://capacitorjs.com/docs/config (undated): `iosScheme`: "Can't be set to schemes
  that the WKWebView already handles, such as http or https"; `androidScheme` "@default https"; `server.url`: "This is
  intended for use with live-reload servers. **This is not intended for use in production.**"
* **S10** androidx.webkit release notes, https://developer.android.com/jetpack/androidx/releases/webkit, Version 1.18.0,
  October 21, 2026: "Introduces new profile-level APIs (Profile#setCrossOriginIsolatedAllowlist and
  getCrossOriginIsolatedAllowlist) to allow the use of SharedArrayBuffer and other APIs that require cross-origin
  isolation. Web pages must also opt in by setting the Document-Isolation-Policy header as appropriate. When this
  feature is used, origins on the allowlist will be permitted to use these APIs despite not being fully cross-origin
  isolated. Care must be taken to only allowlist trusted origins."
* **S11** androidx.webkit `Profile`, https://developer.android.com/reference/androidx/webkit/Profile ("Added in
  1.18.0"): "This API allows you to set an allowlist of origins where potentially risky APIs will be enabled, provided
  the loaded page has the correct Document-Isolation-Policy response header. WebView does not enable this feature by
  default because WebView does not support renderer process isolation."; its signature: "@ RequiresFeature (name =
  WebViewFeature.CROSS_ORIGIN_ISOLATED_ALLOWLIST , enforcement = "androidx.webkit.WebViewFeature#isFeatureSupported")"
  (last updated 2026-12-16).
* **S12** androidx.webkit `WebMessageCompat`, https://developer.android.com/reference/androidx/webkit/WebMessageCompat
  (last updated 2026-12-16): "WebMessageCompat(@NonNull byte[] arrayBuffer) Creates a WebMessage with JavaScript
  ArrayBuffer payload.", behind `WebViewFeature.WEB_MESSAGE_ARRAY_BUFFER`.
* **S13** Apple, `WKURLSchemeHandler`, https://developer.apple.com/documentation/webkit/wkurlschemehandler (undated): "A
  protocol for loading resources with URL schemes that WebKit doesn’t handle."; `setURLSchemeHandler(_:forURLScheme:)`:
  "It is a programmer error to register a handler for a scheme WebKit already handles, such as https"; `WKURLSchemeTask`
  `didReceive(_:)`: "Sends some or all of the resource data to WebKit."
* **S14** Apple, `WKScriptMessageHandlerWithReply`,
  https://developer.apple.com/documentation/webkit/wkscriptmessagehandlerwithreply (undated): "To call your message
  handler from JavaScript, send a message to window.webkit.messageHandlers.<messageHandlerName>.postMessage(<messageBody>)
  in your code."
* **S15** WebKit, "New WebKit Features in Safari 15.2", https://webkit.org/blog/12140/new-webkit-features-in-safari-15-2/
  (Dec 13, 2021): "If sites serve both Cross-Origin-Opener-Policy: same-origin and Cross-Origin-Embedder-Policy:
  require-corp, they are now able to use SharedArrayBuffer and Wasm threading again."
* **S16** WebKit, "WebKit Features in Safari 16.4", https://webkit.org/blog/13966/webkit-features-in-safari-16-4/ (Mar
  27, 2023): "Safari 16.4 adds support for the video portion of Web Codecs API."; "Offscreen Canvas provides a canvas
  that can be rendered off screen".
* **S17** Apple, Safari 26 Release Notes,
  https://developer.apple.com/documentation/safari-release-notes/safari-26-release-notes (released September 15, 2025):
  "Added support for the File System WritableStream API. (145875384)"
* **S18** Chrome for Developers, "New permission prompt for Local Network Access",
  https://developer.chrome.com/blog/local-network-access (June 9, 2025): "we consider a "local network request" to be
  any request from the public network to a local network or loopback destination."; "WebSockets (crbug.com/421156866),
  WebTransport (crbug.com/421216834), and WebRTC (crbug.com/421223919) connections to the local network are not yet
  gated on the LNA permission."; "we plan to ship Local Network Access for WebSockets, WebTransport, and WebRTC
  connections soon."; and at its head: "Update (2025-09-29): The Local Network Access permission prompt is launching in
  Chrome 142."
* **S19** Apple, "Allowing apps and websites to link to your content",
  https://developer.apple.com/documentation/xcode/allowing-apps-and-websites-to-link-to-your-content (undated): "If the
  person hasn’t installed your app, the system opens the URL in their default web browser, allowing your website to
  handle it."; "When someone installs your app, the system checks a file stored on your web server to verify that your
  website allows your app to open URLs on its behalf."; "When a user browses your website in Safari and taps a
  universal link in the same domain, the system opens that link in Safari, respecting the user’s most likely intent to
  continue within the browser."
* **S20** Android, "About App Links", https://developer.android.com/training/app-links/about (last updated 2026-12-16):
  "users who don't have the app installed go to your website instead — no 404s, no errors."; and
  https://developer.android.com/training/app-links (last updated 2026-12-16): "App Links is supported on Android 6 and
  later, on devices that have Google services."
* **S21** Apple, App Store Review Guidelines, https://developer.apple.com/app-store/review/guidelines/ (last updated
  October 16, 2026): 4.2 "Your app should include features, content, and UI that elevate it beyond a repackaged
  website."; 2.5.6 "Apps that browse the web must use the appropriate WebKit framework and WebKit JavaScript."; 2.5.2
  "Apps should be self-contained in their bundles, and may not read or write data outside the designated container area,
  nor may they download, install, or execute code which introduces or changes features or functionality of the app,
  including other apps."; 4.7 "Apps may offer certain software that is not embedded in the binary, specifically HTML5
  and JavaScript mini apps and mini games, streaming games, chatbots, and plug-ins."; 4.7.2 "Your app may not extend or
  expose native platform APIs or technologies to the software without prior permission from Apple."
* **S22** Android, `ConnectivityManager.NetworkCallback`,
  https://developer.android.com/reference/android/net/ConnectivityManager.NetworkCallback (last updated 2026-12-17):
  `onAvailable` "Called when the framework connects and has declared a new network ready for use."; Apple,
  `NWPathMonitor`, https://developer.apple.com/documentation/network/nwpathmonitor (undated): "An observer that you use
  to monitor and react to network changes."
* **S23** quinn 0.11.12, `Endpoint`, https://docs.rs/quinn/latest/quinn/struct.Endpoint.html: `rebind` "Switch to a new
  UDP socket"; `rebind_abstract` "Allows the endpoint’s address to be updated live, affecting all active connections.
  Incoming connections and connections to servers unreachable from the new address will be lost. On error, the old UDP
  socket is retained."
* **S24** Capacitor, "Using Capacitor in a Web Project", https://capacitorjs.com/docs/web (v9, undated): "Capacitor
  fully supports traditional web and Progressive Web Apps."
* **S25** androidx.webkit `WebViewFeature`, https://developer.android.com/reference/androidx/webkit/WebViewFeature (last
  updated 2026-12-16): `isFeatureSupported` "Return whether a feature is supported at run-time. This will check whether
  a feature is supported, depending on the combination of the desired feature, the Android version of device, and the
  WebView APK on the device."; `CROSS_ORIGIN_ISOLATED_ALLOWLIST` "Added in 1.18.0".
* **S26** Chrome Platform Status, "Local network access restrictions for WebSockets",
  https://chromestatus.com/feature/5197681148428288 (read through its `api/v0/features/5197681148428288`; updated
  2026-03-24): "Local Network Access(LNA) restrictions are being expanded to include WebSockets. WebSockets connections
  to local address will now start triggering permission prompts."; status "Proposed"; Chrome desktop 147, Android 147,
  WebView none.
