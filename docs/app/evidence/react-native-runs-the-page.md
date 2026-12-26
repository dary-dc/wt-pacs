# React Native running the page's browser side itself, with no web view

*Written 2026-12-26 by the session that took the question, from official documents, package sources and the
release's `client/` at `claude/release-v0` `2c2fc1849`; nothing was built or run. Labels: **source** (quoted, §Sources),
**read** (code read at the version named), **derived** (from what is read), **theory** (reasoned, not checked),
**not found** (looked for, not seen). The trial that checks it is REACT-NATIVE-RUNS-THE-PAGE-TRIAL; its build corrects
this page first where they disagree. How React Native works is in
[`shell-react-native.md`](https://github.com/dary-dc/wt-pacs/blob/claude/shell-react-native/docs/app/evidence/shell-react-native.md)
§1 (on `claude/shell-react-native`), and is not repeated here.*

## The question and what it decides

[`shell-react-native.md`](https://github.com/dary-dc/wt-pacs/blob/claude/shell-react-native/docs/app/evidence/shell-react-native.md)
puts React Native **around** a web view that holds our page;
[`react-native-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-trial-react-native/docs/native/evidence/react-native-app.md)
built React Native screens over our Rust. This page asks the third thing: React Native runs JavaScript itself, so **how
much of `client/` runs in it with no web view, module by module, and what is written anew?**

* **Most of it runs** (the workers, the decoder, the picture and the controls each have a way with our code kept): React
  Native is a way to keep our page, route A without the web view.
* **The logic runs, the browser side does not**: React Native is route C (no web page) with a shared JavaScript core,
  the N-rn row of [`../README.md`](../README.md), keeping more of `client/` than its trial did.

## The answer

**The second** (*derived*, provisional until the trial runs). Of the 5 274 code lines of `client/`'s product modules
(§1), **884 run unchanged**: the planner (`controller.js`, `store.js`, `clock.js`, `presets.js`), the window table
(`voi.js`), the AV1 payload's reader and a few helpers. **2 086 run with a seam replaced**: the downloader, the consumer,
the view worker, the cache, the frame session; each keeps its logic and loses a browser object (a `Worker`, a
`MessageChannel`, IndexedDB, OPFS, a `ReadableStream`). **1 568 are written anew**: every screen (the DOM, its styles,
its pointer events), the decoder workers and their WebAssembly, the WebGL2 painter, the WebTransport session. 736 more,
the WebAssembly transport client, are dropped for our Rust. Each of the four engines the page's browser side rests on
is missing or not usable as our code needs it:

| what the page asks | React Native 0.89 with Hermes | what stands in |
| --- | --- | --- |
| Web Workers, transfer of an `ArrayBuffer` | no `Worker` or `MessageChannel` in its setup (S1, *read*); worker runtimes exist in a library, and what crosses between them is "serialized into a byte stream" (S3) | `react-native-worklets` worker runtimes for the logic; the frames' bytes kept in native memory, handed as handles (§2) |
| WebAssembly with SIMD | Hermes's WebAssembly "is an early preview … not yet ready for production use"; not supported: "SIMD", "Threads and shared memory" (S5); our three builds use `-msimd128` (*read*) | the same C and C++ built natively, as `client/native/src/decode.rs` already does (§3) |
| WebGL2 on an `OffscreenCanvas` in a worker | none in React Native (S1, *read*) | `react-native-webgpu` with our WGSL from `client/native/src/paint.wgsl`, or our Rust wgpu painter (§4) |
| the DOM, CSS, pointer events | React Native's own views; DOM-like nodes over them, no `document.createElement` (*read*, S1) | the screens written in React Native (§5) |
| WebTransport | none (*WA* O34) | our Rust session as a native module (§6) |

So React Native does not make **our page** the whole app; it makes **our planner** part of a new app, and runs it on a
worker thread beside the screens. What that gives over route A: one JavaScript engine in the app instead of a web
view's beside React Native's, and no link a frame crosses (§7). What it costs: every screen, the decoders' glue and the
painter written again and kept in step with the browser's for good (§8).

## 1. Our modules, one by one

Code lines without comments or blank lines, at `2c2fc1849`. The checks, the lab's harnesses (`*-check.mjs`,
`paint/cells.mjs`, `native.mjs`, `window.mjs`, `reference.js`, `opfs-stand-in.mjs`) and the tests are left out. "Unchanged"
means it needs only what React Native 0.89.1's setup installs (timers, `requestAnimationFrame`, `performance`, `fetch`,
`URL`, `WebSocket`, `structuredClone`, S1) and the language Metro's Babel transform gives (S2); private class fields
and ES modules are carried by that transform (*theory*: Hermes lists classes as "Planned" and modules as "In Progress",
S4, so they reach it compiled). A row's verdict for the browser call is *read* from the code; the React Native side
from the source named.

| module | lines | what it asks of the browser | in React Native | verdict |
| --- | ---: | --- | --- | --- |
| `view/controller.js` | 409 | nothing but `clock.js`, `store.js`, `depth-cut.js` | runs: the same file ran untouched in [`react-native-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-trial-react-native/docs/native/evidence/react-native-app.md) (*measured* there, an older tip) | unchanged |
| `view/store.js` | 95 | nothing | as above | unchanged |
| `view/clock.js` | 35 | `performance` | `global.performance = new Performance()` (S1) | unchanged |
| `view/presets.js` | 29 | nothing | — | unchanged |
| `decode/depth-cut.js`, `frame-buffer.js`, `av1-probe.js` | 10 | `SharedArrayBuffer` only under a lab option | — | unchanged |
| `decode/av1-payload.js`, `av1-frame.js` | 189 | nothing | — | unchanged |
| `paint/voi.js` | 56 | nothing | — | unchanged |
| `viewer/pair.js`, `slider.js` | 61 | `URL` | `polyfillGlobal('URL', …)` (S1) | unchanged |
| `view/view-worker.js` | 121 | `onmessage`, `postMessage`, the painter's module | a worker runtime's `scheduleOnRuntime` (S3); the painter swapped (§4) | changed: its messages and its painter |
| `view/view.js` | 141 | `new Worker`, `transferControlToOffscreen`, `MessageChannel` | none of the three (S1) | changed: starts runtimes, hands a surface's id |
| `transport/consumer.js` | 213 | a worker's port, `document`'s visibility and `pageshow` | no port; the app's state from `AppState` (*theory*) | changed: its port and its page watch |
| `transport/downloader.js` | 890 | `new Worker` for each decoder, `MessageChannel`, IndexedDB, `navigator.connection`, `online` events, `import(url)` of the carrier | none of them (S1); Metro bundles modules when it builds, so a carrier named by URL at run time cannot be imported (*theory*) | changed: decoders by native call, a key-value store, the system's network events, the carrier a module of the bundle |
| `transport/cache.js` | 91 | OPFS (`navigator.storage.getDirectory`), the WebAssembly hasher | no OPFS; its `root` seam takes a stand-in (*read*); a file-system module behind it | changed: its root and its hasher |
| `transport/ts/frame-session.ts` | 278 | a `ReadableStream` reader | none in its setup (S1); `fetch` without streams (*WA* O35) | changed: fed by a carrier that hands frames (our Rust frames them already) |
| `transport/ts/wire.ts` | 29 | `TextDecoder` | Hermes has `TextEncoder` at `main`, no `TextDecoder` file (S6) | changed: a decoder of UTF-8 |
| `transport/ts/ws-session.ts` | 56 | `WebSocket`, a `ReadableStream` | `WebSocket` with `binaryType` `'arraybuffer'` (*WA* O33); no stream | changed: the stream |
| `decode/htj2k.js` | 63 | the WebAssembly module | §3 | changed: `finish` kept, the decode a native call |
| `viewer/dial-link.js` | 51 | `URL`, `TextEncoder` | both, the second if the app's Hermes has it (S6, its release **not read**) | changed at most by a polyfill |
| `viewer/telemetry.js` | 153 | `localStorage`, a `Blob` download, `navigator` | `Blob` yes (S1); no `localStorage`; a download is a share sheet (*theory*) | changed: its store and its download |
| `decode/decoder.js` | 79 | a module worker, `postMessage` with transfer | §2, §3 | anew: a native decoder thread |
| `decode/wasm-glue.js`, `xxh3.js` | 59 | `WebAssembly`, `fetch`, `crypto.subtle` | §3 | anew: native (`xxhash-rust` in `client/native`) |
| `decode/av1.js`, `av1-webcodecs.js`, `av1-dav1d.js` | 231 | `VideoDecoder`, dav1d in WebAssembly | no WebCodecs (S1) | anew: dav1d native, as `client/native/src/decode.rs` |
| `paint/paint-worker.js` | 235 | WebGL2 on an `OffscreenCanvas`, `R16UI` textures, GLSL ES 3.00 | §4 | anew |
| `transport/ts/session.ts` | 94 | WebTransport | none (*WA* O34) | anew: our Rust (§6) |
| `viewer/viewer.js`, `touch.js`, `screen.js`, `strip.js`, `list.js`, `fullscreen.js`, `head.js` | 870 | the DOM (33 `document` uses in `viewer.js`), CSS, pointer events, `ResizeObserver`, `matchMedia`, `location`, `history` | React Native's views and its own pointer events (S1, *read*: `PointerEvent` sources present); no HTML or CSS (§5) | anew |
| `transport/wasm/` | 736 | wasm-bindgen over the browser's WebTransport | not needed | dropped for the Rust session |

Sums (*derived*): unchanged 884, changed 2 086, anew 1 568, dropped 736. Not comparable with
[`engine-without-web-view.md`](engine-without-web-view.md) §3's 1 118 unchanged: another tip, and it counts a module
by what it imports, this one by the seams a module must lose.

## 2. The workers

**In the page** (*read*): the main thread holds the screens and `View`; the **view worker** holds the controller, the
store and the painter; the **downloader worker** holds the session and the plan of asks; three **decoder workers** each
hold a WebAssembly decoder. A decoder hands its pixels to the view worker straight, on a `MessageChannel` port, the
buffer **transferred**, not copied (`decoder.js`, `frame-buffer.js`).

**In React Native.** React Native has one JavaScript thread (S3: "There's only one React Native Runtime in your app").
`react-native-worklets` 0.15.0 (Software Mansion, 2026-12-21, MIT) adds **worker runtimes**: "A Worklet Runtime spawned
by `createWorkletRuntime` API per user request. Worker Runtimes are designed to execute worklet functions in a separate
thread" (S3). In its **Bundle Mode** a worker runtime has "access to your whole JavaScript bundle" (S3), so
`controller.js` and its imports load there as they are, and "All event loop functions, like `setTimeout` or
`requestAnimationFrame`, are available on the RN Runtime and on Worklet Runtimes" (S3). It is not yet the default: "It's
still the default mode of running worklet functions, but we strongly recommend switching to Bundle Mode" (S3, of the
older mode).

**What may cross, and by copy.** A worklet runtime "doesn't share any memory with the React Native Runtime or other
Worklet Runtimes" (S3). Its three ways across: a **Serializable**, "Each to-be-copied value is serialized into a byte
stream and sent through C++ to the other Runtime, where it's reconstructed"; a **Synchronizable**, a value "outside of
any Runtime, in C++, guarded by mutexes", each access "a round trip through C++"; a **Shareable**, kept on one runtime
and read by others (S3). There is no transfer: an `ArrayBuffer` sent from one runtime to another is copied (*derived*
from S3). So **a frame's bytes must never cross between JavaScript runtimes**. They stay in native memory, and a runtime
that needs them holds a handle: Nitro Modules (Margelo, 0.37.2, 2026-11-03, MIT) gives "`ArrayBuffer`s … Passing an
`ArrayBuffer` between JS and native is zero-copy", and "An `ArrayBuffer` that was created on the native side is
**owning** … and accessed from different Threads" (S7). JSI itself has the same:
`createArrayBuffer(std::shared_ptr<MutableBuffer>)` (*EW* S6). What crosses between runtimes is then small: an intent
from the screens (a step, a play), an event back (shown, progress), each a copied Serializable (*theory*).

**The shape.** The view worker becomes one worker runtime running `view-worker.js` (changed), `consumer.js`
(changed), `controller.js` and `store.js` (unchanged). The decoders are native threads, not runtimes (§3): no decoder
needs JavaScript. The downloader's plan either runs on a second worker runtime over the Rust session (`downloader.js`,
changed) or is `client/native`'s, in Rust, as `react-native-app.md` did. The first keeps one plan for both clients; the
second has no JavaScript on a frame's way at all.

