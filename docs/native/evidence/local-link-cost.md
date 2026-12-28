# What does the local link cost, page to native part on the phone?

*Written 2026-12-21 by one session, before any probe runs; **nothing here is measured** but
the network's own times in §1, which are the rows of 2026-12-10. Official pages fetched 2026-12-21 with `curl` (Apple's
through their documentation JSON), quoted verbatim in §Sources L1–L9. Engine source read at the tags
`claude/app-shell-probe-theory:docs/native/evidence/app-shell-options.md` §9 used (*AS* below; *NC* is
`claude/network-change-theory:docs/transport/evidence/network-change.md`): **Chromium `153.0.8010.0`** (`C:path:line`) and **WebKit
`WebKit-7625.2.8.18.3`** (`W:path:line`). A claim read in source is **derived** and holds at that tag; a number with
no source is **theory**. The bands are computed by [`local_link_cost.py`](local_link_cost.py).*

*Corrected 2026-12-21 after a blind review: the Android WebSocket's reads (§2.1) were taken as 1000 B through a frame at
reading pace; the source times the read-size window from each read's start, so after about 100 small reads a frame goes
in 32 KiB reads. That band's slow end falls from 14.4 to 6.5 ms and check W1r is restated (§5); no verdict moves. Also
corrected: the busy-thread wait (the longest task in front, not a display frame), the WebSocket's CPU share (about 3%,
not under 2%), W1t's single threshold, and the owner's paragraph's fill bound (three quarters of a second, not a quarter). After that correction's review: the
fill's bound without iPhone's message pipe is a quarter of a second (246 ms), not a fifth; §2.1's 32 KiB starts after a fill's first 100 reads.*

**The question.** In candidates A and B of the native design (`claude/migrating-client-design:docs/native/design.md`
§Open 1 and 4) the page in an app shell gets its frames from a native part on the same phone. Three links can carry
them: (1) a loopback WebSocket, (2) a scheme the app answers, (3) a message channel. What does each cost, on Android
and on iOS, against the network's own time — could it ever be the bottleneck?

## The answer

* *Measured once on Android, 2026-12-22 (§6)*: no link binds; the scheme and the reply proxy ran paced frames over
  their bands (1.3–13.8 ms) while their fills sat inside them; the loopback WebSocket was not measured.
* **None of the three binds on the 2026-12-10 network, on either platform (theory).** Moving one 262 144-byte frame
  costs 0.1–7 ms of work on the phone against 53–65 ms on the wire; a 34 MB fill 6–724 ms against 6.9–8.4 s. The link
  would bind only above about **1.1 Gbit/s** for every link but one, and above **about 380 Mbit/s** for iOS's message
  channel, which carries no binary and must go through base64 (§3).
* **What separates them is not speed but shape** (derived from source, §2): Android's scheme holds a frame's last
  bytes until 64 KiB more arrive or the response ends, so it needs one response a frame (*refuted on one phone,
  2026-12-22, §6*: all 100 KiB reached the page within 7 ms of the write, 2 s before the end); iOS's scheme and Android's
  message channel run every chunk through the app's main thread, so a busy UI adds the longest task in front of each hop
  (about a display frame when the UI keeps its budget); the
  loopback WebSocket keeps the client unchanged and owns a port that iOS takes away in the background.
* **Verdict, per platform (theory, scope §Fixtures):** the loopback WebSocket first on both (the client unchanged,
  cost inside the band); the scheme second (a new carrier, one response a frame); the message channel last on iOS
  (base64, main thread) and an option on Android only for its shared-memory form, still in preview.
  *Corrected 2026-12-27:* this ranking is withdrawn. It rested partly on the held tail §6 refuted
  (`../../app/evidence/ways-into-an-app.md` §5.13), and on Android a later run puts the loopback last by processor:
  on one S23 shared memory with its journal took 6.2 s a GiB against the loopback's 16.5, the port 8.4 (2026-12-26, two
  rounds, `../../app/evidence/page-kept-whole.md` §1). The order there now is shared memory, the port, the scheme, the
  loopback as the fallback (`../../app/README.md` §A); on iOS the scheme leads on simulators (`../../app/evidence/leanest-link-on-the-iphone.md`).

