# React Native running the page's browser side itself, with no web view

*Written 2026-12-26 by the session that took the question, from official documents, package sources and the
release's `client/` at `claude/release-v0` `2c2fc1849`; nothing was built or run. Labels: **source** (quoted, §Sources),
**read** (code read at the version named), **derived** (from what is read), **theory** (reasoned, not checked),
**not found** (looked for, not seen). The trial that checks it is REACT-NATIVE-RUNS-THE-PAGE-TRIAL; its build corrects
this page first where they disagree. Corrected in place 2026-12-26 after its blind review (§Corrections): each changed
cell is marked *corrected*. How React Native works is in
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

**The second** (*derived*; its trial, §11, *measured* the parts it says run, on an emulator and a simulator: they run). Of the 5 274 code lines of `client/`'s product modules
(§1), **767 or 951 run unchanged** (*corrected*: this said 884, then 767 or 738), with stand-ins installed at their runtime's start and
not counted as changes: the planner (`controller.js`, `store.js`, `clock.js`, `presets.js`), the window table
(`voi.js`), in form B the consumer (`consumer.js`), and a few helpers. Of form B's 951, the trial ran 810 unchanged
(`controller.js`, `store.js`, `clock.js`, `depth-cut.js`, `consumer.js`, `voi.js`; *measured*, §11, emulator and
simulator, behaviour only); the rest is *derived*. What else runs depends on where the **plan of asks** runs (§2), so it is counted for
each form (*corrected*: one count was given for a form not drawn):

| form | unchanged | a seam replaced | written anew | dropped for our Rust |
| --- | ---: | ---: | ---: | ---: |
| **A**: the plan of asks in JavaScript, on a second worker runtime (§7, the second drawing) | 767 | 2 006 | 1 568 | 933 |
| **B**: the plan of asks is `client/native`'s, in Rust (§7, the third drawing; the trial's) | 951 | 415 | 1 568 | 2 340 |

A seam replaced means the module keeps its logic and loses a browser object (a `Worker`, a `MessageChannel`, IndexedDB,
OPFS, a `ReadableStream`): in A the downloader, the consumer, the view worker, the cache, the frame session; in B only
the view worker (two lab-only lines rewritten, §11), `view.js` that starts it, and `telemetry.js` (*corrected* by the
trial: the consumer ran unchanged in B, its port the trial's object); the rest of A's is `client/native`'s already. Written anew in both: every screen (the DOM, its styles, its pointer events), the decoder workers and their
WebAssembly, the WebGL2 painter, the WebTransport session. Each of the four engines the page's browser side rests on is missing or not usable
as our code needs it:

| what the page asks | React Native 0.89 with Hermes | what stands in |
| --- | --- | --- |
| Web Workers, transfer of an `ArrayBuffer` | no `Worker` or `MessageChannel` in its setup (S1, *read*); worker runtimes exist in a library, and what crosses between them is "serialized into a byte stream" (S3) | `react-native-worklets` worker runtimes for the logic; the frames' bytes kept in native memory, handed as handles (§2) |
| WebAssembly with SIMD | no `WebAssembly` in the shipped Hermes's globals (S4, *not found*; *corrected*: `main` was read); Hermes's WebAssembly "is an early preview … not yet ready for production use"; not supported: "SIMD", "Threads and shared memory" (S5); our three builds use `-msimd128` (*read*) | the same C and C++ built natively, as `client/native/src/decode.rs` already does (§3) |
| WebGL2 on an `OffscreenCanvas` in a worker | none in React Native (S1, *read*) | `react-native-webgpu` with our WGSL from `client/native/src/paint.wgsl`, or our Rust wgpu painter (§4) |
| the DOM, CSS, pointer events | React Native's own views; DOM-like nodes over them, no `document.createElement` (*read*, S1) | the screens written in React Native (§5) |
| WebTransport | none (*WA* O34) | our Rust session as a native module (§6) |

So React Native does not make **our page** the whole app; it makes **our planner** part of a new app, and runs it on a
worker thread beside the screens. What that gives over route A: one JavaScript engine in the app instead of a web
view's beside React Native's, and no link a frame crosses (§7). What it costs: every screen, the decoders' glue and the
painter written again and kept in step with the browser's for good (§8).

## 1. Our modules, one by one

Code lines without comments or blank lines, at `2c2fc1849`. The checks, the lab's harnesses (`*-check.mjs`,
`paint/cells.mjs`, `native.mjs`, `window.mjs`, `reference.js`, `opfs-stand-in.mjs`) and the tests are left out.
"Unchanged" means our file needs nothing beyond what **the runtime it runs on** gives, and the stand-ins named below,
each a line installed at that runtime's start, not a change to our file, as `react-native-app.md` R1 counted its two
(*corrected*: this measured every module against React Native's own setup, which the planner's runtime does not run).
Two runtimes are meant:

* **React Native's runtime** (the screens and what they import: `pair.js`, `slider.js`, `presets.js`): its setup's
  timers, `requestAnimationFrame`, `performance` (with `timeOrigin`), `fetch`, `URL`, `WebSocket`, `structuredClone`
  (S1).
