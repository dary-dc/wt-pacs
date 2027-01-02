# BBR's bandwidth sample across the packets of one ACK frame

Question, 2026-12-31: quinn's BBR takes an ack rate per acknowledged packet, but quinn hands it every packet of one
ACK frame with the same `now`. Does a sample taken once per frame read the link's rate, take away the window growth
that followed from reading half of it, and cost any link?

**The decision.** Whether `patches/quinn-proto-0.11.19-delivery-rate-sample.patch` (until 2026-12-31 evening
`…-ack-rate-per-frame.patch`, §5) is kept in the server. Kept if a test
shows the published estimate wrong and the patched one right at a steady rate, and the model of the list beside the
controller shows no link's queue, loss or use worse than the published crate's, except where the row says why. Written
2026-12-31 by the session that wrote the patch. Labels: **read** (code, file and line), **theory**, **model**.

## 1 · Sources and theory

* quinn-proto 0.11.19, **read**, `congestion/bbr/bw_estimation.rs` `on_ack`: every call sets `prev_acked_time` to the
  last call's `now` and `prev_total_acked` to the bytes before this packet, then takes
  `ack_rate = bw_from_delta(this packet's bytes, now - prev_acked_time)`; `bw_from_delta` gives `None`, taken as 0,
  for a zero interval. The sample is `min(send_rate, ack_rate)`, kept in a max filter unless application-limited.
* quinn-proto 0.11.19, **read**, `connection/mod.rs`: `on_ack_received` calls `on_packet_acked` for each newly
  acknowledged packet (1503–1528), which calls the controller's `on_ack` with one `now` (1620), then `on_end_acks`
  once (1531).
* **Theory:** with k packets a frame, the frame's first packet reads one packet ÷ the time since the previous frame
  and the other k − 1 read 0, so the estimate is R ÷ k at a steady rate R. The window target in ProbeBw and Drain is
  gain × BDP + `max_ack_height`, and `update_ack_aggregation_bytes` resets its epoch only when acknowledgements fall
  to the estimate; at R ÷ k they never do, so the ack height grows by about R − R ÷ k a second.
* **The patch** (one guard in `on_ack`): `prev_acked_time` and `prev_total_acked` move only when `now` differs from
  the last call's, so the rate spans the bytes the frame acknowledged so far ÷ the time since the previous frame, and
  its last packet carries the frame's whole sample. Frames read at one `now` (one receive batch) count as one, which
  is the rate they arrived at. Nothing else of BBR changes; the send rate is unchanged.
* **Theory, the risk:** a frame that follows another closely after a radio's batching reads a rate above the link's
  for that short interval; the max filter keeps it for its window. ~~`min(send_rate, ·)` bounds it by the sender's own
  rate.~~ **Corrected 2026-12-31 (blind review):** it does not for a batching sender: `send_rate` is skipped whenever
  the last two sends share a `now`, which a GSO batch (`connection/mod.rs` 934–937) and the model's pacer burst do, so
  frames released in bunches read 20× the link (§5). Not measured on a real receiver.

## 2 · The test

`ack_frames_of_two_packets_estimate_the_steady_rate`, added by the patch to `bw_estimation.rs` and run by the gate in
the crates.io crate with the patches applied: one packet of 1 200 B sent every 100 µs (12 MB/s), each ACK frame
acknowledging two at one `now`, a round trip of 100 packets. Patched: passes. The published update: estimate
6 000 000 B/s, fails. Mutated (bytes counted from each packet, time from each frame): 6 000 000 B/s, fails.

## 3 · The model, published against patched

`wsim.rs` of the list's controller study with its BBR mode trace (`WSIM_MODES=1`), inside quinn-proto 0.11.19 as
published and with this patch alone; the other patches of `patched/quinn-proto` are not in either arm. Two runs an
arm, interleaved in a seeded order (p u u p). **Fixtures and limits:** the model's links (eight, 5 to 309 Mbit/s, 26
to 150 ms, network queues 64 kB to 9.3 MB), its receiver (an acknowledgement every 2 packets or after 25 ms; variants:
every 10, or released every 20 ms), not Chromium's; MTU 1 200; no jitter, no loss but the queue's; W of 2 MiB,
4 MiB, 10 MB and none; one and two sessions. The model is deterministic: no run differed from its arm's other run. No
time from it is a reader's.

