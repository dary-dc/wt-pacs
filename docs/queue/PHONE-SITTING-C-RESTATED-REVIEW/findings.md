# PHONE-SITTING-C-RESTATED-REVIEW: findings

Blind review, 2026-12-26, of `docs/queue/PHONE-SITTING-C.md` at ledger `ce199fb37` (row PHONE-SITTING-C-RESTATED), against its
brief, CONTROLLER-DECISION §7 (`docs/queue/CONTROLLER-DECISION/page.md`, `f3b0c56d9`), `docs/transport/links-and-needs.md`
§Only a measurement (`claude/links-and-needs`, PR 950), and the code it names. Nothing run; no phone, no host.

**Verdict: two blockers (B1, B2), five minors.** The fix row and its review are appended (PHONE-SITTING-C-RESTATED-FIX).
The page otherwise holds: the brief's asks are all present; no time, port or device is named; the three facts are
`links-and-needs.md`'s, sources quoted correctly; the reversal of §7's two-arm plan is held (below).

## Checked and holding

* **Sources.** The three facts match `links-and-needs.md` §Only a measurement. P2's figures are §LTE and 5G's "Idle 17 · 26 · 52
  ms, loaded 405 · 825 · 1 879" and §Home Wi-Fi's "Idle 5 · 10 · 26 ms, loaded 116 · 251 · 526" (S, as quoted); P3's "even
  with no queue" and draft-07 §5.5.9 are at its lines 85 and 149. The old §Sitting C's 90 min, 3.5 GB, 30–40 s an open and
  "the jump's 29 % written twice, sent-bytes §9" are at `PHONE-SHORT-SITTING/page.md` lines 215, 338–340.
* **Arithmetic (recomputed).** 9 × 89 MB = 0.80 GB, 9 × 69 MB = 0.62 GB, 1.42 GB; 13.9 − 3.5 + 1.4 = 11.8 GB; a half
  8 × 40 + 8 × 65 + (40 + 65) = 945 s; 56 × 0.937 s = 52.5 s a read open before the page and the gap. All as written.
* **The tools.** `lab/phone/viewer_cells.py` on `claude/release-v0` has `--origin --out --cells --pairs --seed --series
  --most-mb --adb --wifi`; cell C is `arm("jump", "", delivery="exact", during="j40")`, cell S's on-demand arm is `f937`;
  `--most-mb` stops before an open past it (line 689). The read arm is not in cell C today, as the page says.
* **The trace.** At B13's commit `9c7399ff8`, `server/telemetry/src/cc_trace.rs`'s `Row` is `conn, t_us, window, pacing,
  in_flight, delivered, lost, srtt_us, min_rtt_us, mode` (no `rtt_latest_us`, no `app_limited`); `Loss` carries
  `rtt_latest_us` ("`now − sent` of the last packet acknowledged before the event, ack delay included"), `min_rtt_us`,
  `lost_bytes`, `persistent`. The candidate's `rtt_latest` is the same quantity (`note_ack`, `now − sent`).
* **The reversal of §7 is held.** §7 itself runs `cubic-restart` alone if K3 is not done by the sitting; K3 has not run
  (CONTROLLER-TESTS started 12-26 04:43) and no image carries the candidate (`claude/controller-candidate` unmerged).
  Given the trace, a paired arm would halve the opens to see a difference fact 1 sizes; the page keeps a paired sitting
  for where fact 1 says the gain is large. Held, subject to B1.
* The old §Sitting C is marked replaced and kept (line 217); its table row gains the new row (line 25).

## Blockers

