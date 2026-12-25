state: done
started: 2026-12-25 20:21 UTC
heartbeat: 2026-12-25 20:36 UTC
by: 5DPgLywE
outputs: claude/work-ledger docs/queue/IPHONE-CELL-KIT-REVIEW/findings.md; reviewed claude/iphone-cell-kit 388078c0f, PR 896; not merged

## Plan

Blind review of PR 896 (`claude/iphone-cell-kit` 388078c0f into `claude/app-shell-phone-cell`); decides whether it is ready or needs fix rows.
1. Protocol: pushed before the first counted run (f223a8aff vs the CI runs' commits); the two amendments moved no bound.
2. Rows: the committed dry-run rows are what the page says; the three faults recomputed from them with cell.py.
3. Code: cell_test.py rerun here; mutants redone (alter, stall, kill each broken on purpose); nothing outside the brief changed; simpler form looked for.
4. The owner's 12-25 16:35 rule: every step needing a phone or a Mac at hand is a defect; free ways only; name paid steps.
5. The verdict's table applied to three made-up results, one a kill: does each lead where decision.md §4 says.
6. CI on the tip read. Findings to docs/queue/IPHONE-CELL-KIT-REVIEW/findings.md; blockers append a fix row and its review.

## Resume

2026-12-25 20:25 UTC: findings.md and fix rows pushed (dfc87609a). Next: wait for tip run 51841968675, read its faults step, then ledger done
2026-12-25 20:24 UTC: mutants redone (13 of 19 survive, kill (c) untested), a kill before hello is voided (shown), 3 made-up results: table's leads-to differs from decision.md §4. Next: tip run 51841968675, scratch-merge line-doc size, findings.md, fix rows
2026-12-25 20:22 UTC: read page, cell.py, tests (19 pass), rows re-read at tip. Next: why runs 51823209339/51833092367 failed, mutants, 3 made-up results, findings.md
2026-12-25 20:21 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25, blind review of PR 896 (`claude/iphone-cell-kit` 388078c0f): not ready; three blockers, IPHONE-CELL-KIT-FIX and its review appended. Not merged (the row's line). Findings: `docs/queue/IPHONE-CELL-KIT-REVIEW/findings.md`.
Holding: the protocol (f223a8aff) came before every run; `cell.py` at the tip, re-run on every committed run folder, gives §Dry run's rows; 19 tests pass; no paid step is named; the scratch merge is clean, the line docs are within size and the comment budget is ok.
B1: every phone step needs a borrowed iPhone and a Mac at hand, which the owner's 12-25 16:35 word makes a defect. On GitHub's simulators the kit can decide rows 1–4 (behaviour only), yet `cell.py` prints "row 7, K stands on iOS" for a simulator's run. The kit has no route to a free cloud phone, and no service reads the web process's memory.
B2: three made-up results (a kill, memory at 1.7 ×, decode at 650 ms) each reach the right row, but the table's last column sends them to U, which decision.md §4 never names. §4 says "no page, or waits for WebKit".
B3: 13 of 19 mutants survive, including kill (c), every void rule, the return's frame and the 20 s paint bound. Shown: a kill before the page's hello is voided, against "a kill counts, never void".
Minors: m1, the page reports runs as reached where CI's faults step failed; m2, no test sits on a bound; m3, CI never read the tip (run 51841968675 was cancelled by the fix's first push).
CI's gate did not run (no draft PR from this row); no line doc pushed (no branch of this row).
Plain words: the kit is well made and its reader does what the table says, but it assumes a borrowed iPhone and a Mac, which you ruled out. On GitHub's free simulators it can show only whether the page is killed, freezes or paints wrong. It cannot show decode speed or memory, and today its reader prints a verdict on those from a simulator as if it came from a phone. Its table also sends a failure toward the app painting under the page, where decision.md says no page or wait for WebKit. The fix row is already pushing.
Owner's: whether to open a free cloud-phone trial. Without one, or a phone at hand, decode speed and memory (rows 5–8) stay unanswered on iOS.
