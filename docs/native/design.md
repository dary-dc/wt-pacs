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
| local link | how a page in an app shell reaches its QUIC part: a loopback WebSocket the `"ws"` client already speaks; else the app's scheme or a message channel | designed; the Android probe run once: isolation as predicted, the WebSocket unanswered by the probe's own fault (*AS* §9.4) |

## Rules

* Natively as in the browser, a frame is `exact` only after its check against the ingest's digest; the native cache
  holds only `true` frames and re-checks on read ([`README.md`](README.md) §8.4).
* Both clients get the same bytes from the same server code: from the first FoD message on, a `wt-pacs/1` session is
  served by the WebTransport path's code ([`../WIRE.md`](../WIRE.md) §The raw QUIC mapping).
* Nothing in either client needs its connection to survive a network change: a re-dial loses time and a half-received
  frame's bytes, nothing else (*NC* §1, source).
* A dropped `Session` closes its connection: the server sends what a session asked to its end, so a connection left open
  after a re-dial is filled twice ([`evidence/old-connection-after-change.md`](evidence/old-connection-after-change.md), 1.44–1.80× to 1.01×, one emulator).
* No browser moves a WebTransport session; the page's session is re-dialled on every platform (*CM* §6.4, source code).
* A move keeps the server's address: across an address family every client reconnects (RFC 9000 §9).
* A loopback relay listens on the address the page dials, by number: Android's `InetAddress.getLoopbackAddress()` is `::1`,
  which `ws://127.0.0.1` never reaches (libcore source; the probe on a phone, 2026-12-23: [`../../lab/devices/app-shell-probe/README.md`](../../lab/devices/app-shell-probe/README.md) §Emulator, branch `claude/probe-loopback-fix`).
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
| a session that ends is dialled again only when the want less what was delivered is not empty, no keep-alive: an idle viewer holds no session (the trial cores' `sessions`, the window's `redialling`); the cores' new session asks only that (the window's once PR 1058 lands) | 2026-12-24, the pre-registered rule (a tie goes to the simpler), in review | [`evidence/idle-session-redial.md`](evidence/idle-session-redial.md) |
| the client pings every 15 s (`KEEP_ALIVE` in `transport.rs`), so a read past the 30 s idle timeout keeps its session on the server's defaults; after a network change an idle reader that owes nothing moves only at its next ping, so waits up to about 15 s (*derived* from [`../transport/evidence/migration-by-the-system.md`](../transport/evidence/migration-by-the-system.md) §3–§4 and §6, measured with a 1.5 s keep-alive, not run at 15 s); this replaces the row above's "no keep-alive", whose redial stays for a session that ends otherwise | 2026-12-25, the brief from a review's blocker, in review | [`../adr/transport-idle-sessions.md`](../adr/transport-idle-sessions.md) §The native client |

The owner's other open decisions (app shape, the cache's policy, intended use, distribution, the QUIC stack per
platform) stay where they are: [`README.md`](README.md) §7, [`quic.md`](quic.md) §5.

## Open

