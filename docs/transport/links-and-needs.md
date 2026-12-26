# The links, what this product needs of a controller, and the two put together

*Opened 2026-12-26. Theory and sources only: nothing here was built, run or timed. It extends
[`controllers.md`](controllers.md) (each controller by its specification, and §The links), [`link-conditions.md`](link-conditions.md)
(the published distributions) and [`transport-conclusions.md`](transport-conclusions.md) (what was measured here), and does
not repeat them: a figure already there is pointed to, not copied. Labels as `controllers.md`'s: **(S)** a source's own
statement or figure, quoted or read from its table; **(D)** arithmetic on sourced figures, shown at its point of use;
**(M)** a measurement on file here; **theory** a consequence of a specification that no source here measured.
Corrected in place 2026-12-26 after its review: a handover's duration kept apart from its gap (§1 *LTE and 5G*, §3), the
figures `controllers.md` corrected the same day pointed to, not copied, and the radio's wake split by who sends first.*

## The question, and the answer short

**The question.** The controller's choice may have to be reopened from the ground, whether to use one at all included.
That takes (1) each link as an endpoint sees it, (2) what this product needs, as quantities a controller can be judged by,
and (3) which behaviour of which link threatens which need, what a controller must do there, and which of NewReno, CUBIC,
BBRv1, BBRv3, Copa and Prague does it by its specification; and apart, *is CUBIC a good choice for wireless?*

**The answer, short.**

* **Two behaviours of the links threaten what a controller serves; random loss is only the third.** A **queue deep
  enough to hold half a second or more** that a loss-based controller fills (cellular, the reader's own; Wi-Fi and the
  home router, shared); and a **fall of the rate with no loss** (a 5G-to-4G change, a hand in front of a mmWave panel, a
  handover, a busier cell or Wi-Fi; *restored 2026-12-26*: a handover and Wi-Fi had left this list unnoted, and the threat
  table still lists both). Random loss at IP is rare (`controllers.md` §The links); a **policer** in the path is the one place where
  heavy loss is the common case, 20–28 % on the flows it polices (S). **The radio's sleep after a read** adds a
  promotion of ~260 ms to the first ask after ~11.5 s of quiet on LTE (S, 2012 measurement), but on an ask the reader
  starts no controller sees it: a wake's or a keep-alive's to take off (M, `transport-conclusions.md` §3 *The idle
  radio*); only a send the server starts after a quiet meets it, and the release starts none (§1 *LTE and 5G*). A
  **handover** halts the data for ~0.1 s at most on average, under QUIC's persistent-congestion period except in a long
  tail (§3). (*Corrected 2026-12-26:* this counted the radio's sleep among three threats to the controller.)
* **No controller of the six meets every need by its specification.** The model-based ones (BBRv1, BBRv3, Copa) meet the
  short queue and the loss tail; only Copa's signal sees a fall within a round trip, and only it is exposed to a radio's
  delay noise; none specifies what a reader's quiet does to the radio below it. Prague is CUBIC unless the bottleneck
  marks.
* **CUBIC on wireless:** a fair choice where the bottleneck has a short queue (an AQM, a fair queue) or where the window
  is bounded near the path's BDP, and on a stable Wi-Fi link with congestive loss (M: 9 of 10 pairs, `design.md` T1); a
  poor one behind a cellular per-user buffer with no AQM, under a random-loss tail, and after a fall (§CUBIC on wireless).
* **The least set our controller must have** is five properties (§The least set): a standing queue bounded by its own
  estimate of the path, not by the buffer; a response to an isolated loss no larger than the loss, with a bound for heavy
  loss; pacing; a fall of the rate found in a bounded time without loss; and a validated rate kept across a quiet read,
  sent paced at the first ask. **Three facts only a measurement gives** close it (§Only a measurement).

## Read

Fetched 2026-12-26 by this row; SHA-256, first 12 hex. Those already pinned by `controllers.md` (RFC 3819, 9002, 9330,
9438; draft-ietf-ccwg-bbr-07; Copa; Sprout; Ending the Anomaly) were fetched again and match their pins. For the
correction, Hassan et al., Huang, Flach et al., WireGuard and draft-07 were fetched again the same day and match theirs.

* A. Hassan et al., "Vivisecting Mobility Management in 5G Cellular Networks", SIGCOMM 2022, the authors' copy
  (`0080de099b43`): handovers of LTE, 5G NSA and SA, three US operators, cross-country drives, 2021–2022.
* J. Huang, "Performance and Power Characterization of Cellular Networks and Mobile Application Optimizations", PhD
  dissertation, University of Michigan, 2013 (`a2aa1a745335`): its Table 2.1 and §3.4 are the LTE timers of the MobiSys
  2012 paper by the same group (one US LTE network, 2011–2012). The paper itself was not fetched (404 at two hosts).
* T. Flach et al., "An Internet-Wide Analysis of Traffic Policing", SIGCOMM 2016 (`88ff5f2c3903`): 270 billion packets to
  28 400 client ASes from one content network's servers.
* A. Mishra, M. Shin, W. Arbaugh, "An Empirical Analysis of the IEEE 802.11 MAC Layer Handoff Process", CCR 33(2), 2003
  (`a5d13362cf17`): 802.11b, three networks.
* J. A. Donenfeld, "WireGuard: Next Generation Kernel Network Tunnel", NDSS 2017 (`b4cf398c21d0`).
* RFC 7661 (`ffa18c3a0e8a`), New CWV; RFC 8290 (`2cff1a614876`), FQ-CoDel; RFC 9000 (`f88aae47f8b1`), §14.
* A. Narayanan et al., WWW 2020 (arXiv 1909.07532v3, `11e92780dd48`), for its blockage experiment (§4), beyond what
  `link-conditions.md` took from it.

**Not read**, so not cited as read: Jiang et al., "Tackling Bufferbloat in 3G/4G Networks", IMC 2012 (two hosts, one
404, one reset the connection); the 3GPP MAC and RRC specifications (TS 36.321, 38.321, 38.331) and the 802.11 standard,
so no TTI, HARQ, DRX or aggregation limit is quoted from a standard; 5G's RRC timers (no measurement read; the 2012 LTE
figures stand alone and are marked so). No hospital Wi-Fi measurement exists in what was searched
(`link-conditions.md`); no VPN prevalence figure from a non-vendor source was found.

