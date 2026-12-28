# The viewer in a phone app

A subproject started 2026-12-23 at the owner's word: the reader's viewer in an app, phones first (Android and the
iPhone apart), computers second. **Nothing here is decided, and the owner has not decided to build an app.** This page
was rewritten 2026-12-26 to lead with what each route *is* by its sources, and joined 2026-12-27 with the shells that
can pack route A, every feature by the platforms' documents alone ([`features-by-theory.md`](evidence/features-by-theory.md)),
the rewrite with a QUIC library we choose, and what each route builds, replaces and keeps in step in place of every count
of lines ([`pieces-of-work.md`](evidence/pieces-of-work.md)); the results come after, each with what ran and what did not. The work in flight: [`../lines/app.md`](../lines/app.md). Whether to build the network part native,
step by step: [`decision.md`](decision.md).
New to phone apps (processes, toolkits, web views, bindings, what crosses between them): read
[`how-the-app-is-stacked.md`](how-the-app-is-stacked.md) first.

Labels: **source** (quoted from the page named), **read** (code or documentation read at a commit), **measured** (a run,
its fixture named), **derived** (arithmetic on those), **theory** (reasoned, not checked). **Viable** words: *viable*
(the documents show nothing in its way), *viable if* (a condition named), *not viable* (a sourced hard fact), *not
known* (no document settles it). Every viability word and every cell before §Results takes the documents' answer from
*FT* (below) or its own official source, or says **not documented**; a trial of ours is never its source, only a
pointer beside it, "(trial: §Results)". *Corrected 2026-12-27*: these words rested on our trials as well, against
*FT*'s rule that "our trials are never a cell's source"; each now gives the documents' word, which is often a different
one, and the trials are in §Results. A trial on an emulator or a simulator shows behaviour only. A
page on another branch is linked there; it has been reviewed unless it says otherwise.

## The owner's rules, first

1. **Our own transport is the point of an app** (12-25 14:50). A page that dials for itself inside an app is the
   **baseline** every route is measured against, not a route to try first.
2. **No link inside the app where it can be avoided** (12-25 14:50): complexity, efficiency, resources. A link stays valid.
3. **The route wanted first is our page kept whole over a native transport, A** (12-25 16:45). B and C ask more work.
4. **Phones first, the iPhone maybe most common** (12-24, *not confirmed*); a borrowed iPhone or Mac is not open to us (12-25).

```
 0  page ── its own WebTransport / WebSocket ── server             the baseline, not a route
 A  page (asks, decoders, paint) ── link ── our Rust QUIC ── server  one client; a link inside the app
 B  page (controls only) ── gestures ── our Rust core + painter ── server   a second decoder and painter
 C  our screens ── our Rust core + painter ── server                no link; every screen again
 D  our screens and session ── a QUIC library we choose ── server   none of our client code
```

## What an app can do that a page cannot, route by route

Each cell from the sources named (*decision.md* §1 holds most of them, *FR* is
[`features-by-route.md`](evidence/features-by-route.md), *WA* [`ways-into-an-app.md`](evidence/ways-into-an-app.md),
*RC* [`routes-compared.md`](evidence/routes-compared.md)). "Ours" means our Rust core holds the connection, as in A, B
and every C. Every feature against every route on the platforms' and toolkits' own documents, with no trial of ours as
a source, its "no" and "possible if" cells first: [`features-by-theory.md`](evidence/features-by-theory.md) (*FT*; its
route X is D here).

