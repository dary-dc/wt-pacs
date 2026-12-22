state: started
started: 2026-12-22 17:22 UTC
heartbeat: 2026-12-22 17:32 UTC
by: AkuZCHR6
outputs: (none yet)

## Plan

Decided: blind review (§Reviews) of PR 637, `claude/lab-out-of-product` b1c7a996f, against §The removals brief and its plan; not merged.
1. Rerun the claims in `docs/queue/LAB-OUT-OF-PRODUCT/checks.md`: `cargo test` default and `lab-levers` (counts 159/177), the node steps, `check_lab_absent.sh` here and at 822bfd511, comment budget.
2. Redo the mutants (`lab/frame-clock/sources.test.mjs`, `lab/paint-settle` mutants) and one of my own on each moved seam.
3. Read the diff: no behaviour of the default build changes (each `cfg` arm's default branch equals the old default path); nothing outside the brief; what JUMP-WAIT and SENT-BYTES run on still builds; the simpler form looked for.
4. CI's run on the PR read. Ends "ready to merge: branch, commit" or the fix rows appended (with reviews).

## Resume

2026-12-22 17:32 UTC: 18:05 UTC: mutants redone: sources.test 3 of 4 caught (raf stop check not); paint-settle 5/5 then 4/5 twice (one-turn mutant flaky). check_lab_absent OK on the branch; running it at 822bfd511. Next: verdict, findings.md, done.
2026-12-22 17:27 UTC: 17:45 UTC: reran cargo test 159 default / 177 lab-levers (match), node clock/sources/view/levers, web-files_test, comment budget: all pass; server diff read, default paths equivalent. Next: mutants (sources.test, paint-settle, own on the server seam), check_lab_absent here and at 822bfd511, then verdict.
2026-12-22 17:22 UTC: claimed. Next: the brief.

## Result
