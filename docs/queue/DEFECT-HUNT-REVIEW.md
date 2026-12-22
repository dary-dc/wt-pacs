state: done
started: 2026-12-22 03:13 UTC
heartbeat: 2026-12-22 03:20 UTC
by: rAZSFkB8
outputs: docs/queue/DEFECT-HUNT-REVIEW/findings.md; fix rows in docs/queue-measure-2026-12-22.md (10a3d4da1); nothing merged

## Plan

Blind review of DEFECT-HUNT (by RN7hRQ3d; this session wrote none of it), §Reviews for code.
1. Scope: `git diff aa8e4958e..claude/defect-hunt` touches only tests (no product line), as the page says.
2. Rerun each of the 11 tests at the branch tip: each fails today with the page's message (Rust `--ignored`, client `DEFECTS=1`).
3. Redo the mutants: apply each smallest fix in a scratch tree, the test passes and its suite stays green; revert.
4. Read each defect against the product: is it real, is the severity right, is the smallest fix the simplest form.
5. Check the suspicions do not hide a confirmed defect the page left out; the page's fixtures and gate claims true.
6. Verdict: findings in `docs/queue/DEFECT-HUNT-REVIEW/findings.md`; fix rows (and their reviews) appended to
   `docs/queue-measure-2026-12-22.md` for the must- and should-fix defects. Not merged (the row says so).

## Resume

2026-12-22 03:19 UTC: 2026-12-22 03:19 UTC: scope test-only confirmed; all 11 tests fail at 928f7183e with the page's messages; all 11 fixes redone and pass with suites green (server 170, receiver 55, sender, client). Finding: S3's stated fix (ignore wait's error) unsafe on the ring path; C3's fix needs the failed-check mark too. Next: findings.md, fix rows, done
2026-12-22 03:13 UTC: claimed. Next: the brief.

## Result

No blocker. `claude/defect-hunt` `928f7183e` (PR 605) changes tests and one line doc only; all eleven defect tests fail at it with the page's messages, and every smallest fix, written again here, makes its test pass with the suites green (server 170, receiver 55, sender 12, controller 79, downloader). Not merged, as the row says.
M1: S3's stated fix (ignore the recycle wait's error) is unsafe on the ring path, where the slot's read can still be in flight; the safe form is written down. m1 (C3 also needs the failed-check mark), m2 (C2's form), n1 (an unchecked digest count, still a suspicion): `docs/queue/DEFECT-HUNT-REVIEW/findings.md`.
Fix rows appended: INGEST-DEFECTS-FIX (I4, I2, I1, I3) and CLIENT-DEFECTS-FIX (C2, C3), each with its review. S1, S2, S3, C1, C4 are left without a row, as the page ranks them.
Fixtures: unit and module tests only, as the hunt's own; the io_uring path not built or run. No line doc changed: this row has no output branch.
For the owner: the eleven bugs are real and their proposed fixes work, but one server fix needs the safer form. Two fix rows are queued. No decision is asked.
