# Our page's logic in a script engine inside the app, with no web view

*2026-12-25, read and not run.* Network, decode and paint native; `client/`'s logic (what to ask for, the window of
frames, the gestures) kept in JavaScript and run by an engine inside the app. **The decision:** does "one logic, two
apps, no web view" exist as a route? Outcomes: **yes** (an engine runs the logic unchanged on both phones, its calls
into our core are calls, not a link), **only with a link** (the engine sits across a process, every call a message),
or **no** (a hard fact forbids it on one phone). Read first: [`ways-into-an-app.md`](ways-into-an-app.md) §3 (our client
by module) and §5.14 (Android's JavaScriptEngine and JavaScriptCore, the bridge, what we write), and
[`routes-without-a-link.md`](routes-without-a-link.md) §7 (the channels' frame). What those hold is not repeated:
this page adds the other engines, the per-channel cells, Apple's rule quoted, and the scan by file at this tip.

Labels: **read** (a vendor's page or a source line, quoted, §Sources), **derived** (from what is read), **theory**,
**not found** (looked for, not seen). Nothing here is **measured**.

## The answer

**Yes, as a route** (*derived*, provisional until a trial runs it). Every engine below but Android's
JavaScriptEngine runs in the app's process, calls our native functions directly and wraps native bytes as an
`ArrayBuffer` with no copy (§1). Of `client/`'s product code, 1 118 code lines run unchanged, 207 more over
host globals the app gives (timers, `performance`, `TextDecoder`), and 831 are clean themselves but import a module that
touches the page; 3 866 touch the page and are the network, decode, paint and screens this route makes native anyway
(§3, `engine-without-web-view/by-file.md`). *Corrected 2026-12-27:* these counts are not the planner's size nor what
the route keeps: the 1 118 leave out `view/controller.js`, counted among the 831 for its one import that touches the
page (`by-file.md`), and are mostly telemetry; what is kept, by module, is in
[`which-toolkits-run-our-page.md`](which-toolkits-run-our-page.md) §4, and its pieces in
[`pieces-of-work.md`](pieces-of-work.md). The planner itself (`controller.js`, `store.js`, `clock.js`) needs only
`setTimeout` and `performance`, but for one lab hook (§3).

* **One engine on both phones** exists three ways: Hermes, QuickJS, V8, each bundled in both apps. JavaScriptCore is
  the system's on iOS and bundled on Android, where its build was last published 2023-02-05 (S12).
* **On iOS no engine in an ordinary App Store app compiles to machine code**: Apple's iOS JIT entitlements are for a
  browser engine's web content extension only (S16; *corrected 2026-12-25*: this said macOS's was the only one, S1), JavaScriptCore
  checks for it and for `dynamic-codesigning` (*WA* O92), and V8's own page names iOS among the platforms that
  "prohibit write access to executable memory for non-privileged applications" (S3). All run interpreted; the planner's
  time in an interpreter is **not timed** anywhere.
* **Android's JavaScriptEngine is a link**: "a connection to an isolated process" (*WA* O95), every call a message.
  Under the owner's rule that the link inside the app is avoided where it can be, it ranks below the in-process
  engines; it stays valid (*derived*).
* **What it is against**: the planner rewritten in Rust once (`client/native/src/view.rs` holds a simpler plan, its
  parity with the browser's open, *WA* §5.9). The engine keeps today's JavaScript and adds an engine and the host
  globals; Rust drops the engine and adds a second planner to keep in step (*theory*). CHANNELS-JOINED's table
  weighs it.

## 1. The engines

One column an engine. *WA* = [`ways-into-an-app.md`](ways-into-an-app.md) and its sources (O…); S… are this page's.

| | JavaScriptCore, iOS | JavaScriptCore, Android | Android's JavaScriptEngine | Hermes | V8 embedded | QuickJS embedded |
| --- | --- | --- | --- | --- | --- | --- |
| in the app's process | yes (*WA* O90) | yes, a bundled `.so` (S11, *derived*) | **no**: "a connection to an isolated process" (*WA* O95) | yes (S6, *derived* from JSI's in-process `Runtime`) | yes (S9, *derived*) | yes: "just a few C files, no external dependency" (S4) |
| machine code on iOS | **no** for an App Store app (S1, *WA* O92) | — | — | no: "ahead-of-time static optimization and compact bytecode" (*WA* O102), interpreted (*theory*) | no: `--jitless`, "all JS user code runs through the Ignition interpreter" (S3) | none anywhere: a "Fast interpreter" (S4) |
| machine code on Android | its JIT where the build enables it, **not read** | — | the WebView's V8, whether it compiles in the isolate **not read** (*WA* §5.14) | no JIT (*theory*: none named in S6) | yes (S3: the default) | none (S4) |
| WebAssembly | at WebKit's trunk, the in-place interpreter (*WA* O92); iOS's shipped build **not read** | **not read** | `WebAssembly.compile` where `JS_FEATURE_WASM_COMPILATION` holds (*WA* O95) | "an early preview" (*WA* O30) | "WebAssembly is currently unsupported" in jitless mode, as of 2019 (S3); now **not read** | **not found** (S4, S5) |
| workers, threads | none; "concurrent JavaScript execution supported by allocating separate instances of JSVirtualMachine" (*WA* O90) | as iOS (*derived*) | one isolate a thread of the sandbox's process (*WA* §5.14) | none; a runtime a thread (*WA* §5.14, *theory*) | none built in; an isolate a thread (S9, *derived*) | `os.Worker`, a `pthread_create` (S5 `quickjs-libc.c` 3846), only with the C library linked |
| native functions called directly | yes: `JSExport` or the C API's callbacks (*WA* O90, O91) | the C API (*derived*) | **no**: `evaluateJavaScriptAsync`, named data, message ports (*WA* O94, O95) | yes: JSI host functions, synchronous (S6, *derived*) | yes: function templates (S9) | yes: `JS_NewCFunction2` (S5) |
| bytes shared without a copy | yes, both ways: `JSObjectMakeArrayBufferWithBytesNoCopy` (*WA* O91) | as iOS (*derived*) | **no**: from a `byte[]` into another process, ≥ 2 copies (*WA* §5.14, *theory*) | yes: `createArrayBuffer(std::shared_ptr<MutableBuffer>)`; `tryGetMutableBuffer` "directly points to \p arrayBuffer's data instead of copying the data over" (S6) | yes: a `BackingStore` "that takes over the ownership of the given buffer" (S10) | yes: `JS_NewArrayBuffer(ctx, buf, len, free_func, opaque, is_shared)` (S5 `quickjs.h` 918) |
| ECMAScript our code uses | as is | as is | as is | **after a transpile**: classes "Planned", ES modules "In Progress" (S7) | as is | "ES2025 specification" (S4) |
| its size in the app | none: a system framework (*derived*) | **not read**; the npm package, every ABI and both locale builds, is 32.8 MB unpacked (S12) | 104 765 bytes, the library alone (S8); the engine is the WebView's | **not read** | **not read**; one prebuilt npm package, every ABI, 23.6 MB unpacked (S13) | "367 KiB of x86 code for a simple hello world program" (S4); ARM **not read** |
| oldest system | iOS 7; iOS 10 for no-copy bytes (*WA* O90, O91) | **not read** | API 26 "if the WebView implementation supports it" (*WA* O94) | **not read** | **not read** | any C99 toolchain (*theory*) |
| who keeps it current | Apple, with iOS | the community: `jsc-android` last 250231.0.0 on 2023-02-05; React Native moved it out to `@react-native-community/javascriptcore`, 0.2.0 on 2025-03-24 (S12, S14) | Google, as an AndroidX library: 1.1.1 on 2026-09-23 (*WA* O96) | Meta (*WA* O102) | Google, with Chrome; no mobile embedding package of its own (*derived*); `react-native-v8` last 2024-08-20 (S13) | Fabrice Bellard, 2026-06-04 (S4); and the `quickjs-ng` fork, "after it went dormant" (S15) |
| state | stable | stale (*derived* from S12) | stable; 1.2.0-alpha01 (*WA* O96) | stable (in React Native) | stable as an engine; no maintained mobile build found | stable releases; two lines |
| licence | the platform | LGPL, WebKit's (**not read** for the package) | Apache-2.0 (*WA* routes-compared R12) | MIT (*WA* routes-compared) | BSD-3 (**not read** here) | "the MIT license" (S4) |

**Apple's rule, quoted.** App Review 2.5.2: "Apps should be self-contained in their bundles … nor may they download,
install, or execute code which introduces or changes features or functionality of the app" (S2, last updated October
16, 2026): a planner bundled in the app meets it, one fetched later does not (*derived*). The JIT entitlement
`com.apple.security.cs.allow-jit`: "A Boolean value that indicates whether the app may create writable and executable
memory using the MAP_JIT flag", with macOS 10.7 its only platform (S1). On iOS it appears only in BrowserEngineKit
(iOS 17.4): "Add the following entitlements to your web content extension’s target", and "add both the
`com.apple.security.cs.allow-jit` and `com.apple.security.cs.jit-write-allowlist` entitlements" (S16), for an app
whose engine Apple admits under its browser-engine terms (*WS* §2), not for ours. For an ordinary App Store app no iOS
JIT entitlement was found (*corrected 2026-12-25*: this said none was found on Apple's pages at all); JavaScriptCore's
own check is *WA* O92.

## 2. The channel each engine gives, in §7's frame

The channel is the app's language (or our Rust) to the engine and back. Columns as §1's, Android's JavaScriptEngine
apart because it is a link.

| | in-process engines (JavaScriptCore, Hermes, V8, QuickJS) | Android's JavaScriptEngine |
| --- | --- | --- |
| who starts it, direction | either: the native side calls a script function, the script calls a native one (§1) | the app evaluates or posts; the script posts back on a port (*WA* O95) |
| binary or text | both: values, strings, `ArrayBuffer` | `evaluateJavaScriptAsync` "The response is always returned as a String" (*WA* O94); ports carry strings or `ArrayBuffer` (*WA* O95) |
| event or a call that waits | a call, synchronous on the engine's thread (*derived*) | an event, asynchronous across a process (*WA* O95) |
| threads and processes | one; the engine's thread is ours to choose, one runtime or VM a thread (§1) | two processes; the app's side on the executor it names (*WA* §5.14) |
| copies of a frame's bytes, from the source | 0 by the no-copy constructors (§1); no frame needs to enter (below) | ≥ 2 (*WA* §5.14, *theory*) |
| carries a decoded frame or only gestures | could carry one with no copy; this route passes indexes and gestures only, the frames stay in Rust as in *WA* §5.7's trial (*derived*) | gestures and indexes; a frame would cost the copies above |
| state | stable, but `jsc-android` (§1) | stable |
| what our code writes, native side | a binding per engine to our Rust: JavaScriptCore's C API, JSI (C++), V8's C++ API, QuickJS's C API; the host globals (§3); the screens | a Kotlin bridge from the ports to the Rust over JNI (*WA* §5.14) |
| what our code writes, script side | none to the planner; one bundled script where the engine takes no modules (*WA* §5.14) | the same, and the port messages |

## 3. Our modules, by file

Produced by [`engine-without-web-view/scan.py`](engine-without-web-view/scan.py) at `230602b40` into
[`engine-without-web-view/by-file.md`](engine-without-web-view/by-file.md): every `client/` JavaScript and TypeScript
file but the contract rig, tests, checks, Node-only lab tools, built WASM glue and `client/native`; comments and
blank lines not counted. **Touches the page**: it names `document`, `window.`, a canvas, a `Worker`, `fetch`,
`WebTransport`, `WebSocket`, `navigator`, storage, `location` or `history`, `WebAssembly`, WebCodecs, streams,
`crossOriginIsolated`, `addEventListener` or `crypto`. **Host globals**: timers, `performance`, `requestAnimationFrame`,
`MessageChannel`, shared memory, `TextDecoder`, `structuredClone`, `import.meta`, a dynamic `import()`, `console`: not
ECMAScript, a shim in the app gives them (*WA* §5.14). Imports followed, static and string-literal dynamic. The scan
was checked by appending `document.title` to `store.js` in a copy: its verdict turned to "touches the page".

| group | runs unchanged | over host globals | clean, an import touches the page | touches the page |
| --- | --- | --- | --- | --- |
| planner `view/` | `store.js` | `clock.js` (`performance`, `setTimeout`), `controller.js` (timers, a dynamic import) | `controller.js` by its lab hook `ledger()` → `decode/wasm-glue.js` (`crypto`, `fetch`); `view-worker.js` (paint, consumer) | `view.js` (`Worker`, canvas), `presets.js` (`localStorage`) |
| downloader `transport/` | `wasm/session-adapter.js` | `ts/wire.ts` | — | `downloader.js`, `consumer.js`, `cache.js`, `ts/session.ts`, `ts/frame-session.ts`, `ts/ws-session.ts` |
| decode | `av1-payload.js`, `av1-frame.js`, `av1-probe.js`, `depth-cut.js` | `frame-buffer.js` | `decoder.js`, `htj2k.js`, `av1-dav1d.js` (through `wasm-glue.js`) | `wasm-glue.js`, `xxh3.js`, `av1.js`, `av1-webcodecs.js` |
| paint | `voi.js`, `reference.js` | — | — | `paint-worker.js`, `painter.js`, `painter-worker.js` |
| telemetry | `rows.ts`, `report.ts`, `attribution.ts`, `percentiles.ts`, `types.ts` | `clock.ts`, `parse.ts` | `session-telemetry.ts`, `wrap-session.ts` | `tap.ts`, `proxy.ts`, `install.ts` |
| screens `viewer/` | `pair.js`, `slider.js` | `dial-link.js` | — | `viewer.js`, `list.js`, `head.js`, `screen.js`, `strip.js`, `touch.js`, `fullscreen.js`, `telemetry.js` |

So (*derived*): the planner runs with two host globals; `controller.js`'s one page-touching import is a lab hook,
reached only from `ledger()` (`controller.js:532`), and a native host leaves it unloaded. The gestures are
`viewer/touch.js` and `screen.js`, which listen to the page's events: their logic would be fed by native touch events
instead, not run unchanged. Everything that touches the page is what the route makes native: transport, cache, decode
glue, paint, screens.

**Corrected here**: *WA* §3 lists `SharedArrayBuffer`, `Atomics.wait`, `requestAnimationFrame` and `MessageChannel` in
`clock.js`; at this tip it holds `performance` and `setTimeout` only (its lab sources were deleted, as its own comment
says), so of §5.14's "what we write" `requestAnimationFrame` and `MessageChannel` drop for the planner.

## 4. Pros, cons, needs

* **pros** (*derived*): today's planner kept, one copy for browser and both apps; in-process engines make its calls
  plain calls with no link; the frames never enter the engine; QuickJS and V8 take our ECMAScript as is.
* **cons**: an engine to ship on Android (and on iOS unless JavaScriptCore), each interpreted on iOS; a binding and host
  globals per engine; the gestures' logic re-fed from native events; every screen written natively, as every no-web-view
  route (*WA* §5); Hermes needs our code lowered by a bundler.
* **needs**: one trial, the cheapest that settles it: the planner bundled into one script, run on QuickJS (or Hermes)
  in a simulator and an emulator over a stand-in Rust, behaviour and order only; its interpreter's time on an iPhone
  after it.

Nothing here is a defect the reader, server or network pays for, so no fix row is appended; the one stale claim (*WA*
§3's `clock.js`) is corrected in §3.

## Sources (fetched 2026-12-25 UTC)

* S1 `developer.apple.com/documentation/bundleresources/entitlements/com.apple.security.cs.allow-jit` (through its JSON
  data): "A Boolean value that indicates whether the app may create writable and executable memory using the MAP_JIT
  flag."; platforms: macOS 10.7. The `com.apple.developer.cs.allow-jit` page: HTTP 404.
* S2 `developer.apple.com/app-store/review/guidelines/` ("Last Updated: October 16, 2026"), 2.5.2 as quoted in §1.
* S3 `v8.dev/blog/jitless` (13 March 2019): "Some platforms (e.g. iOS, smart TVs, game consoles) prohibit write access to
  executable memory for non-privileged applications"; "When V8 is started with the --jitless flag, V8 runs without any
  runtime allocation of executable memory."; "all JS user code runs through the Ignition interpreter"; "WebAssembly is
  currently unsupported".
* S4 `bellard.org/quickjs/`: "2026-06-04: New release"; "It supports the ES2025 specification."; "Small and easily
  embeddable: just a few C files, no external dependency, 367 KiB of x86 code for a simple hello world program."; "Fast
  interpreter with very low startup time"; "QuickJS is released under the MIT license."
* S5 `github.com/bellard/quickjs` `master`: `quickjs.h` 917–920 (`JS_NewArrayBuffer`, `JSFreeArrayBufferDataFunc`);
  `quickjs-libc.c` 3700 (`"Worker"`), 3846 (`pthread_create(&tid, &attr, worker_func, args)`).
* S6 `github.com/facebook/hermes` `main`: `API/jsi/jsi/jsi.h` 167 (`class JSI_EXPORT MutableBuffer`), 566
  (`createArrayBuffer(std::shared_ptr<MutableBuffer> buffer)`), 637–643 (`tryGetMutableBuffer`, quoted in §1).
* S7 the same, `doc/Features.md`: "In Progress … ES modules (`import` and `export`)"; "Planned … Classes and method
  definitions".
* S8 `dl.google.com/android/maven2/androidx/javascriptengine/javascriptengine/1.1.1/javascriptengine-1.1.1.aar`:
  `content-length: 104765`.
* S9 `v8.dev/docs/embed` (isolates, contexts, function templates).
* S10 `github.com/v8/v8` `main`, `include/v8-array-buffer.h` 440–448: "Returns a new standalone BackingStore that takes
  over the ownership of the given buffer."
* S11 `github.com/react-native-community/jsc-android-buildscripts` `main` README: built from "CMake build scripts
  maintained in a GTK branch of WebKit"; "On load, JSC prints the version out to logcat".
* S12 `registry.npmjs.org/jsc-android`: latest 250231.0.0, published 2023-02-05; `unpackedSize` 32 777 777.
* S13 `registry.npmjs.org/v8-android-jit-nointl`: 11.1000.4, 2023-08-20, `unpackedSize` 23 561 499;
  `registry.npmjs.org/react-native-v8`: 2.5.1, 2024-08-20.
* S14 `registry.npmjs.org/@react-native-community/javascriptcore`: 0.2.0, 2025-03-24; its README: "JavaScriptCore has
  been extracted from core react-native"; "This library only supports React Native 0.79 and above".
* S15 `github.com/quickjs-ng/quickjs` README: "a _fork_ of the original QuickJS project by Fabrice Bellard and Charlie
  Gordon, after it went dormant".
* S16 `developer.apple.com/documentation/browserenginekit/protecting-code-compiled-just-in-time` (through its JSON data,
  fetched 2026-12-25; BrowserEngineKit: iOS 17.4): "Add the following entitlements to your web content extension’s
  target, setting their values to `true`"; "add both the `com.apple.security.cs.allow-jit` and
  `com.apple.security.cs.jit-write-allowlist` entitlements, each with the value `true`".

GitHub's API for these repositories was not reachable from this session; their state is from the files and the
package registries above.

## Fixtures and limits

No engine was run; no phone, emulator or simulator used. The scan is a text match: a browser name built at run time or
reached through `globalThis[...]` escapes it, and a non-literal dynamic `import()` (`downloader.js:11`) is not
followed. Sizes are of packages, not of an app's added bytes. V8's WebAssembly-without-JIT cell is from 2019.

## For the owner, in plain words

The question was whether the part of our page that decides what to fetch and what to show could run inside a phone
app without any browser in it, the network, the decoding and the drawing done natively by our Rust. It can, on paper.
Four engines run inside the app on both phones: Apple's own JavaScriptCore, Meta's Hermes, Google's V8 and the small
QuickJS. Each lets our Rust and the script call each other directly, and hand over bytes without copying them, so
there is no link inside the app. Android's own JavaScriptEngine is the exception: it runs in a separate process, so
every call is a message, which is the kind of link you asked to avoid.

On an iPhone none of them can compile the script to machine code: Apple grants that only to its own processes, and
documents the permission on iPhones only for a browser's own engine, which ours is not. So the planner would run in an interpreter there; how fast is not known.

Of our code, the planner runs as it is, given a timer and a clock the app supplies. The network, cache, decoders,
painter and screens all use browser features, and in this route they are native anyway. The touch handling would be
fed native touch events.

What it buys is keeping one planner for the browser and both apps. What it costs is an engine and a small binding
per platform. The alternative is writing the planner once in Rust and dropping the engine; the joined table
(CHANNELS-JOINED) weighs the two. The cheapest next step is one trial: the planner on QuickJS or Hermes in an
emulator and a simulator, checking behaviour only.
