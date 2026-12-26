# The congestion controllers, against our traffic and a phone's links

*Opened 2026-12-25. Theory only: nothing here was built, run or timed. Each controller is read from its own
specification; a number marked **(D)** is derived, printed by [`controllers.py`](controllers.py), whose `check()`
reproduces the specifications' own tables and holds an assert for each function, each one mutated (*corrected
2026-12-26*: seven mutations survived the first `check()`); **(S)** is a source's own statement or
figure, quoted; **(M)** a measurement on file here, with what of it is our implementation's or our relay's. This is
the first of the controller decision's three pages; what quinn and the other stacks really implement is the second's
subject, and the choice is the third's.*

## The question, and the answer short

**The question.** For each controller a stack we could use ships, from its specification alone: what it takes as
congestion, the rate and the queue it settles at, what a loss, a burst, a jitter, a fall and a rise of the link do to
it, how fast it finds the rate, its share beside CUBIC, and what its authors say it does badly. Then: what a phone's
Wi-Fi, LTE and 5G links look like to an endpoint, and what each controller costs our five traffic shapes.

**The answer, short.**

* **On a phone's link the common case is a changing rate and a deep queue that is the reader's own, not random loss
  at IP.** The radio retransmits below IP to a target the standard sets at 10⁻⁶ for ordinary Internet traffic (S,
  TS 23.501 5QI 8 and 9); the measured residual loss is mostly ≤ 0.1 % with tails near 1 %, and the loaded round trip
  is 0.7–0.8 s at the cellular median (S, [`link-conditions.md`](link-conditions.md)).
