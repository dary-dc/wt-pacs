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
6. **The page can talk to a native part, and the talk can be kept to messages** (§7, *added 2026-12-25*). Android's
   recommended channel, `addWebMessageListener`, is two-way, binary from WebView 116, and copies across the process
   boundary: the message channel already measured (*source*, *LL*). With no native part the web view's own network code
   already runs in the app's process, so a part adds 0–2 copies and the UI thread's hop (*theory*). With network,
   decode and paint native (K-h), only gestures and states cross, about 11 bytes a step (*measured*, simulators). On
   iOS it goes ahead of the page with its link; on Android it joins the phone cells after K-e; provisional.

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
| messages only, no frame through the page (K-h; *corrected 2026-12-25*: it read "controls only", under "with its link") | not tried (§7.4) | the page keeps the controls, the app paints under it; a gesture a message | 166 Swift, 248 Rust; the page's paint dropped | behaviour only, simulator (*RC* §2) |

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

## 7. Every way the page and a native part can talk, and the form where no picture crosses

*Added 2026-12-25 at the owner's question: "can our code in a web view really talk to a native network part, by an
event channel in Kotlin perhaps, with a foreign-function call behind it? How is the talk avoided?" Read and theory;
nothing built or run for this section. Android's sources fetched 2026-12-25 (A-n below); iOS's are *WA* §9's (O-n,
fetched 2026-12-23), not fetched again here. Two words from here on: **frames through the page**, a frame's bytes
crossing from the app's part into the page (K-a to K-d); **messages**, the gestures and states the page and the app
tell each other while no frame crosses (K-h). "Link" named both in earlier pages; §2's row is renamed to match.*

**Decides:** whether the form where only messages cross (network, decode and paint native, the page for the screens)
goes ahead of the two compared so far, no web view and the page with its link.

### 7.1 Yes: the channel exists, and on Android it is the one we measured

Android's guide names three, and recommends one: "`addWebMessageListener` is the most modern and recommended approach
for communication between the web content and native app code" (A1). It is two-way and asynchronous ("Bidirectional",
"Asynchronous (Listener on main thread)", A1), carries "either strings or `byte[]` arrays" (A1), `ArrayBuffer` "only
… from `WebView` version 116" (A3, 1.8.0-alpha01), and "Even with byte arrays, the system copies data across the
inter-process communication (IPC) boundary between the app and the isolated process that WebView uses to render the
web content." (A1). This is the message channel of *LL* §2.1 and §6 (S23: 3.52 ms a paced frame, *measured*). Behind
it our code is Kotlin calling the Rust part through JNI (*WA* §9.3); no other foreign-function path into the page
exists (7.2, the last rows).

### 7.2 Every channel, Android and iOS

Columns: **dir** ↓ app to page, ↑ page to app; **as** binary or text; **ev** events (messages) or calls; **th** the
threads it runs on; **cp** a frame's copies on *LL* §2's basis; **from** the version. "Not found" means no vendor or
engine line was found either way.

