# How a phone app is stacked, and where our viewer sits in each route

*Written 2026-12-26 for a developer who knows the web and has never built a phone app. **Read, not run**: nothing was
built or measured for this page, and it argues for no route. Labels: **source** (an official page, quoted, §Sources),
**read** (this repository's code or a reviewed page of it, at the commit named), **derived** (from those),
**theory** (reasoned, not checked). Each word in **bold** is explained where it first appears; the ones the project uses
are also in [`../glossary.md`](../glossary.md).*

**The question.** After reading this page, can you say for each route what runs where, and why it costs what it costs?
The routes themselves are compared elsewhere ([`README.md`](README.md); the pieces each one builds, replaces and keeps in
step: [pieces-of-work.md][pow]). This page is the ground under them. §10 ends with ten questions and their answers.

## 1. What an app is

```
 ┌──────────────────────────── the app's process (one sandbox, one memory) ───────────────────────────┐
 │  main thread (the UI thread)          other threads                                                 │
 │  · takes every touch                  · network, decoding, files: whatever the app starts          │
 │  · the only one that changes views    · cannot touch a view; they post work to the main thread     │
 │  · one frame of the screen at a time                                                                │
 └─────────────────────────────────────────────────────────────────────────────────────────────────────┘
        ▲ the system starts it, may stop giving it time when it leaves the screen, and may kill it to reclaim memory
```

A **process** is a running program with its own memory; another process cannot read that memory. A **thread** is one
line of work inside a process; a process's threads share its memory and run at the same time. Every app has a **main
thread** (Android and iOS also call it the **UI thread**): it receives the finger and is the only thread allowed to change
what is on the screen. UIKit: "Manipulations to your app’s user interface must occur on the main thread" (*source*, A3).
Work that takes long (the network, decoding) runs on **other threads** so the main thread stays free; a busy main thread
is a screen that stops answering.

**The system owns the process's life**, not the app. Android: "an application process's lifetime *isn't* directly
controlled by the application itself", and a cached process may be killed "at any time to reclaim memory" (*source*,
G1). iOS: when the app leaves the screen, "UIKit moves the associated scene to the background state and eventually to
the suspended state", and "a background app must do as little work as possible, and preferably nothing" (*source*, A4).
So every route below must say what happens to its pieces when the app is sent home, brought back, or killed.

## 2. What a toolkit is: who draws the button

A **toolkit** is what an app's screens are built with: its language, its controls (buttons, sliders, lists) and the
code that draws them. The question that separates toolkits is **who draws the button**.

```
 Swift and UIKit / SwiftUI     Kotlin and Android Views      Compose (Kotlin)              Flutter (Dart)
 ┌────────────────────┐        ┌────────────────────┐        ┌────────────────────┐        ┌────────────────────┐
 │ your Swift         │        │ your Kotlin        │        │ your Kotlin        │        │ your Dart, compiled│
 │ the system's button│        │ the system's button│        │ Compose's own      │        │ to machine code    │
 │ drawn by iOS       │        │ drawn by Android   │        │ button, drawn by   │        │ Flutter's button,  │
 └────────────────────┘        └────────────────────┘        │ Compose's UI layer │        │ drawn by Impeller  │
                                                             └────────────────────┘        └────────────────────┘
 React Native (JavaScript)                                   .NET MAUI (C#)
 ┌───────────────────────────────────────────────┐           ┌───────────────────────────────────────────────┐
 │ your JavaScript in Hermes, on its own thread   │           │ your C#, in .NET's runtime                     │
 │ describes the screen; React Native makes the   │           │ MAUI's controls over "the native platform      │
 │ system's views to match: iOS or Android draws  │           │ APIs": the system's views draw (theory below)  │
 └───────────────────────────────────────────────┘           └───────────────────────────────────────────────┘
```

* **Swift on iOS, Kotlin on Android, with the system's own controls.** The system draws the button; the app's code says
  which one and where. This is "native" in the plain sense. Each system is written once, in its own language.
