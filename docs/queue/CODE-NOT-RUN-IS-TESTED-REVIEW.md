state: started
started: 2026-12-25 13:50 UTC
heartbeat: 2026-12-25 13:56 UTC
by: 9saWmwBp
outputs: (none yet)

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
