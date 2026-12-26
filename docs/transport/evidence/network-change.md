# What does a network change cost: a reconnect against a migrated connection?

*2026-12-20. **Theory from sources and code, and a re-reading of the phone's rows of 2026-12-10; nothing was run.** It
extends [`connection-migration.md`](connection-migration.md) (whether a browser session migrates: it does not),
`claude/h3-outage:docs/transport/evidence/h3-fetch.md` §Outages and network changes (HTTP/3 `fetch()` in a cut and on
the phone), [`../../native/quic-compared.md`](../../native/quic-compared.md) §4.5 (which stacks can migrate) and §8.5
(the three time formulas), and repeats none of them. Labels: **measured** (a row timed it, the rows named), **derived**
(arithmetic on measured or sourced terms), **source** (a standard, a vendor document or pinned code, quoted verbatim,
fetched 2026-12-20), **theory** (follows from sources, not checked).*

**The answer in short (theory, scope below).** (1) Nothing in the client or the server needs the same connection to
survive: every piece of state a reader depends on is in the downloader's records or in the server's shared store, and a
re-dial rebuilds the rest (§1). (2) On the phone's Wi-Fi-to-mobile switch the reader waited 1.6–2.7 s
(**measured**), of which the re-dial's own round trips are about 0.1–0.3 s; the rest is the phone's switch `S` and the
client's noticing `D`, not split by any row (§5). A move waits for the phone's switch; whether it also waits for the
browser's noticing is what §6 item 1 decides. Chromium's WebTransport client notices only by a failed write or its
blackhole close, while Chromium's HTTP/3 pool and a native app are told by the OS and may move onto a network that is
up but not yet the default (§2, *source*), so §4's bands for those stacks are upper bounds. Migration's own gains are
three: a half-received frame is not sent again, a port-only rebinding keeps its congestion window, and a switch where
the old path is still alive can be made before it is broken.

*Corrected 2026-12-20 (the blind review's B1): (2) said the phone's switch and the client's noticing are paid by "a
migrated connection … as well". That holds for `S` by theory; for `D` it was an assumption, now labelled in §4.*

## 1. Does anything need the same connection? (read from the code, not timed)

| state | where it lives | across a re-dial |
| --- | --- | --- |
| frames delivered, decoding, queued, cached | the downloader's records (`client/transport/downloader.js`, `records`, `copies`, the cache) | kept: "nothing that arrived is re-fetched or re-decoded" ([`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §Re-dial and re-issue) |
| asks on the wire | records in state `wire`, priority `ask` (`owedAsks`) | asked again on the new session (`reaskOwed`, after `connect()` in `resume()`) |
| the fill's remainder | `wanted` | re-issued as one run, riding the dial's URL (`connect()` → `nextRun()`) |
| a level series' prefixes | `prefixes`, module scope, never cleared by `resume()` | kept; only the rest is asked again |
| a half-received frame | the dead session's stream | **lost**: `request_frame` names a frame, not an offset ([`../../WIRE.md`](../../WIRE.md) §FoD messages), so the whole frame is sent again |
| the dead session's callbacks | fenced by `epoch` | ignored |
| the server's per-session state: control stream, planner, pipeline | `Sessions::serve` (`server/src/transport/server.rs`) | rebuilt per session; the store is shared (`Series::One`, or `SeriesTree::find` keeping each opened store) |
| the dead session at the server | quinn's connection | held until its idle timeout: 30 s by default ([`../../adr/transport-idle-sessions.md`](../../adr/transport-idle-sessions.md)), about 75 KB of memory each (*measured* there); the phone's rows show each dead session sampled 28.7–29.0 s after its switch (§5, *measured*) |
| a login | none: `with_no_client_auth()` (`server.rs`, `websocket.rs`); the URL names a series and a digest only ([`../../WIRE.md`](../../WIRE.md) §Naming the series) | nothing to repeat today |
| the series' identity | `?digest=` in the session URL | **checked again at each dial**: a series re-ingested in between refuses the re-dial "series changed" (`series_tree.rs` `find`, `SeriesRefusal::Changed`; *corrected 2026-12-22:* under v1 bundles every digest is refused at once, so the check is v2's); a migrated session would go on serving the old store |
| the server's address and certificate | the viewer's transport file | **read again before every re-dial** (`followTransportFile`, `downloader.js`), so a re-dial follows a restarted server; a migrated connection cannot follow one |

**Verdict (1), source:** a reconnect loses only time and the bytes of a half-received frame; it gains the digest check
and the restart-following. The only feature that would need the connection to survive is one not built: a per-session
login, if one is added to the URL (§2).

## 2. Every difference between a reconnect and a migration

