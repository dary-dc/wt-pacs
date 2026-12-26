# The viewer in a phone app

A subproject started 2026-12-23 at the owner's word: the reader's viewer in an app, phones first (Android and the
iPhone apart), computers second. So far it is documents and lab trials on emulators, simulators and runners, plus one
Android phone's browser sittings. **Nothing here is decided, and the owner has not decided to build an app.** An order
below is a recommendation, never a decision. Rewritten 2026-12-25 with every 12-25 row that is done, and again
2026-12-26 with what the night's reviewed results settled; what is not in is named in §What is not in yet. The work in
flight: [`../lines/app.md`](../lines/app.md). Whether to build the network part native, step by step:
[`decision.md`](decision.md).

Labels: **source** (quoted from the page named), **read** (code or documentation read at a commit), **measured** (a run,
its fixture named), **derived** (arithmetic on those), **theory** (reasoned, not checked). A way's label is no ranking.
A page on another branch is linked there; it has been reviewed unless it says otherwise.

## The owner's rules, first (12-25)

1. **Our own transport is the point of an app** (14:50). A page that dials for itself inside an app is the
   **baseline** every route is measured against, not a route to try first: the web engine's network then sets its limits.
2. **No link inside the app where it can be avoided** (14:50): complexity, efficiency, resources. A link stays a valid way.
3. **The route wanted first is our page kept whole over a native transport, form A** (16:45, before rule 2's order). It
   needs no port back when browsers improve, keeps one decoder and one painter, and needs little native code. The
   page that keeps only its controls (**B**) also costs a second decoder and painter, kept in step with the web's.
   No web page (**C**) costs that and every screen as well. B and C ask the most work, and they come after A here.
4. A borrowed iPhone or Mac is not a way open to us (16:45).

Rules 1 and 2 together leave only the ways with no web page (C). Beside them come B, the page that keeps its controls,
where a few bytes cross per gesture, and then the page that draws, where frames cross. Rule 3 puts A first anyway, so A's first question is the
link between our transport and the page. It is weighed by its total over a session, not by one frame.

```
 A  page (asks, decoders, paint) ── link ── our Rust QUIC ── server     one client; the link is the question
 B  page (controls only) ── gestures ── our Rust core + painter ── server   a second decoder and painter
 C  our screens ── our Rust core + painter ── server                     no link; every screen again
 0  page ── its own WebTransport / HTTP/3 / WebSocket ── server          the baseline, not a route
```

## What our transport brings over the page dialling for itself, and what it costs

Form A against the baseline, both inside an app. **+** what ours brings, **−** what it costs, **=** neither. No verdict:
whether to build is the owner's. No time below is a phone's; emulator, simulator and runner times are between arms of
one run.

| | Android | iPhone |
| --- | --- | --- |
| Wi-Fi lost, mobile up | **+** 0.08–0.09 s median, not decided at 15 pairs (*measured*, emulator, the page with PR 921's dial at a change) | **+** the noticing: WebKit handles no path event (*read*); Apple's system told our QUIC client at its first send, under 0.1 s (*measured*, macOS runners). On an iPhone: not known |
| Wi-Fi back | **=** within 0.1 s (*measured*, emulator); moving the connection would gain 0.20 s in a fill, the first version does not move | not known |
| Wi-Fi silent (up, carrying nothing) | **+** the page gives up its owed frames after six re-dials to the silent Wi-Fi: 12 of 14 fills not done in 120 s, against 5 of 13 for ours; on demand +7.96 s. Both wait for Android to take Wi-Fi off, 10–12 s in or never (*measured*, emulator). Both defects have fixes in flight; the product's native client no longer gives up (reviewed, tests only) | not known |
| both networks down 5 s | **+** 0.14–0.19 s (*measured*, emulator) | not known |
| the address's port changes | **=** no arm waited (*measured*, emulator) | not known |
| a session the web view keeps dead | **+** 0.7–2.8 s in 3 of 16 losses before PR 921, which takes it back (*measured*, emulator; that review is owed) | not known |
| a lossy link | **=** our QUIC without a browser is at least as good as the page's WebTransport (*measured*, Linux runners, 20 Mbit/s, Chrome 158, no change). On a phone: not known | not known |
| a sender faster than the client drains | **−** our Rust QUIC client loses 4.4× Chromium's packets at the same 256 KiB socket under the server's default `bbr`, and is sent 1.44× each byte needed against 1.11×; the server's loss bound brings it to 1.16–1.21× (*measured*, emulator, loopback) | not known |
| a frame asked alone | **=** with the server's loss bound, 21.4 against 21.7 ms decode off, 47.0 against 48.7 on; under `bbr` ours waits in ~30 ms steps (43.6 ms against 14.3 with the bound) (*measured*, emulator) | **−** every way into the page waits for its main thread, +18 to +35 ms p50 (*measured*, simulators); the page's own WebTransport there: not timed |
| processor | **=** 0.96 and 1.02 × the baseline's seconds a GiB decode off, 0.94 and 1.00 on (*measured*, two runs, emulator) | the scheme 1.07 and 1.03 × the loopback (*measured*, simulator); against the baseline: not known |
| memory | **−** the app's peak (PSS) with the loopback 286 MiB against 234 with the page's own WebTransport decode off, 358 against 306 on (*measured*, one run, emulator, the server on `bbr`; a two-round dry run on its loss bound: 289 against 225, 342 against 299); the web view is kept either way | not known |
| UDP dropped | **+** our relay gives up QUIC at 1 s: first picture 2 529 ms median against 1 268 with UDP (*measured*, emulator, 3 rounds). The page alone waits out Chromium's handshake: 4 148 ms (*measured*, headless Chromium 159, one run; another rig) | **+** 2 593 against 2 175 ms (*measured*, simulator); the page's own fallback there: not timed |
| the app away and back | **=** the loopback socket kept through 600 s frozen; the server's session ends after 60 s either way, as in a browser; Android cuts a backgrounded app's network after 5 s (*source*, AOSP; *measured* 12 of 12). **−** about 12 lines of Rust and 8 of Kotlin for the return (*theory*) | **−** the app may lose its sockets at each suspension (*source*, Apple TN2277) and re-listens: about 9 lines of Swift (*theory*); the first ask after 60 s away re-dials, 467–691 ms against 100–410 (*measured*, simulator; its fix is in flight) |
| app size | not known | not known |
| code to keep | **−** shared Rust 368 lines, JNI 54, Kotlin 142; the page 0 (*counted*, the lab trial; its review left one blocker, on the iPhone shell) | **−** the same Rust 370, its C entry 39, Swift 88; the page 0 (*counted*, the lab trial) |
| stores and signing | **=** both are apps: Google Play 25 USD once (*source*); its key as a CI secret is the owner's to allow | **=** Apple 99 USD a year (*source*); the certificate made without a Mac is not sourced |

Sources, by line: the network changes, [`reconnect-after-a-loss.md`](https://github.com/dary-dc/wt-pacs/blob/claude/reconnect-move-by-case/docs/native/evidence/reconnect-after-a-loss.md)
§9 (Android 16 emulator, WebView 162, one NAT for both networks, 20 Mbit/s, 15 rounds a kind) and
[`native-gain-android.md`](evidence/native-gain-android.md); Apple's noticing,
[`native-change-on-apple.md`](https://github.com/dary-dc/wt-pacs/blob/claude/native-change-on-apple/docs/transport/evidence/native-change-on-apple.md);
the lossy link, [`native-transport-arms.md`](https://github.com/dary-dc/wt-pacs/blob/claude/native-transport-arms/docs/transport/evidence/native-transport-arms.md);
the fast sender and the lone frame, [`asked-frame-steps.md`](https://github.com/dary-dc/wt-pacs/blob/claude/ring-fewer-notices/docs/native/evidence/asked-frame-steps.md),
[`rust-client-drain.md`](https://github.com/dary-dc/wt-pacs/blob/claude/rust-client-drain/docs/native/evidence/rust-client-drain.md)
and the phone kit's dry run ([`links-phone-kit`](https://github.com/dary-dc/wt-pacs/tree/claude/links-phone-kit)), android-36 emulator, WebView 162,
`rmem_max` 256 KiB; the processor, §A's link table; the memory, [`ring-fewer-notices.md`](https://github.com/dary-dc/wt-pacs/blob/claude/ring-fewer-notices/docs/native/evidence/ring-fewer-notices.md) §Results 2026-12-25; UDP, the trials' pages below and
[`websocket-fallback.md`](../transport/evidence/websocket-fallback.md); away and back,
[`page-kept-whole.md` §8](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-background/docs/app/evidence/page-kept-whole.md)
(API 36 emulator, WebView 133) and the trials; stores, [`page-kept-whole.md`](evidence/page-kept-whole.md) §5.

## A: the page kept whole over our transport

**What it is.** It is the release's page, unchanged, in a web view. A Rust library holds the QUIC connection and hands
each frame to the page. Today it does that over a loopback WebSocket, so the page takes its existing WebSocket carrier.
**What it needs.** One Rust library, built from `lab/loopback-relay`, the same for both systems: 368 lines on Android
and 370 on the iPhone, against about 285 estimated, most of the excess its start and stop entry (94 against about 10).
Around it, JNI 54 and Kotlin 142 (about 20 and 120 estimated); on the iPhone, a C entry of 39 and Swift 88 (about 20
and 70). No line of the page changes (*counted*, lab trials on an API 36 emulator, WebView 133, and the iOS 26.2
simulator: [`page-whole-android.md`](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-android/docs/app/evidence/page-whole-android.md),
[`page-whole-iphone.md`](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-iphone/docs/app/evidence/page-whole-iphone.md);
the design, [`page-kept-whole.md`](evidence/page-kept-whole.md)). Both trials filled 56 of 56 frames exact, 3 of 3
rounds, and both inside doors refused a caller without the launch's key. The Android trial's review found one blocker:
the iPhone shell's older scheme rig still dials the relay without the key. Its fix is in flight.
**The server.** The relay can dial the server's WebTransport from its own Rust, with the page's address as the path,
the way a browser does: no server change, about 3 bytes more a frame stream (*derived*; the time a tie on one shared
stream, *measured*, per frame *theory*:
[`raw-quic-series.md`](https://github.com/dary-dc/wt-pacs/blob/claude/raw-quic-series/docs/design/raw-quic-series.md),
a proposal awaiting the owner's approval).
**Pros.** It is one client, the way back to the browser is a transport file, and no frame enters Kotlin or Swift.
**Cons.** It keeps the web engine's memory and processor. On one emulator the page kept costs 1.98 × Compose's peak
memory (1.90 × as a later review recomputed it) and 1.73 × its processor, about as much as Chrome (*measured*, ratios only,
[`client-cost-emulated.md`](evidence/client-cost-emulated.md)). It also keeps WebKit's paint and memory limits on the iPhone, and
in Lockdown Mode WKWebView's page has no WebAssembly, WebGL2 or WebTransport, so it cannot run there (*measured* on the
iOS 26.5 simulator, the web view's own setting: [`features-by-route/probe.md`](evidence/features-by-route/probe.md)).

**The link, by its total** (each against the page's own WebTransport, the baseline):

| link | Android | iPhone |
| --- | --- | --- |
| loopback WebSocket | 0.96 and 1.02 × the baseline a GiB, decode off; 0.94 and 1.00 on (*measured*, two runs, one emulator) | the scheme is 1.07 and 1.03 × the loopback (*measured*, one simulator) |
| a message port | on the bar, not settled: 0.99, 1.00 in one run, 1.22, 1.11 in the other; 1.18 with the carrier off the UI thread; 0.60 and 0.87 × the loopback in the ring's run | binary messages not possible to iOS 26 (*source*) |
| shared memory | over the bar in every count (1.43 and 1.17; 1.30 off the UI thread), though it saves two copies; its class is in an alpha library | none found |
| a WebRTC data channel | not tried | the one door that reaches our worker past the page's main thread: 1 MiB exact during a held main thread, 10 of 10 (*measured*, iOS 26.2 and 26.5 simulators, between two peers in the page; the app's own peer is not built) |
| copies, from engine source | the port ties the page's WebTransport above 64 KiB and costs one copy more at or below; shared memory two fewer (*derived*) | the scheme ties it within one copy (*derived*, floors: closed libraries not read) |

Sources: the totals, [`link-total-cost.md`](https://github.com/dary-dc/wt-pacs/blob/claude/link-total-cost/docs/app/evidence/link-total-cost.md)
(android-36 x86_64 emulator, WebView 162, ubuntu-24.04; iPhone 16 simulator, iOS 26.2, macos-15; ratios only); the
counts, [`link-share-or-pass.md`](evidence/link-share-or-pass.md) (Chromium 162.0.8239.0, WebKit-7626.1.17.10.8, nothing
run); the iPhone's doors, [`iphone-memory-doors.md`](https://github.com/dary-dc/wt-pacs/blob/claude/iphone-memory-doors/docs/app/evidence/iphone-memory-doors.md)
(iOS 27's named buffer stays read only: its simulators wrote no row, cause unknown). What the totals mean: on one
runner a copy of the coded frame costs about 1 % of the decode, so a link's extra lies in its hand-overs, not its
copies. A fresh 4 MB buffer per frame, an allocation, is 12 % of the decode (*measured*, Chromium 141 headless, one
runner: [`copies-socket-to-screen.md`](https://github.com/dary-dc/wt-pacs/blob/claude/copies-socket-to-screen/docs/app/evidence/copies-socket-to-screen.md);
its review left one blocker, whether two copies on the painted frame's wait show, and its fix is in flight).
Shared memory with a wake only for a reader that is asleep costs 0.42 and 0.78 of the local socket, and the port 0.60
and 0.87 in the same run. Its asked frame came later, 67 ms against 24 decode off, and that lateness was not the
carrier's: it was the server sending faster than the Rust QUIC client drains. Under the server's loss bound the shared
memory's asked frame is 10.2 ms against the loopback's 15.6 decode off (*measured*, one emulator, provisional:
[`ring-fewer-notices.md`](https://github.com/dary-dc/wt-pacs/blob/claude/ring-fewer-notices/docs/native/evidence/ring-fewer-notices.md),
[`carrier-ask-wait.md`](https://github.com/dary-dc/wt-pacs/blob/claude/ring-fewer-notices/docs/native/evidence/carrier-ask-wait.md)).
The viewer runs exact over shared memory with one copy after our QUIC (*measured*, behaviour only, WebView 133 and 162:
[`shared-memory-one-copy.md`](https://github.com/dary-dc/wt-pacs/blob/claude/link-ring-lean/docs/native/evidence/shared-memory-one-copy.md)).

**The main thread.** On Android a port handed to our worker carries every frame exact. A main thread held for 50 ms at a
time does not move its arrivals (p50 within 0.1 ms), where the main thread's port waits +22 to +25 ms (*measured*,
emulator, WebView 133). On the iPhone none of the three ways tried from the app reaches our worker without the page's
main thread: the scheme kept open, `evaluateJavaScript`, and a loopback WebSocket from the worker each wait +18 to +35
ms p50 (*measured*, iOS 18.6, 26.2, 26.4 and 26.5 simulators: [`port-to-worker.md`](evidence/port-to-worker.md),
[`leanest-link-on-the-iphone.md`](https://github.com/dary-dc/wt-pacs/blob/claude/link-iphone-lean/docs/app/evidence/leanest-link-on-the-iphone.md)).
Our viewer's own callbacks are at most 2.4 % of a scroll phase; the "13 to 39 ms while a reader scrolls" was the
probe's own channel, corrected in place (*measured*, simulators, scripted events, behaviour only:
[`viewer-scroll-hold.md`](https://github.com/dary-dc/wt-pacs/blob/claude/viewer-scroll-hold-fix/docs/app/evidence/viewer-scroll-hold.md)).
A message between our two workers also takes the main thread on iOS 26, 0.30–1.27 ms a turn more than a relay through
the page, with two slow stretches in 9 visits (*measured*, simulators:
[`worker-port-wait-ios.md`](https://github.com/dary-dc/wt-pacs/blob/claude/worker-port-wait-ios/docs/app/evidence/worker-port-wait-ios.md)).
Our drawing does not slow the scroll's frame rhythm there; the rest of the viewer's work while scrolling does
(*measured*, simulators: [`viewer-scroll-frames.md`](https://github.com/dary-dc/wt-pacs/blob/claude/viewer-scroll-frames-ios/docs/app/evidence/viewer-scroll-frames.md)).
Nothing in the viewer is to change for either.

**Without a link the page was not built for.** Our proxy carries the page's own WebSocket. On the Android emulator
(WebView 133) the release's page, untouched, ran exact and kept its socket across four Wi-Fi switches while our
connection moved under it. On the iOS 26.5 simulator WKWebView's WebTransport goes round the proxy, so the page must take its
WebSocket (*measured*, behaviour only; no change run on iOS, no relay inside an app:
[`page-through-our-proxy.md`](evidence/page-through-our-proxy.md)).

## C: no web page (the ways with no link)

**What it is.** Our Rust core holds the session, the decoders and a wgpu painter, under screens written again.
**What it needs, by toolkit.** Compose about 1 200 lines (Android 16 emulator, iOS 18.6 simulator); Swift screens over the
core pass every check the Compose trial did, with one binding written by hand and an app under a quarter of the
Compose app's size (8.3 MB against 37.9). Their price is the screens written twice: 243 lines of Swift beside 231 of
Kotlin for one screen (*measured*, iOS 18.6, 26.2, 26.5 simulators, behaviour only:
[`swift-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/swift-screens-trial/docs/native/evidence/swift-app.md)).
Rust alone is possible: a Slint window paints the series exact on both systems, re-dials on the system's word on
Android with 14 lines of Java of ours, and takes a tap, a drag kept from Android's back gesture, and a 200 ms flick
15 of 15 from seeded starts; only swipes faster than that still fall short (*measured*, one emulator and one simulator,
behaviour only, 462 lines of Rust:
[`rust-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/rust-app-drag-fix/docs/native/evidence/rust-app.md)). No
Kotlin or Swift of ours is a must on any route (*derived* on the iPhone, *theory* on Android:
[`rust-only-how-far.md`](evidence/rust-only-how-far.md)). Valdi stands to a trial of behaviour, and nothing in it was
run ([`routes-wide-search.md`](evidence/routes-wide-search.md) §7).
**Pros.** No frame enters a script or a web engine, and the engine's memory goes. On Neoverse-N2 the app's exact decode
is 1.38–1.79 × faster than the product's WebAssembly with no SIMD port (*measured*, runners,
[`arm-native-simd.md`](https://github.com/dary-dc/wt-pacs/blob/claude/arm-decode-simd-review/docs/decode/evidence/arm-native-simd.md)).
**Cons.** It is a second client beside the browser's. To equal today's viewer it needs about 530 lines of Rust plus about
860 of screens per toolkit (*estimate*, [`features-native-routes.md`](evidence/features-native-routes.md); its count for
Rust alone predates the Rust window's trial). The Rust's planner differs from the browser's in cases a reader meets
and lacks whole behaviours of the release: about 60 lines for the first, a few hundred for the rest (*measured* on a
synthetic rig, lines *estimated*: [`../native/evidence/plan-parity.md`](../native/evidence/plan-parity.md)). On an Apple M1
the SIMD port is part of the price on two of three sets (an owner's question in that page).

## B: the page keeps only its controls

**What it is.** The release's controls stay in the page. Our painter draws under it, and each gesture crosses as one message of
about 16–200 bytes; no frame byte crosses. **Shown.** The trial's first outcome on both systems: every check passed on
Android and 23 of 24 visits on iOS (*measured*, Android 36 emulator, iOS 18.6 and 26.2 simulators, behaviour only).
Its fix ends the 30 s idle wait at a network change on the system's word, 178–459 ms over 3 rounds; a second fix
dials again when an ask or a fill meets a dead session, and its review left one blocker (a session that dies right
after its dial waits for the reader's next gesture), whose fix is owed. A restarted server now resets its
predecessor's sessions, and the view reconnects within 0.4 s instead of 30 (*measured*, one emulator, loopback; review
owed) ([`under-page-whole.md`](https://github.com/dary-dc/wt-pacs/blob/claude/under-page-whole-fix-2/docs/native/evidence/under-page-whole.md),
[`server-restart.md`](https://github.com/dary-dc/wt-pacs/blob/claude/under-page-whole-restart-unheard/docs/transport/evidence/server-restart.md)).
**Cons.** It carries a second decoder and painter beside the web's, and the strip and telemetry are not carried yet.
Its memory with the web view kept is not measured.

**On the iPhone, if the iPhone cell refutes A** (*theory*, the owner's to choose; nothing is ranked here). Every way
the cell can refute A (painted ≠ decoded, a decode over 500 ms on one thread, web-content peak over 1.50 × Safari's)
is a failure of WebKit's decode or paint. Both B and C move those out of WebKit.
* **B**: the work is a second decoder and painter under the page's controls, kept in step with the web's; every screen
  of the release stays; the link carries gestures, so the +18 to +35 ms hop touches a gesture, not a frame; its page
  needs no WebAssembly, WebGL2 or WebTransport, which Lockdown Mode removes (not run there).
* **C**: the same decoder and painter, and every screen written again (Swift over the core: 243 lines a screen beside
  231 of Kotlin); no link at all, as rules 1 and 2 ask; the web engine's memory goes.
The owner's 14:50 order puts C before B; whether it holds where A fails is the owner's choice 6 below.

## What our transport still gains, Android and the iPhone apart

**Android.** Since PR 873 the page ends its re-dial's wait when a network arrives. The wait it added at a Wi-Fi loss fell
from 1121–1134 ms to 208–290 ms as built, and to 0–249 and 188–253 ms in the two dialling arms, 8 of 8 rounds each
(*measured*, one emulator, WebView 162, behaviour only:
[`redial-after-a-drop.md`](../transport/evidence/redial-after-a-drop.md) §5). PR 921 then dials on every change of
network type, and 16 of 16 losses re-dialled at once (review owed). Against that page, by kind of change (§What our
transport brings): 0.08–0.09 s at a Wi-Fi loss, not decided; a tie at Wi-Fi's return and at a port change; 0.14–0.19 s
when both networks drop; and, at a Wi-Fi that goes silent, the page gives up its owed frames, which ours keeps asking
(*measured*, emulator). When the web view keeps a dead session (3 of 16 losses before PR 921) ours gains 0.7 to 2.8 s
([`native-gain-android.md`](evidence/native-gain-android.md)). Moving the connection against reconnecting: a tie
everywhere but a fill, where moving gains 0.20 s at Wi-Fi's return and loses 0.42 s when both networks drop; at most
about 0.25 s an hour saved (*derived*), so the page's recommendation is that the first version reconnects
([`reconnect-after-a-loss.md`](https://github.com/dary-dc/wt-pacs/blob/claude/reconnect-move-by-case/docs/native/evidence/reconnect-after-a-loss.md) §9;
the 0.42 s has no cause on file). On the S23 in Chrome Beta, a reader at the nearby preset rode out the loss 10 of 10
times. The next picture came about 1.55 s after the loss: 0.19 s was the phone switching, and 1.28 s ran from the
page's notice to the frame, its split unknown (*measured*, one phone, one evening; read from its rows).
**What is left for native on Android**: the choice of network, mobile held up with a ready connection (at most about
0.2 s and one handshake, 0.20–0.57 s, *derived*), the silent Wi-Fi until the page's fix lands, and nothing in the
background: Android cuts a backgrounded app's network after 5 s, so no connection is kept ready without a foreground
service, and a fresh dial once the app is in front costs 151–252 ms (*source*, AOSP android-16.0.0_r1; *measured*,
emulator: [`page-whole-android.md`](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-android/docs/app/evidence/page-whole-android.md)
§The return's dial). None of it is measured on a phone.
Standard clients come close to our QUIC: on Linux runners at 20 Mbit/s no standard client ties it on all three
metrics, yet HTTP/3 ties our fill and jumps in half the time. Most of our slower jump is the fill the server had written
(*measured*, Chrome 158, no network change:
[`native-transport-arms.md`](https://github.com/dary-dc/wt-pacs/blob/claude/native-transport-arms/docs/transport/evidence/native-transport-arms.md)).

**The iPhone.** Safari tells the page nothing at a change, so an app gains the browser's noticing too. On Apple's system
the path monitor stayed silent for the loss on runners, and the OS told our QUIC client at its first send, under a tenth of a
second (*measured*, macos-15 and 26 runners, loopback:
[`native-change-on-apple.md`](https://github.com/dary-dc/wt-pacs/blob/claude/native-change-on-apple/docs/transport/evidence/native-change-on-apple.md)).
The page's own WebTransport runs in WKWebView on iOS 26.5 (26.4 by MDN, not run; absent on 26.2), from the app's
scheme once the server lists its origin. Like every way, it re-dials: WebKit handles no path event (*read*). No iPhone has run anything.

**Computers.** No reason other than the network stands for an app on computers today, and the browser there is free
only while the phones keep the page whole: with native screens or a native decoder and painter it becomes a second
viewer of about 20 000 lines (*read*:
[`computer-native-reasons.md`](https://github.com/dary-dc/wt-pacs/blob/claude/computer-native-reasons/docs/app/evidence/computer-native-reasons.md);
its fix's review owed). On a macOS runner Chrome receives 99 × 10⁶ B/s on loopback and our QUIC client 143–152
(1.44–1.54 ×, the server bound, so a lower bound); on Linux 189 against 430; Windows showed no case (*measured*,
GitHub runners: [`computer-receive-cost.md`](https://github.com/dary-dc/wt-pacs/blob/claude/computer-receive-cost/docs/native/evidence/computer-receive-cost.md);
review owed). That helps only on a link faster than about 0.8 Gbit/s (*derived*). Read from a published study, 2023's Chrome
on Linux is 1.5–1.95 × behind native QUIC programs at a gigabit (*derived* from its figures, one desktop:
[`native-quic-on-wifi.md`](https://github.com/dary-dc/wt-pacs/blob/claude/wireless-computer-quic/docs/native/evidence/native-quic-on-wifi.md)).
The desktop shells' channels: [`channels-desktop.md`](evidence/channels-desktop.md); each way on computers:
[`app-on-computers.md`](evidence/app-on-computers.md).

## What the evidence closes, and what it does not

**Closed on emulators, simulators and runners (behaviour, ratios):**
* A, B and C each run the release's series exact on both systems; A's one Rust library builds for both.
* On Android the loopback link costs about what the page's own WebTransport does over a session.
* No Kotlin or Swift of ours is a must.
* With PR 873 the Android page's re-dial adds about 0.2–0.3 s at a Wi-Fi loss.
* A in Lockdown Mode: it cannot run there (simulator).
* Nothing keeps a connection ready behind a backgrounded Android app without a foreground service.

**Not closed:**
* every time on a phone;
* any iPhone;
* the port's place on the bar;
* the iPhone's main-thread hop under our viewer, and the data channel from the app's own peer;
* B in Lockdown Mode;
* our transport's memory on a phone, and the app's size.

**Which measurement decides each open choice:**

| open | the measurement | what each result leads to |
| --- | --- | --- |
| A on Android | the S23's evening A (A1–A5): the page kept in the shell, exact and painted, its memory and processor against Chrome and Compose, the local link, the WebSocket where UDP is dropped | holds: A on Android stands; a kill, or memory far over the emulator's ratio: C on Android, B's memory being unmeasured |
| what native gains on Android | the S23's evening B, B3: a native first version against migration (B1 and B2 are run) | migration earns its code, or the first version is noticing, mobile held up and a re-dial |
| A on the iPhone | the iPhone cell ([`iphone-cell.md`](https://github.com/dary-dc/wt-pacs/blob/claude/iphone-cell-kit/docs/app/evidence/iphone-cell.md)): a kill, a freeze, painted ≠ decoded, a decode over 500 ms on one thread, web-content peak over 1.50 × Safari's | holds: A on the iPhone; refuted on its paint or its window: B or C on the iPhone (choice 6), or wait for WebKit |
| the link on Android | the phone kit on the S23, the server on its loss bound for every arm (on the emulator the loopback is 1.008 and 0.995 × the page's WebTransport) | a link within the bar and leaner: that link; none: the loopback |

## The owner's choices

1. **Whether to build an app at all.** The table above sets the benefits and costs side by side. Android's gain is
   small on the emulator, and the iPhone's is the larger but untested. Nothing here asks for an answer before evening A
   and the iPhone cell.
2. **How the iPhone is reached.** The rule closes a borrowed phone and Mac, and of the let services none meets every need
   ([`iphone-by-the-minute.md`](evidence/iphone-by-the-minute.md)). The choices
   are a free cloud trial (rows 1, 2, 4, 5 of the cell, never 6–8), a used iPhone 11 at about $170, or no iPhone yet.
3. **An alpha platform API.** Android's shared memory saves copies but loses on the total today. May a product way rest on
   an alpha library, or is it a trial only?
4. **The page's dial at Wi-Fi's return** (PR 921). Either keep the dial at every change, which is one rule and costs 18–229 ms
   on the emulator, or dial at a loss only. A phone run that times the return decides it.
5. **Arm's SIMD port for C on Apple silicon.** Take the port as C's price on tomosynthesis and ultrasound, or accept
   the departure from the pre-registered table.
6. **Where A fails on the iPhone, B or C.** B keeps every screen and our page's buttons and costs a second decoder and
   painter; C costs those and every screen, and has no link. Your 12-25 order puts C first; say whether it holds there.

Asked by the pages themselves, not repeated above: approving the relay's WebTransport dial (no server change),
confirming that the first version reconnects rather than moves, and whether the server's loss bound becomes its
default (the server's evidence decides it).

## What is not in yet

Not done, or done with a review owed; named here, not taken in (the work ledger holds their rows):
* in flight: the page kept at a silent Wi-Fi, the iPhone's return after the app was away, the Android trial's key
  for the older iPhone rig, the copies on the painted frame's wait, the page keeping its controls' third fix, and
  Valdi's trial;
* reviews owed: the page's dial at every change (PR 921), Android's gain's fix, the features by route's fix, the
  16 KB pages, the native client's long read, the server restart's reset, the receive cost on computers, the reasons on
  computers' fix, and the painter under the page made ready for the S23;
* not merged into this branch, linked on their own: every page above on another branch.

The way-by-way table, its sources and the other routes: [`evidence/ways-into-an-app.md`](evidence/ways-into-an-app.md),
[`evidence/routes-compared.md`](evidence/routes-compared.md),
[`evidence/routes-without-a-link.md`](evidence/routes-without-a-link.md),
[`evidence/routes-by-channel.md`](evidence/routes-by-channel.md),
[`evidence/routes-wide-search.md`](evidence/routes-wide-search.md),
[`evidence/features-by-route.md`](evidence/features-by-route.md),
[`evidence/resources-by-route.md`](evidence/resources-by-route.md).

## In plain words

You asked for an app because it can hold its own connection to the server. A page that connects by itself is
the baseline we measure against, not a way to build. You also asked for the way that keeps our page whole to come
first, with only the connection made native.

That way is now built in the lab on both systems from one Rust part: about 370 lines of Rust, 140 of Kotlin, 90 of
Swift, and no change to our page. It loads a study exact on an Android emulator and an iPhone simulator, and it falls
back to the server's WebSocket after one second when UDP is blocked.

The new table shows, line by line, what our own connection buys over the page connecting by itself on Android: about
a tenth of a second at a Wi-Fi loss, a fifth when both networks drop, a quicker fallback when UDP is blocked, and
keeping its pictures when Wi-Fi goes silent, where today's page gives some up (its fix is queued). It ties on
everything else we measured, the processor included. It costs the code above, about 50 MiB more memory at its peak
on the emulator, and our Rust network code needs the server's gentler sending mode to match Chrome's when the server
sends faster than it reads. App size is not known.

On the iPhone almost every line is "not known": nothing has run on a phone. The one new door is a WebRTC channel
that skips the page's busy thread on the simulator; the app's side of it is not built.

If the iPhone test fails our page on its drawing or memory, two ways fix that: keep our page's buttons over native
drawing, or write every screen natively. The first is less work; the second has no link inside the app. That choice
is yours (choice 6).

Computers stay on the browser for now, and that stays free only while the phones keep our page. Two evenings on the
S23 and one iPhone cell decide most of what is open. Nothing is a verdict, and building nothing is still an answer.
