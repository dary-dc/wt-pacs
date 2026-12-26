# PHONE-SITTING-C-RESTATED-FIX-REVIEW: findings

Blind review, 2026-12-26, of the fix PHONE-SITTING-C-RESTATED-FIX (ledger `793ace745`, `0d4f8a311`) to
`docs/queue/PHONE-SITTING-C.md` (from `ce199fb37`), against `docs/queue/PHONE-SITTING-C-RESTATED-REVIEW/findings.md` and the
fix's brief. Read against `server/src/transport/bounded_classify.rs` at `d003f2b47`, `server/telemetry/src/cc_trace.rs` at
`9c7399ff8`, `server/src/transport/{restart,tuning}.rs` and `server/src/main.rs` on `claude/release-v0`, and quinn-proto 0.11.19's
published source (`src/connection/mod.rs`, `src/connection/paths.rs`, `src/congestion/cubic.rs`, `src/congestion.rs`).
Nothing run; no phone, no host.

**Verdict: B1 and B2 closed, m1–m5 done as worded, nothing outside the brief changed; no blocker.** Four minors below
(M1 the weightiest), for the gathering row; M1 should land before the sitting runs. Nothing to merge: the work is a ledger page.

## B1, against `bounded_classify.rs` word for word: closed

* Every quoted line matches `d003f2b47`: the skip `if !persistent && lost_bytes > 0 && self.met_no_queue() &&
  !self.round_over_bound() { return; }` after `self.round_lost += lost_bytes;` (lines 92–94); `met_no_queue` (line 61);
  `queue_threshold`'s `(min_rtt / 8).clamp(Duration::from_millis(4), Duration::from_millis(16))` and its RFC 9406 §4.2 doc
  line (13–15); `round_over_bound` (66) and `LOSS_THRESH` 0.02 (11); "A round ends with the first acknowledgement of a packet
  sent after it began" (23); `note_end_acks` taking the batch's `in_flight` and zeroing the lost bytes (52–57). The 32 ms and
  128 ms break points follow from the clamp (D). "at most 2 %" is the negation of `>`: right.
* Fact 1 as two counts, outcomes read on the estimate with the upper bound beside it (§What each result leads to): done.
* The round's rebuild (derived, labelled): quinn-proto 0.11.19 `on_ack_received` calls `on_end_acks` (line 1531) before
  `detect_lost_packets` (1556), as the page says; the wrapper's `lost` (`cc_trace.rs` line 140) is the running sum of the
  events' `lost_bytes`, so the join by bytes is exact for an event with bytes. The row's `t_us` is from the connection's
  `started`, the event's `now_ns` CLOCK_MONOTONIC: different origins, as said. `sent = t_us − rtt_latest_us` holds because
  `on_ack` and `on_end_acks` get the same `now`. The first round at the first row matches `round_start: None`. Every lost
  ack-eliciting batch raises one event with all its bytes (`detect_lost_packets`, lines 1803–1812), so no loss escapes the sum.
* `losses.py` line 63's missing ceiling named for SITTING-C-TOOLS, and that brief amended: done.

## B2, the quiet sample against the trace's fields: closed

* The fields: B13's `Row` (`cc_trace.rs` 16–29 at `9c7399ff8`) has neither the batch's last round trip nor any in-flight at
  send; the wrapper sees `on_ack`'s `sent` (129–132). As the page says. `in_flight_at_send` is named for B14 and in
  SITTING-C-TOOLS item (1); without it fact 3 is owed, said in the table, the fallbacks and §For the owner.
* 12 000 B: `initial_window: 14720.clamp(2 * BASE_DATAGRAM_SIZE, 10 * BASE_DATAGRAM_SIZE)` (`cubic.rs` 266),
  `BASE_DATAGRAM_SIZE: u64 = 1200` (`congestion.rs` 105), quoted right. `cubic-restart` builds from quinn's `CubicConfig`
  (`restart.rs`), and `tuning.rs` sets an initial window only when `--initial-window-bytes` is given; `upc` passes none.
  `cubic-restart` restarts slow start only after a silence with bytes owed, not after an idle spell (`restart.rs`,
  `on_sent`), so a read step does begin with the grown window, as the page's reason why the row's own `in_flight` cannot stand in.
