# Which of the product's features each app route gives, where our Rust holds the connection

*Written 2026-12-25 by one session. **Read, not run**: nothing was built or run for this page. Each cell names the file,
the trial or the source that holds it; the label there stands. Labels: **measured** (a trial's rows, behaviour on an
emulator or a simulator only, no phone), **read** (code at the path and commit named), **source** (quoted in the page
cited), **derived** (from those), **theory**. Every line count to write is an **estimate** (*theory*), sized from the
code that does the same thing today, named in the cell.*

**Decides nothing by itself.** It is the owner's table: for each feature of today's viewer and each feature wanted,
what each route gives, and what each route still has to write to equal today's viewer.
[`features-by-route.md`](features-by-route.md) crosses the web engine's needs with the routes; this page crosses the
product's features.

**The routes** (the owner, 2026-12-25: our own transport is the point of an app; a page that dials for itself is the
baseline, not compared). Our Rust holds the connection in every column. Short names follow
[`routes-by-channel.md`][rbc] (K-a to K-d, K-h, N-pl and the rest):

| column | the route | its nearest trial |
| --- | --- | --- |
| **A** | the page draws; frames cross a link from the native part (K-a to K-d) | the viewer in a shell over a relay [vs]; the same over the app's scheme and Android's message port [ns] |
| **B** | the page keeps its controls; the app does the network, the decoding and the paint under a transparent page (K-h) | [pu]: the slider and the finger scroll only, not the whole viewer |
| **Cn** | no web page; screens in Kotlin on Android and Swift on the iPhone (N-pl) | Android: the Compose trial's Android half [co]; iPhone: the Swift trial [sw] |
| **Cc** | screens in Compose Multiplatform (N-co) | [co] |
| **Cr** | screens in React Native, the browser's planner run as it is (N-rn) | [rn] |
| **Cf** | screens in Flutter (N-fl) | [fl] |
| **Cu** | everything in Rust, screens in a Rust toolkit (N-ru) | none on a phone; `client/native`'s desktop window; a Slint window on one emulator and one simulator, behaviour only (*corrected 2026-12-25*) |
| **Cv** | screens in Valdi, TypeScript compiled to native views ([ws] §7) | none: read only |

