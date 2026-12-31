# Link conditions, measured by others

*Queue row 162, LINKREAL, 2026-10-13. Research only: nothing here was timed on this repository's rig. The numbers are
other people's measurements, read from pinned copies, plus two summaries of open datasets run here
([`../../lab/link-conditions/`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/link-conditions/README.md)).
Audited 2026-12-31 (§Audited): the pins and summaries reproduce; the tails, the pairings and the rate's scope are
corrected in place below.*

**The question.** The target's 5–50 Mbit/s and 30–150 ms ([`transport-conclusions.md`](transport-conclusions.md), The
target; [`../native/quic.md`](../native/quic.md) §7) were set as an assumption. What do real links measure?

**The answer, short.** The band is the **slow tail**, not the typical link. A phone on cellular measures a median of
~100 Mbit/s down (p10 18, p90 309, *corrected 2026-12-31:* means of ~610 m tiles, whose p10 overstates a reader's: per test it lies between 4 and 18) to a nearby test server with many connections, and a phone on Wi-Fi ~220 (p10 40); one TCP stream to an
off-net server, which is closer to one session to a cloud PACS, measures 27–85 Mbit/s at the country median and 7–26
at the lower quartile. Idle round trips to a nearby server are 16–55 ms on cellular (p10–p90) and 5–26 on Wi-Fi; to a
cloud region add the path: a wired minimum under 10 ms where the country has a region, 10–40 ms in most others. **Under load the round trip is not 30–150 ms but
0.7–0.8 s at the median on cellular (p90 1.8–2.3 s) and 0.2–0.3 s on Wi-Fi** — bufferbloat dominates what a saturating
fill sees. Residual loss is mostly ≤ 0.1 %, with tails near 1 %; the 1–5 % cells measured here are rare tails, not
the common case. **The band is replaced** (§What it means).

**How a number is sourced.** Each carries its source at its point of use; (D) marks arithmetic on sourced numbers, (M)
a summary computed here from an open dataset by the named script. Every fetch is pinned by SHA-256 in
[`SHA256SUMS`](https://github.com/dary-dc/wt-pacs/tree/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/link-conditions/SHA256SUMS), its URL in [`sources.tsv`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/link-conditions/sources.tsv).

**Recordings to replay.** Open traces of LTE and 5G, on the move and still, chosen for the relay and checked against it:
[`evidence/links-from-recordings.md`](evidence/links-from-recordings.md) (2026-12-26); no open recording of busy Wi-Fi was found.

---

## Link profiles

Down/up are the client's download and upload. p10 · p50 · p90 unless marked; "Q25–Q75" is a quartile range.

| link | rate down | rate up | idle RTT | RTT under load | loss | variation | source, where, when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Cellular, phone** (all generations) | 18 · 103 · 309 Mbit/s (world); 29 · 212 · 625 (US); 19 · 115 · 342 (Europe); per test the p10 is 4.4–18 (§Audited) | 4.3 · 19 · 43 (world); 2.2 · 19 · 61 (US) | 17 · 26 · 52 ms (world); 17 · 27 · 55 (US) | down phase 405 · 825 · 1 879 ms (world); 432 · 745 · 1 765 (US); 354 · 742 · 1 801 (Europe) | — | 11 % of tests in tiles under 20 Mbit/s, 28 % under 50 (world); 7 % and 16 % (US) | Ookla open tiles, 2026 Q3 (M) |
| **Wi-Fi or wired, phone** (Ookla's "fixed") | 40 · 218 · 468 (world); 135 · 387 · 618 (US); 63 · 265 · 474 (Europe); per test the p10 is 9.5–40 (§Audited) | 20 · 116 · 303 (world) | 5 · 10 · 26 ms (world) | down phase 116 · 251 · 526 ms (world); 80 · 205 · 486 (US) | — | 4.5 % of tests in tiles under 20 Mbit/s, 12 % under 50 (world) | Ookla open tiles, 2026 Q3 (M) |
| **Cellular, the slowest and the fastest tenth of tiles** (a p10 rate and a p90 RTT are not one link) | medians 10.1 and 412 | — | 36 (p90 85) and 20 (p90 38) ms | medians 1 800 and 529 ms | — | — | Ookla open tiles, 2026 Q3 (M), added 2026-12-31 |
| **Cellular, Spain · South America · Mexico, Central America and the Caribbean** (boxes) | 17 · 133 · 376 · 19 · 117 · 356 · 11.5 · 52 · 175 | — | 17 · 31 · 65 · 16 · 26 · 50 · 17 · 31 · 65 ms | medians 820 · 889 · 1 063 ms | — | 26 %, 26 %, 48 % of tests in tiles under 50 Mbit/s | Ookla open tiles, 2026 Q3 (M), added 2026-12-31 |
| **Wi-Fi, Spain · South America · Mexico's box** | 109 · 328 · 514 · 115 · 288 · 398 · 57 · 170 · 257 | — | medians 9 · 7 · 9 ms | medians 236 · 233 · 309 ms | — | — | Ookla open tiles, 2026 Q3 (M), added 2026-12-31 |
| **One TCP stream, any access** (NDT) | country medians 27 (IN) · 38 (BR) · 46 (DE) · 53 (ES) · 54 (GB) · 85 (US); Q25 7–26, Q75 73–207 | medians 7.6–43 | min-RTT medians 11.5 (GB) – 32 (IN) ms | — | — | — | M-Lab NDT, 2024-01-01 to 03-26 (M) |
| **5G mmWave, stationary** (Verizon, Minneapolis and Chicago) | median 1 467 Mbit/s on 5G and 167 on 4G at 8 TCP streams, line of sight | ≤ ~60 Mbit/s | ~56 ms to an east-coast server, first hop ~28 ms, 4G alike | 4G inflates "drastically" under a bulk transfer, 5G much less | p50 0.01 %, p75 0.1 %, p99 1.2 % | 30+ 4G/5G handoffs in under 8 minutes while walking | Narayanan et al., WWW 2020, §4–5 and Table 2, 2019 |
| **5G mid-band, PHY** (EU and US operators) | average 557–771 Mbit/s PHY in good channel (CQI ≥ 12, Spain); theoretical 1 213–1 352 | "well below 120 Mbit/s" PHY | PHY user-plane 2.1–6.9 ms | — | — | a second active user halves one's rate (595 → 284 Mbit/s): the cell's resource blocks are split | Fezeu et al., SIGCOMM 2024, §3, §4.1–4.3, §5 |
| **LTE, ping** (one Finnish ISP, ~25 k subscribers) | — | — | min/avg/max 27 / 38 / 51 ms; 90 % of tests < 100 ms | — | 2.4 % of LTE ping tests (5–9 echoes) lost ≥ 1; HSPA+ > 50 % | — | Walelgne et al., IFIP Networking 2018, §IV-C, Oct 2016 |
| **LTE, handover** (drive tests, Denmark) | — | — | — | — | — | interruption 24–29 ms average, occasionally > 100 ms (Gimenez); ~40 ms median over four networks (Lauridsen) | Gimenez et al., VTC Spring 2016, abstract; Lauridsen et al., IEEE Commun. Mag. 2017, abstract |
| **5G, handover** (three US operators, cross-country drives) | — | — | — | 5G-only mode: RTT +37–58 % at the median during a handover; NSA dual mode 1–4 % | — | HO duration, preparation included: average 76 ms LTE, 167 NSA, 110 SA; the data plane halted in its execution stage, ~59 % of it in NSA (~99 ms, derived), the 5G leg only; one every 0.6 km (LTE), 0.4 (NSA), 0.9 (SA), 0.13 (mmWave); *corrected 2026-12-26*: the duration was headed as the interruption | Hassan et al., SIGCOMM 2022, §4, §5.1–5.2, added 2026-12-26 |
| **LTE, idle to active** (one US network) | — | — | promotion from idle ~260 ms; DRX cycles 20 and 40 ms after 100 ms of quiet | — | — | idle after ~11.5 s of quiet (11.576 s) | Huang, dissertation 2013, Table 2.1 and §3.4, data 2011–2012, added 2026-12-26 |
| **A policer in the path** (one content network's servers, 28 400 client ASes) | the token rate | — | — | no queue added | 20.4–28.2 % average on policed flows by region, 1.0–4.1 % on lossy unpoliced; policing in 1 % of samples, 2–7 % of lossy ones | — | Flach et al., SIGCOMM 2016, Table 2, added 2026-12-26 |
| **Enterprise Wi-Fi, one hop** (a campus, 47 k devices) | — | — | Wi-Fi hop p50 ~3 ms, p90 ~20, p99 ~250 | — | — | long-tailed; 5 GHz 35 % lower than 2.4 GHz | Sui et al., MobiSys 2016, §3.1 |
| **Home Wi-Fi vs. the access link** (~50 Chicago homes) | 200–400 Mbit/s tier: 156 Mbit/s on Wi-Fi against 266 on the access link (means) | — | — | — | — | Wi-Fi the bottleneck ~100 % of the time above 800 Mbit/s | Sharma et al., arXiv 2311.05499v2, §4, Sep 2021 – Jun 2023 |
| **Fixed broadband, router** (US, volunteer whiteboxes) | (tiers) | (tiers) | ISP medians 7–34 ms: fiber 7–14, cable 12–24, DSL 23–34 | "significantly higher" than idle, most for DSL; values in Chart 7 only | ≥ 1 % peak-period loss for 0–4 % of DSL, 1–4 % of cable, 0–3 % of fiber subscribers | — | FCC MBA 13th report, §2.D–E, Sep–Oct 2022 |
| **Phone to the nearest cloud region** | — | — | wired probes, minimum RTT: < 10 ms in 45 countries (those with a region), 10–20 in 21, 20–40 in 49, 40–100 in 53; on Wi-Fi or cellular the last mile alone is ~20–25 ms median, 40–50 % of the total | — | — | Wi-Fi and cellular last miles alike | Corneo et al., WWW 2021, §4.1 and Fig. 5; Dang, Mohan et al., IMC 2021, §1 and §5 |
| **Hospital site uplink** | **no measurement found.** Recommended ≥ 100 Mbit/s for a hospital with PACS; in 2010 > 80 % of the FCC Rural Health Care Program's institutions bought T1s (1.5 Mbit/s) | — | — | — | — | — | FCC OBI Technical Paper No. 5, 2010, Exhibit C and p. 10 |
| **Hospital Wi-Fi** | **no independent measurement found**; vendor case studies only, without distributions | | | | | | — |

**What the open datasets are, and their bias.**
* **Ookla open tiles** (2026 Q3, CC BY-NC-SA 4.0): app tests from GPS-located phones, averaged per ~610 m tile;
  "mobile" is a cellular connection, "fixed" a phone on Wi-Fi or Ethernet, so the second row is mostly **a phone on
  Wi-Fi** (the dataset's README, "Layers"). The summary is the test-weighted percentile of tile means
  ([`ookla_tiles.py`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/link-conditions/ookla_tiles.py)), **narrower than the per-test spread**, which the
  dataset does not publish (by how much: §Audited). A tile's rate is a mean, not a median: "Download speed, upload
  speed, and latency are collected via the Speedtest by Ookla applications for Android and iOS and averaged for each
  tile" (README). Biases: tests are user-initiated (people test new or failing links), multi-connection to a
  nearby, often on-net server, so they read capacity, not one flow to a distant one; the loaded latency is Ookla's
  saturating test, a worst case for one flow: "the interquartile mean … of the latency tests taken during the download
  and upload portions of a Speedtest", "measured when the connection's bandwidth is fully saturated by another flow"
  (Ookla's methodology guide, last updated 2025-10-15), so it reads the buffer's depth, not the queue one controller
  builds (theory); regions are latitude/longitude boxes; Ookla trimmed the regions it
  publishes on 2026-04-16 (the README's change log), so quarters before and after are not like for like.
* **M-Lab NDT** (CC0): one TCP stream to an M-Lab server off the access network, from many integrations; it mixes
  fixed and mobile access. The statistics API's 2024 series stops on 2024-03-26 and has no loss; the summary is the
  median over days of each day's quartiles ([`mlab_stats.py`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/link-conditions/mlab_stats.py)). Bias: one
  stream reads lower than multi-stream tests, which is the direction of one session — *corrected 2026-12-31:* by
  little at our round trips (NDT7 90 % of a 100 Mbit/s link at 100 ms, 83 % at 200, Ookla ~100 %, MacMillan et al.,
  lab), so NDT's lower medians are mostly another population and date, not the one stream (derived). The statistics
  API holds no 2025 or 2026 series (404, 2026-12-31): these are the newest NDT figures to be had without an account.
* The regulators' reports (FCC MBA; Ofcom's home broadband reports were 403 to a scripted fetch and are not used)
  measure at the router, so they exclude Wi-Fi, and report idle latency by ISP, not distributions.

*Ookla attribution (its licence):* Speedtest® by Ookla® Global Fixed and Mobile Network Performance Maps was accessed
on 13 October 2026 from AWS. Based on wt-pacs's analysis of Speedtest® by Ookla® Global Fixed and Mobile Network
Performance Maps for 2026 Q3. Ookla trademarks used under license and reprinted with permission.

---

## What it means for the band

**Replaced, not confirmed or widened.** Corrected in place in [`transport-conclusions.md`](transport-conclusions.md),
The target.

* **Rate: the assumed 5–50 Mbit/s is the slow tail.** 28 % of cellular tests worldwide sit in tiles under 50 Mbit/s
  and 11 % under 20 (16 % and 7 % in the US); on Wi-Fi 12 % and 4.5 %. One stream to an off-net server lands lower:
  NDT's lower quartile is 7–26 Mbit/s and its median 27–85 by country. A session's rate is therefore **5 Mbit/s to
  ~600 Mbit/s, with a typical phone at ~100 on cellular and ~200 on Wi-Fi to a near server, and 27–85 on one stream
  to a far one**.
  *Corrected 2026-12-31:* one session to a far server reads ~0.8–1.0 × the near-server rate at RTT ≤ 200 ms, not
  27–85 (that is another population, §Audited); the slow tail per test reaches ~5 Mbit/s on cellular, not 18.
* **Round trip: two regimes, not one range.** Idle, 16–55 ms (p10–p90) to a near server on cellular and 5–26 on Wi-Fi,
  plus the path to the region (a wired minimum under 10 ms in-country, 10–100 ms elsewhere). **Under a saturating transfer,
  0.7–0.8 s median and ~2 s at p90 on cellular, 0.2–0.3 s on Wi-Fi.** The assumed 30–150 ms is the idle regime; a fill
  that fills the queue sees the loaded one unless its controller keeps the queue short.
* **Loss: low, with tails.** 5G stationary p50 0.01 %, p99 1.2 %; 2.4 % of LTE ping tests lost any echo; ≥ 1 % peak
  loss for 0–4 % of US fixed subscribers. Bursts are mobility's: a handover interrupts 24–50 ms, sometimes > 100 ms.
  **No large dataset publishes loss distributions for phones**; the radio's link layer retransmits, so loss surfaces
  as delay.
* **Uplink, which ingest and the hospital→PACS link use** ([`../av1/queue.md`](../av1/queue.md) row 154): cellular
  uplink medians are ~19 Mbit/s; a hospital site's uplink has no measurement at all.

## Verdicts that rest on the band

Each was measured or derived inside 5–50 Mbit/s and 30–150 ms (or 20 Mbit/s and 30–80 ms). *Re-derived 2026-10-13 (queue
row BANDRECHECK), theory only:* each item now ends on **holds**, **flips** or **open** at the profiles above —
cellular 18 · 103 · 309 Mbit/s (p10 · p50 · p90, world), Wi-Fi 218 at the median, one far stream 27–85, idle RTT 17–52
ms plus 0–100 ms to the region, loaded RTT 0.4–1.9 s on cellular and 0.1–0.5 on Wi-Fi. (D) marks arithmetic on
sourced numbers. The measurements that would decide are §Re-measured, proposed.

1. **The target's framing** ([`transport-conclusions.md`](transport-conclusions.md), The target): "bytes and round
   trips outweigh anything the server does per frame" at 20 Mbit/s. At the measured median (~100 Mbit/s) a 250 KB
   frame is 20 ms on the wire, not 100 (D), so per-frame server cost and CPU per byte weigh 5× more than assumed.
   **Flips.** One core sends ~400 MB/s of fills at 2.0–3.1 ms of CPU a MB (transport-conclusions §4 *Many fills at
   once*), so a fill at 103 Mbit/s costs 2.6–4.0 % of a core and a core carries ~31 at once, ~10 at 309, against ~160
   at 20 (D). And the client: at 100 Mbit/s and 1× HTJ2K's fill of a 12-bit DBT volume still ran at 94 Mbit/s, the wire
   the clock, but AV1's fill of `dbts_b4` at 4× ran at 36 (§Where AV1 fills first, whole volumes, in
   [`../av1/README.md`](../av1/README.md)): on a slow CPU AV1's decoders, not bytes and round trips, are the fill's
   clock below the median link. HTJ2K at 4× was not timed above 50 Mbit/s. The framing that follows: **CPU per byte on the server and decode rate on the client rank
   with bytes**, which raises items 6 and 7. Decided by FASTCLOCK: HTJ2K's fill is the wire's through 218 Mbit/s at 1×
   and 4×, AV1's the decoders' from 50 at 4× and from 218 at 1× (§Re-measured, *FASTCLOCK*).
2. **The congestion controller** (§1 there: `cubic-restart` default, BBR opt-in): cells at 5/20/50 Mbit/s and the
   phone profiles, whose loss rates and buffer depths were picks; the 1–5 % loss cells are the measured tail. The
   loaded-latency rows above say the queue a controller builds is the dominant RTT on real phones, which is BBR's
   price in §1.
   **Holds; one reason against BBR does not.** At the measured median loss (≤ 0.1 %) the profile cell closest to it,
   LTE-good (0.01 %, 500 ms FIFO), is a tie, BBR 0.97× Cubic's fill (§1 *Link profiles close to a phone*); BBR's
   1.3–7.3× wins sit at 0.3–1 % loss, the measured tail. Its "price is the queue" holds only behind a shallow FIFO: in
   the deep FIFOs the loaded RTTs imply (0.75 s at 103 Mbit/s is ~9.7 MB of buffer, D) Cubic fills the buffer too —
   360 ms of standing queue against BBR's 382 on LTE-good, 0.6–0.7 s each on LTE-loaded (same table). Its neighbour
   cost behind a shallow FIFO (94–99 % share) stands. What would move the default is still the loss mix, which only the
   field pilot of §1 *The deciding fact* gives; no new protocol.
3. **The initial congestion window** (§3 there): first-ask cells at 30–80 ms; at ~100 Mbit/s a 250 KB ask is
   window-bound for more of its life (D: BDP at 26 ms is 325 KB).
   **Holds for the default; open for the 32-packet window.** The first-ask cells ran on a link with **no rate
   limit** (§3 *The first ask on an idle session*), which is the regime the measured rates put an ask in: at 103
   Mbit/s and 26–72 ms the BDP is 335–927 KB (D), so a 250 KB ask is slow start from its first byte to its last, as
   there. The push at session open still warms every fill-opened session, so the default stands. For an ask-only
   session, and after every new client address, the 32-packet window's −28 to −33 % (≈ 1.6 of 5.8 round trips)
   carries over unchanged; its one losing cell was a 10-packet queue at 10 Mbit/s, 12 ms of buffer. A 38 400-byte
   burst is under 3 ms at 103 Mbit/s (D), and the loaded RTTs imply buffers of hundreds of ms on both cellular and
   Wi-Fi, so that cell is far from the measured common case — but no measured buffer distribution says how far. The
   evidence now leans toward the wider window, and the call stays the owner's; decided by IWDEEP. *Was, under Cubic
   (row 181, §Re-measured, proposed: IWDEEP, every arm `congestion=cubic-restart`): 38 400 is the better start than
   Cubic's 12 000 — the ask −26 to −38 % at 18 and 103 Mbit/s, worse only behind a 10-packet buffer; *proposed, opt-in*
   since row 191 (the owner, 2026-10-13): the default is quinn's 12 000.* *Corrected 2026-12-25:* the 12 000 and the
   proposal are Cubic's. Under `bbr`, the default since 2026-12-11 ([`design.md`](design.md) §Decided), quinn-proto
   0.11.19 starts at 240 000 B (*source*: `congestion/bbr/mod.rs:534` `initial_window: K_MAX_INITIAL_CONGESTION_WINDOW *
   BASE_DATAGRAM_SIZE`, `:648` `K_MAX_INITIAL_CONGESTION_WINDOW: u64 = 200`), so the proposed 38 400 would cut the start
   to 0.16 of it (*derived*); the proposal does not carry to `bbr` (*theory*), and no start other than 240 000 B has run
   under it.
4. **Flow-control windows** (quinn's defaults; [`../native/quic.md`](../native/quic.md) §7: "no candidate is
   flow-control-bound at 5–50 Mbit/s"): quinn's 1.25 MB stream window caps one stream at 1.25 MB ÷ RTT, so at the
   cellular median of 103 Mbit/s it binds above 97 ms, and at the p90 of 309 above 32 ms (D). The loaded RTTs above
   are far past both.
   **Holds for Chromium; flips for a quinn client; open for Firefox.** The window that binds a fill is the
   *receiver's*, so a browser's, not quinn's. Chromium 141 opens every QUIC session, WebTransport's included, with a
   6 MiB stream and 15 MiB session window (`net/quic/quic_context.cc:22–23`, applied at `:89–91`; the WebTransport
   client calls `InitializeQuicConfig`, `dedicated_web_transport_http3_client.cc:619`): it binds one stream above
   489 ms at 103 Mbit/s and 163 ms at 309 (D), past every idle RTT measured. Under load it binds, but there it costs
   nothing: a window still above the idle BDP keeps the link full, and it caps the queue the fill builds at
   6 MiB ÷ rate − the idle RTT (0.44 s at 103 Mbit/s and 46 ms, D) — less than the loaded medians. quinn's 1.25 MB,
   the native client's default and every rig client's (`lab/window-harness`), binds at the idle RTTs of a far region
   at the median rate and of any region at the p90: it would cap a native fill at 1.25 MB ÷ RTT, 100 Mbit/s at 100
   ms. The change: the native client opens with Chromium's 6 MiB (memory only while its reader lags). Firefox's
   windows were not read. Two cautions for the rig: a quinn rig client above 1.25 MB ÷ RTT measures its own window,
   not the server; and the window caps what an ask waits behind (item 9).
5. **The 768 KB send window** ([`../rig-limits.md`](../rig-limits.md): "five times the bandwidth-delay product and
   never binds" on the target link): at 103 Mbit/s it binds above ~60 ms (768 KB × 8 ÷ 103 Mbit/s, D).
   **Holds: not adopted, and now could not be.** It binds above 20 ms at 309 Mbit/s and 28 at Wi-Fi's 218 (D), inside
   the idle RTTs, so as a fixed window it would cost fills; "the drop lever for a fast-link deployment" is withdrawn.
   The overflow it removed was the browser's socket at loopback rates; whether a phone's receive path overflows at
   100–300 Mbit/s is unmeasured ([`../rig-limits.md`](../rig-limits.md) §1, §7). A send window that follows the
   congestion window instead of a constant is item 9's lever, not this one.
6. **The GSO segment cap** (§4–5 there): its throughput gain was "where the pipe is full", which the measured rates
   make the common case rather than the exception.
   **Holds; its weight rises.** One phone session does not fill a core even at 309 Mbit/s (~10 % of the ~400 MB/s a
   core sends, D), so the "+10 to +30 % throughput" stays a loopback number; the −16 to −21 % CPU per ask is what
   reaches the target, as ×1.19–1.27 the fills a core carries (D) — at the measured rates the binding constraint from
   ~31 sessions a core on. The tail it carried at depth 1 was the rig client's receive queue (§5 *Why a drop takes the
   tail*) and does not depend on the rate. Ship 24 or 45 stays the owner's call; FASTCLOCK prices it: 24 meets its rule,
   server CPU a MB −14 to −21 % at 32 sessions × 103 Mbit/s with fills and asks a tie (§Re-measured, *FASTCLOCK*).
7. **AV1 against HTJ2K by total time** ([`../av1/README.md`](../av1/README.md) §Total time, §Where AV1 fills first):
   AV1 fills first below 11–56 Mbit/s on DBT and 1–7 on FFDM. At the measured medians most sessions are above every
   crossover, which strengthens the verdict that ingest keeps HTJ2K; the cellular p10 (18–29) and NDT's lower
   quartile (7–26) are where AV1's side lies.
   **Holds for ingest; flips for `dbts_b4`.** On whole DBT volumes of the ≈ 0.95 class AV1 is ahead up to 100 Mbit/s
   at both CPU speeds but by 1.5–5.3 % (one cell 1.2 % behind), short of the round's bar of ≥ 5 % on every phone link
   in both engines at both speeds (§Where AV1 fills first, whole volumes); FFDM and the synthesized 2D views were
   HTJ2K's at every link above 5 Mbit/s and fall further behind as the decode becomes the
   clock (item 1). So ingest keeps HTJ2K. The owner's open choice — serve a series AV1 codes a fifth smaller
   (`dbts_b4`, 0.755–0.778 of HTJ2K's time on 10–20 Mbit/s and `lte-good`) as AV1 — was priced on links now known to
   be the slow tail. Its measured cost, 1.97× in Chromium at 4× on 100 Mbit/s and 1.71× in Firefox at 4× on 50,
   sits at the cellular median; its predicted crossover at 4× is 37–38 Mbit/s, under which 11–28 % of cellular tests
   lie (tiles under 20 and 50, D), and 140–151 at 1×, between the cellular and Wi-Fi medians. From a win on every
   phone link it becomes a trade-off on most; decided by B4FAST.
8. **Asks first** ([`../ARCHITECTURE.md`](../ARCHITECTURE.md): 0.30–0.77 of the sequential fill "on 5–50 Mbit"),
   **the bases' playable times** ([`../av1/README.md`](../av1/README.md) §Preview: "0.01–0.5 s on 5–50 Mbit/s,
   decode-bound"), and **the tail-loss copy's criteria** (transport-conclusions §5 *A frame's tail sent twice*: "the
   target's loss mix is unknown").
   **All three hold.** *Asks first:* asked frames come at c + k·b/R + t against the sequential fill's c + (N/2)·b/R
   to the middle; a faster link shrinks both, and once the decoders are the clock the asked frames still decode
   first. The ratio drifts toward 1 and the absolute gain shrinks; its cost, two round trips, is 1.3–2.9 % of a 6.24 s
   100 Mbit/s DBT fill at 40–92 ms (D), against +0.4–4 % measured. *Bases:* decode-bound already at 5 Mbit/s, so no
   faster link moves them. *Tail copy:* loss of ≥ 1 % is the measured tail (5G p99 1.2 %; 0–4 % of US fixed
   subscribers at peak), not "a real share", and the radio retransmits, so loss surfaces as delay; criterion (1)
   still fails.
9. **What an ask waits behind its own fill** (new; row 162's loaded RTT, read for the product). An ask ends the fill
   and is served next, behind what of the fill is already written to quinn ([`../WIRE.md`](../WIRE.md) §An ask during
   a fill). quinn accepts a write while `min(peer credit left, send_window − buffered)` is positive, `buffered` being
   written and not yet acknowledged (quinn-proto 0.11.18 `connection/streams/state.rs:832–836`); the planner writes
   the next frame as soon as one is accepted. So the bytes ahead of an ask are the smallest of the receiver's stream
   window, the 10 MB send window and the fill's remainder — **in Chromium 6 MiB**, whatever the link's queue — and the
   ask waits
   **W ≈ 6 MiB ÷ R + one RTT**: 2.8 s at 18 Mbit/s, 0.49 at 103, 0.23 at Wi-Fi's 218, 0.16 at 309; 0.6–1.9 s at
   NDT's far-stream medians (D), against ~1.3 round trips, 0.06–0.12 s at 46–92 ms, for an ask on an idle warm
   session (transport-conclusions §3 *The first ask on an idle session*). Loopback agrees in shape: the
   rig's quinn client, 1.25 MB of credit, left 4–5 frames of 250 KB (~1.1 MB) ahead of each ask (WIRE.md).
   * **What sits in the queue and what in quinn.** Of those bytes, a congestion window's worth is in flight and the
     rest waits unsent in quinn. Cubic's window behind a deep FIFO is rate × (RTT + queue), 5.1–10 MB at 103 Mbit/s
     with 0.36–0.75 s of queue (D), at or past the credit; behind a short or managed queue (CoDel: 4.7 ms, §1 *Link
     profiles*) it is about one BDP, 0.3–0.9 MB (D), and **5.1–5.7 MiB of the 6 MiB ahead never needed to be written
     yet** (D).
   * **The lever, net in theory: a send window that follows the congestion window.** Before each frame the planner
     sets `send_window = cwnd + M` (quinn 0.11.11 `Connection::set_send_window`, `stats().path.cwnd`; the server
     reaches quinn through `quic_connection()`), with M two of the series' largest frames so the pacer never waits on
     the reader. The bytes ahead become min(credit, cwnd + M): W falls to (cwnd + M) ÷ R + RTT, ~0.1 s at 103 Mbit/s with
     250 KB frames behind a short queue, and is unchanged where the queue is deep (the credit binds there already)
     (D). The fill is untouched
     in theory — what is in flight is unchanged, and what waits in quinn never left sooner for waiting there — and a
     session holds cwnd + M instead of up to 6–10 MB, below the 3.7–4.8 MB measured per filling session. Server code
     only, no wire change.
   * **What cuts the queue itself, and costs.** A deep FIFO's own queue (0.36–0.75 s) is what Cubic builds and
     only a controller or a managed queue shortens: BBR stood 382 ms in the same FIFO, so it is no answer; a cap on
     bytes in flight at k × the estimated BDP is a controller change, the trade-offs of §1 *The ways out*. Pacing
     spreads the same bytes and removes none. An ask on its own stream at a higher priority would skip the unsent
     part too but is a wire change, structural, and buys nothing the send window does not.
   **Measured by ASKAHEAD (row 171): a trade-off** — the ask −34 to −67 % where the credit does not bind, the fill
   +0.7–11 % (§Re-measured, proposed).

What is still open: phone loss distributions, a hospital's uplink, a hospital's Wi-Fi, the RTT from a phone to
the cloud region a deployment would actually use, and buffer depths, which items 3 and 9 turn on. Each needs a field
measurement, not a source.

## Re-measured, proposed

Protocols for the items that flip or are open, each for a session given only the protocol and its rule. Rates and
RTTs are the profiles above; every cell goes through `lab/scripts/link_impair.py` at a rate it is first shown to
sustain (its ceiling measured first, nothing claimed past it); arms interleaved by `lab/scripts/order.py`, every
frame checked against the encoder's input, each arm's full settings printed and equal but for the lever.

* **ASKAHEAD (item 9) — does a send window that follows the congestion window shorten an ask during a fill, at no
  cost to the fill?** Arms: today; `send_window = cwnd + M` set before each frame, M = 2 × the largest frame. Cells:
  18, 103 and 309 Mbit/s; idle RTT 46 and 92 ms; FIFO 20 ms, 360 ms and 800 ms, and CoDel 5:100; Chromium 141 through
  the product's client (6 MiB credit), the 10-bit DBT volume, an ask for a frame the fill has not reached at 50 % of
  it. Measure ask → last byte, the fill's issue → last frame, server RSS per session. ≥ 10 rounds Williams-ordered.
  *Predictions:* today's ask ≈ 6 MiB ÷ R + RTT in every cell (2.8 / 0.49 / 0.16 s plus the RTT); the arm ≈
  (cwnd + M) ÷ R + RTT, cwnd read from the server's stats — at 46 ms behind 20 ms ~0.6 / 0.2 / 0.14 s at
  18 / 103 / 309 Mbit/s (D, M ≈ 1.1 MB on this volume) — and within ±10 % of today behind 360 and 800 ms; fill time within its spread everywhere;
  RSS per session lower. *Rule:* adopt as the default if the ask improves ≥ 20 % in every short-queue cell and no
  cell's fill or ask is worse beyond its spread; a fill worse anywhere makes it a trade-off for the owner.

  **Measured (row 171, 2026-10-13): a trade-off, not adopted.** The ask is cut by up to two thirds wherever the credit
  is not what binds, and the fill is worse beyond its spread in 8 of 16 cells. The arm is
  `series-server --send-window-follows-cwnd` (lab only, off by default; M = 2 × 571 632 B), the rig
  [`../../lab/ask-ahead/`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/ask-ahead/README.md) and the rows `rows-askahead.jsonl` there.
  Chromium 141.0.7390.37 through the product's downloader (decoding off), `dbt10_ea1141` as the served HTJ2K
  (24 frames, 13.6 MB, every frame's codestream matched with the one checked exact against the fetch's checksums).
  The arms differ in the flag alone: `cubic-restart`, quinn's defaults, shared stream, server `aad95192`. 16 cells,
  10 rounds Williams-ordered. The relay ran under `chrt -f 50`, and **174 of 320 runs were `VOID`**. Both readings are
  given below, and they agree on the verdict in every cell that has strict pairs. On this host they disagree only on
  the ask at 103/92/FIFO 20 ms, which is not conclusive here. **309 Mbit/s is past this host's ceiling**: in the pilot
  the fill delivered ~140 Mbit/s whatever the arm, so nothing is claimed there. **HyStart's arm was not run**: the
  server has no slow-start exit to switch on, since it was retired on 2026-10-02 (history at `6e9c126`, transport-conclusions
  §The answer). Restoring it is code, not a flag.

  | Mbit/s, idle RTT, queue | ask ms today → arm | ask, paired (strict) | fill ms today → arm | fill, paired (strict) | MB ahead | RSS MB |
  | --- | --- | --- | --- | --- | --- | --- |
  | 18, 46, FIFO 20 ms | 3 124 → 1 025 | −67 % (−67, n = 2) | 6 486 → 6 518 | +0.8 % (+0.5) | 6.26 → 1.71 | 9.1 → 4.6 |
  | 18, 46, FIFO 360 ms | 3 081 → 1 027 | −67 % (n = 0) | 6 337 → 6 384 | **+0.7 %** [+0.6…+0.9] | 6.26 → 1.71 | 9.4 → 6.0 |
  | 18, 46, FIFO 800 ms | 2 270 → 925 | −59 % (−60) | 6 338 → 6 393 | **+0.9 %** (+0.8) | 6.26 → 3.43 | 9.5 → 7.9 |
  | 18, 46, CoDel | 3 447 → 1 174 | −65 % (n = 0) | 6 813 → 6 782 | −0.5 % [−2.7…+4.0] | 6.26 → 1.71 | 9.1 → 4.7 |
  | 18, 92, FIFO 20 ms | 3 085 → 1 028 | −67 % (−67) | 6 841 → 6 938 | +1.4 % [+0.2…+3.0] (+2.4) | 6.26 → 1.71 | 9.1 → 4.7 |
  | 18, 92, FIFO 360 ms | 3 036 → 917 | −70 % (n = 0) | 6 593 → 6 687 | **+1.4 %** [+1.3…+1.5] | 6.26 → 2.29 | 9.4 → 6.1 |
  | 18, 92, FIFO 800 ms | 2 207 → 1 219 | −45 % (−47) | 6 593 → 6 687 | **+1.4 %** (+1.4) | 6.26 → 4.56 | 9.6 → 7.9 |
  | 18, 92, CoDel | 3 466 → 1 184 | −67 % (n = 0) | 7 372 → 7 414 | +0.7 % [−1.0…+5.7] | 6.26 → 1.71 | 9.1 → 4.6 |
  | 103, 46, FIFO 20 ms | 537 → 223 | −59 % (−58) | 1 388 → 1 458 | **+5.3 %** (+5.3) | 6.26 → 2.29 | 9.4 → 6.0 |
  | 103, 46, FIFO 360 ms | 537 → 537 | 0 % (0) | 1 383 → 1 387 | +0.3 % (0) | 6.26 → 6.26 | 9.7 → 9.3 |
  | 103, 46, FIFO 800 ms | 537 → 537 | −0.1 % (−0.1) | 1 384 → 1 386 | +0.2 % (+0.2) | 6.26 → 6.26 | 9.8 → 9.3 |
  | 103, 46, CoDel | 468 → 286 | −39 % (−39) | 1 390 → 1 491 | **+7.1 %** (+7.4) | 6.26 → 2.86 | 9.4 → 6.7 |
  | 103, 92, FIFO 20 ms | 445 → 280 | −34 % (**+7.8**, n = 3) | 1 871 → 2 079 | **+11.2 %** (+27.1) | 6.26 → 2.29 | 9.5 → 7.2 |
  | 103, 92, FIFO 360 ms | 536 → 537 | −0.1 % (−0.1) | 1 786 → 1 786 | +0.2 % (−0.1) | 6.26 → 6.26 | 9.7 → 9.2 |
  | 103, 92, FIFO 800 ms | 535 → 537 | +0.3 % (+0.3) | 1 782 → 1 781 | −0.2 % (−0.1) | 6.26 → 6.26 | 9.8 → 9.2 |
  | 103, 92, CoDel | 464 → 388 | −15 % (−21) | 1 910 → 2 074 | **+8.8 %** (+8.8) | 6.26 → 3.71 | 9.7 → 7.9 |

  Medians of 10, paired changes as the median over rounds (strict: pairs with neither run `VOID`). The fill is in
  bold where it is worse beyond its spread: the two arms' ranges do not overlap. "MB ahead" is the fill frames that
  landed between the ask and its frame. RSS is the server's peak over its idle RSS, one session per process.
  `lab/ask-ahead/summary.py` (removed; at `e0dd6d4fb`) prints the ranges.
  * *Today's ask ≈ 6 MiB ÷ R + RTT:* **held** at 103 Mbit/s and 46 ms (537 ms against 0.54 s), and at 18 Mbit/s on the
    short queues, +9 % (the asked frame's own 0.57 MB is 0.25 s there). It came out lower behind 800 ms at 18 Mbit/s
    (2.2 s) and at 103 Mbit/s and 92 ms (0.45 s): part of what was written ahead had already left.
  * *The arm ≈ (cwnd + M) ÷ R + RTT:* **held at 103** (223 ms against ~0.2 s). **Missed at 18**: 1.03 s against
    ~0.6 s. The prediction left out the asked frame's own time, and quinn takes a whole frame once the window
    has room, so up to one frame more is ahead (1.71 MB against cwnd + M = 1.28 MB).
  * *Within ±10 % of today behind 360 and 800 ms:* **held at 103** (±0.3 %). **Failed at 18** (−45 to −70 %): those
    queues hold 0.8–1.8 MB at 18 Mbit/s, so the credit never bound there and the window does.
  * *Fill within its spread everywhere:* **failed.** It is +0.7–1.4 % at 18 Mbit/s behind 360 and 800 ms FIFOs, and +5–11 % at
    103 Mbit/s behind 20 ms and CoDel. The fill is a tie wherever the window changed nothing. The derived mechanism,
    not separated: once the asked frame lands, the downloader re-asks the fill's remainder
    ([`../WIRE.md`](../WIRE.md) §An ask during a fill). Today that remainder was already written behind the ask.
    With the window it was not, so the fill idles for about a round trip: +70 ms at 46 ms, +160–210 ms at 92 ms.
    The excess over one round trip at 92 ms may be `cubic-restart`'s restart after idle, not measured.
  * *RSS per session lower:* **held**, 9.1–9.8 MB → 4.6–7.9 MB wherever the window binds.
  * *Rule:* the ask improves ≥ 20 % in every short-queue cell except 103/92 CoDel (−15 %, strict −21 %) and
    103/92/FIFO 20 ms (not conclusive), and the fill is worse in 8 cells. So it is **a trade-off for the owner**: an
    ask 0.3–2.1 s sooner and 1.5–4.5 MB less server memory a session, against a fill 30–210 ms longer. The flag
    stays lab-only and off.
  * *Proposed:* **ASKTHENFILL** — does re-issuing the fill's remainder right behind the ask, rather than once it
    settles (client only, no wire change), remove the window's fill cost? Arms: today, the window, the window with the
    re-issue, and the same three under `cubic` to separate the idle restart. Theory below (row 202).

  **ASKTHENFILL (row 202, 2026-10-14): theory, nothing built or timed.** *One question: if the fill is re-asked at
  once after an ask, does the window keep its faster ask with the fill unchanged?* [`../native/ask_then_fill.py`](../native/ask_then_fill.py)
  prints every number marked (D); its `check()` failed under each of seven mutations of its terms.
  * **The mechanism: one idle round trip, and only where something is left to re-ask.** The planner ends a fill on
    any message in hand and serves a `request_frame` before a `stream_frames` queued behind it
    (`server/src/transport/planner.rs`, `Planner::next`). The downloader re-asks the remainder from `ask()`'s
    `finally`, and `issueFill` waits while any ask is in flight (`client/transport/downloader.js`), so the
    `stream_frames` leaves when the asked frame's last byte lands. The server has written nothing behind it, so the
    link idles one idle round trip before the remainder's first byte (D: `gap, settled`). Row 171's today paid none
    of it: its 6 MiB ahead had reached the end of the 13.6 MB volume, and 0 MB was left to re-ask at 50 % (D); the
    window left 4.5 MB (D). At 18 Mbit/s the window's measured fill cost is that round trip: +32 to +97 ms against 46
    and 92 ms. At 103 Mbit/s behind 20 ms and CoDel it is 24–116 ms more than the round trip, an excess no term
    here explains; behind 360 and 800 ms the window did not bind and the cost is 0. **So today pays the same gap
    whenever a remainder is left**: at 10 % of the same fill, 5.4 MB (D), or in any series longer than the credit.
  * **Three ways to re-issue, client only, no wire change.**
    *With the ask*, `stream_frames` right behind `request_frame`: no gap, but the client cannot know where the server
    cut, so the fill restarts at the first frame it has not received and everything already written ahead of the ask
    comes twice: 185–2 073 ms of duplicates in row 171's cells (D: `with the ask`), 2–34× the gap. **Rejected.** A
    guessed start instead leaves a hole whose own re-issue pays the gap again.
    *On the asked frame's head*, its 8-byte envelope head: on the shared stream every fill frame written before the
    ask has landed by then, so what is still wanted is exact, and the asked frame's own bytes, S ÷ rate, drain while
    the re-issue travels. The gap left is max(0, RTT − S ÷ rate) (D): **0 at 18 Mbit/s and at 103/46 ms for the
    0.57 MB asked frame, 46 ms at 103/92**. A frame of 250 kB covers the gap up to 18 Mbit/s at 92 ms, a 32 kB one
    almost nowhere above 5 Mbit/s; at 300 ms most of it stays, 46–286 ms at 18 Mbit/s and 222–300 above; under 1 % loss Cubic's own rate
    leaves 0 ms everywhere in row 193's range (D, the tables). Exact on the shared stream and the WebSocket; on
    `per-frame` streams fill frames can land after the ask's head, so there it keeps today's trigger (*corrected 2026-12-22*:
    `per-frame`'s case is the release's, one stream a frame since 2026-12-11, [`../adr/stream-shape.md`](../adr/stream-shape.md) §Adopted).
    *On the frame before it*: the client cannot tell which fill frame is the last before the ask without the server
    saying so, which is a wire change.
  * **What the head trigger needs** (for the measuring row, beside today's path behind a downloader flag): the
    carriers' envelope reader to report a head before the body (`client/transport/ts/frame-session.ts`
    `readEnvelopeInto` has it at 8 bytes; `readEnvelope` takes the index only after the whole envelope), and the
    downloader to issue the remainder once every ask in flight has shown its head. *An invariant the code must keep*:
    the ask's `finally` must not issue the same remainder again, or the second `stream_frames` ends the first and
    re-sends what it had written.
  * **Structural, for the owner, not built:** the server resuming the fill after the ask, or saying where it cut,
    removes the gap at every frame size and RTT; both change what the wire promises (§An ask during a fill in
    [`../WIRE.md`](../WIRE.md): "There is no saved position").
  * **Predictions** (fill and ask against today, T; the window W; the head re-issue B):
    1. *W + B's fill against T's at 50 %:* within T's spread at 18 Mbit/s in all eight cells, and at 103/46 behind
       20 ms and CoDel (|Δ| ≤ 25 ms); +46 to +120 ms at 103/92 behind 20 ms and CoDel (the gap left, plus row 171's
       excess unless the idle causes it); a tie behind 360 and 800 ms at 103 (the window does not bind).
    2. *W + B's ask equals W's* within its spread everywhere (the re-issue leaves after the ask was written).
    3. *T + B against T:* a tie at 50 % (nothing left to re-ask); at 10 % the fill shorter by min(RTT, S ÷ rate):
       −46 / −92 ms at 18, −46 ms at 103 (more if the excess is the idle's), −260 ms at 18/300; the ask a tie.
    4. *With the ask (A):* W + A's fill worse than W's by 777 ms at 18/46/FIFO 20 and 185 ms at 103/46/FIFO 20, ±20 %.
    5. *The window alone costs the fill nothing:* a fill with no ask, T against W, ties at 103 behind 20 ms and CoDel.
       If it does not, row 171's excess is the window's own and B cannot remove it.
    6. *`cubic` against `cubic-restart`:* the same W and W + B fills at 103/92 (quinn has no window restart after idle,
       and `cubic-restart` does not count an idle spell as an outage: [`transport-conclusions.md`](transport-conclusions.md)
       §Which default for which session shape).
  * **Protocol.** Row 171's rig ([`../../lab/ask-ahead/`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/ask-ahead/README.md)): Chromium 141 through
    the product's downloader, decoding off, `dbt10_ea1141` HTJ2K, every frame's codestream checked against the
    fetch's checksums; `cubic-restart`, quinn's defaults, shared stream, one server build; the ask for the volume's
    largest frame (571 632 B), unreached, at 10 % and at 50 % of the fill. Arms T, T + B, W, W + B, each printing
    its full settings and differing in its lever alone. Cells: 18 and 103 Mbit/s × idle 46 and 92 ms × FIFO 20 ms
    and CoDel 5:100, both positions, all four arms; FIFO 360 and 800 ms at 50 %, T, W and W + B; 18 Mbit/s / 300 ms /
    FIFO 20 ms, both positions, all four arms, if the relay holds it (its ceiling measured first). Added: W + A at
    18/46 and 103/46 FIFO 20 at 50 %; the fill with no ask under T and W at 103/46 and 103/92, FIFO 20 and CoDel;
    W and W + B under `cubic` at 103/92 FIFO 20 and CoDel. ≥ 10 rounds Williams-ordered (`lab/scripts/order.py`),
    ~1 000 runs; measure ask → last byte, the fill's issue → last frame, the gap between the asked frame's last byte
    and the next fill frame's first, and server RSS. 309 Mbit/s and loss cells are not run: the first is past this
    host (row 171), and in the second the gap is under a loss event's spread. A provisional line after each pushed
    round; strict and round-paired readings where the host voids.
  * **Rule.** *B on today's path* becomes the downloader's default if no cell's fill or ask under T + B is worse than
    T's beyond its spread and at least one 10 % cell's fill is better beyond it; with no gain beyond spread it is not
    adopted (code for nothing). *The window* (row 171's lever, with B) becomes the default if W + B's ask is ≥ 20 %
    better than T's in every short-queue cell and no cell's fill or ask is worse than T's beyond its spread; if the
    fill is worse only where RTT > S ÷ rate, by about that gap, it is a trade-off for the owner at the smaller price
    measured. Each prediction is reported held or failed, and a failed 5 or 6 is named as the cause of the excess.

  **Re-measured (row 229, 2026-10-15): B, the head re-issue, is the downloader's default** (`refill: "head"`;
  `"landed"` keeps the old trigger, `"ask"` the rejected one). Row 210 (`claude/wip-210-ASKTHENFILLMEASURE`) built B
  and read it not conclusive: its strict reading refused it over one 50 % cell, +4 ms (×1.003), where B never fires.
  This row re-ran its T and T + B cells only, with a third arm, **T′, today again**, so worse means beyond the A/A
  spread by [`../decode/README.md`](../decode/README.md) §Not yet tried, *Net protocols*' rule
  ([`../../lab/scripts/aa_rule.py`](../../lab/scripts/aa_rule.py)): per cell and measure, B/T against T′/T paired by
  round, one-sided Mann–Whitney p < 0.05 on rounds 0–11 and again on 12–23; otherwise a tie when the loss caught in
  80 % of campaigns at the pooled A/A spread is ≤ 5 %, else not conclusive. *Rule, fixed before the data:* B becomes
  the default if no cell's ask or fill is worse or not conclusive in either reading and a 10 % cell's fill is better.
  Rig and arms as row 210's (Chromium 141.0.7390.37, `dbt10_ea1141`, the last frame, 560 018 B, asked at 10 % and
  50 %, `cubic-restart`, shared stream, relay under `chrt -f 50`), one server build (`291acec6`); 18 cells, **24
  Williams rounds** (three arms, period 6), **1 296 runs, every frame SHA-256-exact**, 96 `VOID` (2–9 a cell; strict
  n = 15–22). The host restarted during round 13: rounds 0–12 kept, 13 run again from its start on the same binary.
  **The relay's ceiling**, fills with no ask at 2 ms: 17.7 Mbit/s delivered at 18, 100.1–100.5 at 103, 178–190 at
  200 with every visit `VOID`: **the host saturates between 103 and 200 Mbit/s**; nothing is claimed past 103.
  Rows `rows-refill.jsonl` and `rows-refill-ceiling.jsonl`, reading `refill.py`, in
  [`../../lab/ask-ahead/`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/ask-ahead/README.md).

  | fill at 10 %, T + B against T (median ratio, as ms of T) | strict | round-paired |
  |---|---|---|
  | 18/46 FIFO 20 · CoDel | −34 better · −32 tie | −28 better · −32 tie |
  | 18/92 FIFO 20 · CoDel | −108 better · −65 tie | −133 better · −72 better |
  | 103/46 FIFO 20 · CoDel | −64 better (×0.956) · −36 better | −64 better · −35 better |
  | 103/92 FIFO 20 · CoDel | −55 tie · −47 better | −55 tie · −47 better |
  | 18/300 FIFO 20 | −256 better (×0.973) | −253 better |

  Every ask, and every fill at 50 %, is a tie in both readings (B/T ×0.988–1.010); none worse, none not conclusive.
  The A/A spread: T′/T ×0.988–1.016, an arm's sd 0.1–3.3 %, the loss the rule would catch 0.2–4.2 %. The idle wire
  between the asked frame and the next fill frame at 10 % (median, its time on the wire taken off): T 53–141 ms,
  368 at 18/300; T + B 4–79 ms, 64 at 18/300. **Verdict: B becomes the default**, both readings. Measured on the shared
  stream; the lab's `--stream-mode per-frame`, where fill frames can land after the ask's head, was not run.

* **IWDEEP (item 3) — is the 32-packet initial window net behind the buffers phones have?** Arms: quinn's 12 000
  bytes; 38 400. Cells: 18, 103, 309 Mbit/s; idle RTT 46 and 92 ms; FIFO 10 packets (the old losing depth), 20 ms, 360 ms. A fresh ask-only
  session asks one 250 KB and one 50 KB frame; a control session opens with the push. *Predictions:* −25 to −33 % at
  103 and 309 behind 20 and 360 ms, −10 to −20 % at 18 Mbit/s (more of the ask is rate-bound); a loss only behind
  10 packets, at every rate (a ~26-datagram burst exceeds it); the push-opened control a tie. *Rule:* the default if
  no cell but the 10-packet ones is worse beyond its spread and those are disclosed as the shallow-buffer price; otherwise it stays
  the owner's call with these numbers.

  **Measured (row 181, 2026-10-13), under Cubic: the rule adopts 38 400 — *proposed, opt-in* since row 191** (scoped to
  Cubic 2026-12-25: `bbr` starts at 240 000 B, item 3 of §Verdicts that rest on the band) (the owner, 2026-10-13:
  promising, kept as an experimental proposal, not merged). Row 181 made it `series-server`'s default; row 191 put the
  default back to quinn's 12 000, and `--initial-window-bytes 38400` runs the proposal. The fresh ask is **−26 to −38 %** in every cell
  outside the 10-packet queue, and nothing there is worse; behind 10 packets the 250 KB ask is worse, which is the
  shallow-buffer price. Rig: `lab/scripts/first_ask_cells.sh iwdeep` ([`../../lab/iwdeep/`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/iwdeep/README.md),
  `rows.jsonl`, `summary.py`), `first_ask` through `link_impair.py` under `chrt -f 50`, server `b54cb37a` (debug
  build), `cubic-restart`, quinn's defaults but the lever: each arm's banner is `congestion=cubic-restart`, plus
  `initial_window=38400` on the wide arm. Random 50 and 250 KB frames, every delivered frame compared with its
  source file (a run that fails it records no time; a wrong source failed 12/12). 24 cells × 4 arms × 10 rounds
  Williams-ordered, 960 runs, none failed; **1–9 of 20 runs `VOID` a cell** (242/960). **The relay's ceiling** on a
  15 MB fill at 2 ms: 17.6 Mbit/s delivered at 18, 98.9 at 103, **181.6 at 309** (285 unshaped): **309 Mbit/s is past
  this host and was not run**; nothing is claimed there.

  | Mbit/s, idle RTT | fresh ask, 250 KB: 12 000 → 38 400 ms | 50 KB | push-opened control (250 / 50 KB) | behind 10 packets, fresh 250 / 50 KB |
  | --- | --- | --- | --- | --- |
  | 18, 46 | 287 → 210 (−27 %), 287 → 212 (−26 %) | 166 → 103 (−38 %), 166 → 103 (−38 %) | −0.5 / −0.4 %, +0.2 / +0.4 % | +12 % / −32 % |
  | 18, 92 | 530 → 379 (−29 %), 528 → 379 (−29 %) | 293 → 195 (−34 %), 315 → 195 (−38 %) | +1.0 / −4.9 %, 0 / −4.0 % | +25 % / −30 % |
  | 103, 46 | 271 → 192 (−29 %), 271 → 195 (−28 %) | 146 → 97 (−34 %), 158 → 97 (−38 %) | −0.3 / −2.3 %, −0.8 / −5.6 % | +23 % / −46 % |
  | 103, 92 | 523 → 373 (−29 %), 523 → 371 (−29 %) | 289 → 189 (−34 %), 307 → 190 (−38 %) | −0.6 / +1.0 %, −1.5 / +0.5 % | +0.5 % / −36 % |

  Medians of 10; the two figures per cell are behind the 20 ms and the 360 ms FIFO; changes are the median of the
  round-paired ratios, `VOID` included. The strict reading (neither run `VOID`, n = 3–9) agrees with it
  within 5 points in every cell outside the 10-packet queue. Every fresh cell outside it is better beyond its spread
  (the ranges do not overlap); no control cell is worse beyond it. Behind 10 packets the ranges overlap and the
  readings scatter (push-opened 250 KB at 18/92: +86 % paired, +58 % strict; 50 KB at 103/92: +21 % paired, −22 %
  strict), which is the regime the burst overruns.
  * *−25 to −33 % at 103 behind 20 and 360 ms:* **held** for 250 KB (−28 to −29 %); 50 KB went further (−34 to −38 %).
  * *−10 to −20 % at 18 Mbit/s:* **failed** — the same −26 to −38 % as at 103. A 250 KB ask is 0.11 s of wire at 18
    Mbit/s against ~5 round trips of slow start, so it is no more rate-bound there than at 103.
  * *A loss only behind 10 packets, at every rate:* **held for 250 KB** (+12 to +25 %, a tie at 103/92), **failed for
    50 KB**, which still gains −30 to −46 % there.
  * *The push-opened control a tie:* **held**, −5.6 to +1.0 % outside the 10-packet queue.
  * *Rule:* no cell but the 10-packet ones is worse beyond its spread, so 38 400 would be the default; the price is a
    250 KB first ask 12–25 % slower behind a 10-packet buffer. *Proposed, opt-in (row 191): a lab arm with no
    `--initial-window-bytes` ran 38 400 from row 181's commit `52b902c6` to row 191's, and runs 12 000 before and after;
    each row's `transport=` banner says which (`initial_window=38400`).*
* **FASTCLOCK (items 1, 6) — above what rate is each codec's fill the decoders', not the wire's?** Arms: HTJ2K and
  AV1 (the optimized payload), Chromium 141 and Firefox, 1× and 4× CPU. Cells: 50, 103, 218 Mbit/s at 46 ms, the
  10-bit DBT volume and a four-view FFDM exam. Measure the fill's time and the decode left after the last byte, and
  the server's CPU a MB with and without the GSO cap of 24 at 103 Mbit/s and 32 sessions. *Predictions:* HTJ2K at 1×
  wire-bound through 103, decode-bound at 4× from ≤ 103; AV1 decode-bound at 4× from 50; the GSO cap −16 to −21 % CPU
  a MB with no fill worse. *Rule:* nothing adopted from the fill cells (they rank levers, not decide them); the GSO
  cap of 24 becomes the build default if its CPU saving holds and no fill or ask is worse beyond its spread.

  **Measured (row 182, 2026-10-13): HTJ2K's fill stays the wire's through 218 Mbit/s even at 4×, AV1's is the
  decoders' from 50 at 4× and from 218 at 1×; the cap of 24 meets the rule (server CPU a MB ×0.79–0.86, fills and
  asks a tie) and waits on the owner's yes to become the build default.** Rig, commands and rows:
  [`../../lab/fastclock/`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/fastclock/README.md). Run blind to row 167's reasoning; the protocol does not say
  what *decode-bound* means, so it was defined before the fill numbers: between two adjacent rates, a fill that shrinks
  by less than half of what its last byte shrinks is the decoders' from the higher rate.

  *Fill cells.* `lab/av1/delivery/total-time/run.mjs` as rows TOTAL and CROSSMEASURE run it (the product's downloader,
  three decoders, every frame's pixels hashed against the checksum written at fetch): `dbt10_ea1141` (24 × 678×1727,
  13.6 MB HTJ2K) and `ffdms_c1` (4 views, 10.9 MB), HTJ2K against the optimized AV1 payload (`k2`, libaom 3.15.1
  `allintra:7`, 0.960 and 0.992 of the bytes; WebCodecs in Chromium, dav1d-WASM in Firefox), Chromium 141.0.7390.37 and
  Firefox 157.0.1, 1× and 4× (`cpu_throttle.mjs`), 50 / 103 / 218 Mbit/s, 23 ms each way (every row carries the delay
  the relay printed), the rig's 200-packet queue. The arms differ in the codec alone: one server build, `cubic-restart`,
  quinn's defaults, shared stream. 10 rounds, cells and arms Williams-ordered; **6 720 / 6 720 frames exact** over 480
  visits, 63 `VOID` (the relay's guard; 40 of them at 218). The relay's ceiling, measured after: four native
  sessions through it delivered 94 Mbit/s asked 103, 177–182 asked 218, 243–254 asked 400 and 455–480 unshaped, slow
  start included, so 218 is under it. Strict medians (`VOID` dropped); with `VOID` kept every clock below is the same
  but Firefox's AV1 DBT at 1×, which moves to 50→103 by its 8 s visits (below).

  | engine, series | HTJ2K 1×: tail ms at 50 / 103 / 218 | HTJ2K 4× | AV1 1× | AV1 4×: fill s at 50 / 103 / 218 (tail) | AV1 ÷ HTJ2K, fill, 1× · 4× at 50 / 103 / 218 |
  | --- | --- | --- | --- | --- | --- |
  | Chromium, DBT | 21 / 17 / 16 — wire | 62 / 75 / 173 — wire | 54 / 90 / 440 — decoders from 218 | 2.86 / 2.84 / 2.87 (0.49–1.97) — decoders from ≤ 50 | 0.98 / 1.04 / 1.49 · 1.13 / 1.95 / 2.62 |
  | Chromium, FFDM | 78 / 71 / 80 — wire | 289 / 326 / 389 — wire | 267 / 278 / 484 — decoders from 218 | 3.55 / 3.31 / 3.16 (1.54–2.36) — decoders from ≤ 50 | 1.08 / 1.18 / 1.45 · 1.52 / 2.19 / 2.63 |
  | Firefox, DBT | 15 / 15 / 13 — wire | 62 / 52 / 100 — wire | 142 / 559 / 996 — decoders from 218 | 4.93 / 4.86 / 5.03 (2.56–4.02) — decoders from ≤ 50 | 1.02 / 1.41 / 1.93 · 1.95 / 3.31 / 4.72 |
  | Firefox, FFDM | 68 / 64 / 64 — wire | 249 / 253 / 292 — wire | 692 / 858 / 974 — decoders from 218 | 6.05 / 5.79 / 5.67 (4.05–4.75) — decoders from ≤ 50 | 1.29 / 1.65 / 2.05 · 2.66 / 3.86 / 4.51 |

  The last byte lands at 2.0–2.5 s at 50 Mbit/s, 1.2–1.4 s at 103 and 0.8–0.97 s at 218 in every cell. AV1 at 4× is
  flat across the three rates, so the decoders are already the clock at 50 (the detector, which sees only transitions,
  reads 50→103); HTJ2K at 4× still shrinks with the wire from 103 to 218 by 0.75–0.93 of what its last byte shrinks, its
  decoders busy 1.9–2.6 of 3 at 218: near the turn, not past it. Round-paired, AV1 is slower in ≥ 8 of 10 rounds in every cell
  but Chromium's DBT at 1× and 50 Mbit/s (0.98, faster in 10 of 10).
  * *HTJ2K at 1× wire-bound through 103:* **held**, and through 218 in both engines on both series (tail 13–80 ms).
  * *HTJ2K decode-bound at 4× from ≤ 103:* **failed.** It is the wire's through 218; where it turns is past what
    this rig times (309 Mbit/s voids it).
  * *AV1 decode-bound at 4× from 50:* **held**, in both engines on both series; at 1× it turns at 103→218.
  * *Unpredicted:* Firefox's last byte came 7.4–8.4 s after the fill's issue in 9 of its 240 visits (either codec,
    50 and 103 Mbit/s, 1× and 4×, 7 not `VOID`), a ~6 s stall Chromium never showed. It sets those cells' maxima. *The server's, fixed (row 203): below.*

  *GSO cells.* Today's build (crates.io quinn 0.11.11: 10 segments a `sendmsg`, 20 datagrams a poll) against `cap24`
  (`patches/quinn-0.11.11-mtu-gso.patch` with its ceiling at 24, so also 64 datagrams a poll, as row GS1's `cap24`);
  the binaries differ in that alone, measured: 9.9 against 23.2 datagrams a `sendmsg` unshaped. `lab/server-load/run.py` (removed; at `e0dd6d4fb`),
  server on core 0, `fill_load` on 1–3, each session read-paced at 103 Mbit/s, the client sockets' buffer at 4 MB; and
  an ask for the last frame once half the fill has landed (`lab/ask-ahead/cells.py` (removed; at `e0dd6d4fb`), Chromium 141, decoding off) at
  103 Mbit/s, 46 ms, behind a 20 ms and a 360 ms FIFO. 10 rounds each, Williams-ordered; 31 680 / 31 680 and 40 / 40
  exact; 3 of the 40 ask runs `VOID`.

  | cell | server ms a MB, today → cap24 | paired | fill p50 ms | ask ms (strict · `VOID` kept) | datagrams a `sendmsg` |
  | --- | --- | --- | --- | --- | --- |
  | 32 sessions × 103 Mbit/s, HTJ2K | 2.03 [1.88–2.52] → 1.80 [1.56–1.97] | **×0.864, 10/10 lower** | 1 061 → 1 061 | — | — |
  | 32 sessions × 103 Mbit/s, AV1 | 2.17 [1.93–2.46] → 1.69 [1.54–1.90] | **×0.791, 10/10 lower** | 1 009 → 1 009 | — | — |
  | 1 session, either codec | 2.2–2.3 → 2.2–2.3 | ×1.000 (10 ms CPU granularity) | a tie | — | — |
  | Chromium, 103 / 46 / FIFO 20 ms | — | — | 1 388 → 1 384, ×0.997 | 537 → 537, ×0.999 · ×0.998 | 7.8 → 9.5 |
  | Chromium, 103 / 46 / FIFO 360 ms | — | — | 1 383 → 1 386, ×1.003 | 536 → 537, ×1.002 · ×1.002 | 8.6 → 15.9 |

  * *−16 to −21 % CPU a MB:* **held** on AV1 (−21 %), just short on HTJ2K (−14 %); lower in every round of both.
  * *No fill worse:* **held**: native fills a tie at the read pace, and the browser fills and asks inside today's
    spread in both cells, both readings (strict and `VOID` kept agree).
  * *Rule:* the CPU saving holds and no fill or ask is worse beyond its spread, so **the cap of 24 qualifies as the build
    default**. *Flipped since, 2026-10-14 (queue row 192, the owner's yes): the default build carries it
    ([`transport-conclusions.md`](transport-conclusions.md) §4).* It was not flipped here: it replaces today's build rather than sitting beside it, and the owner's call on
    24 or 45 is open in [`../av1/queue.md`](../av1/queue.md) §Blocked. The change is two lines: the patch's ceiling
    64 → 24 and `quinn = { path = "patched/quinn" }` under `[patch.crates-io]`. Not covered: a client without a large
    receive buffer at depth 1 (§5 of [`transport-conclusions.md`](transport-conclusions.md)); these clients had
    Chromium's 1 MiB and the rig's 4 MB.
  * *Proposed:* **FFSTALL** — what holds Firefox 157's receive for ~6 s in 4 % of fills, and is it ours (the dial, flow
    control) or the engine's? *Answered (row 203): ours — the server's half-RTT flight outgrew the four undecryptable
    datagrams Firefox keeps, and the lost fifth cut the initial window; fixed
    ([`transport-conclusions.md`](transport-conclusions.md) §3, *Firefox's 6 s stall*).* **HTJ2KTURN** — at what rate does HTJ2K's fill at 4× turn decode-bound, on a relay that
    holds 309 Mbit/s?
* **B4FAST (item 7) — what does serving `dbts_b4` as AV1 cost across the measured distribution?** The crossover
  protocol ([`../av1/crossover-protocol.md`](../av1/crossover-protocol.md)) on the whole volume, both codecs, at 18,
  103, 218 and 309 Mbit/s and 46 ms, Chromium and Firefox, 1× and 4×. *Predictions:* AV1 ≤ 0.85 at 18 at both speeds;
  at 103 ≤ 1.0 at 1× and 1.8–2.0 at 4×; > 1.0 at 218 and 309 at 4×. *Rule:* a per-series AV1 choice is net only if
  AV1 is ≤ 1.0 + its spread in every cell; otherwise the cells, weighted by the share of tests in each band (Ookla
  tiles, §Link profiles), go to the owner as a trade-off.
* **The native client's window (item 4)** needs no rig: when the native client is built, it opens with a 6 MiB stream
  window; its cost is memory only while its reader lags, which its own row measures.

## Audited

*2026-12-31, research and arithmetic only.* (M) here is a summary of the same 2026 Q3 tiles by the scripts beside the
raw rows ([`joint.py`, `wneeded.py`, `cond.py` and their outputs](https://github.com/dary-dc/wt-pacs/tree/1ada7f9c97c213b507d4bb2e5f8ad6976ae79a46/docs/queue/LINK-DATA-AUDIT)); the reasoning in full is the page there.

**Reliable.** Both parquets, the six M-Lab files, both FCC reports and five papers hash as `SHA256SUMS` pins them;
`ookla_tiles.py` and `mlab_stats.py` rerun give every figure of §Link profiles. Three PDFs (Walelgne, Lauridsen,
Gimenez) come back with other bytes from the same URLs; the figures quoted from them were found again verbatim. Sui
et al. refuses a scripted fetch (403) and was not re-read.

**Recent.** The tiles are the newest quarter. NDT's are 2024-01-01 to 03-26 and nothing newer is served without an
account. Ofcom's *Mobile Matters* 2026 (crowdsourced, Aug 2025 – Jul 2026) refuses a scripted fetch, as its home
broadband reports did; no later FCC fixed report, and no Spanish or Latin American regulator's distribution with a
method, was found (searched 2026-12-31).

**Valid for one reader on one connection to a far server: the medians, not the tails or the pairings.**

* *Tails.* Tiles holding a single test, a per-test sample of sparse places, give a cellular p10 of 4.4 Mbit/s and 30 %
  of tests under 20 Mbit/s, against 18 and 11 % for tile means; on Wi-Fi 9.5 against 40, and 19 % against 4.5 % (M).
  A reader's p10 lies between (theory: sparse places are slower than the mean). Confidence low.
* *Pairings.* The fastest tenth of cellular tiles has an idle RTT of 20 ms at its median, 38 at its p90; the slowest
  tenth 36 and 85, with 1.8 s loaded (M). Tiles at or under the p10 rate and at or over the p90 RTT hold 2.7 % of
  tests, 2.7 times independence (M). A tile's idle BDP is 70 · 336 · 1 051 kB (p10 · p50 · p90), against 2.0 MB for
  the p90 rate times the p90 RTT (M, derived). The joint figure is per tile; per test it is not published.
* *One flow, far.* "Ookla and NDT7 report similar speeds when the latency between the client and server is low. When
  latency is high (>200ms), NDT7 and Ookla report speeds that differ by at least 12% and up to 56%." (MacMillan et
  al., SIGMETRICS 2023, lab and 126 US homes); NDT7 read 90 % of a 100 Mbit/s link at 100 ms, 83 % at 200. One session
  is ~0.8–1.0 × the tile rate at our round trips (derived, moderate); the idle RTT adds the path of §Link profiles'
  last row.
* *Loaded RTT* is the buffer under a saturating many-flow load: a bound on what Cubic builds (item 2), not what `bbr`
  is built to build (theory). The queue it implies is 2.4 · 9.6 · 28 MB per tile on cellular, 1.3 · 6.0 · 14 on Wi-Fi (M).

**What a fixed send window W needs** (`R × (m + 25 ms) + 128 KB` per tile, p50 · p90, M; *m* the tile's idle RTT plus
the path beyond the near server):

| path beyond the near server | cellular, world | Wi-Fi, world | Wi-Fi, US | tests 4 MiB covers, cellular / Wi-Fi |
| --- | --- | --- | --- | --- |
| + 0 ms | 0.77 · 2.0 MiB | 1.0 · 2.1 | 1.8 · 2.9 | 98.5 % / 99.3 % |
| + 20 ms | 1.0 · 2.8 | 1.6 · 3.2 | 2.8 · 4.3 | 96.2 / 95.7 |
| + 50 ms | 1.4 · 3.9 | 2.3 · 4.9 | 4.1 · 6.5 | 90.7 / 80.5 |
| + 100 ms | 2.0 · 5.7 | 3.7 · 7.7 | 6.5 · 10.2 | 79.0 / 54.7 |

The server's distance, not the link's percentile, decides W; one flow's rate lowers each figure by up to a fifth
(derived). Spain needs more than the world at every distance, Mexico's box less (M).

**The lab's links.** 20 Mbit/s (40 and 150 ms) is near the per-test p25, not the slow tail (~5–10 Mbit/s, ~36 ms
idle, ~1.8 s loaded, M); 103 Mbit/s behind 725 ms is the cellular median; 218 Mbit/s the Wi-Fi median.

## By where the server is

*2026-12-31, research and arithmetic only; nothing measured on our machines.* Scripts, outputs and per-pair rows in
[`../../lab/link-conditions/`](../../lab/link-conditions/README.md) (`by_place.py`, `atlas_rtt.py`, `out-*.txt`,
`pairs-*.tsv`). (M) as in §Audited, cut by **country borders** (Natural Earth 1:10m, v5.1.2); the path beyond the
reader's near server from RIPE Atlas's anchoring mesh, one day (2026-12-30), datacenter to datacenter.

* **Where a server may be, from Uruguay (M):** in the city 0 ms beyond the reader's own; across the country 4 (Argentina
  40, Brazil 33, Chile 9, the p90 to the main city); Buenos Aires 11; São Paulo 27; Santiago 45; Ashburn 133;
  Frankfurt 167. The providers' own pages (read 2026-12-31) list regions in São Paulo (four providers), Santiago (three),
  Querétaro, Bogotá and Valparaíso, none in Uruguay, Argentina, Paraguay or Bolivia; AWS's Local Zones in Buenos Aires,
  Santiago, Lima and Bogotá have their parent region in Virginia. No anchor sits in a provider's region there:
  datacenter anchors in the same cities stand in for them.
* **Readers (M, tile means, p50):** cellular 191 Mbit/s in Uruguay, 50 in Argentina, 245 in Brazil, 38 in Paraguay, 60 in
  Bolivia, idle 22–30 ms, loaded 539–1 508 ms; fixed 110–308 Mbit/s, idle 6–11 ms, loaded 209–314 ms. **Uruguay's fixed
  uplink is narrow**: 45 Mbit/s at the median, against 130–192 in its neighbours. No business line's distribution was
  found (not known); loss under load is not known.
* **W needed** (`R × (m + 25 ms) + 128 KiB`, *m* the tile's idle RTT plus the path; M, derived): **6 MiB fills ≥ 89 %
  of tile means at the median path, ≥ 81 % at the p90, cellular and fixed, in every Mercosur member with the server
  anywhere measured in South America; ≥ 95 % for a server in São Paulo at either** (rounded: the lows are 80.9 and
  94.8 %). The path's spread is wide to Santiago (Uruguay 34–79 ms, p10–p90), and which datacenter a provider's region
  sits nearest is not known. 4 MiB falls to 71 % at the median path, 38 % at the p90 (Brazil's fixed lines, server in
  Santiago), and 86 · 84 % (Uruguay's phones, São Paulo). *Corrected 2026-12-31:* the margin was first stated at the
  median path only, and "tests" for tile means. With the
  server in North America or Europe 8–10 MiB is needed for 90 % in most cells, and 6 MiB caps a reader at 230–301
  Mbit/s (derived). Behind an ordinary Uruguayan fixed line a reader needs only 0.28–0.71 MiB, and a larger W queues
  in the server's own router under a controller that fills the queue.
* **The rules compared:** one fixed W fits the region; a per-deployment setting gains only abroad; a W picked once from
  the handshake's round trip (one `set_send_window` call) keeps coverage flat with distance and is the one to try if a
  server on another continent becomes a target.
* **The links proposed** (theory on (M)): r40 and c725 kept; c55 (c725 with the server a neighbour away); f230 (230
  Mbit/s, 10 ms, 200 ms queue: the fixed median near) in place of f20; f140 (the same, 140 ms: a North American region);
  r150 last. Whether the lab host sustains 230 Mbit/s is owed before f230 and f140 run.

Limits: tile means, not tests; one day of datacenter pings; Paraguay's paths from ordinary probes, access included; no
phone, no loss.

## Sources

Read 2026-10-13; SHA-256 of each fetch in [`SHA256SUMS`](https://github.com/dary-dc/wt-pacs/tree/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/link-conditions/SHA256SUMS).

* Ookla, Speedtest Global Fixed and Mobile Network Performance Maps, 2026 Q3 parquet tiles (`ookla-open-data` on AWS),
  and its README at `teamookla/ookla-open-data` `71a1575a`.
* M-Lab, NDT daily statistics, `statistics.measurementlab.net/v0/<continent>/<country>/2024/histogram_daily_stats.json`.
* RIPE Atlas, anchoring mesh and anchoring probe ping measurements, `atlas.ripe.net/api/v2`, 2026-12-30.
* Natural Earth, 1:10m Admin 0 Countries, v5.1.2.
* AWS, Google Cloud, Azure and Oracle region pages, read 2026-12-31 (URLs in `lab/link-conditions/README.md`).
* L. Corneo et al., "Surrounded by the Clouds: A Comprehensive Cloud Reachability Study", WWW 2021.
* FCC, *Thirteenth Measuring Broadband America Fixed Broadband Report*, 2023 (data Sep–Oct 2022).
* FCC, *OBI Technical Paper No. 5: Health Care Broadband in America*, 2010.
* A. Narayanan et al., "A First Look at Commercial 5G Performance on Smartphones", WWW 2020 (arXiv 1909.07532).
* R. A. K. Fezeu et al., "Unveiling the 5G Mid-Band Landscape", SIGCOMM 2024.
* E. Walelgne et al., "Factors Affecting Performance of Web Flows in Cellular Networks", IFIP Networking 2018.
* L. C. Gimenez et al., "Mobility Performance in Slow and High Speed LTE Real Scenarios", VTC Spring 2016.
* M. Lauridsen et al., "From LTE to 5G for Connected Mobility", IEEE Communications Magazine 2017 (the authors' copy).
* K. Sui et al., "Characterizing and Improving WiFi Latency in Large-Scale Operational Networks", MobiSys 2016.
* R. Sharma et al., "Measuring the Prevalence of WiFi Bottlenecks in Home Access Networks", arXiv 2311.05499v2.
* T. K. Dang, N. Mohan et al., "Cloudy with a Chance of Short RTTs: Analyzing Cloud Connectivity in the Internet",
  IMC 2021 (the authors' copy).
* Added 2026-12-26, pinned in [`links-and-needs.md`](links-and-needs.md) §Read: A. Hassan et al., "Vivisecting Mobility
  Management in 5G Cellular Networks", SIGCOMM 2022; J. Huang, dissertation, University of Michigan, 2013; T. Flach et
  al., "An Internet-Wide Analysis of Traffic Policing", SIGCOMM 2016.

* Added 2026-12-31: K. MacMillan et al., "A Comparative Analysis of Ookla Speedtest and Measurement Labs Network
  Diagnostic Test (NDT7)", Proc. ACM Meas. Anal. Comput. Syst. 7(1), 2023 (arXiv 2205.12376v2); Ookla, *Speedtest
  Methodology* guide, last updated 2025-10-15; M-Lab, "How fast is my Internet?", blog, 2019-03-26; S. Ray et al.,
  "Characterizing the Impact of Active Queue Management on Speed Test Measurements", arXiv 2511.19213v2, 2026.

Row BANDRECHECK read code, not data: Chromium `141.0.7390.37` `net/quic/quic_context.cc` (SHA-256 of the file
`fe93bc18…`) and `net/quic/dedicated_web_transport_http3_client.cc` (`50c0821a…`) from chromium.googlesource.com;
quinn-proto 0.11.18 and quinn 0.11.11 as `scripts/patch_crate.sh` pins them (crates.io, `a9746dbd…`, `0c1a41e4…`).

Not used: Huang et al., "An In-depth Study of LTE", SIGCOMM 2013 (the authors' host failed TLS verification),
Ofcom's home broadband reports and *Mobile Matters* 2026 (403), Cloudflare Radar's quality figures and NDT after
2024-03 (an account needed); all are named so a later reader can add them.
