# The viewer in a phone app

A subproject started 2026-12-23 at the owner's word; documents and lab trials only so far: the reader's viewer in an app on
Android and Apple devices, so that it goes on across a network change. It starts from zero and is not the October
native client ([`../native/README.md`](../native/README.md)), whose goal was a faster client than the browser's. The
evidence: [`evidence/ways-into-an-app.md`](evidence/ways-into-an-app.md) (*WA*); each way judged on what it keeps, costs,
rests on and exposes: [`evidence/routes-compared.md`](evidence/routes-compared.md); whether to build the network part
native, step by step with its pros and cons: [`decision.md`](decision.md) (open). The routes with no link inside the app, against the page kept with its link:
[`evidence/routes-without-a-link.md`](evidence/routes-without-a-link.md). The routes no page had listed, searched wide:
[`evidence/routes-wide-search.md`](evidence/routes-wide-search.md). The work in flight:
rests on and exposes: [`evidence/routes-compared.md`](evidence/routes-compared.md). Which of the product's features each route with our own transport gives, and what
each writes to equal today's viewer: [`evidence/features-native-routes.md`](evidence/features-native-routes.md) (read, 2026-12-25). The work in flight:
[`../lines/app.md`](../lines/app.md).

## The goal

The viewer goes on across a network change (Wi-Fi lost or found, mobile to Wi-Fi, the app away and back) on Android
and on Apple devices; its frames are exact as today; it is no slower than the browser's viewer; it adds the least new
code to keep; it fits the web platform as it is, and the browser stays a way back. What would show each met: *WA* §1.
Not asked: a client faster than the browser's, a rewrite for its own sake. Computers, with no product for a browser
alone (the owner, 2026-12-24): each way judged in [`evidence/app-on-computers.md`](evidence/app-on-computers.md).

## The ways, in two families

```
 the page kept (every line of today's client)          no web view (the Rust kept; screens again)
   page ── link ── native QUIC part ── server            screens ── our JS (React Native only) ── Rust session,
     a loopback WebSocket                                          decoders, wgpu painter ── server
     b a scheme the app answers (both stream it)          a React Native   b Flutter   c Compose
     c binary messages (Android; iOS 27, app to page)     d .NET MAUI      e full Rust
                                                           f our JS on the platform's own engine
     d shared memory (Android, alpha)
   page ── its own HTTP/3 fetch ── server
     e Android's web view, no native part (whether it moves: re-opened)
   page ── its own WebTransport ── server
     f the shipped client unchanged; re-dials as in the browser (Android: or a TWA)
   page ── its own WebSocket ── the app's proxy ── our QUIC ── a relay end ── server
     g the page untouched, the web view's proxy setting (iOS: the page told to take its WebSocket)
```

Each way's whole frame, Android and iOS apart, with its sources: *WA* §5; what each way binds us to in language: *WA* §5.15. The trials show only that a way is possible
(emulator and simulator, behaviour only, no phone); no change was run on iOS.

