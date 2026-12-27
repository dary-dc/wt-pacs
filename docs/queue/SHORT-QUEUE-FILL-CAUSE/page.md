# Why `cubic-restart` does not fill behind a 10-packet queue

Row SHORT-QUEUE-FILL-CAUSE (`docs/queue-measure-2026-12-22.md`). Protocol below, pushed before the first counted row.

## Decision

What makes `cubic-restart` lose about one packet in 230 behind `link_impair.py --queue-pkts 10` on the cellular link
(103/19 Mbit/s, 23 ms each way), and is a change to `server/src/transport/` owed?

| outcome | leads to |
| --- | --- |
| bursts: losses fall only in bursts longer than the queue, the same under plain `cubic` | the burst comes from quinn's pacer, not our code; a fix is owed only if readers meet a queue that short (sources below) |
| controller: plain `cubic` fills where `cubic-restart` does not, or a loss traced to a rebuild | a fix in `restart.rs`, its test mutated |
| relay: losses fall where the relay's clock bunches arrivals that left the server spread out | a fix in `lab/`, noted in place on the pages that quoted it |

## Step 1, read on two diagnostic visits (not counted; before this protocol)

One `open` visit each of `--congestion cubic-restart` and `--congestion cubic`, a `telemetry` build of `series-server`
(`claude/first-flight-pause-short-queue` `b6a80f592`), behind `--queue-pkts 10`, with the relay's `--drop-log`, the
controller's trace (`WTPACS_CC_TRACE`, `WTPACS_LOSS_TRACE`) and a scratch copy of the relay that logs each
server-to-client datagram's arrival (the relay's `now` and the clock at the read). Not committed: a lab-only print.
Results in §Results, step 1.

## Step 2, protocol (counted)

* Build: `series-server` release, no telemetry, from `b6a80f592`; series: `fixture.py` (64 frames, 1024×1024, 12 bits,
  lossless HTJ2K, 61 858 122 B).
* Arms: `cr` = `--congestion cubic-restart` (the default, 12 000 B first window), `c` = `--congestion cubic`.
* Cells: `open` (fill, or frames shown in 60 s). Queues: `--queue-pkts 10`, then `--queue-pkts 16`. 3 rounds each,
  arms in `run.mjs`'s seeded order (seed `short-queue-fill-cause-2026-12-27/qN`).
* Reads per row: frames received in 60 s, fill time, the relay's server-to-client `overflowed`.

Predictions (theory, from quinn-proto 0.11.19 `connection/pacing.rs`: a burst is `max(10 × MTU, window × 2 ms / RTT)`,
up to 256 packets; at 47 ms that stays 10 packets until the window passes ~334 KB):

* P1. `c` and `cr` tie behind 10 packets: neither fills in 60 s, frames within 25 % of each other. Refuted by `c`
  filling or showing ≥ 1.5 × `cr`'s frames in 2 of 3 rounds.
* P2. Behind 16 packets both arms fill in under 15 s (a 10–12-packet burst fits; bursts pass 16 only near the path's
  BDP, ~590 KB). Refuted by either arm not filling in 2 of 3 rounds.

Tie margin: 25 % on frames; container times are quoted only between these interleaved arms.

## Results

Fixtures and limits: one 4-core cloud container, headless Chromium with software WebGL, `link_impair.py`'s userspace
FIFO (cellular: 103/19 Mbit/s, 23 ms each way), one flow, one synthetic series. No phone, no real path. Container times
only between arms interleaved here. Relay self-timing p99 0.21–0.28 ms on every visit, none void.

### Step 1, read (two diagnostic visits, `diag/`; `diag/bursts.py ARRIVALS DROPS`)

**Measured.** Server-to-client datagrams grouped into bursts (arrivals under 300 µs apart, by the clock at the read):

| visit | bursts | of 10 packets | of 11 or more | overflows | overflows in bursts of ≤ 10 | in bursts of ≥ 11 |
| --- | --- | --- | --- | --- | --- | --- |
| `cubic-restart` | 3 362 | 595 | 97 (94 of 11, 3 of 12) | 96 | 0 | 95 bursts, every one of them |
| `cubic` | 3 279 | 555 | 97 (92, 2, 1 of 14, 1 of 15) | 100 | 0 | 95 bursts, every one of them |

* Every overflow falls in a burst of 11 or more packets arriving within ~70–140 µs; no burst of 10 or fewer loses one.
  The relay's read lag (clock at the read minus its `now`) is p50 67–70 µs, p99 138–143 µs: the bursts are the
  server's, not the relay's bunching.
