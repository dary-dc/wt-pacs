# CONTROLLERS-BY-THEIR-SPEC-REVIEW: findings

*Blind review (session LqnorPL1; the page's row was GiTzUupC), 2026-12-26, of `docs/transport/controllers.md` and
`docs/transport/controllers.py` on `claude/controllers-by-spec` at `4810db5c8` (draft PR 941 into `claude/release-v0`). Not merged.
Theory only: nothing was timed. A number marked (D, review) is derived here, by the arithmetic given beside it; (S) is a source's own.*

## What was checked, and how

* **Sources.** Each one the page cites was fetched again on 2026-12-26: RFC 9002, 9438, 9406, 9330, 9331, 9332, 3819; draft-cardwell-iccrg-bbr-congestion-control-00;
  draft-ietf-ccwg-bbr-07 (-08 answers 404: -07 is still the newest); draft-briscoe-iccrg-prague-congestion-control-04; Copa (NSDI 2018);
  Sprout (NSDI 2013); Ending the Anomaly (ATC 2017); ETSI TS 123 501 V18.8.0. **Every SHA-256 prefix matches the page's.** The BBR paper
  (ACM Queue 2016) still cannot be read from here: queue.acm.org, dl.acm.org and cacm.acm.org answer 403, so the page's "not read" stands.
* **Quotations.** All 60-odd quotations were matched against the normalised source text by a script, and the ones it missed were read by hand
  (where a symbol is written differently, an inner quote, or an ellipsis). **Every one is verbatim** and in the section the page names. No finding.
* **Equations.** NewReno (§7.2, §7.3, §7.6, §7.8), CUBIC (Figures 1 and 6, β = 0.7, C = 0.4, the Reno-friendly α), HyStart++'s threshold,
  BBRv1's gains, cycle and ProbeRTT, BBRv3's gains, `T_bbr`, `T_reno`, MaxBwFilterLen, LossThresh, Headroom, `IsInflightTooHigh` and
  `LossLowerBounds`, Copa's target, velocity, mode test and queue cycle, Prague's DCTCP update: **each is as its source writes it**. RFC 9438
  Tables 1 and 2 reproduce as the page says. The exceptions are how three of them are *applied*: B2, B3, m5.
* **Derivations.** `controllers.py` was run (its `check()` passes) and every number the page prints was recomputed. Three are wrong (B1–B3).
  Seven mutations of the script survive `check()` (m1).
* **The merge.** `claude/controllers-by-spec` merges into `claude/release-v0` at `2c2fc1849` with no conflict; on the merged tree
  `scripts/comment_budget.sh` is ok, every line doc is within 12 288 bytes, and `scripts/check_links.py` leaves 3 unresolved links, all
  outside this PR. The whole gate was not run here (its browser and decoder steps need tools this container lacks); CI did not run.

## Blockers

**B1. The in-flight cap is a single stream's credit, but the release sends every frame on a stream of its own.** The page caps in flight at
"Chromium's 6 MiB stream credit" (§The specifications; `CREDIT` in `controllers.py`). The release puts "Every frame on a uni stream of its own,
every ask ranked above the fill" (`docs/adr/stream-shape.md` §Adopted, 2026-12-11). A per-stream credit does not bound what is in flight over
many streams. What bounds it is the smaller of Chromium's connection window (15 MiB) and quinn's send window (10 000 000 B, which the server
leaves at its default: `send_window: None`, `server/src/main.rs:119`). That is how `docs/native/quic_streams.py` handles its per-frame designs
(`per_frame_cap = min(CREDIT_CONN, SEND_WINDOW)`). Recomputed with a 10 MB cap (D, review, with the page's own `loss_queue_ms` formula):

| link | BDP + buffer | standing queue, CUBIC · NewReno, ms (page: CUBIC · NewReno) | 2.1 MB jump behind the top, ms (page) | 250 kB (page) |
| --- | ---: | --- | ---: | ---: |
| cellular p50 | 9.67 MB < 10 MB: the buffer binds | **500–725 · 350–725** (463 · 463) | **914** (652) | **770** (508) |
| cellular p10 | 1.75 MB | 492–725 · 336–725 (the same) | 1 710 (the same) | 888 (the same) |
| Wi-Fi p50 | 6.81 MB | **165–240 · 115–240** (221 · 221) | **327** (308) | **259** (240) |

So, at the median, a loss-based controller with nothing else lost now **overflows the buffer once every sawtooth**. The page's "nothing
overflows and nothing is cut" no longer holds there, and neither does its §Bytes line. The direction of every conclusion holds: the
loss-based controllers stand the buffer. The numbers the page leads with change, though: 463 ms and 652 against 189 appear in §The answer,
the CUBIC frame, the table and the plain prose. *Fix:* take the cap from the release's stream shape (or give the page's both caps, saying
which one the release has) and recompute every place the numbers appear.

**B2. HyStart++ does not leave CUBIC with "~4 ms of queue".** §CUBIC "From a start" says "HyStart++ exits with ~4 ms of queue in place of a
buffer's overflow". The table's fill row says the same. But a rise in the RTT sends HyStart++ into CSS, not into avoidance:
`cwnd = cwnd + (min(N, L * SMSS) / CSS_GROWTH_DIVISOR)` with `CSS_GROWTH_DIVISOR = 4` and `CSS_ROUNDS = 5` (S, RFC 9406 §4.2, §4.3).
That is ×1.25 a round, ×3.05 over five rounds, when paced. After that, "If CSS_ROUNDS rounds are complete, enter congestion avoidance"
(S), and RFC 9438 §4.10 then has CUBIC grow "using Figure 1, where t is the elapsed time since the beginning of the current congestion
avoidance stage, K is set to 0" (S): convex at once. At the median, the RTT rise is seen with the window at no less than BDP + 4 ms
≈ 387 kB. CSS ends with it near 1.18 MB, which is ≥ 66 ms of queue (D, review). With nothing lost the window then grows on, to the same
cap as without HyStart++. HyStart++ changes when slow start ends, and spares the p10 its overflow burst. It does not change the queue a jump
waits behind during a fill. *Fix:* correct the CUBIC frame and the fill row.

**B3. BBRv3's chance of cutting a probe on random loss is counted once a round. The draft checks it on every ACK.** The page puts it at
"7–9 % of probe rounds at 1 %" (one binomial over 1.25 BDP of packets). In §The owner's assumption it uses that to say v3's loss at 1 %
random loss is "a fraction of a probe in ten". The draft checks whenever "an ACK covers data sent in one of the accelerating phases (REFILL
or UP), and the ACK indicates that the loss rate over the past round trip exceeds the queue pressure objective" (S, draft-07 §5.5.10.2),
by `IsInflightTooHigh()` on that ACK's rate sample, `RS.lost > RS.tx_in_flight * BBR.LossThresh`. A window that slides once an ACK
crosses 2 % far more often than one fixed window does. This review simulated it (Monte Carlo, 4 000 trials, iid loss, a window of
n = 1.25 BDP packets checked at each ACK; D, review; script `slide.py` below):

