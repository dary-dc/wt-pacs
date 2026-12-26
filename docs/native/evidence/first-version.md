# What is the native client's first version across a network change, and what trial could refute it?

*2026-12-23. **Theory on sources and on numbers already on file; nothing was built or run.** The owner decided on
2026-12-23 that "reconnecting quickly is needed whatever else is built, so the first native version reconnects and does
not move its connection; it opens the new connection before the old one dies where the system gives time, and
*nearby*'s frames held ahead cover the rest". This file states what that version does, event by event, what the reader
waits, the rules an implementer needs, what moving would add and what would bring it back, and the one trial that
could refute the choice. Read before its push by an advocate for moving and one for reconnecting, sessions that
wrote none of it; their findings are applied in place. It repeats none of its sources and cites them by these marks:*

| mark | file | what it holds |
| --- | --- | --- |
| *NM* | [`native-migration.md`](native-migration.md) | the OS's signals (§1, Android and Apple pages quoted), quinn's move at the lab's pin (§2), the arms' formulas (§4) |
| *SD* | `claude/switch-best-designs:docs/transport/evidence/switch-designs.md` at `5b6df4623` (PR 712, reviewed, no blocker, not merged) | the terms and the numbers on file (§1), six designs at their best (§2), the benefits of moving (§3) |
| *CD* | [`candidate-discovery.md`](candidate-discovery.md) | what the reader notices, and how many frames held ahead cover a switch (§1) |
| *AE* | [`migration-arms-emulated.md`](migration-arms-emulated.md) | the switch client's arms on an emulated switch (behaviour) |
| *MC* | [`migrating-client.md`](migrating-client.md) | the candidate clients A–D and what eliminates what |

Labels: **source** (quoted verbatim, fetched 2026-12-23 unless a mark's file dates it, sha256 of the fetched file's first
12 hex digits), **measured** (a row timed it, named), **derived** (arithmetic on measured or sourced terms), **theory**
(follows from sources, not checked). Terms as *SD* §1: `S` the phone's switch, `S_b` the part of it a client bound to the
new network still waits, `D_os` the time from the OS's decision to the app hearing it, `R` the round trip, `X(B)` the
transfer of `B` bytes from a fresh window, `F` a frame, `f` its part still to come, `ΔX = X(F) − X(f)`, `L` the old
path's life after the switch, `P` the reader's pace between frames.

**The answer in short.** The first version is one rule: *on the system's word that the network the connection uses is
going or gone, dial a new connection on the new network; while the old one still works, let it finish what it already
owes and close it after; every ask not yet answered is asked again on the new one.* A silence while an ask is owed
stands in for the system's word where the system says nothing (a server restart, a carrier's rebinding gone wrong).
At the reading pace, once *nearby* has filled what it holds ahead, a reader is predicted to see no switch at all: one
frame held ahead covers an app's predicted wait of 0.3–0.7 s plus `D_os` at a 0.94 s pace (§2, *derived*). What a reader
still meets is a **jump** to a frame not held during the switch, and the **first seconds** of a series before *nearby*
holds anything ahead. There a move saves the received part of a frame half received at an abrupt loss, `ΔX`, 0.03–0.12 s
at the fixtures' sizes (*SD* §1, *derived*), and costs up to one round trip for an ask lost on the old path; that saving
is the one place theory predicts the move wins, and the trial of §5 reads whether it crosses the line that brings the
move back (§4).

## 1. The events, what the system says, what the version does

Android: `ConnectivityManager.NetworkCallback` (`40de54c6781f`; *NM* §1 quotes `onAvailable`, `onLost`, `onLosing` with
`maxMsToLive`); Apple: `NWPathMonitor` and `NWConnection.betterPathUpdateHandler` (*NM* §1). Quoted here only what *NM*
does not:

* `onLinkPropertiesChanged`: "Called when the network corresponding to this request changes LinkProperties."
  `LinkProperties.getLinkAddresses()`: "Returns all the LinkAddress on this link."; `getNat64Prefix()`: "Returns the
  NAT64 prefix in use on this link, if any." (`developer.android.com/reference/android/net/LinkProperties`, `b3d6ee93f3be`).
* Doze: "Suspends network access." and "If a user leaves a device unplugged and stationary for a period of time, with
  the screen off, the device enters Doze mode." (`developer.android.com/training/monitoring-device-state/doze-standby`,
  `dbf1dba9d33f`).
* The cached apps freezer: "In Android 14 (API level 34) and higher … App processes in the cached state are frozen 10
  seconds after entering the cached state. The system immediately unfreezes a frozen app process during a lifecycle
  event." (`source.android.com/docs/core/perf/cached-apps-freezer`, `d79d9152cc78`).
* iOS: "That method has five seconds to perform any tasks and return. Shortly after that method returns, the system puts
  your app into the suspended state." (the method is `applicationDidEnterBackground(_:)`; UIKit, *Extending your app's
  background execution time*, JSON `a57bd4232249`).
* The product's server, stopping: `endpoint.close(STOPPING…, b"server stopping")` (`server/src/transport/server.rs:150`,
  *source*). Its idle timeout is quinn's default, 30 s (`docs/WIRE.md` §How many sessions a server admits).