## 1 · The links, as an endpoint sees them

The cells below add to `link-conditions.md` §Link profiles (rate, idle and loaded RTT, residual loss, by percentile) and
`controllers.md` §The links (why the radio's retransmission makes random loss rare and the queue deep). Each line is
**what the endpoint sees**: the rate and how fast it changes; the round trip and its jitter; congestive and other loss;
the queue's depth and whose it is; how common the link is among our readers.

### Home Wi-Fi

* **Rate and its change.** Median 218 Mbit/s for a phone on Wi-Fi or Ethernet, p10 40 (S, `link-conditions.md`, Ookla
  2026 Q3). The Wi-Fi hop, not the access line, is the bottleneck ~100 % of the time above 800 Mbit/s plans, and 156
  against 266 Mbit/s at 200–400 plans (S, Sharma et al., 2021–2023). It changes with the home's other stations: every
  station that transmits shares the airtime, and a slow one takes more of it ("the 802.11 performance anomaly", S, Ending
  the Anomaly §2.2). How fast: not known from a source here.
* **Round trip and jitter.** Idle 5 · 10 · 26 ms, loaded 116 · 251 · 526 (S, `link-conditions.md`). The jitter is the
  aggregation's: a station sends a burst of packets in one transmission, so ACKs return in bursts; BBRv3 names it ("batching
  and slotting at shared-medium L2 hops (wifi, cellular, DOCSIS)", S, draft-07 §5.5.9) and adds `extra_acked` to its window
  for it. Its size on a home link: not known from a source here.
* **Loss.** Congestive at the driver's or the router's queue; the 802.11 MAC retransmits below IP (RFC 3819 §8.1, S).
  Measured here on the phone's home Wi-Fi: the loss was congestive (M, `design.md` T1).
* **Queue.** In the driver, below the qdisc, and "needed to build aggregates"; a TCP download added "several hundred
  milliseconds" to a ping on stock Linux (S, Ending the Anomaly §2.1). **Shared** with the home's other stations and flows.
* **Prevalence.** A phone's most common link where Wi-Fi exists (theory; the owner's mobile-first rule; READERS-DEVICES not
  confirmed). For a reader at home, likely the common case.

### Hospital Wi-Fi

* **Everything:** no independent measurement found (`link-conditions.md`). The closest is a campus network of 47 000
  devices: the Wi-Fi hop's own latency p50 ~3 ms, p90 ~20, p99 ~250 (S, Sui et al., MobiSys 2016). By design an
  enterprise network has many access points, so a reader walking **roams**: the station scans, re-authenticates and
  reassociates. The 2003 measurement found the scan ("probe") "the primary contributor", the latency "significant enough
  to affect the quality of service", and "variations in the latency from one handoff to another" (S, Mishra et al., 802.11b
  hardware; old, and fast-roaming amendments since then were not read). A roam is a gap with packets held or lost, then the
  same or a different rate. **Not known:** its length on today's hardware, the queue depth of enterprise access points,
  how many readers read while walking.

### LTE and 5G

