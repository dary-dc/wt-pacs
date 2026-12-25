# VIEWER-CELLS-SWITCH-TEST-REVIEW: findings

Blind review (this session wrote none of it) of `claude/viewer-cells-switch-test` at `e05a5686f`, PR 886, against
`claude/release-v0` at `851d5130c` (still its tip, an ancestor of the branch: no conflict). 2026-12-25.

## What changed
`git diff 851d5130c...e05a5686f`: two files. `lab/phone/viewer_cells_test.py` one line, the bound `0.05` → `0.05 - 0.001`
with a one-line comment (a unit the type cannot carry: allowed). `docs/lines/client.md` its 12-25 line and one clause
trimmed to stay at 12 288 bytes. `lab/phone/viewer_cells.py` (`switching`) unchanged, as the brief's option (a) says.

## Rerun (measured, this cloud container, idle)
* The test alone, 20 of 20 green.
* Mutant, `issued` taken after `browser.switch_wifi`: red 3 of 3; restored after.
* `viewer_cells_test` whole file: OK.
* `scripts/gate.sh --parts lab`: green in 209 s, two skips (pydicom/numpy/FFmpeg; netem): `gate.log` here.
* Line-doc size step: `docs/lines/client.md` 12 288 bytes, at the limit, passes.
* CI: no check run on `e05a5686f`; CI did not run.

## The bound (derived, not measured)
With a sleep of at least 50 ms, `round(s) - round(issued) > (s - issued) - 0.001 >= 0.049`, so the rounded pair is 50 ms
or more apart and the float difference stays over `0.049` (the one exception, both values on exact half-ms ties
rounded apart, has measure zero). Simulated, 100 000 pairs, start uniform 0–300 ms, command 50–50.5 ms: the old bound red
37.4 %, the new red 0. The author's 59.5 % is another overrun's distribution; the conclusion is the same.

## Simpler form
None simpler: the brief rules out changing what `switching` records, a retry and a skip; a longer sleep (option b) was
not needed.

## Findings
No blocker, no major. Minor m1: the line doc's trim ("next fold and round 1's" → "next fold, round 1's") is outside the
test line but is the size rule's own step (§Rules of this file), wording only.

ready to merge: claude/viewer-cells-switch-test, e05a5686f