* **So the controllers part on the queue first, and on loss only in the tail.** With nothing lost, a loss-based
  controller (NewReno, CUBIC, and Prague without an L4S queue) grows until the buffer overflows, then saws below it:
  **350–725 ms** under NewReno and **500–725 ms** under CUBIC at the cellular median, 115–240 and 165–240 ms on Wi-Fi
  (D). A jump's 2.1 MB frame, ranked first, waits behind the top: **914 ms against 189** with no queue (D). CUBIC with
  HyStart++ climbs there slowly: its slow start ends near the BDP with **66–157 ms** of queue at the median, and the
  buffer's top comes after 23–24 s of window-limited sending (D), so during the opening fill that jump waits 255–346 ms.
  The queue stands only while a transfer near the buffer's size runs (the opening fill; a step of four frames, 8.4 MB,
  comes close at the median), not during a quiet read. BBR and Copa pace to the rate they measure and stand a fraction
  of a round trip. (*Corrected 2026-12-26:* this said 463 and 221 ms, and 652 against 189: a single stream's 6 MiB
  credit taken as the cap, where the release sends a stream per frame, bounded by quinn's 10 MB send window, which no
  buffer here reaches; and CUBIC was given that queue during the fill, where HyStart++'s CSS leaves less.)
* **Where random loss is real, loss-based controllers collapse and the model-based do not.** At 0.1 % the opening fill
  takes 15.9 s under CUBIC against 2.7 s under BBR or Copa at the cellular median; at 0.01 %, 5.0 against 2.7 (D).
  At our RTTs and these losses CUBIC is in its Reno-friendly region: it *is* NewReno, within 1 % (D, and RFC 9438
  Table 2's own column).
* **"BBRv3 is one of the best controllers for lossy and wireless links": half right.** BBRv3 tolerates random loss up
  to its 2 % per round by design (S), so on a lossy link it keeps the rate where CUBIC does not; that half holds. On a
  wireless link the hazard is a fall of the rate under a deep buffer, which raises no loss: there BBRv3, like BBRv1,
  keeps sending at the remembered rate until its filter ages out, for **one to two probe cycles, 2–6 s** (theory from
  §5.3.3.8, not quantified by the draft), and its loss bound never fires. It is better than CUBIC on wireless
  links, by the queue; whether it is better than BBRv1 there, theory cannot say (§Where theory cannot order).
* **Not the target's answer from the specifications alone:** Copa's queue is the smallest (3.2 ms at its top on the
  cellular p10, under 0.6 ms at the medians, D) but its authors' own mode switch, and a cellular scheduler that wants
  packets waiting, put it at risk on a noisy radio link (§Copa). L4S/Prague needs a marking queue at the bottleneck;
  without one its authors say it "becomes indistinguishable from CUBIC" (S).

## Read

Fetched 2026-12-25 by this row; SHA-256, first 12 hex. Those already pinned by the 2026-10-14 survey
([`transport-conclusions.md`](transport-conclusions.md) §1 *Beyond Cubic and BBR*) match their pins.

* RFC 9002 (`3a8a54eea1ad`), §7 and Appendix B: QUIC's NewReno.
* RFC 9438 (`baa4dd77295e`): CUBIC. RFC 9406 (`43e3ddc1d344`): HyStart++.
* draft-cardwell-iccrg-bbr-congestion-control-00, July 2017 (`fd10fe9a811a`): BBRv1.
* draft-ietf-ccwg-bbr-07, November 2026, the newest revision (`addbcf4b687b`; -08 does not exist on 2026-12-25):
  BBRv3. -06 (`ba4f90e93d83`) is the survey's.
* Arun and Balakrishnan, "Copa: Practical Delay-Based Congestion Control for the Internet", NSDI 2018
  (`95de571ee90a`).
* RFC 9330 (`31ebe0cc2b40`), RFC 9331 (`92de982f553f`), RFC 9332 (`4412ad8d1196`), and
  draft-briscoe-iccrg-prague-congestion-control-04 (`d888115efb55`): L4S and Prague.
* RFC 3819 (`ccf0cbecb7da`), §8.1: link-layer retransmission.
* 3GPP TS 23.501 V18.8.0, as ETSI TS 123 501 V18.8.0 (2025-01) (`70f19b1a301b`), §5.7.3.5 and Table 5.7.4-1.
* Winstein et al., "Stochastic Forecasts Achieve High Throughput and Low Delay over Cellular Networks" (Sprout),
  NSDI 2013 (`8369c0ab1587`).
* Høiland-Jørgensen et al., "Ending the Anomaly", USENIX ATC 2017 (`a05c497a41cd`).

**Not read**, so not cited as read: the BBR paper (Cardwell et al., ACM Queue 2016; the host answered 403 again, as
on 2026-10-14), so BBRv1 is its first draft alone; Jiang et al., "Tackling Bufferbloat in 3G/4G Networks", IMC 2012
(the URL served HTML); Huang et al.'s LTE study (404); the IEEE 802.11 standard's retry limits (not fetched).

## The specifications

The links of every derived number are [`link-conditions.md`](link-conditions.md)'s, as the survey used them: the
cellular median 103 Mbit/s, 26 ms idle, a 725 ms buffer; the cellular p10 18 Mbit/s, 52 ms; the Wi-Fi median 218
Mbit/s, 10 ms, 240 ms. Packets carry 1 452 B. In flight is capped at 10 MB, quinn's send window, which the server
leaves at its default, below Chromium's 15 MiB connection window: the release puts "Every frame on a uni stream of its
own" ([`../adr/stream-shape.md`](../adr/stream-shape.md) §Adopted), so no one stream's 6 MiB credit binds, and the cap
is above every link's BDP and buffer here (*corrected 2026-12-26*: was Chromium's 6 MiB stream credit). Loss, where
there is any, is iid and independent of the rate: the case the brief asks about, not the common one (§The links).

### NewReno (RFC 9002 §7)

* **Signal.** Loss, or a rise in the peer's ECN-CE count: "The sender MUST exit slow start and enter a recovery period
  when a packet is lost or when the ECN-CE count reported by its peer increases" (§7.3.1).
* **State and equations.** Slow start, recovery, congestion avoidance. Initial window "ten times the maximum datagram
  size ... limiting the window to the larger of 14,720 bytes or twice the maximum datagram size" (§7.2); slow start
  grows "by the number of bytes acknowledged"; on loss `ssthresh = congestion_window * kLossReductionFactor` (0.5),
  once a round trip ("during a recovery period, the congestion window does not change in response to new losses",
  §7.3.2); avoidance adds "at most one maximum datagram size for each congestion window that is acknowledged"
  (§7.3.3); persistent congestion, `(smoothed_rtt + max(4*rttvar, kGranularity) + max_ack_delay) * 3` of losses,
  returns to the 2-packet minimum (§7.6).
* **Settles at.** Under random loss p, AIMD(1, 0.5)'s mean window √(3 / 2p) packets: 12 at 1 %, 39 at 0.1 % (D,
  RFC 9438 Figure 3). Rate = window ÷ RTT: 5.5 Mbit/s at 1 % on the cellular median, 17.3 at 0.1 %, 54.7 at 0.01 %
  (D). With nothing lost it grows until the buffer overflows: the queue it stands is the buffer's sawtooth,
  **350–725 ms** at the cellular median, 115–240 ms on Wi-Fi, 336–725 ms at the p10 (D; *corrected 2026-12-26*: the
  median's and Wi-Fi's were 463 and 221 ms, a stream's credit taken as the cap).
* **One loss** halves the window; **a burst** in one round trip costs one halving (the recovery period); **a jitter** of
  the RTT costs nothing unless it fires a spurious loss (RFC 3819 §8.1 names that interaction, below); **a fall** of
  the link fills the buffer until it overflows, then halves once a round trip; **a rise** is found at one packet a
  round trip.
* **From a start** it doubles a round trip from 14 720 B: 5 rounds to the cellular median's 335 kB BDP; the 34.3 MB
  opening fill costs ~95 ms more than the line rate, a 2.1 MB frame 284 ms against 189 (D). **After a silence** it
  keeps its window ("the congestion window SHOULD NOT be increased in either slow start or congestion avoidance"
  while it is underutilised, §7.8), and RFC 7661's restart is a MAY.
* **Beside CUBIC** it is the reference CUBIC is friendly to.
* **Its authors' limits.** It is the specification's own default, not offered as good on any link.

### CUBIC (RFC 9438) with HyStart++ (RFC 9406)

* **Signal.** Loss or ECN, as NewReno; HyStart++ adds a rise of the round trip during slow start only.
* **State and equations.** `W_cubic(t) = C * (t - K)^3 + W_max`, `K = cbrt((W_max - cwnd_epoch) / C)`, C = 0.4
  (§4.2, §5.1); on a congestion event `ssthresh = flight_size * β_cubic`, β_cubic = 0.7 (§4.6); and the
  Reno-friendly estimate `W_est`, AIMD(3(1 − β)/(1 + β), β), taken whenever it is larger: "in cases when the cubic
  function of CUBIC would increase the congestion window less aggressively than Reno, CUBIC simply follows the window
  size of Reno" (§3.2). HyStart++ leaves slow start when the round's minimum RTT rises by
  `max(MIN_RTT_THRESH, min(lastRoundMinRTT / MIN_RTT_DIVISOR, MAX_RTT_THRESH))`, 4 ms and 16 ms and a divisor of 8,
  then grows a quarter as fast, `cwnd = cwnd + (min(N, L * SMSS) / CSS_GROWTH_DIVISOR)`, `CSS_GROWTH_DIVISOR = 4`,
  for up to `CSS_ROUNDS = 5` rounds (CSS), resumes slow start if the RTT falls back, and "If CSS_ROUNDS rounds are
  complete, enter congestion avoidance by setting the ssthresh to the current cwnd" (RFC 9406 §4.2, §4.3). With no
  loss to set `W_max`, CUBIC then "increases its congestion window size using Figure 1, where _t_ is the elapsed time
  since the beginning of the current congestion avoidance stage, _K_ is set to 0, and _W_max_ is set to the congestion
  window size at the beginning of the current congestion avoidance stage" (RFC 9438 §4.10): convex at once.
* **Settles at.** Figure 6's mean window, derived "With a deterministic loss model where the number of packets between
  two successive packet losses is always _1/p_" (§5), as is AIMD's √(3/2p); under iid loss the constants differ
  (theory) and the order below does not, the Reno-friendly window being the larger by far. Figure 6: `(C(3 + β) / 4(1
  − β))^¼ · RTT^¾ / p^¾`, or `W_est`, the larger. At 10–52 ms and 0.01–3 % the Reno-friendly window is always the
  larger: **on our links CUBIC is NewReno** (D: the same column to 0.1 Mbit/s; RFC 9438 Table 2 shows it too, CUBIC =
  Reno at RTT 0.01 s down to p = 10⁻⁶). So 5.5, 17.3 and 54.7 Mbit/s at 1, 0.1 and 0.01 % on the cellular median (D).
  With nothing lost: the buffer, as NewReno, with a shallower sawtooth (0.7): 500–725 ms at the median, 165–240 ms on
  Wi-Fi, 492–725 ms at the p10 (D), once its window has reached the buffer, which after HyStart++ takes 23–24 s of
  window-limited sending at the median (*From a start*, below). The survey's 379 ms for the same link is its fluid
  run's mean over the climb (*corrected 2026-12-26*: this said 463 ms was the ceiling once the credit binds; under the
  release's 10 MB cap the ceiling is the 725 ms buffer).
* **One loss** cuts 30 %; **a burst** one cut per round trip. "A side effect of setting β_cubic to a value bigger than
  0.5 is that packet loss can happen for more than one RTT in certain cases" (§4.6). **A jitter:** HyStart++'s
  threshold is 4 ms at our RTTs (D), below a Wi-Fi hop's 20 ms p90 (S, link-conditions.md, Sui et al.), but it is
  compared with each round's *minimum* RTT over at least `N_RTT_SAMPLE = 8` samples (RFC 9406 §4.2), so one sample's
  delay does not end slow start; a round whose smallest samples all rise 4 ms does (theory). CSS exists for an early
  exit: "This mitigation improves performance in the presence of jitter" (RFC 9406 §1). **A fall and a rise:** "If
  there is a sudden increase in capacity, e.g., due to variable radio capacity, a routing change, or a mobility event,
  CUBIC is designed to utilize the newly available capacity more quickly than Reno. On the other hand, if there is a
  sudden decrease in capacity, CUBIC reduces more slowly than Reno" (§5.9). A rise ×4 from the median's quarter is
  found in ~7.6 s of the convex curve (D), and only if nothing is lost.
* **From a start:** slow start as NewReno, until HyStart++ sees a round's minimum RTT risen by the threshold: at the
  first doubling past the BDP plus 4 ms of queue, 387–773 kB at the median (theory of where the rise is first seen).
  CSS's five rounds of ×1.25 (paced, `L` = infinity) take it to 1.18–2.36 MB, **66–157 ms of queue** (D); avoidance
  then grows it from there with K = 0, and with nothing lost it reaches the buffer's top after 23–24 s of
  window-limited sending at the median, 12–13 s at the p10, 20–21 s on Wi-Fi (D). So during the median's 2.7 s fill
  the queue is CSS's 66–157 ms (127–305 ms at the p10, whose 15 s fill reaches the top near its end): HyStart++ spares
  slow start's overflow, and a transfer shorter than that climb the buffer's top, but not the queue CSS builds
  (*corrected 2026-12-26*: this said HyStart++ exits with ~4 ms of queue in place of a buffer's overflow).
  **After a silence:** "CUBIC does not increase its congestion window if a flow is application limited", and `t` must
  "not include application-limited periods, such as idle periods" (§5.8); the window is kept unless the stack
  restarts slow start (ours can, as the `cubic-restart` option; the release's default is `bbr` since 2026-12-11,
  [`design.md`](design.md) §Decided).
* **Beside CUBIC:** itself; RTT-fairer than Reno outside the Reno-friendly region (§3.3).
* **Its authors' limits:** a rate-limited application "could easily encounter notable variations in the volume of data
  sent from one RTT to another, resulting in flight_size that is significantly less than cwnd when there is a
  congestion event. The congestion response would therefore decrease cwnd to a much lower value than necessary"
  (§4.6): our gestures are that application.

### BBRv1 (draft-cardwell-iccrg-bbr-congestion-control-00)

* **Signal.** Not loss: a model of the path's bottleneck rate (a max filter of delivery-rate samples over
  `BtlBwFilterLen` "10 packet-timed round trips") and its propagation delay (a min filter over "10 secs"). Loss only
  shapes the window for a round of recovery: "on the first round of the loss-repair process BBR temporarily reduces
  the cwnd to match the current delivery rate" (§4.2.3.4).
* **State and equations.** Startup paces at `BBRHighGain` "2/ln(2) ~= 2.89" until "three rounds where attempts to
  double the delivery rate actually result in little increase (less than 25 percent)" (§4.3.2.2); Drain; ProbeBW
  cycles the pacing gain "5/4, 3/4, 1, 1, 1, 1, 1, 1", each phase "roughly BBR.RTprop" (§4.3.4.1); in flight is capped
  at `gain * estimated_bdp + quanta` with cwnd_gain 2 (§4.2.3.2); ProbeRTT drops to 4 packets for "at least
  ProbeRTTDuration (200 ms) and one round trip" when the min RTT is 10 s old (§4.3.5).
* **Settles at.** The bottleneck rate less what is lost, whatever p: the model has no loss term (D: 102.0 Mbit/s at
  1 % on the median). The queue: pacing at the rate, it stands only the 5/4 phase's extra quarter BDP for one round in
  eight (6.5 ms at the median, D); when the window binds in place of the pacer, which the draft's 2 × BDP cap allows
  for "delayed, stretched, or aggregated ACKs", up to one BDP, a round trip: 26 ms at the median (D). Measured here,
  quinn's BBRv1 stood 27–294 ms and sent ~2× what a 150 ms path holds (M, [`evidence/sent-bytes.md`](evidence/sent-bytes.md)):
  more than its specification allows, so the excess is our implementation's, as that page found.
* **One loss, a burst:** a round of packet conservation, then the model as before. **A jitter:** the max filter keeps
  the best sample: "the delivery rate for radio link layers (e.g., wifi and cellular technologies) can be highly
  variable, and the filter window needs to be long enough to remember 'good' delivery rate samples" (§4.1.1.2).
  **A fall** ×4 keeps the old rate for the filter's 10 rounds, in flight up to two old BDPs: 182 ms of queue at the
  median for ~2.1 s, 364 ms for ~4.2 s at the p10, inside the 725 ms buffer, so nothing is lost and nothing else
  tells it (D). **A rise** ×4 is found at 5/4 a cycle of 8 rounds: ~1.5 s at the median (D).
* **From a start:** doubling, as slow start, plus three plateau rounds and Drain; its Startup can stand up to 1.89 BDP
  before Drain (theory: 2.89 × BDP in flight). **After a silence:** "BBR leaves its cwnd as-is and paces packets at
  exactly BBR.BtlBw" (§4.3.4.4), and skips ProbeRTT for an idle restart (`not BBR.idle_restart`, §4.3.5): a jump after
  a quiet read goes at the remembered rate in its first round.
* **Beside CUBIC:** the draft gives no figure. The cap of 2 × its own BDP bounds it; behind a shallow FIFO quinn's BBR
  took 99 % from TCP CUBIC (M, transport-conclusions.md §1 *A neighbour behind fq_codel*).
* **Its authors' limits:** none named in this first draft beyond its experimental status. The draft argues against
  loss as the signal: over "a 100ms RTT path a more feasible loss rate like 1% can only sustain at most 3 Mbps" (§1).

### BBRv3 (draft-ietf-ccwg-bbr-07)

* **Signal.** The same model, plus loss and ECN as bounds: "the maximum tolerated per-round-trip packet loss rate when
  probing for bandwidth (the default is 2%)" (`BBR.LossThresh`, §2.8); CE marks are congestion ("MUST treat any CE
  marks as congestion", §3.7), with no specified response.
* **State and equations.** Startup at a pacing gain of "4 * ln(2) ~= 2.77" and a cwnd gain of 2, left on a plateau or
  on loss over 2 % with "at least BBR.StartupFullLossCnt=6 Fast Recovery loss events" (§5.3.1.3); Drain at 0.5;
  ProbeBW's DOWN (0.90), CRUISE, REFILL and UP (1.25, cwnd gain 2.25), with a probe every `T_probe = min(T_bbr,
  T_reno)`, `T_bbr` "uniformly randomly distributed between 2 and 3 secs", `T_reno` up to 62–63 round trips
  (§5.3.3.8); the max-bandwidth filter spans "up to 2 ProbeBW cycles" (§2.11); ProbeRTT to half a BDP for 200 ms
  when the min RTT is 10 s old. On a probe's loss: `inflight_longterm = max(RS.tx_in_flight, TargetInflight() *
  BBR.Beta)`, β = 0.7; on any other lossy round: `bw_shortterm = max(bw_latest, BBR.Beta * BBR.bw_shortterm)` (§5.5.10).
* **Settles at.** The rate less the loss under 2 %: "the steady-state (non-bandwidth-probing) BBR response to a
  non-application-limited round trip with X% packet loss is to reduce the sending rate by X%" (§5.3.3.8.3). With iid
  loss the 2 % bound is still crossed by chance. The draft checks it whenever "an ACK covers data sent in one of the
  accelerating phases (REFILL or UP), and the ACK indicates that the loss rate over the past round trip exceeds the
  queue pressure objective" (§5.5.10.2), on that ACK's rate sample, `RS.lost > RS.tx_in_flight * BBR.LossThresh`: a
  window of about 1.25 BDP sliding a packet at a time over REFILL and UP. At 1 %, **33–41 % of probes** on our three
  links are cut (22–28 % within one round); at 0.5 %, 3–8 %; at 0.1 %, none (D, simulated: iid loss, 4 000 seeded
  trials, a probe as two rounds of 1.25 BDP; *corrected 2026-12-26*: this said 7–9 % at 1 %, one fixed window a round,
  which the draft does not count; the survey's 0.03–0.19 at 1 % used its own round sizes and one window). The
  simulation takes §5.5.10.2's prose, REFILL's packets tested with UP's. The pseudocode tests each lost packet
  (`HandleLostPacket(Packet P)`, §5.5.10.2), armed as UP starts ("After one round of REFILL, start UP", then
  `BBR.check_probe_loss = true`, §5.3.3.9), so a REFILL packet counts only if its loss is found in UP. Losses are
  found about a round after sending, so the two readings count nearly the same packets (theory). A cut sets
  `inflight_longterm = max(RS.tx_in_flight, TargetInflight() * BBR.Beta)` (§5.5.10.2); in REFILL or UP
  `RS.tx_in_flight` is a BDP to 1.25 BDP, above 0.7 of the target, so the bound lands near what was in flight (theory;
  *corrected 2026-12-26*: this said at 0.7 of the target). DOWN and CRUISE then keep 15 % headroom below it (§5.3.3.1),
  0.85–1.06 BDP in flight. The bound outlives the probe. `StartProbeBW_REFILL()` resets only the short-term model
  (`ResetShortTermModel()`, §5.3.3.9). `inflight_longterm` grows back only in UP, by `growth_this_round = 1 <<
  BBR.bw_probe_up_rounds` packets a round (§5.3.3.9), each round tested again. And after a cut the next UP is "a brief
  "precautionary bandwidth probing" phase that lasts only until C.inflight reaches BBR.inflight_longterm" (§5.3.3.6).
  So at 1 % a cut can hold the bound below the BDP for several cycles (theory). A loss in UP of a packet sent in
  REFILL can carry CRUISE's `tx_in_flight`, 0.85 of the bound, so the bound can step down toward its floor,
  `TargetInflight() * BBR.Beta`. That floor is 0.7 of `min(BBR.bdp, C.cwnd)`, so CRUISE sits at 0.6 BDP or lower
  (theory). Lossy CRUISE rounds also cut the short-term bound (§5.5.10.3). **What 1 % random loss costs v3's rate
  beyond the loss itself is therefore not derived: theory puts it between nothing and 40 % or more**, the bound's
  floor (theory). This is not a collapse. At 0.5 %, 3–8 % of probes are cut; at 0.1 %, none (D). (*Corrected
  2026-12-26:* this said "at most the cut's chance × 15 %: 5–6 % at 1 % random loss (D, an upper bound)". That
  bound held only the cut probe's own cycle at the headroom, and the bound outlasts it.) Over 2 % every probe is cut and the short-term bound falls by 0.7 a lossy round: no closed form (D
  marks it —). The queue: DOWN drains to a BDP or below each cycle; UP stands a quarter BDP for about a round;
  between, ~0 while the pacer binds (theory). Behind ACK aggregation the window binds as BBRv1's does: v3's cwnd gain
  is also 2, `BBR.DefaultCwndGain`, "Used by default in most phases for BBR.cwnd_gain" (§2.6), and "BBR augments
  C.cwnd by BBR.extra_acked to allow the connection to keep sending during inter-ACK silences" (§5.5.9): up to a BDP
  of queue, as v1 (theory).
* **One loss** under 2 %: the rate falls by its share. **A burst** over 2 % in one round: one cut to 0.7 of what was in
  flight. **A jitter:** as BBRv1, the filter keeps good samples. **A fall** ×4 in a deep buffer: nothing is lost, so
  neither bound fires; the old max ages out of a filter of the current and the previous probe cycle, **2–6 s**, with the queue of up to two old
  BDPs meanwhile (theory, from §2.11 and §5.3.3.8; the draft's own test A.16, "Decreasing Bandwidth 10x and Ensuring
  Max Bandwidth Adapts Down", sets the requirement and no time). **A rise** ×4 is found within one UP phase, ~7
  rounds of 1.25 (D), but UP comes only every 2–3 s.
* **From a start:** as BBRv1, with a cwnd gain of 2 bounding its Startup queue to one BDP. **After a silence:** as
  BBRv1; "BBR will not discard old max bandwidth samples that were not app-limited" (§3.8), and an idle restart skips
  ProbeRTT (Appendix A.11).
* **Beside CUBIC:** designed for it: "to try to behave in a manner so that Reno/CUBIC flows coexisting with BBR" can
  reach a rate "at least as high" as for 4K video, which is why `T_reno` is 62–63 rounds and `T_bbr` over 2 s
  (§5.3.3.8.1, §5.3.3.8.3). `BBR.Beta` = 0.7 "to try to ensure that BBR does not react more dramatically than CUBIC's
  0.7x multiplicative decrease factor" (§5.5.10.2).
* **Its authors' limits** (§3.8): "BBR does not deal well with persistently application limited traffic ... such as
  low latency audio or video flows. When unable to fill the pipe for a full round trip, BBR will not be able to
  measure the full link bandwidth"; its rate sampler "has an ability to over-estimate delivery rate", worst in Startup;
  ECN's response is "an area for future work"; the ProbeRTT interval is "a subject of further experimentation", and
  "some types of links can switch between paths of significantly different base RTT (e.g. LEO satellite or cellular
  handoff)".

### Copa (NSDI 2018)

* **Signal.** The queueing delay, `dq = RTTstanding − RTTmin`, `RTTstanding` the least RTT over the last half srtt,
  `RTTmin` over "the smaller of 10 seconds and the time since the flow started" (§2.1). Loss is not a signal: "Ideally, a 5% non-congestive packet loss rate should decrease the
  throughput by 5%, not by 5×" (§5.4).
* **State and equations.** A target rate `λt = 1/(δ · dq)`; per ACK `cwnd += v/(δ · cwnd)` below it, `−=` above; the
  velocity `v` doubles while the direction holds for 3 RTTs; δ = 0.5 by default (§2.1); a competitive mode, entered
  unless the sender "sees a 'nearly empty' queue in the last 5 RTTs", "dq < 0.1(RTTmax − RTTmin)", runs AIMD on 1/δ
  against buffer-fillers (§2.2).
* **Settles at.** The link rate, the queue cycling "between 0 and 2.5/δ packets every five RTTs" (§3): 3.2 ms at its top
  on the cellular p10, under 0.6 ms at the medians, 0.3 ms mean at the median (D; *corrected 2026-12-26*: "under 2 ms
  at every link"). The cycle is derived where "the link rate, µ, is constant (or changes slowly compared to the RTT)"
  (§3), which a radio's rate is not (theory). Loss: the rate less the loss (theory: no loss term).
* **One loss, a burst:** nothing but the bytes. **A jitter:** the one weakness its signal has; `RTTstanding` is a
  minimum "for robustness in the face of ACK compression ... and network jitter, which increase the RTT and can
  confuse the sender" (§2.1), and a radio's delay that never empties to `RTTmin` reads as a buffer-filler and switches
  the mode (theory), though the test is calibrated to the path: "Using RTTmax allows Copa to calibrate its notion of
  “nearly empty” to the amount of short-term RTT variance in the current network" (§2.2); how much of a radio's delay
  that covers is not derived. **A fall** raises `dq` within a round trip and cuts the rate; **a rise** is found by
  `v`'s doubling.
* **From a start:** "When a flow starts, Copa performs slow-start" (§2.1). **After a silence:** not specified.
* **Beside CUBIC:** the default mode yields ("like other delay-sensitive schemes, achieves low throughput"); the
  competitive mode exists for that (abstract). The authors report it "co-exists well with Cubic unlike BBR and PCC"
  (abstract, their measurement).
* **Its authors' limits:** the competitive mode's detection, and the target's trade: "the default choice of δ = 0.5,
  intended for interactive applications, encourages Copa to trade" throughput for delay (§6, against BBR).

### L4S and Prague (RFC 9330–9332, draft-briscoe-iccrg-prague-congestion-control-04)

* **Signal.** CE marks from an L4S queue at the bottleneck (ECT(1) packets, RFC 9331), at a fine grain; loss as a
  Classic controller.
* **State and equations.** DCTCP's: an EWMA `alpha` of the marked fraction, gain 1/16, and `ssthresh = (1 - alpha/2) *
  cwnd` once a round (the draft, §2.3.2 and §2.4.2); a scalable response, more marks at a higher rate, in place of a sawtooth.
* **Settles at.** With an L4S queue, the service's goal: "Very low queuing latency means less than 1 millisecond (ms) on average and less than about 2 ms at the 99th percentile" (RFC 9330 §1). With
  no L4S queue on the path: "Without ECN, Prague essentially turns into a Classic CCA. For instance, the Apple
  implementation of Prague for QUIC responds to each loss as CUBIC would. So without ECN, its behaviour becomes
  indistinguishable from CUBIC" (the draft). The bottleneck of a phone is the radio's queue; whether it marks is the
  operator's, and the survey read no carrier deployment beyond a blog's mention (transport-conclusions.md §1).
* **Its authors' limits on our links:** "The radio link capacity can vary rapidly by orders of magnitude, so it is
  considered desirable to hold a standing queue that can utilize sudden increases of capacity", and "Cellular networks
  are further complicated by a perceived need to buffer in order to make hand-overs imperceptible. L4S cannot remove
  the need for all these different forms of buffering" (RFC 9330 §6.3).

## The links: what an endpoint sees on Wi-Fi, LTE and 5G

**The radio retransmits below IP, so random loss at IP is not the common case.**

* The standard sets the target. "The Packet Error Rate (PER) defines an upper bound for the rate of PDUs (e.g. IP
  packets) that have been processed by the sender of a link layer protocol (e.g. RLC in RAN of a 3GPP access) but that
  are not successfully delivered ... Thus, the PER defines an upper bound for a rate of non-congestion related packet
  losses. The purpose of the PER is to allow for appropriate link layer protocol configurations (e.g. RLC and HARQ in
  RAN of a 3GPP access)" (TS 23.501 §5.7.3.5). For 5QI 8 and 9, "TCP-based (e.g. www, e-mail, chat, ftp, p2p file
  sharing, progressive video, etc.)", the PER is **10⁻⁶** and the delay budget 300 ms (Table 5.7.4-1). Non-GBR flows
  "should be prepared to experience congestion-related packet drops and delays" (§5.7.3.4).
* The price is delay, not loss: "many cellular links have small physical frame sizes (< 100 bytes) and relatively high
  frame loss rates ... link-layer error recovery can often increase end-to-end performance ... When the link layer
  retransmits (parts of) a packet, the link latency momentarily increases" (RFC 3819 §8.1). The same holds for 802.11,
  which the same section lists among link layers that "use ARQ".
* Measured by others: residual loss mostly ≤ 0.1 % with tails near 1 % (5G mmWave p50 0.01 %, p75 0.1 %, p99 1.2 %;
  2.4 % of LTE ping tests lost one echo or more), against a loaded RTT of 405 · 825 · 1 879 ms on cellular (p10 · p50
  · p90) and 116 · 251 · 526 ms on Wi-Fi (S, [`link-conditions.md`](link-conditions.md) §Link profiles).

**What the endpoint sees instead is a rate that changes and a deep queue of its own.** "Cellular wireless networks
experience rapidly varying link rates and occasional multi-second outages in one or both directions, especially when
the user is mobile ... these networks schedule transmissions after taking channel quality into account, and prefer to
have packets waiting to be sent whenever a link is scheduled. They often achieve that goal by maintaining deep packet
queues" (Sprout §1); the per-user queue means "the impact of other users on delay is muted", and a rate that "may
vary by two orders of magnitude within seconds" defeats any one buffer size (Sprout §2.1). On Wi-Fi the queue is in the
driver and the aggregation: a TCP download added "several hundred milliseconds of added latency" to a ping on stock
Linux (Ending the Anomaly §2.1, Figure 2); Wi-Fi's queue is shared with the home's other stations, the cellular one is
the reader's own.

Each link's rate, jitter, loss and queue, the radio's sleep, handovers, a policer, a VPN and the server's own uplink,
with the needs they threaten: [`links-and-needs.md`](links-and-needs.md).

**Verdict, with its scope.** On the phone's links as the standards and the measurements on file describe them, the
common case is a changing rate behind a deep queue, with random loss at IP rare (≤ 0.1 %) and congestive loss at the
buffer's overflow. Random loss of 1 % and over is a tail, and our lab's 1–3 % iid cells sit in it (M:
[`../client/evidence/congestion-controller.md`](../client/evidence/congestion-controller.md) §1 and
[`evidence/tcp-controllers.md`](evidence/tcp-controllers.md) set loss at the relay, independent of the rate). Scope:
these are published distributions and a standard's target; no phone was read for this page, and hospital Wi-Fi has no
independent measurement (link-conditions.md).

**The owner's assumption, checked: "BBRv3 is one of the best controllers for lossy and wireless links".**

* *Lossy:* holds against CUBIC wherever the loss is random and under 2 % a round: 2.7 s against 15.9 s for the fill at
  0.1 % (D). It holds against BBRv1 only in a shallow buffer, where v1's indifference to loss overflows it; at 1–3 %
  random loss v1 keeps more of the rate, since v3's probes are cut (D, simulated: a third of probes at 1 %, every
  probe over 2 %; *corrected 2026-12-26* from 7–9 % of probe rounds). What that costs v3 at 1 % is not derived. It
  lies between nothing and 40 % or more, since a cut's bound outlives its probe (theory, §BBRv3; *corrected
  2026-12-26* from "at most 5–6 %").
* *Wireless:* partly. Its gain there is the queue, not the loss: with nothing lost it stands ~0 where CUBIC stands
  66–157 ms during a fill and up to 725 ms once its window reaches the buffer (D). But on a fall of the radio's rate,
  the wireless case its signal handles worst, its loss bound does not fire under a deep buffer and the filter holds
  the old rate for 2–6 s (theory), as long as BBRv1's 10 rounds (2.1–4.2 s, D) or longer; its own draft lists cellular
  handoff and application-limited flows as open (§3.8).
* So: **best of these on random loss beside CUBIC, and lower-queue than CUBIC everywhere; not shown best on a
  wireless link's fall**, where no specification here has a fast answer but Copa's delay signal, which has its own
  weakness on radio jitter.

## Our traffic: what each costs

Fixtures: [`evidence/sent-bytes.md`](evidence/sent-bytes.md) §8's `dbts_b1`, HTJ2K lossless: frames 0–15, 34.3 MB, the
opening fill; frame 40, 2.1 MB, a jump's exact frame; a 250 kB frame as the survey's small ask; a scroll step of four
2.1 MB frames. Every ask is ranked above the fill (design.md §Rules), so a jump waits for the link's queue, not for
the server's send buffer. All (D), on the three links above; nothing here is a measured wait. (*Corrected
2026-12-26:* the jump rows gave 652 · 508 ms at the median and 308 · 240 on Wi-Fi behind a credit-bound queue,
CUBIC no queue of CSS's, and BBRv3 only its pacer-bound times.)

| shape | NewReno / CUBIC | BBRv1 | BBRv3 | Copa | Prague, no L4S queue |
| --- | --- | --- | --- | --- | --- |
| **opening fill**, no loss | slow start: +95 ms over the line rate's 2.69 s at the median; NewReno to the buffer's overflow; CUBIC's HyStart++ and CSS leave 66–157 ms of queue, the buffer's top 23–24 s of sending later | the same doubling, +3 plateau rounds; up to 1.89 BDP of queue before Drain | as v1, Startup queue ≤ 1 BDP | slow start, then ≤ 2 ms | as CUBIC |
| **opening fill**, random loss | **5.0 · 15.9 · 50.1 s** at 0.01 · 0.1 · 1 % (median) | **2.7 s** at each | 2.7 s at each; over 2 % not derived | 2.7 s | as CUBIC |
| **a scroll in steps** (app-limited bursts) | window kept, not grown (RFC 9002 §7.8); a cut taken on a burst's loss is taken on a small flight (RFC 9438 §4.6) | paces each step at the remembered rate; samples app-limited, the model kept | as v1; "does not deal well with persistently application limited traffic" (§3.8) | not specified for bursts; `dq` read per ACK | as CUBIC |
| **a jump that must overtake** (2.1 MB · 250 kB, median) | **914 · 770 ms** behind the buffer's 725 ms top; CUBIC during the fill, after CSS: 255–346 · 111–203 | 215 · 71 ms behind ≤ 1 BDP; 189 · 45 alone and pacer-bound | the same: 215 · 71 window-bound; **189 · 45** pacer-bound (~0 queue between probes) | 189 · 45 ms | as CUBIC |
| same, cellular p10 | 1 710 · 888 ms; after CSS 1 112–1 290 · 290–468 | 1 037 · 215; 985 · 163 | 1 037 · 215; 985 · 163 | 985 · 163 | as CUBIC |
| same, Wi-Fi median | 327 · 259 ms; after CSS 120–163 · 52–95 | 97 · 29; 87 · 19 | 97 · 29; 87 · 19 | 87 · 19 | as CUBIC |
| **a quiet read, then a jump** | window kept (RFC); with a restart (`cubic-restart`): the 2.1 MB frame 284 ms against 189, the 250 kB 130 against 45 (median) | the remembered rate at once, no ProbeRTT on an idle restart | as v1; old samples kept | not specified | as CUBIC |
| **a fall of the rate during the read** | the kept window meets a slower link: a burst into the buffer, then cuts on its overflow | 2 old BDPs in flight: 182 ms of queue for ~2.1 s (median ÷ 4) | up to 2 old BDPs for 2–6 s (theory) | `dq` rises in one RTT, cut at once | as CUBIC |
| **two sessions** (the reader's two series servers on one phone) | share fairly at one RTT; the queue is still the buffer, now both sessions' | each estimates the whole pipe: both window-bound at 2 BDP, a BDP of shared queue (theory) | headroom 15 % below the loss bound; in a deep buffer no loss: theory cannot say | the default mode synchronises as one sender of δ̂ = (Σ 1/δ)⁻¹ (§3): a mean queue of 1.25/δ̂ = 5 packets for two | as CUBIC |

**Bytes.** No controller here sends a frame twice except for a loss it detects; the bytes each costs above the frames
is what it overflows. A loss-based controller overflows the buffer once a sawtooth when nothing else is lost, on all
three links here, the 10 MB cap being above each buffer (*corrected 2026-12-26*: under the 6 MiB credit first taken as
the cap, the medians overflowed nothing), CUBIC after HyStart++ only once its window has climbed to the buffer; BBRv1
in a buffer shallower than its 2 BDP cap overflows every round of a probe, by design blind to it; v3 bounds that at 2
%; Copa overflows nothing below the buffer. Our sender's 2.1× at 150 ms is quinn's, not the specification's (M,
sent-bytes.md §9).

## Measured beside the specifications: one shaped-lab run, and BBRv3 on application-limited traffic

*Added 2026-12-26.* **(M)** below is one person's run, not ours, read through a page fetch on 2026-12-26 (API access to
the repository was refused, so no hash is pinned); re-read at source 2026-12-26, the post and its linked tables, every
figure matching. It was posted
on quinn's PR 2481 (BBRv3 for quinn `main`) on 2026-12-09 by a user of the PR, not a maintainer: "I ran this PR (head
`0ebaf7e2`) against main (`620e559d`) in a shaped lab"; "Single upload stream with `quinn-perf`, tc in a router netns, 5
runs per case, medians below"; "I used an AI assistant to help run these measurements and draft this comment. I checked
the numbers myself." Its linked tables add: "four variants ran in parallel in separate netns on a shared host, so ranges
are wider than on an idle machine"; "The policer is a pure token bucket without a queue". Its "main BBR" is quinn's old
BBR, the model of 0.11.19's (`controllers-in-code.md` §1 at `212c61e99`, "Still so on `main`").

| case (S, the post's words) | PR 2481 BBRv3 | quinn's old BBR | Cubic |
| --- | --- | --- | --- |
| "Random loss, 100 Mbit/s, 50 ms RTT, 1.2 MB queue", 1 % | 19.0 Mbit/s (16.0–22.5) | 98.9 "but with 25% of its packets overflowing the queue" (25.5 %, 13.3–29.8, lost in the network) | 2.9 (2.7–3.1) |
| the same, 2 % | 14.1 (12.2–15.4) | 99.0 (22 % overflow) | 1.9 (1.6–2.0) |
| "1 Gbit/s, 100 ms RTT, 0.01% loss" | 631 Mbit/s | 805 | 28 |
| "Policer (token bucket, 4 MB burst, 20 ms RTT)", 50 Mbit/s, loss at the sender | 17.0 % | 50.6 % "(it sends at about 2x the limit)" | 0.23 % |
| the same, 200 Mbit/s | 5.9 % | 51.8 % | 0.07 % |
| "Shallow shaper (10 Mbit/s, 10 ms RTT, 150 KB queue), 1 KiB request every 100 ms on a second connection, p50 / p95" | 19.8 / 33.4 ms | 32.5 / 39.1 ms "(one run at 122 ms)" | 112.8 / 130.1 ms |

On the policer "All three get 95–100% of the limit"; on the shallow shaper "Throughput 97–99% for all three"; at 1 Gbit/s
"The sender is a single thread and was at about 90% of one core for both BBR variants, so this is partly a CPU ceiling."
Its caveats: "Startup exit on loss was not measured."; "Whether the head tested here is the one the review referred to was
not checked." (S) Of BBRv3 at 1 %: "stays at about 19% of the link, below the 2%
loss threshold. The instrumented build showed cwnd around 110 KB, about 18 Mbit/s at 50 ms. I didn't dig further." (S)

*Against this page.* **Cubic:** the Mathis rate at 100 Mbit/s, 50 ms, 1 % is 2.83 Mbit/s and at 2 % 2.0 (D: 1.22 × 1 452 B
× 8 ÷ (0.05 s × √p)), against 2.9 and 1.9 measured: the Reno-friendly region of §CUBIC holds on its 50 ms cells. At 1 Gbit/s, 100 ms, 0.01 %
Mathis gives 14.2 and Figure 6's cubic window 21.8 (D: 1.054 × 0.1^¾ ÷ 10⁻³ = 187 packets × 1 452 B × 8 ÷ 0.1 s), against
28 measured: there Cubic leaves the Reno-friendly region, as theory expects at that RTT and loss. **BBRv3:** at
1 % it kept 19 % of the link, below the floor §BBRv3 derives (0.6 BDP, ~40 % given up) and inside its "or more", the
short-term bound's: what the draft's rules cost at 1 % iid loss is, on this one implementation and link, about four
fifths of the rate (M). It is one code base at one head; whether it is the draft's or the code's is not read here.
**The old BBR** keeps the rate under random loss by losing a quarter of its packets at the queue, ~1.34 sent per byte
delivered (D: 1 ÷ (1 − 0.255)). *Limits:* one shared host, iid netem loss, a bulk upload (not our traffic), no radio.

**Application-limited traffic in draft-07** (S, `addbcf4b687b`, fetched again 2026-12-26 and matching its pin). A sample
is marked so "if there was some moment during the sampled time when congestion control would have allowed data packets to
be sent, and yet there was no data to send", and then "it marks all bandwidth samples for the next round trip as
application-limited" (§4.1.1.3). The max filter "discards application-limited samples, since by definition they reflect
application limits. However, the estimator does use application-limited samples if the measured delivery rate happens to
be larger than the current BBR.max_bw estimate" (§5.5.4). The probe's loss cut applies when "the ACK indicates that the
loss rate over the past round trip exceeds the queue pressure objective, and the flow is not application limited"
(§5.5.10.2); the steady response to loss is stated for "a non-application-limited round trip" (§5.3.3.8.3). Its test
A.22 asks that samples "marked as application-limited and ... lower than BBR.max_bw" leave the estimate alone. So on our
reading, app-limited between gestures, the 2 % cut fires during a fill and not between gestures, and the rate a gesture
is sent at is the last fill's (theory); §3.8's "does not deal well with persistently application limited traffic" is the
draft's own word on it.

## Where theory cannot order two controllers

* **BBRv1 against BBRv3 on a phone's link.** v1 keeps more rate under 1–3 % random loss. At 1 % a third of v3's probes
  are cut (D, simulated, iid loss), and what that costs it beyond the loss lies between nothing and 40 % or more, not
  derived (theory; *corrected 2026-12-26* from "at most 5–6 %, an upper bound"). Over 2 % it costs more, also not
  derived. v3 bounds what it
  overflows and drains its queue each cycle; on a fall of the rate under a deep buffer v1's 10-round filter forgets as
  soon as v3's one to two cycles, or sooner. Which dominates depends on the mix of random loss, falls and buffer depth
  on real links, which no specification gives. *What decides it:* the server's own round-trip and delivery samples on
  a phone's link (the design's T1 needs the same reading).
* **BBRv3 against Copa.** Copa's queue is the smaller, its fall the faster; its delay signal and mode switch are
  untested here against a radio's jitter, and its silence restart is unspecified. *What decides it:* behaviour on a
  link with a real radio's delay noise; theory gives the direction of each risk, not its size.
* **Two of our sessions under v3, in a deep buffer.** Neither the draft nor its tests give the shared queue when no
  loss bounds the probes.
* **Prague.** Ordered only by the path: with an L4S queue it is the shortest queue here; without, it is CUBIC. Which
  phones see an L4S queue is the operator's, unread.

## What this changes

Nothing in the product. It gives CONTROLLER-DECISION the specification side of each option. The design's T1 (withdraw
`bbr`?) gains its theory: on the links described, the question is the queue and the fall of the rate more than random
loss, and a reading of the loss mix is what was already asked.

## For the owner, in plain words

A congestion controller decides how fast the server sends. It cannot see the network; it guesses from what comes back.
Two families guess differently.

**The loss-based ones (NewReno, CUBIC, and Prague without special routers)** speed up until a packet is lost, then
slow down: NewReno to half, CUBIC to 70 %. Lost means "too fast" to them. On a phone that guess fails two ways. When
the radio drops a packet for its own reasons, they slow down for nothing: at one packet lost in a thousand the opening
34 MB takes 16 s instead of 2.7 on a typical cellular link. And when nothing is lost, they keep speeding up until the
phone's queue at the cell tower is full, up to about three quarters of a second of waiting at the median; a jump's
frame then waits behind it: 0.9 s instead of 0.19. CUBIC's careful start (HyStart++) slows that climb: during the
opening load it leaves about a tenth of a second of queue (0.07–0.16 s), and the full queue comes only after some
twenty seconds of sending without a pause. Either way the queue is there only while something big is being sent,
not while the reader looks at an image.

**The model-based ones (BBR, and Copa in its own way)** measure the link: the fastest delivery they recently saw and
the shortest round trip, and send at that rate, not faster. Random loss of one packet in a thousand or fewer barely matters to them, and they keep the
queue near empty, so a jump goes almost straight through. BBRv1 ignores loss altogether; BBRv3 accepts up to 2 % a
round trip and reacts beyond that, so it is kinder to other traffic; at one packet lost in a hundred, chance alone
crosses that 2 % in about one probe of three. Each time, BBRv3 lowers its ceiling on what it keeps in flight, and
that ceiling then climbs back only slowly. So the speed it gives up is somewhere between almost nothing and 40 %, and
the rules alone do not say where (corrected 2026-12-26: this said at most about 5 %). Their weak spot is the
moment the link gets slower, as when the phone moves: no packet is lost (the tower's queue is deep), so nothing tells
them, and they keep sending at the old rate for a while, two to six seconds by their own rules, filling that queue
meanwhile.

**What the phone's links are really like.** The radio already retransmits lost pieces itself, before the internet
layer sees them; the mobile standard targets one packet in a million lost that way. So on a phone, random loss is rare
(mostly one in a thousand or less), while a changing speed and a deep queue are normal. Your assumption about BBRv3 is
right where loss is random and against CUBIC: it does not collapse. On wireless links it is better than CUBIC because
of the queue, not the loss, and it is not proven best when the link slows, where all of these specifications are slow
to notice except Copa, whose own delay signal can be fooled by the radio's jitter. Which of BBRv1, BBRv3 and Copa is
best on a real phone is not something the specifications can settle: it depends on how often links slow down, and how
deep the queues are, which is a measurement.
