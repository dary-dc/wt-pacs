# LIST-GESTURES-TRIAL-FIX-REVIEW: findings

This is a blind review (§Reviews of `docs/queue-measure-2026-12-22.md`) of LIST-GESTURES-TRIAL-FIX (by 81FnQxoA). It covers
`claude/list-every-gesture` `26339e87c..aedff3378`, draft PR 951 into `claude/list-bounded`, and
`docs/design/evidence/list-every-gesture.md` §10–§12. The reviewer wrote none of the trial, its review or the fix. The rig
was not rerun. Reviewed 2026-12-26.

## What holds

* **TURN-CLOCK was pre-registered before its first counted row.** §10 set 5 was pushed at 15:46:22 UTC (`66e5d7120`,
  from GitHub's push record for the branch). The first counted visit started at 15:49:30 (`t` of the first row of
  `rows/gestures-turn-clock.jsonl`). The last visit started at 16:09:37.
* **The rows match §10.** There are 3 arms × 2 links × 4 rounds = 24 visits. The arm order in every round is
  `lab/order.mjs` `order(["S","W","LA"], k)` (S W LA; LA W S; W LA S; S LA W). There is no VOID, no error and no missed step.
  The cell is one gesture, 1…24 then 23…17, with a single stop at 17 (`gestures` in the rows).
* **The cell turns every arm at the same moment.** 17 is input 6 464–6 467 ms after the first input in all 24 visits.
* **Every number recomputes** with an independent script ([`recompute.py`](recompute.py), not `gestures.py`), and so do
  `gestures.py --steps`'s columns:
  * TURN (set 2) gives a wait at 24 of S 4 028 / 4 575, W 1 345 / 1 763 and LA 1 538 / 1 309 ms. The wait at 18 is S
    4.5 / 4.0, W 4.0 / 1 312 and LA 1 118 / 948. From the first input to 18 shown it is S 10 169 / 10 717, W 7 487 / 9 281
    and LA 8 592 / 8 735 (r40 / r150, median of 4).
  * TURN-CLOCK gives a wait at 17 of S 5.0 / 4.0, W 4.5 / 4.0 and LA 413.5 / 1 558. The per-visit values match §11's
    table, and so do the frames passed over (S 2 / 4, W 1 / 1, LA 1 / 1.5).
  * TURN's stop is 18, not 17 (`ends [24, 18]`), and §10 corrects this in place.
* **B1 is answered.** §11 reports both stops and the time from the first input. Outcome (ii) follows from the rows: W is
  within 1 ms of S at 17 on both links, well inside the 215 ms and 1.10 × bar. The turn's "loss", its theory, the verdict,
  §12, `docs/transport/design.md`'s line and the line doc are corrected in place. The old wording is quoted, not dropped.
  LA's turn loss is reported, and a reason is given why no fix is owed (LA is not the proposed form).
* **m1–m5 are answered.**
  * m1: the thin-link tallies recompute. S's client→server overflowed 259, 237 and 233 packets, with 0 in the fourth
    visit. Its sent counts were 7 475, 7 351 and 6 744, against W's 3 528–4 422. S's stop wait is 4 600 against 4 394 ms.
    Packets down are 32 400 against 27 300 (medians).
  * m2: the misread `session written` tally is in N's rows. 4 rows hold two tallies.
  * m3: see below.
  * m4: §11 says the order is not balanced by position.
  * m5: the theory label is added, "refuted" is used, and "in set 1" is added.
* **The mutants were rerun on `aedff3378`.** `downloader.test.mjs` passes. Each of these three mutants fails it:
  * the `named.frames.delete` clause removed (it fails the new test);
  * the new-only filter removed (2 tests fail);
  * the empty-list return removed (1 test fails).

  `downloader.js` itself is unchanged by the fix.
* **Nothing outside the brief changed.** The fix touches 7 files: the cell in `run.mjs`, one measure in `gestures.py`,
  the rows, the new test, and the evidence, design and line docs.

## Blockers

None.

## Minors (for the end-of-file gathering row; no fix row)

* **m1.** §11's fixtures paragraph says "4 of N's 40 rows in set 1", but N has 24 rows in set 1. That figure came from
  the earlier review's m2. Three of the four rows share the first tally of 8 frames and 17 010 257 B (FLICK rounds 2 and 3,
  JUMPS round 3). In FLICK rounds 2 and 3 both tallies are identical.
* **m2.** A fourth mutant survives `downloader.test.mjs`: the per-session reset of `named` (`downloader.js:533`
  removed). Each visit dials one session, so no row depends on it. It is a lab-only key, and new only is rejected.
* **m3.** TURN-CLOCK's 2-visit pilot was not kept, while set 1's pilot was. It was uncounted, so no number rests on it.
* **m4.** The verdict now reads "Outcome (a)". §10's (a) is "§7's predictions hold", but predictions 2 (the forward
  jump, and r150 FLICK's bound by 90 ms) and 3 are partly refuted in the same section. The verdict names the FLICK miss.
  It would read truer as "(a)'s consequence, the whole list, with predictions 2 and 3 partly refuted".

## Gate

The scratch merge of `aedff3378` into `claude/list-bounded` (`b1d89138b`, not pushed) is clean. `scripts/gate.sh`
stops at its prerequisites, because there is no WASM client build in this container. I ran these checks by hand on
the merged tree:

* Passed:
  * comment budget;
  * line docs (`docs/lines/transport.md` 12 277 B ≤ 12 288);
  * personal paths;
  * `downloader.test.mjs`;
  * syntax of `run.mjs` and `gestures.py`.
* Red, but already red on the base:
  * links, 3 unresolved, the same 3 as on `claude/list-bounded`;
  * unset settings, which reports 5 lines here against 6 on the base.

CI did not run.

## Verdict

ready to merge: `claude/list-every-gesture`, `aedff3378` (into `claude/list-bounded`, PR 951).

For the owner: the fix did what the review asked. The first test let today's viewer wait longer at the far end before
turning back, which made the list look slower at the turn. In the new test every viewer turns back at the same moment.
With the whole list, the image you turn back to shows as quickly as today on both the 40 ms and the 150 ms line, within
a millisecond. The variant that leaves out what is already arriving does make you wait 1–2 s on the slower line. I
recomputed every one of these numbers from the raw rows and found them right. None of this was on a phone.
