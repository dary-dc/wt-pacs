# A client that never calls `rebind` loses its network: what decides whether its connection goes on, and how soon?

*2026-12-31. Lab only: [`lab/migration/`](../../../lab/migration/README.md) §The second table, one cloud container,
veth links, quinn 0.11.11 / quinn-proto 0.11.19 as the release locks them, a debug build. Behaviour, not a phone's times.
Builds on that README's first table (a wildcard-bound quinn client moves to the other link without `Endpoint::rebind`).
Labels: **source** (a pinned file or a standard, quoted verbatim, fetched 2026-12-31), **theory**, **derived**,
**measured**. What exists beside it: the switch client that moves with `rebind` and reconnects,
[`lab/switch-client/`](../../../lab/switch-client/README.md), and its emulated arms,
[`../../native/evidence/migration-arms-emulated.md`](../../native/evidence/migration-arms-emulated.md).*

**The answer (scope: the fixture above).** The expected answer holds: the connection goes on at the client's next packet
sent once a route exists, if its idle limit has not passed first (*measured*, every case below 5 of 5). What decides
*how soon* is what the client has to send. A client that writes moves within its next write (6–12 ms here). A client
that only reads has nothing of its own to send: it moves at once only if it owes an acknowledgement at the cut
(13 to 26 cuts of 40 by the traffic's spacing, 40 of 40 on a full-speed download), and otherwise at its keep-alive, or
never if it has none. A keep-alive that fires into the gap is not lost: quinn sends it again at doubling intervals, so
the move comes at the first of those after the return (22–382 ms after it here). A TCP connection sends nothing at all
over the new link: its source address is gone, the kernel finds no route, and it keeps trying until it times out.

## 1. The question and the expected answer

*Expected, to be tried and not assumed:* the connection goes on when the client sends its next packet, if by then a
route exists and the idle limit has not passed. It decides what a client of ours must set (a keep-alive, and how long)
and how long a reader waits.

## 2. A client that only receives: theory and predictions (*theory*, pushed 2026-12-31 before any run)

A client that sends nothing of its own moves only when it sends something the server sees from the new address. With no
keep-alive, the only thing it sends unprompted is an acknowledgement it still owes, or a flow-control update.
*Corrected 2026-12-31, after the run, of one citation only:* a flow-control update is resent when its packet is lost
(RFC 9000 §13.3: "An updated value is sent in a MAX_DATA frame if the packet containing the most recently sent
MAX_DATA frame is declared lost or when the endpoint decides to update the limit."); RFC 9002 §6.2 is the probe timeout that sends any unacknowledged ack-eliciting packet's probes.

*Source, quinn-proto 0.11.19:* the `ack_eliciting_threshold` in force is 1 (`PendingAcks::new`, `connection/spaces.rs:651`; *corrected
2026-12-31*: the first version cited `config/transport.rs:546`, the same value as the ACK-frequency extension's default), and an immediate
ACK is required once the ack-eliciting packets since the last ACK *exceed* it
(`connection/spaces.rs:719–721`), that is, at the second; a lone one arms the `max_ack_delay` timer
(`:727–730`), 25 ms by default (`transport_parameters.rs:60`).

So an ACK is owed from a lone packet's arrival until the next packet or 25 ms, whichever is first. A cut that finds one
owed moves the client within about 25 ms; a cut that finds none leaves it silent until its idle limit. If the cut falls
at a moment spread evenly over the spacing between the server's single packets, the share that move is the share of
time an ACK is owed:

| server's packets | ACK owed | predicted share of 40 cuts that move |
| --- | --- | --- |
| one each 10 ms | half the time (after the odd packet, 10 ms) | 1/2, 20 of 40 |
| one each 50 ms | 25 ms of each 50 | 1/2, 20 of 40 |
| one each 100 ms | 25 ms of each 100 | 1/4, 10 of 40 |
| a download at full speed | almost always; flow-control updates are owed too, and an unanswered one is sent again | close to 40 of 40 |

The share is a property of the traffic, not of quinn: any stack that delays its ACKs has such a window; its size is
its ACK delay and its threshold.


## 3. A client that only receives: results (*measured*, 2026-12-31)

`receives-10`, `-50`, `-100`, `-full` in `lab/migration/`: the client writes only its first number and has no keep-alive;
`wifi` is deleted at 40 offsets spread evenly over the server's spacing (k/40 of it), in four rounds of ten, the four
cases side by side in each (40 runs at once). The offset counts from the client's `connected` line, found by a 50 ms
poll, not from the server's sends, so the cut's phase in the spacing is in effect random, as the binomial deviations
below assume. Raw rows: `lab/migration/rows/2026-12-31-receives.txt`.

| server's packets | moved, of 40 | predicted | its move, after the cut's start |
| --- | --- | --- | --- |
| one each 10 ms | 26 (65%) | 20 | 32–92 ms |
| one each 50 ms | 26 (65%) | 20 | 30–110 ms |
| one each 100 ms | 13 (33%) | 10 | 76–152 ms |
| full speed | 40 (100%) | about 40 | 6–88 ms |

Every run that did not move timed out, 3 s after the cut. **What the prediction missed:** the full-speed case and the
direction are as predicted; the three spaced cases moved more often than the share of time an ACK is owed, by 6, 6 and
3 of 40. Alone each is within two standard deviations of its prediction (binomial, 40 draws: ±3.2 at 1/2, ±2.7 at
1/4); together, 65 moves where 50 were predicted is 2.9 standard deviations over (one is 5.2 moves). The 50 and 100 ms shares fit an owed window about
7.5 ms longer than 25 ms after each lone packet (*derived* from the shares: (25 + 7.5)/50 = 0.65, (25 + 7.5)/100 =
0.325); the 10 ms share is one sample of 40, given no fit. Untested candidates: the
ACK leaving late in a debug build with 80 processes at once, its timer or its sending. Neither changes the
answer: a reader that moves at once does so by luck of the moment, between a quarter and two thirds of the time here
for spaced traffic.

The share is a property of the traffic, not of quinn: any stack that delays acknowledgements has the window, sized by
its delay and its threshold; quinn's are the defaults quoted in §2. A reader in the middle of a download owes one almost
always, so a reader is most exposed when it is idle, between asks.

## 4. Losing the network for a while (*measured*, 2026-12-31)

`lab/migration/rows/2026-12-31.txt`, 5 runs a case, 30 at once; idle limit 3 s on both ends. The longest wait is the
longest time between two of the stream's numbers, the server's reading or the client's, whichever is longer.

| case | expected (the brief) | seen, 5 of 5 |
| --- | --- | --- |
| no network for 1 s, then `lte` (`gap-short`), the client writing every 10 ms | moves on the first packet sent after `lte` is up | moved 6–12 ms after `lte`'s route came back: the client's next write; the longest wait 1.05–1.07 s, every number in order |
| no network for 4 s (`gap-long`), over the idle limit | closed before `lte` is up | timed out 3.00–3.03 s after the cut, 1.02–1.06 s before `lte` came back |
| no network for 2 s (`gap-reader`), the client only reading, keep-alive 1.5 s | a keep-alive, or a probe whose interval has been doubling | moved 22–382 ms after the return, by a probe: in one run traced with qlog, the PING left about 1.5 s after the last packet received, into the gap, then probe pairs at +33, +66, +131, +260 and +517 ms, the last after the return and the move with it (`rows/2026-12-31-gap-reader-qlog.txt`) |
| the route moves to `lte`, `wifi` stays up (`route-moves`) | moves, no number late | moved 6–14 ms after the route went; the longest wait 13–17 ms either way, as in a run with no cut |
| `wifi` goes for 1 s and comes back with the same address (`same-address`) | goes on with no new address | the same address throughout, the longest wait 1.02–1.03 s, every number in order: it survived; it did not move |
| a TCP connection across the same loss of `wifi` (`tcp`) | one SYN; the same bytes sent again from the old address over `lte`, at growing intervals, never answered | one connection opened (`TcpActiveOpens` 1, `TcpPassiveOpens` 1); **nothing sent over `lte`**: the server's `lte` received 0 packets, the client's `TcpRetransSegs` 0, its `IpOutNoRoutes` 698–711 in 7 s, its socket's `backoff` 5 |
| `moves`, over IPv6 | as over IPv4 | **not run**: this container's kernel has no IPv6 (`/proc/sys/net/ipv6` absent; adding `fd00:9::1/128` answers `RTNETLINK answers: Operation not supported`). The case is in the program and the script; a host with IPv6 runs it with `./run.sh moves-ipv6` |

One mutant per case, 3 runs each, fails every run (`rows/2026-12-31-mutants.txt`): `lte` never back, a 1 s gap for
`gap-long`, no keep-alive for `gap-reader`, `lte` gone 0.6 s as the route moves, `lte` left up for `same-address` (it
moves to `lte`, and in one run back to `wifi` when `wifi` returns), `wifi` never cut for `tcp`.

**TCP, what the brief's expectation missed** (*corrected 2026-12-31, after a blind review: the first version said the
retransmissions were made and refused in `__ip_queue_xmit`, counted in `IpOutNoRoutes`; they are refused earlier, and
counted nowhere*). Nothing leaves over `lte`: the socket keeps its source address, 10.1.0.2, which no interface holds
after the cut, and the kernel refuses a route for a source it does not hold. *Source*, Linux v6.18 (`net/ipv4/route.c`,
sha256 `1d27c1cd8ee7…`, `ip_route_output_key_hash_rcu`):

> `rth = ERR_PTR(-ENETUNREACH);` … `if (!(fl4->flowi4_flags & FLOWI_FLAG_ANYSRC)) {` /
> `/* It is equivalent to inet_addr_type(saddr) == RTN_LOCAL */` / `if (!__ip_dev_find(net, fl4->saddr, false))` /
> `goto out;`

Two paths reach that check. A retransmission asks for its route before it is sent, in `__tcp_retransmit_skb`
(`net/ipv4/tcp_output.c:3522`, sha256 `95ee852e925b…`):

> `if (inet_csk(sk)->icsk_af_ops->rebuild_header(sk)) {` / `err = -EHOSTUNREACH; /* Routing failure or similar. */`

`inet_sk_rebuild_header` (`net/ipv4/af_inet.c`, sha256 `50fa460424fb…`) calls `ip_route_output_flow` and, on failure,
only records a soft error (`WRITE_ONCE(sk->sk_err_soft, -err);`): no counter moves, and the retransmissions' count,
`TCP_ADD_STATS(sock_net(sk), TCP_MIB_RETRANSSEGS, segs);` (`:3580`), is not reached, hence `TcpRetransSegs` 0. The
client's new writes are refused in `__ip_queue_xmit` (`net/ipv4/ip_output.c`, sha256 `3d74fc3ec79d…`: "If this fails,
retransmit mechanism of transport layer will keep trying until route appears or the connection times itself out."),
which counts them: `IP_INC_STATS(net, IPSTATS_MIB_OUTNOROUTES);`. So `IpOutNoRoutes` 698–711 in 7 s, about one per
10 ms write, counts the new segments, not retransmissions (*derived* from the count and the write interval). `backoff`
5 is the retransmission timer's (`net/ipv4/tcp_timer.c`, `tcp_retransmit_timer`: `icsk->icsk_backoff++;`) in the
2 runs of 5 where `ss` shows a segment unacknowledged at the cut (`unacked:1 lost:1`), and the zero-window probe
timer's (`tcp_send_probe0`, `tcp_output.c:4576`: `icsk->icsk_backoff++;`) in the 3 with none, where nothing was
retransmitted at all.

*Where the address stays on the host* (`wifi` set down instead of deleted, back up after 1 s; *measured* by a review's
rerun on another container, 3 runs, `rows/2026-12-31-tcp-address-kept.txt`): the server's `lte` received 5 packets
after the cut, the client's `TcpRetransSegs` 2–3, `IpOutNoRoutes` 0; the connection went on over `wifi` once it was
back. So retransmissions from the old address (the socket's only source, *derived*) leave over `lte` when the address
is kept, as the brief expected; whether any was answered was not read. Either
way TCP has no way to change the connection's address: a TCP client reconnects.

## 5. Can the stream's numbers be trusted as a move's proof? Packet numbers beside them (*measured*, *source*)

*Source*, RFC 9000 (<https://www.rfc-editor.org/rfc/rfc9000.txt>), on streams, §2: "Streams in QUIC provide a
lightweight, ordered byte-stream abstraction to an application." §2.2: "Endpoints MUST be able to deliver stream data
to an application as an ordered byte stream." On packet numbers, §12.3: "Packet numbers in each space start at packet
number 0. Subsequent packets sent in the same packet number space MUST increase the packet number by at least one."
And: "A QUIC endpoint MUST NOT reuse a packet number within the same packet number space in one connection."

*Measured* (quinn's `qlog` feature, a non-default build; `lab/migration/rows/2026-12-31-qlog.txt`, raw files beside it):

| run | 1-RTT packet numbers the server received | the stream's numbers |
| --- | --- | --- |
| `moves` | one connection, 0..326, no restart across the move (at about 2.11 s, its stream numbers 205–207); 14, 106 and 230 missing, never sent: quinn skips a number now and then against optimistic-ACK attacks (*source*, `connection/spaces.rs:833–848`) | 0..307, in order, 102 after the move |
| `reconnects` | two connections: 0..220, then 0..114 | 0..205, then 0 again: 0..101 |

**What each proves.** The stream's numbers in order across the change prove that no byte was lost or repeated *for the
application* (§2.2 makes the stack deliver them so); they do not prove one connection: a reconnecting application that
resumed its numbers where it stopped would look the same. Packet numbers that go on without restarting prove the same
packet number space, that is, one connection (§12.3: "start at packet number 0", never reused in one connection); they
do not prove the application's data arrived, and since a sender may skip numbers, a gap in them is not a loss. Neither
alone separates a move from a resumed reconnect without counting handshakes; the lab's proof is the three facts read
together (one handshake, a new address, the stream's numbers neither skipping nor restarting), and the packet numbers
agree with it in both runs.

## 6. What it means for a client of ours

*Derived from §3–§4, scope as above.* A native client that leaves its socket on the wildcard address needs no `rebind`
to move, but a reader must give itself something to send: a keep-alive under the server's idle limit. Its interval is
the longest a reader waits after a network change when it owes nothing (here 1.5 s after the last packet received);
if the keep-alive fires while there is no network, the wait stretches to the next doubling probe after the network
returns, up to about the probe interval reached by then. Shorter keep-alives shorten both, at the cost of a packet per
interval while idle. All of this supposes the first packets on the new network arrive; §8 is when they do not. The idle limit bounds the gap a connection survives: here 3 s; quinn's default 30 s. TCP has no
such path: it reconnects. *How it serves the value statement:* a reader that changes network keeps its connection and
its place, its wait bounded by a number we choose, instead of a re-dial. On these links the link binds, not the decode:
nothing here decodes.

## 7. Limits, each with how it was found

* One container, veth, no loss and no delay, a debug build, up to 80 processes at once: times are this machine's, not a
  phone's or a radio's (the fixture, as the first table's).
* IPv6 not run: the kernel has none (§4, found by the first `moves-ipv6` run).
* The cut is an `ip` command; its start is the time counted from, so every time includes the command's own (found when
  the cut's time taken after the command came after the move). The return's time is taken after its commands, so "after
  the return" counts from their end (a review's rerun saw −1 ms once).
* The server sees a move at its send tick, 10 ms, or the receiver's spacing (`lab/migration/src/main.rs`).
* The receive-only shares exceed their prediction; the cause is untested (§3).
* *Corrected 2026-12-31:* TCP with the address kept on the host, untried at first, is now measured by a review's rerun
  (§4).
* Android's routing (per-network sockets, its own rules) and a NAT are not modelled (as the first table's README says).

## 8. A scenario to consider: the old network is off and the first packets on the new one are lost

*2026-12-31. Recorded for a later decision; nothing is decided here. Predictions written before any run (the table's
middle column: the writers' and the control's rows as the simulation was asked for, the readers' from this section's
first table at `1212f04673`, both lightly reworded; corrected, it said "kept as written"). Simulated the same day, then
rerun after a review the same day with the moves counted from quinn's log; `lab/migration/` §The third table. Raw rows:
the first runs [`rows/2026-12-31-first-packets-lost.txt`](../../../lab/migration/rows/2026-12-31-first-packets-lost.txt), the rerun
[`rows/2026-12-31-first-packets-lost-fix.txt`](../../../lab/migration/rows/2026-12-31-first-packets-lost-fix.txt) and
[`rows/2026-12-31-first-packets-lost-keep-alive-100.txt`](../../../lab/migration/rows/2026-12-31-first-packets-lost-keep-alive-100.txt), the
mutants [`rows/2026-12-31-first-packets-lost-mutants.txt`](../../../lab/migration/rows/2026-12-31-first-packets-lost-mutants.txt) and
[`rows/2026-12-31-first-packets-lost-fix-mutants.txt`](../../../lab/migration/rows/2026-12-31-first-packets-lost-fix-mutants.txt).*

**What to take from it.** With the old network off, a client that keeps sending is probably the only guarantee that the
connection moves and so survives. Two reasons: the server learns the new address only from a packet the client sends
(§2), and one such packet may not be enough, as below. The simulations agree (*measured*, scope below): every client
that went on sending after its first flight was lost moved again; the one that had nothing more to send was lost.

**How a move is undone** (*source*, quinn-proto 0.11.19, `connection/mod.rs`; 0.11.14 has the same code at other lines,
`:3088`, `:3222`, `:1202`, `paths.rs:154`; corrected, it said "the same lines").
1. The client's first packet from the new address starts the move ("migration initiated", `migrate`, `:3064`). The
   server sends that address a PATH_CHALLENGE and sets a timer of three times the larger of the new path's and the
   previous path's probe timeout (`3 * cmp::max(self.pto(SpaceId::Data), prev_pto)`, `:3101`; corrected, it said "three
   probe timeouts"): about 3.07 s here, the new path having no round trip measured yet and the previous one's (veth)
   being smaller (*derived*: 3 × (0.333 + 4 × 0.1665 + 0.025) s).
2. Every later packet to that address would repeat the challenge ("Transmit challenges with every outgoing frame on an
   unvalidated path", `:3238`), but until the address is proven the server may send it only "three times the amount of
   data received from that address" (RFC 9000 §8). The challenge is padded to a full datagram, so a client sending
   small packets leaves the server silent ("blocked by anti-amplification"; the test is
   `self.total_recvd * 3 < self.total_sent + bytes_to_send`, `paths.rs:160`). It counts UDP payload (`total_recvd`,
   `:1147`), and once any budget is left it sends a whole datagram ("If there is any anti-amplification budget left, we
   always allow a full MTU to be sent", `:593–594`).
3. The timer ends: "path validation failed" (`:1223–1229`), and the server goes back to the previous address, which is
   the network that is off.
4. The client's next packet starts the move again, with a new challenge. With no next packet, nothing does.

**Seen once** (*measured*, outside this lab: a phone, a quinn server on 0.11.14, 5 network changes, one of them this;
the rows are not in the repository). The client wrote 4 bytes a second. The server had sent 2,526 bytes, both datagrams
lost, and received 235 in 3 s, where 842 would have let it send again (*derived*, 2,526 / 3). It gave the move up after
3.07 s, moved again at the client's next packet, 0.5 s later, and the messages of those 4 s arrived together. Same
connection, nothing lost.

**The simulation** (*measured*, 2026-12-31). Fixture: one cloud container, Linux 6.18, veth, no delay, a debug build,
quinn 0.11.11 / quinn-proto 0.11.19, the idle limit 30 s on both ends (a 3 s limit, the review's mutant, failed
`lost-keep-alive` in 1 run of 3, not all: in two the keep-alive moved it again first); 25 runs side by side, then more
rounds of the fourth case; the same again in the rerun, and 100 more `lost-keep-alive` in rounds of 20. `wifi` is deleted 2.5 s after the handshake; from just before that, for 2 s, an `nft` rule in the server's
namespace drops everything the server sends over `lte` and counts it, and a second rule counts what it receives there.
The server writes a number each 10 ms; it reads its client's address at that tick, so a move or a return is timed to
10 ms. Whether it moved and whether it gave a move up are counted from quinn's own log ("migration initiated", "path
validation failed"), not from that sample (corrected: the first runs read both at the tick). Behaviour, not a phone's times: no radio, no round trip to speak of, a loss that is total for 2 s and then none.

| client, its first flight on the new network lost | predicted (*theory*) | measured, first runs, 5 each | measured, rerun, quinn's log counted |
| --- | --- | --- | --- |
| writes 4 bytes a second (`lost-writes`) | gives the move up after about 3.07 s, moves again at the client's next packet | 5 of 5 as predicted: moved 30–475 ms after the cut, back 3.07–3.09 s later, moved again 0.36–0.93 s after that (the next write); one connection, every number in order; the reader's longest wait 3.45–4.47 s | 5 of 5: moved 37–493 ms after the cut, back 3.07 s later, again 0.36–0.93 s after; log: 2 moves, 1 given up each; longest wait 3.46–4.48 s |
| the same rate, each write 1,000 bytes (`lost-padded`) | the challenge is repeated at the client's next packet; no wait for the timer | 5 of 5: never given up, one move; but the next packet inside the drop was lost too, so the move was proven at the first write after it; longest wait 2.34–2.47 s | 5 of 5: log: 1 move, none given up; longest wait 2.12–2.45 s |
| only reads, keep-alive 1.5 s (`lost-keep-alive`) | the PING is unanswered and sent again at doubling intervals; the first after the 3.07 s moves it | 5 of 5: moved first by an owed acknowledgement (2 runs, 32–35 ms after the cut) or the keep-alive (3 runs, 1.51 s), back 3.07 s later, moved again 0.93–1.34 s after that; longest wait 4.03–5.63 s | 105 of 105: moved first 29–83 ms after the cut (56 runs) or 1.51–1.55 s (49), back 3.06–3.08 s later, again 0.02–1.50 s after, spread evenly over one keep-alive interval; log: 2 moves, 1 given up each; longest wait 3.12–6.04 s (corrected: the first runs' spread rested on 5) |
| only reads, no keep-alive, moved by an acknowledgement it owed (`lost-owed-ack`) | nothing more to send: the server returns to the dead address and the connection times out | 6 of 15 cuts moved first, and only those count: 6 of 6 as predicted, back 3.07–3.08 s after the move, no answer to any challenge, timed out 30.03–30.04 s after the cut. The other 9 never moved and timed out too | 7 of 10 cuts moved first: 7 of 7 as predicted, log: 1 move, 1 given up; timed out 30.03–30.05 s after the cut. The 3 that stayed: log 0 moves, and the hold counted nothing of the client's arriving (now asserted) |
| writes 4 bytes a second, nothing dropped (`writes-slowly`, the control) | one move, no wait | 5 of 5: one move, never given up, one challenge answered; longest wait 29–477 ms, the time to the client's next packet | 5 of 5: log: 1 move, none given up; longest wait 29–458 ms |

*The drop, counted* (the `nft` rules, IP bytes, in the 2 s after the cut that the hold lasts; not the whole time before
the server could speak again, the move plus 3.07 s and more, which is not counted; corrected, it did not say so). First
runs, then the rerun: in `lost-writes`, `lost-keep-alive` and `lost-owed-ack` the server sent 2 packets, 2,582 bytes
(2,526 of UDP payload, *derived*: 28 bytes of headers each), all dropped, and nothing more: it was blocked, having
received 641–780 and 528–719, 320–521 and 320–637, and 65 bytes (one packet) over `lte`, even in IP bytes under the 842
of payload that would let it send again (*derived*, 2,526 / 3; corrected, it set IP bytes against 861, 2,582 / 3). In
`lost-padded` it sent 6–7 packets, 7,494–8,722 bytes, then 6, 7,494, all dropped, against 2,589–2,841 and 2,650–2,715
received: it kept sending up to its limit. In the control the same rules let 164–210 and 165–210 packets through. So
the first flight, and only the server's packets on `lte` for those 2 s, were lost, and the client's arrived.

*What the prediction missed.* (1) The padded client was not spared a wait: it was spared the 3.07 s timer, but its
next packet fell inside the loss too, so its wait was the loss's length plus the time to its next write. A single large
packet does not lift the limit if it is lost with the rest. (2) What starts the first move was not predicted: in 9 of the
20 runs that moved in the four other cases (15 of 20 in the rerun) the first move came 29–83 ms after the cut, before
any write or keep-alive was due; an acknowledgement the client owed at the cut fits (*inferred* from the timing, not
seen; corrected, it was stated as seen); the outcome did not change. (3) The phone's 0.5 s to the next packet was here
0.36–0.93 s for writes (the next 1 s tick) and 0.02–1.50 s for the keep-alive, spread evenly over one 1.5 s interval in
105 runs (corrected: it said 0.93–1.34 s, "the next doubled probe", from 5 runs; a doubled probe is not shown). (4) One
review run in 70 failed on the old tick sample (given up not seen; wait 3,105 ms). With the log counted, 105 of 105
`lost-keep-alive` runs logged one "path validation failed" and the tick saw every return; that failure did not recur,
so which it was is not shown: a return and a new move inside one 10 ms tick, which the log count cannot miss, or a
validation just before the timer, which it would now fail.

*Each case's mutant* (3 runs each, all fail): nothing dropped (`lost-writes`: never given up), each write one number
(`lost-padded`: given up), no keep-alive (`lost-keep-alive`: timed out), a 1.5 s keep-alive (`lost-owed-ack`: moved
again and read everything), the 2 s dropped (`writes-slowly`: given up). Since the review: the hold dropping what the
server receives over `lte` (`lost-owed-ack`, 5 runs: every run stayed; the three whose client's packet the hold counted
fail, and the batch fails, none having moved), and the log's "path validation failed" not matched (`lost-writes`,
`lost-keep-alive`, 3 runs each: all 6 fail).

**To evaluate for the native client.** It already sends a PING every 15 s (`KEEP_ALIVE`, `client/native/src/transport.rs`),
which keeps an idle session but lets a reader wait up to about 15 s after a change (§6). Options, none chosen; a reader
whose first flight is lost, from these numbers only:

| option | longest wait after the change | packets it costs |
| --- | --- | --- |
| leave the 15 s PING | *derived*, not run at 15 s: up to 15 + 3.07 + 15 ≈ 33 s (the PING, the timer, then up to one more interval, as at 1.5 s), which reaches the 30 s idle limit, so whether it survives is not shown; corrected, it said ≈ 19.4 s from 5 runs | one PING (and its acknowledgement) per 15 s idle; after a change, its probes: 5–10 packets received in the 2 s here |
| a shorter interval | *measured* at 1.5 s: 3.12–6.04 s (105 runs); *derived*: up to twice the interval + 3.07 s | one PING per interval idle: 40 a minute at 1.5 s |
| a packet at once on a new network, small (a PING) | *measured* only with a 1.5 s keep-alive behind it, as the 56 `lost-keep-alive` runs that moved first at the cut: 3.12–4.60 s; *derived*: 3.07 s + up to one interval of whatever the client sends next | one packet and its probes per change |
| the same, large (about 1,000 bytes or more) | *derived*: as small, if the large packet is lost with the rest; no timer wait only if a large packet arrives after the loss (`lost-padded`: 2.12–2.47 s with a 2 s loss) | about 1 kB per packet sent large |
| re-dial at the next ask | not measured here: the connection is lost (`lost-owed-ack`: timed out at 30 s), the wait is the next ask plus a handshake | none between asks; a handshake per change |

Sending keeps the connection and hides the change; its cost is a packet, and on a phone a radio wake, per interval.

## For the owner, in plain words

When a phone's app loses Wi-Fi and has another network, its QUIC connection can carry on without the app doing
anything special, as long as the app sends something soon. An app that is writing sends within milliseconds and is
moved at once. An app that is only reading, like our viewer between asks, may have nothing to send; then the
connection carries on only when its keep-alive fires. So our client should set a keep-alive, and its length is the
longest the reader waits: 1.5 s here. If the network is gone for longer than the idle limit (3 s in this test, 30 s by
default) the connection is gone and the app must reconnect. A plain TCP connection cannot do any of this: it keeps
trying from an address that no longer exists and never reaches the server. None of this was measured on a phone; it
is the behaviour of the real Linux network stack and the real quinn library on one machine.

When the new network loses the server's first packets (§8), the connection is
not proven on the new network and the server goes back to the old one after about 3 s. It moves again only if the
app sends something more; an app that sends nothing more loses the connection. In the simulation every client that
went on sending, by writing or by a keep-alive, kept its connection, at the cost of a wait of 2.1 to 6.0 s; the one that
sent nothing more lost it, 13 times of 13.