* 98 % of datagrams are 1 452 B (the path's MTU); 95 congestion events a visit, one packet each: every 11th packet is a
  separate cut. Window before a cut: median 32.8 KB (both arms), never above 66 KB (`cubic-restart`) or 72 KB
  (`cubic`) — 3 % of the path's ~590 KB BDP (**derived**: 103 Mbit/s × 46 ms).
* Read from the source (quinn-proto 0.11.19, `connection/pacing.rs`): `optimal_capacity` is
  `window × 2 ms / RTT`, clamped to `MIN_BURST_SIZE` (10) and `MAX_BURST_SIZE` (256) MTUs; below ~334 KB of window
  at 47 ms the burst is 10 MTUs. A burst can run one or two packets past it when the token refill lands mid-burst
  (`prev` is moved only when the bucket runs short): read, not traced to the line.
* `cubic-restart`'s rebuild (`restart.rs`) never fires here: of its 95 congestion events 91 cut the window to 0.7 × and
  4 left it as it was (Cubic's one cut a recovery period), none back to 12 000; plain `cubic`: the same 91 and 4.

### Step 2, counted (`rows/rows-q10.jsonl`, `rows/rows-q16.jsonl`)

| queue | arm | frames in 60 s or fill, rounds 0, 1, 2 | overflowed |
| --- | --- | --- | --- |
| 10 packets | `cr` | 41, 29, 60 of 64 (no fill) | 269, 111, 260 |
| 10 packets | `c` | 29, 42, 31 of 64 (no fill) | 115, 225, 95 |
| 16 packets | `cr` | fill 8.8, 8.4, 7.4 s | 217, 273, 266 |
| 16 packets | `c` | fill 8.6, 8.0, 9.2 s | 212, 233, 236 |

Every frame exact. The `c` rows' banner reads `transport=default`: `describe()` names every controller but quinn's
stock Cubic, by design (`tuning.rs` test `each_knob_set_is_named_in_the_banner`).

* **P1 held** by its rule (`c` never ≥ 1.5 × `cr`'s frames; neither fills); not a tie within 25 % on medians (41
  against 31), the rounds spread 29 to 60 in both arms and the round pairs split 2 to 1.
* **P2 held**: six packets more queue turn 29–60 frames in 60 s into a fill in 7.4–9.2 s in both arms. The overflow
  count is about the same as behind 10 (~0.5 %), so it is where the losses fall, not how many: behind 16 they come
  in slow start's one overshoot, behind 10 one in every 11-packet burst for the whole visit.

## Verdict

**The cause is the burst, not the controller and not the relay** (measured, scope above): quinn's pacer sends 10-MTU
bursts at any window below ~334 KB, now and then 11 or 12, and a FIFO of 10 packets drops the 11th; each drop is a
Cubic cut, so the window never leaves 23–72 KB (~4 Mbit/s). Plain `cubic` does the same; `restart.rs` is not involved.

**No fix is owed in `server/src/transport/`.** The burst floor is quinn-proto's private `MIN_BURST_SIZE`, out of reach
of the public `Controller` trait; and a 10-packet (1.1 ms) queue at 103 Mbit/s is outside what readers' radio links
keep. Sources, verbatim:

* M. Irazabal et al., "Preventing RLC Buffer Sojourn Delays in 5G", IEEE Access
  (<https://www.eurecom.fr/publication/6482/download/comsys-publi-6482.pdf>, read 2026-12-27): "RANs are equipped with
  large buffers to absorb the unpredictable dynamic radio channel capacity and thus, avoid squandering wireless
  resources".
* L. Prause, M. Akselrod, "Sender-Based Approach to Reducing the Bufferbloat in Heterogeneous 5G Networks", ITC 36,
  2025 (<https://thomasez.folk.ntnu.no/itc36/itc2025-final7.pdf>, read 2026-12-27): "we emulate a queue size of 3000
  packets in downlink which we have observed to be the typical bottleneck buffer size in a real RAN in a previous work".
* Ericsson Technology Review, "Virtual AQM for mobile networks", 2018
  (<https://www.ericsson.com/en/ericsson-technology-review/archive/2018/virtual-aqm-for-mobile-networks>, read
  2026-12-27): "radio base stations are typically provisioned with large buffers."

Not sourced: a Wi-Fi access point's or a home router's queue; a shallow one there would meet the same burst. The V0
release's default controller is `bbr` (`claude/release-v0` `tuning.rs`), which fills behind 10 packets
(5.8 s, `FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE` rows); the effect is `cubic-restart`'s and `cubic`'s.

**For the owner, in plain words:** behind a link buffer of only 10 packets, the server's network library sends its
packets in clumps of 10 and sometimes 11; the 11th is dropped, the sender takes every drop as congestion and slows to
about 4 % of the link. Our own controller is not the cause (stock Cubic does the same), and with 16 packets of buffer
both fill in about 8 s. Mobile networks keep buffers hundreds to thousands of packets deep, so readers should not meet
this; nothing in our code is changed. Cloud-machine measurements, not a phone's.
