# FINGER-SCROLL-CELL-FIX-REVIEW: findings (2026-12-26, blind)

Reviewed: `docs/client/evidence/finger-scroll.md` §6 on `claude/finger-scroll-cell-fix` `17e3376c7` (draft PR 927 into
`claude/release-v0`), against its brief (B1, m1 to m4 of `docs/queue/FINGER-SCROLL-CELL-REVIEW/findings.md`) and its Result.
This session wrote none of it.

## Checked and holding

* **The script rerun.** §6.4's script, copied out of the page and run twice (`python3 -I`, 3.13.18): the same 12 lines both
  times, byte for byte the page's table.
* **The rooms recomputed** by a separate check over the page's table (each stop's band from the stop before, its room in the
  travel and the other way): 72 stops; every target in 9..n−8 (9..48 on `dbts_a1`, 9..56 on `usb_cine`); the printed room
  matches the recomputed one at every stop; the least room **in either direction is 8**, so the clamp hides no overshoot up
  to 8 whatever direction the hand comes from; 24 stops a band; the three arms' targets equal within each series and round;
  4 of each band an arm and series over the two rounds. *Measured here: the script and the table, nothing on a phone.*
* The hole is right: a far (≥ 30) inside 9..48 exists only from slices ≤ 18 or ≥ 39, so none from 19–38.
* **m1:** `dbts_b_max` is 53 × 3328×4096, 26.0 MiB a decoded frame (`memory-window-by-device.md` Fixture), W = ⌊256 / 26⌋ = 9,
  A ≈ 7; the 80–100 ms decode is there (line 126). 7 ÷ (1 − 1 ÷ 2.4) = 12.0 slices, recomputed.
* **m2: the outcomes are exhaustive** by construction (ordered, N otherwise); K before F before C, and S's "each series met by
  some arm" is what N's "a series no arm meets" negates.
* **m3:** `arms.json`'s command runs and maps A, B, C to px and ports 8771–8773 by letter; who starts the servers is named.
* **Nothing outside §6 changed:** every hunk of `0831b5ab8..17e3376c7` is at or below the §6 heading (line 109); one file.
* CI on PR 927's head `17e3376c7`: gate (product), gate-passed, parts, deploy green (read by `gh api`). The gate was not run
  here: docs only, CI's run is the check.

## B1 (blocker): the 3 s split gives 7 trials a block, not 8

§6.4 item 1: "from slice 1, one stroke down, … and lift; then one up. Rest 3 s." There is no rest between the two strokes,
so "Rows are split into trials at gaps of 3 s or more" joins them into one trial: every block counts 7 (one stroke pair, six
stops), every block is flagged "count is not 8", and all 12 are matched by hand. The crossing bar's median stroke then rests
on a split the page does not state. (At `0831b5ab8` the split was 1.5 s; the move to 3 s, m4's fix, is what makes the join
certain.) *Derived* from the page's text, nothing run. Simplest fix, one clause: "and lift; rest 3 s; then one up. Rest 3 s."
§6.5's 30 min holds (12 × 3 s). Fix row FINGER-SCROLL-CELL-FIX-2 and its review appended.

## Minors (none blocks)

* **m1, a merge conflict.** Merged onto `claude/release-v0` (`2c2fc1849`) in a scratch tree, `docs/lines/client.md` conflicts:
  the release dropped `recycleAtBytes` from the hand list (PR 912) where the cell's branch added "cell §6" and trimmed "a GPU
  and a phone". Taking the release's lines with "; cell §6" added resolves it at 12 283 bytes, within 12 288. The Result's
  "without conflict" was true at its time, not now.
* **m2, `PAGE_ARGS`.** It points at the viewer driver's `dev-server.py` line (`lab/phone/run_test.mjs` at `a684cfa5a`), which
  passes `--beacon` (no such option in `server/dev-server.py` at `a684cfa5a` or at this branch: argparse refuses it) and a
  synthetic series. One origin serving both series needs `--series-dir`. It fails loudly at set-up, before any trial.
* **m3, the rating.** "the first row that applies decides" and "when F and C both apply it picks between 16 and 4" read
  against each other: F is first, so C never applies with it. Say "F, or C if the rating prefers 4 and 4 meets both".
* **m4, the first stop's band.** The script draws each block's first target from slice 1, but the hand is wherever the up
  stroke ended. Its room is ≥ 8 either way (above); only its band label can be wrong. Pre-existing at `0831b5ab8`.

## Verdict

Not ready to merge: B1. Fix row FINGER-SCROLL-CELL-FIX-2 and its review appended to `docs/queue-measure-2026-12-22.md`;
the sitting's line now waits on the fix's review. m1 to m4 may ride the same fix (one clause each); none needs a row alone.