## 1. What a link must carry, and the network's own time (measured)

Rows: `claude/work-ledger:docs/phone-rows/raw/2026-12-10/sitting-cellular/b-T-D/mobile.jsonl`, cell D's `exact` opens
(6), and `e-migration/` as *NC* §5 reads it. Fixtures: one S23, Chrome `158.0.8127.107`, its carrier on LTE at one
place, one internet host, `dbts_b1` (exact), `usb_cine`.

| quantity | value | label |
| --- | --- | --- |
| the frame | 262 144 B, `usb_cine`'s largest decoded frame (*NC* §5); the link carries the coded frame, no larger, and both sides of every comparison below scale with it, so the verdicts hold | the question's |
| the fill | 34 MB, the exact window of `dbts_b1` (16 frames of 2.14 MB mean; `ask-model.md` "34 MB exact"); the rows' window is 32 100 338 B on the wire | the question's; the rows' bytes measured |
| goodput, exact fills | 32.5–39.4 Mbit/s over 6 opens (`goodputMbps`) | measured |
| the window's fill | 6 987–8 342 ms (`fillMs`, 6 opens) | measured |
| the frame on the wire at that goodput | 53.2–64.5 ms, plus a round trip of 49–111 ms when asked (*NC* §5) | derived |
| 34 MB on the wire | 6.90–8.37 s | derived |

## 2. Each link, read in source

Counted from the QUIC part's receive buffer to an `ArrayBuffer` the client holds; the decoder's own input copy is the
same on every link and left out. Copies and hops are **derived** where a line is cited, **theory** otherwise.

### 2.1 Android (WebView, Chromium `153.0.8010.0`)

