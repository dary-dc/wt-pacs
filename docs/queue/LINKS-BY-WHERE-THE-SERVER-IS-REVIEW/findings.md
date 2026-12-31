# LINKS-BY-WHERE-THE-SERVER-IS-REVIEW: findings

*2026-12-31, blind (this session wrote none of the work); reading and recomputation only, nothing measured on our
machines.* Reviewed: `docs/queue/LINKS-BY-WHERE-THE-SERVER-IS/page.md` on the ledger; `lab/link-conditions/`,
`docs/transport/link-conditions.md` §By where the server is and the `docs/transport/design.md` line on
`claude/link-data-audit` at `999c6df38` (PR 1106). Labels as the page's: **(M)** our scripts on others' measurements,
**derived**, **theory**, **quoted**.

## What was checked, and holds

* **Pins.** `fetch.sh` run into a fresh directory: both Ookla 2026 Q3 parquets, the Natural Earth borders, every M-Lab
  file and `surrounded.pdf` match `SHA256SUMS`. Three PDFs of the earlier audit (`walelgne2018`, `commag-ho`,
  `gimenez-ho`) differ and one (`sui2016`) answers 403; none is a source of this row.
* **Reruns.** `by_place.py` and `by_place.py --options` on the pinned files reproduce `out-by-place.txt` and
  `out-options.txt` byte for byte. `mlab_stats.py` reproduces the quoted UY, PY, BO medians (82.7 Mbit/s / 15.9 ms,
  23.8 / 50.0, 14.8 / 56.2). `out-atlas.txt`'s medians, p10 and p90 recompute from `pairs-mesh-2026-12-30.tsv` with the
  three silent targets left out (UY: Buenos Aires 11.1, São Paulo 26.8, Santiago 45.3, Ashburn 132.8, Frankfurt 166.7).
* **The page's cells against the outputs.** Every cell of §4's table; the verdict's low cell (UY cellular to Santiago,
  0.891 at 6 MiB); the six cells where 4 MiB drops to 71–88 %; NA/EU at 6 MiB from 19 % (BR fixed, Frankfurt) to ~100 %
  (BO fixed, Ashburn, 0.997); the Cubic waits (UY 148 · 234 · 415, AR 631 · 964 · 1 301 ms); rule 3 at C = 400 (UY
  82.3 %, AR 96.5 %; AR in the country 742 against 591 ms).
* **Arithmetic** (derived, by hand): the rate-ceiling table (12 cells, all within 1 Mbit/s); 1.64 MB at 198 and 395
  Mbit/s = 66 and 33 ms; memory 0.39 · 0.59 · 0.98 GiB per 100 readers; the LAN's 3.2 MiB; rule 3's 2.6 MiB at 26 ms;
  the uplink's 0.28 · 0.40 · 0.71 MiB. The formula is LIST-DESIGN §W's.
* **Sources.** The providers' five pages fetched 2026-12-31: each quoted region and zone code is on its page, and none
  names Uruguay or Montevideo (Argentina appears only as AWS's Buenos Aires Local Zone, which the page states). The
  Corneo et al. sentence is verbatim in the pinned PDF.
* **Scope and outside the brief.** The branch touches `lab/link-conditions/`, `docs/transport/` and the line doc only;
  CI on `999c6df38`: `gate (product)`, `gate (lab)`, `parts`, `deploy`, `gate-passed` all success. The doc section and
  the design line say what the page says.

## B1 — the verdict's "≥ 89 %" holds at the median path only

The page and the proposed line for LIST-DESIGN §W say 6 MiB "fills ≥ 89 % of the Mercosur members' readers, cellular
and fixed, for a server anywhere in South America". The path behind the low cells is a median over pairs whose spread
is wide: **UY to Santiago** is bimodal by target anchor (34–36 ms to two, 55–79 ms to the other two, `pairs-mesh`),
p10 · p50 · p90 33.9 · 45.3 · 78.9; **BR to Santiago** 48.7 · 51.6 · 82.7. Which of those datacenters a provider's
region sits nearest is not known. At the pair p90 (M, derived, `sensitivity-out.txt`):

| cell | path ms | 4 MiB | 6 MiB | 8 MiB |
| --- | --- | --- | --- | --- |
| UY cellular, Santiago | 45 → 79 | 0.706 → 0.596 | 0.891 → **0.818** | 0.979 → 0.887 |
| BR cellular, Santiago | 51 → 83 | 0.707 → 0.497 | 0.936 → **0.809** | 0.982 → 0.943 |
| AR cellular, Santiago | 36 → 129 | 0.949 → 0.794 | 0.991 → 0.897 | 0.997 → 0.950 |
| UY cellular, São Paulo | 27 → 29 | 0.855 → 0.843 | 0.949 → 0.948 | 0.993 → 0.993 |
| BR cellular, across the country (33) | — | 0.847 | 0.971 | 0.992 |

So "≥ 89 % for a server anywhere in South America" holds at the median path; at the p90 it is ≥ 81 %, and ≥ 95 % for a
server in **São Paulo**, which is the nearest region of all four providers for every member and holds either way. The
choice of 6 MiB over 4 MiB does not move (6 MiB beats 4 by 4–31 points in every such cell), but the figure the spec
would carry overstates its margin for a Santiago server, and the plain-words result says "tests" where the data are
tile means. **Fix:** LINKS-BY-WHERE-THE-SERVER-IS-FIX (appended).

## Minors (none changes a decision; gathered into the fix row since it touches the same lines)

* **m1.** §5 rule 1 says 6 MiB's 230–301 Mbit/s is "above every Mercosur country's cellular median": Brazil's is 245
  (§3), and Brazil's own cellular reader to Frankfurt (m = 23 + 198 ms) is capped at 200 Mbit/s (derived). True for
  UY, AR, PY, BO only.
* **m2.** The Cubic wait (W − R·m)/R is not capped by the bottleneck's queue; capped at each tile's loaded − idle RTT
  (Ookla's own loaded figure, M), AR cellular in the city drops from 631 · 964 to 435 · 490 ms at 4 · 6 MiB, BO from
  541 · 825 to 489 · 674; UY and BR move < 20 ms (`sensitivity-out.txt`). It overstates the cost of a larger W where
  queues are short of W, so it errs against the page's own verdict; say "an upper bound".
* **m3.** BR to São Paulo at 2 ms is a median over source anchors, most of them in São Paulo; Brazil's readers are not.
  The across-the-country row (33 ms, the p90) is the one that stands for a Brazilian reader to the São Paulo region;
  the 2 ms row should say what it is (a reader in São Paulo). The same holds, less, for every median over anchors.
* **m4.** §6's f140 "4.8 MiB at Uruguay's median" recomputes 4.68 MiB (233 Mbit/s, m 6 + 133 ms) or 4.65 (f140's own
  230 Mbit/s, 140 ms); the uplink queue "1.29 · 0.73 · 0.32 s" is W ÷ R, not (W − R·m) ÷ R (1.27 · 0.72 · 0.32).
* **Not a finding.** Single-test tiles, the only per-test sample (biased to sparse, slower places, §Audited), give a
  coverage at 6 MiB 2–9 points lower than all tiles in UY and BR at the p90 path and higher in some median cells;
  they neither confirm nor refute B1 and are listed for the fix to cite.

## Verdict

Holds on its data, its scripts and its arithmetic; **B1** (a margin stated at one path of a wide spread) is a fix to the
page, the doc section and the proposed spec line, not to the choice. §6's links are not touched by B1 or the minors.