* **Compose**: "the modern toolkit for building Android UI" (*source*, G5). Its own UI layer implements "input handlers,
  custom layouts, and drawing", and its `Button` "is assembled from 4 components" of Compose's own (*source*, G6): Compose
  draws its controls itself, in Kotlin, on Android only (*derived*).
* **Flutter**: "Flutter has its own implementations of each UI control, rather than deferring to those provided by the
  system"; its interfaces "are built, laid out, composited, and painted by Flutter itself", "which uses Impeller for
  rendering"; "For release, Flutter apps are compiled directly to machine code" (*source*, F1). One Dart program draws the
  same button on both systems.
* **React Native**: the screens in JavaScript with React; "At runtime, React Native creates the corresponding Android and
  iOS views for those components" (*source*, R1). The system draws; the JavaScript runs in **Hermes**, a JavaScript engine
  "used by default", on a "**JavaScript thread**" apart from the UI thread (*source*, quoted in [shell-react-native.md][srn] §1).
* **.NET MAUI**: "a cross-platform framework for creating native mobile and desktop apps with C# and XAML"; "This layer
  then directly consumes the native platform APIs" (*source*, M1). That its controls become the system's views is
  *theory* here (the page names "handlers" to customise them, not read further).

A **JavaScript engine** is the part of a browser that runs JavaScript (V8, JavaScriptCore, Hermes, QuickJS). A toolkit
that brings one runs JavaScript, but **an engine is not a browser**: it has no page, no DOM, no WebGL, no Web Workers,
no WebTransport unless someone adds them (§4).

## 3. What a web view is

```
 ┌──────────── the app's process ────────────┐        ┌──────── the web view's own process (the renderer) ────────┐
 │ main thread: the app's screens,            │        │ the page: HTML, CSS, its JavaScript engine, its workers,  │
 │ and a "web view" slot among them           │◄──────►│ its WebAssembly, WebGL, WebTransport                       │
 │ the app's code: Kotlin or Swift, our Rust  │ the    │ the engine's GPU and network work (more processes)         │
 └────────────────────────────────────────────┘ system └────────────────────────────────────────────────────────────┘
                                                  's
                                                 doors only (below)
```

A **web view** is a browser engine the app shows as one of its views. Android: "The `WebView` class is an extension of
Android's `View` class that lets you display web pages as a part of your activity layout. It doesn't include the
features of a fully developed web browser, such as navigation controls or an address bar" (*source*, G2). iOS: "A
WKWebView object is a platform-native view that you use to incorporate web content seamlessly into your app’s UI"
(*source*, A1). On Android the engine is Chromium's (G2, below); on the iPhone, WebKit's (§4).

**It runs in a process of its own.** Android: "`WebView` runs on a Chromium-based engine with separate processes and
native code, its baseline memory usage is higher than standard Android views" (*source*, G2). WebKit runs a page in its
**web content process** (*read*, [which-toolkits-run-our-page.md][wt] §The answer, of BrowserEngineKit). This page calls
that process **the renderer**. So the app's code and the page's code never share memory: the page's frames, its decoded
pixels and its WebGL textures are in the renderer, out of the app's reach.

**What the app can reach inside**, only by doors the system opens: load a page and serve its files (Android
`shouldInterceptRequest`, iOS `WKURLSchemeHandler`: the **app's scheme**, an address such as `app://viewer/` that the app
itself answers); run a script in the page; exchange messages (Android `addJavascriptInterface` and web messages; iOS
script message handlers and `callAsyncJavaScript`); set a proxy for its network. Android's own page: "Call all `WebView`
constructors and most `WebView` instance methods ... on the app's UI thread" (*source*, G2). What the app **cannot**
reach: the page's memory, its workers, its WebGL canvas, the socket under its WebTransport. Each door and what it carries
is in [`README.md`](README.md) §A, the links table.

## 4. Three ways a toolkit can hold our page

