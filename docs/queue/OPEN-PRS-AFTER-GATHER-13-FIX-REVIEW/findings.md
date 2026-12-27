# OPEN-PRS-AFTER-GATHER-13-FIX-REVIEW: findings

Blind review (§Reviews) of OPEN-PRS-AFTER-GATHER-13-FIX (`6db78bf58`, `c9d1c9d49`) against its brief and the findings of
OPEN-PRS-AFTER-GATHER-13-REVIEW. The reviewer wrote none of it. Measured 2026-12-27 02:30 to 02:50 UTC in one cloud
container, by git on the ledger and the GitHub REST API; nothing closed, deleted or merged.

## Rerun (measured)

* `table.py . .` on a scratch copy of the pushed inputs: `406 157 45 147 57`; `rows.md` and `lists.json` byte-identical
  to the pushed ones. `table.md`'s four lists equal `lists.json` (Close now, Close once 999, Keep by its bullets, app);
  §Every PR holds all 406 rows.
* Mutant, the old classifier exactly (`... and 'or merge' not in nxt and not nxt.startswith('none; close when')`, the
  condition loop cut): 171 in *Close now*; 739, 744, 775 back there, and the eleven "close once 1044 is merged".
  (The fix's `checks.md` mutant kept the new `startswith` without its `none; close when` clause, so it also put 1033
  back: 172. Same verdict.)
* Rows changed between `4c4cc6217e` and `c9d1c9d49e` (`rowdiff.py`, here): 65 rows changed, 6 added (1043 to 1048),
  none removed. Every changed row is a line the brief names (B1, B2, m1, m3: 27) or one the fix's Result names beyond
  the brief (the 13 carried keeps given an owner, the 11 inside 1044, the 15 study pages after STUDY-PAGES-GATHER):
  none outside both. Only three PRs changed list: 739, 744, 775, *Close now* to *Keep*.

## B1 and B2

* **B1 closed.** 739, 744, 775 are in *Keep* with "close when #785 is decided"; 785 is open (API). No *Close now* line's
  next step names an open PR that is not itself in *Close now* (script over `rows.md`, `open.json`). Every remaining
  conditional close is met: 733 (854), 747 to 852 (861) are `closed, merged=true` by the API; 632/654/664 and 695/694
  are listed together; 400, 495 to 501 wait only on the owner's word, which the list is.
* **B2 closed.** None of the seventeen keeps' step is "none"; each has a step and an owner (the owner, or "the
  coordinator; none names it yet"). The extra lines hold: RELEASE-GATHER-14's review passed (`c955fdc5c`, PR 1044, open)
  and all eleven heads are ancestors of `c955fdc5c`; STUDY-PAGES-GATHER and its review are done, PR 1047 open, carrying
  524, 794 and 876 only, the twelve left out as its Result says.

## Minors (no fix row; for the gathering row)

* m1. Seven *Keep* lines still name no owner and no PR to inherit one from: 332 "the run", 506 "after the release",
  729, 735, 776, 788, 837 (carried steps). `checks.md`'s owner check counted only the word "none". 36 more name only
  a PR they move with ("with #255"), whose own line has the owner. No wrong close follows from either.
* m2. `checks.md`'s mutant is not the old classifier (above); the verdict stands.
* m3. `met()` reads any three- or four-digit number in a condition as a PR (theory: none of today's conditions holds
  another such number, checked by eye over the twenty conditional closes).

Ready to merge: claude/work-ledger, c9d1c9d49e (a ledger table, already on the ledger; nothing to merge).