| event | what the system tells the app, and when | what the first version does | label |
| --- | --- | --- | --- |
| **Wi-Fi lost** (abrupt) | Android: `onAvailable(mobile)` on the default-network callback once mobile is the default, `S + D_os` after Wi-Fi's address went: `S` 0.08–0.23 s, the OS's default moving (*SD* §1, *measured*, one phone), `D_os` no row (§2); `onLost(Wi-Fi)` on a callback for Wi-Fi itself, which with mobile kept off can come before any `onAvailable` (*theory*); Apple: a path update | **dial at once** on mobile; its asks are asked again on the new one; the old connection is kept, silent, until the new one is ready (the tunnel row below), then closed as rule 4 says | *source*; the action *theory* |
| **Wi-Fi fading** | Android: `onLosing` "is not guaranteed to be called before NetworkCallback.onLost" (*NM* §1); Apple: `betterPathUpdateHandler` | on `onLosing` or a better path: **dial beside the living session**; with no warning, as Wi-Fi lost | *source*; *theory* |
| **Wi-Fi back** (mobile to Wi-Fi) | `onAvailable(Wi-Fi)` as the new default; mobile lingers `L` = 1.70–2.08 s (*SD* §1, *measured*) | **dial beside the living session** on Wi-Fi; the old finishes what it owes, then closes; new asks go to the new connection once it is ready | *measured* `L`; *theory* |
| **a new address on the same network** (a renewed lease, an IPv6 address rotated) | Android: `onLinkPropertiesChanged` with the new `LinkAddress` list (no `onAvailable`: the network is the same); Apple: a path update (*not read* whether one fires) | **nothing**: the socket is bound to the network, not an address, and quinn sets no source address, so the kernel sends from the new one and the server moves the connection passively (*NM* §2) | *source* for the callback and quinn; the passive move on a network-bound socket *theory* (*AE*'s sockets were bound to addresses) |
| **IPv4 to IPv6, or back** | as Wi-Fi lost or a new address; `getNat64Prefix()` names a NAT64 network | dial at once to the server's address in the family the new network has (DNS gives both when the server has both); with only a NAT64 prefix, the synthesized address | *theory*; a move cannot change the server's address (RFC 9000 §9, *NM* §4), but under 464XLAT the server's IPv4 address stays reachable and the passive move serves (*CD* §1, *theory*) |
| **the radio lost and back** (a tunnel, a lift: the same network and address back within the idle timeout) | Android: `onLost`, then `onAvailable` for a network with the same address | **send on the kept connection** at the network's return; dial only if it does not answer within `R` + the silence rule | *SD* §4: the kept connection −0.23 to −0.05 s against a dial (*derived*) |
| **a carrier NAT rebinding** (same network, new public port or address) | nothing | **nothing**: quinn's server moves the connection passively at the client's next packet (*NM* §2); this version keeps it, it costs no code | *source* (*NM* §2) |
| **server restart** | a graceful stop sends `CONNECTION_CLOSE` "server stopping": the connection closes at once; a crash sends nothing the client can trust (a new process cannot sign a stateless reset for the old connection's IDs, *theory*) | on the close: **dial at once**, the server's certificate read again as the browser does (`docs/ARCHITECTURE.md` §An open page follows a server restart); on a crash: the silence rule below | *source* for the close; *theory* for the crash |
| **the app away and back** | Android: the cached app frozen after 10 s (Android 14+), network suspended in Doze; iOS: suspended shortly after `applicationDidEnterBackground(_:)` returns (5 s) | **nothing while away**; on return to the foreground, if the time away on the boot clock (which counts sleep) passed the idle timeout, **dial at once**; else use the connection, and let the silence rule catch a dead one. quinn's timers run on `Instant`, the monotonic clock, which on Linux does not count a suspend, so after a sleep a dead connection can look alive (*theory*) | *source* for the system; *theory* |
| **the idle timeout** (30 s with nothing sent) | the client's own quinn closes the connection when its idle timer ends (both ends use the smaller of the two timeouts) | **dial at once only while the viewer is in the foreground**; otherwise at the next ask | *theory* |
| **silence** while an ask is owed and no byte comes | — | after `D_sil`, **dial beside** the silent session (it may still deliver; the first copy of a frame wins, §3) | *theory*; `D_sil` the browser's `stallMs`, 3 s; no cell of §5 times it |

## 2. The reader's wait

**The waits** (*derived* from *NM* §4 and *SD* §1–§2; an ask outstanding at the switch, the old path's end at `t = 0`,
the dial on a socket bound to the new network). The new connection is ready at `S_b + D_os + R` (handshake, a resumed
1-RTT; 0-RTT does not run against today's server, *NM* §2; with no ticket yet, the first dial after the app starts, one
`R` more, *SD* §3), and a frame asked on it lands `R + X(F)` later. A move on the same signal lands a half-received
frame at `S_b + D_os + 2R + X(f)`, the server finding its lost data from the ACK of its challenge (*NM* §4), so it saves
`ΔX` there; for an ask lost on the old path it pays `[2R, 3R] + X(F)`, up to one `R` more:

| the frame at the switch | Wi-Fi lost (the old path dead) | Wi-Fi back (the old path alive for `L`) |
| --- | --- | --- |
| **held** (in *nearby*) | 0 | 0 |
| **half received** | `S_b + D_os + 2R + X(F)`: the whole frame asked again (the received part lost, `ΔX`) | 0 beyond the old path's own delivery, if it lands before `L` ends; else as Wi-Fi lost with `S_b` → 0 |
| **never asked** (a jump, asked at `a` after the switch) | `max(0, S_b + D_os + R − a) + R + X(F)` | `R_w + X(F)` on the new connection once ready, else on the old: no extra wait |

On the numbers on file (*derived*; `R` 49–111 ms on mobile, `2R + X(F)` 0.24–0.51 s for a 262 144 B frame, *SD* §1;
`S_b ≤ S` 0.08–0.23 s, *measured* one phone; `D_os` **no row**): an ask at a Wi-Fi loss waits **0.32–0.74 s + `D_os`**.
The browser waited 1.6–2.7 s for the same (*measured*, *CD* §1), almost all its noticing (*SD* §1).

**How much of *nearby* covers it.** A frame `k` ahead of the reader is due `k · P` after the ask that made it wanted,
so the reader does not wait when `k · P` is at least the wait above (*CD* §1, *derived*). At the reading pace of the one
phone run, `P` = 0.937 s (*CD* §1): **`k = 1` covers 0.32–0.74 s + `D_os` while `D_os` < 0.19 s, `k = 2` while `D_os`
< 1.1 s**. *Corrected 2026-12-23* ([`nearby-depth.md`](nearby-depth.md) §2): a frame owed at the switch
was asked up to its own transfer time `T_w` before it, so `k` covers the wait only while the wait + `T_w` ≤ `k · P`; in
the trial's emulation (wait 0.63 s, `T_w` 0.34 s) `k` = 1 falls 27 ms short at the worst moment and `k` = 2 holds. At a cine pace of 25 frames/s, `P` = 40 ms: `k` = 8–19 + `D_os` / 40 ms. The browser needs `k = 3` in 7 of 8
rounds and `k = 4` in all (*CD* §1, its rows).

What *nearby* holds ahead (*source*, `client/view/controller.js`): the memory window is `256 MiB` divided by the decoded
frame's bytes, and it runs three ahead of the reader for each one behind (`docs/client/design.md` §Rules). For the
fixtures (*derived*): `usb_cine`, 512² 8-bit, 1 024 frames, so its 64 frames whole; `dbts_a1`, 1142 × 1785 at 2 bytes,
65 frames, so its 56 whole; a 512² 16-bit series, 512 frames, so 383 ahead (the reader's own frame counted, `controller.js` `owedBehind`). **Once filled, *nearby* covers any switch
at either pace on these fixtures** (*theory*: it holds what it has fetched, and the fill's own time decides when that
is). Three cases are not covered: the first seconds of a series, before the fill reaches `k`; a jump to a frame not
held; and a series whose memory window is smaller than `k` at cine pace (none of the fixtures).

## 3. The rules an implementer needs

1. **Two connections at most**, the current and the one being dialled. A change back to a network whose connection still
   lives takes that connection back (Wi-Fi back, then lost inside `L`); a change while a dial runs abandons that dial if
   its network is gone; the newest network wins.
2. **An ask belongs to the connection it was written on.** At the switch: asks owed on a dead connection move to the new
   one at once; asks owed on a living one (make-before-break) stay there until it ends, then move. *Corrected
   2026-12-25* ([`reconnect-after-a-loss.md`](reconnect-after-a-loss.md)): a listed address does not say the old path
   lives. On the Android emulator, when Wi-Fi is lost, the route goes before the address, and a frame left on the old
   connection waited 30 s. So every ask still owed is also asked on the new connection once it is ready, the first copy
   kept, and the old one closes once its asks are whole on either. Its deadline is
   `onLosing`'s `maxMsToLive`, which only a callback registered for that network (mobile) receives, not the default
   network's (*theory*: neither *NM* §1 nor the Android page says so); an ask whose frame needs longer than the time
   left is asked again on the new connection at once, the first copy kept. While the new connection dials, new asks go
   to the old one if it lives; from the moment the new one is ready, to the new. A dial never holds the reader's asks back.
3. **Duplicates.** A frame may arrive on both. The first whole copy that passes its check is kept (`docs/native/design.md`
   §Rules: `exact` only after the digest), the second is dropped unread. The client keys frames by index, so no ask
   needs to be cancelled to be safe; an ask moved to the new connection is cancelled on the old one only to save bytes.
4. **The old connection is closed** with a `CONNECTION_CLOSE` at `onLost` or at the end of `maxMsToLive`, and once the
   new connection is ready after an abrupt loss. Sent on the dead path, the close would not reach the server, which would
   hold the session's admission place to its idle timeout, 30 s (`docs/WIRE.md` §How many sessions a server admits); so
   the close leaves from the new socket, the endpoint rebound first, as the switch client's reconnect already does (the
   server logs a migration for the dying connection, *AE*, *measured* there). This one-packet move is no move of the
   reader's session.
5. **A dial that fails** is retried on the then-current network for as long as anything is owed: re-dials start 1 s
   apart until a frame arrives, a session accepted that closes or stays silent before a frame included; the system's
   word dials at once; a dial's deadline doubles each time it ends one, up to 120 s, and is 5 s again once a session
   opens (`docs/ARCHITECTURE.md` §Re-dial and re-issue; *corrected 2026-12-24*: it read "doubling with each failure",
   [`shared-switch-parts.md`](shared-switch-parts.md) §6). With no network, the client waits for `onAvailable`, and a
   dial whose network went is tried again at the next network event, not on the timer. An owed ask stays owed until it
   arrives or is refused (*corrected 2026-12-26*: it read "fails by name after the last try", six tries; that failed
   every owed frame at a silent Wi-Fi with mobile data up, as the page did, [`shared-switch-parts.md`](shared-switch-parts.md) §6).
6. **Admission places.** Each live connection takes one of 16 places per address and 256 in all; once half of either is
   taken, a dial from an unproved address is answered with a Retry, one `R` more (`docs/WIRE.md`, *source*). A reader
   who switches eight times inside 30 s from one address would pay that `R` (*SD* §3, *derived*) if old places were
   held; rule 4's close frees each at once, so a reader holds at most two.
7. **A page's own session beside it** (an app shell whose page also dials, *MC* §2 A) takes its own place and makes its
   own re-dial; the two are not coordinated in this version. In shape A, the page's asks reach the server through the
   QUIC part, so the page holds no session of its own (*MC* §2).
8. **The bound socket.** The new connection's socket is bound to the network the system named (`Network.bindSocket` /
   `android_setsocknetwork`, *NM* §1), so a default-route change cannot move it to another network; a new address on
   the same network still moves it passively (§1). *AE*'s 0 passive moves in 960 runs were sockets bound to an address,
   not a network (*measured* there, emulation).
9. **Later, not built: a standby.** A second connection held open on the other network (*SD* §2 R3) saves the dial, one
   `R`, at the price of a second admission place and the mobile radio kept up (`requestNetwork`, *NM* §1).

## 4. What moving would add

**At its best** (*SD* §2–§4, *NM* §4, *derived*): a move on the system's signal keeps the received part of a frame half
received at an abrupt loss, `ΔX` = 0.03–0.09 s for 262 144 B and 0.06–0.12 s for 607 kB at half the frame, up to about
twice that near its end; for that frame the move's wait is `2R + X(f)` against the reconnect's `2R + X(F)`, a saving of
`ΔX` and no cost (the ask reached the server; the server finds its lost data from the ACK of its challenge). For an ask
lost on the old path it ties at best and costs up to one `R` (0.05–0.11 s) more, the server's path validation under its
amplification limit standing where the handshake stood. Against a reconnect that already holds a connection on the
other network, −0.07 to +0.11 s; against a dial, −0.12 to +0.11 s. A move keeps no congestion window across a network
switch (RFC 9000 §9.4, quinn as patched, *SD* §3), and needs no TLS ticket, which a reconnect's first dial after the app
starts lacks (one `R`, *SD* §3). The same `ΔX` is open to a reconnect by an ask from an offset, a wire, server and client
change open in [`../../transport/design.md`](../../transport/design.md) §Open (*SD* §3).

**What it needs** (*theory* except where marked): the server reachable at the **same address** from the new network
(true for one server; behind several, a load balancer that routes by connection ID, not read here); the server
allowing it (`quic.migration(true)`, `server/src/transport/server.rs:297`, *source*); and a failure path for every case
a move cannot serve, an address family change without translation, a server restart, a long sleep, which is this
version's reconnect. **In quinn the call is one line**, `Endpoint::rebind(socket)` (`quinn/src/endpoint.rs:243`, *NM*
§2, *source*): its cost is not the code but the second path through every test (both ways tried at every event above)
and the topology it pins.