Our page asks a browser for ten groups of things: JavaScript modules, Web Workers with transferred buffers,
WebAssembly with SIMD (our three decoders), WebCodecs, WebGL2 on an `OffscreenCanvas` in a worker, the page and its CSS,
`fetch` and WebTransport, the origin's private files, the page's lifecycle, and `crypto.subtle` (*read*, [wt] §1, P1 to
P10). Every toolkit falls in one of three classes by how much of that it runs itself ([wt], with its review's
review's findings, 2026-12-26, on the work ledger: "the review of [wt]" below).

```
 (a) runs our browser code itself           (b) runs part of it                        (c) packs it only
 ┌──────── app process ─────────┐           ┌──────── app process ──────────┐          ┌── app process ──┐  ┌── renderer ──┐
 │ the toolkit's own web engine │           │ a JavaScript engine: our       │          │ the toolkit's   │  │ the system's │
 │ the whole page, unchanged    │           │ modules that touch no page API │          │ screens, if any │◄►│ web view: the│
 │ (Android only)               │           │ native code: network, decode,  │          │ + its link      │  │ whole page   │
 └──────────────────────────────┘           │ paint, screens                 │          └─────────────────┘  └──────────────┘
                                            └────────────────────────────────┘
```

* **(a) Runs it itself.** A browser engine carried inside the app as a library. **On the iPhone none**: another engine is
  "for dedicated browser apps and apps providing in-app browsing experiences in the EU" (*source*, quoted in [wt] §The
  answer). On Android: GeckoView, WPE's Android view, Servo (not stable) ([wt] §3.2), and Chromium as a library
  (Cefrium; its Chromium version and WebTransport on it not read: the review of [wt], B1).
* **(b) Runs part of it.** React Native, NativeScript, Lynx, Valdi, and a script engine alone bring JavaScript but not the
  browser around it. What runs is the part of `client/` that touches no page API: the planner (`client/view/controller.js`,
  its store and clock) and the report's counting, with what they import from the page (the planner's frame check reaches
  `crypto.subtle`) stood in for (the review of [wt], B2; no line count is a measure of it). Everything else (network, decoders, paint, screens) is native code: that is
  route C below with the planner kept (*derived*, [wt]). WebAssembly in such an engine on an iPhone is never compiled at
  run time; Apple gives that right only to a browser's web content process (*source*, quoted in [wt]); so it runs
  **interpreted** or **compiled before shipping**. Hermes runs WebAssembly as an "early preview", without SIMD, where our
  decoders are built with SIMD (the review of [wt], M1). Android's `JavaScriptEngine` is not a free engine: it is the installed
  WebView's, in a process of its own (*source*, quoted in the review of [wt], M2), so it is a link like a web view's.
* **(c) Packs it only.** Capacitor, Cordova, Ionic, Tauri, Expo's DOM components, MAUI's HybridWebView and Blazor Hybrid,
  and Flutter, Compose or React Native with a web view plugin: each shows our page in the system's web view, and our
  code reaches exactly what that web view gives ([wt] §3.3). They differ only in the link they add and in what screens
  they offer beside the page. Node.js on phones is a packer too, with a Node side beside the web view (the review of [wt], M2).

## 5. How two languages call each other

Our network, decoders and painter can be Rust (`client/native`) and our C++ (the decoders). A toolkit's language calls
them through a **binding**: generated or written code that turns a call in one language into a call in another, inside
**one process**, on the caller's thread unless it hands the work off.

```
 Kotlin ──JNI──┐                      Swift ──(imports C)──┐
 Dart ──dart:ffi──┤                    C# ──P/Invoke──────┤──►  a C interface: plain functions, numbers, pointers  ──►  our Rust
 JavaScript (Hermes) ──JSI / a Turbo Native Module (C++)──┘        UniFFI writes the Kotlin and Swift side for us
```

* **The C interface** is the one every language speaks: functions that take numbers and pointers. Our Rust offers one;
  each binding below is a way to call it.