| | reconnect (a new connection, a new session) | migration (the same connection on a new path) | source |
| --- | --- | --- | --- |
| round trips before data | browser: 2.1–2.5 RTT with early SETTINGS (*measured*, [`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §The session open); native QUIC: 1 RTT, 0 with 0-RTT and an address token ([`../../native/quic-compared.md`](../../native/quic-compared.md) §8.1) | probe then switch: 1 RTT for PATH_CHALLENGE/RESPONSE; a rebind sends at once but "an endpoint MUST limit the amount of data it sends to the unvalidated address to three times the amount of data received from that address" | RFC 9000 §8, §9 |
| the product's extra round trips | the viewer fetches its transport file before every re-dial (`followTransportFile`), a request to the page's origin on the new network: *theory* `2R` to `3R`, not `R`: the origin's pooled connection is on the old network too (TCP does not move; an idle HTTP/3 one is closed, `migrate_idle_sessions = false`, §4), so the fetch opens a connection, 2 RTT over QUIC, 3 over TCP+TLS 1.3; it is bounded by `deadlines.dialMs` = 5 s (`downloader.js`), so a fetch hung on the dead path adds up to 5 s (*theory*); the lab page that measured the phone sets no transport file, so its rows do not include it | none | code |
| the congestion window | starts from the initial window | "MUST immediately reset the congestion controller and round-trip time estimator for the new path to initial values (see Appendices A.3 and B.3 of [QUIC-RECOVERY]) unless the only change in the peer's address is its port number" | RFC 9000 §9.4 |
| the RTT estimate | the initial RTT (333 ms in quinn, 100 ms in Chromium's QUICHE) until the first sample | reset too, except port-only | RFC 9000 §9.4; quic-compared §8.1 |
| a half-received frame | sent again whole (no offset in `request_frame`) | its stream continues: only the rest is sent | WIRE.md; RFC 9000 §9 |
| owed asks | asked again, one RTT after the session is ready | stay on the wire; the server's answers resume on the new path | `downloader.js` |
| the server's place for the old session | held to the idle timeout, 30 s (*source* above; *measured* 28.7–29.0 s on the phone) | none: one connection | quinn default; rows |
| several server processes | any process can take the new connection | the moved packets must reach the process that holds the connection: with per-core endpoints "12 of 16 rebinds killed it at four endpoints, 0 of 6 at one" (*measured*); nginx needs `quic_bpf` (h3-fetch.md) | [`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §Session survival |
| a new network without UDP | the WebTransport re-dials fail (a swallowed dial costs 4 004 ms, *measured*, ARCHITECTURE §The TCP fallback), the viewer does not switch to its WebSocket on its own (the transport is fixed at page load, `client/viewer/head.js` `CLIENTS`; *corrected 2026-12-22*, it said `viewer.js`); `fetch()` over HTTP/3 reached by `Alt-Svc` is retried by Chromium over HTTP/2 (h3-fetch.md, *source*) | impossible: QUIC needs UDP on the new path too | ARCHITECTURE; h3-fetch.md |
| a login per session | repeated at each dial, if one is added: a single-use or short-lived credential in the URL would refuse the re-dial (*theory*; ARCHITECTURE §Resumption and 0-RTT: "safe until the URL carries a credential") | presented once | ARCHITECTURE |
| the series' identity | re-checked (`?digest=`) | not re-checked | §1 |
| a restarted server | followed (transport file) | the connection dies with the server: a re-dial anyway | `downloader.js` |
| privacy | a new connection, unlinkable by the network beyond the client's addresses | "migration to a new address exposes a linkage between client addresses to the server and may expose this linkage also to the path if the connection ID cannot be changed" | RFC 9308 §17 |
| who may move | either: a new dial from any network | "Clients are responsible for initiating all migrations"; a server's `disable_active_migration` forbids it | RFC 9000 §9 |
| who notices, and which network a move may use | depends on the stack, not on reconnect or migrate. Chromium's WebTransport client has no OS hook: `dedicated_web_transport_http3_client.cc` has no `NetworkChange` reference (0 matches), so its `D` is the first failed write or the blackhole close (§4), and its dial takes the default network the OS gives (*theory*, not read). A native app reconnecting hears the OS (`D_os`, §4) and may bind its new socket as below | Chromium's HTTP/3 pool is told by the OS: `QuicSessionPool::OnNetworkDisconnected`, "// Broadcast network disconnected to all sessions." → `session->OnNetworkDisconnectedV2(...)`, which looks for "alternative network" (`FindAlternateNetwork`) and calls `MigrateNetworkImmediately`; on by default on Android (`kMigrateSessionsOnNetworkChangeV2`, `FEATURE_ENABLED_BY_DEFAULT` under `IS_ANDROID`). A native app may send on a network that is up but not yet the default: "All data traffic on the socket will be sent on this Network, irrespective of any process-wide network binding set by ConnectivityManager.bindProcessToNetwork." So a stack told by the OS need not wait the whole `S` nor `D_wt` (*theory*) | Chromium `159.0.8154.59`: `net/quic/quic_session_pool.cc` `1ea765b9c160`, `net/quic/quic_chromium_client_session.cc` `829f8af76ce4`, `net/base/features.cc` `5e6e0b2664c8`, `dedicated_web_transport_http3_client.cc` `13f494746974`; Android `Network.bindSocket` (fetched 2026-12-20) |
| stateful middleboxes | the new 4-tuple gets fresh NAT and firewall state | the same; "Some QUIC connections might not be robust to NAT rebinding because the routing infrastructure (in particular, load balancers) uses the address/port 4-tuple to direct traffic" | RFC 9308 §3.2 |
| does a browser do it | yes, the downloader does | **no**: Chromium's WebTransport client has no migration path ([`connection-migration.md`](connection-migration.md) §2), and on the phone every switch `died` (§5 there, *measured*) | |

RFC 9308 §9 states the cost side plainly (*source*): "Path validation takes at least one RTT, and congestion control
will also be reset after path migration. Therefore, migration usually has a performance impact."

## 3. The switches

Sorted by whether the client's own address changes and whether the old path still carries packets meanwhile.
*Measure*: the decision turns on a term no source fixes. *Derive*: the sources and §2 fix it. *Discard*: no transport
differs.

| switch | address changes? | old path alive meanwhile? | mark | why |
| --- | --- | --- | --- | --- |
| Wi-Fi lost (to mobile) | yes | no | **measure** (measured once, §5) | the commonest; the phone's switch and the client's detection dominate and are unsplit |
| mobile to Wi-Fi (Wi-Fi appears) | yes | yes, until the OS drops mobile | **measure** (measured once, §5) | make-before-break is possible here and nowhere else; whether a dial on `change` uses the new network is not read |
| Wi-Fi fading | maybe, if the OS moves the default | partly: losses before death | **measure** | detection decides it: at a reading pace the 3 s stall never fires (connection-migration.md §5, *A finding on the way*), so WebTransport waits for Chromium's own close (6.45 s after a loopback cut, *measured* there) |
| a carrier's address change, the device's address unchanged (a carrier NAT rebinding) | the public address only | no: the old mapping is gone | **derive** | passive migration: the server validates the new address and the client does nothing; WebTransport survives it today, port-only *measured* in the lab (relay rebinds, 44–49 ms waits, connection-migration.md §5 dry run); a new public IP resets the window (RFC 9000 §9.4); not on a phone |
| a carrier's address change, the device's own address renewed | yes | no | **derive** | as Wi-Fi lost without an interface change; detection is the first failed write or a blackhole, not an OS network event (*theory*) |
| access point to access point, same network | no | a gap, then the same path | **discard** | no address change: a loss burst any transport rides on its retransmission timer; with a new subnet it becomes Wi-Fi lost |
| cell to cell | no (the address is kept by the core network, *theory*, not sourced here) | a gap | **discard** | as above |
| IPv4 to IPv6 | yes, and the family | depends on the switch | **derive** | a client may not change the server's address (RFC 9000 §9, *source*), so a connection to an IPv4 server cannot move to an IPv6-only path unless the OS translates (464XLAT, *theory*); otherwise every transport reconnects |
| IPv6 to IPv4 | yes, and the family | depends on the switch | **derive** | the same rule: a connection to the server's IPv6 address cannot move to an IPv4-only path; every transport reconnects, to the server's IPv4 address if it has one (*theory*) |
| VPN on | yes: the tunnel becomes the default network | yes: the underlying network still carries the old path until the OS moves traffic (*theory*) | **derive** | as mobile to Wi-Fi, plus the risk of a tunnel without UDP (§2) |
| VPN off | yes: the underlying network becomes the default | no: the tunnel, and the path through it, is torn down | **derive** | as Wi-Fi lost, with `S` the OS's teardown of the tunnel |

Directions: Wi-Fi lost and its return are the measured pair; the fading case's reverse is the Wi-Fi-appears case; the
family and VPN switches have a row each way; a carrier's address change is one switch whichever address came before.

## 4. The predicted wait, per kept switch and reader's state

**Terms.** `S`: the phone's own switch, from the old path's end to a usable new default network. `D`: the client's
noticing, from that end to its first action; `D_wt` for Chromium's WebTransport client (a failed write, the blackhole
close, or the 3 s stall), `D_os` for a stack the OS tells (below). `P`: the reading pace (937 ms on the phone). `a`: how
long after the switch the waiting ask was made, `0 ≤ a < P`. `R`: the new path's round trip. `X(B)`: a transfer of `B`
bytes from the initial window (quic-compared §8.1). `F`: a frame's bytes; `f`: the part still to come. `T`: the
viewer's transport-file fetch, `2R` to `3R`, up to 5 s more if it hangs (§2). Wait is the reader's, from its ask (or the
switch) to the frame.

**An assumption, not a result (*theory*).** The bands below take `S` and `D` as measured for WebTransport (`S + D_wt`)
for every stack. `S` is the phone's, but a stack told by the OS acts at `D_os`, which may come before `D_wt`, and may
use a network that is up before it is the default (§2, `Network.bindSocket`), so it need not wait all of `S` either.
The HTTP/3 and native bands are therefore **upper bounds**; how far below them each lies is §6 items 1 and 5.

| transport | Wi-Fi lost, reading pace | half a large frame received | a download running | nothing asked |
| --- | --- | --- | --- | --- |
| WebTransport as it is | `S + D_wt − a + T + 2.1R + R + X(F)` | `… + X(F)`: the whole frame | `S + D_wt + T + 2.1R + X(rest + F_partial)`: the fill rides the dial; `D_wt` is Chromium's close or the 3 s stall, the earlier | nothing until the next ask, then as the first column with `a` = the ask's delay |
| WebTransport dialling at once on `change` | `S + min(D_change, D_wt) − a + T + 2.1R + R + X(F)`, `D_change` the `change` event's delay | `… + X(F)`: the whole frame | `S + min(D_change, D_wt) + T + 2.1R + X(rest + F_partial)` | the dial is done before the next ask: `R + X(F)` |
| HTTP/3 `fetch()` (Chromium on Android) | a GET in flight migrates (`S + D_os + R + X(f)`), else the connection is closed and the next GET opens one: `S + D_os − a + 2R + X(F)` | migrated: `X(f)`; closed: a ranged re-ask, `2R + X(f)` | migrates (a request in flight): `S + D_os + R + X(rest)`, if the server routes it (h3-fetch.md) | the idle connection is closed (`migrate_idle_sessions = false`): `2R + X(F)` at the next GET |
| native QUIC reconnecting | `S + D_os − a + R + R + X(F)`; `R` less with 0-RTT and a token | `X(F)` | `S + D_os + R + X(rest + F_partial)` with the fill in the first flight | `2R + X(F)` at the next ask, or 0 extra if dialled on the OS event |
| native QUIC migrating | at most `S + D_os − a + R + X(F)` (probe, then the ask on the validated path): an upper bound, as the client may send at once (below) | at most `R + X(f)` | at most `S + D_os + R + X(rest)` | the probe on the OS event; the next ask at most `R + X(F)` |

The native migrating row is an upper bound (*source*, RFC 9000 §9.2): "An endpoint can migrate a connection to a new
local address by sending packets containing non-probing frames from that address." and "An endpoint MAY defer path
validation until after a peer sends the next non-probing frame to its new address."; the server's answers are held to
three times what it received from the new address until it is validated (RFC 9000 §8, §2 above), so the first `R`
may overlap the ask.

`D_os` is the OS's callback: Android's "Called when a network disconnects or otherwise no longer satisfies this request
or callback." (`ConnectivityManager.NetworkCallback.onLost`, *source*), and for the alive-old-path case `onLosing`,
"Called when the network is about to be lost … This may be paired with a NetworkCallback.onAvailable call with the new
replacement network for graceful handover. This method is not guaranteed to be called before NetworkCallback.onLost is
called, for example in case a network is suddenly disconnected." A page has only `navigator.connection`'s `change`
(the WICG Network Information draft's use case: "Provide a way for scripts to be notified if the connection type
changes.") and `online`/`offline`; the downloader listens to them and today decides nothing on them
(ARCHITECTURE §Detection by the bytes).

**How WebTransport's `D` arises (source, theory where marked).** Chromium's client hands a write error straight to the
connection (`DedicatedWebTransportHttp3Client::OnWriteError` → `connection_->OnWriteError`,
`dedicated_web_transport_http3_client.cc` at `159.0.8154.59`, sha256 `13f494746974`), so a session dies at its first
send after the old network's route is gone (*theory*: an ask, an ACK); with no send and no route error it dies only to
Chromium's blackhole close (6.4 s at loopback, h3-fetch.md, *derived*) or the stall (3 s, a fill only).

**Bands, Wi-Fi lost at the phone's reading pace** (*derived* from the measured terms in §5: `S + D_wt` 1.5–2.8 s,
`R` 49–111 ms, `R + X(F)` 0.19–0.40 s, the first waiting frame's own time, so the band does not rest on any frame's
size; `T` from §2). The rows below WebTransport's take `S + D_os = S + D_wt` (the assumption above) and are upper
bounds:

| transport | wait |
| --- | --- |
| WebTransport as it is (the lab page) | 1.6–2.7 s (*measured*, §5) |
| WebTransport as it is (the viewer, `T` added) | 1.7–3.0 s (*derived*: + `2R` to `3R`), up to 5 s more if the transport-file fetch hangs (*theory*, §2) |
| WebTransport dialling at once | between `S` + 0.3 s and the line above; `S` alone not separable (§5) |
| HTTP/3 `fetch()` | at most 1.5–2.6 s when its GET is closed (*derived*: a handshake and the GET, 2R, against the lab page's 2.1R dial and R re-ask: 1.1R less); about `0.1–0.3` of switches migrate at this pace (h3-fetch.md, *theory*), saving one more `R` |
| native QUIC reconnecting | at least 0.05–0.17 s under the lab page (*derived*: 1.1–1.5 R less at R 49–111 ms); more if `D_os < D_wt` |
| native QUIC migrating | at least one `R` under native reconnecting (*derived*): 0.05–0.11 s; more if `D_os < D_wt` |

**Bands, mobile to Wi-Fi (the old path alive):** WebTransport as it is waited 0.25–0.65 s, once, about 6.5 s after Wi-Fi
was switched on (*measured*, §5). A make-before-break dial on `change` (the downloader's `recycle()` already dials a
replacement while the old session delivers, ARCHITECTURE §Recycling before the stall) predicts no wait beyond the
pre-switch median, 76–102 ms (*theory*: needs the new dial to take the new default network, not read in Chromium).
Native migration can do the same. For HTTP/3 `fetch()`, whether Chromium moves a pooled connection to Wi-Fi as soon
as it becomes the default (`OnNetworkMadeDefault`, h3-fetch.md) while mobile still works was not read; the switches it
does set are `migrate_sessions_early_v2 = false` (moves on a poor path, off) and `max_time_on_non_default_network`,
"The default maximum time QUIC session could be on non-default network before migrate back to default network", 128 s
(`net/quic/quic_context.h`, sha256 `a6efb8f6292c`, *source*).

**A half-received large frame** (*derived*): reconnecting costs `X(F) − X(f)` more than migrating. For a 1 MB frame at
`R` = 60 ms, half received, with `cubic-restart`'s 12 000 B initial window (the server of 2026-12-10; *corrected 2026-12-22*: the release's default `bbr` starts at 240 000 B, [`../../adr/stream-shape.md`](../../adr/stream-shape.md) §Adopted, and takes about 3 `R` and 2 `R`, still one round trip apart), the link's rate ignored, `X(F)` is about
7 `R` and `X(F/2)` about 6 `R` (doubling rounds, RFC 9002 §7.3.1): one round trip, 60 ms. Slow start makes the second
half cost almost as much as the whole; the window reset, not the resend, is the larger term, and both kinds of change
pay it (RFC 9000 §9.4).

**Every kept switch, per reader state** (WebTransport as it is, the lab page; *derived* from §5's measured terms
unless marked). Each other stack takes the same term change in its Wi-Fi-lost row above; their bands exist for Wi-Fi
lost only, as upper bounds. `L`: the old path's life after the switch when it is still alive. A "half a large frame"
band takes the frame at most 262 144 B, `usb_cine`'s decoded size (512² × 8 bits): five slow-start rounds from 12 000 B, at most three past the
measured first frame's 2.2–3.3 (§5). *Corrected 2026-12-22:* 12 000 B is `cubic-restart`'s; under the release's default `bbr`
(240 000 B) the frame takes about two rounds, so the "+ up to 3R" terms below are the old server's bound and about +1R at the
release; a run against the release names its `--congestion`.

| switch | formula | reading pace | nothing asked | half a large frame received | a download running |
| --- | --- | --- | --- | --- | --- |
| Wi-Fi lost | §4's first row | 1.6–2.7 s (*measured*) | the dial starts at the next ask's failed write (or Chromium's close): at least `2.1R + R + X(F)`, 0.29–0.63 s; at most the reading-pace band when the ask comes soon after the switch: 0.29–2.7 s | 1.6–3.0 s: the band plus up to `3R`, the received part sent again | no band: `D_wt` for a fill (the 3 s stall or the close) has no row (§6 item 4) |
| mobile to Wi-Fi | as Wi-Fi lost with `S` replaced by `L`, counted only for an ask still open when the old path ends; asks before then are answered on it | 0.25–0.65 s (*measured*; `L` 5.38–5.52 s) | at least `2.1R + R + X(F)` on Wi-Fi, 0.20–0.40 s; at most the reading-pace band: 0.20–0.65 s | 0.25–0.8 s: + up to `3R` at Wi-Fi's 33–48 ms | no band: no fill crossed a switch |
| Wi-Fi fading | as Wi-Fi lost with `D_wt` replaced by `D_fade`: losses before death and no route error, so the stall (a fill) or Chromium's close (6.45 s after a loopback cut, connection-migration.md §5) | no band: `D_fade` has no phone row | no band: as reading pace | no band: as reading pace | no band: as reading pace |
| a carrier NAT rebinding | no re-dial: the server validates the new address, `R` plus loss recovery; `X` from the reset window if the public IP changed (RFC 9000 §9.4) | port-only, lab relay: 44–49 ms (*measured*, connection-migration.md §5, not a phone); on a phone no band: no row | 0 (*theory*: nothing waits; the next ask rides the validated path) | no band: `X(f)` after a reset window has no row | no band: no row |
| a carrier renewing the device's address | as Wi-Fi lost with `S` → 0 (no interface change) and `D_wt` for every stack, the OS sending no network event (*theory*) | no band: `D` without an OS event has no row | no band | no band | no band |
| IPv4 to IPv6, IPv6 to IPv4 | as Wi-Fi lost: every transport reconnects unless 464XLAT keeps the family | no band: `S` and `D` for a family change have no source or row | no band | no band | no band |
| VPN on | as mobile to Wi-Fi with `L` the underlying path's life; + 4 004 ms per swallowed dial if the tunnel drops UDP (*measured*, ARCHITECTURE §The TCP fallback) | no band: `L` for a tunnel has no row | no band | no band | no band |
| VPN off | as Wi-Fi lost with `S` the OS's teardown of the tunnel | no band: that `S` has no row | no band | no band | no band |

## 5. The phone's waits of 2026-12-10, split

**Rows**: `claude/work-ledger:docs/phone-rows/raw/2026-12-10/sitting-cellular/e-migration/` (`handover.jsonl`: the
page's asks, arrivals, switch stamps and `resumedAt`, the phone's clock; `path.jsonl`: the server's path rows, its
clock; `clocks.txt`). **Fixtures**: one phone (an S23), Chrome 158, its carrier at one place, one internet host,
`usb_cine` (64 frames, lossy-sourced; the waiting frames 9–11 and 28 have sizes in no row and not in this tree, frame
37's 77 593 B is the one size quoted, h3-fetch.md; every frame is at most 262 144 B decoded), an ask every 937 ms, Wi-Fi off at 8 s and on at 20 s,
8 rounds, one arm (`built`). Nothing is claimed past these.

What the rows can show (*measured*; min–median–max over 8 rounds; each switch's ask and arrival on the phone's clock):

| | Wi-Fi lost (to mobile) | Wi-Fi back |
| --- | --- | --- |
| switch → the re-dialled session ready (`resumedAt`) | 1 765 – 1 901 – 2 900 ms | 6 346 – 6 552 – 6 636 ms |
| the first frame waiting across it: asked before, landed after `resumedAt` | landed 191–397 ms after; the later ones (frames 10, and 11 in round 7) 239–441 ms after | landed 131–303 ms after |
| the old session's last frame before `resumedAt` | 2 221–3 343 ms before | 970–1 179 ms before |
| the reader's longest wait | 1 625 – 1 697 – 2 668 ms | 251 – 459 – 647 ms |
| the new path's first RTT sample at the server | 49 – 62 – 111 ms | 33 – 37 – 48 ms |
| the old session's last server row after the switch | 28.7–29.0 s (host clock with the −721 ms offset) | — |
| the median wait before the first switch | 76–102 ms | |

The split (*derived* from those):

* **The dial**: not in the rows. The server's session start (`unix_ms − t_ms` of its first row) sits 0.70–0.75 s before
  `resumedAt` in every one of the 16 switches with the printed offset, and without one −0.030 to +0.017 s from it off
  Wi-Fi and +0.020 to +0.024 s after it back (recomputed by the blind review; this said 0.01–0.04 s after): the
  constancy says the −721 ms is mostly the clock check's own delay (`adb shell date` then `ssh … date`, run one after
  the other), so the rows cannot place a server event on the phone's clock to better than that. Theory gives 2.1–2.5 R:
  0.10–0.28 s on mobile, 0.07–0.12 s on Wi-Fi.
* **The first frame**: the re-ask plus the transfer, 191–397 ms on mobile, 3.2–4.3 R: one round trip for the ask and
  2.2–3.3 slow-start rounds from a 12 000 B window, which fits a frame of 37's size (three rounds hold 12 000 + 24 000
  + 48 000 B) (*derived*, consistent; the waiting frames' own sizes not read).
* **The phone's own switch and detection together** (`S + D`), Wi-Fi lost: 1.77–2.90 s less the dial, about 1.5–2.8 s
  (*split 2026-12-22*, §8: the OS's default moves within about 0.2 s, *measured*; that `D` is most of it is *derived*
  across two evenings and holds only if mobile carries packets at the OS's move, not in the rows).
  The rows cannot split them: they hold no OS network event, no `change` or `online` event, no `transport.closed` time,
  no failed dial (a dial that failed before reaching the server would add 1 s, `redialMs`, and leave no server row).
* **Wi-Fi back**: the mobile session kept delivering for 5.38–5.52 s after Wi-Fi was switched on (its last frame), then died; the ask
  made 120–343 ms before `resumedAt` was answered only by the new session, so death, detection and dial took at most
  1.2 s, and the reader's cost was 0.25–0.65 s. Why it died then (Android dropping mobile once Wi-Fi was the
  validated default, or Chromium's route failing) is not in the rows.

The rows cannot show `S` apart from `D`, the dial apart from either, whether a dial failed first, or anything for a
fill (no download was running at a switch: an ask was in flight at none of the 16 switches' instants).

## 6. The fewest measurements that would change a decision

Each on the same phone and cell unless said; each prediction is this file's, and the result named refutes it.

1. **Split `S`, `D` and the dial** (the decision: whether a dial on `change` is worth building, and whether any
   migration, or any stack the OS tells, could beat the reconnect by more than its round trips: §4's assumption). Add to the lab page's rows: `change`/`online`
   times, `transport.closed` and its reason, each dial's start and failure; beside `adb logcat`'s default-network
   change. *Predicted*: `transport.closed` within 0.1 s of the OS dropping Wi-Fi, the dial 2.1–2.5 R, one dial per
   switch, `S` ≥ 1.2 s. *Refuted* if `change` precedes `closed` by more than 0.3 s (then dialling at once pays), or if a
   failed dial precedes the good one.
2. **The viewer, not the lab page, on the same switch** (the decision: dial with the pair in hand first and read the
   transport file only on refusal). *Predicted*: the viewer waits `R` to `3R` longer than the lab page (§4). *Refuted*
   if the medians differ by less than one `R`.
3. **Mobile to Wi-Fi with a make-before-break dial on `change`** (the decision: build it). *Predicted*: the return's
   wait falls from 0.25–0.65 s to the pre-switch median. *Refuted* if the new session's first server row carries the
   mobile address, or the wait does not fall.
4. **A fill across Wi-Fi lost** (the decision: whether the half-frame resend matters at the product's frame sizes).
   *Predicted*: the fill's longest silence `S + D + 2.1R + X(F_partial)`, the partial frame's bytes received twice.
   *Refuted* if the silence exceeds 3 s plus the dial while `S + D` stays under 3 s (then the stall, not the close, is
   noticing).
5. **Only if a native client is considered**: native reconnect against native migrate on the same switch. *Predicted*:
   they differ by one `R` plus `X(F) − X(f)`. *Refuted* if migration saves more than 0.5 s, which would mean
   Chromium's `D` is the large term and the browser, not the transport, is the cost.

Not proposed: anything about which transport to use (out of scope here).

## 7. How measurements 1 to 4 run (pre-registered 2026-12-21, before any of them)

*Written by a session that builds and runs nothing, before any of the four runs; §6's predictions and refutations are
quoted, not changed. **Protocol only: nothing here is measured.** Corrected the same day, before any run, by the blind
review of the first version (its findings in the work ledger, `claude/work-ledger`): the transport file across the
radio, the switch's phase drawn, the type-changing `change`, a noise rule, a balanced order; the first version is this
section at `9bded668d`. Corrected again the same day, before any run, by the blind review of the correction: the anchors at
Wi-Fi back, the page run named with the rows that end a read, the dials `online` starts; the correction is this section at
`363ae8df5`. Model for rounds and voids: the repeat of 2026-12-10's handover cell on 2026-12-21
(`claude/work-ledger:docs/phone-rows/raw/2026-12-21/phone-network/a-migration/`; its harness faults are the voids below).
The options are PR 583's lab keys (`change=redial|recycle`, `follow=always|failure`, page query only); the phone's log is PR
583's `claude/network-change-split-tools:lab/devices/phone_net.py`; the driver and the page run are PR 590's `claude/phone-split-driver` (PR 583 beneath it): its driver `switches.py`, and its page and
`observe.js`, all three in `lab/session-survival/`, which add `pace=`, each frame's `askedAt` and the `fetch-done` and `fetch-failed` rows; every value below is one of the driver's parameters.*

*2026-12-26:* PR 921 removed the code of two of these arms: the page now dials at every change to a new network, so the
`change=redial` and `change=recycle` keys select nothing in the product (the recycle is gone, the redial is the only
behaviour); a rerun of this protocol reads both as the release's one behaviour.

**What the tools owe before the run.** PR 590's driver timed switches from the tab's opening, one list for every round; this
protocol times them from the page's ready (below) and shifts them per round. Paid 2026-12-22 on
`claude/switch-driver-from-ready` (from `claude/lab-tools`): `switches.py --seed 20261221 --pace 937` takes each switch at its
time from the page's own ready stamp (`__wtpacsReadyAt`, set in the tick of the first ask) plus the round's `o_r`, and writes
`time_base`, `offset_ms`, `ready_at` and each switch's `from_ready_s` in every row. In the dry run (headless Chromium, each
switch simulated, `--pace 200`) the page was ready 0.25–0.27 s before the driver found its tab, so timing from the driver's
first sight of ready put the switches that much late; from the stamp each switch's `at` minus the first ask was 1–4 ms
past its plan (*measured*, 6 tries, a desktop's clock, behaviour only). CLAUDE.md §Measurement wants an advocate per candidate from a session
that wrote none of them: `change=redial`, `change=recycle` and `follow=failure` are candidate designs, and before any round
each gets one, a session that wrote neither PR 583 nor PR 590, that reads the option's code and fixes its best form; the run
waits on them, and each fix is a page query or a change to that option alone.

**Fixtures.** The phone, Chrome, carrier, home Wi-Fi and lab host of §5's rows (the version of each recorded at the run);
the lab page at reading pace on `usb_cine` (64 frames, lossy-sourced: timing only, no bytes verdict), **served with its
transport file from the lab host's own HTTPS origin** (the driver's `--base`), so the page's transport-file fetch at a
re-dial crosses the phone's radio, as the viewer's does; served from the laptop through `adb reverse` it would cross USB,
which no switch touches, and measurement 2 would read the fixture (the first version's fault). If the lab host cannot serve
the page and its file at the run, measurement 2 does not run, said, and the reading cell runs its three-arm form (below).
For measurement 4 a fill of a DBT volume (`dbts_a1`) if the cell's server serves it, else `usb_cine` and 4's verdict
scoped to frames of at most 262 144 B (the product-size question then stays open). The server is the telemetry build on the
lab host's UDP 4434, alone on the host (its lock held, no runner job between the cell's first and last `heads`). Nothing is
claimed past these.

**The page's build** is one commit: `claude/lab-tools` (PR 601) at the commit its blind review passes, with the driver above
and the advocates' fixes of the three options (PR 602) merged, and nothing else. Its hash and `git status --porcelain` of the
tree the page is served from are written beside the rows before the first round; a tree with local changes does not run.

**`mobile_data_always_on` is 0** in both cells (decided 2026-12-22, before any run): written and read back before each cell
(the driver's `--mobile-data-always-on 0`, which stops on another read-back) and read again at each try's start, into the
row. The native arms flip it ([`native-migration.md`](../../native/evidence/native-migration.md) §5.3), so a sitting that runs them first
leaves it unknown; its default on the phone is not sourced. Why 0 (*theory*): with 1, mobile is up when Wi-Fi drops, so `S`
would time the OS's notice instead of mobile's attach, and at Wi-Fi back the mobile session need not die, so measurement 3's
`O` would have no wait to cut; §5's rows, the model for §6's predictions, show the mobile session dying 5.4–5.5 s after
Wi-Fi back, which 1 does not predict (*consistent with*, 2026-12-22, §8, *derived*: the OS removes the cellular network
1.70–2.08 s after Wi-Fi is the default again, not AOSP's 30 s linger; with mobile's attach under 0.2 s at 0, the first reason weighs little
on this phone).

**The viewer is not an arm** (decided 2026-12-21, by this correction): PR 590's driver reads the lab page's frames, not the
viewer's, and the viewer differs from the lab page by more than one query, so an arm of it would lose or win on things §4
does not place. Measurement 2's verdict is scoped to the transport-file fetch on the lab page; the viewer itself is
the subject of a driver that reads the viewer's own measures, not this cell's.

### Setup checks, each by an intervention, before the first round

Each is something theory makes firm; a check that fails stops the cell, or the measurement it names, and is reported.

| # | intervention | expected (theory) | if not |
| --- | --- | --- | --- |
| C1 | Wi-Fi off then on once, no page open, `phone_net.py` running | logcat shows `Switching to new default network for:` (read from AOSP, never seen on a phone) at each, and `ip monitor` the Wi-Fi address removed and added | without the logcat line `S` cannot be placed: measurement 1's `S` clause unscored; without `ip monitor`, the old path's end is the driver's switch stamp alone, said |
| C2 | the same, with the lab page open on the phone | a `change` row whose `type` differs from the row before (and `offline`/`online` if Chrome sends them) within 5 s after each OS line | no type-changing `change` on the phone: the `change=redial` and `change=recycle` arms cannot act; measurement 3 and 1's `change` clause stop, said |
| C3 | start the page server on the lab host's origin with the transport file passed from outside `client/`, hash `client/dev-transport.json` before and after | unchanged; the page loads from the host's origin and its dial reaches 4434 | a rewritten file voids the cell (the 2026-12-21 repeat's tries 1 and 2); a page that cannot load or dial from the host's origin: the three-arm form |
| C4 | list the phone's tabs before the first round and after each | only the driver's own tab, opened and closed by it | a tab taken by URL, or a leftover, voids that round (try 2) |
| C5 | one dial on Wi-Fi, then Wi-Fi off and one dial on mobile data | the server's path rows show two different `client_address` numbers | without it measurement 3's address clause cannot be scored: 3 stops |
| C6 | `phone_net.py`'s clock rows at the start and the end | phone minus host within 2 s, spread under 0.1 s | server-side times (R, the address) are quoted with the offset's uncertainty; past 2 s the cell is void |
| C7 | one warm-up round per cell on Wi-Fi, no switch, rows discarded | every frame arrives; the store is opened, so no arm meets a cold store | a failed warm-up stops the cell |
| C8 | for measurement 4: the warm-up fill's duration on Wi-Fi, `W` | `W` ≥ 2 s, so a frame is in flight at a switch at `0.4 W` | if `W` < 2 s the fixture is too small for 4: 4 does not run, said |
| C9 | the page open with `follow=always`, then mobile data and Wi-Fi off (USB still up) and one re-dial forced | the `fetch` row ends in `fetch-failed`: the transport file rides the radio | a `fetch` that ends in `fetch-done` rides USB: measurement 2 does not run, the three-arm form |

### The cells

Two cells, one after the other on one evening; each arm of a cell differs from the others by its page query alone.

| | the reading cell: measurements 1, 2, 3 | the fill cell: measurement 4 |
| --- | --- | --- |
| arms | `O` off (no option); `R` `change=redial`; `F` `follow=failure`; `A` `follow=always`; `C` `change=recycle` | `off`; `change=redial` |
| reader state | reading pace, one ask every `P` = 937 ms from the page's ready, `fill=64` (`usb_cine`); `a`, the switch's delay after the last ask, recorded per switch | a fill: every frame asked at once (the page's default), nothing paced |
| switches | Wi-Fi off at 8 s + `o_r`, on at 20 s + `o_r`, from the page's ready (its first ask); `o_r` below | Wi-Fi off at `0.4 W` after the fill's first ask, on after the fill is done or 20 s |
| rounds | 10, each running all five arms (50 tries), in the order below | 10 per arm, 20 in all, in ABBA order |
| settle | 30 s from a try's tab closed to the next try's opening | 30 s |
| records | the page's frames (`askedAt`, `at`), `events` (`change` with `navigator.connection`'s fields, `online`/`offline`, `dial`, `dial-ready`, `dial-failed`, `close`, `closed`, `fetch`, `fetch-done`, `fetch-failed`) and `clock`; `phone_net.py`'s logcat, `ip monitor` and clock rows; the server's path rows; the driver's switch stamps (the row's `switches`: `action`, `at`, `host_before_ms`, `host_after_ms`); `o_r` and `a`; the battery temperature at each try's start | the same, and each frame's bytes if the rows carry them |

**The switch's phase is drawn, not fixed.** With switches at a fixed time and asks every `P`, every round switches the same
`a` after an ask (8 000 mod 937 = 504 ms from ready), and `t_closed − t_change` in `off`, which measurement 1's refutation
thresholds at 0.3 s, is then about `P − a` by construction (*derived*, the review's B2). So round `r` shifts both switches by
`o_r`, drawn uniform in `[0, P)` before the run (Python's `random.Random(20261221).randrange(937)`, in order) and the same
for every arm of the round, so the arms are paired on it; `a = (504 + o_r) mod 937` at Wi-Fi lost:

| round | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `o_r` (ms) | 48 | 694 | 72 | 698 | 457 | 574 | 68 | 239 | 241 | 134 | 767 | 55 |

Rounds 11 and 12 serve only the three-arm form. **The time base is the page's ready, not the tab's opening** (§5's and
`handover.py`'s): ready is the first ask, so `o_r` sets `a`'s nominal value; from the tab's opening `a` drifts with the load. The scored `a` is
read from the rows, the driver's stamp (`t_cmd`, or `t_on` at Wi-Fi back) minus the last `askedAt` before it: the driver polls
ready, the command has its own latency and the page paces by a timer that drifts; offsets drawn uniform keep the draw
unbiased either way. §4's
bands are per switch and reader state and take `a` uniform, as §5's uncontrolled `a` was in effect; a comparison of these
waits with §5's numbers is labelled as across time bases.

**The order is a Williams design** (CLAUDE.md §Measurement: interleave): within a round each arm follows every other arm
twice over the ten rounds and holds each position twice, so no arm always follows the same one. The balance holds within rounds; the run is one sequence, and across its nine round
boundaries each arm follows itself once and O→R, R→F, F→A, A→C occur a third time (*derived*, script), immaterial in theory
since the settle outlasts the old session; the old session's server
half lives 28.7–29.0 s after its switch (§5) and the settle is longer, so no try's old session overlaps the next on the
server (*derived*).

| round | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| order | O R C F A | A F C R O | R F O A C | C A O F R | F A R C O | O C R A F | A C F O R | R O F C A | C O A R F | F R A O C |

**The three-arm form**, when measurement 2 cannot run (the Fixtures, C3, C9): arms `O`, `R`, `C`, 12 rounds with `o_1` to
`o_12`, rounds 1–6 in the order `O R C`, `C R O`, `R C O`, `O C R`, `C O R`, `R O C` (Williams for three) and 7–12 again.

Which arm reads which switch: measurement 1 reads Wi-Fi lost in `O` and `R`; 2 reads Wi-Fi lost in `A` against `O` (§6's
contrast: the lab page with and without the viewer's re-dial path, `followTransportFile`, the one term §4 places between
them) and `A` against `F` (the decision's contrast: read the file before every re-dial, or only on refusal); 3 reads Wi-Fi
back in `O` against `C`.

### What voids a try

A void try keeps its rows and is named; it is run again once, in the next round, just before its arm's own slot and with
the void round's `o_r`, so it stays interleaved and paired; a void in the last round is run after it and scored apart (beside
the median, not in it). Three voids in one arm stop the cell. The re-run is its own invocation, before round r+1's:
`switches.py ... --order <arm> --offsets <o_r>` (the cell's other flags unchanged, `--offsets` in place of `--seed`).

* not done in its budget (`fill × pace + 90 s`), or the page never ready (the 2026-12-21 repeat's tries);
* started on a network other than Wi-Fi, or Wi-Fi not back before the next try;
* a switch command that exited non-zero, or a switch the phone's log does not show (C1's line absent for that switch);
* a tab not the driver's own (C4); the transport file changed (C3); a runner job on the host during the try;
* `mobile_data_always_on` read at the try's start other than 0;
* for the change arms only: no type-changing `change` row within the switch's window, `t_end` (at Wi-Fi back `t_on`) to
  `t_default` + 5 s (the option could not act; reported, not a loss);
* the fill cell only: the fill done before the switch (no frame in flight).

### Derived per switch (from the rows, on the phone's own clock unless marked)

`t_end`, the old path's end, read twice: `t_ip`, `ip monitor`'s removal of the Wi-Fi address, and `t_cmd`, the driver's
switch stamp put on the phone's clock by C6's offset. `t_ip` is the phone's wall clock in the `Timestamp:` line that
`ip -timestamp monitor` prints before the removal (local time to the microsecond, read with the phone's time zone;
`phone_net.py`'s `ip` rows keep each line), not the row's `host_ms`, which adds adb's pipe; a removal with no `Timestamp:`
line before it takes `host_ms` put on the phone's clock by C6's offset, marked. `t_default`: logcat's switch line. `S = t_default − t_end`, on each
reading. `t_change`: the first `change` row after `t_end` whose `type` differs from the row before (Chrome's `change` also
fires on its rtt and downlink estimates, the WICG draft's "change in effective downlink or rtt estimates"); `t_change+`: the
first such row to a type other than `none`, the first at which a dial has a network; `t_closed`: the first `closed` after
`t_end`. Other `change` rows are counted per switch, and so are `online` rows (PR 583's `networkChanged()` runs on both,
`downloader.js:906-908` there, `:905-907` on PR 590; the release has none, its `change` and `online` only re-check the stall), each with the dials they start and the `dial-failed` rows those dials end in. The dial: the first `dial` after `t_end` to its `dial-ready`; in `C` at Wi-Fi back, the dial started at the
type-changing `change`, placed against `t_default`. `R`: the new session's first RTT sample at the server (host clock; a
duration needs no offset). The reader's longest wait: as `handover.py`'s summary takes it. `T`: a `fetch` row's end row's
(`fetch-done` or `fetch-failed`, the next with its `url`) `at` minus the `fetch` row's `at`. The fill's silence (the fill cell): the longest gap between frames' arrivals spanning the switch; `D = t_closed −
t_default` (or the stall's `close`), so `S + D = t_closed − t_end` (§4: `S` from the old path's end to the new default, `D`
from there to the client's first action).

**At Wi-Fi back** (measurement 3's switch) no old path ends, so `t_on` stands for `t_end` in every definition above. `t_on`:
the driver's Wi-Fi-on stamp, the row's `switches` entry whose `action` is `wifi-on`, its `host_before_ms` put on the phone's
clock by C6's offset; beside it `t_ip+`, the first `ip` row after it whose `line` adds an address on the Wi-Fi interface.
`t_default`: the first `logcat` row after `t_on` whose `line` holds `Switching to new default network for:`, at its
`phone_ms`. `t_change`: the first `change` row after `t_on` whose `link.type` differs from the row before (here also
`t_change+`). `t_closed`, the dial and the counts are read after `t_on`; the switch's window is `t_on` to `t_default` + 5 s.
`S = t_default − t_on` is reported, not scored (§6 scores `S` at Wi-Fi lost). `C`'s session for 3 is the first `dial` row
after `t_change`; a dial after `t_on` and before `t_default` fires early (the re-check below), so a session of `C` on the
mobile address dialled then is the implementation's loss, not the idea's.

### Verdict rules

Medians over an arm's non-void switches, with the min–max beside them; every prediction scored, misses included.
**The noise rule, for every threshold below**: a median's standard error is taken as `1.25 · sd / √n` (*derived*, the
normal approximation), a difference of two arms as the paired one, per round; when the threshold lies within two standard
errors of the median or difference it is compared with, the clause is written "not decided at this n", neither refuted
nor held. A count (failed dials, mobile addresses) needs no such rule: one is one.

1. *Predicted* (§6): "`transport.closed` within 0.1 s of the OS dropping Wi-Fi" — scored on `t_closed − t_ip` in `O`;
   "the dial 2.1–2.5 R" — the dial over `R`, per switch; "one dial per switch" — the count; "`S` ≥ 1.2 s" — held only if it
   holds on both readings of `t_end`, refuted only if it fails on both, else "not decided between `t_end`'s readings".
   *Refuted* (§6): "if `change` precedes `closed` by more than 0.3 s" — the median of `t_closed − t_change+` in `O` above 0.3
   s (`t_change+`, not `t_change`: §6's reason, "then dialling at once pays", needs a network to dial on), `t_closed −
   t_change` beside it; "or if a failed dial precedes the good one" — any `dial-failed` before the `dial-ready` of a switch
   in `O`, counted. `R`'s waits are reported against §4's band for dialling at once ("between `S` + 0.3 s and the line
   above"), with its dials on other `change` rows counted.
2. *Predicted*: "the viewer waits `R` to `3R` longer than the lab page". *Refuted*: "if the medians differ by less than one
   `R`" — `A`'s median wait at Wi-Fi lost minus `O`'s, against the cell's median mobile `R`, with the paired difference
   per round and `T` itself beside them. A difference above `3R` is a miss, reported. The decision's contrast, `A` minus
   `F`, is reported the same way.
3. *Predicted*: "the return's wait falls from 0.25–0.65 s to the pre-switch median". *Refuted*: "if the new session's
   first server row carries the mobile address" (its `client_address` equal to the mobile session's), read on the session
   `C` dialled at the type-changing `change` (`t_change` at Wi-Fi back, above), "or the wait does not fall" — `C`'s median wait at Wi-Fi back not below
   `O`'s. Below `O`'s but above the cell's own pre-switch band (min–max of the rounds' pre-switch medians) is a partial
   fall, reported as such.
4. *Predicted*: "the fill's longest silence `S + D + 2.1R + X(F_partial)`, the partial frame's bytes received twice".
   *Refuted*: "if the silence exceeds 3 s plus the dial while `S + D` stays under 3 s" — over the switches whose `S + D =
   t_closed − t_end` is under 3 s, the median silence against 3 s plus that switch's dial. The bytes clause is scored only
   if the rows carry a frame's bytes per session; otherwise it is said to be unscored.

A losing option is re-checked once for losing to its implementation before its loss is written: its rows read for an
option that did not fire (no `dial` after the type-changing `change`), fired late, or **fired early** — a dial before
`t_default`, or on a `change` that did not change the type, or on an `online` row — and a loss so caused is reported as the option's
implementation, not its idea.

### Where the host saturates

The lab host's path is capped at about 53 Mbit/s each way over UDP, outside the host
(`claude/host-ceiling:docs/transport/evidence/host-ceiling.md`, measured from runners, not from the phone); the reading cell's pace asks well under 1 Mbit/s, so
nothing there is near it. The fill cell's rate before the switch is recorded; if it passes 45 Mbit/s the host, not the radio,
sets every `X` term and nothing about rate is claimed. Everything is a wait (latency); no throughput is quoted.

## 8. The phone's side of a switch, and the viewer across one (measured 2026-12-22)

*Fixtures*: the S23 of §5, Android 16, Chrome 159.0.8154.112, home Wi-Fi, one carrier on LTE, one evening;
`mobile_data_always_on` 0; switches by `svc wifi` on the 8 s / 20 s schedule, 21 of them (one alone, with battery saver
on; 20 inside the viewer's opens). Rows: `claude/work-ledger:docs/phone-rows/raw/2026-12-22/phone-sitting-1/` (`phone-net-events.jsonl`: `ip monitor` and `ConnectivityService`
lines, the laptop's clock; `viewer-switch-0318beb2d.jsonl`: the viewer's own report, build `0318beb2d`). *Measured*, from
Wi-Fi's IPv4 address removed:

| event | s, 21 switches |
| --- | --- |
| the cellular address added | 0.03–0.17 |
| the OS's default moved to mobile (its last "Switching to new default network"; the line names no network, the target is read from order) | 0.08–0.23 |
| Wi-Fi back: the default moved to Wi-Fi, to the cellular network removed | 1.70–2.08 |
| Wi-Fi's address added, to the cellular network removed | 2.23–2.93 |

So `S`, the OS's part of Wi-Fi lost, is at most about 0.2 s of §5's 1.6–2.7 s, and the rest is the browser's noticing
and re-dial (*derived* across two evenings and Chrome 158 and 159, if mobile carries packets at the OS's move; that is not
in the rows). At Wi-Fi back the old path's life `L` is 1.70–2.08 s from the default's move; measured from `svc wifi enable` the
cellular network goes 7.6 s after it in the one switch alone (*measured*) and 5.7–6.1 s in the viewer's opens (*derived*,
through a 0.31 s lag measured once), not §5's 5.4–5.5 s; that §5's mobile session ended at this event is *derived*,
consistent with both evenings, shown by neither. AOSP reads the linger from a
property before its 30 s default (*source*, `ConnectivityService.java`, `main`, fetched 2026-12-23: "`mLingerDelayMs =
mSystemProperties.getInt(LINGER_DELAY_PROPERTY, DEFAULT_LINGER_DELAY_MS);`", the property `persist.netmon.linger`); that
this phone sets it near 2 s is *theory*, a `getprop` would show it. A make-before-break dial, 3.03 round trips of 33–48 ms
(*derived*: 0.10–0.15 s), fits in `L` 11–21 times if the client acts on the default's move; when Chrome's `change` fires
against it is not in the rows.

**The viewer across it** (10 opens a preset, `dbts_b1` as delivered, 50 frames in groups of 8, a step every 937 ms):
*nearby*, no step from Wi-Fi off to the walk's end over 21 ms in 10 of 10; but in 9 of 10 the fill's own rate would have
brought the whole 23.2 MB before Wi-Fi off (*derived*), so this shows a short series ridden out, not a window that
outlasts a switch. *On demand*, the first ask after the loss came 6 s after it (frame 16, the next group): unpainted in
10 of 10, its group 1.36–1.79 s from its ask against 0.19–0.28 s for a group asked on the established mobile session; and
again at frame 32, 3 s after the cellular network went, 0.51–0.92 s or unpainted, 10 of 10. An ask in flight at the
loss was not met, so its cost is not measured.

## Fixtures and limits

Sources: RFC 9000, RFC 9002, RFC 9308 (rfc-editor.org text, fetched 2026-12-20); Chromium tag `159.0.8154.59`
(`net/quic/quic_context.h` `a6efb8f6292c`, `net/base/features.cc` `5e6e0b2664c8`,
`net/quic/dedicated_web_transport_http3_client.cc` `13f494746974`, sha256 prefixes, the same files
`connection-migration.md` read; `net/quic/quic_session_pool.cc` `1ea765b9c160` and
`net/quic/quic_chromium_client_session.cc` `829f8af76ce4`, added by the fix of 2026-12-20); Android's
`ConnectivityManager.NetworkCallback` and `Network.bindSocket` references and the WICG Network Information draft
(fetched 2026-12-20). The code read is this branch's, `claude/migration-official` at `265ba3a7b`; re-read at `claude/release-v0` `aa8e4958e` with PR 592 on
2026-12-22, each difference corrected in place and dated (the list of claims in the work ledger, `claude/work-ledger`). The
phone's rows are one phone, one Chrome, one carrier at one place, one host, reading pace only; RTTs are the server's first
samples. Nothing was run; every band past §5's table is derived or theory. Safari and Firefox are not covered.

## For the owner, in plain words

When the phone drops Wi-Fi, our viewer loses its connection and makes a new one; on your phone that left a frame
waiting 1.6 to 2.7 seconds. The question was whether "moving" the old connection to the new network instead would
save much. Reading the code, nothing in the viewer or the server needs the old connection to survive: the viewer keeps
everything it has received and asks only for what is missing, so a new connection loses time, not work, apart from a
frame that was half downloaded, which is sent again whole. And the reconnect itself is cheap: making a new
connection costs about two round trips, a fifth to a quarter of a second on your mobile data, while most of the 1.6 to
2.7 seconds is the phone itself switching networks and the browser noticing. A moved connection would still wait for
the phone; whether it would also wait for the noticing is open. Chrome's WebTransport learns of the change only when a
send fails, while Chrome's own HTTP/3 connections and a native app are told by the phone at once and can sometimes use
mobile data before it becomes the default, so for them the saving could be larger; the first measurement in §6 says.
Two cheaper things look worth checking: our viewer fetches a small settings file before every reconnect, which the
measured test page did not, adding two or three round trips (and up to 5 seconds if that fetch hangs); and when Wi-Fi
comes back while mobile data still works, the viewer could connect over Wi-Fi before letting go of mobile, which would remove the half-second wait we
saw then. The first measurement listed in §6 tells apart the phone's switch, the browser's noticing and the reconnect,
which is what decides whether any of this is worth building.

How the next phone evening runs is now fixed in advance (§7), so the result cannot be bent to fit afterwards: two
sittings of tries, the first switching Wi-Fi off and back on in each of fifty tries (ten rounds of the five settings, in
an order where none always follows the same one) while the test page reads at the viewer's pace, the second while a whole
series downloads. Before any of it, a few one-off checks confirm the phone and the tools behave as the theory assumes; if
one fails, the part that depends on it is dropped and the reason written, rather than measured badly. Each of the four
questions has a stated rule for what would prove §6 wrong, and a rule for when ten tries are too few to say. A review
caught three ways the first plan could have answered wrongly, now fixed: the settings file is fetched over the phone's
radio rather than the USB cable; the moment Wi-Fi drops is varied round to round rather than fixed against the reader's
asks; and only the browser's "network type changed" signal counts, since it also fires when a speed estimate moves.
