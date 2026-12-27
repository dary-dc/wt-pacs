state: started
started: 2026-12-27 00:14 UTC
heartbeat: 2026-12-27 00:23 UTC
by: YqHaGbvY
outputs: (none yet)

## Plan

Decided: blind review of `claude/list-in-the-product` 9efbea46d..13df05f20d (PR 1039) against the fix brief and
`docs/queue/LIST-IN-THE-PRODUCT-BRANCH-REVIEW/findings.md`. Steps, simplest first:
1. Each of B1, B2, M1, M2, M3, m1-m4 read against its source at the tip (code, WIRE.md, the proposal's §1/§2).
2. Rerun the suites (series-server, lab-levers, fod, TS client, node tests, comment budget, links) and every new test.
3. Mutants: B1 asks' rank restored; B2 keep guard dropped; M1 list told to any dial; the four M2 mutants; the empty-want fix.
4. M3: read the committed trace rows, recompute the comparison (frames and FoD messages, base vs tip).
5. Nothing else changed: the diff's files against the brief.
6. LIST-UNDER-CUBIC's cells: which ones B1 moves (theory), append the rerun row if any deciding cell depends on the rank.
Ends "ready to merge: branch, commit" or fix rows; findings in `docs/queue/LIST-IN-THE-PRODUCT-BRANCH-FIX-REVIEW/findings.md`.

## Resume

2026-12-27 00:23 UTC: 2026-12-27 00:23 UTC: M3 rows recomputed (per end identical, base vs 83930c241, dial gains &list=default). R1,R2 killed; R3-R8 running. Next: rerun the switch-off trace on 13df05f20d in /tmp/claude-0/trace-tip (trace.py applied, vendor fetched), then findings; LIST-UNDER-CUBIC rerun owed (its amendment): append it.
2026-12-27 00:22 UTC: 2026-12-27 00:22 UTC: suites rerun at 13df05f20d (series-server 220, lab-levers 245, fod 8, TS client + pin, product_test, downloader, consumer: all pass); page mutants P1-P5 killed, P6 (onList's keep guard) survives (equivalent against this server). Rust mutants R1-R8 running: scratchpad mut/mutants.py. Next: M3 trace rows, LIST-UNDER-CUBIC question, findings.
2026-12-27 00:16 UTC: 2026-12-27 00:30 UTC: plan pushed (d70cf55341); diff 9efbea46d..13df05f20d read (B1 walk_priority, B2 listOff, M1 list=default). Next: cargo test -p series-server (+lab-levers, fod), node tests, mutants, in worktree /tmp/claude-0/rev at 13df05f20d.
2026-12-27 00:14 UTC: claimed. Next: the brief.

## Result
