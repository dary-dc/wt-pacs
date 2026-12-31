# BBR-BANDWIDTH-SAMPLE-FIX-REVIEW: findings

Blind review, 2026-12-31, of `claude/bbr-bandwidth-sample` at 5f37568098 (draft PR 1108 into `claude/release-v0`),
by a session that wrote neither LIST-LIMIT-AND-CONTROLLER-FIX nor the fix. Labels: **read**, **run**, **theory**.

## Holds

* **The patch, read** against crates.io quinn-proto 0.11.19 (sha256 0e750cca…befbe): `on_packet_acked`
  (`connection/mod.rs` 1613–1625) passes every ack-eliciting packet of one ACK frame to `on_ack` with the `now` of
  `on_ack_received` (called at 2718 and 2815 per frame), and `on_end_acks` follows once (1531). The guard moves
  `prev_total_acked` and `prev_acked_time` only on a new `now`, so the frame's last packet carries bytes-of-the-frame ÷
  time-since-the-previous-frame and the earlier partial samples are smaller: the max filter keeps the whole one. Frames
  read at one `now` (one receive batch) count as one. Nothing else of BBR moves; the branch changes only what the brief
  names (patch, `build.rs`, `patch_crate.sh`, one gate step, the evidence, design.md's line, the line doc).
* **The model, rerun** (`ab.sh` as pushed, order p u u p): 2 496 rows, byte-identical after sorting to the fix's
  `rows.tsv` (md5 ef91bb50…). Recomputed from them: Cubic's 208 rows unchanged; BBR rows losing over 1 %, 166 → 40;
  busy single-session median queue 102 → 41.5 ms, median loss 46.4 % → 0; c725 in ProbeBw: estimate 51.5 → 103.0
  Mbit/s, ack height 62 696 → 2 kB, window 63 032 → 674 kB at W 2 MiB, 4 MiB, 10 MB.
* **CI**: every gate job green on PR 1108 at 5f37568098 (read from the check runs). The branch contains
  `claude/release-v0`'s tip; the line doc is 12 285 bytes, under 12 288.
* **The simpler form**: a four-line guard over the existing fields is the smallest change that gives a per-frame rate.

## B1 · An ack rate over a short interval is not bounded by the send rate when sends share a `now` (blocker)

Read: the sample is `min(send_rate, ack_rate)`, and `send_rate` is skipped (`u64::MAX`) whenever the last two
`on_sent` calls carry one `now`. quinn's `poll_transmit` calls `on_sent` once per datagram of a GSO batch with one `now`
(`connection/mod.rs` 934–937), and the model's sender sends a pacer burst at one `now` (`wsim.rs` 234). So the evidence's
§1 line "`min(send_rate, ·)` bounds it by the sender's own rate" does not hold for a batching sender, which ours is.
Run (`compressed_acks.txt`, a unit stand-in, not a receiver): 12 MB/s, frames of 2 packets released 10 at a time 10 µs
apart every 2 ms. Sends one per 100 µs: both 12 MB/s. Sends in pairs at one `now`: patched 240 MB/s (20×), published
120 MB/s (10×). Theory: the overestimate is the published crate's too, and the patch multiplies it by the packets a
frame; the max filter then keeps it ten rounds and the window target is 2 × that BDP. Acknowledgements released in
bunches are what an aggregating radio does (Wi-Fi, cellular; theory, not measured here), and the model's receivers
release them only evenly (every 2 or 10 packets, or every 20 ms), so the model cannot show it. The draft's delivery
rate takes its interval as the larger of the send and the ack intervals for this reason (plan step 2 of the brief,
to be quoted with its section by the fix). Fix row: BBR-BANDWIDTH-SAMPLE-FIX-2.

## B2 · The test cannot fail on an overestimate (blocker, the same fix)

Run (`mutants.txt`): M3, `prev_total_acked` never moving (an ack rate of all bytes so far), passes the test as
pushed, because one send every 100 µs makes `send_rate` exactly the 12 MB/s asserted. M4–M6 fail as they should. With the
two packets of each frame sent at one `now` (`bw_estimation_paired_sends.rs`, one line changed) M3 fails at 1.8 GB/s and
the published update still fails at 6 MB/s.

## Minors (for the row that gathers them)

* m1: evidence §3 "c725 63 MB → 674 kB, with W or without": without W the published window ends at 21 562 kB
  (ack height 62 696 kB); 63 MB is with W.
