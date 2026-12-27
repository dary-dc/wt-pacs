# Which of our page's asks does WebF run, read in its source?

*2026-12-26, read; its trial run 2026-12-27, §6.* **WebF** is a web engine of its own built on Flutter: HTML, CSS and the DOM laid out and
painted by Flutter, script in QuickJS, no web view. [`which-toolkits-run-our-page.md`](which-toolkits-run-our-page.md)
(§3.1, §6) found it the one toolkit that runs DOM and CSS itself on both phones, its pages silent on Workers, WebGL and
WebAssembly. **The decision:** which of that page's asks P1 to P10 WebF runs, Android and iPhone apart, read in its
source. Outcomes: **runs the page** (then it is a route of its own, trialled first); **runs the screens, and a Flutter
texture sits in its DOM** (route B's form, our Rust painter under WebF's screens, ranked against route B in the web
view); **runs the screens only** (no Worker, no texture: ranked below route B in the web view); **its licence forbids
our use** (dropped). *Refuted* by its source showing a `Worker`, WebGL2 or `WebAssembly`.

Labels: **read** (a source line or a licence, quoted), **derived** (from what is read), **theory**, **measured** (§6
only, behaviour on an emulator and a simulator).

## The answer

* **WebF runs our screens' HTML and part of their CSS, not our page** (*derived*, §2). It has no `Worker`, no
  `OffscreenCanvas`, no WebGL, no `WebAssembly`, no `VideoDecoder`, no `WebTransport`, no origin private files, no
  IndexedDB, no `crypto`, no `sendBeacon` and no Fullscreen API, on Android and on the iPhone alike. So P2 to P5, most of
  P7 and P8, and P10 do not run; our decoders, our painter and our transport would all be native.
* **Even the screens do not run unchanged.** WebF's Flutter side dispatches touch events, not pointer events, and only
  inside its own `<webf-toucharea>` element (*measured 2026-12-27*, §6), and has no `setPointerCapture`; it has no `<input type="range">`; `env(safe-area-inset-*)` and `@starting-style` are parsed
  but not applied (*read*, §2); `URL.canParse`, `replaceChildren` and `insertCell` are absent. The viewer's entry
  module throws a `ReferenceError` at `viewer.js:59`, `View.boot()`, whose `new Worker` (`view/view.js:25`) finds no
  `Worker`, whatever the link (*derived*): with no `WebTransport`, `head.js:36-38` sets `dialling` false, so the page
  waits for the transport file, which names `wt_url`, and `viewer.js:296` gives `dial: null` without calling `dialOf`.
  (*Corrected 2026-12-26*: this said the first throw was `crypto.randomUUID()` at `viewer.js:96`; line 59 runs first.
  *Corrected 2026-12-27*: this said a dialling link is refused earlier, at `:56`, on `URL.canParse`; `head.js:38`
  refutes it, as no link dials without `WebTransport`.)
* **A Flutter texture can sit in its DOM** as a custom element whose rendering is a Flutter widget (`WidgetElement`,
  *read*). So our Rust painter can draw into a Flutter `Texture` placed among WebF's elements (*theory*: Flutter's
  texture registry, not read here). That is route B's form with a second engine to ship.
* **Bytes from Dart reach its script by a copy** into native memory (*read*, `native_value.dart:315`); native to Dart is
  a view over native memory, no copy (*read*, `native_value.dart:277`). The C++ step into a QuickJS `ArrayBuffer` is in
  the bridge, shipped compiled: not read.
* **Its licence does not forbid our use, but changes the app's terms**: GPL-3.0, its exception only for paying
  subscribers (*read*, §3). Our repository is MIT; an app shipping WebF is conveyed under GPL-3.0 with its source, or
  under WebF's commercial agreement (*derived*; not legal advice).
* **Verdict** (*derived*): **runs the screens, and a texture sits in its DOM** — but the screens need porting
  (pointer events, the range input, the safe-area insets, `URL.canParse`, `replaceChildren`, `crypto`) and everything
  under them is native. **It ranks below route B in the web view**, where every one of those runs as it is (`features-by-route.md` §1), and adds a
  second engine and a licence change for what the web view gives free.

## 1. What was read

