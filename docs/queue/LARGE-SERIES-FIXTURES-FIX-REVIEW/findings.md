# LARGE-SERIES-FIXTURES-FIX-REVIEW: findings

Blind review (`docs/queue-measure-2026-12-22.md` §Reviews) of LARGE-SERIES-FIXTURES-FIX, 2027-01-02, by a session that wrote none of it
(the fix's `by:` is another session): `claude/large-series-fixtures` `dad878767f..c93c61da6e` (draft PR 1120 into `claude/release-v0`) and the
ledger page's change at `dada44eece`, against the brief and `../LARGE-SERIES-FIXTURES-REVIEW/findings.md`. Labels: **measured** (run here),
**derived**, **quoted**, **theory**.

**Fixtures of this review and their limits:** one cloud container (4 CPU, 15 GB); 65 of the series' 1 877 objects (every 29th bucket key from
the 8th, so spread over the whole body and none of the 32 the first review took by design of the step; 119 MB stored); headless Chromium with
SwiftShader and the TypeScript client only; IDC's index not rerun here (its licence field is read from the fix's and the first review's rows).
No time here is the product's or a phone's.

## Verdict

**Holds.** B1 and m1 to m5 are closed as the brief asks, nothing outside them changed, CI green. Two minors below, neither a blocker; no fix row.

## What was checked

| claim | checked here | result |
| --- | --- | --- |
| 3 437 284 480 B stored, 1 877 objects | the bucket's listing, every page, sizes summed | **measured:** 1 877 objects, 3 437 284 480 B |
| 712 989 532 B coded, 4.82 : 1, "0.71 GB coded" | recomputed from `../LARGE-SERIES-FIXTURES-FIX/ingest.log` | **derived:** 3 437 284 480 ÷ 712 989 532 = 4.821; 0.713 GB |
| the same, from a sample (this review) | `from_dicom.py --jobs 4` at `c93c61da6e` on 65 objects, twice | **measured:** "65 frames, 24811735 B htj2k, every one exact", bundles byte-identical; 4.797 : 1, so **derived** 716 MB for the whole, 0.5 % from the fix's whole-series figure (the first review's 32: 0.69 GB) |
| 3.43 GB decoded | 1 877 × 984 × 929 × 2 B | **derived:** 3 431 666 544 B |
| frame form | the 65 headers read | **measured:** all 984×929, 16 bits stored, signed, MONOCHROME2, `LossyImageCompression` 00, Explicit VR LE, one series |
| the viewer check on demand | `check.mjs --client ts --preset on-demand`, then the default fill, on the sample's bundle | **measured:** "3/65 received, 3 exact" and "65/65 received, 65 exact"; each "viewer check: every frame complete, exact and drawn (chromium, ts)" |
| the licence quote | the collection page, fetched 2027-01-02 | **quoted, found verbatim:** "As of 2019, a license is no longer required to access the VHP datasets. Courtesy of the U.S. National Library of Medicine." and "the VHP provides a public-domain library of cross-sectional cryosection, CT, and MRI images"; the page names "Analysis Results: VHP-WholeBody-Volumes 10.5281/zenodo.24544425". Its Zenodo record answered 429 here too: its own licence is still unread, as the page says |
| m2, determinism scoped | `docs/FIXTURES.md` §Large series | holds: "on one machine, across job counts (*measured*)", across machines *theory* |
| m3, pointer | same | holds: a commit link with descriptive text, `delivery.md:180`'s way, said in the Result |
| m4, `--spread` checked | `gen_large_series.py --form bytes` at 1, 1.5, -0.1, 0.99, 0 | **measured:** the first three exit 2 "--spread is a share in [0, 1)", the last two pack; the mutant (the check removed) packs at 1 |
| m5, `dbts_b1` sourced | `docs/server/session-cost.md` T1 | holds: 107.41 MB exact over 50 frames = 2.148 MB a frame (derived) |
| the diff holds only B1 and m1–m5 | `git diff dad878767f c93c61da6e`: `docs/FIXTURES.md`, `docs/lines/large-series.md`, two lines of `gen_large_series.py`; `dada44eece`: page §1, its table, verdict, §2's row and plain words | holds |
| gate | `check_links.py` (the same three pre-existing failures as on `claude/release-v0`), comment budget ok, line doc 1 728 B, the branch merges clean on `claude/release-v0` `c03da8432a`; CI on `c93c61da6e`: gate (product), gate (lab), parts, deploy, gate-passed all success | holds |

Raw: `rerun.log` beside this file.

## Minors (none blocks; for the row that gathers minors)

* **m1** Page §1's CT row says of the 48 CT series outside the projection data "the largest, `nlm_visible_human_project` … 3 437 MB … the rest
  are 1.0 to 1.6 GB stored". The fix's own `m1.txt` lists a second single-frame series of the same collection at **3 432 MB, 1 734 objects**
  (0.488 mm, "stitched from 2 series", in the first review's `idc.txt`) beside the two multi-frame twins. So "the rest" is wrong for one series,
  and "the largest public series the ingest takes" (`docs/FIXTURES.md`, the line doc) is largest by stored bytes only: the 1 734-object series
  was not ingested, so which of the two codes larger is not known (theory: about the same, the same body and scanner). Change the row's last
  clause; nothing the run does moves.
* **m2** `docs/lines/large-series.md` now names LARGE-SERIES-FIXTURES-FIX; `CLAUDE.md` §Docs keeps queue-row names out of `docs/`. The line
  doc named LARGE-SERIES-FIXTURES-REVIEW before the fix, so the pattern is older than it; wording only.

## Plain words for the owner

The correction is right. The whole-body CT really is 3.4 GB as stored in the public bucket; our ingest takes it as it is and keeps about a
fifth of that (a second sample of 65 of its images, spread over the body, gives the same fifth within half a percent), every image comes back
exact, and the viewer opens and draws it. The sentence the fix quotes about the licence is on the collection's own page, word for word. The tool
change is the one-line argument check asked for, and it works. Two small wording points remain: the same collection holds a second CT of
nearly the same size that the table forgets, and the line doc names a work row. Nothing here stops the large-series run from starting.
