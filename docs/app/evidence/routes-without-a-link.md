# The app's routes with no link inside it, against the page kept with its link

*Written 2026-12-25 by one session at the owner's word: "routes that need no link inside the app get priority; the
link is a valid way, but communication inside the app could and should be avoided (complexity, efficiency,
resources)". **Theory: nothing was built or run for this page.** It repeats no evidence: each number is read again at
the section named and labelled there: **measured** (a run, its fixture named), **derived** (arithmetic on those),
**source** (a vendor's words, quoted in the page named), **theory** (reasoned, not checked), **read** (our code).
Base: `claude/app-options` `3c34c7426` with `claude/native-transport-decision` `15ffc0496`,
`claude/app-resources-theory` `526796124` and `claude/app-features-by-route` `94cb5a495` merged. Short names: *WA*
[`ways-into-an-app.md`](ways-into-an-app.md), *RC* [`routes-compared.md`](routes-compared.md), *RR*
[`resources-by-route.md`](resources-by-route.md), *FR* [`features-by-route.md`](features-by-route.md), *D*
[`../decision.md`](../decision.md), *LL* [`../../native/evidence/local-link-cost.md`](../../native/evidence/local-link-cost.md);
the row labels (K-a … N-ru) are *RC* §1's.*

**Decides:** which routes are compared first, and what giving up the link gives up.

## The answer

1. **"The link" and "the web engine" are two costs, and our pages put almost all of the resources in the second.** On
   one S23 the slowest link added at most 13.8 ms to a paced frame against a network of 53–65 ms, and no link bound a
   34 MB fill (*measured*, *LL* §6). On one emulator the page kept cost 1.98 × Compose's memory at peak and 1.73 × its
   processor, and the gap is "the second engine, not the decoders": ≥ ~79 MiB of renderer at rest, 131.6 MiB more
   during a fill, and about 238 of the ~323-tick gap outside decode (*measured* and *derived*, *RR* §1–§2). Every route
   that keeps the page keeps that engine, with a link or without.
2. **So the routes with no link split in two, and only one half saves resources.** The page's own transport in the web
   view (its WebTransport, or HTTP/3 `fetch` on Android) drops the link and the native part: less code and fewer
   failure cases, none of the engine's memory or processor saved. No web view drops the link *and* the engine: the
   resources the owner names go with it, at the price of every screen written again and a second client.
3. **What crosses between languages in one process is not a link** in the sense that costs here: one address space,
   no second process to die alone, no second event loop owning the bytes, and the frames need not cross at all (0–1
   copies from quinn to the decoder and none into Kotlin, Swift, Dart or JavaScript in the trials, *WA* §5.7–5.9). It is
   still an interface to keep (a binding a platform; JNI's marshalling "has non-trivial costs", *source*, *WA* §9.3), and
   one route has a real link without a web view: our JavaScript on Android's JavaScriptEngine, every call a message to
   another process (*WA* §5.14).
4. **What the link alone buys is the native network part's gains**, which no route without a part and without a native
   client has: a connection held ready on mobile, the choice of network, noticing where the page has no signal (iOS),
   and a move of the connection the app controls (*D* §1). On Android the web view's own HTTP/3 may give the move with no
   part (20 of 20 on an emulator, *measured*, *WA* §5.5), but the emulator is now known not to switch as the phone does
   (§4 below), so that is not shown for a phone.
5. **The order, phones first** (§6): on Android, the web view's own HTTP/3 `fetch` first, refuted or kept by one phone
   cell already in the sitting's list; then no web view (Compose) against the page kept with its link, on the phone's
   memory, processor and decode. On iOS, no web view before the page kept, with or without a link, on WebKit's own risks
   that every page-kept route carries; provisional, since no iPhone is at hand. No new row: theory leaves Android's
   choice open, and the trial that settles it is the sitting's "HTTP/3 fetch across a switch", which waits on the owner.

## 1. The ways with no link, one frame each, Android and iOS apart

| way | how a frame reaches the screen | Android | iOS | needs | not known |
| --- | --- | --- | --- | --- | --- |
| **K-f** the page's own WebTransport | the shipped client in the web view dials the server; the page decodes and paints as in the browser | `WebTransport` a `function` on WebView 133 and 162; every pass held, a change included, 3 of 3 a WebView (*measured*, emulator, run 51355742467, `viewer-over-its-own-webtransport.md` on `claude/web-view-own-transport`); re-dials at a change, as the browser (no migration code in Chromium's client, *WA* O7) | absent on iOS 26.2, present on 26.4 and 26.5, every pass held (*measured*, simulator, same run; iOS 27 not run); re-dials: WebKit tells the page only at `failed` (*source*, *WA* O65); off in Lockdown Mode (*source*, *WA* O52) | a shell; the server admitting the app's origin | a phone's re-dial in a web view |
| **K-e** the page's own HTTP/3 `fetch` | the page fetches frames from an HTTP/3 door at the server; Chromium's stack in the web view holds the connection | **moved**, 20 of 20 switches per WebView with a request open (*measured*, emulator, *WA* §5.5), against a header that says the default is not WebView's (*source*, *WA* O5) | re-dials: WebKit opts its session into nothing (*source*, *WA* O66); whether WKWebView speaks HTTP/3 to a page's `fetch` at all is **not read** | a `fetch` carrier, 50–100 lines; a door at the server, 150–250 lines (both *theory*, *WA* §5.5); a door that accepts a moved connection | whether a phone's WebView moves; the door's server cost (**not measured**, *RC* §3) |
| **N-co** Compose (Multiplatform on iOS) | the Rust session, decoder and wgpu painter in the app; Kotlin draws the screens | re-dials make-before-break on the system's word (*measured*, emulator, *WA* §5.9) or moves by a rebind (quinn, *source*, *WA* O55) | as Android (*theory*, no change ran on iOS); a part on Network.framework would move with `.handover` (*source*, untried) | ~1 200 lines written, bindings generated; every screen | the plan's parity with the browser's |
| **N-fl** Flutter | as Compose, screens in Dart | as Compose (*measured*, emulator) | as Compose (*theory*) | ~1 100 lines; every screen | the paint off the main thread |
| **N-rn** React Native | as Compose; the browser's planner on Hermes holds an index and a shape, the pixels never enter JavaScript (*WA* §5.7) | as Compose (*measured*, emulator) | as Compose (*theory*) | ~1 000 lines; a hand-written module per platform; every screen | our downloader over handles, not run |
| **N-ru** full Rust | the Rust whole, its own window | *theory* | *theory* | every screen in a Rust toolkit, none tried on a phone | its window on a phone |
| **N-ma** .NET MAUI | the Rust under C# screens | *theory* | *theory*; C# to a static library documented for Xamarin.iOS only (*source*, *WA* O82) | every screen in C# | C# to our Rust on iOS |

**What crosses the JavaScript bridge in React Native** (*WA* §5.7, the trial): calls from the planner to the module
(which frame to ask, the store's order) and the module's answers (an index, a shape, an event); no frame, no sample.
Bytes enter JavaScript only if a design asks them to, and then through JSI, Nitro or the generated binding (*WA* §4.2 a).
**What crosses between Kotlin or Swift and Rust** (*WA* §9.3): a C call, pointers and lengths as they are (Swift); a
JNI call from ART, a direct `ByteBuffer` sharing memory (Kotlin, *theory*); UniFFI's compound types serialised into a
buffer (**not measured**). A call, not a copy of the frame, and no second process.

## 2. The page kept, with its link

| link | Android | iOS | ours added | *measured* |
| --- | --- | --- | --- | --- |
| message port (binary) | yes, from WebView 116 | not binary to iOS 26; from 27 app to page only, a string on the main thread | the carrier, 195 lines, shared by K-b to K-d; 135 lines of Kotlin | S23: 3.52 ms a paced frame, 59.0 ms a 34 MB fill (*LL* §6) |
| scheme the app answers | `shouldInterceptRequest` | streamed piece by piece from iOS 11 (run on the simulator) | the carrier; 87 lines of Swift | S23: 10.98 ms, 299.5 ms (*LL* §6) |
| loopback WebSocket | the shell's loopback origin | from the app's scheme only; Apple advises closing the socket at every background | none in the page | **not measured** (the probe listened on `::1`); 1.17–6.54 ms a frame (*theory*, *LL* §3) |
| shared memory | an alpha library, WebView 162 only | none found | a ring | S23: 1.30 ms, 27.8 ms (*LL* §6) |
| controls only (K-h) | — | the page keeps the controls, the app paints under it; a gesture a message | 166 Swift, 248 Rust; the page's paint dropped | behaviour only, simulator (*RC* §2) |

The network on the same phone, another evening: 53–65 ms a frame, 6.9–8.4 s a fill (*measured*, *LL* §1). "**No link
binds**" (*LL* §6). Rows from *FR* §4 and *RC* §2.

**A signal-only link** is the smallest link there is: the app tells the page that the network changed, and the frames
still come over the page's own transport. Android's page already hears `change` (*D* §1), so it buys nothing there.
On iOS the page hears nothing until a send fails (*source*, *WA* O65); one `evaluateJavaScript` call is "in for small
calls" (*WA* §9.1 a10). It gives the page iOS's noticing and nothing else: no ready connection, no move (*theory*; no
page of ours priced it).

## 3. The link's whole account, and what replaces it

| | the link (the page kept, K-a to K-d) | the page's own transport (K-e, K-f) | no web view (N rows) |
| --- | --- | --- | --- |
| copies a frame | one more of the coded bytes into the renderer (*RR* §2); chunked by the carrier | as the browser (not counted, *WA* §5.5) | 0–1 to the decoder; six to ten socket to screen in the trials, two or three the trials' own (*derived*, *WA* §5.7–5.9) |
| processor | the link's own: **not measured** (its time is a wait, *RR* §2); the engine's: ~238 ticks of the emulator's ~323-tick gap (*derived*, *RR* §2) | the engine's, as the link's column | C: 443 ticks against K's 766 (*measured*, emulator, *RR* §2) |
| memory at the peak | the link's chunks: part of ≥ ~57 MiB of the fill's transient **not known by part** (*RR* §1); the engine: ≥ ~79 at rest, 24 for the provider, "at least about 100–210 MiB, the price of the family" (*derived*, *RR* §6) | the engine's, as the link's column, less the native part | the frames, decoder and transport in one process; C 317.9 MiB at peak, 217.7 of it frames (*measured*, emulator) |
| battery | the radio is the same for the same bytes; the routes differ at the start and the fill, a few processor-seconds a study, equal at rest (*RR* §3, theory with a measured rest) | K-f without the bounded sender receives up to about twice the bytes (2.07–2.63 sent a byte needed, *measured* at the server, *RC* §3) | as the link's column, the bounded sender possible |
| code | the carrier 195 + 135 Kotlin or 87 Swift (*measured* counts); the part on the Rust session; a shell each | K-f: a shell only; K-e: 50–100 + a door of 150–250 (*theory*) | every screen (1 312 lines replaced), the paint (422), the view; ~1 000–1 200 written in the trials (*RC* §2) |
| failure cases | the page reloads: the scheme's asks stop, the port's proxy is the old page's, the loopback re-dials with QUIC up; background: on iOS the loopback breaks at every return; the renderer killed: on Android the app is killed too unless `onRenderProcessGone` returns true (*LL* §4, *RR* §5, *theory* but the sources quoted there) | the renderer killed, as the link's column; no part to keep alive | the app's own process: its limit readable, raisable on some iOS models (*source*, *RR* §5) |
| tests | the link's carrier at each web view's release (Android's every 6 weeks) and each iOS (*RC* §7) | the same, no carrier | the binding at each framework upgrade; the paint at each wgpu major (*RC* §7) |
| a new message | none on the link while the part relays the wire's bytes and keeps no state the page needs (*D* §6, *theory*); one in each platform's part if the part must read it | none | one in the binding, and the screen that shows it |
| decode | the page's WebAssembly with SIMD128 | the same | OpenJPH native: **no SIMD on Arm** (*read*), 0.87–1.82 × the page's decode time on a phone (*derived*, *RR* §2) |
| features | every need met from WebView 120 and on iOS 26 and 27, but the paint on WebKit (*FR*) | the same | every need is our native code; no need rules a route out (*derived*, *FR* §5) |
| who maintains it | the platforms' web views; ours the carrier and the part (*RC* §4) | the platforms' web views | React Native, Flutter, Compose, .NET MAUI: one organisation each; quinn, rustls, wgpu: communities (*RC* §4) |

## 4. What each keeps of the connection's needs

| | migration | reconnect | the way back to WebTransport |
| --- | --- | --- | --- |
| K-f | none: no browser moves a WebTransport session (*WA* O7, O65) | the browser's re-dial, `S + D + 2.1R + R + X(F)` (*theory*, *WA* §5.0) | it is the browser's page: nothing to go back to |
| K-e | Android: moved on the emulator (above); iOS: none | iOS: the request fails and the page asks again with `Range` (*theory*) | the same page; the door kept at the server until WebTransport moves |
| the page kept with its link | the part's: quinn by a rebind, Network.framework by `.handover` (*source*, untried), at `[2R, 3R] + X(f)` until validated (*D* §1) | the part's, noticed at once, mobile held ready (*D* §1) | a transport file naming WebTransport, the part dropped (*D* §6) |
| no web view | as the link's column, in the app's Rust | as the link's column | the browser's client is a second client kept beside the app; going back is to it (*RC* §2) |

**The emulator does not switch as the phone does.** A pilot of the emulated switch kept the session at 10 of 10
Wi-Fi returns where the owner's phone dropped it at 8 of 8; its re-check confirmed it, and the order of a page's events
at a switch and HTTP/3 `fetch` across one are left to a phone (*measured*, one `ubuntu-24.04` runner, android-36,
slirp NAT). K-e's 20 of 20 was seen on that emulator; it shows the code path exists, not that a phone takes it.

## 5. What our earlier pages say on the owner's idea

**For avoiding the link** (or the page):

* "Not removable with the page kept: the renderer's base (≥ ~79), the provider's processes (24) and the WebView's browser
  side in the app. That is at least about 100–210 MiB, the price of the family." (*RR* §6, *derived*)
* "in the page kept on iOS, the frames, heaps and transient of §1 sit in a process whose limit can be neither read nor
  raised. In every other family they sit in the app, whose limit can be both." (*RR* §5, *derived*)
* The loopback "costs: a listening socket inside the phone, which on iOS Apple advises closing at background and
  reopening at return ... so the page's link breaks at every return" (*WA* §5.13, *theory* on a *source*).
* "No native part: only the web view, patched by the platform; a bridge adds what the page may ask the app." (*RC*,
  The answer 8, *theory*)
* The skeptic for a complete native app: "no WebKit memory limit to guess, no WebGL2 freeze, half the memory and less
  processor" (*D*, The skeptic's case; the memory *measured* on one emulator).

**Leaning the other way:**

* "**no link binds**" (*LL* §6, *measured*, one S23): the link's speed is not the cost.
* "Pros of the network only: one client; the smallest native code (the part, a link, a shell per system)." (*D* §4)
* "every screen is written again and a second client is kept beside the page, which is still the way back to the
  browser; the way back becomes a rewrite." (*D*, The skeptic's case, its answer)
* The owner, 2026-12-23, on K-f: "the page's own WebTransport cannot move, so this way adds nothing to the goal."
  (`viewer-over-its-own-webtransport.md` §Results)

**Why they lean the other way, and where this page parts from them.** They answer "does the link cost the reader
time", and on one phone it does not. The owner's reasons are complexity and resources too. On complexity the link is
small in lines (195 shared, 135 or 87 a platform) but adds a part, a lifecycle per platform and three failure cases the
other routes lack (§3). On resources the link is the smaller cost, the engine the larger; the engine goes only with the
web view. Where they hold: the link saves rewriting the screens, and on Android, where the page is measured to work
everywhere but its paint on a device (*FR*), that saving is the largest single item in §3.

## 6. The order to try them, phones first

| on | first | the smallest trial that could refute it | then |
| --- | --- | --- | --- |
| Android (the S23 at hand) | **K-e**: no link and no part, and it may move | the sitting's "HTTP/3 fetch across a switch", on a door that accepts a moved connection (stock nginx is expected to refuse), interleaved with K-f's re-dial; **refuted** if the phone's WebView re-dials or dies at Wi-Fi lost where it moved on the emulator | refuted: K-f is the browser's behaviour, so an app with no link adds nothing at a change on Android (the owner's 2026-12-23 word); the choice is then the page kept with its link against N-co, on the phone's memory, processor and native decode (the sitting's decode cell; *RR* §7) |
| iOS (no iPhone at hand) | **no web view** (N-co or N-ru), *provisional* | none can refute it without an iPhone: a simulator shows behaviour only; what would is the page kept running on an iPhone without a jetsam, a freeze or a slow single-threaded decode (*D* §4) | the page kept on iOS, with the scheme or the signal-only link, if the iPhone runs the page well |

Why K-e before no web view on Android: it is the one route that might keep the page, need no link and no part, and
still move; its refutation costs one phone cell already planned. Why no web view first on iOS: every page-kept route
there carries WebKit's unreadable memory limit and the paint's stall on test Macs whatever carries its bytes (*D* §4),
and the page there cannot notice a change by itself; no-link page routes on iOS re-dial as Safari does. This
reverses nothing in *D*'s provisional "the network native, the page kept": it orders the trials that would.

## Fixtures and limits

Theory throughout. The measured numbers it uses: one S23, Android 16, WebView 159, one evening's LTE path (*LL*);
one Android 16 emulator, WebView 133, software paint, one 56-frame series, 7 rounds, **unreviewed** (*RR*); the
emulator and simulator behaviour of the trials, no time (*WA*, `viewer-over-its-own-webtransport.md`); GitHub runners,
N ≤ 16, for the server's cost (*RC* §3). No iPhone ran anything; no phone ran any no-link route. The link's processor
time and the door's server cost are not measured. Line counts are the trials', not a product's.

## For the owner, in plain words

You asked whether our own studies agree that the app should avoid talking to itself inside. Partly. When the app keeps
our web page, two things cost: the talk between the page and the app's network part, and the web engine that runs the
page. On your phone the talk cost a few milliseconds a picture, far below the network's time; nearly all the extra
memory and processor time we saw is the web engine, which stays as long as the page stays. So there are two ways to
avoid the talk. Keep the page and let it reach the server by itself: less code and fewer things that break, but no
memory saved, and on an iPhone it reconnects exactly as Safari does. Or drop the page: the memory goes too, but every
screen is written again and we keep a second client beside the browser's. Inside an app with no page, our Rust code is
called directly, in the same program, and the pictures never cross into the screen's language, so that is not the talk
you want to avoid. One route stands out for Android: the page fetching its pictures over the web view's own HTTP/3
moved its connection across a network change on the emulator, with nothing native at all. The emulator does not
switch the way your phone does, so it needs your phone, in the cell already planned for it; that cell waits on your
decision. For the iPhone, the evidence leans toward no page at all, but nothing can settle it until an iPhone is at
hand. **Owner's decisions:** whether to run the planned "HTTP/3 fetch across a switch" cell in the phone sitting
(it decides Android's first route), and whether the iPhone's order (no page first) stands until one is at hand.