**What brings it back**, as a number §5's trial reads: in W-jump, the move's wait less make-before-break's, per round,
below **−100 ms** (the client's "instant" line, `docs/client/design.md`) in at least 9 of 12 rounds, the median
reported; or any cell where the move shows fewer frames late in at least 9 of 12 rounds. **Theory predicts W-jump
crosses it**: at the trial's link (`R` 80 ms, 20 Mbit/s, half of a 607 kB frame received) `ΔX` ≈ 303 kB at 20 Mbit/s
= 0.12 s, the 240 000 B window not stalling at `R` 80 ms (*derived*). The case is narrow: a frame not held, half
received, at an abrupt loss; the wait it shortens is about 0.64 s + `D_os`, and 0.52 s is no more instant than 0.64 s.
So crossing the line does not build the move by itself: it puts to the owner the choice between the move and an ask
by offset on the reconnect, which takes the same `ΔX` and keeps one path through the tests.

## 5. The trial (pre-registered here, before any build or run)

**Decision.** Whether the first version stands as decided (reconnect, make-before-break where the old path lives,
*nearby* ahead), whether make-before-break earns its place over a plain reconnect, and whether the move's saving on a
half-received frame is what theory says.

**Where.** The switch client's emulated switch (`lab/switch-client/emulate.sh`, Linux network namespaces) on one
GitHub runner, as *AE* ran it: behaviour, and times only **between arms interleaved on the same machine**, never quoted
as a phone's (queue rules). Each path shaped with `netem` to `R` = 80 ms and 20 Mbit/s (inside the phone's 49–111 ms
and 20–40 Mbit/s, *SD* §1); the new path usable 0.2 s after the old goes (`S`, inside the phone's 0.08–0.23 s); the
OS's word is the rtnetlink trigger (`--trigger os`), whose delay `D_rt` (the switch to the app's signal, logged per
round) stands for `D_os`. Frames of 607 kB (synthetic, `FRAME_KIB=593`,
`dbts_a1`'s per-frame size, *SD* §1) in every cell.

**Arms**, each run in every round, in an order drawn from a seeded shuffle (the seed in the row's page):
**reconnect** (dial on the signal, the old dropped at once), **make-before-break** (the switch client's `reconnect`
mode, which keeps the old while its address stays, *AE*), **move** (`migrate --trigger os`).

**Cells** (switch × reader), 12 rounds each:

| cell | switch | reader |
| --- | --- | --- |
| W-read | Wi-Fi lost | reading pace 937 ms, `k` = 1 ahead (the thinnest cover §2 predicts enough), filled before the switch |
| W-jump | Wi-Fi lost when half of the jumped-to frame has arrived (a switch fired on a byte count) | a jump to a frame not held |
| B-read | Wi-Fi back, the old path alive 2 s | as W-read |
| B-jump | Wi-Fi back, half of the jumped-to frame arrived | a jump to a frame not held |
| B-dead | Wi-Fi back, the new path carrying nothing for 0.5 s, the old alive 2 s; the switch while a frame is owed | as W-read |
| W-early | Wi-Fi lost 0.5 s after the first frame | reading pace, `k` = 4 asked, not yet filled |

**The switch's phase.** In W-read, B-read and B-dead the switch falls `φ` after the reader's last ask, drawn per round
from the seeded shuffle's generator: uniform over 0 to `P` in W-read and B-read, over 0 to 0.30 s in B-dead (so a frame,
`R + X(F)` ≈ 0.32 s long, is owed at the switch). `φ` is logged.

**B-dead against the handshake's timer** (*source*: quinn-proto 0.11.19, `connection/paths.rs` `pto_base` = srtt +
4·rttvar, `RttEstimator::new` rttvar = initial RTT / 2, `config/transport.rs` initial RTT 333 ms, `connection/mod.rs`
`pto_time_and_space` doubling it per probe; crate `0e750cca55fe`; the arithmetic *derived*). The first probe timeout of
a new connection is 333 + 4 × 166.5 ≈ 1.0 s, then 2.0 s more. The dead window is 0.5 s, under the first: the Initial
sent at `D_rt` (under 0.5 s) is lost, resent at `D_rt` + 1.0 s, and the new connection is ready at `D_rt` + 1.0 s + `R`
≈ `D_rt` + 1.08 s, inside the old path's 2 s. (A 1.5 s window would put the resend at `D_rt` + 3.0 s, after the old path
ends, and the cell would read quinn's backoff in both arms.) A round whose logged `D_rt` is 0.5 s or more has no lost
Initial; it is reported apart.