## 3. The decoder

| way | how it runs on Android | on iPhone | our builds as they are | state |
| --- | --- | --- | --- | --- |
| Hermes's own WebAssembly | "executed by the same interpreter" as Hermes bytecode (S5) | the same: interpreted | **no**: "What's not yet supported: SIMD, Threads and shared memory" (S5); all three of ours are built with `-msimd128` (`decode/wasm/build/inside.sh`, *read*) | "an early preview … not yet ready for production use" (S5); in which React Native release it ships **not read** |
| Polygen (Callstack, `@callstack/polygen` 0.2.1, 2025-03-20) | compiled ahead of time to C: "It uses the wonderful `wasm2c` tool to generate C code from every `WebAssembly` module" (S8) | the same, "where JIT compilation is not allowed" (S8) | **not as built**: "Exceptions 🟥", "Threads 🟥" (S8); our OpenJPH build uses `-fexceptions` and Embind's glue (*read*), which expects a browser's or Node's JavaScript around it (*theory*) | "still under active development … use at your own risk" (S8); no release since 2025-03-20 |
| `react-native-webassembly` 0.3.3 (2023-05-10) | "powered by … Wasm3" (S9), an interpreter | the same | a single memory only (S9); SIMD **not documented** | no release for 3½ years |
| **the same C and C++ built natively** | machine code, as any NDK library | machine code, as any static library | the source is ours; `client/native/src/decode.rs` already calls OpenJPH and dav1d from Rust and checks each frame by `xxhash-rust` (*read*) | ours; built and run in `react-native-app.md` (*measured* there) |

