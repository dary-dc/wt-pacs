# Why does a frame asked alone arrive in ~30 ms steps at the Rust QUIC client?

Pre-registered 2026-12-26 by the session that builds the counts, before the setup run; fixtures and limits: §Limits.
The steps it explains: [`carrier-ask-wait.md`](carrier-ask-wait.md) §Results and §Verdict (run 51869147039, one
emulator): of a frame asked alone after 300 ms idle, the wait is its bytes arriving after its first (hop 5→6), 17–28
ms decode off, in steps of about 30 ms; the relay behind `ws`, the same Rust client, steps as often (46 of 100 asks
over 25 ms), Chromium's client seldom (5 of 100). The device-wide `RcvbufErrors` there are the fills' and say neither
which socket nor which ask.

## The decision

| outcome | leads to |
| --- | --- |
| the steps are datagrams the Rust client's socket drops, recovered at the server's probe timeout | the simplest change that stops them (the server's sends to a receiver behind first; else the client's read: its batch, its thread), measured by [`ring-fewer-notices.md`](ring-fewer-notices.md)'s protocol |
| they are not | the step named at its source from the server's own counts, and its change |

## What is read: each ask's losses at both ends

Every ask of `lab/link-total-cost/page.js` (20 a visit, each after 300 ms idle) owns the window from its post to the
next ask's post (the last: its receipt and a pause). `lab/link-total-cost/losses.py` reads, inside each window:

