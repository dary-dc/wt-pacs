# Does the controller candidate settle where its rule says, on a relay?

The candidate for the product after the release, as decided on 2026-12-26 by the controller decision (its §5): Cubic
with slow start restarted after a silence (`cubic-restart`), skipping the cut on a loss that met no queue, unless the
round has lost more than 2 %. It is `--congestion cubic-classify-bound`, built only under `lab-levers`
(`server/src/transport/bounded_classify.rs`). Nothing here changes a default.

## 1 · Where it comes from

No upstream or fork carries this controller: the decision cites none, and the literature's loss-differentiating
TCP variants were not read for it. So it is written by us, over quinn 0.11's public `Controller` trait, from three
sources, each quoted verbatim:

* **The queue test** — RFC 9406 (HyStart++) §4.2: *"RttThresh = max(MIN_RTT_THRESH, min(lastRoundMinRTT /
  MIN_RTT_DIVISOR, MAX_RTT_THRESH))"*, with *"MIN_RTT_THRESH = 4 msec"*, *"MAX_RTT_THRESH = 16 msec"*, *"MIN_RTT_DIVISOR
  = 8"*, as `lab/cc-classify` already used it: a loss whose last
  acknowledged packet took less than the minimum RTT plus that threshold met no queue. The 16 ms ceiling is not
  applied, as in `lab/cc-classify`.