| way | Android at a change | iOS at a change | ours kept; added | shown possible on | not known, the cheapest settlement |
| --- | --- | --- | --- | --- | --- |
| kept, a loopback | the part re-dials or moves; the page's socket stays up (*theory*: no change run) | the part moves with `.handover` if on Network.framework (Apple documents it for QUIC, *source*; untried) or quinn's on a rebind, else re-dials; Apple advises the socket closed and reopened at every return | all; a part, a relay, a scheme page on iOS | Android 16 emulator, iOS 18.6 and 26.2 simulators (a relay as the part; no change) | the loopback on a phone, timed |
| kept, b scheme | as a, no socket | as a, nothing to reopen | all and a carrier (195 lines, shared by b–d); 87 lines of Swift | iOS 18.6, 26.2, 26.4 and 26.5 simulators; no way to our worker skips the page's main thread on iOS, the page's own WebTransport in a worker neither (*measured*, [`leanest-link-on-the-iphone.md`](evidence/leanest-link-on-the-iphone.md)) | the scheme on an iPhone, timed |
| kept, c messages | as a, no frame socket; re-dialled through the port, 5 of 6 (*measured*) | to iOS 26 not possible as binary; from iOS 27 a buffer, app to page, read as a Latin-1 string on the page's main thread (*source*, *WA* §5.3) | all and the carrier; 135 lines of Kotlin | Android 16 emulator, WebView 133 and 162, a change | a change with a frame on the wire |
| kept, d shared memory | as c, 3 of 3 on WebView 162 | none found | all and the carrier; a ring | Android 16 emulator, WebView 162 only; an alpha library | when it leaves alpha |
| kept, e WebView HTTP/3 | **moves**, 20 of 20 switches per WebView (*measured*), against its source's reading | re-dials: WebKit opts nothing in | all and a carrier; an HTTP/3 door at the server | Android 16 emulator, WebView 133 and 162 (the lab's door) | whether a phone's WebView moves |
| kept, f its own WebTransport | re-dials as the browser (*theory*) | re-dials: WebKit handles no path event (**not found** in its source) | all; nothing added | Android 16 emulator, WebView 133 and 162, a change; iOS 26.4 and 26.5 simulators, absent on 26.2 (*measured*, behaviour; corrected 2026-12-25: said owed) | a phone's re-dial in a web view |
| kept, g through our proxy | the page keeps one WebSocket while the relay's QUIC moves, 3 of 3 visits of four switches, every frame exact (*measured*, emulator) | not run (a simulator's network is the Mac's); WebTransport goes round the proxy, so the page must take its WebSocket (*measured*, iOS 26.5 simulator) | all; a relay of 370 lines of Rust (lab) in the app and an end beside the server | Android 16 emulator, WebView 133; iOS 26.5 simulator | the in-app relay and a change, timed, on a phone ([`evidence/page-through-our-proxy.md`](evidence/page-through-our-proxy.md)) |
| React Native | the Rust session re-dials make-before-break (*measured*) or moves by a rebind | as Android (*theory*); a session on Network.framework would move by `.handover` (*source*, untried) | 752 lines of our JS untouched, `client/native`'s downloader, the Rust; ~1 000 written; every screen | Android 16 emulator, a change; iOS 18.6 simulator | a change with a frame on the wire; iOS's change |
| Flutter | as React Native (*measured*) | as React Native (*theory*) | the Rust; ~1 100 written; every screen | Android 16 emulator, a change; iOS 18.6 simulator | the paint off the main thread, where the trial put it |
| Compose | as React Native (*measured*) | as React Native (*theory*) | the Rust and its simpler plan; ~1 200 written, bindings generated; every screen | Android 16 emulator, a change; iOS 18.6 simulator | the plan's parity with the browser's |
| .NET MAUI | as React Native (*theory*) | as React Native (*theory*) | the Rust (on iOS by `__Internal`, documented for Xamarin.iOS, *source*); every screen in C# | not run | C# to our Rust on the iOS simulator |
| full Rust | as React Native (*theory*) | as React Native (*theory*) | the Rust and its plan; every screen in a Rust toolkit | not run (its core ran in the Compose trial) | its window on emulator and simulator |
| our JS on the platform's engine | as React Native (*theory*); the planner in another process, every call a message | as React Native (*theory*); the planner in the app, its calls synchronous, interpreted | the 752 lines (*theory*), the Rust; timers, a bridge and every screen per platform | not run | the planner on each engine, emulator and simulator; Hermes, V8 and QuickJS also run in-process on both phones, none compiles on iOS ([`evidence/engine-without-web-view.md`](evidence/engine-without-web-view.md), read) |

On iOS every way re-dials after a long absence: a suspended app's sockets may be taken (*WA* §5.12). The loopback has
no head start over the scheme and the port: none binds against the network on one phone, and on iOS only it breaks at
every return (*WA* §5.13).

Cost, upkeep and exposure, judged per way ([`evidence/routes-compared.md`](evidence/routes-compared.md)): the server's
cost per transport is measured (any QUIC 5.4–25.9 × the WebSocket's processor time a MB in its own process, the ceiling,
and 1.1–9.3 × counting core 0's softirq, the other bound; about twice its memory; runners, N ≤ 16), the phone's is not for any way; the page kept rests on web views updated outside our release, no web view
moves TLS and the decoders into our own process.

Every need of today's page is met in Android's WebView from 120 and WKWebView on iOS 26 and 27, or done without by the code as it is (on WebView 120–123 the slice slider is not draggable, a finger on the picture still steps; below 135 an edge-to-edge shell must inset the bar), but the paint on WebKit: it stalls about 15 s every step or two in Safari on macOS runners, not in WKWebView nor Safari on the iOS 26.5 simulator (*measured*, behaviour only), not known on a device, and Lockdown Mode leaves WKWebView's page no WebAssembly, WebGL2 or WebTransport (*measured* on the iOS 26.5 simulator, the web view's own setting); of the not-known cells ([`evidence/features-by-route.md`](evidence/features-by-route.md), *read*), the probe on emulators and simulators answers AV1 (exact in WebView 133 and 162, absent on the iOS simulator), WebTransport in WebView (32 MiB exact) and an iOS app scheme's storage, reports and full screen, and finds that an Android shell must turn DOM storage and full screen on; WebTransport in WKWebView carries our server's series exactly on 26.5, from the app's scheme once the server lists its origin; iOS 27, and the paint and a page's memory on a device stay open ([`evidence/features-by-route/probe.md`](evidence/features-by-route/probe.md), *measured* 2026-12-25).