**The reading.** A frame is *shown late* by `max(0, its last byte − its due time)`, its due time the moment the reader
reaches it (`k · P` after its **first** ask; for a jump, the jump itself; a re-ask does not restart it, *AE*'s
correction of 2026-12-23). Per run: the frames shown late and their sum in ms; for a jump, its wait. Logged per round
besides: `φ` or the part of the frame received at the switch (`f/F`), `D_rt`, the new connection's ready time, and the
server's time of declaring the old path's data lost. Misses (a run that times out) are counted and reported, not dropped.

**Predictions and what refutes them** (*theory*, from §2 and §4):

| | prediction | refuted when |
| --- | --- | --- |
| P1 | W-read, B-read: no frame late in any arm but at the margin below. W-read's wait, 0.2 s + `D_rt` + `2R + X(F)` = 0.60 s + `D_rt`, is under `P`; a frame owed at the switch (`φ` < 0.32 s) is due `P − φ` after it, so the reconnect arms show it late only for `φ` above `P` − 0.60 s − `D_rt` = 0.33 s − `D_rt`, by less than `D_rt` − 0.01 s: about 3 % of rounds at `D_rt` = 40 ms (*derived*) | any arm shows a late frame in more than 1 of 12 rounds, or one in a round whose `φ` is under 0.30 s − `D_rt` |
| P2 | W-jump: the move's wait less make-before-break's about −`ΔX`, −0.12 s at half the frame (§4) | per round outside −0.16 to −0.04 s in ≥ 9 of 12: §4's formulas are wrong; below −0.10 s in ≥ 9 of 12: the owner's choice of §4 |
| P3 | B-jump and B-read: make-before-break no slower than the move | the move faster by > 100 ms in ≥ 9 of 12 rounds |
| P4 | B-jump: make-before-break faster than plain reconnect by `D_rt + 2R + ΔX` ≈ 0.28 s + `D_rt` (§2: the whole frame asked again on the new connection, `D_rt + 2R + X(F)`, against `X(f)` on the old path); B-dead: make-before-break shows no late frame (its asks ride the old path until the new is ready at ≈ `D_rt` + 1.08 s), plain reconnect shows the owed frame late in every round, by `D_rt` + 0.47 s + `φ` (it lands at `D_rt` + 1.08 s + `R + X(F)`, due at `P − φ`) | neither difference over 100 ms in ≥ 9 of 12 rounds: make-before-break is dropped, plain reconnect is simpler |
| P5 | W-early: the reconnect arms' late sum within 100 ms of the move's, plus the move's `ΔX` saving on a frame in flight | the move better by more than that in ≥ 9 of 12 rounds |