**The source.** `webf` 0.24.27 from pub.dev, the newest release on 2026-12-26 (archive sha256 `783b528a14309a8d…`,
28.5 MB): its Dart (332 files: the DOM, CSS, layout, gestures, modules), `include/webf_bridge.h`, and its C++ bridge
and QuickJS **as compiled binaries** (`android/jniLibs/<abi>/libwebf.so`, `ios/Frameworks/webf_bridge.xcframework`,
`quickjs.xcframework`). The bridge's C++ source is not in the package, and the GitHub repository was not reachable from
this session; so the bridge's JavaScript globals are read from the binaries' strings. The cells are the open package's:
WebF's README lists, under its Enterprise License, "Additional features - Access to enterprise-only features and early
releases", not read.

**Method for the bridge** (*derived*). QuickJS binds a global or a class by its name as a string, so a name the bridge
defines is in its binary. Each ask's name was searched as a whole word in `strings -n 3` of `libwebf.so` (arm64) and of
the iOS `webf_bridge` and `quickjs` binaries. (*Corrected 2026-12-26*: this said 397 capitalised names were listed, by
no stated rule; the strings that are one capitalised word, `^[A-Z][A-Za-z0-9]+$`, number 2 756 distinct in `libwebf.so`, 3 835 with repeats.) **Checked**: names WebF documents are found (`ResizeObserver`,
`MessageChannel`, `CanvasRenderingContext2D`, `WebSocket`, `localStorage`, `matchMedia`, `structuredClone`,
`TextDecoder`, `setTimeout`, `requestAnimationFrame`, `SharedArrayBuffer`); `Promise` and `ArrayBuffer` in QuickJS. An
absence means no such string in the binary: a name built at run time would escape it, which no other evidence suggests.

## 2. P1 to P10, Android and iPhone

The same binaries' names and the same Dart serve both phones; no cell differs between them (*derived*: each name was
searched in both).

| # | ask | WebF | evidence |
| --- | --- | --- | --- |
| P1 | modules, `import()`, `import.meta`; timers | **runs** | `<script type="module">` evaluated as a module (`html/script.dart:30, 128`); `import(`, `import.meta`, `setTimeout`, `performance` in the bridge |
| P2 | module Workers, transfer, `MessageChannel` | **no Worker**; `MessageChannel` only | no `Worker` class in either bridge (one string, "JS Worker ", is a thread's name); `MessageChannel`, `structuredClone` present |
| P3 | WebAssembly SIMD | **none** | no `WebAssembly` in the bridge or QuickJS, either phone |
| P4 | `VideoDecoder` | **none** | no `VideoDecoder`, no `EncodedVideoChunk` |
| P5 | WebGL2 on an `OffscreenCanvas` | **none**; Canvas 2D on the page | no `WebGL2`, no `OffscreenCanvas`; `CanvasRenderingContext2D`, `Path2D`, `ImageBitmap` present; `html/canvas/` holds 2D only; the three `webglcontext*` strings are event names |
| P6 | HTML, CSS, pointer events, `requestAnimationFrame`, `ResizeObserver` | **part** | `ResizeObserver`, `requestAnimationFrame` present. `writing-mode`'s values parsed (`css/render_style.dart:4423`) but no `type="range"` input: the input types handled are text, password, number, date, time, email, search, tel, url, radio, checkbox, buttons (`html/form/base_input.dart`). `env(` kept as a token (`css/style_declaration.dart:736`), `SAFE_AREA_INSET_*` defined (`css/keywords.dart:239`) and used nowhere: not applied. `starting-style` in the bridge's parser, nowhere in the Dart style engine: not applied. Events dispatched from Flutter: `touch*`, `click`, `tap`, `pan*`, `scale*`, `longpress` (`dom/event.dart`, `gesture/`); no `pointerdown` dispatched, no `setPointerCapture`. The bridge holds a `PointerEvent` class and `pointerdown`, `onpointerdown` strings: a script can make one, none arrives from Flutter; a translation in the bridge is not read |
| P7 | `fetch`, `WebTransport`, `WebSocket`, `sendBeacon` | **`fetch` and `WebSocket` only** | `Fetch`, `Request`, `Response`, `XMLHttpRequest`, `WebSocket` present; the socket sends strings only: `void send(String? id, String? message)` (`module/websocket.dart:94`); binary receive not read; no `WebTransport`, no `sendBeacon`, no `keepalive` |
| P8 | private files, `localStorage`, IndexedDB | **`localStorage` only** | `LocalStorage`, `SessionStorage`, `AsyncStorage` present; no `getDirectory`, no `StorageManager`, no `indexedDB` |
| P9 | visibility, `pagehide`, `freeze`/`resume`, `online`, `navigator.connection` | **visibility; the rest not dispatched** | `document.dispatchEvent(Event('visibilitychange'))` (`dom/document.dart:599`); `pagehide`, `online`, `freeze` appear as handler names only; no `connection` property |
| P10 | `crypto.subtle.digest`, a secure context | **none** | no `crypto`, no `getRandomValues`, no `randomUUID`, no `isSecureContext` in either bridge |

**A Flutter widget in the DOM.** `abstract class WidgetElement extends dom.Element`, "the base class for custom
elements which rendering details are implemented by Flutter widgets" (`widget/widget_element.dart:21`), registered by
`WebF.defineCustomElement(String tagName, ElementCreator creator)` (`widget/webf.dart:180`). WebF itself uses no
`Texture` widget (*read*: none in `lib/`); placing one in such an element is Flutter's ordinary widget composition
(*theory*).

**Bytes between Dart and script.** Dart to native: `Pointer<Uint8> buffer = malloc.allocate(...)`;
`bytes.setAll(0, value)` (`bridge/native_value.dart:316, 318`): a copy. Native to Dart: `buffer.asTypedList(...)`
(`native_value.dart:277`) and `NativeByteData.bytes` (`bridge/native_byte_data.dart`): a view. A frame decoded in Rust
would reach WebF's script only through a Dart module and a copy; route B's form gives it none to make, as the frame goes
to the texture.

## 3. The licence, quoted

`LICENSE` in the package is the GNU GPL version 3, followed by:

> THE OPENWEBF ENTERPRISE EXCEPTION
>
> As a special exception to the terms and conditions of the GNU General Public License version 3 ("GPL"), The OpenWebF
> Company and its affiliated entities grant you additional permission to use, copy, modify, and distribute the software
> and documentation covered by this license, provided that:
>
> 1. You are a current enterprise or professional subscriber who has signed the OpenWebF Software Agreement, and
> 2. Your use complies with all terms specified in that Agreement.
>
> This exception does not invalidate any other reason why a work based on this license might be covered by the GNU GPL
> version 3.
>
> This exception is an additional permission under section 7 of the GNU General Public License, version 3 ("GPLv3").
>
> For any parts of the software not explicitly covered by this exception, the terms of the GPL v3 continue to apply.
>
> END OF THE OPENWEBF ENTERPRISE EXCEPTION

Its `README.md` § License: "Applications using WebF must comply with GPL-3.0 terms (open source your application
code)", and its table: "Apps distributed via app stores | Enterprise License | Required unless app is open source".