Nothing is eliminated: each constraint found fixes where the work goes, not whether the way can be built (*WA* §The
answer).

## Decided

Nothing yet.

## Open: the owner's choices

1. **The bar on a change.** The shipped browser viewer's own wait on the same phone, **not measured**: the 1.6–2.7 s
   on Wi-Fi lost (one phone, *measured*) is a lab page that asks one frame at a time, the worst case, a stand-in; or no
   wait at all while reading forward, which frames held ahead may give with no app (*WA* §6 trial 3).
2. **An alpha platform API** (Android's shared memory, *WA* §4.1 d): may a product way rest on it, or is it a trial only?
3. **A binding that says it is not for production** (`uniffi-bindgen-react-native`, *WA* §4.2 a): for the trial only,
   or Nitro, or hand-written JSI.
4. **The iOS page's start-up guard** in an app, already asked in
   [`../native/evidence/ios-shell.md`](../native/evidence/ios-shell.md): every kept way on iOS needs the answer.
5. **Which family to carry on** ([`decision.md`](decision.md): the page kept, the network native, provisional until an iPhone runs the page), after the trials: the page kept keeps every line and one client; no web view keeps
   the Rust and adds every screen, a second client to keep beside the browser's. On one emulator the page kept costs
   about 2 × Compose's memory and 1.7 × its processor, as much as Chrome (*measured*, ratios only,
   [`evidence/client-cost-emulated.md`](evidence/client-cost-emulated.md)); a phone's check is owed. Where it goes, by part and route, and what of it the page could shed: [`evidence/resources-by-route.md`](evidence/resources-by-route.md) (*theory*; outside the frames, which both arms hold alike, the web engine is 4.1 × at peak; on iOS the frames' process has no readable limit). With no link inside the app, only no web view saves the engine's cost; the page's own transport saves the link's code and its share of memory and processor, not measured apart from the engine's; Android's web view HTTP/3 against its own WebTransport re-dial first (a cell to specify), iOS the page kept first on an iPhone, provisional ([`evidence/routes-without-a-link.md`](evidence/routes-without-a-link.md), *theory*). Inside a native app no frame crosses into Kotlin or Swift, no screen takes gray (a 16-bit sample is an `R16Uint` texture our shader turns to colour), and no phone's hardware decodes HTJ2K ([`evidence/channels-native-code.md`](evidence/channels-native-code.md), *read*). Every way to share or pass a frame, counted from engine source against the page's own transports: Android's port ties the page's WebTransport above 64 KiB and costs one copy more at or below, and its shared memory saves two copies; on iOS the scheme ties it and the page's own WebTransport passes the main thread too ([`evidence/link-share-or-pass.md`](evidence/link-share-or-pass.md), *derived*, not timed). Joined, every route by every channel: with no web view no frame enters a script or a web engine, and on iOS no web view (Swift screens first) goes ahead of messages only, by the no-link rule ([`evidence/routes-by-channel.md`](evidence/routes-by-channel.md), *theory*, provisional).
   [`evidence/client-cost-emulated.md`](evidence/client-cost-emulated.md)); a phone's check is owed. Where it goes, by part and route, and what of it the page could shed: [`evidence/resources-by-route.md`](evidence/resources-by-route.md) (*theory*; outside the frames, which both arms hold alike, the web engine is 4.1 × at peak; on iOS the frames' process has no readable limit). With no link inside the app, only no web view saves the engine's cost; the page's own transport saves the link's code and its share of memory and processor, not measured apart from the engine's; Android's web view HTTP/3 against its own WebTransport re-dial first (a cell to specify), iOS the page kept first on an iPhone, provisional ([`evidence/routes-without-a-link.md`](evidence/routes-without-a-link.md), *theory*). On computers, three shells hand a frame to the page with no copy, each at a price (CEF in its renderer, Electron with its sandbox and context isolation off, WebView2's shared buffer to the main frame only); every web-view route keeps the page, our Rust core behind each platform's channel, and Tauri alone of the shells read keeps both with no second language and one bridge on all five systems, at two or more copies ([`evidence/channels-desktop.md`](evidence/channels-desktop.md), *read*).
   [`evidence/client-cost-emulated.md`](evidence/client-cost-emulated.md)); a phone's check is owed. Where it goes, by part and route, and what of it the page could shed: [`evidence/resources-by-route.md`](evidence/resources-by-route.md) (*theory*; outside the frames, which both arms hold alike, the web engine is 4.1 × at peak; on iOS the frames' process has no readable limit). With no link inside the app, only no web view saves the engine's cost; the page's own transport saves the link's code and its share of memory and processor, not measured apart from the engine's; Android's web view HTTP/3 against its own WebTransport re-dial first (a cell to specify), iOS the page kept first on an iPhone, provisional ([`evidence/routes-without-a-link.md`](evidence/routes-without-a-link.md), *theory*). Inside a native app no frame crosses into Kotlin or Swift, no screen takes gray (a 16-bit sample is an `R16Uint` texture our shader turns to colour), and no phone's hardware decodes HTJ2K ([`evidence/channels-native-code.md`](evidence/channels-native-code.md), *read*). Every way to share or pass a frame, counted from engine source against the page's own transports: Android's port ties the page's WebTransport above 64 KiB and costs one copy more at or below, and its shared memory saves two copies; on iOS the scheme ties it and the page's own WebTransport passes the main thread too ([`evidence/link-share-or-pass.md`](evidence/link-share-or-pass.md), *derived*, not timed). The page kept whole with only the transport native fits a small native part: the loopback WebSocket on both systems, the page's transport unchanged, one Rust relay of about 275 lines and about 110 of Kotlin and 70 of Swift; with UDP dropped the route as built shows nothing, and its fix is the part carrying TCP itself ([`evidence/page-kept-whole.md`](evidence/page-kept-whole.md), *derived*, provisional on a phone). Joined, every route by every channel: with no web view no frame enters a script or a web engine, and on iOS no web view (Swift screens first) goes ahead of messages only, by the no-link rule ([`evidence/routes-by-channel.md`](evidence/routes-by-channel.md), *theory*, provisional).
