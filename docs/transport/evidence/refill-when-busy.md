# Does a busy server or a slow disk leave the link without bytes, once little is written ahead?

**The decision.** The small bound (a frame begun only while the connection's unsent bytes are under cwnd,
[`../../design/evidence/list-with-a-bound.md`](../../design/evidence/list-with-a-bound.md) §3, a lab flag) keeps little
written ahead, so a new ask waits behind little. The cost asked about: with at most about cwnd unsent, QUIC runs dry if
the server does not hand it the next frame in time. Outcomes, and what each leads to:

* **not needed** — the bound costs no idle link time below the host's edge: nothing more is designed for it;
* **needed past N sessions** — it costs idle time from N sessions on: whichever of §3's answers covers that load is
  designed when the bound is taken into the product, and not before;
* **needed now** — it costs idle time at one session: the bound is not taken into the product without one of §3's answers.

Nothing is built or adopted here (the owner, 2026-12-26): theory, then one run.

## 1 · The mechanism (theory, read in the code at `359e7e706`)

![refill](refill-when-busy.svg)

Under the bound the session's loop (`server/src/transport/server.rs`, `steps`) checks the bound every 1 ms
(`lab_levers.rs`, `begin_after`). Once the unsent bytes fall under cwnd it chooses the next frame, **reads it**
(`pipeline.rs`, `read_store`: inline on a page-cache hit, on the blocking pool on a miss) and only then writes it to
quinn. So between the bound opening and the frame in quinn lie: the poll's wait, the read, and the time the session's
task waits to run. Meanwhile quinn sends what it holds: the unsent bytes U at that moment.

**The time allowed, T = U ÷ s**, U the unsent bytes when the bound opens and s the rate they leave at.

* Under the bound U is just under cwnd. When the sender is cwnd-limited, s ≈ cwnd ÷ RTT, so **T ≈ one round trip**.
  Under quinn's BBR (the server's default controller, `--congestion` in `server/src/main.rs`; quinn's own default is Cubic) in ProbeBW, cwnd = 2 × bandwidth × min RTT
  (`quinn-proto` 0.11.19 `congestion/bbr/mod.rs`: `self.cwnd_gain = K_DERIVED_HIGH_CWNDGAIN;` with
  `const K_DERIVED_HIGH_CWNDGAIN: f32 = 2.0;`, and `get_target_cwnd`: `let bdp = self.min_rtt.as_micros() as u64 * bw;`)
  and s is the paced bandwidth, so **T ≈ 2 × min RTT**, 1.6 × in the cycle's 1.25 probing phase. *Derived.*
  **The rate cancels: what decides is the round trip, not how fast the link is.**
* Today U is up to quinn's 10 MB send window less what is in flight, so T ≈ (10 MB − cwnd) ÷ s: tens of ms to seconds.

**What can delay a hand-over, against T** (each per frame, on the bound's critical path only):

| delay | size | source |
| --- | --- | --- |
| the bound's poll | up to 1 ms (tokio's timer resolution) | `begin_after`; **the lab bound's build**: a product bound would be woken by quinn as its unsent bytes fall, an API quinn does not offer (a patch) |
| a page-cache hit, inline | 60.9 µs a frame, warm | [`../../adr/disk-access.md`](../../adr/disk-access.md) §2, *Numbers that are safe to quote* |
| a read that misses the page cache | a 2.15 MB frame at ~840 MB/s: 2.6 ms (*derived*; ~840 MB/s is the ADR's workstation saturated at ~64 reads in flight, not one read's rate, so one read alone may take longer); a fill's `WILLNEED` read-ahead keeps 99 % of its reads hits ("0.7–1.1 %" misses after `FILL_WINDOW`, measured on a cold 250 kB fill) | the same, §2 |
| the pool's queue | none until 512 blocking reads are in flight ("pool 125–135 at 64 readers, capped at 512 by tokio") | the same, §2 |
| the scheduler at many sessions | not known from theory: each session's task must run once per frame, and under the bound once per ms while it waits | §4 measures it |
| the container's CPU quota | a throttled server stands still until its period ends; **this stops quinn's sending as well**, since the bytes written ahead sit in the same process, so today's 10 MB does not help either (*theory*); how long it stands still is not yet measured (`deploy/README.md` §Container settings, *A CPU limit*) | — |

## 2 · Where it first bites (derived, `lab/refill-load/budget.py`)

