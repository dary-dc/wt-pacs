state: done
started: 2026-12-26 21:08 UTC
heartbeat: 2026-12-26 21:13 UTC
by: iC8zHhNL
outputs: docs/queue/DEFECT-HUNT-PAGE-2-REVIEW/findings.md at d2234e14e; fix rows in queue-measure-2026-12-22.md

## Plan

Decided: a blind review of `claude/defect-hunt-page-2` `ec0c3786c` (PR 1020) against its brief and page; nothing merged.
1. Diff the branch against `claude/release-gather-13` `f85ee6319`: only tests skipped unless `DEFECTS=1`, the line doc, nothing else.
2. Each of the six findings (T1-T4, P1, P2): run its test, see it fail; apply the page's smallest fix where it is short, see it pass (a mutant redone); revert.
3. Read each claim against the code: real, severity right, a simpler fix there; the 12-22 state claims checked.
4. Fix rows with reviews appended for the serious ones (T1-T4), not-before 12-27 00:00 per the file's Pace; findings in `docs/queue/DEFECT-HUNT-PAGE-2-REVIEW/findings.md`.

## Resume

2026-12-26 21:13 UTC: findings pushed (d2234e14e), fix rows appended; next: done
2026-12-26 21:08 UTC: claimed. Next: the brief.

## Result

Done 12-26: blind review of `claude/defect-hunt-page-2` `ec0c3786c` (PR 1020). The diff holds only tests run under `DEFECTS` and a line doc. Every defect test fails as the page says, and each suite passes without `DEFECTS` (measured, Node unit suites, stand-ins only).
Mutants redone: T1, T2, T3, P1 and P2 each with the page's fix, and T4 in the reviewer's 9-line form. Each fix makes its own test pass and leaves the others failing. T1 to T4 together leave the downloader suite green. The fixes are in `fixes.diff`, and all were reverted.
F1 (should, derived): T1's fix as written makes a network change wait for a dial that began on the old network. If that path is dark, the wait can last up to `dialMs` (5 s) before the new network is dialled. The fix row chooses between that form and closing the late session, and a test decides.
F2: T4's held set is emptied on a `failed` answer too. F3: a bad kept copy of an exact frame is never dropped (read, not tested). m1: the line doc names the ledger row (a minor).
ready to merge: claude/defect-hunt-page-2, ec0c3786c.
Fix rows appended, each with its review, not-before 12-26 21:10: DIAL-ONE-SESSION (T1, T2), EXACT-DECODER-KEPT (T3, T4), PAINT-RESTORE-STATUS (P1, P2).
There is no output branch, so no line doc changed. The gate was not run (no wasm pkg here), and CI did not run.
Findings: docs/queue/DEFECT-HUNT-PAGE-2-REVIEW/findings.md.
For the owner: the six page defects are real, and small fixes cure them. The network-switch fix needs a test to choose its form. Nothing is asked of you.
