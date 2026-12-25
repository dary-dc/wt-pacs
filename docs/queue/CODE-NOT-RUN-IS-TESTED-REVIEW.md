state: done
started: 2026-12-25 13:50 UTC
heartbeat: 2026-12-25 14:02 UTC
by: 9saWmwBp
outputs: claude/work-ledger docs/queue/CODE-NOT-RUN-IS-TESTED-REVIEW/ (reviewed claude/code-not-run-is-tested 8fc21da34, PR 876)

## Plan

Decided by the brief: a blind review (§Reviews, code) of PR 876 at `8fc21da34` on `claude/code-not-run-is-tested`
against CODE-NOT-RUN-IS-TESTED's brief and plan; not merged.
1. The diff from its base: only tests, `docs/what-the-tests-reach*`, what-stays lines, line doc; no new product lever.
2. Rerun the server coverage as the row did (`-C instrument-coverage`, lcov, tests cut): 1 939 before, 1 944 after.
3. Rerun the server tests and the downloader test; check the claimed newly reached lines are reached.
4. Mutate three of the new tests (break the product line each reaches, see it fail), compare with `mutants.log`.
5. Read the 7 "no lever reaches" server lines and the page's 16 for a lever that does (the simpler form).
Ends "ready to merge: branch, commit" or fix rows appended with their review.

## Resume

2026-12-25 13:56 UTC: coverage rerun at 8fc21da34: per file identical to server-files-after.tsv (1944/2121) bar series-probe.rs (64 lines, 9 unrun) left out; skipping the 5 new tests unruns exactly read_path:210, series_tree:77, link:226, websocket:311. Next: 4 mutants (C1 E1 D1 P2) in /tmp/claude-0/mut.
2026-12-25 13:50 UTC: plan pushed; diff read (tests only + docs, no product lever). Next: worktree of 8fc21da34, rerun server coverage, then 3 mutants.
2026-12-25 13:50 UTC: claimed. Next: the brief.

## Result

done 12-25: blind review of PR 876 (`claude/code-not-run-is-tested` 8fc21da34): no blocker. Findings: `docs/queue/CODE-NOT-RUN-IS-TESTED-REVIEW/findings.md`, with the rerun's rows.
Coverage rerun (measured, same tools): server per file identical to the row's (1 944 of 2 121); with the five new tests skipped exactly their four lines go unrun again, the fifth held by the added assertion. Page: the same 97 of 198 reached by the node tests.
Mutants redone: four (read ahead, ping, close mid-write, downloader's queued frames), all killed where `mutants.log` says; the three timing-sensitive server tests 10 runs each, no failure. Only tests and docs changed; no product line, no new lever.
Minors: m1 release-v0 has moved, two small conflicts (a test's summary line, the line doc's first line), resolved in scratch and green there, but the merged line doc is 9 bytes over its size; m2 series-probe.rs left out of the totals; m3 what-stays §G 46's lab run on a failing disk would not reach `read_path.rs:384` (a failed read always clears the slot; 384 is a ring submit or park failing), theory by reading; m4 node-reach.py silent at another checkout path; m5 the page outside an evidence folder. For the minors' gathering row.
Fixtures: one 4-core container; no browser; PR 858's page rows reused. Gate stops at its prerequisites (no WASM client); CI did not run.
ready to merge: claude/code-not-run-is-tested, 8fc21da34 (conflicts as m1, the line doc trimmed).
For the owner, plainly: the tests the previous task added do what it says. Re-measuring gives the same numbers, and breaking the code on purpose makes each test fail. One recommendation is wrong: a lab run on a failing disk would not reach the one line it was meant to reach. Correct it before you decide on what-stays 46.
Owner decision: what-stays §G 46, after m3's correction.
