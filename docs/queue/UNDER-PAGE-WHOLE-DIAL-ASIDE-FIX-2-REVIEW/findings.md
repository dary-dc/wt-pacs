# UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX-2-REVIEW: findings (2026-12-26)

Blind review (this session wrote none of the work) of `claude/under-page-whole-dial-aside` at `4c51f7292` (draft PR 953
into `claude/under-page-whole-fix-2` at `e94159f0c`), by §Reviews of `docs/queue-measure-2026-12-22.md`, the brief of
UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX-2 and B1, m1, m2 of `docs/queue/UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX-REVIEW/findings.md`.

## What was checked

* **Protocol before the run.** `5983378bf` (protocol, §Steps into slices not held) is the parent of `e250c7723` (code);
  CI 51941100638 ran on `e250c7723`, created 11:27:33 UTC. `4c51f7292` adds the results after the protocol paragraph.
* **Rows recomputed** (`android-dialaside-fix2-run-51941100638-e250c7723/rows.jsonl`). Every step time of the results
  table (`before.page.steps[].ms`, `after-1` to `after-5`), every "failed after the exact server's end" (`sessions` minus
  `change.serverEndMs - connectedEpochMs`: 32.8–32.9 s) and every "frames landed during the dial" (26–30 in each
  `exact-down`, none in each mutant) match the rows. `verdict.py` rerun on the rows gives the committed `exactDown` checks
  exactly (screen checks differ only because the shots are not committed).
* **Code.** `whole.rs` unchanged (`git diff 313cd92b1 4c51f7292 -- lab/app-painter`: empty). `drive.js`: one step
  `unreached`, a jump to the scroll's last shown slice (25), so `after-1`..`after-5` ask 26–30, which no earlier gesture
  landed (*measured*: in the twelve visits of the two runs with the jump, 26 first lands after the press). `verdict.py`: `landedDuringDial` reads
  `landed` against the server's end and the first "exact dial failed" in `sessions`; `ok` needs it non-empty; the mutant is
  killed on a 5 s step or an empty list. `whole.sh`: fix and `dial-awaited` APKs built once and swapped each round right
  after `exact-down`. B1 is closed as the brief's option (1) asks. Simpler form: none found; with the jump alone, the 5 s
  check would kill the mutant, but only the new check stops `exact-down` passing a round that never exercised the path.
* **The check's mutant redone** (`check-mutant-redo.txt`): `and bool(during)` dropped from `ok`, `exact_down()` over CI
  51886361273's, 51936652419's and 51941100638's rows: round 1 of 51886361273 then passes with nothing landed and the
  51936652419 mutant passes; with the check both fail. Same as `check-mutant.txt`.
* **m1, m2** corrected in place (*The prediction holds in part*, the failure times from the server's end with the press
  derived), the first wording kept and dated, the old verdict marked withdrawn: as `docs/adr/disk-access.md` §2 asks.
* **Nothing outside the brief.** Twelve files: the visit (`whole.sh`, `drive.js`, `verdict.py`), the rows, the evidence
  section, one design line, the line doc (12 285 bytes, under 12 288; the branch contains its target's tip, so the merged
  tree is this tree). `scripts/comment_budget.sh` ok; `scripts/check_links.py` 5 unresolved, the same 5 as before.
* **Gate.** `scripts/gate.sh --quick` stops at its prerequisites (no WASM client in this container): `gate.log`. CI's gate
  did not run.

## The mutant rerun (*measured*, behaviour only)

CI 51946722209 on `claude/under-page-whole-dial-aside-fix-2-review` at `3a43fb1e6` (`4c51f7292` plus one workflow file, its
own branch's push, 3 rounds), the same job: one Android 36 emulator on a standard Linux runner, loopback servers, the
56-frame demo series; a runner's times, never a phone's. Rows: `docs/native/evidence/under-page-whole/android-dialaside-fix2-rerun-51946722209-3a43fb1e6/` on that branch (`547349a1a`).

| visit | steps after the press | view frames landed during the dial | failed after the server's end | verdict |
| --- | --- | --- | --- | --- |
| `exact-down` 1 | 1.03, 1.01, 1.01, 0.91, 1.01 s | 26–30 | lossless only, 32.9 s | passed |
| `dial-awaited` 1 | **30.07**, 1.00, 1.00, 1.00, 0.90 s | none | lossless only, 32.9 s | **killed** |
| `exact-down` 2 | 1.00, 1.01, 1.01, 1.01, 1.00 s | 26–30 | lossless only, 32.9 s | passed |
| `dial-awaited` 2 | **30.08**, 1.00, 1.00, 1.00, 1.01 s | none | lossless only, 32.8 s | **killed** |
| `exact-down` 3 | 0.91, 1.01, 1.01, 1.00, 1.01 s | 26–30 | lossless only, 32.8 s | passed |
| `dial-awaited` 3 | **30.09**, 1.00, 1.00, 1.00, 1.01 s | none | lossless only, 32.8 s | **killed** |

The other visits as at CI 51941100638: `whole`, `on-demand`, `change` passed 3 of 3; `opaque`, `drop`, `unwired` killed;
`ended` failed 3 of 3 and `dead-ask` survived (not this change's: §An ask on an ended session). Together with the counted
run: the mutant killed 6 of 6, `exact-down` exercised and passed 6 of 6.

## Minors (none blocks)

* m1. `landedDuringDial`'s window opens at the server's end, not at the press the brief names ("a view frame asked after
  the press"): a frame asked before the press that landed in the 3 s between would count. *Measured*: none did in any of
  the 18 `exact-down` and `dial-awaited` visits read; the page's press time is not in the native clock, so the server's end is the bound at hand.
* m2. The mutant counts as killed when no "exact dial failed" is recorded (the list is then empty), a missing-data kill;
  every mutant here recorded its failure.
* m3. The results table's header says "slices 27–31 of 56" (1-based) beside landed "26–30" (0-based, as §Why says).

Ready to merge: `claude/under-page-whole-dial-aside`, `4c51f7292` (into `claude/under-page-whole-fix-2`, PR 953; the
row says not merged, so the coordinator merges at the owner's word).
