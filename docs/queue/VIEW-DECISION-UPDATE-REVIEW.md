state: done
started: 2026-12-09 02:26 UTC
heartbeat: 2026-12-09 02:28 UTC
by: rpEwv1CA
outputs: claude/work-ledger: this file; VIEW-DECISION-UPDATE-REVIEW/recompute.py and its output recompute.txt; docs/lines/codecs.md (one line). Reviewed: docs/design/view-decision-2026-12.md at 92373f3d2 and docs/queue/VIEW-DECISION-UPDATE.md. No fix made (no blocker).
## Resume

Done. Nothing to resume. The four findings below are minor; whoever next edits the page folds them in (no row appended for them).

## How it was done

Blind: every number the update added was re-read from the rows, not from the page or the update's status file, by
`recompute.py` (`python3 -I docs/queue/VIEW-DECISION-UPDATE-REVIEW/recompute.py`; output in `recompute.txt`). Sources:
`docs/phone-rows/raw/2026-12-08/sitting-3/cell-5-copies-uscine_crc{2,3}/` (`copies.json`, `rows.jsonl`, `copies-mutate/copies.json`),
`sitting-2/cell-5-copies-uscine_crc1/`, `sitting-2/cell-M/run/rows.jsonl`, `cell-2-hwdbt/` and `sitting-2/cell-2-g8/` rows, and
`docs/queue/PHONE-ROUND-SITTING-3.md` for the conditions.

## Result

**No blocker. Every new number holds but one rounding** (measured rows; totals and ratios *derived* here):

* Cell 5, paired totals, ms a frame (A/A spread), `crc2` then `crc3`: copy - software 13.006 (0.233), 13.191 (0.149); frame - software
  7.303 (1.313), 7.304 (0.153); frame - copy -5.685 (1.313), -5.887 (0.153); renderer frame - copy -6.501, -6.551. Each beyond its spread.
  Exact 25/25 and 28/28 on every arm; late copy 6 and 12, frame 0, software 0; PSS growth 41.0, 41.5 / 54.2, 52.4 / 53.5, 45.9 MiB.
  `?mutate=draw`: 0 of 25 and 0 of 28 exact on every arm, no error (the control fires). Conditions 31.1-33.2 C, load 3.79: as written.
* Totals, median of 6 runs over 2 880 frames: `crc2` 18.236, 12.434, 5.122; `crc3` 18.240, 12.373, **5.045**; `crc1` 18.040, 12.161, 5.040.
* Cell M whole-Chrome peak E 366.4, S 415.1, W 434.1 MiB (E/W 0.84: "about 16 % less" holds). G 1 `full` hardware/software `fill3` by
  round 1.59, 1.97, 2.09, 1.94, 1.98, 1.95, 1.98, 1.95 (7 of 8 below 2); one hardware against three software `full` 1.91-2.16, `crop`
  1.47-1.62; G 8 `fill3` hardware/software `full` 2.47-2.66, `crop` 1.96-2.24; G 8 over G 1 by round as the page gives.

**Findings (all minor; none moves a verdict):**

* **N1** `uscine_crc3`'s software total is **5.0** (5.045), not 5.1: in the page's repeated cell-5 row, its plain-words paragraph is
  unaffected ("about 5 ms"), `docs/lines/codecs.md`'s 12-09 line and VIEW-DECISION-UPDATE's result. "Within 0.3 ms" still holds.
* **N2** `uscine_crc1`'s copy total appears twice on the page: 18.1 (cell 5 row) and 18.0 (the repeated row). The rows give 18.04: one value, 18.0.
* **N3** The verdict's scope parenthesis still reads "one clip for cost"; it is now three clips for the incumbent's and W's cost
  (cell 5), one for the player's (cell M).
* **N4** The G 8 over G 1 ranges by round (hardware 4.78-5.36 / 4.57-5.19, software 4.21-5.04 / 3.34-4.46) reproduce only with each
  run's first slice left out; with every slice they are 4.80-5.35 / 4.67-5.25 and 4.07-4.92 / 3.27-4.35. Both lie inside 3-6 x, so the
  verdict holds either way; the page should say "after the first slice", as its medians already are.

**Scope**: what was checked is the update's arithmetic against the rows: one S23 (Android 16, Chrome 158.0.8127.107) on the laptop's
USB charge, brightness 1; three clips 552 x 421 (21, 25, 28 frames), 8-bit, one form pair each, 3 rounds a clip; DBT one volume
(`dbts_b1`). Nothing was re-run on a phone; the rows' own correctness (the reader, the codec service reading 0) is not reviewed here.

**For the owner, in plain words.** I re-did the arithmetic of last night's page update from the raw phone files, without looking at
its numbers first. Everything it says holds: on all three ultrasound clips, decoding in software and drawing with our code costs the
phone about 5 ms of processor a frame, the video chip through our code 12 to 18 ms, each difference far larger than the run-to-run
noise. Four small corrections are owed to the page, none of which changes a conclusion: one clip's software figure rounds to 5.0
rather than 5.1, one figure is written two ways (18.0 and 18.1), the verdict's scope line still says "one clip" where the cost is
now three clips for our path and the chip (one for the browser's player), and the DBT group-of-8 ratios are computed without each
run's first slice, which the page should say. Nothing for you to decide.