Rates and round trips from [`write-ahead.md`](write-ahead.md) §4's links and [`../link-profiles.md`](../link-profiles.md);
cwnd as BBR's 2 × BDP.

| link | Mbit/s | min RTT ms | cwnd kB | small bound: ms | today: ms | poll + hit / budget | poll + device miss / budget |
| --- | --- | --- | --- | --- | --- | --- | --- |
| LAN, nearby server | 1000 | 1 | 250 | 2 | 78 | 0.53 | 1.78 |
| home Wi-Fi, measured once | 600 | 2 | 300 | 4 | 129 | 0.27 | 0.89 |
| wired, near | 300 | 10 | 750 | 20 | 247 | 0.05 | 0.18 |
| Wi-Fi p50 | 200 | 30 | 1,500 | 60 | 340 | 0.02 | 0.06 |
| cellular p50 | 100 | 50 | 1,250 | 100 | 700 | 0.01 | 0.04 |
| cellular slow | 18 | 50 | 225 | 100 | 4,344 | 0.01 | 0.04 |
| far, one stream | 27 | 150 | 1,012 | 300 | 2,663 | 0.00 | 0.01 |

*Theory:* a ratio at or over 1 runs the link dry. **At one session it bites only on a round trip of 1–2 ms**, a server
on the reader's own network, and there on a device miss; on every link of 10 ms and more the hand-over is under a fifth
of its budget, so only a host whose scheduling delay reaches tens of ms (past its edge, or throttled) can run it dry.
Today's budget is 40 to 300 times the bound's on these links.

## 3 · What would answer it (theory; none built)

* **A larger bound, k × cwnd**: T ≈ 2k × min RTT. It must reach the delay, so k ≈ 2 on a 1 ms LAN with a device miss;
  it adds the same k × to what a new ask waits behind, the bound's purpose.
* **A bound in time**: unsent kept under max(cwnd, s × T₀), T₀ about 5 ms. It covers the poll and a device miss on every
  link and changes nothing where 2 × RTT already exceeds T₀ (every link of 3 ms and more); a new ask waits at most T₀ more.
  **The simplest that covers every row of §2.**
* **A frame read ahead**: the next frame read while this one is sent, so the read leaves the critical path. It removes
  the device miss but not the poll or the scheduler, and holds one more frame (2.15 MB) a session.

## 4 · The run (pre-registered at `8f75d4c4c`, before any counted run)

* **Rig**: `lab/refill-load/run.sh OUT 4` in `.github/workflows/refill-when-busy.yml`, one GitHub `ubuntu-24.04` runner.
  The server built with `lab-levers`, pinned to 2 cores (`taskset -c 0,1`), the client `lab/refill-load` (N raw-QUIC
  sessions, each one fill, all asking at once) on the other two. **One shaped link per session**: an HTB class chosen by
  the client's port and a netem leaf with the cell's rate, delay (server to client) and queue; acks unshaped.
* **Cells**: *nearby* 200 Mbit/s, 2 ms, queue 400 packets, fill of frames 0–49 (107 MB), N = 1, 2, 4, 8, 16; *common*
  20 Mbit/s, 40 ms, queue 200, frames 0–9 (21 MB), N = 1, 8, 32, 64, 128. Series: dbts_b1's 50 frame sizes
  (2.08–2.20 MB) padded (`lab/want-message/series.mjs`).