*Derived*: without the agreement, our app is conveyed under GPL-3.0 with its whole source. Our code is MIT, which
GPL-3.0 accepts inside a GPL work; the shipped app's terms change from MIT's. Whether App Store terms fit GPL-3.0 was
not read: not claimed either way.

## 4. What of `client/` runs unchanged

By file, at the code lines of [`engine-without-web-view/by-file.md`](engine-without-web-view/by-file.md) (the client at
`230602b40`, its counting rule), against §2's table (*derived*; the trial checks each). A file counts only whole.

| | files | code lines |
| --- | --- | ---: |
| **runs: no page API** | `view/store.js`; `decode/` `av1-payload.js`, `av1-frame.js`, `av1-probe.js`, `depth-cut.js`; `paint/` `voi.js`, `reference.js`; `transport/wasm/session-adapter.js`; `viewer/` `pair.js`, `slider.js` (its logic; the range element is missing) | 467 |
| **runs: host globals WebF gives** | `view/clock.js`, `decode/frame-buffer.js`, `transport/ts/wire.ts` | 67 |
| **runs: imports a module that would fail, only from its lab hook** | `view/controller.js` (`wasm-glue.js` from `ledger()` only) | 425 |
| **runs, by its APIs (theory)** | `view/presets.js` (`localStorage`); `viewer/fullscreen.js` (hides its button: `fullscreenEnabled` absent) | 45 |
| **fails** | `viewer/viewer.js` (`new Worker` at load, `view/view.js:25`; `crypto.randomUUID()`; pointer events), `viewer/dial-link.js` (`URL.canParse`, `:64`), `viewer/list.js` (`URL.canParse` at its load, `:90`, so the list never draws; `replaceChildren`, `insertCell`, `:109-113`), `viewer/strip.js` (`replaceChildren`, `:64`), `viewer/touch.js` (pointer events, `setPointerCapture`), `viewer/screen.js` (`pointerdown`), `viewer/telemetry.js` (`sendBeacon`), `viewer/head.js` (it would take the WebSocket, which sends strings only: binary receive not read); `view/view.js`, `view/view-worker.js`; `paint/` all workers; `decode/` `wasm-glue.js`, `xxh3.js`, `av1*.js` but the four above, `decoder.js`, `htj2k.js`; `transport/` the rest | — |

