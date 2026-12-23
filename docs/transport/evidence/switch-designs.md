# Reconnect or move, after the loss, on the system's signal or before it: what does each cost at its best?

*2026-12-23. **Theory on the numbers already on file; nothing was run.** One new reading of committed rows (§6, the
emulated waits recomputed from each frame's first ask) is **derived** from them, not a new measurement. It extends and
repeats none of [`network-change.md`](network-change.md) (*NC*: every difference between a reconnect and a migration, the
phone's rows of 2026-12-10), [`migration-mechanics.md`](migration-mechanics.md) (*MM*: what a move keeps, by mechanism),
[`../../native/evidence/native-migration.md`](../../native/evidence/native-migration.md) (*NM* §4: the native arms'
formulas), [`../../native/evidence/migrating-client.md`](../../native/evidence/migrating-client.md) (*MC* §3: the
candidate clients), [`../../native/evidence/migration-arms-emulated.md`](../../native/evidence/migration-arms-emulated.md)
(*AE*: the arms on an emulated switch), [`fill-cut-cost.md`](fill-cut-cost.md) (*FC*: continuing a frame by offset) and
[`reconnect-0rtt.md`](reconnect-0rtt.md) (*0R*). The phone's rows of 2026-12-22 are read from the work ledger,
`claude/work-ledger:docs/queue/PHONE-SITTING-1-READ/read.md` (*S1*). Labels: **source** (quoted verbatim, fetched where
dated), **measured** (a row timed it, the rows named), **derived** (arithmetic on measured or sourced terms), **theory**
(follows from sources, not checked), **not read**.*

**The answer in short (theory, scope in §Fixtures).** (1) At its best a reconnect and a move differ by **about a tenth
of a second either way, −0.12 to +0.11 s,** on every switch with numbers (§4; fading Wi-Fi adds a loss recovery to the
move's side): a move keeps a half-received frame (0.01–0.12 s at the fixtures' frame sizes, *derived*) and loses one
round trip to a reconnect that already holds a connection open on the other network (0.05–0.11 s on mobile); against
this server a move that probes first times as one that does not, since quinn validates the address again after the
move (§2, M3, *source*). (2) The large term is not reconnect against move but **who hears the loss**: on the phone the
OS moved its default to mobile 0.08–0.23 s after Wi-Fi's address went (*measured*, *S1* §3) while the browser's reader
waited 1.6–2.7 s (*measured*, *NC* §5), so 1.4–2.6 s of that wait is the browser's noticing and re-dial, and an app,
which dials too, waits 0.9–2.4 s less, its own noticing `D_os` aside (*derived*, across two evenings, §1). A native app
hears the OS; a page hears `change` on Android Chrome only. (3) **Acting before the loss** is open to both, and only
where the old path lives on: at Wi-Fi's return (1.70–2.08 s on this phone, *measured*) and in fading Wi-Fi; an abrupt
loss gives no warning. (4) Every benefit of moving but the passive NAT rebinding can also be bought by a reconnect
design, each at a price: an ask by offset (a wire, server and client change), a connection held open on standby (an
app only, a second admission place), a resumable session (a server change, *theory*); and a reconnect alone survives a
family change, a server restart and a long sleep (§3). (5) The
emulated "move 190 ms, re-dial 108 ms" is a statistic's artefact: both landed the frame at the same instant, 690–693 ms
after the switch at 0 % loss (§6, *derived* from the committed rows); sitting 3's read must time from the first ask.

## 1. The terms

`S`: the phone's switch, the old path's end to a usable new default network. `D`: the client's noticing: `D_wt` for
Chromium's WebTransport client (a failed write, its blackhole close, or the downloader's 3 s stall during a fill),
`D_os` for a client the OS tells, `D_err` a failed send on a bound socket. `S_b`: the part of `S` a client bound to the
new network still waits. `R_c`, `R_w`: the round trip on mobile, on Wi-Fi. `X(B)`: a transfer of `B` bytes from the new
path's initial window. `F` a frame, `f` the part still to come, `ΔX = X(F) − X(f)`. `T`: the viewer's transport-file
fetch before a re-dial, `2R` to `3R` (*NC* §2). `L`: the old path's life after the switch when it lives on.

The numbers on file, each with its scope:

| term | value | label, source |
| --- | --- | --- |
| `S` off Wi-Fi, `mobile_data_always_on` 0 | the cellular address 0.03–0.17 s, the OS's default moved 0.08–0.23 s after Wi-Fi's address went (0.08–0.20 in cell S's 20 switches, 0.23 in step 2's one), 21 switches | *measured*, *S1* §3 (one phone, Android 16, one carrier, `svc wifi`); whether mobile carried packets that soon: not in the rows |
| the browser's wait off Wi-Fi | 1.6–2.7 s, 8 rounds | *measured*, *NC* §5 (Chrome 158, 2026-12-10) |
| `D_wt` and the re-dial | 1.4–2.6 s: the wait less `S`, 0.08–0.23 s | *derived*, across two evenings and two Chrome versions |
| `D_wt` alone | 0.7–2.3 s: that less today's dial, re-ask and frame, `2.1R + R + X(F)` = 0.29–0.63 s (*NC* §4) | *derived*, as above |
| the browser's wait against an app's | 0.9–2.4 s, less `D_os`: the wait less `S` and the app's own dial and frame, `2R + X(F)` = 0.24–0.51 s (*NC* §4's floor less `1.1R`) | *derived*, as above; `S_b ≤ S` taken |
| `L` at Wi-Fi's return, setting 0 | 1.70–2.08 s from the default on Wi-Fi to the cellular network gone | *measured*, *S1* §3; the property `persist.netmon.linger` is the likely reason (*source* there), not read on the phone |
| `R_c`, `R_w` | 49–111 ms, 33–48 ms | *measured*, the server's first samples, *NC* §5 |
| the link's rate | 26.9–37.6 Mbit/s on Wi-Fi (*S1* §2), 20–40 Mbit/s taken for mobile (*S1* §3) | *measured* / *derived* |
| the initial window | 240 000 B (BBR, the release's default; reset on every move to a new IP address, §3) | *source*, *MM* §5; *measured* in *AE* I1 |
| frame sizes | `usb_cine` ≤ 262 144 B; `dbts_b1` 23.2 MB over 50 frames, about 464 kB; `dbts_a1` about 34 MB over 56, about 607 kB (the run sheet's per-cycle size) | *source* / *derived* |
| a browser dial | 2.1–2.5 `R` with early SETTINGS | *measured*, [`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §The session open |
| a native dial | 2 `R` (resumed 1-RTT: handshake `R`, ask and answer `R`); 0-RTT not on this server | *derived* *NM* §4; *measured* in *AE* (resumption seen, 0-RTT refused, I3) |

`ΔX` at these sizes (*derived*, the window doubling from 240 000 B, the rate `r` 20–40 Mbit/s, `R_c` 49–111 ms, half
the frame received; a window stalls the sender by `max(0, R − window / r)`, and each corner computes `R` and `r` once
for both terms): for 262 144 B, the half's bandwidth term, 26–52 ms, plus the second window's stall, since the whole
frame needs a second window and half of it does not, `max(0, R − 240 000 B / r)`: 0–15 ms at 20 Mbit/s, 1–63 ms at
40: **0.03–0.09 s**; for 607 kB, 61–121 ms and both halves in two windows, the stall in both: **0.06–0.12 s**; for a
frame inside the first window, the bandwidth term alone, **0.013–0.026 s** for 131 kB. A switch falls at a random point
of a frame, so the mean is about half of each. *Corrected 2026-12-23*: this said 0.08–0.16 s for 262 144 B (a whole `R`
for the second window, not its stall) and 0.03–0.05 s for 131 kB (the whole frame's bandwidth term, not the half's). *FC* measured the same saving by offset on a relay: 0.10–0.55 s at 10 Mbit/s or 80 ms,
under 0.1 s at 50 Mbit/s and 40 ms (*measured* there, one container).

## 2. The six designs at their best

Two axes: **reconnect** (a new connection, the owed asks asked again) or **move** (the same connection on a new path);
and **when**: after the loss (a failed send or a silence), on the system's signal, or before the loss (a second path
opened early). Each row is that design's best form; the time is from the old path's end to the waiting frame's last
byte, for an ask outstanding at the switch.

| design | its best form | round trips after acting | lost and sent again | the server must | browser | Android app | Apple app |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **R1 reconnect after the loss** | dial on the first failed write, or on a silence while an ask is owed; the pair in hand, the transport file read only on a refusal (`follow=failure`) | browser `2.1–2.5R + X(F)` with the owed ask in the session URL (`?ask=fill:N-N`, read by the server before it accepts, [`../../WIRE.md`](../../WIRE.md); on since 2026-10-02; *corrected 2026-12-23*: this said `?ask=frame:N`, which the server now ignores, but today's re-dial asks again only once the session is ready, `+ R`, *NC* §2: a client change) (+ `T` if the file is read); native `2R + X(F)` | the half-received frame whole; every owed ask | open a new session (one more admission place; the dead one held to 30 s, about 75 kB, *NC* §1) | **yes**, today's client | yes (`D_err`, the send error `ENETUNREACH`, *AE* I4) | yes (`viabilityUpdateHandler`, below) |
| **R2 reconnect on the signal** | dial at the new default's `onAvailable` / `change`, the old session left to fail | as R1, from `D_os` instead of `D_err` | as R1 | as R1 | **Android Chrome only**: `navigator.connection` `change`; no event in Firefox or Safari (*MM* §4) | yes: `registerDefaultNetworkCallback` | yes: `NWPathMonitor` |
| **R3 reconnect before** | a second connection already open on the other network (a standby), or dialled on the first warning; the owed asks sent on it at the signal, the old kept while it delivers | `R + X(F)` on a standby; `2R + X(F)` if dialled at the warning | the half-received frame whole, unless asked by offset (`R + X(f)`, a wire change, *FC*) | hold a second session per reader; a standby's keep-alive | **Wi-Fi's return only**: a dial on `change` takes the new default (17 of 20 in the emulator, 3 dialled over cellular, *S1* §3); a page cannot open a connection on a network that is not the default | yes: `requestNetwork` for cellular and `Network.bindSocket`, both quoted in *NM* §1; `MULTIPATH_PREFERENCE_RELIABILITY` below | make-before-break on `betterPathUpdateHandler` (Apple's own advice, *NM* §1); a standby on cellular while Wi-Fi is up: not read |
| **M1 move after the loss** | `rebind` on the send error or on a silence while an ask is owed | `[2R, 3R] + X(f)`: the server validates the new address, and data lost on the old path is found lost from the first acknowledgement on the new one (*MM* §5) | only what was in flight; the stream goes on | accept the move (quinn does, passively) | **no**: no browser moves a WebTransport session (*MM* §4) | yes, on its own QUIC (quinn, neqo, quic-go) | quinn untested on iOS; Network.framework's QUIC move not documented (*NM* §1) |
| **M2 move on the signal** | `rebind` to a socket bound to the new network at `onAvailable` | `2R + X(f)`: the PING's acknowledgement exposes the lost ask after `R`, the ask and answer take `R` (§6); the server's validation of the new address, done by `1.5R` (*NM* §4), bounds it at `2R` as much (`3R` if the acknowledgement is not bundled, *NM* §4) | as M1 | as M1 | no | yes | as M1 |
| **M3 move before** | the new path probed while the old delivers (neqo `migrate(…, false)`, quic-go `AddPath` → `Probe` → `Switch`), or two paths open (multipath, RFC 10069) | against this server `2R + X(f)`, as M2: quinn answers the probe but validates the address again after the move (below); `R + X(f)` only against a server that keeps the probed address validated (not read for any stack here); about `R/2 + X(f)` for data the server sends again on it at once (multipath, *theory*) | as M1 | answer a probe (quinn does, below); multipath support (quinn has none at 0.11.19, *MM* §3) | no | neqo or quic-go, a bound socket | not documented |

**A probe from a new address, against this server** (*source*, read 2026-12-23: quinn-proto 0.11.19 from crates.io,
sha256 `0e750cca…befbe` as `scripts/patch_crate.sh` pins it, with the release's three patches applied as the build
does; lines of `src/connection/mod.rs` after them, the unpatched crate's in brackets; the server sets
`quic.migration(true)`, `server/src/transport/server.rs:293` at `claude/release-v0` `d38be878b`, without which `:1133`
[1131] drops "packet from unrecognized peer"):

* A packet holding only `Frame::Padding | Frame::PathChallenge(_) | Frame::PathResponse(_) | Frame::NewConnectionId(_)`
  is probing (`:2832–2838` [2797–2803]); `Frame::PathChallenge(token) => { self.path_responses.push(number, token,
  remote);` (`:2856–2857` [2821–2822]) keeps the probe's address with the token.
* "Send an off-path PATH_RESPONSE. Prioritized over on-path data to ensure that path validation can occur while the link
  is saturated." (`:856–857` [854–855]): the answer goes to `destination: remote`, the probe's address, padded to
  `MIN_INITIAL_SIZE`, the connection's path unchanged.
* The connection moves only on `remote != self.path.remote && !is_probing_packet` (`:3078–3080` [3043–3045]), and
  `migrate()` builds the new path with `PathData::new` (`validated: false`, `paths.rs:83`) and a fresh challenge
  (`:3121–3122` [3084–3085]); until the client answers it, `!self.validated && self.total_recvd * 3 < self.total_sent +
  bytes_to_send` (`paths.rs:160`) holds the server to three times what that path has received.

So a neqo or quic-go client can probe its new path against this server at a warning and learn that it carries packets
(the owner's suggestion 5, safety), but the move itself waits the same validation as M2's: `2R + X(f)`, not `R + X(f)`
(*derived* from the source; not run).

The browser can reach R1, R2 on Android Chrome, and R3 at Wi-Fi's return; nothing else. Each native design adds the
OS's notice, which on this phone came 0.08–0.23 s after the loss, against the browser's noticing `D_wt`, 0.7–2.3 s (§1):
that, not the choice of reconnect or move, is the second or more a native app saves (*derived*).

**Sources for the signals not quoted in *NM* §1** (Android `ConnectivityManager` and `NetworkCapabilities` reference
pages, fetched 2026-12-23, sha256 of the HTML `a285989b13d4` and `9598c7cfc098`):

* `getMultipathPreference(Network)`: "Provides a hint to the calling application on whether it is desirable to use the
  multinetwork APIs (e.g., Network.openConnection, Network.bindSocket, etc.) for multipath data transfer on this network
  when it is not the system default network. Applications desiring to use multipath network protocols should call this
  method before each such operation."
* `MULTIPATH_PREFERENCE_HANDOVER`: "It is acceptable to briefly use multipath data to provide seamless connectivity for
  time-sensitive user-facing operations when the system default network is temporarily unresponsive. The amount of data
  should be limited (less than one megabyte for every call to this method), and the operation should be infrequent to
  ensure that data usage is limited. An example of such an operation might be a time-sensitive foreground activity, such
  as a voice command, that the user is performing while walking out of range of a Wi-Fi network."
* `MULTIPATH_PREFERENCE_RELIABILITY`: "It is acceptable to use small amounts of multipath data on an ongoing basis to
  provide a backup channel for traffic that is primarily going over another network. An example might be maintaining
  backup connections to peers or servers for the purpose of fast fallback if the default network is temporarily
  unresponsive or disconnects. The traffic on backup paths should be negligible compared to the traffic on the main
  path."
* `MULTIPATH_PREFERENCE_PERFORMANCE`: "It is acceptable to use metered data to improve network latency and performance."
* `NetworkCapabilities.getSignalStrength()`: "Retrieves the signal strength. Returns int The bearer-specific signal
  strength."; `NET_CAPABILITY_VALIDATED`: "Indicates that connectivity on this network was successfully validated."

So R3's standby is what `RELIABILITY` names; `HANDOVER` allows under 1 MB a call, about two of `dbts_a1`'s frames, for
the moment Wi-Fi fails; `PERFORMANCE` allows using mobile freely. Which of the three this phone's carrier plan gives:
not read.

## 3. The benefits of moving, in full

Each with its worth on the numbers of §1 and the case where it is largest. "Also by" names the reconnect design that
buys the same thing.

| benefit | worth | largest when | also by |
| --- | --- | --- | --- |
| **a half-received frame** kept | `ΔX`: 0.01–0.09 s for frames ≤ 262 kB, 0.06–0.12 s for 607 kB, half of that on average (§1, *derived*; *corrected 2026-12-23*: this said 0.03–0.16 s); bytes: the received part, at most one frame per stream in flight | a large frame, a slow link, the switch near the frame's end; with `cubic-restart`'s 12 000 B window one more round trip (*NC* §4) | an ask by offset after a reconnect (*FC*: a wire, server and client change, open for the owner, [`../design.md`](../design.md) §Open) |
| **asks in flight** kept | **none in time** at the reading pace: the lost ask is found lost one `R` after the move, as long as a re-dial's handshake (§6: both land at the same instant); bytes: a few tens a ask | many asks at once (a jump) | — (a tie) |
| **the sender's speed** (the congestion window) | **none on a network switch**: RFC 9000 §9.4 resets it on a new IP, and so does this server; kept only on a port-only rebinding of an IPv4 client, on this dual-stack socket too since the release's patch ([`port-only-change.md`](port-only-change.md); `migrate()` compares `ip.to_canonical()`, quinn-proto `mod.rs:3104–3106` as patched, read 2026-12-23; *MM* §3's "every IPv4 peer arrives as an IPv6 address" predates it); an IPv6 client's port-only change resets | a NAT rebinding of an IPv4 client on a fast, long path | — |
| **the server's place** (session, planner, admission) | none in time normally; a re-dial holds a second place for 30 s (75 kB each), and past half a bound (16 per address, 256 in all) an unproved dial gets a Retry, one `R` more (*MM* §2) | many switches inside 30 s from one address: the 8th re-dial within 30 s pays the Retry (*MM* §2: 8 re-dials "reach half of 16") | a session that names the one it replaces, so the server frees it at once (a wire and server change, *theory*, *MM* §2) |
| **a short drop ridden out** (the address kept, packets lost) | the dial, `2.1–2.5R` in a browser with the ask in its URL (today `+ R`, §2), and the half-received part sent again, if the reconnect design would have fired; a kept connection resumes at its next send | Wi-Fi gaps under the 3 s stall during a fill, a lift, an access-point gap | R1 that keeps the old session open while it dials and uses whichever answers first; a silence threshold over the gap |
| **many switches in a row** | per switch a re-dial pays its dial and, in the viewer, `T`; a move pays `[2R, 3R]`; from the 8th re-dial in 30 s from one address the Retry (above) | flapping at the edge of Wi-Fi | R3's standby pays `R` a switch and no dial (an app only; a second admission place per reader, §6 item 1) |
| **a jump or a scroll during the switch** | several asks owed: re-asked in one burst after the dial (a reconnect) or found lost together after `R` (a move): a tie in time; several half-received frames only if several streams were mid-frame, which the release's ranked streams make rare (*MM* §5) | a jump with a fill running | an ask by offset (a wire, server and client change, as above) |
| **a login per session**, if one is added | none today: the server asks for no credential (*NC* §2, "nothing to repeat today"); with a single-use or short-lived credential in the URL a re-dial is refused and a move is not (*theory*, *NC* §2) | a credential the client cannot present again | a credential meant to be presented again (*theory*) |
| **no TLS ticket needed** | a reconnect's `2R` is a resumed handshake (seen in *AE* I3); without a ticket in the client's cache (a cold process, an evicted cache) the server's first flight carries its certificate chain, and where that passes three times the client's first datagram (RFC 9000 §8) it waits one `R` more (*theory*; this server's chain size not read); a move needs none | the first switch after the app's start | a ticket kept across restarts (an app's own store, *theory*) |

What a reconnect keeps and a move cannot (*NC* §1–§2): the series digest checked again; a restarted server followed
through the transport file; a server's other process reached; a new network without UDP (a reconnect can fall back to
the WebSocket, a move cannot); an IPv4 server reached from an IPv6-only network (RFC 9000 §9: the server's address cannot
change); a session after more than the 30 s idle timeout (a long background, a long tunnel). **A fast re-dial is needed
whatever wins** (the owner's suggestion 7, agreed): every one of those ends in a reconnect.

## 4. What separates the best reconnect from the best move, by switch

The best reconnect for an app is R3 (a standby, else a dial at the signal); the best move is M2 on quinn and M3 on a
stack that probes or runs multipath (against this server M3 times as M2, §2). The range is the move's time less the reconnect's; negative means the move is
faster. All **derived** from §1–§3 unless marked; no switch here has a phone row for either native design.

| switch | best reconnect | best move | move − reconnect | the open term |
| --- | --- | --- | --- | --- |
| **Wi-Fi lost** (abrupt, no warning) | standby: `D_os + R_c + X(F)`; without one, `S_b + D_os + 2R_c + X(F)` | M2: `S_b + D_os + 2R_c + X(f)`; M3 (a probed path): `D_os + 2R_c + X(f)` against this server, `D_os + R_c + X(f)` against one that keeps the probed address validated | against a standby `+R_c − ΔX`, `R` the same term in both: **−0.07 to +0.11 s**; against a dial at the signal, *NM* §4's `[−ΔX, +R − ΔX]`: **−0.12 to +0.11 s** (`−ΔX` when the acknowledgement rides the server's first datagram, `+R − ΔX` when not, "not fixed by reading"; a tie at the reading pace in the emulated cells, §6); multipath against a standby with an ask by offset: 0 | `D_os` (no app has timed it on the phone); `S_b` with mobile down |
| **Wi-Fi back** (mobile lives `L` = 1.70–2.08 s) | make-before-break: the frames in flight finish on mobile, new asks on Wi-Fi after `2R_w` | M2 at the default's move: the packets in flight still arrive over mobile (*AE*: a median 17–25 ms, emulated), new asks after validation | **about 0, ±R_w (±0.05 s)**; emulated 58 against 58 ms (pace), 17 against 18 ms (fill) | the dial must take Wi-Fi (3 of 20 emulated browser dials took cellular and would die 2 s later on this phone, *S1* §3) |
| **fading Wi-Fi** | a standby, or a dial on mobile at the first warning; the old connection kept while it delivers | M3: probe mobile at the warning, move when it answers; M2 on the OS's move | **−0.12 s and a loss recovery, to +0.11 s**: a move takes the lossy path's retransmissions with it (up to `ΔX` and a loss recovery), a standby answers new asks one `R` sooner | when the OS moves its default on a weak Wi-Fi, and the warning's lead and false alarms (§5): no row |
| **between access points**, the same network and address | nothing to do | nothing to do | **0**, if neither fires on the gap; a false alarm costs a reconnect its dial and the half-received part again, `2.1–2.5R_w + ΔX`, 0.07–0.21 s in a browser with the ask in its URL (*derived*, `R_w` and Wi-Fi's rate of §1), and a move a move there and back plus mobile data | the gap's length: not sourced here |
| **between access points, a new subnet** | as Wi-Fi lost with `S` the association | as Wi-Fi lost | as Wi-Fi lost | the association's time |
| **a tunnel**, the radio lost then back with the address kept, under 30 s | R1 that keeps its old session (§3, a short drop): it resumes at its next send as a move's connection does; dropping it and dialling on the network's return: `2R_c + X(F)` | the kept connection resumes at its next send: `R_c + X(f)` if the app sends at the OS's return; else at its next probe, whose backoff doubles (*MM* §5: 1 024 ms then doubling before a sample) | against the reconnect that keeps its old session: **0** (one connection, the same resumption); against one that dials: **−(R_c + ΔX) if the move sends at the return, −0.23 to −0.05 s**, `R` the same term in both; either way up to the backoff's remainder later (seconds) if the kept connection waits on its timer. *Corrected 2026-12-23*: this gave −0.27 to −0.05 s against the dial alone | the tunnel's length; whether the carrier keeps the address |
| **a tunnel over 30 s**, or a new address after it | a reconnect | impossible: the connection is gone at the idle timeout | reconnect only | — |

So for an app, reconnect against move is a choice inside −0.12 to +0.11 s on every switch with numbers (a loss
recovery aside in fading Wi-Fi), and the move's gain is the half-received frame, which an ask by offset also buys. For a browser there is no move to choose; its best is R2
plus R3 at Wi-Fi's return, and its cost against an app, which dials too, is 0.9–2.4 s less the app's `D_os` off Wi-Fi on this phone (*derived*, §1;
*corrected 2026-12-23*: this gave 1.3–2.6 s, the browser's noticing and re-dial, as `D_wt − D_os`).
On which links this binds (the transport stays a main investment): the switch costs are round trips and the OS's notice;
a decode-bound fill on the phone hides none of them, since the reader waits on the frame that has not arrived.

## 5. Warning signs before a loss, and their false alarms

| sign | who has it | what it predicts | false alarms (*theory* unless marked) |
| --- | --- | --- | --- |
| **signal strength** (`NetworkCapabilities.getSignalStrength`, quoted §2) | an Android app; no page; Apple: no public Wi-Fi strength API read | a fading Wi-Fi, seconds ahead at walking pace | a hand or a body over the antenna, the phone turned; a strong signal on a congested access point; it says nothing of an abrupt `svc`-like loss |
| **a slowing link** (the frames' own times, RTT, loss) | everyone, the page included | a fading path, a congested one | the server's load, a shared Wi-Fi's contention, a fill's own queue: moving to mobile does not help, and costs data |
| **Android `onLosing`** (*NM* §1: "Called when the network is about to be lost … not guaranteed to be called before NetworkCallback.onLost") with `maxMsToLive` | an Android app | the OS tearing a network down: at Wi-Fi's return, the cellular network's linger, `L` = 1.70–2.08 s on this phone (*measured*, *S1* §3) | none for the network it names (the OS has decided); it does not fire before a sudden loss, so it warns of the Wi-Fi-back case only |
| **Apple's better path** (`betterPathUpdateHandler`, *NM* §1) | an Apple app | a preferable path is up: Wi-Fi's return | a "better" Wi-Fi that does not yet carry traffic (a captive portal, not validated) |
| **`NET_CAPABILITY_VALIDATED` lost** (`onCapabilitiesChanged`) | an Android app | the OS judging Wi-Fi without internet | a probe that fails once on a loaded network; the OS's own retry timing: not read |
| **Chrome's `change`** | a page on Android Chrome | the default network changed: at, not before, the loss | in the emulator a `change` still naming cellular at Wi-Fi's return (3 of 20, *S1* §3) |

Only signal strength and a slowing link come before an abrupt loss, and both have false alarms whose price is a second
path's data and battery; `onLosing`, the better path and `change` come at the switch or announce a teardown already
decided. So "before" pays where the old path lives on (Wi-Fi's return, fading Wi-Fi) and nowhere else (*theory*).

## 6. The owner's suggestions, weighed

1. **A standby connection on mobile while Wi-Fi is in use.** Agreed in time: on Wi-Fi lost an owed ask costs `R_c +
   X(F)` on it, against `2R_c + X(F)` for a native re-dial and `2R_c + X(f)` for a quinn move (§2, §6 item 6 below:
   the move's measured emulated cost is 2 `R`, not 3, for an ask). It saves one `R_c`, 0.05–0.11 s, over the re-dial, and `R_c − ΔX`, −0.07 to +0.11 s, over the move (§4), and
   `D_os` is still paid. Its prices: a second admission place per reader (past half of 256 places, so at 64 readers
   with standbys instead of 128, a new dial is answered with a Retry, *derived* from *MM* §2's bounds); a keep-alive
   under the 30 s idle timeout, about 100 B each 15 s, about 24 kB an hour (*derived*, a PING and its ACK at QUIC's
   smallest sizes); the cellular radio kept up ("This may cause the cellular radio to consume additional power.", *NM*
   §1, `requestNetwork`), its battery not measured; an app only (a page cannot choose mobile). `RELIABILITY` (§2) is
   Android's name for exactly this. With `mobile_data_always_on` 0 on this phone, mobile attached in under 0.2 s (§1),
   which leaves the standby's gain over a dial at the signal at one `R`, not `S`.
2. **Mobile used whenever it is already on** (`getMultipathPreference`). The three values are quoted in §2: the app
   reads them per network before each use, `PERFORMANCE` permits it freely, `RELIABILITY` a backup channel only,
   `HANDOVER` under 1 MB a call while the default is unresponsive. A design can take R3 when `RELIABILITY` or
   `PERFORMANCE` is set and R2 otherwise; which this phone reports: not read. A page cannot read it.
3. **Doing nothing, with a client keep-alive.** Agreed (*theory*): the emulated C0 had no keep-alive, and 78 of 80 fills
   across Wi-Fi lost stalled to the 30 s idle timeout (*measured*, *AE*); a PING every `K` from an unbound socket would
   leave from the new address once the route moves, so C0 would move within `K` plus M1's `[2R, 3R] + X(f)`. It needs
   no OS listener; its price is up to `K` on every switch against M2's `D_os`, and the PINGs' bytes. A native app only:
   no browser moves its session.
4. **A larger first message after a move.** Partly: the server may send three times what it received from the new
   address before it validates it (RFC 9000 §8, quoted in *NC* §2), so 1.6 kB sent brings about 4.8 kB back in the first
   round trip, enough for a control answer and no fixture's frame read here (72–88 kB in the emulated cut; `usb_cine`'s frame 37, 77 593 B). To bring a frame of `F` in one
   round trip the client must send `F/3`, 24–200 kB of padding up the mobile link, which at a few Mbit/s up costs more
   than the round trip it saves (*theory*; the uplink rate has no row). And on quinn the server sends lost data only after
   it has declared it lost, from the acknowledgement of its challenge (*MM* §5), so the budget is not used by
   retransmissions anyway; a new ask on the new path, not padding, is what would use it.
5. **Probing the new path first buys safety, not speed, with a quinn server.** Agreed: a probe costs one `R` before the
   move, and a quinn server validates the new address after a move in any case (*MM* §5; the source in §2, M3); the probe buys not moving
   onto a path that does not carry packets (a portal, a dead attach) and, on Wi-Fi's return, the old path stays the
   carrier until the probe answers. quinn as a client has no probe; neqo and quic-go do (*MM* §4).
6. **Why the emulated move waited 190 ms (315 at 1 % loss) and the re-dial 108, with the default moved 500 ms late.**
   The two did not differ: the statistic did. Recomputed from the committed rows
   (`lab/switch-client/rows/2026-12-22-emulated/runner-cells/runs.tsv`, columns `a_ms` + `wait_ms`, the frame's last
   byte from the switch), every pace ask made before 600 ms landed at **690–693 ms** after the switch in both arms at 0 % loss (D1 12 of 12,
   E-os 11 of 11) and at 674–694 ms at 1 % (D1 10 of 11, one at 756; E-os 15 of 16, one at 4 138) (*derived*). The emulated tool takes a frame's **last**
   ask (`emulated_rows.py`, `asks = {f: t …}` over the rows in order), and D1's re-ask on the new connection is logged as
   an ask (`run.rs`, `ask_again`) about `R` after its dial began, so its wait starts there and hides the dial; E-os keeps
   its first ask, made during the 500 ms without a route, so its wait includes them. Each arm's own time from its action
   at 502 ms is the same 190 ms = `2R + X(F)` at `R` = 80 ms: D1 a resumed handshake (`R`) then the ask and answer (`R`);
   E-os the PING's acknowledgement, which exposes the lost ask after `R` by the time threshold (RFC 9002 §6.1.2, *MM*
   §5), then the ask and answer (`R`). The owner's guess, "the ask lost on the old path waits for its resend timer", is
   right in kind: it is the loss detection on the first acknowledgement from the new path, one `R`, not the probe timer.
   The 1 % median is higher because more of that cell's asks fell inside the 500 ms (16 of 20 against 11) and one lost
   packet waited a probe timeout. A tail not explained here: in the 500 ms cells, 6 of 30 asks made 229–324 ms after the move waited
   179–495 ms, in both arms.
7. **A fast re-dial is needed whatever wins.** Agreed (§3).

## 7. Sitting 3: which cells decide it, what to change, and the emulator run first

Sitting 3 (`claude/work-ledger:docs/queue/PHONE-SHORT-SITTING/page.md` §Sitting 3) runs the native switch client, arms
D1 and E-os, conditions `pace-1`, `fill-1`, `pace-0`, 12 rounds, each cycle Wi-Fi off at 8 s and on at 20 s, `dbts_a1`,
by *NM* §5.3's rule.

**The cells that decide it.**

* **`fill-1`, Wi-Fi lost**: the only cell where a move can win (§3, its one real benefit). *NM* §5.3: "*migration is worth
  building into a native client* if the median of D1 − E-os on the fill exceeds 0.15 s, is positive in at least 9 of 12
  rounds, and the pace median D1 − E-os is above −0.15 s". *Predicted here*: `ΔX` for `dbts_a1`'s
  frames of about 607 kB is 0.06–0.12 s with half received, about half that over a random phase, so **a native reconnect
  suffices** unless the phone's rate is under the 20 Mbit/s taken in §1 (*theory*).
* **`pace-1` against `pace-0`, Wi-Fi lost**: *binding to mobile early pays* if D1's median is lower by over 0.5 s with
  mobile up. *Predicted*: it does not pay on this phone, since mobile attached in under 0.2 s at setting 0 (§1). It also
  gives the one number this page lacks, `S_b + D_os` for an app on the phone, which sizes the native lead over the
  browser's 0.9–2.4 s less `D_os`.
* **`pace-1`, Wi-Fi back**: *make-before-break reconnect is preferred* if E-os − D1 ≥ 0 in 9 of 12. *Predicted*: a tie
  within ±`R_w`, so the rule's ≥ 0 falls either way about half the time; the cell says only that neither loses.

**What to change in them, before the run.**

1. **Time every wait from the frame's first ask** (or from the switch when the first ask came later), as *NM* §5.3's
   statistic says ("ask to last byte of the first frame asked before and landed after the move"), and report each
   frame's landing time from the switch beside it. Read by `emulated_rows.py`'s rule, D1's wait starts at its re-ask,
   which hides its dial and its `S_b`: the pace rule would read a tie as D1 one `R` faster, and the `pace-1`/`pace-0`
   rule could not fire, since `S_b` falls before the re-ask (§6 item 6). The tool's fix is owed before sitting 3 is read.
2. Read `getprop persist.netmon.linger` at the start (*S1* §3), so `L` at Wi-Fi's return is the phone's own.
3. On `fill-1`, log the received part `f/F` of the frame in flight at the loss in each round, so `ΔX̂` is read against
   its phase: one round's `ΔX̂` is not the 0.15 s rule's mean.
4. If the harness can carry it, a third arm **R3, a standby on cellular** at `pace-1` and `fill-1` only (mobile up):
   the one design here with a predicted win (one `R_c` over both arms, M3 included: against this server a probing move
   times as M2, §2) and no row. Not built; its build and review would
   come before the sitting, so it is a choice for the owner, not a change made here.

**The smallest emulator run first.** None of the above needs the phone to find out first:

* **Zero runs**: §6 item 6 is the re-read of rows already committed; after change 1, *AE*'s medians are recomputed
  from the same rows, and its verdict's "emulation gives no reason to change [the bands]" re-checked.
* **One runner cell**, `lost-0-loss0-fill`, D1 against E-os, 20 rounds, with `dbts_a1`'s full frame sizes instead of the
  cut's 72–88 kB and the `cell` link at 20 Mbit/s if the driver takes a rate (else 50, said): it gives `ΔX̂` at the
  product's frame size against the 0.15 s rule before the phone spends a cycle on it. The emulated fill at 72–88 kB
  showed D1 − E-os of 6–10 ms (194 against 184–185 ms, and 694 against 686–688 ms, *measured* in *AE*'s summary), which
  the bandwidth term alone predicts (*derived*: 40 kB at 50 Mbit/s, 6 ms).

## Claims corrected 2026-12-23

A blind review with an advocate for each side found the ranges wrong; each is corrected in place above.

| Retracted | What is true |
| --- | --- |
| "at most about a quarter of a second either way" | −0.12 to +0.11 s best against best (§4): the old `ΔX` added a whole round trip for a second window that stalls only by `max(0, R − 240 000 B / r)`, and paired `R` at both ends |
| a half-received frame worth 0.03–0.16 s | 0.01–0.12 s at the fixtures' frame sizes (§1) |
| a tunnel's move −0.27 to −0.05 s ahead of a reconnect | 0 against a reconnect that keeps its old session; −0.23 to −0.05 s against one that dials (§4) |
| a browser's best re-dial `2.1–2.5R + R + X(F)` | `2.1–2.5R + X(F)` with the ask in the session URL (§2, R1); a false alarm 0.07–0.21 s, not 0.2–0.6 s |
| the browser's cost against an app `D_wt − D_os`, 1.3–2.6 s | 0.9–2.4 s less `D_os`: an app dials too (§1) |
| the phone's switch 0.08–0.20 s over 21 switches | 0.08–0.23 s; 0.08–0.20 is cell S's 20 (§1) |
| a probing move needs a server that validates a probe, which quinn lacks | quinn answers a probe from a new address; the move after it still waits a fresh validation, so it times as M2 (§2, *source*) |
| this dual-stack server resets the window on every move | a port-only change of an IPv4 client keeps it since the release's patch (§3) |

## Fixtures and limits

Nothing was run. The measured terms come from one phone (Android 16, Chrome 158 on 2026-12-10 and 159 on 2026-12-22),
one carrier on LTE at one place, home Wi-Fi, one internet host, switches by `svc wifi` (not walking out of range), at
most 21 switches an evening (*NC* §5, *S1*); the emulated rows from Linux namespaces on GitHub's 4-vCPU runners with
netem (20 and 40 ms each way, 50 Mbit/s), quinn 0.11.19, the server's defaults, frames of 72–88 kB (*AE*), behaviour
only: no emulated time is given as a phone's, and §6 item 6 compares two arms interleaved on the same runner. No row
times `D_os`, `S_b`, a fill across a switch on the phone, a fading Wi-Fi, a tunnel, a gap between access points, the
standby's battery, or any Apple device; every band that uses them is theory. Frame sizes: `usb_cine` is lossy-sourced
(timing only); `dbts_a1`'s per-frame size is the run sheet's total over its frames, not read frame by frame. Each
limit's finder: the phone's two evenings (*NC* §5, *S1* §3), the emulated run (*AE*), this reading (§6 item 6). The
quinn-proto reading of §2 is of the source as built, not run: no row shows a probe answered or a move after one.

## For the owner, in plain words

When the phone changes network, what the reader waits for is mostly how long the client takes to notice. The phone
itself switched to mobile data within a quarter of a second; the browser took one and a half to two and a half seconds more to
notice and reconnect. Moving the same connection onto the new network instead of opening a new one would save, at
best, the part of a picture that was half downloaded, a tenth of a second or so at our picture sizes, and the same
saving is available to a reconnect if the client can ask for "the rest of picture 17" instead of all of it. Keeping a
second connection open on mobile data while on Wi-Fi beats both by one more round trip, for a little data and some
battery, but only an app can do that. Acting before the old network goes helps only when it does not go all at once:
when Wi-Fi comes back and mobile data lingers for about two seconds, or when Wi-Fi fades; a sudden loss gives no warning.
The emulator's "moving waited 190 ms and reconnecting 108 ms" was a counting mistake in our tool, not a difference: both
delivered the picture at the same moment; that tool is to be fixed before sitting 3 is read. Recommendation, in one
line for the value statement: the reader's wait across a switch is won by hearing the phone's own signal, which needs an
app; whether it then moves or reconnects is worth about a tenth of a second either way, and sitting 3's download cell decides
that part.