6. **Trials for .NET MAUI and full Rust** (*WA* §6 trials 6 and 7): each is named, none is planned.
7. **How computers are served** ([`evidence/app-on-computers.md`](evidence/app-on-computers.md), theory): a computer needs
   no native part for the network; Electron keeps the measured engine on all three systems; Tauri is small and Rust but
   brings Safari's paint hold on a Mac and leaves the page off on Linux. Recommended: decided after the phone's network
   part, before the web viewer is retired.
   [`evidence/client-cost-emulated.md`](evidence/client-cost-emulated.md)); a phone's check is owed. Where it goes, by part and route, and what of it the page could shed: [`evidence/resources-by-route.md`](evidence/resources-by-route.md) (*theory*; outside the frames, which both arms hold alike, the web engine is 4.1 × at peak; on iOS the frames' process has no readable limit). With no link inside the app, only no web view saves the engine's cost; the page's own transport saves the link's code and its share of memory and processor, not measured apart from the engine's; Android's web view HTTP/3 against its own WebTransport re-dial first (a cell to specify), iOS the page kept first on an iPhone, provisional ([`evidence/routes-without-a-link.md`](evidence/routes-without-a-link.md), *theory*). Inside a native app no frame crosses into Kotlin or Swift, no screen takes gray (a 16-bit sample is an `R16Uint` texture our shader turns to colour), and no phone's hardware decodes HTJ2K ([`evidence/channels-native-code.md`](evidence/channels-native-code.md), *read*). Joined, every route by every channel: with no web view no frame enters a script or a web engine, and on iOS no web view (Swift screens first) goes ahead of messages only, by the no-link rule ([`evidence/routes-by-channel.md`](evidence/routes-by-channel.md), *theory*, provisional).
6. **Trials for .NET MAUI and full Rust** (*WA* §6 trials 6 and 7): each is named, none is planned. Full Rust needs no Swift on the iPhone and, on every route on Android, no Java or Kotlin of ours (theory: a library's or a tool's Java, or a few dozen lines of ours as the simpler way; keeping the page needs no web view client of ours for its own load); no Rust toolkit calls itself finished on phones (read, [`evidence/rust-only-how-far.md`](evidence/rust-only-how-far.md)).
