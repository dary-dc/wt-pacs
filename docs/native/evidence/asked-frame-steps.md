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
splits the batch and drops datagram by datagram. *Hypothesis, the next run's:* 24 packets lost together take the
frame's tail with them more often, and a tail lost has no later packet to reveal it, so it waits for the probe
timeout (~25 ms of `max_ack_delay` and the RTT, RFC 9002 §6.2.1): the step. The simplest change it names is the
client's read, its batch: the client socket without GRO, as Chromium's.

## The change (this branch's)

The client's read, its batch: `native_client::transport::endpoint_on` takes back the UDP GRO quinn-udp asks for
(`set_gro`), so the kernel gives the Rust client's socket a sender's segments datagram by datagram, as Chromium's. It
holds for the three that make a client endpoint there: native-client's dial, the carrier and the relay. It removes
nothing and adds no flag to the product; the carrier alone keeps a lab switch, the property `debug.wtpacs.gro`, which
gives GRO back for the A/B below. *Tested:* the endpoint's socket reads GRO off after quinn-udp's setup
(`the_client_socket_takes_datagrams_one_by_one`); without the call it reads on (mutant caught). The server, its
sends and its congestion controller are unchanged: the brief's first candidate, the server's loss bound, is not tried
first because run 1 shows the same drops costing Chromium no step (*derived*, run 1's table).

## Predictions for the next runs (*theory*, pushed with the change, before the counted run)

* Q1: the Rust clients lose about one packet a drop (under 2), as Chromium's. *Refuted* if over 5.
* Q2: the carrier arms and `ws` have no more asks in a step than `wt`, decode off (the median over visits); a
  carrier visit spends no more of its visits in steps than `wt`'s. *Refuted* if over twice `wt`'s.
* Q3: in the A/B (`port`, GRO off against on, interleaved, `GRO_ROUNDS` rounds), GRO off has fewer asks in a step
  and a lower median wait, decode off, in each round. *Refuted* if not in most rounds.
* Q4: `journal`'s asked frame then meets [`ring-fewer-notices.md`](ring-fewer-notices.md)'s rule against `ws`.
  *Refuted* if later.
* Q5: a GiB's fill costs the carrier's process under 10 % more processor time with GRO off (more datagrams read, one
  by one), from the A/B's samples. *Refuted* if more.

The counted run is `ring-fewer-notices.md`'s protocol as written (five arms interleaved by its seed, five rounds,
1 GiB a visit, decode off then on), then the A/B on the same runner, five rounds, into `out/gro/`.