On iPhone nothing that runs WebAssembly inside an ordinary app compiles it to machine code at run time (*EW* §1, Apple's
JIT entitlement): Hermes and Wasm3 interpret it there, Polygen and the native build are machine code made before the
app ships (*derived*). **The decoder is native**: OpenJPH and dav1d
on native threads, their output written once into a buffer the store holds by handle. What leaves `client/` is the
glue (`decoder.js`, `wasm-glue.js`, `xxh3.js`, the three AV1 modules); `htj2k.js`'s range pass (`finish`) is plain
JavaScript and could stay, but a native decoder takes the range in the same pass as today's (*theory*).

## 4. The picture

Our painter (*read*): pass 1 reads the frame as an integer texture (`R8UI`, `R16UI`, `R16I` or `RGB8UI`) through a
table into an `RGBA8` texture; pass 2 places it; GLSL ES 3.00 with `usampler2D`; it runs on the view worker's
`OffscreenCanvas`. The same contract is already written in WGSL for `client/native`
(`client/native/src/paint.wgsl`, `texture_2d<u32>` for samples and table; `R16Uint` in `paint.rs`), held to the same CPU
reference by `client/paint/native.mjs` (*read*).

| way | 16-bit samples | our shader | on which thread | a frame's upload | state |
| --- | --- | --- | --- | --- | --- |
| `expo-gl` 58.0.4 (2026-10-31) | `texStorage2D` and `texSubImage2D` are there (S10, *read*); `R16UI` is OpenGL ES 3.0's (*theory*) | GLSL nearly as is; `getContext` and the canvas change | the JS thread, or the UI runtime with `enableExperimentalWorkletSupport` (S10); not a worker runtime of ours (**not documented**) | **copied**: `std::vector<uint8_t> vec = rawTypedArray(...)`, then the GL call in a later batch (S10, *read*) | on iOS an `EAGLContext` of OpenGL ES 3 (S10, *read*), which Apple has deprecated since iOS 12.0 (S11) |
| **`react-native-webgpu`** 0.30.0 (2026-12-21, Dawn; the old name `react-native-wgpu` is now a shim, S12) | `r16uint` maps to `wgpu::TextureFormat::R16Uint` (S12, *read*) | our WGSL from `paint.wgsl`, the calls around it written in JavaScript | the JS thread or a worker runtime: "On a worklet runtime of your own (`createWorkletRuntime`) … the runtime waits on its thread for the next frame of the display" (S12) | `WriteTexture(&dst, data->_data, data->_size, …)`: the `ArrayBuffer`'s own pointer to Dawn (S12, *read*), which stages it (*theory*) | Android 8 (API 26) and up: "it calls the AHardwareBuffer API" (S12) |
| Skia (`@shopify/react-native-skia` 2.14.0, 2026-10-01) | **no 16-bit grey**: its `ColorType` has `Alpha_8`, `Gray_8`, the 8-bit colours, the 10-bit ones and half floats (S13, *read*); a half float holds integers exactly to 2 048 only (*theory*), short of a 16-bit sample | rewritten in SkSL over two 8-bit channels | its own | an `SkImage` from `SkData` (S13) | rules itself out for exact 16-bit paint unless both bytes are split and joined in the shader (*derived*) |
| **our Rust wgpu painter in the native module** | `R16Uint` (*read*) | `paint.wgsl` as it is | its own thread, as `client/native/src/window.rs` paints | none in JavaScript | ours; ran in `react-native-app.md` on its call thread (*measured* there) |