* W recomputed: 96 000 bit ÷ 20 Mbit/s = 4.8 ms, ÷ 50 = 1.9 ms. P3's refutation is one-sided and valid (the sample's
  own queue only adds delay). The wake is defined and reported apart.

## m1–m5: as worded

m1: the table and the fallbacks give facts 1 and 2 to B13 with `WTPACS_CC_TRACE` set; the falls read `delivered`,
`srtt_us`, `min_rtt_us`, all in B13's row: right, and further than the review asked. m2: three fallbacks; the no-tools one
recomputed, 2 × 9 × 40 s = 12 min + 25–30 min, 9 × 89 MB = 0.80 GB. m3: the old C row and item 6 marked replaced, the
total 11.8 GB and 10.3 h recomputed (0.6+0.3+2.4+1.8+5.0+0.3+1.4; 90+105+95+100+105+60+60 = 615 min), the reruns'
17.2 = 11.8 + 5.4. m4: per batch, the falls' srtt from the same row. m5: labelled derived (but see M2).
The commit's other changes (the decision's lines 20 and 22, the read arm's wording, `CC_TRACE` on either build, §For the
owner) follow B1, B2, m1 or m5; nothing else in the page, the short-sitting page or the queue file changed.

## Minors (for the gathering row)

* **M1. On mobile every quiet sample follows a wake, so "wakes apart" separates almost nothing there.** A read step is
  every 937 ms and its 1.23 MB frame takes 0.2–0.5 s at 20–50 Mbit/s (D), so each step starts after 0.44 s or more with
  nothing in flight, over the page's 100 ms DRX bound: each step's first row is a wake, and the quiet samples (the
  step's first window) are the packets sent with the woken one, which the page itself says the wake's delay may reach.
  So on the mobile half fact 3 is the delay a sender sees when the page is quiet, the radio's wake included, not the
  link's noise alone; P3's mobile prediction cannot tell a scheduler from DRX. Not a blocker: the refutation (p90 ≤ q*)
  stands, and each outcome's action holds whatever the cause (a delay signal that sees the wake still fails when the
  page is quiet; the classifier then errs toward cutting). *Ask:* say so in §The quiet sample and P3, and word fact 3's
  mobile outcome as "with the wake", or drop the claim to report the wake apart on mobile.
* **M2. m5's scaling applies to a count, not to the fraction.** `lost_packets ÷ sent_packets` is per packet and needs no
  scaling; a per-round figure is `lost_packets × rtt_us ÷ 250 ms` (lost packets a round trip). The review's own m5 wording
  carried this; the page should say which.
* **M3. The upper bound omits `!self.min_rtt.is_zero()`.** Before a connection's first acknowledgement the wrapper's
  `min_rtt` and `rtt_latest` are both zero (`cc_trace.rs` 214–218; quinn's `RttEstimator::min()` is never zero afterwards,
  `paths.rs` 303–309), so an event then would pass `rtt_latest_us < min_rtt_us + q*` though the candidate cuts. Add
  `min_rtt_us > 0` to the upper bound (rare; one line for SITTING-C-TOOLS' reader).
* **M4. `in_flight_at_send` is one bound short of a definition.** Whether the packet's own bytes count is not said (at
  most 1 200 B of difference against 12 000), and the wrapper's running in-flight (theory) also misses a lost MTU probe,
  which quinn removes from flight with no congestion event (`mod.rs` 1816–1821). For SITTING-C-TOOLS: define it as
  quinn's in-flight just before the send, and take it from quinn's own `on_end_acks` value at each batch.

## For the owner, in plain words

The fix to the phone test's plan does what the review asked. The newer sending rule is now described exactly as the code
has it, and its possible gain is counted two ways, a ceiling and a closer estimate. The delay measured when the viewer is
quiet now leaves out the viewer's own burst. One thing to know before the test is run: on mobile data, the phone's radio
dozes between the viewer's steps. The quiet-time delay there will include the radio waking up, and the test cannot
separate the two. It still answers the practical question, whether a delay-based rule copes when the viewer is quiet;
it cannot say why. That and three smaller wording points are left for the clean-up row. Nothing blocks the test.