So 959 code lines run by their source (the first three rows), 1 004 if the fourth's theory holds (*derived*); with the
client at `3a6d489ce` (`scan.py` rerun: `pair.js` 52, `controller.js` 424, `dial-link.js` 51), 965 and 1 010.
(*Corrected 2026-12-26*: this said 1 009 and 1 254, counting `dial-link.js`, `list.js` and `strip.js` as running; each
calls a name absent from both binaries.) The
telemetry files are not counted: they are neither the planner nor the screens.

## 5. The trial's cases

Behaviour only, a Flutter app with WebF 0.24.27 loading `client/viewer/index.html` from the app's files, on the
Android emulator and the iOS simulator. Each prediction (*derived*, §2) and what reverses it:

| case | predicted | reversed if |
| --- | --- | --- |
| the viewer's modules load | with any link, a dialling one's `port`, `n`, `size`, `bits`, `lossy`, `fp` included, `viewer.js` throws `ReferenceError` on `Worker` at line 59; the modules it imports load first | the page opens a study, the throw is elsewhere, or a dialling link is refused naming the link |
| `typeof URL.canParse`, `"replaceChildren" in Element.prototype`, `"insertCell" in HTMLTableRowElement.prototype` | `"undefined"`, `false`, `false` | any is present |
| the study list, `client/viewer/list.html` | not drawn: its load throws on `URL.canParse` | the list's rows show |
| `typeof Worker`, `typeof WebAssembly`, `typeof OffscreenCanvas`, `typeof WebTransport`, `typeof VideoDecoder` | each `"undefined"` | any is defined |
| a WebGL2 context | `canvas.getContext("webgl2")` gives `null` | a context |
| the slice slider | `<input type="range">` drawn as a text field, no `writing-mode` turn | a slider shows and drags |
| a finger drag on the canvas | `touchmove` arrives, `pointermove` does not | `pointermove` arrives |
| the bar placed under the notch | `env(safe-area-inset-top)` resolves to its fallback, `0px` | the inset applies |
| a WebSocket's binary message | not predicted (not read): logged as it arrives | — |
| a Flutter `Texture` in a custom element | shows under the page's other elements | it cannot be placed |

## 6. Results: the trial, 2026-12-27

*Measured, behaviour only; no time is quoted.* Protocol: §5's table at `7efcfd091b` (2026-12-27 02:21, case 1's last correction), before the first run's commit
`6d153b71d8` (02:57) (*corrected 2026-12-27*: this said written 2026-12-26). Run by the
trial's worker session with [`lab/shells/webf-page`](../../../lab/shells/webf-page) and
[`.github/workflows/webf-page.yml`](../../../.github/workflows/webf-page.yml).

**Fixtures and limits.** WebF 0.24.27 (the archive §1 read, the same sha256), Flutter 3.41.9 (the newest 3.41, the
last line WebF's changelog names), debug builds (JIT: a simulator runs no other). Android: emulator, API 36
`google_apis` x86_64, Pixel 6 profile (411×914 logical, 2.625 px per point, top inset 48.8), on GitHub's
`ubuntu-24.04`. iPhone: iOS 18.6 simulator, iPhone 16 (393×852, 3.0, top inset 59), Xcode 16.4, on `macos-15`. Each
run opens eight pages once per phone: the probe (`probe/probe.html`, every case of §5 but the viewer's and the list's),
the viewer, the viewer with a dialling link (`?series=dbts_a1&port=4433&n=96&size=512x512&bits=12&lossy=8.4.6&fp=…`)
and the study list, each **from the app's files** (`assets:///…`) and **over HTTP** from the runner (Python's static
server). The client is the branch's, unchanged; the transport file is a stand-in (no server runs: nothing dials) and
the series list names one series whose metadata is absent. The finger is Flutter pointer events given by Dart on both
phones and, on Android, `adb shell input swipe` as well; the simulator takes no injected touch. A Flutter widget
stands in for a `Texture`: a texture needs a platform plugin, not written here.