* **A `react-native-worklets` 0.15 worker runtime** (the planner and the view worker's code, §2): what worklets
  installs there (*read*, S15): `performance` with `now` alone ("`jsi::Object performance(rt);
  performance.setProperty(rt, "now", …)`"); `setTimeout` and `requestAnimationFrame` (its `runLoop/workletRuntime`);
  and in Bundle Mode `installNetworking()`'s `XMLHttpRequest`, `Blob`, `FileReader`, `FormData`, `DOMException`,
  `AbortController`, `AbortSignal`, `WebSocket` and `whatwg-fetch`. No `performance.timeOrigin`, no `structuredClone`,
  no `URL`.

Both are the Hermes React Native 0.89.1 ships, `hermes-v260318099.0.9` (`sdks/.hermesv1version`, S4): classes and
"Public and Private Instance Fields" it supports itself; ES modules it excludes, and Metro bundles them (S2); its
`Promise` has `withResolvers`; it has **no `TextEncoder` and no `TextDecoder`** (S6) (*corrected*: Hermes `main` was
read). **The stand-ins** (*derived* from the rows below): on React Native's runtime `TextEncoder` (`dial-link.js`); on
the worker runtime `performance.timeOrigin` (`clock.js`), `structuredClone` (`consumer.js`), in form A `TextEncoder` and `TextDecoder` (`cache.js`, `wire.ts`); and
`Promise.withResolvers` (`store.js`, `view-worker.js`) only if the runtime's `Promise` is not Hermes's own (**not read**;
R1 needed it on React Native 0.81.6). A row's verdict for the browser call is *read* from the code; the React Native
side from the source named.

| module | lines | what it asks of the browser | in React Native | verdict |
| --- | ---: | --- | --- | --- |
| `view/controller.js` | 409 | nothing but `clock.js`, `store.js`, `depth-cut.js` | runs: the same file ran in [`react-native-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-trial-react-native/docs/native/evidence/react-native-app.md) on React Native's runtime "untouched … with at most two stand-ins", and "both stand-ins needed, as predicted (`performance.timeOrigin`, `Promise.withResolvers` absent)" (R1, *measured* there, React Native 0.81.6, an older tip); here on a worker runtime (*corrected*: its stand-ins were left out) | unchanged, with `clock.js`'s stand-in |
| `view/store.js` | 95 | `Promise.withResolvers` | Hermes's `Promise` has it (S4); R1's stand-in if the runtime's `Promise` is not Hermes's (**not read**) | unchanged |
| `view/clock.js` | 35 | `performance.timeOrigin`, `performance.now` | on the worker runtime `now` alone (S15): `now()` is `NaN` without a stand-in (*derived*; *corrected*: this cited React Native's setup) | unchanged, with a stand-in `performance.timeOrigin` |
| `view/presets.js` | 29 | `localStorage`, as the default of a parameter (`presets.js:19,28,37`) | none on React Native's runtime (S1); the store is a parameter and a missing one is caught, so the device's choice is forgotten (*read*; *corrected*: this said nothing) | unchanged; a store passed in keeps the choice |
| `decode/depth-cut.js` | 2 | nothing | — | unchanged |
| `decode/frame-buffer.js`, `av1-probe.js` | 8 | `SharedArrayBuffer` only under a lab option | imported only by the decoder glue (`decoder.js`, `htj2k.js`, `av1*.js`, *read*), which §3 makes native | dropped (*corrected*: counted unchanged) |
| `decode/av1-payload.js`, `av1-frame.js` | 189 | nothing | imported only by `av1.js`, `av1-dav1d.js`, `av1-webcodecs.js` (*read*); `client/native/src/decode.rs` takes the "AV1 payload through dav1d" (*read*) | dropped (*corrected*: counted unchanged; found while fixing) |
| `paint/voi.js` | 56 | nothing | runs where the paint is called from JavaScript (§4); not with our Rust painter | unchanged |
| `viewer/pair.js`, `slider.js` | 61 | `URL` | `polyfillGlobal('URL', …)` (S1) | unchanged |
| `view/view-worker.js` | 121 | `onmessage`, `postMessage`, the painter's module | a worker runtime's `scheduleOnRuntime` (S3); the painter swapped (§4) | changed: two lab-only lines rewritten when bundled, its painter import resolved to ours, its text otherwise as it is (*corrected* by the trial, §11: "changed: its messages and its painter") |
| `view/view.js` | 141 | `new Worker`, `transferControlToOffscreen`, `MessageChannel` | none of the three (S1) | changed: starts runtimes, hands a surface's id |
| `transport/consumer.js` | 213 | a worker's port, `document`'s visibility and `pageshow`, `structuredClone` (`consumer.js:205`) | no port; the app's state from `AppState` (*theory*); no `structuredClone` on the worker runtime (S15) | unchanged, with a stand-in `structuredClone` (*corrected* by the trial, §11: "changed: its port and its page watch"; a port is any object with `postMessage` and `onmessage`, and the page watch returns at once with no `document`); form A, not run, still counts it changed |
| `transport/downloader.js` | 890 | `new Worker` for each decoder, `MessageChannel`, IndexedDB, `navigator.connection`, `online` events, `import(url)` of the carrier | none of them (S1); Metro bundles modules when it builds, so a carrier named by URL at run time cannot be imported (*theory*) | changed: decoders by native call, a key-value store, the system's network events, the carrier a module of the bundle |
| `transport/cache.js` | 91 | OPFS (`navigator.storage.getDirectory`), the WebAssembly hasher, `TextEncoder` (`cache.js:23`) | no OPFS; its `root` seam takes a stand-in (*read*); a file-system module behind it; no `TextEncoder` (S6) | changed: its root and its hasher; a stand-in `TextEncoder` (*corrected*: not named) |
| `transport/ts/frame-session.ts` | 278 | a `ReadableStream` reader | none in its setup (S1); `fetch` without streams (*WA* O35) | changed: fed by a carrier that hands frames (our Rust frames them already) |
| `transport/ts/wire.ts` | 29 | `TextEncoder`, `TextDecoder` (`wire.ts:9,10`) | neither in the shipped Hermes (S6) | unchanged, with both stand-ins (*corrected*: changed, `TextEncoder` given as present); dropped in form B |
| `transport/ts/ws-session.ts` | 56 | `WebSocket`, a `ReadableStream` | `WebSocket` with `binaryType` `'arraybuffer'` (*WA* O33); no stream | changed: the stream |
| `decode/htj2k.js` | 63 | the WebAssembly module | §3 | changed: `finish` kept, the decode a native call |
| `viewer/dial-link.js` | 51 | `URL`, `TextEncoder` (`dial-link.js:18`) | `URL` yes (S1); no `TextEncoder` in the shipped Hermes (S6) | unchanged, with a stand-in `TextEncoder` (*corrected*: "changed at most by a polyfill") |
| `viewer/telemetry.js` | 153 | `localStorage`, a `Blob` download, `navigator` | `Blob` yes (S1); no `localStorage`; a download is a share sheet (*theory*) | changed: its store and its download |
| `decode/decoder.js` | 79 | a module worker, `postMessage` with transfer | §2, §3 | anew: a native decoder thread |
| `decode/wasm-glue.js`, `xxh3.js` | 59 | `WebAssembly`, `fetch`, `crypto.subtle` | §3 | anew: native (`xxhash-rust` in `client/native`) |
| `decode/av1.js`, `av1-webcodecs.js`, `av1-dav1d.js` | 231 | `VideoDecoder`, dav1d in WebAssembly | no WebCodecs (S1) | anew: dav1d native, as `client/native/src/decode.rs` |
| `paint/paint-worker.js` | 235 | WebGL2 on an `OffscreenCanvas`, `R16UI` textures, GLSL ES 3.00 | §4 | anew |
| `transport/ts/session.ts` | 94 | WebTransport | none (*WA* O34) | anew: our Rust (§6) |
| `viewer/viewer.js`, `touch.js`, `screen.js`, `strip.js`, `list.js`, `fullscreen.js`, `head.js` | 870 | the DOM (33 `document` uses in `viewer.js`), CSS, pointer events, `ResizeObserver`, `matchMedia`, `location`, `history` | React Native's views and its own pointer events (S1, *read*: `PointerEvent` sources present); no HTML or CSS (§5) | anew |
| `transport/wasm/` | 736 | wasm-bindgen over the browser's WebTransport | not needed | dropped for the Rust session |

Sums (*derived*), form A: unchanged 767, changed 2 006, anew 1 568, dropped 933 (*corrected*: 884, 2 086, 1 568, 736;
the AV1 payload's reader and two decoder helpers, 197, are dropped, `dial-link.js` and `wire.ts`, 80, need only
stand-ins). Form B drops besides `downloader.js`, `cache.js`, `frame-session.ts`, `wire.ts`, `ws-session.ts` and
`htj2k.js` (1 407): unchanged 951, changed 415, anew 1 568, dropped 2 340 (*corrected* by the trial: 738 and 628,
`consumer.js`'s 213 counted changed), as `react-native-app.md` found ("Not run:
`downloader.js`, `consumer.js`, `cache.js` … because the bytes stay in Rust"; there `App.js`'s event pump stood in for
`consumer.js`, which here is kept as it is). Not comparable with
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
needs JavaScript. The downloader's plan either runs on a second worker runtime over the Rust session (**form A**,
`downloader.js` changed) or is `client/native`'s, in Rust, as `react-native-app.md` did (**form B**). The first keeps one
plan for both clients; the second has no JavaScript on a frame's way at all. §1 counts each; §7 draws each.

## 3. The decoder

| way | how it runs on Android | on iPhone | our builds as they are | state |
| --- | --- | --- | --- | --- |
| Hermes's own WebAssembly | "executed by the same interpreter" as Hermes bytecode (S5) | the same: interpreted | **no**: "What's not yet supported: SIMD, Threads and shared memory" (S5); all three of ours are built with `-msimd128` (`decode/wasm/build/inside.sh`, *read*) | "an early preview … not yet ready for production use" (S5); no `WebAssembly` among the globals of the Hermes React Native 0.89.1 ships (S4, *not found*; *corrected*: "**not read**") |
| Polygen (Callstack, `@callstack/polygen` 0.2.1, 2025-03-20) | compiled ahead of time to C: "It uses the wonderful `wasm2c` tool to generate C code from every `WebAssembly` module" (S8) | the same, "where JIT compilation is not allowed" (S8) | **not as built**: "Threads 🟥" (S8); our OpenJPH build uses `-fexceptions` and `--bind` (`inside.sh:47`, *read*): Emscripten's JavaScript-based exceptions and Embind's glue, which expect a browser's or Node's JavaScript around the module (*theory* from Emscripten's flags), not the WebAssembly exception-handling proposal that Polygen's "Exceptions 🟥" marks (*corrected*: that cell was read as ours); SIMD is not in Polygen's table (*not found*) | "still under active development … use at your own risk" (S8); no release since 2025-03-20 |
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
reference by `client/paint/native.mjs` (*read*), with one exception: `paint-worker.js:70` paints 8-bit signed samples
(`R8I`), which `paint.rs:181` refuses ("`(1..=8, false, 1 | 3)`", "`(9..=16, _, 1)`", else "are not painted"; *read*;
*corrected*: given as the same contract).

| way | 16-bit samples | our shader | on which thread | a frame's upload | state |
| --- | --- | --- | --- | --- | --- |
| `expo-gl` 58.0.4 (2026-10-31) | `texStorage2D` and `texSubImage2D` are there (S10, *read*); `R16UI` is OpenGL ES 3.0's (*theory*) | GLSL nearly as is; `getContext` and the canvas change | the JS thread, or the UI runtime with `enableExperimentalWorkletSupport` (S10); not a worker runtime of ours (**not documented**) | **copied**: `std::vector<uint8_t> vec = rawTypedArray(...)`, then the GL call in a later batch (S10, *read*) | on iOS an `EAGLContext` of OpenGL ES 3 (S10, *read*), which Apple has deprecated since iOS 12.0 (S11) |
| **`react-native-webgpu`** 0.30.0 (2026-12-21, Dawn; the old name `react-native-wgpu` is now a shim, S12) | `r16uint` maps to `wgpu::TextureFormat::R16Uint` (S12, *read*) | our WGSL from `paint.wgsl`, the calls around it written in JavaScript | the JS thread or a worker runtime: "On a worklet runtime of your own, the runtime waits on its thread for the next frame of the display (the rest of the current frame at most), then runs them. Nothing else runs on the runtime during that wait." (S12): on the planner's runtime the consumer's messages wait behind each frame (*derived*; *corrected*: the quote stopped before its second sentence); its own `devDependencies` pin `react-native-worklets` 0.13.1, peer `>=0.7.2`: with 0.15 **not documented** | `WriteTexture(&dst, data->_data, data->_size, …)`: the `ArrayBuffer`'s own pointer to Dawn (S12, *read*), which stages it (*theory*) | Android 8 (API 26) and up: "it calls the AHardwareBuffer API" (S12) |
| Skia (`@shopify/react-native-skia` 2.14.0, 2026-10-01) | **no 16-bit grey**: its `ColorType` has `Alpha_8`, `Gray_8`, the 8-bit colours, the 10-bit ones, half floats and `RGBA_F32`, "pixel using C float for red, green, blue, alpha; in 128-bit word" (S13, *read*); a half float holds integers exactly to 2 048 only, a float every 16-bit integer (its 24-bit significand; *theory*) | rewritten in SkSL, over `RGBA_F32` or over two 8-bit channels | its own | an `SkImage` from `SkData` (S13): over `RGBA_F32`, 16 bytes a pixel for 2 needed, **8×** the upload (*derived*) | possible at 8× the upload, or with both bytes split and joined in the shader (*derived*; *corrected*: "rules itself out") |
| **our Rust wgpu painter in the native module** | `R16Uint` (*read*) | `paint.wgsl` as it is | its own thread, as `client/native/src/window.rs` paints | none in JavaScript | ours; ran in `react-native-app.md` on its call thread (*measured* there) |

**The picture is not our page's**: every way rewrites `paint-worker.js`. The nearest to our code is `expo-gl`, which
keeps the GLSL but copies each upload and sits on a deprecated iOS API. The one with the fewest new lines is our own
wgpu painter, which needs no JavaScript per frame; `react-native-webgpu` is the way if the paint must be called from
the planner's runtime, with our WGSL, at the cost of the runtime's wait for each display frame (*derived*).

## 5. The controls

The page's screens are HTML, CSS and DOM calls (`viewer.js` alone: 33 uses of `document`, 23 listeners, 15
`addEventListener` and 8 `on…=` (*corrected*: 15), `matchMedia`, `ResizeObserver`, `location`; *read*), and the HTML
files' own markup and style, not counted in §1's 1 568: `index.html` 134 lines, 89 of them between its `<style>` tags,
`list.html` 46, 24 of them style (*read*, `wc -l`). React Native draws its own views; 0.89.1 installs DOM-like nodes over them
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

## 7. A frame's way, three drawings

With a web view (route A, as `shell-react-native.md` builds it; *read* from `client/`):

```
app process                         web view's web process                                 GPU process
socket → Rust QUIC ─ link ─→ downloader worker ─(transfer)→ decoder worker (WASM)
                                                               └─(port, transfer)→ view worker: store → WebGL2 ─→ compositor
React Native's JS thread: the app around    main thread: the page's screens
```

With no web view, **form A**: the plan of asks in JavaScript (*theory*; *corrected*: this form was counted and not
drawn):

```
app process only
socket → Rust QUIC (tokio) → coded frame (native, an owning ArrayBuffer)
             ▲ asks                 │ handle (no copy)
             │                      ▼
worker runtime 2: downloader, cache (its writes, by handle, to a file module) ── decode(handle) ──→ decoder thread (native)
             ▲ wants                │ index, state (copied, small)                                        │ pixels (native)
             │                      ▼                                                                     │ handle (no copy)
worker runtime 1: consumer, controller, store (ours) ◀──────────────────────────────────────────────────────┘
             └── paint call ──→ Dawn → surface
React Native's JS thread: the screens ── intents (copied, small) ──→ worker runtime 1 ── events ──→ screens
```

The coded bytes reach runtime 2 as a handle the Rust module owns (S7); the downloader's asks go back to Rust by a native
call; each decoder is a native call that takes the handle; the cache's writes run on runtime 2 and pass the same handle
to a file module. Between the two runtimes only the consumer's wants and the downloader's answers cross, each a copied
Serializable (S3), as today's port carries them (*derived*). In both forms a paint called through `react-native-webgpu`
holds the planner's runtime until the display's next frame, and the consumer's messages wait behind it (§4, *derived*).

With no web view, **form B**: the plan of asks is `client/native`'s (*theory*; the trial's form):

