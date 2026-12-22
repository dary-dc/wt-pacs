state: done
started: 2026-12-22 22:05 UTC
heartbeat: 2026-12-22 22:11 UTC
by: NynUkYdK
outputs: docs/queue/STALL-FROM-OLDEST-ASK-FIX-REVIEW/findings.md on claude/work-ledger; PR 668 not merged, ready at cbf18c58d

## Plan

Decided by the brief: a blind review of the fix on `claude/stall-from-oldest-ask` (`5992f7db2`..`cbf18c58d`), not merged.
1. Diff `5992f7db2..cbf18c58d`: only the page's owner paragraph and verdict `dark` line, the rig clause, the line doc; anything else is a finding.
2. B1: recount every start in `dark-first.txt` and `dark.txt` per arm (silent hang, outright failure, completed); the page's numbers must match, the cause unattributed, 66 s vs 155-198 s scoped to completed fills.
3. m1: the clause as the findings wrote it; dispatch rig on the TS client at `cbf18c58d`, then mutant A2 redone (fails), reverted.
4. `comment_budget.sh` on the changed files; the gate as far as this container goes.
Ends "ready to merge: branch, commit", or fix rows appended.

## Resume

2026-12-22 22:10 UTC: 22:15 UTC: B1 recounted (5/13 release hang, 0/13 built hang, 1/13 built failed, matches the page); m1 rig TS 758/758 at cbf18c58d, mutant A2 757/758 (the clause, 2 dials), clean again 758/758. Next: gate --brief log, findings.md, verdict
2026-12-22 22:05 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/stall-from-oldest-ask` `5992f7db2..cbf18c58d` (PR 668, draft, into `claude/release-v0`): no blocker, not merged. ready to merge: `claude/stall-from-oldest-ask`, `cbf18c58d`.
B1 closed: recounted from `dark-first.txt` (6 rounds) and `dark.txt` (7) (*measured*), `release` hung silently at the start in 5 of 13, `built` in 0 of 13, `built` failed with an error in 1 of 13, as the page now says; the cause is unattributed; 66.1 s against 155.7–198.1 s stays, scoped to completed fills. The brief's 11 was a miscount; 13 is right.
m1 closed: the clause is the probe word for word. Dispatch rig over TS 758/758 at `cbf18c58d`, mutant A2 757/758 failing only that clause (2 dials), clean again 758/758. Type-check typed; `comment_budget.sh` ok.
Nothing else changed (three files: the page, the rig, the line doc). Notes n1 (name the run beside the 66.1 s figures), n2 (`dark.txt` alone still 3 of 7 against 0 of 7, already START-UNDER-BLACKOUT's): `docs/queue/STALL-FROM-OLDEST-ASK-FIX-REVIEW/findings.md`.
Not run: the gate stops at its prerequisites on the missing WASM client build (no wasm-pack here; `gate.log`), so the WASM client's rig is not run; no CI run on `cbf18c58d`. Line doc not touched: the branch is not this row's.
Fixtures: the rig's fake transport in headless Chromium, TS client only, one container; rows recounted, not rerun.
For the owner: the fix does what the review asked. The page no longer blames the old viewer for the start failures seen on the blacked-out link; it gives the counts from both runs (the old copy hung in 5 of 13 starts, the new one in none but failed once) and says the cause is unknown. The new test catches the bug it was written for. The branch can be merged once CI or a full gate has run on it, which this container could not do.
