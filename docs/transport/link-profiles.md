# Link profiles: what a reader's phone has, and what binds a fill on each

*2026-11-14, queue row LINK-TARGETS. Theory and sources only: nothing was run. One row is measured (the home Wi-Fi
fit); every other number is someone else's measurement, a standard's **target**, or arithmetic on those, marked (D).
This file builds on [`link-conditions.md`](link-conditions.md) (2026-10-13), whose summaries of the Ookla tiles and
M-Lab's NDT are reused here, not recomputed.*

**The question.** What links does a reader on a phone actually have, and where on them does a fill bind: on the wire,
on the decode, or on the round trip?

*Extended 2026-12-02, queue row LINK-PROFILES-MAP (`claude/work-ledger:docs/queue-2026-11-30.md`, Amendment 3):
theory only, nothing run. §1 gains a wired hospital LAN and two 5G sub-6 sources; §5 predicts, per profile, device and
series size, which of Amendment 3's three deliveries makes the whole series viewable first; §6 says where a WebSocket
should match WebTransport; §7 pre-registers what next week's runs test. §2's arms (A, B, C1, C2) are the 11-14
comparison's; §5 uses the three deliveries the release switches between (`?delivery=view|exact|level`).*

**In plain words, first (2026-12-02).** A link is mostly one number for us: how many megabits a second one session
gets. Below about 100 Mbit/s the phone waits for the wire, so the delivery that sends the fewest bytes wins: the AV1
view, about a fifth of the exact series' bytes on `dbts_b1` and a fifteenth on `dbts_a1`. Above that the phone waits
for its own decoder, and what wins is what is cheapest to decode. Where the slice is at least twice the screen's
size, the resolution preview is both small on the wire (about a quarter of the exact bytes) and, by theory, cheap
to decode, so from ~100 Mbit/s up it is predicted to give the whole series on screen first, and it ends on the exact
slices with nothing sent twice. Where the slice is not that large (`dbts_a1`, `dbts_c1`, every ultrasound clip we
have), there is no resolution preview, and the exact series overtakes the view only on fast links (~370 Mbit/s on the
cloud stand-in for a desktop, ~790 on the phone, both derived). The size of the series does not move these lines; it
decides whether the whole series can arrive in the time a reader gives it at all: a 4 GB series takes ~40 s even as
resolution previews on a 218 Mbit/s link, so large series need the window whatever the link. Typical home Wi-Fi, 5G
and a hospital's wired network sit above the lines; LTE, public Wi-Fi, a busy hospital Wi-Fi and every link's bad
tenth sit below. A WebSocket is expected to tie WebTransport on every profile here but to take one round trip more to
start; neither survives a phone's move from Wi-Fi to cellular. None of this is measured on a real 5G link yet: §7
lists the predictions next week's runs check.

**The answer, short.**

