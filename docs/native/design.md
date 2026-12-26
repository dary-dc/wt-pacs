# The native client's design

The native client as it is designed now, and the open choice of a client that keeps its connection across a network
change. The plan, its measurements and the owner's decisions: [`README.md`](README.md); the QUIC stacks:
[`quic.md`](quic.md), [`quic-compared.md`](quic-compared.md); the reasons and numbers: [`evidence/`](evidence/); the work
in flight: [`../lines/native.md`](../lines/native.md). Rewritten in place, never appended to (`CLAUDE.md` §Docs). Not
drawn yet: `design.html` is owed ([`../lines/native.md`](../lines/native.md) §In flight).

## What it is

```
built, paused (client/native)                            the open choice (evidence/migrating-client.md)
 core: transport · verify · decode · cache · paint         A  app shell: the page, unchanged ── local link ── QUIC part
   │  wt-pacs/1 (raw QUIC, quinn)                          B  app shell over the OS's stack (Android: the page's HTTP/3 fetch;
   ▼                                                           iOS: a Swift part on Network.framework)
 server: one endpoint, h3 and wt-pacs/1 (--raw-quic)       C  the core above, its UI in a shape of README §4
 window: winit + the painter on wgpu (lab)                 D  the browser, re-dialling faster (the comparator)
```

| part | owns | state |
| --- | --- | --- |
| core (`client/native`) | the dial and the streams on `wt-pacs/1`, the frame check, native decode, the native cache, the painter | built, measured on lavapipe in containers, paused ([`README.md`](README.md) §Status) |
| server's raw door | `wt-pacs/1` beside `h3` on the one endpoint, served by the WebTransport path's code | built, off unless `--raw-quic` ([`../WIRE.md`](../WIRE.md) §The raw QUIC mapping) |
| QUIC part | in an app shell, the connection to the server, the network it is bound to, the OS's network signal, the move or the re-dial | designed, not built ([`evidence/migrating-client.md`](evidence/migrating-client.md) §2 A) |
| local link | how a page in an app shell reaches its QUIC part: a loopback WebSocket the `"ws"` client already speaks; else the app's scheme or a message channel | designed; the Android probe built, not run (*AS* below) |

## Rules

* Natively as in the browser, a frame is `exact` only after its check against the ingest's digest; the native cache
  holds only `true` frames and re-checks on read ([`README.md`](README.md) §8.4).
* Both clients get the same bytes from the same server code: from the first FoD message on, a `wt-pacs/1` session is
  served by the WebTransport path's code ([`../WIRE.md`](../WIRE.md) §The raw QUIC mapping).
* Nothing in either client needs its connection to survive a network change: a re-dial loses time and a half-received
  frame's bytes, nothing else (*NC* §1, source).
* No browser moves a WebTransport session; the page's session is re-dialled on every platform (*CM* §6.4, source code).
* A move keeps the server's address: across an address family every client reconnects (RFC 9000 §9).
* In an app shell on iOS the page is served on the app's own scheme: from an `https` page WKWebView blocks the loopback
  socket (*AS* §9.2, derived at WebKit `WebKit-7625.2.8.18.3`).

*NC*, *CM*, *MM*, *NM*, *AS*: the evidence files [`evidence/migrating-client.md`](evidence/migrating-client.md) names at
their reviewed commits, none merged yet.

## Decided

| choice | when, whose | evidence |
| --- | --- | --- |
| a native client speaks raw QUIC with its own ALPN, `wt-pacs/1`, beside WebTransport for the browser | 2026-10-26, the owner | [`quic.md`](quic.md) §5 item 2, [`README.md`](README.md) §8 |
| the native path is paused; the web's mobile options are explored first | 2026-11-15, the owner | [`../lines/native.md`](../lines/native.md) |
| the server offers `wt-pacs/1` only under `--raw-quic` | 2026-12-05, the release | [`../WIRE.md`](../WIRE.md) §The raw QUIC mapping |

The owner's other open decisions (app shape, the cache's policy, intended use, distribution, the QUIC stack per
platform) stay where they are: [`README.md`](README.md) §7, [`quic.md`](quic.md) §5.

## Open

