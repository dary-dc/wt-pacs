# Which link figures may size a design for our readers

*LINK-DATA-AUDIT, 2026-12-31, research and arithmetic only: nothing was timed on any rig, device or site of ours.*
*S* a source quoted or read, *M* a summary computed here from an open dataset by a named script, *D* arithmetic on
sourced numbers, *T* theory. The raw rows and scripts are beside this page: `joint.py`, `wneeded.py`, `cond.py` and
their `out-*.txt`, the reruns `out-ookla-mobile.txt` and `out-mlab.txt`, the fetched files' hashes
`fetched-2026-12-31.sha256`. The page corrected is `docs/transport/link-conditions.md` on `claude/link-data-audit`.

**Decides:** the target links, W's size (`LIST-DESIGN/page.md` §4) and the lab's links.

## The answer, short

* **Reliable: yes, as what each source says it is.** Every pinned dataset hashes as pinned and both summary scripts
  give every figure of §Link profiles again (M). Three papers' PDFs are re-served with other bytes; the figures quoted
  from them were found again, verbatim. One (Sui et al.) refuses a scripted fetch and was not re-read.
* **Recent: the Ookla tiles are (2026 Q3, the newest quarter); M-Lab's are not** (2024-01-01 to 03-26, and the
  statistics API holds no 2025 or 2026 series, 404 on 2026-12-31). No newer regulator's distribution with a method
  could be read (Ofcom 403 again).