* **JNI** (Kotlin, Java): "a way for the bytecode that Android compiles from managed code ... to interact with native code
  (written in C/C++)", "while cumbersome at times is reasonably efficient". The cost that matters: "Marshalling across the
  JNI layer has non-trivial costs"; a Java `byte[]` may be handed over in place or copied ("allocate some memory and make a
  copy"); a direct byte buffer "can always be accessed directly from native code" (*source*, G3).
* **Swift**: "Swift imports any function declared in a C header as a Swift global function" (*source*, A2): no layer in
  between.
* **`dart:ffi`** (Flutter): "To use C code in your Dart program, use the dart:ffi library", which can also "read, write,
  allocate, and deallocate native memory" (*source*, D1).
* **JSI** (React Native): "A lightweight API to embed a JavaScript engine in a C++ application"; a Turbo Native Module is
  native code offered to JavaScript as an object (*source*, quoted in [srn] §1). Our Rust sits under a C++ module by its C
  interface (*theory*, [srn]).
* **P/Invoke** (C#): "a technology that allows you to access structs, callbacks, and functions in unmanaged libraries from
  your managed code" (*source*, M2).
* **UniFFI**: "a tool that automatically generates foreign-language bindings targeting Rust libraries", with "full support
  for Kotlin, Swift and Python" (*source*, U1). Our Compose trial's core uses it: "UniFFI calls that carry indices only;
  the painter draws into the platform's own view" (*read*, `lab/compose-app/core/src/lib.rs`).

**Who holds the bytes.** In one process a pointer can be passed and nothing copied, if both sides agree who frees it.
Our routes keep frames on one side and send **indices** ("show slice 12") across a binding, never pixels (*read*, the
trials above). A binding call is cheap next to a frame; it matters when it is on the main thread and the other side
blocks.

## 6. How two processes pass a frame

Between the app's process and the renderer there is no shared pointer: bytes are **copied** by the system from one
memory to the other, or put in memory both map.

```
 app process                                    renderer
 our Rust ─ a socket (loopback WebSocket) ────► the page's WebSocket       copies: Android 4–6, iOS 4–5 (derived)
 our Rust ─ the app's scheme, streamed ───────► the page's fetch           Android off the UI thread; iOS through the app's main thread (theory)
 our Rust ─ a message port ───────────────────► the page's onmessage       Android binary from WebView 116; iOS not binary to 26
 our Rust ─ shared memory ════════════════════► the page reads in place    Android, an alpha library only; iOS none found
```

A **copy** is the processor moving every byte once more. What crosses in route A is the coded frame as the server sent
it; a copy matters when it happens on a busy thread, several times a frame, many frames a second (*theory*). A **socket** is the
system's pipe between two programs; **loopback** is a socket that never leaves the device (`127.0.0.1`). The copies
counted from socket to page: Android 4 to 6, iOS 4 to 5 (*derived*, [`evidence/routes-compared.md`](evidence/routes-compared.md)
§1); a message port one more at or below 64 KiB, shared memory two fewer
([`evidence/link-share-or-pass.md`](evidence/link-share-or-pass.md)). On the iPhone, "every link tried waits on the
page's main thread" ([`README.md`](README.md) §A, from its §Results). Every door, both systems:
[`README.md`](README.md) §A, the links table.

**Restart, sleep, kill across processes.** The renderer can die alone while the app lives; the app must then reload
the page and the page must find its state again. Neither of our shells handles it today, and neither system's callback
for it is read (*theory*, [pow] §A).

## 7. The routes, each drawn the same way

Each drawing follows **one frame** (⇢) from the server to the glass and **one finger** (☞) from the glass to the network.
"Our page" is the release's viewer: `viewer.js` and its controls on the page's main thread; a **view worker** (the
planner, the frame store, the WebGL2 painter); a **downloader worker** (the session to the server, the cache); the
decoders in workers of their own ([pow] §0). A **shell** is the app's own code around a web view: it starts things and
passes the system's news. A **relay** is our Rust holding the QUIC connection in the app and forwarding frames to the
page ([`../glossary.md`](../glossary.md), local link).

### 0. The page alone (in the browser, or in a plain shell's web view)

```
 renderer (or the browser)                                                                    server
 ☞ touch → viewer.js (main) → view worker: planner → want → downloader ── WebTransport/QUIC ─►
 ⇢ glass ◄ WebGL2 paint (view worker) ◄ store ◄ decoder worker (WASM) ◄ downloader ◄──────────
```

Everything is one program in one language, inside the engine; workers pass buffers by **transfer** (handed over, not
copied) (*read*, [pow] §0). The app, if any, only loads the page. **Costs**: what the browser costs, nothing more; it
gives nothing a native part could (the system's network news, a QUIC connection that outlives the page). On the iPhone
its WebTransport needs iOS 26.4 or later (*source*, MDN, [`README.md`](README.md) §0).

### A, in a plain shell: the page whole, our Rust holds the connection

```
 renderer                                                 app process (Kotlin or Swift shell + our Rust relay)      server
 ☞ touch → viewer.js → view worker → downloader ──link──► relay ──────────────────── raw QUIC ──────────────────────►
 ⇢ glass ◄ WebGL2 ◄ store ◄ decoder ◄ downloader ◄──link── relay ◄───────────────────────────────────────────────────
                                                          shell: starts the relay, serves the page, hears the network change
```

The page is kept, every byte; its downloader speaks the WebSocket it already has, over the loopback, to the relay
(*read*, [pow] §A). **Every frame crosses the link** between the two processes: the copies of §6, and on the iPhone the
main thread. The finger never leaves the renderer until the downloader asks. **Costs**: two processes' memory (the
renderer's and ours), the copies, two thin shells in two languages, and the wire written in three places (server, the
page's TypeScript, the relay's Rust). **Gives**: the network part native; a change to the viewer is still made once, in
the page ([pow] §The standing cost).

### A, in React Native

```
 renderer (react-native-webview)                          app process                                              server
 ☞ touch → viewer.js → view worker → downloader ──link──► our relay (a native module) ───── raw QUIC ────────────────►
 ⇢ glass ◄ WebGL2 ◄ store ◄ decoder ◄ downloader ◄──link── relay
                                                          Hermes (JavaScript thread): React Native's screens beside the page;
                                                          on no step of the frame's way
```

The same as A: the link runs between the web view and our code, past React Native; no frame passes through Hermes
(*theory*, [srn] §2, agreed by its review). **Costs**: A's, plus a second JavaScript engine, a larger app and React
Native's releases to follow. **Gives**: screens beside the page (sign-in, lists, settings) written once in JavaScript. On
iOS the community web view offers no scheme handler (*read*, [srn]); the proxy door is set on the default data store
before the page loads, with the library unchanged (*theory*, the review of [srn], B1).

### B: the page keeps its controls; our Rust fetches, decodes and paints under it

```
 renderer (transparent over the picture)                  app process                                              server
 ☞ touch → viewer.js → messenger ── JSON: show, display ─► carrier (Kotlin/Swift) → our Rust: plan, session ─ QUIC ─►
                       ◄── JSON: shown, progress, failed ─                          ⇢ decode → wgpu paint → native surface
 ⇢ glass: the native surface under the page; the page's label and slider on top                         under the page
```

Only the page's controls are kept; `view.js` becomes a **messenger** that sends each gesture as a small JSON message
(*read*, [pow] §B). Frames live once, in the app's process: **no frame byte crosses** (*measured*, behaviour, [pow] §B).
The finger crosses (a message a step; on Android the answers are polled every 100 ms), so under a fast finger the page's
label can lead the picture (*derived*, [pow] §B). **Costs**: everything under the controls exists twice while the
browser's viewer ships (two planners, two decoders' glue, two painters kept equal, two sets of reconnect rules), plus the
message contract; the trial had to learn five reconnect rules the browser already had ([pow] §Errors). **Gives**: no
frame copies, the memory signal where the frames are.

