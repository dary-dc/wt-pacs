# For every feature and every way to build the app: can it work, how, and on whose word?

*2026-12-26, reading only: nothing was built or run for this page. Each cell rests on the platform's or the toolkit's
own documents, quoted in §Sources and fetched 2026-12-26 (MDN's compatibility data is `@mdn/browser-compat-data`
8.1.14 of 2026-12-17, its JSON field quoted). **source code** marks a cell read in the engine's or toolkit's code
because its documents are silent. **theory** marks a cell that rests on reasoning, with what would refute it. Our code
and our trials are never a cell's source: a trial that agrees (✓) or disagrees (✗) is a mark beside it, from
[`features-native-routes.md`][fnr] and the pages it cites. The features are read from `client/viewer`, `client/view` and
`client/transport` at `claude/release-v0` `2c2fc1849`; the wants from [`../README.md`](../README.md) and
[`features-native-routes.md`][fnr] §The features we want.*

**Decides nothing by itself.** It is the table a direction is chosen from: a "no" rules a route out or names its
price, a "possible if" names the condition to check first.

## The routes in plain words

* **0, the page alone.** Today's viewer page in the system's web view (Android's WebView, Apple's WKWebView), dialling
  the server itself; the app is a frame around it. The baseline, not a route (the owner, 12-25).