**Cubic's 208 rows are unchanged; all 208 BBR rows and all 208 mode rows move** (model).

* **The estimate** reads the link's rate on every link and receiver: 5, 20, 103 and 309 Mbit/s, where the published
  crate read half of each with an acknowledgement every 2 packets, a tenth with one every 10, and 0.5 Mbit/s when
  frames come every 20 ms (patched there: 20.2 and 103.7, within 1 %).
* **The ack height** falls from megabytes (3 MB at 5 Mbit/s, up to 249 MB at 309) to at most 12 kB, except where frames come every 20 ms: 50 kB at 20 Mbit/s,
  259 kB at 103, about the rate × 20 ms, the batching it is meant to cover.
* **The window in ProbeBw** is 2 × BDP: c725 (103 Mbit/s, 26 ms) 63 MB → 674 kB with W; without W the published
  window ends at 21 562 kB (ack height 62 696 kB), patched 674 kB (corrected 2026-12-31: "with W or without" was wrong).
* **Busy phases, one session (152 rows):** median mean queue 102 → 42 ms, median loss 46 % → 0, median use 0.983 →
  0.996. BBR rows losing over 1 %: 166 → 40 of 208.
* **Two sessions:** the two now share the link (0.40–0.60 each, from 0.13–0.34 against 0.65–0.87), the queue lower.

