# What BBR costs the link, and the ways to keep its gain without it

*2026-12-11, queue row BBR-COST. Theory first, nothing run: quinn's source, the published sources quoted below, and the
relay rows of RANKED-LEVERS and RANKED-ADOPT re-read (`docs/queue/BBR-COST/` on `claude/work-ledger` `e650d9a6a` holds the scripts and
their output). Labels: **source** (quoted), **measured** (a run's rows), **derived** (computed from those), **theory**
(a model, untested here).* The older reading this page builds on is
[`transport-conclusions.md`](transport-conclusions.md) §1 (*quinn's BBR against BBRv3*, *The bound, measured*, *The way out,
surveyed*); it is cited, not repeated.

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
* **It costs time too.** AB's fill in calm against blown visits: J1 3.30–3.40 against 4.04–5.16 s, J3 4.52–4.67 against
  5.93–6.86 s; K 3.61–3.66 against 3.60–3.74 s (a tie).

The path has room for about 0.39 MB in flight: a 100 kB BDP (20 Mbit/s × 40 ms) and 200 packets of ~1 450 B. A calm window
sits just under that; a blown one is 2–9× it.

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
3. **The window is 2 × that estimate × the minimum round trip, and loss does not shrink it.** `cwnd_gain` is
   `K_DERIVED_HIGH_CWNDGAIN` = 2.0 after Startup; on loss the recovery window is floored at
   `self.recovery_window.max(in_flight + bytes_acked)` (lines joined), so it holds what is in flight; `on_congestion_event` only adds the
   lost bytes to a count. And BBR's pacing rate is computed but never read: quinn's pacer refills
   `window as f64 * 1.25 * elapsed_rtts` for every controller.

**Theory, the mechanism.** One sample above the link sets the estimate for the rest of the connection; the window becomes
2 × that × the minimum round trip; the window pacer sends it at 1.25 × window ÷ srtt; whatever the queue cannot hold is
dropped, and the drops change nothing in the model. A calm visit is one where no such sample came. A blown window of 1 MB
on LOSS's 40 ms implies an estimate up to ~100 Mbit/s, 5× the link (**derived**, the aggregation term ignored, so at most).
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
| 2 | **a rate cap over quinn's BBR**: window ≤ 2 × the best delivery rate of the last 10 non-app-limited rounds × min RTT, plus a few packets; `loss_bound.rs` already measures those rounds (`rates`, `bdp()`) | calm visits' time, the blown visits' extra gone (**theory**); a round's delivery rate cannot exceed the link | calm visits' ×1.0 (**theory**) | ~40–60 lines over `loss_bound.rs`'s round code, no quinn patch (**theory**) | check 1 then the plan's cells; risk: the first rounds before any closes are uncapped, and a link that speeds up waits a round to be followed |
| 3 | **quinn's filter fixed**: every sample offered, so it expires in 10 rounds; a delivery rate over a packet's flight | as 2, and Startup's sample too (**theory**) | as 2 | a carried quinn-proto patch; the filter alone ~5 lines, a flight's delivery rate needs per-packet delivered-at-send, ~100+ (**theory**); worth proposing upstream | the same cells; a fourth carried patch |
| 4 | **the pacer reads BBR's rate** | removes the back-to-back bursts that make high send-rate samples; v1's 1.25/0.75 cycle starts to act (**theory**) | reduces, does not bound: the ack-rate half stays | a quinn patch in `connection/pacing.rs` and the controller trait, size not derived | after 2 or 3, only if bursts still overflow |
| 5 | **a lower probing gain** | nothing: quinn's pacer ignores the gain, so `K_PACING_GAIN` changes no send (**source**, §2) | nothing | — | ruled out by the source unless 4 is built |
| 6 | **a loss ceiling**, as `bbr-bound` (v3's 2 % bound by round) | random 1 % loss in bursts trips it often: at 4 % iid +375 ms an ask, up to ×8.3 the fill (**measured**, *The bound, measured*) | on overflow it works: 927 lost against `bbr`'s 17 401 on the deep-buffer fill (**measured**) | built, opt-in | measured: costs the gain BBR was adopted for |
| 7 | **a BBRv3-like response** | v3's goals are "Achieved with average packet loss rates of up to 1%." (§3.1) and it cuts at 2 % a probe round (**source** below); the gain on random loss above that is given up by design | bounded: overflow stops at the 2 % round | ~2 000 lines and per-packet state quinn does not hand over; s2n-quic's is Apache-2.0 Rust to port from | not proposed: it trades the gain for the wire, as 6 measured |
| 8 | **a controller chosen by measured loss** (`transport-conclusions.md` §1, *The ways out*, options 1–2) | Cubic's time where loss is classed congestive, BBR's elsewhere (**theory**) | after a switch to BBR, today's blow-up stays unless 2 or 3 is under it | ~150–350 lines | after 2: it does not touch the blow-up |
| 9 | **another QUIC stack's BBR** | unknown | s2n-quic: v2/v3 bounds (**source**); quiche's and msquic's not read | replacing quinn under wtransport: a new server transport | not proposed for V0 |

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

## 4 · On the host's profiles (theory, the predictions the plan tests)

The host's egress profiles (`lab/host/egress-profile`, `claude/h2-arm-build`), the path's round trip 114–161 ms and its
~53 Mbit/s ceiling (HOST-CEILING):

| profile | its queue against BDP (**derived**) | `bbr` today, predicted | the rate cap (2), predicted |
| --- | --- | --- | --- |
| `loss1-40`: 40 Mbit, 667 packets, 1 % iid | ~1.0 MB against ~0.6 MB: ~1.5 BDP | calm: ×1.01 wire; blown visits overflow as on LOSS | ×1.01, time as calm |
| `burst1-40`: 40 Mbit, 667 packets, GE 0.26 % / 25.8 % | as above | as above | as above |
| `policer-10`: 10 Mbit, 32 kB burst, 3 kB limit | ~0 against ~0.16 MB | **every visit overflows**: the window's second BDP has nowhere to wait, ~half the bytes sent lost, wire ~×2 | still ~×2: a cap at 2 × BDP keeps the second BDP; only a gain near 1 or a loss response removes it |
| `deep-18`: 18 Mbit, 23 ms, 1 235 packets | ~1.8 MB against ~0.3 MB | 0 lost unless a blown window passes ~2.1 MB | 0 lost |

**The policer is where option 2 is predicted not to be enough** (theory): any window above one BDP is lost there, Scholz's
"constant packet loss". If the plan confirms it, the smallest next lever is option 2 with a window gain under 2 after a
round losing to overflow, which is a design of its own.

## 5 · The measurement plan (a rule to commit before any row; not run here)

* **Check 1, by intervention, before any cell**: a recording wrapper logs `metrics().pacing_rate` per acknowledgement under
  `bbr` on the relay's LOSS form; prediction: every visit that ends with a window over 0.8 MB shows an estimate over 2× the
  link before its first overflow, and no calm visit does. Then the rate cap on and off, interleaved: the blown visits vanish
  with it on and return with it off. A result that does not show the estimate's jump counts for nothing.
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
`draft-ietf-ccwg-bbr-04` were fetched 2026-12-11; Scholz et al. 2018 from the authors' institute.