* **A, the page over our transport.** The same page, unchanged, but our Rust library in the app holds the QUIC
  connection and hands each frame to the page through a link (a loopback WebSocket, the app's own URL scheme, a
  message port, shared memory, a WebRTC data channel, or our proxy under the page's own socket: §A by link).
* **B, the page's controls over our drawing.** The page stays for its buttons and gestures only, transparent; under it
  our Rust decodes and paints on a native surface; each gesture crosses to the app as a small message.
* **SK, Swift and Kotlin over our Rust.** No web page: each platform's own screens, written twice, over our Rust core.
* **CM, Compose Multiplatform; RN, React Native; FL, Flutter; MA, .NET MAUI; SL, Slint; VA, Valdi.** No web page:
  the screens written once in that toolkit, over our Rust core, which paints into a native surface the toolkit hosts.
* **X, no Rust of ours.** Swift on the iPhone and Kotlin on Android, with only what each platform offers and any
  library named in the cell; our server unchanged.

## The "no" cells

| feature | route | why, on whose word |
| --- | --- | --- |
| locking the screen's orientation from the page | 0, A, B | `screen.orientation.lock`: `webview_android` and `webview_ios` both `false` [w3]; the app locks it instead [p15, p16] |
| the network change seen by the page | 0, A, B on iOS | `navigator.connection`: `webview_ios` `false` [w13] (in A and B the app sees it [p4] and may tell the page) |
| choosing the network, moving the connection, 0-RTT, a second network kept ready | 0 | no web API does any of them (*theory*: none in MDN's data; refuted by one shipped API) |
| AV1 through WebCodecs | 0, A on iOS | WebKit's `WebCodecsAV1Enabled` defaults to `false` outside GStreamer ports (*source code*, [w12]); the page's own dav1d stays |
| binary frames over the page's message handler | A by message port, iOS | "Allowed types are NSNumber, NSString, NSDate, NSArray, NSDictionary, and NSNull" [w20] |
| the page's paint, WebTransport, WebCodecs, the file system | 0, A in Lockdown Mode | `disableInLockdownMode: true` on each (*source code*, [w25]), unless the reader excludes the app [w25] |
| a picture of 16 bits shown exactly by the toolkit's own image type | CM, RN, MA, SL, VA | CM's configs are 8-bit and `F16` [t13] (exact to 2048 only, *theory*); RN takes coded files [t13]; MA encoded files [t13]; SL `Rgb8`, `Rgba8`, `Gray8`, `Rgb565` [t13]; VA assets and URLs [t13]. **Not a "no" for the route**: each hosts a native GPU surface (row *the exact picture*) |
| a QUIC connection from the platform alone | X on Android | `HttpEngine` offers HTTP/3 requests and streams, no QUIC socket or stream [p26]; possible if a QUIC library is bundled |
| JPEG 2000 or HTJ2K from the platform | X on Android | the supported image formats list none [p24]; possible if a decoder library (OpenJPH, C++) is linked |
| a WebSocket from the platform alone | X on Android | none in the platform's documents [p26]; possible with a library |
| a memory warning on Android | RN | `memoryWarning` is documented for iOS only [t10]; possible by a native module calling `onTrimMemory` [p9] (*theory*) |

## The "possible if" cells

| feature | route | the condition, on whose word |
| --- | --- | --- |
| full screen | 0, A, B on Android | the app overrides `onShowCustomView` and `onHideCustomView`; "If this method is not overridden, WebView will report to the web page it does not support fullscreen mode" [w1] |
| full screen | 0, A, B on iOS | the app sets `isElementFullscreenEnabled` (iOS 15.4) [w2]; on an **iPhone** not documented: `webview_ios` `false`, Safari "Only available on iPad, not on iPhone" [w2b]; else the app hides its own bars [p14] |
| the page's paint (WebGL2 in a worker, `R16UI`) | 0, A on iOS | iOS 17 or later: `OffscreenCanvas` `webgl2_context` `webview_ios` `17` [w4] |
| the visit's cache (OPFS with `createWritable`) | 0, A on iOS | iOS 26: `createWritable` `webview_ios` `26` [w7]; kept "best-effort", "persistence is not guaranteed" [w8b] |
| WebTransport | 0 on iOS | iOS 26.4: `webview_ios` `26.4` [w11], MDN's mirror of Safari's version, not Apple's word on WKWebView |
| a threaded decoder in the page | 0, A on Android | the app allows the origin (`Profile#setCrossOriginIsolatedAllowlist`, androidx.webkit 1.18) and the page sends `Document-Isolation-Policy` [w6b] |
| a threaded decoder in the page | 0, A on iOS | the page is cross-origin isolated (`SharedArrayBuffer` `webview_ios` `15.2`) [w6]; for a page on the app's own scheme **not documented** ✗ (the trial found it never isolated) |
| AV1 through WebCodecs | 0, A on Android | the device's decoder answers `isConfigSupported`; per codec not documented [w12] |
| a tapped link that opens the app | 0, A, B on Android | the app sets no `WebViewClient`, or starts the intent itself: "by default, Android launches an app that handles URLs" [w15] |
| a link that opens the app | every route | Android: a verified Digital Asset Links file [p1]; iOS: `apple-app-site-association` and the entitlement [p2]; without the app, the browser opens the site [p1, p2] |
| our QUIC in Rust (quinn) on a phone | A, B, SK to VA | quinn is "tested on Linux, macOS and Windows" [p37]; phones not documented (*theory*: it needs only the system's UDP sockets; refuted by a build that cannot bind) ✓ (every app trial dialled, emulators and simulators) |
| choosing the network for our Rust's socket | A, B, SK to VA on iOS | `requiredInterfaceType` is Network.framework's [p6]; for a BSD socket (`IP_BOUND_IF`) not documented; Android binds any socket's descriptor [p5] |
| a second network kept ready, moving by the system | X on iOS; A to VA on iOS | X: `.handover` on the `NWParameters` of a QUIC connection, Apple's sample "Enable connection migration on NWParameters for QUIC" [p8b] (untried; *corrected 2026-12-27*); A to VA: not for our Rust's socket, which moves by quinn's `Endpoint::rebind` [p35] instead |
| the orientation locked | every app on Android | not on a screen of 600 dp or more for an app targeting API 36: "orientation, resizability, and aspect ratio restrictions no longer apply" [p15] |
| the orientation locked | every app on iOS | the app does not support multitasking: "multitasking apps must support all orientations" [p16] |
| hardware AV1 | B to X on iOS | the chip has it: `VTIsHardwareDecodeSupported` answers at run time; the device list not documented [p23] |
| the exact picture through the toolkit | FL | the Rust hands Flutter a `CVPixelBuffer` a frame on iOS [t2] or uses a platform view; Android's `SurfaceProducer` "Uses a Surface" [t2]; hybrid composition "degrades Flutter FPS" [t2] |
| the exact picture through the toolkit | SL | built with `unstable-wgpu-30`: the painter renders into a `wgpu::Texture` Slint imports [t2], which "may change in future minor releases"; on Android since 1.14 [t2]; on **iOS not documented** |
| the exact picture through the toolkit | VA | a `<custom-view>` holds a `UIView` or a `View` [t2]; a GPU surface in it not documented |
| our Rust from C# on iOS | MA | `__Internal` is documented for Xamarin.iOS [t1]; for .NET for iOS only a `NativeReference` `Static` in a migration guide's XML [t1] |
| full screen | SL | `Window.full-screen` [t6]; its effect on a phone not documented |
| a pinch | SL | Slint 1.16 or later: `ScaleRotateGestureHandler` [t3] |
| a pinch | RN | built on `PanResponder`, which "can be used to recognize basic multi-touch gestures" [t3]; a pinch recognizer is third-party |
| the transparent page over our surface | B on iOS | `isOpaque = false` reaches the content view (*source code*, docs silent: Apple's `opaque` "has no effect in system-provided classes") [w22] |
| the report sent when the app leaves | every app | Android WorkManager [p33]; iOS a background `URLSession` or `BGTaskScheduler` [p32, p34]; the page's `sendBeacon` [w10] where the web view still runs |
| the app kept reachable in the background | every app | Android's Doze "Suspends network access" [p29], a `dataSync` service capped at 6 hours in 24 [p30]; iOS "may choose to reclaim resources out from underneath a network socket" [p31] |
| the App Store | 0 | "elevate it beyond a repackaged website" [p41]; a page fetched at run time weighed against 2.5.2 [p40] (*theory*); A to X add native work the review can see (*theory*) |

## The full table

Marks: **yes**; **if** (the condition is in the list above or the cell); **no**; **n.d.** not documented; *th* theory.
"core" means our Rust core, which every route from B to VA shares: the platforms run native threads [p38, p39] and
UDP sockets, and our Rust is plain computation over them (*theory*; refuted by a build or a dial that fails on a
phone). Android / iOS split a cell where they differ.

### What the viewer does today

| feature | 0 | A | B | SK | CM | RN | FL | MA | SL | VA | X |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **opening from a link** | if App Links / Universal Links [p1, p2]; a tapped link inside the web view [w15, w16] | as 0 | as 0 | if [p1, p2] | yes: navigation deep links [t11] | yes: `Linking` [t11] | yes: "open your app directly" [t11] | yes: Android intent filter, iOS `SceneOpenUrl` (MAUI 11) [t11] | n.d. (outbound only, `open-url`) [t11]; *th* the platform's own entry [p1, p2] through Rust | n.d. [t11] | if [p1, p2] |
| **the list and its data** (HTTPS) | yes: `fetch` | yes | yes | yes: the platform's HTTP client (*th*: not read) | yes *th* | yes *th* | yes *th* | yes *th* | yes: core *th* | yes: its HTTP client [t9] | yes *th* |
| **scroll** (one finger, the wheel) | yes: pointer events (WebView 55, iOS 13) [w14] | as 0 | as 0, each step a message [w17, w20] | yes: `GestureDetector` [p17], `UIPanGestureRecognizer` [p18] | yes [t3] | if `PanResponder` [t3] | yes [t3] | yes: pan [t3] (no fling velocity) | yes: `TouchArea` [t3] | yes: `onDrag` with velocity [t3] | as SK |
| **step** (a tap, a key, the wheel) | yes [w14] | as 0 | as B's scroll | yes [p17, p18] | yes [t3] | yes [t3] | yes [t3] | yes [t3] | yes [t3] | yes [t3] | as SK |
| **jump** (to any slice) | yes [w14] | as 0 | as B's scroll | yes [p17, p18] | yes | yes | yes | yes | yes | yes | as SK |
| **the slider** | yes: a range input | as 0 | as 0 | yes: the platform's (*th*: not read) | yes: `Slider` [t4] | no in core; a community slider [t4] | yes [t4] | yes [t4] | yes [t4] | no element; one written as a component [t4] | as SK |
| **cine** (play at a rate) | yes: timers in a worker (*th*) | as 0 | yes: core's timer | yes: core | yes; or `withFrameNanos` [t5] | yes [t5] | yes [t5] | yes [t5] | yes: `Timer` [t5] | yes: `setInterval` (*source code*) [t5] | yes *th* |
| **contrast** (window and level) | yes: a drag [w14] and the shader | as 0 | yes: a drag's message; core paints | yes [p17, p18]; core paints | as SK [t3] | if [t3] | yes [t3] | yes [t3] | yes [t3] | yes [t3] | yes: the shader on Metal or GL ES *th* |
| **zoom** (pinch) | yes: two pointers [w14] | as 0 | as B's contrast | yes: `ScaleGestureDetector` [p17], `UIPinchGestureRecognizer` [p18] | yes: `transformable` [t3] | if [t3] | yes: `onScale` [t3] | yes: pinch [t3] | if 1.16 [t3] | yes: `onPinch` [t3] | as SK |
| **pan** | yes [w14] | as 0 | as B's contrast | yes [p17, p18] | yes [t3] | if [t3] | yes [t3] | yes [t3] | yes [t3] | yes [t3] | as SK |
| **full screen** | if: And [w1]; iOS [w2], n.d. on iPhone [w2b] | as 0 | as 0, or the app's own [p13, p14] | yes: And immersive [p13]; iOS status bar [p14], home indicator advisory [p14] | And yes [t6]; iOS n.d. [t6] (*th*: the host's view controller [p14]) | status bar only [t6] | yes: `setEnabledSystemUIMode` [t6] | no built in; platform code [t6] [p13, p14] | if [t6] | n.d.; the host's code [t6] | as SK |
| **the picture's rotation** (90°, flips) | yes: the shader's pose *th* | as 0 | yes: core's pose *th* | yes: core *th* | yes *th* | yes *th* | yes *th* | yes *th* | yes *th* | yes *th* | yes *th* |
| **the device's rotation** | follows the app; the page cannot lock [w3] | as 0 | as 0 | if [p15, p16]; `setRequestedOrientation` [p42] | if: the activity [t7]; iOS n.d. | no core API [t7] | if: `setPreferredOrientations`, iPad only without multitasking [t7] | n.d.; platform code [t7] | n.d. [t7] | n.d. [t7] | as SK |
| **the four data presets** (a kept choice) | yes: `localStorage` (WebView 4.4, iOS 3.2) [w9] | as 0 | as 0 | yes: SharedPreferences, NSUserDefaults [t8] | yes: DataStore Preferences [t8] | community storage [t8] | yes: `shared_preferences` [t8] | yes: `Preferences` [t8] | n.d.; a file by Rust *th* | yes: `PersistentStore` [t8] | as SK |
| ***Lossless*** (the exact slice on request) | yes: the page's second series *th* | as 0 | yes: core *th* | yes: core *th* | as SK | as SK | as SK | as SK | as SK | as SK | yes *th* |
| **HTJ2K decode** | yes: WebAssembly SIMD (91, 16.4) [w5] | as 0 | yes: core, OpenJPH built native *th* | as B | as B | as B | as B | as B | as B | as B | And no in the platform [p24]; iOS JPEG 2000 [p25], HTJ2K n.d.; if a library |
| **the AV1 view** | yes: dav1d [w5]; WebCodecs And if [w12], iOS no [w12] | as 0 | yes: core's dav1d *th* | as B | as B | as B | as B | as B | as B | as B | And `MediaCodec` (mandatory from 14) [p22]; iOS if hardware [p23]; exact *th* (refuted by a digest mismatch) |
| **the exact 16-bit picture** | yes: WebGL2 `R16UI` in a worker, And 69, iOS 17 [w4] | as 0 | yes: core's painter on GL ES `R16UI` [p19], Vulkan `R16_UINT` [p20], Metal `r16Uint` [p21] | as B | if: `UIKitView` with a Metal layer, `AndroidExternalSurface` [t2] | if: a Fabric native component [t2] | if [t2] | if: a handler's native view [t2] | if wgpu [t2]; iOS n.d. | if [t2] | yes: Metal [p21], GL ES [p19] |
| **the check of every frame** (XXH3) | yes: WebAssembly [w5] | as 0 | yes: core | as B | as B | as B | as B | as B | as B | as B | yes: a hash library *th* |
| **the visit's cache** | And yes (109) [w7]; iOS if 26 [w7], best-effort [w8b] | as 0 | yes: core's files in the app's folder [p11, p12] | as B | as B | as B | as B | as B | as B | as B | as B |
| **UDP blocked** (the WebSocket) | yes: `WebSocket` (4.4, 4.2) | yes: the page's own WebSocket, to the server *th* | yes: a WebSocket in core *th* (TCP only) | as B | as B | as B | as B | as B | as B | as B | iOS `URLSessionWebSocketTask` [p28]; And a library [p26] |
| **the usage report** | yes: `sendBeacon` (40, 11.3) [w10] | as 0 | as 0, the native numbers by message *th* | if [p32, p33, p34] | as SK | as SK | as SK | as SK | as SK | as SK | as SK |
| **errors shown** (the status line, *NOT EXACT*) | yes | as 0 | as 0 | yes *th* | yes *th* | yes *th* | yes *th* | yes *th* | yes *th* | yes *th* | yes *th* |
| **the web process ended** | And `onRenderProcessGone` [w26]; iOS `webViewWebContentProcessDidTerminate` [w26] | as 0 | as 0 | none: no web process | as SK | as SK | as SK | as SK | as SK | as SK | as SK |

### What an app could add

| want | 0 | A | B | SK | CM | RN | FL | MA | SL | VA | X |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **noticing a network change** | And `navigator.connection` (50) [w13]; iOS no [w13] | yes: the app [p3, p4] | yes [p3, p4] | yes [p3, p4] | n.d. in common code; platform [p3, p4] | community NetInfo [t9] | community plugin [t9] | yes: `ConnectivityChanged` [t9] | n.d.; *th* the platform through Rust | n.d. [t9] | yes [p3, p4] |
| **going on across a change** (dial again) | yes: the page dials again *th* | yes: core *th* ✓ (Android emulator) | as A | as A ✓ | as A ✓ | as A ✓ | as A ✓ | as A | as A | as A | iOS `NWProtocolQUIC` [p27]; And if a QUIC library [p26] |
| **moving the same connection** | no *th* | yes: `Endpoint::rebind` [p35] | as A | as A | as A | as A | as A | as A | as A | as A | iOS by `.handover` on its `NWParameters` [p8b], untried; And a library's |
| **a second network kept ready** | no *th* | And `requestNetwork` [p7]; iOS n.d. for our socket [p6, p8] | as A | as A | as A | as A | as A | as A | as A | as A | And as A; iOS Network.framework [p6] |
| **choosing the network** | no *th* | And `bindSocket` on the descriptor [p5]; iOS n.d. for a BSD socket [p6] | as A | as A | as A | as A | as A | as A | as A | as A | iOS `requiredInterfaceType` [p6]; And as A |
| **0-RTT** | no *th* | yes: `into_0rtt` [p36] and the server's part | as A | as A | as A | as A | as A | as A | as A | as A | And: `HttpEngine`'s "0-RTT connection establishment between sessions" with its disk cache [p26b], for its HTTP requests only, not our server [p26]; iOS n.d.: not read for `NWProtocolQUIC` |
| **the ordered list of wanted frames** | yes: our wire and server *th* | as 0 | as 0 | as 0 | as 0 | as 0 | as 0 | as 0 | as 0 | as 0 | as 0 |
| **memory that follows the device** | no: no signal to a page *th* | if the app passes `onTrimMemory` [p9], `os_proc_available_memory` [p10] by the link and the page obeys *th* | yes: the frames are in the app's process [p9, p10] | yes [p9, p10] | And [p9]; iOS n.d. [t10] | iOS `memoryWarning`; And no [t10] | yes: `didHaveMemoryPressure` [t10] | And `OnApplicationTrimMemory`; iOS a custom event [t10] | n.d. [t10] | n.d.; the runtime listens itself (*source code*) [t10] | yes [p9, p10] |
| **frames kept between visits** | as *the visit's cache* | as 0 | yes: Application Support is kept, Caches is purged [p12]; And `getFilesDir` kept, `getCacheDir` not [p11] | as B | as B | as B | as B | as B | as B | as B | as B |
| **a threaded decoder** | if [w6, w6b]; *th*: several workers decoding different frames need no shared memory | as 0 | yes: core's threads [p38, p39] | as B | as B | as B | as B | as B | as B | as B | yes [p38, p39] |
| **a hardware decoder** (AV1) | And if [w12]; iOS no [w12] | as 0 | if [p22, p23], exact *th* | as B | as B | as B | as B | as B | as B | as B | as B |
| **the background** | And `onPause` "does not pause JavaScript" [w7b]; limits as every app [p29 to p31] | as every app | as every app | if [p29, p30, p31] | as SK | as SK | as SK | as SK | as SK | as SK | as SK |
| **computers** | yes: the same page in a browser | Tauri (*th*, [`channels-desktop.md`](channels-desktop.md)) | n.d. here | macOS only (the iPhone app, *th*) | yes: Windows, macOS, Linux [t14] | Windows and macOS by Microsoft's ports [t14] | yes: three [t14] | Windows, Mac Catalyst; no Linux [t14] | yes: three [t14] | macOS; Windows not planned [t14] | as SK |
| **Lockdown Mode** (iOS) | no unless the app is excluded [w25] | as 0 | yes *th*: the page needs no WebGL, WebTransport or WebCodecs | yes *th*: no web content | as SK | as SK | as SK | as SK | as SK | as SK | as SK |
| **the toolkit's status** | the system's | the system's | the system's | the system's | iOS "Stable" [t12] | New Architecture by default [t12] | Android 24 to 37, iOS 15 to 27 [t12] | MAUI 11: Android 7, iOS 15 [t12] | Android since 1.5; iOS "tech-preview" in 1.12 [t12] | "1.0 is the first stable release" [t12] | the system's |
| **reaching our Rust** | none | And JNI [t1]; iOS a C call | as A | as A | Kotlin/Native `cinterop` [t1], JNI | a C++ module (JSI) [t1] | `dart:ffi` [t1] | P/Invoke [t1], iOS if [t1] | itself Rust [t1] | polyglot modules, Rust by a C header [t1] | none |

## A by link

What changes in A is only how a frame reaches the page; every row above that A marks "as 0" holds for each link.

| link | Android | iPhone |
| --- | --- | --- |
| **a loopback WebSocket** | yes: loopback addresses are "considered to be from secure origins, just like HTTPS origins" [w21]; Chromium's local-network checks do not apply in WebView [w21c] | n.d.: WebKit's bug "Don't treat loopback addresses … as mixed content" is open [w21b]; *th* possible from a page on the app's own scheme ✓ (an https page could not, a page on the scheme could, simulator) |
| **the app's scheme, streamed** | yes: `shouldInterceptRequest` "is called on a thread other than the UI thread" [w18], the body an `InputStream` [w18]; which thread reads it n.d. | yes: `didReceive` "multiple times to deliver data incrementally" [w19]; each call waits for the main run loop (*source code*, [w19]) |
| **a message port** | if WebView 116: `WEB_MESSAGE_ARRAY_BUFFER` [w17] | no for binary page-bound frames by script messages [w20]; app to page by script evaluation not read here |
| **shared memory** | n.d. here: an alpha androidx.webkit API, not read for this page | none found |
| **a WebRTC data channel** | yes in the page (4.4) [w23]; the app's own peer needs a WebRTC library, none in the platform (*th*) | yes in the page (11) [w23]; as Android for the app's peer ✓ (two peers in the page, simulators) |
| **our proxy under the page's socket** | `ProxyController`: "used by all WebViews in the app" [w24]; for WebTransport or QUIC n.d. | `proxyConfigurations` (iOS 17) [w24]; for WebTransport or QUIC n.d. ✓ (the WebSocket went through it; WebTransport went round it, simulator) |

## Where this page corrects `features-native-routes.md`

Each corrected in place there, marked *corrected 2026-12-26*:

1. **Full screen on iOS** read "the page's API no": Apple documents `isElementFullscreenEnabled` from iOS 15.4 [w2],
   so it is possible if the app sets it, and on an iPhone not documented [w2b]. Its C cells read "*theory*, not read":
   now [p13, p14].
2. **A threaded decoder in A** read "X on iOS" from a trial: by its sources it is possible if the page is isolated,
   not documented for the app's scheme [w6]; on Android the app can now allow it [w6b].
3. **The choice of network on iOS** read "`requiredInterfaceType` (*theory*: not read)": it is Network.framework's,
   and for our Rust's BSD socket not documented [p6].
4. **Frames kept between visits** read "a folder of the app's that the system keeps (*theory*: not read)": Application
   Support and `getFilesDir` are kept, the caches purged [p11, p12].
5. **A hardware decoder** read "AV1 by chip not known": Android's AV1 decoder is mandatory from 14 [p22]; on iOS the
   app asks at run time [p23]; WebCodecs AV1 is off in WebKit [w12].
6. **Moving with `.handover`** read as available to a Network.framework part, and it is: Apple documents it for a QUIC
   connection [p8b]. *Corrected 2026-12-27:* this said documented for Multipath TCP, not for QUIC, from [p8] alone.

## Fixtures and limits

Reading only, 2026-12-26: the official pages below as served that day, MDN's data 8.1.14, WebKit's
`UnifiedWebPreferences.yaml` and `WKURLSchemeTask.mm` and `WKWebViewIOS.mm` on its main branch, Valdi's sources on
its main branch, Slint's documents marked "unreleased documentation for the next version" (the release then 1.16). No
device, emulator or simulator was run for this page. A source's word is what the platform promises, not what a phone
does: every "yes" here is still owed its run where [`../README.md`](../README.md) §Results names none. The features are
the release's tip `2c2fc1849`; the lab-only views (the strip, the overlay) are left out. Khronos's registry refused the
fetch: the OpenGL ES and Vulkan rows quote Khronos's own sources on GitHub.

**Nothing to fix in the product from this page.** It found no defect or waste of ours; its corrections are to a
page, made in place.

## Sources

Web views and links:

* [w1] https://developer.android.com/reference/android/webkit/WebChromeClient — "If this method is not overridden, WebView will report to the web page it does not support fullscreen mode and will not honor the web page's request to run in fullscreen mode."
* [w2] https://developer.apple.com/documentation/webkit/wkpreferences/iselementfullscreenenabled — "The default value for this preference is false. When this value is true and a page requests full-screen mode, the system removes the WKWebView from your app's view hierarchy."
* [w2b] https://developer.mozilla.org/docs/Web/API/Document/fullscreenEnabled — `"webview_ios": {"version_added": false}`; Safari on iOS: "Only available on iPad, not on iPhone."
* [w3] https://developer.mozilla.org/docs/Web/API/ScreenOrientation/lock — `"webview_android": {"version_added": false}`, `"webview_ios": {"version_added": false}`
* [w4] https://developer.mozilla.org/docs/Web/API/OffscreenCanvas — `getContext.webgl2_context`: `webview_android` `"69"`, `webview_ios` `"17"`
* [w5] https://github.com/mdn/browser-compat-data — `webassembly.fixed-width-SIMD`: `webview_android` `"91"`, `webview_ios` `"16.4"`
* [w6] https://developer.mozilla.org/docs/Web/JavaScript/Reference/Global_Objects/SharedArrayBuffer — `"webview_ios": {"version_added": "15.2"}`, `"webview_android": {"version_added": false}`
* [w6b] https://developer.android.com/jetpack/androidx/releases/webkit — "to allow the use of `SharedArrayBuffer` and other APIs that require cross-origin isolation. Web pages must also opt in by setting the `Document-Isolation-Policy` header"
* [w7] https://developer.mozilla.org/docs/Web/API/FileSystemFileHandle/createWritable — `webview_android` `"109"`, `webview_ios` `"26"`; `StorageManager.getDirectory` `"109"`, `"15.2"`
* [w7b] https://developer.android.com/reference/android/webkit/WebView — `onPause`: "Note that this call does not pause JavaScript."
* [w8] https://developer.apple.com/documentation/webkit/wkwebsitedatastore — "uses the default data store returned by the default() method, which saves website data persistently to disk."
* [w8b] https://webkit.org/?p=14403 — "By default, all origins use a best-effort mode, which means their persistence is not guaranteed"
* [w9] https://developer.mozilla.org/docs/Web/API/Window/localStorage — `webview_android` `"4.4"`, `webview_ios` `"3.2"`
* [w10] https://developer.mozilla.org/docs/Web/API/Navigator/sendBeacon — `webview_android` `"40"`, `webview_ios` `"11.3"`
* [w11] https://developer.mozilla.org/docs/Web/API/WebTransport — `webview_android` `"97"`, `webview_ios` `"26.4"`, where MDN's `api/WebTransport.json` holds `"webview_ios": "mirror"` and `safari_ios` mirrors `safari` `"26.4"`: Safari's version, copied (fetched 2026-12-27); https://webkit.org/?p=17862 — "It runs over HTTP/3 and QUIC"
* [w12] https://developer.mozilla.org/docs/Web/API/VideoDecoder — `webview_android` `"94"`, `webview_ios` `"16.4"`; *source code*, https://github.com/WebKit/WebKit/blob/main/Source/WTF/Scripts/Preferences/UnifiedWebPreferences.yaml — `WebCodecsAV1Enabled`: `status: preview`, `"USE(GSTREAMER)": true`, `default: false`
* [w13] https://developer.mozilla.org/docs/Web/API/Navigator/connection — `webview_android` `"50"`, `"webview_ios": {"version_added": false}`
* [w14] https://developer.mozilla.org/docs/Web/API/PointerEvent — `webview_android` `"55"`, `webview_ios` `"13"`
* [w15] https://developer.android.com/develop/ui/views/layout/webapps/webview — "When the user taps a link from a web page in your WebView, by default, Android launches an app that handles URLs."
* [w16] https://developer.apple.com/documentation/xcode/allowing-apps-and-websites-to-link-to-your-content — "users open your app when they click links to your website within their browser app and WKWebView"
* [w17] https://developer.android.com/jetpack/androidx/releases/webkit — "Please note that this API will only be available from `WebView` version 116."; WebViewCompat: "to send ArrayBuffer from the app to web, it needs to check feature flag(`WEB_MESSAGE_ARRAY_BUFFER`)"
* [w18] https://developer.android.com/reference/android/webkit/WebViewClient — "This method is called on a thread other than the UI thread"; https://developer.android.com/reference/android/webkit/WebResourceResponse — "Callers must implement `InputStream.read(byte[])` for the input stream."
* [w19] https://developer.apple.com/documentation/webkit/wkurlschemetask — "You may call that method multiple times to deliver data incrementally, or call it once with all of the data."; *source code*, WebKit `WKURLSchemeTask.mm`: each call through `callOnMainRunLoopAndWait`
* [w20] https://developer.apple.com/documentation/webkit/wkscriptmessage/body — "Allowed types are NSNumber, NSString, NSDate, NSArray, NSDictionary, and NSNull."
* [w21] https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Mixed_content — "Local resources are considered to be from secure origins, just like HTTPS origins."
* [w21b] https://bugs.webkit.org/show_bug.cgi?id=171934 — "Don't treat loopback addresses (127.0.0.0/8, ::1/128, localhost, .localhost) as mixed content", state NEW
* [w21c] https://groups.google.com/a/chromium.org/g/blink-dev/c/cwu_RUmBpzY — "These restrictions do not apply to WebView"
* [w22] https://developer.android.com/reference/android/webkit/WebView — `setBackgroundColor`: "Sets the background color for this view."; *source code*, WebKit `WKWebViewIOS.mm`: `setOpaque:` passes to `[_contentView setOpaque:opaque]`
* [w23] https://developer.mozilla.org/docs/Web/API/RTCDataChannel — `webview_android` `"4.4"`, `webview_ios` `"11"`
* [w24] https://developer.android.com/reference/androidx/webkit/ProxyController — "Sets `ProxyConfig` which will be used by all WebViews in the app."; `WKWebsiteDataStore.proxyConfigurations`, iOS 17.0, no description on Apple's page
* [w25] https://support.apple.com/en-us/105120 — "Certain complex web technologies are blocked"; "You can exclude an app on iOS or iPadOS so that the web content limits are removed for that app."; *source code*, `UnifiedWebPreferences.yaml`: `disableInLockdownMode: true` on `WebGLEnabled`, `WebTransportEnabled`, `WebCodecsVideoEnabled`, `FileSystemEnabled` and others
* [w26] https://developer.android.com/reference/android/webkit/WebViewClient — `onRenderProcessGone`: "otherwise, application will crash if render process crashed, or be killed"; https://developer.apple.com/documentation/webkit/wknavigationdelegate/webviewwebcontentprocessdidterminate(_:) — "WebKit calls this method when the process for the specified web view terminates for any reason."

The platforms:

* [p1] https://developer.android.com/training/app-links/about — "users who don't have the app installed go to your website instead"
* [p2] https://developer.apple.com/documentation/xcode/allowing-apps-and-websites-to-link-to-your-content — "If the person hasn't installed your app, the system opens the URL in their default web browser"
* [p3] https://developer.android.com/reference/android/net/ConnectivityManager.NetworkCallback — "Used for notifications about network changes."
* [p4] https://developer.apple.com/documentation/network/nwpathmonitor — "An observer that you use to monitor and react to network changes."
* [p5] https://developer.android.com/reference/android/net/Network — "All data traffic on the socket will be sent on this Network, irrespective of any process-wide network binding"
* [p6] https://developer.apple.com/documentation/network/nwparameters/requiredinterfacetype — "An interface type to require on connections and listeners."
* [p7] https://developer.android.com/reference/android/net/ConnectivityManager — "As long as this request is outstanding, the platform will try to maintain the best network matching this request"
* [p8] https://developer.apple.com/documentation/network/nwparameters/multipathservicetype-swift.enum/handover — "Enable multipath, but only use other interfaces when the primary interface is lost."; the page and WWDC20 10111 describe Multipath TCP only
* [p8b] https://developer.apple.com/videos/play/wwdc2022/10078/ — "To opt in, set the multipathServiceType property to .handover on your URLSession configuration, or on your NWParameters."; its code at 6:29, "Enable connection migration on NWParameters for QUIC": `let parameters = NWParameters.quic(alpn: ["myproto"])`, `parameters.multipathServiceType = .handover`
* [p9] https://developer.android.com/reference/android/content/ComponentCallbacks2 — "Called when the operating system has determined that it is a good time for a process to trim unneeded memory"
* [p10] https://developer.apple.com/documentation/os/os_proc_available_memory — "The number of bytes the app may allocate before it hits its memory limit."
* [p11] https://developer.android.com/reference/android/content/Context — `getCacheDir`: "The system will automatically delete files in this directory as disk space is needed elsewhere on the device."
* [p12] https://developer.apple.com/documentation/foundation/optimizing-your-app-s-data-for-icloud-backup — "The system periodically purges these directories, so iCloud Backup excludes them by default."
* [p13] https://developer.android.com/develop/ui/views/layout/immersive — "Use WindowInsetsControllerCompat.hide() to hide the system bars"
* [p14] https://developer.apple.com/documentation/uikit/uiviewcontroller/prefersstatusbarhidden — "true if the status bar should be hidden"; …/prefershomeindicatorautohidden — "returning true is no guarantee that the indicator will be hidden."
* [p15] https://developer.android.com/about/versions/16/behavior-changes-16 — "For apps targeting Android 16 (API level 36), orientation, resizability, and aspect ratio restrictions no longer apply on displays with smallest width >= 600dp."
* [p16] https://developer.apple.com/documentation/uikit/uiviewcontroller/supportedinterfaceorientations — "multitasking apps must support all orientations."
* [p17] https://developer.android.com/reference/android/view/ScaleGestureDetector — "Detects scaling transformation gestures using the supplied MotionEvents."
* [p18] https://developer.apple.com/documentation/uikit/uipinchgesturerecognizer — "interprets pinching gestures involving two touches."; …/uipangesturerecognizer — "interprets panning gestures."
* [p19] https://developer.android.com/develop/ui/views/graphics/opengl/about-opengl — "OpenGL ES 3.0 - This API specification is supported by Android 4.3 (API level 18) and higher."; OpenGL ES 3.0 specification §3.8.3.1 (Khronos, GitHub): required sized formats include "R16I, R16UI"
* [p20] https://github.com/KhronosGroup/Vulkan-Docs/blob/main/chapters/formats.adoc — `VK_FORMAT_R16_UINT` in ".Mandatory Format Support: 16-bit Components"
* [p21] https://developer.apple.com/documentation/metal/mtlpixelformat/r16uint — "Ordinary format with one 16-bit unsigned integer component."
* [p22] https://developer.android.com/media/platform/supported-formats — AV1: "Encoder and decoder are mandatory beginning with Android 14."
* [p23] https://developer.apple.com/documentation/videotoolbox/vtishardwaredecodesupported(_:) — "Returns a Boolean value that indicates whether the current system supports hardware decode for the specified codec."
* [p24] https://developer.android.com/media/platform/supported-formats — images: JPEG, GIF, PNG, BMP, WebP, HEIF, AVIF; no JPEG 2000
* [p25] https://developer.apple.com/library/archive/documentation/GraphicsImaging/Conceptual/ImageIOGuide/imageio_basics/ikpg_basics.html — "such as JPEG, JPEG2000, RAW, TIFF, BMP, and PNG"; "Not all formats are supported on each platform." (an archived guide)
* [p26] https://developer.android.com/reference/android/net/http/HttpEngine.Builder — "Sets whether QUIC protocol is enabled."; `HttpEngine` offers `UrlRequest` and `BidirectionalStream`, no WebSocket and no QUIC stream
* [p26b] the same page, `addQuicHint` — "Note that enableHttpCache ( HTTP_CACHE_DISK ) is needed to take advantage of 0-RTT connection establishment between sessions." (fetched 2026-12-27)
* [p27] https://developer.apple.com/documentation/network/nwprotocolquic — "A network protocol for connections that use the QUIC transport protocol."
* [p28] https://developer.apple.com/documentation/foundation/urlsessionwebsockettask — "A URL session task that communicates over the WebSockets protocol standard."
* [p29] https://developer.android.com/training/monitoring-device-state/doze-standby — "Suspends network access."
* [p30] https://developer.android.com/about/versions/15/behavior-changes-15 — "The 6-hour time limit is shared by all of an app's dataSync foreground services."
* [p31] https://developer.apple.com/library/archive/technotes/tn2277/_index.html — "while the app is suspended the system may choose to reclaim resources out from underneath a network socket used by the app"
* [p32] https://developer.apple.com/documentation/foundation/urlsessionconfiguration/background(withidentifier:) — "this configuration makes it possible for transfers to continue even when the app itself is suspended or terminated."
* [p33] https://developer.android.com/develop/background-work/background-tasks/persistent — "tasks persist across app restarts and device reboots."
* [p34] https://developer.apple.com/documentation/backgroundtasks/bgtaskscheduler — "Background tasks give your app a way to run code even when the app is suspended"
* [p35] https://docs.rs/quinn/latest/quinn/struct.Endpoint.html — `rebind`: "Allows the endpoint's address to be updated live, affecting all active connections."
* [p36] https://docs.rs/quinn/latest/quinn/struct.Connecting.html — `into_0rtt`: "Convert into a 0-RTT or 0.5-RTT connection at the cost of weakened security"
* [p37] https://docs.rs/crate/quinn/latest — "Works on stable Rust, tested on Linux, macOS and Windows"
* [p38] https://developer.android.com/ndk/guides/stable_apis — "there are no separate libpthread or librt libraries. That functionality is included directly in libc"
* [p39] https://developer.apple.com/documentation/dispatch — "Execute code concurrently on multicore hardware by submitting work to dispatch queues managed by the system."
* [p40] https://developer.apple.com/app-store/review/guidelines/ — 2.5.2: "nor may they download, install, or execute code which introduces or changes features or functionality of the app"
* [p41] the same page — 4.2: "Your app should include features, content, and UI that elevate it beyond a repackaged website."
* [p42] https://developer.android.com/reference/android/app/Activity — `setRequestedOrientation`: "Change the desired orientation of this activity."

The toolkits:

* [t1] https://kotlinlang.org/docs/native-definition-file.html — "To include a static library into `.klib`, use `staticLibrary` and `libraryPaths` properties"; https://developer.android.com/training/articles/perf-jni; https://reactnative.dev/docs/the-new-architecture/pure-cxx-modules — "Writing a module in C++ is the best way to share platform-agnostic code between Android and iOS."; https://docs.flutter.dev/platform-integration/ios/c-interop — "Symbols statically linked into the application binary can be resolved using `DynamicLibrary.executable` or `DynamicLibrary.process`."; https://learn.microsoft.com/en-us/previous-versions/xamarin/ios/platform/native-interop — "the path parameter in the DllImport attribute needs to use the special name `__Internal`"; https://learn.microsoft.com/en-us/dotnet/maui/migration/ios-binding-projects (`NativeReference`, `Static`, XML only); https://docs.rs/slint/latest/slint/; https://github.com/Snapchat/Valdi/blob/main/docs/docs/native-polyglot.md — "expose a TypeScript API backed by a foreign language … like Objective-C, Swift, C++, Rust, Java or Kotlin."
* [t2] https://kotlinlang.org/docs/multiplatform/compose-uikit-integration.html — "add the UIKit elements that you want to use to a UIKitView"; https://developer.android.com/reference/kotlin/androidx/compose/foundation/package-summary — "Provides a dedicated drawing `Surface` as a separate layer"; https://reactnative.dev/docs/fabric-native-components-introduction — "wrap around a Host Component"; https://api.flutter.dev/javadoc/io/flutter/view/TextureRegistry.SurfaceProducer.html — "Uses a Surface to populate the texture."; https://docs.flutter.dev/platform-integration/android/platform-views — "Causes thread merging of raster & platform, which degrades Flutter FPS"; https://api.flutter.dev/ios-embedder/protocol_flutter_texture-p.html — "Copy the contents of the texture into a `CVPixelBuffer`."; https://learn.microsoft.com/en-us/dotnet/maui/user-interface/handlers/create — "map the cross-platform control API to the native views"; https://docs.rs/slint/latest/slint/wgpu_30/index.html — "integrate external, WGPU-based rendering engines"; Slint 1.14's changelog — "Added support for `unstable-wgpu-*` and `BackendSelector`'s `require_wgpu_*` on Android."; https://github.com/Snapchat/Valdi/blob/main/docs/docs/native-customviews.md — "injecting native views inside of an existing valdi feature through the `<custom-view>` element"
* [t3] https://developer.android.com/develop/ui/compose/touch-input/pointer-input/multi-touch — "you can use the `transformable` modifier"; https://reactnative.dev/docs/panresponder — "can be used to recognize basic multi-touch gestures."; https://api.flutter.dev/flutter/widgets/GestureDetector/onScaleUpdate.html; https://learn.microsoft.com/en-us/dotnet/maui/fundamentals/gestures/pinch — "used for performing interactive zoom."; https://docs.slint.dev/latest/docs/slint/reference/gestures/scalerotategesturehandler/ — "to handle pinch and rotation gestures."; https://github.com/Snapchat/Valdi/blob/main/docs/docs/core-touches.md — "Called whenever a view is pinched continuously"
* [t4] https://developer.android.com/develop/ui/compose/components/slider; https://archive.reactnative.dev/docs/slider — "Deprecated. Use react-native-community/react-native-slider instead."; https://api.flutter.dev/flutter/material/Slider-class.html; https://learn.microsoft.com/en-us/dotnet/maui/user-interface/controls/slider; https://docs.slint.dev/latest/docs/slint/reference/std-widgets/basic-widgets/slider/; Valdi `native-customviews.md` — "you might be able to implement a view class as a Valdi component itself. For example a `SliderView`."
* [t5] https://developer.android.com/reference/kotlin/androidx/compose/runtime/package-summary (`withFrameNanos`); https://reactnative.dev/docs/timers; https://api.flutter.dev/flutter/scheduler/Ticker-class.html — "Calls its callback once per animation frame"; https://learn.microsoft.com/en-us/dotnet/api/microsoft.maui.dispatching.idispatchertimer; https://docs.rs/slint/latest/slint/struct.Timer.html; *source code*, Valdi `valdi_core/src/PostInit.ts` (`setInterval`)
* [t6] https://developer.android.com/develop/ui/compose/system/setup-e2e — "a fully immersive experience where system bars are hidden"; https://reactnative.dev/docs/statusbar (`hidden`); https://api.flutter.dev/flutter/services/SystemChrome/setEnabledSystemUIMode.html; https://learn.microsoft.com/en-us/dotnet/communitytoolkit/maui/behaviors/statusbar-behavior — "customize the color and style of a device's status bar"; https://docs.slint.dev/latest/docs/slint/reference/window/window/ — "Whether to display the Window in full-screen mode."
* [t7] https://api.flutter.dev/flutter/services/SystemChrome/setPreferredOrientations.html — "This setting will only be respected on iPad if multitasking is disabled."; https://developer.android.com/guide/topics/manifest/activity-element — "the system ignores the following values of this attribute for apps that target Android 16 (API level 36)"
* [t8] https://pub.dev/packages/shared_preferences — "Wraps NSUserDefaults on iOS and SharedPreferences on Android."; https://learn.microsoft.com/en-us/dotnet/maui/platform-integration/storage/preferences; https://reactnative.dev/docs/asyncstorage — "Removed from React Native"; https://developer.android.com/kotlin/multiplatform/datastore — "Only DataStore Preferences is supported in KMP projects."; https://github.com/Snapchat/Valdi/blob/main/docs/docs/stdlib-persistence.md — "`PersistentStore` allows you to store binary data or strings that survive app restarts."
* [t9] https://learn.microsoft.com/en-us/dotnet/maui/platform-integration/communication/networking — "Whenever the connection profile or network access changes, the ConnectivityChanged event is raised"; https://pub.dev/packages/connectivity_plus (a community publisher); https://github.com/react-native-netinfo/react-native-netinfo — "created when the NetInfo was split out from the core of React Native."
* [t10] https://api.flutter.dev/flutter/widgets/WidgetsBindingObserver/didHaveMemoryPressure.html — "Called when the system is running low on memory."; https://reactnative.dev/docs/appstate — `memoryWarning` (iOS); https://learn.microsoft.com/en-us/dotnet/maui/fundamentals/app-lifecycle — `OnApplicationTrimMemory`; *source code*, Valdi `SCValdiRuntimeManager.mm`, `ValdiViewLoaderManager.kt`
* [t11] https://docs.flutter.dev/ui/navigation/deep-linking — "Verified HTTP and HTTPS deep links (Android App Links and iOS universal links) open your app directly"; https://reactnative.dev/docs/linking; https://learn.microsoft.com/en-us/dotnet/maui/android/app-links; the MAUI lifecycle page — "use `SceneOpenUrl` for URL contexts"; https://kotlinlang.org/docs/multiplatform/compose-navigation-deep-links.html; Slint 1.16 — "Added `Platform::open-url` function to open a URL in the default browser."
* [t12] https://kotlinlang.org/compose-multiplatform/ — "Android, iOS, and desktop are Stable and ready for production."; https://reactnative.dev/blog/2024/10/23/release-0.76-new-architecture; https://docs.flutter.dev/reference/supported-platforms; https://learn.microsoft.com/en-us/dotnet/maui/supported-platforms; https://slint.dev/blog/slint-1.5-released; https://slint.dev/blog/slint-1.12-released — "the iOS tech-preview"; https://github.com/Snapchat/Valdi/blob/main/VERSIONING.md
* [t13] https://developer.android.com/reference/kotlin/androidx/compose/ui/graphics/ImageBitmapConfig — `F16`: "stored as a half-precision floating point value."; https://reactnative.dev/docs/image — "The currently supported formats are `png`, `jpg`, `jpeg`, `bmp`, `gif`, `webp`, `psd`"; https://learn.microsoft.com/en-us/dotnet/maui/user-interface/graphics/images; https://docs.rs/slint/latest/slint/struct.SharedPixelBuffer.html; https://github.com/Snapchat/Valdi/blob/main/docs/docs/core-images.md; https://api.flutter.dev/flutter/dart-ui/decodeImageFromPixels.html (formats include `rFloat32`; its wording not quoted verbatim)
* [t14] https://kotlinlang.org/compose-multiplatform/ — "desktop apps for Windows, macOS, and Linux"; https://reactnative.dev/docs/out-of-tree-platforms; https://docs.flutter.dev/reference/supported-platforms; https://learn.microsoft.com/en-us/dotnet/maui/supported-platforms — "macOS 12 or higher, using Mac Catalyst."; https://docs.slint.dev/latest/docs/slint/guide/platforms/desktop/general/; Valdi `VERSIONING.md` — Windows "Not supported and not planned."

## For the owner, in plain words

By the platforms' own documents, nothing of today's viewer is impossible in any of the ways to build the app; each
"no" above is either a narrow gap with a way round it or a price on one route. The page kept whole (A) loses nothing it
has today, but on the iPhone it depends on a recent system: iOS 17 for its drawing, iOS 26 for its saved frames and 26.4
for WebTransport. Full screen on an iPhone is not promised by Apple for a web page, so the app would hide its own bars.
A page can never choose the network, move a connection, see a network change on the iPhone or hear that memory is low;
those come only from the app, and in A the app must tell the page. Every way without a web page can do every feature,
but none of the toolkits can show our 16-bit picture with its own image type: each must host the native drawing surface
our Rust paints, which Compose, React Native, MAUI and Valdi offer as an embedded native view, Flutter as a texture and
Slint only through an interface it calls unstable and does not document on the iPhone. React Native's core has no slider
and no pinch; Valdi has no slider element; Slint documents no deep links, orientation lock or network events, and is a
preview on the iPhone. Building with none of our Rust is possible on the iPhone, which offers QUIC, but on Android needs
outside libraries for QUIC, the WebSocket and HTJ2K. Everything here is what the documents promise; what a phone does
is still owed its run.

[fnr]: features-native-routes.md
