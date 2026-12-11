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

## Fixtures and limits

`dbts_b1-q8-g8` with `dbts_b1` (one DBT volume, 50 frames, groups of 8) in every row read; the userspace relay's LOSS, DEEP18
and LTE forms on one 4-vCPU cloud container, headless Chromium, software decode; RANKED-LEVERS 5 rounds (15 `bbr` visits an
arm on LOSS, `void` ones counted for their bytes), RANKED-ADOPT 20 visits an arm. No phone, no real link, nothing on the host.
quinn-proto 0.11.19 is the version `Cargo.lock` pins on `claude/release-v0`; s2n-quic-core 0.92.0 and
`draft-ietf-ccwg-bbr-04` were fetched 2026-12-11; Scholz et al. 2018 from the authors' institute. `draft-ietf-ccwg-bbr-06`
and quinn-proto 0.11.19 again (for the correction's quotes) fetched 2026-12-11 by BBR-COST-FIX.