**The marks.** **W** works today (the trial named); **R** ours has it, not shown there (`client/native` in Rust, or the
page's own code in A and B); **T** to write (lines, from what); **P** needs something of the platform (named);
**X** not possible (its source). And / iOS split a cell where the two systems differ.

**What every trial ran.** One series, `dbts_a1`, 56 HTJ2K frames of 12 bits (`docs/FIXTURES.md`); the visits *open,
fill, jump, scroll*, called from code: no trial dispatched a real gesture to a native screen ([sw] §Side by side), and
[pu]'s gestures were DOM pointer events. Every frame was checked by its digest and every kept paint was equal to the
reference to the code in [rn], [fl], [co], [sw] and [pu]. No AV1 series ran in any app trial.

## What every route shares

Wherever our Rust holds the connection, two pieces are owed before any column can serve the deployment. They are
counted once here and not repeated in the table. A third is owed only where the core dials once.

* **The series named on the raw connection.** "A raw connection does not yet say which series it wants, so it cannot
  serve the deployment" (*source*, [`decision.md`][dec] §For the owner). The fix is named there (§The table, step 7):
  "the ask's address text defined once in `common/fod` and carried on raw QUIC as the first message". About 30 lines,
  client and server together (*theory*).
* **Noticing a change.** The system tells the app: Android `NetworkCallback`, iOS `NWPathMonitor` (*source*,
  [`decision.md`][dec] §1). That is tens of lines for each system (*theory*); the lab's Linux equivalent is 102 lines.
  The Rust already acts on the news: `client/native/src/view.rs` `sessions` dials the new session first and drops the
  old one afterwards, "make-before-break" (*read*).

**Owed only where the core dials once: a loss longer than one dial.** "The Rust window dials once; a failed dial ends its
downloader with an error, and that ends the process" (*read*, [`plan-parity.md`][pp] §4): `client/native/src/view.rs`
`redialling`, called by `window.rs`, opens each session with `dial_bounded(url, hash, &Windows::default(), held).await?`.
B's painter dials once too: `dial(url, cert, &Windows::default()).await?` (`lab/app-painter/src/lib.rs` at `3b24e66a2`).
So it is owed in Cu and B, about 8 lines (*estimate*, [`plan-parity.md`][pp] §4); a fix is queued in the work ledger. It is not owed in Cn, Cc, Cr or Cf: their trials' cores (`lab/compose-app/core`, `lab/rn-app/core`,
`lab/flutter-app/core`; the Swift trial's core is the Compose core, `use compose_app_core as core` at `1c84df7b6`) run
`view.rs` `sessions`, which dials until it succeeds, `Ok(s) => break s` or else `tokio::time::sleep(RETRY).await`, with
`RETRY` 500 ms and no limit, and dials again once a session ends and frames are still wanted (*read*). In A and Cv it
depends on which of the two functions their native part calls; neither part is written (*theory*).

The plan, meaning the order of the asks, the memory store and the exact frame, is the browser's own JavaScript in A
and in Cr (and, by *theory*, in Cv). In B, Cn, Cc, Cf and Cu it is `client/native`'s plan, which lacks whole behaviours
of the release ([`plan-parity.md`][pp] §4). The Rust it would take is about 60 lines for the differences a reader
meets, plus each behaviour that is missing, given in its row below.

## The features we have (the release's tip, `claude/release-v0` `851d5130c`)

| feature, in the reader's words | A | B | Cn | Cc | Cr | Cf | Cu | Cv |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **opening a series** (the list, its metadata, the dial) | W both [vs], over a stand-in relay (`lab/loopback-relay`, 269 lines of Rust) | W both [pu]: the app opened it; the page passes its series and metadata, which it fetched itself: T, one message | W both ([co] Android, [sw] iPhone); T: fetching the metadata, ~40 lines and an HTTP client (the trials read it from a bundle: `window.rs` `--bundle`, "stands in for the metadata a viewer would be served"); the list in each language, from `list.js` + `list.html` (139 + 43) | W both [co]; T as Cn, the list once | W both [rn]; T as Cc | W both [fl]; T as Cc | R (`transport.rs` `dial`); T as Cc | R; T as Cc |
| **the four presets** (*data usage*) | R (`view/presets.js`; `localStorage`, [fr] n20) | T: ~5 lines for *on demand*, ~29 for the keep part of *wider* and *whole series* ([pp] §4) | T as B; the setting's screen, from `list.js` | T as B | the decoding part runs: `controller.js` untouched [rn]; T: the keep part, ~29 lines in the core | T as B | T as B | T as Cr (*theory*: the planner loads as CommonJS, [ws] §7) |
| **stepping** (a key, the wheel, a tap) | W iOS (the probe's steps in WKWebView, [pr] Verdict 4); R on Android | R (the page's keys and wheel), each step a message as in [pu] | the step W (`show(i)` from code); T: keys and wheel, from `viewer.js` (20 + 5) | as Cn, once | as Cc | as Cc | as Cc (`window.rs` already steps on arrows and the wheel: *read*) | as Cc |
| **scrolling** (one finger, the slider) | W both [vs] | W both [pu]: a 24-slice scroll is 24 messages and 24 exact paints | the scroll W from code; T: the slider and one finger, from `slider.js` and `touch.js` (14 + 103 + 8) | as Cn, once | as Cc | as Cc | as Cc | as Cc |
| **jumping** (to any slice) | W both [vs] | W both [pu]: 1 message, 1 paint | W from code; T: the gesture, within *scrolling* | as Cn | W [rn]; T as Cc | W [fl]; T as Cc | R | R |
| **cine** (play and pause) | R (`view/clock.js`; timers in a worker, [fr] n19) | R (`client/native/src/clock.rs` `Cine`, the lab's timer cine); T: the button's message | R (`clock.rs`); T: the button, from `viewer.js` (7) | as Cn | as Cn | as Cn | R (the window has `--cine-hz`) | as Cn |
| **contrast** (window and level) | R (the page's drag) | R (`paint.rs` `Voi`; `window.rs` drag sets the window); T: the drag's message | R (`paint.rs`); T: the drag, from `viewer.js` (21) and `touch.js`'s one-finger mode | as Cn | as Cn | as Cn | R (a drag sets the window in `window.rs`) | as Cn |
| **zoom and pan** | R (the page's pinch, keys and wheel) | R (`paint.rs` `View`: zoom, pan, rotate, flip); T: the pose in a message | R (`paint.rs` `View`; the trials paint at zoom 1); T: pinch and pan, from `touch.js` and `viewer.js` (16) | as Cn | as Cn | as Cn | as Cn (`window.rs` toggles fit and 1:1 only) | as Cn |
| ***Lossless*** (the exact slice on request) | R (`pair.js`, `controller.js`) | T: ~130 lines, from `controller.js`'s 68 for the slice asked exact ([pp] §4) and `pair.js`'s second series (62 + 52 in `viewer.js`, [sw]); the button stays the page's | T as B; the button and its mark, from `viewer.js` | as Cn | the controller's part runs [rn]; T: the second series in the core, ~60 (*theory*) | as Cn | as Cn | as Cr (*theory*) |
| **the check of every frame** | W both [vs] (the fill exact) | W both [pu], 56 of 56 | W both, 56 of 56 ([co], [sw]) | W both [co] | W both [rn] | W both [fl] | R (`verify.rs`) | R |
| **the AV1 view and the HTJ2K original** | HTJ2K W [vs]; AV1 R (dav1d in WASM, [fr] n4, n6) | HTJ2K W [pu]; AV1 R (`decode.rs`, its test `every_committed_frame_decodes_to_its_digest` covers the AV1 payloads) | as B | as B | as B | as B | as B | R |
| **the cache of a visit** (coded frames kept, read again rather than asked again) | And W ([fr] n8: 56 of 56 from the cache in the shell); iOS W from 26, X below 26 (no OPFS, [fr] n8) | R (`client/native/src/cache.rs`: a file a frame, checked on read); T: wiring it into the app, ~10 | R; T as B | R; T as B | R; T as B | R; T as B | R (`window.rs` `--cache`) | R; T as B |
| **two slices side by side** | not a feature of the viewer at this tip: only `view/controller.test.mjs` "two exact slices side by side" exists, about two neighbours asked exact; read as a want: T everywhere, a second view (*theory*) | T | T: a second surface (`paint.rs` `Painter::draw` draws to any target: *read*) | T | T | T | T | T |
| **the strip** (`?strip=1`, a lab view) | R (`viewer/strip.js`) | T: the store's state from the Rust in messages (*theory*) | T: 105 lines' worth from `strip.js`, and the store's state (`controller.strip()`'s, in Rust) | as Cn, once | as Cn | as Cn | as Cn | as Cn |
| **full screen** | And R (the Fullscreen API from WebView 71, [fr] n25); iOS: possible if the app sets `isElementFullscreenEnabled` (iOS 15.4), not documented on an iPhone (`webview_ios: false`, Safari "Only available on iPad"), else the app's own full screen: P (*corrected 2026-12-26*, it read "the page's API no": [`features-by-theory.md`](features-by-theory.md) [w2]) | as A | P: hiding the system bars, Android `WindowInsetsControllerCompat.hide`, iOS `prefersStatusBarHidden` (*source*, [`features-by-theory.md`](features-by-theory.md) [p13, p14]; *corrected 2026-12-26*: it read "*theory*, not read") | P as Cn | P as Cn | P as Cn | P as Cn | P as Cn |
| **the report** (telemetry, its switch, the one-time ask) | R (`telemetry.js`; `sendBeacon`, [fr] n27, n28) | T: the native numbers (wire, decode) passed to the page's report in messages | T: ~150 lines in Rust, shared by all C routes, from `telemetry.js`'s 158; the switch and the ask per toolkit (54) | as Cn, the screen once | as Cc | as Cc | as Cc | as Cc |
| **shared links** (a link that opens the viewer, a dialling link) | R in the page (`dial-link.js`, 67); P: a link that opens the app needs App Links on Android and Universal Links on iOS ([fr] n32; without them "the browser opens instead") | as A | P as A; T: the link's fields read in the app | as Cn | as Cn | as Cn | as Cn | as Cn |
| **the WebSocket where UDP is blocked** | R: the page's own WebSocket to the server stays (`ws-session.ts`), "Check once that the page's WebSocket still serves a network that blocks UDP from inside the app" (*source*, [`decision.md`][dec]) | T: a WebSocket client in Rust, ~100 lines (*theory*), from `ws-session.ts` (75) and `docs/WIRE.md` §The WebSocket mapping; `client/native` speaks raw QUIC only (*read*) | T as B | T as B | T as B | T as B | T as B | T as B |

## The features we want

| feature wanted | A | B | Cn | Cc | Cr | Cf | Cu | Cv |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **going on across a network change** | And W ([ns]: through an emulated change by dialling again, 8 of 9); iOS not run | R (`view.rs` `sessions`); P: noticing (shared) | And W ([co]: one re-dial per change, 2 of 2); iOS not run | And W [co]; iOS not run | And W [rn]; iOS not run | And W [fl]; iOS not run | R | R |
| **a connection opened early or kept ready** | R: the dial needs only the URL and the hash (`transport.rs` `dial`), so the part can dial before the metadata; ready on mobile: P (Android `requestNetwork`, `Network.bindSocket`, *source*; iOS a second `NWConnection` on a required interface, *theory*, [`decision.md`][dec] §1); T: a second session object (*theory*) | as A | as A | as A | as A | as A | as A | as A |
| **moving** (the same connection on the new network) | T: quinn's `Endpoint::rebind` (*source*); the lab's switch client does it (`lab/switch-client/src/run.rs` `rebind_abstract`, *read*; Linux, [`migration-arms-emulated.md`](../../native/evidence/migration-arms-emulated.md)); `client/native` does not; tens of lines (*theory*). iOS `.handover` is only for a part on `Network.framework`, which our Rust is not; Apple documents it for a QUIC connection (*corrected 2026-12-27*: it read "for Multipath TCP, not for QUIC"; [`features-by-theory.md`](features-by-theory.md) [p8b]; untried) | as A | as A | as A | as A | as A | as A | as A |
| **0-RTT** | T, the same in every route: "needs three server changes and a client that keeps its ticket and token"; "quinn has it"; verdict "not now", *provisional* ([`decision.md`][dec] §The table, step 3, §1) | as A | as A | as A | as A | as A | as A | as A |
| **the ordered list of wanted frames** (the server keeps the client's order) | T: a wire change and the server's queue, proposed, not built (`docs/WIRE.md` §Proposed: one queue); our side's order is already the page's | as A on the wire; our side R (`view.rs` `Asking` holds the ordered want) | as B | as B | as A (the order is the JavaScript's) | as B | as B | as Cr |
| **memory that follows the device** | T: the app hears the signal and tells the page, whose budget is fixed today (256 MiB); a page alone hears nothing ("a tab is killed with nothing seen", [`decision.md`][dec] §1) | P: iOS `os_proc_available_memory`, Android `onTrimMemory` (*source*, [`memory-that-follows-the-device.md`](../../native/evidence/memory-that-follows-the-device.md) §1); R: `Store::new(budget)`; T: the rule (*design*, there) | as B | as B | as B | as B | as B | as B |
| **the choice of network** | P: Android `bindSocket` on the socket's descriptor (*source*); iOS `requiredInterfaceType` is Network.framework's, for our Rust's BSD socket not documented (*corrected 2026-12-26*, it read "*theory*: not read": [`features-by-theory.md`](features-by-theory.md) [p5, p6]); T: tens of lines ([`decision.md`][dec] §1) | as A | as A | as A | as A | as A | as A | as A |
| **frames kept on the phone between visits** | And W (OPFS, [fr] n8); iOS from 26 only; eviction "not known" for an app-scheme origin ([fr] n9) | R (`cache.rs`); P: a folder the system keeps, Application Support on iOS and `getFilesDir` on Android, not the caches, which are purged (*corrected 2026-12-26*, it read "*theory*: not read": [`features-by-theory.md`](features-by-theory.md) [p11, p12]) | as B | as B | as B | as B | as B | as B |
| **a threaded or a hardware decoder** | threaded: And only where the WebView offers isolation (162 yes, 133 no, [fr] n5); on iOS possible if the page is cross-origin isolated (from 15.2), for a page on the app's scheme not documented, and the trial found it never isolated ([vs] Verdict); on Android also by the app's isolation allowlist, androidx.webkit 1.18 (*corrected 2026-12-26*, it read "**X** on iOS" from the trial: [`features-by-theory.md`](features-by-theory.md) [w6, w6b]); hardware: WebCodecs AV1 is off by default in WebKit ([`features-by-theory.md`](features-by-theory.md) [w12]) | threaded R: `view.rs` `decoders` runs N threads (`min(3, cores)`) and dav1d runs one thread per core (`ingest/coded-frames/decode.cpp` `av1_threads`, set to 0 in `decode.rs`); hardware P: Android's AV1 decoder mandatory from 14; on iOS asked at run time by `VTIsHardwareDecodeSupported` (*corrected 2026-12-26*, it read "AV1 by chip not known": [`features-by-theory.md`](features-by-theory.md) [p22, p23]) | as B | as B | as B | as B | as B | as B |
| **computers** | the page and the Rust on five systems in Tauri, at 2 copies a frame or more ([`channels-desktop.md`][cd]); Safari's engine on a Mac stalled the paint 13 to 17 s on test Macs ([`app-on-computers.md`][aoc]) | not read for computers | macOS: the iPhone app on Apple silicon (*source*, [aoc]); Windows and Linux: none | Compose for desktop shares the Rust core ([cd]) | not read here | not read here | W on a Linux desktop: `native-window` (the gate's native window, `docs/WIRE.md` §The raw QUIC mapping) | not read here |

## What each route has to write to equal today's viewer

All of this is an **estimate** (*theory*), sized from the code that does the same today, and a port is not line for line.
It leaves out the two shared pieces above (about 30 lines and the noticing on each system) and the lines each trial
has already written (*measured* there: about 1 000 for Cr, 1 100 for Cf, 1 200 for Cc, 395 for Cn's iPhone half over a
448-line Rust core; B 166 Swift and 248 Rust on iOS, 206 Kotlin and 153 Rust on Android).

**What these numbers do and do not include** (*corrected 2026-12-26*). A's counts the link and the two shells, and
nothing of the viewer, because the page is kept whole. B's and every C's count only what is **added** to
`client/native`, a lab client of about 3 300 lines that already holds a transport, decoders, a painter, a store and a
planner. They do not count that each of those pieces is then a second copy of the page's, kept equal with it for as long
as the browser's viewer ships, nor B's message set between the page and the Rust. Read side by side, A's and B's
totals suggested that decoding and painting natively cost 100 to 200 lines more: they do not. What is kept, replaced,
new or doubled in each route, and what must be kept in step: [`pieces-of-work.md`](pieces-of-work.md).

| route | the plan and the core (Rust) | the screens | the link | about, in all |
| --- | --- | --- | --- | --- |
| A | none: the page's | none: the page's | the product part in place of the relay: our session plus a carrier, 195 lines shared and 87 of Swift for the scheme, 135 of Kotlin for the port (*measured* as built, [`../README.md`](../README.md) §The ways); on iOS the page's start-up guard, the owner's choice 4 there | **~500 to 700**; nothing of the viewer rewritten |
| B | ~60 (differences) + 34 (presets) + 130 (*Lossless*) + 17 (level pictures, `controller.js`) + ~100 (WebSocket) ≈ **340**, + 8 (a loss longer than one dial, above) ≈ **350** | none: the page's | every control's intent as a message, and the store's and the report's state back (*theory*, tens of lines a control on each side) | **~600 to 900** |
| Cn | ≈ 340, as B's plan, + 40 (metadata) + 150 (the report) ≈ **530** | the ~860 lines of controls and pages ([sw] §Side by side), **twice**: Kotlin and Swift | none | **~530 + 2 × 860** |
| Cc | ≈ 530 | ~860 once, in Kotlin | none | **~530 + 860** |
| Cr | ~29 (keep part) + 60 (second series) + 100 (WebSocket) + 40 (metadata) + 150 (the report) ≈ **380**; the plan runs as JavaScript | ~860 once, in React Native | none | **~380 + 860**; its generated binding says it is not for production (*source*, [`../README.md`](../README.md) §Open 3) |
| Cf | ≈ 530 | ~860 once, in Dart | none | **~530 + 860** |
| Cu | ≈ 530, as Cn, + 8 (a loss longer than one dial, above) ≈ **540** | ~860 once, in a Rust toolkit; its window on a phone not run (on an emulator and a simulator, behaviour only) | none | **~540 + 860** |
| Cv | ≈ 380, as Cr (*theory*: our planner loads as CommonJS, [ws] §7) | ~860 once, in TypeScript | none | **~380 + 860**; no build run |

**The wants only some routes can give** (*derived*, from the table):

* **A threaded decoder on the iPhone**: in A not documented for a page on the app's scheme, and the trial found it never isolated ([vs]; *corrected 2026-12-26*, it read "X in A": [`features-by-theory.md`](features-by-theory.md) [w6]); B and every C decode in our Rust, on threads already.
* **Memory that follows the device**: the page hears nothing, so in A the app must pass the news to the page and the
  page must learn to obey it; B and C hold the frames where the signal arrives.
* **Frames kept between visits on iOS below 26**: X in A (no OPFS, [fr] n8); `cache.rs` in B and C.
* **Moving with Apple's `.handover`**: only a part built on `Network.framework`, which puts our Rust off the
  connection; every column here moves by quinn's rebind or does not move.
* **Computers**: A by Tauri, Cc by Compose for desktop, Cu by its window; Cn has no Windows or Linux; the rest are not
  read here.
* The rest of the wants (moving by rebind, a connection kept ready, 0-RTT, the ordered list, the choice of network) are
  the same work in every column, because each lives in our Rust or the server.

## Fixtures and limits

The release's tip `851d5130c` (`claude/release-v0`) for every feature and line count of the browser's code;
`client/native` read there. The trials as reviewed: [rn], [fl], [co] on their pages at this branch; [vs], [ns];
[pu] at `3b24e66a2`. The Swift trial [sw] at `1c84df7b6`, reviewed since with no blocker
(*corrected 2026-12-25*: said not yet reviewed), and the Rust plan's three added cases. Every trial used one 56-frame HTJ2K series, emulators and simulators,
behaviour only: no phone, no time, no AV1 series, no gesture on a native screen. A cell marked R is read in the code
and not run. Cu and Cv were not run anywhere on a phone; Cu's window has since run on one emulator and one simulator,
behaviour only ([`rust-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/rust-app-trial/docs/native/evidence/rust-app.md),
*corrected 2026-12-25*). How far Rust alone goes, the page keeping only its controls, and Valdi's trial may move their columns.

**Nothing to fix from this page.** Two defects it rests on already have their actions: the loss longer than one dial,
owed only in Cu and B (a fix queued) and the series not named on the raw connection, which `decision.md` §7 names as the
native part's first need.

## For the owner, in plain words

In every route compared here our Rust makes the connection, so the features of the network side cost the same
everywhere. That covers carrying on after a network change, keeping a spare connection ready, moving the connection,
0-RTT and choosing the network. Each is written once, in Rust or on the server, whichever route is chosen. Two small
things are owed before any app can serve the real site: the connection must say which series it wants, and the app
must hear from the phone that the network changed. Only where the core is the desktop window's Rust or the painter
under the page (B), which dial once, must the app also learn to keep retrying when the network stays away; the cores
the app trials run already retry.

The routes differ in everything a reader sees and touches. If the page draws (A), today's viewer is kept whole, and
the work is the app's network part and its link to the page, about 500 to 700 lines. (*Corrected 2026-12-26*: the counts
for B and C below are only what is added to our Rust, not the second decoder, painter and planner they keep beside the
page's for good; [`pieces-of-work.md`](pieces-of-work.md).) The price on the iPhone is that
decoding stays on one thread for good. If the page keeps only its buttons (B), the app also decodes and paints, so
the Rust needs what the browser's planner does and the Rust's planner lacks: the presets, the *Lossless* button and the
rest, about 340 lines. Every button must then also become a message to the app. With no web page (C), each of about
thirteen controls of today's viewer, about 860 lines of JavaScript and HTML, is written again: once in Compose,
Flutter, React Native, Valdi or a Rust toolkit, or twice in Kotlin and Swift. The Rust adds about 530 lines, or about
380 where the browser's own planner runs unchanged (React Native, and in theory Valdi).

What the trials have shown is narrower than this table. They opened one series, filled it exactly, jumped, scrolled and
survived a network change on an Android emulator. Nothing was shown on a phone, on an iPhone network change, with an
AV1 series, or with a finger on a native screen. Wherever a cell says "ours has it", the code exists and has not been
run in that route.

[vs]: ../../native/evidence/viewer-in-app-shell.md
[ns]: ../../native/evidence/viewer-without-socket.md
[rn]: ../../native/evidence/react-native-app.md
[fl]: ../../native/evidence/flutter-app.md
[co]: ../../native/evidence/compose-app.md
[fr]: features-by-route.md
[pr]: features-by-route/probe.md
[pu]: https://github.com/dary-dc/wt-pacs/blob/3b24e66a2/docs/native/evidence/paint-under-page.md
[sw]: https://github.com/dary-dc/wt-pacs/blob/1c84df7b6/docs/native/evidence/swift-app.md
[pp]: https://github.com/dary-dc/wt-pacs/blob/5eac1b221/docs/native/evidence/plan-parity.md
[dec]: https://github.com/dary-dc/wt-pacs/blob/aa62b4f8d/docs/app/decision.md
[rbc]: https://github.com/dary-dc/wt-pacs/blob/aa62b4f8d/docs/app/evidence/routes-by-channel.md
[ws]: https://github.com/dary-dc/wt-pacs/blob/321383814/docs/app/evidence/routes-wide-search.md
[cd]: https://github.com/dary-dc/wt-pacs/blob/f424c0e11/docs/app/evidence/channels-desktop.md
[aoc]: https://github.com/dary-dc/wt-pacs/blob/aa62b4f8d/docs/app/evidence/app-on-computers.md
