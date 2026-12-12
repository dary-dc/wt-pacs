# What BBR costs the link, and the ways to keep its gain without it

*2026-12-11, queue row BBR-COST. Theory first, nothing run: quinn's source, the published sources quoted below, and the
relay rows of RANKED-LEVERS and RANKED-ADOPT re-read (`docs/queue/BBR-COST/` on `claude/work-ledger` `e650d9a6a` holds the scripts and
their output). Labels: **source** (quoted), **measured** (a run's rows), **derived** (computed from those), **theory**
(a model, untested here).* The older reading this page builds on is
[`transport-conclusions.md`](transport-conclusions.md) §1 (*quinn's BBR against BBRv3*, *The bound, measured*, *The way out,
surveyed*); it is cited, not repeated.

*Corrected 2026-12-11 by queue row BBR-COST-FIX against `docs/queue/BBR-COST-REVIEW.md` §Findings (on `claude/work-ledger` `c76190a22`):
B1, M1, M2, m1–m4, n1, n2, each dated where it falls, the old text kept. The recommendation (§3) is now **provisional**.
Nothing was run for the correction.*

## 1 · The cost, as measured

Since RANKED-ADOPT the release runs ranked streams under `bbr` (quinn-proto 0.11.19, `Cargo.lock`). On the relay's LOSS form
(20 Mbit/s, 20 ms each way, a 200-packet FIFO, Gilbert–Elliott loss of mean 1 % in bursts of mean 3.5 packets;
`lab/ranked-deep-cause/run.mjs`), **measured**:

| arm | visits losing > 1 MB on LOSS | bytes lost in those visits | the relay's drops in those visits |
| --- | ---: | ---: | --- |
| ranked streams, `bbr` (AB, RANKED-LEVERS) | 7 of 15 | 4.2–16.2 MB | 3 038–10 898 overflowed, 135–327 random |
| the release before ranked streams, `bbr` (PB) | 7 of 15 | 4.2–17.4 MB | 2 822–12 079 overflowed, 116–310 random |
| ranked streams, `bbr`, the release today (A, RANKED-ADOPT) | 7 of 20 | up to 19.8 MB | not re-read |
| either arm under `cubic-restart` (P, A of RANKED-LEVERS) | 0 of 30 | ≤ 0.73 MB in any visit | ≤ 392 overflowed |

Three facts follow (**derived** from the same rows, `docs/queue/BBR-COST/loss-visits-levers.txt`, `e650d9a6a`):

* **The loss is the queue's overflow, not the link's random loss.** A blown visit's random drops are about twice a calm one's (more
  packets sent); its overflow is 3 000–12 000 packets against 0–161 in calm visits.
* **It is all or nothing per visit.** Calm `bbr` visits end with a window of 327–493 kB and lose 0.07–0.25 MB; blown ones end
  at 848 kB–3.7 MB and lose 4–17 MB. Nothing in between.
  *Corrected 2026-12-11, BBR-COST-FIX, review M1*: the window at a visit's end does not tell a blown visit from a calm one. ADOPT's A round 2
  K lost 8.51 MB (5 700 overflowed) and ended at 414 kB; RANKED-LEVERS' AWB round 4 J3 lost 7.78 MB and ended at 23 kB;
  AWB round 4 J1 (void) ended at 1 286 kB losing 0.81 MB (`docs/queue/BBR-COST-REVIEW/recheck-out.txt`, `claude/work-ledger` `c76190a22`). *Theory*: the end
  window is read after quinn's recovery and ProbeRTT. A visit is classed by its bytes lost or its overflow, as the table
  above does: blown visits lose 4.2–19.8 MB with 2 822–14 945 overflowed, calm ones 0.06–0.28 MB with 0–161 (AB, PB and
  ADOPT's A, **measured**); "nothing in between" holds for those two readings, not for the window. The window ranges
  above are AB's and PB's only; ADOPT's A ends calm visits at 327–567 kB and blown ones at 414 kB–2.67 MB.
* **It costs time too.** AB's fill in calm against blown visits: J1 3.30–3.40 against 4.04–5.16 s, J3 4.52–4.67 against
  5.93–6.86 s; K 3.61–3.66 against 3.60–3.74 s (a tie).
* *Corrected 2026-12-11, BBR-COST-FIX, review M2(b)*: **a send window held near the congestion window does not bound it.** AWB, ranked streams
  with W (`--send-window-follows-cwnd`) under `bbr` in the same rows, lost 5.35–15.93 MB in 3 of 15 LOSS visits
  (**measured**). Its round 4 K counted 9 012 datagrams overflowed at the relay against 0.01 MB lost at the server: the two
  counters disagree on that visit, unexplained here; check 1 (§5) reads both for every visit before it trusts either.

The path has room for about 0.39 MB in flight: a 100 kB BDP (20 Mbit/s × 40 ms) and 200 packets of ~1 450 B. A calm window
sits just under that; a blown one is 2–9× it. *Corrected 2026-12-11, BBR-COST-FIX, review m3*: the calm windows, 327–493 kB (AB, PB) and up to
567 kB (ADOPT's A), straddle 0.39 MB rather than sit under it.

## 2 · Why, from quinn's source

quinn marks its BBR **source**: "Experimental! Use at your own risk." (`congestion/bbr/mod.rs`, the doc comment on `Bbr`).
Three lines of that source make the blow-up, read at 0.11.19:

1. **The bandwidth estimate only ever rises.** `bw_estimation.rs`, `on_ack`:
   `if !app_limited && self.max_filter.get() < bandwidth {` … `self.max_filter.update_max(round, bandwidth);`. The windowed
   filter is offered only samples above its maximum, so its 10-round window never expires one
   ([`transport-conclusions.md`](transport-conclusions.md) §1 found this at 0.11.18; 0.11.19 is unchanged).
2. **A sample is two instants, not a flight.** `let bandwidth = send_rate.min(ack_rate);` where `send_rate` is the bytes
   between the last two sends over their gap, and `ack_rate` the bytes between the last two acknowledgements over theirs.
   quinn's pacer sends bursts of 2 ms of window, 10 to 256 packets, back to back (`connection/pacing.rs`,
   `BURST_INTERVAL_NANOS`, `MIN_BURST_SIZE`, `MAX_BURST_SIZE`), and a client acknowledges in
   batches, so both instants can be far above the link.
   *Corrected 2026-12-11, BBR-COST-FIX, review m2*: a batch inside one ACK frame cannot make a high sample. quinn calls the controller's
   `on_ack` once per acknowledged packet with one `now` for the whole frame (`connection/mod.rs` 1618,
   `self.path.congestion.on_ack(` `now,` …); after the frame's first packet `now - prev_acked_time` is 0, `bw_from_delta`
   returns `None` (`if window_duration_ns == 0 {` `return None;`), `.unwrap_or(0)` makes `ack_rate` 0, and the minimum is
   0. A high `ack_rate` needs two ACK frames handled close together; `send_rate` is the gap between the last two sends at
   the time of the acknowledgement, not the acknowledged packet's own. *Theory* either way: check 1 logs both halves.
3. **The window is 2 × that estimate × the minimum round trip, and loss does not shrink it.** `cwnd_gain` is
   `K_DERIVED_HIGH_CWNDGAIN` = 2.0 after Startup; on loss the recovery window is floored at
   `self.recovery_window.max(in_flight + bytes_acked)` (lines joined), so it holds what is in flight; `on_congestion_event` only adds the
   lost bytes to a count. And BBR's pacing rate is computed but never read: quinn's pacer refills
   `window as f64 * 1.25 * elapsed_rtts` for every controller.
   *Corrected 2026-12-11, BBR-COST-FIX, review m1*: "loss does not shrink it" is too strong. On the first loss quinn's BBR enters
   Conservation; `calculate_recovery_window` subtracts the lost bytes (`self.recovery_window -= bytes_lost;`), floored at
   `in_flight + bytes_acked`, and outside Startup `window()` returns `self.cwnd.min(self.recovery_window)` in recovery. So
   loss holds the effective window to what is in flight. What loss never shrinks is `cwnd`, which comes back once a
   round passes without loss (`update_recovery_state`: "Exit recovery when there are no losses for a round."). The
   mechanism below stands with that reading of "the drops change nothing": they change nothing in the estimate.

**Theory, the mechanism.** One sample above the link sets the estimate for the rest of the connection; the window becomes
2 × that × the minimum round trip; the window pacer sends it at 1.25 × window ÷ srtt; whatever the queue cannot hold is
dropped, and the drops change nothing in the model. A calm visit is one where no such sample came. A blown window of 1 MB
on LOSS's 40 ms implies an estimate up to ~100 Mbit/s, 5× the link (**derived**, the aggregation term ignored, so at most).
*Corrected 2026-12-11, BBR-COST-FIX, review m3*: "about", not "at most": in recovery the reported window is `min(cwnd, recovery_window)`, which
can sit under `cwnd`, so the window does not bound the estimate.
*Not checked by intervention*: no row logged the estimate. It is readable without a quinn patch: `Controller::metrics()`
returns `pacing_rate` = estimate × gain × 8, which a recording wrapper like `server/src/transport/restart.rs` can log per
acknowledgement (§5, check 1).

**What BBR does to a neighbour, source.** Scholz et al., *Towards a Deeper Understanding of TCP BBR Congestion Control*,
IFIP Networking 2018 (TUM): "BBR is susceptible to shallow buffers as it overestimates the bottleneck, not recognizing that
the network is strongly congested, since packet loss is not interpreted as congestion." "For shallow buffers up to 2 BDP
retransmission for BBR exceeds the amount for CUBIC by a factor of 10." And against a CUBIC flow: "Up to 1.5 BDP buffer
size, BBR causes constant packet loss as explained in the previous section. CUBIC interprets this as congestion signal and
reduces its sending rate. Up to 3 BDP both flows reach a fair share, while for further increasing buffer sizes CUBIC
steadily claims more." **Measured here**, quinn's BBR beside kernel TCP Cubic on the relay (`transport-conclusions.md` §1, *A
neighbour behind fq_codel*): behind a shallow (20-packet) FIFO BBR took 98.8 % and left TCP 1.2 %; behind fq_codel 49.9 %. A
blown window (§1) is a shallow buffer for any path: it overflows a queue of 2–9× the BDP.

**Whether lost bytes cost a phone's plan: unknown.** No carrier's or 3GPP text was read. *Theory*: an operator counts a
subscriber's bytes at its packet gateway, upstream of the radio; a packet dropped in the radio network's queue was already
counted, one dropped before the operator's network was not. Where a phone's bottleneck sits (the radio cell, theory)
decides it; it is not measured.
*Corrected 2026-12-11, CARRIER-COUNT*: read now, §6. The 3GPP charging specifications count a subscriber's bytes at the
core's user-plane gateway, and the pause of charging "does not address the issue of packets dropped by the NG-RAN"
(**source**, §6.1): a byte dropped in the base station's queue is counted. Whether a phone's overflow happens there is
**theory** (§6.2).

## 3 · Every option

The LOSS form's floors (LINK-CEILING, `lab/link-ceiling/grid-1211.tsv` on `claude/link-ceiling` `e7c416717`, **derived**): the window of 7.38 MB 3.04 s with a
warm sender, a jump group 0.44 s. The wire's floor is every byte once, ×1.0; ranked streams send less than they write when
the reader moves on, so a calm visit's ratio can sit under 1. "Time" and "wire" below are on LOSS unless named.

| # | option | time | wire | build | what decides it |
| --- | --- | --- | --- | --- | --- |
| 0 | **today**, ranked streams under `bbr` | J1 fill 3.30–3.40 s calm, 4.04–5.16 s blown (**measured**, AB) | sent ≤ written calm; ×1.0–2.1 of written blown, in about half the visits (**measured**, AB and PB) | — | — |
| 1 | **ranked streams under `cubic-restart`** (RANKED-LEVERS' A) | fill ×1.9–2.9 of AB's, jump ×1.7–2.2 (**measured**, medians); on DEEP18 fill ×1.1–1.7 of AB's | LOSS ×1.0; DEEP18 2.8–3.0 MB lost a visit, the 800 ms queue's overflow (**measured**) | none, a flag | it is measured: slower, and loses on deep queues instead |
| 2 | **a rate cap over quinn's BBR**: window ≤ 2 × the best delivery rate of the last 10 non-app-limited rounds × min RTT, plus a few packets; `loss_bound.rs` already measures those rounds (`rates`, `bdp()`) | calm visits' time, the blown visits' extra gone (**theory**); a round's delivery rate cannot exceed the link | calm visits' ×1.0 (**theory**) | ~40–60 lines over `loss_bound.rs`'s round code, no quinn patch (**theory**) | check 1 then the plan's cells; risk: the first rounds before any closes are uncapped, and a link that speeds up waits a round to be followed. *Corrected 2026-12-11, BBR-COST-FIX, B1*: this is the bound built and retired in October (below the table): its jitter collapse is measured, and the cap binds in every calm visit (≈ 200 kB on LOSS), so "calm visits' time" and "calm visits' ×1.0" are unmeasured, not given |
| 3 | **quinn's filter fixed**: every sample offered, so it expires in 10 rounds; a delivery rate over a packet's flight | as 2, and Startup's sample too (**theory**) | as 2 | a carried quinn-proto patch; the filter alone ~5 lines, a flight's delivery rate needs per-packet delivered-at-send, ~100+ (**theory**); worth proposing upstream | the same cells; a fourth carried patch |
| 4 | **the pacer reads BBR's rate** | removes the back-to-back bursts that make high send-rate samples; v1's 1.25/0.75 cycle starts to act (**theory**) | reduces, does not bound: the ack-rate half stays | a quinn patch in `connection/pacing.rs` and the controller trait, size not derived | after 2 or 3, only if bursts still overflow |
| 5 | **a lower probing gain** | nothing: quinn's pacer ignores the gain, so `K_PACING_GAIN` changes no send (**source**, §2) | nothing | — | ruled out by the source unless 4 is built. *Corrected 2026-12-11, BBR-COST-FIX, M2(c)*: the *window* gain, `K_DERIVED_HIGH_CWNDGAIN` = 2.0 (`cwnd_gain` after Startup), is the one that acts under quinn's window pacer. *Theory*: lowering it scales a blown window down and does not bound it: §1's blown windows imply an estimate 4–18× the link (**derived**: 848 kB–3.7 MB ÷ (2 × the 100 kB BDP); end windows, so not a bound either way, M1), and even at gain 1 that is a window of 4–18 BDP against the path's ~3.9 |
| 6 | **a loss ceiling**, as `bbr-bound` (v3's 2 % bound by round) | random 1 % loss in bursts trips it often: at 4 % iid +375 ms an ask, up to ×8.3 the fill (**measured**, *The bound, measured*) | on overflow it works: 927 lost against `bbr`'s 17 401 on the deep-buffer fill (**measured**) | built, opt-in | measured: costs the gain BBR was adopted for |
| 7 | **a BBRv3-like response** | v3's goals are "Achieved with average packet loss rates of up to 1%." (§3.1) and it cuts at 2 % a probe round (**source** below); the gain on random loss above that is given up by design | bounded: overflow stops at the 2 % round | ~2 000 lines and per-packet state quinn does not hand over; s2n-quic's is Apache-2.0 Rust to port from | not proposed: it trades the gain for the wire, as 6 measured |
| 8 | **a controller chosen by measured loss** (`transport-conclusions.md` §1, *The ways out*, options 1–2) | Cubic's time where loss is classed congestive, BBR's elsewhere (**theory**) | after a switch to BBR, today's blow-up stays unless 2 or 3 is under it | ~150–350 lines | after 2: it does not touch the blow-up. *Corrected 2026-12-11, BBR-COST-FIX, M2(a)*: that verdict holds for §1's option 2 (the switch to BBR) only; §1's option 1 runs no BBR and is row 10 below |
| 9 | **another QUIC stack's BBR** | unknown | s2n-quic: v2/v3 bounds (**source**); quiche's and msquic's not read | replacing quinn under wtransport: a new server transport | not proposed for V0 |
| 10 | **Cubic that skips the cut on a loss classed random** (`transport-conclusions.md` §1 *The ways out*, option 1; added 2026-12-11, BBR-COST-FIX, M2(a)) | between option 1's and today's: Cubic's time where a loss met a queue, no cut where it met none (**theory**); LOSS's bursts and its 200-packet FIFO make both kinds, and how well they are told apart on such a link is unmeasured (§1 read only a 2002 simulation) | no BBR estimate to blow up: an overflow meets a queue, is classed congestive and cut (**theory**); with no loss the code path is `cubic-restart`'s | a wrapper like `restart.rs`, ~150 lines and tests (§1's estimate) | the plan's cells and the jitter cell (jitter above its queue threshold blurs the class, §1); on DEEP18 every loss is congestive: option 1's time there |
| 11 | **a send window that follows the congestion window, under `bbr`** (AWB; added 2026-12-11, BBR-COST-FIX, M2(b)) | AWB's calm J1 fills 3.53–4.15 s (**measured**) | 3 of 15 LOSS visits lost 5.35–15.93 MB (**measured**): it does not bound the blow-up | built, a lab flag | measured: not a way out alone |

*Corrected 2026-12-11, BBR-COST-FIX, review n1*: the three quotes below are verbatim in `draft-ietf-ccwg-bbr-06` too (fetched 2026-12-11), the
version `transport-conclusions.md` read; -06 places them at §3.2, §2.8 (Beta; -04's §2.7) and §3.1. -06 is the one cited
from here on; -04 was the copy fetched first.

**Source for 7**, `draft-ietf-ccwg-bbr-04` §3.2: "the packet loss rate: the objective is a maximum per-round-trip packet loss
rate of BBR.LossThresh=2% (and an average packet loss rate considerably lower)"; §2.7: "BBR.Beta: A constant specifying the
default multiplicative decrease to make upon each round trip during which the connection detects packet loss (the value is
0.7)." s2n-quic-core 0.92.0 `recovery/bbr.rs` carries the same constants: `LOSS_THRESH: Ratio<u32> = Ratio::new_raw(1, 50)`,
`BETA: Ratio<u64> = Ratio::new_raw(7, 10)`, `HEADROOM: Ratio<u64> = Ratio::new_raw(85, 100)`.

**Recommended to measure first: option 2.** It aims at the cause §2 reads, changes nothing in a calm visit by construction
(a calm window, 327–493 kB, is under 2 × the link's rate × the round trip plus the queue's share), needs no quinn patch, and
leaves BBR's answer to random loss untouched. Option 3 is the same fix where it belongs, for upstream. How it serves the
value statement: a phone on a lossy link keeps BBR's faster fill without spending up to twice the data or crowding out
the household's other traffic.

*Corrected 2026-12-11, BBR-COST-FIX, review B1: the recommendation above is withdrawn and the ranking below is provisional.*

**Option 2 was built and retired in October.** `transport-conclusions.md` §1 *A bounded BBR, retired* (rows BB2, BBF,
`3a221e5`), **source**: "A cap held quinn's BBR window to g × (the best delivery rate of the last ten round trips × the
minimum round trip), over the public `Controller` trait." That is option 2 with g = 1.25 for 2. **Measured** there: on 1 %
and 3 % loss it kept BBR's fill (3.86 / 3.92 s against 3.88 / 3.87 s) with 0 / 0 % overflow against 43.4 / 44.5 %; on
±20 ms jitter it collapsed, 79.9 s [12.6–281.4], 4 of 7 on the floor; a 10 s windowed minimum "did not rescue it"; retired
2026-10-02. Its cause, **source**: "It multiplies by quinn's all-time minimum round trip, so held at its cap its next cap
is 1.25 × window × min ÷ srtt: it shrinks whenever srtt exceeds 1.25 × min, and the 4-packet floor is absorbing."

**What g = 2 changes, theory.** Held at its cap the next cap is 2 × window × min ÷ srtt when the delay is not the
connection's own queue (jitter, a radio's scheduling: a phone's case), so the shrink moves from srtt above 1.25 × min to
srtt above 2 × min; whether ±20 ms jitter crosses that depends on the base round trip and the trough that sets min, and is
not derived here. When the delay is the connection's own queue (LOSS: srtt 99–158 ms over a ~40 ms minimum) the delivered
rate stays the link's and the cap stays 2 × the BDP: stable. The 4-packet floor stays absorbing. g = 2 narrows the
collapse; nothing in it removes it.

**"Changes nothing in a calm visit by construction" is false.** The option as defined has no queue share: on LOSS its cap
is 2 × 2.5 MB/s × ~0.040 s ≈ 200 kB plus a few packets (**derived**), under every calm window (327–493 kB AB and PB,
327–567 kB ADOPT's A). It binds in every calm visit and cuts the window BBR keeps for ack aggregation (`calculate_cwnd`:
`target_window += self.ack_aggregation.max_ack_height.get();`). Whether that costs time is unmeasured.

**Re-ranked, provisional** (theory; check 1 decides whether the estimate's jump is the cause at all):

1. **Option 3, quinn's filter fixed**: every sample offered, so a high one expires in 10 rounds. The window keeps BBR's own
   terms, the aggregation term included, and has no cap that a jittery srtt can ratchet down. It bounds a bad sample's
   life, not its making (m2's two close ACK frames still make one); a carried quinn-proto patch, the filter alone ~5 lines
   (theory), proposed upstream.
2. **Option 10, Cubic that skips the cut on a loss classed random**: no BBR estimate exists to blow up; its gain on LOSS
   rests on a classifier whose accuracy on bursty loss is unmeasured.
3. **Option 2 at g = 2**, only as a measured arm with the jitter cell beside it, since the same design at 1.25 collapsed
   there and it binds every calm visit.

How this serves the value statement is unchanged: a phone on a lossy link keeps BBR's faster fill without spending up to
twice the data or crowding out the household's other traffic; which option does so is now the plan's to show.

## 4 · On the host's profiles (theory, the predictions the plan tests)

The host's egress profiles (`lab/host/egress-profile`, `claude/h2-arm-build`), the path's round trip 114–161 ms and its
~53 Mbit/s ceiling (HOST-CEILING):

| profile | its queue against BDP (**derived**) | `bbr` today, predicted | the rate cap (2), predicted |
| --- | --- | --- | --- |
| `loss1-40`: 40 Mbit, 667 packets, 1 % iid | ~1.0 MB against ~0.6 MB: ~1.5 BDP | calm: ×1.01 wire; blown visits overflow as on LOSS | ×1.01, time as calm |
| `burst1-40`: 40 Mbit, 667 packets, GE 0.26 % / 25.8 % | as above | as above | as above |
| `policer-10`: 10 Mbit, 32 kB burst, 3 kB limit | ~0 against ~0.16 MB | **every visit overflows**: the window's second BDP has nowhere to wait, ~half the bytes sent lost, wire ~×2 | still ~×2: a cap at 2 × BDP keeps the second BDP; only a gain near 1 or a loss response removes it |
| `deep-18`: 18 Mbit, 23 ms, 1 235 packets | ~1.8 MB against ~0.3 MB | 0 lost unless a blown window passes ~2.1 MB | 0 lost |

*Corrected 2026-12-11, BBR-COST-FIX, B1*: the last column's calm predictions ("×1.01, time as calm", "0 lost") assumed the cap never binds a
calm visit; on LOSS it binds every one (§3). On the host's paths (114–161 ms) whether it binds a calm visit is not
derived (no calm window was measured there); its time is the plan's to measure, and none of these profiles has jitter,
where the retired bound collapsed.

**The policer is where option 2 is predicted not to be enough** (theory): any window above one BDP is lost there, Scholz's
"constant packet loss". If the plan confirms it, the smallest next lever is option 2 with a window gain under 2 after a
round losing to overflow, which is a design of its own.

## 5 · The measurement plan (a rule to commit before any row; not run here)

* **Check 1, by intervention, before any cell**: a recording wrapper logs `metrics().pacing_rate` per acknowledgement under
  `bbr` on the relay's LOSS form; prediction: every visit that ends with a window over 0.8 MB shows an estimate over 2× the
  link before its first overflow, and no calm visit does. Then the rate cap on and off, interleaved: the blown visits vanish
  with it on and return with it off. A result that does not show the estimate's jump counts for nothing.
  *Corrected 2026-12-11, BBR-COST-FIX, M1 and m2*: a visit is blown by its bytes lost (> 1 MB) or its overflow, or by its window's maximum over
  the visit from this log, never by its end window. The wrapper also logs both halves of each sample, `send_rate` and
  `ack_rate`, recomputed from the `on_sent` and `on_ack` calls it forwards as `bw_estimation.rs` computes them, and the
  relay's and the server's loss counters for each visit (M2(b)). The arm under intervention is option 3's patched filter
  first (§3, re-ranked), the cap second.
* *Corrected 2026-12-11, BBR-COST-FIX, B1*: **the jitter cell** — the retired bound's ±20 ms (`controller_browser_cells.sh jitter20` on the relay;
  no host profile carries jitter, `lab/host/egress-profile` on `claude/h2-arm-build`) — for every capped arm and option 3;
  and **calm-cell time under any cap**: `clean-40` and the calm visits of each lossy cell, fill and jump, against `bbr`.
  Arms gain option 3 and option 10 once built.
* **Arms**: `bbr` (the release), `cubic-restart`, the rate cap (once built), `bbr-bound` on the policer only. Williams order,
  each visit refusing a server whose banner names another controller.
* **Cells**: the host's `loss1-40`, `burst1-40`, `policer-10`, `deep-18`, `clean-40` as the control; `dbts_b1-q8-g8` fill and
  J1, J3 jumps; ≥ 5 rounds. Read per visit: bytes written, sent, lost (quinn's counters), the final window, fill and jump.
* **The fairness cell**: a TCP Cubic download from the host to the same runner through the same profile, started 5 s before
  the visit; read its goodput during the fill against its goodput alone. Predicted: on `policer-10` under `bbr` the TCP flow
  falls to under 10 % of its alone goodput; under the rate cap the same (theory, §4); under `cubic-restart` near half.
* **Firm differences first**: a `cubic-restart` visit's window never exceeds what its losses allow; the cap's window never
  exceeds its cap in telemetry; `deep-18` loses nothing under any arm but a blown `bbr`. A run that does not show these is void.
* **The phone**: PHONE-ROUND-SITTING-RANKED's rows were not in when this was written; its mobile byte counters, when they land,
  say whether a phone's real path shows blown visits.

The host is held by one row at a time (`docs/queue-2026-12-09.md` on `claude/work-ledger` `e650d9a6a`, §The host is one at a time); every result names the host's
ceiling and the runner's limits.

## 6 · Whether the bytes the network drops still cost a phone's plan

*2026-12-11, queue row CARRIER-COUNT. Research only, nothing run. Sources fetched 2026-12-11: the ETSI copies of 3GPP
TS 32.255 V19.7.0, TS 32.251 V19.0.0, TS 23.501 V19.9.0, TS 23.502 V19.9.0, TS 29.244 V19.6.0, TS 37.340 V19.3.0 and
TS 38.323 V19.1.0 (all Release 19); RFC 9000 and RFC 9001; three measurement papers named where quoted. No carrier's own
terms say how dropped or resent bytes are counted: none was found that does (§6.4).*

### 6.1 Where a mobile network counts a subscriber's bytes (source)

**At the core's user-plane gateway**, the UPF in 5G and the P-GW in 4G, before the radio network. TS 32.255 §5.2.1.4 (5G
data connectivity charging): "The amount of data counted shall be the user plane payload at the UPF separated between UL
and DL." TS 32.251 (4G): "The amount of data counted in P-GW shall be based on: - in case of GTP based tunnelling and
interworking with external IP networks; the inner IP packets in the GTP-U packet (T-PDU, see TS 29.281 [217])".

**The one correction the standard has stops at the core.** TS 23.501 §5.8.2.20: "The SMF Pause of Charging functionality is
supported with the purpose that the charging and usage monitoring data in the core network more accurately reflects the
downlink traffic actually sent to the (R)AN. When the amount of downlink data incoming at the UPF for a PDU Session that is in
deactivated state goes above a pre-configured threshold, the pause of charging functionality ensures that data that dropped
in the core network is not included in charging and usage monitoring records." And TS 23.502 §4.4.4, the procedure: "NOTE 2:
In this release of the specification, pause of charging procedure does not address the issue of packets dropped by the
NG-RAN." Its triggers are an operator's threshold on "packets/bytes dropped at UPF in downlink since last time the N3 tunnel
towards the AN was released" and a radio link failure, so it acts on a phone that is out of reach, not on a connected phone
whose base station's queue overflows. TS 29.244 §5.2.2.2.1 gives the gateway the counter it needs ("the Dropped DL Traffic
Threshold IE, to request the UP function to generate a usage report when the downlink traffic that is being dropped reaches
the threshold"), again for traffic dropped at the gateway.

**The radio network counts only in one case, and not for the bill.** With a second radio (dual connectivity), the node
running PDCP reports a volume, TS 37.340 §10.11.1: "Downlink data volume is counted in bytes of PDCP SDUs successfully
delivered to the UE over NR (for RLC AM) or transmitted to the UE over NR (for RLC UM)." TS 32.255 §5.1.10 says these
reports are extra: "Volumes for the secondary RAT are reported to the CHF in addition to, and uncorrelated from volumes of
reported usage, which are undifferentiated between primary and secondary RAT. Considering both volumes would imply the same
traffic to be counted twice."

**The base station may drop what the gateway counted.** TS 38.323 §5.3 (PDCP): "When the discardTimer [...] expires for a
PDCP SDU, the transmitting PDCP entity shall: [...] discard the PDCP SDU along with the corresponding PDCP Data PDU." The
specifications leave a base station's buffer size and its drop policy to the vendor (not read in any 3GPP text here).

So, **from the sources**: a downlink byte that reaches the core gateway is counted, whether or not the base station later
delivers it; a byte dropped before the gateway (on the Internet, at our host's egress, at a peering link) is not.

### 6.2 Where a sender's overflow happens on a cellular path (theory, with sources)

* **The base station keeps a queue per phone.** Winstein, Sivaraman and Balakrishnan, *Stochastic Forecasts Achieve High
  Throughput and Low Delay over Cellular Networks*, NSDI 2013, p. 460: "Most (in fact, all, to our knowledge) deployed cellular
  wireless networks enqueue each user's traffic in a separate queue." And: "A "bufferbloated" base station at one link rate
  may, within a short amount of time, be under-provisioned when the link rate suddenly increases, leading to extremely high
  IP-layer packet loss rates (this problem is observed in one provider [16])."
* **Measured once, on 3G**: Peng, Tu, Li and Lu, *Can We Pay for What We Get in 3G Data Access?*, MobiCom 2012, §4.1.3, a
  UDP sender above the radio's rate: "First, the core network receives almost all data packets (i.e., VOP ≈ VSR). The
  charging gap is still caused by the unsuccessful packet delivery from RAN to UE. Second, packets are dropped in RAN because
  the incoming source rate is much higher than the effective rate r of the wireless link to the phone". In their Table 1, at
  800 kbit/s for one minute in the weakest zone, the phone received 1.46 MB of the 6.0 MB the operator saw, a 4.54 MB gap.
  Their account of the cause, §1: "Charging action is taken at the core components (e.g., GGSN/SGSN in 3G UMTS) inside the
  cellular infrastructure. The core components simply record the data volume traversing them to/from the given user for
  charging purpose."
* **What follows, theory**: when the radio is a phone's slowest hop, which it is for a phone on cellular data unless the
  server's own uplink is slower (the lab host's ~53 Mbit/s cap, `docs/design/lab-host.md` §8, can be the slower), a sender
  that overshoots fills the base station's queue for that phone, behind the gateway, and the overflow is counted. Random
  radio loss is a different case: RLC acknowledged mode repairs it below IP, so the gateway counts that byte once (TS 37.340
  above counts in "PDCP SDUs successfully delivered ... (for RLC AM)"); the relay's LOSS form, whose loss reaches the sender,
  is a model of neither case alone.

### 6.3 What a resent byte costs (source, then theory)

Go, Won, Foo Kune, Jeong, Kim and Park, *Gaining Control of Cellular Traffic Accounting by Spurious TCP Retransmission*, NDSS
2014, §I: "We find that 9 cellular ISPs blindly account for every IP packet"; "The remaining 3" remove TCP retransmissions
from the bill ("The alternative approach is to remove retransmitted packets from the usage amount for billing"). Those 12
operators in 6 countries were measured in 2013-14; nothing newer was found.

A QUIC resend cannot be told apart that way (**theory**, from the protocol): RFC 9000 §13.3, "QUIC packets that are determined
to be lost are not retransmitted whole. [...] Instead, the information that might be carried in frames is sent again in new
frames as needed"; §12.3, "A QUIC endpoint MUST NOT reuse a packet number within the same packet number space in one
connection"; and RFC 9001 §5.4 encrypts that number: "Parts of QUIC packet headers, in particular the Packet Number field,
are protected using a key that is derived separately from the packet protection key and IV. The key derived using the
"quic hp" label is used to provide confidentiality protection for those fields that are not exposed to on-path elements." A resent QUIC packet is a new packet to the
gateway, so even an operator that removes TCP's resends counts ours.

### 6.4 What it means for §1's lost bytes

* **Derived, if a phone's overflow is at its base station (§6.2's theory)**: every byte §1 counts as lost was counted at the
  gateway, and its resend was counted again. A blown visit loses 4.2–19.8 MB (§1, **measured** on the relay); against
  `dbts_b1`'s 23.2 MB (the volume's size as RANKED-DEEP-CAUSE's brief gives it) that is a bill of about ×1.2–1.9 the series for one visit (an upper ratio for a visit that fetches less
  than the whole series). Calm visits' 0.06–0.28 MB is under 1.2 % of the series. Under `cubic-restart`, ≤ 0.73 MB.
* **Not counted**: overflow at a queue before the gateway, such as the lab host's own egress under its cap, or a fixed link
  behind home Wi-Fi (no mobile plan).
* **Unknown**: any carrier's own wording (searched, none found that names dropped or resent bytes; one large US carrier's
  usage FAQ says data is billed by what is "sent and received", not quoted here because it says nothing about drops);
  base stations' per-phone buffer sizes and drop policies (vendor choices); whether any operator bills from the radio
  network's delivered volume (the standard reports it only as an extra, §6.1); 5G operators' resend policies (§6.3 is
  2013-14 and TCP's); unlimited and zero-rated plans, where a byte costs nothing on the bill but still costs the cell.
* **What would measure it**: the phone's own mobile byte counter beside the server's bytes sent, per visit
  (PHONE-ROUND-SITTING-RANKED; its status file said "rule committed, nothing run" when read, 2026-12-11 14:44 UTC), a blown visit read against a calm one.

**For the owner, in plain words.** A mobile operator weighs your data at the door of its core network, before the radio
mast. The standards say so in one sentence ("the user plane payload at the UPF"), and the one mechanism they have for not
charging dropped data stops at that door: it "does not address the issue of packets dropped by the NG-RAN". The mast keeps
a separate waiting line for each phone; when our server sends faster than the radio can carry, that line overflows and the
mast throws the excess away, after it was already weighed. A study on 3G measured exactly this: the operator saw 6.0 MB, the
phone got 1.46 MB. QUIC then sends the lost data again in fresh, encrypted packets, which the operator weighs a second time;
even the few operators that forgive TCP's resends cannot see that ours are resends. So if BBR's blown visits happen on a real
phone the way they do on the relay, the phone's plan pays for them: a visit that should cost 23 MB could cost up to about
43 MB. That "if" is the open part: whether real cellular links make BBR overshoot like the relay does is what the phone's byte
counter will tell us, and no carrier we could find says any of this in its own terms.

## 7 · Option 3 measured: the filter alone does not bound the estimate (2026-12-11, BBR-FILTER-FIX)

*Queue row BBR-FILTER-FIX: the rule committed before any row (`docs/queue/BBR-FILTER-FIX.md` on `claude/work-ledger`
`4dbc978f2`), 180 visits on the relay, `lab/bbr-filter/` (rows `rows-1211.jsonl`, the rule's reading `verdict-1211.txt`,
`rises-1211.txt`, the mutants). Nothing adopted.*

**The intervention.** A carried patch, `patches/quinn-proto-0.11.19-bbr-every-sample.patch`, off by default and switched on by
the lab flag `--bbr-every-sample` (`lab-levers`), offers quinn's 10-round max filter every non-zero sample that is not
app-limited, and an app-limited one only above its maximum. That is BBRv1's rule, **source**,
`draft-cardwell-iccrg-bbr-congestion-control-00` §4.1.1.5: "if (rs.delivery_rate >= BBR.BtlBw || ! rs.is_app_limited)", where
quinn's is `if !app_limited && self.max_filter.get() < bandwidth` (§2, item 1). The `> 0` guard is ours: after an ACK frame's
first packet quinn's sample is 0 (§2, m2), and a window of zeros would empty the filter. Its upstream form is the one-line
condition, with the guard, and no flag. *Corrected 2026-12-11, on review (BBR-FILTER-FIX-REVIEW n1; BBR-FILTER-FIX-FIX):* not quite BBRv1's rule: the patch's app-limited half is
`max < bandwidth` where the draft's is `>=`, so an app-limited sample equal to the maximum does not refresh the maximum's round
(untested either way; review's Q2). Its app-limited half is now tested (`a_low_app_limited_sample_is_not_offered`, failing on
the review's mutant Q1, `lab/bbr-filter/mutants.txt`). The controller trace of the `telemetry` build (`lab/server-telemetry` `cc_trace.rs`)
now logs the filter's value (`estimate`) and each acknowledgement batch's highest sample with its two halves.

**Check 1 (measured, 120 AB and AA visits).** (a) holds: every blown visit but one showed an estimate above 2× the link (LOSS
27 of 27, JIT 33 of 34; DEEP18 had none blown). (b) fails: calm visits reach it too (LOSS 3 of 13, DEEP18 8 of 40, JIT 3 of 6).
So an estimate above 2× the link is in every blow-up but does not make one by itself; where a deep queue absorbs the window
(DEEP18, 800 ms) it overflows nothing. Under the release the estimate never fell in any of the 120 visits (**measured**: §2's
"only ever rises" checked by its trace).

**The firm difference theory made did not show, so the run is void by its rule.** The prediction was that under AF the
estimate falls at least once in every visit whose fill lasts over 1.5 s. It did not fall in 18 such visits (LOSS 7, JIT 11).
**Why, measured from the same traces** (`rises-1211.txt`): the estimate keeps setting new maxima. On LOSS an AF visit's
estimate rose a median 5 times after passing 2× the link, a median 422 ms apart (p90 1.7 s), reaching 13× the link at the
median and 26.5× at most; each new maximum restarts the filter's 10-round window, so a high sample is replaced by a higher
one before it can expire. *Theory*: the samples themselves are above the link (§2 item 2, two close ACK frames or a send
burst), and a blown visit makes them every few hundred milliseconds; a filter that forgets them in 10 rounds cannot keep up.
The filter alone bounds a sample's life only where high samples are rare.
*Corrected 2026-12-11, on review (BBR-FILTER-FIX-REVIEW M2, m1, m2; BBR-FILTER-FIX-FIX):* **the rises are measured; that they are the whole cause is theory.** The trace logs
neither quinn's round count nor whether a sample was app-limited, so "each new maximum restarts the filter's 10-round window"
is not visible in it. Taking each visit's last srtt as its round, the longest gap between rises exceeds ten rounds in 6 of the
18 void visits (1.01 to 1.35 times ten rounds, *derived*, `claude/work-ledger:docs/queue/BBR-FILTER-FIX-REVIEW/rederive-out.txt`), where a fall was due
if samples were offered. Two alternatives fit as well (*theory*): app-limited stretches offer no sample, so nothing expires
in them; and rounds run longer than the last srtt while the queue fills. Telling them apart needs `round` and `app_limited`
in the trace. **JIT's own numbers**, beside LOSS's above: AF's estimate rose above 2× the link a median 0 times a visit on JIT
(at most 7; gaps a median 380 ms, p90 2.6 s, `rises-1211.txt`); counting every rise, JIT's 11 void visits rose 7 to 15 times
(median 11), LOSS's 7 rose 7 to 12 (median 11) (*measured*, the same traces): on JIT the estimate stays fresh by rises below
2×, not above. **The firm difference was conditional**: theory makes a fall certain only after ten rounds with samples
offered and no new maximum; the rule asked for a fall in every fill over 1.5 s without that condition. The void stands by the
rule as written; a next rule states the condition.

**What the void run still shows (measured, not a verdict).** AF did not lower the blow-ups: LOSS blown 16 of 20 against AB 13
and AA 14 of 20 (one-sided Fisher p 0.91), median lost 10.5 MB against 4.3 and 6.1; JIT 16 of 20 against 16 and 18; DEEP18 3 of
20 against none. AF's time is a tie in 18 of 20 readings, two costs on DEEP18 K (jump ×1.50, refill ×1.63), every reading
provisional for want of kept visits (81 of 180 visits voided by the relay's timing guard).
*Corrected 2026-12-11, on review (BBR-FILTER-FIX-REVIEW M1; BBR-FILTER-FIX-FIX):* the rule defines **27** time readings, not 20: `verdict.py` dropped the 7 with fewer than two kept
visits an arm without a word. Re-read (`verdict-1211.txt`, every reading printed): 2 unreadable (LOSS X fill and exact, no
kept AB visit), 5 on one visit (DEEP18 J1 fill and jump, one AF visit; JIT K fill, jump and refill, one AB visit), 20 provisional.
The one-visit readings hold a third cost: **JIT K jump AF/AB 2.53 [1.22-3.07]**, on one AB visit. So: 22 ties, 3 costs (DEEP18
K jump and refill, JIT K jump), 2 unreadable; none firm.

**Re-ranked, provisional.** Option 3 as a filter patch is measured not to be enough on LOSS and JIT; it is the sample's making
that has to change: a delivery rate over a packet's flight (option 3's second half, quinn's per-packet delivered-at-send,
~100+ lines, theory), or option 10, which builds no estimate. Option 2 at g = 2 is still unmeasured on the jitter cell.
How it serves the value statement: it tells which fix can keep a phone's fill fast without spending the lost bytes; this
one cannot.

**Limits.** One DBT volume (`dbts_b1-q8-g8` with `dbts_b1`); the userspace relay on one 4-vCPU container (servers and browser
on CPUs 0-2, the relay on 3), 81 of 180 visits voided by its timing guard (timings from kept visits only, bytes from all);
5 rounds; the `telemetry` build in every arm (its per-batch trace, the same cost in each); each visit's estimate series capped
at 600 changes; no host, no phone, no real link; one visit (AB LOSS X round 4, void, 5 kB lost) has two connections in its trace slice
(*added 2026-12-11, BBR-FILTER-FIX-REVIEW n2*: harmless here, its first connection read); the bandwidth estimate read from quinn's `Debug` text, since the type keeps
it private.

## 8 · The release's 240 000 B start against 12 000 and 38 400 B (2026-12-11, BBR-FILTER-FIX-FIX)

*Queue row BBR-FILTER-FIX-FIX (the owner, 12-11 17:00: "an initial-window arm too"): the rule committed before any row
(`docs/queue/BBR-FILTER-FIX-FIX.md` on `claude/work-ledger` `50406d4fb`, 18:02:04 UTC; first counted row 18:07), 240 visits on
the relay, `lab/bbr-filter/` (rows `rows-iw-1211.jsonl`, the rule's reading `verdict-iw-1211.txt`, the servers' banners
`banners-iw-1211.txt`). Nothing adopted: the default is the owner's.*

**The question.** Since `bbr` became the release's default, a fresh connection starts at quinn's BBR window, 200 × 1 200 =
**240 000 B** (**source**, quinn-proto 0.11.19 `congestion/bbr/mod.rs`, `const K_MAX_INITIAL_CONGESTION_WINDOW: u64 = 200;`),
not the 12 000 B of quinn's Cubic the release ran before. Arms, one binary, all `--congestion bbr`: AB the release, AA the
release again, I12 and I38 with `--initial-window-bytes` 12 000 and 38 400; LOSS, DEEP18, JIT; J1, J3, K, X; 5 rounds.

**Theory first (written before the rows).** quinn paces any window at 1.25 × window per srtt (`connection/pacing.rs`), so the
240 000 B first flight fills a 200-packet queue at 20 Mbit/s to about 133 packets at LOSS's RTT and 67 at JIT's (*derived*):
it overflows nothing by itself. In STARTUP the window doubles a round (`calculate_cwnd`), so a smaller start delays frame 0
(467 835 B, read from the bundle) by the rounds it needs to pass the path's BDP: predicted I12 +90 / +100 / +250 ms (LOSS /
DEEP18 / JIT), a cost; I38 +40 / +50 / +120 ms, a tie; everything else a tie; blown visits neither fewer nor more.

**Measured.** The firm differences hold: banners `initial_window=12000`, `=38400` and none; every visit's first window within
[W0, 2 W0] (AB, AA 241 065-241 066 B; I12 12 135-13 066; I38 39 465-39 466). 0 errors; 31 of 240 visits voided by the relay's
timing guard (timings from kept visits only).
* **The first picture costs under both smaller starts**: I12 costs in 9 of its 12 readings (JIT ×1.16-1.20, LOSS ×1.06-1.11,
  DEEP18 ×1.06), I38 in 11 of 12 (×1.07-1.15), the rest ties; pooled medians, kept visits: AB 1 408 / 1 550 / 2 617 ms, I12
  +110 / +87 / +462 ms, I38 +194 / +173 / +272 ms. **Misses**: I38 was predicted a tie and costs; I12 on JIT costs about twice
  the prediction; I38 slower than I12 on LOSS and DEEP18 is unexplained (*not read*: the extra rounds' cause, the client's
  delayed acknowledgements a candidate, *theory*).
* **The exact frame costs under I12** (×1.20-1.39 on every form, I38 ×1.09-1.27 on DEEP18 and JIT), which the theory did not
  predict. *Derived, after the rows*: the exact series has its own connection, quiet until the ask, and starts its ~2.15 MB
  HTJ2K frame (the bundle's median) from W0 too, so it pays the same extra rounds.
* **The fill**: I12 costs on JIT J3, K and X (×1.07-1.16), I38 on LOSS X (×1.09); the other 44 fill, jump and refill readings of the two arms tie.
* **The wire: no difference.** Blown visits (lost > 1 MB) LOSS AB 10, AA 8, I12 6, I38 11 of 20; DEEP18 0, 0, 0, 1; JIT 15, 17,
  15, 16; every one-sided Fisher p ≥ 0.20, neither fewer nor more. Median lost bytes swing with the A/A arm (LOSS AB 3.45 MB,
  AA 0.16 MB), so they decide nothing here. JIT's first loss came later under I12 (median 1.72 s) and I38 (1.48 s) than under
  AB and AA (1.16, 1.12 s): no arm's first flight overflowed.

**Verdict by the rule: the 240 000 B start costs nothing measured here.** No smaller start helps in any of its 39 readings or
has fewer blown visits on any form; both cost the first picture (pooled, 90-460 ms) and the exact frame, and leave the blow-ups as they
are: the bytes lost come from the estimate (§2, §7), not from the start. How it serves the value statement: the release's
`bbr` start is the one that gives the fastest first picture and exact frame on these links; lowering it would cost the reader
time and save no bytes. `--initial-window-bytes` stays as it is (unset under `bbr`); the default is the owner's.

**Limits.** One DBT volume (`dbts_b1-q8-g8` with `dbts_b1`); the userspace relay on one 4-vCPU container (servers and browser on
CPUs 0-2, the relay on 3); 5 rounds, 3-5 kept visits a reading (several provisional, each named in `verdict-iw-1211.txt`); the
`telemetry` build in every arm; the first picture's clock from the page's navigation (page, handshake and decode included,
the same in every arm); a real path's queue, a phone's radio and the lab host not tested: a 240 000 B first flight into a
queue shallower than 133 packets at 20 Mbit/s would overflow (*derived*, untested).

## 9 · The sample's making: a delivery rate per packet's flight (2026-12-11, BBR-RATE-SAMPLE)

**Why quinn's reading runs far above the link (source, then derived).** quinn-proto 0.11.19 `bw_estimation.rs`: `send_rate`
is the last datagram's bytes over the gap between the connection's last two sends (`self.prev_sent_time = self.sent_time;`),
not the acknowledged packet's, and `u64::MAX` (a skip) when they share an instant; `ack_rate` is the one packet just acked over
the gap since the previous `on_ack`; the acked packet's send time is passed and unused (`_sent: Instant`). So a frame's first
packet reads 1 200 B over the gap between two ACK frames: 100 µs apart is 12 MB/s, 4.8× a 2.5 MB/s link (*derived*). The
authors' estimator, draft-cheng-iccrg-delivery-rate-estimation-02 (**source**): "ack_elapsed = C.delivered_time -
P.delivered_time", "send_elapsed = (P.sent_time - P.first_sent_time)", "delivery_elapsed = max(ack_elapsed, send_elapsed)",
"delivery_rate = data_acked / delivery_elapsed", and "if (rs.interval <  MinRTT(tp))" … "return false  /* no reliable
sample */". Its interval spans a packet's flight, at least a round trip, so a close pair of ACK frames moves it by a fraction.

**Built** (`patches/quinn-proto-0.11.19-bbr-delivery-rate.patch`, off by default, lab flag `--bbr-delivery-rate`): that estimator
per ACK frame, the filter's rule unchanged (only rising). Departures, named: app-limited is quinn's connection flag at the ACK;
bytes in flight are quinn's at each batch's end; sends sharing an instant share one snapshot. 9 tests in the patched crate, 8
mutants each failing one (`lab/bbr-filter/mutants-rate.txt`).
*Corrected 2026-12-11, BBR-RATE-SAMPLE-FIX (the review's B1 and n1)*: two departures were not named. **(4)** The shared snapshot
was dropped at the first ACK frame that sampled it (`end_acks` popped every state up to and including the newest acked one,
`s.sent_time <= p.sent_time`), so a later frame acking more packets of that send instant made **no sample**; the draft keeps a
packet's state until that packet is acked and samples every ACK that newly acks one. Two sends at one instant acked in two
frames gave 60 000 B/s, then nothing (**measured**, the patched crate, BBR-RATE-SAMPLE-REVIEW's probe). **(5)** The newest
packet is picked by send time, as Linux does, not by the draft's strict `>` on `P.delivered`, which as written makes no
sample from the first flight (all `P.delivered` 0); harmless here, named. Every number of this section is **this patch's**
(436801597, called AR below), not the draft's estimator's. AR2, the patch without departure (4), is §9.1.

**Run** (rule in `claude/work-ledger:docs/queue/BBR-RATE-SAMPLE.md`, committed 19:10 UTC before any row; 300 visits 19:16-19:51,
0 errors; AB, AA the release, AR with the patch, R `cubic-restart`, C `cubic-classify`; LOSS, DEEP18, JIT × J1, J3, K, X × 5;
`lab/bbr-filter/verdict-rate-1211.txt`). Firm differences all held (banners, AR's samples under 3× the link on LOSS and DEEP18,
the release's estimate never falling).

* **Readings (measured).** AR's estimate peaked at 1.02× the link at the median visit on LOSS and DEEP18 (max 1.04, 1.05) and
  1.11× on JIT (max 1.15); no AR sample above 2× in any of 60 visits. The release's: 5.2× / 1.7× / 5.1× at the median, up to
  13.9× / 9.7× / 21.2×.
* **Wire (measured).** Blown visits (> 1 MB lost): LOSS AR 0/20 against AB+AA 16/40, JIT 1/20 against 38/40 (Fisher p 0.0004
  and < 0.0001: **fewer**); DEEP18 0/20 against 1/40. *Added 2026-12-11, BBR-RATE-SAMPLE-FIX (the review's m2)*: AR's one
  blown JIT visit (K, round 4, 1.24 MB) is `VOID` and its estimate peaked at 1.11× the link, so that loss is not from an
  over-reading; and the 1 MB bar sits at JIT's floor (R and C lose 0.95-1.04 MB in most JIT visits), so their 6/20 and 4/20
  below are near-threshold counts. Median lost per visit LOSS 0.10 MB against 0.98 and 0.15; JIT 0.25 against
  8.1 and 6.5; sent 9.0 MB against 14.2 on LOSS, 9.9 against 22.9 on JIT. R and C: none blown on LOSS, 6 and 4 on JIT, and
  **every** DEEP18 visit blown (2.9 MB, the Cubic window overflowing the 800 ms FIFO).
* **Time (measured, every reading printed, 39 an arm).** AR: 10 help, 18 tie, **11 cost**. The help: JIT's fills ×0.73-0.94,
  its jumps ×0.41-0.94, K's refill ×0.65; LOSS's J3 jump ×0.88 and K refill ×0.82. The costs: **the first picture** on LOSS and
  DEEP18 in every cell (×1.06-1.11) and JIT J1 (×1.06); **the exact frame** on LOSS (×1.11) and DEEP18 (×1.08). R: 26 costs; C: 19.
  AR beside C (reported, not ruled): within ±10 % on LOSS and JIT but JIT J1 jump (AR 1.13× C); on DEEP18 AR's jumps 0.35-0.46× C's and fills 0.59-0.67×.
* **Why the start costs (derived, then theory; *corrected 2026-12-11, BBR-RATE-SAMPLE-FIX*: one of two candidates, below).** At 250 ms into a connection the release's estimate already sits at 1.7× the
  link on LOSS and DEEP18, AR's at 0.66× (it reaches 1.00 at 500 ms; `lab/bbr-filter/early-rate-1211.txt`). *Theory*: the
  release's first over-reading is what sizes its window for frame 0 (~470 kB) and the exact frame (each its own fresh
  connection, §8); AR's first samples include the round trip of a flight that started from nothing, as the draft intends, so
  Startup grows from a true rate. Not checked by intervention. *The second candidate (theory, BBR-RATE-SAMPLE-REVIEW's B1)*:
  departure (4) above drops the samples of a burst's later ACK frames, those whose `delivered` grows toward the true rate,
  which could hold AR's estimate low early. Checked by intervention in §9.1: **not this one** (AR2 ties AR on all six start
  readings).

**Verdict by the rule: not "the sample fix worth carrying" as it stands, because **this patch** (*scoped 2026-12-11,
BBR-RATE-SAMPLE-FIX*) costs the first picture and the exact frame (6-11 %, ~100 ms); it removes the blow-ups on LOSS and JIT and never reads above 1.15× the link.** Misses named: the
first-picture and exact-frame costs (predicted a tie), DEEP18's jumps (predicted to help, a tie), LOSS's lost bytes (predicted
C's 0.24-0.33 MB, fell to 0.10). *Theory, for the next row*: the costs sit in a connection's first few hundred milliseconds,
so AR with a start that does not wait on the estimate (Startup's first rounds on the initial window alone) might keep the
first picture and the blow-ups' end; not built or measured. How it serves the value statement: it shows the lost megabytes
come from quinn's reading, and that a correct reading keeps a phone's fill fast on the lossy and jittery links at ~100 ms
on each fresh connection's first frame.

**Limits.** One DBT volume (`dbts_b1-q8-g8` with `dbts_b1`); the userspace relay on one 4-vCPU container (servers and browser on
CPUs 0-2, the relay on 3), 10 of 300 visits voided by its timing guard (timings from kept visits, bytes from all); 5 rounds, 4-5 kept
visits a reading; the `telemetry` build in every arm; the patch's departures from the draft (the three named under Built, and
(4) and (5) added there 2026-12-11 by BBR-RATE-SAMPLE-FIX, the review's m3); BBR's other parts unchanged; no host, phone or
real link.

### 9.1 · AR2: the departure undone, the start cost stays (2026-12-11, BBR-RATE-SAMPLE-FIX)

**The intervention.** AR2 is AR with `s.sent_time < p.sent_time` for `<=` in `DeliveryRate::end_acks`: a send instant's snapshot
is kept until a newer instant is acked, so every ACK frame acking a packet of it makes a sample, as the draft's per-packet
state does (departure (4) undone; `claude/bbr-rate-sample` feee47343). Three new crate tests (a later frame of a shared instant
samples; a flight emptied by a loss restarts the interval; an app-limited sample is not offered), each failing on its mutant,
the last two closing BBR-RATE-SAMPLE-REVIEW's m1 (`lab/bbr-filter/mutants-rate2.txt`).

**Run** (rule in `claude/work-ledger:docs/queue/BBR-RATE-SAMPLE-FIX.md`, committed 20:24 UTC before any row; 60 visits
20:30-20:37, 0 errors, 2 `VOID` kept for bytes; AB and AR on one binary at 436801597, AR2 on its own at feee47343, sha256 in
`lab/bbr-filter/banners-rate2-1211.json`; LOSS, DEEP18 × J1, X × 5 rounds; `lab/bbr-filter/verdict-rate2-1211.txt`). Firm
differences all held.

* **The mechanism moved (measured).** New samples in a visit's first 250 ms, median: AR2 69 and 65.5 (LOSS, DEEP18) against
  AR's 28 and 25.5. The estimate at 250 ms did not move with them: AR2 0.65× and 0.90× the link, AR 1.00× and 0.83× (medians
  of 10 visits; BBR-RATE-SAMPLE's run had AR at 0.66× on both, so this reading is noisy at 10 visits). By 500 ms all three
  delivery-rate readings sit at 1.00-1.01×.
* **Time (measured).** AR2 against AR on the six start readings (the first picture in LOSS J1, LOSS X, DEEP18 J1, DEEP18 X;
  the exact frame in LOSS X, DEEP18 X): **a tie on all six**, ratios 0.986-1.019. Against AB, AR2 costs on all six
  (first picture ×1.07-1.09, exact frame ×1.07-1.13); AR on five (LOSS J1's first picture a tie here, ×1.05). Fills and
  jumps: ties for both.
* **Wire (measured, not ruled).** Estimate peak AR2 1.01-1.02× the link at the median visit (max 1.05), AR's the same; AB's
  3.6× and 2.0×. Blown visits LOSS AB 4/10, AR 0/10, AR2 0/10; DEEP18 none.

**Verdict by the rule: the start cost stays.** AR2 costs on every start reading AR costs on, so departure (4) does not carry
the first-picture and exact-frame cost; AR2 is not the sample fix to carry either (it costs on all six). Predictions: *H-B1*
(the review's) held on the samples (more under AR2) and failed on the first picture (a cost, not a tie); *H-§9*, the one
expected, held on the cost; its estimate band (0.6-0.8× at 250 ms) held on LOSS and missed on DEEP18 (0.90×). So §9's
candidate gains weight: the release's start is faster because its first over-reading sizes the first bursts, and a correct
reading, made from every ACK frame or not, does not. That candidate is still **theory**, not checked by intervention;
the next check is a start that does not wait on the estimate (§9's next candidate), not built. How it serves the value
statement: it rules out the patch's bookkeeping as the price of a correct reading, so the ~0.1 s a fresh connection pays is
the start's, which is where a fix would go.

**Limits.** LOSS and DEEP18 only, J1 and X only (JIT, J3, K not run); 5 rounds, 4-5 kept visits a reading; no AA arm, so the
floor is 30 ms or 5 % without the A/A term (BBR-RATE-SAMPLE's AA/AB first picture on these four cells was 0.985-1.021,
*derived* from `rows-rate-1211.jsonl`, inside the 5 %); two
binaries (the patch alone differs, off under AB); one DBT volume (`dbts_b1-q8-g8` with `dbts_b1`); the userspace relay on one
4-vCPU container (servers and browser on CPUs 0-2, the relay on 3), headless Chromium, software decode; the `telemetry` build;
`takenFirst250` counts changes of the trace's last sample, so a sample equal to the previous is not seen; no host, phone or
real link.

## Fixtures and limits

`dbts_b1-q8-g8` with `dbts_b1` (one DBT volume, 50 frames, groups of 8) in every row read; the userspace relay's LOSS, DEEP18
and LTE forms on one 4-vCPU cloud container, headless Chromium, software decode; RANKED-LEVERS 5 rounds (15 `bbr` visits an
arm on LOSS, `void` ones counted for their bytes), RANKED-ADOPT 20 visits an arm. No phone, no real link, nothing on the host.
quinn-proto 0.11.19 is the version `Cargo.lock` pins on `claude/release-v0`; s2n-quic-core 0.92.0 and
`draft-ietf-ccwg-bbr-04` were fetched 2026-12-11; Scholz et al. 2018 from the authors' institute. `draft-ietf-ccwg-bbr-06`
and quinn-proto 0.11.19 again (for the correction's quotes) fetched 2026-12-11 by BBR-COST-FIX.
§6 (CARRIER-COUNT) reads standards and papers only: Release 19 of the 3GPP texts, which say what the system may do, not
what any operator deploys; one 3G measurement (2012) and one survey of 12 operators' TCP accounting (2013-14); no carrier's
terms, no 4G or 5G measurement of dropped bytes billed, no phone.

## BBR-CUBIC-RANDOM, 2026-12-11: Cubic that skips the cut on a loss classed random (option 10)

*Queue row BBR-CUBIC-RANDOM (`docs/queue-2026-12-09.md` on `claude/work-ledger`), on `claude/bbr-cubic-random` from
`claude/bbr-cost` `cfe3acf7a`.*

**Option 10 is already built.** It is `--congestion cubic-classify`, the lab crate [`lab/cc-classify`](../../lab/cc-classify/README.md)
over quinn's public `Controller` trait, wrapping `cubic-restart`, in a server built with `--features lab-classify`; a
default build refuses the flag. It skips a congestion event's cut when the last acknowledged packet's round trip was
under min RTT + q\*, q\* = max(4 ms, min RTT ÷ 8) (RFC 9406's threshold without its 16 ms ceiling, which binds only above
a 128 ms minimum); a CE mark and persistent congestion always cut. Measured in October (**measured**,
`transport-conclusions.md` §1 *R2 LOSSCLASS* and *Measured: CLASSIFY*): under `cubic-restart` the classifier met both
bars on shallow FIFOs (C→R 0 %, R→C 1–2 %), every congestive loss behind a 500-packet FIFO was classed congestive (30 of
30), and on 20 Mbit with 1–2 % iid loss it filled in 0.17–0.30 of `cubic-restart`'s time; it failed its default rule at
5 Mbit (a deep queue classes random loss congestive) and on a neighbour's share. None of that ran on ranked streams,
on Gilbert–Elliott bursts behind LOSS's 200-packet FIFO, on DEEP18 or against `bbr` as the release now ships it. This
row builds nothing new: it re-checks the crate's tests by mutation and measures the classifier and the arm on those forms.

### The rule, committed before any row

**The forms** (`lab/ranked-deep-cause/run.mjs` `FORMS`, the userspace relay `lab/scripts/link_impair.py`):
LOSS (20 Mbit/s, 20 ms each way, a 200-packet FIFO, Gilbert–Elliott loss of mean 1 % in bursts of mean 3.5);
DEEP18 (18 Mbit/s, 23 ms each way, an 800 ms FIFO, no loss); JIT20, the October jitter form
(`lab/scripts/controller_browser_cells.sh jitter20`: 20 Mbit/s, 40 ms each way, a 200-packet FIFO, ±20 ms each way in
order, no loss).

**Step 1, the classifier alone.** `lab/loss-class/run.py` (LOSSCLASS's instrument: the relay's drop log is the truth,
the server's `WTPACS_LOSS_TRACE` the signal, its attribution and its epoch-opening unit unchanged) on cells `loss`,
`deep18` and `j20` as above, a `window-harness` saturating fill of 12 s at depth 48 (3 MiB asked ahead, so DEEP18's
~1.9 MB of path and queue overflows), controllers `cubic-restart` (what option 10 wraps) and `cubic-classify` (its own
queue), 6 rounds in a Williams order. The classifier's verdict is recomputed from each event's `rtt_latest_us` and
`min_rtt_us` at RFC 9406's q\*, exactly as the crate decides.

| prediction (theory) | why |
| --- | --- |
| C→R (a congestive loss classed random) ≤ 5 % on every cell, under both controllers | a FIFO drops only when full: LOSS's 200 packets hold ~116 ms, DEEP18's 800 ms, JIT20's 116 ms against ±20 ms of wobble, all far above q\* (5–6 ms at these minimums) |
| on `loss`, R→C (random classed congestive) ≤ 20 % under `cubic-restart` | Cubic's window collapses under 1 % loss (LOSSCLASS: 2.9 Mbit/s on its Gilbert–Elliott cells), so random losses meet an empty queue |
| on `loss`, R→C > 30 % under `cubic-classify` | skipping the cut lets Cubic hold a queue; a random loss that meets more than q\* of it is classed congestive and cut, CLASSIFY's 5 Mbit/s mechanism |

**Bar**: C→R ≤ 5 % on every (cell, controller) with ≥ 10 congestive epoch-opening events. A judged miss says option 10
lets an overflow through as random on that form; the arms run either way, since they decide time and bytes, and the
verdict names the miss first. R→C is the gain given back, not a safety term: it is reported against the prediction.

**Step 2, the build's checks.** The crate's tests (`cargo test -p cc-classify`) and the server's under its feature
(`cargo test -p series-server --features lab-classify -- classify`) pass, and each test fails under a mutation of the
clause it states (the README's list), re-run here.

**Step 3, the arms, on ranked streams in the browser.** `lab/ranked-deep-cause/run.mjs` (headless Chromium, the
product's client, `dbts_b1-q8-g8` with its exact series `dbts_b1`), one server binary from this branch with `log.patch`
and `--features lab-classify,telemetry`, three arms on it differing in `--congestion` alone: **B** `bbr` (the release's
default), **R** `cubic-restart`, **C** `cubic-classify`; each arm's lossy server writes `WTPACS_LOSS_TRACE`. Forms LOSS,
DEEP18, JIT20; cells J1, J3, K, X (BBR-FILTER-FIX's); 5 rounds, arms in a Williams order inside each (form, cell).
Read per visit: fill, jump (J1, J3, K) or exact (X) time; bytes sent (`udp_tx_bytes`), lost (`lost_bytes`), the relay's
overflow; for C, the events skipped (window after = before). A visit with an error or no session end is left out and
counted; `VOID` visits (the relay's p99 lateness over 1 ms) are kept and counted, both readings given where they differ.

*Firm differences, checked first; a run that does not show them is void:* (a) each server's banner names its controller;
(b) on LOSS, C skips at least one event in most visits and R none (R has no skip by construction: its trace's windows
fall at every opening event); (c) on DEEP18 and JIT20, which have no random loss, C skips ≤ 5 % of its opening events;
(d) B on DEEP18 loses under 0.1 MB a visit (AB, RANKED-LEVERS: 0.000 MB).

| prediction (theory) | from |
| --- | --- |
| LOSS: C's fill ≤ 0.5 × R's (median ratio, its 95 % interval under 1); C loses no visit over 1 MB; C's fill within 0.9–1.5 × B's calm visits | CLASSIFY: 0.30 of `cubic-restart` at 20 Mbit/s and 1 %, 1.16–1.29 × `bbr`; the classifier holds the queue near q\*, so no overflow beyond Cubic's |
| DEEP18 and JIT20: C ties R (fill and jump ratio within 0.9–1.1, interval including 1) | no random loss, so C's code path is R's |
| DEEP18: B faster than R and C | AB: 0.62 of P's fill (RANKED-LEVERS) |

**Verdict rule.** Option 10 is **worth a host or phone run** if on LOSS C's fill is ≤ 0.75 × R's with its interval under
1 and no C visit loses over 1 MB, and on DEEP18 and JIT20 C's fill and jump are ≤ 1.10 × R's. Otherwise it is **not**,
and the verdict says which term failed. Against B the time and bytes are reported, not ruled: the trade (a slower fill
against bytes not lost) is the owner's. **Nothing is adopted** by this row.

### The result, 2026-12-11

*Run after the rule's commit (`4b6ff239f`); rows, readings and commands in [`lab/bbr-cubic-random`](../../lab/bbr-cubic-random/README.md).
All **measured** unless labelled.*

**Firm checks, all held.** Each server's banner named its controller (`banners-1211.txt`). On LOSS, C skipped the cut in
20 of 20 visits (218 of 329 opening events, 66 %), R in none (0 of 308). On DEEP18 and JIT20, which have no random loss,
C skipped 0 of 50 and 0 of 60. B on DEEP18 lost 0.000 MB a visit, as AB did. No visit errored, none was `VOID`.

**Step 1, the classifier** (36 visits, `classifier-1211.txt`), C→R (congestive loss classed random) and R→C at RFC 9406's q\*:

| cell | `cubic-restart`: Mbit/s, congestive / random events, C→R, R→C | `cubic-classify`: the same |
| --- | --- | --- |
| `loss` | 7.2; 8 / 120; 0 %; 11 % | 17.6; 2 / 284; 0 %; 16 % |
| `deep18` | 17.3; 18 / 0; 0 % | 17.3; 18 / 0; 0 % |
| `j20` | 18.8; 21 / 0; 0 % | 18.8; 22 / 0; 0 % |

The bar (C→R ≤ 5 % on ≥ 10 congestive events) held on the four judged cells; `loss` had too few congestive events to be
judged under either controller (2 and 8). Mutating the truth (`--mutate truth`) fails both `loss` cells. Predictions 1
and 2 held; **prediction 3 failed**: under `cubic-classify` only 16 % of LOSS's random losses were classed congestive, not
over 30 %. *Theory, after the fact*: a cut on a random loss that met a queue brings the window back toward BDP + q\*, so
the queue stays near q\* rather than standing, and most random losses meet none.

**Step 2.** The crate's seven tests and the server's flag tests pass; all six mutations of the README's list fail the
crate's tests (`mutants-1211.txt`).

**Step 3, the arms on ranked streams** (180 visits, 5 per arm, form and cell; `arms-1211.txt`), fill and the cell's
second time (jump, or the exact frame for X), median ratio [95 % bootstrap interval]:

| form | cell | C ÷ R, fill · second | C ÷ B, fill · second | lost MB a visit, median (max): B · R · C |
| --- | --- | --- | --- | --- |
| LOSS | J1 | 0.44 [0.39–0.46] · 0.45 | 1.07 [1.06–1.09] · 0.99 | 0.06 (0.07) · 0.04 (0.07) · 0.24 (0.25) |
| LOSS | J3 | 0.37 [0.36–0.43] · 0.38 | 0.85 [0.74–1.18] · 0.81 | **7.65 (14.62)**, 3 of 5 over 1 MB · 0.08 · 0.29 (0.31) |
| LOSS | K | 0.31 [0.30–0.49] · 0.33 | 1.08 [0.82–1.70] · 0.95 | 0.16 (**4.04**) · 0.14 (0.33) · 0.31 (0.33) |
| LOSS | X | 0.34 [0.25–0.35] · 0.60 | 1.07 [1.02–1.08] · 1.03 | 0.07 (**5.32**) · 0.07 (0.63) · 0.25 (0.29) |
| DEEP18 | J1, J3, K, X | 1.00 (0.98–1.00) | fill 1.03–1.76, second 1.09–2.92 | 0.00 · 1.83–3.05 · 1.83–3.06 |
| JIT20 | J1, J3, K, X | 1.00 (0.99–1.00) | fill 0.63–0.98, second 0.36–1.09 | **4.15–12.40** · 0.94–1.03 · 0.94–1.01 |

**Verdict, by the rule: option 10 is worth a host or phone run.** On LOSS C fills in 0.31–0.44 of R's time, every interval
under 1, and no C visit lost over 1 MB (at most 0.33); on DEEP18 and JIT20 C equals R to within 2 %. Nothing is adopted.

**Against the release (B), reported, not ruled:**

* **LOSS**: C is 7–8 % slower to fill than B in the cells where B stayed calm (J1, X; K's interval is wide) and faster in
  J3, where B blew up in 3 of 5 visits (7.65 MB lost, median). C loses 0.24–0.33 MB every visit (about 125 overflowed
  packets: Cubic probing the 200-packet FIFO), four times B's calm visits and never B's 4–15 MB.
* **DEEP18**: B is faster (C's fill 1.03–1.76 × B's) and loses nothing; C and R overflow the 800 ms queue, 1.8–3.1 MB a
  visit, as RANKED-LEVERS measured for `cubic-restart`.
* **JIT20, new**: **B blew up in every visit**, 4.2–12.4 MB lost (2 870–9 666 packets overflowed), and was slower than R and
  C in J1, J3 and K (C's fill 0.63–0.73 × B's). `bbr`'s jitter cost was measured in October only for the retired bound; the
  release's `bbr` on this form is measured here for the first time. *Theory*: ±20 ms in order sets a trough minimum RTT
  and high samples, §2's mechanism; BBR-FILTER-FIX's estimate log is where it is checked.

**What it means.** On a lossy shallow queue, option 10 keeps most of BBR's time (within 8 %) at a fixed, small loss
instead of BBR's occasional 4–15 MB; behind a deep queue it is Cubic and pays Cubic's overflow; under jitter it is Cubic and
beats the release. Which wins on a phone depends on which of those a real path looks like, so the next step is a run on the
host's profiles (`loss1-40`, `burst1-40`, `policer-10`, `deep-18`, `clean-40`) or the phone, with the same three arms.

*Fixtures and limits.* `dbts_b1-q8-g8` with `dbts_b1` (one DBT volume, 50 frames, groups of 8); the userspace relay on one
4-vCPU cloud container, headless Chromium, software decode; 5 visits per arm, form and cell, so an interval rests on five
samples each side; step 1's client is `window-harness` (12 s saturating fills of random 64 KB frames at depth 48), not the
browser, and its `loss` cell had too few congestive events to judge; C's q\* lacks RFC 9406's 16 ms ceiling, which no form
here reaches (minimum RTT ≤ 80 ms). No phone, no real link, nothing on the host; the bound is the relay's emulated link,
not the container (no `VOID`).

## BBR-HOST-THREE, 2026-12-12: the release's `bbr`, option 10 and `cubic-restart` on the host's profiles

*Queue row BBR-HOST-THREE (`docs/queue-2026-12-09.md` on `claude/work-ledger`), on `claude/bbr-host-three` (this page) and
`claude/bbr-host-three-tools` (the deploy and the job's tools, from `claude/release-v0` `28de81a82`). BBR-CUBIC-RANDOM's
next step and §5's plan, on the lab host's real path through its egress profiles. Labels as above.*

### The rule, committed before any row

**The deploy.** One commit **T** on `claude/bbr-host-three-tools`: the release `28de81a82` (ranked streams, `bbr` the
default) with §9's carried quinn-proto patch behind its lab flag (`--bbr-delivery-rate`, off by default; the patch at
`claude/bbr-rate-sample` `72beb0d84`, reviewed by BBR-RATE-SAMPLE-FIX-REVIEW), its `-dev` image built by the image
workflow, deployed `host stats`. If T's image does not build, the release `28de81a82` is deployed as it is and arm AR is
left out, said so; nothing else changes.

**The arms** (`lab/host/arms.sh` at T, every server recreated a slot; each differs from B by its flags alone):
**B** the release (`bbr`, no flag); **R** `--congestion cubic-restart`; **C** `--congestion cubic-classify` (option 10,
`lab-classify`, in every `-dev` image); **AR** `--bbr-delivery-rate` (§9's patch, `bbr`). Four arms take a Williams square
of four (each arm at every position, after every other, once a block); three, BBR-CUBIC-RANDOM's six rows.

**The profiles**, one job each, in this order: `clean-40` (the control), `loss1-40`, `burst1-40`, `deep-18`, `policer-10`
(`lab/host/egress-profile` as installed from `claude/h2-arm-build` `aa24a713a`, `docs/design/lab-host.md` §10), on the host's
egress for the job's length (`arms.sh profile=`), every one under the host's ~53 Mbit/s so the profile is the bound.
`slot_s=90 blocks=4` (four arms; `blocks=6` with three), `slot_s=150` on `policer-10`, where a visit is slow (H2-ARM-EXT).

**The client.** One net-check run a job, started with it, one GitHub-hosted runner (its region and RTT printed by
`where.sh`), `lab/net-client/rounds.mjs` with `dbts_b1-q8-g8` and the product's client (`ts`), the cells taken in turn:
**J1** and **J3** (`jump.mjs`: the last frame, frame 20, 300 ms after frame 0 shows; the jump's time), **F** (the fill
alone; `fillMs`), **FT** (F with **the fairness flow** started 5 s before the visit and stopped at its end), **T** (the
fairness flow alone, 20 s). The fairness flow is `lab/net-client/tcp-flow.mjs` (on `claude/net-check` `3d991e1c8`): one TCP connection to the host's nginx
(HTTP/2, TCP 443, the host's kernel TCP in the web container, its controller printed by the job), the web set's largest file
fetched again and again, eight requests in flight, the bytes received stamped every 250 ms. The relay's K and X have no
host form (`jump.mjs` has J1, J3, F, O): not run, said so.

**Readings.** Per check: J1, J3 the jump's time; F and FT `fillMs`; FT and T the flow's goodput (bytes over 5 s after
its start to its end, Mbit/s). Per session, from the server's path rows (`stats`; each slot's rows kept as each session's
closing row and its row of largest window, to fit the runner's 1 MiB): bytes sent with retransmissions (`udp_tx_bytes`),
bytes and packets lost, congestion events, the largest window. Each check and session is placed in its arm by the switch
log with a 1 000 ms margin (`lab/net-client/assign.py`), or dropped and counted.

**The statistic.** Per profile and cell, each arm against B: the ratio of medians with a 95 % bootstrap interval (5 000
draws). **Decided** when the interval excludes 1 and the ratio is beyond ±10 %; else **not decided**. No A/A arm fits
beside four arms, so the 10 % is a guard set here, not a measured floor; a cell where one arm's block medians spread more
than ×1.5 is called noisy and gives no verdict. A **blown visit** is one losing over 1 MB (§5, BBR-COST-FIX M1).
**The fairness reading**: the flow's median goodput in FT beside each arm ÷ its median goodput in T of the same job.

**Firm checks, first; a job that fails one is void:** (1) the profile applied and cleared (`profile.csv`), netem's drop
count over zero on `loss1-40` and `burst1-40`; (2) every slot served with its arm's flags (the switch log); (3) the flow alone
reaches at least half the profile's rate on `clean-40` (the flow works); (4) on `deep-18` R and C lose bytes (their
overflow, BBR-CUBIC-RANDOM's DEEP18: 1.8–3.1 MB) while B's calm visits lose under 0.1 MB.

| prediction (theory) | from |
| --- | --- |
| `clean-40`: the arms' F within ±10 %; R and C lose the 667-packet queue's overflow, B less | the queue is ~1.5 BDP at 114–161 ms (§4, derived) |
| `loss1-40`, `burst1-40`: R's F ≥ 2 × C's; C within 0.9–1.5 × B's calm visits; B blows some visits; C never | BBR-CUBIC-RANDOM's LOSS (0.31–0.44 of R; 7–8 % behind calm B) |
| `deep-18`: B fastest, loses nothing calm; R and C each lose 1.8–3.1 MB a visit; C = R within 10 % | §4; BBR-CUBIC-RANDOM's DEEP18 |
| `policer-10`: B overflows every visit, about half its bytes lost (wire ≈ × 2); **C loses as much as B or more**, since a policer drops with no queue built, so C classes its drops random and does not cut; R loses least | §4 (Scholz's constant loss); option 10's classifier (q\* against a queue the policer never lets form) |
| AR: B's time within 10 % but on the start (§9: AR's start cost), its blown visits fewer than B's | §9 |
| fairness: beside B on `policer-10` the flow keeps under 10 % of its alone goodput; beside R near half; beside C as beside B there | §5; the C prediction above |

What it can never claim: a phone, a radio, a carrier's queue; anything above the host's ~53 Mbit/s; another region's path
(one runner run a profile, so a comparison never spans runs); the fairness of more than one competing flow.

### The result, 2026-12-12

*Rows, host files and readings: `docs/queue/BBR-HOST-THREE/` on `claude/work-ledger` (`<profile>-rows.txt`, `-host/`,
`-placed.jsonl`, `-read.txt`; `summary.py` and `summary.txt` for every session over 1 MB). Read by
[`lab/bbr-host-three/read.py`](../../lab/bbr-host-three/read.py). Deploy T `67299db08` (AR's image built, so four arms ran),
jobs at `claude/bbr-host-three-tools` `bca00715`, one net-check run a job.* One reading choice was made after the first job
was read and before any verdict: a visit's wire is the sessions that **started** within its check, since a session closes
on the server's idle timeout after the page is gone (by close time, `clean-40`'s fills fell into the next check).

**Firm checks.** (1) every profile applied and cleared, netem dropping in each job (`loss1-40` 59 639 packets,
`burst1-40` 85 703, queue overflow included); (2) all 16 slots a job served in the Williams order with their flags, the deploy
restored; (3) the flow alone 38.1 Mbit/s on `clean-40`. **(4) failed: `deep-18` is void.** B lost bytes in every
non-blown visit there too (0.27–0.64 MB), and 8 of its 13 visit sessions lost over 1 MB, its window reaching 7.4 MB
(median; 15.1 MB max) against the profile's ~1.8 MB queue plus ~0.3–0.4 MB of path (**derived**, at 114–161 ms + 23 ms). The
check carried BBR-CUBIC-RANDOM's DEEP18 (B lost nothing) over to the host, where B overflows; its numbers below are
record, not verdicts.

**Time, by the rule** (each arm ÷ B, the ratio of medians [95 % interval]; n per arm and cell 1–8):

| profile | runner | J1 | J3 | F | FT |
| --- | --- | --- | --- | --- | --- |
| `clean-40` | AWS us-east-1 | noisy | noisy | R 1.01, C 1.03, AR 0.99: not decided | noisy |
| `loss1-40` | Azure eastus | noisy; R none placed | **AR better 0.67 [0.54–0.84]**; C noisy | **AR better 0.70 [0.58–0.82]**; C 0.93 noisy; R 7.72 noisy (n 3) | **C worse 1.32 [1.07–1.56]**; AR 1.08 not decided |
| `burst1-40` | AWS us-west-2 | **C worse 1.36 [1.01–1.54]** | noisy | C 1.16, AR 1.09: not decided; R n 1 | noisy |
| `deep-18` (void) | Azure eastus | — | — | R 1.02, C 1.03, AR 1.01 (record) | — |
| `policer-10` | Azure eastus2 | no verdict: 4 of 19 checks placed | | | |

Under random loss R's visits outlast a slot (F 37.5 s median on `loss1-40` against B's 4.9 s; J3 10.5–11.8 s), so few of its
checks fall inside one (4 and 8 placed of about 30). On `policer-10` a visit took 70–200 s and 8 of 19 hit the 180 s check
limit: the 150 s slot holds about one visit, so no cell has two in one arm.

**Wire, every session over 1 MB** (**measured**; lost ÷ sent, median; blown = lost over 1 MB):

| profile | B | R | C | AR |
| --- | --- | --- | --- | --- |
| `clean-40` | 0.20, blown 16/22, 2.73 MB | 0.14, 13/19, 1.78 MB | 0.16, 11/16, 1.87 MB | **0.03**, 7/18, 0.39 MB |
| `loss1-40` | 0.19, **17/20**, 2.29 MB | 0.011, 0/6, 0.07 MB | **0.009, 0/21**, 0.08 MB | 0.011, 6/22, 0.12 MB |
| `burst1-40` | 0.16, **12/18**, 1.62 MB | 0.013, 0/5, 0.07 MB | **0.016, 0/16**, 0.17 MB | 0.15, **15/18**, 1.77 MB |
| `deep-18` (void) | 0.15, 8/13 | 0.15, 10/14 | 0.18, 11/13 | 0.13, 9/14 |
| `policer-10` | **0.75**, 8/10, 10.9 MB | 0.42, 1/2 | **0.76**, 7/7 | 0.71, 5/6 |

*Corrected 2026-12-12, BBR-HOST-THREE-FIX, review B2*: the table above counts only the sessions over 1 MB **with a closing
row**, not every one. `arms.sh` recreates the server each slot, so a session still open at the slot's end is killed without a
closing row and keeps only its row of largest window, often mid-fill; `summary.py` left those out, 147 of 427. Counting
them, blown as a range (already over 1 MB lost at the kept row, to all of them) (**measured**,
`docs/queue/BBR-HOST-THREE-REVIEW/unclosed.txt` on `claude/work-ledger` `2fd5d6294`):

| profile | B | R | C | AR |
| --- | --- | --- | --- | --- |
| `clean-40` | 9 without; blown 24–25 of 31 | 9; 19–22 of 28 | 11; 20–22 of 27 | 13; 10–20 of 31 |
| `loss1-40` | 9; 24–26 of 29 | 1; 0–1 of 7 | 7; 0–7 of 28 | 8; 6–14 of 30 |
| `burst1-40` | 10; 18–22 of 28 | 4; 0–4 of 9 | 7; 0–7 of 23 | 13; 18–28 of 31 |
| `deep-18` (void) | 6; 13–14 of 19 | 7; 14–17 of 21 | 7; 15–18 of 20 | 12; 10–21 of 26 |
| `policer-10` | 4; 11–12 of 14 | 2; 2–3 of 4 | 4; 8–11 of 11 | 4; 8–9 of 10 |

C's open sessions on `loss1-40` and `burst1-40` had lost 0.00–0.05 MB at their kept row.

**The fairness flow** (its goodput beside each arm's FT visits ÷ alone, medians): `clean-40` alone 38.1 Mbit/s; beside B
0.81, R 0.90, C 0.89, AR 0.87 (n 5–7). On `loss1-40` and `burst1-40` the flow alone made 1.6 and 3.3 Mbit/s, bound by
the random loss (Cubic at 1 % and ~150 ms), not by a share, so its 0.95–1.57 there says nothing of fairness. `deep-18`
(void): B 0.67, AR 0.58, R 0.86, C 0.85 (n 2–5). `policer-10`: alone 3.5 Mbit/s, beside C 0.83 (n 1); the other arms none.
*Corrected 2026-12-12, BBR-HOST-THREE-FIX, review m1*: the reading's window is the visit's start to its end, so it holds the
browser's start and the first picture before the fill: 2.6–3.7 s of it on `clean-40` (median window minus median fill: B 2.6,
R 3.3, AR 3.7, C 3.1 s; windows 10.1–16.9 s). Each ratio is pulled toward 1, B's most. A rough contention-only figure
(**derived** by the review from the medians, the flow taken as alone outside the fill): B ≈ 0.75, R ≈ 0.88, AR ≈ 0.82,
C ≈ 0.86. The order stands.

**The predictions.** `clean-40`: F within ±10 % **held**; "R and C lose the overflow, B less" **failed** (B lost most, AR
least). `loss1-40`, `burst1-40`: R's F ≥ 2 × C's **held** on `loss1-40` (×8.3, n 3), unread on `burst1-40` (n 1); C within
0.9–1.5 × B **held** (F 0.93, 1.16); B blows some visits and C never **held** (B 29 of 38, C 0 of 37). `policer-10`: B
overflows every visit **held** and lost more than half (0.75, against "about half"); C loses as much as B **held** (0.76);
R loses least **held** (0.42, n 2). AR: blown fewer than B **held** on `clean-40` and `loss1-40`, **failed** on `burst1-40`
(15 of 18); its time was better than B's on `loss1-40` (J3, F), not predicted. Fairness on `policer-10`: **not read**.
*Corrected 2026-12-12, BBR-HOST-THREE-FIX, reviews m2, B2, n1*: "C within 0.9–1.5 × B's calm visits" was read against all
of B's visits, not its calm ones (few are calm there: 3 of 20 closed sessions on `loss1-40`, 6 of 18 on `burst1-40`), and
the 0.93 is a noisy cell. The counts "B 29 of 38, C 0 of 37" and "15 of 18" are sessions over 1 MB with a closing row, not
visits. Counting the sessions without one (the correction under the wire table), "B blows some, C never" stands (`loss1-40`
B 24–26 of 29 against C 0–7 of 28; `burst1-40` B 18–22 of 28 against C 0–7 of 23, C's open sessions at 0.00–0.05 MB), and
AR's blown fewer than B stands on `clean-40` (AR 10–20 of 31, B 24–25 of 31); on `burst1-40` it is **not read** (AR 18–28
of 31, B 18–22 of 28), not failed.

**Verdict, by the rule.** Option 10 (C) keeps the release's time within the guard on both random-loss profiles' fills and
never lost a megabyte in 37 visits there, where the release lost over 1 MB in 29 of 38 (2.3 and 1.6 MB a visit, median);
it costs on two cells (`loss1-40` FT ×1.32, `burst1-40` J1 ×1.36). `cubic-restart` is many times slower under random loss.
Under the policer C is no better than the release: both lose about three quarters of what they send. On the clean profile
every arm but AR overflows the 667-packet queue. §9's patch (AR) was faster than the release on `loss1-40` and lost least
on `clean-40`, but blew 15 of 18 visits on `burst1-40`. **Nothing adopted.** The deep-queue question is unanswered
(`deep-18` void).
*Corrected 2026-12-12, BBR-HOST-THREE-FIX, reviews B1, B2*: "within the guard" is not what the rule found. By the rule,
option 10's time against the release's (C ÷ B) under random loss is **worse** in two cells, `loss1-40` FT 1.32 [1.07–1.56]
and `burst1-40` J1 1.36 [1.01–1.54], and gives **no verdict** in the other six: five noisy (`loss1-40` J1 0.87, J3 0.56,
F 0.93; `burst1-40` J3 0.82, FT 1.26) and `burst1-40` F 1.16 [0.94–1.22] not decided. No cell is a tie, and 1.16 is outside
the ±10 % guard. "37 visits" and "29 of 38" are sessions over 1 MB with a closing row (C 0 of 37, B 29 of 38); with the
sessions killed open, B blew 42–48 of 57 and C 0–14 of 51, C's open ones at 0.00–0.05 MB lost when last read. AR's "blew
15 of 18 visits on `burst1-40`" holds for those 18 closed sessions only; with all 31, 18–28, against B's 18–22 of 28.

*Fixtures and limits.* `dbts_b1-q8-g8` (one DBT volume, 7.52 MB fill); the lab host, ~53 Mbit/s each way, 2 CPUs, each
profile under its cap and the bound (netem and tbf on the host's egress, not a carrier); one GitHub-hosted runner a profile,
four regions on two clouds, 4 vCPU, headless Chromium, software decode, so **no comparison spans profiles**; 90 s slots
(150 s under the policer), 4 blocks, n 1–8 per arm and cell, no A/A arm (the 10 % guard is set, not measured); cells J1,
J3, F, FT, T only (the relay's K and X have no host form); the fairness flow is one HTTP/2 connection from the web
container's Cubic (`tcp_slow_start_after_idle` 1, printed), one competing flow. No phone, no radio.

**For the owner, in plain words.** We put the three ways of pacing our transport on the lab host behind five simulated
links, plus a fourth, BBR with the improved bandwidth sample from yesterday. On the two links that drop packets at random,
the modified Cubic was about as fast as the release's BBR to load the volume, slower by a third in two of the eight
timings, and never wasted more than a fifth of a megabyte, while BBR threw away over a megabyte in three of every four
visits. Plain Cubic was several times slower there. On a link with a traffic policer every method except plain Cubic lost
about three quarters of what it sent, so the modified Cubic does not fix that case: the policer drops without building a
queue, so the modified Cubic takes those drops for noise and keeps pushing. The deep-queue test did not count because
BBR overflowed it on the real path, which the rule had assumed it would not. Nothing changes in the product; the choice
between the release and the modified Cubic is yours once a phone or more rounds show which links matter.
*Corrected 2026-12-12, BBR-HOST-THREE-FIX, review B1*: "about as fast" went further than the numbers. By the rule we fixed
beforehand, the modified Cubic was slower than the release in two of the eight timings on the random-loss links, and the
other six were too noisy or too close to call either way; none showed the two equal. The waste counts were also of the
transfers that closed normally; counting the ones cut off between slots, BBR still wasted over a megabyte in most of them and
the modified Cubic in none of those that closed (the cut-off ones had lost almost nothing when last read), but whether yesterday's BBR patch wastes more than the release on bursty loss can
no longer be told.
