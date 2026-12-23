# What do a plain WebKit app, React Native, Compose Multiplatform and Flutter each give the client, as a host for the page, as its interface, and in a browser?

*2026-12-22, by one session that wrote none of the studies it starts from. **A survey: nothing was built or run.** It
starts from [`native-parts.md`](https://github.com/dary-dc/wt-pacs/blob/claude/native-parts-survey/docs/native/evidence/native-parts.md)
(*NP*, on `claude/native-parts-survey` at `0e2e88df9`), [`candidate-discovery.md`](candidate-discovery.md) (*CD*),
[`app-shell-options.md`](app-shell-options.md) (*AS*), [`../README.md`](../README.md) §4 (*R4*, the app shapes) and the
simulator and emulator rows ([`ios-shell.md`](ios-shell.md), [`app-shell-emulator.md`](app-shell-emulator.md)), and
does not redo them. The question (asked 2026-12-22): WebKit in a native app, React Native, Compose Multiplatform and
Flutter as routes; for each, the page hosted, the interface rewritten, the same code in a browser, and our parts.
Eliminated only on a sourced hard constraint (`CLAUDE.md` §Measurement).*

*Corrected 2026-12-23 after a blind review: "as a host, the four are one route" held only where the page can be
served on the app's own scheme, which the first version did not check for React Native or Flutter; it is now stated per
framework (§The answer, §2, §4, §5, §6). Added: Expo's DOM components (§2), react-native-webgpu (§2), Kotlin/Native's
C interop (§3), the Flutter texture's 8-bit formats with its copy relabelled theory (§4), the viewer's line count with
what it counts (§0). Sources A25–A30, fetched 2026-12-23.*

**Labels.** **source**: quoted verbatim from a page fetched 2026-12-22 (§Sources, A1–A24; A25–A30 on 2026-12-23), each quote matched against
the page's text by this session; **derived**: a step written out from sources or from this repository's code at
`524e57ed0`; **theory**: follows, not checked; **not found**: looked for in the source named and absent; **measured**:
a row of another study, cited at its place.

## The answer

* **As a host for our page, each puts it in the system's web view, but they are one route only where the page can be
  served on the app's own scheme** (source, derived): WKWebView on Apple's side and the Android WebView on Android (A9,
  A23, A1's `WKUserScript`; Compose on Android by `AndroidView`, A24). On iOS the shipped route rests on that scheme:
  only the scheme page reached the loopback relay, and from `https` it is blocked (measured, `ios-shell.md` i3, i4).
  Compose holds the WKWebView object (A23) and is a thin app; Flutter reaches the scheme through a community package,
  flutter_inappwebview's `resourceCustomSchemes` (A26), the first-party package **not read**; React Native's web view
  package names no scheme handler (A1, A25: **not found**), so its page loads from `file://` (as Expo's DOM components
  do in release builds, A27), from `https`, where i4 blocks the relay, or through a native web-view module of ours.
  Where the page reaches the scheme, what of it runs is the web view's, the same as in a thin native app or Tauri (*AS* §1).
  What a framework adds is native screens around the page in its own language, and what it costs is that language's
  runtime plus a binding to our Rust QUIC part, which Tauri does not need (*AS*: "no FFI: the app is Rust"). React
  Native's and Flutter's web view packages carry only strings between page and app (A1, A10); a loopback WebSocket
  (*NP* (a)) does not pass through them, so the link is unchanged.
* **As the interface, the page rewritten, what survives is the Rust** (derived): the native session (`client/native`),
  the native decoders, the wgpu painter; no framework runs the page's JavaScript as it is, since React Native's engine
  lists no `Worker`, `WebAssembly` or WebGL among its APIs (A2, A3: **not found**), and Flutter and Compose do not run
  JavaScript. The 12-bit window and level is painted either by our wgpu painter on a native surface the framework hosts
  (one upload a frame, as `client/native` does today, R4 §2), or in the framework's own shader, where Flutter's
  shaders take no unsigned integers and only `sampler2D` (A16, source), so the page's `R16UI` painter does not port as
  written, and Compose's half-float bitmap holds 12-bit samples exactly only up to 2048 (derived from A21). React
  Native has a second, JavaScript path: react-native-webgpu (A28, community), where WebGPU's `r16uint` textures could
  carry the page's painter (theory); whether the package exposes them: **not found**.
* **In a browser, for the day WebTransport moves by itself:** React Native's web target is community-kept (A4) and is
  the browser's DOM, so our page's modules run in it unchanged (theory), and Expo's DOM components run the same web
  code "in a webview on native and as-is on web" (A27); Flutter's web is supported (A14) and draws on
  WebGL or WebGPU (A11), with a DOM `<canvas>` of ours placed by `HtmlElementView` (A12, A13); Compose's web is
  **Beta** (A20) and can share its WebGL context with a renderer of ours (A22, experimental). None reaches the browser
  with fewer parts than the page itself (derived).
* **WKWebView, the first use of all four on Apple's side:** an app-served page reaches the loopback relay but is not
  cross-origin isolated (measured, simulator, `ios-shell.md`), so the shipped page stops at its start-up guard
  (`client/transport/consumer.js:245`) until the owner's decision there; WebTransport inside it is WebKit's from iOS 26
  (source, `docs/decode/engines.md` row 7) and stalls in Safari on macOS (measured, `docs/transport/design.md` T9).
  Every decode and paint row of the client on iOS is still a device's to decide (engines.md rows 1–8, **D**).
* **Eliminated:** none of the four, as host or as interface; React Native's missing scheme handler is a native module
  to write, a cost and not a hard constraint. **The trial that would tell most:** §6.

## 0. What every route starts from

The page today (derived, `client/` at `524e57ed0`): the transport (`client/transport`, TypeScript over WebTransport or a
WebSocket, or the Rust session compiled to WASM), the decoders (OpenJPH and dav1d compiled to WASM, AV1 by WebCodecs
first), the frame check (XXH3 in WASM), the paint (`client/paint/paint-worker.js`, WebGL2 on an `OffscreenCanvas` in a
worker, `R16UI` textures read by a `usampler2D` and a window table), and the viewer (`client/viewer`: 1 453 lines in its `.js` and `.html` files that are neither tests nor checks, 4 460
in all its files).
`client/native` (Rust, about 3 200 lines) holds a second session on `wt-pacs/1`, native decode, a native cache and the
wgpu painter, paused (*R4*).

## 1. WebKit in a native app (and the Android WebView beside it)

**As a host.** This is *NP* (a) and (b) and *AS*'s "system WebViews used directly"; read there. What of our page runs
in WKWebView, from WebKit's sources and our rows:

| the client needs | in WKWebView | label, where |
| --- | --- | --- |
| a secure context, the page served on the app's scheme | yes | measured, simulator iOS 18.6 and 26.2 (`ios-shell.md` i1) |
| cross-origin isolation, `SharedArrayBuffer` | **no** on the app's scheme, even with COOP and COEP; yes on an `https` page | measured (i1, i1b) |
| the loopback WebSocket to an in-app relay | yes from the app's scheme, no from `https` | measured (i3, i4) |
| a streamed response from the app's scheme | yes, piece by piece | measured (i5) |
| WebTransport | from iOS 26 where Network.framework's functions load, unconditionally from 27 | source (engines.md E5–E7); not run in WKWebView |
| a WebTransport session carrying frames | Safari stalls after 7 frames of 1 MiB on macOS 15 and after 23 MiB on macOS 26 | measured, Safari on macOS, loopback (`docs/transport/design.md` T9); iOS not run |
| WebCodecs AV1, WASM SIMD decoders, the frame check, `OffscreenCanvas` WebGL2 with `R16UI`, OPFS | not known on iOS | engines.md rows 1–8, 10: **D**, a device decides |

So, derived: in an app the page reaches native QUIC (the relay) or shared memory, not both; the shipped page's guard
refuses a page that is not isolated when it decodes (`consumer.js:245`), and `ios-shell.md` already asks the owner
whether that guard may go inside an iOS app. **No new action here:** that decision is open where it belongs. On
Android, a current WebView with the allowlist isolates the page and every local link works (measured, emulator,
`app-shell-emulator.md`).

**As the interface.** Not a route by itself: a native app that drops the page is *NP* (f) and *R4*'s "Rust core +
native UI".

**In a browser.** The page is the browser client; nothing to port.

**Parts ours** (derived): the relay and its start-up, the app-scheme handler answering the page's fetches (*AS* R), two
native projects (Swift, Kotlin) and their FFI to Rust (*AS*'s table), the guard's decision on iOS.

## 2. React Native

**As a host.** React Native's web view is a community package, "compatible with **iOS**, **Android**, **Windows** and
**macOS**" (A1b), WKWebView on iOS (A1: it injects with "a WKUserScript"). Its message channel: "window.ReactNativeWebView.postMessage
only accepts one argument which must be a string" (A1). Binary frames therefore go by the loopback WebSocket, which
does not pass through the package (derived), or base64 (*NP* (b), iOS). Over a thin app it adds React screens outside
the page and a JavaScript engine; the QUIC part is a native module, generated from Rust by
`uniffi-bindgen-react-native`, "a tool that generates TypeScript bindings for Rust code, making it usable in React
Native apps, web pages, and Node.js" (A8). Whether the package exposes the web view's scheme handler or Android's
isolation allowlist: **not found** in A1; its reference names a scheme only for `file` access, "whether JavaScript
running in the context of a file scheme URL should be allowed to access content from other file scheme URLs" (A25),
and no `WKURLSchemeHandler` (**not found**). So (derived) the page cannot be served on the app's scheme through it: it
loads from `file://`, from `https`, where the loopback relay is blocked (measured, `ios-shell.md` i4), or through a
native web-view module of ours that installs the handler. Whether a `file://` page reaches the relay: not run. A native
module is a cost, not a hard constraint: nothing is eliminated.

**Expo's DOM components** are React Native's own form of the host and the browser at once: "Use Expo DOM components to
run web code in a webview on native and as-is on web" (A27). Data goes in through "serializable props ( number ,
string , boolean , null , undefined , Array , Object )", "You cannot add native views to DOM components", and
"Release builds: DOM components served using the file:// scheme are provided a secure context by default" (A27). So
(derived) our page's modules could be one DOM component, in the web view on phones and as-is in a browser; it carries
no binary, so frames still go by the loopback, and its `file://` page meets the same unrun question.

**As the interface.** "In most cases, React Native will use Hermes"; "Note that on iOS, JavaScriptCore does not use JIT
due to the absence of writable executable memory in iOS apps" (A2). Its "Browser" APIs: `require`, `console`,
`XMLHttpRequest`, `fetch`, the timers and `requestAnimationFrame` (A2). `Worker`, `WebAssembly`, WebGL, WebTransport:
**not found** in A2 or in Hermes's feature list (A3); WebTransport is an open proposal only (*NP* N11). So (derived)
what survives of ours is the Rust: the session (`client/native`) and native decoders through generated bindings,
whose memory JavaScript can hold without a copy (*NP* N10, N12); the page's JavaScript survives only where it touches no
browser API. The paint: Expo's GL view "acts as an OpenGL ES render target" and "resembles a WebGL2RenderingContext in
the WebGL 2 spec" (A7), with some WebGL2 methods "currently unimplemented" (A7); whether `R16UI` textures and integer
samplers work there: **not found**. The sure path is our wgpu painter on a native view, one upload a frame (derived from
*R4* §2). A second JavaScript path: react-native-webgpu, "WebGPU for React Native, powered by Dawn" (A28, community).
WebGPU has `r16uint` textures read by integer sampling (theory, from WebGPU's format table; not checked in the
package), so the page's `R16UI` painter could port to WebGPU there; whether the package exposes those formats: **not
found** (its README names none). Workers: JavaScript has one thread; threads are the Rust's (derived).

**In a browser.** React Native lists its web target under "From Community": "React Native Web - React Native on the web
using React DOM" (A4); it "makes it possible to run React Native components and APIs on the web using React DOM" (A5),
and Expo says it "has first-class support for building full-stack websites with React" (A6). On the web the code is
the browser's JavaScript, so our transport, WASM decoders, workers and WebGL2 painter can live inside it unchanged, in
web-only files (theory). The two targets then share the screens, not the client: the page's modules on the web, the
Rust on phones (derived). Expo's DOM components (above) are the one way here that the same page modules also run in
the app, inside its web view.

**Parts ours** (derived): the screens once in React; as a host on iOS, a native web-view module with the scheme
handler unless a `file://` page reaches the relay; on phones the Rust session, decoders and painter with generated
bindings, the native view hosting the painter per platform; on the web the page's modules as today; two clients'
worth of transport and paint, one of screens.

## 3. Compose Multiplatform

**As a host.** "You can implement a web view in Compose Multiplatform using UIKit's WKWebView component" (A23), by
`UIKitView`; on Android, "You can include an Android View hierarchy in a Compose UI" (A24). The app holds the web
view object itself, so every platform API of §1 is reachable as in a thin app (derived): it is a thin native app whose
screens are Kotlin, and it reaches the app's scheme as a thin app does. The QUIC part: Rust through "UniFFI's
third-party KMP bindings" (*R4*), or Kotlin/Native's own C interop, the first-party route: "The C libraries import is
in Beta" (A30), over a C interface of our Rust (derived).

**As the interface.** Compose's own bitmaps: "Argb8888 Each pixel is stored on 4 bytes", "F16 Each pixel is stored on
8 bytes" (A21). A half float has 11 significant bits, so a 12-bit sample is exact only up to 2048 (derived); an exact
12-bit picture in Compose's own drawing needs packing into two 8-bit channels and a shader to undo it (theory), and a
shader API common to every Compose target: **not found**. The sure path, as for React Native: our wgpu painter on the
native surface `UIKitView` or `AndroidView` hosts (*R4*: "the UI hands the core a `CAMetalLayer` or `ANativeWindow`").
What survives: the Rust; no JavaScript. Threads: Kotlin's and Rust's (derived).

**In a browser.** "Web based on Kotlin/Wasm: Beta" for the Compose UI framework, against Stable on Android, iOS and
desktop (A20). It needs WebAssembly's garbage collection; "Chrome 119", "Firefox 120", "Safari 18.2" (A22b). A
`WebGLRenderTarget` "lets you draw into a texture with WebGL and display the result in Compose through a `Painter`";
"The renderer shares the WebGL context with Compose" (A22), marked `@OptIn(ExperimentalComposeUiApi::class)` in its
example. So our WebGL2 painter could draw into Compose's context (theory); whether that context is WebGL2 with integer
textures: **not found**. How Compose draws on the web (a canvas through Skia): **not found** on the official pages read.
Our transport and WASM decoders would be reached through Kotlin/Wasm's JavaScript interop (A22c, theory).

**Parts ours** (derived): the screens once in Kotlin; the Rust core with KMP bindings on phones; on the web, the page's
modules behind interop declarations, and our painter in a shared context marked experimental.

## 4. Flutter

**As a host.** "On iOS the WebView widget is backed by a WKWebView", "On Android the WebView widget is backed by a
WebView"; Android SDK 24+, iOS 13.0+ (A9). A JavaScript channel's message: "message → String" (A10). As React Native:
binary by the loopback WebSocket (derived). The QUIC part: Rust by flutter_rust_bridge, which supports "Android, iOS,
Windows, Linux, MacOS, and Web (both JavaScript and WebAssembly)" (A19). Whether `webview_flutter` exposes the scheme
handler or the isolation allowlist: **not read** (its platform packages were not fetched). A community package does
name it: flutter_inappwebview's `resourceCustomSchemes`, "List of custom schemes that the WebView must handle",
`IOSPlatform(available: "11.0")` (A26). So (derived) Flutter reaches the app's scheme through that package, not the
first-party one.

**As the interface.** Two ways to paint a 12-bit frame:

* **Our wgpu painter into a Flutter `Texture`**, "A rectangle upon which a backend texture is mapped" (A18): per *R4*,
  "a `CVPixelBuffer` copy on Apple, `SurfaceProducer` on Android". Flutter's header: "Copy the contents of the texture
  into a `CVPixelBuffer`", of type `kCVPixelFormatType_32BGRA` or one of two 8-bit 4:2:0 types (A29). So the window and
  level is drawn by our shader before Flutter sees the frame, into 8-bit pixels (derived). Copies a frame: the upload
  and our shader (derived); on Apple one copy more into the pixel buffer (theory: A29 does not say whether that is a
  pixel copy or a buffer our wgpu painted into, handed over).
* **Flutter's own shader on a float image.** `rFloat32`: "Each pixel is 32 bits, the red channel is just one 32 bit
  float" (A17), which holds any 12-bit sample exactly (derived: 24 significant bits). But "Unsigned integers and
  booleans aren't supported", "`sampler2D` is the only supported sampler type" (A16), so the page's `usampler2D`
  painter is rewritten for floats (derived). Copies: the conversion to floats (twice the bytes), the image's creation,
  its upload (theory); whether `rFloat32` images are accepted on every backend: **not found**.

What survives: the Rust; no JavaScript. Workers: Dart isolates natively, but "Multiple Isolates not supported by
Flutter web" (A15).

**In a browser.** Flutter lists Safari "Supported 15.6 and newer" (A14). It draws "using hardware-accelerated browser
graphics APIs (WebGL and WebGPU) through its CanvasKit and Skwasm renderers" (A11). Its WebAssembly build needs
"Safari 26.2+" (opt-in) and "Chromium 137+", falling back to JavaScript and CanvasKit (A12). "When
window.crossOriginIsolated is true, Flutter runs its 2D WebAssembly rasterizer on a dedicated Web Worker with an
OffscreenCanvas object" (A12): the isolation our page already asks for. For our painter: "To avoid per-frame texture
copies in full-viewport 3D scenes, composite a DOM `<canvas>` element with an `HtmlElementView` widget" (A12); "underlying
platform views might sometimes swallow pointer events before they can reach Flutter" (A13). So on the web our WebGL2
canvas, workers and WASM decoders can sit inside a Flutter page as a DOM element driven by our JavaScript (theory).

**Parts ours** (derived): the screens once in Dart; the Rust core with generated bindings on phones and the web; a
texture path per platform (*R4*: five); on the web our page's canvas and workers inside an `HtmlElementView`.

## 5. Side by side

| | WebKit/WebView app | React Native | Compose Multiplatform | Flutter |
| --- | --- | --- | --- | --- |
| host: the page runs in | WKWebView / Android WebView | the same (A1) | the same (A23, A24) | the same (A9) |
| host: the app's scheme reachable (iOS) | yes, the app's own handler | not by its package (A1, A25: **not found**): a native module of ours, or `file://` (Expo DOM, A27), not run | yes, the app holds the WKWebView (A23) | through a community package (A26); first-party **not read** |
| host: page ↔ app, binary | scheme, loopback, Android shared memory (*NP*) | string messages (A1); loopback | the web view's own APIs | string messages (A10); loopback |
| host: adds over Tauri | native screens in Swift and Kotlin | React screens, a JS engine, generated Rust bindings | Kotlin screens, KMP bindings or C interop (Beta, A30) | Dart screens, flutter_rust_bridge |
| interface: what of ours survives | — (page kept) | the Rust; JS without browser APIs | the Rust | the Rust |
| interface: 12-bit paint | — | our wgpu on a native view; GL view's integer textures **not found**; react-native-webgpu (community), `r16uint` **not found** | our wgpu on a native view; F16 inexact past 2048 | our wgpu into an 8-bit `Texture` (+1 copy on Apple, theory); or float shader, no `usampler2D` |
| browser: target, its word | the page itself | React Native Web, "From Community" | "Beta" | "Supported" |
| browser: our transport, WASM, WebGL2 | as today | as today, in web-only files (theory); Expo DOM components, the same code in the app's web view (A27) | through interop; shared WebGL context, experimental | a DOM canvas in `HtmlElementView` |
| parts ours a platform | relay, scheme handler, two native projects | screens once; Rust bindings; painter's native view ×2 | screens once; bindings; painter's surface ×2 | screens once; bindings; texture path ×5 (*R4*) |
| size | **not found** | **not found** | **not found** | **not found** |
| eliminated | no | no | no | no |

Derived from the table: as a host, a framework that reaches the app's scheme buys only the screens outside the page,
and React Native reaches it only with a native module of ours or a `file://` page shown to reach the relay; as the interface, each keeps
our Rust and none keeps the page, so it is *R4*'s choice of a UI toolkit for candidate C, not a new candidate; for the
browser, only React Native's web target runs our modules as they are, because it is the DOM.

## 6. The single trial that would tell most

**The product's viewer page, as shipped but for the start-up guard, in WKWebView on the iOS simulator, served from the
app's scheme over the loopback relay** (*NP* §8 trial 1, iOS half): passes when a demo series' first frame and its
full fill paint with the painted pixels equal to the decoded ones. It decides, for the hosts that reach the app's
scheme on Apple's side (a thin app, Compose, Flutter through its community package), whether the page's decode and paint rows (engines.md 1–8, all **D** on iOS) run in WKWebView at all;
the simulator shows behaviour, not time. If it fails, every route keeps only its interface form, which is a rewrite
around our Rust. React Native's host needs one step first: a native web-view module of ours with the scheme handler,
or the same trial from a `file://` page. The CI job and its limits are `ios-shell.md`'s.

## Fixtures and limits

Read, not run: official pages and two projects' READMEs fetched 2026-12-22, each quote matched against the fetched
text by this session (A1–A24); six more sources fetched and matched 2026-12-23 (A25–A30). This repository at `524e57ed0` (`claude/release-v0`). The measured lines are other
studies': `ios-shell.md` (iPhone 16 simulator, iOS 18.6 and 26.2, one Mac runner), `app-shell-emulator.md` (one x86_64
Android 16 emulator, WebViews 133 and 162), Safari on macOS over loopback (T9). No phone, no emulator, no lab host here.
No framework's binary size, start-up or frame time was found or measured. The community packages (A1, A4, A5, A26, A28) state
no support level beyond their pages.

## Sources (fetched 2026-12-22 UTC; A25–A30 2026-12-23)

* A1 https://github.com/react-native-webview/react-native-webview/blob/master/docs/Guide.md — postMessage, injection
* A1b https://github.com/react-native-webview/react-native-webview (README)
* A2 https://reactnative.dev/docs/javascript-environment
* A3 https://github.com/facebook/hermes/blob/main/doc/Features.md
* A4 https://reactnative.dev/docs/out-of-tree-platforms
* A5 https://github.com/necolas/react-native-web/blob/master/packages/react-native-web/README.md
* A6 https://docs.expo.dev/workflow/web/
* A7 https://docs.expo.dev/versions/latest/sdk/gl-view/
* A8 https://github.com/jhugman/uniffi-bindgen-react-native (README)
* A9 https://pub.dev/packages/webview_flutter
* A10 https://pub.dev/documentation/webview_flutter/latest/webview_flutter/JavaScriptMessage-class.html
* A11 https://docs.flutter.dev/platform-integration/web/renderers
* A12 https://docs.flutter.dev/platform-integration/web/wasm
* A13 https://docs.flutter.dev/platform-integration/web/web-content-in-flutter
* A14 https://docs.flutter.dev/reference/supported-platforms
* A15 https://dart.dev/language/isolates
* A16 https://docs.flutter.dev/ui/design/graphics/fragment-shaders
* A17 https://api.flutter.dev/flutter/dart-ui/PixelFormat.html
* A18 https://api.flutter.dev/flutter/widgets/Texture-class.html
* A19 https://github.com/fzyzcjy/flutter_rust_bridge (README)
* A20 https://kotlinlang.org/docs/multiplatform/supported-platforms.html
* A21 https://developer.android.com/reference/kotlin/androidx/compose/ui/graphics/ImageBitmapConfig
* A22 https://kotlinlang.org/docs/multiplatform/compose-webgl-interop.html; A22b https://kotlinlang.org/docs/wasm-faq.html; A22c https://kotlinlang.org/docs/wasm-overview.html
* A23 https://kotlinlang.org/docs/multiplatform/compose-uikit-integration.html
* A24 https://developer.android.com/develop/ui/compose/migrate/interoperability-apis/views-in-compose
* A25 https://github.com/react-native-webview/react-native-webview/blob/master/docs/Reference.md
* A26 https://github.com/pichillilorenzo/flutter_inappwebview/blob/master/flutter_inappwebview_platform_interface/lib/src/in_app_webview/in_app_webview_settings.dart
* A27 https://docs.expo.dev/guides/dom-components/
* A28 https://github.com/wcandillon/react-native-webgpu (README)
* A29 https://github.com/flutter/flutter/blob/master/engine/src/flutter/shell/platform/darwin/common/framework/Headers/FlutterTexture.h
* A30 https://kotlinlang.org/docs/native-c-interop.html

## For the owner, in plain words

All four frameworks show our page the same way: inside the phone's own web view, which on iPhone is always WebKit.
On iPhone the page must be served from the app's own address to reach our network part: Compose and a plain app can
do that, Flutter can through a community add-on, and React Native's web view cannot without a small native module of
ours (or a page loaded from a file, not yet tried). Expo, React Native's main toolkit, can also put our web code in the
app's web view and in a browser unchanged. Beyond that, as a wrapper around the page none of them changes what the page can do; they only let us write screens around it in
their own language, at the price of carrying that language's runtime and a connector to our Rust network part, which
Tauri does not need. If instead we rewrite the interface in one of them, our JavaScript does not come along (React
Native's engine has no workers, WebAssembly or WebGL, and the other two are not JavaScript); what comes along is our
Rust: the network part, the decoders and the painter that draws a 12-bit picture with window and level. Each
framework can host that painter on a native surface; their own drawing tools are weaker for 12-bit pictures (Flutter's
shaders take no integers, Compose's half-float pictures lose detail above 2048). For a future in browsers, React
Native's web version is plain web code, so our page's parts work there as they are; Flutter's web is supported and
can hold our canvas; Compose's web is still Beta. Nothing is ruled out. The one check that would tell most is to run
our real viewer in an iPhone app's web view on Apple's simulator, because every route depends on that web view first.
