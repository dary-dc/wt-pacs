# A packet only late, taken for lost: how often on wireless, what it costs, what the server can set

*Opened 2026-12-26 by the session that runs it. Sources read first (§3, §4); the relay protocol (§6) is pre-registered here
before the first counted run, and the commit that carries it is cited in §7.* Labels: **source** (quoted verbatim),
**theory**, **derived**, **measured**. Nothing in the product is changed: the two thresholds are `lab-levers` flags
(`--packet-threshold`, `--time-threshold`, [`../../../server/README.md`](../../../server/README.md) §Lab only).

## 1 · The decision

quinn 0.11 has no undo for a slow-down caused by a packet that was only late (the server's QUIC stack review, B1), and
the lab relay measured one such slow-down at 4.2× the fill (§2). Three answers, and what each leads to:

* **Leave it**: reordering above the radio is rare for our readers, or it does not reach the release's controller.
  Nothing to do; the question stays with whichever controller is chosen next.
* **Raise a threshold**: a fixed `packet_threshold` or `time_threshold` removes the cost at a known price in true loss
  found later. A fix row sets it, with its value.
* **Carry the undo**: only the undo recovers it; a fix row carries it (a patch on quinn, or the stack move).

## 2 · Known, not re-run

From [`../transport-conclusions.md`](../transport-conclusions.md) §3 *Reordering, not jitter* (**measured**, 2026-09-19,
this relay, 80 ms, 20 Mbit/s, a 1 500-packet queue, a 40 × 64 KB fill, five rounds, when Cubic was the default):

* Cubic **8.22×** its own clean fill at ±2 ms of jitter that reorders, **1.01×** when the same jitter is delivered in
  order; 23.68× and 1.03× at ±10 ms. BBR 1.02× / 0.99× and 2.65× / 1.17×.
* `packet_threshold` 3 / 6 / 12 / 48 at ±2 ms: 11 880 / 6 124 / 6 135 / 6 124 ms; the spurious losses (21 a session)
  go, and **4.2×** stays, "because *one* congestion event is worth that much". At ±10 ms raising it did not help, and
  "what declares them is unattributed; quinn's other detector is the 9/8 × RTT time threshold".

The release's default is BBR (`--congestion bbr`, [`../../defaults.md`](../../defaults.md)), not Cubic.

## 3 · Sources: does a radio deliver out of order above itself?

**LTE.** The RLC layer reorders before it hands up. 3GPP TS 36.322 V16.0.0 §4.4: "reordering of RLC data PDUs (only for UM
and AM data transfer)"; §4.2.1.2.3 (UM): "reorder the UMD PDUs if they are received out of sequence, if
rlc-OutOfOrderDelivery is not configured" … "deliver the RLC SDUs to upper layer in ascending order of the RLC SN".
PDCP, TS 36.323 V17.2.0 §4.3.2, expects from RLC "in-sequence delivery, except at re-establishment of lower layers", and
provides itself "in-sequence delivery of upper layer PDUs at re-establishment of lower layers" (a handover) and "for split
and LWA bearers, routing and reordering" (§4.4).

**5G NR.** RLC no longer reorders; PDCP does, unless told not to. TS 38.322 V17.0.0 §4.2.1.2.3 (UM) and §4.2.1.3.3 (AM):
"deliver the RLC SDUs to upper layer as soon as they are available". TS 38.323 V17.0.0 §4.4 lists "reordering and
in-order delivery" and "out-of-order delivery"; §5.2.2.1: "if outOfOrderDelivery is configured: deliver the resulting PDCP
SDU to upper layers", else "deliver to upper layers in ascending order of the associated COUNT value". A PDU that arrives
after its gap was given up on is dropped, not handed up late: "if RCVD_COUNT < RX_DELIV … discard the PDCP Data PDU".