**1. Which client keeps the reader's frames coming across a network change** (Android and iOS; desktop apart).
Options, each at its best and none eliminated on a phone ([`evidence/migrating-client.md`](evidence/migrating-client.md)
§1–§2): **A** the page in an app shell over a QUIC part (keeps the whole client); **B** an app shell over the OS's own
stack (Android: the page's HTTP/3 `fetch` with a request held open, which Chromium then moves on every switch, and a
frame door on HTTP/3; iOS: a
Swift part on Network.framework raw QUIC with `.handover`, moving after the loss); **C** the native core under a shape of [`README.md`](README.md) §4
(keeps the core, not the page; every screen again, once in Slint, Compose Multiplatform, Flutter or React Native, each of which keeps our Rust and none the page, [`evidence/app-frameworks.md`](evidence/app-frameworks.md)); **D** the browser re-dialling on `change`, before the transport file, and
make-before-break, with a liveness check where `change` does not fire (*theory*). *Theory* (§3 there): on Wi-Fi lost the browser waited 1.6–2.7 s (*measured*, one S23), almost all the
phone's switch and the browser's noticing; A and C wait `S_b + D_os` + 0.24–0.51 s (*derived*), so they lead D only by
how much sooner a native part hears the OS and sends on mobile, a term no row has; B on Android with a request held
open moves on every switch (*theory*, Chromium's check read in source; whether another check stops a page's `fetch` is
not read) and waits the server's path validation as the others do. *Decides it*: the switch client's phone run (*NM* §5), the Android WebView probe (*AS*
§9.4), the split of the browser's wait (*NC* §6), the phone's cells with stock HTTP/3 for B on Android (*H3*, the fetch
arm on PR 586), then a head-to-head on one phone, A or C against B on Android (a request held open) against D, pre-registered in [`evidence/migrating-client.md`](evidence/migrating-client.md) §5 (Android; the held request and D's changes
built first). *Evidence so far*: no switch run for any candidate; for A, the product's viewer runs in WKWebView (iOS 18.6, 26.2 simulators) and an Android WebView (one emulator, 133 and 162) over the loopback relay, behaviour only, its costs named in [`evidence/viewer-in-app-shell.md`](evidence/viewer-in-app-shell.md); in a Tauri 2 app the same on iOS cell for cell, and on Android only with the page from `tauri-plugin-localhost` (Tauri's own protocol does not start the decoders; the plugin's server, tiny_http 0.12, leaves a connection unread at the page's start, 16 of 142 visits never loaded; a thread per connection in its place, 0 of 60, the plain shell 0 of 60; the page needs no change), app code about half the plain shells' ([`evidence/viewer-in-tauri.md`](evidence/viewer-in-tauri.md)); for B on Android, the fill's `GET` from an Android WebView (133, 162) moved at 20 of 20 emulated switches each ([`evidence/viewer-without-socket.md`](evidence/viewer-without-socket.md), the app holding `ACCESS_NETWORK_STATE`).