* **Arms**: *today* (quinn's 10 MB window) and *bound* (`--begin-under-cwnd`), both `--force-pool-reads` (every read a
  pool read, the store's test lever: never eviction) and `--segmentation-offload false`. A fresh server a visit. Cells
  ordered by `lab/scripts/order.py` per round, the two arms of a cell likewise; four rounds.
* **Readings**: per session the idle share, (fill span − bytes × 8 ÷ rate) ÷ span, QUIC's overhead in it for both arms;
  per visit the share of frames (but the first) begun with unsent = 0 (the server's `frame begun` line), the server's CPU.
* **Rule** (`lab/refill-load/summary.py`, its test mutated): Δ = the bound's median idle share less today's, paired by
  round, median of rounds. **A bite is Δ ≥ 0.02.** The host's edge is the first N where today's median goodput falls under
  0.85 × N = 1's, or either arm's server uses over 1.8 of its 2 cores; nothing is claimed there or past it. A bite at N = 1
  → *needed now*; the first bite at a higher N below the edge → *needed past N*; none → *not needed below the edge*.
* **Predictions** (§2): *common* — no bite below the edge (refuted by one). *nearby* — the poll and a pool read (~1.3 ms)
  under its 4 ms budget: no bite at N = 1 (refuted by one), a bite from some N as the scheduler's wait nears the budget,
  maybe only at the edge.
* **Limits, before the run**: a runner's times are compared only between the arms; no device miss is forced (the lever
  makes a pool read of cached bytes), so the device row of §2 stays theory; no CPU quota; loopback, no loss.

### Amended 2026-12-26 13:16 UTC, after run 1 and before run 2

Run 1 (CI run 51942412142, at `19bbff237`) was cut at the job's 90 minutes after 58 of its 80 visits: every visit of
*common* at 32, 64 and 128 sessions failed, **the rig's fault**. The server's admission bound refuses a 17th session from
one address (`--max-sessions-per-address`, 16, [`../../WIRE.md`](../../WIRE.md) §How many sessions a server admits), and
the client's start waited for the refused sessions until its 300 s timeout. Changed for run 2, nothing else:
`--max-sessions-per-address 256` in both arms; a refused session reaches the start (and its row says so); a visit with a
failed session is void in the rule; and one cell added, the one §2 says is likeliest to bite, ***lan*** 1 000 Mbit/s,
1 ms, queue 400, frames 0–49, N = 1, 2 (the host's edge is near 1.8 Gbit/s on run 1's rows). Run 1's rows are kept,
`lab/refill-load/rows/run-1/`; its valid cells are read in §5 beside run 2's, not pooled with them.

## 5 · Results (**measured**, run 2: CI run 51953111858 at `d37f0185e`, 96 of 96 visits valid)

Run 2's own push of its rows started a third run (CI run 51955122941 at `c3f224bec`, the workflow's `paths` match
`lab/refill-load/**`); it was cancelled after 16 s with no artifact and counts for nothing.

Fixtures: one GitHub `ubuntu-24.04` runner (4 vCPU AMD EPYC 9V45, kernel 7.0.0-1020-azure, 16 GB); the server on 2 of
them, the client on the other 2; loopback shaped by HTB and netem per session, no loss, acks unshaped; dbts_b1's 50
sizes padded; every read a pool read of cached bytes; four rounds. Rows: `lab/refill-load/rows/run-2/` (`summary.txt`
is the rule's output; a row's `cwnd` is the client's own connection's, quinn's initial window, read by nothing). Idle share: the share of a fill its link carried none of its bytes, QUIC's overhead (about 5 %)
included in both arms. Δ: the bound's less today's, paired by round, median of four.

| cell | N | idle, today | idle, bound | Δ | frames begun with nothing unsent, bound / today | goodput a session, today | server cores |
| --- | --- | --- | --- | --- | --- | --- | --- |
| lan 1 000 Mbit/s, 1 ms *(past the edge)* | 1 | 0.154 | 0.142 | −0.012 | 0.12 / 0.06 | 846 Mbit/s | 1.19 |
| | 2 *(past the edge)* | 0.099 | 0.105 | +0.006 | 0.13 / 0.00 | 901 | 1.72 |
| nearby 200 Mbit/s, 2 ms | 1 | 0.065 | 0.057 | −0.005 | 0.17 / 0.00 | 187 | 0.21 |
| | 2 | 0.055 | 0.060 | +0.006 | 0.01 / 0.00 | 189 | 0.39 |
| | 4 | 0.054 | 0.053 | −0.000 | 0.00 / 0.01 | 189 | 0.87 |
| | 8 | 0.056 | 0.055 | −0.001 | 0.00 / 0.01 | 189 | 1.68 |
| | 16 *(the edge)* | 0.401 | 0.403 | −0.003 | 0.01 / 0.01 | 120 | 1.84 |
| common 20 Mbit/s, 40 ms | 1 | 0.057 | 0.058 | +0.001 | 0 / 0 | 18.9 | 0.02 |
| | 8 | 0.058 | 0.059 | +0.001 | 0 / 0 | 18.8 | 0.17 |
| | 32 | 0.062 | 0.063 | +0.001 | 0 / 0 | 18.8 | 0.96 |
| | 64 | 0.067 | 0.068 | +0.002 | 0 / 0 | 18.7 | 1.67 |
| | 128 *(the edge)* | 0.397 | 0.381 | −0.035 | 0 / 0 | 12.1 | 1.23 |

* **No bite anywhere below the host's edge**: every |Δ| ≤ 0.006, against the rule's 0.02; no cell has Δ ≥ 0.02 in more
  than two of its four rounds.
* **The host's edge**: *nearby* at 16 sessions (3.2 Gbit/s offered, 1.9 carried, the server's two cores busy); *common*
  at 128 (2.56 Gbit/s offered): goodput fell to 12.1 Mbit/s a session with the server at 1.23 cores, so there the
  limit is the rig (the client's two cores, or the kernel's shaping), not the server; nothing is claimed at either.
  Below them the server carried 1.5 Gbit/s (nearby, 8) and 1.2 Gbit/s (common, 64) at about 1.7 cores.
