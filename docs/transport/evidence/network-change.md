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
re-dial rebuilds the rest (§1). (2) What a migration would save the reader is small beside what both pay: on the
phone's Wi-Fi-to-mobile switch the reader waited 1.6–2.7 s (**measured**), of which the re-dial's own round trips are
about 0.1–0.3 s and the rest is the phone's switch and the client's noticing it, which a migrated connection pays as
well (§4). Migration's real gains are three: a half-received frame is not sent again, a port-only rebinding keeps its
congestion window, and a switch where the old path is still alive can be made before it is broken. The two terms that
decide the rest are not in any row yet (§5).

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
| the dead session at the server | quinn's connection | held until its idle timeout: 30 s by default ([`../../adr/transport-idle-sessions.md`](../../adr/transport-idle-sessions.md)), about 75 KB of memory each (*measured* there); the phone's rows show each dead session sampled 28.6–29.0 s after its switch (§4, *measured*) |
| a login | none: `with_no_client_auth()` (`server.rs`, `websocket.rs`); the URL names a series and a digest only ([`../../WIRE.md`](../../WIRE.md) §Naming the series) | nothing to repeat today |
| the series' identity | `?digest=` in the session URL | **checked again at each dial**: a series re-ingested in between refuses the re-dial "series changed" (`series_tree.rs` `find`, `SeriesRefusal::Changed`); a migrated session would go on serving the old store |
| the server's address and certificate | the viewer's transport file | **read again before every re-dial** (`followTransportFile`, `downloader.js`), so a re-dial follows a restarted server; a migrated connection cannot follow one |

**Verdict (1), source:** a reconnect loses only time and the bytes of a half-received frame; it gains the digest check
and the restart-following. The only feature that would need the connection to survive is one not built: a per-session
login, if one is added to the URL (§2).

## 2. Every difference between a reconnect and a migration

