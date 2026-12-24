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
*Corrected 2026-12-22, re-read at `claude/release-v0` `aa8e4958e`:* the list also holds the level, exact and pair series'
fetches (the same `/series/<id>/…` and `/wt/<id>/…` paths, `client/viewer/viewer.js`, `pair.js`) and the visit report
(`/visit-report`, `client/viewer/telemetry.js`, offered only when a GET of it is answered 204). A dialling link (`?port=…`,
`client/viewer/dial-link.js`, which the listing makes for AV1 series) dials WebTransport to the page's own hostname before
the transport file lands and refuses a file naming another `wt_url` or client (`checkDial`); so the client is unchanged for
plain links, and the shell opens a dialling link without its dialling fields.

**Recommendation, provisional on the trial (§8): Tauri 2 with a loopback WebSocket relay.** It is the only shell found
whose official pages name both phones and computers (Capacitor's name iOS, Android and the web, S8, S24, and no desktop), its app is Rust, so
the relay is the project's own QUIC code in the same process with no FFI, it documents the isolation headers, and the
page's code runs unchanged on the client's existing `"ws"` transport (§3), the shell answering its metadata and
transport-file fetches (R).
**What decides it:** whether each phone's WebView reports `crossOriginIsolated` inside the shell, and whether the page
may open `ws://127.0.0.1`. If the first fails, the client's start-up guard is relaxed, one line (corrected 2026-12-21:
the product's cine already runs on a timer, §9.1); if the second fails, the
intercepted scheme becomes the carrier and the client gains one file (§3). Both read in the engines' source: §9. Nothing found rules out any option on phones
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
not the product's), and the guard in `configOf` (`client/transport/consumer.js`). The clock has four sources that need
none (`raf`, a timer, a `MessageChannel` loop, and `posted` ticks from the page; *corrected 2026-12-22*, it said three); which is best had **no verdict** in the one run made
([`../../client/evidence/frame-clock-in-a-worker.md`](../../client/evidence/frame-clock-in-a-worker.md)). So the
product can run without isolation by choosing another clock source and relaxing the guard: a small code change whose
cost to cine is unmeasured. *Corrected 2026-12-21 (§9.1): the product's cine already uses the `timeout` source; only the
guard needs isolation, and no source changes.*

## 3. How native code hands frames to the page

| carrier | the client | copies (theory) | throughput | security |
| --- | --- | --- | --- | --- |
| **loopback WebSocket** | **unchanged**: the `"ws"` transport dials any `ws_url` (`client/transport/ts/ws-session.ts`), so the transport file names `ws://127.0.0.1:<port>/<secret>` | QUIC receive buffer → relay → kernel loopback (in, out) → the engine's network side → the page; the same as a WebSocket from the network after the socket | published: **not found** | any process on the device can connect to a loopback port (theory): a secret per launch in the URL; Chromium's Local Network Access counts a public page to loopback as a local network request, WebSockets "not yet gated" (S18, June 2025), the page's own 2025-09-29 update launching the prompt in Chrome 142 for the
gated kinds; the current state for WebSockets, from Chrome's feature status (S26, updated 2026-03-24): "WebSockets
connections to local address will now start triggering permission prompts", status "Proposed", milestone 147 for
desktop and Android, none for WebView; whether it shipped in 147 and
whether WebView gates it: **not found**; a page from the app's own scheme: classification **not found**; `ws://` loopback from a secure page in WKWebView: **not found** (2026-12-21, §9.2: WebView does not gate it; WKWebView blocks it from an `https` page, not from the app's scheme, both read in source) |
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

## 9. 2026-12-21: the two unknowns, read in the engines' source