### C: a full rewrite over our Rust (no page)

```
 app process (one)                                                                                          server
 ☞ touch → screens (Kotlin and Swift | Compose | React Native | Flutter | a Rust toolkit) ─binding: show(i)─► our Rust ─ QUIC ─►
 ⇢ glass ◄ the painter draws into the platform's view ◄ decode ◄ store ◄ our Rust ◄─────────────────────────────────────
```

No web view, no renderer, no link: one process, calls across a binding that carry indices (*read*, [pow] §C). **Costs**:
B's doubling, and every screen written again, once per toolkit or twice in Kotlin and Swift. In React Native the
browser's planner can run as JavaScript, so the plan is kept, not doubled (*read*, [pow] §C). **Gives**: one process,
the app's own life (no renderer to lose), every native door.

### D: a complete rewrite (theory only)

```
 app process: Swift (Network.framework QUIC, Metal) on the iPhone · Kotlin (a QUIC library, Vulkan or GL) on Android ── QUIC ─► server
 ☞ touch → the system's controls → the platform's code → ...          ⇢ glass ◄ the platform's painter ◄ decoder ◄ network
```

Every piece written twice, in each system's languages, our Rust gone (*theory*, [pow] §D). **Costs**: the most code
kept in step: the wire, the exactness check and the plan in two more languages. **Gives**: what only a part built on the
platform's own network can, such as iOS's handover ([pow] §D).