**What each outcome leads to.** P1–P5 hold: the first version is built as §1–§3 say, and the owner weighs §4's
choice. P3 or P5 refuted: the move is designed as a second path and the reconnect kept as its failure path. P4
refuted: make-before-break leaves the design. P1 refuted: *nearby*'s depth, not the transport, is the next question.
**The loser checked once**: before any verdict against the move, its W-jump cell runs once more with the move at its
best (the server acknowledging at once on the new path), and the logged loss-declaration times are read for a move
waiting on quinn's backed-off probe timer (*NM* §2) rather than on its design.

**What the trial must build first** (in `lab/switch-client`): make-before-break's dial off the run's event loop (today
`run.rs` `make_before_break` awaits the handshake inside the `select!` loop that holds the pace tick, so the reader asks
nothing while it dials): the pace keeps asking, on the old connection until the new one is ready (§3 rule 2), and each
frame's due time follows the pace's schedule, not a delayed ask; a reader that holds `k` ahead at a pace and records each
frame's due time from its first ask; a jump; a switch fired at a byte count of a frame; the plain-reconnect arm (the old
dropped at the dial); the logs above; `netem` on both paths and a dead new path in `emulate.sh`. A page of the
decision, these cells and the seed, pushed before the first counted run.

## 6. The same policy in the browser's client

