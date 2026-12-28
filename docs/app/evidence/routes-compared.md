# Each way into a phone app, judged: what it keeps, what it costs, who maintains what it rests on, and what it exposes

*2026-12-24, by one session that wrote none of the pages it reads. **A reading: this page built and ran nothing.** The
question (the owner, 2026-12-24): "are the app routes deeply investigated; can all of the current client but the
transport be kept in each; which transports and which apps are most efficient; resources, risks, maintenance, who
maintains what we would use, security". It decides nothing alone: the team chooses with it. Its frame is
[`../README.md`](../README.md)'s; the ways' own evidence is [`ways-into-an-app.md`](ways-into-an-app.md) (*WA*, its
sources O1–O133), whose cells this page cites and does not repeat. Two latest iOS versions assumed: 26 and 27 (iOS
27.3.1 and 26.7.3 are Apple's newest notes, R7).*

**Labels**, as *WA*'s: **source** quoted verbatim from a page fetched 2026-12-24 (§Sources, R1–R15) or from *WA*'s
O-numbers; **measured** a row of another study, cited at its place; **derived** a step written out from sources, from
this repository at `claude/release-v0` `8d8f81d40`, or from the raw rows in [`routes-compared/`](routes-compared/);
**theory** follows, not checked; **not read** not looked for; **not measured** said where so.

## The answer, one question at a time

1. **Are the routes deeply investigated?** For reach and behaviour, yes: every way from zero (*WA* §9), the trials on emulators
   and simulators. For cost, no: no phone timed any way, no change ran on iOS, no way's client CPU or memory was read.
2. **Can all of today's client but the transport be kept?** Page kept: yes, all 5 829 lines and the Rust session (§2); the
   paint under it, all but 422. No web view: no, screens, paint and view are rewritten; React Native alone keeps the planner.
3. **Which transports and apps are most efficient?** Server: the WebSocket; any QUIC 5.4–25.9 × its CPU a MB in the process (the
   ceiling), 1.1–9.3 × with core 0's softirq, ~16 MB a reader (*measured*, §3). Phone: not measured; fewest copies with no web view (§1).
4. **Resources.** The server's are measured per transport (§3); the app's per way are not: one emulator run is queued
   (§9), a phone's is the owner's.
5. **Risks.** Alpha `androidx.webkit`; three projects under one person's account (`wtransport`, `ring`, `uniffi-bindgen-react-native`);
   an iOS 27-only buffer; web views updated outside our release; a medical app's closer review, 1.4.1 (§4–§7).
6. **Maintenance.** Page kept: one client, two small shells, retested at each web view (Android's every 6 weeks, R9) and
   iOS release. No web view: a second client on its framework's clock (React Native's latest 3 minors, R4) (§7).
7. **Who maintains it.** The platforms: web views, network stacks, JavaScriptCore; one organisation each: React Native, Flutter,
   Compose, .NET MAUI; communities: quinn, rustls, tokio, wgpu; one person: `wtransport`, `ring`, `uniffi-bindgen-react-native` (§4).
8. **Security.** No native part: only the web view, patched by the platform; a bridge adds what the page may ask the app.
   No web view: TLS, certificate checks and the C decoders in our process, unsandboxed, on our release clock (*theory*, §6).

**Which cells are theory**: every attack-surface cell (§6) but those citing a source; every copy count not from a trial
(*WA* §5); every "survives a change" cell on iOS (no change ran there); every "what breaks it" cadence for React
Native and wgpu read from release dates (*derived*); Network.framework's and Cronet's server cost (not measured); a
self-hosted page and App Store 2.5.2 (§5). Measured: the server's cost per transport, the trials' behaviour, one
phone's link times. §1's last column is *WA*'s label cell by cell.

## 1. The rows

Every way of README's frame and every sub-option *WA* keeps standing; none is dropped or ranked. Ids are *WA*'s.

The last column is *WA*'s own cell, with its label and section: copies on *WA* 5.0's basis (from the QUIC stack to the
bytes the page or decoder holds; with no web view, socket to screen), the threads, and where decode runs, which bounds it.
No new count; no decode was timed on a phone, in a web view or natively.

| row | way | sub-option | *WA* | copies and threads, socket to screen; what bounds decode |
| --- | --- | --- | --- | --- |
| K-a | the page kept, a loopback WebSocket to a native part | the part on quinn; on Network.framework (iOS); on Cronet or HttpEngine (Android) | 4.1 a, 5.1, a27 | Android 4–6, iOS 4–5; the page's workers, the part's, not the UI thread (*theory*, 5.1). Decode: WASM in the web content process's worker |
| K-b1 | the page kept, a scheme the app answers | one long response, streamed | 4.1 b, 5.2, a1 | Android 4–5, the interceptor's thread; iOS 3–4 (*theory*), each `didReceive` through the app's main thread (*theory*) (5.2). Decode: as K-a |
| K-b2 | | one answer a frame, the ask in the body | a2, a3 | as K-b1 (5.2) |
| K-b3 | | Android's interception (`shouldInterceptRequest`) | 5.2 | 4–5; "a thread other than the UI thread" (*source*, 5.2 L2). Decode: as K-a |
| K-c1 | the page kept, binary messages | Android's message port or channel (WebView 116+) | 4.1 c, 5.3 | 3–4; the port's thread or the UI thread (*theory*, 5.3). Decode: as K-a |
| K-c2 | | iOS 27's named buffer, app to page | a13, 5.3 | Swift 3–4, Objective-C 2–3, read-only memory 1–2; read on the page's main thread, transferred to the worker (*derived*, 5.3; *measured* 2026-12-27 on the iOS 27.2 simulator: live, no `webkit` in the worker, 1.19 ms a MiB into bytes against the scheme's 1.12, a tie, run 52163219143 with the app's frame built once; *corrected 2026-12-27*, it read "against the scheme's 3.00, run 52155015626", the app's fill inside that figure; [`iphone-memory-doors.md`](iphone-memory-doors.md); *Beside it, 2026-12-27:* built as a link, the figure is not the link's (*measured*, run 52171714477 on the iOS 27.2 simulator, one job, ratios within it): a slot's string and pass with its transfer 2.5 to 3.1 ms a MiB by the bridge's clock, and the page's main thread, by a meter while the whole viewer runs, 0.89 and 0.92 × the scheme's with each slot its own buffer (*corrected 2026-12-28*: in two rounds; the six-round rerun, run 52184899878, has it above the scheme's in 5 of 6, geometric mean 1.29 ×, so the scheme stays), 1.6 to 1.9 × with one buffer for the ring ([`iphone-named-buffer-link.md`](iphone-named-buffer-link.md))). Decode: as K-a |
| K-d | the page kept, shared memory | Android only, alpha | 4.1 d, 5.4 | one into the buffer, none after (*theory*, 5.4). Decode: as K-a |
| K-e | the page kept, the web view's own HTTP/3 `fetch` | Android's WebView; WKWebView (re-dials) | 4.1 e, 5.5 | as the browser's, not counted; the web view's network thread (5.5). Decode: as K-a |
| K-f1 | the page kept, its own WebTransport | in the web view | 4.1 f, 5.6, a24 | as the browser's (*theory*, owed, 5.6). Decode: as K-a |
| K-f2 | | Android's Trusted Web Activity (Chrome itself) | 4.1 f | as K-f1 (4.1 f). Decode: WASM in Chrome |
| K-g | the page kept, its own WebSocket to the server | any web view | §9 (added) | as `fetch`'s, the browser's, uncounted (*theory*, a35); the network process. Decode: as K-a |
| K-h | the page keeps the controls, the app paints under it | iOS, transparent WKWebView | c1, 9.4 | 2 from decode to the screen, a CPU copy into staging and a GPU copy (*source*, c1); view calls on the main thread. Decode: native, in the app |
| K-i | the viewer stays in Safari, a web extension gives it native code | iOS | §9 (added) | JSON at both ends and a hop between processes (*theory*, b15). Decode: WASM in Safari |
| N-rn | React Native | uniffi-bindgen-react-native; Nitro; hand-written JSI | 4.2 a, 5.7 | 0–1 to the decoder, nine socket to screen; the JavaScript thread holds the order, tokio threads, the decoder thread (*derived*, the trial, 5.7). Decode: native |
| N-fl | Flutter | `dart:ffi` to C | 4.2 b, 5.8 | 0–1 to the decoder, ten to the screen (nine on iOS); tokio threads, the decoder thread (*derived*, the trial, 5.8). Decode: native |
| N-co | Compose | Android; Compose Multiplatform on iOS | 4.2 c, 5.9 | 0–1 to the decoder, six or seven to the screen; tokio threads, the decoder thread (*derived*, the trial, 5.9). Decode: native |
| N-ma | .NET MAUI | P/Invoke, `__Internal` on iOS | 4.2 d, 5.10 | 0–1 to the decoder; .NET's threads and the Rust's (*theory*, 5.10). Decode: native |
| N-ru | full Rust | `client/native` grown; screens in Slint or egui | 4.2 e, 5.11 | 0–1 to the decoder; the Rust's threads only (5.11). Decode: native |
| N-pl | each platform's own screens (Swift, Kotlin), the Rust under | no shared screen code | b8 | as N-ru (b8). Decode: native |
| N-js | our JavaScript on the platform's engine | Android's JavaScriptEngine; iOS's JavaScriptCore | 4.2 f, 5.14, b1 | no frame enters JavaScript (5.14). Decode: native |
| B | no app: the browser's viewer, frames held ahead | the way back | README §Goal, *WA* §6 trial 3 | the browser's, not counted in *WA*. Decode: WASM in the browser |

Every other way of *WA* §9 takes the columns of the row it varies, its own cells there:

| *WA* §9 ways | take the columns of | standing in *WA* §9 |
| --- | --- | --- |
| a4 (XHR to the scheme), a5 (code we ship), a30 (SwiftUI's scheme); a8–a11, a19, a32 (asks only, no bytes); a16 (page to app only); c4 (the app decodes, the page paints, twice the bytes) | K-b | in |
| a26 (any loopback protocol), a29 (a proxy the app names), a34 (a packet tunnel) | K-a | in, variants |
| a22, b14 (a web extension in the web view, asks only) | K-b's asks | in |
| c2 (the app's view above the page), c5 (`AVSampleBufferDisplayLayer` as the painter) | K-h | in |
| b2 (a hidden web view), b4 (NativeScript), b5 (Lynx), b6 (QuickJS), b13 (Node.js) | N-js, each adding its own engine, not read here | in, not run |
| a15 (files), a23 (a service worker), a37 (shared memory on iOS) | — | not known, no gain, not found |
| a6, a7, c3 (lossy or 8-bit pictures), a12, a14, a17, a20, a21, a31, a33 (no carrier for frames), a18, a36, b11, b12 (sourced), a27, a28, b7 (cost or gain) | — | out, each by its source or step |

## 2. What of our client is kept, what is written again, and how many code bases

Counted at `claude/release-v0` `8d8f81d40` (*derived*, `wc -l` over the files listed in
[`routes-compared/lines.txt`](routes-compared/lines.txt), by `lines.sh`; tests, checks, rigs and built files left out):
transport 687 TS and the Rust session 872; planner 670; downloader 1 111; consumer 267; cache 119; decoders' glue 792 JS
(`client/decode/*.js`) and three WASM builds; painter 422; the view's worker 198; the view and its clock 251; screens
1 312 (`client/viewer/`'s ten scripts and two pages); telemetry 1 595 TS and `client/viewer/telemetry.js`'s 150. The
page's JavaScript and TypeScript are 5 829 of these, telemetry apart, the Rust session beside them as WASM.
`client/native/src` is 2 256 lines of Rust without its in-file tests (3 085 with them). *WA* §3 counted the same at
`67bb35c3d`; the downloader grew by 148 lines since, the decoders' glue fell by 158.

| row | kept as it is | written again (*WA* trial counts where run) | code bases |
| --- | --- | --- | --- |
| K-a | all 5 829 and the Rust session | a native part (Kotlin or Swift over the Rust session), a relay, on iOS a page answered by scheme | one client; two shells |
| K-b1, K-b2 | all; a carrier added (`app-session.ts`, 195 lines, shared by K-b to K-d, *measured* count) | 87 lines of Swift (the trial); the part | one; two shells |
| K-b3 | as K-b | the interceptor in Kotlin; asks ride the URL (*WA* 5.2) | one; two shells |
| K-c1 | as K-b | 135 lines of Kotlin (the trial) | one; two shells |
| K-c2 | as K-b | a document-start script and Swift, iOS 27 only (not built: [`viewer-named-buffer.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-trial-named-buffer/docs/native/evidence/viewer-named-buffer.md), blocked) | one; two shells |
| K-d | as K-b | a ring in Kotlin, alpha | one; two shells |
| K-e | all; a carrier for `fetch` | an HTTP/3 door at the server | one; a thin shell |
| K-f1, K-f2, K-g | all, unchanged ([`viewer-over-its-own-webtransport.md`](https://github.com/dary-dc/wt-pacs/blob/claude/web-view-own-transport/docs/native/evidence/viewer-over-its-own-webtransport.md), *measured*: the shipped viewer ran) | a thin shell; K-f2 a Digital Asset Links file (R8) | one |
| K-h | all but the paint's 422 lines | 166 Swift, 248 Rust, 7 in `client/native/build.rs` ([`paint-under-page.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-trial-paint-under-page/docs/native/evidence/paint-under-page.md), *measured* count) | one, and `client/native`'s painter |
| K-i | all | the extension's native part; asks out as JSON (*WA* §9) | one; Safari only |
| N-rn | the planner's 670 as they are; the downloader's logic over stand-ins (*WA* §3); the Rust | every screen (1 312 replaced), the paint, the view; ~1 000 lines in the trial | two clients (browser, app); screens shared across platforms |
| N-fl | the Rust | every screen in Dart; ~1 100 in the trial | two clients |
| N-co | the Rust | every screen in Kotlin; ~1 200 in the trial, bindings generated | two clients |
| N-ma | the Rust | every screen in C# (not run) | two clients |
| N-ru | the Rust, `client/native`'s plan | every screen in a Rust toolkit (not run) | two clients, one language |
| N-pl | the Rust | every screen twice, in Swift and in Kotlin (not run) | three: the browser's and one a platform |
| N-js | the planner (*theory*), the Rust | timers, a bridge, every screen per platform | two clients; screens twice |
| B | all | nothing; the frames held ahead are owed (*WA* §6 trial 3) | one |

## 3. The transport each can have, and what it costs

**The server's cost**, *measured* ([`load-by-transport.md`](https://github.com/dary-dc/wt-pacs/blob/a5e352555376714f8cd95fcb986eaac7c6045cae/docs/server/evidence/load-by-transport.md) §7 at `a5e352555`, as corrected there 2026-12-23,
on `claude/native-load-run`, PR 777). Fixtures and limits as it names them: one synthetic series
(`dbts_b1`'s 50 frame sizes, random bytes), GitHub `ubuntu-24.04` runners with 4 cores, the server on core 0 with the
router's softirq, a kernel link, 40 ms each way, 20 Mbit/s a session, Chrome 158 headless, **N = 1 and 16 only**, no
phone, no radio; WT at N = 16 saturates the server's core first, so its N = 16 range rests on 5 of 8 cells. Per MB
needed, the server's CPU against the WebSocket's, round-paired, the range over links, N and runs, on two bounds: the
process alone, **the ceiling** (TCP's paced sends and ACKs run in softirq, outside WS's process; QUIC's in it), and the
process with core 0's softirq, **the other bound** (it carries the router's and clients' work too, pulling toward 1);
neither is the server's alone (there). Memory and bytes are the main grid's medians a visit:

| transport | rows that can use it | server CPU a MB, × WS: process (ceiling) | process + core 0's softirq | memory a session | sent a byte needed |
| --- | --- | --- | --- | --- | --- |
| WebSocket (WS) | K-g; the browser's fallback in K-f and B | 1 (0.84–2.75 ms/MB in the process) | 1 | 8.4–9.5 MB, 3.6–4.2 of it the kernel's | 1.04–1.10 |
| WebTransport, Chrome (WT) | K-f1, K-f2, B | 5.4–25.9 | 1.4–9.3 | 15.3–16.8 MB | 2.07–2.63 |
| raw QUIC, `client/native` on quinn (NQ) | K-a to K-d (the part), K-h, every N row | 5.8–14.6 | 1.1–5.9 | 15.7–16.5 MB | 1.23–2.76 |
| either QUIC with the server's bounded sender | the same | WT 1.8–6.8, NQ 3.4–13.1 | WT 0.65–2.9, NQ 0.95–5.1 | 14.2–16.5 MB | 1.06–1.14 |
| HTTP/3 `fetch` through a door | K-e; Cronet or HttpEngine as a part | **not measured** | **not measured** | **not measured** | **not measured** |
| Network.framework QUIC as a part | K-a to K-d on iOS | **not measured** | **not measured** | **not measured** | **not measured** |

**The phone's cost** is measured for one way on one phone: K-a, the page kept over our QUIC in the app with the loopback link, on one S23, 1.33 × Compose's peak memory and 1.83 × its processor, about Chrome's, the app a debug build beside the browser's release, so no verdict (*measured*, 2026-12-27; the build *corrected 2026-12-28*, [`links-on-a-phone.md`](links-on-a-phone.md); [`../README.md`](../README.md) §Results; *corrected 2026-12-27*: it read "is **not measured** for any way on a phone"). On one emulator (2026-12-24, *measured*, ratios only,
[`client-cost-emulated.md`](client-cost-emulated.md)) the page kept took 1.98 × Compose's memory at peak, 1.56 × after
the visit (1.90 × and 1.49 × recomputed 2026-12-25 with other apps' processes out, there §Recomputed) and 1.73 × its processor, its web view's renderer most of it, and Chrome as much as the page kept (*corrected
2026-12-26*: its QUIC ran in a relay on the runner, not in the app, so these are the page's ratios, not K-a's;
`client-cost-emulated.md` §The arms). What is known bounds it from the side: on one S23 no link between page and app bound a
fill, the scheme 10.98 ms a paced frame against 53–65 ms on the network (*measured*, `local-link-cost.md` §6, cited by
*WA* 5.2); on a 4-vCPU container a native fill took 0.43–0.48 of the browser's on loopback and tied on a clean relay
(*measured*, `docs/native/README.md` M2, desktop x86, lavapipe; not a phone). A runner can compare the ways' memory and
processor between interleaved arms on one emulator; §9 names it.

## 4. Who maintains what each rests on

From deps.dev and OSV.dev (R13, R14) and a year of each project's default branch (R15), raw rows in
[`routes-compared/`](routes-compared/). *Latest* is the registry's default version and its date; *ours* is the
version our lock or a trial pins. *Committers* counts distinct author names on the default branch from 2025-12-24 to
2026-12-24, bots dropped (*derived*; a name is not a person). *Advisories* are OSV's, aliases merged, with those open
at our version. *Fixes reach users* by our app's release unless the platform ships them.

| dependency | rows | licence | maintained under | latest · ours | committers (commits) | advisories (open at ours) | fixes reach users by |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Android System WebView (Chromium) | K-a–K-g | the Chromium project's (not read) | the platform | every 6 weeks: "We release a new version every 6 weeks" (R9) | not counted (not on GitHub) | not read | the WebView's own update, outside our release (R9) |
| WKWebView, WebKit, JavaScriptCore | K-a–K-i, N-js (iOS) | not read for this page | the platform; `WebKit/WebKit` mirror | with iOS: 27.3.1 on 2026-12-21 (R7) | 402 (26 612) | WebKit CVEs in iOS 27's notes: 9, 31, 0, 27, 1 by release (*derived*, approximate) | an iOS update only (R7) |
| Network.framework | K-a on iOS | the platform's | the platform | with iOS | closed source | not read | an iOS update |
| `androidx.webkit` | K-b3–K-d | Apache-2.0 | the platform's Jetpack | 1.18.0 stable, 2026-10-21; trials 1.19.0-alpha04 (R11) | not counted | none found | our release |
| `androidx.javascriptengine` | N-js (Android) | Apache-2.0 | the platform's Jetpack | 1.1.1, 2026-09-23; 1.2.0-alpha01 (R12) | not counted | none found | our release; its engine is the WebView's (*WA* 5.14) |
| Cronet (embedded) · HttpEngine | K-a part (Android), K-e door | "non-standard" (R13) · the platform's | the platform | 500.1.0, 2026-10-01 · API 34 | not counted | not read | ours · the platform's |
| quinn, quinn-proto | K-a–K-d part, K-h, every N row | Apache-2.0 OR MIT | `quinn-rs` (community) | 0.11.12 · 0.11.11; proto 0.11.19 · 0.11.19, **both patched in-tree** | 92 (401) | proto 12, 10 of them in 2026 (panics, memory exhaustion), quinn 1 (0 open) | ours: bump the tarballs, reapply our patches; the gate audits patched crates as their originals |
| `wtransport` | as quinn | Apache-2.0 OR MIT | **one person's account**, patched in-tree | 0.7.2, 2026-08-11 · 0.7.2 | 8 (30) | none | ours |
| rustls · ring | as quinn | Apache-2.0 OR ISC OR MIT · Apache-2.0 AND ISC | `rustls` · **one person's account** | 0.23.49 · 0.23.46; 0.17.14 (2025-03-11) · 0.17.14 | 52 (1 321) · 9 (194) | rustls 7, 5 in 2026; ring 2 (0 open each) | ours |
| tokio | as quinn | MIT | `tokio-rs` | 1.55.0 · 1.53.3 | not counted | 7 (0 open) | ours |
| wgpu · winit | K-h, every N row's paint; N-ru's window | Apache-2.0 OR MIT · Apache-2.0 | `gfx-rs` · `rust-windowing` | 31.0.1, 2026-12-05 · 30.0.1; 0.30.13, 2026-03-02 · same | 214 (1 708) · 69 (174) | none | ours |
| uniffi · `jni` | K-a part, N-co, N-rn (Android) | MPL-2.0 · Apache-2.0 OR MIT | `mozilla` · `jni-rs` | 0.33.0, 2026-11-25; 0.22.5, 2026-12-15 | 61 (341) · 14 (96) | none | ours |
| OpenJPH · dav1d · xxHash | every row (WASM in a page, native in N) | "non-standard" in deps.dev (R13; not read further) | `aous72` · `videolan` · `Cyan4973` | not read | 29 (147) · 29 (291) · 14 (213) | not read | ours (in a page and in an app alike) |
| React Native, Hermes | N-rn | MIT | `facebook` | 0.89.1, 2026-12-15 · **trial 0.81.6, "Unsupported"** (R4) | 459 (3 918) · 88 (1 400) | RN 1 (2020) | ours, within its latest 3 minors (R4) |
| uniffi-bindgen-react-native · Nitro | N-rn | MPL-2.0 · MIT | **one person's account** · `margelo` | 0.31.0-8, 2026-11-24 · 0.37.2, 2026-11-03 | 24 (127) · 32 (407) | none | ours |
| Expo (only if `expo/fetch`) | N-rn | MIT | `expo` | 58.1.5, 2026-12-22 | 629 (8 324) | 2 (2020, 2023) | ours |
| Flutter, `dart:ffi` | N-fl | BSD-3-Clause | `flutter`, `dart-lang` | trial `ffi` 2.2.0 | 473 (6 141) · 59 (588) | not read | ours, on the current stable only (R10) |
| Compose Multiplatform, JNA | N-co | Apache-2.0 · LGPL-2.1-or-later or Apache-2.0 | `JetBrains` · `java-native-access` | runtime 1.14.0-alpha01, 2026-12-18; JNA 5.19.1 · trial 5.17.0 | 38 (1 245, the core fork) · 10 (59) | none | ours |
| .NET MAUI | N-ma | MIT | `dotnet` | 11.0.20, 2026-12-07 | 135 (3 974) | none | ours; servicing monthly (R5) |
| Slint · egui | N-ru | "non-standard" (R13; not read) · Apache-2.0 OR MIT | `slint-ui` · `emilk` | 1.19.1, 2026-11-24 · 0.38.1, 2026-12-15 | 155 (5 915) · 153 (583) | none | ours |

OpenSSF Scorecard's *Security-Policy* (R13, 2026-08-24) is 0 for quinn, winit, uniffi, `jni`, egui, React Native and
WebKit's mirror; 9–10 for ring, wgpu, tokio, Hermes, Flutter, .NET MAUI, xxHash and `dart-lang/native`; not scored for
rustls, `wtransport`, Nitro, Compose Multiplatform, Slint, OpenJPH and dav1d. A score is a file's presence, not a
practice.

## 5. What each platform's store demands

Every row on iOS meets, as an app, 4.2: "Your app should include features, content, and UI that elevate it beyond a
repackaged website." and 1.4.1: "Medical apps that could provide inaccurate data or information, or that could be used
for diagnosing or treating patients may be reviewed with greater scrutiny." (R1). Every row on Android: "Starting
August 31, 2026: New apps and app updates must target Android 16 (API level 36) or higher to be submitted to Google
Play" (R2).

| rows | iOS | Android |
| --- | --- | --- |
| K-a–K-h | 4.2 bears hardest on the page unchanged (K-f, K-g) (*theory*); a page served from our server is code fetched at run time, against 2.5.2: "nor may they download, install, or execute code which introduces or changes features or functionality of the app" (R1); served from the bundle by the scheme (K-b), it is not (*theory*) | "We don't allow apps whose primary purpose is to ... provide a webview of a website without permission from the website owner" (R3): the site is ours (*derived*) |
| K-f2 | — | the site and app verified by Digital Asset Links: "the app and the site it opens are expected to come from the same developer. (This is verified using Digital Asset Links .)" (R8) |
| K-i | a Safari extension ships inside an app (not read further) | — |
| N rows | 4.2 and 1.4.1 only; 2.5.6 does not bear: "Apps that browse the web must use the appropriate WebKit framework" (R1), and these browse nothing (*derived*) | the target level only |
| B | none: no app | none |

## 6. What each exposes

*Theory* throughout but where a source or a measurement is cited.

| rows | what an attacker reaches | certificate checks | where the decoders run |
| --- | --- | --- | --- |
| K-a | a listener on the phone's loopback any local app can dial, so the part needs a per-launch secret; the bridge | the part's own (rustls, our pin) | WASM in the web content process |
| K-b, K-c, K-d | the bridge: what the page may ask the app; no socket | the part's own | as K-a |
| K-e, K-f, K-g | the web view alone; no bridge; WebTransport off in Lockdown Mode (*WA* 9.5) | the platform's | as K-a |
| K-h | the bridge, a gesture a message (24 a 24-slice scroll, *measured*, [`paint-under-page.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-trial-paint-under-page/docs/native/evidence/paint-under-page.md)); our painter in the app | the part's own | native, in the app's process |
| K-i | the extension's JSON messages | Safari's | WASM in Safari |
| N rows | no web engine; the server's bytes parsed by our Rust and by C decoders in the app's process, outside any browser sandbox | ours (rustls, our pin) | native, in the app's process |
| N-js | as N; Android's engine runs in "a connection to an isolated process" (*WA* O95) | ours | native |
| B | the browser alone | the browser's | WASM in the browser |

## 7. What breaks it, and what is tested each release

| rows | what can change under us | tested each release |
| --- | --- | --- |
| K-a–K-g on Android | the WebView, every 6 weeks (R9); K-e's move rests on a default that its own header says is not WebView's (*WA* O5), measured to hold on WebView 133 and 162 | the viewer on the WebView's stable and beta, every 6 weeks (*derived*) |
| K-a–K-i on iOS | WKWebView with each iOS: WebTransport present on 26.4 and 26.5, absent on 26.2 (*measured*, [`viewer-over-its-own-webtransport.md`](https://github.com/dary-dc/wt-pacs/blob/claude/web-view-own-transport/docs/native/evidence/viewer-over-its-own-webtransport.md)) | the two latest iOS, at each point release |
| K-c2 | iOS 27 only | — |
| K-d | an alpha API (*WA* O13, O14) | each `androidx.webkit` release |
| N-rn | three supported minors at a time, a minor every 2 months by its schedule (R4): an upgrade about every 6 months (*derived*) | the module and its binding at each upgrade |
| N-fl | security fixes on "the version of Flutter currently on the stable branch" only (R10) | each stable |
| N-ma | "A major version of .NET MAUI receives support for a minimum of 6 months after a successor ... ships." (R5) | each major |
| N-co, N-ru, N-pl | wgpu's majors (30 to 31 between the trials and today, *derived*); Compose Multiplatform's iOS "Stable" (R6) | the paint on each wgpu major |
| every app | the store's yearly target level (R2) | each platform SDK |
| B | the browser | as today |

## 8. What survives a network change

As README's table and *WA* 5.12, unchanged by this page: on Android, K-e **moves** (*measured*, emulator, 20 of 20
switches per WebView); the parts of K-a–K-d and the N rows' Rust session re-dial or move by a rebind (*measured* for
K-c, N-rn, N-fl, N-co on the emulator; *theory* for the rest); K-f re-dials as in the browser. On iOS every row re-dials
(*theory*; no change ran) except a Network.framework part with `.handover` (*source*, untried), and every way re-dials
after a long absence (*WA* O78).

## 9. What would change a choice

**On a runner, queued** ([`client-cost-emulated.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-client-cost/docs/app/evidence/client-cost-emulated.md), its decision and predictions): the app's processor time and
memory for one visit, K-b (scheme, the page kept) against N-co (Compose, no web view) against B (the browser), arms
interleaved on one Android emulator on one runner; quoted only as ratios between arms there. It decides whether the
page kept costs the phone enough more than no web view to weigh in README §Open 5.

**On a phone, for the owner** (no row: nothing here runs on a phone): the same three arms' memory and battery on one
phone; a change with a frame on the wire in K-b and N-co; a change on an iPhone, a Network.framework part with
`.handover` among them.

## 10. Corrected after review (2026-12-24)

A blind review found three faults and six minors; each is corrected in place above:

* §1 lacked the copies, threads and decode the question asked: its last column now gives *WA*'s cell per row.
* §3 quoted `54e5a2383`, before its source's correction, and called 6–13 × "any QUIC"'s CPU, which is NQ's medians alone.
  It now cites `a5e352555` and gives both bounds; "several times more" holds only on the ceiling.
* Queue-row names gave way to the pages they point to.
* Minors: the files counted are listed, and two counts corrected (screens 1 312, not 1 324; the decoders' glue 792, not
  1 022, so the page's 5 829, not 6 071; `client/native/src` 2 256 without tests, not 3 085); the carrier 195 lines, as its
  trial; `uniffi-bindgen-react-native` under one person's account in answers 5 and 7; `quinn` patched in-tree as well;
  OSV's by-version query and the aliases in the raw rows, none open at our pins (unchanged); each answer two lines.

## Fixtures and limits

* Nothing built or run here. Counts read at `claude/release-v0` `8d8f81d40`; the trials' counts as their pages give.
* The server's cost: [`load-by-transport.md`](https://github.com/dary-dc/wt-pacs/blob/a5e352555376714f8cd95fcb986eaac7c6045cae/docs/server/evidence/load-by-transport.md) §7's fixtures only (§3): runners, a kernel link, N ≤ 16, synthetic bytes, no phone.
* Dependency facts are a registry's and a repository's state on 2026-12-24; committers are names on a default branch,
  bot-like names dropped by a pattern, not people; advisories are OSV's, which lists none for unregistered C projects
  (OpenJPH, dav1d) and for the platforms; Apple's CVE counts are a script's reading of its notes, approximate.
* Licences are deps.dev's; "non-standard" means its reader found a licence file it does not classify, read no further.
* The App Store and Play rules are as quoted; how a reviewer applies 4.2 or 2.5.2 to one app is not known.

## Sources (fetched 2026-12-24 UTC)

* R1 App Store Review Guidelines, `developer.apple.com/app-store/review/guidelines/` (1.4.1, 2.5.2, 2.5.6, 4.2).
* R2 Target API level requirements for Google Play apps, `support.google.com/googleplay/android-developer/answer/11926878`.
* R3 Google Play, Spam policy, "Webviews and Affiliate Spam", `support.google.com/googleplay/android-developer/answer/9899034`.
* R4 React Native releases, `reactnative.dev/docs/releases`: "we're committed to maintain the latest 3 minor series"; 0.81.x "Unsupported", 0.89.x "Active".
* R5 .NET MAUI support policy, `dotnet.microsoft.com/en-us/platform/support/policy/maui`.
* R6 Kotlin Multiplatform, supported platforms, `jetbrains.com/help/kotlin-multiplatform-dev/supported-platforms.html`: "Compose Multiplatform UI framework Platform Stability level Android Stable iOS Stable".
* R7 Apple security releases, `support.apple.com/en-us/100100`, and iOS 27's notes 149034, 149230, 149715, 150141, 150281 (27.3.1: "Published Date: December 21, 2026").
* R8 Trusted Web Activity overview, `developer.chrome.com/docs/android/trusted-web-activity/overview`.
* R9 Chromium `android_webview/docs/faq.md` at HEAD: "WebView needs regular security updates just like your browser. We release a new version every 6 weeks to make sure you stay safe while using apps on your phone."
* R10 Flutter security, `docs.flutter.dev/security`: "We commit to publishing security updates for the version of Flutter currently on the stable branch."
* R11 `androidx.webkit` releases, `developer.android.com/jetpack/androidx/releases/webkit`: stable 1.18.0 (October 21, 2026), alpha 1.19.0-alpha04 (December 16, 2026).
* R12 `androidx.javascriptengine` releases, `developer.android.com/jetpack/androidx/releases/javascriptengine`: 1.1.1 (September 23, 2026), 1.2.0-alpha01 (November 18, 2026).
* R13 deps.dev API v3, `api.deps.dev/v3/systems/<system>/packages/<name>` and `/v3/projects/<repo>` (licences, default versions and dates, OpenSSF Scorecard of 2026-08-24): `routes-compared/packages.json`, `projects.json`, by `packages.py` and `projects.py`.
* R14 OSV.dev, `api.osv.dev/v1/query` by package (`packages.json`'s `osv_all`), and for the crates our lock pins by package with aliases and by package and version (`osv-ours.json`, `packages.py --ours`); ids sharing an alias are one advisory.
* R15 Each project's default branch on GitHub, `git log --since=2025-12-24`: `routes-compared/committers.txt`, by `committers.sh`.

## For the owner, in plain words

Every way of putting the viewer in a phone app has been looked at from the platforms' own documents, and most have been
tried on emulators, but none but the page kept with the loopback link has been measured on a phone (*since 2026-12-27*: one S23, its cost about Chrome's from a debug build of the app, no verdict), none timed on a phone or tested on an iPhone network change, and none has had the
phone's memory or battery measured, so "most efficient" can be answered only for our server today. There, the plain
WebSocket is cheapest. Any QUIC connection, the browser's or an app's, costs the server's own process 5 to 26 times
the WebSocket's processor time; counting the kernel's work the WebSocket does outside it, 1.1 to 9 times, so more in
every case but by an amount the run cannot pin between those two. It holds about twice the memory, and the bounded
sender already proposed cuts much of the processor time. Keeping the whole current
viewer is possible only if the app shows our web page and changes just how the bytes arrive; every other way rewrites
the screens and becomes a second viewer to keep. The page-kept ways depend on the phone's web view, which Google
updates every six weeks on Android and Apple only with iOS updates, so each release has to be retested on them. The
other ways depend on large frameworks with their own upgrade clocks and move the security-sensitive parts (encryption
checks and image decoders) into our own app. A few pieces we would rely on are maintained by a single person, and one
Android feature is still alpha. One emulator measurement of the phone's memory and processor per way is queued; the
phone measurements are yours to schedule.