## 8. Why each costs what it costs, in one table

| route | processes holding our code | frames cross a process boundary | the finger crosses | a change to the viewer, in how many places ([pow]) |
| --- | --- | --- | --- | --- |
| 0 | the renderer | no | no | one (the page) |
| A (plain shell or React Native) | the renderer and the app | **yes**, every frame, by a link | no | one (the page); the wire three |
| B | the renderer (controls) and the app (the rest) | no | **yes**, a message a gesture | two languages at least, plus the messages |
| C | the app | no | a binding call, in process | B's, plus the screens |
| D | the app | no | in process | twice everything, plus the browser's |

(*derived* from §6, §7 and [pow] §The standing cost.)

## 9. Words, in one place

| word | what it is here |
| --- | --- |
| process, thread, main (UI) thread | §1 |
| toolkit | §2 |
| JavaScript engine | §2 |
| web view, renderer | §3 |
| app's scheme | §3 |
| binding, C interface, JNI, `dart:ffi`, JSI, P/Invoke, UniFFI | §5 |
| copy, socket, loopback, shared memory | §6 |
| transfer (between workers) | §7, route 0 |
| shell, relay, messenger | §7 |

## 10. Ten questions a reader can now answer

1. **Why can our page not just call our Rust?** It runs in the renderer, a process of its own; the app's code is in
   another. Only the system's doors join them (§3).
2. **In A, why do frames cost copies, and why is the iPhone worse?** Each frame crosses from the app's process to the
   renderer by a link: 4 to 6 copies on Android, 4 to 5 on iOS over the loopback, and every link tried on iOS waits on
   the page's main thread (§6).
3. **Does React Native make A faster or slower?** Neither on the frame's way: the link runs past it. It adds an engine
   and a larger app, and gives screens in JavaScript beside the page (§7).
4. **In B, what crosses instead of frames?** The finger: a small JSON message a gesture, and `shown` back; the page's
   label can lead the picture by that hop (§7).