* **The bound** — draft-ietf-ccwg-bbr-04 (20 October 2025) §2.7: *"BBR.LossThresh: A constant specifying the maximum
  tolerated per-round-trip packet loss rate when probing for bandwidth (the default is 2%)."* §5.5.10.2:
  *"IsInflightTooHigh(): return (RS.lost > RS.tx_in_flight * BBR.LossThresh)"*, where *"RS.tx_in_flight is the
  C.inflight value when the most recently ACKed packet was sent"* and `RS.lost = C.lost - P.lost /* data lost since
  transmit */`. Here P is the round's first packet: the bytes lost since the round began against the bytes in flight
  when it began. A round ends with the first acknowledgement of a packet sent after it began, as `loss_bound.rs`
  counts it. The draft's per-packet form (a record per packet in flight) was not taken: more state for the same
  bound.
* **The cut** — RFC 9438 (CUBIC) §4.6: *"The parameter β_cubic SHOULD be set to 0.7"*. quinn's Cubic has `BETA_CUBIC: f64 = 0.7` (quinn-proto 0.11.19 `src/congestion/cubic.rs`).

Cubic in quinn paces at its window over the smoothed round trip, so there is no pacer to carry.

## 2 · What is carried

**Measured (counted 2026-12-26):** `bounded_classify.rs` is 147 lines without its tests, of which 114 are code (the
rest blank or comment); its ten tests 145 lines. `tuning.rs` +20 and `main.rs` +15 (variant, factory arm, name, three
tests), `mod.rs` +2. No new dependency; the default build has none of it (a test there refuses the flag).

**An upgrade of quinn (sourced, read 2026-12-26):** quinn `main` at `72f03d4` is quinn-proto 0.12.0, unreleased
(crates.io's newest is 0.11.19; wtransport's newest, 0.7.2, is on 0.11). Its `Controller` trait differs from 0.11.19's
in three places: `on_congestion_event` gains `is_ecn: bool`; a new `fn on_spurious_congestion_event(&mut self) {}`,
*"called when all packets that were deemed lost (for instance because of packet reordering) are acknowledged after
the congestion event was raised"*; `ControllerMetrics` gains `bandwidth_estimate: Option<u64>`. For this controller
that is about six lines (derived): the CE test reads `is_ecn` in place of `lost_bytes == 0`, the new call is
forwarded to the inner controller (else Cubic's undo is lost), the metrics pass through as they do. The cost of the
upgrade is wtransport's move to quinn 0.12 and the four patches under `patches/` (235 lines), not this controller.

## 3 · The unit tests, and their mutations

Ten tests in `bounded_classify.rs`, one each for: a loss that met no queue keeps the window; one behind a queue cuts
by β = 0.7 exactly; q* at 20 ms and 200 ms minimum RTT on both sides of the bar; the third loss of a round with 100
packets in flight cuts and the first two do not (`>`, not `≥`); an acknowledgement of an older packet does not end
the round; a newer one does and the count restarts; persistent congestion and a CE mark always cut; no skip before a
minimum RTT, even for an acknowledgement under 4 ms; it wraps what it is given. `tuning.rs` checks it wraps
`cubic-restart` and the initial window reaches it; `main.rs` that the flag parses under `lab-levers` and not without.

**Measured (2026-12-26):** twelve mutants, each run against the ten tests; every one fails at least one:

| mutant | fails |
| --- | --- |
| bound `>` → `≥` | `past_two_percent…`, `a_new_round…` |
| no bound | `past_two_percent…`, `an_older_packet…` |
| bound 3 % | `past_two_percent…`, `an_older_packet…` |
| the count not reset at a round's end | `a_new_round…` |
| any acknowledgement ends the round | `an_older_packet…` |
| a fixed 10 ms q* | `the_threshold_is_rfc_9406s` |
| `≤` at q* | `the_threshold…`, `a_loss_behind_a_queue…` |
| persistent congestion may skip | `persistent_congestion_always_cuts` |
| a CE mark may skip | `a_ce_mark_always_cuts` |
| a skip before any sample | `no_sample_no_skip` (survived the first form of the test, which had no round; the test gained a sub-4 ms acknowledgement with no minimum RTT, and then failed it) |
| losses not counted | `past_two_percent…`, `an_older_packet…` |
| never skip | three tests |

## 4 · The relay check: protocol (2026-12-26, by the session that built the controller)

*Who and when, plainly:* the builder wrote this protocol at 04:10 UTC, five minutes after the run began and after one
8 s smoke round of every cell (not kept) had been seen; the model's 0, 1 and 3 % rows were computed before the smoke,
its 0.1 % row after it. So this is not a pre-registration in `CLAUDE.md`'s sense. It chooses between nothing, so the
advocate rule is not invoked; the review row re-checks it blind.

**Fixture.** `lab/candidate-relay/run.sh OUT 5 1`: `lab/scripts/link_impair.py` (userspace, no root) at 20 Mbit/s each
way, 25 ms one way (50 ms round trip), a 50-packet tail-drop queue (≈ 29 ms at the rate), iid loss on each direction
at 0, 0.1, 1 and 3 %. A debug `series-server --features lab-levers` serves 300 random 64 KiB frames; `window-harness
--mode saturate --depth 8 --read-bps 0` reads for 30 s. Arms `cubic-restart` and `cubic-classify-bound`, both at
quinn's 12 000 B start; per round the cells in a seeded order and the arms in a seeded order inside each cell; five
rounds. Per run: bytes read in the dwell (Mbit/s), the to-client queue's sojourn p50 and p99 (the relay's tally), and
the server's sent, lost and congestion events. Raw rows: `lab/candidate-relay/rows/2026-12-26.tsv`.

**Predictions (derived, `lab/candidate-relay/round_model.py`:** a round-by-round RFC 9438 window, iid loss, one cut a
round, no slow start; the Mathis rate beside it):

| loss | `cubic-restart` | `cubic-classify-bound` | what it would mean |
| --- | --- | --- | --- |
| 0 % | ≈ 20 Mbit/s, queue standing (≈ 22 ms mean) | the same | no loss meets an empty queue: the two are one controller |
| 0.1 % | ≈ 9.5 (Mathis 8.96) | ≈ 20, queue standing as clean | the rule works: random loss under the bound is not cut |
| 1 % | ≈ 2.9 (Mathis 2.83) | ≈ 2.9, the same | **the bound defeats the rule**: under ~50 packets in flight one loss is over 2 %, so the window falls into Cubic's own rate and stays |
| 3 % | ≈ 1.6 (Mathis 1.64) | ≈ 1.6, the same | over the bound it is Cubic, as specified |

**Read as:** each arm's median of five per cell. The candidate *settles where its rule says* if it is within ±25 % of
its 0.1 % and 3 % predictions and its clean cell within ±10 % of `cubic-restart`'s. At 1 % the model predicts no
gain; a candidate median ≥ 1.5 × `cubic-restart`'s refutes that prediction (and the model's no-slow-start premise
is then the first suspect). The host saturates where the relay's own thread does: `docs/rig-limits.md` §3 calibrates
it at 20 Mbit/s; nothing is claimed above that rate or for any other round trip or queue.

## 5 · Results (measured, 2026-12-26 04:05–04:28 UTC, an agent container: 4 vCPU, no root)

Medians of five, Mbit/s read in the 30 s dwell, and the to-client queue's sojourn (p50 · p99, ms); the ratio is the
candidate's over `cubic-restart`'s in the same round:

| loss | `cubic-restart` | `cubic-classify-bound` | ratio per round | predicted (D) | verdict |
| --- | --- | --- | --- | --- | --- |
| 0 % | 19.40 · 17.7 · 28.2 | 19.40 · 17.2 · 28.2 | 1.00 × 5 | the same, queue standing | holds |
| 0.1 % | 8.88 [8.41–11.27] · 0.6 · 27.7 | **17.90** [12.27–18.61] · 1.1 · 22.9 | 2.10 2.02 1.22 2.07 1.60 | 9.5 · ≈ 20 | holds: the rule works |
| 1 % | 2.71 [2.55–2.97] · 0.6 · 2.9 | 3.08 [2.39–3.37] · 0.6 · 3.6 | 0.94 1.13 0.99 1.12 1.22 | 2.9 · 2.9 | holds: **no gain**, ×1.14 against the 1.5 that refutes |
| 3 % | 1.45 [1.31–1.56] · 0.6 · 2.1 | 1.50 [1.42–1.80] · 0.6 · 2.3 | 1.08 1.15 1.05 1.10 0.99 | 1.6 · 1.6 | holds: Cubic again |

The clean cell's 19.40 is the relay's 20 Mbit/s less the packets' headers; each arm's bytes are the same to the frame,
so both sit on the link. Cubic's measured 1 % and 3 % cells are within 5 % and 12 % of the Mathis rate (2.83, 1.64).

**Verdict, with its scope.** On one relay at 20 Mbit/s, 50 ms and a 50-packet tail-drop queue, iid loss, the candidate
settles where its rule says in every cell: the same as `cubic-restart` clean and over the bound, twice its rate at
0.1 % random loss. **At 1 % it gains nothing**, as the model predicted: with fewer than 50 packets in flight one loss
is already over 2 % of the round, so once the window falls there every random loss cuts and the window stays at
Cubic's own rate (derived; the run agrees). The decision's table marks the candidate's random-loss cell "✔ by design
under the bound"; on this link that holds at 0.1 % and not at 1 %. What decides the bound's bite is the window in
packets, so a longer or faster path (more in flight) moves the line (theory, not run). The candidate also brings back
the standing queue a clean Cubic keeps (p50 1.1 against 0.6 ms at 0.1 %), as designed: it stops cutting for a loss
that is not the queue's, so it fills the queue until the queue drops.

**Not covered:** a real phone link, a queue other than tail drop (K4's CoDel), a fall of the rate, reordering, a
round trip other than 50 ms, a rate above 20 Mbit/s, bursty loss, the page; a debug server build (the send path is
not the bottleneck at 20 Mbit/s: both arms sit on the link clean).

**An option, not built (derived):** the same model with the bound never under one packet (`max(2 % × in flight, one
packet)`) gives 7.7 Mbit/s at 1 % but also 3.8 at 3 %, 2.3 × Cubic's: it buys the 1 % cell by giving up "over 2 % it
is Cubic again" on small windows. Which matters more is the owner's question; K3's links decide it.

Raw rows: [`lab/candidate-relay/rows/2026-12-26.tsv`](../../../lab/candidate-relay/rows/2026-12-26.tsv). The 8 s smoke
rounds are not kept.

## For the owner, in plain words

The candidate is built and switched on only in lab builds. It is our own code (about 115 lines), since nobody has
published this exact controller. It does what it promises on a link that loses one packet in a thousand: about twice
as fast as today's Cubic. On a link that loses one in a hundred, it is no faster, because its safety limit of "at
most 2 % lost per round trip" trips on a single lost packet once few packets are in flight. Loosening that limit
would fix the one-in-a-hundred case but would also make it pushier on links that lose more, which is what the limit
is there to prevent. Moving to a newer quinn would cost this code about six lines; the real cost of that move is
elsewhere.