**B1. The candidate's rule is stated incompletely, so fact 1's count is not "exact" and the reversal's reason rests on
it.** The page: "it differs from `cubic-restart` only on a congestion event whose last acknowledged packet's round trip was
under min RTT + q*, q* = max(4 ms, min RTT / 8)". The code (`server/src/transport/bounded_classify.rs` on
`claude/controller-candidate`, `d003f2b47`):
`if !persistent && lost_bytes > 0 && self.met_no_queue() && !self.round_over_bound() { return; }`, with
`(min_rtt / 8).clamp(Duration::from_millis(4), Duration::from_millis(16))` and `round_over_bound` = "`RS.lost >
RS.tx_in_flight * BBR.LossThresh`", 2 %. So (a) q* has a 16 ms ceiling (min RTT over 128 ms), which `lab/phone/losses.py`
(line 63, `max(4000, e["min_rtt_us"] / 8)`) also lacks; (b) a no-queue event in a round that has lost more than 2 % of the
round's starting in-flight is cut by the candidate too, persistent congestion is always cut. The share the page reads is
therefore an **upper bound** on the cuts the candidate skips, not exact even for a fill's first event (the first event's
own `lost_bytes` can exceed 2 %). *Fix asks:* the rule stated whole (q* clamped 4–16 ms, persistent excluded, the 2 %
bound); fact 1 reported as two counts: events under min + q* (upper bound) and of those, events whose round's lost bytes
so far (the loss trace's `lost_bytes` since the round's start, the round from the CC row's `in_flight` at the nearest
batch, labelled derived and approximate) stay within 2 % (the estimate); §What each result leads to's 10 % and 30 % read
on the estimate, with the upper bound beside; SITTING-C-TOOLS' reader and `losses.py`'s q* as fixed (the reader follows
the page word for word: SITTING-C-TOOLS-REVIEW now also needs this fix).

**B2. Fact 3 as defined reads the frame's own queue, not the link's noise.** The page: "`WTPACS_CC_TRACE` rows with
`app_limited`: `rtt_latest_us − min_rtt_us`". In a read open each step sends a 1.23 MB frame and then nothing; between
steps nothing is in flight, so no acknowledgement and no sample arrives (theory). The samples taken while `app_limited`
are those of the frame's last packets, acknowledged after the frame stopped filling the window: they crossed whatever
queue the frame's own burst built at the bottleneck (on the mobile link, P2 predicts hundreds of ms of buffer). P3's
prediction (p90 above q*) would then be met by the product's own queue on every link, and P3 cannot be refuted by the
noise it names. *Fix asks:* a definition of a quiet sample that excludes the self-built queue, simplest first, and its
limit stated: e.g. only samples of packets sent when the bytes in flight at their send were at most one initial window
(needs the in-flight at send, or the CC row's `in_flight` of the batch before as a stand-in, labelled), or the first
samples of each step before the frame's burst exceeds a BDP; the first sample after a quiet longer than the radio's
inactivity timer is excluded or reported apart (`links-and-needs.md`: the wake is "measured apart, on the client");
P3 and its refutation rewritten on that definition; if no field of the trace can give it, say so and mark fact 3 owed
with what B14 must add (one more field), and SITTING-C-TOOLS' item (1) names it.

## Minors

* **m1.** §What each fact is read from says fact 2 needs B14, but its buffer half ("the largest `rtt_latest_us −
  min_rtt_us` at an event met by a queue") is read from the loss trace, which B13 has: B13 gives fact 1 and the buffer;
  only the falls need B14. Say so in the table and the B13 fallback.
* **m2.** The B13 fallback is unspecified for the read opens: the read arm is a tools change (`viewer_cells.py`), not the
  image's. State whether the fallback runs read opens (fact 1 at low load still reads from the loss trace) and its
  minutes and MB.
* **m3.** `PHONE-SHORT-SITTING/page.md`: the old C row (line 24) stays beside its replacement (line 25) and the total row
  still reads 13.9 GB; the owner's item 6 (line 426) still reads "an hour and a half and at most 3.5 GB … three copies of
  the server". Mark the old row and item 6 replaced, the total 11.8 GB.
* **m4.** Table, fact 2: "per-ack `rtt_latest_us` missing" — the row is per batch; what SITTING-C-TOOLS adds is the last
  acknowledged packet's round trip per batch. Say per batch, and that the falls' srtt is from the same row.
* **m5.** Fact 1's "loss per round trip" from 250 ms path rows over `rtt_us` is derived from windows that are not round
  trips (a round on mobile is 17–1 879 ms): say it is a rate per path row, scaled, and labelled derived.
