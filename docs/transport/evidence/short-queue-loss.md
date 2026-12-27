# Why Cubic does not fill behind a 10-packet queue

*Researched and measured 2026-12-27 by the session that ran it; protocol pushed before the first counted row
(`claude/work-ledger` `922d31f1c`, `docs/queue/SHORT-QUEUE-FILL-CAUSE/page.md`). Theory, derived and measured are
labelled.*

## Question

Behind `lab/scripts/link_impair.py --queue-pkts 10` on the cellular form (103/19 Mbit/s, 23 ms each way), every
`cubic-restart` visit shows 28 to 60 of 64 frames in 60 s with ~0.45 % of packets overflowed, while behind 32 packets it
fills in ~6.5 s (**measured**, `claude/first-flight-pause-short-queue` `f57ec04a7`). Is the cause quinn's bursts, the
relay, or our controller, and is a fix owed?

## Fixtures and limits

One 4-core cloud container, headless Chromium with software WebGL, the userspace relay's FIFO, one flow, the
`release-whole` series (64 frames of 1024×1024 at 12 bits, lossless HTJ2K, 61.9 MB); `series-server` from
`claude/first-flight-pause-short-queue` `b6a80f592` (quinn-proto 0.11.19). No phone, no real path; container times only
between the arms interleaved here. Relay self-timing p99 ≤ 0.28 ms on every visit.

## Results

**Read, two diagnostic visits** (a `telemetry` build's controller trace and a scratch relay logging each arrival):
every overflow falls in a burst of 11 or more packets arriving within ~100 µs, and none in a burst of 10 or fewer
(`cubic-restart` 96 overflows, `cubic` 100; 97 such bursts each). The relay reads within 143 µs at p99, so the bursts
are the server's. The window stays 23–72 KB, 3 % of the path's ~590 KB BDP (**derived**); 91 of 95 congestion events a
visit cut it to 0.7 ×, and `cubic-restart`'s rebuild to the initial window never fires.

**Source** (quinn-proto 0.11.19 `connection/pacing.rs`, **theory**): a pacing burst is `window × 2 ms / RTT` clamped to
10–256 MTUs, so below ~334 KB of window at 47 ms it is 10 MTUs; a token refill during the burst admits an 11th or 12th.

**Measured, interleaved, 3 rounds, `open`** (cubic-restart / plain cubic):

| queue | `cubic-restart` | `cubic` |
| --- | --- | --- |
| 10 packets | 41, 29, 60 of 64 frames in 60 s | 29, 42, 31 |
| 16 packets | fill 8.8, 8.4, 7.4 s | 8.6, 8.0, 9.2 s |

Both queues overflow ~0.5 % of packets; behind 16 the drops come in slow start's one overshoot, behind 10 one in every
11-packet burst for the whole visit.

## Sources on real queues (read 2026-12-27)

* M. Irazabal et al., "Preventing RLC Buffer Sojourn Delays in 5G", IEEE Access: "RANs are equipped with large buffers
  to absorb the unpredictable dynamic radio channel capacity and thus, avoid squandering wireless resources".
* L. Prause, M. Akselrod, "Sender-Based Approach to Reducing the Bufferbloat in Heterogeneous 5G Networks", ITC 36,
  2025: "we emulate a queue size of 3000 packets in downlink which we have observed to be the typical bottleneck buffer
  size in a real RAN in a previous work".
* Ericsson Technology Review, "Virtual AQM for mobile networks", 2018: "radio base stations are typically provisioned
  with large buffers."

## Verdict

The cause is quinn's 10-MTU minimum pacing burst against a queue of 10, not the controller and not the relay
(measured, the scope above). No fix is owed in `server/src/transport/`: the floor is quinn-proto's private
`MIN_BURST_SIZE`, out of reach of the `Controller` trait, and a 1.1 ms queue at 103 Mbit/s is outside what the sources
say radio links keep. Not sourced: a Wi-Fi access point's or home router's queue. A 10-packet relay queue in this lab
measures this burst floor, not a reader's link.

Raw rows and logs: `claude/work-ledger:docs/queue/SHORT-QUEUE-FILL-CAUSE/` (`rows/`, `diag/`).