| run | commit | rows |
| --- | --- | --- |
| 1 | `1b4f45108b` | [`runs/52047931555`](../../../lab/shells/webf-page/runs/52047931555): the cases measured before layout (every rect 0) |
| 2 | `36cf82ad80` | [`runs/52049234462`](../../../lab/shells/webf-page/runs/52049234462): after layout, each page's text read, the list served |
| 3 | `b2d6df1017` | [`runs/52050445792`](../../../lab/shells/webf-page/runs/52050445792): WebF's own touch element added |
| 4 | `fa549bc6c4` | [`runs/52051755533`](../../../lab/shells/webf-page/runs/52051755533): run 3's probe and app again, unchanged; agrees with run 3 in every case but Android's counts from the app's files (2 / 47 / 2 touchstart / touchmove / touchend) and, over HTTP, Android's rects read 0 (its layout line came 54 ms before `onLoad`, as in run 1) |

Android and the iPhone agree in every case below but `<webf-toucharea>` over HTTP, where Android saw no event (*Misses*); the
counts are run 3's unless named (*corrected 2026-12-27*: this said they agree in every case).

| case | predicted | seen | verdict |
| --- | --- | --- | --- |
| the viewer's modules load, over HTTP | `ReferenceError` on `Worker` at line 59, its imports loaded first | `ReferenceError: 'Worker' is not defined at boot (view/view.js:25:24) at viewer.js:59:25`, both links, runs 1 to 3; the bar draws "loading…" and stays | **as predicted** |
| the same, from the app's files | — | never reaches line 59: `Failed to load module '/assets:/client/view/clock.js': Cannot resolve absolute path … from assets URL`, then `fetch` of the transport file refused, "Unsupported scheme 'assets'" (Android), "unsupported URL" (iPhone) | **new**: see below |
| `URL.canParse`, `replaceChildren`, `insertCell` | `"undefined"`, `false`, `false` | `"undefined"`, `false`; `HTMLTableRowElement` itself is not defined | as predicted |
| the study list, over HTTP | not drawn: throws on `URL.canParse` | the table's body reads "error: not a function", the list's own catch | as predicted |
| `Worker`, `WebAssembly`, `OffscreenCanvas`, `WebTransport`, `VideoDecoder` | each `"undefined"` | each `"undefined"`; `crypto` too; `PointerEvent` and `TouchEvent` are functions | as predicted |
| a WebGL2 context | `null` | `null`; a 2D context is given | as predicted |
| the slice slider | a text field, no turn | a blank box of its size (300×40) on a white ground: no thumb, no value shown, no `input` or `change` on a drag | form missed, not reversed: no slider |
| a finger drag on a plain element (our canvas's case) | `touchmove` arrives, `pointermove` does not | **neither**: no touch, pointer or mouse event, from Dart's drag or Android's swipe, at the element or at `document` (runs 2 and 3: the iPhone's four page-runs, Android's two from the app's files) | **half reversed**: see below |
| the same inside `<webf-toucharea>` | — | `touchstart`, `touchmove` (12 from Dart's 12 moves on the iPhone), `touchend`, at the element and at `document`; on Android from the app's files both Dart's and the swipe's (2 / 48 / 2); never a pointer event. Scope: the page-runs where the drag followed `onLoad` (the iPhone's, Android's from the app's files); on Android over HTTP none, runs 3 and 4 (*Misses*) | new |
| the bar under the notch | `env(safe-area-inset-top)` gives `0px` | the computed `padding-top` reads `auto`; the bar's box is its text's height (18) at the top, under the 59 (iPhone) and 48.8 (Android) inset | form missed (`auto`, the declaration dropped, not `0px`), not reversed: no inset |
| a WebSocket's binary message | not predicted | an `ArrayBuffer`, bytes `[1,2,3,250]` as sent, with `binaryType` `"arraybuffer"` and with none set (a browser gives a `Blob` there) | read now |
| a Flutter widget in a custom element | shows among the page's elements | a `WidgetElement` drawn green at its box (20, 520, 120×60) beside a red `div`, in a positioned holder; set `position: absolute` itself (run 1) it did not draw, one run | as predicted, for a widget; a `Texture` not tried |

**Misses.** Android over HTTP, runs 2 to 4: the probe's listeners were attached (they are set at its module's top level
right after its first line, `probe/probe.js:12`, `:40-44`, which came 1.4, 1.2 and 1.7 s after the page opened), Dart's
drags came 4.0 to 6.9 s after it, WebF's `onLoad` at 12.8, 10.3 and 12.3 s, and no event reached even
`<webf-toucharea>` (`CASE pad events {}`), where the same probe from the app's files got Dart's and the swipe's. The
cause is not known; what the three share is a drag before `onLoad`, and that WebF dispatches no touch before its load
ends is a hypothesis, not tested. The touch cases' counts rest on the other page-runs. Rects read before layout (run 1;
run 4 on Android over HTTP) are not used (*corrected 2026-12-27*: this said the load ended after the drags, so the
listeners were not yet there; the rows refute it).

