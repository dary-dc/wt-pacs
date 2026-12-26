state: done
started: 2026-12-26 19:16 UTC
heartbeat: 2026-12-26 19:24 UTC
by: ooWKtfQu
outputs: docs/queue/DEFECT-HUNT-SERVER-2-REVIEW/findings.md at 562a52114; fix rows in queue-measure-2026-12-22.md

## Plan

Decided: a blind review of `claude/defect-hunt-server-2` `98d3f47c7` (PR 1025) against its brief and page; nothing merged.
1. Diff the branch against `claude/release-gather-13` `f85ee6319`: only ignored tests, the line doc, nothing else.
2. Each of the seven findings (S4, A1, I5-I8, D1): run its ignored test, see it fail; apply the page's smallest fix, see it pass (a mutant redone); revert.
3. Read each finding's claim against the code: is it real, is its severity right, is a simpler fix there.
4. Spot-check the 12-22 "all fixed" claim and the suspicions list for one that is a defect.
5. Append fix rows and their reviews for the serious ones (S4, A1, and the should-fixes) to `docs/queue-measure-2026-12-22.md`, at `12-27 00:15` (§Pace: none before then), into `claude/release-gather-13`.
6. Findings to `docs/queue/DEFECT-HUNT-SERVER-2-REVIEW/findings.md`; end "ready to merge" or with the fix rows.

## Resume

2026-12-26 19:17 UTC: plan pushed; diff read (tests + line docs only); S4/A1 code read: S4 fix as written gates exact asks on fill finish tasks too, A1 fix must keep the Retry trigger on every place; next: build in /tmp/rv, rerun ignored tests, mutants, then findings.md and fix rows
2026-12-26 19:16 UTC: claimed. Next: the brief.

## Result

Done 12-26: blind review of `claude/defect-hunt-server-2` `98d3f47c7` (PR 1025). The diff holds only ignored tests and line docs. All seven defect tests fail as the page says. The S4, I5 and I7 fixes were applied, their tests passed, and the fixes were reverted (measured, loopback and unit only).
F1 (must, derived): S4's fix as written counts `acks`, which also holds fills' `stopped()` tasks. An exact ask would wait behind fills' acknowledgements. The fix row bounds exact writes in a JoinSet of their own; that form passes the 10 exact tests.
F2 (must, derived): A1's fix must leave `crowded()`, the only Retry trigger, counting every place. Otherwise forged Initials could take all 256 places.
F3: D1's fix must cover the device's fields too. m1: the transport line doc's trim dropped three details (a minor).
ready to merge: claude/defect-hunt-server-2, 98d3f47c7.
Fix rows appended, each with its review, not-before 12-26 19:30: EXACT-WRITES-BOUNDED, ADMISSION-CROWDED-BY-SESSIONS, INGEST-DEFECTS-2-FIX.
No output branch, so no line doc changed; the fix rows update theirs. The gate was not run (no wasm target here); CI did not run.
Findings: docs/queue/DEFECT-HUNT-SERVER-2-REVIEW/findings.md.
For the owner: a deploy reachable by strangers should wait for EXACT-WRITES-BOUNDED.