| channel | dir | as | ev | th | cp | from | source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Android** `addWebMessageListener` + `JavaScriptReplyProxy` | ↓↑ | `byte[]`/`ArrayBuffer`, string | events; the page must post first: "it needs to post a message from JavaScript first, so the app will have a `JavaScriptReplyProxy` object to respond" (A2) | "The listener callback runs on the application's main (UI) thread" (A1); the page's main thread: the object is injected "in the global scope (`window.objectName`)" (A1), into workers **not found** | 3–4 (*LL* §2.1, theory) | WebView 82, binary 116 (A1, A3) | A1, A2, A3 |
| `JavaScriptReplyProxy#executeJavaScript` | ↓ | script text | a call | the UI thread (*theory*) | a string | androidx 1.16.0 (A3) | A3: "Execute JavaScript as response to a web message sent from a page in the same frame/world combo" |
| `postWebMessage` + `createWebMessageChannel` ports | ↓↑ | as above | events | `setWebMessageCallback(callback, handler)` "on the handler that is provided by the application" (A4): **the only Android channel off the UI thread by API**; page side: wherever the port lives | 3–4 (*theory*, as the listener) | API 23; binary WebView 116 (A3, A4) | A1: "Use this method when you need a simple, async channel for string-based data in earlier Android versions"; A4 |
| — **a port handed to our worker** | ↓↑ | as above | events | the worker's thread, the page's main thread out of the path | as above, + 0 (a transfer) | — | *theory*: "MessagePort objects are transferable objects." (A6, HTML); WebView's own page says only "It is possible to transfer both ports of a channel to JS" and "a port cannot be transferred if one of these has ever happened: i. a message callback was set, ii. a message was posted on it" (A4); **not run** |
| shared memory: `SharedArrayBuffer` in `WebMessageCompat` | ↓↑ | memory | a buffer posted once, then writes | the part's own | 1 (*LL* §2.1) | **alpha**: androidx 1.19.0-alpha03, 2026-12-02 (A3); stable is 1.18.0 (A3); WebView 159+ (*LL*) | A3: "Adds `SharedArrayBuffer` which supplies a `ByteBuffer` for the shared memory, this can be used in `WebMessageCompat` for `WebViewCompat#postWebMessage` and `JavaScriptReplyProxy#postMessage`" |
| `addJavascriptInterface` | ↑ (sync return) | numbers, strings, typed arrays as Java arrays; "`ArrayBuffer`, `DataView` … evaluate to `null`"; "Array return values are not supported" (A1) | a synchronous call: "The JavaScript execution environment blocks until the method in your Android code returns" (A1) | "a background thread" (A1) | ≥ 2 (*theory*) | API 1 | A1: "We don't recommend using this method for modern applications" |
| `evaluateJavascript`, `addDocumentStartJavaScript` | ↓ | script text | a call | the UI thread (*theory*) | a string, base64 for bytes | API 19; androidx 1.9.0 (A3) | A1, A3 |
| `shouldInterceptRequest` (the app's scheme) | ↓ (the ask in the URL) | a stream | a request | a pool thread, 4096 B a JNI call (*LL* §2.1) | 4–5 (*LL*) | API 21 | A1: "For very large files (>10 MB), use the `shouldInterceptRequest` method to stream data" |
| a loopback socket (WebSocket, HTTP) | ↓↑ | binary | events | the network service's IO thread, then the page's | 4–6 (*LL*) | any | *LL* §2.1 |
| the web view pointed at a proxy the app runs (`ProxyController.setProxyOverride`) | — | the page's own requests | — | the proxy's | +2 (*theory*) | androidx 1.1.0 (A5) | A5: "Sets `ProxyConfig` which will be used by all WebViews in the app"; whether QUIC or WebTransport passes a proxy: **not found** |
| **iOS** message handler with reply (`addScriptMessageHandlerWithReply`) | ↑ then ↓ | the six types: "NSNumber, NSString, NSDate, NSArray, NSDictionary, and NSNull" (O21): **no binary** | events | the app's main thread (*not read*); `window.webkit` is `Exposed=Window` (O133): **no worker** | base64, ≥ 2 | 14 (O103) | *WA* a9 |
| `evaluateJavaScript`, `callAsyncJavaScript` | ↓ | script or the six types (O89) | a call | the app's main thread (*theory*) | base64 | 8; 14 | *WA* a10, a11 |
| named buffers (`addBuffer(_:name:to:)`) | ↓ only | memory read as a string | a buffer, then a read | the page's main thread | 1–2 in the app (Swift's form 2) | **27** | O84; *WA* a13 |
| `WKURLSchemeHandler` | ↓, the ask as a body ↑ | a stream | a request | "every task call runs through `callOnMainRunLoopAndWait`"; **a worker reaches it** (*WA* a1, *derived*) | 3–4 (*LL* §2.2) | 11 | O20; *WA* a1–a3 |
| a loopback socket | ↓↑ | binary | events | the network process's, then the page's | 4–5 (*LL* §2.2) | from the app's scheme only (*LL*) | *WA* a26 |
| a proxy the app names (`WKWebsiteDataStore.proxyConfigurations`) | — | the page's own requests | — | the proxy's | +2 (*theory*) | 17 | O121; *WA* a29 |
| shared memory between app and page | — | — | — | — | — | **not found** | *WA* a37: none in 230 public headers (O133) |
| **does not exist: a native function called inside the page's process** | — | — | — | — | — | Android: **not found**; the page runs in "the isolated process that WebView uses to render the web content" (A1), "sandboxed so it actually has even fewer permissions" (A7) | iOS: **not found** as public API; WebKit's private interfaces are out by "Apps may only use public APIs" (O130, *WA* a36) |
| **does not exist: an extension of the engine in native code** | — | — | — | — | — | Android: **not found**; iOS: a web extension exists but is JavaScript with "JSON-serializable" messages (O103, *WA* a22), not native code in the engine | *WA* a22 |