* **Rate and its change.** Median 103 Mbit/s, p10 18 (S, `link-conditions.md`). It changes **fast and far**: "may vary by
  two orders of magnitude within seconds" (S, Sprout §2.1, 2012 traces). The cell's resource blocks are split among its
  active users: a second user halved one's PHY rate, 595 → 284 Mbit/s (S, Fezeu et al., in `link-conditions.md`). A **change
  between 5G and 4G** is a step: mmWave 5G 1 467 Mbit/s against 4G's 167 at the same place (S, Narayanan et al.), a fall of
  ~8.8× (D: 1 467 ÷ 167); a hand or a body in the line of sight "trigger[s] 5G-to-4G handoffs ... and lead[s] to
  significant performance degradation", where 4G shows none (S, §4). Handovers cost "sometimes ... a ∼2Gbps drop in
  throughput" on mmWave (S, Hassan et al. §4, §6.2).
* **Handover.** Its **duration, preparation included**: average 76 ms for LTE, 167 ms for 5G NSA, 110 ms for SA, with
  high variation (S, Hassan et al. §5.2). The source splits it into "(i) preparation stage (𝑇1) during which the carrier
  decides a new cell for HO, and (ii) execution stage (𝑇2) in which the actual HO is performed and the UE connects to a new
  cell"; 𝑇1 "accounts for 41% of the overall HO duration in NSA 5G", and "a long 𝑇1 duration causes the UE to stay in
  worse network conditions for a prolonged time" (S, §5.2): on the old cell, still carrying data (theory, from that
  sentence). In 𝑇2, "∼59% of the overall HO duration in NSA 5G", "the data plane operations are completely halted", and
  in NSA "5G HOs do not affect 4G/LTE data plane" (S, §5.2 and its footnote 1). So **the data's gap** is about 𝑇2: ~99 ms
  on an average NSA 5G handover, on its 5G leg only (D: 0.59 × 167). The source gives the gap against LTE only as a ratio,
  "a longer dataplane interruption time (1.4× longer than 4G)" (S, §1), and §5.2 a range: "NSA 5G leads to a higher 𝑇2
  that is 1.4-5.4× compared to LTE", "mmWave band incurs 42∼45 % larger 𝑇2 time than low-band" (S). Over LTE's own gap
  of 24–40 ms (`link-conditions.md`) the 1.4× gives ~34–56 ms and the 5.4× ~130–216 ms for NSA 5G (D, two studies mixed;
  *corrected 2026-12-26*: the 34–56 ms was labelled LTE's, and §5.2's range was left out). The average, ~99 ms, is the
  bound used below; the 5.4× end straddles the 156 ms floor, so the long tail may be a class of handovers (an operator,
  a band) rather than a rare one (D). (*Corrected 2026-12-26:*
  this gave the 76–167 ms durations as the gap.) One every 0.6 km on LTE, 0.4 km on NSA, 0.9 km on SA, 0.13 km on mmWave (S, §5.1). For a walking reader (1.4 m/s) that is one
  every ~4.8 minutes on NSA; driving at 50 km/h, one every ~29 s (D: 400 m ÷ 1.4 m/s = 286 s; 400 m ÷ 13.9 m/s = 29 s).
  In NSA's dual mode the 4G leg carries on and the median RTT changes 1–4 % during a 5G handover; in 5G-only mode the RTT
  "can inflate by up to 37-58% in the median case" (S, §4, under BBR, "Cubic also behaves in a similar" way).
* **Idle to active.** LTE leaves the connected state after `Ttail` ≈ 11.5 s of quiet (11.576 s measured), and the next
  packet pays a **promotion of ~260 ms**; inside the connected state the radio sleeps in DRX after 100 ms of quiet, with a
  short cycle of 20 ms and a long one of 40 ms (S, Huang 2013, Table 2.1 and §3.4, one US LTE network, 2011–2012). So the
  first ask after a read of more than ~11.5 s waits ~260 ms before its first byte moves, and one after 0.1–11.5 s up to a
  DRX cycle (D: a 250 kB ask at the cellular median, 45 ms on an awake radio, becomes ~305 ms; the 2.1 MB frame, 189 →
  ~449). 5G's timers: not known from a source here.
