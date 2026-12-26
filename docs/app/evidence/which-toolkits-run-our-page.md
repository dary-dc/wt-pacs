# Which toolkits run our page's own browser code, and which only pack it?

*2026-12-26, read and not run.* A **toolkit** here is anything an app is built with: a framework (React Native,
Flutter), a script engine alone, or a browser engine as a library. A **web view** is a browser engine the app shows as
one of its views (Android's `WebView`, iOS's `WKWebView`). **The decision:** for each toolkit, which parts of our
page's browser code does it run **itself, with no web view**, and what must stand in for the rest? Outcomes, by class:
**runs it itself** (the page as it is, on an engine the toolkit brings), **runs part of it** (some modules run, the
rest replaced: then how much of "our page unchanged" is left), **packs it only** (a web view does the work: the toolkit
is one more way of packing route A or 0). It leads to which toolkits get a deep study and a trial.

Labels: **read** (an official page or a source line, quoted, §Sources), **derived** (from what is read), **theory**,
**not documented** (looked for on the toolkit's own pages, not found). Nothing here is **measured**. Read first, not
repeated: [`features-by-route.md`](features-by-route.md) §1 (the page's 36 needs, n1 to n36, and what web views give
them), [`engine-without-web-view.md`](engine-without-web-view.md) (script engines alone, our modules by file, Apple's
rule on run-time compilation), [`routes-wide-search.md`](routes-wide-search.md) §2 (other engines) and §7 (Valdi).

## The answer

* **No toolkit runs our whole page itself on an iPhone.** On iOS the only engines that run a page are WebKit's, in
  `WKWebView`; another engine is "for dedicated browser apps and apps providing in-app browsing experiences in the
  EU" (*read*, O107 of [`ways-into-an-app.md`](ways-into-an-app.md)). On Android three engines as libraries can:
  GeckoView, WPE's Android view and, not yet stable, Servo (*read*, §2).
* **Every framework that brings its own script engine runs part of it: the planner, not the page.** React Native,
  NativeScript, Lynx, Valdi, Node.js on phones and the engines alone run `client/`'s modules that touch no page API:
  1 118 code lines unchanged and 207 over host globals (*derived*, `engine-without-web-view.md` §3). None documents
  Web Workers with transfer, WebGL2 on an `OffscreenCanvas`, WebCodecs, WebTransport or the origin's private files
  (§3). What stands in is native code: our Rust core, a native decoder, a native painter, screens in the toolkit. That
  **is route C** (*derived*): the planner kept is the whole of what remains of "our page unchanged".
* **One new candidate runs more than the planner: WebF** (found by the wide search, §2.2), a web engine of its own
  built on Flutter: HTML, CSS, the DOM, `fetch`, WebSockets, `localStorage` and Canvas 2D "natively on Flutter",
  QuickJS for script (*read*, W1, W2). Its pages do not document Workers, WebGL or WebAssembly, so our decoders and
  our painter would not run in it as they are (*derived*): at best our screens run in it, and it is route B with a
  second engine. It gets the one study and trial this row appends (§6).
* **WebAssembly inside an app on an iPhone is never compiled at run time** outside WebKit's web content process.
  Apple gives the just-in-time entitlement on iOS to "your web content extension’s target" of BrowserEngineKit only
  (*read*, S16 of `engine-without-web-view.md`); JavaScriptCore's own developers: "On iOS, JSC API clients never had
  JIT support" and "JSC's Wasm implementation still requires JIT support in order to work" (*read*, J1). So an app's
  own engine runs our decoders **interpreted** (WAMR, wasm3, Wasmtime's Pulley) or **compiled before shipping** to
  native code (wasm2c, as Polygen does), never as the page's `WebAssembly.instantiate` does today (*derived*).
* **Everything else packs it.** Capacitor, Cordova, Ionic, Tauri, Expo's DOM components, .NET MAUI's HybridWebView and
  Blazor Hybrid, Flutter's and Compose's web views: each shows our page in the system's web view, and our code reaches
  exactly what that web view gives (*read*, §3). They differ only in the link they add.

## 1. What our page asks of a browser

Read at `claude/release-v0`'s tip `2c2fc1849` (`client/`), grouped once; the n-numbers are
`features-by-route.md` §1's, which holds the file and line of each.

| # | asks | n |
| --- | --- | --- |
| P1 | JavaScript modules, dynamic `import()`, `import.meta.url`; timers and `performance.now` in workers | n19, n30, n35 |
| P2 | module Web Workers, nested; `postMessage` with transferred buffers, `MessageChannel`; shared memory (lab only) | n1, n5, n11 |
| P3 | WebAssembly with 128-bit SIMD: OpenJPH (HTJ2K), dav1d (AV1), XXH3 (the frame check) | n4 |
| P4 | AV1 by WebCodecs' `VideoDecoder` in a worker, dav1d-WASM where it is missing | n6, n7 |
| P5 | WebGL2 on an `OffscreenCanvas` in a worker, `R16UI` textures, context loss and restore | n2, n3, n34 |
| P6 | the page: HTML, CSS (upright range input, `env(safe-area-inset-*)`, `@starting-style`), pointer events, `requestAnimationFrame`, `ResizeObserver` | n22–n25, n36 |
| P7 | `fetch` (with `keepalive`), `WebTransport` with `serverCertificateHashes`, `WebSocket` in a worker, `sendBeacon` | n12, n13, n27, n30 |
| P8 | the origin's private files (`getDirectory`, `createWritable`), `localStorage`, IndexedDB | n8, n9, n20 |
| P9 | page lifecycle: visibility, `pagehide`, `freeze`/`resume`; `online`/`offline`, `navigator.connection` | n16–n18 |
| P10 | `crypto.subtle.digest`, a secure context | n29, n33 |

## 2. The candidates

### 2.1 Known (the brief's list)

React Native (Hermes; with JavaScriptCore or V8), Expo (and its DOM components), NativeScript, Lynx, Valdi,
Capacitor, Cordova, Ionic, Tauri, Flutter, Compose Multiplatform, .NET MAUI (HybridWebView, Blazor Hybrid), Swift and
Kotlin with an engine alone (JavaScriptCore, Android's JavaScriptEngine, V8, QuickJS, Hermes), Node.js on phones
(nodejs-mobile), browser engines as libraries (GeckoView, Servo, Ladybird, CEF, WPE's Android view).

### 2.2 The wide search

Words searched (2026-12-26): "cross-platform mobile framework runs web code without WebView own rendering engine";
"W3C web runtime for Flutter"; "Tencent Hippy JavaScript engine iOS Android"; "Sciter iOS Android QuickJS";
"WebAssembly interpreter iOS App Store SIMD" (wasm3, WAMR, Wasmtime Pulley); "WebAssembly in React Native" (Polygen);
"V8 jitless WebAssembly interpreter" (DrumBrake).

* **Kept: WebF** (OpenWebF): "W3C standards-compliant web rendering engine based on Flutter, allowing web applications
  to run natively on Flutter"; "WebF is a custom high-performance runtime, not a system WebView wrapper" (W1, W2).
* **Kept as stand-ins for P3, not toolkits:** Polygen (wasm2c ahead of time, React Native), WAMR, wasm3, Wasmtime's
  Pulley (interpreters). Each is a part a class-2 toolkit adds; none runs a page.
* **Dropped, each by what was read:** Hippy (Tencent): React and Vue over native views, "X5 JS engine" on Android
  (search summary of its README, not fetched): the same class as React Native, nothing it runs that React Native
  does not. Sciter: its own HTML engine, but mobile builds were "a part of Sciter Quark, which was available only to
  customers" (the vendor's 2019 post, by search summary): no public phone build. V8's DrumBrake interpreter: still
  being upstreamed, "not all WebAssembly features work without JIT yet" (a browser's release note, by search
  summary): not a part one can ship today. Ladybird and CEF: no phone build ("Linux, macOS, and Windows" for CEF,
  `routes-wide-search.md` §2). The search found no other JavaScript framework with its own web engine on phones.

## 3. What each runs itself, Android and iPhone

**R** runs as it is; **L** through a named library (who keeps it); **W** must be rewritten (in what); **X** cannot;
**ND** not documented. "Web view" means the cell is the system web view's, whose answers are
`features-by-route.md` §3 and §7 (all of P1 to P10 met on Android WebView 120+ and WKWebView on iOS 26+, but for
WebKit's paint stall on runners). A cell's source is in brackets.

### 3.1 Own engine, no web view

| toolkit | P1 modules, timers | P2 workers, transfer | P3 WASM SIMD | P4 AV1 | P5 WebGL2 in a worker | P6 the page | P7 network | P8 files | P9 lifecycle |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **React Native**, Hermes, both | R once bundled: Hermes' ES modules "In Progress", Metro bundles them [S7] | W: no Web Worker in RN's docs (ND); worklet threads by library | X in Hermes (Wasm "a matter of us prioritizing it", 2020) [H1]; L Polygen, iOS, "use at your own risk", threads unsupported, SIMD ND [P1] | W native (no WebCodecs, ND) | L expo-gl: "resembles a WebGL2RenderingContext", methods unimplemented, worklets "experimental" [E2]; L react-native-wgpu, WebGPU by Dawn [G1] | W in RN components | R `fetch`, `WebSocket`, XHR [R1]; WebTransport ND → W native | W (expo-file-system, ND here) | W `AppState` (not read) |
| **Expo** (not its DOM components) | as React Native | as React Native | as React Native | as RN | as RN, expo-gl | as RN | as RN | as RN | as RN |
| **NativeScript**, V8 both (iOS `--jitless`) | R (V8) | W: workers "loosely based on the Web Workers API", messages JSON only, "no such concept as object transferring" [N1] | Android ND; iPhone X: jitless V8 "WebAssembly is currently unsupported" [S3] | W native | ND | W in its own views | ND here | ND | ND |
| **Lynx** (ByteDance) | R: PrimJS main thread; background thread PrimJS on Android, "JavaScriptCore by default" on iOS [Y1] | ND | Android only, background thread, Lynx 3.8, "complete WebAssembly JavaScript API is not available yet"; iOS "Unknown" [Y2] | W | ND | W in its elements and CSS | `fetch` "depends on host-provided HTTP services" (index) | ND | ND |
| **Valdi** (Snap) | R: TypeScript compiled; engine ND [V1] | L its "Worker threads" [V1]; transfer ND | ND | W | W: a native view in `<custom-view>` (§7 of `routes-wide-search.md`) | W in TSX, "no web views, no JavaScript bridges" [V1] | ND | ND | ND |
| **an engine alone**, Swift or Kotlin | R for the planner over host globals (`engine-without-web-view.md` §3) | W: host threads; QuickJS has a `Worker` [S5] | JSC on iOS X [J1]; Android's JavaScriptEngine `WebAssembly.compile` where `JS_FEATURE_WASM_COMPILATION` [A1], in "an isolated process" [A1]; V8 jitless X on iOS [S3] | W | W native | W native | W host | W host | W host |
| **Node.js on phones** (nodejs-mobile) | R (Node's modules) | `worker_threads` (Node's, not read here) | iPhone X: V8 jitless [S3], FAQ silent [M1]; Android ND | W | X: "the UI (in this case a WebView)" (*WA* O123) | X: a web view for the UI | R `fetch`, `WebSocket` (Node's, not read here) | Node's `fs` | W |
| **WebF** (Flutter) | R in QuickJS [W2] | ND | ND | ND (no WebCodecs, no WASM documented) | ND: "Canvas 2D" listed, WebGL not [W2] | R: HTML, CSS, DOM [W1, W2]; which CSS of P6, ND | R `fetch`, XHR, "WebSockets" [W2]; WebTransport ND | `localStorage`, `sessionStorage` [W2]; OPFS ND | ND |
| **Flutter**, **Compose**, **.NET MAUI** natively | X: no JavaScript engine of their own on phones (ND) | X | X (our decoders as native libraries: route C) | W | W (their own drawing) | W | W | W | W |

### 3.2 A browser engine the app bundles (Android only)

| engine | runs the page | what it lacks of P1–P10 | source |
| --- | --- | --- | --- |
| GeckoView | R, Gecko as a library, one runtime per process | P7: WebTransport to a self-signed hash refused (bug reopened) | `routes-wide-search.md` §2 |
| WPE's Android view | R, WPE WebKit "in a reusable Android library" | not read per need | there |
| Servo | R, not stable: "Work is still ongoing to make Servo consumable as a webview library" [B1] | P7: WebTransport not implemented | [B1], `routes-wide-search.md` §2 |
| on the iPhone | X: other engines are "for dedicated browser apps" in the EU | — | O107 of `ways-into-an-app.md` |

### 3.3 Packs it: a system web view does the work

| toolkit | the web view | what our code reaches | the link it adds |
| --- | --- | --- | --- |
| Capacitor, Ionic (on Capacitor), Cordova | Android `WebView`, `WKWebView` | all the web view gives | plugins, JSON (`channels-cross-platform.md`) |
| Tauri (mobile) | the same | the same | its commands (`channels-cross-platform.md`) |
| Expo DOM components | "re-exports a wrapped `react-native-webview`" [E1] | the same; "standard JavaScript, which is slower to parse and start up than optimized Hermes bytecode" [E1] | "only through an asynchronous JSON transport system" [E1] |
| .NET MAUI HybridWebView, Blazor Hybrid | "hosting arbitrary HTML/JS/CSS content in a web view" [D1] | the same | messages between JavaScript and C# [D1] |
| Flutter, Compose, React Native, NativeScript with a web view | the system's, by a plugin | the same | the plugin's |
| Node.js on phones | the system's, for the UI | the same | "a communication mechanism to send/receive data from Node.js" (*WA* O123) |

## 4. The classes

* **Runs our browser code itself:** on Android only, GeckoView and WPE's view (Servo once stable). The page whole, on
  an engine the app chooses and updates; nothing of P1–P10 changed but what that engine lacks. On the iPhone: none.
* **Runs part of it:** React Native, Expo, NativeScript, Lynx, Valdi, an engine alone, Node.js on phones, WebF.
  * The first seven run the planner (P1) and the network's `fetch` and WebSocket where documented; P2 to P6, P8 and
    P9 are replaced by native code, screens included. **What is left of our page: the planner, about a fifth of
    `client/`'s code** (1 325 of 6 022 code lines with its host globals, `engine-without-web-view.md` §3, *derived*). This is **route C** with
    the planner kept, not route A.
  * WebF runs P1, P6 in part, P7 without WebTransport, P8 in part; P2 to P5 are not documented. **What is left: our
    screens and our network glue, if its CSS and pointer events are enough**; our decoders and painter native under
    it, which is **route B** with Flutter and WebF in place of the web view (*derived*).
* **Packs it only:** Capacitor, Cordova, Ionic, Tauri, Expo's DOM components, MAUI's HybridWebView and Blazor Hybrid,
  and every framework's web-view plugin. They are route A or 0; which one is a choice of link, already studied
  (`channels-cross-platform.md`, `link-total-cost.md`).

## 5. What each class gives over a plain web view, and what it gives up

| class | gives (*derived*) | gives up (*derived*) |
| --- | --- | --- |
| runs it itself (Android) | the engine chosen and pinned by us, the same on every Android version; our page whole | a second engine in the app (size not read); nothing on the iPhone; GeckoView's WebTransport refusal |
| runs part of it | one engine fewer than A with its native part; a frame's bytes from our core to the screen with no link (an `ArrayBuffer` over native memory, `engine-without-web-view.md` §1); its own drawing | the page unchanged: decoders, painter and screens again; WebAssembly compiled at run time on the iPhone (interpreted or compiled before shipping, §The answer); WebKit's compiled JavaScript (every own engine on iOS is an interpreter, S3, S16) |
| packs it only | the page whole, as the probe ran it | nothing over a plain web view but the toolkit's plugins; the link's cost when native code is added |

## 6. The recommendation

In order, each with what would refute it:

1. **WebF: a deep study and a trial** (appended: WEBF-RUNS-THE-PAGE and its review; WEBF-RUNS-THE-PAGE-TRIAL and its
   review; each needs this row's review). The one candidate that runs DOM and CSS itself on both phones. The study
   reads its source for P2 to P6 and P9 (Workers, WebGL, WebAssembly, `writing-mode`, `env()`, pointer capture) and
   how native bytes reach its script. *Refuted* if its source shows no Worker and no way for a Flutter texture under
   its DOM: then it keeps only screens, at a second engine's cost, and falls below route B in the web view.
2. **React Native: the study and trial already queued** (REACT-NATIVE-RUNS-THE-PAGE and its trial), not appended
   here. This page predicts their answer: the planner runs, nothing else of the page (*derived*). *Refuted* if the
   trial runs a module of P2 to P6 unchanged.
3. **Settled by reading, no study:** NativeScript, Lynx, Valdi, Node.js on phones and the engines alone fall in React
   Native's class with fewer of its libraries (§3.1), so React Native's trial answers for them; GeckoView and WPE are
   Android only and already read (`routes-wide-search.md` §2); the packers are route A or 0. *Refuted* for any of them
   by a documented Worker with transfer and WebGL2 off the main thread, which none of their pages shows.

## Fixtures and limits

Reading only, 2026-12-26, from official pages and source repositories through a fetcher that summarises; quotes are as
it returned them, and four drops of §2.2 rest on search summaries, named so. GitHub's pages for Polygen, Valdi and
react-native-wgpu showed no release list; versions are not given. Nothing ran on a phone, emulator or simulator; no
cell is a time. "ND" is the toolkit's own pages read here, not its source: a library may exist that this page did not
read. Our code read at `2c2fc1849`.

## Sources (fetched 2026-12-26 UTC)

S3, S5, S7, S16 are `engine-without-web-view.md`'s; O107 and O123 are `ways-into-an-app.md`'s.

* A1 `developer.android.com/reference/androidx/javascriptengine/JavaScriptSandbox`: "JavaScriptSandbox represents a
  connection to an isolated process."; `JS_FEATURE_WASM_COMPILATION`: "When this feature is present, the JS API
  WebAssembly.compile(ArrayBuffer) can be used."
* B1 `book.servo.org`: platforms "64-bit Linux", "64-bit macOS", "64-bit Windows", "Android", "OpenHarmony"; "Work is
  still ongoing to make Servo consumable as a webview library."
* D1 `learn.microsoft.com/en-us/dotnet/maui/user-interface/controls/hybridwebview` (updated 2026-07-16): "enables
  hosting arbitrary HTML/JS/CSS content in a web view, and enables communication between the code in the web view
  (JavaScript) and the code that hosts the web view (C#/.NET)".
* E1 `docs.expo.dev/guides/dom-components/`: "DOM components use `@expo/dom-webview` by default"; "It re-exports a
  wrapped `react-native-webview` behind the scenes."; "DOM components only support standard JavaScript, which is
  slower to parse and start up than optimized Hermes bytecode."; "Data can be sent between DOM components and native
  components only through an asynchronous JSON transport system."
* E2 `docs.expo.dev/versions/latest/sdk/gl-view/`: "It resembles a WebGL2RenderingContext in the WebGL 2 spec."; "The
  following WebGL2RenderingContext methods are currently unimplemented:" (among them `fenceSync`, `clientWaitSync`);
  `enableExperimentalWorkletSupport`; in a worklet "APIs like `setTimeout` are not supported."
* G1 `github.com/wcandillon/react-native-webgpu`: "React Native WebGPU powered by Dawn."
* H1 `github.com/facebook/hermes/issues/395` (closed; 2020-10-23, a maintainer): "I agree that Wasm support in Hermes
  will be useful - it is just a matter of us prioritizing it and getting the work done."
* J1 `bugs.webkit.org/show_bug.cgi?id=265151` (RESOLVED WONTFIX, 2023-11-23), WebKit's developer, 2023-11-21:
  "Currently, JSC's Wasm implementation still requires JIT support in order to work."; "On iOS, JSC API clients never
  had JIT support."
* M1 `github.com/nodejs-mobile/nodejs-mobile` `doc_mobile/FAQ.md`: "Node native modules, which contain native code,
  are able to run on nodejs-mobile, as long as they can be cross-compiled for the target platform / CPU."; no word on
  JIT or WebAssembly.
* N1 `docs.nativescript.org/guide/multithreading`: "The Workers API in NativeScript is loosely based on the Web Workers
  API."; "Only JSON-serializable objects can be sent with the `postMessage()` API."; "Currently, in NativeScript there
  is no such concept as object transferring."
* P1 `github.com/callstackincubator/polygen`: "Polygen allows you to run WebAssembly Modules in your React Native apps,
  with near native speed."; "It uses the wonderful wasm2c tool to generate C code from every WebAssembly module.";
  "This solution can be used in iOS applications and other Apple devices, where JIT compilation is not allowed";
  "Only new RN Architecture is supported."; Threads unsupported in its table; "This library is still under active
  development. Feel free to hack around, but use at your own risk."
* R1 `reactnative.dev/docs/network`: "React Native provides the Fetch API for your networking needs."; "React Native
  also supports WebSockets".
* V1 `github.com/Snapchat/Valdi` README: "compiles directly to native views on iOS, Android, and macOS—no web views, no
  JavaScript bridges"; "Worker threads" for multi-threaded JavaScript; the engine not named.
* W1 `openwebf.com`: "WebF is a custom high-performance runtime, not a system WebView wrapper."; "Run your web apps on
  iOS, Android, and desktop with a single codebase."
* W2 `pub.dev/packages/webf` 0.24.27: "W3C standards-compliant web rendering engine based on Flutter, allowing web
  applications to run natively on Flutter."; "QuickJS JavaScript Runtime"; lists `fetch`, `XMLHttpRequest`,
  "WebSockets", `localStorage`, `sessionStorage`, "Canvas 2D", SVG, timers; Workers, WebGL, WebAssembly not listed;
  GPL-3.0 with an enterprise exception, or a commercial licence.
* Y1 `lynxjs.org/guide/scripting-runtime/index.md`: "The main thread uses PrimJS, maintained by the Lynx team, as its
  runtime."; background thread on iOS: "we use JavaScriptCore by default".
* Y2 `lynxjs.org/guide/scripting-runtime/webassembly.md`: "This capability is currently available on Android in Lynx
  3.8"; "It is currently available on the background thread only and is not supported on the main thread."; "The
  complete WebAssembly JavaScript API is not available yet"; iOS "Unknown".

## For the owner, in plain words

You asked whether React Native, or anything like it, could run our whole page by itself, with no browser inside the
app. Read from each toolkit's own pages: none can on an iPhone, because Apple lets only its own WebKit run a web page
in an ordinary app. The frameworks that bring their own JavaScript (React Native, NativeScript, Lynx, Valdi) can run
our planner, the part that decides what to fetch next, but not our decoders, our painter or our screens: those have to
be written again natively, and that is the "no web page" route we already have, not a new one. The rest (Capacitor,
Tauri, Ionic, Expo's web parts, .NET's hybrid view) just put our page in the phone's own browser view, which is the
route we already run. One new find, WebF, draws HTML and CSS itself on top of Flutter; it could show our screens
without a browser, though not our decoders or painter as they are, so one study and one trial are queued for it.
Nothing here was run: these are the toolkits' own words.
