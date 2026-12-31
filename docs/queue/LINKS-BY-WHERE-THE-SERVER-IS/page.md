# Links by where the server is

*2026-12-31, LINKS-BY-WHERE-THE-SERVER-IS; research and arithmetic only, nothing run on our machines.* Scripts, outputs
and per-pair rows: [`lab/link-conditions/`](https://github.com/dary-dc/wt-pacs/tree/claude/link-data-audit/lab/link-conditions)
on `claude/link-data-audit` (PR 1106). Labels: **(M)** a summary of someone else's measurement by our scripts,
**derived** arithmetic on (M), **theory**, **quoted**.

*Corrected in place 2026-12-31 (LINKS-BY-WHERE-THE-SERVER-IS-FIX, from
[the review's](../LINKS-BY-WHERE-THE-SERVER-IS-REVIEW/findings.md) B1 and m1–m4):* the margin of 6 MiB is given at the
pair p90 path beside the median (`by_place.py` now prints both); "tile means" where it said "tests"; the Cubic wait
called an upper bound; f140's W and the uplink's queue recomputed. The choice, the rules compared and §6's links are
unchanged.

**Question.** For each place a server may be, which rate, round trip, loaded round trip and loss does a reader have,
and which send window W fits most of them? **Decides:** W's size, the lab's links, and the links the design is judged on.
**Outcomes:** one W fits every place that matters → it replaces 4 MiB; no single W fits → a rule per deployment, or a W
picked from the handshake's round trip.

## 1. Where a server may be

| case | what sets the path | path beyond the reader's near server, from Uruguay (M) |
| --- | --- | --- |
| same city or hospital network | the reader's access | 0 ms; a workstation on the hospital's LAN, ~1 ms |
| elsewhere in the country, on an ordinary business line | the access, a domestic path, **the server's uplink** | 4 ms: the p90 over the country's anchors to its main city (AR 40, BR 33, CL 9) |
| a neighbouring country | an international path | Buenos Aires 11, São Paulo 27 ms |
| the nearest cloud regions | the provider's region | São Paulo 27, Santiago 45 ms |
| a cloud region in North America or Europe | an intercontinental path | Ashburn (us-east) 133, Frankfurt 167, Madrid 133 ms |

**Cloud regions near the Mercosur countries, from the providers' own pages, read 2026-12-31 (quoted):**

* *AWS* ([regions](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html)): "sa-east-1 South
  America (São Paulo)", "mx-central-1 Mexico (Central)". Local Zones
  ([locations](https://aws.amazon.com/about-aws/global-infrastructure/localzones/locations/)): "Buenos Aires, Argentina
  us-east-1-bue-1a US East (N. Virginia)", "Santiago, Chile us-east-1-scl-1a", "Lima, Peru us-east-1-lim-1a", "Bogotá ,
  Colombia us-east-1-bog-1a" — compute near the reader, its parent region in Virginia.
* *Google Cloud* ([regions and zones](https://cloud.google.com/compute/docs/regions-zones)): "southamerica-east1-a Osasco,
  São Paulo, Brazil", "southamerica-west1-a Santiago, Chile", "northamerica-south1-a Queretaro, Mexico".
* *Azure* ([regions list](https://learn.microsoft.com/en-us/azure/reliability/regions-list)): "Brazil South … Sao Paulo
  State Brazil", "Brazil Southeast … Rio", "Chile Central … Santiago Chile", "Mexico Central … Querétaro State Mexico".
* *Oracle* ([regions](https://docs.oracle.com/en-us/iaas/Content/General/Concepts/regions.htm)): "sa-saopaulo-1 Sao Paulo",
  "sa-vinhedo-1 Vinhedo", "sa-santiago-1 Santiago", "sa-valparaiso-1 Valparaiso", "sa-bogota-1 Bogota".

No provider lists a region in Uruguay, Argentina, Paraguay or Bolivia. The nearest regions to Montevideo are São Paulo
and Santiago. No RIPE Atlas anchor sits inside a provider's South American region, so **São Paulo's and Santiago's
datacenter anchors stand in for those regions** (a proxy: same city, not the provider's network). A published
cross-check, RIPE Atlas probes to the closest datacenter of each provider in 2020 (quoted, Corneo et al., *Surrounded
by the Clouds*, WWW 2021): "75% of probes in Africa and Latin America achieve less than 100 ms access latency to the
cloud".

## 2. The data, method and date

* **Rates, idle and loaded RTT:** Ookla's open tiles, 2026 Q3 (the newest; the hashes `SHA256SUMS` pins), cut by
  **country borders** (Natural Earth 1:10m admin-0, v5.1.2, `ISO_A2_EH`; a tile counts where its centre falls),
  test-weighted percentiles of tile means (`by_place.py`, `out-by-place.txt`). *Cellular* is Ookla's mobile set, *fixed*
  its fixed set (home lines, most over Wi-Fi). Tile means are narrower than the per-test spread (§Audited in
  `link-conditions.md`: the per-test p10 lies lower).
* **One flow, single-server:** M-Lab NDT daily country statistics, 2024-01-01 to 03-26 (`mlab_stats.py`, `out-mlab.txt`).
* **Round trips between places:** RIPE Atlas's public anchoring mesh pings, one UTC day, 2026-12-30 (`atlas_rtt.py`,
  `out-atlas.txt`, `pairs-mesh-2026-12-30.tsv`): from every live anchor in nine reader countries to 2–4 anchors per
  place; the median over source anchors of each pair's median `min` of 3 pings. Anchors live in datacenters: the path,
  without the reader's access. Paraguay has no live anchor, so its row comes from ordinary probes
  (`pairs-probes-2026-12-30.tsv`), **access included**, which double-counts ~5–20 ms. Targets that answered under half
  their pings (one each in Ashburn and Frankfurt, among them the one AWS anchor) are left out.
* **Loss:** not known for a reader under load. Idle pings lost (M): 0.00–0.50 % between datacenters; 0.0–1.4 % from
  ordinary probes (Brazil 1.1 %, Paraguay 1.2–1.4 %). Ookla publishes none.
* **A business line's uplink:** no regulator's or study's distribution of business-line rates was found; **not known**.
  The fixed tiles' upload stands in for an ordinary line (M), labelled so.
* `m = tile idle RTT + path`; `W needed = R × (m + 25 ms) + 128 KiB` (the design's formula, LIST-DESIGN §W).

## 3. What readers have (M, Ookla 2026 Q3, by borders, p10 · p50 · p90)

| readers in | cellular down Mbit/s | idle ms | loaded ms | fixed down | fixed up | idle | loaded |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Uruguay | 18.7 · 191 · 550 | 15 · 22 · 38 | 290 · 539 · 1 772 | 100 · 233 · 359 | 26 · **45** · 97 | 3 · 6 · 22 | 74 · 220 · 464 |
| Argentina | 10.4 · 50 · 274 | 16 · 30 · 65 | 370 · 695 · 2 298 | 66 · 202 · 292 | 22 · 130 · 204 | 5 · 11 · 27 | 141 · 299 · 567 |
| Brazil | 37.5 · 245 · 437 | 15 · 23 · 49 | 400 · 665 · 1 363 | 154 · 308 · 400 | 95 · 192 · 273 | 3 · 7 · 15 | 114 · 215 · 362 |
| Paraguay | 9.3 · 38 · 176 | 18 · 30 · 55 | 438 · 825 · 1 856 | 85 · 259 · 328 | 30 · 153 · 236 | 4 · 8 · 19 | 102 · 209 · 386 |
| Bolivia | 8.1 · 60 · 200 | 17 · 24 · 42 | 885 · 1 508 · 2 642 | 49 · 110 · 159 | 20 · 50 · 81 | 6 · 11 · 26 | 165 · 314 · 529 |
| world | 18.2 · 104 · 309 | 17 · 26 · 52 | 405 · 825 · 1 879 | 40 · 218 · 468 | 20 · 116 · 303 | 5 · 10 · 26 | 116 · 251 · 526 |

Chile, Peru, Colombia and Ecuador are in `out-by-place.txt`. M-Lab's one-flow medians are lower (Uruguay 82.7 Mbit/s,
minRTT 15.9 ms; Paraguay 23.8 and **50 ms**, Bolivia 14.8 and 56 ms: no M-Lab server in those two, so the path abroad is in
its minimum, M). **Uruguay's fixed uplink is narrow:** a median of 45 Mbit/s against 130–192 in its neighbours (M).

## 4. W needed by place (M and derived; `out-by-place.txt`)

Share of tile means (test-weighted) a fixed W fills (R × (m + 25 ms) + 128 KiB ≤ W), cellular / fixed, at 4 · 6 · 8 ·
10 MiB; *p90* rows take the pair p90 of `out-atlas.txt` as the path, for the low cells:

| readers in | server in | path ms | cellular | fixed |
| --- | --- | --- | --- | --- |
| UY | same city | 0 | 98 · 100 · 100 · 100 | 100 · 100 · 100 · 100 |
| UY | Buenos Aires | 11 | 91 · 99 · 100 · 100 | 100 · 100 · 100 · 100 |
| UY | São Paulo | 27 | 86 · 95 · 99 · 100 | 98 · 100 · 100 · 100 |
| UY | São Paulo, p90 | 29 | 84 · 95 · 99 · 100 | 98 · 100 · 100 · 100 |
| UY | Santiago | 45 | 71 · 89 · 98 · 99 | 92 · 100 · 100 · 100 |
| UY | Santiago, p90 | 79 | 60 · 82 · 89 · 95 | 73 · 96 · 100 · 100 |
| UY | Ashburn | 133 | 48 · 63 · 72 · 86 | 34 · 74 · 94 · 98 |
| UY | Frankfurt | 167 | 43 · 55 · 66 · 81 | 21 · 55 · 81 · 95 |
| AR | in the country | 40 | 94 · 99 · 100 · 100 | 100 · 100 · 100 · 100 |
| AR | Montevideo | 23 | 97 · 100 · 100 · 100 | 100 · 100 · 100 · 100 |
| AR | São Paulo | 38 | 95 · 99 · 100 · 100 | 100 · 100 · 100 · 100 |
| AR | Santiago | 36 | 95 · 99 · 100 · 100 | 100 · 100 · 100 · 100 |
| AR | Santiago, p90 | 129 | 79 · 90 · 95 · 98 | 47 · 92 · 99 · 100 |
| AR | Ashburn | 153 | 77 · 86 · 93 · 97 | 37 · 78 · 98 · 100 |
| BR | in the country | 33 | 85 · 97 · 99 · 100 | 98 · 100 · 100 · 100 |
| BR | Montevideo | 28 | 88 · 98 · 99 · 100 | 99 · 100 · 100 · 100 |
| BR | Montevideo, p90 | 69 | 58 · 87 · 96 · 99 | 55 · 98 · 100 · 100 |
| BR | São Paulo (a reader in São Paulo) | 2 | 97 · 99 · 100 · 100 | 100 · 100 · 100 · 100 |
| BR | Santiago | 51 | 71 · 94 · 98 · 99 | 87 · 100 · 100 · 100 |
| BR | Santiago, p90 | 83 | 50 · 81 · 94 · 98 | 38 · 94 · 99 · 100 |
| BR | Ashburn | 118 | 37 · 63 · 85 · 94 | 19 · 59 · 95 · 99 |
| PY | Montevideo | 51 † | 98 · 100 · 100 · 100 | 98 · 100 · 100 · 100 |
| PY | São Paulo | 20 † | 99 · 100 · 100 · 100 | 100 · 100 · 100 · 100 |
| BO | Montevideo | 63 | 98 · 100 · 100 · 100 | 100 · 100 · 100 · 100 |
| BO | São Paulo | 81 | 96 · 100 · 100 · 100 | 99 · 100 · 100 · 100 |
| CL | São Paulo | 52 | 99 · 100 · 100 · 100 | 25 · 94 · 100 · 100 |
| world | + 50 ms | 50 | 91 · 97 · 99 · 99 | 81 · 96 · 99 · 100 |
| world | + 150 ms | 150 | 68 · 84 · 91 · 95 | 41 · 60 · 77 · 88 |

† from ordinary probes, access included. Every other row, every p90 and the associated states are in the file. The
spread is wide to Santiago (UY p10 · p50 · p90 34 · 45 · 79 ms, bimodal by target anchor; BR 49 · 52 · 83), and which
datacenter a provider's region sits nearest is not known. BR to São Paulo at 2 ms is a median over source anchors,
most of them in São Paulo: it stands for a reader in São Paulo; the across-the-country row (33 ms, that pair's p90)
stands for a Brazilian reader elsewhere. The other medians over anchors carry the same caveat, less.

**The rate a W allows,** (W − 128 KiB) ÷ (m + 25 ms) (**derived**), at m = 26 ms (near), 49 (Uruguay's cellular reader to
São Paulo), 139 (its fixed reader to Ashburn), 189 (its cellular reader to Frankfurt):

| W | 26 ms | 49 ms | 139 ms | 189 ms |
| --- | --- | --- | --- | --- |
| 4 MiB | 637 Mbit/s | 439 | 198 | 152 |
| 6 MiB | 966 | 666 | 301 | 230 |
| 10 MiB | 1 624 | 1 119 | 505 | 387 |

A W short of the need costs the reader only the rate above this ceiling: with 4 MiB and the server 139 ms away, a 1.64
MB frame takes 66 ms where a 395 Mbit/s link (Uruguay's cellular p75) would take 33 (derived).

**The server's uplink** (**derived**). Behind an ordinary Uruguayan fixed line (upload p10 · p50 · p90: 26 · 45 · 97
Mbit/s, M) one reader is held to that rate, so it needs only 0.28 · 0.40 · 0.71 MiB; a 4 MiB W there queues up to
(W − R·m) ÷ R = 1.27 · 0.72 · 0.32 s at m = 26 ms **in the server's own router** under a controller that fills the queue. Shared by k readers, each
needs less still. A hospital LAN at 1 Gbit/s and ~1 ms needs 3.2 MiB, all of it the 25 ms acknowledgement bound (theory:
acknowledgements on a LAN come sooner, so less).

**What a W costs.** *Memory:* at most W per connection that is being filled: 0.39 · 0.59 · 0.98 GiB for 100 readers at
4 · 6 · 10 MiB, 3.9 · 5.9 · 9.8 GiB for 1 000 (derived, an upper bound: all filling at once). *Wait*, only under a
controller that fills the network queue (Cubic), (W − R × m) ÷ R, median over tile means, `out-options.txt`, **an upper
bound** (it takes the bottleneck's queue as never shorter than W): Uruguay's cellular readers, server in the city, 148 ms
at 4 MiB, 234 at 6, 415 at 10; Argentina's, 631 · 964 · 1 301 at 4 · 6 · 8 MiB. Capped at each tile's loaded − idle
RTT (Ookla's loaded figure, M; [`sensitivity-out.txt`](../LINKS-BY-WHERE-THE-SERVER-IS-REVIEW/sensitivity-out.txt)):
Uruguay's 140 · 216 ms at 4 · 6 MiB, Argentina's 435 · 490, Bolivia's 489 · 674 (from 541 · 825); Brazil's move under
20 ms. The bound errs against a larger W.
Under a controller that keeps the queue short W is never reached and costs memory only (theory, LIST-DESIGN §W).

## 5. The rules compared, simplest first (`out-options.txt`)

1. **One W.** 6 MiB fills ≥ 89 % of tile means at the median path, ≥ 81 % at the p90, cellular and fixed, for
   readers in every Mercosur member (Uruguay, Argentina, Brazil, Paraguay, Bolivia) with the server anywhere measured
   in South America: in the city, the country, a neighbour, São Paulo or Santiago (the low cells: Uruguay's cellular
   readers to Santiago, 89 % · 82 %, and Brazil's, 94 % · 81 %, at the median · p90 path; rounded, the p90 low is
   80.9 %); ≥ 95 % for a server in São Paulo at either (the low, Uruguay's cellular readers, 94.9 · 94.8 %). 4 MiB
   drops to 71–88 % in six of those cells at the median path (Uruguay and Brazil to Santiago, cellular, and Brazil's
   fixed, 87 %; Uruguay to São Paulo; Brazil across the country and to Montevideo), and to 38–85 % in thirteen at the
   p90 path (the lowest Brazil's fixed lines to Santiago, 38 %; Uruguay's phones to São Paulo 84 %). 6 MiB beats 4 MiB by
   9–57 points in every one of those cells. With the server in North America or Europe 6 MiB fills
   from 19 % (Brazil's fixed lines to Frankfurt) to 100 % (Bolivia's to Ashburn), 8–10 MiB is needed for 90 % in most cells, and Uruguay's cellular readers stay at 81–86 % even at 10; there
   6 MiB still allows 230–301 Mbit/s, above the cellular medians of UY, AR, PY and BO and Uruguay's fixed median;
   Brazil's cellular median is 245 Mbit/s (§3), and its cellular reader to Frankfurt (m = 23 + 198 ms) is capped at
   200 Mbit/s (derived).
2. **A setting per deployment.** An operator's rule: W = (the fastest common reader rate) × (round trip to the
   farthest readers + 25 ms) + 128 KiB; e.g. 4 MiB in the readers' country, 6 MiB within South America, 10 MiB on
   another continent. It wins only for a server abroad, at the price of a setting that someone must get right.
3. **W from the handshake's round trip**, once, never moved: W = C × (h + 25 ms) + 128 KiB. Its coverage does not move
   with distance (it is the share of tests under C: at C = 400 Mbit/s, 82 % of Uruguay's cellular tests and 96.5 % of
   Argentina's, M), and a near reader gets a small W (2.6 MiB at 26 ms). The code is one call after the handshake
   (`set_send_window`, as `server/src/transport/lab_levers.rs` already calls it); h is read once, so a handshake
   behind a queue sets a larger W (theory). At C = 400 its median wait under Cubic (the same upper bound) is below a fixed 4 MiB's for
   near readers and above it for far ones (Argentina in the country: 742 against 591 ms).

**Verdict (scope: the Mercosur members' readers, Ookla's tile means of 2026 Q3, one day of Atlas round trips, no
phone, no loss).** Rule 1 at **6 MiB** fits most cases: every server place in South America measured, both reader
kinds, ≥ 89 % at the median path, ≥ 81 % at the p90; ≥ 95 % for a server in São Paulo at either. It replaces the proposed 4 MiB. Rule 2 adds nothing in the region; rule 3 is not needed for the region and is
the one to try if a deployment on another continent becomes a target. Neither is proposed now.

**Proposed line for LIST-DESIGN §W** (the row proposes, it does not edit the page): "Its size: **6 MiB, fixed**
(LINKS-BY-WHERE-THE-SERVER-IS): it fills ≥ 89 % of the Mercosur members' readers (tile means), cellular and fixed, at the
median path, ≥ 81 % at the p90, for a server anywhere in South America; ≥ 95 % for a server in São Paulo at either;
4 MiB drops to 71 % at the median path and 38 % at the p90 with the server in Santiago. A server on another continent caps the
rate at 230–300 Mbit/s."

## 6. The links to judge the design on

| link | rate | round trip | network queue | what it stands for (M) | replaces |
| --- | --- | --- | --- | --- | --- |
| **r40** | 20 Mbit/s | 40 ms | 170 packets (~100 ms) | the slow common reader: cellular p10–p25 in Argentina, Paraguay, Bolivia, the world | kept |
| **c725** | 103 Mbit/s | 26 ms | 725 ms | cellular, server in the reader's country: rate near the world median, queue near Uruguay's and Brazil's | kept |
| **c55** | 103 Mbit/s | 55 ms | 725 ms | c725 with the server one neighbour away (São Paulo, Buenos Aires, Santiago) | new |
| **f230** | 230 Mbit/s | 10 ms | 200 ms | fixed, server in the country: Uruguay's and the world's fixed median, loaded ~220 ms | f20 |
| **f140** | 230 Mbit/s | 140 ms | 200 ms | fixed, server in a North American region: the case that sizes W (4.7 MiB at Uruguay's median) | new |
| **r150** | 20 Mbit/s | 150 ms | 170 packets | a slow reader and a far server | kept, last |

f20 (100 Mbit/s, 20 ms) sits under every Mercosur fixed median and its server distance matches none of the cases.
Whether the lab host sustains 230 Mbit/s through `link_impair.py` is **owed** before f230 and f140 are run; claim
nothing past where it saturates. No link here has the radio's loss.

## Limits

Tile means, not tests; Ookla's own servers are near the reader, so the idle RTT is the access plus a short path.
One day of Atlas pings, datacenter to datacenter, and datacenter anchors standing for cloud regions. Paraguay's paths
include its probes' access. No business-line rate, no loss under load, no phone, nothing measured on our product.

## Result, in plain words, for the owner

How big W must be depends on how far the reader is from the server, so I measured how far that is for each place a
PACS might sit, using public data only: Ookla's speed tests cut by each country's borders, and one day of RIPE Atlas
round trips between datacenters. From Uruguay, Buenos Aires is 11 ms away, São Paulo (the nearest cloud regions of all
four large providers) 27 ms, Santiago 45 ms, Virginia 133 ms and Frankfurt 167 ms; nobody has a cloud region in
Uruguay, Argentina, Paraguay or Bolivia. With those distances added to each reader's own link, a W of 6 MiB is enough
for at least 89 % of the phone and home lines (Ookla's averages per map tile, weighted by their tests) in every
Mercosur member whenever the server is in South America, at the typical distance; at the slow end of the measured
distances (the p90) that becomes at least 81 %, and it stays at 95 % for a server in São Paulo, where all four providers
have a region. The distance to Santiago varies most, and which of its datacenters a provider's region sits nearest is
not known. The 4 MiB proposed earlier falls to about 71 % when the server is in Santiago (38 % at the slow end) and 86 %
for Uruguayan phones reaching São Paulo. A server in North America or Europe would want 10 MiB, but even then 6 MiB lets a reader go at 230–300 Mbit/s,
faster than most of them can. So I propose one fixed 6 MiB and no per-deployment setting. Its price is memory (up to
about 600 MB for 100 readers loading at once) and, only if a controller like Cubic fills the network's queue, a longer
wait (the figures given are an upper bound). Two other things came out: Uruguay's home lines upload slowly (median 45 Mbit/s), so a server on an ordinary
Uruguayan line is held to that and needs far less than 6 MiB; and the lab's 100 Mbit/s "fast" link is slower than a
typical home line here, so I propose replacing it with 230 Mbit/s links near and far.