5. **Why is B a second viewer?** Everything under the controls (plan, store, decoders' glue, paint, reconnect rules) is
   written again in Rust and must stay equal to the browser's while the browser ships (§7, [pow]).
6. **Can any toolkit run our whole page without a web view on the iPhone?** No: only WebKit's engine runs a page there
   outside browser apps (§4).
7. **What does React Native's Hermes run of ours?** The planner and the report's counting, not the page: no workers,
   WebGL, WebCodecs or WebTransport; WebAssembly only as an interpreted preview without SIMD (§4).
8. **What is a binding, and does it copy?** Code that turns a call in one language into a call in another in one
   process; it can pass a pointer without a copy. Our routes pass indices, not pixels (§5).
9. **Who decides when our app dies?** The system: it may suspend it off screen and kill it to reclaim memory; the web
   view's renderer can die alone (§1, §6).
10. **Which route changes the viewer in one place?** 0 and A: the page is kept whole. B, C and D change every piece
    under the controls in two languages at least (§8).

## Sources

Opened 2026-12-26 UTC; quotes as the pages gave them through a fetcher that converts them to text.

* **A1** Apple, WKWebView: <https://developer.apple.com/documentation/webkit/wkwebview>
* **A2** Apple, Using imported C functions in Swift: <https://developer.apple.com/documentation/swift/using-imported-c-functions-in-swift>
* **A3** Apple, UIView, Threading considerations: <https://developer.apple.com/documentation/uikit/uiview>
* **A4** Apple, Managing your app's life cycle: <https://developer.apple.com/documentation/uikit/managing-your-app-s-life-cycle>
* **G1** Android, Processes and app lifecycle: <https://developer.android.com/guide/components/activities/process-lifecycle>
* **G2** Android, Build web apps in WebView: <https://developer.android.com/develop/ui/views/layout/webapps/webview>
* **G3** Android, JNI tips: <https://developer.android.com/training/articles/perf-jni>
* **G5** Android, Jetpack Compose documentation: <https://developer.android.com/develop/ui/compose/documentation>
* **G6** Android, Compose architectural layering: <https://developer.android.com/develop/ui/compose/layering>
* **F1** Flutter, architectural overview: <https://docs.flutter.dev/resources/architectural-overview>
* **D1** Dart, C interop using dart:ffi: <https://dart.dev/interop/c-interop>
* **R1** React Native, Core components and native components: <https://reactnative.dev/docs/intro-react-native-components>
* **M1** Microsoft, What is .NET MAUI?: <https://learn.microsoft.com/en-us/dotnet/maui/what-is-maui>
* **M2** Microsoft, Platform Invoke (P/Invoke): <https://learn.microsoft.com/en-us/dotnet/standard/native-interop/pinvoke>
* **U1** UniFFI: <https://mozilla.github.io/uniffi-rs/latest/>

This repository's pages, read with their reviews' findings (a claim a review refuted is not repeated here):
[pow] at `0daf67277` (reviewed, ready to merge), [wt] at `ef3b0ed79` and [srn] at `0a71b65ed`, each with its blind
review's findings of 2026-12-26 (on the work ledger; both reviews' fixes still to land on those branches).

## Fixtures and limits

Nothing built or run. The trials cited ran one 56-frame series on one Android 16 emulator and iOS simulators, behaviour
only ([pow] §Fixtures); no phone, no time. Copies are counted, not timed. The renderer's death, D, and MAUI's controls
are *theory*.

## For the owner, in plain words

A phone app is one program the phone's system can pause or close when it likes. Its screens are drawn either by the
system (Swift, Kotlin, React Native) or by the toolkit itself (Compose, Flutter). A web view is a small browser inside the
app, but it runs as a separate program, so the app's own code cannot reach into it; they talk only through a few doors
the system provides. That one fact explains the routes. Keep our page whole (A) and every picture must be passed through
a door into that separate program, which costs copies and, on the iPhone, the page's busy main thread, but the viewer
stays one piece of code. Draw the picture natively under the page (B) and the pictures stay put, but now only the taps
pass through the door, and everything under the buttons has to be written a second time and kept equal to the
browser's. Drop the page (C, D) and there is one program again, at the price of writing the screens too. React Native
changes none of this for the picture: it sits beside the page, not on the picture's way.

[pow]: https://github.com/dary-dc/wt-pacs/blob/0daf67277/docs/app/evidence/pieces-of-work.md
[wt]: https://github.com/dary-dc/wt-pacs/blob/ef3b0ed79/docs/app/evidence/which-toolkits-run-our-page.md
[srn]: https://github.com/dary-dc/wt-pacs/blob/0a71b65ed/docs/app/evidence/shell-react-native.md
