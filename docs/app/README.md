# The viewer in a phone app

A subproject started 2026-12-23 at the owner's word: the reader's viewer in an app, phones first (Android and the
iPhone apart), computers second. So far it is documents and lab trials on emulators, simulators and runners, plus one
Android phone's browser sittings. **Nothing here is decided, and the owner has not decided to build an app.** An order
below is a recommendation, never a decision. Rewritten 2026-12-25 with every 12-25 row that is done; the rows that are
not are named in §What is not in yet. The work in flight: [`../lines/app.md`](../lines/app.md). Whether to build the
network part native, step by step: [`decision.md`](decision.md).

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

## A: the page kept whole over our transport

**What it is.** It is the release's page, unchanged, in a web view. A Rust library holds the QUIC connection and hands
each frame to the page. Today it does that over a loopback WebSocket, so the page takes its existing WebSocket carrier.
**What it needs.** One Rust relay of about 285 lines when finished, 220 of which exist as `lab/loopback-relay`. Around
it sit about 120 lines of Kotlin and about 70 of Swift, most of them the shell that serves the page. No line of the
page's transport changes (*derived*, provisional on a phone: [`page-kept-whole.md`](evidence/page-kept-whole.md)).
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
| a message port | on the bar, not settled: 0.99, 1.00 in one run, 1.22, 1.11 in the other; 1.18 with the carrier off the UI thread | binary messages not possible to iOS 26 (*source*) |
| shared memory | over the bar in every count (1.43 and 1.17; 1.30 off the UI thread), though it saves two copies; its class is in an alpha library | none found |
| copies, from engine source | the port ties the page's WebTransport above 64 KiB and costs one copy more at or below; shared memory two fewer (*derived*) | the scheme ties it within one copy; every way waits for the page's main thread (*derived*, floors: closed libraries not read) |

