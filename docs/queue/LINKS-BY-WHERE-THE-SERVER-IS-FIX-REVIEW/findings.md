# LINKS-BY-WHERE-THE-SERVER-IS-FIX-REVIEW: findings

*2026-12-31, blind (this session wrote none of the work); reruns and recomputation only, nothing measured on our
machines.* Reviewed: `claude/link-data-audit` 999c6df38..d19da30fd2 (PR 1106: 92bd026123 script, 0124990164 doc,
d19da30fd2 line doc) and `docs/queue/LINKS-BY-WHERE-THE-SERVER-IS/page.md` b56cc74d34..3b6e997de8 on the ledger,
against the fix's brief and `../LINKS-BY-WHERE-THE-SERVER-IS-REVIEW/findings.md`. Labels as the page's: **(M)** our
scripts on others' measurements, **derived**.

## Checked, and holds

* **Pins and reruns.** The three files `by_place.py` reads (both Ookla 2026 Q3 parquets, Natural Earth borders)
  fetched fresh and matching `SHA256SUMS`; `by_place.py` and `by_place.py --options` at d19da30fd2 reproduce
  `out-by-place.txt` and `out-options.txt` **byte for byte**. The outputs' diff from 999c6df38 is 54 added `p90` lines
  each, no line removed or changed.
* **`P90_MS` against `out-atlas.txt`.** All 27 values are the pair p90 of the mesh section rounded half up (28.5 → 29,
  68.5 → 69, 188.5 → 189), Paraguay's from the ordinary probes' section as the comment says (`p90-out.txt`).
* **B1's cells against `sensitivity-out.txt`.** All 18 of its coverage lines (cellular and fixed, median and p90) equal
  the new outputs to three decimals (`cells-out.txt`). The stated lows recompute: 0.891 at the median path (UY
  cellular, Santiago), **0.809** at the p90 (BR cellular, Santiago; "≥ 81 %", rounded as the page says), **0.948**
  for São Paulo at either (UY cellular, p90); 4 MiB 0.706 · 0.375 (BR fixed, Santiago p90). Every row of the page's
  §4 table, new and old, matches the outputs but one old cell (n3).
* **m1** Brazil's cellular p50 245 Mbit/s is §3's; (6 MiB − 128 KiB) ÷ (23 + 198 + 25 ms) = 200 Mbit/s (derived).
  **m2** the capped waits (UY 140 · 216, AR 435 · 490, BO 489 · 674 from 541 · 825, BR under 20 ms) are
  `sensitivity-out.txt`'s; "an upper bound" stated. **m3** the 2 ms row reads "a reader in São Paulo", the 33 ms row
  named for the rest. **m4** f140: 233 Mbit/s × 164 ms + 128 KiB = 4.68 MiB, "4.7"; the uplink formula is
  (W − R·m) ÷ R (but see n2).
* **Scope.** The branch touches `by_place.py`, its two outputs, the §By where the server is bullet, the design line
  and the line doc only; the page's word diff holds only B1 and m1–m4 plus the dated note. CI on d19da30fd2:
  `gate (product)`, `gate (lab)`, `parts`, `deploy`, `gate-passed` all success. Simpler form: the fix is the brief's
  simplest one (a second dict, two lines in the loop); nothing simpler gives the p90 row.

## Minors (wording; none changes a decision; for the row that gathers minors, no fix row)

* **n1.** Page §5 rule 1: "38–85 % in thirteen at the p90 path … 6 MiB beats 4 MiB by 9–57 points". Twelve member
  cells lie in 38–85 % (6 MiB ahead by 10–57); the thirteenth, Uruguay's phones to Buenos Aires at the p90, is 89.5 %
  and gives the 9. Either "38–90 % in thirteen" or "38–85 % in twelve, by 10–57".
* **n2.** Page §uplink: at the stated m = 26 ms, 4 MiB ÷ 26 Mbit/s − m = 1.2906 − 0.026 = **1.26 s**, not 1.27
  (0.72 and 0.32 hold). The review's 1.27 recomputes at m ≈ 22 ms; say which m.
* **n3** (before this fix, untouched by it). §4's UY · Ashburn fixed 4 MiB cell reads 34; the output is 0.345.

## Verdict

**Holds.** B1 and m1–m4 are closed against their sources, the reruns are byte-identical, and nothing outside the brief
changed. Not merged (the row's output). Fixtures and limits as the page's: Ookla tile means (not tests), one day of
RIPE Atlas datacenter pings (2026-12-30), Paraguay's paths from ordinary probes; no phone, no loss.

*For the owner, in plain words:* the correction says what the review asked. A 6 MiB send window covers at least 89 %
of the region's phone and home lines at a typical distance to a South American server, about 81 % at the slow end of
the measured distances, and 95 % if the server is in São Paulo, where every large cloud provider has a region. I reran
the scripts on the pinned data and got the same files; every corrected figure traces to them. Three small wording slips
remain (a count off by one, a rounding of 0.01 s, an old cell rounded down); none changes the choice of 6 MiB.

Reproduce: `cells.py` and `chk.py` run from `lab/link-conditions/` at d19da30fd2 (paths to `sensitivity-out.txt` and
the page copied to a scratch directory, as at their tops).