* **Whose sample the wake inflates: who sends first.** On an ask the reader starts, the promotion holds the ask before
  it leaves the phone: "The hold delays the client's ask, so the inflated round-trip sample lands on the client; the
  server, which sends the frame, takes none", and "a wake sent L ahead takes L off it, and a keep-alive at ≤ S keeps it
  off the ask" (M, `transport-conclusions.md` §3 *The idle radio*, a relay's emulation of one radio's idle state,
  2026-10-01). That case is a wake's or a keep-alive's, not a controller's. A send the **server** starts after the quiet
  finds the radio in RRC IDLE, where it "periodically wakes up to check paging messages" (S, Huang §1.4, said of UMTS;
  "LTE supports DRX for both RRC CONNECTED and RRC IDLE modes"), on an "RRC IDLE DRX cycle" of 1.28 s (S, Table 2.1),
  and the packet promotes it ("receives/sends one packet, regardless of the packet size, a state promotion from RRC IDLE
  to RRC CONNECTED occurs", S, §2.2): up to ~1.54 s before it lands (theory, D: 1.28 + 0.26), and that round trip's
  sample is the server's controller's (theory). **Our server starts no send after a quiet**: every frame answers an ask
  (`../WIRE.md` §An ask during a fill). The one that would is the server keep-alive, built and off by default
  ([`../adr/transport-idle-sessions.md`](../adr/transport-idle-sessions.md), proposed at 20 s, past `Ttail`): its
  acknowledgement would carry the paged round trip into the server's smoothed RTT and its variation, not into a
  minimum-RTT filter, whose minimum it cannot lower (theory, RFC 9002 §5).
* **Round trip and jitter.** Idle 17 · 26 · 52 ms, loaded 405 · 825 · 1 879 (S, `link-conditions.md`). The scheduler
  serves users in turn and retransmits in the radio, so the delay of a packet moves with the channel even with no queue
  ("When the link layer retransmits ... the link latency momentarily increases", RFC 3819 §8.1, S). Its size per packet:
  not known from a source read here.
* **Loss.** Residual mostly ≤ 0.1 %, tails near 1 % (S, `controllers.md` §The links). Congestive loss at the overflow of
  the per-user buffer, which is deep. A **weak signal** means more radio retransmission, so more delay and a lower rate
  first, and residual loss in the tail (theory from RFC 3819 §8.1; the mmWave p99 of 1.2 % is a measured tail).
* **Queue.** Deep and **the reader's own**: the scheduler "prefer[s] to have packets waiting", by "deep packet queues";
  "the impact of other users on delay is muted" (S, Sprout §1, §2.1). Measured by others under a saturating test: 0.7–0.8 s
  loaded RTT at the cellular median (S).
* **Prevalence.** The phone's link away from Wi-Fi; a reader at a bedside or on call (theory). Share: not known.

### Wired access

* **Rate.** The access line's plan; one TCP stream to an off-net server, country medians 27–85 Mbit/s (S, M-Lab NDT,
  `link-conditions.md`). It changes little (theory: no radio).
* **Round trip and jitter.** Idle ISP medians 7–34 ms; "significantly higher" under load, most for DSL (S, FCC MBA 2022).
  Jitter: not known from a source here.
* **Loss.** ≥ 1 % at the peak hour for 0–4 % of subscribers (S, FCC MBA); otherwise the buffer's overflow.
* **Queue.** The modem's or the router's, **shared** by the household (theory; "DSL modem drivers" are among those that
  queue below the qdisc, S, Ending the Anomaly §2.1).
* **Prevalence.** A reading-room workstation's link; behind the hospital's own network (theory). Phones reach it through
  Wi-Fi.

### A VPN or a policer in the way

* **A VPN** adds a header to every packet and may add its own queue. WireGuard's example interface has an MTU of 1 420 on a
  1 500 link (S, the paper §4). Its transport data message has "exactly 16 bytes of header fields", the inner packet "zero
  padded" to a multiple of 16 that "should never increase the UDP packet size beyond the maximum transmission unit length",
  and the AEAD's "Poly1305 authentication tag" of 16 B (S, §5.4.6 and §5.4): 32–47 B a packet, plus UDP's 8 and IP's 20
  or 40. Per packet, a full 1 420 B one goes out as 1 480 B over IPv4 and 1 500 B over IPv6, 1.042× and 1.056× (D);
  a small one costs more, a 100 B one 1.72× over IPv4 (D: 112 + 32 + 8 + 20 = 172). (*Corrected 2026-12-26:* this gave
  1.056× for every byte, the IPv6 full-packet case.) A 1 452 B QUIC packet
  (`controllers.md` §The specifications) does not fit, and the sender must find a smaller size, QUIC's floor being 1 200 B
  ("the smallest allowed maximum datagram size of 1200 bytes", S, RFC 9000 §14). "Some VPN protocols, where the
  encryption processing can require a separate layer of queueing" (S, Ending the Anomaly §2.1). A VPN that carries
  packets over TCP turns the path's loss into delay, retransmitted by the tunnel (theory). A VPN that drops UDP leaves only
  the WebSocket (`design.md` §Decided). Prevalence among readers: not known (a hospital's remote access is the likely case,
  theory).