Sources: the totals, [`link-total-cost.md`](https://github.com/dary-dc/wt-pacs/blob/claude/link-total-cost/docs/app/evidence/link-total-cost.md)
(android-36 x86_64 emulator, WebView 162, ubuntu-24.04; iPhone 16 simulator, iOS 26.2, macos-15; ratios only); the
counts, [`link-share-or-pass.md`](evidence/link-share-or-pass.md) (Chromium 162.0.8239.0, WebKit-7626.1.17.10.8, nothing
run). What the totals mean: on one runner a copy of the coded frame costs about 1 % of the decode, so a link's extra
lies in its hand-overs, not its copies. A fresh 4 MB buffer per frame, an allocation, is 12 % of the decode (*measured*, Chromium 141
headless, one runner, review owed: [`copies-socket-to-screen.md`](https://github.com/dary-dc/wt-pacs/blob/claude/copies-socket-to-screen/docs/app/evidence/copies-socket-to-screen.md)).
Shared memory with a wake only for a reader that is asleep costs 0.42 and 0.78 of the local socket. Its asked frame
comes later, though: 67 ms against 24 with decode off. Every arm through the app's Rust carrier shares that
lateness, so it does not lead yet (*measured*, one emulator, provisional, review owed:
[`ring-fewer-notices.md`](https://github.com/dary-dc/wt-pacs/blob/claude/ring-fewer-notices/docs/native/evidence/ring-fewer-notices.md)).
The viewer runs exact over shared memory with one copy after our QUIC (*measured*, behaviour only, WebView 133 and 162:
[`shared-memory-one-copy.md`](https://github.com/dary-dc/wt-pacs/blob/claude/link-ring-lean/docs/native/evidence/shared-memory-one-copy.md)).

**The main thread.** On Android a port handed to our worker carries every frame exact. A main thread held for 50 ms at a
time does not move its arrivals (p50 within 0.1 ms), where the main thread's port waits +22 to +25 ms (*measured*,
emulator, WebView 133). On the iPhone none of the three ways tried reaches our worker without the page's main thread:
the scheme kept open, `evaluateJavaScript`, and a loopback WebSocket from the worker each wait +18 to +28 ms p50 (*measured*, iOS 18.6 and 26.2
simulators: [`port-to-worker.md`](evidence/port-to-worker.md); iOS 26.4 and 26.5 the same,
[`leanest-link-on-the-iphone.md`](evidence/leanest-link-on-the-iphone.md)). That page's "13 to 39 ms while a reader
scrolls" was the probe's own hold, not our viewer's: our viewer's callbacks are at most 2.4 % of a scroll phase. Its
correction is owed. Whether any other door on iOS skips the main thread (a WebRTC data channel, read in source) is in flight.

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
Android with 14 lines of Java of ours, and takes a tap but not a drag on Android. The drag's cause is Android's back gesture, and its fix
is in flight (*measured*, one emulator and one simulator, behaviour only, 462 lines of Rust:
[`rust-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/rust-app-trial/docs/native/evidence/rust-app.md)). No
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
about 16–200 bytes; no frame byte crosses. **Shown.** Outcome A on both systems: every check passed on Android and 23
of 24 visits on iOS (*measured*, Android 36 emulator, iOS 18.6 and 26.2 simulators, behaviour only). Its fix ends the
30 s idle wait at a network change on the system's word, 178–459 ms over 3 rounds
([`under-page-whole.md`](https://github.com/dary-dc/wt-pacs/blob/claude/under-page-whole-fix/docs/native/evidence/under-page-whole.md);
the fix's review is in flight, with one blocker open). **Cons.** It carries a second decoder and painter beside the web's,
and the strip and telemetry are not carried yet.

## What our transport still gains, Android and the iPhone apart

**Android.** Since PR 873 the page ends its re-dial's wait when a network arrives. The wait it added at a Wi-Fi loss fell
from 1121–1134 ms to 208–290 ms as built, and to 0–249 and 188–253 ms in the two dialling arms, 8 of 8 rounds each
(*measured*, one emulator, WebView 162, behaviour only:
[`redial-after-a-drop.md`](../transport/evidence/redial-after-a-drop.md) §5). PR 921 then dials on every change of
network type, and 16 of 16 losses re-dialled at once (review owed). Against that page our own transport gains two things on the emulator.
When the web view keeps a dead session (3 of 16 losses) it gains 0.7 to 2.8 s, which the page's own dial on a change takes back. Otherwise it gains
about 0.05 s for a plain reconnect, a tie, and 0.08–0.12 s for reconnect and migrate, not decided at n = 8 (*measured*,
behaviour: [`native-gain-android.md`](evidence/native-gain-android.md)). On the S23 in Chrome Beta, a reader at the nearby preset
rode out the loss 10 of 10 times. The next picture came about 1.55 s after the loss: 0.19 s was the phone switching, and
1.28 s ran from the page's notice to the frame, its split unknown (*measured*, one phone, one evening; read from its rows).
**What is left for native on Android**: the choice of network, mobile held up with a ready connection (at most about
0.2 s and one handshake, 0.20–0.57 s, *derived*), and migration's kept state. None of it is measured on a phone.
Standard clients come close to our QUIC: on Linux runners at 20 Mbit/s no standard client ties it on all three
metrics, yet HTTP/3 ties our fill and jumps in half the time. Most of our slower jump is the fill the server had written
(*measured*, Chrome 158, no network change:
[`native-transport-arms.md`](https://github.com/dary-dc/wt-pacs/blob/claude/native-transport-arms/docs/transport/evidence/native-transport-arms.md); two review blockers being fixed).

**The iPhone.** Safari tells the page nothing at a change, so an app gains the browser's noticing too. On Apple's system
the path monitor stayed silent for the loss on runners, and the OS told our QUIC client at its first send, under a tenth of a
second (*measured*, macos-15 and 26 runners, loopback:
[`native-change-on-apple.md`](https://github.com/dary-dc/wt-pacs/blob/claude/native-change-on-apple/docs/transport/evidence/native-change-on-apple.md)).
The page's own WebTransport runs in WKWebView on iOS 26.5 (26.4 by MDN, not run; absent on 26.2), from the app's
scheme once the server lists its origin. Like every way, it re-dials: WebKit handles no path event (*read*). No iPhone has run anything.

**Computers.** No reason other than the network stands for an app on computers today. The browser stays there,
provisional until the receive-cost test reports (*theory*:
[`computer-native-reasons.md`](https://github.com/dary-dc/wt-pacs/blob/claude/computer-native-reasons/docs/app/evidence/computer-native-reasons.md);
one review blocker being fixed). That blocker applies here: a browser on computers adds no code only while the
phones keep the page whole. A native QUIC on a computer's Wi-Fi has one named gain, the receive processor at about
1 Gbit/s and above on Windows and macOS, sized in a published source and unmeasured here
([`native-quic-on-wifi.md`](https://github.com/dary-dc/wt-pacs/blob/claude/wireless-computer-quic/docs/native/evidence/native-quic-on-wifi.md)).
The desktop shells' channels: [`channels-desktop.md`](evidence/channels-desktop.md); each way on computers:
[`app-on-computers.md`](evidence/app-on-computers.md).

## What the evidence closes, and what it does not

**Closed on emulators, simulators and runners (behaviour, ratios):**
* A, B and C each run the release's series exact on both systems.
* On Android the loopback link costs about what the page's own WebTransport does over a session.
* No Kotlin or Swift of ours is a must.
* With PR 873 the Android page's re-dial adds about 0.2–0.3 s at a Wi-Fi loss.

**Not closed:**
* every time on a phone;
* any iPhone;
* the port's place on the bar;
* the carrier's late asked frame;
* the iPhone's main-thread hop under our viewer;
* Lockdown Mode for A and B.

**Which measurement decides each open choice:**

| open | the measurement | what each result leads to |
| --- | --- | --- |
| A on Android | the S23's evening A (A1–A5): the page kept in the shell, exact and painted, its memory and processor against Chrome and Compose, the local link, the WebSocket where UDP is dropped | holds: A on Android stands; a kill, or memory far over the emulator's ratio: C on Android |
| what native gains on Android | the S23's evening B, B3: a native first version against migration (B1 and B2 are run) | migration earns its code, or the first version is noticing, mobile held up and a re-dial |
| A on the iPhone | the iPhone cell ([`iphone-cell.md`](https://github.com/dary-dc/wt-pacs/blob/claude/iphone-cell-kit/docs/app/evidence/iphone-cell.md)): a kill, a freeze, painted ≠ decoded, a decode over 500 ms on one thread, web-content peak over 1.50 × Safari's | holds: A on the iPhone; refuted on its paint or its window: C on the iPhone (Swift screens first), or wait for WebKit |
| the link on Android | the port's two runs disagree; a third, interleaved, on the emulator, then the S23 | the port within 1.1 ×: the port or the loopback, by code; over: the loopback |

## The owner's choices (at most five)

1. **Whether to build an app at all.** The benefits and costs above stand side by side. Android's gain is now small on the
   emulator, and the iPhone's is the larger but untested. Nothing here asks for an answer before evening A and the iPhone cell.
2. **How the iPhone is reached.** The rule closes a borrowed phone and Mac, and of the let services none meets every need
   ([`iphone-by-the-minute.md`](evidence/iphone-by-the-minute.md), whose cheapest way rests on a borrowed phone). The choices
   are a free cloud trial (rows 1, 2, 4, 5 of the cell, never 6–8), a used iPhone 11 at about $170, or no iPhone yet.
3. **An alpha platform API.** Android's shared memory saves copies but loses on the total today. May a product way rest on
   an alpha library, or is it a trial only?
4. **The page's dial at Wi-Fi's return** (PR 921). Either keep the dial at every change, which is one rule and costs 18–229 ms
   on the emulator, or dial at a loss only. A phone run that times the return decides it.
5. **Arm's SIMD port for C on Apple silicon.** Take the port as C's price on tomosynthesis and ultrasound, or accept
   the departure from the pre-registered table.

## What is not in yet

Not done, or done with a review owed; named here, not taken in (the work ledger holds their rows):
* in flight: every memory door on iOS, the reconnect that keeps a lost Wi-Fi's frame, the carrier's late asked frame,
  Valdi's trial, and the painter under the page made ready for the S23;
* reviews owed: the page kept whole's fix, the ring with fewer notices, the copies from socket to screen, Android's
  gain's fix, the features by route's fix, the page keeping its controls' fix (one blocker open), the 16 KB pages,
  the native client's long read, and the page's dial at every change (PR 921);
* fixes owed: the iPhone's leanest link (the scroll hold was the probe's), the proxy page's two gate steps, the native
  control arms, a computer's native QUIC, the reasons on computers, and the Rust window's drag.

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

That way is small: one Rust part of about 285 lines, plus about 120 lines of Kotlin and 70 of Swift, and our page is
unchanged. The question it raised was the cost of passing pictures from the native part to the page. On an Android
emulator the simplest link, a local socket, costs about the same as the page fetching for itself. The fancier links
(message ports, shared memory) do not beat it over a whole session today. On the iPhone every link we tried waits for
the page's main thread. No iPhone has run any of it.

The two other ways each mean a second decoder and painter to keep: the page keeping only its buttons, or our own
screens with no web page. They avoid the web engine's cost, about twice the memory of an app without it on one
emulator, and the web engine's limits on the iPhone, Lockdown Mode included. Their price is the most work, every
screen again for the second of them.

On Android, what an app still gains at a network change has become small. Since PR 873 the page itself reconnects
about 0.2–0.3 s after a Wi-Fi loss on the emulator, and our own connection gained about 0.05–0.12 s more there.
What is left is choosing the network, keeping mobile data ready, and moving the connection, none of it measured
on a phone. On the iPhone the browser is told nothing at a change, so an app's gain is larger, but it is untested.

Computers stay on the browser for now. Two evenings on the S23 (A and B's last part) and one iPhone cell decide
most of what is open. The five choices above are yours. Nothing is a verdict, and building nothing is still an
answer.