**The picture is not our page's**: every way rewrites `paint-worker.js`. The nearest to our code is `expo-gl`, which
keeps the GLSL but copies each upload and sits on a deprecated iOS API. The one with the fewest new lines is our own
wgpu painter, which needs no JavaScript per frame; `react-native-webgpu` is the way if the paint must be called from
the planner's runtime, with our WGSL (*derived*).

## 5. The controls

The page's screens are HTML, CSS and DOM calls (`viewer.js` alone: 33 uses of `document`, 15 listeners, `matchMedia`,
`ResizeObserver`, `location`; *read*). React Native draws its own views; 0.89.1 installs DOM-like nodes over them
(`setUpDOM`, `ReactNativeElement`), `ResizeObserver` behind a flag, and `PointerEvent` (S1, *read*), but no
`document`, no HTML and no CSS: each screen is written again as React Native components (*derived*).

**React Strict DOM** (Meta, 0.0.55, 2026-01-09) "standardizes the development of styled React components for web and
native" (S14). It carries **React** components written with its HTML-like elements to both; our page is not React, so
nothing of it carries over unless the screens are first rewritten in React on the web too (*derived*). It would then
let one set of screens serve both clients: a rewrite of the browser's screens, not a way to keep them.

## 6. The transport

React Native has no WebTransport (*WA* O34). Our Rust session (`client/native/src/transport.rs`, `wtransport` over
quinn, *read*) becomes a native module, as in `react-native-app.md`. Where a frame's coded bytes must reach JavaScript
(the downloader's plan on a worker runtime, the cache's writes), the module hands an owning `ArrayBuffer` with no copy
(S7; *EW* S6); where they need not (the decoders are native), only the frame's index and state cross (*derived*). The
WebSocket way back stays: React Native's `WebSocket` takes binary frames (*WA* O33), and `react-native-worklets`'s
networking gives a `WebSocket` on worker runtimes too, "supports text, binary data" (S3).

