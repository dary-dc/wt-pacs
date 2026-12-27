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

(after the run)