| | loopback WebSocket `ws://127.0.0.1:<port>/<secret>` | the app's scheme (`shouldInterceptRequest`, `WebViewAssetLoader`) | message channel (`JavaScriptReplyProxy.postMessage(byte[])`) |
| --- | --- | --- | --- |
| path | relay → kernel loopback → network service reads → a data pipe → the renderer → `ArrayBuffer` | the app's `InputStream` → a 4 KiB Java array → the data pipe → the renderer's body stream → the client joins chunks | Java `byte[]` → the app's UI thread → serialised → IPC → the renderer → `ArrayBuffer` on the page's main thread |
| copies | **4–6**: relay 0–1, kernel in 1 and out 1, the read buffer into the pipe 1 (`C:services/network/websocket.cc:865`), a message's earlier parts kept 0–1 (`C:third_party/blink/renderer/modules/websockets/websocket_channel_impl.cc:1144`), `DOMArrayBuffer::Create(data)` 1 (`C:.../dom_websocket.cc:632`) | **4–5**: native into Java 0–1, into the 4 KiB array 1, `GetByteArrayRegion` into the pipe 1 (`C:components/embedder_support/android/util/input_stream.cc:151`), the stream's chunk 1, the client's join 1 (theory) | **3–4**: native into Java 0–1, `CopyInto` at serialisation 1 (`C:content/browser/android/message_payload.cc:49-52`), IPC 0–1, the `ArrayBuffer` 1 (theory) |
| grain | socket reads of **1000 B** until the last 100 reads ran above 1.2 MB/s, then 32 KiB on Android (`C:net/websockets/websocket_basic_stream.cc:77-89`, `websocket_basic_stream.h:89`); the window is timed from each read's *start* (`OnRead(now)` before `connection_->Read`, `C:net/websockets/websocket_basic_stream.cc:304-309`; the check, `:150-162`), so only the read that waited out a gap slows it: after each gap about 100 reads of 1000 B, then 32 KiB at the burst's rate, **about 105 reads a frame** at reading pace, 62% of its bytes in 32 KiB reads (derived; simulated, `claude/work-ledger:docs/queue/LOCAL-LINK-COST-REVIEW/readsize.py`: 106 reads, 101 of 1000 B); 32 KiB through a fill after its first 100 reads; the receive pipe 64 KiB (`websocket.cc:69-70`). Reads stay small through a frame only if the page drains that pipe slower than 1.2 MB/s (theory) | **4096 B a JNI call** (`input_stream.cc:42-43`, "Effectively the maximum number of bytes that will be copied during a JNI call"); 64 KiB a pipe write (`C:services/network/public/cpp/net_adapters.cc:17`), each a thread-pool task and its reply (`C:components/embedder_support/android/util/android_stream_reader_url_loader.cc:431`) | one message; its size: no limit found, and "Be aware that large byte buffers can lead to out-of-memory crashes on low-end devices" (L1) |
| thread hops a frame | 3: relay → network service IO → renderer IO → the socket's thread (theory) | 2 a 64 KiB block (the pool and back) | 3: the QUIC thread → the UI thread (the class is `@UiThread`, L1) → the renderer → the page's main thread (the injected object lives in the window; theory) |
| what bounds its rate | IPC a read: about 105 a frame at reading pace (100 of 1000 B, then 32 KiB) | the JNI calls (64 a frame) and the pool's hops; **a held tail:** `Read` loops `while (remaining_length > 0)` until 64 KiB or end of stream (`input_stream.cc:121`), so a frame's last bytes wait for the next 64 KiB or the response's end (derived) | the UI thread: idle, a hop; busy, the longest task in front of it, about a display frame (16.7 ms at 60 Hz) when the UI keeps its budget (theory) |
| the client | unchanged (`ws-session.ts` dials any `ws_url`, *AS* §9.2) | a new carrier reading a streamed `fetch` body; the ask in the URL (`WebResourceRequest` has `getUrl`, `getMethod`, `getRequestHeaders` and no body, L4) | a new carrier |
| opens (*AS* §9.2, derived) | yes: no mixed content, Local Network Access off in WebView; cleartext to loopback needs config below Android 17 | yes | yes, with `WEB_MESSAGE_ARRAY_BUFFER` |

The shared-memory form, `postMessage(SharedArrayBuffer)`: "Unlike postMessage , the contents of the buffer are not
copied: writes performed by the application are visible to the JavaScript context, and vice versa, without posting
another message. The receiving JavaScript context has to be cross-origin isolated" (L1). One copy into the buffer,
none after; how the page learns a write landed is not in the page (a message per frame or polling, theory); WebView
159 or later and androidx `1.19.0-alpha` (*AS* §9.2). Not banded below: its cost is the one copy, its work a ring
protocol.

### 2.2 iOS (WKWebView, WebKit `WebKit-7625.2.8.18.3`; the page on the app's own scheme, *AS* §9.2)