| link (n) | page, one window at 1 % | sliding over one round, 0.5 % · 1 % | over REFILL + UP, two rounds, 0.5 % · 1 % |
| --- | ---: | ---: | ---: |
| cellular p50 (288) | 0.071 | 0.016 · **0.237** | 0.031 · **0.362** |
| cellular p10 (101) | 0.081 | 0.045 · **0.225** | 0.076 · **0.334** |
| Wi-Fi p50 (235) | 0.089 | 0.026 · **0.276** | 0.050 · **0.407** |

At 1 % that is about one probe in three, not one in ten. The same paragraph also says "A crossed probe sets `inflight_longterm` at 0.7 of the
target". The draft writes `max(RS.tx_in_flight, TargetInflight() * BBR.Beta)`. In UP, `tx_in_flight` is usually a BDP or more, so the
bound lands near what was in flight, not at 0.7 of the target (theory). The two errors pull opposite ways on the rate v3 keeps. The
direction stands (v3 keeps most of the rate under 1 %, and v1 keeps more), but its size is not derived. *Fix:* use the per-ACK test, apply
the `max` as written, and restate the 1 % claim and the BBRv1-against-v3 line of §Where theory cannot order with their scope.

## Minors (none blocks alone; folded into the fix row because it exists)

* **m1.** `controllers.py`'s `check()` covers the two windows, HyStart++'s threshold, the binomial, slow start and the loss queue. Seven mutations
  survive it: `COPA_DELTA` 0.5 → 0.25; `BBR3_LOSS_THRESH` 0.02 → 0.03 (the check passes a literal 0.02); `bbr1_fall`'s 10 rounds → 8 and its 2 BDPs
  → 3; `bbr1_rise_s`'s 8 phases → 6; `copa_queue_ms`'s 1.25/δ → 2.5/δ; `settled_rate`'s `(1 - p)` dropped. The page's "fails when a term is mutated"
  and the docstring's "a mutation of any term above fails one of these" are untrue. Add an assert for each function, or narrow the claim.