* **A policer** drops what exceeds a token rate, with no queue. Two bases: "up to 7% of connections are identified to be
  policed", depending on region (S, the abstract), which Table 2 counts as "% segments policed among lossy segments (≥ 15
  losses ...)", 2.0–6.8 % by region, and 0.2–1.4 % "overall"; "we detected policing in only 1% of samples overall" (S,
  §1). Loss on policed segments 20.4–28.2 % by region against 1.0–4.1 % on unpoliced ones (S, Table 2). Pacing cut a
  policed flow's loss "from 5.2% to 1.3%" in their lab, and turning it on at servers "consistently caused loss rates to
  drop by 10 – 20%", a relative drop (S, §5, Table 7's base against paced columns);
  a slow start in loss recovery sends "at twice the policed rate" so that "50% of the retransmissions are dropped" (S, §5).
  A policer is the one link here whose **loss is heavy and is the signal** (theory). A mobile ISP is among the five most
  policed (S, Table 4); their share now: not known.

### The server's own uplink, shared by many readers

* **What it is.** Every session of one series server leaves through the same interface and its queue. When the sum of
  the readers' rates exceeds it, **the bottleneck is ours**, before any reader's link (theory). Example: 50 readers each on
  a median cellular link (103 Mbit/s) ask 5.15 Gbit/s of a 1 Gbit/s uplink (D: 50 × 103).
* **Queue and whose it is.** Ours, and shared by every session. A FIFO there makes one session's ask wait behind every
  other session's fill; a per-flow fair queue, as FQ-CoDel's flow queueing, keeps each session's queue its own and holds
  each to a delay target whose "default ... is 5 ms" (S, RFC 8290 §5.2.2). Which queue the deployment's host has: the deployment's, and
  not stated here.
* **Rate, round trip, loss.** Constant rate; no radio; loss only at its overflow (theory).
* **How common.** Every session, once the server is busy (theory); fills per core are measured at
  `transport-conclusions.md` §4 *Many fills at once* (M, loopback, no link).

## 2 · What we need, in order, each as a quantity

Fixtures (`controllers.md` §Our traffic, from `evidence/sent-bytes.md` §8): the opening fill 34.3 MB; a jump's exact frame
2.1 MB; a small ask 250 kB; a scroll step one frame each ~0.1 s (`../server/session-cost.md` §1). Every ask is ranked above
the fill (`design.md` §Rules), so an ask waits for the link's queue, not the server's.