**New: the page does not open from the app's files** (*measured*, *derived* from the error). WebF resolves an absolute
import (`/client/…`) inside a module loaded from `assets:///` as `/assets:/client/…` and fails; a page's own
`<script src="/probe/…">` and a dynamic `import("/client/…")` from the top module do resolve (the probe's 15 imports:
12 load from the app's files; `view.js`, `controller.js` and `pair.js` fail on their own absolute imports). Its
`fetch` has no `assets:` scheme on either phone. Over HTTP all 15 load, `view.js` and `wasm-glue.js` among them: a
module that only names `Worker` or `WebAssembly` in a function loads, and fails when it is called. So §4's *fails* row
is what would fail when run, not at load.

**New: touch events only inside WebF's own element** (*read*, then *measured*). WebF builds its touch listener only for
`WebFTouchAreaElement` (`enableTouchEvent: webFElement is WebFTouchAreaElement`, `dom/element_widget_adapter.dart:424`),
the `<webf-toucharea>` tag (`html/touch_area.dart:10`); every other element gets none. Our canvas, a plain element, would
see no finger at all until wrapped in that tag, which is WebF's alone. Measured where the drag followed `onLoad`; on
Android over HTTP not even the tag got one (*Misses*).

**Verdict** (scope: WebF 0.24.27 on one emulator and one simulator, debug builds, four runs, the fourth a repeat of the third's code): **§2's reading holds** —
our viewer stops at `viewer.js:59` on `new Worker`, and no Worker, WebAssembly, WebGL2, WebTransport, `VideoDecoder` or
`crypto` is there — with two findings the reading missed: the page must be served over HTTP(S), not from the app's
files, unless every absolute import is made relative; and a finger reaches script only inside `<webf-toucharea>`. Both
add porting; neither changes the rank: **below route B in the web view**. Nothing is to be done in the product: the
route is not taken.

## For the owner, in plain words

WebF is a browser engine written on Flutter rather than a web view. I read its newest release's code, the parts
shipped as source and, for the rest, the names inside its compiled library. It draws HTML and most CSS itself, runs
JavaScript and has `fetch`, WebSockets and local storage. But it has none of the heavy machinery our viewer is built
on: no background workers, no WebAssembly (so none of our decoders), no WebGL (so not our painter), no video decoder,
no WebTransport, no private files and no `crypto`. Even our screens would need work: it sends touch events, not the
pointer events our gestures use, has no slider input, and ignores the notch's safe-area insets. Our viewer's main
module would stop when it loads, where it starts its background worker; and three of our screen files, among them the
study list, call browser functions WebF lacks, so they fail too and only about 960 of our client's lines would run as
they are (*corrected 2026-12-26*: this said `crypto` and about 1 000 to 1 250 lines). It can place a Flutter view among its elements, so our
Rust painter could draw there, which is the "native painter under our screens" shape. But a plain web view already
runs every one of those features as it is, with no second engine, while WebF's free licence is the GPL, which would
make the app's whole source GPL unless we pay for its commercial terms. So WebF ranks below keeping our page in the
web view. The trial queued after this can confirm the predicted failures in an emulator; nothing here was run.

*The trial, 2026-12-27* (§6). I then built a small Flutter app with WebF and ran our viewer in it on an Android
emulator and an iPhone simulator. It did what the reading said: the viewer's code loads, then stops at the line that
starts its background worker, because WebF has none; WebAssembly, WebGL, WebTransport, the video decoder and `crypto`
are all missing, the study list shows an error instead of its rows, the slider is an empty box, and the bar sits under
the notch. Two things the reading had missed. Our page cannot be opened from files packed inside the app: WebF fails
to follow our module paths there, so it would have to be served over the network or have its paths rewritten. And a
finger on our picture reaches our code only inside a special WebF-only element, never on an ordinary one, and never as
the pointer events our gestures use. Both mean more porting; neither changes the conclusion that WebF ranks below
keeping our page in the web view, so there is nothing to change in the product.