* **The optimal-quality view (arm A, C1's fill) is decode-bound on the phone above ~83 Mbit/s of goodput and
  wire-bound below** (D). That puts the median home Wi-Fi, 5G and mmWave on the decode side, LTE and one stream to a
  far server on the wire side, and public and enterprise Wi-Fi near the line.
* **HTJ2K (arm B, C2's second half) is wire-bound on every profile but mmWave and the measured home Wi-Fi**, if its
  phone decode keeps the cloud's ratio to the view's, which is **unmeasured** (D: a crossover of ~470–660 Mbit/s).
* **An exact frame on request (C1) is bound by round trips**: 2.15 MB after a silence is 5–8 round trips of slow
  start plus one for the ask, 0.04–0.53 s across the profiles (D), and during a fill it waits behind ~6 MiB ahead of
  it (0.08–2.8 s, D, [`link-conditions.md`](link-conditions.md) item 9).
* **A study's length changes how much is fetched, held and cached, not the regime.**
* What is unknown and decides most: the phone's HTJ2K decode per frame, the loss a radio leaves to the transport, the
  buffer depth (loaded RTT) per profile, and any measurement at all of hospital Wi-Fi.

---

## 1 · The profiles, from sources

Every quotation is verbatim; *read* gives the date this repository read it. Rates are downlink; p10 · p50 · p90 unless
marked. "(M)" is a summary computed here from an open dataset, with its script, in
[`link-conditions.md`](link-conditions.md) §Link profiles (Ookla tiles 2026 Q3, test-weighted percentiles of tile
means, multi-connection to a near server: they read capacity, not one session to a far server).

### Home Wi-Fi

| quantity | value | source · method · region · date |
| --- | --- | --- |
| goodput | 40 · 218 · 468 Mbit/s (world), 135 · 387 · 618 (US) | Ookla tiles "fixed" (a phone on Wi-Fi or Ethernet), (M) · world, US · 2026 Q3 |
| idle RTT | 5 · 10 · 26 ms (world) | the same |
| RTT under load | 116 · 251 · 526 ms (world, download phase) | the same; Ookla's saturating test, a worst case for one flow |
| Wi-Fi as the bottleneck | "home wireless connectivity is still a performance bottleneck in many homes, particularly for users whose ISP access speeds exceed 100 Mbps; for those whose speeds exceed 800 Mbps, the wireless network is the bottleneck 100% of the time." | Sharma et al., arXiv 2311.05499v2 §1, <https://arxiv.org/pdf/2311.05499v2> · joint wired and Wi-Fi tests in ~50 homes · Chicago · Sep 2021 – Jun 2023 · read 2026-11-14 |
| loss | no distribution published for a phone on Wi-Fi | — |

**Measured here, once:** *home Wi-Fi, server wired* — base RTT ~2 ms (1.8–2.5), bottleneck ≥ ~600 Mbit/s (a lower
bound including the phone's receive path), a tail-drop queue that loses at 22 / 40 / 96 ms (p10 / p50 / p90), no
random loss (89 of 89 congestion events congestive). One phone, one access point, one evening, one series
(`dbts_b1-q8-g8`), the servers' rows only (`claude/link-calibration:docs/transport/transport-conclusions.md` §1 *A home
Wi-Fi link, measured*, 2026-11-12). **It is wireless at the phone, and a best case of the target**: the server sat on
the same router, a hop no cloud PACS has.

### Hospital or enterprise Wi-Fi

| quantity | value | source · method · region · date |
| --- | --- | --- |
| Wi-Fi hop latency | p50 ~3 ms, p90 ~20, p99 ~250 | Sui et al., MobiSys 2016 §3.1, as read 2026-10-13 ([`link-conditions.md`](link-conditions.md); the host timed out on 2026-11-14) · one campus, 47 k devices · China |
| goodput, loss | **no independent measurement found**; vendor case studies only, without distributions | [`link-conditions.md`](link-conditions.md) |
| the site's uplink | **no measurement found**; recommended ≥ 100 Mbit/s for a hospital with PACS | FCC OBI Technical Paper No. 5, 2010, as read 2026-10-13 |

The profile is **assumed** in full. Its one sourced trait is a long-tailed hop latency on a managed, shared network.

### Wired hospital LAN (added 2026-12-02)

| quantity | value | source · method · region · date |
| --- | --- | --- |
| goodput to the desk | **no measurement found**; gigabit Ethernet to a reading workstation is **assumed** (~940 Mbit/s of TCP goodput on 1 Gbit/s, derived from framing, not read) | — |
| the site's uplink, a cloud PACS | as Hospital Wi-Fi's row: recommended ≥ 100 Mbit/s, no measurement | FCC OBI Technical Paper No. 5, as read 2026-10-13 |
| RTT, loss | not published; a switched LAN is **assumed** sub-millisecond and loss-free inside the site | — |

**Assumed** in full, a range of 100 Mbit/s (a shared uplink to a cloud server) to ~940 (a server on site). Its one
trait no other profile has: a desktop on it, not a phone, so it is where the desktop's decode decides (§5).

### Public Wi-Fi

| quantity | value | source · method · region · date |
| --- | --- | --- |
| goodput | "Mobile providers had a faster median download speed than Wi-Fi in most airports and more than twice as fast on average (219.24 Mbps, 101.39 Mbps)." | Ookla, *Cellular faster than Wi-Fi in US airports*, <https://www.ookla.com/articles/cellular-faster-than-wi-fi-in-us-airports>, published 2025-12-15, read 2026-11-14 · Speedtest user tests, "median download speed across the airport Wi-Fi (based on SSID …) … in the first half of 2025" · the 50 busiest US airports |
| the fastest of them | "a median download speed of 364.74 Mbps (also remarkable were the median upload speed of 426.04 Mbps and an 8 ms multi-server latency)", on Wi-Fi 6E | the same |
| RTT, loss, load | not published | — |

101 Mbit/s is an average of per-airport medians, not a distribution; airports are one kind of public Wi-Fi.

### 4G / LTE

| quantity | value | source · method · region · date |
| --- | --- | --- |
| goodput, all cellular generations | 18 · 103 · 309 Mbit/s (world), 29 · 212 · 625 (US) | Ookla tiles "mobile", (M) · 2026 Q3 · not LTE alone |
| one TCP stream, any access | country medians 27–85 Mbit/s, lower quartile 7–26 | M-Lab NDT, (M) · Jan–Mar 2024 |
| RTT, idle | "minimum, average and maximum RTT using LTE network are 27, 38, 51 ms, respectively. We observe that 90% of the average ping test measurements towards www.google.fi using LTE have a RTT time less than 100 ms." | Walelgne et al., IFIP Networking 2018 §IV-C, <https://acris.aalto.fi/ws/portalfiles/portal/21240189/ELEC_Walelgne_et_al_Factors_Affecting_IFIP_conf.pdf> · ping from subscribers' phones · one Finnish operator · Oct 2016 · read 2026-11-14 |
| loss | "Only 2.4% of them lost at least a single packet." (of LTE ping tests) | the same |
| RTT under load | 405 · 825 · 1 879 ms (world, all cellular); "4G RTT inflates drastically because of its deep in-network buffers" | Ookla tiles (M); Narayanan et al., WWW 2020 §4, <https://arxiv.org/pdf/1909.07532> · bulk TCP · Minneapolis, Chicago · 2019 · read 2026-11-14 |
| handovers | interruption 24–29 ms on average, sometimes > 100 ms; ~40 ms median over four networks | Gimenez et al., VTC 2016; Lauridsen et al., IEEE Commun. Mag. 2017, as read 2026-10-13 · drive tests · Denmark |

### 5G sub-6 GHz

| quantity | value | source · method · region · date |
| --- | --- | --- |
| goodput | **no independent distribution read for sub-6 alone.** PHY averages of 557–771 Mbit/s in a good channel, halved by a second active user (595 → 284) | Fezeu et al., SIGCOMM 2024, as read 2026-10-13 (the authors' host failed TLS verification on 2026-11-14) · PHY logs · EU and US operators |
| **target**, user experienced rate | "User experienced data rate is the 5% point of the cumulative distribution function (CDF) of the user throughput." "Downlink user experienced data rate is 100 Mbit/s." (Dense Urban – eMBB) | ITU-R M.2410-0 (11/2017) §4.3, <https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-M.2410-2017-PDF-E.pdf> · read 2026-11-14 · **a target**, a minimum requirement for IMT-2020 candidates |
| **target**, latency | "4 ms for eMBB" user plane, defined as "the one-way time … in unloaded conditions" | the same §4.7.1 |
| **target**, handover | "The minimum requirement for mobility interruption time is 0 ms." | the same §4.12 |
| loss, loaded RTT | not read for sub-6 | — |
| goodput, mid-band, driving (added 2026-12-02) | "The highest median throughput of 218 Mbps is attained by TMO-n41 with a combination of two NR channels of 40 and 100 MHz bandwidth." | Rochman et al., arXiv 2312.00957v2 §IV (16 Mar 2024), <https://arxiv.org/pdf/2312.00957> · drive tests, three US operators, phones with a radio logger · Chicago Dec 2022, Minneapolis Apr–Nov 2023 · read 2026-12-02 · the best channel's median, not a population's |
| PHY rate, mid-band, Europe (added 2026-12-02) | "Vodafone Italy (V_It) with an 80 MHz channel outperforms all others, obtaining an average throughput of ≈ 819 Mbps and a maximum throughput close to 1 Gbps. Orange Spain (O_Sp) with a 100 MHz channel has in fact the worst average throughput performance (557.4 Mbps)." | Fezeu et al., arXiv 2310.11000v1 §3.1, <https://arxiv.org/pdf/2310.11000> · PHY logs · Spain, France, Italy, Germany · read 2026-12-02 · the PHY, not one session's goodput |
| RTT to a server (added 2026-12-02) | "the RTT performance from the UE to a cloud server can vary significantly from 5G operator to 5G operator, cloud provider to cloud provider, and country to country." | the same, §6.3 · its downloads ran to servers chosen so that "the (measured) round-trip-times (RTTs) are consistently less than ≈50 ms" (its download experiments, the section before §6.3) |

The national regulators' 5G medians (Ofcom's *Mobile Matters*) were 403 to a scripted fetch, as in October, and are
not used; the ITU numbers are what a system must meet in a test environment, not what a phone sees.

### 5G mmWave

| quantity | value | source · method · region · date |
| --- | --- | --- |
| goodput | "the median 5G and 4G throughputs are 1467 and 167 Mbps, respectively. However, 5G throughput exhibits much higher variations than 4G despite the presence of LoS." | Narayanan et al., WWW 2020 §4, <https://arxiv.org/pdf/1909.07532> · 8 parallel TCP connections, stationary, line of sight · Minneapolis, Chicago · 2019 · read 2026-11-14 |
| RTT | the radio part "is around 28 ms for both 4G and 5G, accounting for around 50% of the end-to-end RTT" (to an east-coast server) | the same |
| loss | "low packet loss rates, with the 50%, 75%, and 99% percentiles being 0.01%, 0.1%, and 1.2%, respectively." | the same |
| RTT under load | "Bufferbloat in 5G is much less severe, likely due to the fast 5G speed that drains the buffer much faster than 4G." | the same |
| handovers | "Even under low mobility (e.g., walking), a smartphone may experience 30+ 4G/5G handoffs in less than 8 minutes." | the same §1 |

One operator's 2019 launch network, outdoors, line of sight: the best case of the best profile.

### What the profiles share, and what none of them gives

* **A median is of whom:** Ookla's are of user-initiated tests (people test new or failing links) to a near server;
  NDT's of one stream to an off-net server, the closer model of one session to a cloud PACS; the papers' of their own
  phones at their own sites. None is of a reader in a hospital.
* **Loss reaching the transport is low and rarely published**: the radio's link layer retransmits, so most loss
  surfaces as delay ([`link-conditions.md`](link-conditions.md) §What it means). Random against congestive is split
  only in the measured home row (all congestive).
* **Jitter** is published by no source above as a distribution; loaded RTT stands in for it.

---

## 2 · The regime per profile, derived

### The rule

A fill is bound by max(wire, decode) per frame. With *b* the bits a frame and *d* the effective decode time a frame
(the per-decoder time ÷ the decoders), the wire binds below the **crossover goodput** *b* ÷ *d* and the decode above
it. A series of *N* frames scales both sides by *N*, so the crossover does not depend on its length (D).

| stream | bytes a frame | *d* on the phone | crossover |
| --- | --- | --- | --- |
| the view, `dbts_b1` Q 8 G 8 | 464 KB (23.2 MB ÷ 50; [`../av1/payload-format.md`](../av1/payload-format.md) §Bytes: 0.2161 × 107 410 134 B) | ~45 ms (133–135 ms over three decoders, WebCodecs, software; [`../client/design.md`](../client/design.md) §Open *What bounds a fill on the phone*) | **~83 Mbit/s** (D) |
| the exact series, `dbts_b1` HTJ2K | 2.15 MB (107 410 134 B ÷ 50) | *Corrected 2026-12-02: measured since, ≤ 34.8 ms effective (§5), so B's crossover on the phone is ≥ ~490 Mbit/s and B filled first at ≥ 568 (15 of 15). As written 11-14:* **unmeasured.** If the cloud's ratio holds (the view decodes in 1.24–1.74 HTJ2K frames, containers, 1×), 26–36 ms | **~470–660 Mbit/s** (D, on an unmeasured assumption) |

### Goodput is not nominal bandwidth

The tables above are mostly capacity (several connections to a near server). One session's goodput under
`cubic-restart` is lower by three effects:

* **Slow start, again after every silence.** QUIC "begins every connection in slow start with the congestion window
  set to an initial value. Endpoints SHOULD use an initial congestion window of ten times the maximum datagram size"
  (RFC 9002 §7.2, <https://www.rfc-editor.org/rfc/rfc9002.txt>, read 2026-11-14); quinn's is 12 000 B. `cubic-restart`
  re-enters slow start after a silence ([`transport-conclusions.md`](transport-conclusions.md) §3 *After a blink*),
  which RFC 9002 §7.8 allows: "A sender MAY implement alternative mechanisms to update its congestion window after
  periods of underutilization, such as those proposed for TCP in [RFC7661]." Reaching a BDP *B* takes
  log₂(*B* ÷ 12 000) round trips: 5 to 8 on the profiles above (D).
* **Loss, through Cubic's response.** RFC 9438 §5 (<https://www.rfc-editor.org/rfc/rfc9438.txt>, read 2026-11-14):
  "With a deterministic loss model where the number of packets between two successive packet losses is always _1/p_,
  CUBIC always operates with the concave window profile"; its average window, drawn there as a figure and transcribed
  here, is 1.054 × RTT^¾ ÷ *p*^¾ segments with *C* = 0.4 and β = 0.7 (§5, Figure 7 and §5.1), and in the Reno-friendly region CUBIC "achieves at least the same throughput as
  Reno" (§4.2), whose average window is √(1.5 ÷ *p*) by §4.3's Figure 3 with α = 1, β = 0.5. Taking the larger, one
  session of 1 200 B datagrams is bounded at (D):

  | loss *p* | RTT 10 ms | 30 ms | 60 ms | 100 ms |
  | --- | --- | --- | --- | --- |
  | 0.01 % | 118 Mbit/s | 39 | 20 | 18 |
  | 0.1 % | 37 | 12 | 6.2 | 3.7 |
  | 1 % | 12 | 3.9 | 2.0 | 1.2 |

  The bound is steady state; a fill is short against it. The view's 23.2 MB is ~19 300 datagrams, so at 0.01 % it
  meets ~2 losses and at 0.1 % ~19 (D): at the mmWave median loss a fill sees its first loss in slow start, then
  grows by Cubic's curve, and at LTE's 2.4 %-of-pings-lose-one it spends most of its life loss-bound. Random loss
  that the radio does not hide caps one Cubic session far below the profiles' capacities — the case where BBR filled
  in 0.04–0.76 of `cubic-restart`'s time ([`transport-conclusions.md`](transport-conclusions.md) §1, *Under 1–5 %
  loss*). How much random loss reaches the transport on each radio is the open fact (§1 *The deciding fact* there).
* **The queue.** A fill that fills a deep buffer runs at the bottleneck's rate but every round trip stretches to the
  loaded RTT, which is what an ask during it pays (below).

### Per profile and arm

Fill times for the 50-frame series (D): A = max(185.7 Mbit ÷ *G*, 2.25 s); B = max(859 Mbit ÷ *G*, 1.3–1.8 s, the
latter unmeasured); C2's wire alone is 1 045 Mbit ÷ *G*, measured, not summed.

| profile | goodput *G* a session might see | A (the view) | B (HTJ2K) | C1, the exact frame on request | unknown that decides |
| --- | --- | --- | --- | --- | --- |
| home Wi-Fi, measured | ≥ 600 Mbit/s, 2 ms | decode: 2.25 s, wire 0.31 (the run measured the wire at 0.5–1.0 s of a 2.4–3.3 s fill) | both near: wire 1.43 s, decode 1.3–1.8 unmeasured | ~0.04 s after a silence, + one HTJ2K decode | the phone's HTJ2K decode |
| home Wi-Fi, median | ~218 (p10 40) | decode at the median (2.25 s); wire at p10 (4.6 s) | wire: 3.9 s at the median | ~0.13 s at 10 ms; 0.23 s + RTT behind a fill | the loaded RTT a session builds |
| enterprise or hospital Wi-Fi | **unknown** | unknown side of 83 | wire unless > 470 | short hop, long tail (p99 ~250 ms a hop) | every number |
| public Wi-Fi | ~101 (an average of airport medians) | at the line: wire 1.84 s against decode 2.25 | wire: 8.5 s | the RTT, unpublished | its RTT and load |
| 4G / LTE, one far stream | 27–85 (NDT), lower quartile 7–26 | wire: 2.2–6.9 s, 7–27 at the quartile | wire: 10–32 s | 5–6 round trips of 38 ms, ~0.5 s; 1–2.8 s behind a fill | random loss reaching QUIC; the loaded RTT (0.8 s median) |
| 5G sub-6 | > 100 (a **target** for the 5th percentile), PHY 284–771 | decode | wire: 1.1–3.0 s at 284–771 | round trips of the path to the region | goodput per session, loss, loaded RTT: none read |
| 5G mmWave | ~1 467 (8 streams, line of sight) | decode: 2.25 s (wire 0.13) | decode if the ratio holds: 1.3–1.8 s, wire 0.59 | ~8 round trips of ~56 ms, 0.25–0.5 s | Cubic's loss bound at 0.01 % (~20 Mbit/s at 56 ms, D) may make it the wire after all |

So on the decode-bound profiles B, not A, is the faster fill **if** the phone decodes HTJ2K in 26–36 ms
effective; on every wire-bound one A wins by its bytes (0.22 of B's on this series, 0.07–0.10 on the others). C1
costs A's fill and then round trips; C2 costs both series' bytes. That one unmeasured number moves the arms' order on
half the profiles.

### An ask on demand is bound by the round trip

The exact frame after the fill ends: one round trip for the ask, then slow start from 12 000 B to the BDP (5–8 round
trips here), then the remainder at *G*; 2.15 MB is under two BDPs on every profile above 100 Mbit/s at 26 ms, so the
round trips are most of it (D). During a fill the ask waits behind what the server has written to quinn, up to the
browser's 6 MiB stream credit: 6 MiB ÷ *G* + one RTT, 2.8 s at 18 Mbit/s, 0.49 at 103, 0.08 at 600 (D;
[`link-conditions.md`](link-conditions.md) item 9). Then the single decoder's HTJ2K decode, unmeasured on the phone.

---

## 3 · What a study's size changes, and what it does not

Length scales wire and decode alike, so it does not move the crossover or which side binds. It changes:

* **what is fetched**: a multi-GB study at 100 Mbit/s of goodput is 80 s a GB on the wire (D), so the fill order and
  the asks matter more than the fill's total;
* **memory and the cache**: a `dbts_b1` frame is ~17 MB decoded ([`../client/evidence/cache-in-opfs.md`](../client/evidence/cache-in-opfs.md)),
  850 MB for its 50 frames (D); the byte budget and the cache, not the link, decide what stays;
* **exposure to the link's variability**: a fill of minutes meets handovers (30+ in 8 minutes on mmWave while
  walking), radio-state changes and other users (a second active user halved one's rate, Fezeu), which a 2–3 s fill
  mostly does not. The regime per frame holds; its time series varies.

---

## 4 · Emulating each profile, and where a phone is needed

`netem` forms, **assumed** from the sources above, for later simulation rows; none is fitted except the first. A rate
above what the host has been shown to carry is not run: the userspace relay was checked to 100 Mbit/s and the cloud
rig's 2 vCPUs never past ~58 Mbit ([`../rig-limits.md`](../rig-limits.md) §3); above that, a scaled form decides
queues and loss responses, never fill times.

| profile | `netem` on the server's egress (delay is one way) | from |
| --- | --- | --- |
| home Wi-Fi, measured | `delay 1ms rate 600mbit limit 2000` (40 ms of queue), no loss | the fit, §1 |
| home Wi-Fi, median | `delay 5ms rate 218mbit limit 4500` (~250 ms loaded), no loss | Ookla fixed (M) |
| enterprise Wi-Fi | `delay 2ms 10ms distribution pareto rate 100mbit limit 2000` | Sui's hop tail; the rate is a pick |
| public Wi-Fi | `delay 10ms rate 100mbit limit 2000` | Ookla airports; RTT and queue are picks |
| 4G / LTE | `delay 19ms rate 50mbit limit 3300 loss 0.1%`, and a 40 ms outage (`loss 100%`) every 30 s | Walelgne (38 ms), NDT (rate), Ookla loaded (0.8 s), Lauridsen (40 ms) |
| 5G sub-6 | `delay 13ms rate 300mbit limit 7500 loss 0.01%` | Fezeu (shared rate), the ITU target; loss a pick |
| 5G mmWave | `delay 28ms rate 1400mbit limit 6000 loss 0.01%`, dropping to `rate 167mbit` for 2 s every 16 s | Narayanan (rate, RTT, loss, handoffs) |

`limit` is in packets of 1 500 B (rate × queue ÷ 12 000 bits). netem's `loss` is independent; `loss gemodel` gives
bursts where a row needs them.

**Where the decode decides, a phone must be used**: the measured and median home Wi-Fi, 5G sub-6 and mmWave for the
view, and every profile above ~470 Mbit/s for HTJ2K. There the cloud's 4-core software decode is not the phone's and
no emulation answers. **Where the wire decides** (LTE, a far stream, the p10 of every profile, HTJ2K below ~470) an
emulated link on a cloud host decides the arms' order, within the host's ceiling. The first phone cell owed is the
HTJ2K decode per frame: it places B on every profile.

---

## 5 · The three deliveries per profile, device and size (2026-12-02, derived)

The three deliveries are Amendment 3's, switchable by `?delivery=` since FIT-SWITCH (`claude/fit-switch`, its status
file's result): **V** the AV1 view first, the exact frame on request; **E** the exact series only; **R** the resolution
preview, an HTJ2K level of each exact frame first, used only where the frame shrinks onto the canvas by 2 or more, the
rest of the frame following so that every frame ends exact, nothing sent twice. The measure is *T*, the time until
**every frame of the series is viewable** (the first picture is §2's and the window's, not this section's).

### The formulas

With *N* frames, *B* the exact series' bytes, *b* = *B* ÷ *N*, *v* the view's share of *B*, *ℓ* the level prefix's
share, *d*_V, *d*_E, *d*_L the effective decode a frame (one decoder's time ÷ the decoders), *G* one session's goodput:

```
T_V = max(v·B ÷ G,  N·d_V)          then exact frames on request only (§2 "An ask on demand")
T_E = max(  B ÷ G,  N·d_E)          every frame exact at T_E
T_R = max(ℓ·B ÷ G,  N·d_L)          every frame exact later, at max(B ÷ G, N·(d_L + d_E))
```

Each crossover is a goodput, and none depends on *N* (*theory*: both sides scale by *N*):

* V turns decode-bound at *G*_V = *v*·*b* ÷ *d*_V; below it V wins every comparison by its bytes.
* E beats V at *G*\* = *b* ÷ *d*_V (and *d*_E < *d*_V), `route-policy.md`'s threshold.
* R beats V at *G*_R = *ℓ*·*b* ÷ *d*_V, when R's own decode is not the bind (*d*_L < *d*_V); R beats E wherever R
  applies (*ℓ* < 1, *d*_L ≤ *d*_E).

### The inputs, each labelled

| input | value | label |
| --- | --- | --- |
| `dbts_b1` | *N* 50, *B* 107.41 MB, *v* 0.2161, 2560 × 3328, 10-bit | source: `docs/server/session-cost.md` §3, `docs/FIXTURES.md` |
| `dbts_a1` | *N* 56, *B* 67.81 MB, *v* 0.0684, 1142 × 1785, 12-bit; R does not apply on a 1080 × 2100 canvas | the same; FIT-SWITCH |
| *ℓ*, level 1 of `dbts_b1` | 0.271 | source: `session-cost.md` §3 (RESLEVEL) |
| phone *d*_V, `dbts_b1` | 48 ms (2.41 s ÷ 50, round 2, 32 loads) | measured, VIEW-FILL-PHONE-DIAGNOSIS; 75 ms on 11-22 (3.75 s), across days |
| phone *d*_E, `dbts_b1` | ≤ 34.8 ms (1.74 s ÷ 50, the exact fill, wire included) | measured, an upper bound; **corrects §2**, which had it unmeasured |
| phone, `dbts_a1` | *d*_V and *d*_E scaled from `dbts_b1` by the cloud's ratios (52.6 ÷ 207.1, 16.1 ÷ 46.2) | derived on an assumption |
| desktop stand-in | *d*_V 103.6, 26.3 ms and *d*_E 23.1, 8.1 ms (`dbts_b1`, `dbts_a1`): a 4-core container, two decoders, no GPU, headless Chromium | measured, K2 (`claude/delivery:docs/client/evidence/delivery-comparison.md` §A3); **not a desktop**: one with more cores decodes faster (unmeasured) |
| *d*_L | *d*_E ÷ 4: level 1 holds a quarter of the samples | **theory**, unmeasured on any device |
| *G* per profile | §1's p10 · p50 · p90 or ranges; hospital Wi-Fi and the wired LAN **assumed** | §1 |
| larger series | 1 GB and 4 GB of `dbts_b1`'s frames (466, 1 862 frames), *v* and *ℓ* as `dbts_b1` | **assumed** shape: no such fixture (LARGE-SERIES-FIND) |

### The crossovers, drawn

`map.py` beside this file computes every number below. On the phone, `dbts_b1`: *G*_V 77, *G*_R 97, *G*\* 357 Mbit/s;
the desktop stand-in: 36, 45, 166. `dbts_a1`, no R: *G*\* 791 on the phone, 368 on the stand-in (derived). One strip
a profile family; `:` marks a crossover, `[ | ]` a profile's p10, p50 and p90 (or its range):

```
Wi-Fi (Mbit/s, log)
                                       10          30           100        300          1000
goodput of one session          -------+-----------+------------+----------+------------+-------
phone, dbts_b1                  ...............V...............:......R......:....R; E > V......
desktop stand-in, dbts_b1       ...........V...........:......R......:........R; E > V..........
phone, dbts_a1 (no R)           ..........................V..........................:....E.....
desktop stand-in, dbts_a1       ......................V......................:........E.........
home, measured                                                                    |]
home, world p10|p50|p90                               [=================|=======]
hospital (assumed)                                      [=======|======]
public (airports' mean)                                       [=|]

Wired (Mbit/s, log)
                                       10          30           100        300          1000
goodput of one session          -------+-----------+------------+----------+------------+-------
phone, dbts_b1                  ...............V...............:......R......:....R; E > V......
desktop stand-in, dbts_b1       ...........V...........:......R......:........R; E > V..........
phone, dbts_a1 (no R)           ..........................V..........................:....E.....
desktop stand-in, dbts_a1       ......................V......................:........E.........
hospital LAN (assumed)                                          [===============|======]

Cellular (Mbit/s, log)
                                       10          30           100        300          1000
goodput of one session          -------+-----------+------------+----------+------------+-------
phone, dbts_b1                  ...............V...............:......R......:....R; E > V......
desktop stand-in, dbts_b1       ...........V...........:......R......:........R; E > V..........
phone, dbts_a1 (no R)           ..........................V..........................:....E.....
desktop stand-in, dbts_a1       ......................V......................:........E.........
LTE, one far stream                 [=============|===========]
5G sub-6, driving                                  [====================|=========]
5G mmWave, 8 streams                           [=====================|======================]
mmWave, Cubic at 0.01 %                      [=|======]
```

Round 2's faster view moved the phone's *G*\* on `dbts_b1` from ~230 Mbit/s (11-22's 75 ms) to ~357 (derived;
the two rounds are on different days, not interleaved).

### The winner at each profile's middle goodput

*T* in seconds, the fastest in bold letters; R is "—" where it does not apply. Phone:

| profile | G low · mid · high | dbts_a1 | dbts_b1 | 1 GB, b1's frames | 4 GB, b1's frames |
| --- | --- | --- | --- | --- | --- |
| home Wi-Fi, measured | 600 · 600 · 600 | V 0.7 · E 0.9 · R — → **V** | V 2.4 · E 1.7 · R 0.4 → **R** | V 22.5 · E 16.2 · R 4.1 → **R** | V 89.7 · E 64.8 · R 16.2 → **R** |
| home Wi-Fi, world | 40 · 218 · 468 | V 0.7 · E 2.5 · R — → **V** | V 2.4 · E 3.9 · R 1.1 → **R** | V 22.5 · E 36.7 · R 9.9 → **R** | V 89.7 · E 146.8 · R 39.8 → **R** |
| hospital Wi-Fi (assumed) | 50 · 100 · 200 | V 0.7 · E 5.4 · R — → **V** | V 2.4 · E 8.6 · R 2.3 → **R** | V 22.5 · E 80.0 · R 21.7 → **R** | V 89.7 · E 320.0 · R 86.7 → **R** |
| wired hospital LAN (assumed) | 100 · 500 · 940 | V 0.7 · E 1.1 · R — → **V** | V 2.4 · E 1.7 · R 0.5 → **R** | V 22.5 · E 16.2 · R 4.3 → **R** | V 89.7 · E 64.8 · R 17.3 → **R** |
| public Wi-Fi | 101 · 101 · 101 | V 0.7 · E 5.4 · R — → **V** | V 2.4 · E 8.5 · R 2.3 → **R** | V 22.5 · E 79.2 · R 21.5 → **R** | V 89.7 · E 316.8 · R 85.9 → **R** |
| 4G/LTE, one far stream | 7 · 27 · 85 | V 1.4 · E 20.1 · R — → **V** | V 6.9 · E 31.8 · R 8.6 → **V** | V 64.0 · E 296.3 · R 80.3 → **V** | V 256.1 · E 1185.2 · R 321.2 → **V** |
| 5G sub-6 | 31 · 218 · 557 | V 0.7 · E 2.5 · R — → **V** | V 2.4 · E 3.9 · R 1.1 → **R** | V 22.5 · E 36.7 · R 9.9 → **R** | V 89.7 · E 146.8 · R 39.8 → **R** |
| 5G mmWave | 20 · 167 · 1467 | V 0.7 · E 3.2 · R — → **V** | V 2.4 · E 5.1 · R 1.4 → **R** | V 22.5 · E 47.9 · R 13.0 → **R** | V 89.7 · E 191.6 · R 51.9 → **R** |

Desktop stand-in:

| profile | G low · mid · high | dbts_a1 | dbts_b1 | 1 GB, b1's frames | 4 GB, b1's frames |
| --- | --- | --- | --- | --- | --- |
| home Wi-Fi, measured | 600 · 600 · 600 | V 1.5 · E 0.9 · R — → **E** | V 5.2 · E 1.4 · R 0.4 → **R** | V 48.3 · E 13.3 · R 3.6 → **R** | V 192.8 · E 53.3 · R 14.5 → **R** |
| home Wi-Fi, world | 40 · 218 · 468 | V 1.5 · E 2.5 · R — → **V** | V 5.2 · E 3.9 · R 1.1 → **R** | V 48.3 · E 36.7 · R 9.9 → **R** | V 192.8 · E 146.8 · R 39.8 → **R** |
| hospital Wi-Fi (assumed) | 50 · 100 · 200 | V 1.5 · E 5.4 · R — → **V** | V 5.2 · E 8.6 · R 2.3 → **R** | V 48.3 · E 80.0 · R 21.7 → **R** | V 192.8 · E 320.0 · R 86.7 → **R** |
| wired hospital LAN (assumed) | 100 · 500 · 940 | V 1.5 · E 1.1 · R — → **E** | V 5.2 · E 1.7 · R 0.5 → **R** | V 48.3 · E 16.0 · R 4.3 → **R** | V 192.8 · E 64.0 · R 17.3 → **R** |
| public Wi-Fi | 101 · 101 · 101 | V 1.5 · E 5.4 · R — → **V** | V 5.2 · E 8.5 · R 2.3 → **R** | V 48.3 · E 79.2 · R 21.5 → **R** | V 192.8 · E 316.8 · R 85.9 → **R** |
| 4G/LTE, one far stream | 7 · 27 · 85 | V 1.5 · E 20.1 · R — → **V** | V 6.9 · E 31.8 · R 8.6 → **V** | V 64.0 · E 296.3 · R 80.3 → **V** | V 256.1 · E 1185.2 · R 321.2 → **V** |
| 5G sub-6 | 31 · 218 · 557 | V 1.5 · E 2.5 · R — → **V** | V 5.2 · E 3.9 · R 1.1 → **R** | V 48.3 · E 36.7 · R 9.9 → **R** | V 192.8 · E 146.8 · R 39.8 → **R** |
| 5G mmWave | 20 · 167 · 1467 | V 1.5 · E 3.2 · R — → **V** | V 5.2 · E 5.1 · R 1.4 → **R** | V 48.3 · E 47.9 · R 13.0 → **R** | V 192.8 · E 191.6 · R 51.9 → **R** |

What the tables say (derived):

* **Wherever R applies and *G* > ~100 Mbit/s (phone) or ~45 (stand-in), R makes the series viewable first**, by
  ×0.17–0.96 of V's time on `dbts_b1`, and it is the only delivery that also ends exact without a second byte. Below
  those lines, V wins by bytes (R at ×1.25 of V's bytes, 0.271 ÷ 0.2161). At every profile's p10 V wins.
* **Where R does not apply, V wins on every profile's middle on the phone**; E wins only above *G*\* (on the stand-in
  on the measured home Wi-Fi and the wired LAN). The 11-22 phone round measured the opposite on `dbts_a1` at ≥ 568
  Mbit/s (E ÷ V 0.771, `phone-decode-route.md` §4): `dbts_a1`'s phone inputs are scaled, so that row is the least
  trusted, and §7 P3 tests it.
* **LTE**: V everywhere, E ×4.6 (`dbts_b1`) to ×14 (`dbts_a1`) slower. **mmWave**: the 8-stream median puts it with home Wi-Fi, but one Cubic
  session at its median loss (0.01 %) and ~56 ms is bounded near 20 Mbit/s (§2), which puts it with LTE: which of the
  two a phone sees is §7 P6.
* **Size does not move a crossover; it decides whether the whole series arrives in time at all.** With *T*_b the
  time a reader gives a whole fill, a delivery fills whole when its *T* ≤ *T*_b, i.e. *B* ≤ *G*·*T*_b ÷ (8 × share)
  on the wire. At 218 Mbit/s and *T*_b = 5 s (an example, not a target): E 136 MB, R 503 MB, V 630 MB of exact
  series (derived, wire only). A 1 GB series misses every one, a 4 GB series by ×8 or more: large series are the
  window's (WINDOW-V0), on every profile.

## 6 · Where a TCP carrier (the WebSocket) should match QUIC (theory, from QUIC-TCP-SOURCES)

From `claude/work-ledger:docs/queue/QUIC-TCP-SOURCES/notes.md` (its verdicts table; sources quoted there, not here):
our session carries every frame on one ordered stream, so a lost packet holds the frames behind it on QUIC exactly
as on TCP; Chrome's WebTransport neither migrates nor resumes; throughput ties below ~500–600 Mbit/s in the
published tests, QUIC up to 45 % slower at 1 Gbit/s on desktops, at ~2× TCP's CPU a byte; the WebSocket is ready in
3 round trips against WebTransport's ~2.1 (measured here); UDP is blocked on 3–5 % of networks (2016 studies).

| profile | predicted | why |
| --- | --- | --- |
| home Wi-Fi, public Wi-Fi, hospital Wi-Fi, 5G sub-6, LTE | **a tie** on *T*; WebTransport first by one round trip at the start | below ~500 Mbit/s; one stream either way, so loss costs both alike with the same controller |
| home Wi-Fi measured (≥ 600), wired LAN at ~940, mmWave's best | **the WebSocket ahead only where the browser's network thread is at a full core**; else a tie | above ~500 Mbit/s; but V and R are decode-bound there (§5), so the carrier binds neither, and E only on the stand-in's `dbts_b1` above 166 |
| any profile under random loss | **a tie** with the same controller; the controller, not the carrier, decides | head-of-line blocking is the same on one stream (one measurement here, a tie at 1 %) |
| a phone moving between Wi-Fi and cellular | **both end the session** | no migration in Chrome's WebTransport (source, in the notes) |
| public or enterprise Wi-Fi that blocks UDP | **only the WebSocket works** | a fallback reason, not a speed one |

So the carrier is predicted to decide no delivery's order on any profile in §1; its one sure cost is a round trip at
the start (+38 ms on LTE's median, +~56 on mmWave's path, derived).

## 7 · Predictions next week's runs test (pre-registered 2026-12-02)

Each is written before any run; a run reports the cell, the fixture and the measured *G* (its first group's bytes ÷
its first to last byte), and a prediction holds within ±15 % of its time or on the stated side of its crossover.

* **P1.** Phone, `dbts_b1`, a link of 100–357 Mbit/s measured (5G sub-6, home Wi-Fi): R < V < E on *T*; R ÷ V
  0.27–0.97 (R's wire against V's decode, from 100 to 357 Mbit/s).
* **P2.** Phone, `dbts_b1`, below 77 Mbit/s (LTE, a weak 5G cell): V < R < E; R ÷ V 1.25 ± 0.15; E ÷ V 4.6 ± 0.7.
* **P3.** Phone, `dbts_a1`, any link below 600 Mbit/s: V < E. A miss (E faster, as on 11-22) means the scaled phone
  inputs are wrong; the next row measures `dbts_a1`'s *d*_V and *d*_E on the phone before any default changes.
* **P4.** A crossover does not move with the series' length: `dbts_b1` against a ≥ 1 GB series of the same frames
  (once LARGE-SERIES-FIND gives one) keeps the delivery order at the same *G*, and *T* scales with *N* ± 15 %.
* **P5.** *d*_L ≤ *d*_E ÷ 3 on the phone (theory says ÷ 4). A miss raises *G*_R and, above *d*_L > 48 ms, R loses its
  decode-bound edge over V.
* **P6.** On 5G mmWave, one session's *G* sits nearer Cubic's loss bound (~20 Mbit/s at 0.01 % and 56 ms) than the
  8-stream median (1 467); so V wins there. A *G* above 357 refutes it.
* **P7.** WebSocket against WebTransport (`?client=ws`, the same controller), any §1 profile below 500 Mbit/s: *T*
  within ±5 %, WebTransport's first picture earlier by one round trip ± 30 %.
* **P8.** The exact frame on request after a silence, V delivered: 1 + ⌈log₂(min(*b*, BDP) ÷ 12 000)⌉ round trips
  plus *b* ÷ *G* plus one HTJ2K decode; a floor, as 11-22's +0.10–0.12 s over prediction says.

## Fixtures and limits

One series' bytes (`dbts_b1`, 50 frames, Q 8 G 8 for the view); one phone's decode (Chrome 157, WebCodecs software,
three decoders, one evening); one fitted link (home Wi-Fi, server on the same router). HTJ2K's phone decode is
unmeasured and assumed at the cloud's ratio; loss reaching the transport, jitter and loaded RTT per profile are not
published for phones; hospital Wi-Fi has no measurement. **Added 2026-12-02 for §5–§7**: the phone's decode is one premium phone's
(round 2 and 11-22, on different days); `dbts_a1`'s phone decode is scaled from the cloud's ratios; the desktop is a
4-core container without a GPU standing in for one; *d*_L is theory; the 1 GB and 4 GB series are `dbts_b1`'s frames
repeated, not fixtures; no ultrasound clip enters §5 (`usb_cine` has no view coded, and its 512 × 512 frames never
shrink by 2); hospital Wi-Fi and the wired LAN are assumed; no profile here is measured on 5G. The other two volumes (`dbts_a1`, `dbts_c1`) have views at
0.07–0.10 of their exact bytes and smaller frames, so their crossovers sit lower; not derived here.

## Sources read 2026-12-02

* M. I. Rochman et al., "A Comprehensive Real-World Evaluation of 5G Improvements over 4G in Low- and Mid-Bands",
  arXiv 2312.00957v2.
* R. A. K. Fezeu et al., "Mid-Band 5G: A Measurement Study in Europe and US", arXiv 2310.11000v1.
* Not read for a number: Ookla's 2025 US 5G medians reached only through press coverage, not the report; not used.

## Sources read 2026-11-14

* RFC 9002 (QUIC loss detection and congestion control) and RFC 9438 (CUBIC), rfc-editor.org text.
* ITU-R M.2410-0 (11/2017), *Minimum requirements related to technical performance for IMT-2020 radio interface(s)*.
* A. Narayanan et al., "A First Look at Commercial 5G Performance on Smartphones", WWW 2020 (arXiv 1909.07532).
* R. Sharma et al., "Measuring the Prevalence of WiFi Bottlenecks in Home Access Networks", arXiv 2311.05499v2.
* E. Walelgne et al., "Factors Affecting Performance of Web Flows in Cellular Networks", IFIP Networking 2018.
* Ookla, "Cellular faster than Wi-Fi in US airports", 2025-12-15.

Reused as read 2026-10-13 in [`link-conditions.md`](link-conditions.md) §Sources: the Ookla tiles and NDT summaries,
Sui (MobiSys 2016), Fezeu (SIGCOMM 2024), Gimenez (VTC 2016), Lauridsen (IEEE Commun. Mag. 2017), FCC OBI No. 5.
Not reached on 2026-11-14: Opensignal's reports and Ofcom's *Mobile Matters* (403), Sui's host (timeout), Fezeu's
host (TLS verification failed), Jiang et al.'s bufferbloat study (connection reset).