### 7.3 What the page does with no native part, and what a part adds

Where each piece runs (*read*): on Android "WebView's browser code runs in the app's process", with "other services
(ex. GPU service, Network Service) in-process on all OS versions" (A7); the page in the sandboxed renderer (A1, A7). On
iOS the page runs in WebKit's web content process and its WebTransport in the network process
(`NetworkProcess/webtransport/cocoa/NetworkTransportStreamCocoa.mm`, O133). Our client dials from its downloader
worker (`client/view/view.js` starts `transport/downloader.js` as a worker; *read*), so no main thread is in its path.

| a frame's bytes | the page's own WebTransport (K-f), Android | the same, iOS | a native part with the message channel (K-b), Android |
| --- | --- | --- | --- |
| path | kernel → Chromium's QUIC in the **app's process** → a data pipe → the renderer → our worker | kernel → the network process → IPC → the content process → our worker | kernel → quinn in the app's process → JNI into a `byte[]` → the UI thread → serialised → IPC → the renderer's main thread → our worker |
| copies | kernel 1, decrypt 0–1, into the pipe 1, into the stream's chunk 1: **3–4** (*theory*, Chromium's code for this path not read) | **3–4** the same way (*theory*) | kernel 1, decrypt 0–1, into Java 0–1, serialised 1, IPC 0–1, `ArrayBuffer` 1, to the worker 0 (transfer): **3–6** (*LL* §2.1 plus the receive, *theory*) |
| threads | network IO → renderer IO → the worker (*theory*) | network process → content process → the worker (*theory*) | quinn's → **the UI thread** → renderer → the page's main thread → the worker |

So (*derived*, theory): on Android a native part adds **0–2 copies and two thread hops, one of them the app's UI
thread**, over what the web view already does inside the same app process; the processes crossed are the same two.
Measured, that difference is the 3.52 ms a paced frame and 59.0 ms a fill on the S23 (*LL* §6). A port handed to the
worker (7.2) would take the page's main thread out of it; the UI thread stays unless the port's callback is given a
handler on another thread (A4).

### 7.4 The form where only messages cross (K-h)

