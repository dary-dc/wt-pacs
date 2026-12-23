# Reconnect first or move first: every way a session ends or its path changes, weighted by how often it happens

*2026-12-23. **Theory on sources and on numbers already on file; nothing was built or run.** The owner, 2026-12-23: the
cases that need a reconnect whatever else is built weigh only as much as they happen; if together they weigh little,
moving the connection may be the right thing to build first, since it serves the common case. The earlier choice
([`first-version.md`](first-version.md), reconnect with make-before-break) is one of the two candidates here, not the
default. Read before its push by an advocate for each order, sessions that wrote none of it (§6). Marks as in
[`first-version.md`](first-version.md): *NM* [`native-migration.md`](native-migration.md), *SD*
`claude/switch-best-designs:docs/transport/evidence/switch-designs.md` at `5b6df4623`, *CD*
[`candidate-discovery.md`](candidate-discovery.md), *FV* [`first-version.md`](first-version.md). Labels: **source**
(quoted verbatim, fetched 2026-12-23, the first 12 hex digits of the fetched file's sha256), **measured**, **derived**,
**theory**, **not known**.*

**The answer in short.**

1. **The cases that need a reconnect weigh the same in both orders, so their frequency cannot choose the order.** Both
   orders build the same reconnect for them in their first step: move first is "the move with the plainest reconnect
   behind it", and that reconnect must still dial on a server's close, on the return from a long absence, on a network
   that cannot reach the server's address, and on a silence. How often they happen decides how good that reconnect must
   be, which is the same work either way (§4, *derived*).
2. **Where the orders differ, a network switch with a frame owed, the reader's wait ties**: the move against
   make-before-break is −0.12 to +0.11 s a wait (*SD* §4), +0.010 s a wait and +0.003 s per reading hour at the default
   weights (§4, *derived*), under the client's 0.1 s "instant" line. Each first step has four parts beyond a plain
   reconnect (make-before-break) or three (the move), and each puts a second path through every test.
3. **So the order is a tie in theory at the fixtures**, and it flips on three things the owner can see (§5): the link
   and the frame (below about 5 Mbit/s for a 607 kB frame the move's kept half-frame passes 0.1 s a wait on average, to
   move first); a server behind more than one address or a balancer that routes by address and port (to reconnect
   first: a move cannot reach it); and a move into a network that cannot reach the server's address left to the
   silence rule instead of checked (to reconnect first: 3 s a wait).
4. **The check asked first**, whether a change of address family comes *with* the common case: it does, on some
   pairs of networks (§0), but it is a move case or a reconnect case by **our own choice of which server address the
   client dials**, and a check of the new network before moving costs one rule.

## 0. The check first: does a change of address family come with the common case?

The common case is Wi-Fi to mobile and back (§2). Whether it also changes the address family depends on the two
networks and on the server address the client dialled:

* **Address-family shares vary by country from almost none to most.** APNIC's per-country "Capable" share of IPv6:
  `['US', {v: 70.30 …}]`, `['DE', {v: 73.19 …}]`, `['FR', {v: 86.09 …}]`, `['ES', {v: 13.77 …}]`, `['CU', {v: 0.04 …}]`
  (`stats.labs.apnic.net/ipv6`, `a94247844778`, *source*). These mix fixed and mobile users; the share of home Wi-Fi
  networks that are IPv4 only, and of mobile networks that are IPv6 only, is **not known** here per country.
* **Mobile networks that give IPv6 alone exist at scale.** "Case Study: T-Mobile US Goes IPv6-only Using 464XLAT" …
  "After launching this solution on 8 million phones T-Mobile has seen 27% of all traffic on these phones be native IPv6"
  (Internet Society, 13 June 2014, `fc57cc086659`, *source*, dated). Apple: "enterprise and cellular providers are
  increasingly deploying IPv6 DNS64 and NAT64 networks. A DNS64/NAT64 network is an IPv6-only network that continues to
  provide access to IPv4 content through translation." (*Supporting IPv6 DNS64/NAT64 Networks*, `ea0ea694c30f`, *source*).
* **What NAT64 or 464XLAT leaves an app's socket.** RFC 6877 §6.1 (`8cf48d869481`, *source*): "For the cases of
  connecting to an IPv4 literal or IPv4 socket that require IPv4 connectivity, the CLAT function on the UE provides a
  private IPv4 address and IPv4 default route on the host for the applications to reference and bind to." Android ships
  a CLAT (`clatd`, AOSP Connectivity, *source* by the commit's title, not read further). Apple's guide tells apps to
  resolve an IPv4 literal through `getaddrinfo`: "If the current network interface doesn't support IPv4, but supports
  IPv6, NAT64, and DNS64, performing this task will result in a synthesized IPv6 address." (`ea0ea694c30f`, *source*);
  whether current iOS runs a CLAT for a raw UDP socket is **not read** (*not known*).
* **What QUIC allows.** RFC 9000 §9 (`f88aae47f8b1`, *source*): "This document limits migration of connections to new
  client addresses, except as described in Section 9.6. Clients are responsible for initiating all migrations." A move
  keeps the server's address, so it serves only where the new network reaches that address.

**Theory, by pair** (the client dialled the server's address in the family shown; the server has both an IPv4 and an
IPv6 address):

| left on | dialled | arrives on | the move | label |
| --- | --- | --- | --- | --- |
| Wi-Fi, IPv4 only | IPv4 | mobile dual stack | serves | *theory* |
| Wi-Fi, IPv4 only | IPv4 | mobile IPv6 only + CLAT (Android) | serves through the CLAT: the server sees the carrier's NAT64 address | *theory* on RFC 6877 |
| Wi-Fi, IPv4 only | IPv4 | mobile IPv6 only, no CLAT for the socket (iOS: not read) | **cannot**: no IPv4 route; the synthesized IPv6 address is another server address | *theory* |
| Wi-Fi, dual stack | IPv6 | mobile IPv4 only | **cannot** | *theory* |
| Wi-Fi, dual stack | IPv4 | any network that reaches IPv4 (CLAT included) | serves | *theory* |
| any | either | a network whose family the server lacks | **cannot** | RFC 9000 §9 |

So **yes, the family change can come with the common case**, on the two "cannot" pairs that a common home and a common
carrier make. Two choices of ours shrink it: dial the server's **IPv4** address while the network reaches IPv4
(CLAT included), which removes the dual-stack-to-IPv4-only pair; and **check the new network before moving**
(Android's `LinkProperties`: its routes and `getNat64Prefix()`, *FV* §1; Apple's path: `supportsIPv4`, *not read*
here), which turns every remaining "cannot" into an at-once dial instead of a move that fails silently. Its rate is
the weight `family_unreachable` (§4), **not known**: what would tell us is a count, per switch, of the old and new
network's families, which no record holds today (§2).

## 1. Every way a session ends or its path changes

| case | what changes | the system's word to the app | label |
| --- | --- | --- | --- |
| Wi-Fi lost (abrupt) | the network; the address | Android `onAvailable(mobile)` / `onLost(Wi-Fi)`; Apple a path update (*FV* §1) | *source* |
| Wi-Fi fading | the network, after a warning | `onLosing` "is not guaranteed to be called before NetworkCallback.onLost" (*NM* §1); Apple `betterPathUpdateHandler` | *source* |
| Wi-Fi back | the network; the old lives `L` = 1.70–2.08 s | `onAvailable(Wi-Fi)` | *source*, `L` *measured* (*SD* §1) |
| between access points, the same subnet | nothing the connection sees, unless the gap is long | none | *theory* |
| between access points, a new subnet; a renewed lease; an IPv6 address rotated | the address on the same network | `onLinkPropertiesChanged` (*FV* §1) | *source* |
| a carrier's NAT rebinding | the public address or port, unseen by the phone | none | RFC 9308 §3.2, below |
| IPv4 to IPv6 and back | the family (§0) | as Wi-Fi lost or a new address | *theory* |
| a VPN turned on or off | the default network and the source address; whether a socket bound to the old network stays outside the tunnel: **not read** | `onAvailable` for the VPN's network | *theory* |
| the screen locked; the app away seconds, minutes, hours | the app suspended or frozen; on return, maybe no connection | iOS: "That method has five seconds to perform any tasks and return. Shortly after that method returns, the system puts your app into the suspended state."; Android 14+: "App processes in the cached state are frozen 10 seconds after entering the cached state." (*FV* §1) | *source* |
| a socket the system reclaimed (iOS) | the socket closed under a suspended app | none until a call fails: "while the app is suspended the system may choose to reclaim resources out from underneath a network socket used by the app, thereby closing the network connection represented by that socket." … "The exact circumstances under which the system might reclaim a socket's resources are purposely not documented" (TN2277, `c2ea6e27f7a2`, *source*, 2011) | *source* |
| a server restarted | every session closed: `endpoint.close(STOPPING…, b"server stopping")`, then up to 250 ms (`server/src/transport/server.rs:150–151`) | the close, if it arrives; a crash sends nothing (*FV* §1) | *source* |
| a balancer or a host changed | the server's address or the instance holding the state | none | RFC 9308 §3.2, below |
| the idle timeout | the connection, after 30 s with nothing sent (quinn's default; this server sets none, `server/src/transport/tuning.rs:87–88`) | the client's own quinn closes it | *source* |

RFC 9308 §3.2 (`ebe07ab0c29b`, *source*): "According to a 2010 study ([Hatonen10]), UDP applications can assume that
any NAT binding or other state entry can expire after just thirty seconds of inactivity." … "Some QUIC connections
might not be robust to NAT rebinding because the routing infrastructure (in particular, load balancers) uses the
address/port 4-tuple to direct traffic."

## 2. How often

| case | how often | label | what would tell us |
| --- | --- | --- | --- |
| Wi-Fi ↔ mobile | "auto switch occurred on average 2.53 times per hour", 89 Android users, up to 10 days (Hyun et al., *Measuring auto switch between Wi-Fi and mobile data networks in an urban area*, CNSM 2016) | **secondary**: the abstract's figure as indexed by a search; the full text was refused (HTTP 403, a challenge page), so the sentence is not quoted from the paper and its hours are all hours, not reading hours | the switch count per visit (below) |
| of those, abrupt against fading | **not known** | — | `onLosing` before `onLost`, counted by the app |
| a frame owed and not held at a switch (`owed`) | **not known**; *nearby* covers every switch once filled on the fixtures (*FV* §2), so it is the share of switches in a series' first seconds or during a jump | *theory* | the visit record's frames and presses with times |
| a new address, the same network | **not known** | — | — |
| a carrier's NAT rebinding | after 30 s idle at the earliest (RFC 9308, above); while the viewer asks, none from a timeout | *source*, *theory* | — |
| the family changing with the switch (`family_unreachable`) | **not known**; possible on the pairs of §0 | *theory* | the old and new network's families per switch |
| a VPN turned on mid-session | **not known** | — | — |
| the app away over 30 s | **not known**; every absence past the idle timeout ends the connection whatever is built (*FV* §1) | *theory* | time hidden before each return |
| a socket reclaimed (iOS) | "purposely not documented" (TN2277) | *source* | — |
| the idle timeout in the foreground | every reading pause over 30 s with nothing owed | *theory* | gaps between presses |
| a server restart | **ours**: one at each certificate renewal, "an event every 60 days or so" (`deploy/README.md` §Renewal), each deploy, and each crash; the development certificate's timed restart, `RESTART_AFTER` 9 days (`deploy/compose.yml`), is not a supplied certificate's; the deploy cadence is not decided (the release branch took 126 first-parent commits in the 30 days to 2026-12-23, the lab's rate, not a deployment's) | *source*, *derived* | the deploy log |
| a balancer or host changed | **ours**: none today, one server on one address | *source* | — |

**Whether a deploy could let sessions finish** (*theory*): the server closes every session with `STOPPING` and the
client re-dials at once (*FV* §1), one dial, `2R`, which *nearby* hides once filled. Letting sessions finish would need
the old process to keep its connections while the new one takes the port, which with one UDP socket per address means
steering packets by connection ID between processes: more than the one dial it saves. Nothing is to be done.

**The visit record holds none of these.** Its fields (`docs/client/evidence/what-a-load-report-sends.md` §Fields on
`claude/release-v0`) are the load, the frames, the fill, presses and errors: no switch, no re-dial, no time hidden. A
browser cannot see most of them (`navigator.connection` is Chromium's alone, *theory*); a native client hears every
switch from the system. The counts that would set the weights belong in the native client's own record when it is
built (*theory*); no row is appended for the browser's.

## 3. Each case: what a move does, what a reconnect does, the reader's wait

`R_c`, `R_w` the round trip on mobile, on Wi-Fi; `X(B)` a transfer of `B` bytes from a fresh window; `ΔX` the half of a
frame a move keeps (*SD* §1). Waits for a frame owed and not held; with *nearby* holding it, 0 for every design.

| case | the move | a reconnect (*FV*) | the wait, move − reconnect | what must be built to be safe |
| --- | --- | --- | --- | --- |
| Wi-Fi lost | works, on the signal: `S_b + D_os + 2R_c + X(f)` for a half-received frame, `[2R_c, 3R_c] + X(F)` after `S_b + D_os` for an ask lost | dial at the signal: `S_b + D_os + 2R_c + X(F)` | −0.12 to +0.11 s (*SD* §4) | move: the check of §0, a failed move to a dial; reconnect: the dial, asks re-asked |
| Wi-Fi fading | works at the warning or the loss; takes the lossy path's retransmissions along | dial beside the living session | −0.12 s and a loss recovery, to +0.11 s (*SD* §4) | as above; make-before-break's two connections for the reconnect |
| Wi-Fi back | works; the packets in flight still arrive over mobile (*SD* §4, emulated) | make-before-break: the old finishes, new asks on Wi-Fi | about 0, ±`R_w` (*SD* §4) | the move: nothing more; the reconnect: two connections, ask ownership, first copy wins |
| a new address, the same network; a carrier's rebinding | passive in both: quinn's server moves the connection at the client's next packet (*NM* §2) | the same | 0 | nothing in either |
| the family changes, unreachable (§0) | **cannot**: noticed at once if checked; else a send error at once or, without one, the silence rule, 3 s | dial at once in the new family | 0 if checked; +3 s if left to silence (*theory*) | the move: the check |
| a VPN on | works if the tunnel carries UDP and the socket is moved into it (*theory*, not read) | dial on the VPN's network | a tie (*theory*) | the same signal in both |
| the radio lost and back within 30 s, the address kept | the kept connection resumes | the kept connection resumes (*FV* §1) | 0 | nothing in either |
| the app away under 30 s with a switch | works on return if the system's word comes | dial on return | as Wi-Fi lost | the same |
| the app away over 30 s; a socket reclaimed; the idle timeout | **impossible**: the connection is gone | dial on return, or at the next ask | 0: both dial | the same return check in both |
| a server restart (close or crash) | **impossible** | dial at once on the close; the silence rule after a crash | 0 | the same |
| a balancer by address and port; a second host | **fails**: packets from the new address reach another instance (RFC 9308 §3.2) | dial | the move's failure, left to silence: +3 s (*theory*) | a balancer by connection ID, or one address |

## 4. The two orders compared

**Move first** builds the move with the plainest reconnect behind it; **reconnect first** builds *FV*'s version
(make-before-break) and the move later, if ever. Both have six parts in common (*FV* §3, *derived* by reading it): the
system's signal, the socket bound to its network, the dial with its retries, asks re-asked on a new connection, the
silence rule, and the return check (time away on the boot clock against the idle timeout).

| | move first | reconnect first |
| --- | --- | --- |
| parts beyond the six | rebind on the signal, the reachability check (§0), a failed move to a dial: **3** | two connections at most, ask ownership with `maxMsToLive`, the first copy wins, the old closed from the new socket: **4** |
| paths through every test | two: move, dial | two: beside, replace |
| what it pins | the server on one address, or a balancer by connection ID | nothing |
| the second step | make-before-break, if wanted: nothing thrown away | the move, if the trial of *FV* §5 brings it back: make-before-break kept for silence and fading, nothing thrown away |
| cases served after the first step | all: the move where it can, the dial elsewhere | all: the dial |

**Weighted** (`switch_cases.py`, *derived*; every weight on its command line, `name=value`). The default weights: 2.53
switches an hour (*secondary*, all hours, so an upper bound for reading hours), half of them losses and half returns,
`owed` 0.1 (**not known**: an assumption, not a measurement), half of the owed frames half received, a 607 kB frame at
30 Mbit/s, `R_c` 80 ms, `R_w` 40 ms, `S_b` 0.15 s, `D_os` 0.10 s (no row), no unreachable family:

```
half a frame kept by a move (delta X): 0.081 s
plain reconnect    parts  6  Wi-Fi lost 0.588 s  Wi-Fi back 0.358 s  per reading hour 0.120 s
make-before-break  parts 10  Wi-Fi lost 0.588 s  Wi-Fi back 0.000 s  per reading hour 0.074 s
move               parts  9  Wi-Fi lost 0.567 s  Wi-Fi back 0.000 s  per reading hour 0.072 s
move saves +0.003 s per reading hour, +0.010 s per wait, against make-before-break: a tie
```

The whole switch costs the reader under 0.12 s per reading hour in any of the three at these weights; the two
candidates differ by 0.003 s.

## 5. Where the answer flips

Each line names the weight, the value where it flips, and the direction (*derived* from `switch_cases.py` unless marked):

* **The link and the frame** (`rate_mbps`, `frame_kb`): per wait, the move's mean saving passes 0.1 s at about 5 Mbit/s
  for 607 kB (+0.111 s; +0.051 at 10, +0.020 at 20). For a half-received frame alone, `ΔX` passes 0.1 s below about
  24 Mbit/s for 607 kB (*SD* §1's terms). To **move first**, unless the owner takes an ask by offset on the reconnect,
  which buys the same `ΔX` (*SD* §3).
* **The family left unchecked** (`family_unreachable`, `family_checked=0`): at 10 % of switches, −0.29 s a wait. To
  **reconnect first**, or to the check of §0, which removes it.
* **The topology** (not a weight): a server on more than one address, or behind a balancer by address and port, takes
  the move away (RFC 9308 §3.2). To **reconnect first**.
* **Make-before-break dropped** (the plain reconnect, six parts): Wi-Fi back costs 0.36 s a wait at the defaults, 0.046 s
  per reading hour; under the instant line per hour, over it per wait. The simplest of the three, and the one to choose
  if Wi-Fi's return with a frame owed is rare enough.
* **The reconnect-only cases** (away over 30 s, restarts, reclaimed sockets, the idle timeout): **no flip at any rate**,
  since both orders dial the same way there (§4).
* **A credential that cannot be presented again**, or a reader switching more than eight times in 30 s from one address
  (a Retry, *SD* §3): to **move first** (*theory*; neither is today's server).

## 6. The advocates' reading

*Pending: one session for each order reads this page before its push; their findings are applied in place.*

## Fixtures and limits

* Nothing built or run. Every wait is *derived* from *SD* §1's terms: one Android phone's `S` and `L`, the server's first
  round-trip samples, frame sizes of the fixtures `usb_cine` and `dbts_a1`.
* The switch rate is one 2016 Android study's abstract, all hours, one urban area; no rate of switches while reading,
  of owed frames at a switch, or of family changes exists here.
* iOS: whether a raw UDP socket reaches IPv4 through a CLAT on an IPv6-only network is not read; no Apple device.
* The VPN case is not read on either system.

## For the owner, in plain words

You asked whether the rare cases that always need a reconnect weigh so little that moving the connection should come
first. They do not choose the order at all: whichever comes first, the app must still reconnect after a server
restart, after being away more than half a minute, and on a network that cannot reach the server, and that reconnect
is the same piece of work in both orders. What the two orders treat differently is the common case, switching between
Wi-Fi and mobile data while a picture is still coming, and there theory gives the reader the same wait within about a
tenth of a second either way; spread over an hour of reading it is a few thousandths of a second. The two first steps
are about the same size: the move needs three new pieces and a promise that the server stays at one address; the
version you chose needs four pieces and promises nothing. A change between IPv4 and IPv6 can indeed happen in the
common case, on some home and carrier pairs, but if the app checks the new network before moving it simply reconnects
there, at no extra wait. So the order is a tie at our pictures and links; move first wins only on slow links with large
pictures, and reconnect first wins if the server may ever sit behind several addresses. The numbers that would settle
it are how often readers switch networks, how often a picture is still on its way at that moment, and how often the
family changes; no record holds them yet, and the native app would be the place to count them.