| | loopback WebSocket | the app's scheme (`WKURLSchemeHandler`) | message channel |
| --- | --- | --- | --- |
| path | relay → kernel loopback → the network process's `NSURLSessionWebSocketTask` → IPC → the web process → `ArrayBuffer` | the app's `Data` → `didReceive` on the app's main run loop → IPC → the web process's loader → the body stream | binary only as a string: `Data` → base64 → `callAsyncJavaScript` arguments → the page → decoded |
| copies | **4–5**: relay 0–1, kernel in and out 2, the message to the web process 1, the `ArrayBuffer` 1 (theory, from the path) | **3–4**: `SharedBuffer::create(data)` wraps (`W:Source/WebKit/UIProcess/API/Cocoa/WKURLSchemeTask.mm:127`), the IPC message 1 (its encoding not read), the stream's chunk 1, the client's join 0–1 | base64 encode, IPC of 4/3 the bytes, decode, the `ArrayBuffer`: two passes at base64's rate and 2.3 copies (theory) |
| grain | **one whole message at a time**: `receiveMessageWithCompletionHandler`, and the next read asked only when that one is handed on (`W:Source/WebKit/NetworkProcess/cocoa/WebSocketTaskCocoa.mm:91,117`); no size cap: WebKit sets `maximumMessageSize = NSIntegerMax` (`W:.../NetworkSessionCocoa.mm:1820`) against Foundation's limit (L7) | one `didReceive` call, any size: "You may call that method multiple times to deliver data incrementally" (*AS* S32) | one call |
| thread hops a frame | 4: relay → the network process's delegate queue → IPC → the web process → the page's thread (theory) | **the app's main thread, and the caller waits**: `callOnMainRunLoopAndWait` (`WKURLSchemeTask.mm:41-49`), then IPC to the web process | the app's main thread for the call (theory), the page's main thread |
| what bounds its rate | one message in flight on the receive | the main thread: idle, a hop; busy, the longest task in front of each call, about a display frame when the UI keeps its budget (theory) | base64: 0.1–1 GB/s a pass (theory), and the main thread |
| the client | unchanged | a new carrier reading a streamed `fetch` body | a new carrier |
| opens | from an app-scheme page, not mixed content; ATS on it **not found** (*AS* §9.2) | yes | page to native: "Allowed types are NSNumber, NSString, NSDate, NSArray, NSDictionary, and NSNull" (L5); native to page: "Supported value types are NSNumber, NSString, NSDate, NSArray, NSDictionary, or NSNull" (L6) |

## 3. The predicted time

**Formula (theory):** `t(B) = c·B/m + Σ n_g·h_g + H·h_t`, with `c` the copies (§2), `m` one core's copy rate, `n_g`
the chunks at each grain and `h_g` its fixed cost, `H` the hops and `h_t` a hop. iOS's message channel adds `2B/b` for
base64 at rate `b`. Every term is **theory** but the counts, which are derived from §2:

| term | band | why that band |
| --- | --- | --- |
| `m`, copy rate of one phone core | 20–2 GB/s | a big core to a small core of a low-end phone; no measured source |
| `h` a JNI call | 1–5 µs | |
| `h` an IPC message or a socket read | 10–50 µs | |
| `h_t` a hop to an idle thread | 10–100 µs | |
| a request (Android's scheme, one a frame) | 0.1–1 ms | |
| `b` base64, one pass | 1–0.1 GB/s | native encoder to a JavaScript decode loop |

**Bands** (`python3 docs/native/evidence/local_link_cost.py`; fast end of every term to slow end; the frame at reading
pace, the fill in 16 frames; "binds above" is the network rate past which the slow end of the fill would take longer
than the wire, all its work counted serial):

| link | one 262 144 B frame | a 34 MB fill | binds above |
| --- | --- | --- | --- |
| Android loopback WebSocket | 1.2–6.5 ms (105 reads at reading pace) | 24–190 ms | 1 440 Mbit/s |
| Android app scheme | 0.30–2.8 ms | 27–246 ms | 1 100 Mbit/s |
| Android message channel | 0.08–0.87 ms | 6–74 ms | 3 700 Mbit/s |
| iOS loopback WebSocket | 0.17–1.5 ms | 18–143 ms | 1 900 Mbit/s |
| iOS app scheme | 0.17–1.8 ms | 7–88 ms | 3 100 Mbit/s |
| iOS message channel | 0.58–5.8 ms | 72–724 ms | 380 Mbit/s |
| **the network, 2026-12-10 rows** | **53–65 ms** (+ a round trip) | **6.9–8.4 s** | |

The script's output (2026-12-21):

```
link                               frame ms        fill ms  binds above, Mbit/s
Android loopback WebSocket     1.17-  6.54   23.8- 189.5                 1435
Android app scheme             0.30-  2.78   27.1- 246.3                 1104
Android message channel        0.08-  0.87    5.7-  73.6                 3696
iOS loopback WebSocket         0.17-  1.46   17.8- 143.3                 1898
iOS app scheme                 0.17-  1.77    7.2-  88.0                 3091
iOS message channel            0.58-  5.80   72.4- 723.7                  376
Android WebSocket reads: 105 a frame after a gap, 1135 a fill
network at 32.5 Mbit/s: frame 64.5 ms, fill 8.37 s
network at 39.4 Mbit/s: frame 53.2 ms, fill 6.90 s
```

**Outside the bands (theory):** a busy main thread adds the longest task in front of each hop (about a display frame,
16.7 ms at 60 Hz, when the UI keeps its budget) on Android's message channel and iOS's scheme and message channel; Android's scheme without one response a frame
holds a frame's tail until the next 64 KiB arrives (§2.1), up to the next frame's ask, about a second at reading pace.

**Verdicts, each scoped to one phone-class CPU, the 2026-12-10 LTE goodput and the terms above (theory):**

* **Loopback WebSocket, both platforms: never the bottleneck below about 1.4 Gbit/s**; the frame's work is at most
  12% of its wire time at the slow end, and runs as the bytes arrive. Its CPU share at 40 Mbit/s is about 3% of one
  small core, copies and calls (`c·rate/m` 1.5%, 153 reads and 76 pipe writes a second at 50 µs 1.1%).
* **App scheme, both: never the bottleneck**, with one response a frame (Android, for the held tail); on iOS, a frame
  waits on the app's main thread.
* **Message channel: Android never the bottleneck, but on the UI thread both ends; iOS could bind on a link above about
  380 Mbit/s** (fast Wi-Fi, theory) and loads the main thread with base64.

## 4. What each adds, and how it fails

| | loopback WebSocket | app scheme | message channel |
| --- | --- | --- | --- |
| native parts | a WebSocket listener on `127.0.0.1`, port 0, a secret a launch; the relay writing the server's WebSocket mapping (`docs/WIRE.md` §The WebSocket mapping) | a handler mapping an ask URL to a frame; a blocking stream fed by the QUIC part (Android); a task table with `start`/`stop` (iOS) | the listener with an origin allowlist; a poster on the UI thread (Android); base64 and `callAsyncJavaScript` (iOS) |
| page parts | none: the transport file names the URL | a carrier reading `fetch` bodies, the asks as URLs | a carrier and its framing |
| app backgrounded | Android: the shell must keep the QUIC part alive (a foreground service, theory); iOS: "your app should close the listening socket when it goes into the background", else "reclaims the resources from underneath your listening socket" (L8): re-listen on return, the page re-dials | no port; tasks stop with the app (theory) | the proxy and the page pause with the app (theory) |
| port taken | port 0 cannot collide; another app connecting is refused by the secret | none | none |
| page reloaded | the socket closes; the page re-dials loopback while the QUIC connection stays up (theory: a gain) | the in-flight tasks stop; the QUIC part must cancel their asks | the reply proxy is the old page's; the new page must message first (theory) |
| work, in parts (theory) | listener and handshake; the relay's framing; per-launch secret; foreground handling | a handler a platform; the stream bridge; a new client carrier | a poster a platform; framing; on iOS base64; a new client carrier |

## 5. What would refute it

The probe's checks (*AS* §9.4) with timing added, each pair of links interleaved, on the probe app over the shell's
own loopback relay fed from memory (no network):

| check | setup | prediction | refuted by |
| --- | --- | --- | --- |
| W1t (extends W1) | 200 frames of 262 144 B as 64 KiB messages at one a 0.94 s, then 34 MB as fast as the page reads | per frame from the relay's write to the page's last `onmessage` under 7 ms; 34 MB in under 190 ms (1.4 Gbit/s) | a median frame over 7 ms, or 34 MB in over 190 ms |
| W1r | as W1t at reading pace, logging the network service's read sizes (netlog) | after each gap about 100 reads of 1000 B, then 32 KiB, about 105 reads a frame; 32 KiB through the fill | 1000 B reads through a whole frame at reading pace, the page draining the pipe |
| S1t (extends S1) | one response of 100 KiB written, then a 2 s pause, then the end | the page sees 64 KiB before the pause and the rest only at the end | all 100 KiB before the end |
| S1f | one response a frame, as W1t | the bands of §3 | slower than the band's slow end |
| M1t (extends M1) | as W1t by `postMessage(byte[])`, with the UI thread idle and then busy 10 ms a frame | idle: within the band; busy: up to the 10 ms task more a frame | outside either |
| i3t, i5t | W1t and S1t's timing on iOS (needs a device and a Mac, *AS* §9.3) | the bands of §3 | outside them |

Each runs with the phone on charge and nothing else in front; the CPU's clocks and the WebView version recorded.

## 6. Measured on one Android phone, 2026-12-22

*Fixtures*: one S23, Android 16, WebView 159.0.8154.107, on USB and charged, the probe's *Local links, timed* (5 rounds,
links rotated, per link 200 frames of 262 144 B one every 940 ms and 5 fills of 130 frames, 34 078 720 B), the page
isolated; the bands are §3's, restated for 130-frame fills before the run (`links(130*262144, 130, end)`: scheme 38.5–360.8
ms, message channel idle 10.3–113.7 ms). Rows: `claude/work-ledger:docs/phone-rows/raw/2026-12-22/phone-sitting-1/``app-shell-probe/`. *Measured* (median, p90; `b` the clock bracket):