## 7. A frame's way, two drawings

With a web view (route A, as `shell-react-native.md` builds it; *read* from `client/`):

```
app process                         web view's web process                                 GPU process
socket → Rust QUIC ─ link ─→ downloader worker ─(transfer)→ decoder worker (WASM)
                                                               └─(port, transfer)→ view worker: store → WebGL2 ─→ compositor
React Native's JS thread: the app around    main thread: the page's screens
```

With no web view (this page; *theory*):

```
app process only
socket → Rust QUIC (tokio) → coded frame (native) → decoder thread (OpenJPH | dav1d, native) → pixels (native)
                                    │ index, state                                             │ handle (no copy)
                                    ▼                                                          ▼
                      worker runtime: consumer, controller, store (ours) ── paint call ──→ wgpu or Dawn → surface
React Native's JS thread: the screens ── intents (copied, small) ──→ worker runtime ── events ──→ screens
```

Copies of a frame (*derived*): 0–1 from quinn's reassembly to the decoder (*WA* §5.7), one write of the pixels, one
upload to the GPU (staged by wgpu or Dawn, *theory*); none into or between JavaScript runtimes. With the web view, the
link adds its own (*WA* §5.1 to §5.6), and the web view's engine sits beside React Native's.

## 8. What stays shared, what is kept in step