**What it already does** (*source*, `client/transport/downloader.js`): on `online` and on `navigator.connection`'s
`change`, if the connection type moved, `cfg.networkChange` either re-dials (`"redial"`) or recycles (`"recycle"`): a
new session dialled while the old still delivers, then the old retired and every owed ask asked again on the new one
(`recycle()`, `retire()`); off unless asked, a lab setting. A silence of 3 s during a fill (`stallMs`) re-dials; a failed
dial is retried six times (`docs/ARCHITECTURE.md` §Re-dial and re-issue). The page forwards visibility, `pageshow` and
freeze/resume (`downloader.js:1050`).

**What it differs in** (*source* for the code, *theory* for the consequence): `recycle()` retires the old session the
moment the new one is adopted, so an answer in flight on the old is asked again rather than let finish: rule 2 of §3
would keep it. Changing that is a client change of a few lines; whether it pays is P4's question for the browser too.

**What the browser hides** (*MC* §1, *SD* §2): the network's identity and its loss (`change` fires on Android Chrome
only; Firefox and Safari have none); binding a session to a network, so a page cannot dial on mobile before the
default moves; `onLosing` and `L`; the dial's own timing (Chromium throttles failed WebTransport dials per page,
`docs/ARCHITECTURE.md`); and no browser moves a WebTransport session at all (*MC* §1). So the browser can follow the
same policy only where `change` fires, and waits its own noticing elsewhere: 1.6–2.7 s measured on one phone (*CD* §1).

