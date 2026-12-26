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
| core (`client/native`) | the dial and the streams on `wt-pacs/1`, the plain reconnect across a network change (the seven parts both orders share, [`evidence/shared-switch-parts.md`](evidence/shared-switch-parts.md)), the frame check, native decode, the native cache, the painter | built, measured on lavapipe in containers, paused ([`README.md`](README.md) §Status) |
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
* No browser moves a WebTransport session; the page's session is re-dialled on every platform (*CM* §6.4, source code).
* A move keeps the server's address: across an address family every client reconnects (RFC 9000 §9).
* A loopback relay listens on the address the page dials, by number: Android's `InetAddress.getLoopbackAddress()` is `::1`,
  which `ws://127.0.0.1` never reaches (libcore source; the probe on a phone, 2026-12-23: [`../../lab/devices/app-shell-probe/README.md`](../../lab/devices/app-shell-probe/README.md) §Emulator, branch `claude/probe-loopback-fix`).
* In an app shell on iOS the page is served on the app's own scheme: from an `https` page WKWebView blocks the loopback
  socket (*AS* §9.2, derived at WebKit `WebKit-7625.2.8.18.3`).

*NC*, *CM*, *MM*, *NM*, *AS*: the evidence files [`evidence/migrating-client.md`](evidence/migrating-client.md) names at
their reviewed commits, none merged yet.

## First version

Decided by the owner 2026-12-23; the events, waits, rules and trial in
[`evidence/first-version.md`](evidence/first-version.md) (*theory*); the trial run in emulation, one runner, 2026-12-23:
[`evidence/first-version-trial.md`](evidence/first-version-trial.md).

* On the system's word that the connection's network is going or gone, dial a new connection on a socket bound to the
  new network; every ask not yet answered is asked again there. It does not move its connection.
* Where the old path still works (Wi-Fi back, fading Wi-Fi, a silence), dial beside it: the old finishes what it owes and
  closes after; the first whole checked copy of a frame wins. *Measured* (emulated): 0.44–0.62 s faster than a plain
  reconnect on a jump with Wi-Fi back, and no late frame where the new path is dead 0.5 s, 12 of 12 rounds.
* A silence while an ask is owed stands in for the system's word (a server crash, a rebinding gone wrong); a carrier's
  NAT rebinding is left to quinn's passive move.
* *Nearby* covers the rest. A frame owed when Wi-Fi is lost is late only while its wait `W` and its own transfer `T_w`
  exceed `k · P`, so *nearby* holds at least `⌈(W + T_w) / P⌉` ahead: **2** at a 0.94 s pace (*measured*, emulated: one
  ahead late by up to 27 ms when Wi-Fi went in the owed frame's last 27 ms, two never, 72 runs,
  [`evidence/nearby-depth.md`](evidence/nearby-depth.md)). Its memory window, 56–383 frames on the fixtures, is above
  that once filled: the floor binds only while it fills.
* What the move would add: predicted `ΔX`, 0.03–0.12 s (*derived*); *measured* (emulated) on a jump at Wi-Fi lost,
  0.13–0.14 s with the server's BBR fix, over 100 ms in 12 of 12 rounds (0.06–0.37 s before it, when every new
  connection's first frame lost 0.04–0.33 s to ProbeRtt; [`evidence/first-version-trial.md`](evidence/first-version-trial.md)
  §6): the move or an ask by offset is put to the owner (§Open 2).

## Decided

| choice | when, whose | evidence |
| --- | --- | --- |
| a native client speaks raw QUIC with its own ALPN, `wt-pacs/1`, beside WebTransport for the browser | 2026-10-26, the owner | [`quic.md`](quic.md) §5 item 2, [`README.md`](README.md) §8 |
| the native path is paused; the web's mobile options are explored first | 2026-11-15, the owner | [`../lines/native.md`](../lines/native.md) |
| the server offers `wt-pacs/1` only under `--raw-quic` | 2026-12-05, the release | [`../WIRE.md`](../WIRE.md) §The raw QUIC mapping |
| the first native version reconnects (make-before-break where the old path lives, every owed frame asked on the new connection once ready, since a listed address may be dead: 2026-12-25) and does not move; *nearby* covers the rest | 2026-12-23, the owner | [`evidence/first-version.md`](evidence/first-version.md), [`evidence/nearby-depth.md`](evidence/nearby-depth.md) (its floor, 2 ahead), [`evidence/reconnect-after-a-loss.md`](evidence/reconnect-after-a-loss.md) |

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
built first). *Evidence so far*: no switch run for any candidate; for A, the product's viewer runs in WKWebView (iOS 18.6, 26.2 simulators) and an Android WebView (one emulator, 133 and 162) over the loopback relay, behaviour only, its costs named in [`evidence/viewer-in-app-shell.md`](evidence/viewer-in-app-shell.md); for B on Android, the fill's `GET` from an Android WebView (133, 162) moved at 20 of 20 emulated switches each ([`evidence/viewer-without-socket.md`](evidence/viewer-without-socket.md), the app holding `ACCESS_NETWORK_STATE`).

**2. In a QUIC part, move or re-dial.** *For the first version, re-dial* (§First version); what stays open is whether
the move comes back, decided by [`evidence/first-version.md`](evidence/first-version.md) §5's trial. Options: quinn's `rebind` to a socket bound to the new network (no probe), or a
new connection on it, or neither, with a client keep-alive under the idle timeout that lets the connection move by
itself ([`evidence/quic-part-levers.md`](evidence/quic-part-levers.md) §1.6, *theory*). *Theory*: a move ties a
re-dial at best and costs up to one `R` for a frame over one datagram; it gains only a half-received frame's resend;
on Wi-Fi appearing a make-before-break re-dial is no worse (*NM* §4).
*Decides it*: *NM* §5.3's fill rule (median D1 − E-os above 0.15 s in 9 of 12 rounds: build the move); for the first
version, [`evidence/first-version.md`](evidence/first-version.md) §5. *Evidence so far* (emulated, one runner, `R` 80 ms,
20 Mbit/s): the move ahead of make-before-break on a jump at Wi-Fi lost by 0.13–0.14 s with the server's BBR fix, inside
§4's `ΔX` band and over 100 ms in 12 of 12 rounds (0.10–0.37 s without it, §6); on a jump with Wi-Fi back, make-before-break 0.08 s ahead of the move ([`evidence/first-version-trial.md`](evidence/first-version-trial.md)).
On the Android emulator, five kinds, 15 rounds (2026-12-26): within 0.1 s or undecided near zero but in a fill, the move
0.20 s ahead at Wi-Fi's return, with one address at the server (0.11–0.16 s with a new address in namespaces, not decided at 8 pairs); 0.42 s behind after both down 5 s on that rig only, quinn's RTT estimate kept across the outage, a tie with a new address ([`evidence/reconnect-after-a-loss.md`](evidence/reconnect-after-a-loss.md) §9, [`evidence/move-after-an-outage.md`](evidence/move-after-an-outage.md)).
So the owner's choice of the move or an ask by offset; *nearby*'s depth is settled (§First version).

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