| # | need | the quantity a controller is judged by | what sets it |
| --- | --- | --- | --- |
| N1 | a jump overtaken soon | **the standing queue at the bottleneck, in ms**, in steady state and in the seconds after a fall of the rate; an ask's wait is that plus its bytes ÷ the rate plus one RTT | the controller's target in flight against the path's BDP |
| N2 | the fill's time | **the fill's time ÷ (bytes ÷ the link's rate)**, ≥ 1, at the link's loss rate | the climb from a start, and the rate kept under loss |
| N3 | steady scroll | **the share of steps whose frame lands before the next step**, while the sender is application-limited | the rate kept across the gaps of an app-limited flow; no cut taken on a small flight |
| N4 | restart after a pause | **the first ask's time after a quiet of 1 s, 12 s and 60 s, ÷ the same ask on a warm session** | the window or rate kept through the quiet, and how the first flight is sent |
| N5 | few bytes wasted | **bytes sent ÷ bytes needed** (1.00× ideal), retransmissions included | what the controller overflows: the buffer, a policer |
| N6 | fair to the reader's other traffic | **the share beside one CUBIC flow on the same bottleneck**, and **the queue it adds to the neighbour, in ms** | its response to loss and to delay |
| N7 | many sessions at the server | **sessions per core** at the link's rate, and **one session's ask wait at a shared uplink**, in ms, as N grows | its per-packet cost and the queue it stands at our own uplink |

*Most of our time is idle* (the owner): N4 is not a corner case. The share of a session spent in reads: not measured here.

## 3 · Both together

### Which behaviour threatens which need

| behaviour of the link | threatens | what a controller must do there |
| --- | --- | --- |
| **a deep buffer, no AQM** (cellular, the reader's own; the home router) | N1, N6 | keep in flight near the BDP, by its own estimate, not until loss |
| **a fall of the rate, no loss** (5G → 4G ~8.8×, blockage, handover, a busier cell) | N1, N3 | notice from the delivery rate or the delay, within a bounded time, and cut in flight to the new BDP |
| **a rise of the rate** (4G → 5G, a cell emptying) | N2 | probe up within seconds, not one packet a round trip |
| **random loss under ~1 %** (a radio's residual, a weak signal) | N2, N5 | not halve on it: lose in rate what is lost, not more |
| **a policer** (heavy loss, no queue) | N5, N2, N6 | pace, and treat loss over a bound as the signal (no delay signal exists there) |
| **jitter and ACK aggregation** (Wi-Fi bursts, the scheduler, HARQ) | N1 (a misread queue), N2 | read the rate over a window, not one ACK; not take jitter as a queue |
| **the radio's sleep** (DRX, a ~260 ms promotion after ~11.5 s) | N4, N3 | keep the rate through the quiet; the ask's wake is not the controller's to see (§1); a send the server starts after a quiet: not take the paged sample as congestion |
| **a handover, a roam** (the data halted ~99 ms at most on average, of a 76–167 ms duration; a roam's: not known) | N1, N4 | not collapse on a gap with its packets late or lost; resume at the rate unless the path is new |
| **a shared server uplink** | N7, N1 | pace each session; rely on a per-flow queue below it; stand no queue of its own there |
| **a VPN** (overhead, its own queue, maybe TCP) | N5, N1 | find the path's packet size; nothing else a controller can see (theory) |

**A gap and persistent congestion** (theory, RFC 9002 §7.6). QUIC declares persistent congestion after
`(smoothed_rtt + max(4*rttvar, kGranularity) + max_ack_delay) * kPersistentCongestionThreshold` of losses (S, threshold 3);
on an awake cellular median (26 ms) with max_ack_delay's default 25 ms that is **156–309 ms** (D: rttvar from ~0 to
26 ÷ 2, (26 + 1 + 25) × 3 and (26 + 52 + 25) × 3). The data's gap in a handover, ~99 ms on an average NSA 5G handover (~34–56 ms by the 1.4× route) and
LTE's own 24–40 ms (§1, D), is under its 156 ms floor: **by the sources read, an average handover does not reach persistent
congestion**. Only a long tail of handovers may, one whose halt runs past the period ("occasionally > 100 ms" on LTE,
Gimenez, in `link-conditions.md`) at a small rttvar with its packets lost, not held; there NewReno and CUBIC would return
to the 2-packet minimum (§7.6.2). Under a loaded RTT of ~0.8 s the period is 2.48 s (D: (800 + 1 + 25) × 3, rttvar 0),
and a handover's gap does not reach it. Whether a handover's packets are held or dropped: not known from a source here.
The BBR drafts' and Copa's response to persistent congestion was not read for this page. (*Corrected 2026-12-26:* this
put a 167 ms NSA handover inside the period, its duration read as its gap, and gave ≥ 2.5 s.)

### What each controller does there, by its specification

Each cell rests on `controllers.md` §The specifications, whose queue and loss figures are pointed to, not copied (a cell's "§… there" is that page's); what is
new here is the policer, the radio's sleep, the handover gap and the shared uplink. All theory unless marked.
(*Corrected 2026-12-26:* the deep-buffer, random-loss and jitter cells copied figures `controllers.md` has since corrected.)

| behaviour | NewReno | CUBIC (+HyStart++) | BBRv1 | BBRv3 | Copa | Prague |
| --- | --- | --- | --- | --- | --- | --- |
| deep buffer | fills it to the buffer's top (§NewReno there) | CSS's queue during a fill, the buffer's top once its window gets there (§CUBIC there) | up to 1 BDP when the window binds (§BBRv1 there) | ~0 between probes (§BBRv3 there) | a few ms at most (§Copa there) | CUBIC's, unless the queue marks L4S |
| fall, no loss | fills, then halves at overflow | "reduces more slowly than Reno" (§5.9) | old rate ~10 rounds | old rate 2–6 s | `dq` rises: cut within a round trip | CUBIC's |
| rise | 1 packet a round | convex, faster than Reno (§5.9) | 5/4 a cycle | at each UP, every 2–3 s | `v` doubles | CUBIC's |
| random loss < 1 % | collapses (§Our traffic there) | = NewReno at our RTTs (§CUBIC there) | ignores it | gives up the loss, its 2 % bound checked per ACK in REFILL and UP (§BBRv3 there) | ignores it | CUBIC's |
| a policer | sawtooth at the token rate; drops on each climb | as NewReno, cut 0.7 | sends past the token rate, blind to the drops: heavy loss (theory) | the draft's stated goal, not a result: its test procedure A.17's step "4. Ensure BBR eventually reaches a stable operating point that conforms to the token rate without excessive continuous packet loss" (S) | no queue, so no `dq`: climbs into the drops, loss not a signal (theory) | CUBIC's |
| jitter, aggregation | nothing (no delay signal) | HyStart++ compares each round's minimum, so one sample's jitter does not end slow start; CSS for an early exit (§CUBIC there) | max filter over 10 rounds | `extra_acked` added to the window (S, §5.5.9) | its one weak signal: a noisy RTT reads as a queue or a competitor | CUBIC's |
| the radio's sleep, then an ask | window kept (§7.8); a restart is a MAY | kept; ours restarts (`cubic-restart`) | rate kept, no ProbeRTT on idle restart | as v1 (S, §5.3.4.2) | not specified | CUBIC's |
| a handover gap | persistent congestion possible (above) | as NewReno | model kept; ProbeRTT not triggered by a path change | "initiating a ProbeRTT immediately could conceivably speed up the convergence" (S, §5.3.4.2): proposed, not specified | `RTTmin` kept 10 s: a longer new path reads as a queue (theory) | CUBIC's |
| shared server uplink | fills our own queue | fills it | paces; ≤ 2 BDP each | paces; bounded | paces at its target | CUBIC's |
| pacing | QUIC's "SHOULD pace" (RFC 9002 §7.7), at a rate from cwnd ÷ RTT: a full window paced into the buffer | as NewReno | at its rate estimate | at its rate estimate | at 2·cwnd ÷ RTTstanding (S, §2.1) | not read |

### CUBIC on wireless

**Where it is a good choice.**

* On Wi-Fi with **congestive loss and a rate that holds**, the case measured here: `cubic-restart` faster in 9 of 10 pairs
  on the phone's home Wi-Fi (M, `design.md` T1). Its climb after a rise is "more quickly than Reno" (S, RFC 9438 §5.9).
* Where the bottleneck has **a short queue**: "CoDel dramatically reduces the delay incurred by Cubic, at little cost to
  throughput"; over eight emulated cellular traces the average 95 % end-to-end delay was 25 s for CUBIC on the emulator's
  own queue and 0.50 s over CoDel, against Sprout's 0.32 s (S, Sprout §5 and its first table, 2012 traces). With a short
  queue, the queue is the AQM's target (5 ms for FQ-CoDel, S), and a loss becomes a real signal again.
* At **our own uplink behind a per-flow queue**: each session's CUBIC fills only its own queue there (theory).
* Beside **other CUBIC traffic**: it is the reference others are fair to (N6).

**Where it is not.**

* **Behind a cellular per-user buffer with no AQM**: it stands CSS's queue during a fill and the buffer's top once its
  window gets there, so N1 fails: a jump waits behind that queue (`controllers.md` §CUBIC and §Our traffic, the jump rows).
* **Under a random-loss tail**: the opening fill takes several times the line rate's time, where BBR and Copa keep to it
  (`controllers.md` §Our traffic, the random-loss row): N2 fails.
* **After a fall**: it "reduces more slowly than Reno" (S, §5.9), and with no loss it does not reduce at all until the
  buffer overflows (theory).
* **An application-limited flow**: a loss in a small flight cuts the window "to a much lower value than necessary" (S,
  §4.6): our scroll (N3).
* **Behind a policer**: a sawtooth into the drops, each climb a burst of losses (N5; Flach et al.'s slow-start-in-recovery
  doubling, S).

**What a short queue or a bound on the window would change.**

* **A short queue at the bottleneck** (an AQM there): N1 and N6 are met by the network, not the controller, and CUBIC's
  standing queue becomes the target, ~5 ms. N2 under random loss is unchanged (the loss still halves it), and a radio's
  rate swings now cost throughput, not delay. The reader's radio queue is the operator's, so this is not ours to set
  (theory); our own uplink's queue is (`§1, The server's own uplink`).
* **A bound on the window** (in flight ≤ k × the path's BDP, by the sender's own estimate): the standing queue is at most
  (k − 1) RTTs of the base path. With k = 1.25 at the cellular median that is 6.5 ms (D: 0.25 × 26 ms). After a ×4 fall the
  old bound is 5 new BDPs: 419 kB drain in 130 ms at 25.75 Mbit/s, a queue of ~104 ms until the estimate follows (D:
  1.25 × 335 kB ÷ 3.22 MB/s − 26 ms). The bound needs a rate estimate, which is BBR's model; CUBIC bounded so is no longer
  CUBIC by its specification but a hybrid. The release's own cap on in flight is above every link's buffer here, so it
  bounds nothing (`controllers.md` §The specifications; *corrected 2026-12-26:* this gave a stream's credit as the bound).
  A bounded BBR was measured and retired here (M, `transport-conclusions.md` §1 *A bounded
  BBR, retired*): the lesson applies to any bound read from a noisy estimate.

### The least set

What a controller must do for the needs on these links, the fewest properties, each with the need it serves:

1. **A standing queue bounded by its own estimate of the path, not by the buffer** (N1, N6, N7): in flight near the BDP
   between probes. Meets it by specification: BBRv1 (≤ 1 BDP), BBRv3, Copa. Not: NewReno, CUBIC, Prague without L4S.
2. **A response to an isolated loss no larger than the loss, and a bound beyond which loss is the signal** (N2, N5, N6):
   BBRv3 (its loss bound, `controllers.md` §BBRv3), and Copa for the first half only; BBRv1 has no bound (a policer's heavy loss); the loss-based ones
   fail the first half.
3. **Pacing at the path's rate** (N5 behind a policer, N7 at our uplink, aggregation): BBRv1, BBRv3 and Copa pace at their
   estimate; in QUIC NewReno and CUBIC are paced too (a SHOULD), but at cwnd ÷ RTT, which is the path's rate only when the
   window is.
4. **A fall of the rate found in bounded time without loss** (N1, N3): Copa within a round trip; BBRv3 in 2–6 s, BBRv1 in 10
   rounds (theory); the loss-based ones only at the buffer's overflow.
5. **A validated rate kept through a quiet read, sent paced at the first ask** (N4, N3): BBRv1 and v3 keep the rate and
   skip ProbeRTT; RFC 7661 keeps a window "non-validated" for at most "five minutes" (S); Copa specifies nothing after a
   silence. The ask's wake is not in it: no controller sees it (§1). Were the server to send first after a quiet (a
   keep-alive), the paged sample would be the server's, and the property would add: no reading of it as congestion.
   (*Corrected 2026-12-26:* this asked of every controller no reading of the radio's wake as congestion.)

No specification of the six has all five: BBRv3 lacks a fast answer to 4; Copa lacks 5 and has its jitter risk on 4's
signal; BBRv1 lacks the bound in 2.

### Only a measurement

Three facts settle what theory leaves open, each on a phone's real link and read at the server (round-trip and delivery
samples, losses, the quiet between asks):

1. **The loss mix**: random against overflow, and its rate per round trip (decides property 2's weight, and whether the
   loss-based family can stay). Already asked by T1.
2. **How often, how far and how long the rate falls during a read, and how deep the buffer is behind it** (decides
   property 4: whether BBRv3's 2–6 s is a cost a reader sees, or Copa's round trip is worth its risk).
3. **A real radio's delay noise when the sender is application-limited** (decides whether Copa's signal and BBR's
   minimum-RTT filter hold). The wake after a quiet is measured apart, on the client, by its own question
   (`design.md` §Open, *The idle radio and keep-alive*): what N4 costs on LTE and 5G now, not in 2012, and what a wake
   or a keep-alive takes off it.

## What this changes

Nothing in the product. It gives CONTROLLER-DECISION its frame: each option against each need (§2) on each kind of link
(§1), and the five properties as the test. `design.md`'s T1 line gains the policer as the case the earlier pages left
out, the radio's sleep as a wake's rather than a controller's, and the three facts above as what decides it.

## For the owner, in plain words

A controller decides how fast the server sends; it never sees the network, only what comes back. To choose one, you need
to know what the networks between our server and a reader actually do, and what our reader needs from them.

**What the networks do.** On a phone's mobile link the speed changes all the time and sometimes by a lot: switching from
5G to 4G, or a hand over the phone on the fastest 5G, can make it about nine times slower in an instant. The tower keeps
a deep queue of packets for each phone, so sending too fast does not lose packets; it just makes them wait, often half a
second or more. After about eleven seconds of quiet the phone's radio goes to sleep, and the next request waits about a
quarter of a second for it to wake (measured on an LTE network in 2012; newer networks were not found measured). That
wait happens on the phone before the request leaves, so the server's sender never sees it: waking the radio a moment
early, or a regular keep-alive, takes it away; the choice of controller does not. Moving between towers takes about a
tenth to a sixth of a second, but data stops for only part of it, about a tenth of a second at most on average: too
short, by the published figures, for the sender to give up its speed, except in rare long cases. Home Wi-Fi is faster and shares its queue with everyone
in the house; hospital Wi-Fi has never been measured publicly, and moving between its access points causes gaps. Some
networks have a "policer" that simply throws away whatever exceeds a set speed: there, a fifth of the packets of the
flows it catches are lost. And when many readers use one server, the server's own connection becomes the bottleneck, and
its queue is ours.

**What our reader needs.** In order: a jump to another frame must not wait behind a queue; the opening download should run
near the link's speed; scrolling should keep up; the first request after a long look at one image should be quick (and
that is most of the time); few bytes should be wasted on a paid data plan; we should not crowd out the reader's other
traffic; one server should carry many readers. Each of these is a number a controller can be scored on.

**Putting them together.** The worst threats to the controller are the deep queue (it delays jumps) and the sudden
slowdown that loses no packet (nothing warns the sender). The radio's sleep slows the first request after a pause, but
that is the wake's to fix, not the controller's. Random packet loss,
the usual worry, is rare on these links, except behind a policer. CUBIC, the internet's default, is a reasonable choice on
a steady Wi-Fi link and wherever the network keeps its queues short, but on a mobile link it fills the phone's queue and
reacts slowly to a slowdown. None of the six controllers does everything we need: BBRv3 keeps the queue short and shrugs
off random loss but takes two to six seconds to notice a slowdown; Copa notices at once but can be fooled by a radio's
jitter and says nothing about pauses. So the answer is a short list of five properties our controller must have, and three
things to measure on a real phone that decide which controller comes closest: how much loss is random, how often and how
far the speed falls, and how noisy a real radio's delay is when we send little.