**A contributor's account of deployments**, tsvwg list, 2019-08-03
(<https://mailarchive.ietf.org/arch/msg/tsvwg/r9wJ_fuxdl3W4rrmjjuNf6AWTXE/>): "4G networks (and before this 3G) ensured
in sequence delivery"; below RLC, HARQ reorders ("In LTE the reordering depth could be 8ms if one retransmission
occurred, 16ms in case the same chunk of data is retransmitted twice"; in NR "typically less than 1ms"); dual
connectivity reorders "to a smaller or larger degree. I cannot give any example of typical reordering depths"; and
"In 5G, this role is moved up to the PDCP layer … it is optional to implement in-sequence delivery. It is currently not
possible for me to say if in-sequence delivery is implemented as it is vendor specific."

**Wi-Fi.** 802.11's block-ack reorder buffer releases frames in sequence, and a gap waits at most a timeout. Linux
mac80211, `net/mac80211/rx.c` at v6.12: "If the skb was added to the buffer longer than this time ago, the earlier
frames that have not yet been received are assumed to be lost" with `#define HT_RX_REORDER_BUF_TIMEOUT (HZ / 10)`
(100 ms); a frame behind the released head is freed (`/* frame with out of date sequence number */ … dev_kfree_skb`).
A phone's Wi-Fi reorders in its own driver or firmware; that code was not read.

**What is seen end to end.**

* Mobile, TCP bulk transfers from a measurement app to one server in Finland, 2014 (IETF 91 TCPM slides, Schulte and
  Zimmermann, <https://www.ietf.org/proceedings/91/slides/slides-91-tcpm-5.pdf>): "3G: w/ Operator 1 60% of connections
  with reordering"; "4G: even more connections with reordering"; "Reordering is operator and network depended";
  "Operator 1: ± 78% of reordering events < 3 segments"; "Operator 2: ± 70% of reordering events > 3 segments";
  "Relative reordering extent less 1 in > 90% of all cases"; "Reordering events can be co-located with losses
  à no spurious recovery". The journal version (Schulte et al., JCN 19(6), 2017) was not reachable (the repository
  answered 503); its record says reordering was found in every network tested. Where the reordering happens is not said.
* QUIC, Chrome Stable against Google's servers, 2018, every access type together (IETF 102 MAPRG, Swett,
  <https://datatracker.ietf.org/meeting/102/materials/slides-102-maprg-udp-packet-reordering-ian-swett-00.pdf>):
  "The vast majority of connections see no reordering"; "The tail is very long"; "91.5% are less than 12.5%
  (recommended QUIC reordering threshold)" of min_rtt, client side; "⅛ RTT reordering threshold in QUIC is large enough
  for >99% of connections(>100ms)". The charts' own figures are not in the slides' text.

**Across a change between networks.** RFC 9000 §9.4: "Packets sent on the old path MUST NOT contribute to congestion
control or RTT estimation for the new path", and "There could be apparent reordering at the receiver when an endpoint
sends data and probes from/to multiple addresses during the migration period". quinn 0.11.19 gives a new address a new
`PathData` (`connection/mod.rs` `migrate`) and calls the controller only when the lost packets were in flight on the
current path (`lost_ack_eliciting = old_bytes_in_flight != self.path.in_flight.bytes`): an old path's late packets cost
the new path no slow-down (**derived** from the code, not run).

**What the sources settle (theory).** Each standard radio leg hands packets up in order by default, and a gap it gives up
on becomes a loss, not a late packet. Out-of-order arrival above the radio comes from configurations the standards allow
and leave to the operator (NR's `outOfOrderDelivery`, LTE's `rlc-OutOfOrderDelivery`, dual connectivity's two legs) and
from the network beyond the radio. The field data disagree on how common it is: one operator's 4G showed reordering in
most connections in 2014; Google's 2018 traffic in few, within ⅛ RTT for >99% of long-RTT connections. **The sources
leave the rate for our readers open**, so the relay run the brief names follows (§6).

## 4 · Sources: the thresholds, the undo, and what each stack does

**RFC 9002 §6.1.1**: "The RECOMMENDED initial value for the packet reordering threshold (kPacketThreshold) is 3 … Algorithms
that increase the reordering threshold after spuriously detecting losses, such as RACK [RFC8985], have proven to be useful
in TCP and are expected to be at least as useful in QUIC." **§6.1.2**: "max(kTimeThreshold * max(smoothed_rtt,
latest_rtt), kGranularity)"; "The RECOMMENDED time threshold (kTimeThreshold), expressed as an RTT multiplier, is 9/8";
"Smaller thresholds reduce reordering resilience and increase spurious retransmissions, and larger thresholds increase
loss detection delay."

**RFC 9438 §4.9.2**: "A QUIC implementation can easily determine a spurious fast retransmit if a QUIC packet is
acknowledged after it has been marked as lost"; Cubic "MAY save" cwnd, cwnd_prior, ssthresh, W_max, K, t_epoch, W_est
and "MAY restore the original values … if the current _cwnd_ is lower than _cwnd_prior_". Restoring ssthresh restores
slow start when the event cut it short. It warns that implementations "would need to carefully evaluate the impact …
in different environments that may experience a sudden change in available capacity (e.g., due to variable radio
capacity, a routing change, or a mobility event)".

**RFC 8985 §6.2 (TCP RACK)**: the window starts at min_RTT / 4 and "increases linearly for every round trip in which the
sender receives some DSACK option … with an upper-bound of SRTT", and "RACK persists using the inflated RACK.reo_wnd for up
to 16 loss recoveries, after which it resets".

| stack (version read) | packet threshold | time threshold | adapts after a spurious loss | undoes the cut |
| --- | --- | --- | --- | --- |
| quinn-proto 0.11.19 (ours) | 3, `TransportConfig::packet_threshold` | 9/8, `TransportConfig::time_threshold` | no | no |
| quinn `main` at `72f03d462` (unreleased) | as 0.11 | as 0.11 | not read | a hook, 92 lines (the stack review's fix review) |
| noq-proto 1.7.0 | 3 | 9/8 | not read | yes, `on_spurious_congestion_event`: the whole prior state, slow start included |
| quic-go v0.67.0 | 3, then off on the first spurious loss ("packet threshold loss detection is disabled when spurious losses are detected") | 9/8, doubled up to 2 | yes | yes, `OnSpuriousLoss`: window and slow-start threshold |
| Cloudflare quiche 0.30.2 | 3, raised to the gap seen, at most 20 | 9/8, then 5/4 after reordering | yes | yes, Cubic's `rollback`, but "Don't go back to slow start" |
| Google quiche at `211fce41` (Chromium) | 3, adaptive by default (`use_adaptive_reordering_threshold_ = true`) | 1/4 RTT past max RTT (`kDefaultLossDelayShift = 2`), adaptive by connection option | yes | not found in the sent-packet manager |
| Linux TCP (RFC 8985) | DupThresh 3 | min_RTT/4, grown by DSACK | yes | (TCP's undo, not read here) |

**Derived, the price of a raised threshold on a true loss.** A packet is declared lost when either test passes, so a
higher packet threshold delays a true loss by at most the time the time threshold allows: (k − 3) packets at the
bottleneck (12 at 20 Mbit/s, ~0.5 ms a packet: +4.5 ms) or, once the packet count exceeds what one RTT/8 carries, the
time threshold's RTT/8 after the next acknowledgement (10–18 ms at 80–140 ms). Raising the time threshold from 9/8 to 5/4
adds RTT/8 again: 10–18 ms more per loss episode at these RTTs, paid once per episode, not per packet.

## 5 · Theory for the run

* On Cubic the 4.2× of §2 is the cost of **one** early exit from slow start on a deep queue: after it, Cubic grows by its
  cubic function, not by doubling, and the 40-frame fill ends before it regains the queue. Any loss at that moment costs
  the same, true or not; an undo that restores slow start recovers it only when the loss was spurious, and quiche's
  rollback, which refuses to go back to slow start, would not.
* BBR does not cut its rate on a single loss, so a spurious loss costs it a retransmission, not a slow-down.

## 6 · Protocol (pre-registered)

`lab/scripts/radio_link_cells.sh thresholds 7`, in an agent container (4 vCPU, no root), `link_impair.py` on its UDP plane
at 80 ms, 20 000 kbit/s, a 1 500-packet queue; the server `series-server` built with `lab-levers`; the client the rig's
`first_ask` (`--state filled`, a 40 × 64 KB fill, warm). 24 arms: {cubic, bbr} × {`stock` (3, 9/8); `p12`
(`--packet-threshold 12`); `p12t5/4` (`--packet-threshold 12 --time-threshold 1.25`)} × {`j0` clean; `r2` ±2 ms reordering
jitter; `r10` ±10 ms; `loss1` 1 % iid loss each way, in order}. Seven rounds, Williams order by `order.py`, the relay's seed
the round, so every arm of a round meets the same draw. Counted: fill ms (median of the rounds), datagrams sent, lost,
congestion events, the smoothed RTT the session ended on. A failed run is reported, not rerun.

Predictions, and what refutes each:

* **P1, Cubic `p12` at r2 stays near §2's 4×** of `cubic stock j0` (refuted below 2×).
* **P2, at r10 the time threshold is what declares**: `cubic p12t5/4 r10` fills in under half `cubic p12 r10`'s time, with
  fewer losses (refuted if within 20 %).
* **P3, BBR, the release's default, barely cares**: each `bbr p12*` arm within 15 % of `bbr stock` on the same link
  (refuted beyond); and `bbr stock r2` within 1.1× of `bbr stock j0`.
* **P4, the price on true loss is small**: on `loss1`, each raised arm within 10 % of its `stock` (refuted beyond).

What each outcome leads to: P3 holding means **leave it** for the release; P1 holding means a threshold cannot recover
Cubic's one-event cost and only **the undo** can, which goes to the controller decision with that cost; P2 holding with P4
means a raised time threshold is worth its price if the product ever runs Cubic.

The relay draws jitter per packet; a radio's is correlated over milliseconds (`../../rig-limits.md` §3), and ±2/±10 ms
across every packet is far more than the field sources describe for most connections: the cells say what reordering
costs when it happens, not how often it does.

## 7 · Results

Run 2026-12-26 03:57–04:24 UTC on `61407b5fc` (this page's protocol, pushed before it), seven rounds, 168 runs, none
failed. Raw rows: [`reordering-on-quinn/2026-12-26/rows.tsv`](reordering-on-quinn/2026-12-26/rows.tsv); the script's
summary, with each lead split by the arm before it: [`summary.txt`](reordering-on-quinn/2026-12-26/summary.txt).
**Measured**, medians of seven; "×" is against the same controller's `stock j0`; "sent" is datagrams the server sent
against the 1 911 a clean Cubic fill sends (the bytes sent for each byte needed, to within the ACK-only datagrams).

| arm | j0 | r2 | r10 | loss1 |
| --- | ---: | ---: | ---: | ---: |
| cubic stock | 1 431 ms · 1.00 sent | 12 577 ms (8.79×) · 1.01 | 35 270 ms (24.65×) · 1.08 | 10 238 ms (7.16×) · 1.01 |
| cubic p12 | 1 430 | 5 990 (4.19×) · 1.00 | 31 186 (21.79×) · 1.08 | 9 892 |
| cubic p12t5/4 | 1 431 | 5 990 (4.19×) · 1.00 | 14 382 (10.05×) · 1.02 | 10 535 |
| bbr stock | 1 263 · 1.01 | 1 281 (1.01×) · 1.16 | 3 374 (2.67×) · **2.66** | 1 352 (1.07×) · 1.02 |
| bbr p12 | 1 331 | 1 264 · 1.01 | 1 735 (1.37×) · 1.60 | 1 342 |
| bbr p12t5/4 | 1 320 | 1 208 · 1.00 | 1 709 (1.35×) · 1.55 | 1 368 |

Losses declared a session (the relay drops none on j0, r2, r10): Cubic r2 22 / 1 / 2 (stock / p12 / p12t5/4), r10
156 / 144 / 35; BBR r2 253 / 1 / 1, r10 3 007 / 1 105 / 993; on loss1 every arm 20–22, the relay's own 1 %.

The smoothed RTT each session ended on (§6 counts it; *added 2026-12-26*, it was not reported), **measured**, by
[`end_rtt.py`](reordering-on-quinn/end_rtt.py) from rows.tsv ([`end_rtt.txt`](reordering-on-quinn/2026-12-26/end_rtt.txt));
"−stock" is the arm's end RTT less its controller's `stock` on the same link and round, median (min/max), rounds higher:

| arm | j0 | r2 | r10 | loss1 |
| --- | ---: | ---: | ---: | ---: |
| cubic stock | 105 ms | 81 | 81 | 82 |
| cubic p12 | 105 · −1 (−5/+6), 3/7 | 83 · +2 (+0/+60), 6/7 | 78 · −1 (−6/+4), 2/7 | 82 · +0 (−1/+0), 0/7 |
| cubic p12t5/4 | 106 · +1 (−1/+5), 4/7 | 83 · +2 (+1/+63), 7/7 | 76 · −1 (−9/+0), 0/7 | 82 · +0 (−1/+1), 1/7 |
| bbr stock | 93 | 95 | 71 | 100 |
| bbr p12 | 94 · +2 (−19/+14), 5/7 | 139 · **+47** (+30/+52), 7/7 | 130 · **+58** (+11/+102), 7/7 | 92 · −8 (−15/+1), 1/7 |
| bbr p12t5/4 | 95 · +1 (−19/+19), 4/7 | 137 · **+40** (+33/+83), 7/7 | 95 · **+25** (−7/+78), 6/7 | 93 · −4 (−15/+10), 2/7 |

With fewer false losses BBR ends with ~25–60 ms more of round trip on the reordering links, and none on j0 or loss1. Cubic's
does not move but in two rounds of seven at r2 (+54 to +63, rounds 4 and 5, the ones that filled in ~1 420 ms). Whether BBR's
higher end RTT is queue held at the relay or a sample taken from reordered acknowledgements, these rows do not attribute:
the relay's queue was not logged.

* **P1 holds.** A packet threshold of 12 takes Cubic at ±2 ms from 8.79× to 4.19× and no further; the time threshold adds
  nothing there. The rounds are bimodal as §2 found: 1 418 ms when no congestion event was declared, ~6 000 ms when one
  was (min–max 1 418–6 011).
* **P2 holds.** At ±10 ms the time threshold is what declares: 5/4 cuts Cubic's false losses 144 → 35 and its fill to
  0.46 of `p12`'s; still 10× the clean fill. This answers §2's "what declares them is unattributed" for this fixture.
* **P3 is refuted at ±10 ms and holds at ±2 ms on time.** BBR, the release's default, fills as fast at ±2 ms (1.01×) but
  sends 1.16 datagrams for each one needed (against a clean Cubic fill, as the table; 1.15 against BBR's own clean fill,
  D, *added 2026-12-26*; 1.15–1.19, 7 of 7 rounds; 253 false losses a session), which a packet
  threshold of 12 takes to 1.01 (*corrected 2026-12-26: was "does not care at ±2 ms", which dropped the bytes*). At
  ±10 ms it takes 2.67× the fill and sends 2.66 datagrams for each one needed; a packet threshold of 12 halves the fill
  (0.51×, 7 of 7 rounds) and the waste (1.60). What still declares ~1 000 losses under `p12t5/4` is not attributed: the
  relay's queue drops were not logged.
* **P4 holds.** On 1 % true loss every raised arm is within 3.5 % of its `stock` (*corrected 2026-12-26: was "3 %";
  `cubic p12 loss1` is −3.4 %*) (3 or 4 of 7 rounds either way): the delay
  §4 derives (≤ 4.5 ms a loss episode for the packet threshold, RTT/8 more for 5/4) is below this cell's spread.

Fixtures and limits: one round trip (80 ms), one rate (20 Mbit/s), a deep queue (1 500 packets), uniform jitter drawn per
packet (no radio's correlated shape, and far more reordering than §3's sources describe for most connections), one
fill shape (40 × 64 KB, warm session), the rig's `first_ask` client, not a browser or a phone. BBR's clean fill carries
~17 Mbit/s of the link's 20, so the relay did not cap it; the container's CPU was not sampled. Times are comparable only
between these interleaved arms.

## 8 · Verdict

* **The release (BBR): leave it, provisionally.** At ±2 ms reordering costs BBR no time but 1.16 sent for each byte
  needed; at ±10 ms per packet, 2.67× the fill and 2.66 sent for each needed. A fixed `packet_threshold` of 12 takes
  ±2 ms to 1.01 and halves ±10 ms's fill and waste (1.60), at no cost measured on clean or 1 % lossy links; on the
  reordering links it costs ~40–60 ms more smoothed RTT at the session's end (§7; queue held or a sampling effect, not
  attributed) (*corrected 2026-12-26: was "Reordering costs BBR nothing at ±2 ms" and "at no cost measured" without the
  RTT*). No source shows our readers' links reorder that deep: each radio leg delivers in order by default
  (§3), and Google's 2018 traffic saw none on most connections. The value is ready if CONTROLLER-TESTS' recorded links
  show reordering; quic-go's and Chromium's adaptive thresholds are the shape that pays only when it happens (§4).
* **Cubic: a threshold cannot recover it; only the undo can, and only for a loss that was spurious.** One false loss in
  slow start costs 4.2× here, and 1 % true loss costs Cubic 7.16× on its own: Cubic's trouble on these fills is any early
  loss, which is the controller decision's question, not reordering's. If Cubic is chosen, an undo that restores slow
  start (noq's or quic-go's, not quiche's) is the only remedy for the false ones.
* **Across a network change: nothing to do.** quinn already keeps an old path's late packets out of the new path's
  controller, as RFC 9000 §9.4 asks (§3, derived).

Scope: the lab relay, one link shape; the frequency for our readers is unmeasured and owed to recorded links, not to
this rig.

## 9 · For the owner

When a packet arrives behind ones sent after it, the server cannot tell at first whether it is late or lost; quinn
decides "lost" once three later packets are acknowledged, or once an eighth of a round trip has passed. If it was only
late, the server has slowed down for nothing. The phone networks' own standards put packets back in order before
handing them up, and the one big public measurement (Google, 2018) found most connections never reorder, so this
should be rare for our readers. On the lab relay, with heavy reordering (every packet shaken by up to ±10 ms), the
release's controller, BBR, took 2.67 times as long to fill and sent 2.66 times the data it needed; telling quinn to wait
for twelve later packets instead of three halved both, and cost nothing measurable when packets were truly lost. With
light reordering (±2 ms) BBR filled as fast but sent 16 % more data than needed, resending packets that were only late;
the raised threshold removed that. The raised threshold has one measured price: on the reordering links BBR ended each
session with 25 to 60 ms more round trip, whether from data held in a queue or from how the delay was sampled we cannot
tell from these runs; on clean and truly lossy links it cost nothing. (*Corrected 2026-12-26: the 16 % and the round
trip were missing.*) Cubic, the other controller, is hurt badly by any early loss, real or
false (4.2 to 24 times slower here), and no threshold fixes that: only an undo of the slow-down would, and quinn has
none. Nothing in the product changed; the two settings exist only in the lab build.