**2. In a QUIC part, move or re-dial.** Options: quinn's `rebind` to a socket bound to the new network (no probe), or a
new connection on it, or neither, with a client keep-alive under the idle timeout that lets the connection move by
itself ([`evidence/quic-part-levers.md`](evidence/quic-part-levers.md) §1.6: *measured* on an emulated switch with a stand-in client, not yet on the switch client's fill); with it, an idle reader that owes nothing moves at its next keep-alive, up to about 15 s after the change at the client's 15 s (*derived* from [`../transport/evidence/migration-by-the-system.md`](../transport/evidence/migration-by-the-system.md) §6, not run at 15 s); a shorter interval, or a packet sent as soon as the system reports a new network, is to be evaluated against finding the session dead at the next ask (§8 there, with the case where the first packets are lost). *Theory*: a move ties a
re-dial at best and costs up to one `R` for a frame over one datagram; it gains only a half-received frame's resend;
on Wi-Fi appearing a make-before-break re-dial is no worse (*NM* §4).
*Decides it*: *NM* §5.3's fill rule (median D1 − E-os above 0.15 s in 9 of 12 rounds: build the move). *Evidence so far*:
none run; the switch client is built (PR 585). The cases only a dial serves, with their rates (*derived*, a reading room's interruptions, 2024): a
pause past the idle timeout 2.1–5.2 an hour, 0–1.6 s an hour lost; a network blocking UDP, 3–5 %, served by no reconnect,
only a TCP route, which the native client lacks ([`evidence/reconnect-only-cases.md`](evidence/reconnect-only-cases.md)).

**3. Bind to mobile before the phone switches.** *Theory*: with mobile kept up, a socket bound to it skips most of `S`
(*NM* §1, §4). *Decides it*: *NM* I6 and its rule (D1 with mobile up at the switch below D1 without by more than 0.5 s).

**4. The local link, per WebView.** Options: the loopback WebSocket (the client unchanged), the app's scheme streamed
into a `fetch` body, a message channel (each a new file in the client). *Derived from source*: the loopback socket opens
in the Android WebView (no mixed content, Local Network Access off) and from an app-scheme page in WKWebView (*AS* §9.2).
*Measured once* (one S23, 2026-12-22, [`evidence/local-link-cost.md`](evidence/local-link-cost.md) §6): the scheme and the
message channels carry a 262 144 B frame in 1.3–13.8 ms against 53–65 ms on the wire, and the scheme does not hold back a
response's last bytes: none binds. *Decides it*: the probe's W1–W3 (unanswered: the probe listened on `::1`), and i3–i5
(iOS, no device).
*Evidence so far*: the viewer runs over the app's scheme (iOS 18.6, 26.2 simulators) and a message port (Android 133, 162; shared memory 162 only, posted to the window), every pass as over the socket, behaviour only ([`evidence/viewer-without-socket.md`](evidence/viewer-without-socket.md)).
Where the boundary sits, six ways (the wire, the page's own calls, a shipped engine, one Rust source, a helper app,
all native; *survey*, nothing run): the wire keeps the page unchanged and lets a native cache move behind it later;
decoders move only at the downloader's messages ([`evidence/native-parts.md`](evidence/native-parts.md)).

**5. The server for a moving client.** On the default dual-stack bind quinn resets the window and RTT on every move, a
port-only one included (*MM* §3, *NM* §2, derived). Options: bind an IPv4 address, or map the peer to its canonical form
before quinn sees it (*theory*, not read further). *Decides it*: *NM* I2 (the window's value across a port-only move on each bind).
*Corrected 2026-12-23:* decided 2026-12-21 for the second option, a build-time quinn-proto patch: an IPv4 client's
port-only move keeps the window and RTT on the dual-stack socket, measured on loopback and on a real `[::]` socket
2026-12-22 ([`port-only-change.md`](../transport/evidence/port-only-change.md); [`../transport/design.md`](../transport/design.md)
§Decided); an IPv6 client's port-only move still resets them.

**6. How much memory the client may hold** (the owner, 2026-12-24: it follows what the device has free). *Options*: the fixed
64 MiB of today (*theory*: wastes a free device, is killed on a full one), a fixed larger one (more frames kept, killed sooner),
or the rule. *Proposed*, the rule: count every part of our own use (the decoders' scratch, on AV1 their second copy, and the
frames waiting for credits outweigh the store on the largest series, *derived*), take half the room the system reports, halve on its warning, grow back one floor a minute after a minute's quiet,
shed decoders and credits before going under eight frames, and refuse to open rather than be killed (*theory*). *Decides it*:
a phone filled by other apps ([`evidence/memory-that-follows-the-device.md`](evidence/memory-that-follows-the-device.md) §5).
*Evidence so far*: the systems' signals, sourced; nothing run.

**7. A native part on a computer** (the owner, 2026-12-25: a computer seldom changes network; does QUIC of our own still pay?).
*Options*: the browser's QUIC (today), or a native receive path where Chrome reads one datagram a call.
*Theory from sources* ([`evidence/native-quic-on-wifi.md`](evidence/native-quic-on-wifi.md)): QUIC against TCP turns on
the server's controller, not the client; Chromium 158's 6 MiB window binds only past ~630 Mbit/s at 40 ms; a laptop's
address changes are rare and the page re-dials. One mechanism passes the bar on paper: Chromium reads one datagram a
call on Windows and macOS, so a native client gains only where Chrome's receive path is under the link
([`evidence/computer-receive-cost.md`](evidence/computer-receive-cost.md) §1); a published study's one Ubuntu 18.04
desktop put 2023's Chrome ×1.5–1.95 below native QUIC clients at 1 Gbit/s (*derived*; its 45.2 % is QUIC against
HTTP/2), which sizes neither today's Chrome nor that path. quinn-udp's URO on Windows is off by
default (an open issue) and must be turned on; a native part at its best sets its window to the BDP and takes the
server's `ACK_FREQUENCY` (at its defaults it ACKs five times as often as Chromium). *Decides it*: that page's rule, then the app's link. *Evidence so far* (12-25, loopback on
cloud runners): none on Windows or Linux (Chrome above 1 Gbit/s). On macOS the rule holds (12-26 rerun, the server at
its default: Chrome 0.79 Gbit/s, quinn 1.44–1.54×, 6–7 of 7 rounds; the server binds, so a floor); sized next by the app's link.