| | 0, the page dials | A, B and C: ours dials |
| --- | --- | --- |
| **choosing the network** (send on mobile while Wi-Fi is the default; refuse metered mobile) | none: "a page cannot choose a network for its WebTransport" (*source*, *decision.md* §1) | Android `Network.bindSocket` on the socket's descriptor (*source*, *FT* [p5]); iOS `requiredInterfaceType` is Network.framework's, for our BSD socket **not documented** (*FT* [p6]); in A a piece of the shell, which passes the network's news (*PW* §A; *corrected 2026-12-27*: gave "tens of lines" as its cost) |
| **noticing a change** | Android's WebView: `navigator.connection` `change` (WebView 50, *source*, MDN); iOS: none, WebKit declines the Network Information API (*source*); no path event of WebKit's found (*source*: not found, *WA* O65, O66) | Android `NetworkCallback`; iOS `NWPathMonitor` (*source*, *FT* [p3, p4]); in A the shell passes them to the relay (*PW* §A; *corrected 2026-12-27*: gave "tens of lines a system" as its cost) |
| **moving the connection** | "no browser moves a WebTransport session" (*source*, `connection-migration.md` §6.4) | quinn `Endpoint::rebind` (*source*); Network.framework `.handover` (*source*, untried); the first version re-dials (a recommendation: [`reconnect-after-a-loss.md`](https://github.com/dary-dc/wt-pacs/blob/claude/reconnect-move-by-case/docs/native/evidence/reconnect-after-a-loss.md) §9) |
| **the background** | the same for every app: Android cuts a backgrounded app's network after 5 s, so nothing stays ready without a foreground service (*source*, AOSP android-16.0.0_r1); iOS may take an app's sockets at each suspension (*source*, Apple TN2277) | the same; ours can re-dial the moment the app is in front |
| **memory signals** | none to the page; in an app, Android's system may end the web view's renderer by itself and the app must catch it; Apple documents no limit for the web content process (*source*, [`resources-by-route.md`](evidence/resources-by-route.md) §5); WebKit's code ends it at 2 GB on an iPhone (*read*, [`route-a-downsides.md`](evidence/route-a-downsides.md) §1, *corrected 2026-12-27*) | A: the part hears `onTrimMemory` and `os_proc_available_memory` (*source*), but the frames sit in the web process. B, C: the frames sit in the app's own process, which hears both |
| **decoders** | the page's WebAssembly with SIMD128 (WebView 91, iOS 16.4, *FT* [w5]); a threaded decoder if the page is cross-origin isolated: on Android if the app allows the origin and the page sends `Document-Isolation-Policy` (*FT* [w6b]), for a page on an iOS app scheme **not documented** (*FT* [w6]); WebCodecs AV1 on Android if the device's decoder answers `isConfigSupported`, on iOS no (*FT* [w12]) (trial: §Results) | A: the page's. B, C: OpenJPH, dav1d, XXH3 built natively; OpenJPH has **no SIMD on Arm** (*read*, [`resources-by-route.md`](evidence/resources-by-route.md), the decode row) |
| **paint** | the page's WebGL2 `R16UI` in a worker (*FR* n2, n3): `OffscreenCanvas` `webgl2_context` from WebView 69 and iOS 17 (*FT* [w4]); WebKit's source makes, on any GPU, the call in which a transferred canvas stalled, and PR 796's bitmap hand-off does not make it (*read*, [`page-paint-on-iphone.md`](evidence/page-paint-on-iphone.md) §2); none in Lockdown Mode unless the reader excludes the app: `disableInLockdownMode: true` (*source code*, *FT* [w25]) (trials: §Results) | A: the page's. B, C: our wgpu painter, GL ES or Vulkan, Metal (*FR* §5) |
| **gestures** | the page's | A: the page's. B: the page's, each crossing as one 16–200-byte message. C: written again in each toolkit |
| **stores** | an app either way: Google Play 25 USD once, Apple 99 USD a year (*source*, [`page-kept-whole.md`](evidence/page-kept-whole.md) §5); App Store 4.2 "elevate it beyond a repackaged website" bears hardest on a page unchanged, 2.5.2 on a page fetched at run time (*theory* from *RC* §5's sources); 1.4.1, a medical app's closer review, for all | the same; Play's target API 36 from 2026-08-31 (*source*, *RC* §5) |

## Each route by its sources

Every frame has the same lines. **Works**: how, step by step. **Ours**: what is kept, replaced, new or doubled (kept in
the page and written again natively, both in use), and its size as **small**, **medium** or **large** with the reason, by
[`pieces-of-work.md`](evidence/pieces-of-work.md) (*PW*): what the pieces are, never how many lines. **Gives**: what
it adds or loses beside the table above. **Cost**: by reasoning, copies, processes, threads, a second decoder or painter
(*theory* unless marked). **Refuted by**: the result that would end it. **Android** and **iPhone**: the viability word
and its source.

### 0. The baseline: the page dials for itself inside the app

* **Works**: the release's page in the system's web view (K-f1, K-g); it opens its own WebTransport, or its WebSocket
  where UDP is dropped. A Trusted Web Activity (Chrome itself) and an installed Home Screen web app are the same page
  in the browser, with no native part (*source*, *FR* §2; [`routes-wide-search.md`](evidence/routes-wide-search.md) §5).
* **Ours**: all of it; a thin shell (*RC* §2).
* **Gives**: nothing of the table's right column. **Cost**: the browser's copies and processes, the web view's renderer
  and the app (*RC* §1).
* **Refuted by**: it is the bar, not a candidate (rule 1).
* **Android**: viable by its documents: WebTransport from WebView 97 (*FT* [w11]), the page's paint from WebView 69
  (*FT* [w4]) (trial, with a stand-in server: §Results). *Corrected 2026-12-27*: this read "our server's 32 MiB carried
  exact"; the 32 MiB came from a stand-in, `wt_server.py` (aioquic 1.2.0) on the runner
  ([`probe.md`](evidence/features-by-route/probe.md)), so our server inside an Android web view has not been run.
* **iPhone**: viable if iOS 26.4 or later (WebTransport `webview_ios` `26.4`, *FT* [w11]: MDN's mirror of Safari's version, not Apple's word on WKWebView) and the reader is not in
  Lockdown Mode or excludes the app (*FT* [w25]); a page on the app's scheme reaches our server only once the server
  lists that origin (*read*: ours refuses an origin not allowed, *FR* §7) (trial: §Results).

### A. The page kept whole over our transport, with a link

* **Works**: the release's page in the web view, unchanged; a Rust library in the app holds the QUIC connection and
  hands each frame to the page by one of the links below, the leanest the system offers: on Android shared memory with
  its journal beside a message port, else the port; on the iPhone the app's scheme; the loopback WebSocket last, the
  fallback. The page's side of the first two is one client, `client/transport/ts/app-session.ts`, which a browser never
  loads ([`page-kept-whole.md`](evidence/page-kept-whole.md) §1; *corrected 2026-12-27*: read "Today's lab form serves
  a loopback WebSocket", the form the page chose then).
* **Ours**: **kept**, the page whole (view worker, controller, store, paint, decoders, cache, report) and its
  downloader's session over the link; **new**, our Rust part (one raw QUIC session per page session) and two thin shells,
  Kotlin and Swift, that start it, serve the page and pass the network's news; nothing doubled.
  A change to the viewer is made once, in the page; a change to the wire in the server, the page and our Rust part, where
  the two mappings meet. **Small** for the network part, nothing of the viewer (*PW* §A; built in the lab trials
  [`page-whole-android.md`](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-android/docs/app/evidence/page-whole-android.md),
  [`page-whole-iphone.md`](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-iphone/docs/app/evidence/page-whole-iphone.md)).
* **Gives**: the table's right column for the network; the page's decoders, paint and gestures stay WebKit's or
  Chromium's. The way back to the browser is a transport file.
* **Cost**: the web view's renderer process, plus our QUIC, TLS and receive in the app's process: the
  baseline's cost and ours on top (*theory*). Copies socket to decoder by link: the table below (*derived*). Measured
  in processor a GiB, shared memory with its journal is the leanest on Android, under the page's own WebTransport on
  one emulator and one S23 (*measured*, ratios on one machine, below). One decoder, one painter.
* **Refuted by**: on Android, a kill or a memory far beyond the baseline's with our QUIC in the app, every arm on one
  Wi-Fi (not run: §Results); on the iPhone, painted ≠ decoded, a decode over 500 ms on one thread, or a web-content
  peak over 1.50 × Safari's ([`iphone-cell.md`](https://github.com/dary-dc/wt-pacs/blob/claude/iphone-cell-kit/docs/app/evidence/iphone-cell.md)).
* **Android**: viable by its documents: every feature of the viewer as in 0, and a loopback WebSocket is "considered
  to be from secure origins, just like HTTPS origins" (*FT* [w21]) (trial: §Results); its cost on one S23 with the loopback link: about Chrome's memory and processor (§Results, A's cost on an Android phone: one S23, 2026-12-27, the loopback link; the app a debug build beside the browser's release, so no verdict: *corrected 2026-12-28*, [`links-on-a-phone.md`](evidence/links-on-a-phone.md)) (*corrected 2026-12-27*: it read "its cost on a phone **not known**").
* **iPhone**: viable if the page paints by the bitmap hand-off (PR 796, reviewed, not merged), the phone runs iOS 17 or
  later (*FT* [w4]), and the reader is not in Lockdown Mode or excludes the app (*FT* [w25]) ([`page-paint-on-iphone.md`](evidence/page-paint-on-iphone.md); *corrected 2026-12-26*: it read "if
  WebKit paints the page on a real Apple GPU", whose cause the hand-off removes from the paint's path). The link: the app's scheme, each `didReceive` waiting for
  the main run loop (*source code*, *FT* [w19]); iOS 27's named buffer costs the page's main thread more, 1.29 × the
  scheme's in six rounds (simulator, [`iphone-named-buffer-link.md`](evidence/iphone-named-buffer-link.md)), so the scheme stays; or a loopback WebSocket, **not documented** (*FT* [w21b]) (trials:
  §Results; *corrected 2026-12-27*: said every link tried waits on the page's main thread, but the WebRTC channel
  passes it).
* **Downsides, in full** ([`route-a-downsides.md`](evidence/route-a-downsides.md), read, not run): the page's process
  ended alone on both systems, the app told after; on an iPhone WebKit ends it at 2 GB (*read*, WebKit's source;
  *corrected 2026-12-27*: said a Linux-only threshold above the phone's RAM), and the increased-memory entitlement
  raises the app's limit, not the page's process's (*derived* from WebKit's source); a WebView update kills the app (*source*); none by itself
  favours C.
* **Packed in a toolkit**: §The shells of A, below.

The links, leanest first (*corrected 2026-12-27*: this table led with the loopback WebSocket; the owner, 2026-12-27,
puts memory shared or passed first where the platform offers it and a socket last, as the fallback). Copies are from
the socket to the decoder's input, D the decoder's own (*derived*, [`link-share-or-pass.md`](evidence/link-share-or-pass.md);
the page's own WebTransport: Android 3 + D, iOS 4 + D). Platform words from the official pages, opened 2026-12-27
([`page-kept-whole.md`](evidence/page-kept-whole.md) §1 quotes them).

| link | formal name | standing | copies | threads crossed | needs |
| --- | --- | --- | --- | --- | --- |
| **1. shared memory**, Android | androidx.webkit `SharedArrayBuffer`, posted to the page's window by `WebViewCompat.postWebMessage`, read there as JavaScript's `SharedArrayBuffer`; the `journal` its notices | **alpha**: "Added in 1.19.0-alpha04"; the library's stable is 1.18.0; "APIs may be added, removed, or changed"; isolation by an allowlist with which "you acknowledge that it is OK to relax this security guarantee"; "Treat the contents as untrusted input" (*source*, [`route-a-downsides.md`](evidence/route-a-downsides.md) §5) | 1 + D | the app's Rust writes, the page's worker reads in place; the app's UI thread carries only the port's control and a wake to a reader asleep: 0.34 s a GiB decode off (emulator), 0.80 (S23), against the loopback's 0.06 and 0.07 (*measured*) | a WebView offering `WEB_MESSAGE_SHARED_ARRAY_BUFFER` (159 on the S23; not on stock 133, emulator); the origin on `Profile#setCrossOriginIsolatedAllowlist` (stable, 1.18.0) and the page's `Document-Isolation-Policy` header; a message port beside it |
| shared memory, iPhone | none found both ways; from iOS 27, app to page only: the named buffer, live, read on the page's main thread, none in a worker (simulator, [`iphone-memory-doors.md`](evidence/iphone-memory-doors.md)) | — | — | — | — |
| **2. message passing**, Android | the HTML message channel: `WebViewCompat.createWebMessageChannel`, `WebMessagePortCompat` carrying an `ArrayBuffer` | **stable**: "Added in 1.1.0"; `ArrayBuffer` from 1.8.0, WebView 116 (*source*) | 3 + D above 64 KiB, 4 + D at or below | Chromium's send on the app's UI thread at every message: 0.84 s a GiB decode off (emulator), 1.23 (S23) (*measured*; *source*: `AppWebMessagePort`, `link-total-cost.md`) | the shell's web view alone |
| message passing, iPhone | none binary to iOS 26; from 27 app to page only, a Latin-1 string on the main thread (*source*, *WA* §5.3) | — | — | — | — |
| **3. the app's scheme**, iPhone | `WKURLSchemeHandler`, its `WKURLSchemeTask` "may call this method multiple times to deliver each new portion of the data" (`didReceive(_:)`) | **stable**, iOS 11.0 (*source*) | 3–5 + D | the app's main thread at each `didReceive`, its caller waiting (*source code*, *FT* [w19]), and the page's main thread, as every way on iOS, the page's own WebTransport included | the page served on the app's scheme, as the plain shell already serves it |
| the app's scheme, Android | `shouldInterceptRequest`, "called on a thread other than the UI thread"; which thread reads the body **not documented** (*FT* [w18]) | stable | not counted | not documented | stops at nested workers (setup run 5, [`page-kept-whole.md`](evidence/page-kept-whole.md) §1) |
| **4. sockets: the loopback WebSocket**, both | the WHATWG `WebSocket` to our relay on `127.0.0.1` | Android: loopback addresses are "considered to be from secure origins, just like HTTPS origins" (*FT* [w21], [w21c]); iPhone **not documented**, WebKit's bug "Don't treat loopback addresses … as mixed content" open (*FT* [w21b]) | Android 4–6, iOS 4–5 | the relay's thread and the web view's network service; not the app's UI thread | a listener, a port, the launch's token, on Android the page server's cookie; on iOS closed in the background and reopened at the return (TN2277) |
| sockets: a WebRTC data channel | in the page from WebView 4.4 and iOS 11 (*FT* [w23]); the app's own peer needs a WebRTC library, none in the platform (*theory*) | — | not counted | on iOS it reaches our worker past the page's main thread, two peers in the page (simulator, [`iphone-memory-doors.md`](evidence/iphone-memory-doors.md)) | a WebRTC library in the app |
| sockets: our proxy under the page's own socket | `ProxyController`, "used by all WebViews in the app"; `proxyConfigurations`, iOS 17; for WebTransport or QUIC **not documented** (*FT* [w24]) | — | not counted | — | trial: §Results |

Measured, processor a GiB decode off and on (*measured*; ratios between arms interleaved on one machine; the server on
its loss bound): one API 36 emulator, × `ws`: `journal` 0.45 and 0.79, `shared` 0.48 and 0.81, `port` 0.66 and 0.89
([`ring-fewer-notices.md`](../native/evidence/ring-fewer-notices.md) §Rerun 3); one S23, two rounds, × `wt`: `journal`
0.37 and 0.77, `shared` 0.46 and 0.72 (on: one round of two), `port` 0.50 and 0.84, `ws` 0.97 and 1.08
([`page-kept-whole.md`](evidence/page-kept-whole.md) §1, its caveats).

### The shells of A

Every shell below shows our page in the system's web view, Android's `WebView` or `WKWebView` (*read*,
[`which-toolkits-run-our-page.md`](evidence/which-toolkits-run-our-page.md) §3.3, *WT*), so the page's decoders, paint,
gestures and the links above are the plain shell's in each. A shell changes only what sits beside the page, the
link it adds, and what the app carries. *CCP* is [`channels-cross-platform.md`](evidence/channels-cross-platform.md).

| shell | adds | takes away | needs | trial (§Results) |
| --- | --- | --- | --- | --- |
| **plain Kotlin and Swift** | nothing: the form the others are weighed against | — | Gradle and Xcode; on Android a page server of ours on `127.0.0.1` with a cookie ([`shell-capacitor.md`](evidence/shell-capacitor.md) §5); on iOS the app's scheme (*PW* §A) | every check on both systems but one: on Android the paint is one level from the decode in every arm, which the viewer's own check fails (*measured*, emulator and simulator, behaviour only; *corrected 2026-12-27*: read "viable on both, every check") |
| **Tauri 2** | its commands as a link: JSON text on Android ("Android does not have support to reading the request body"), binary over `ipc://` on iOS (*read*, *CCP* §6) | nothing of the plain shell's links | its toolchain; "no C ABI or plugin class between our Rust and the bridge" (*read*, there) | run: level with the plain shell on behaviour on both systems, Android with its page server replaced (*measured*, emulator and simulator, behaviour only, iOS run 51683813039, 12-24; Android run 51718621527, 12-25, [`viewer-in-tauri.md`](../native/evidence/viewer-in-tauri.md)); not covered: the viewer's paint check passing on Android (one level off, as every shell), our link, a phone (*corrected 2026-12-27*: read "not run; viable by its sources (*WT* §3.3)") |
| **Capacitor** | its Java and Swift, its server serving the page from the app's files, its JSON bridge injected into every page of the app's origin, its plugins (files, sharing, sign-in) | Android's page server and its cookie: no socket of ours for the page | Node and its tooling; the shell answers the paths with no extension, which Capacitor routes to `index.html`; our CSP and isolation headers added by the shell or absent ([`shell-capacitor.md`](evidence/shell-capacitor.md) §5) | every check equal to the plain shell's, so on Android the paint one level from the decode in every arm, a failure of the viewer's check (*measured*, API 36 emulator, iOS 26.2 simulator, behaviour only, there §Verdict; *corrected 2026-12-27*: read "viable on both, every check the plain shell's") |
| **React Native** | a second JavaScript engine beside the page's, React's libraries for screens beside the page, a minor release every two months to follow | nothing on a frame's way: React Native is on no step of it (*theory*, there) | Node, Metro and Codegen; on iOS a web view component of our own for the scheme link (the community web view takes our proxy unchanged, the WebSocket only) ([`shell-react-native.md`](evidence/shell-react-native.md) §2, §5) | with our own component, every check equal to the plain shell's, the Android paint's failure included (*measured*, API 36 emulator, iOS 18.6 simulator, behaviour only, there §Trial; *corrected 2026-12-27*, as Capacitor's) |
| **Flutter** | the system's web view by a plugin; platform channels that serialise and hop (*CCP* §2) | nothing of the plain shell's links | a plugin for the web view | not run: it would re-test the plain shell's web view (*WT* §3.3) |
| **Compose Multiplatform** | the system's web view by a plugin (*WT* §3.3) | the same | a plugin for the web view; Kotlin's C interop, **Beta** and opt-in on iOS (*source*, *CCP* §8) | not run, as Flutter |
| **.NET MAUI** | `HybridWebView`, "hosting arbitrary HTML/JS/CSS content in a web view"; messages whose "parameters and return values are JSON encoded"; .NET's runtime beside our Rust (*source*, *CCP* §3) | the same | .NET 10 for a binary answer to the page's fetch (`WebResourceRequested`), and "Android does not support custom schemes" (*source*, there); our Rust from C# on iOS **not known** (*FT*) | not run, as Flutter |

Read across (*derived*): no shell gives route A a feature the plain shell lacks, and only Tauri adds a link, its
commands; Capacitor, React Native and Tauri, the three run, carried the page as the plain shell did, its Android paint's failure
included (Tauri: iOS run 51683813039, 12-24; Android run 51718621527, 12-25, Android with its page server replaced; *corrected 2026-12-27*: read "Capacitor and React Native, the two run"). A shell is chosen for what sits beside the page (plugins, screens in one
language) against the code, the engine or the runtime it adds.

### B. The page keeps its controls; our core and painter draw under it

* **Works**: the release's controls in a transparent web view (WebKit: "if (!opaque) backgroundColor = … transparentBlack",
  *source*, *WA* c1); under it our Rust core decodes and paints on a native surface; each gesture crosses as one
  message of 16–200 bytes; no frame byte crosses (K-h).
* **Ours**: **kept**, the page's controls (viewer, touch, slider, list, pairing, status line); **replaced**, the page's
  half of the view by a messenger, and the view worker's plan, store, paint, downloader and decoders by our Rust under it;
  **new**, the Kotlin and Swift carriers of the view's messages, the WebSocket where UDP is blocked, the report and the
  strip carried back; **doubled** while the browser's viewer ships, the decoders, the painter and the plan, kept equal to
  the web's for good. Every change below the controls is made in two languages at least, plus the view's message
  contract. **Large** (*PW* §B, §The standing cost).
* **Gives**: the frames in the app's own process (memory signals, native decoders); its page needs no WebAssembly,
  WebGL2 or WebTransport, which Lockdown Mode removes (*theory*, not run there). Loses the strip and the telemetry
  until carried.
* **Cost**: the web view for the controls and the app with its decoder and painter; two copies decode to screen (*source*,
  *WA* c1); the hop of a gesture, not of a frame.
* **Refuted by**: a gesture's message waiting a reader can feel, or a paint that differs from the web's.
* **Android**: viable by its documents: every feature as in 0 or our core's, the painter on GL ES `R16UI` or Vulkan
  `R16_UINT` (*FT* [p19, p20]) (trial: §Results). **iPhone**: viable if the transparent page shows our surface under
  it: `isOpaque = false` reaches the content view in WebKit's source, while Apple's `opaque` "has no effect in
  system-provided classes" (*source code*, *FT* [w22]); the painter on Metal `r16Uint` (*FT* [p21]) (trial: §Results).

### C. No web page

Every C route shares: our Rust core holds the session, the native decoders and the wgpu painter; every screen is
written again: B's pieces replaced and doubled, and every control and screen **replaced** once per toolkit, twice with
Kotlin and Swift, and **doubled** with the browser's; a change to a control is made in the browser's JavaScript and the
toolkit (or Kotlin and Swift). **Large**, B's plus every screen; **larger** with Kotlin and Swift (*PW* §C).
`client/native`'s planner differs from the browser's in cases a reader meets and lacks whole behaviours
([`plan-parity.md`](../native/evidence/plan-parity.md)); a second client beside the browser's; no link but the toolkit's
binding, one call a gesture; the frames in the app's process; 0–1 copies to the decoder (*RC* §1). It is refuted for all of them by a reader's gesture or a paint the
toolkit cannot give exact. Each differs in its screens:

| route | works | ours, beside the shared pieces | cost beside the shared one | Android | iPhone |
| --- | --- | --- | --- | --- | --- |
| **Swift and Kotlin screens** (N-pl) | each platform's own screens over the core | every screen twice, Swift and Kotlin | two screen codes | viable by its documents: the platform's gestures, the painter on GL ES or Vulkan (*FT* [p17, p19, p20]) (trial: §Results) | viable by its documents: the platform's gestures, the painter on Metal (*FT* [p18, p21]) (trial: §Results) |
| **Compose** (N-co, Multiplatform on iOS) | Kotlin screens, the core by UniFFI | every screen once, in Kotlin | six or seven copies to the screen (*derived*, *WA* 5.9) | viable if our painter draws in an `AndroidExternalSurface` (*FT* [t2]) (trial: §Results) | viable if our painter draws in a `UIKitView` with a Metal layer (*FT* [t2]); Compose Multiplatform "Stable" on iOS (*source*, *WA* O40) (trial: §Results) |
| **React Native** (N-rn) | JavaScript screens, the browser's planner run as it is, the core by a binding | every screen once, in JavaScript; the browser's plan **kept**, not doubled (*PW* §C) | nine copies socket to screen; the JavaScript thread holds the order (*derived*, *WA* 5.7) | viable if our painter is a Fabric native component (*FT* [t2]); the memory warning by a native module of ours, `memoryWarning` being documented for iOS only (*FT* [t10], *theory*) (trials: §Results) | viable if, as Android, our painter is a Fabric native component (*FT* [t2]) (trials: §Results) |
| **Flutter** (N-fl) | Dart screens, `dart:ffi` to the core | every screen once, in Dart | ten copies to the screen, nine on iOS (*derived*, *WA* 5.8) | viable if our painter draws in a `SurfaceProducer`, which "Uses a Surface" (*FT* [t2]) (trial: §Results) | viable if our Rust hands Flutter a `CVPixelBuffer` a frame or a platform view, whose hybrid composition "degrades Flutter FPS" (*FT* [t2]) (trial: §Results) |
| **.NET MAUI** (N-ma) | C# screens, our Rust as a native library (*source*, *WA* O46) | every screen in C#; not run | .NET's runtime beside the Rust's | viable if a handler's native view hosts our surface (*FT* [t2]); Android 7 and up for .NET 11 (*source*, *WA* O43); not run | **not known**: C# to a static library by `__Internal` is documented for Xamarin.iOS, its predecessor, only (*source*, *WA* O82) |
| **all Rust** (N-ru) | the core grown; a Slint window | every screen once, in Rust; a little Java of ours for the system's word on Android | one language; fewer toolkit layers | viable if built with Slint's `unstable-wgpu-30`, which "may change in future minor releases", on Android since 1.14 (*FT* [t2]) (trial: §Results; *corrected 2026-12-27*: read "viable if a flick faster than 200 ms is not needed", a limit no trial tried) | **not known**: the wgpu texture on iOS not documented, Slint on iOS a "tech-preview" (*FT* [t2], [t12]); no Kotlin or Swift of ours a must (*derived*, [`rust-only-how-far.md`](evidence/rust-only-how-far.md)) (trial: §Results) |
| **our JavaScript on the system's engine** (N-js) | the planner in a script engine, no web view; network, decode, paint, screens native | **kept**: the planner and the pure helpers, named by module in [`which-toolkits-run-our-page.md`](evidence/which-toolkits-run-our-page.md) §4; screens per platform (*derived*) | an engine beside the core; Android's `JavaScriptEngine` is "a connection to an isolated process" (*source*), a link | viable by its sources, in-process with a bundled engine (*derived*, [`engine-without-web-view.md`](evidence/engine-without-web-view.md)); not run | viable by its sources, interpreted only: no ordinary App Store app compiles script to machine code (*source*, there); the planner's time interpreted **not known** |
| **Valdi** | TypeScript compiled to native views; our wgpu view in a `<custom-view>`, a `UIView` or `View` (*source*) | the screens again in TypeScript | a stable 1.0 from Snap | **not known**: a GPU surface in its custom view read, not run ([`routes-wide-search.md`](evidence/routes-wide-search.md) §7) | **not known**, as Android |

No toolkit with its own script engine runs more of our page than the planner: workers, WebAssembly, WebGL2, WebCodecs,
WebTransport and the private files are replaced natively in each, so each is a C route; the rest only pack the page in
a web view (*read*, not run, [`which-toolkits-run-our-page.md`](evidence/which-toolkits-run-our-page.md)). WebF, its own
HTML and CSS on Flutter, runs our screens' HTML and part of their CSS, none of P2 to P5, and a Flutter texture can sit
in its DOM: route B's form with a second engine, below route B in the web view, GPL-3.0 unless bought (*read* in its
0.24.27 source, [`webf-runs-the-page.md`](evidence/webf-runs-the-page.md)); its trial (an emulator and a simulator,
behaviour) saw the viewer stop at `new Worker` as read, the page fail to open from the app's files, and a finger reach
script only inside WebF's own element (§6).

### D. No Rust of ours: the rewrite with a QUIC library we choose

* **Works**: the screens, the plan and the session written in each toolkit's language; the QUIC bought. Every toolkit
  calls C, and C libraries document phone builds: Cloudflare quiche and LSQUIC reach the server over raw QUIC
  (`wt-pacs/1`, off by default today, which would become a shipped path); `web-transport-ffi` 0.4.0 (quinn under UniFFI, a
  Swift package for iOS 16, a Kotlin package for Android `minSdk` 24) is the one library documented on both phones that
  speaks WebTransport, so the server stays unchanged; on the iPhone, Apple's Network framework gives raw QUIC at no size
  (*source*, [`rewrite-with-chosen-quic.md`](evidence/rewrite-with-chosen-quic.md), *RQ*, §The answer).
* **Ours**: every piece of 0 **replaced**, twice with Swift and Kotlin, and **doubled** with the browser's: the wire,
  the exactness check and the plan in two more languages. **Largest**: nothing of our client runs in the app (*PW* §D).
* **Gives**: a QUIC its keeper maintains. **Loses**: our levers on the transport: `web-transport-ffi` 0.4.0 exposes no socket
  choice, no move and no 0-RTT, and "Each session buffers at most 10 MB of stream data you have not read"; Network
  framework's QUIC options carry no congestion controller and no 0-RTT, and its QUIC moves only by `.handover` on its
  `NWParameters` (*source*, *RQ* §The answer, *FT* [p8b]; untried).
* **Refuted by**: a refused session or a frame not exact in either of the two trials *RQ* §3 names (Swift and Kotlin
  over `web-transport-ffi`; Network framework beside quiche over `wt-pacs/1`).
* **Android** and **iPhone**: viable by their sources (trials: §Results).

Beside the rewrite over our Rust (*RQ* §4, *PW* §C, §D; *derived*):

| | C, over our Rust | D, with a chosen library |
| --- | --- | --- |
| kept of our client | the session (asks, plan, envelope, check) and quinn, the server's QUIC, under every toolkit | none |
| written again | the screens | the screens, the session and the plan, twice with Swift and Kotlin |
| the server | raw QUIC (`wt-pacs/1`) shipped, off by default today: `client/native` speaks raw QUIC only (*PW* §B) | unchanged with `web-transport-ffi`; raw QUIC shipped with the others |
| the transport's levers | ours (the socket's network, quinn's `Endpoint::rebind`) | the library's: none of those with `web-transport-ffi` 0.4.0 |
| one behaviour across phones and the browser | the Rust session on every phone | only if both phones take the same library |
| size, run | large; trials on emulators and simulators for every C toolkit but MAUI, Valdi and an engine alone | largest; the transport alone run (§Results) |

### Ruled out, each by its source

* **Any other browser engine on iOS** (BrowserEngineKit): the app's "primary focus" must be "web browsing
  functionality", and distributed "solely" in the EU or Japan (*source*, Apple, [`routes-wide-search.md`](evidence/routes-wide-search.md) §2).
* **An embedded Chromium on Android**: none is maintained; "The WebLayer API is deprecated as of M108" (*source*, there).
* **Servo with our page**: "Implement WebTransport" is open (*source*, there).
* **Unity as a part of an app**: "Unity supports only full-screen rendering" (*source*, there §3).
* **Drawing on the server**: frames not exact, against the goal (there §4).
* **A native player** (`AVPlayerLayer`) for the picture: not exact (*theory*, *WA* c3).

Not framed here and still standing, each in its page: the viewer in Safari with a web extension (K-i, *RC* §1),
GeckoView, Skip, Lynx, Qt, Godot ([`routes-wide-search.md`](evidence/routes-wide-search.md) §5).

## Results, after the theory

Each result kept, the claim it checks, what ran and **what did not run in it**, checked in the code at the run's commit
(2026-12-26). **Counts**: *yes* as the claim reads; *with a limit* named; *no*, it does not measure that claim. No time
from an emulator, a simulator or a runner is a phone's; a ratio stands only between arms of one run.

| claim checked | what ran | what did not run | counts |
| --- | --- | --- | --- |
| A, B and every C trial run the release's series exact on both systems | A: the relay library in the app's process (`System.loadLibrary`, Android; linked static, iOS), 56 of 56 exact, 3 of 3 (*measured*, API 36 emulator, iOS 26.2 simulator, [`page-whole-android.md`](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-android/docs/app/evidence/page-whole-android.md), [`page-whole-iphone.md`](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-iphone/docs/app/evidence/page-whole-iphone.md)); on Android over §1's recommended link as well, `app-session.ts` on shared memory with its journal or the port, each exact and proved by what carried its bytes, the app alive under the page's rubbish on its ports and its shared memory once the carrier drops a message that is not text (a buffer on a session's port killed it before, run 52169332201; alive, run 52176005281), one unexplained death in 54 visits, not recurring in 40 more ([`app-death-on-the-port.md`](evidence/app-death-on-the-port.md)) (*measured*, API 36 emulator, WebView 133 and 162, three runs and a rerun, [`app-links-in-the-whole-app.md`](evidence/app-links-in-the-whole-app.md)); B: `app-painter` under the page, every check on an Android 36 emulator, 23 of 24 visits on the iOS 18.6 and 26.2 simulators ([`under-page-whole.md`](https://github.com/dary-dc/wt-pacs/blob/claude/under-page-whole-fix-2/docs/native/evidence/under-page-whole.md)); C: Swift and Kotlin ([`swift-app.md`](../native/evidence/swift-app.md) on the iOS 18.6, 26.2 and 26.5 simulators, Kotlin as the Compose trial's Android half), Compose ([`compose-app.md`](../native/evidence/compose-app.md), Android 16 emulator, iOS 18.6 simulator), React Native ([`react-native-app.md`](../native/evidence/react-native-app.md)), Flutter ([`flutter-app.md`](../native/evidence/flutter-app.md)), all Rust (the slider's row below) | a phone; a network change in A's trials; MAUI, Valdi, our JavaScript on the system's engine; its review's one blocker (the iPhone shell's older rig dials without the key) is in flight | yes, behaviour |
| A survives the page's process ending | the shells' recovery (a new web view on Android, a reload on iOS, the slice kept by the shell): back on the same series after 27 of 27 forced deaths (crash in the fill, kill at rest, the app killed and reopened), 25 on the stored slice and two iOS crashes in a fill's first seconds as a first visit; on iOS every frame a page dead in its fill had taken sent again, nothing ended by a low-memory signal; the frames the cache had written not sent again, 4 to 26 of 56 the dead page held unwritten sent again on Android; without the handler the Android app ended and the iOS view went blank (*measured*, API 36 emulator with WebView 133 and 162, iOS 26.2 simulator, [`route-a-process-gone.md`](evidence/route-a-process-gone.md)) | a phone's memory limits (every death forced); the iOS scheme link; the page keeping its own slice; the shared ring's leak fixed | yes, behaviour |
| the page dials for itself inside the app (route 0) | Android: 32 MiB exact from `appassets.androidplatform.net` with `serverCertificateHashes`, **from a stand-in server**, `wt_server.py` (aioquic 1.2.0) on the runner (*measured*, emulator, WebView 133 and 162, [`probe.md`](evidence/features-by-route/probe.md)); iOS: no `WebTransport` on 26.2; on 26.5 our server's 32 frames exact, from the app's scheme only once the server lists its origin, 3 of 3 (*measured*, simulators, *FR* §7) | **our server inside an Android web view**; a phone | with a limit: a stand-in server on Android |
| the page's decoders inside the app's web view | iOS: a page on the app's scheme never isolated with COOP and COEP sent, so one thread a decoder (*measured*, simulator, *FR* §7); Android: WebCodecs AV1 exact, both layouts, WebView 133 and 162 (*measured*, emulator, *FR* §7) | a phone; AV1 in an iOS shell (not supported on the runner's chip) | yes, behaviour |
| the page's paint on WebKit | the transferred canvas stalled about 15 s and lost its context on macOS runners; PR 796's bitmap hand-off never stalled there and painted exact, stepped, jumped and played cine in our WKWebView shell on the iOS 18.6 and 26.2 simulators ([`page-paint-on-iphone.md`](evidence/page-paint-on-iphone.md) §3, §5); in Lockdown Mode the page had no WebAssembly, WebGL2, `WebTransport` or `VideoDecoder` (iOS 26.5 simulator, *FR* §7) (*measured*) | a real Apple GPU; a device | yes, behaviour |
| the links inside the app | a loopback WebSocket from the app's loopback or asset origin on Android, and on iOS from the app's scheme only, an https page unable to open `ws://127.0.0.1` (*FR* §4); the scheme streamed piece by piece (simulator); shared memory by the alpha `androidx.webkit` library, WebView 159 and 162 (*WA* 5.4); a WebRTC data channel to our worker past the page's main thread, two peers in the page, and iOS 27's named buffer, live, on the main thread ([`iphone-memory-doors.md`](evidence/iphone-memory-doors.md)); the whole page over iOS 27's named buffer, a ring of slots each its own buffer, exact, its main thread about 1.3 × the scheme's, so the scheme stays (run 52184899878, [`iphone-named-buffer-link.md`](evidence/iphone-named-buffer-link.md)); the page's WebSocket through the app's proxy over our QUIC, and WKWebView's WebTransport round the proxy ([`page-through-our-proxy.md`](evidence/page-through-our-proxy.md)) (*measured*, emulators and simulators) | a phone; the app's own WebRTC peer; a network | yes, behaviour |
| the all-Rust slider follows a flick | with the flick branch's fix (a `TouchArea` over Slint's slider), 15 of 15 in each visit with the slider kept or three-button navigation, every arm an `input swipe` over 200, 800 or 3 000 ms or an `input motionevent`; the misses only in the visits without the fix, `undone` 12 of 15 and `aside` 14 of 15 (*measured*, API 36 emulator, [`rust-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/rust-app-flick/docs/native/evidence/rust-app.md) l. 258, 377–381); on iOS a drag through Slint's own events only (*measured*, simulator, there) | a swipe under 200 ms; a finger; a flick on iOS; `claude/rust-app-drag-fix`'s "Eight failures … are the swipes of 200 ms" are of an app without the flick's fix, which that branch does not hold: superseded for the slider; the two branches are not merged together | yes, behaviour |
| ours notices and recovers faster than the page at a change (Android): +0.08–0.09 s at Wi-Fi lost, a tie at its return and at a port change, +0.14–0.19 s with both down, the page giving up owed frames at a silent Wi-Fi (12 of 14 fills not done in 120 s against 5 of 13) | the page in the web view against our `switch-client`, both through the emulator's one NAT, 15 rounds a kind (*measured*, Android 16 emulator, WebView 162, [`reconnect-after-a-loss.md`](https://github.com/dary-dc/wt-pacs/blob/claude/reconnect-move-by-case/docs/native/evidence/reconnect-after-a-loss.md) §9, [`native-gain-android.md`](evidence/native-gain-android.md)) | ours **inside an app**: it ran from `adb shell` as a command-line client; a phone; both silent-Wi-Fi fixes (PRs 979, 976) | with a limit: ours not in an app |
| ours notices a change on Apple's system | our QUIC client told by the OS at its first send, about 0.1 s (93–113 ms after the cut began; *corrected 2026-12-26*: said under 0.1 s); the path monitor silent (*measured*, macos-15 and 26 runners, loopback, [`native-change-on-apple.md`](https://github.com/dary-dc/wt-pacs/blob/claude/native-change-on-apple/docs/transport/evidence/native-change-on-apple.md)) | an iPhone, an app, a real network change | with a limit: a Mac's loopback |
| our QUIC on a lossy link is at least the page's WebTransport | `lab/native-arms` (at `04fd9e7f4`) against headless Chrome 158 through one 20 Mbit/s relay (*measured*, Linux runners, [`native-transport-arms.md`](https://github.com/dary-dc/wt-pacs/blob/claude/native-transport-arms/docs/transport/evidence/native-transport-arms.md)) | any phone or emulator; a change | yes, on Linux |
| a sender faster than the client drains: our Rust client loses 4.4 × Chromium's packets under `bbr`, sent 1.44 × each byte needed against 1.11 ×; 1.16–1.21 × under the server's loss bound | the carrier inside the app and the web view, the server on the emulator itself (*measured*, android-36 emulator, `rmem_max` 256 KiB, [`rust-client-drain.md`](../native/evidence/rust-client-drain.md), [`asked-frame-steps.md`](../native/evidence/asked-frame-steps.md)) | a link slower than the client reads: on loopback the sender outruns the client's socket; on a phone's link that is not expected (*theory*) | yes, on loopback only |
| a frame asked alone: 21.4 against 21.7 ms decode off, 47.0 against 48.7 on; ~30 ms steps under `bbr`, none under `bbr-bound` (43.6 ms under `bbr` against 14.3 under `bbr-bound`, [`asked-frame-steps.md`](../native/evidence/asked-frame-steps.md) §Results; *corrected 2026-12-26*: read as plain `bbr`, no page linked) | 21.4 ms: `loopback-relay` as its own process on the device; 43.6 and 14.3: the carrier inside the app; server on the device | the 21.4 arm's client inside the app | with a limit: a stand-in process |
| the loopback link costs about the baseline over a session: 0.96 and 1.02 × its processor a GiB decode off, 0.94 and 1.00 on; on the iPhone the scheme 1.07 and 1.03 × the loopback | `wt`: the web view's own QUIC in the app; `ws`: the relay as a separate process on the device, its time counted; server on the device; iOS: both arms through the relay on the Mac (*measured*, two runs, [`link-total-cost.md`](evidence/link-total-cost.md)) | our client in the app's process; a network | with a limit: a stand-in process, one hop more than a built route (the page's own words) |
| A's memory: the app's peak 286 MiB with the loopback against 234 with the page's WebTransport decode off, 358 against 306 on | the relay as its own process on the device, its PSS added in every arm (*measured*, one run, emulator, [`ring-fewer-notices.md`](../native/evidence/ring-fewer-notices.md)) | our client in the app's process | with a limit: app, web view and a separate relay |
| the page kept ÷ Compose, memory and processor: 1.90 × at peak and 1.73 × processor (emulator), 1.21 × and 1.82 × (one S23) | the page with a Kotlin WebSocket; **its QUIC in a relay on the runner or the laptop**, Compose and Chrome with their own QUIC; on the S23 the page's frames over USB, the others over Wi-Fi (*read*, `Carrier.kt` at `63d2333c8`, [`client-cost-emulated.md`](evidence/client-cost-emulated.md) §The arms) | our QUIC on the device; one network for all arms | **no: not a cost of route A.** What it shows: the page painted exact inside a web view on one phone, 30 of 30 visits, no kill of any arm. Route A's cost on the S23: the next row |
| A's cost on an Android phone, our QUIC in the app's own process, every arm on one Wi-Fi | one server on the laptop, four arms over the phone's one 5 GHz Wi-Fi, seven rounds in seeded orders, 28 of 28 visits exact, each arm proved by the server's ALPN and the app's relay, none killed: (a) route A, the relay in the app's process (`Relay.start`, arm64) to the page **over the loopback WebSocket**; (b) the same app, the web view's own WebTransport; (c) Chrome Beta 161, what we ship; (d) the Compose trial. Paired by round, median (range): (a) ÷ (c) 0.90 (0.85–0.93) at peak memory, the bound 1.5; processor 0.93 (0.88–0.99) at the visit's end, 15 s after the fill, and **1.05 (0.98–1.09) at the fill's end**: Chrome's lead is its browser's own work after the fill, about 1 s, its page's renderer flat ([by sample](https://github.com/dary-dc/wt-pacs/blob/b3c8f71240/docs/queue/PHONE-ROUTE-A-COST-2026-12-27.md), *corrected 12-27*: it read "0.93 (0.88–0.99) processor, the bound 1.5"); (a) ÷ (d) 1.33 (1.31–1.37) at peak, the bound 2.5, and 1.83 (1.71–1.91) processor; (a) ÷ (b) 1.01 (0.99–1.18) and 1.01 (0.94–1.06); after 15 s (a) holds 7 MiB more than (b) (−2.7 to 48.4 by round); first picture 393, 396 and 435 ms for (a), (b), (c); received over the Wi-Fi, 1.05, 1.04, 1.14 and 1.33 × each byte of the series. The protocol's table, pushed at `1458f17e7d` before the first counted visit, reads **stands**: none of its three refutations met (*measured*, one S23, WebView 159, [`page-whole-phone-cost.md`](https://github.com/dary-dc/wt-pacs/blob/67de9fc7777b16acfd49acf2ff655a51c7c67818/docs/app/evidence/page-whole-phone-cost.md) on `claude/page-whole-phone-results`, the record [`PHONE-ROUTE-A-COST-2026-12-27.md`](https://github.com/dary-dc/wt-pacs/blob/207e9c878288eb9dd857bc83e623f217ac5f7a8f/docs/queue/PHONE-ROUTE-A-COST-2026-12-27.md) §Results as corrected after its review, [raw rows](https://github.com/dary-dc/wt-pacs/tree/207e9c878288eb9dd857bc83e623f217ac5f7a8f/docs/phone-rows/raw/2026-12-27/route-a-cost)) | the app a debug build (`assembleDebug`) beside the browser's release build, so the processor ratios are no verdict (*corrected 2026-12-28*, [`links-on-a-phone.md`](evidence/links-on-a-phone.md)); the link with shared memory: on this S23 the loopback costs more processor and less peak memory than it, so it is no upper bound on memory; a long session; a slow or lossy link; a phone with less memory; a whole native viewer (Compose has no tools, no study list). The peak is sampled about every 2.2 s and is a transient after the fill, read once: it cannot judge (a) − (b) at peak or (a) ÷ (c) against the predicted 0.9 edge; it carries both bounds by a *derived* margin, (a)'s true peak 474–576 MiB over its highest reading for 1.5 × Chrome and 633–684 for 2.5 × Compose, against a largest rise of 267 MiB between two of its readings. Processor is the arm's own processes', start-up included, not the system's share | with a limit: one S23 (Android 16), one series (`dbts_a1`), close Wi-Fi, one day, cold visits |
| UDP dropped: our relay gives up QUIC at 1 s, first picture 2 529 ms against 1 268 (Android), 2 593 against 2 175 (iPhone) | the relay library in the app, server on the runner, the drop a firewall rule there (*measured*, emulator 3 rounds, simulator; the trials above) | a phone; the page's own fallback in the same rig (4 148 ms in headless Chromium, another rig, [`websocket-fallback.md`](../transport/evidence/websocket-fallback.md)) | yes, behaviour |
| the page's own WebSocket inside the app when UDP gets no answer | the page alone in the shell on one S23, the server on the laptop over home Wi-Fi: 5 of 5 exact over WebTransport, 5 of 5 over the WebSocket when UDP is silent (*measured*, WebView 159) | ours; interleaved arms; the 4.4 s first picture is seen, not pre-registered | yes, the baseline's fallback |
| the app away and back: the loopback socket kept through 600 s frozen, 12 of 12 ([`page-kept-whole.md`](evidence/page-kept-whole.md) §8) | the web view in the shell, **the relay on the runner behind `adb reverse`** | the in-app relay frozen: its listener and its UDP socket ran on the host; the trials' 60 s visit is the only in-app return, not frozen | **no** for the in-app relay; yes for the web view's socket |
| the main thread: Android's port to our worker carries every frame through a held main thread; on the iPhone every way tried waits +18 to +35 ms p50 | frames made by the app's own Kotlin or Swift, no network (*measured*, emulator; iOS 18.6 to 26.5 simulators, [`port-to-worker.md`](evidence/port-to-worker.md)) | our QUIC; a device | yes, behaviour |
| the page untouched through our proxy keeps its socket across four Wi-Fi switches | `page-relay` as an `adb shell` process on the emulator (*measured*, [`page-through-our-proxy.md`](evidence/page-through-our-proxy.md)) | the proxy inside an app; any change on iOS | yes, as the page says: no relay inside an app |
| B ends the idle wait at a change on the system's word, 178–459 ms over 3 rounds | `app-painter` with our core inside the app (*measured*, emulator, [`under-page-whole.md`](https://github.com/dary-dc/wt-pacs/blob/claude/under-page-whole-fix-2/docs/native/evidence/under-page-whole.md)) | a phone; its second fix's blocker (a session dying right after its dial waits for a gesture) | yes, behaviour |
| D: `web-transport-ffi` opens our server's WebTransport unchanged, no Rust of ours in the app | the library as published (0.4.0, its Swift archive and Android AAR), wrong pin refused, 56 of 56 exact by fill and by asks; on the emulator Wi-Fi turned off with no stream in flight, the session kept (*measured*, Android 16 emulator, iOS 26.5 simulator, [`chosen-quic-webtransport.md`](evidence/chosen-quic-webtransport.md)) | a phone; any time; whether the server saw a new address at the change | yes, behaviour only |
| D: raw QUIC (`wt-pacs/1`) from a library or system client | quiche on Android: 56 of 56 exact and a move from Wi-Fi to cellular carried; on iOS Network framework's iOS 26 `NetworkConnection` 56 of 56 exact, the server unchanged, a wrong certificate refused; its older `NWConnectionGroup` put the asks on a stream the server does not read, no frame (*measured*, one Android emulator, iOS 26.5 simulator, [`chosen-quic-raw.md`](evidence/chosen-quic-raw.md)) | a phone; any time; an iPhone before iOS 26 | yes, behaviour only |
| A packed in React Native: the plain shell's checks on both systems, the QUIC client in the app's own process | the plain shell's relay, page server and visits compiled into a React Native 0.81.6 app, our own web view component, both apps interleaved, 2 runs (*measured*, API 36 emulator, iOS 18.6 simulator, [`shell-react-native.md`](evidence/shell-react-native.md) §Trial) | a phone; any time; iOS touches by the system; `react-native-webview` | yes, behaviour only; on iOS the page at one of two heights in both shells alike (*corrected 2026-12-26*: was one React Native layout of eight), its cause queued; on Android the paint one level from the decode in both shells alike, a failure of the viewer's check (*corrected 2026-12-27*: was read as passing); its cause, the place pass's filter on the emulator's renderer, is found on a branch not joined here (§What is not in yet) |
| React Native runs part of our page itself, with no web view | with no web view it ran the page's planner and consumer unchanged on a worker runtime, a frame lent from Rust's memory with no copy and painted equal to the decoded one (*measured*, emulator and simulator, behaviour only, [`react-native-runs-the-page.md`](evidence/react-native-runs-the-page.md) §11); never the page's workers, WebAssembly, WebGL or screens (*derived*, there). React Native 0.89.1, `react-native-worklets` 0.15.0, `react-native-webgpu` 0.30.0, `client/` at `2c2fc1849`; 56 of 56 frames in two launches a system, each of the six checks with a mutant failing in it; the Android 36 `google_apis` x86_64 emulator under SwiftShader's Vulkan, an iPhone 11 simulator on iOS 26.2 (there, §11 and its fixtures) | a phone; any time; the WebAssembly hasher, stood in by a module that throws and never called (there, §11) | yes, behaviour only |
| A packed in Capacitor: its own server serves the page from the app's files, the plain shell's checks on both systems | the plain shell's relay in a Capacitor 9.2.1 app, `https://localhost` (Android) and `capacitor://localhost` (iOS), against the plain shell, interleaved, 2 rounds, a mutant without the key (*measured*, API 36 emulator WebView 133, iOS 26.2 simulator, [`shell-capacitor.md`](evidence/shell-capacitor.md) §Results) | a phone; any time; Capacitor's JSON bridge as a link | yes, behaviour only; on Android the paint one level from the decode in every arm, the plain shell's included, as React Native's row (*corrected 2026-12-27* there) |
| the page's re-dial adds 0.2–0.3 s at a Wi-Fi loss since PR 873 | page variants in the web view, no client of ours (*measured*, emulator, WebView 162, [`redial-after-a-drop.md`](../transport/evidence/redial-after-a-drop.md) §5) | a phone | yes, the baseline |
| the S23: the page in the shell exact and painted (3 of 3, read-backs 0); the local links timed (the message port 3.49 ms a paced frame, a 34 MB fill 57.5 ms; the scheme 10.98 and 299.5) | the shell to a relay on the laptop over USB; the links against an echo server inside the app (*measured*, one S23, WebView 159, the work ledger's rows of 2026-12-25) | QUIC of ours on the phone; a network's time | with a limit: behaviour, and the links apart from a network |
| the decoders in the web view against Chrome on the S23 | Chrome Beta 161 against WebView 159, six loads paired by temperature: undecided, within 10 % at 2 to 4 decoders (*measured*) | the same version on both sides | with a limit: two versions |

Not checked here: the server restart's 0.4 s reset under B ([`server-restart.md`](https://github.com/dary-dc/wt-pacs/blob/claude/under-page-whole-restart-unheard/docs/transport/evidence/server-restart.md)), its review owed.

## Each choice and the runs under it

Kept current by the rule that a new figure reaches the old choices (2026-12-27): a choice names beside it the run each
figure comes from. **Phone** is one S23 unless named; an emulator or a simulator orders arms only, its times no phone's.

| choice | the figures it rests on | run, date | from |
| --- | --- | --- | --- |
| route A first, the page kept whole over our transport | the owner's word, 12-25; on Android about Chrome's memory and processor (0.90 ×, 1.05 × at the fill's end), 1.33 × and 1.83 × the Compose trial, with the loopback link (§Results), the app a debug build beside the browser's release, so no verdict: *corrected 2026-12-28*, [`links-on-a-phone.md`](evidence/links-on-a-phone.md) | `PHONE-ROUTE-A-COST-2026-12-27` on `claude/work-ledger`, 12-27 | phone |
| on Android, shared memory with its journal first, the port, the scheme, the loopback last | the owner's word, 12-27; processor a GiB, decode off then on: journal 6.2 and 30.9 s, port 8.4 and 33.7, loopback 16.5 and 43.3 (`page-kept-whole.md` §1; the web view's own reference stalled in 3 of 4 visits); the scheme's place is the owner's rule only, no Android figure for it (on Android it stops at nested workers) | the links sitting, kit of run 51923069213, 12-26 | phone, two rounds, both ends on it |
| the same | journal 0.45 and 0.79 × the loopback's ([`ring-fewer-notices.md`](../native/evidence/ring-fewer-notices.md) §Rerun 3) | run 51896160970, 12-26 | emulator |
| *withdrawn*: the loopback first, shared memory "1.30 × in total" | the ring with a notice a write ([`link-total-cost.md`](evidence/link-total-cost.md)), and §6's held tail | run 51845614987, 12-25; `local-link-cost.md` | emulator; theory |
| on the iPhone, the app's scheme | leads, the loopback level; no way skips the page's main thread ([`leanest-link-on-the-iphone.md`](evidence/leanest-link-on-the-iphone.md)); iOS 27's named buffer costs the page's main thread 1.29 × the scheme's, above it in 5 of 6 rounds ([`iphone-named-buffer-link.md`](evidence/iphone-named-buffer-link.md)) | run 51834414809, 12-25; run 52184899878, 12-27 | simulators |
| no link binds the network's speed | the scheme 10.98 ms a paced frame, the port 3.52, against 53–65 ms on the network ([`local-link-cost.md`](../native/evidence/local-link-cost.md) §6) | the probe's rows `2026-12-22/phone-sitting-1`, 12-22; the network's from `sitting-cellular`, LTE, 12-10 | phone |
| the relay gives up QUIC at 1 s when UDP gets no answer | first picture 2 529 ms against 1 268 (Android), 2 593 against 2 175 (iPhone) (§Results) | the trials of §Results | emulator, simulator |
| the Rust client behind the server's loss bound, not `bbr` | asked frame 10.2 ms against the loopback's 14.2 under the bound (`ring-fewer-notices.md` §Rerun 3) | run 51896160970, 12-26 | emulator |
| Android's own gain is small, built mostly to try the Rust part | the page's dial at a Wi-Fi loss 0.2–0.3 s since PR 873 ([`decision.md`](decision.md) §1) | `redial-after-a-drop.md` (§Results) | emulator |
| the plain system web views as A's shell | level with Tauri on behaviour, its code counted, not timed (`page-kept-whole.md` §5) | [`viewer-in-tauri.md`](../native/evidence/viewer-in-tauri.md): iOS run 51683813039, 12-24; Android run 51718621527, 12-25 | emulator, simulator; read |
| where A fails on the iPhone, C before B (the 12-25 order) | behaviour only (B and C exact on the iOS 26.2 simulator); nothing ranks them: the rule ranks the route with no link first ([`routes-by-channel.md`](evidence/routes-by-channel.md)) | — | **theory alone** |
| iOS undecided until an iPhone is at hand | no iPhone run: its memory, decode and paint not measured ([`decision.md`](decision.md) §4) | — | **theory alone** |

## The gaps, as questions

Named, not filled by a guess; each is open until a source or a run answers it:

1. What does A cost an Android phone beside the baseline and a C app, with our QUIC in the app's own process and every arm on one Wi-Fi? *Measured 2026-12-27 on one S23,
   with its limits* (§Results, A's cost on an Android phone): about Chrome's memory (0.90 ×) and processor (1.05 × at the fill's end, 0.93 × 15 s later, when Chrome's idle work is counted; *corrected 12-27*: it read "about Chrome's memory and processor (0.90 and 0.93 ×)"), 1.33 × the Compose
   trial's peak memory and 1.83 × its processor, the web view's own transport's within 1 % at the median; no bound met. That run's app was a debug build beside the browser's release, so its processor figures are no verdict (*corrected
   2026-12-28*, [`links-on-a-phone.md`](evidence/links-on-a-phone.md)); the release kit `route-a-phone-kit-2` is built for
   the sitting that answers it. Still open: the link with shared memory in place of the loopback, sustained scroll and
   cine on a phone (read on an emulator only), a long session, a slow or lossy link, a phone with less memory.
2. Does the page's paint by the bitmap hand-off hold on a real iPhone? WebKit's source shows the call that stalled the runners is not made
   ([`page-paint-on-iphone.md`](evidence/page-paint-on-iphone.md) §2); no device has run it.
3. What memory may WKWebView's web content process hold before iOS ends it? Apple documents no limit.
4. Does iOS's `requiredInterfaceType` on a second `NWConnection` choose the network as `Network.bindSocket` does? Not read.
5. Does Network.framework's `.handover` move a QUIC connection? Untried.
6. Does WebAssembly run in Lockdown Mode on a device, and does B's page run there? Neither run.
7. What does each route add to the app's size? Not known for any route.
8. Does C# reach our Rust static library by `__Internal` under .NET for iOS, not only Xamarin.iOS? Not read.
9. Does a Metal or a Surface view work inside Valdi's `<custom-view>`? Read, not run.
10. How long does the planner take interpreted on an iPhone (our JavaScript on the system's engine)? Not timed.
11. Does a WebRTC data channel from the app's own peer reach our worker past the page's main thread? The app's peer is not built.
12. Does any link cost less than the loopback on a phone, the server on its loss bound? *Measured 2026-12-26 on one S23*, both ends on the phone over loopback, two rounds: the journal 6.2 s a GiB of processor against the loopback's 16.5 decode off, 30.9 against 43.3 on; the port 8.4 and 33.7 (*measured*, [page-kept-whole.md](evidence/page-kept-whole.md) §1). Still open: over a network, more rounds, why the web view's own reference stalled. (*Corrected 2026-12-27*: it read "Run on emulators only.")
13. Can the Apple certificate be made without a Mac? Not sourced.
14. How does a phone count GPU memory per process (`dumpsys meminfo`)? Not read per process.
15. Does the relay inside the app keep its listener and its QUIC through a freeze and come back? Run only with the relay on the host.
16. Does a QUIC library we did not write carry a series exact on a phone (D)? Run on an emulator and a simulator only.

## The owner's choices

1. **Whether to build an app at all.** Android's network gain is small on the emulator; the iPhone's noticing is the
   larger gain and untested. Gap 1, now measured on one
   Android phone with its limits, and the iPhone cell answer most of it.
2. **How the iPhone is reached.** A borrowed phone and Mac are closed; of the let services none meets every need
   ([`iphone-by-the-minute.md`](evidence/iphone-by-the-minute.md)): a free cloud trial (rows 1, 2, 4, 5 of the cell, never
   6–8), a used iPhone 11 at about $170, or no iPhone yet.
3. **An alpha platform API.** Android's shared memory saves copies and, with its journal, costs the least processor of the links on one emulator and one S23 (gap 12; *corrected 2026-12-27*: it read "saves copies but loses on the total today", the ring before its journal, one emulator, 2026-12-25). May a product way rest
   on an alpha library, or is it a trial only?
4. **The page's dial at Wi-Fi's return** (PR 921): the dial at every change, one rule at 18–229 ms on the emulator, or at
   a loss only. A phone run that times the return decides it.
5. **Arm's SIMD port for C on Apple silicon**: take it as C's price on tomosynthesis and ultrasound, or accept the
   departure from the pre-registered table.
6. **Where A fails on the iPhone, B or C.** B keeps every screen and the page's buttons and costs a second decoder and
   painter; C costs those and every screen, and has no link. The 12-25 order puts C first; say whether it holds there.

Asked by the pages themselves: approving the relay's WebTransport dial (no server change), confirming that the first
version re-dials rather than moves, and whether the server's loss bound becomes its default.

## What is not in yet

* reviewed, not gathered here: the page kept at a silent Wi-Fi (PR 979) and the switch client's (PR 976); the Android
  trial's key and its return (PR 966) and the iPhone's return after the app was away (PR 974);
* left out of this join, each named: the Safari hold with no code of ours
  ([`safari-hold-whose-fault.md`](https://github.com/dary-dc/wt-pacs/blob/claude/safari-hold-whose-fault/docs/client/evidence/safari-hold-whose-fault.md),
  PR 1015: "the fault is not ours") and the documented ways to show a worker's picture in Safari
  ([`safari-paint-documented-ways.md`](https://github.com/dary-dc/wt-pacs/blob/claude/safari-paint-documented-ways/docs/client/evidence/safari-paint-documented-ways.md),
  PR 1023), both reviewed, ready to merge, the client's pages on `claude/safari-bitmap-handoff`, whose product code is
  not this page's to bring in; the Android paint's one level
  ([`page-whole-android.md`](https://github.com/dary-dc/wt-pacs/blob/claude/android-paint-level/docs/app/evidence/page-whole-android.md)
  §Why the paint is one level off, PR 1059, reviewed, its fix queued), on the plain shell's branch; the Flutter, Compose and MAUI shells, held: they would re-test the plain shell's web view; Tauri's, run on an emulator and a simulator (iOS run 51683813039, 12-24; Android run 51718621527, 12-25, behaviour only; not the paint check passing, our link or a phone; *corrected 2026-12-27*: read "read and not run");
* in flight: the copies on the painted frame's wait, the page keeping its controls' third fix and Valdi's trial;
* reviewed, linked from §Results and not gathered: the phone kit and its protocol (`page-whole-phone-cost.md`, `claude/page-whole-phone-results`, no PR);
* reviews owed: the page's dial at every change (PR 921), Android's gain's fix, the features by route's fix, the 16 KB
  pages, the native client's long read, the server restart's reset, the receive cost on computers, the painter under
  the page made ready for the S23.

The way-by-way tables and their sources: [`ways-into-an-app.md`](evidence/ways-into-an-app.md),
[`routes-compared.md`](evidence/routes-compared.md), [`routes-without-a-link.md`](evidence/routes-without-a-link.md),
[`routes-by-channel.md`](evidence/routes-by-channel.md), [`routes-wide-search.md`](evidence/routes-wide-search.md),
[`features-by-route.md`](evidence/features-by-route.md), [`resources-by-route.md`](evidence/resources-by-route.md).

## In plain words

You asked for an app because it can hold its own connection to the server. This page now starts from what each way of
building it is, from the platforms' own documents: what it keeps of our viewer, what it must write, what it can do
that a web page cannot (choose the network, hear of a change, move the connection, hear of low memory), what it costs
by reasoning, what would rule it out, and whether it can work on Android and on the iPhone.

Every way that keeps our page draws in Apple's web engine on the iPhone. The freeze seen on test Macs came from one
way of handing the picture to the screen; the fix waiting for review (PR 796) hands it over another way, which Apple's
engine's own code shows cannot hit that freeze. Nobody has run it on a real iPhone yet, it needs iOS 17 or later, and
none of these ways works for a reader in Lockdown Mode. By their documents, of the ways with no web
page Swift and Kotlin screens and our JavaScript on the system's engine are possible on both systems (on the iPhone that
JavaScript only interpreted, its speed not known); Compose, React Native and Flutter on both on a condition (where the
toolkit lets our picture be drawn), MAUI and all Rust on Android on that condition. **Not known**: MAUI and all Rust
on the iPhone, and Valdi on both. *Corrected 2026-12-27*: this read "possible by their documents, most of them on a
condition", against the table's four cells not known. Swift and Kotlin, Compose, React Native, Flutter
and all Rust ran on emulators and simulators, while MAUI, our JavaScript on the system's engine, Valdi were only
read, and of D only the connection ran. Their price is every screen written again and a second viewer to keep beside the browser's.

Your page can be packed by any of seven shells; every one shows it in the same system web view, so none changes how
a frame reaches the page. Capacitor and React Native were built and did what the plain shell does, its one failure
included: on the Android emulator the picture is one level off the decoded one in every arm, which the viewer's own check
counts as a failure; its cause is found on a branch not joined here. Tauri was built and run too, on an emulator and a simulator: level with the plain shell once its Android page server is replaced, though not on a phone or with our link (*corrected 2026-12-27*: read "Tauri is read, not built"); Flutter, Compose and
MAUI would only re-test that web view. Each way is now described by what it keeps, replaces and must keep in step with the browser's
viewer, not by counts of lines: only route A makes a change to the viewer in one place. A fourth way, D, buys a QUIC
library and keeps none of our client code; its connection was tried on an emulator and a simulator, its viewer is not built.

What each way can do is now taken from the platforms' documents alone; our tests sit after them as checks, never as
the reason a way is called possible. The results come after, each saying what really ran. Checking that found one serious fault: the test that said keeping
our page costs about twice the memory of a Compose app ran our network code on the test computer, not on the phone,
and on the phone it used a cable for that arm and Wi-Fi for the others. So it measured the page alone, not the app we
would build, and it is corrected wherever it was quoted. A second, smaller one: the "app away and back" result ran the
helper on the test computer too, so it says nothing yet about our part frozen in the app. Several other results used a
helper program on the device in place of a built app; they are kept, with that said.

A test with our network code inside the app and every way on the same Wi-Fi has now run on one Android phone. The
way you asked for first cost about what Chrome costs: a little less memory, and a few per cent more processor until the pictures are in (Chrome goes on working after, which is why it ends a little higher); about a third more memory
than the small Compose trial and almost twice its processor, though that trial is not a whole viewer; and the same as the
web view's own network code, within about 1 % at the median. It passed every test written before the run that could have failed it.
It was one phone, one series, close to the router, short visits from cold, and the loopback link between our network
code and the page. A long session, a slow network, a phone with less memory and the other link, through shared memory,
are not measured, and the iPhone not at all. And the app in that test was a debug build, which does extra work a
reader's copy would not, beside Chrome's release build: so its processor figures are no verdict on Chrome. A kit with
the release build is ready for the phone. In it the page talks to our part through shared memory first and the message
port where shared memory is not offered; on the iPhone through the app's own scheme, because iOS 27's shared buffer
cost the page's main thread more, about 1.3 times, in five of six rounds on a simulator. How smoothly a long scroll or
a cine loop runs has been read only on an emulator, not on a phone. Nothing is a verdict, and building nothing is still
an answer.