*Written 2026-12-21 by one session, before the probe is built or run; nothing here is measured. Official pages fetched
2026-12-21 with `curl` (Apple's through their documentation JSON), quoted verbatim in §Sources S27–S35. Engine source read
at two tags: **Chromium `153.0.8010.0`** (the first branch point where the allowlist ships, below; files cited as
`C:path:line`) and **WebKit `WebKit-7625.2.8.18.3`** (commit `4d967f4ca`, 2026-10-19, the newest WebKit tag on 2026-12-21;
which iOS release carries it: **not found**; files cited as `W:path:line`). A claim read in source is **derived**: it holds
at that tag, and what a shipping device does is the probe's to show. The repository read at `5e7b8c6dd`.
Corrected in place 2026-12-21 after a blind review by a second session, by a third that wrote neither: WKWebView's
`SharedArrayBuffer` on an app-scheme page (§9.1, §9.3, i1, i1b), the decoders' threads, the allowlist's flag, and the
labels of I1, I3 and I4; each correction marked where it falls, every line it adds re-read at the same tags.
Corrected again 2026-12-21 after that fix's blind review, by a fourth session that wrote none of them: an app-scheme
page's shared memory through `WebAssembly.Memory` (§9.1, §9.2, §9.3, i1, the new i1c, §9.4), emscripten's thread check
read at the client's pinned `3.1.74`, the swap's process-pool condition, one line number; marked *corrected again*.*

### 9.1 Isolation, so `SharedArrayBuffer`

**Android WebView (derived from source, at `153.0.8010.0`).**

* The API is `Profile#setCrossOriginIsolatedAllowlist`, androidx.webkit 1.18.0 (S10, S11). The WebView must report
  `CROSS_ORIGIN_ISOLATED_ALLOWLIST` (S25): Chromium lists it as a supported feature only behind the debug-only `:dev`
  suffix at the 152 branch point and without it from 153 (`C:android_webview/support_library/java/src/org/chromium/support_lib_glue/SupportLibWebViewChromiumFactory.java`
  line 150 at `152.0.7977.0`, line 176 at `153.0.8010.0`; "Features suffixed with DEV will only be visible on debug
  devices", `Features.java:17` on `main`). Chrome 153 reached stable 2026-09-08 (S27). **So the WebView must be 153 or
  later** (derived; a 152 point release carrying it: not checked). *Corrected 2026-12-21:* at 153 it is **behind a flag
  on by default**: line 176 is in `sWebViewSupportedFeaturesWithCachedFlagConditions`, reported only while the cached
  flag `WEBVIEW_CROSS_ORIGIN_ALLOWLIST_API` is on (`SupportLibWebViewChromiumFactory.java:172-177, 777-781`), and
  `kWebViewCrossOriginAllowlistApi` is `FEATURE_ENABLED_BY_DEFAULT` (`C:android_webview/common/aw_features.cc:100`), so it
  can be switched off remotely (derived).
* The page needs a `Document-Isolation-Policy` of `isolate-and-require-corp` or `isolate-and-credentialless`; COOP and
  COEP alone give no isolation key ("TODO(crbug.com/342365083): Use a CrossOriginIsolationKey when the navigation has
  COOP and COEP", `C:content/browser/renderer_host/navigation_request.cc:12051`). *Corrected 2026-12-21:* that TODO is
  about the DIP key only; COOP+COEP has its own path, `ComputeWebExposedIsolationInfo` (`navigation_request.cc:12127-12149`),
  read through the process's level (`C:content/browser/renderer_host/render_frame_host_impl.cc:3546` at the same tag).
  That it gives no isolation in WebView rests on WebView's having no SiteInstance switching (the comment at
  `render_frame_host_impl.cc:3569`): **theory**. The header is dropped unless the URL is
  potentially trustworthy (`navigation_request.cc:13109`), and it is honoured without full site isolation because
  `kDocumentIsolationPolicyWithoutSiteIsolation` is on by default (`C:content/common/features.cc:198`,
  `navigation_request.cc:13086`). A page from `WebViewAssetLoader`'s `https://appassets.androidplatform.net` is https, so
  trustworthy (derived).
* The allowlist turns that key from "logical" into "concrete" isolation: `OriginSupportsConcreteCrossOriginIsolation`
  (`navigation_request.cc:12084`) is answered by the allowlist's matcher in WebView
  (`C:android_webview/browser/aw_content_browser_client.cc:1490`, `aw_browser_context.cc:978`); concrete "gives access to
  cross-origin isolated APIs", logical "applies web-visible restrictions but does not give access"
  (`C:content/public/browser/content_browser_client.h:3353`). That the frame is then isolated is **derived**
  (*corrected 2026-12-21*, was theory): `RenderFrameHostImpl::GetWebExposedIsolationLevel`
  (`render_frame_host_impl.cc:3569-3580`) reads, "On Android WebView where SiteInstance switching is not possible, DIP
  information is stored in the PolicyContainer", and raises the level to `kIsolated` for a `kConcrete` override only;
  a logical one leaves it not isolated. The probe's checks I1 and I3.
* Every subresource the page loads must then pass `require-corp` (or be fetched credentialless): the app's own origin
  serves everything in the probe, so nothing to add there (derived).

**WKWebView (derived from source, at `WebKit-7625.2.8.18.3`).** No embedder API is needed:

* COOP and COEP are on by default for the WebKit API (`W:Source/WTF/Scripts/Preferences/UnifiedWebPreferences.yaml:2153-2177`,
  `WebKit: default: true`). COOP `same-origin` with COEP `require-corp` is the value `SameOriginPlusCOEP`
  (`W:Source/WebCore/loader/CrossOriginOpenerPolicy.cpp:229-233`), and `Document::crossOriginIsolated()` is exactly that
  value on the main document (`W:Source/WebCore/dom/Document.cpp:8578-8583`).
* COOP is ignored on a response whose origin is not potentially trustworthy (`CrossOriginOpenerPolicy.cpp:245-246`), and
  a scheme answered by a `WKURLSchemeHandler` is trustworthy (`W:Source/WebCore/page/SecurityOrigin.cpp:101-102`,
  `schemeIsHandledBySchemeHandler`). So a bundled page on the app's own scheme reads `crossOriginIsolated` true
  (derived). *Corrected 2026-12-21:* this said "can be isolated"; reading true does not give it `SharedArrayBuffer`
  (the bullet below).
* `SharedArrayBuffer` is a per-process switch: JavaScriptCore installs the constructor only when
  `useSharedArrayBuffer` is set (`W:Source/JavaScriptCore/runtime/JSGlobalObject.cpp:1526-1527`, default `false` at
  `OptionsList.h:684`), and WebKit sets it in a web process launched in `CrossOriginMode::Isolated`
  (`W:Source/WebKit/UIProcess/WebProcessProxy.h:686`, `Launcher/cocoa/ProcessLauncherCocoa.mm:410-411`,
  `Shared/EntryPointUtilities/Cocoa/XPCService/XPCServiceEntryPoint.mm:226-229`), the process a navigation to a new
  isolated browsing-context group gets (`W:Source/WebKit/UIProcess/WebPageProxy.cpp:10399-10401`). engines.md E12's two
  options (`alwaysUseSharedArrayBuffer`, `allowSharedArrayBuffer`) are not in this tag's `OptionsList.h`.
* **That switch is made only from the network process, which an app-scheme page never reaches** (*traced 2026-12-21*;
  this said "not traced"). The one `NewIsolatedGroup` decision is `toBrowsingContextGroupSwitchDecision`
  (`W:Source/WebKit/NetworkProcess/NetworkResourceLoader.cpp:915-921`), asked only when the connection does not use a
  single web process (`NetworkResourceLoader.cpp:1126`, `if (!connection->usesSingleWebProcess())`; *corrected again*:
  a pool of one web process never swaps), sent to the UI process
  (`W:Source/WebKit/UIProcess/Network/NetworkProcessProxy.cpp:621`), which calls the swap above. A load the app's
  handler answers is not sent there: "will be handled by a UIProcess URL scheme handler"
  (`W:Source/WebKit/WebProcess/Network/WebLoaderStrategy.cpp:337-342`); neither `UIProcess/WebURLSchemeTask.cpp` nor
  `UIProcess/WebURLSchemeHandler.cpp` mentions COOP. In the web process the response's COOP is stored for the document
  (`W:Source/WebCore/loader/DocumentLoader.cpp:922-923`), and the one group switch there stays in the same process
  (`DocumentLoader.cpp:2125-2128`, in `maybeLoadEmpty`; `FrameLoader::switchBrowsingContextsGroup`,
  `W:Source/WebCore/loader/FrameLoader.cpp:5096`). The UI process's own COOP check on a response,
  `decidePolicyForResponseShared` (`WebPageProxy.cpp:10122-10126`), only disowns the opener. The one other
  `CrossOriginMode::Isolated` launch is for service and shared workers (`W:Source/WebKit/UIProcess/WebProcessPool.cpp:693`),
  not a page. **Derived, in the files read:** a page on the app's scheme with COOP and COEP reads
  `crossOriginIsolated` true and has no `SharedArrayBuffer` global; the same page over https from the network takes the
  network-process path and gets both. The probe decides (i1, i1b).
* **Shared memory without the global** (*corrected again 2026-12-21*: §9 said such a page "does not get the shared
  memory"). JavaScriptCore: "Even though Options::useSharedArrayBuffer() is false, we can create SharedArrayBuffer
  through wasm shared memory. But we cannot send SharedArrayBuffer to the other workers, so it is not effective."
  (`W:Source/JavaScriptCore/wasm/js/WebAssemblyMemoryConstructor.cpp:125-126`). The second sentence does not hold on a
  page reading `crossOriginIsolated` true: WebCore posts a shared buffer, or a shared `WebAssembly.Memory`, when
  `isCrossOriginIsolatedContext(m_lexicalGlobalObject) || JSC::Options::useSharedArrayBuffer()`
  (`W:Source/WebCore/bindings/js/SerializedScriptValue.cpp:1327`, and `:1413` for the memory), the first being the
  context's `crossOriginIsolated()` (`:358-365`), for a document `Document.cpp:8578-8583` above. A dedicated worker takes
  its document's agent cluster ID (`W:Source/WebCore/workers/WorkerMessagingProxy.cpp:164`), the one check deserialising
  makes (`SerializedScriptValue.cpp:4082-4089`, `4169-4176`). A shared memory's `buffer` is a shared `ArrayBuffer`
  (`W:Source/JavaScriptCore/wasm/js/JSWebAssemblyMemory.cpp:77-78`), and `Atomics` is installed unconditionally
  (`JSGlobalObject.cpp:720`). The `shared` flag is read only under `useWasmFaultSignalHandler`
  (`WebAssemblyMemoryConstructor.cpp:128-129`), default `true` (`OptionsList.h:646`), set false without WebAssembly
  (`Options.cpp:654-657`, `856-857` with `710-722`) and by `disableAllSignalHandlerBasedOptions` (`Options.cpp:757-762`)
  when the sandbox blocks Mach exception handlers (`:566-567`) or the JIT is off with that policy unknown (`:885-892`).
  **Derived, in the files read:** on the app-scheme page, the JIT on, `new WebAssembly.Memory({initial, maximum,
  shared: true}).buffer` is shared and can be posted to a dedicated worker, which sees the same memory: the page has
  the shared memory, not the global. `Atomics.wait` there is allowed where the thread's typed-array controller allows it
  (`AtomicsObject.cpp:459`); that a dedicated worker's does: **theory**, not read. The probe decides (i1, i1c).
* The iOS version: Safari 15.2 (S15), so iOS 15.2 for the WebKit that shipped it (theory: WKWebView is the same
  WebKit). Conditions: the two headers, an https page loaded through the network, and a navigation (the process
  swap) in a pool of more than one web process (*corrected again*: `NetworkResourceLoader.cpp:1126`). *Corrected 2026-12-21:* this said "all from the app"; a page the app serves on its own scheme does not meet
  the second.
* **For the client** (derived): its guard reads `crossOriginIsolated` only (`client/transport/consumer.js:243`), so on
  an app-scheme page it passes without the `SharedArrayBuffer` global; the product still runs, its cine on `"timeout"` (below).

**Could the client do without `SharedArrayBuffer`? (derived from the code; this corrects §2).** The product's cine
already runs without it: `View#play` defaults its clock `source` to `"timeout"` (`client/view/view.js:162`) and the
viewer calls `view.play(cineFps)` (`client/viewer/viewer.js:138`). `Atomics.wait` is only the `wait` source a lab may
name (`client/view/clock.js:74-79`), and shared pixels only the lab's `pixels: "shared"`
(`client/decode/frame-buffer.js:6`). What needs isolation in the product is the guard alone,
`if (!globalThis.crossOriginIsolated && opts.decode !== false) throw` (`client/transport/consumer.js:243`), whose message
names the clock. **Cost:** relax or drop that guard, one line; the product loses nothing measured; the lab's `wait`
clock and shared pixels are unavailable in such a WebView. §2's "by choosing another clock source" was wrong: no source
changes. *Added 2026-12-21:* the threaded WASM decoders need isolation too, dav1d's `simd-mt` ("in a browser it needs
cross-origin isolation", `client/decode/wasm/dav1d/README.md:41-42`) and the code-block helpers' pool
(`docs/decode/README.md` §Threads, "*Since built:* a patched pool of code-block helpers"). The shipped builds are
single-threaded (`client/decode/wasm/build/inside.sh:38`; no `-pthread` in that script), so "loses nothing measured"
holds today; a threaded decoder in the product needs isolation again. *Corrected again 2026-12-21:* on WKWebView's
app-scheme page it needs the global as well. The client's build pins emscripten `3.1.74`
(`client/decode/wasm/build/README.md:47`), whose glue makes the memory without the global (`new WebAssembly.Memory({`
… `'shared': true`, `src/runtime_init_memory.js:33-48` at tag `3.1.74`) but refuses threads without it:
"emscripten_has_threading_support: () => typeof SharedArrayBuffer != 'undefined'," (`src/library_atomic.js:152`), and
`__pthread_create_js` returns `EAGAIN` when that is false (`src/library_pthread.js:690-696`). **Derived at `3.1.74`:** a
stock `-pthread` build there starts no thread. A page defining the global from the memory's buffer before the glue runs
would pass that check: **theory**, not tried. The client's own `new SharedArrayBuffer` calls (the lab's `wait` clock,
`client/view/clock.js:74`; shared pixels, `client/decode/frame-buffer.js:6`) need the global by name.

### 9.2 A page reaching a native part on the device

| carrier | Android WebView (153) | WKWebView | copies (theory, counted from source) | throughput | the client |
| --- | --- | --- | --- | --- | --- |
| **`ws://127.0.0.1:<port>`** | **mixed content: no**: Blink blocks only URLs that are not potentially trustworthy (`C:third_party/blink/renderer/core/loader/mixed_content_checker.cc:273-277`), and loopback is (S28). **Local Network Access: off in WebView**: "Local Network Access restrictions should not be enforced in WebView" (`C:android_webview/browser/aw_field_trials.cc:306-310`), the permission "always granted" (`aw_permission_manager.cc:442-449`), the policy `kForceAllow` (`aw_content_browser_client.cc:1402-1411`). **Cleartext:** WebView checks the app's cleartext policy for apps targeting API 26+ (`aw_content_browser_client.cc:185-186`, `aw_browser_context.cc:611-612`); Android 17 adds an implicit localhost config that allows it (S29); below 17 a Network Security Config entry for `127.0.0.1` (theory; whether the check covers a WebSocket handshake: **not found**) | **from an `https` page: blocked.** WebKit counts a document as secure for mixed content only if its origin is `https` (`W:Source/WebCore/loader/MixedContentChecker.cpp:44-51`); `WebSocket` calls `shouldBlockRequest(*frame, m_url)` (`W:Source/WebCore/Modules/websockets/WebSocket.cpp:324`) with the default `IsUpgradable::No` (`MixedContentChecker.h:52`), and the loopback exception needs `IsUpgradable::Yes` (`MixedContentChecker.cpp:133-138`); a quirk allows loopback for one third-party site's pages only (`W:Source/WebCore/page/Quirks.cpp:785-792`), no effect here. **From the app's own scheme: not mixed content** (its origin is not `https`; derived). Local network privacy: "Traffic originating from WKWebView, SFSafariViewController, and Safari doesn’t require local network access" (S30), and loopback is not a broadcast-capable interface (S30, derived). ATS: whether it applies to a WebView's loopback WebSocket: **not found**; `NSAllowsLocalNetworking` is the declared exception (S31) | relay write → kernel loopback → the network service's read → a data pipe to the renderer → an `ArrayBuffer`: about three after the relay | **not found** | **unchanged** (`ws-session.ts` dials any `ws_url`) |
| **the app's scheme** (`shouldInterceptRequest` / `WebViewAssetLoader`; `WKURLSchemeHandler`) | **streams**: the response's `InputStream` is read as the pipe drains (`C:components/embedder_support/android/util/android_stream_reader_url_loader.cc:334-361`, `ReadMore`), through a 4096-byte Java buffer by default (`C:components/embedder_support/android/util/input_stream.cc:35-43`); the response head goes out before the first read only when the MIME type is set (`android_stream_reader_url_loader.cc:356-359`), so the probe's response sets it | **streams**: "You may call that method multiple times to deliver data incrementally" (S32) | Android: app buffer → `InputStream` → a 4 KiB Java array → `IOBuffer` → data pipe → the page: about four; iOS: `Data` → the web process → the page (theory) | **not found** | a new carrier reading a streamed `fetch` body; asks as requests |
| **a message channel** | `WebMessageCompat`/`JavaScriptReplyProxy.postMessage(byte[])` carries binary, "Be aware that large byte buffers can lead to out-of-memory crashes on low-end devices" (S33); **new:** a `SharedArrayBuffer` message whose "contents of the buffer are not copied", the page cross-origin isolated (S33), androidx 1.19.0-alpha (S34), WebView 159 or later (`SupportLibWebViewChromiumFactory.java`: `:dev` at `158.0.8127.0`, without it at `159.0.8154.0`; Chrome 159 stable 2026-12-08, S27) | page to native only, and its body is not binary: "Allowed types are NSNumber, NSString, NSDate, NSArray, NSDictionary, and NSNull" (S35); native to page in binary: **not found** | `byte[]` → native → IPC → an `ArrayBuffer`: at least two; shared: none after the write (S33) | **not found** | a new carrier; the shared one also a new ring protocol (theory) |

**Fits the WebSocket path unchanged (derived):** on Android, yes, from any https page the app loads, with cleartext to
loopback allowed. On iOS, **only from a page served on the app's own scheme** — which §6 already makes the safe reading
for App Review, and where §9.1 reads `crossOriginIsolated` true without the `SharedArrayBuffer` global but with shared memory through a
shared `WebAssembly.Memory` (*corrected 2026-12-21*: this said "isolatable"; *corrected again*: the memory). A page loaded from the deployed server over https cannot open
`ws://127.0.0.1` in WKWebView at this tag; `wss://` to loopback would need a certificate the WebView trusts (how: **not
found**).

### 9.3 Without an iPhone

* **Settled from pages and source (derived, at the tags above):** that WKWebView reads a trustworthy page with COOP
  and COEP as `crossOriginIsolated` with no API, and installs the `SharedArrayBuffer` global only through the network process,
  so not on the app's own scheme (*corrected 2026-12-21*: this said "isolates"), where a shared `WebAssembly.Memory`
  still posts to a worker (*corrected again*); that a custom scheme is trustworthy; that an https page's `ws://127.0.0.1` is blocked and a custom
  scheme's is not mixed content; that WKWebView traffic needs no local network permission; that the script-message body
  carries no binary.
* **Not settled without a device:** what the shipping iOS release does (which WebKit tag it carries: not found); ATS on
  a WebView's loopback WebSocket; any throughput or copy cost. The simulator "doesn’t support local network privacy"
  (S30); an official list of the simulator's other differences for WebKit: **not found**. The simulator needs Xcode on a
  Mac (theory); this cloud has none.

### 9.4 The probe's pre-registered checks

Android first (APP-SHELL-PROBE: a plain `WebView`, the page from `WebViewAssetLoader` with its headers set, and from a typed
URL). Each row records the WebView version and `isFeatureSupported` for three features: `CROSS_ORIGIN_ISOLATED_ALLOWLIST`, `WEB_MESSAGE_ARRAY_BUFFER` (M1's `postMessage(byte[])` requires it, S33) and `WEB_MESSAGE_SHARED_ARRAY_BUFFER` (*corrected 2026-12-21*: this said two). **E** is expected from
§9.1–§9.3; **R** is the result that refutes it.

| check | setup | E | R |
| --- | --- | --- | --- |
| I0 | `isFeatureSupported(CROSS_ORIGIN_ISOLATED_ALLOWLIST)` | true on WebView ≥ 153 (derived; behind a flag on by default) | false on ≥ 153 with the flag at its default, or true below 153 |
| I1 | allowlist `https://appassets.androidplatform.net`, page with `Document-Isolation-Policy: isolate-and-require-corp` | `crossOriginIsolated` true, `typeof SharedArrayBuffer` `"function"`, `Atomics.wait` works in a worker (derived) | any false |
| I2 | as I1 without the header | `crossOriginIsolated` false | true |
| I3 | as I1 without the allowlist | `crossOriginIsolated` false (logical isolation only; derived) | true |
| I4 | COOP + COEP, no DIP, allowlist set | `crossOriginIsolated` false (theory: no SiteInstance switching in WebView, §9.1) | true |
| W1 | `new WebSocket("ws://127.0.0.1:<port>/<secret>")` from the asset page, cleartext to 127.0.0.1 allowed by config | opens; binary 64 KiB–4 MiB echo | refused or no `open` |
| W2 | as W1, no cleartext config, app targeting the current API level | opens on Android 17+, refused below (theory) | the reverse on either |
| W3 | as W1 from a page at a typed https URL on the network | opens (not mixed content, LNA off) | refused |
| S1 | a streamed response from the app's scheme, a chunk per 64 KiB written with a pause between | the page's reader sees chunks before the response ends | the body only at the end |
| M1 | `JavaScriptReplyProxy.postMessage(byte[])` of 64 KiB–4 MiB | arrives as `ArrayBuffer`, sizes exact | refused, or arrives as a string |
| M2 | the `SharedArrayBuffer` message, if `WEB_MESSAGE_SHARED_ARRAY_BUFFER` is supported | the page sees the app's later writes without a new message | a copy, or not offered on ≥ 159 |

*Run once, 2026-12-22* (one S23, Android 16, WebView 159.0.8154.107, `targetSdk` 37; rows `claude/work-ledger:docs/phone-rows/raw/2026-12-22/phone-sitting-1/``app-shell-probe/`):
I4 false, I1 true (`SharedArrayBuffer`, a shared WebAssembly memory, `Atomics.wait` in a worker), I3 false, S1 chunks before
the end, M1 exact at 64 KiB–4 MiB, `WEB_MESSAGE_SHARED_ARRAY_BUFFER` offered: each as predicted. **W1 and W2 are not
answered**: the probe's echo server listened on `InetAddress.getLoopbackAddress()`, `::1` on this phone, and the page
dialled `127.0.0.1`, refused outside any WebView too, so the 1006 says nothing of cleartext or isolation. I2 and M2 were
not asked. Timed links: [`local-link-cost.md`](local-link-cost.md) §6.

iOS, when a device and a Mac are at hand (not this probe): **i1** a page on the app's scheme with COOP + COEP,
recording `crossOriginIsolated`, `typeof SharedArrayBuffer`, and a `WebAssembly.Memory({initial: 1, maximum: 1,
shared: true})` whose `buffer` is posted to a dedicated worker that runs `Atomics.wait` on it with a timeout while the
page writes and calls `Atomics.notify`: `crossOriginIsolated` true, `SharedArrayBuffer` `"undefined"`, the buffer
arriving shared (each side sees the other's write) and `Atomics.wait` returning `"ok"` (derived, §9.1; the worker's
`Atomics.wait` theory; *corrected again 2026-12-21*); refuted by `SharedArrayBuffer` present, `crossOriginIsolated` false, a
`DataCloneError` on the post, a copy (a write not seen) or a `TypeError` from `Atomics.wait`;
**i1c** on the same page, dav1d's `simd-mt` build from the pinned emscripten `3.1.74` asked for two threads: no thread
starts, `pthread_create` returning `EAGAIN` on the missing global (derived at `3.1.74`, §9.1; what dav1d then does: not
read), then the same with the page defining the global from i1's buffer before the glue loads: threads start (theory);
refuted by a thread starting in the first, or none in the second;
**i1b** the same page over https from the network with both headers, in the default process pool: all three present
(the network-process path), refuted by any absent; **i2** the same page over https from the network without the headers: false;
**i3** `ws://127.0.0.1` from the scheme page: opens (refuted by a mixed-content block or an ATS error; then
`NSAllowsLocalNetworking` and retry, recorded); **i4** from an https page: blocked, refuted if it opens; **i5** a
`WKURLSchemeTask` answering in pieces: chunks seen before the end.

**What each outcome means for §8's recommendation.** I1 failing leaves the product running without isolation by the
guard's one line (§9.1). W1 and W3 failing makes the scheme (S1) or a message channel (M1) the carrier, a new file in the
client. On iOS, i3 failing leaves the scheme as the carrier; i1 as expected leaves the product running on its `"timeout"`
cine, and the app-served page with shared memory through `WebAssembly.Memory` but no `SharedArrayBuffer` global
(*corrected again 2026-12-21*: this said a page needing it must come over https). Code that needs the global by name,
emscripten `3.1.74`'s thread start (i1c) and the lab's `wait` clock and shared pixels, needs either the global defined
from the memory's buffer (theory, i1c) or the page over https (i1b), where i4 blocks the loopback WebSocket.

**In plain words, for the owner.** Both open questions now have an answer on paper, read in the two engines' own code.
On Android the app can turn on the shared memory with one setting, on phones whose web view is version 153 or newer
(stable since September 2026, and Google can still switch it off remotely), if the page sends one new header. On
iPhones a page the app serves itself is told it is isolated and, in the engine's code, can share memory with its helper
threads through WebAssembly, but has no ready-made shared-memory object; only a page loaded from the network has that
(corrected twice 2026-12-21: first this said the web view turns it on by itself, then that the app's own page gets no
shared memory at all). The toolkit our decoders are built with looks for that object by name before it starts threads,
so a decoder using several threads would need a small, untried workaround there. More
important: the viewer does not need that memory today. Its cine already uses an ordinary timer, and its one start-up
check looks only at the "isolated" flag, so on an iPhone it runs as is; a decoder using several threads would need the
memory again. For reaching the app's own QUIC part, an Android page may connect to the phone's own address freely
(Android switches off Chrome's new local-network prompt inside apps). An iPhone page may do so only when the app serves
the page itself from its own address scheme; a page loaded from our server over https is blocked. So on an iPhone the
app-served page can reach the QUIC part and share memory through WebAssembly, though without the ready-made object,
while the network page has the object but cannot reach the QUIC part; the viewer needs only the first today, and Apple's rules already favour serving the page from the app, so the plan holds. Android also
offers a new way, still in preview, to share memory directly between the app and the page with no copying. None of
this is measured; the probe's checks above say what the phone must show and what would prove the reading wrong, and
the iPhone checks now test the memory through WebAssembly and a decoder using several threads, not the flag. **Owner's decision:** none new; whether the start-up check
may be relaxed is a code change for the client's line when a WebView without isolation is to be served.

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
a small change whose cost is unmeasured (corrected 2026-12-21: the clock already uses an ordinary timer; only a
start-up check needs the shared memory, §9). Electron is out for phones (desktop only). Tauri is the best fit because it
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

Fetched 2026-12-21 for §9, the same way:

* **S27** Chromium Dash, milestone schedule, https://chromiumdash.appspot.com/fetch_milestone_schedule?mstone=153 and
  `?mstone=159` (JSON, read 2026-12-21): 153 `"stable_date":"2026-09-08T00:00:00"`; 159 `"stable_date":"2026-12-08T00:00:00"`.
* **S28** W3C, Secure Contexts, https://w3c.github.io/webappsec-secure-contexts/ (Editor's Draft, 10 November 2023): "If
  origin’s host matches one of the CIDR notations 127.0.0.0/8 or ::1/128 [RFC4632], return "Potentially Trustworthy"."
* **S29** Android, "Network security configuration", https://developer.android.com/privacy-and-security/security-config
  (last updated 2026-12-09): "From Android 17 (API level 37) and higher, if no configuration has been defined for
  localhost, an implicit configuration is included. By default, this configuration does the following: Allows cleartext
  traffic."
* **S30** Apple, "TN3179: Understanding local network privacy",
  https://developer.apple.com/documentation/technotes/tn3179-understanding-local-network-privacy (undated): "A local
  network is an IP network associated with a broadcast-capable network interface."; "Traffic originating from WKWebView,
  SFSafariViewController, and Safari doesn’t require local network access."; "The simulator doesn’t support local
  network privacy."
* **S31** Apple, `NSAllowsLocalNetworking`,
  https://developer.apple.com/documentation/bundleresources/information-property-list/nsapptransportsecurity/nsallowslocalnetworking
  (undated): "The NSAllowsLocalNetworking key controls whether App Transport Security (ATS) allows your app to connect to
  unqualified domains, .local domains, and IP addresses using IPv4 or IPv6."; "In iOS 17, iPadOS 17, and macOS 14, ATS no
  longer allows connections to IP addresses by default."; "While ATS doesn’t block local loads by default in newer
  versions of the OS, consider setting NSAllowsLocalNetworking to YES as a declaration of intent". The page says both.
* **S32** Apple, `WKURLSchemeTask`, https://developer.apple.com/documentation/webkit/wkurlschemetask (undated): "You may
  call that method multiple times to deliver data incrementally, or call it once with all of the data."
* **S33** androidx.webkit `JavaScriptReplyProxy`, https://developer.android.com/reference/androidx/webkit/JavaScriptReplyProxy
  (last updated 2026-12-16): `postMessage(byte[])`, "Added in 1.8.0": "Be aware that large byte buffers can lead to
  out-of-memory crashes on low-end devices."; `postMessage(SharedArrayBuffer)`, "Added in 1.19.0-alpha04": "Unlike
  postMessage , the contents of the buffer are not copied: writes performed by the application are visible to the
  JavaScript context, and vice versa, without posting another message. The receiving JavaScript context has to be
  cross-origin isolated to be able to receive a SharedArrayBuffer ; see setCrossOriginIsolatedAllowlist ."
* **S34** androidx.webkit release notes, https://developer.android.com/jetpack/androidx/releases/webkit (last updated
  2026-12-16), Version 1.19.0-alpha03, December 02, 2026: "Adds SharedArrayBuffer which supplies a ByteBuffer for the
  shared memory, this can be used in WebMessageCompat for WebViewCompat#postWebMessage and
  JavaScriptReplyProxy#postMessage ." (S33 dates the method to alpha04; both as the pages give them.)
* **S35** Apple, `WKScriptMessage.body`, https://developer.apple.com/documentation/webkit/wkscriptmessage/body
  (undated): "Allowed types are NSNumber, NSString, NSDate, NSArray, NSDictionary, and NSNull."