* **Shared with the browser's viewer, the same files** (*derived*): the planner, the window table, the AV1 payload's
  reader, the series pairing; 884 lines. With the seams of §1 made injectable in `client/` itself (the downloader given
  its decoders, store and carrier rather than creating a `Worker`, IndexedDB and an `import(url)`), the 2 086 changed
  lines become shared too: a change to `client/` the browser's viewer would carry and be timed for (*theory*).
* **Kept in step for good**: the screens (two sets), the painter (GLSL in the page, WGSL in the app: already two since
  `client/native`), the decoders' glue (WebAssembly and native), the carriers (WebTransport and Rust). Each pair is held
  to one contract by a check that exists for the painter (`paint/native.mjs`) and the frames (the digests), and not for
  the screens (*read*).

## 9. The smallest trial that would refute it

A React Native 0.89 app on the Android emulator and the iOS simulator, no web view in it: `react-native-worklets` 0.15
in Bundle Mode; one worker runtime running `view-worker.js`, `consumer.js`, `controller.js`, `store.js` from `client/`;
`client/native`'s session and decoders as one Nitro module; the paint by `react-native-webgpu` with `paint.wgsl`. A
56-frame series filled, stepped and played; each frame's hash equal to the server's; painted equal to decoded. **This
page is refuted** if any of `controller.js`, `store.js`, `clock.js` or `presets.js` must change to run on the worker
runtime; if a frame's bytes reach that runtime only by a copy (the module's count of copies above zero); or if an
`R16Uint` frame painted through `react-native-webgpu` differs from the decoded frame. Behaviour only: no time from an
emulator or a simulator is a phone's.

## Fixtures and limits

`client/` at `claude/release-v0` `2c2fc1849`; line counts by `grep -v` of blank and comment lines, so a line holding
code and a trailing comment counts as code. React Native 0.89.1's setup read from its npm package; the libraries'
sources from their npm packages at the versions named; documents fetched 2026-12-26 UTC. Nothing built or run; no
phone, emulator or simulator. Which Hermes each React Native release ships, and so whether `TextEncoder` and
WebAssembly are in it, **not read**. GitHub's API was not reachable from this session for the libraries' repositories;
their state is from the package registry.

## Sources (fetched 2026-12-26 UTC)

*WA* is [`ways-into-an-app.md`](ways-into-an-app.md) and its sources (O…); *EW* is
[`engine-without-web-view.md`](engine-without-web-view.md) and its sources.

