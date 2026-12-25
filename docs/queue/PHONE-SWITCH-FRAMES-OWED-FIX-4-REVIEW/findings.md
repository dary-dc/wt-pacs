# PHONE-SWITCH-FRAMES-OWED-FIX-4-REVIEW: findings

Blind review (this session wrote none of the work), 2026-12-25, of `claude/phone-switch-frames-owed` `ff29346e1` (draft
PR 827 into `claude/release-v0`) against PHONE-SWITCH-FRAMES-OWED-FIX-4's brief and plan and the third blind review's
B1, m1, m2 (`docs/queue/PHONE-SWITCH-FRAMES-OWED-FIX-3-REVIEW/findings.md`). Read: the diff `670823ab1..ff29346e1`
(`lab/phone/viewer_cells.py` `rode_out`, `owed_rule`; the two new tests; the page
`docs/client/evidence/frames-owed-at-a-network-loss.md` §3, §4, §7 and its plain-prose part; the two raw reads; the line
doc's date), and around it `plan`, the run's loop and its two stops, `run_open`'s failure stamps, `void`, `counted`,
`failed_after_loss`, `owed_enough`. Labels: *measured* (rerun here, this container), *derived*. Nothing run on a phone or
an emulator; no time quoted.

## Answer to the attack

**A run that stops early cannot read *rides out* or no verdict when its counted opens already decide *pays*** (*derived*
from `owed_rule`, *measured* by the tests and mutants below). *Rides out* needs exactly 10 counted in the cut; *pays*
is read from 2 counted not riding out among the first 10 whatever their number, so the 4-in-a-row stop, the 14-pair end
and the 10-counted stop all read *pays* once 2 such opens are in. A failed open rides out nothing (`rode_out` is false on
`ok` false); a failure read at the open's end is stamped (`setdefault("failedMs")`) and counted.

**The first-10 cut cannot be chosen by the outcome** (*derived*). It is taken over the arm's counted opens in file order,
which is the order `write` appends them, which is the plan's order fixed by the seed (`20261224-owed` on the page);
`owed_enough` stops on the count of counted opens, not on whether they rode out; a resume (`done` holds only `ok` opens)
re-opens a failed slot later in the file, so the failure stays ahead of its retry in the cut. What *counted* admits is
outcome-correlated through the void rules (a round whose owed frames all arrived by the poll after the loss is void),
but that is the third review's accepted definition, unchanged here.

## Rerun

* `viewer_cells_test.py`: 75 passed (*measured*).
* 13 mutants redone, all killed: the cut removed, at 11, taken before the counted filter; the 2 at 3 and at 1; the
  10-check loosened to 9; the rows sorted valid-first; each half of `rode_out`; the end stamp deleted; *pays* only at 10;
  a failed open riding out; every `ok` open counted.
* The page's two reads reproduce byte for byte: `--read emulator-5/rows-o.jsonl` and §7's script on emulator-4 against
  their `read-first-ten-counted.txt`.
* Gate `--quick --no-browser --parts lab` green on `ff29346e1` merged (scratch, `--no-ff`) onto `claude/release-v0`
  (216 s; log beside this file); the browser steps, the decoders' rebuild, the product and native parts not run. CI did
  not run on PR 827's head (no check run on `ff29346e1`).
* Nothing outside the brief changed: six files, all the brief's. The simpler form: one list and one conditional, it
  removes `9 * n / 10`; none simpler found.

## Blocker

None.

## Minor (no fix row: §Rules of this file, one row gathers minors)

* **m1. The 4-in-a-row stop counts both arms, so a breakage that starts mid-run can stop it one *nearby* failure short.**
  *Derived* from `plan` with the page's seed: cell O's order is `DNNDDNNDNDDNNDDNDNNDDNNDDNND` (N *nearby*, D *on
  demand*); the windows of 4 at the 8th and 14th opens hold one *nearby* each. An outcome that breaks the page in both
  arms from exactly there stops the run with one counted *nearby* failure: no verdict, which is honest under the rule (one
  does not decide), but the next *nearby* open would have decided *pays*. From the first open the stop holds 2 *nearby*
  and reads *pays*, as B1 asked. Simplest, if wanted: the stop read at a pair's end. Not needed for the sitting.
* **m2. The page does not say what follows the stop.** §4 calls it a broken setup; a new `--out` after it would drop
  counted failures, a choice made after the outcome. One clause: a stopped run is resumed on the same file or read as it
  is, never started again in a new one.

ready to merge: claude/phone-switch-frames-owed, ff29346e1 (not merged here: the row says not merged)
