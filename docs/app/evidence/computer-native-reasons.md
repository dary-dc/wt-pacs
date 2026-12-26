# Is there a reason, other than the network, for an app on computers?

*Written 2026-12-25 by one session. **Read only: nothing was built or run for this page.** Base: `claude/app-docs-gather`
`aa62b4f8d`. It takes in [`app-on-computers.md`](app-on-computers.md) (*AC*), `channels-desktop.md` (*CD*, not merged:
`claude/channels-desktop` `f424c0e11`, PR 875), [`features-by-route.md`](features-by-route.md) (*FR*) and
`native-quic-on-wifi.md` (*QW*, not merged: `claude/wireless-computer-quic` `048c515a2`, PR 898), and corrects *AC* where
it fails (§6). Labels: **source** (an official page or a project's own, quoted, S-n or F-n below, fetched 2026-12-25 UTC),
**measured** (a run on file, named), **read** (our code at the path named, at the base), **derived** (arithmetic on
those), **theory** (reasoned, not checked), **not found** (looked for on official pages and not found). Line counts are
`wc -l` of tracked source files (code and tests together, generated bundles and lock files out), *read* at the base.*

**Decides:** whether computers get an app. | At least one reason stands that a browser cannot meet, for a real group of
readers | computers get an app; this page names the group and the shell | ; | none does | the browser stays on computers;
this page names what would reopen it |.

**Answer: none stands today while the phones keep the page whole; the browser stays on computers** (*theory* on sources
and our code; provisional until the receive-cost test on computers, running, reports). The phone's form is open
(`../decision.md` §4); if it takes native screens, a browser on computers is a second viewer of about 20 000 lines to keep
(with native decoders only, a second decoder of about 3 300; with the painter too, about 5 000), and reason 1 then argues for one form everywhere (§1). Three come closest, each "not yet", not "never": the receive cost above about
a gigabit on Windows and macOS (§3), a decoder with 256-bit vectors (§4.4), and more than 8 bits of grey on a calibrated
display (§4.5). None is met by an app's **transport**; the second needs a native **decoder**; the third needs our
**painter** to change first, in any form.

## The table

| # | reason, in one line | true? | for whom | what it costs | the browser's best answer | needs native |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | one product, not two | **with the page kept on phones, partly**: the page, decoders, painter, server and WebSocket are one code; kept twice is the browser's WebTransport client, 993 lines, the server's HTTP/3 layer and the browser test matrix. **With native screens, yes**: the browser keeps a second viewer, about 20 000 lines; with native decoders only, a second decoder of about 3 300 (with the painter, about 5 000) (§1, *read*) | us | an app on computers adds 3 systems' shells, signing, installers and updates (§1) | page kept: it is already the way back (`../decision.md` §6, §7); native screens: none, it is the second viewer | page kept: —; otherwise the form the phones take |
| 2 | one shell for all five systems | **yes, for Tauri 2, Flutter, Compose Multiplatform and Qt 6** (S1–S9); with our page in a web view on all five, only Tauri and Qt (§2) | us | 3 web engines (Tauri), a non-Chromium web view on Linux (Qt), no web view (Compose) | needs no shell | shell |
| 3 | our transport: control, windows, ACKs, offloads, 0-RTT, resumption, NICs, VPN | **one item on paper**: batched receive on Windows and macOS above ~1 Gbit/s (*QW*, *theory*); the rest is the server's, or equal, or worse native | readers on fast links, Windows and macOS | a native client's knobs set by hand (*QW* §3.1) | Chromium's QUIC; the WebSocket where UDP is blocked | transport |
| 4.1 | memory past a tab's limit; free memory read | **no need shown**: our frames are `ArrayBuffer`s outside the 4 GiB WebAssembly heap, and the window is a fixed 256 MiB in every form (*read*) | — | — | `deviceMemory`, rounded (S20) | shell |
| 4.2 | a file cache of our size and place | **true, unneeded**: up to 60 % of the disk in Chromium and Safari (S21, S22); the place is the browser's (S23); no OPFS on WebKitGTK 2.52.6 (*measured*, `../../decode/engines.md` row 10) | readers wanting a shared or a set folder (none asked) | — | OPFS, `persist()` | shell |
| 4.3 | files mapped into memory | **true** (no web API, *not found*), **no need shown** | — | — | OPFS sync handles in a worker (S24) | shell |
| 4.4 | every core, wider vectors | **cores: no** (the page caps itself at 3 decoders, our choice); **vectors: true**: WebAssembly is 128-bit only (S25); the gain unmeasured | readers whose decode binds | a native decoder per system | relaxed SIMD (S26), more decoders | decoder |
| 4.5 | ten-bit grey, several monitors, calibration | **10-bit: open** (Chrome/Edge have a float buffer, S27, `../../display.md`; our painter is 8-bit in every form); **monitors: no** (S28); **calibration: true**, no web API reads it (*not found*) | readers on calibrated medical displays | the painter's G1 change first, any form | Window Management, `RGBA16F` on Windows Advanced Color | shell (and painter) |
| 4.6 | opened from the PACS or RIS | **no**: a URL opens the browser viewer; a scheme needs `web+` (S29) | RIS integrations | — | a URL, `registerProtocolHandler` | — |
| 4.7 | running before the reader looks | **true** (S30, S31), **no need shown**: the page fetches when asked | prefetch at night (none designed) | a resident process | a tab left open; an installed app at sign-in by policy (S32) | shell |
| 4.8 | the same telemetry | **no**: the telemetry is the page's in every form (*read*) | — | — | itself | — |
| 5 | against: managed installs, updates, a shipped engine, systems to test, a borrowed computer | **true** (*AC* §1, §2, its S3–S9) | IT, readers on any computer | — | zero install | — |

## 1. One product, not two

*Read* at the base; lines of code and tests, by directory or file.

The phone's form is open (`../decision.md` §4: "the network only, the page kept | the decoders too | no page at all"),
so each part is counted for all three. A cell says where the part lives when computers keep a browser.

| part | lines | phones keep the page | phones' decoders native | phones with no page (native screens) |
| --- | --- | --- | --- | --- |
| the page: `client/view` 3 297, `viewer` 4 942, `paint` 1 781, `telemetry` 2 403, `decode` 3 334 (3 233 without `xxh3.wasm`'s 101), and the downloader, cache and consumer of `client/transport` 4 740 | about 20 500 | shared | shared, but `decode` (3 334 and its WASM builds) is the browser's only | **all of it the browser's only** |
| a native viewer already here: `client/native` (decode, paint, `paint.wgsl`, window, view; paused) | 3 480 | — | its decoder, on phones | its decoder, painter and window, on phones |
| the trials' native cores under their own screens: `lab/compose-app/core` 590, `lab/rn-app/core` 480, `lab/flutter-app/core` 597 (`App.kt`, `App.js`, `main.dart`: no web view) | 480 to 600 each | — | — | the phones' viewer |
| the server's ends: `server/src` (10 078) less the HTTP/3 layer; `common` (955) | about 11 000 | shared | shared | shared |
| the WebSocket: `server/src/transport/websocket.rs` (345), `ws-session.ts` (75) | 420 | the page's fallback inside the app (`../decision.md` §5) and where UDP is blocked | the same | the browser's fallback only |
| the browser's WebTransport: `session.ts` (124), `frame-session.ts` (446, shared with the WebSocket), the WASM `session.rs` (785) and `lib.rs` (84); the server's HTTP/3 layer and the patched `wtransport` | 993 on the client without `frame-session.ts`, 1 439 with it; the server's not counted apart | kept: the way back, dead inside the app if the native part carries the frames (`../decision.md` §7) | the same | the browser's only, as the second client's (`../decision.md` §4) |
| a phone shell around the page (the trials: `lab/viewer-shell` 2 241, `lab/viewer-tauri` 743) | 750 to 2 250 a trial | the phones' | the phones' | — |
| tests of the page in engines: the browser jobs and the web-view jobs (all 36 workflows, 4 666 lines, an upper bound: not only those jobs) | — | shared engines: Android's WebView, WKWebView; Chrome, Edge, Firefox, Safari | the same | the browser's only |
| releases, signing, stores, versions in the field | — | two stores for phones; one deploy for computers | the same | the same |

Lines are the findings' count at the base (code and tests; generated `.wasm`, their notices and bundles out; *read*,
recounted here for `client/native`, the three cores and `common` with `git ls-tree` at `aa62b4f8d`; other filters move
the page's total by a few hundred). The Compose, React Native and Flutter trials are native screens over a native
core, not a shell around the page: they belong to the third column.

**When the phones keep the page**, what a browser on computers really keeps twice (*derived* from the table):

* **The browser's WebTransport**, 993 client lines and the server's HTTP/3 layer. But it is already kept: it is
  the way back (`../decision.md` §6) and the released web viewer's until retirement; `../decision.md` §7 says plainly
  that "native removes little by itself". So the computers' browser costs it **nothing new** while the way back is kept.
* **Browsers to test.** Chrome and Edge are Chromium as Android's WebView is; Safari is WebKit as WKWebView is (*AC* §1).
  New is Firefox, which no phone form needs (*theory*).

For an **app everywhere** (*derived*): the same shared files, plus a desktop shell on three systems (in Tauri 743 lines
today for one, `lab/viewer-tauri`), signing and notarizing on two (*AC* S3, S7), installers of the kinds a device
manager deploys (*AC* S9), an updater (*AC* S5, S11), and versions in the field on computers too. For an **app
everywhere and no browser product**: the browser's WebTransport goes only if the way back is given up, and the
desktop app then carries the frames natively; if the desktop app is Electron, whose page dials WebTransport as Chrome
does (*CD* §1), nothing goes at all.

**Does the server still owe the browser's transport?** Only while a browser product or the way back is kept: the
native part speaks raw QUIC on its own ALPN beside `h3` (`server.rs` l. 71, 85, *read*), and the WebSocket is owed in
every form.

**When the phones do not keep the page** (*derived* from the table): with a native decoder on phones, the browser on
computers keeps `decode` and its WASM builds for itself; with native screens, it keeps the whole page, about 20 500
lines, its engine tests and its painter, beside `client/native` or a trial's core: **a second viewer**. Then reason 1
argues for one form everywhere: either native on computers too, or the page kept on phones.

**Verdict on 1, with its condition:** while the phones keep the page, keeping the browser on computers adds Firefox to
the tests and nothing to the code, and an app on computers adds a shell, signing and releases on three systems. The
browser on computers is free only while the phones keep the page; with native screens
it is a second viewer of about 20 000 lines, with native decoders a second decoder of about 3 300 (about 5 000 with the
painter), a cost of the browser. (Corrected 2026-12-26: it read "with native screens or a native decoder and painter, it is a
second viewer of about 20 000 lines"; about 20 000 is the native-screens form only, by the table above.)

## 2. One shell for five systems

| shell | iOS | Android | Windows | macOS | Linux | its web view on each | a frame into the page with no copy | licence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tauri 2 | yes | yes | yes | yes | yes: "Build your app for Linux, macOS, Windows, Android and iOS" (S1) | WKWebView, Android WebView, WebView2, WKWebView, WebKitGTK (S2) | no, on any (*CD* §5, `channels-cross-platform.md` §6) | "MIT or MIT/Apache 2.0" (S1's GitHub repository, not opened by the review) |
| Flutter | 15–27 | 24–37 | 10, 11 | 12–27 | Debian, Ubuntu (S3) | `webview_flutter`: Android, iOS, macOS only (S4) | into Dart, yes; into a web view not read | BSD 3-clause (S3) |
| React Native | core | core | partners: "From Partners" (S5) | partners (S5) | community only (S5) | `react-native-webview`, community; WebView2 on Windows (S5) | not read | MIT (S5) |
| .NET MAUI | yes | yes | yes | "use Mac Catalyst" (S6) | **not found** (S6) | WKWebView, `android.webkit.WebView`, WebView2 (S6) | not read | MIT (S6) |
| Compose Multiplatform | Stable | Stable | Desktop (JVM) Stable (S7) | Stable | Stable | official web view **not found** (S7) | no page: our Rust core under its screens (*CD* answer 5) | Apache 2.0 (S7) |
| Qt 6 | 18+ | 9–17 | 11 | 14.4+ | Ubuntu 24.04 (S8) | system web view on iOS and macOS, WebView2 or WebEngine on Windows, WebEngine on Linux; WebEngine "supports only Windows, Linux, and macOS" (S8) | not read | commercial, or LGPLv3 / GPL (S8) |
| Electron | **not found** | **not found** | 10+ | Ventura+ | yes (S9) | its own Chromium (S9) | 0 with the sandbox and context isolation off (*CD* answer 1) | MIT (S9) |

A mobile twin for Electron is a separate product (Capacitor, MIT, iOS, Android and the web, S9); nothing official joins
the two (*not found*). **Is one shell less than one Rust core and a thin shell each?** With our page kept, the shell is
thin already: the shared code is the page, and what each system adds is its window, its channel and its signing
(*theory*, *CD* answer 5). One shell saves writing the window five times; it does not save signing, stores, updaters or
tests on each. Tauri is the only shell that shares both the page and a Rust core on all five (*CD* answer 5), at the
price of three web engines. **Verdict on 2:** true for some shells, a saving in shells we do not yet need on computers.

## 3. The transport

Each knob, against Chromium's QUIC on a computer (*QW*, *theory* from sources, nothing run):

* **Congestion control**: the server's. The sender decides; WebTransport offers only a hint, `default`, `throughput`
  or `low-latency` (S33). Equal.
* **Windows**: Chromium's 6 MiB binds only past about 630 Mbit/s at 40 ms; quinn's default 1.25 MB loses at 300 Mbit/s ·
  40 ms (*QW* §3.1, *derived*). Native is worse at its defaults.
* **Acknowledgements**: Chromium acknowledges 1 in 10 after 100 packets; quinn's default 1 in 2 (*QW* §3.1). Native
  worse at its defaults.
* **UDP offloads and socket buffers**: Chromium on Windows and macOS reads one datagram a call (*QW* §3.1 c); a page
  sets no buffer (no member in the WebTransport options, *not found*; Direct Sockets has them, for Isolated Web Apps only,
  S34). **The one item that may stand**: receive cost at about a gigabit, Windows and macOS (*QW* §6, provisional).
* **0-RTT, resumption across starts**: not now, provisional (`../decision.md` §3).
* **Several network cards, a VPN**: an address change at a dock or a VPN; how often is *not found* (*QW* §4); the page
  re-dials.
* **Where UDP is blocked**: the browser has the WebSocket today; a native part would need its own TCP way (*theory*).

**Verdict on 3:** none stands but the receive cost, which the receive-cost test on computers decides; if it stands, it is for
readers on links over a gigabit on Windows and macOS, and it needs the **transport** native.

## 4. What no browser gives

1. **Memory.** A 32-bit WebAssembly memory is at most 4 GiB, a 64-bit one 16 GiB in the JS API (S19); Memory64 is in
   Chrome 133 and Firefox 134, not Safari (S19). The V8 heap is capped at 2–4 GB (S19); a tab's own limit is **not
   found**. Our decoded frames live in `ArrayBuffer`s the decoder transfers (`client/decode/frame-buffer.js`, *read*),
   not in the WebAssembly heap, and the memory window is a constant 256 MiB with no device measured
   (`../../client/evidence/memory-window-by-device.md`). `deviceMemory` is rounded to a power of 2 and clamped (S20).
   **No reader's need shown.** Shell.
2. **A cache of our size and place.** Chromium: "an origin can store up to 60% of the total disk size" (S21); Safari 17
   the same, 80 % for all origins (S22); Safari deletes script-written data of an origin with no interaction for seven
   days (S21). The place is the browser's; a user-chosen folder is Chromium only and opposed by WebKit and Mozilla (S23).
   Our cache keeps one file a frame in OPFS (`client/transport/cache.js`, *read*); WebKitGTK 2.52.6 has no OPFS
   (*measured*, `../../decode/engines.md` row 10). **True, not needed** by any reader
   named. Shell.
3. **Files mapped into memory.** No web API (*not found*); OPFS sync access handles, in dedicated workers only, in every
   browser since March 2023 (S24). No run shows the cache's read binding. Shell.
4. **Every core, wider vectors.** `hardwareConcurrency` may under-report (S25); the page uses `min(3, cores)` decoders,
   the owner's ruling (`client/transport/downloader.js` l. 29, `../../cloud-queue.md` row 114): the cap is ours, not the
   browser's. WebAssembly SIMD is "Fixed-Width 128-bit" (S25); wider vectors are the "Flexible Vectors" proposal,
   "at the moment of writing, ... in Phase 1" (S25, a 2020 post); relaxed
   SIMD is in Chrome 114 (S26). OpenJPH natively has AVX2 block decoders (`../../decode/README.md` l. 2898, *read*); the
   browser's decode is **not measured** against them: P-ARM predicts the WASM build in Node at ×1.1–1.5 of the
   **SSSE3** arm and has no AVX2 arm (P-ARM, `../../decode/README.md`). Decoder.
5. **Displays.** The painter is 8 bits after the window in every form (`../../display.md` §Grey, today). Chrome and Edge
   have `drawingBufferStorage(RGBA16F)` and a WebGPU `rgba16float` canvas with `toneMapping: "extended"` (S27, `display.md`);
   they reach the panel only where Windows composes in FP16 (Advanced Color, `display.md`); a native window owns a 10-bit
   swap chain (`display.md`). Several monitors: Window Management, Chrome 100, a permission, `colorDepth` per screen (S28).
   No web API reads a display's ICC profile or calibration (*not found*). **Open, and it starts in the painter**: G1 of
   `display.md` is owed in any form; the app is a further step only where Chrome's path stays at 8 bits on a 10-bit
   display, a device question. Shell (and painter).
6. **Opening from the PACS or RIS.** A RIS opens a URL; a custom scheme must begin `web+`, its handler same-origin
   https with `%s` (S29); an installed web app may register `protocol_handlers`, with a prompt at first launch (S29).
   Not a reason.
7. **Running before the reader looks.** A service worker may be stopped when it "Has no event to handle" (S30); a
   frozen or discarded tab runs nothing (S31); an installed web app may run at sign-in, set by the user or a policy (S32).
   True; nothing in the product fetches before an ask. Shell.
8. **The same telemetry.** The telemetry is the page's (`client/telemetry`, `client/viewer/telemetry.js`, *read*): the
   same in a browser and in a page-kept app. Not a reason.

## 5. Against an app on computers

*Sourced in AC, not repeated:* installing on managed computers takes an installer the device manager deploys (*AC* S9),
and whether hospitals allow per-user installs is **not found**; updates are ours, Electron's on Windows and macOS only
(*AC* S5); a shipped Chromium's security fixes reach readers only through our release (*AC* S4); a Mac app must be
notarized (*AC* S7); each system is one more to test (§1). A reader on a computer not their own can open a URL and cannot
install (*theory*). **True, for every reader who is not on a computer we manage.**

## 6. Corrections to the pages taken in

* **AC, the page on Linux.** *AC* says WebKitGTK "leaves `SharedArrayBuffer` off, so the page does not run there as
  shipped". The product has not needed cross-origin isolation since `ad333f40f` (2026-12-22, before *AC*'s base;
  *FR* §In short): the page starts unisolated. WebKitGTK compiles no WebTransport (*CD* §5), so there the page would
  take the WebSocket (*theory*: not run), and WebKitGTK 2.52.6 has no OPFS (*measured*, `../../decode/engines.md` row
  10), so the cache is off there too. Corrected in *AC* in place.
* **AC "the network is not the reason"**: it holds, with *QW*'s one item above a gigabit (§3).

## Verdict, with its scope

No reason stands, today, that a browser cannot meet for a group of readers we can name: **the browser stays on
computers** (*theory*, provisional on the receive-cost test), **on the condition that the phones keep the page**. If
the phones take native screens or a native decoder and painter, the browser on computers is a second viewer to keep,
and reason 1 then decides for one form everywhere (§1). **What would reopen it**, each its own decision:

* The receive-cost test finds Chromium's receive binding below the link on Windows or macOS for readers on such links
  (the transport, so a native part on computers).
* A native decoder measured well ahead of the WebAssembly one on x86 where a computer's decode binds the fill (P-ARM
  run with an AVX2 arm; the decoder native).
* G1 of `display.md` built, and a 10-bit medical display shown to get 8 bits from Chrome where a native window gets 10
  (the painter, then the shell).
* The phones' form chosen as native screens, or a native decoder and painter (`../decision.md` §4): reason 1 then
  stands for an app on computers, or for the page kept on phones.
* The owner's rule against a browser product closing the way back as well; then Tauri is the one shell with the page
  and a Rust core on all five (§2).

## Fixtures and limits

Nothing run. Sources as fetched 2026-12-25; most quotes reached us through a fetching tool's summary, seven were checked
word for word with `curl` (S1, S6, S8, S21, S25, S34, and S29's File Handling line); check the rest before citing them
again. Counts are lines, not effort or risk. The measured claims cited are on runners and cloud hosts; no Windows
machine, no real Mac, no medical display, no managed hospital computer, no reader's count of computers.

## For the owner, in plain words

You asked whether computers need an app for reasons other than the network. I went through every reason I could find
and checked each against the official pages and our own code. None of them is a need a browser cannot meet for readers
we know of. That holds while the phone app keeps our page. Then keeping the browser on computers adds no new code,
because the browser's connection is kept anyway as the way back, and one browser to test, Firefox. If the phone app
instead draws its own screens, the browser on computers means keeping a second viewer of about 20 000 lines (if it only
decodes natively, a second decoder of about 3 300 lines, about 5 000 with the painter); then the same argument says to use one form everywhere. An app on computers would add a shell, signing, installers and updates
on three more systems. Three things could change this, and each can be measured: the browser's receive cost on very
fast links (a test is running now), a native decoder that turns out much faster on desktop processors, and true 10-bit
grey on medical displays, which first needs our painter changed in any form. If you close the browser as a way back,
Tauri is the one shell that covers all five systems with our page.

## Sources (fetched 2026-12-25 UTC)

* S1 Tauri 2: <https://v2.tauri.app/>, <https://github.com/tauri-apps/tauri>
* S2 Tauri 2, webview versions: <https://v2.tauri.app/reference/webview-versions/>
* S3 Flutter, supported platforms: <https://docs.flutter.dev/reference/supported-platforms>; licence <https://github.com/flutter/flutter/blob/master/LICENSE>
* S4 `webview_flutter`: <https://pub.dev/packages/webview_flutter>
* S5 React Native, out-of-tree platforms: <https://reactnative.dev/docs/out-of-tree-platforms>; <https://microsoft.github.io/react-native-windows/>; <https://github.com/microsoft/react-native-macos>; <https://github.com/react-native-webview/react-native-webview>; <https://github.com/facebook/react-native>
* S6 .NET MAUI: <https://learn.microsoft.com/en-us/dotnet/maui/what-is-maui>, <https://learn.microsoft.com/en-us/dotnet/maui/user-interface/controls/webview>, <https://github.com/dotnet/maui>
* S7 Compose Multiplatform: <https://kotlinlang.org/docs/multiplatform/supported-platforms.html>, <https://github.com/JetBrains/compose-multiplatform>
* S8 Qt 6: <https://doc.qt.io/qt-6/supported-platforms.html>, <https://doc.qt.io/qt-6/qtwebview-index.html>, <https://doc.qt.io/qt-6/qtwebengine-overview.html>, <https://www.qt.io/licensing/open-source-lgpl-obligations>
* S9 Electron: <https://github.com/electron/electron>; Capacitor <https://github.com/ionic-team/capacitor>
* S19 WebAssembly JS API limits: <https://webassembly.github.io/spec/js-api/#limits>; Chrome 133 release notes <https://developer.chrome.com/release-notes/133>; WebKit bug 300538; V8 pointer compression <https://v8.dev/blog/pointer-compression>
* S20 MDN, `deviceMemory`: <https://developer.mozilla.org/en-US/docs/Web/API/Navigator/deviceMemory>
* S21 MDN, storage quotas and eviction: <https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria>
* S22 WebKit, updates to storage policy: <https://webkit.org/blog/14403/updates-to-storage-policy/>
* S23 File System Access: <https://developer.chrome.com/docs/capabilities/web-apis/file-system-access>; WebKit standards position 28; Mozilla standards position 154
* S24 MDN, `FileSystemSyncAccessHandle` and OPFS: <https://developer.mozilla.org/en-US/docs/Web/API/File_System_API/Origin_private_file_system>
* S25 MDN, `hardwareConcurrency`; V8, WebAssembly SIMD: <https://v8.dev/features/simd>
* S26 Chrome, I/O 24 WebAssembly and WebGPU: <https://developer.chrome.com/blog/io24-webassembly-webgpu-1>
* S27 MDN, `GPUCanvasContext.configure`: <https://developer.mozilla.org/en-US/docs/Web/API/GPUCanvasContext/configure>; Chrome, new in WebGPU 129
* S28 Window Management: <https://developer.chrome.com/docs/capabilities/web-apis/window-management>
* S29 MDN, `registerProtocolHandler`; Chrome, URL protocol handlers <https://developer.chrome.com/docs/web-platform/best-practices/url-protocol-handler>; File Handling <https://developer.chrome.com/docs/capabilities/web-apis/file-handling>
* S30 Service Workers: <https://w3c.github.io/ServiceWorker/>
* S31 Page Lifecycle: <https://developer.chrome.com/docs/web-platform/page-lifecycle-api>; Memory Saver <https://developer.chrome.com/blog/memory-and-energy-saver-mode>
* S32 Microsoft Edge, `WebAppSettings` (run at sign-in), learn.microsoft.com
* S33 W3C WebTransport: <https://www.w3.org/TR/webtransport/>
* S34 Direct Sockets: <https://developer.chrome.com/docs/iwa/direct-sockets>, <https://wicg.github.io/direct-sockets/>
