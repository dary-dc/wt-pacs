# BBR-BANDWIDTH-SAMPLE-FIX-2-REVIEW: findings

Blind review, 2026-12-31, by a session that wrote none of BBR-BANDWIDTH-SAMPLE-FIX, its review or FIX-2. Under review:
`claude/bbr-bandwidth-sample` 172c116c81 (PR 1108, draft into `claude/release-v0`), `patches/quinn-proto-0.11.19-delivery-rate-sample.patch`,
and FIX-2's rows on the ledger. **Verdict: holds.** No blocker; five minors below. Nothing merged.

## 1 · The interval, read

**Source,** draft-ietf-ccwg-bbr-04 (20 October 2025), fetched from ietf.org's archive, verbatim. §4.1.1.2.4:

> Since ack_rate and send_rate both have data_acked as a numerator, this can be computed more efficiently with a
> single division (instead of two), as follows:
>
>     delivery_elapsed = max(ack_elapsed, send_elapsed)
>     delivery_rate = data_acked / delivery_elapsed

§4.1.2.2 `OnPacketSent`: `if (C.inflight == 0) C.first_send_time = C.delivered_time = P.send_time` … `P.first_send_time = C.first_send_time`,
`P.delivered_time = C.delivered_time`, `P.delivered = C.delivered`. §4.1.2.3 `UpdateRateSample`: `RS.send_elapsed = P.send_time - P.first_send_time`,
`RS.ack_elapsed = C.delivered_time - P.delivered_time`, `C.first_send_time = P.send_time`, taken from the newest packet (`IsNewestPacket`);
`GenerateRateSample`: `RS.interval = max(RS.send_elapsed, RS.ack_elapsed)` … `if (RS.interval <  C.min_rtt) return  /* no reliable rate sample */`.
FIX-2's quote (evidence §5) is verbatim and its section numbers are right.

**Read** against crates.io quinn-proto 0.11.19 (`bw_estimation.rs`, `bbr/mod.rs` 395–432, `connection/mod.rs` 934–937, 1529–1531, 1614–1626,
`packet_builder.rs` 229):

* `on_sent` is called once per datagram with the `now` that `finish_and_track` stores as `time_sent`, and `on_ack` gets `info.time_sent`:
  the record found by send time is the packet's own. Packets of one ACK are passed in ascending number (`newly_acked.elts()`), so in send order.
* `ack_elapsed = now - p.acked_time` is the draft's `C.delivered_time - P.delivered_time`; `send_elapsed = sent - p.newest_acked_sent_time` is
  `P.send_time - P.first_send_time`; `newest_acked_sent_time` moves to the newest delivered send time as `C.first_send_time` does; the
  first send seeds both times, as the draft's `inflight == 0` branch does at start. **Equivalent to the draft's interval**, except:
* **Differences** (each measured below as an arm, model): (a) a sample per acknowledged packet in send order, not one per ACK from the newest
  packet; (b) no `interval < min_rtt` rejection; (c) no reset of both times after idle (FIX-2 names (b), (c); not (a)); (d) one record per
  distinct send time, the last state written (equivalent while no ACK is processed between two sends at one `now`).
* Nothing outside `bw_estimation.rs` changes; the removed `total_sent`/`prev_*` fields have no other user in the crate (grep). The design line,
  build.rs and `patch_crate.sh` follow the rename; no other reference to the old patch name but the evidence's own history line.
  CI on 172c116c81: gate (product, native, lab), deploy, parts all success (read via the API).

## 2 · Tests, mutated again

FIX-2's two tests pass on the patched crate. This review's own mutants R1–R11 (none of FIX-2's D1–D8), and two probe tests
(`review_probes.rs`): A, a sender at twice the link into a 12 MB/s queue, each packet acknowledged; B, acknowledgements leaving in batches
alternately held and prompt. Rows: `mutants.txt`, `mutants.py`.

* Killed by FIX-2's tests: R4 (this packet's bytes only), R5 (the sum of the intervals), R9 (the ack interval doubled).
* **R10, the ack interval × 0.8 (a 25 % overestimate wherever the ack interval binds), survives FIX-2's tests**; probe A kills it
  (15.0 MB/s of 12). In both FIX-2 fixtures the sender sends at the link's rate, so either interval alone gives the rate.