## Fixtures and limits

No run. The waits rest on one phone, one carrier, two evenings (*SD* §1) and on quinn 0.11.11 and quinn-proto 0.11.19
as the lab pins them, both patched (*NM* §2). `D_os` has no row on any device; Apple's behaviour after a path update is
not read for QUIC (*NM* §1). B-dead's timer assumes quinn-proto's default initial RTT: `lab/switch-client/src` sets none; wtransport's
own client default is not read. The
memory window's depth is the code's arithmetic on three frame geometries, not a measured fill. The trial is emulation:
it shows behaviour and differences between arms on one runner, never a phone's times.

## For the owner, in plain words

The first native version does one thing when the network changes: it opens a new connection on the new network and
asks again for whatever it was still waiting for. When Wi-Fi comes back and the mobile connection is still alive for its
last two seconds, it opens the Wi-Fi connection first and lets the old one finish the picture it was sending. The app
hears about a lost network from the phone itself, which on the one phone we measured had moved to mobile data within a
quarter of a second, so the app should wait about a third to three-quarters of a second plus however long the phone
takes to tell it; the browser waited two to three seconds for the same. A reader moving at reading pace has at least one
picture already on the phone in front of them, which is enough to hide that wait; for the test series, *nearby* holds the
whole series once it has filled. What a reader can still notice is a jump to a picture not yet fetched, or a switch in
the first second of a series. Moving the connection instead would save at most about a tenth of a second on a picture
half-downloaded when the network drops, and little anywhere else; in quinn it is one line, but it doubles what has to
be tested, and asking for the rest of a picture from where it stopped would win the same tenth of a second without it. The test in
§5 runs all three ways side by side on an emulated network, and it says in advance which numbers would make us build the
move after all.