* ***lan* is past the host's edge at one session, and nothing is claimed for it**: one connection carried 846 Mbit/s of
  1 000 on 1.19 cores (each datagram its own send, `--segmentation-offload false`), so the sender, not the link, is the
  bottleneck, and a refill stall cannot show as idle link time past what the CPU already leaves. The rule's edge test
  cannot catch it, since it compares with N = 1, itself host-bound. Its rows are shown, not read.
* **The sender did run out, and the link did not idle**: under the bound, 17 % of the frames on *nearby* at one session
  were handed to quinn with nothing unsent, yet Δ ties. *Theory, read after the run:* the bytes in flight
  (BBR keeps about 2 × the path's BDP) leave a queue at the bottleneck, so the link has that queue's time as well as
  the unsent bytes' before it idles; §1's T = U ÷ s is a lower bound on the time allowed, by about one round trip.
* **Run 1** (`lab/refill-load/rows/run-1/`, another runner, Intel Xeon 6973P-C): its valid cells (*nearby* 1–16,
  *common* 1 and 8, three rounds) give the same answer, every |Δ| ≤ 0.003, the edge at *nearby* 16.

**Limits.** A runner's times between arms only; no time here is a phone's or a deployment's. No device miss: the
lever reads cached bytes through the pool, so §2's device column (0.89 on home Wi-Fi, 1.78 on a 1 ms LAN) stays
theory. No CPU quota, no loss, no other process on the host; one series of 2.1–2.2 MB frames; whole fills only, no
asks during them; the bound polled every 1 ms as the lab builds it.

## 6 · Verdict and its scope

**Not needed below the host's edge.** On shaped links of 2–40 ms and 20–200 Mbit/s, up to 8 sessions at 200 Mbit/s and
64 at 20 Mbit/s on two server cores, with every read through the pool, the small bound leaves the link idle no more
than today's 10 MB does (|Δ| ≤ 0.6 % of a fill). §2's theory holds where it was tested, and is conservative by about a
round trip. Nothing is designed for refilling now. **Open, theory only:** the 1 ms link (§2's ratio 0.53 on a hit), which this host could
not drive at one session, and a device miss on a link of 1–2 ms (§2's ratio 0.89–1.78); if the bound goes into the
product for readers on the server's own network, a bound in time (§3) is the simplest answer. A host that drives 1 Gbit/s
a session (or segmentation offload on in both arms) decides the first; a run with a forced device delay (a lever the
store does not have) the second. A CPU quota's
stall stops today's sending too (§1), so it is no argument between the two.

## 7 · For the owner, in plain words

*Refill* is the server topping up what QUIC has to send. The server keeps a pile of bytes written but not yet sent; the
link takes from the pile; the server adds the next picture before the pile is gone. Today the pile can be 10 MB, which
lasts a tenth of a second to seconds. With the small bound the pile is under one congestion window, which lasts about two round trips: 2 ms
on a fast local network, 80 ms on a phone 40 ms away. The drawing at the top shows both.

The worry was that a busy server, or a disk that is slow to give the next picture, would take longer than that, and
the link would stand idle. The arithmetic says the round trip decides, not the speed: on any link of 10 ms or more the
server needs under a fifth of the time it has, and only on a 1–2 ms local network with a picture not in memory might it
be late. The run on a test machine (on links of 2 ms and more; the 1 ms one was faster than the machine could send) raised the readers until the server's two cores were full (16 readers at 200 Mbit/s,
or 64 at 20 Mbit/s): the link was idle as often with the small pile as with the big one, within about 1 % of the
download's time. Even when the pile did run empty for an instant, the bytes already on their way kept the link busy.

So nothing needs building for this now. If the small bound is ever taken in for readers next to the server, keep the
pile at least a few milliseconds deep (a bound in time); that is one line of arithmetic, not a new part.