**What crosses** (*measured* on two iOS simulators, behaviour only, [`paint-under-page.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-trial-paint-under-page/docs/native/evidence/paint-under-page.md)
at `788531844`): one message a slice stepped (24 for a 24-slice scroll), one a jump, each answered after its paint.
The trial's ask is `{show: i}`, about 11 bytes as JSON, its answer about 41 (`{frame, painted, differing}`, the
trial's check field included) (*derived* from `under.js` and `Under.swift`). No frame's byte enters the page.

| | native | the page's | written twice beside the browser's client |
| --- | --- | --- | --- |
| network, the cache | `client/native`'s downloader (already ours) | — | no: the native client exists (*RC* §2) |
| decode | dav1d, OpenJPH native; OpenJPH **no SIMD on Arm** (*read*), 0.87–1.82 × the page's decode time (*derived*, *RR* §2) | — | no: the native decoders exist |
| paint, window and level, zoom and pan | `client/native`'s wgpu painter (248 Rust lines in the trial) | the gestures that ask for them | **yes**: the viewer's view, paint and decode modules, 1749 lines the page no longer loads, have a native twin to keep in step (*measured* count, the trial) |
| the controls, the screens, the report | — | the slider, the touch, every screen | no |

Against `features-by-route.md`'s needs (*theory*): it **eases** the paint stall on WebKit (n2, n34: no WebGL2 in the
page), the page's 256 MiB decoded window (n15: the frames are the app's heap), shared memory and threads (n5: the page
needs none); it **keeps** the engine's memory at rest (≥ ~79 MiB of renderer, *RR* §1) but moves the fill's transient
(131.6 MiB on the emulator, *RR* §1) native; it **costs** a native decode without SIMD on Arm and a message per step
whose paint must land within a refresh (16.7 ms at 60 Hz, *theory*); the report's device fields (n28) come from the app.

**Android's same layering** (*source*): "the SurfaceView punches a hole in its window to allow its surface to be
displayed" and "The view hierarchy will take care of correctly compositing with the Surface any siblings of the
SurfaceView that would normally appear on top of it … though note however that it can have an impact on performance
since a full alpha-blended composite will be performed each time the Surface changes." (A8). Its documented faults:
"If the post-layout transform properties are used to draw a sibling view on top of the SurfaceView, the view may not
be properly composited with the surface." (A8). A transparent `WebView` over it is a `View` background
(`setBackgroundColor`), with no WebView page that documents the layering: **not found**.

### 7.5 Its place in the order (*theory*, provisional)

| | the page with its link (K-a–K-d) | messages only (K-h) | no web view (N rows) |
| --- | --- | --- | --- |
| frames through the page | yes | **no** | no page |
| the engine kept | yes | yes, at rest | no |
| new code | the carrier and a part | the paint's twin, a message handler | every screen |
| iOS's page-kept risks (*D* §4) | all | the paint's and the decoded window's go; the content process's limit stays for the page | none |

On **iOS**, K-h goes ahead of the page with its link: it removes the two risks §6 holds against every page-kept route
there and keeps the screens; it stays behind no web view only on the engine's memory at rest, which no iPhone has
measured. On **Android**, K-e stays first (§6); then K-h sits beside no web view and the page with its link, decided by
the same phone cells (memory, processor, native decode) plus one of its own: a paint per message within a refresh.
**Its smallest trial**, appended to the queue: `paint-under-page.md`'s checks on Android, a `SurfaceView` under a
transparent `WebView` on the emulator (behaviour only), then the S23 (a step's time from gesture to paint).

### 7.6 Sources (fetched 2026-12-25 UTC)

* A1 https://developer.android.com/develop/ui/views/layout/webapps/native-api-access-jsbridge
* A2 https://developer.android.com/reference/androidx/webkit/WebViewCompat (`addWebMessageListener`, `postWebMessage`)
* A3 https://developer.android.com/jetpack/androidx/releases/webkit (1.8.0-alpha01, 1.9.0, 1.16.0-alpha03, 1.18.0, 1.19.0-alpha03; stable 1.18.0, alpha 1.19.0-alpha04, 2026-12-16)
* A4 https://developer.android.com/reference/android/webkit/WebMessagePort
* A5 https://developer.android.com/reference/androidx/webkit/ProxyController
* A6 https://html.spec.whatwg.org/multipage/web-messaging.html
* A7 https://chromium.googlesource.com/chromium/src/+/HEAD/android_webview/docs/architecture.md
* A8 https://developer.android.com/reference/android/view/SurfaceView

## Fixtures and limits

Theory throughout. The measured numbers it uses: one S23, Android 16, WebView 159, one evening's LTE path (*LL*);
one Android 16 emulator, WebView 133, software paint, one 56-frame series, 7 rounds, **unreviewed** (*RR*); the
emulator and simulator behaviour of the trials, no time (*WA*, `viewer-over-its-own-webtransport.md`); GitHub runners,
N ≤ 16, for the server's cost (*RC* §3). No iPhone ran anything; no phone ran any no-link route. The link's processor
time and the door's server cost are not measured. Line counts are the trials', not a product's.
§7 is read and theory: Android's pages fetched 2026-12-25, iOS's quoted from *WA* §9 (2026-12-23) and not fetched
again; no channel was run for it; K-h's counts are two iOS simulators', one 56-frame series, driven gestures; its
Android form is not tried.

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
hand.

You also asked whether our page inside the app can really talk to a native network part, say through an event
channel in Kotlin with a call into our Rust behind it. Yes: Android recommends exactly that channel, it carries raw
bytes both ways, and it is the one we already timed on your phone at a few milliseconds a picture. Each picture is
copied across into the page's process on the way, and the app's main thread handles every message. What surprised us
is how little a native part adds on Android: the web view's own network code already runs inside the app, so the
picture crosses the same boundary either way. The talk can be avoided without dropping the page: let the app fetch,
decode and draw the pictures itself, under a see-through page that keeps the buttons and screens. Then only small
messages cross ("show slice 37", about eleven bytes), never a picture. On iPhone simulators that worked, every step
drawn and exact. It keeps the web engine's memory at rest, removes the drawing problems we saw on Apple's engine, and
means the drawing code exists twice, ours in the browser and ours in the app. We now put it ahead of the page with its
link on the iPhone, and next to the others on Android, and we queued its Android trial.

**Owner's decisions:** whether to run the planned "HTTP/3 fetch across a switch" cell in the phone sitting
(it decides Android's first route), whether the iPhone's order (no page first, then messages only) stands until one is at hand, and whether messages only (K-h) is the form the page-kept routes take from here.