* **The server's counts for the visit's connection**: quinn's `lost_packets`, `lost_bytes`, `congestion_events`,
  `sent_packets` and the bytes sent, from the server's path samples (its `telemetry` build, every 50 ms, quinn's floor
  in it: `WTPACS_PATH_TELEMETRY_MS`), the last sample before each edge. The connection is the one that sent most over
  the visit's asks. quinn counts no probe timeout: a tail lost and probed shows as lost packets with no loss before
  the tail (*theory*, quinn-proto 0.11.19's `detect_lost_packets`).
* **The carrier's own socket** (`port`, `shared`, `journal`): its `SO_MEMINFO` drop count carried by each Rust stamp
  (`carrier/src/stamps.rs`), from the ask written (hop 4) to the frame whole (hop 6).
* **Every UDP socket on the device**: `/proc/net/udp`'s per-socket `drops`, read every 50 ms (`android.sh`), classed
  by its addresses and uid: the server's (port 4433), the relay's (the shell's uid), the app's connected to 4433
  (Chromium's QUIC), the app's unconnected (the carrier's).

An ask is **in a step** when its wait is over its decode's fastest tenth, every arm's together, by 15 ms (half the
step); a **visit is in steps** when over half its asks are. Bytes are quoted as sent for each byte needed.

## Predictions (*theory*, before the run)

* P1: of the asks in a step, at least 8 in 10 hold a loss in the server's counts; of the fast asks, at most 2 in 10.
  *Refuted* if fewer stepped asks hold one: the step is then not a loss.
* P2: where P1 holds, the stepped asks' drops are the receiving socket's own: the carrier's (`SO_MEMINFO` and
  `/proc/net/udp` agreeing) in the carrier arms, the relay's in `ws`. *Refuted* if the server loses packets that no
  receiving socket dropped (then the loss is on the server's side or the emulator's).
* P3: `wt` steps less because Chromium's socket drops less in the asks, its buffer the same 256 KiB. *Refuted* if
  `wt`'s asks drop as often as the others' and still step less (then its client recovers sooner).
* P4: a stepped ask sends over 1.05× for each byte needed, a fast one about 1.00×.

## Limits, stated before the runs

One GitHub ubuntu-24.04 runner, its android-36 x86_64 emulator (swiftshader, 4 GiB, `rmem_max` 262 144), the
Chromium snapshot's WebView `ring-fewer-notices.yml` names, the demo's first set `dbts_a1`; server and relay on the
emulator, a loopback between them and the client. The setup run is one round of 256 MiB a visit, every arm:
behaviour and order only. No time here is a phone's, and no loss on this loopback is a Wi-Fi's. The path samples
and the socket reads stay in the build the protocol reruns: a sample each 50 ms a connection, a `getsockopt` a stamp,
a `cat` each 50 ms on the device.

## Setup run 1 (behaviour and order only)

Run 51878189783 at `77ae2ac99`: one round, 256 MiB a visit, every arm, 20 asks each, every ask counted at both ends,
every carrier ask's hops summing to its wait. Rows:
[`run-51878189783-77ae2ac99/`](asked-frame-steps/run-51878189783-77ae2ac99/) (`losses.jsonl`, `losses-verdict.json`,
`path.jsonl.gz`, `visits.tar.gz` with each visit's `socket-drops.txt`).

Each arm's 20 asks, decode off (*measured*, one visit an arm):

| arm | asks in a step | of them with a server loss | fast asks with a server loss | server's lost packets | receiving socket's drops | lost a drop | sent a byte needed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `wt` | 5 | 4 of 5 | 13 of 15 | 1 800 | 1 800 (Chromium's) | 1.0 | 1.13 |
| `ws` | 12 | 11 of 12 | 5 of 8 | 4 911 | 214 (the relay's) | 22.9 | 1.32 |
| `port` | 16 | 15 of 16 | 4 of 4 | 1 632 | 78 (the carrier's) | 20.9 | 1.09 |
| `shared` | 13 | 12 of 13 | 6 of 7 | 6 505 | 279 | 23.3 | 1.43 |
| `journal` | 9 | 9 of 9 | 11 of 11 | 5 940 | 260 | 22.8 | 1.39 |

Decode on, the same: every lost packet a receiving socket's drop, 20.9–23.3 lost a drop for the Rust clients, 1.0 for
Chromium's; the server's own socket and the others dropped nothing in the asks. The carrier's `SO_MEMINFO` count and
`/proc/net/udp`'s agree in every carrier ask.

* **P1 refuted as worded:** nearly every ask loses, the fast ones too (`wt` 13 of 15 fast asks lose and stay fast).
  A loss is not a step; what differs is what one drop costs.
* **P2 holds:** every packet the server lost is a datagram the receiving socket dropped: none is lost on the server's
  side or on the emulator's loopback.
* **P3 refuted:** Chromium's socket drops as often or more (1 800 packets in its 20 asks) and steps less.
* **P4 refuted:** fast asks send 1.1–1.4× too; the extra is the loss, stepped or not.

*Derived:* the Rust clients lose about 23 packets a drop, Chromium 1. The server sends at most 24 segments a
`sendmsg` (`docs/transport/transport-conclusions.md` §4), and quinn-udp asks for UDP GRO on every socket: "opportunistically
try to enable GRO" (quinn-udp 0.5.16, `src/unix.rs`). On the loopback the server's GSO batch then reaches the Rust
client's socket as one buffer, and a full socket drops it whole; Chromium's socket asks for no GRO, so the kernel
splits the batch and drops datagram by datagram. *Hypothesis, refuted by setup run 2:* 24 packets lost together
take the frame's tail with them more often, and a tail lost has no later packet to reveal it, so it waits for the
probe timeout (~25 ms of `max_ack_delay` and the RTT, RFC 9002 §6.2.1): the step. The simplest change it named was
the client's read, its batch: the client socket without GRO, as Chromium's.

## A change tried and taken back: the client socket without GRO

The client's read, its batch: `native_client::transport::endpoint_on` takes back the UDP GRO quinn-udp asks for
(`set_gro`), so the kernel gives the Rust client's socket a sender's segments datagram by datagram, as Chromium's. It
holds for the three that make a client endpoint there: native-client's dial, the carrier and the relay. It removes
nothing and adds no flag to the product; the carrier alone keeps a lab switch, the property `debug.wtpacs.gro`, which
gives GRO back for the A/B below. *Tested:* the endpoint's socket reads GRO off after quinn-udp's setup
(`the_client_socket_takes_datagrams_one_by_one`); without the call it reads on (mutant caught). The server, its
sends and its congestion controller are unchanged: the brief's first candidate, the server's loss bound, is not tried
first because run 1 shows the same drops costing Chromium no step (*derived*, run 1's table).

## Its predictions (*theory*, pushed with it at `958d6270a`, before its run)

* Q1: the Rust clients lose about one packet a drop (under 2), as Chromium's. *Refuted* if over 5.
* Q2: the carrier arms and `ws` have no more asks in a step than `wt`, decode off (the median over visits); a
  carrier visit spends no more of its visits in steps than `wt`'s. *Refuted* if over twice `wt`'s.
* Q3: in the A/B (`port`, GRO off against on, interleaved, `GRO_ROUNDS` rounds), GRO off has fewer asks in a step
  and a lower median wait, decode off, in each round. *Refuted* if not in most rounds.
* Q4: `journal`'s asked frame then meets [`ring-fewer-notices.md`](ring-fewer-notices.md)'s rule against `ws`.
  *Refuted* if later.
* Q5: a GiB's fill costs the carrier's process under 10 % more processor time with GRO off (more datagrams read, one
  by one), from the A/B's samples. *Refuted* if more.

## Setup run 2 (behaviour and order only)

Run 51880852303 at `958d6270a`: as run 1 with the change in, then the A/B, one round (`port`, GRO off and on, each
decode). Rows: [`run-51880852303-958d6270a/`](asked-frame-steps/run-51880852303-958d6270a/) (`gro-losses.jsonl` the
A/B's). Every carrier ask stamped, every sum its wait, none out of order.

Decode off, one visit an arm (*measured*):

| arm | asks in a step, of 20 | median wait, ms | server's lost packets | receiving socket's drops | sent a byte needed |
| --- | --- | --- | --- | --- | --- |
| `wt` | 6 | 24.9 | 807 | 807 | 1.03 |
| `ws` | 17 | 44.3 | 9 372 | 9 372 | 1.62 |
| `port` | 15 | 43.7 | 8 074 | 8 074 | 1.44 |
| `shared` | 9 | 28.1 | 9 115 | 9 115 | 1.54 |
| `journal` | 16 | 47.5 | 12 689 | 12 689 | 1.72 |
| A/B `port`, GRO off | 11 | 38.9 | 7 320 | 7 320 | 1.46 |
| A/B `port`, GRO on | 11 | 40.5 | 5 916 | 259 | 1.40 |

* **Q1 holds:** the Rust clients now lose one packet a drop (1.0 in every arm, 22.8 with GRO given back).
* **Q2 refuted:** the steps stay (15–17 of 20 asks in the carrier arms and `ws`, against `wt`'s 6). **Q3 refuted:** in
  the A/B, GRO off and on step alike (11 and 11 of 20; decode on 16 and 12).
* So GRO decides how a drop is counted, not the step. What separates the Rust clients from Chromium is how much their
  sockets drop: 8–13 thousand packets in 20 asks of 1.2 MB (about 880 packets each) against Chromium's 807, so about
  half of each asked frame is sent twice (*derived*). The change is taken back (`set_gro` and the carrier's switch
  removed): it removes no step and costs a datagram a read.

## The server's sends to a receiver behind (the change under test)

The brief's first candidate, now: the server's congestion controller under BBRv3's loss bound, `--congestion
bbr-bound` (`server/src/transport/loss_bound.rs`), already in the server: a round losing over 2 % caps the window at
0.85 of the highest in flight, regrown a packet at a time. quinn's BBR, the default, does not lower its window for
loss (*theory*, `docs/transport/transport-conclusions.md` §1), so a receiver that cannot drain at the loopback's rate
is sent the whole frame at it, ask after ask. If the bound holds the window under what the client's 256 KiB socket
takes, the drops and their recovery go. Nothing in the product changes for this run: `android.sh`'s A/B restarts the
server before each A/B visit with the controller that visit draws.

## Setup run 3 (behaviour and order only)

Run 51884170613 at `7ac000a97`: as run 1 (GRO back as quinn-udp sets it), then the A/B, one round (`port`, the server
on `bbr` and on `bbr-bound`, each decode). Rows: [`run-51884170613-7ac000a97/`](asked-frame-steps/run-51884170613-7ac000a97/)
(`cc-losses.jsonl` the A/B's, each A/B visit with its own server's `path.jsonl.gz`). Every carrier ask stamped, every
sum its wait, none out of order; the restarted server served every A/B visit.

A/B, one visit a cell (*measured*):

| server | decode | asks in a step, of 20 | median wait, ms | lost packets | sent a byte needed | fill, s a GiB |
| --- | --- | --- | --- | --- | --- | --- |
| `bbr` | off | 11 | 37.5 | 6 042 | 1.47 | 9.2 |
| `bbr-bound` | off | 5 | 12.2 | 2 986 | 1.12 | 8.3 |
| `bbr` | on | 9 | 37.2 | 5 566 | 1.42 | 25.7 |
| `bbr-bound` | on | 7 | 34.1 | 2 566 | 1.09 | 23.6 |

The bound halves the loss and the steps in this one round, and the fill is no slower; one visit a cell decides
nothing (`wt` in the same run: 6 of 20 in a step, 14.0 ms decode off). The counted run's A/B decides it.

## Predictions for the next runs (*theory*, pushed before the counted run)

* R1: in the A/B (`port`, `bbr` against `bbr-bound`, interleaved), `bbr-bound` loses under a tenth of `bbr`'s packets
  in the asks and has fewer asks in a step, decode off, in most rounds. *Refuted* if not.
* R2: with `bbr-bound`, the asks' median wait is no longer than `bbr`'s, decode off and on. *Refuted* if longer.
* R3: a GiB's fill takes no more than 10 % longer under `bbr-bound` (the bound's cost). *Refuted* if more.

The counted run is `ring-fewer-notices.md`'s protocol as written (five arms interleaved by its seed, five rounds,
1 GiB a visit, decode off then on, the server on `bbr` as before), then the A/B on the same runner, five rounds, into
`out/congestion/`.

## Results, 2026-12-26 (*measured*: the counted run, arms interleaved on one runner)

Run 51887324138 at `e64877a19` (predictions R1–R3 pushed before it, at `c0d51999a`): `ring-fewer-notices.md`'s protocol
as written, the server on `bbr`, five arms, five rounds, 1 GiB a visit, 50 visits, then the A/B on the same runner,
five rounds, 20 visits; **no miss**, all 600 carrier asks stamped, every sum its wait, none out of order. Fixtures as
§Limits, WebView 162.0.8232.0, `rmem_max` 262 144, a runner of 4 processors and of the slower kind (`ws` 12.3 s a
GiB). Rows: [`../ring-fewer-notices/run-51887324138-e64877a19/`](ring-fewer-notices/run-51887324138-e64877a19/)
(`losses.jsonl` the protocol's, `cc-losses.jsonl` the A/B's).

**The protocol's arms**, the server on `bbr`; the wait is the median over the five visits of each visit's median, the
counts the sums over 100 asks:

| arm, decode | wait, ms | visits in steps, of 5 | asks in a step | lost packets | receiving socket's drops | sent a byte needed |
| --- | --- | --- | --- | --- | --- | --- |
| `wt` off | 21.8 | 0 | 40 | 2 975 | 2 975 | 1.05 |
| `ws` off | 24.2 | 2 | 60 | 30 019 | 1 308 | 1.37 |
| `port` off | 42.1 | 5 | 73 | 37 145 | 1 616 | 1.52 |
| `shared` off | 39.7 | 4 | 60 | 32 434 | 1 398 | 1.45 |
| `journal` off | 35.7 | 4 | 64 | 35 403 | 1 513 | 1.42 |
| `wt` on | 44.1 | 2 | 48 | 2 274 | 2 274 | 1.03 |
| `ws` on | 46.4 | 4 | 64 | 27 977 | 1 204 | 1.33 |
| `port` on | 62.0 | 5 | 70 | 33 306 | 1 447 | 1.51 |
| `shared` on | 39.0 | 1 | 41 | 29 652 | 1 234 | 1.43 |
| `journal` on | 44.6 | 2 | 45 | 28 458 | 1 239 | 1.43 |

Every lost packet is again a receiving socket's drop (23 a drop for the Rust clients, GRO's; 1 for Chromium's). Under
the same server the Rust clients lose ten times Chromium's packets and step in most visits; Chromium in none decode
off.

**The A/B**, `port`, the server restarted before each visit with the controller the seeded order draws:

| server | decode | wait, ms [the five visits'] | visits in steps | asks in a step, of 100 | lost packets | sent a byte needed | fill, s a GiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bbr` | off | 43.6 [32.4–57.8] | 5 | 73 | 41 015 | 1.51 | 11.16 |
| `bbr-bound` | off | 14.3 [12.3–16.4] | 0 | 25 | 14 784 | 1.09 | 9.57 |
| `bbr` | on | 61.0 [38.3–65.6] | 4 | 59 | 32 660 | 1.51 | 28.15 |
| `bbr-bound` | on | 40.1 [34.3–52.4] | 1 | 40 | 11 977 | 1.07 | 26.39 |

Decode off, `bbr-bound`'s wait is under `bbr`'s in each of the five rounds (12.3–16.4 against 32.4–57.8); decode on in
four of five (round 3: 52.4 against 38.3). An ask is in a step here against the A/B's own fastest tenth.

* **R1 refuted as worded, held in direction:** `bbr-bound` loses 0.36 of `bbr`'s packets, not under a tenth; it has
  fewer asks in a step in every round decode off (2–7 of 20 against 11–17).
* **R2 holds:** its wait is a third of `bbr`'s decode off (14.3 against 43.6 ms) and two thirds on (40.1 against 61.0).
* **R3 holds:** its fill is faster, not slower (9.57 against 11.16 s a GiB decode off, 0.86 of it).
* Against the protocol's arms in the same run, `port` under `bbr-bound` (14.3 ms) comes sooner than `ws` (24.2) and
  `wt` (21.8) under `bbr`: between servers, so not the rule's comparison, which a protocol run with the server on
  `bbr-bound` makes.

## Protocol under the bound: predictions (*theory*, pushed before its run)

The protocol as written once more, the server on `bbr-bound` for every arm (`CONGESTION=bbr-bound`), then the A/B
again on that runner; nothing else changed.

* S1: `journal`'s asked frame meets `ring-fewer-notices.md`'s rule against `ws`, decode off and on. *Refuted* if later.
* S2: every Rust-client arm (`ws`, `port`, `shared`, `journal`) spends at most 1 of its 5 visits in steps decode off,
  and sends under 1.15× for each byte needed. *Refuted* if more.
* S3: the processor half of the rule still holds (`journal` within 1.10 of `ws`), and no arm's fill is over 10 %
  slower a GiB than under `bbr` in run 51887324138 (another runner: a direction only, not a verdict).
* S4: the A/B repeats run 51887324138's direction: `bbr-bound` sooner decode off in most rounds.