* S1 `react-native` 0.89.1 (npm, 2026-12-15, MIT): `src/private/setup/setUpDefaultReactNativeEnvironment.js` requires
  `setUpDOM`, `setUpPerformance`, `setUpTimers`, `setUpXHR`, and behind feature flags `setUpIntersectionObserver`,
  `setUpMutationObserver`, `setUpResizeObserver`; `Libraries/Core/setUpXHR.js` polyfills `XMLHttpRequest`, `FormData`,
  `fetch`, `Headers`, `Request`, `Response`, `WebSocket`, `Blob`, `File`, `FileReader`, `URL`, `URLSearchParams`,
  `AbortController`, `AbortSignal`; `setUpPerformance.js`: `global.performance = new Performance()`;
  `src/private/webapis/structuredClone/structuredClone.js` present; no file named for `TextEncoder`, `TextDecoder`,
  `MessageChannel` or `Worker` in the package; `PointerEvent` sources in `ReactAndroid` and `React/Views`.
* S2 `github.com/facebook/react-native-website/blob/main/docs/javascript-environment.md`: the Babel transforms ("Classes", "Modules",
  "Class Fields", "Async Functions" among them); "Polyfills … Browser … `XMLHttpRequest`, `fetch` … `{set,
  clear}{Timeout, Interval, Immediate}, {request, cancel}AnimationFrame`".
* S3 `docs.swmansion.com/react-native-worklets/docs/` (version 0.15): *Runtime kinds* ("There's only one React Native
  Runtime in your app"; "It doesn't share any memory with the React Native Runtime or other Worklet Runtimes"; the Worker
  Runtime, quoted in §2); *Sharing memory* (Serializable, Synchronizable, Shareable, quoted in §2); *Bundle Mode* ("gives
  worklet functions access to your whole JavaScript bundle"; "It's still the default mode of running worklet functions,
  but we strongly recommend switching to Bundle Mode", of Legacy Eval Mode); *Using the event loop* (quoted in §2);
  *Networking* ("WebSocket follows the WHATWG interface and supports text, binary data, event listeners and
  subprotocols"; "Response streaming ❌"). `react-native-worklets` 0.15.0 on npm, 2026-12-21, MIT.
* S4 `github.com/facebook/hermes` `main`, `doc/Features.md`: "In Progress … ES modules (`import` and `export`)";
  "Planned … Classes and method definitions".
* S5 `tmikov.blogspot.com/2026/02/webassembly-comes-to-hermes_01829874520.html` (a Hermes developer's blog, 2026-02-17,
  not the project's docs): "A standard .wasm binary … can be loaded into Hermes at runtime, or compiled ahead of time
  into Hermes bytecode (.hbc) … executed by the same interpreter"; "This is an early preview. We are focusing on
  correctness first, not performance. Wasm support is not yet ready for production use."; "What's not yet supported:
  SIMD Threads and shared memory Performance optimizations".
* S6 `raw.githubusercontent.com/facebook/hermes/main/lib/VM/JSLib/TextEncoder.cpp`: HTTP 200;
  `…/TextDecoder.cpp`: HTTP 404.
* S7 `github.com/margelo/nitro/blob/main/docs/docs/types/array-buffers.md`: "Passing an `ArrayBuffer` between JS and
  native is zero-copy."; "Copying the handle shares its backing storage"; "An `ArrayBuffer` that was created on the
  native side is **owning** … It can be safely held strong for longer … and accessed from different Threads."; "A
  buffer received from JS may borrow storage owned by the JS runtime". `react-native-nitro-modules` 0.37.2 on npm,
  2026-11-03, MIT.
* S8 `@callstack/polygen` 0.2.1 (npm, 2025-03-20, MIT), its README: "Polygen allows you to run WebAssembly Modules in
  your React Native apps"; "This library is still under active development. Feel free to hack around, but use at your
  own risk."; "Instead of interpreting the WebAssembly modules, or doing Just-in-Time compilation, Polygen instead
  leverages the Ahead-of-Time compilation. This solution can be used in iOS applications and other Apple devices, where
  JIT compilation is not allowed"; "It uses the wonderful `wasm2c` tool to generate C code from every `WebAssembly`
  module."; its table: "WebAssembly 2.0 🟩", "Exceptions 🟥", "Threads 🟥".
* S9 `github.com/cawfree/react-native-webassembly` README: "powered by C++ TurboModules and Wasm3, a fast and universal
  WebAssembly runtime"; "Currently, `wasm3` only supports a single memory region". npm 0.3.3, 2023-05-10.
* S10 `expo-gl` 58.0.4 (npm, 2026-10-31, MIT): `package/common/EXWebGLMethodsTextures.cpp` (`texSubImage2D`: `std::vector<uint8_t>
  vec = rawTypedArray(runtime, std::move(data));` then `ctx->addToNextBatch(…glTexSubImage2D…)`; `texStorage2D` as
  `glTexStorage2D`); `ios/EXGLContext.mm`: `initWithAPI:kEAGLRenderingAPIOpenGLES3`; `docs.expo.dev/versions/latest/sdk/gl-view/`:
  "A library that provides GLView that acts as an OpenGL ES render target"; "`enableExperimentalWorkletSupport` …
  Enables support for interacting with a gl object from code running on the Reanimated worklet thread."
* S11 `developer.apple.com/tutorials/data/documentation/opengles.json`: platforms `{"deprecatedAt": "12.0",
  "introducedAt": "2.0", "name": "iOS"}`.
* S12 `react-native-webgpu` 0.30.0 (npm, 2026-12-21, MIT; README: "WebGPU for React Native, powered by Dawn"):
  `cpp/rnwgpu/api/GPUQueue.cpp` (`_instance.WriteTexture(&dst, data->_data, data->_size, &layout, &sz);`);
  `cpp/rnwgpu/api/descriptors/Unions.h` (`"r16uint"` → `wgpu::TextureFormat::R16Uint`); `src/animationFrame.ts` (quoted
  in §4); `android/build.gradle`: "it calls the AHardwareBuffer API, from Android 8 (API 26)". `react-native-wgpu` 0.5.17:
  "Shim that re-exports react-native-webgpu under its previous package name".
* S13 `@shopify/react-native-skia` 2.14.0 (npm, 2026-10-01, MIT): `src/skia/types/Image/ColorType.ts` (the enum, listed
  in §4); `src/skia/types/Image/ImageFactory.ts`: `MakeImage(info: ImageInfo, data: SkData, bytesPerRow: number)`.
* S14 `github.com/facebook/react-strict-dom` `main` README: "React Strict DOM (RSD) standardizes the development of
  styled React components for web and native." npm 0.0.55, 2026-01-09, MIT.

## In plain words

React Native runs JavaScript, so it can run some of our page's code. It can run the part that decides: which frames to
ask for, which to keep, which to show next. That is the planner, about 900 lines, and it runs as it is. It cannot run
the parts that lean on the browser's machinery: the page's helper threads (Web Workers), the decoders compiled to
WebAssembly with the processor's vector instructions, the WebGL drawing in a helper thread, and the page's buttons and
layout, which are HTML and CSS. For each there is a stand-in, but each stand-in means new code: the decoders built as
ordinary native code (we have that already in `client/native`), the picture drawn by our own Rust painter or by a
WebGPU library with the shader we already wrote for `client/native`, the screens written again as React Native views,
and our Rust QUIC as the network. About 2 100 more lines keep their logic but lose a browser object each, a thread
helper, a store, a stream.

So React Native is not a way to keep our page with no web view. It is a new app that shares our planner with the
browser's viewer, the same kind of app the earlier React Native trial built, keeping more of our JavaScript than that
trial did. Its gain over the web view: one JavaScript engine instead of two, and a frame's bytes never cross from the
app into a page. Its cost: the screens and the painter exist twice and must be kept matching. All of this is read, not
run; the trial queued after this page is what checks it.