* Survive all four tests: R3 and R7 (the send interval always 0, FIX-2's D1 class), R11 (the send interval × 0.8): no fixture, FIX-2's nor
  probe B, makes the send interval bind. Theory (derived from §4.1.2.3): it binds only when the newest packet delivered at P's send had a
  longer RTT than P, which per-packet records make rare. R1 (the record before the packet's own), R2 (records never drained), R6 (ties
  rejected) survive: equivalent in these fixtures. R8 (the app-limited flag ignored) survives: the tests never set it, as before the patch.

## 3 · The model's rows, recomputed

FIX-2's `compare.txt` and `summary.txt` recompute byte-equal from its `rows.tsv` with its scripts; the loss counts (180, 57, 57, 41 of 232)
and the §5 table re-add by hand. This review reran the model (`ab.sh`: FIX-2's `wsim.rs`, `bbr-modes.patch`, the pushed patch; arms
n, d the ack interval alone, g with the draft's `min_rtt` rejection using quinn's `RttEstimator::min`, e one sample per ACK; two runs each,
seeded order e e n d n g d g; `arms.py`). Fixtures and limits as FIX-2's: the model's receivers, MTU 1 200, deterministic, no time a reader's.
Same machine, interleaved (`rows.tsv`, `compare.txt`):

* **n reproduces FIX-2's arm n exactly**: 696 of 696 keys, all four runs identical; Cubic's rows equal in every arm.
* **g** (with the rejection) equals n in every receiver's medians and loss count; **e** (one sample per ACK) is within 0.04 of n's estimate
  (bunch20 1.24 against 1.28), queue within 4 ms. Differences (a) and (b) cost nothing measurable here.
* **d** (the ack interval alone) reads higher where frames come in batches: radio20 1.24 → 1.28 median, bunch20 max 1.29 → 1.39, one more
  even row losing over 1 % (30 against 29): the send interval does bind in the model, slightly.
* **The even receivers' extra queue** (+12 ms median, FIX-2's "not traced"), traced (model, `trace.py`, `trace.txt`): in 133 of 137 even mode
  rows ending in ProbeBw under both arms, the window's change is the ack height's change (median +12 kB, from 0) plus gain × BDP's (median 0).
  The per-packet sample spans a flight, so acknowledgements arriving a frame at a time now run ahead of it and BBR's aggregation term adds
  about 12 kB of window; per frame, each frame set its own rate and the term stayed 0. That is the draft's design working, not a defect;
  g and e do not change it.

## 4 · Minors (none blocks; for the row that gathers minors)

* m1 · Add probe A (`review_probes.rs`) to the patch's tests: it kills R10, an overestimate FIX-2's tests let through.
* m2 · No test makes the send interval bind (D1, R3, R7, R11 survive), though the model shows it binds (d arm). A fixture where the newest
  delivered packet's RTT exceeds the sampled packet's would cover it; or the evidence says the send half is covered by the model only.
* m3 · Evidence §5 "Not adopted" omits (a), the per-packet rather than per-ACK sample; the e arm shows it costs nothing here.
* m4 · Evidence §5 gives no reason for dropping the `min_rtt` rejection; the g arm now does (no change in the model).
* m5 · Theory: the record queue drains only when an ack-eliciting packet is acknowledged; an endpoint sending only ACK-only packets for long
  grows it by one record per distinct send time. Bounded in practice by flow-control and keep-alive frames; not measured.

## 5 · For the owner

The fix makes quinn's BBR measure the link the way the published BBR draft says: over each packet's round trip, never faster than the
data was sent. I checked it line by line against the draft and against quinn, reran the model and got FIX-2's numbers exactly, and tried
two other readings of the draft (dropping too-short samples; one sample per acknowledgement): neither changes anything in the model. The
12 ms more queue on ordinary receivers is BBR's own allowance for acknowledgements that arrive in clumps, now switched on because the
estimate is no longer inflated per clump; it is by design. The tests could be stronger (one probe here should be added), and a run on a
real link still decides whether BBR stays the default.