| link | frame, ms | band | frame inside a fill, ms | fill, ms | band |
| --- | --- | --- | --- | --- | --- |
| loopback WebSocket | not measured: the probe listened on `::1`, the page dialled `127.0.0.1` | 1.17–6.54 | | | 27.3–224.1 |
| app scheme | 10.98 (11.94), `b` 0 | 0.30–2.78: **over** | 2.30 | 299.5 (305.6) | inside |
| message channel, UI idle | 3.33 (3.63), `b` 0.10 | 0.08–0.87: **over** | 0.50 | 65.5 (74.3) | inside |
| message channel, UI busy 10 ms | 13.83 (14.29), `b` 0.11 | up to 10.87: **over** | 10.31 | 1 340.7 (1 342.0) | none |
| message port | 3.52 (3.91) | none | 0.45 | 59.0 (61.2) | none |
| shared buffer | 1.30 (1.41) | none | 0.21 | 27.8 (31.8) | none |

Against the network's 53–65 ms a frame and 6.9–8.4 s a fill (§1, another evening): **no link binds**. A paced frame adds at
most 13.8 ms (21–26 %, the busy channel), the scheme 11.0 ms (17–21 %); inside a fill at most 10.3 ms a frame, 4.3 % but
for the busy channel's 19 %. The scheme's 64 KiB hold (§2.1) is refuted: a 100 KiB response then a 2 s pause reached
the page whole at 1.6–6.7 ms, 5 of 5. Why paced frames run over while fills sit inside is open: the first paced frame of a
visit, asked with no 940 ms idle before it, was faster than its visit's median in 23 of 25 visits (scheme 3.7–9.5 ms,
the idle channel 0.63–3.12 ms), which fits an idle phone's clocks slowing down (*theory*, not shown); the probe's own
`?pace=0` against its default, interleaved, would decide it.

## Fixtures and limits

Theory throughout, but §1 and §6. The network's times are one S23 on LTE at one place, one host, one evening (2026-12-10),
`dbts_b1` exact and `usb_cine` (lossy-sourced, a function check). The copy rate, call, IPC, hop and base64 costs are
unsourced bands (§3); a phone slower than their slow end moves every verdict in proportion. Source read at one
Chromium and one WebKit tag; which iOS release carries the WebKit tag is not found (*AS* §9). Not read: how WebKit
encodes a `SharedBuffer` in IPC, how Blink turns a `fetch` body into chunks, quinn's or Network.framework's receive
copies. The frame column is work, not latency: with the link fed as bytes arrive, the delay past the last byte is about
one chunk and the hops.

## In plain words, for the owner