* **m2.** The jump rows treat v1 and v3 differently. v1 gets "215 · 71 ms behind ≤ 1 BDP; 189 · 45 alone and pacer-bound". v3 gets 189 · 45 in
  bold, "~0 queue". But v3's cwnd gain is also 2 (`BBR.DefaultCwndGain`, draft-07), and the draft adds an ACK-aggregation allowance to it. Behind
  Wi-Fi's or LTE's aggregation, then, v3 is window-bound the same way. Give v3 both numbers too, or say why it is pacer-bound where v1 is not.
* **m3.** Copa: "under 2 ms at every link here" — the page's own script prints a 3.23 ms top at the cellular p10. The radio-jitter mode-switch theory
  also leaves out the authors' calibration: "Using RTTmax allows Copa to calibrate its notion of 'nearly empty' to the amount of short-term RTT
  variance in the current network" (S, §2.2). And the 2.5/δ̂ cycle holds where "the link rate, µ, is constant (or changes slowly compared to the
  RTT)" (S, §3), which a radio's rate is not. Say both.
* **m4.** "jitter exits slow start early": HyStart++ compares each round's *minimum* of at least `N_RTT_SAMPLE = 8` samples (RFC 9406 §4.2). One
  hop's p90 single-sample delay therefore does not raise it, and the claim needs a round whose smallest samples all rise. Reword, as theory.
* **m5.** Figure 6 is "With a deterministic loss model where the number of packets between two successive packet losses is always 1/p" (S,
  RFC 9438 §5). The page applies it, and √(3/2p), to iid loss. Say that the constant differs under random loss (theory). The order does not change.
* **m6.** §CUBIC "After a silence" says "ours does, as `cubic-restart`". The release's default is `bbr` since 2026-12-11 (`design.md` §Decided);
  `cubic-restart` is a flag. Reword.
* **m7.** The script's probe-crossing table heads its column "BDP packets"; the values are 1.25 BDP.
* **m8.** §The answer: say that the standing queue of a loss-based controller exists only while a transfer near the buffer's size runs (the opening
  fill; a step of four frames, 8.4 MB, comes close at the median), not during a quiet read. The table scopes this. The summary does not.

## The advocates

* **For CUBIC.** It has four of the points above. m2: v3's jump is shown on a different footing from the queue CUBIC is charged with. m5: the loss
  model behind its collapse figures. m8: the queue charged to CUBIC belongs to the fill, not to the reader's quiet time. B1: under the release's real
  cap it overflows, and cuts, at the median, so its mean queue there sits below the top. Against it: B2 *removes* a benefit the page credited to
  HyStart++, and the 0.01–0.1 % collapse figures stand (5.0 and 15.9 s against 2.7 at the median, recomputed). It is still NewReno at our round
  trips (Table 2, recomputed). **The case does not reverse any verdict. It moves the numbers (B1) and the scope (m8).**
* **For BBRv1.** m2 shows v1 worse than v3 on the jump by bookkeeping alone. B3 strengthens the page's own "v1 keeps more of the rate under 1–3 %
  random loss" (v3 cuts a probe about one time in three, not one in ten). The paper the brief asked for cannot be read from here either. Against it:
  the shallow-buffer overflow the page names (and that the release's LOSS cell measured: 4.2–17.4 MB lost in 14 of 30 `bbr` visits,
  `stream-shape.md` §Adopted) is real. **The case holds the page's "theory cannot order v1 and v3" and strengthens it.**
* **For BBRv3.** B3's second half: the draft's cut is milder than the page's "0.7 of the target". The headroom and DOWN's 0.9 are stated correctly;
  the 2–6 s filter on a fall is a fair reading of §2.11 and §5.3.3.8, and v1 has the same queue on a fall. Test A.16 sets the requirement and no
  time, as the page says. Against it: the 7–9 % figure understates how often it cuts. **The case does not move the verdict on the owner's
  assumption** ("half right": holds on random loss and against CUBIC on the queue; not shown best on a fall). The two halves of B3 have to be
  derived together before that half can carry a number.

## Script used (`slide.py`, this review)

```python
import random
def p_cross(n, p, span, trials=4000, seed=1):
    r = random.Random(seed); hit = 0
    for _ in range(trials):
        L = [r.random() < p for _ in range(n + span)]
        c = sum(L[:n]); x = False
        for i in range(n, n + span):
            if c > n * 0.02: x = True; break
            c += L[i] - L[i - n]
        hit += x
    return hit / trials
```