**Worse, and why** (`compare.txt`'s 43 flagged rows): the quiet phase's use 0.10 → 0.05 median is the published
crate's standing queue draining into it (its mean queue there 92 ms → 16, loss 21 % → 0), not a loss of service; the
second session's use falls to its half share; far at W 2 MiB while the rate falls to a quarter: mean queue 323 → 366
ms, loss 9.1 → 9.0 %. far with acknowledgements every 10 packets, W 10 MB: loss 48 → 53 %, and the quiet phase's queue
on far (W 4 MiB) and fast rises 10–15 ms.

**What still grows** (model, read from the trace): on far (103 Mbit/s, 150 ms) at W 2 MiB, and every 10 packets at W
up to 10 MB, the sender is held by W in Startup and the window grows to 119–206 MB: Startup's own growth, which the
held-Startup patch (`bbr-held-startup.md`, on `claude/bbr-held-startup`) removes. Run with both patches (exploratory,
one run): those 11 rows' window peak falls to 4–15 MB, no other row moves. The rest of the loss is BBRv1's 2 × BDP
against a queue under a BDP (fast, far), its 10-round max filter when the rate falls to a quarter, and on far a Drain
that quinn's pacer, which ignores BBR's pacing rate, never finishes ([`controllers-in-code.md`](../controllers-in-code.md)
§1): neither patch is about those.

Raw rows, the scripts and the comparison: `claude/work-ledger:docs/queue/BBR-BANDWIDTH-SAMPLE-FIX/` (`ab.sh`,
`rows.tsv`, `compare.py`, `compare.txt`, `summary.txt`, `both.sh`, `both_rows.tsv`, `mutants.txt`).

## 4 · Verdict

Superseded by §5's: the per-frame sample of §1–§3 overestimates when frames are released in bunches.

## 5 · 2026-12-31 evening: frames released in bunches, and the draft's delivery-rate sample

A blind review found the per-frame sample of §1 unbounded when sends share a `now` and frames arrive in bunches:
in a unit stand-in (12 MB/s, frames of 2 packets released 10 at a time, 10 µs apart, every 2 ms, sends in pairs),
240 MB/s per frame, 120 MB/s published. Written by the session that made this fix, not the patch's first author.

**Source,** draft-ietf-ccwg-bbr-04 (20 October 2025), §4.1.1.2.4, verbatim:

> Since ack_rate and send_rate both have data_acked as a numerator, this can be computed more efficiently with a
> single division (instead of two), as follows:
>
>     delivery_elapsed = max(ack_elapsed, send_elapsed)
>     delivery_rate = data_acked / delivery_elapsed

with, §4.1.1.2.3, `send_elapsed = (P.send_time - P.first_send_time)`, "the time of the first send in a flight of
data", and §4.1.2.3's `UpdateRateSample`, which takes the sample from "the most recently sent packet" of the ACK and
sets `C.first_send_time = P.send_time`.

**Step 1, tried first** (plan's simplest form, at `add8c70b91`): the per-frame sample's interval as the longer of the
frame's ack interval and the send interval between this frame's newest acknowledged packet and the previous frame's.
It passes the review's stand-in, but in the model below it reads 18.6× the link with bunched receivers, the same as
per frame (**model**): the sender sends a pacer burst or a Startup window at one `now`, so consecutive frames' newest
packets share a send time and the send interval is 0.

**The patch now** (`delivery-rate-sample.patch`, `bw_estimation.rs` only): the draft's per-packet sample. `on_sent`
keeps, per distinct send time, the bytes delivered so far, the last ACK's time and the newest delivered packet's send
time; `on_ack` finds the acknowledged packet's record by its send time (passed by quinn, unused until now), and the
newest delivered packet takes `delivered since ÷ max(ack interval, send interval)` from it. Not adopted from the
draft: resetting both times when nothing is in flight (the estimator does not know in-flight; after idle the interval
is longer, so the sample is lower), the `interval < min_rtt` rejection, and per-packet application-limited marks
(quinn's per-ACK flag is kept). Nothing else of BBR changes.

**Tests** (both run by the gate): `ack_frames_of_two_packets_estimate_the_steady_rate`, now with each pair sent at one
`now`, and `ack_frames_released_in_bunches_estimate_the_link`, the review's stand-in with true send times and bursts
of 1, 2 and 10. Both fail on the published update (6 MB/s; 120 MB/s); the second on per-frame (240 MB/s) and on step 1
(burst 10: 240 MB/s). Of eight mutants, five fail; the ack interval alone survives (the send interval never binds in
these fixtures), and two are equivalent here (`claude/work-ledger:docs/queue/BBR-BANDWIDTH-SAMPLE-FIX-2/mutants.txt`).

**The model,** §3's with two receivers added beside the even ones: frames of 2 packets held and released every 2 ms
or every 20 ms, 10 µs apart (`bunch2`, `bunch20`), on mid-short, c725 and far. Four arms, two runs each, interleaved
in a seeded order (n n u f u s f s): published, per frame, step 1, the draft's. Deterministic; the per-frame arm
reproduces §3's rows exactly. Fixtures and limits as §3. BBR rows, medians (**model**):

| receiver | estimate ÷ link: per frame → draft | queue ms: per frame → draft | loss: per frame → draft | rows losing > 1 % |
| --- | --- | --- | --- | --- |
| even, every 2 (160 rows) | 1.00 → 1.00 | 41 → 55 | 0 → 0 | 26 → 29 |
| every 10 | 1.00 → 1.00 | 38 → 52 | 0 → 0 | 3 → 3 |
| every 20 ms at one instant | 1.01 → 1.24 | 83 → 66 | 0 → 0 | 3 → 3 |
| bunched, 2 ms | 18.6 → 1.02 | 97 → 44 | 49 % → 0 | 9 → 3 |
| bunched, 20 ms | 18.6 → 1.28 | 96 → 71 | 44 % → 0 | 8 → 3 |
| two sessions | 1.00 → 0.53 (each; the fair share is 0.5) | 96 → 57 | 0 → 0 | 8 → 0 |

BBR rows losing over 1 %: published 180, per frame 57, step 1 57, the draft's 41, of 232. Cubic's rows are unchanged.
**Worse with the draft's sample:** the mean queue on the even receivers, per row −11 to +66 ms, median +12, 90th
percentile +45 (41 → 61 ms at 5 Mbit/s, 40 → 52 at 20), with the same median estimate and window; not traced, a
question for the review. Use falls 2–4 points with every-10, every-20-ms and bunched receivers (0.988 → 0.963 every
10). With frames every 20 ms the estimate reads 24–30 % above
the link (the batch's span against the sends it covers; theory). Rows, scripts and comparison:
`claude/work-ledger:docs/queue/BBR-BANDWIDTH-SAMPLE-FIX-2/` (`ab.sh`, `wsim.rs`, `rows.tsv`, `compare.py`,
`compare.txt`, `summary.txt`; step 1's own run in `step1/`).

**Verdict** (model and test, 2026-12-31): keep the draft's delivery-rate sample. It is the only arm that reads the
link within 30 % under every receiver of the model, and it removes the bunched receivers' 44–49 % loss; it costs 10–20
ms of mean queue on the even receivers. Scope: the model's receivers and links, not a phone or Chromium's
acknowledgement timing; a blind review is owed, and a run on a real link decides whether `bbr` stays the default
([`../design.md`](../design.md) §Open, T1).