* **Valid for us: the medians, with a small correction; the tails and the pairings, no.** Three things the page
  did wrong, each fixed in it:
  1. **The tails are tile means, and too narrow.** A tile is the mean of its tests. Tiles that hold one test, a
     per-test sample of sparse places, put the cellular p10 at 4.4 Mbit/s against 18 for tile means, and 30 % of
     tests under 20 Mbit/s against 11 % (M). The truth for a reader lies between (T: sparse places are slower).
  2. **A p90 rate and a p90 round trip are not one link.** The fastest tenth of cellular tiles has an idle round trip
     of 20 ms at its median and 38 at its p90, not 52; the slowest tenth has 36 and 85, and 1.8 s loaded (M). Slow and
     far go together: tiles at or under the p10 rate and at or over the p90 RTT hold 2.7 % of tests, not the 1 % of
     independence (M). The joint figure to be had is per tile, not per test.
  3. **The rate is many connections to a near server.** One flow to a far one reads less, but by little at our round
     trips: NDT7 reads 90 % of a 100 Mbit/s link at 100 ms and 83 % at 200 ms, where Ookla reads ~100 % (S, lab,
     MacMillan et al.). So one session is ~0.8–1.0 × the tile rate at RTT ≤ 200 ms (D). NDT's lower medians (27–85)
     are a different population and date, not mostly the one stream (D, from the same paper's paired tests).
* **W: the server's distance decides it, not the link's percentile.** With R and RTT taken from the same tile, W
  needed at the p90 is 2.0 MiB on cellular and 2.1 on Wi-Fi to a near server, not 3.1 (M). 4 MiB covers 96–99 % of
  tests with the server ≤ 20 ms beyond the near one, 81–91 % at +50 ms and 55–79 % at +100 ms (world; US Wi-Fi less).

## 1 · Each source: who, when, how, what it leaves out

| source | who, when | how | leaves out | its own warning, verbatim |
| --- | --- | --- | --- | --- |
| Ookla open tiles, 2026 Q3 | Ookla; tests 2026-07-01 to 09-30 | the Speedtest apps for Android and iOS, GPS-located; per ~610 m tile, the mean of its tests | the per-test spread; desktops and browsers; places Ookla stopped publishing (2026-04-16) | "Download speed, upload speed, and latency are collected via the Speedtest by Ookla applications for Android and iOS and averaged for each tile." "data accessed at different times may result in variation in the total number of tests, tiles, and resulting performance metrics." "supported regions have been updated. Users may notice that certain geographic areas are no longer available" (README, `master` = `71a1575a`'s text, read 2026-12-31) |
| Ookla's method | Ookla's methodology guide, "Last Updated \| October 15, 2025" | "a client and server testing engine that dynamically scales the number of connections to multiple servers, in order to saturate"; servers "in every country and major population center" | one flow; a far server | loaded latency is "the interquartile mean … of the latency tests taken during the download and upload portions of a Speedtest", "measured when the connection's bandwidth is fully saturated by another flow" — "an approximation of how a network performs under poor conditions" |
| M-Lab NDT, statistics API | M-Lab; 2024-01-01 to 03-26 | one TCP stream for 10 s to a server at an exchange point, from many integrations; fixed and mobile mixed | loss; access kind; 2024-03-27 onward | "it would be most precise to say that M-Lab's NDT test measures 'single stream performance' or 'bulk transport capacity'" (M-Lab blog, 2019-03-26) |
| MacMillan et al., SIGMETRICS 2023 (arXiv 2205.12376v2) | Univ. of Chicago; lab, and 80 000 paired tests in 126 US homes over nine months | Ookla and NDT7 side by side, controlled RTT | phones on cellular | "Ookla and NDT7 report similar speeds when the latency between the client and server is low. When latency is high (>200ms), NDT7 and Ookla report speeds that differ by at least 12% and up to 56%." "NDT7 reports a single connection's fair share of capacity, whereas Ookla reports the results of a more aggressive approach" |
| Ray et al., arXiv 2511.19213v2, 2026-05-11 | Univ. of Chicago and others; lab only | NDT and iperf3 behind FIFO, CoDel, FQ-CoDel | any field figure | "the sensitivity of these metrics to basic network configurations such as Active Queue Management (AQM) remains poorly understood" |
| FCC MBA 13th, Narayanan, Fezeu, Walelgne, Gimenez, Lauridsen, Sharma, Corneo, Dang, Hassan, Huang, Flach | as in the page's table | as there | as there | unchanged; Sui et al. not re-read (403) |

**Pins (2026-12-31).** Both parquets, the six M-Lab files, both FCC PDFs and Narayanan, Fezeu, Sharma, Corneo, Dang:
`OK` against `SHA256SUMS` at `e0dd6d4f`. Walelgne, Lauridsen, Gimenez: other bytes from the same URLs; re-found
verbatim: "Only 2.4% of them lost at least a single packet."; "The average interruption time, which is at least equal
to the handover execution time, lays within a 24-29 ms interval."; "a data interruption at each handover of 40 ms at
the median level". `ookla_tiles.py` and `mlab_stats.py` rerun at that commit give every figure on the page (M).

## 2 · Valid for us: what each figure overstates or understates

Our reader: a phone or a workstation reading images over one connection from one server, often far, for minutes.

| figure | for our reader it | by how much, where a source says |
| --- | --- | --- |
| rate, tile median | overstates a little: many connections, near server | one flow ~0.9 × at 100 ms, ~0.83 × at 200 ms (S, lab, 100 Mbit/s); Ookla 0–5 % higher in a median 73.8 % of a US home's paired tests (S) |
| rate, tile p10 | **overstates the slow tail**: tile means | per-test p10 between 4.4 and 18 Mbit/s on cellular, 9.5 and 40 on Wi-Fi (M, single-test tiles; T for "between") |
| rate, tile p90 | understates the fast tail (means) | not known; matters only for W |
| idle RTT | understates: a near server | add the path to the region: < 10 ms in-country with a region, 10–40 ms in most others, 40–100 in 53 countries (S, Corneo) |
| loaded RTT | is the buffer's depth under a saturating many-flow load to a near server, not the queue one controller builds | our default (`bbr`) is built not to fill it (T); Cubic fills it (the page, item 2); the value moves with AQM (S, Ray) |
| p90 rate with p90 RTT | **names a rare link** | fastest tenth: idle p50 20 ms, p90 38 (M); per-tile BDP p90 1.05 MB against 2.0 MB from the two p90s (M, D) |
| loss | not known for phones | unchanged |
| NDT medians | understate today's links: 2024, mixed access, browsers | not known |

**Is a joint figure to be had?** Per tile, yes: each tile's rate, idle and loaded RTT are means over the same tests,
so their products are a tile's own BDP and queue (`joint.py`, M). Per test, no: the dataset does not publish tests.
A per-tile product is the mean of rates times the mean of RTTs, not the mean of products (T: off where rate and RTT
covary inside a tile).

## 3 · Recent and better (searched 2026-12-31)

* **Taken:** MacMillan et al. (method, dates, paired field data) for the one-flow correction; Ookla's methodology
  guide (2025-10-15) for what the loaded latency is; the tiles themselves for Spain and Latin America (§4).
* **Named, not used:** Ofcom *Mobile Matters* 2026 (crowdsourced, Aug 2025 – Jul 2026, by search; the PDFs 403 to a
  scripted fetch); CNMC's speed test (no published distribution with a method found); Cloudflare Radar's quality
  figures (API token needed); M-Lab NDT 2025–2026 (BigQuery only, account needed); FCC MBA after the 13th (none
  found); Ray et al. (lab only: a warning, no field figure).
* **Nothing found** with a method and a date for one-flow rate to a far server from phones, nor for loss on phones.

## 4 · The profiles rebuilt

Ookla tiles 2026 Q3, test-weighted over tiles, p10 · p50 · p90 (M, `joint.py`, `cond.py`); boxes are latitude and
longitude boxes, not borders. Confidence: **high** a source's own figure as defined; **moderate** a correction from a
lab or another population; **low** a bracket; **not known**.

| link | rate down, Mbit/s | idle RTT, near server, ms | loaded RTT (down), ms | queue under load | confidence |
| --- | --- | --- | --- | --- | --- |
| cellular, world | 18 · 103 · 309 tile means; per test p10 4.4–18 | 17 · 26 · 52 | 405 · 825 · 1 879 | 2.4 · 9.6 · 28 MB per tile | median high; p10 low |
| cellular, slowest tenth of tiles | median 10.1 | 36 (p90 85) | 1 800 | — | high, per tile |
| cellular, fastest tenth of tiles | median 412 | 20 (p90 38) | 529 | — | high, per tile |
| cellular, Spain | 17 · 133 · 376 | 17 · 31 · 65 | 397 · 820 · 1 783 | 12.6 MB median | as world |
| cellular, South America | 19 · 117 · 356 | 16 · 26 · 50 | 446 · 889 · 1 897 | 13.3 MB | as world |
| cellular, Mexico, Central America, Caribbean | 11.5 · 52 · 175; 48 % of tests in tiles < 50 | 17 · 31 · 65 | 509 · 1 063 · 2 240 | 6.5 MB | as world |
| Wi-Fi, world | 40 · 218 · 468; per test p10 9.5–40 | 5 · 10 · 26 | 116 · 251 · 526 | 1.3 · 6.0 · 14 MB | median high; p10 low |
| Wi-Fi, Spain | 109 · 328 · 514 | 4 · 9 · 24 | 111 · 236 · 542 | 8.4 MB | as world |
| Wi-Fi, South America | 115 · 288 · 398 | 4 · 7 · 18 | 123 · 233 · 405 | 7.6 MB | as world |
| Wi-Fi, Mexico, Central America, Caribbean | 57 · 170 · 257 | 5 · 9 · 27 | 169 · 309 · 523 | 6.1 MB | as world |
| one session, far server | ~0.8–1.0 × the rows above at RTT ≤ 200 ms | + 0–100 ms path | not known | not known | moderate |
| loss, phones | — | — | — | — | not known |

## 5 · Where a changed figure is used, and its new value

* **`LIST-DESIGN/page.md` §4, W's table** (proposed lines; the spec's page is not edited by this row): W needed =
  R × (m + 25 ms) + 128 KB per tile, p50 · p90 (M, `wneeded.py`):

  | server beyond the near one | cellular, world | Wi-Fi, world | Wi-Fi, US | 4 MiB covers (cellular / Wi-Fi, world) |
  | --- | --- | --- | --- | --- |
  | + 0 ms | 0.77 · 2.0 MiB | 1.0 · 2.1 | 1.8 · 2.9 | 98.5 % / 99.3 % |
  | + 20 ms | 1.0 · 2.8 | 1.6 · 3.2 | 2.8 · 4.3 | 96.2 / 95.7 |
  | + 50 ms | 1.4 · 3.9 | 2.3 · 4.9 | 4.1 · 6.5 | 90.7 / 80.5 |
  | + 100 ms | 2.0 · 5.7 | 3.7 · 7.7 | 6.5 · 10.2 | 79.0 / 54.7 |

  By region (`out-wneeded.txt`): Spain needs more than the world at every distance (Wi-Fi p90 2.3 MiB at + 0 ms, 5.3 at + 50), South America about the world's on cellular and less on Wi-Fi, Mexico's box less. One flow's rate
  (×0.8–1.0) lowers each by up to a fifth (D). The rows "cellular, the 90th percentiles, 309, 52 → 3.1 MB" and
  "Wi-Fi … 468, 26 → 3.1 MB" pair two tails and go; "cellular in the US, 625, 55 → 6.4 MB" is, per tile, the US cellular p90 with the server 20 to 50 ms beyond the near one (5.4 and 7.6 MiB).
  **The proposal (4 MiB) holds for a server in or near the reader's region**; for a far one no W ≤ 8 MiB fills 90 %
  of Wi-Fi links, and a 4 MiB cap there is 186 Mbit/s at 150 ms (the spec's own table) — whether that costs a reader
  is what they need, not what the link carries. No decision moves; the line the spec needs is the server's distance.
* **The lab's links.** r40 and r150 (20 Mbit/s): near the per-test p25 (15 Mbit/s in single-test tiles), **not the
  slow tail**, which is ~5–10 Mbit/s with ~36 ms idle and ~1.8 s loaded (M). c725 (103 Mbit/s, 725 ms buffer): the
  cellular median, holds (825 − 26 ms ≈ 0.8 s of queue, D). The fast link (218 Mbit/s): the Wi-Fi median, holds.
  **No fix row:** the decisions that the slow tail could move were taken on theory that already has a 5 Mbit/s
  column (`LIST-FINISH-OR-CANCEL/page.md`, the finish rule's saving: 1.7 / 3.4 s for a 2.15 MB frame, derived), and
  W does not bind below ~90 Mbit/s at 150 ms; what the rows measured at 20 Mbit/s is scoped to 20 Mbit/s, the p25.
  A trial that wants the slow tail adds a cell of ~5 Mbit/s, ~36 ms idle, ~1.8 s buffer.
* **`controllers.md` §The links:** "the cellular p10 18 Mbit/s, 52 ms" pairs the p10 rate with the p90 RTT; the
  slowest tenth is 10 Mbit/s, 36 ms idle, 1.8 s loaded (M). Its p10 cells assume a 725 ms buffer; the slow tail's is
  ~1.8 s. That deepens Cubic's queue there and moves no choice (`bbr` stays the default, T).
* **`links-and-needs.md`** (rate and RTT per link kind): medians unchanged; its p10s are tile means (low confidence).
* **`docs/native/quic-compared.md`, `quic_streams.py`** (18 · 103 · 309 cells; 309 Mbit/s with 92 ms): the 309/92
  cell is the fastest tenth with a far server (+54 to +72 ms beyond its idle RTT), a real link, not a near one (D). No choice moves.
* **`docs/app`, `docs/client`** carry no figure of §Link profiles (grep, 2026-12-31).

## 6 · For the owner, in plain words

The figures the design was sized from are honest copies of what Ookla and M-Lab publish, and they reproduce. Ookla's
are recent; M-Lab's are from early 2024. But they answer a different question from ours: how fast a phone's link is
when a speed test hits a nearby server with many connections, averaged over a city block. For a typical reader that
is close enough: one connection to a far server gets nine tenths of it or more. Three things were wrong in how we used
them. The slow readers are slower than the page said, because averaging a block hides its worst tests: the slowest
tenth may be at 5 Mbit/s, not 18. A fast link and a long round trip were treated as one link when they rarely go
together, which made the window look bigger than it needs to be. And what decides the window is how far the server is
from the reader: with the server in the reader's region, 4 MiB is enough for nearly everyone; with it an ocean away,
no window up to 8 MiB is enough for the fastest Wi-Fi, and whether that matters depends on what a reader needs, not on
what the link can carry. The lab's slowest links are not the slow tail, but the design's choices there already rest on arithmetic that includes 5 Mbit/s, so nothing has to be rerun for them.