**1. Which client keeps the reader's frames coming across a network change** (Android and iOS; desktop apart).
Options, each at its best and none eliminated on a phone ([`evidence/migrating-client.md`](evidence/migrating-client.md)
§1–§2): **A** the page in an app shell over a QUIC part (keeps the whole client); **B** an app shell over the OS's own
stack (Android: the page's HTTP/3 `fetch` with a request held open, which Chromium then moves on every switch, and a
frame door on HTTP/3; iOS: a
Swift part on Network.framework raw QUIC with `.handover`, moving after the loss); **C** the native core under a shape of [`README.md`](README.md) §4
(keeps the core, not the page; every screen again, once in Slint, Compose Multiplatform or Flutter); **D** the browser re-dialling on `change`, before the transport file, and
make-before-break, with a liveness check where `change` does not fire (*theory*). *Theory* (§3 there): on Wi-Fi lost the browser waited 1.6–2.7 s (*measured*, one S23), almost all the
phone's switch and the browser's noticing; A and C wait `S_b + D_os` + 0.24–0.51 s (*derived*), so they lead D only by
how much sooner a native part hears the OS and sends on mobile, a term no row has; B on Android with a request held
open moves on every switch (*theory*, Chromium's check read in source; whether another check stops a page's `fetch` is
not read) and waits the server's path validation as the others do. *Decides it*: the switch client's phone run (*NM* §5), the Android WebView probe (*AS*
§9.4), the split of the browser's wait (*NC* §6), the phone's cells with stock HTTP/3 for B on Android (*H3*, the fetch
arm on PR 586), then a head-to-head on one phone, A or C against B on Android (a request held open) against D, pre-registered in [`evidence/migrating-client.md`](evidence/migrating-client.md) §5 (Android; the held request and D's changes
built first). *Evidence so far*: no switch run for any candidate; for A, the product's viewer runs in WKWebView (iOS 18.6, 26.2 simulators) and an Android WebView (one emulator, 133 and 162) over the loopback relay, behaviour only, its costs named in [`evidence/viewer-in-app-shell.md`](evidence/viewer-in-app-shell.md); for B on Android, the fill's `GET` from an Android WebView (133, 162) moved at 20 of 20 emulated switches each ([`evidence/viewer-without-socket.md`](evidence/viewer-without-socket.md), the app holding `ACCESS_NETWORK_STATE`).

**2. In a QUIC part, move or re-dial.** Options: quinn's `rebind` to a socket bound to the new network (no probe), or a
new connection on it. *Theory*: a move ties a re-dial at best and costs up to one `R` for a frame over one datagram; it
gains only a half-received frame's resend; on Wi-Fi appearing a make-before-break re-dial is no worse (*NM* §4).
*Decides it*: *NM* §5.3's fill rule (median D1 − E-os above 0.15 s in 9 of 12 rounds: build the move). *Evidence so far*:
none run; the switch client is built (PR 585).

**3. Bind to mobile before the phone switches.** *Theory*: with mobile kept up, a socket bound to it skips most of `S`
(*NM* §1, §4). *Decides it*: *NM* I6 and its rule (D1 with mobile up at the switch below D1 without by more than 0.5 s).

**4. The local link, per WebView.** Options: the loopback WebSocket (the client unchanged), the app's scheme streamed
into a `fetch` body, a message channel (each a new file in the client). *Derived from source*: the loopback socket opens
in the Android WebView (no mixed content, Local Network Access off) and from an app-scheme page in WKWebView (*AS* §9.2).
*Decides it*: the probe's W1–W3, S1, M1 (Android) and i3–i5 (iOS, no device). *Evidence so far*: the viewer runs over the app's scheme (iOS 18.6, 26.2 simulators) and a message port (Android 133, 162; shared memory 162 only, posted to the window), every pass as over the socket, behaviour only ([`evidence/viewer-without-socket.md`](evidence/viewer-without-socket.md)); with no link for frames at all, the app painting under a transparent page that keeps the slice controls (iOS 18.6, 26.2 simulators and an Android 36 emulator, a `SurfaceView` under a transparent `WebView`: one message a slice stepped, every frame painted exact, behaviour only, [`evidence/paint-under-page.md`](evidence/paint-under-page.md)); the release's own viewer the same way, every control the browser's but telemetry and the strip, no frame and no decoder in the page, one message a step and a `display` a finger's move, and a network change in a fill dialled again at the system's news, the longest wait between frames under 0.5 s where the idle timeout had held it 30 s, and its server's end in a fill survived (an ask on the ended session fixed by reading, not caught by a run), and a dial to a server that does not answer held no step, each step asking a slice not held (steps about 1 s, the mutant 30 s, 3 of 3 each), and a session that fails its first asks a failed dial (by reading, its rerun as before), a server that accepts and closes dialled once a second, not in a spin (10 dials in 10 s, the mutant 2 037), and these joined with a restarted server's reset and a 1 s keep-alive, each visit as alone ([`evidence/under-page-whole.md`](evidence/under-page-whole.md) §The fixes joined, with the accept-and-close wait) (Android 36 emulator; the iOS path monitor built, not exercised; iOS 18.6, 26.2 simulators; behaviour only, [`evidence/under-page-whole.md`](evidence/under-page-whole.md)); the phone's times in [`local-link-cost.md`](https://github.com/dary-dc/wt-pacs/blob/claude/phone-sitting-1-read/docs/native/evidence/local-link-cost.md) §6 (on `claude/phone-sitting-1-read`).

**5. The server for a moving client.** On the default dual-stack bind quinn resets the window and RTT on every move, a
port-only one included (*MM* §3, *NM* §2, derived). Options: bind an IPv4 address, or map the peer to its canonical form
before quinn sees it (*theory*, not read further). *Decides it*: *NM* I2 (the window's value across a port-only move on each bind).