| | reconnect (a new connection, a new session) | migration (the same connection on a new path) | source |
| --- | --- | --- | --- |
| round trips before data | browser: 2.1–2.5 RTT with early SETTINGS (*measured*, [`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §The session open); native QUIC: 1 RTT, 0 with 0-RTT and an address token ([`../../native/quic-compared.md`](../../native/quic-compared.md) §8.1) | probe then switch: 1 RTT for PATH_CHALLENGE/RESPONSE; a rebind sends at once but "an endpoint MUST limit the amount of data it sends to the unvalidated address to three times the amount of data received from that address" | RFC 9000 §8, §9 |
| the product's extra round trips | the viewer fetches its transport file before every re-dial (`followTransportFile`), a request to the page's origin on the new network: *theory* 1 RTT on a warm HTTP/3 or HTTP/2 connection, 3 on a new TCP+TLS 1.3 one; the lab page that measured the phone sets no transport file, so its rows do not include it | none | code |
| the congestion window | starts from the initial window | "MUST immediately reset the congestion controller and round-trip time estimator for the new path to initial values (see Appendices A.3 and B.3 of [QUIC-RECOVERY]) unless the only change in the peer's address is its port number" | RFC 9000 §9.4 |
| the RTT estimate | the initial RTT (333 ms in quinn, 100 ms in Chromium's QUICHE) until the first sample | reset too, except port-only | RFC 9000 §9.4; quic-compared §8.1 |
| a half-received frame | sent again whole (no offset in `request_frame`) | its stream continues: only the rest is sent | WIRE.md; RFC 9000 §9 |
| owed asks | asked again, one RTT after the session is ready | stay on the wire; the server's answers resume on the new path | `downloader.js` |
| the server's place for the old session | held to the idle timeout, 30 s (*source* above; *measured* 28.6–29.0 s on the phone) | none: one connection | quinn default; rows |
| several server processes | any process can take the new connection | the moved packets must reach the process that holds the connection: with per-core endpoints "12 of 16 rebinds killed it at four endpoints, 0 of 6 at one" (*measured*); nginx needs `quic_bpf` (h3-fetch.md) | [`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §Session survival |
| a new network without UDP | the WebTransport re-dials fail (a swallowed dial costs 4 004 ms, *measured*, ARCHITECTURE §The TCP fallback), the viewer does not switch to its WebSocket on its own (the transport is fixed at page load, `viewer.js`); `fetch()` over HTTP/3 reached by `Alt-Svc` is retried by Chromium over HTTP/2 (h3-fetch.md, *source*) | impossible: QUIC needs UDP on the new path too | ARCHITECTURE; h3-fetch.md |
| a login per session | repeated at each dial, if one is added: a single-use or short-lived credential in the URL would refuse the re-dial (*theory*; ARCHITECTURE §Resumption and 0-RTT: "safe until the URL carries a credential") | presented once | ARCHITECTURE |
| the series' identity | re-checked (`?digest=`) | not re-checked | §1 |
| a restarted server | followed (transport file) | the connection dies with the server: a re-dial anyway | `downloader.js` |
| privacy | a new connection, unlinkable by the network beyond the client's addresses | "migration to a new address exposes a linkage between client addresses to the server and may expose this linkage also to the path if the connection ID cannot be changed" | RFC 9308 §17 |
| who may move | either: a new dial from any network | "Clients are responsible for initiating all migrations"; a server's `disable_active_migration` forbids it | RFC 9000 §9 |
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
| VPN on or off | yes: a new default network | yes, the underlying network | **derive** | as mobile to Wi-Fi, plus the risk of a path without UDP (§2) |

Both directions: Wi-Fi lost and its return are the measured pair; the fading case's reverse is the Wi-Fi-appears case.

## 4. The predicted wait, per kept switch and reader's state

**Terms.** `S`: the phone's own switch, from the old path's end to a usable new default network. `D`: the client's
noticing, from that end to its first action. `P`: the reading pace (937 ms on the phone). `a`: how long after the
switch the waiting ask was made, `0 ≤ a < P`. `R`: the new path's round trip. `X(B)`: a transfer of `B` bytes from the
initial window (quic-compared §8.1). `F`: a frame's bytes; `f`: the part still to come. `T`: the viewer's transport-file
fetch, `R` to `3R` (§2). Wait is the reader's, from its ask (or the switch) to the frame.

| transport | Wi-Fi lost, reading pace | half a large frame received | a download running | nothing asked |
| --- | --- | --- | --- | --- |
| WebTransport as it is | `S + D − a + T + 2.1R + R + X(F)` | `… + X(F)`: the whole frame | `S + D + T + 2.1R + X(rest + F_partial)`: the fill rides the dial; `D` is Chromium's close or the 3 s stall, the earlier | nothing until the next ask, then as the first column with `a` = the ask's delay |
| WebTransport dialling at once on `change` | `S + min(D_change, D) − a + T + 2.1R + R + X(F)`, `D_change` the `change` event's delay | `… + X(F)`: the whole frame | `S + min(D_change, D) + T + 2.1R + X(rest + F_partial)` | the dial is done before the next ask: `R + X(F)` |
| HTTP/3 `fetch()` (Chromium on Android) | a GET in flight migrates (`S + D + R + X(f)`), else the connection is closed and the next GET opens one: `S + D − a + 2R + X(F)` | migrated: `X(f)`; closed: a ranged re-ask, `2R + X(f)` | migrates (a request in flight): `S + D + R + X(rest)`, if the server routes it (h3-fetch.md) | the idle connection is closed (`migrate_idle_sessions = false`): `2R + X(F)` at the next GET |
| native QUIC reconnecting | `S + D_os − a + R + R + X(F)`; `R` less with 0-RTT and a token | `X(F)` | `S + D_os + R + X(rest + F_partial)` with the fill in the first flight | `2R + X(F)` at the next ask, or 0 extra if dialled on the OS event |
| native QUIC migrating | `S + D_os − a + R + X(F)` (probe, then the ask on the validated path) | `R + X(f)` | `S + D_os + R + X(rest)` | the probe on the OS event; the next ask `R + X(F)` |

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

**Bands, Wi-Fi lost at the phone's reading pace** (*derived* from the measured terms in §5: `S + D` 1.5–2.8 s,
`R` 49–111 ms, `R + X(F)` 0.20–0.40 s; `T` from §2):

| transport | wait |
| --- | --- |
| WebTransport as it is (the lab page) | 1.6–2.7 s (*measured*, §5) |
| WebTransport as it is (the viewer, `T` added) | 1.7–3.0 s (*derived*: + `R` to `3R`) |
| WebTransport dialling at once | between `S` + 0.3 s and the line above; `S` alone not separable (§5) |
| HTTP/3 `fetch()` | 1.5–2.6 s when its GET is closed (*derived*: a handshake and the GET, 2R, against the lab page's 2.1R dial and R re-ask: 1.1R less); about `0.1–0.3` of switches migrate at this pace (h3-fetch.md, *theory*), saving one more `R` |
| native QUIC reconnecting | 0.05–0.17 s under the lab page (*derived*: 1.1–1.5 R less at R 49–111 ms); `D_os` against Chromium's `D` unknown |
| native QUIC migrating | one `R` under native reconnecting (*derived*): 0.05–0.11 s |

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
`R` = 60 ms, half received, with quinn's 12 000 B initial window, the link's rate ignored, `X(F)` is about
7 `R` and `X(F/2)` about 6 `R` (doubling rounds, RFC 9002 §7.3.1): one round trip, 60 ms. Slow start makes the second
half cost almost as much as the whole; the window reset, not the resend, is the larger term, and both kinds of change
pay it (RFC 9000 §9.4).

## 5. The phone's waits of 2026-12-10, split

**Rows**: `claude/work-ledger:docs/phone-rows/raw/2026-12-10/sitting-cellular/e-migration/` (`handover.jsonl`: the
page's asks, arrivals, switch stamps and `resumedAt`, the phone's clock; `path.jsonl`: the server's path rows, its
clock; `clocks.txt`). **Fixtures**: one phone (an S23), Chrome 158, its carrier at one place, one internet host,
`usb_cine` (64 frames, lossy-sourced; frame 37 is 77 593 B), an ask every 937 ms, Wi-Fi off at 8 s and on at 20 s,
8 rounds, one arm (`built`). Nothing is claimed past these.

What the rows can show (*measured*; min–median–max over 8 rounds; each switch's ask and arrival on the phone's clock):

| | Wi-Fi lost (to mobile) | Wi-Fi back |
| --- | --- | --- |
| switch → the re-dialled session ready (`resumedAt`) | 1 765 – 1 901 – 2 900 ms | 6 346 – 6 552 – 6 636 ms |
| the frame waiting across it: asked before, landed after `resumedAt` | landed 191–397 ms after | landed 131–303 ms after |
| the old session's last frame before `resumedAt` | 2 221–3 343 ms before | 970–1 179 ms before |
| the reader's longest wait | 1 625 – 1 697 – 2 668 ms | 251 – 459 – 647 ms |
| the new path's first RTT sample at the server | 49 – 62 – 111 ms | 33 – 37 – 48 ms |
| the old session's last server row after the switch | 28.7–29.0 s (host clock with the −721 ms offset) | — |
| the median wait before the first switch | 76–102 ms | |

The split (*derived* from those):

* **The dial**: not in the rows. The server's session start (`unix_ms − t_ms` of its first row) sits 0.70–0.75 s before
  `resumedAt` in every one of the 16 switches with the printed offset, and 0.01–0.04 s after it without one: the
  constancy says the −721 ms is mostly the clock check's own delay (`adb shell date` then `ssh … date`, run one after
  the other), so the rows cannot place a server event on the phone's clock to better than that. Theory gives 2.1–2.5 R:
  0.10–0.28 s on mobile, 0.07–0.12 s on Wi-Fi.
* **The first frame**: the re-ask plus the transfer, 191–397 ms on mobile, 3.2–4.3 R: one round trip for the ask and
  three slow-start rounds for 78 KB from a 12 000 B window (*derived*, consistent).
* **The phone's own switch and detection together** (`S + D`), Wi-Fi lost: 1.77–2.90 s less the dial, about 1.5–2.8 s.
  The rows cannot split them: they hold no OS network event, no `change` or `online` event, no `transport.closed` time,
  no failed dial (a dial that failed before reaching the server would add 1 s, `redialMs`, and leave no server row).
* **Wi-Fi back**: the mobile session kept delivering for 5.2–5.6 s after Wi-Fi was switched on, then died; the ask
  made 120–343 ms before `resumedAt` was answered only by the new session, so death, detection and dial took at most
  1.2 s, and the reader's cost was 0.25–0.65 s. Why it died then (Android dropping mobile once Wi-Fi was the
  validated default, or Chromium's route failing) is not in the rows.

The rows cannot show `S` apart from `D`, the dial apart from either, whether a dial failed first, or anything for a
fill (no download was running at a switch: an ask was in flight at none of the 16 switches' instants).

## 6. The fewest measurements that would change a decision

Each on the same phone and cell unless said; each prediction is this file's, and the result named refutes it.

1. **Split `S`, `D` and the dial** (the decision: whether a dial on `change` is worth building, and whether any
   migration could beat the reconnect by more than its round trips). Add to the lab page's rows: `change`/`online`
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

## Fixtures and limits

Sources: RFC 9000, RFC 9002, RFC 9308 (rfc-editor.org text, fetched 2026-12-20); Chromium tag `159.0.8154.59`
(`net/quic/quic_context.h` `a6efb8f6292c`, `net/base/features.cc` `5e6e0b2664c8`,
`net/quic/dedicated_web_transport_http3_client.cc` `13f494746974`, sha256 prefixes, the same files
`connection-migration.md` read); Android's `ConnectivityManager.NetworkCallback` reference and the WICG Network
Information draft (fetched 2026-12-20). The code read is this branch's, `claude/migration-official` at `265ba3a7b`. The
phone's rows are one phone, one Chrome, one carrier at one place, one host, reading pace only; RTTs are the server's first
samples. Nothing was run; every band past §5's table is derived or theory. Safari and Firefox are not covered.

## For the owner, in plain words

When the phone drops Wi-Fi, our viewer loses its connection and makes a new one; on your phone that left a frame
waiting 1.6 to 2.7 seconds. The question was whether "moving" the old connection to the new network instead would
save much. Reading the code, nothing in the viewer or the server needs the old connection to survive: the viewer keeps
everything it has received and asks only for what is missing, so a new connection loses time, not work, apart from a
frame that was half downloaded, which is sent again whole. And the time a move would save is small: making a new
connection costs about two round trips, a fifth to a quarter of a second on your mobile data, while most of the 1.6 to
2.7 seconds is the phone itself switching networks and the browser noticing, which a moved connection would wait for
just the same. Two cheaper things look worth more: our viewer fetches a small settings file before every reconnect,
which the measured test page did not, adding up to three round trips; and when Wi-Fi comes back while mobile data
still works, the viewer could connect over Wi-Fi before letting go of mobile, which would remove the half-second wait we
saw then. The first measurement listed in §6 tells apart the phone's switch, the browser's noticing and the reconnect,
which is what decides whether any of this is worth building.
