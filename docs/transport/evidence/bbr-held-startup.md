# BBR held in Startup by the send window

Question, 2026-12-31: when the send window W (the list's limit on what is under way) holds the sender, quinn's BBR
counts every acknowledgement as application-limited, so it never sees the three rounds without growth that end
Startup, and Startup's `self.cwnd += bytes_acked` grows the window by every acknowledged byte. Does growing Startup's
window only on acknowledgements that are not application-limited remove that, and does it cost any link?

**The decision.** Whether `patches/quinn-proto-0.11.19-startup-app-limited.patch` is kept in the server. Kept if a test
on quinn's own stack shows the held window grow without it and not with it, and the model of the list beside the
controller shows no link's queue, loss or use worse than the unpatched run's spread. Written 2026-12-31 by the session
that wrote the patch.

## 1 · Sources and theory

* RFC 9002 §7.8, **quoted** (rfc-editor.org, fetched 2026-12-31): "When bytes in flight is smaller than the congestion
  window and sending is not pacing limited, the congestion window is underutilized. This can happen due to
  insufficient application data or flow control limits. When this occurs, the congestion window SHOULD NOT be
  increased in either slow start or congestion avoidance."
* quinn-proto 0.11.19, **read**: `congestion/bbr/mod.rs` `check_if_full_bw_reached` returns at once when
  `app_limited`; Startup's branch of `calculate_cwnd` adds `bytes_acked` under a guard that compares the gain 2.885
  with a window in bytes, so always holds; `window()` ignores the recovery window in Startup. `connection/mod.rs` sets
  `app_limited = buf.is_empty() && !congestion_blocked` at the end of every `poll_transmit`, pacing counting as
  blocked.
* **Theory:** with W under the window before Startup ends, Startup never ends and the window grows without bound; W is
  then the only limit. The patch passes `on_end_acks`'s flag to `calculate_cwnd` and skips Startup's growth when it is
  set. ProbeBw, ProbeRtt, Drain, the pacing rate and the recovery window are unchanged.

## 2 · On quinn's stack (measured, loopback)

Test `bbr_held_in_startup_by_the_send_window_grows_no_window` (`server/src/transport/server.rs`): a raw QUIC server
under `bbr`, initial window 4 MiB, W = 64 KiB, initial RTT 1 ms, filling a stream to a quinn client on loopback; after
2 MiB read, 16 MiB more are sent.

| arm | runs | window after 16 MiB |
| --- | --- | --- |
| patched | 14 of 14 | 4 194 304 B, the initial window |
| patch left out of `scripts/patch_crate.sh` | 5 of 5 failed | 23.2–23.3 MB |

**Fixture and limits:** one cloud container, debug build, loopback, no loss; W far under the initial window so every
acknowledgement is application-limited from the first. The initial RTT of 1 ms is needed: at quinn's 333 ms the pacer
binds before the first sample, the rounds count as not application-limited, and BBR leaves Startup by its own rule in
about half the runs (seen at an initial window of 240 kB and 4 MiB). In those runs the window still grew, in ProbeBw
and with the flag set (§4). Times here are not a reader's.

## 3 · In the model (model, interleaved)

The model of the list beside the controller (`wsim.rs`: quinn's own `Bbr`, `Cubic`, pacer, RTT estimator and
application-limited rule beside a drop-tail link and a pretend receiver; it lacks a real receiver's acknowledgement
timing, jitter, any loss but the queue's, and a phone; its BBR without W is distrusted, as its bandwidth sample reads
half the link's rate) run inside crates.io's quinn-proto 0.11.19 as published (u) and with the patch (p), two runs an
arm in a seeded order (p u u p): eight links (the seven of `regions` and `near-short`), Cubic and BBR, W of 2 MiB,
4 MiB, 10 MB and none, five phases; plus its late-acknowledgement and two-session runs. 416 rows an arm.

* **The spread is 0:** the model is deterministic; both runs of an arm give the same rows, and arm u reproduces the
  rows published with the model byte for byte.
* **The patch moves 2 of 416 rows**, both the second session on `slow-deep` (5 Mbit/s, 40 ms, 2 MB queue) with W 2 MiB,
  0–10 s: window peak 5 431 → 3 307 kB, the share of acknowledgements application-limited 0.47 → 0.40, network queue
  2 205 → 2 204 ms, loss and use unchanged. No row is worse.
* **c725 at 2 MiB was not held in Startup.** A trace of the patched arm (103 Mbit/s, 26 ms, a 9.3 MB queue) shows BBR
  out of Startup by 0.75 s; from there the window grows about 6.4 MB/s in ProbeBw, with the flag set, because its target
  carries the acknowledgement-aggregation term: the bandwidth estimate stands at 6.4 MB/s, half the link's, so every
  acknowledgement arrives faster than expected, the aggregation epoch never resets, and the term grows by what is
  acknowledged. This is the same growth the loopback runs that left Startup showed (§2), so it is quinn's and not only
  the model's. The patch does not touch it; the earlier reading that the window grew in Startup there is corrected
  beside it.
* **Exploratory**, not a verdict, one run: the same rule applied to ProbeBw's growth too keeps c725 2 MiB's window at
  5.1 MB (63 MB without) with its queue, loss and use unchanged, but it moves 99 of the 320 BBR `regions` rows, both
  ways: one phase's loss up to +0.22 (`mid-deep`, 4 MiB, the quiet phase) and its queue up to +931 ms (`slow-deep`,
  2 MiB, the quiet phase), others down to −0.17 and −688 ms. It is no free fix; whoever takes it measures it.

Raw rows, the script and the trace: `docs/queue/BBR-HELD-STARTUP-FIX/` on `claude/work-ledger` (`ab.sh`, `rows.tsv`,
`compare.txt`, `trace_c725_2MiB.txt`, `exploratory_*`), at `f08ffd5bb7`.

## 4 · Verdict, with its scope

**Kept.** The patch does what RFC 9002 §7.8 asks of Startup: on quinn's stack a sender held by W from the first round
no longer grows its window without bound (measured, loopback, one container), and no row of the model is worse
(model, spread 0). **Scope:** it matters only when W binds before Startup has ended, which on the model's links happened
once (a second session on a slow deep link); the window the brief found growing at c725 grows in ProbeBw instead, from
the aggregation term, and that growth is a further fix's to settle (RFC 9002 §7.8 again, or the BBR drafts' cap on that
term), measured on its own.
While W binds, a larger window changes what is under way by nothing, so neither growth changes the network queue
directly; the pacer, which follows the window, is where it would show, and the model shows little of it.

## For the owner, in plain words

Our BBR had a rule that, when the list's own limit is what holds the sender back, let its window grow forever in its
first phase. The fix stops that growth and is shown on the real stack by a test that fails without it. But in the model,
on the link where we thought this was happening, BBR had already left that phase: its window grows for a second, related
reason (it believes acknowledgements arrive early). The fix is right and harmless, yet it does not remove that second
growth. Stopping that one too is a separate change, now queued; in a first try it shrinks the windows but moves the
model's queues and losses both ways, so it has to be measured before anyone keeps it.
