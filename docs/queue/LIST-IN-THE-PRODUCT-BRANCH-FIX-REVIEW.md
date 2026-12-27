state: done
started: 2026-12-27 00:14 UTC
heartbeat: 2026-12-27 00:33 UTC
by: YqHaGbvY
outputs: claude/work-ledger 3ff9fc4d73 (findings, rerun rows); reviewed claude/list-in-the-product 13df05f20d, PR 1039: ready to merge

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

Done, no blocker. Ready to merge: `claude/list-in-the-product`, `13df05f20d` (PR 1039 into `claude/release-next`; not merged, the switch off; adopting the list is the owner's).
B1 (each later list's frames ranked above earlier lists', `Ranks::take`'s form), B2 (no list under a keep preset), M1 (`list` only to a dial that offers it), M2, M3, m1, m2: each closed against its source.
Rerun: series-server 220, lab-levers 245, fod 8, TS client to its pin, node tests; merged onto `claude/release-next` `edf816bd5d` without conflict, 220 pass, budgets and line docs in. Gate stops at its prerequisites (no WASM pkg); CI does not run into this base.
Mutants: 14 redone, 13 killed; P6 (`onList`'s keep guard) survives as an equivalent mutant (n1).
Trace (behaviour): the fix's rows recomputed; rerun here at `13df05f20d`: every frame and message kind the same as the base's at both ends, only the dial gains `&list=default`. Fixture: three 38 kB HTJ2K frames, headless Chromium, TS client, loopback.
Minors n1–n4 for the gathering row: `docs/queue/LIST-IN-THE-PRODUCT-BRANCH-FIX-REVIEW/findings.md`.
LIST-UNDER-CUBIC's cells ran on the old rank, so the rerun is owed. LIST-UNDER-CUBIC-ON-FIXED-TIP and its review are appended, to run after LIST-UNDER-CUBIC-FIX-REVIEW. DEPLOY-WITH-LIST does not wait on them yet: that is the coordinator's call.
For the owner, in plain words: the two flaws found in the list are fixed and checked. The newest request now goes first, and the "keep more" settings work as before. With the switch off, the browser and the server exchange exactly what they did before. The one speed check the list failed ran before this fix, so it has been queued again. The list stays off until that check passes and you decide.