The page inside the app gets its pictures from the app's own network part, on the same phone, through one of three
doors: a local socket the page already knows how to use, an address the app answers itself, or a message pipe. Each
door costs a few copies of the bytes and a few hand-offs between threads. On paper, moving one picture through any of
them takes between a tenth of a millisecond and about seven milliseconds, while the same picture took 53 to 65
milliseconds to cross the mobile network on 10 December; a whole window of 34 MB takes at most three quarters of a
second through the doors (a quarter of a second but for iPhone's message pipe) against seven to eight seconds on the network. So none of the doors slows the viewer on that
network, and only iPhone's message pipe, which cannot carry raw bytes and has to turn them into text first, could
become the slow part on a link faster than about 380 Mbit/s. What separates the doors is how they behave, not speed:
the local socket needs no change to the viewer but must be closed and reopened when an iPhone app goes to the
background; the app's own address needs one response per picture on Android, or the end of a picture waits for the
next; the message pipe passes through the app's screen thread, so a busy screen delays pictures by its longest task. The recommendation is
the local socket on both phones, then the app's address; the timed checks in §5 on the Android probe would show if the
paper is wrong. **Owner's decision:** none new; it feeds §Open 4 of the native design.

## Sources

Fetched 2026-12-21.

* **L1** androidx `JavaScriptReplyProxy`, <https://developer.android.com/reference/androidx/webkit/JavaScriptReplyProxy>:
  "@ UiThread public abstract class JavaScriptReplyProxy"; `postMessage(byte[])`: "Be aware that large byte buffers can
  lead to out-of-memory crashes on low-end devices."; `postMessage(SharedArrayBuffer)`: "Unlike postMessage , the
  contents of the buffer are not copied: writes performed by the application are visible to the JavaScript context,
  and vice versa, without posting another message. The receiving JavaScript context has to be cross-origin isolated to
  be able to receive a SharedArrayBuffer".
* **L2** `WebViewClient.shouldInterceptRequest`, <https://developer.android.com/reference/android/webkit/WebViewClient>:
  "Note: This method is called on a thread other than the UI thread so clients should exercise caution when accessing
  private data or the view system."
* **L3** `WebViewAssetLoader`, <https://developer.android.com/reference/androidx/webkit/WebViewAssetLoader>: "This class
  is expected to be used within shouldInterceptRequest , which is invoked on a different thread than application's main
  thread."
* **L4** `WebResourceRequest`, <https://developer.android.com/reference/android/webkit/WebResourceRequest>: its methods
  are `getMethod`, `getRequestHeaders`, `getUrl`, `hasGesture`, `isForMainFrame`, `isRedirect`.
* **L5** `WKScriptMessage.body`, <https://developer.apple.com/documentation/webkit/wkscriptmessage/body>: "Allowed
  types are NSNumber, NSString, NSDate, NSArray, NSDictionary, and NSNull."
* **L6** `WKWebView.callAsyncJavaScript(_:arguments:in:in:completionHandler:)`, Apple's documentation: "Supported
  value types are NSNumber, NSString, NSDate, NSArray, NSDictionary, or NSNull."
* **L7** `URLSessionWebSocketTask.maximumMessageSize`, Apple's documentation: "The maximum number of bytes to buffer
  before the receive call fails with an error."
* **L8** TN2277 *Networking and Multitasking*, <https://developer.apple.com/library/archive/technotes/tn2277/_index.html>:
  "your app should close the listening socket when it goes into the background and reopen it when it comes back into
  the foreground."; "If the system suspends your app and then, later on, reclaims the resources from underneath your
  listening socket, your app will no longer be listening for connections, even after it has been resumed."
* **L9** `WKScriptMessageHandlerWithReply`, Apple's documentation: "Adopt the WKScriptMessageHandlerWithReply protocol when your app needs to receive
  JavaScript messages from a web view and provide an appropriate response."
* Engine source: Chromium `153.0.8010.0` from `chromium.googlesource.com` and WebKit `WebKit-7625.2.8.18.3` from
  GitHub, at the lines cited in §2.