```
app process only
socket → Rust QUIC (tokio) → coded frame (native) → decoder thread (OpenJPH | dav1d, native) → pixels (native)
                                    │ index, state                                             │ handle (no copy)
                                    ▼                                                          ▼
                      worker runtime: consumer, controller, store (ours) ── paint call ──→ wgpu or Dawn → surface
React Native's JS thread: the screens ── intents (copied, small) ──→ worker runtime ── events ──→ screens
```

Copies of a frame in either form (*derived*): 0–1 from quinn's reassembly to the decoder (*WA* §5.7), one write of the
pixels, one upload to the GPU (staged by wgpu or Dawn, *theory*); none into or between JavaScript runtimes. With the
web view, the link adds its own (*WA* §5.1 to §5.6), and the web view's engine sits beside React Native's.

## 8. What stays shared, what is kept in step

* **Shared with the browser's viewer, the same files** (*derived*): the planner, the window table, the series pairing,
  the dial link, and in B the consumer; 767 lines in form A, 951 in B (*corrected*: 884, with the AV1 payload's reader; then
  B's 738, before the trial ran the consumer unchanged). With the seams of §1
  made injectable in `client/` itself (the downloader given its decoders, store and carrier rather than creating a
  `Worker`, IndexedDB and an `import(url)`), the 2 006 changed lines of form A, or B's 415, become shared too: a
  change to `client/` the browser's viewer would carry and be timed for (*theory*).
* **Kept in step for good**: the screens (two sets), the painter (GLSL in the page, WGSL in the app: already two since
  `client/native`), the decoders' glue (WebAssembly and native), the carriers (WebTransport and Rust). Each pair is held
  to one contract by a check that exists for the painter (`paint/native.mjs`) and the frames (the digests), and not for
  the screens (*read*).

## 9. The smallest trial that would refute it

A React Native 0.89 app on the Android emulator and the iOS simulator, no web view in it: `react-native-worklets` 0.15
in Bundle Mode; one worker runtime running `view-worker.js`, `consumer.js`, `controller.js`, `store.js` from `client/`;
`client/native`'s session and decoders as one Nitro module; the paint by `react-native-webgpu` with `paint.wgsl`. A
56-frame series filled, stepped and played; each frame's hash equal to the server's; painted equal to decoded. **This
page is refuted** if any of `controller.js`, `store.js` or `clock.js` must change to run on the worker runtime, if
`consumer.js` or `view-worker.js` must change beyond its seams, or if the runtime needs a stand-in beyond §1's
(`performance.timeOrigin`, `structuredClone`, `Promise.withResolvers` if absent), each counted as
`react-native-app.md` R1 counted its two (*corrected*: stand-ins were not counted, and `presets.js`, which runs on React
Native's runtime, was named); if a frame's bytes reach that runtime only by a copy (the module's count of copies above zero); or if an
`R16Uint` frame painted through `react-native-webgpu` differs from the decoded frame. Behaviour only: no time from an
emulator or a simulator is a phone's.

## 10. The trial, pre-registered (2026-12-26, by the session that builds it)

*Written and pushed before the first counted run; the run that follows cites this commit.* The app is
[`lab/shells/react-native-page/`](../../../lab/shells/react-native-page/): React Native 0.89.1 (Hermes from
`hermes-compiler` 260318099.0.9), `react-native-worklets` 0.15.0 in Bundle Mode, Nitro 0.37.2, `react-native-webgpu`
0.30.0 (Dawn); no web view, no Expo. (*Corrected* 2026-12-26 22:05 UTC, before any counted run: the first builds took
`react-native-webgpu` 0.5.17 by mistake, a July release, read from the `react-native-wgpu` shim's version; on React Native
0.89.1 it ended the app's process at its first `requestAdapter`, on both systems.) It takes `client/`'s JavaScript as the release has it (`claude/release-v0`
`2c2fc1849`, checked out over the branch's by the workflow) and runs it on **one worker runtime**:
`view/view-worker.js` and what it imports (`controller.js`, `store.js`, `clock.js`, `depth-cut.js`,
`transport/consumer.js`, `paint/voi.js`). **Written anew** for the trial: the worker's scope (`view-scope.js`: the
globals a browser worker has and the runtime lacks, each named in the rows as `missing`; the downloader's side of the
consumer's port over the native object), the page's View role (`App.js`, `worker-scope.js`), a WebGPU painter
(`painter.js`, taking `client/native/src/paint.wgsl` as it is) to which Metro resolves view-worker's painter import, and
one Nitro C++ object over a Rust core (`client/native`'s session and decoder, as `lab/rn-app/core`). Metro refuses
`import(x)` of a name known at run time outside `node_modules` (`metro-transform-worker`, `getDynamicDepsBehavior`), so
view-worker's two lab-only `import(lab.settle)` and `import(lab.check)` are rewritten at bundle time
(`transformer.js`): a change, counted as one. The downloader's plan of asks stays in Rust (§2's second form).

One launch makes five runs in turn, each on a fresh worker runtime and session: the counted run, then one mutant per
check, which must fail it. The workflow `react-native-page.yml` runs two launches per system.

| check | holds when (the counted run) | its mutant, which must fail it |
| --- | --- | --- |
| C1 the files | every `client/` file in the bundle (its source map) equals `2c2fc1849`'s, and none of the seven the page says run unchanged is swapped by `metro.config.js`'s `SWAPPED` or rewritten by `transformer.js`'s `REWRITES` (both read from those files), each in the bundle (*corrected* 2026-12-27, after the blind review: the first form read the files alone, and a rewrite at bundle time passed it) | one line appended to `controller.js`; one rewrite of `controller.js` added to `REWRITES` (the second added 2026-12-27) |
| C2 the socket | Android: a UDP socket of the app's uid held by the app's process (inode under `/proc/<pid>/fd`), and that uid's received bytes above 0 across the launch: its untagged rows in `dumpsys netstats detail`, read before the launch and at the hold, each polled and read again until the uid's history is listed, a reading never listed written `unread` and failing the check, except before the first launch since the install, when the uid has no history and is taken as 0 (*corrected* 2026-12-27, after the blind review: the first form read the rows at the hold alone, cumulative over the launches, and a history not listed read as 0); iOS: a UDP port the app's process holds is the source port of the packets the loopback carried to the server | the same check against `zygote64` or the simulator's `SpringBoard` (*corrected* at `efbb5e343`, before the counted run: `launchd_sim`; the commit gives no reason, *read*) |
| C3 the visit | 56 of 56 filled; each of the 56 stepped and shown; played at 10 fps for 3 s, at least 15 shown, in order | the port drops every want |
| C4 the hash | for 56 of 56, XXH3-64 over the buffer the worker holds equals the server's digest | one byte of each frame flipped in Rust after its own check |
| C5 no copy | for 56 of 56, the buffer the worker hands back is, by its address, one the C++ object lent from Rust's memory and has not had back (*corrected* after the first full run, 06cd5cf79: the first form compared with the frame Rust held at the check, which a second delivery of that frame replaces; that run's 2 of 56 is reported in the results) | the C++ object copies each frame into a new buffer |
| C6 the paint | for 56 of 56, the frame drawn by `paint.wgsl` at 1:1 and read back equals the window table at each sample, every pixel | the shader adds one to every table lookup |
| C7 no web view (read) | no web view class or library in the APK's files, no WebKit in the iOS binary's links | none: read, not checked |

**Predictions** (*theory*): C1 to C6 hold on both systems; the runtime lacks `performance.timeOrigin` and
`structuredClone` (review B1) and has `Promise.withResolvers` (Hermes V1). **Refuted** as §9 says: `controller.js`,
`store.js` or `clock.js` must change, or `consumer.js` or `view-worker.js` beyond its seams (C1; the two rewritten lines
are a lab option's, counted, not a seam); a stand-in beyond §1's is needed (`missing`); a frame reaches the runtime by a
copy (C5); or the painted frame differs (C6).

| outcome, per system | leads to |
| --- | --- |
| all hold | the page's answer stands there; §1's verdicts corrected to what ran: React Native runs our planner and its consumer, not the browser side |
| C1, C5 or C6 fails | the page refuted on that point, its cause named |
| the app cannot be built or booted | nothing learnt on that system, its cause named; the other is still delivered |

Fixtures and limits: the demo's `dbts_a1` (56 HTJ2K frames, `scripts/demo-series.sh`), served by `series-server
--raw-quic` on the runner; GitHub's `ubuntu-24.04` with the Android 36 `google_apis` x86_64 image under
`swiftshader_indirect`, and `macos-15` with its newest Xcode and iOS runtime. Behaviour only: no time from an emulator
or a simulator is a phone's. One series; no screens or controls (§5) are built; nothing on a phone.

## 11. Results (2026-12-26, run as §10 registers it)

**Runs.** The protocol was pushed at `70e6fffa2` before any run. The counted run is workflow run 52020444626 at
`334706678`, both systems, two launches each, every launch the counted run and its four mutants; its raw rows are in
[`react-native-runs-the-page/run-52020444626-334706678/`](react-native-runs-the-page/run-52020444626-334706678/). The
first full run, 52015946694 at `06cd5cf79` (Android only reached the end; rows in
[`run-52015946694-06cd5cf79/`](react-native-runs-the-page/run-52015946694-06cd5cf79/)), gave the same verdicts but C5,
2 of 56, from the check's first form (§10's correction). Every build before them is in §11's list of what the build
corrected; none reached a visit. **Behaviour only** (*measured* on GitHub's runners: the Android 36 `google_apis`
x86_64 image under SwiftShader's Vulkan; an iPhone 11 simulator on iOS 26.2, Xcode 26.3, Metal): no time here is a phone's.

| check | Android, launch 1 / 2 | iOS, launch 1 / 2 | its mutant |
| --- | --- | --- | --- |
| C1 the files | the 8 `client/` files in the bundle equal `2c2fc1849`'s (`unchanged.jsonl`, checked once, in the Android job; §10's first form, blind to the bundler's tables: the corrected form's run is below) | the same tree, checked out the same way | fails: `controller.js` named changed |
| C1 the runtime | view-worker.js and its imports loaded on the worker runtime, its own thread; `missing`: `performance.timeOrigin`, `structuredClone` | the same | — |
| C2 the socket | the app's process holds its uid's one UDP socket; the uid received 70.7 MB by launch 1's hold (the series is 67.8 MB coded: 1.04×); launch 2's reading is cumulative over launch 1's five runs, not its fill's (*corrected* 2026-12-27: the cell stood under both launches) | the app's UDP port (58001, 57406) is the source port of the packets to the server | fails: `zygote64` holds none; `SpringBoard` holds no such port |
| C3 the visit | 56 of 56 filled; 56 stepped; 31 shown in 3 s at 10 fps, in order | 56; 56; 30 | fails: nothing filled |
| C4 the hash | 56 of 56 equal to the server's | 56 of 56 | fails: 0 of 56 |
| C5 no copy | 56 of 56 lent buffers | 56 of 56 | fails: 0 of 56 |
| C6 the paint | 56 of 56 equal at every sample, max \|Δ\| 0 | 56 of 56, max \|Δ\| 0 | fails: 0 of 56, max \|Δ\| 1 |
| C7 no web view (*read*) | no web view library in the APK's file list (`apk-files.txt`); its classes not read | no WebKit in the binary's links (`app-links.txt`) | — |

**A waste found** (*measured*): every frame was **delivered about 4 times** (224, 224, 224, 209 deliveries in the four
counted runs). The server's log shows each session ending idle by timeout after the fill, about 32 s apart, and the
next one asking the whole series again: `client/native`'s `sessions` dials again with the view's last want, which the
page's store does not resend as frames arrive. The trial's core now drops what it holds from that want
(`e0e8a17df`), and the fix where it belongs, in `sessions`, is queued. Run 52024681096 at `e0e8a17df`, both systems,
two launches each ([rows](react-native-runs-the-page/run-52024681096-e0e8a17df/)): **56 deliveries for 56 frames**
in every counted run, 71.1 MB received by Android's hold for the 67.8 MB series (1.05×), and every check and mutant as
in the table.

**What the build corrected** (each a change from §1 to §10, *measured* by the build or the run):

* `consumer.js` **ran unchanged**, not "changed: its port and its page watch": a port is any object with
  `postMessage` and `onmessage`, and the page watch returns at once with no `document`.
* `view-worker.js` **ran with two lines rewritten**, not "changed: its messages and its painter": the worker's scope
  gives it `postMessage` and `onmessage` as a browser worker has them, and its painter import is resolved to ours by
  Metro, its text untouched. The two lines are lab options' `import(lab.settle)` and `import(lab.check)`, which Metro
  refuses outside `node_modules`.
* Bundle Mode gives a worklet the app's relative imports **only when the app's path is listed** in the plugin's
  `importForwarding.relativePaths`; without it the worker runtime aborts ("Tried to synchronously call a Remote
  Function"). §2's "load there as they are" holds with that one setting.
* `react-native-webgpu` 0.30.0 needs Android 26 or later (`AHardwareBuffer`), and on iOS two of its headers,
  `ArrayBuffer.h` and `Promise.h`, are found after React Native 0.89.1's prebuilt headers of the same names: the
  workflow names its own by path (`ios/patch-webgpu.sh`). Its device and canvas context cross to the worker runtime
  and paint there; `mapAsync` settles there.
* The decoders' library has no SONAME, so the C++ object links it by name (`IMPORTED_NO_SONAME`).

**The list the brief asks for**, `client/` as the release has it:

* **Ran unchanged**, byte for byte: `view/controller.js`, `view/store.js`, `view/clock.js`, `decode/depth-cut.js`,
  `transport/consumer.js`, `paint/voi.js`, and `native/src/paint.wgsl`; on the runtime, two stand-ins
  (`performance.timeOrigin`, `structuredClone`), as §1 counts them.
* **Ran changed**: `view/view-worker.js`, two lab-only lines rewritten at bundle time, its painter import resolved to ours.
* **Replaced by a stand-in** (*corrected* 2026-12-27, after the blind review: not listed, and `metro.config.js` said the
  painter was the only module swapped): `decode/wasm-glue.js`, which `controller.js` imports for its ledger's hash and
  this trial never calls; Metro resolves it to the app's `wasm-glue.js` (3 lines), whose one export throws, because the
  WebAssembly hasher has no engine here (§3). C1 now names every swapped and rewritten file from the two tables.
* **Written anew** (code lines, *read*): the worker's scope and the downloader's port (`view-scope.js`, 92;
  `worker-scope.js`, 22), the WebGPU painter (`painter.js`, 137, of which the trial's checks are 37), the page's View
  role with the trial's visit (`App.js`, 147), the native object (C++ 78, its spec 14) and its Rust core (173), the
  bundler's settings (45), and the entry, the runtime's globals and the worker's entry (`index.js` 4, `rn-globals.js` 1,
  `view-worker-entry.js` 2; *corrected* 2026-12-27: not counted). The Rust core links `client/native` as the branch has it,
  which carries the client socket's receive buffer (37 lines added in `transport.rs` and `Cargo.toml`, *read*); the JavaScript is the release's. Not built: the screens (§5), the decoder glue (native here, as §3 says).

**Rerun after the blind review (2026-12-27, run as §10's corrected C1 and C2 register it).** Workflow run 52060426233
at `fdc289a94`, both systems, two launches each, every launch the counted run and its four mutants; the same fixtures
(the Android 36 `google_apis` x86_64 image under SwiftShader's Vulkan, emulator 37.3.10.0; an iPhone 11 simulator on
iOS 26.2); its rows in [`run-52060426233-fdc289a94/`](react-native-runs-the-page/run-52060426233-fdc289a94/), the
verdicts recomputed from them byte for byte. *Measured*, behaviour only:

* **C1** holds: the 8 `client/` files in the bundle equal `2c2fc1849`'s; swapped `paint/paint-worker.js` and
  `decode/wasm-glue.js`, rewritten `view/view-worker.js`, none of them among the seven the page says run unchanged.
  Both mutants fail it: the appended line names `controller.js` changed, the added rewrite names it rewritten.
* **C2** holds in both Android launches: the app's process holds its uid's UDP socket, and the uid received
  70.76 MB in launch 1 (no history before it, the first since the install) and 70.74 MB in launch 2 (283.04 MB before,
  353.78 MB at the hold), for the 67.8 MB series: 1.04× each. Each hold was listed at its first reading, so the retry
  that the review's failing launch called for was not exercised here; one run of two Android launches, against the
  review's 1 failure in 6. iOS: the app's port is the packets' source port (49288, 51443). `zygote64` and
  `SpringBoard` hold none.
* **C1 runtime, C3 to C6** as before: `missing` `performance.timeOrigin` and `structuredClone`; 56 of 56 filled,
  56 deliveries for 56 frames, 31, 31, 31 and 30 shown in 3 s at 10 fps in order; 56 of 56 hashes equal, lent, and
  painted with max |Δ| 0; every mutant fails its check (0 filled; 0 of 56 equal; 0 of 56 lent; max |Δ| 1).

**Verdict, scoped.** On one Android emulator image and one iOS simulator, with one 56-frame HTJ2K series: React Native
0.89.1 runs the page's planner and its consumer **unchanged** on a worker runtime, a frame reaches that runtime from
Rust's memory **with no copy**, and `paint.wgsl` through `react-native-webgpu` paints it **equal to the decoded
frame**. §9 is not refuted on any count. React Native's class in the owner's table: **runs our planner, not the
browser side** — a new app that shares the page's planning code, its screens and painter kept apart. Not shown: a
phone, any time, memory, the screens, a series of another kind.

## Fixtures and limits

`client/` at `claude/release-v0` `2c2fc1849`; line counts by `grep -v` of blank and comment lines, so a line holding
code and a trailing comment counts as code. React Native 0.89.1's setup read from its npm package; the libraries'
sources from their npm packages at the versions named; documents fetched 2026-12-26 UTC. §1 to §9: nothing built or run; the trial's fixtures are §10's and its
results §11's (*corrected* 2026-12-27: "Nothing built or run; no phone, emulator or simulator" stood for the whole
page). Android's C2 ties the app's UDP socket and its uid's received bytes, every protocol's, not the bytes to that
socket; iOS's ties the packets' source port. The Hermes React Native 0.89.1 ships read at its tag `hermes-v260318099.0.9`
(*corrected*: "**not read**"); which `Promise` a worker runtime holds, Hermes's own or a polyfill, **not read**; the
worker runtime's globals read from `react-native-worklets` 0.15.0's package, not seen running. GitHub's API was not reachable from this session for the libraries' repositories;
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
* S4 the Hermes React Native 0.89.1 ships: `react-native` 0.89.1's `sdks/.hermesv1version`, `hermes-v260318099.0.9`
  (`package.json`: `"hermes-compiler": "260318099.0.9"`); at that tag (`raw.githubusercontent.com/facebook/hermes/<tag>/…`),
  `doc/Features.md` under "Supported ECMAScript Features": "Classes (Basic syntax: `class`, `extends`, `static` methods,
  `super`, `constructor`)", "Public and Private Instance Fields (… `#privateField = 2;`)"; under "Intentionally Excluded
  / De-prioritized Features": "ES Modules (`import`/`export`): Hermes **does not** currently provide a runtime module
  loader"; `lib/InternalJavaScript/01-Promise.js`: `core.withResolvers = function () {`; `lib/VM/JSLib/GlobalObject.cpp`:
  no `TextEncoder`, `TextDecoder`, `structuredClone` or `WebAssembly` named (*not found*). *Corrected*: this read
  Hermes `main`'s `doc/Features.md` ("In Progress … ES modules"; "Planned … Classes").
* S5 `tmikov.blogspot.com/2026/02/webassembly-comes-to-hermes_01829874520.html` (a Hermes developer's blog, 2026-02-17,
  not the project's docs): "A standard .wasm binary … can be loaded into Hermes at runtime, or compiled ahead of time
  into Hermes bytecode (.hbc) … executed by the same interpreter"; "This is an early preview. We are focusing on
  correctness first, not performance. Wasm support is not yet ready for production use."; "What's not yet supported:
  SIMD Threads and shared memory Performance optimizations".
* S6 at Hermes's tag `hermes-v260318099.0.9`: `lib/VM/JSLib/TextEncoder.cpp` and `…/TextDecoder.cpp` both HTTP 404;
  at `main`, `TextEncoder.cpp` HTTP 200 and `TextDecoder.cpp` 404 (*corrected*: only `main` was read).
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
  in §4, both sentences); `package.json`: `devDependencies` `"react-native-worklets": "0.13.1"`, `peerDependencies`
  `"react-native-worklets": ">=0.7.2"`; `android/build.gradle`: "it calls the AHardwareBuffer API, from Android 8 (API
  26)". `react-native-wgpu` 0.5.17:
  "Shim that re-exports react-native-webgpu under its previous package name".
* S13 `@shopify/react-native-skia` 2.14.0 (npm, 2026-10-01, MIT): `src/skia/types/Image/ColorType.ts` (the enum, listed
  in §4; `RGBA_F32, // pixel using C float for red, green, blue, alpha; in 128-bit word`); `src/skia/types/Image/ImageFactory.ts`: `MakeImage(info: ImageInfo, data: SkData, bytesPerRow: number)`.
* S14 `github.com/facebook/react-strict-dom` `main` README: "React Strict DOM (RSD) standardizes the development of
  styled React components for web and native." npm 0.0.55, 2026-01-09, MIT.
* S15 `react-native-worklets` 0.15.0 (npm), the worker runtime's globals: `Common/cpp/worklets/WorkletRuntime/WorkletRuntimeDecorator.cpp`
  (`jsi::Object performance(rt);`, `performance.setProperty(rt, "now", …)`, `rt.global().setProperty(rt, "performance",
  performance);`, no other property of it); `src/initializers/initializers.native.ts` `initializeWorkletRuntime()`: in
  Bundle Mode `installNetworking()` alone; `src/networking/install.ts`: `global.XMLHttpRequest ??= XMLHttpRequest;`, the
  same for `Blob`, `FileReader`, `FormData`, `DOMException`, `AbortController`, `AbortSignal`, `WebSocket`, then
  `require('whatwg-fetch')`; `src/runLoop/workletRuntime/setTimeout.ts` (`globalThis.setTimeout = setTimeoutPolyfill`),
  `…/requestAnimationFramePolyfill.ts` (`globalThis.requestAnimationFrame =`); `WorkletRuntime.cpp`:
  `facebook::hermes::makeHermesRuntime(config)`. No `structuredClone`, `timeOrigin` or `URL` set in `src/` or
  `Common/` (*not found*).

## Corrections (2026-12-26, after the blind review)

| retracted | refuted by | what is true |
| --- | --- | --- |
| "unchanged" measured against React Native's setup for the planner | the planner runs on a worker runtime, whose globals worklets sets (S15) | measured against each module's runtime; stand-ins named and counted (§1, §9) |
| one count (884 / 2 086 / 1 568 / 736) for a form not drawn | §7 drew only the Rust plan of asks | a count and a drawing for each form (§The answer, §1, §7) |
| the AV1 payload's reader and two decoder helpers run unchanged | only the decoder glue imports them, and §3 makes it native (*read*) | dropped, 197 lines |
| Hermes read at `main` | React Native 0.89.1 names its Hermes, `hermes-v260318099.0.9` | read at that tag: no `TextEncoder`, classes and private fields supported (S4, S6) |
| Skia ruled out; one painter contract; the frame wait quoted in part; Polygen's red exceptions read as ours; 15 listeners | the sources in S8, S12, S13, `paint.rs`, `viewer.js` | as §3, §4, §5 now say |

## In plain words

React Native runs JavaScript, so it can run some of our page's code. It can run the part that decides: which frames to
ask for, which to keep, which to show next. That is the planner and a few helpers, about 750 lines, and, when our Rust plans the downloads, the code that
receives frames too, about 950 in all; the trial ran 810 of them as they are, given three or four small stand-ins at its thread's start (a clock's origin, a copy function, text encoding), the
kind the earlier trial also needed. It cannot run
the parts that lean on the browser's machinery: the page's helper threads (Web Workers), the decoders compiled to
WebAssembly with the processor's vector instructions, the WebGL drawing in a helper thread, and the page's buttons and
layout, which are HTML and CSS. For each there is a stand-in, but each stand-in means new code: the decoders built as
ordinary native code (we have that already in `client/native`), the picture drawn by our own Rust painter or by a
WebGPU library with the shader we already wrote for `client/native`, the screens written again as React Native views,
and our Rust QUIC as the network. How much more keeps its logic, losing a browser object each (a thread helper, a
store, a stream), depends on who plans the downloads: about 2 000 lines if our JavaScript does, about 400 if the Rust
in `client/native` does, as in the earlier trial (the code that receives frames, first counted here, ran unchanged).

So React Native is not a way to keep our page with no web view. It is a new app that shares our planner with the
browser's viewer, the same kind of app the earlier React Native trial built, keeping more of our JavaScript than that
trial did. Its gain over the web view: one JavaScript engine instead of two, and a frame's bytes never cross from the
app into a page. Its cost: the screens and the painter exist twice and must be kept matching. This was read first and
then tried (§11): a small React Native app on an Android emulator and an iPhone simulator ran our planner and the code
that receives frames, as the release has them, on a helper thread; took a 56-frame series over our own Rust network
code inside the app; and painted every frame exactly as decoded, with no copy of a frame into JavaScript. Every check
was also broken on purpose and seen to fail. A blind review then found two checks weaker than they read (the files
check could not see a change the bundler makes, and one of Android's network readings came back empty); both were
made strict and the whole trial run again, with the same outcome. The trial also found a waste in our Rust network code: after a quiet
spell it asked for the whole series again, about four times over; the trial's own copy no longer does, and the fix
where it belongs is queued. None of this says how fast or how heavy it is on a phone.
